"""Hantu siluman mie ayam, diturunkan dari CHR_MieAyam (rig, mangkok, topping, jari mie tetap) -> assets/chr_hantu_mie/CHR_HantuMie.blend.
  blender -b <CHR_MieAyam.blend> -P build_hantu_mie.py
Nama MIE_Root / MIE_Rig dipertahankan supaya pose lama jalan. Kontrol baru di MIE_Root: menganga 0..1, nyala 0..1 (mata), goyang 0..1 (rambut mie dan daster)."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib_trio import *  # noqa
from lib_nisan import bsdf
from mathutils.bvhtree import BVHTree
random.seed(13)
D, R_ = bpy.data, math.radians
root, rig, col = D.objects["MIE_Root"], D.objects["MIE_Rig"], D.collections["CHR_MieAyam"]
if rig.animation_data: rig.animation_data.action = None
for b in rig.pose.bones: b.matrix_basis.identity()
bpy.context.view_layer.update()
BUANG = ("Hoodie", "TaliHoodie", "Kantong", "Kolor", "Kaki", "KausKaki", "Alis", "GarisMata", "Kelopak", "Mata_", "Catchlight", "Bibir", "Gigi", "RonggaMulut", "Lidah", "KeringatKuah", "MiJuntai", "Leher", "Manset")
for o in [o for o in col.objects if o.name.startswith("MIE_") and any(o.name[4:].startswith(k) for k in BUANG)]: D.objects.remove(o, do_unlink=True)
for k, v in dict(menganga=0., nyala=1., goyang=1.).items():
    root[k] = v; root.id_properties_ui(k).update(min=0, max=1)

KAIN, MIE_, HITAM = clayb("HM_Kain", (226, 222, 208), .85, .3, 30), clayb("HM_Mie", (232, 196, 104), .42, .1), clayb("HM_Hitam", (8, 5, 7), .5, .05)
KUKU, KECAP = clayb("HM_Kuku", (40, 10, 12), .3, .05), clayb("HM_Kecap", (26, 10, 6), .22, .05)
nt = KAIN.node_tree; b = bsdf(KAIN)                              # noda kuah cokelat makin pekat ke ujung bawah
tc, sx, ns, mr, mx = (nt.nodes.new("ShaderNode" + x) for x in ("TexCoord", "SeparateXYZ", "TexNoise", "MapRange", "Mix"))
ns.inputs["Scale"].default_value = 7; mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = .62, -.05
ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "MULTIPLY"; ad.inputs[1].default_value = 1.
mx.data_type = "RGBA"; mx.inputs[6].default_value, mx.inputs[7].default_value = (.72, .69, .60, 1), (.10, .045, .018, 1)
L = nt.links.new
L(tc.outputs["Object"], sx.inputs[0]); L(tc.outputs["Object"], ns.inputs["Vector"]); L(sx.outputs[2], mr.inputs["Value"]); L(mr.outputs[0], ad.inputs[0]); L(ns.outputs[0], ad.inputs[1]); L(ad.outputs[0], mx.inputs[0]); L(mx.outputs[2], b.inputs["Base Color"])
MATA = clay("HM_Mata", (255, 60, 30), .3, emit=1.); drv(bsdf(MATA).inputs["Emission Strength"], "default_value", root, "9*nyala")


def tulangi(o, bobot, ayun=None):
    """bobot: nama tulang atau f(co) -> {tulang: w}; ayun: f(co) -> geser samping untuk shape key goyang."""
    me = o.data; vg = {}
    for v in me.vertices:
        for t, w in ({bobot: 1.} if isinstance(bobot, str) else bobot(v.co)).items():
            (vg.get(t) or vg.setdefault(t, o.vertex_groups.new(name=t))).add([v.index], w, "REPLACE")
    if ayun:
        o.shape_key_add(name="Basis")
        for k, (nm, ex) in enumerate((("X", "goyang*sin(frame*0.085)"), ("Y", "goyang*sin(frame*0.061+1.3)"))):
            sk = o.shape_key_add(name=nm); sk.slider_min = -1
            for v in me.vertices:
                a = ayun(v.co); sk.data[v.index].co = v.co + V((a, 0, 0) if k == 0 else (0, a * .7, 0))
            drv(sk, "value", root, ex)
    o.parent = rig; o.matrix_parent_inverse.identity()
    m = o.modifiers.new("Rig", "ARMATURE"); m.object = rig
    return o


def tabung(n, garis, m, bobot, ayun=None, sisi=6):
    """Banyak tabung dalam satu mesh; garis = [(titik, r_awal, r_ujung)]."""
    vs, fs = [], []
    for P, r0, r1 in garis:
        P = [V(p) for p in P]; k = len(P); a0 = len(vs)
        for i, p in enumerate(P):
            t = (P[min(i + 1, k - 1)] - P[max(i - 1, 0)]).normalized(); u = t.cross(V((.3, 1, .1))).normalized(); w = t.cross(u); r = r0 + (r1 - r0) * i / (k - 1)
            vs += [p + (u * math.cos(math.tau * j / sisi) + w * math.sin(math.tau * j / sisi)) * r for j in range(sisi)]
        fs += [(a0 + i * sisi + j, a0 + i * sisi + (j + 1) % sisi, a0 + (i + 1) * sisi + (j + 1) % sisi, a0 + (i + 1) * sisi + j) for i in range(k - 1) for j in range(sisi)]
        fs += [tuple(a0 + j for j in reversed(range(sisi))), tuple(a0 + (k - 1) * sisi + j for j in range(sisi))]
    return tulangi(mesh(n, vs, fs, m, col), bobot, ayun)


mg = D.objects["MIE_Mangkok"]; dg = bpy.context.evaluated_depsgraph_get(); e = mg.evaluated_get(dg); me = e.to_mesh(); W = [e.matrix_world @ v.co for v in me.vertices]
bv = BVHTree.FromPolygons(W, [tuple(p.vertices) for p in me.polygons]); zb = max(v.z for v in W); za = min(v.z for v in W)
cx, cy = (max(v.x for v in W) + min(v.x for v in W)) / 2, (max(v.y for v in W) + min(v.y for v in W)) / 2; RM = (max(v.x for v in W) - min(v.x for v in W)) / 2; e.to_mesh_clear()
print("QA mangkok", round(za, 3), round(zb, 3), "r", round(RM, 3), "c", round(cx, 3), round(cy, 3))


def muka(x, z, k=0.):
    p, nr, *_ = bv.ray_cast(V((cx + x, -2, z)), V((0, 1, 0))); nr = nr if nr.y < 0 else -nr
    return p + nr * k, nr


# ---------- rambut mie: menjuntai dari bibir mangkok sampai lutut, tersibak di depan
def rambut(a, bawah, r, masuk=0.):
    x0, y0 = cx + math.sin(a) * RM, cy - math.cos(a) * RM; P = [(cx + math.sin(a) * RM * .72, cy - math.cos(a) * RM * .72, zb + .035), (cx + math.sin(a) * RM * .93, cy - math.cos(a) * RM * .93, zb + .045), (x0 * 1.03, y0 * 1.03, zb + .005)]
    f1, f2, am = random.uniform(9, 15), random.random() * 6.3, random.uniform(.006, .015)
    for i in range(1, 17):
        u = i / 16; z = zb - (zb - bawah) * u; rr = RM * (1.05 - .22 * math.sin(min(1, u * 1.5) * math.pi / 2)); aa = a + masuk * u ** .7
        P.append((cx + math.sin(aa) * rr + am * math.sin(z * f1 + f2), cy - math.cos(aa) * rr + am * math.cos(z * f1 + f2), z))
    return P, r, r * .7


G = []
for i in range(150):
    a = random.uniform(-math.pi, math.pi)
    if abs(a) < R_(43): continue
    G.append(rambut(a, random.uniform(.18, .62) if abs(a) > R_(60) else random.uniform(.34, .70), random.uniform(.0095, .0135)))
for i in range(9): G.append(rambut(R_(-43 + i * 3.2), random.uniform(.42, .75), .011, R_(3)))     # segenggam mie menutupi satu mata
for i in range(2): G.append(rambut(R_(40 + i * 3), random.uniform(.5, .8), .010, R_(4)))
turun = lambda c: .10 * max(0, (zb - c.z) / zb) ** 1.6  # noqa: E731
tabung("HM_Rambut", G, MIE_, lambda c: {"head": 1.} if c.z > .95 else {"head": max(.35, 1 - (.95 - c.z) * 1.1), "chest": min(.65, (.95 - c.z) * 1.1)}, turun)

# ---------- wajah: rongga mata hitam dengan titik menyala, air mata kecap, mulut menganga memuntahkan mie
zm = za + (zb - za) * .60
for s, n in ((-1, "R"), (1, "L")):
    p, nr = muka(s * .088, zm, -.004); q = nr.to_track_quat("Z", "Y")
    for nm, sk, m, k in (("Rongga", (.052, .064, .016), HITAM, 0), ("Pupil", (.0125, .0125, .009), MATA, .015)):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16); o = bpy.context.object; o.name = f"HM_{nm}_{n}"; relink(o, col)
        o.data.transform(Matrix.Translation(p + nr * k) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((*sk, 1))); o.data.materials.append(m); bpy.ops.object.shade_smooth(); tulangi(o, "head")
    G = []
    for dx, pj in ((-.022, .085), (.004, .125), (.026, .06)): G.append(([muka(s * .088 + dx, zm - .045 - pj * i / 6, .003)[0] for i in range(7)], .0075, .004))
    tabung(f"HM_Kecap_{n}", G, KECAP, "head")
p, nr = muka(0, za + (zb - za) * .27, -.002); q = nr.to_track_quat("Z", "Y")
bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=16); o = bpy.context.object; o.name = "HM_Mulut"; relink(o, col)
T_ = Matrix.Translation(p) @ q.to_matrix().to_4x4(); o.data.transform(T_ @ Matrix.Diagonal((.074, .026, .016, 1))); o.data.materials.append(HITAM); bpy.ops.object.shade_smooth(); tulangi(o, "head")
o.shape_key_add(name="Basis"); sk = o.shape_key_add(name="Buka"); I = T_.inverted()
for v in o.data.vertices: c = I @ v.co; sk.data[v.index].co = T_ @ V((c.x * .92, c.y * 3.0 - .012, c.z * 2.4 + .004))
drv(sk, "value", root, "menganga")
G = [([p + nr * .012 + V((x, 0, .008)), p + nr * .035 + V((x, -.01, -.02))] + [p + nr * .03 + V((x * 1.15 + .008 * math.sin(i * 1.7 + x * 90), -.012, -.05 - .035 * i)) for i in range(random.randint(3, 7))], .008, .006) for x in (-.045, -.026, -.008, .012, .030, .046)]
tabung("HM_MuntahMie", G, MIE_, "head")

# ---------- daster panjang compang-camping, tanpa kaki
SEG, prof = 72, [(.062, 1.00), (.085, .965), (.150, .925), (.178, .86), (.170, .76), (.150, .64), (.178, .50), (.225, .34), (.270, .18), (.300, .04), (.318, -.08)]
vs, fs = [], []; sob = [random.uniform(0, .20) * (random.random() < .6) for _ in range(SEG)]
for i, (r, z) in enumerate(prof):
    for j in range(SEG):
        a = math.tau * j / SEG; u = max(0, (.70 - z) / .78); rr = r * (1 + .10 * u * math.cos(9 * a + 1.5 * u) + .05 * u * math.sin(17 * a))
        vs.append((rr * math.cos(a), rr * math.sin(a) * .80, z + (sob[j] if i == len(prof) - 1 else sob[j] * .35 if i == len(prof) - 2 else 0)))
for i in range(len(prof) - 1):
    for j in range(SEG): fs.append((i * SEG + j, i * SEG + (j + 1) % SEG, (i + 1) * SEG + (j + 1) % SEG, (i + 1) * SEG + j))
o = tulangi(mesh("HM_Daster", vs, fs, KAIN, col), lambda c: {"chest": 1.} if c.z > .8 else ({"spine": 1.} if c.z > .62 else {"pelvis": 1.}), lambda c: .16 * max(0, (.62 - c.z) / .7) ** 1.5)
so = o.modifiers.new("Tebal", "SOLIDIFY"); so.thickness = .008
bn = rig.data.bones
for s in "LR":
    lg = D.objects[f"MIE_Lengan_{s}"]; [lg.data.materials.__setitem__(i, KAIN) for i in range(len(lg.data.materials))]
    A_, B_ = bn[f"forearm.{s}"].head_local, bn[f"forearm.{s}"].tail_local; t = (B_ - A_).normalized(); u = t.cross(V((0, 0, 1))).normalized(); w = u.cross(t); pj = (B_ - A_).length; vs, fs, S2 = [], [], 28
    sb = [random.uniform(0, .07) for _ in range(S2)]
    for i, (k, r) in enumerate(((-.15, .055), (.25, .070), (.50, .090), (.74, .112))):                    # lengan lonceng sobek
        for j in range(S2):
            a = math.tau * j / S2; vs.append(A_ + t * (pj * k + (sb[j] if i == 3 else 0)) + (u * math.cos(a) + w * math.sin(a) * 1.15) * r + V((0, 0, -.035 * i / 3)))
    for i in range(3):
        for j in range(S2): fs.append((i * S2 + j, i * S2 + (j + 1) % S2, (i + 1) * S2 + (j + 1) % S2, (i + 1) * S2 + j))
    o = tulangi(mesh(f"HM_Lonceng_{s}", vs, fs, KAIN, col), f"forearm.{s}"); so = o.modifiers.new("Tebal", "SOLIDIFY"); so.thickness = .006
    for f in ("f1", "f2", "f3", "f4", "th"):                       # kuku panjang di ujung jari mie
        c = bn[f"{f}b.{s}"]; d = (c.tail_local - c.head_local).normalized(); tabung(f"HM_Kuku_{f}_{s}", [([c.tail_local - d * .008, c.tail_local + d * .03, c.tail_local + d * .066 + V((0, 0, -.006))], .0105, .0012)], KUKU, f"{f}b.{s}", sisi=8)
for o in col.objects:
    if o.type == "MESH" and o.name.startswith("HM_"): [setattr(q, "use_smooth", True) for q in o.data.polygons]
col.name = "CHR_HantuMie"; (ROOT / "assets/chr_hantu_mie").mkdir(exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "assets/chr_hantu_mie/CHR_HantuMie.blend"))
# ---------- pratinjau
s = bpy.context.scene
for o in list(D.objects):
    if o.type in ("CAMERA", "LIGHT"): D.objects.remove(o, do_unlink=True)
C = newcol("QA"); s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 480, 700, 100; s.eevee.taa_render_samples = 8
w = D.worlds.new("W"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value, w.node_tree.nodes["Background"].inputs[1].default_value = (.03, .05, .06, 1), 1.
lamp("a", "AREA", (-1.2, -1.8, 2), (0, 0, .9), 45, (.8, .95, 1), 1., C); lamp("b", "AREA", (.2, -.6, -.3), (0, 0, 1.1), 14, (.3, 1, .4), .5, C); lamp("c", "AREA", (1, 1.4, 1.8), (0, 0, 1), 60, (.6, .8, 1), .8, C)
cd = D.cameras.new("K"); cam = D.objects.new("K", cd); C.objects.link(cam); s.camera = cam; cd.lens = 60
for i, (t, j, az, mu) in enumerate((((0, 0, .72), 3.6, 0, .0), ((0, 0, .72), 3.6, 40, .6), ((0, 0, 1.15), 1.5, 0, 1.))):
    root["menganga"] = mu; root.update_tag(); a = math.radians(az); cam.location = V(t) + V((math.sin(a) * j, -math.cos(a) * j, .1)); cam.rotation_euler = (V(t) - cam.location).to_track_quat("-Z", "Y").to_euler()
    s.frame_set(5 + i); print('QA buka', mu, round(D.objects['HM_Mulut'].evaluated_get(bpy.context.evaluated_depsgraph_get()).data.shape_keys.key_blocks['Buka'].value if D.objects['HM_Mulut'].data.shape_keys else -1, 2)); s.render.filepath = str(ROOT / f"qa/hantu/{i}.png"); bpy.ops.render.render(write_still=True)
print("QA JADI")
