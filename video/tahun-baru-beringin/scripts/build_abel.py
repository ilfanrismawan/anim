"""Abel tahun baru -> assets/chr_abel/CHR_Abel_TahunBaru.blend. Kontrol baru di ABEL_Root: nyala (ujung kokod menyala), semongko (telapak jadi semangka)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib_tb import *  # noqa
start(); random.seed(5)
with bpy.data.libraries.load(r"D:\Anim\Assets\characters\CHR_Seri.blend", link=False) as (s, d): d.collections = ["CHR_Abel"]
C = d.collections[0]; bpy.context.scene.collection.children.link(C); O = bpy.data.objects; root, rig = O["ABEL_Root"], O["ABEL_Rig"]
prop(root, "nyala", 0, "ujung kokod menyala 0..1"); prop(root, "semongko", 0, "telapak berubah jadi semangka 0..1")
# material tangan: Generated Z (pose istirahat) 0 = ujung jari, 1 = pergelangan
m = bpy.data.materials["MAT_Abel_Skin"].copy(); m.name = "MAT_Abel_Kokod"; nt, b = m.node_tree, bsdf(m); N, L = nt.nodes.new, nt.links.new
def ramp(src, el, inter="LINEAR"):
    r = N("ShaderNodeValToRGB"); r.color_ramp.interpolation = inter; e = r.color_ramp.elements
    while len(e) > 1: e.remove(e[-1])
    e[0].position, e[0].color = el[0][0], el[0][1]
    for p, c in el[1:]: x = e.new(p); x.color = c
    L(src, r.inputs[0]); return r.outputs[0]
def mix(f, a, b_, out=None):
    x = N("ShaderNodeMix"); x.data_type = "RGBA"; L(a, x.inputs[6]); L(b_, x.inputs[7])
    if hasattr(f, "links"): L(f, x.inputs[0])
    else: drv(x.inputs[0], "default_value", root, f)
    return x.outputs[2]
g = N("ShaderNodeTexCoord").outputs["Generated"]; sx = N("ShaderNodeSeparateXYZ"); L(g, sx.inputs[0]); z = sx.outputs[2]; W1, K0 = (1, 1, 1, 1), (0, 0, 0, 1)
bc = b.inputs["Base Color"]
if bc.links: asal = bc.links[0].from_socket
else: q = N("ShaderNodeRGB"); q.outputs[0].default_value = bc.default_value; asal = q.outputs[0]
kulit = ramp(z, [(0, srgb((232, 48, 50))), (.70, srgb((226, 240, 190))), (.78, srgb((44, 128, 54))), (.87, srgb((20, 78, 36))), (.94, srgb((44, 128, 54)))], "CONSTANT")
vo = N("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 5.5; L(g, vo.inputs["Vector"]); biji = ramp(vo.outputs["Distance"], [(0, W1), (.17, K0)], "CONSTANT"); bd = N("ShaderNodeMath"); bd.operation = "MULTIPLY"; L(biji, bd.inputs[0]); L(ramp(z, [(0, W1), (.66, K0)], "CONSTANT"), bd.inputs[1])
ht = N("ShaderNodeRGB"); ht.outputs[0].default_value = (.01, .008, .008, 1)
L(mix("semongko", asal, mix(bd.outputs[0], kulit, ht.outputs[0])), bc)
panas = ramp(z, [(0, W1), (.22, (.55, .55, .55, 1)), (.52, K0)]); em = N("ShaderNodeRGB"); em.outputs[0].default_value = srgb((255, 84, 0)); L(em.outputs[0], b.inputs["Emission Color"])
mu = N("ShaderNodeMath"); mu.operation = "MULTIPLY"; L(panas, mu.inputs[0]); drv(mu.inputs[1], "default_value", root, "2.2*nyala*(1+.12*sin(frame*.4))"); L(mu.outputs[0], b.inputs["Emission Strength"])
for s in "LR":
    h = O[f"ABL_Hand_{s}"]; h.data.materials[0] = m
    e = empty(f"ABEL_Api_{s}", (0, 0, 0), C); c = e.constraints.new("COPY_LOCATION"); c.target, c.subtarget, c.head_tail = rig, f"hand.{s}", .88     # api selalu tegak ke atas
    for i, (x, y, k, w) in enumerate(((0, 0, .125, 5), (.022, .008, .085, 0), (-.022, .006, .092, 0))): api(f"Kokod{s}{i}", (x, y, -.012), k, root, C, "nyala", k * .22, w, e, i * 2.1 + (s == "L"))
for v in O["ABL_CelanaAtas"].data.vertices:                # pinggang celana jangan menembus kaos saat berpose
    if v.co.z > .77: v.co.x *= .90; v.co.y *= .88
prop(root, "takut", 0, "alis melas + mulut melengkung turun 0..1")
for n, arah_ in (("ABL_Brow_L", 1), ("ABL_Brow_R", -1), ("ABL_Mouth", 0), ("ABL_Teeth", 0), ("ABL_Lid_L", 2), ("ABL_Lid_R", 2)):
    o = O[n]; k = o.shape_key_add(name="takut", from_mix=False); xs = [p.co.x for p in k.data]; a, c_ = min(xs), max(xs)
    for p in k.data:
        u = (p.co.x - a) / (c_ - a)
        if arah_ == 2: p.co.y += .035                                                  # kelopak mundur: mata melotot bulat
        elif arah_: u = u if arah_ > 0 else 1 - u; p.co.z += .008 - .030 * u; p.co.y -= .008   # ujung dalam naik, luar turun
        else: m_ = (a + c_) / 2; p.co.x = m_ + (p.co.x - m_) * .70; p.co.z -= .009 * (2 * u - 1) ** 2; p.co.y -= .003 if n == "ABL_Mouth" else -.03   # mulut O, gigi masuk
    drv(k, "value", root, "takut")
for q in "LR":
    for v in O[f"ABL_CelanaKaki_{q}"].data.vertices:
        if v.co.z > .78: v.co.x = max(-.165, min(.165, v.co.x)); v.co.y *= .85
# ---- pose
def ik(s, tgt, pole=(0, .3, -1), tangan=None):
    bpy.context.view_layer.update(); h = rig.pose.bones["upperarm." + s].head; v = V(tgt) - h; a, b_ = rig.data.bones["upperarm." + s].length, rig.data.bones["forearm." + s].length
    n = min(v.length, a + b_ - .004); v.normalize(); p = V(pole); p = (p - v * p.dot(v)).normalized(); ca = (a * a + n * n - b_ * b_) / (2 * a * n); el = v * (a * ca) + p * (a * math.sqrt(max(0, 1 - ca * ca)))
    arah(rig, "upperarm." + s, el); arah(rig, "forearm." + s, v * n - el); arah(rig, "hand." + s, tangan or (v * n - el))
def mulut():
    bpy.context.view_layer.update(); return rig.pose.bones["head"].matrix @ rig.data.bones["head"].matrix_local.inverted() @ V((-.015, -.15, 1.41))
def aksi(n, f): netral(rig); f(); simpan_aksi(rig, "ABEL_POSE_" + n)
def kaki(l1, l2, r1, r2):
    for s, a, b_ in (("L", l1, l2), ("R", r1, r2)): arah(rig, "thigh." + s, a); arah(rig, "shin." + s, b_)
def turun(dz):
    pb = rig.pose.bones["pelvis"]; M = pb.matrix.copy(); M.translation.z += dz; pb.matrix = M; bpy.context.view_layer.update()
def panik(): arah(rig, "spine", (0, .06, 1)); [ik(s, (k * .20, -.42, 1.30), (k * .6, 0, -1), (k * .1, -.25, 1)) for s, k in (("L", 1), ("R", -1))]
def lari():
    arah(rig, "spine", (0, -.22, 1)); arah(rig, "chest", (0, -.28, 1)); kaki((.02, -.75, -.7), (0, .25, -1), (-.02, .45, -.9), (0, 1, -.35)); arah(rig, "foot.R", (0, .3, -1)); ik("L", (.24, .22, 1.02), (.5, 1, 0)); ik("R", (-.20, -.36, 1.22), (-.5, .2, -1))
def kaku(): arah(rig, "head", (0, -.18, 1)); [ik(s, (k * .19, -.30, 1.17), (k * .7, .1, -1), (k * .12, -.12, 1)) for s, k in (("L", 1), ("R", -1))]
def pingsan():
    arah(rig, "pelvis", (0, 1, .02)); turun(-.70); kaki((.16, -1, .22), (.05, -.8, -.38), (-.22, -1, 0), (-.1, -1, 0)); arah(rig, "head", (.10, 1, .10)); m_ = mulut(); ik("L", m_ + V((.085, -.030, .055)), (.8, -.3, .5), V((-.85, .25, -.45))); ik("R", (-.52, .82, .10), (-.3, -.6, -.2))
def duduk(): turun(-.36); kaki((.10, -1, .05), (.02, -.10, -1), (-.10, -1, .05), (-.02, -.10, -1)); [arah(rig, "foot." + s, (k * .1, -1, -.45)) for s, k in (("L", 1), ("R", -1))]
def gigit():
    duduk(); arah(rig, "chest", (0, -.10, 1)); arah(rig, "head", (0, -.14, 1)); m_ = mulut(); [ik(s, (k * .205, m_.y - .0, m_.z - .20), (k * .8, .2, -.8), (-k * .35, -.55, .55)) for s, k in (("L", 1), ("R", -1))]; print("MULUT gigit", m_)
for n, f in (("Panik", panik), ("Lari", lari), ("Kaku", kaku), ("Pingsan", pingsan), ("GigitNisan", gigit)): aksi(n, f)
rig.animation_data.action = bpy.data.actions["ABEL_POSE_Kaku"]
save("chr_abel/CHR_Abel_TahunBaru.blend")
