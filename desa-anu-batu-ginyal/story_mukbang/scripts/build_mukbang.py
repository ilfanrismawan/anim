"""Story 15 dtk: Abel Gehu mukbang power bank (turunan S12 Desa Anu). Satu adegan, 6 sudut kamera, dikunci ke ketukan waltz 168 BPM.
blender -b --factory-startup --python-exit-code 1 -P build_mukbang.py   -> ../scenes/mukbang.blend
Abel menghadap +Y; +X dunia = kiri layar. Semua waktu dalam KETUKAN (42 ketukan = 15,0 dtk)."""
import json
import pathlib
import sys
DI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(DI.parent.parent / "scripts"))
from shot_lib import *  # noqa: E402,F403
import shot_lib

Q = 60 / 168
rnd = random.Random(7)
B = 1.6                                   # skala power bank
A_, B_, C_, D_, E_, F_, G_, Z_ = 0, 6, 15, 21, 27, 30, 33, 42      # awal tiap sudut (ketukan)
WR = dict(pink=(.90, .22, .42), biru=(.10, .34, .85), kuning=(.95, .66, .06), hijau=(.12, .62, .30), ungu=(.42, .20, .78), oranye=(.95, .33, .05), hitam=(.03, .03, .04), tosca=(.06, .62, .62))


def s_(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


def trek(ks, b):
    """[(ketukan, nilai)] -> nilai halus."""
    if b <= ks[0][0]:
        return ks[0][1]
    for (a, u), (c, v) in zip(ks, ks[1:]):
        if b < c:
            return u + (v - u) * s_((b - a) / (c - a))
    return ks[-1][1]


def tampil(o, sel):
    """sel = [(ketukan, terlihat?)]; pakai hide_render supaya potongannya bersih."""
    for x in tree(o):
        if x.get("mati"):
            continue
        for b, v in sel:
            f = max(1, F(b * Q))
            x.hide_render = x.hide_viewport = not v
            x.keyframe_insert("hide_render", frame=f)
            x.keyframe_insert("hide_viewport", frame=f)


# ---------------------------------------------------------------- adegan
shot_lib.TM["shots"]["MUKBANG"] = (0, 15.)
new_scene("MUKBANG", "siang", 0, set_=False)
sc = bpy.context.scene
col = sc.collection
shot_lib.CHR["JULEK"] = "CHR_jule_kerudung"
TEMAN = dict(JULEK=((.47, -.27, 0), 192), ASEP=((-.47, -.27, 0), 168))
cast(ABEL=((0, -.2, 0), 180), **TEMAN)
netral("ABEL")
upd()
rig, root = O["ABEL_Rig"], O["ABEL_Root"]
hb = rig.pose.bones["head"]
Q0 = {n: rig.pose.bones[n].rotation_quaternion.copy() for n in ("head", "chest")}
MUL = (rig.matrix_world @ hb.matrix).inverted() @ V((.0, -.052, 1.392))

# mulut boleh menganga lebih lebar dari 1 supaya muat power bank
root.id_properties_ui("mouth_open").update(max=2., soft_max=2.)
for n in ("ABL_Mouth", "ABL_Teeth"):
    O[n].data.shape_keys.key_blocks["mouth_open"].slider_max = 2


def kunci_bentuk(names, key_, fn):
    out = []
    for n in names:
        o = O[n]
        if not o.data.shape_keys:
            o.shape_key_add(name="Basis", from_mix=False)
        k = o.shape_key_add(name=key_, from_mix=False)
        k.slider_max = 2
        for v, p in zip(o.data.shape_keys.key_blocks[0].data, k.data):
            p.co = v.co + fn(v.co)
        out.append(k)
    return out


def pipi(sg):
    c = V((sg * .086, -.100, 1.425))

    def f(p):
        w = math.exp(-((p - c).length / .062) ** 2) * min(1, max(0, (sg * p.x - .030) / .035))
        return V((sg * .046, -.034, 0)) * w
    return f


def perut(p):
    w = math.exp(-((p.x / .17) ** 2 + ((p.z - .965) / .125) ** 2)) * max(0, min(1, (.03 - p.y) / .12))
    return V((p.x * .30, -.150, 0)) * w


BENTUK = dict(pipi_L=kunci_bentuk(("ABL_Head", "ABL_Blush_L"), "pipi_L", pipi(1)), pipi_R=kunci_bentuk(("ABL_Head", "ABL_Blush_R"), "pipi_R", pipi(-1)),
              perut=kunci_bentuk(("ABL_Kaos", "ABL_KaosBawah", "ABL_BordirToge"), "perut", perut),
              rambut=kunci_bentuk(("ABL_Hair",), "rambut", lambda p: (p - V((0, .0, 1.53))) * .16))

# ---------------------------------------------------------------- meja
C.APPLY_BOX_SCALE = True
C.box("Meja", (0, .42, .86), (1.7, .76, .05), clay("KayuMeja", (.40, .21, .09), .5, 0), col, bevel=.012)


def daun():
    vs, fs, n, m = [], [], 48, 6
    for i in range(n + 1):
        u = i / n * 2 - 1
        h = .30 * (1 - abs(u) ** 5) ** .5 * (1 - .10 * (i % 6 == 0) * (abs(u) < .95))
        for j in range(m + 1):
            v = j / m * 2 - 1
            vs.append((u * .74, .39 + v * h, .8885 + .007 * abs(v) + .003 * math.sin(i * 1.9) * abs(v)))
    for i in range(n):
        for j in range(m):
            a = i * (m + 1) + j
            fs.append((a, a + m + 1, a + m + 2, a + 1))

    def f(nt, b):
        w = tex(nt, "ShaderNodeTexWave", 9, Distortion=.6, bands_direction="X")
        nt.links.new(ramp(nt, w.outputs[0], [(.2, (.045, .23, .035)), (.8, (.10, .38, .06))]), b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = .42
        bump(nt, b, w.outputs[0], .25, .004)
    mesh("DaunPisang", vs, fs, pmat("DaunPisang", f), col, smooth=True)
    C.capsule("TulangDaun", (0, .39, .890), (0, R(90), 0), .006, 1.44, clay("TulangDaun", (.42, .55, .16), .5, 0), None, col, 1, 10)


daun()
m, = props("PROP_Mangkok")
m.location, m.scale = (.0, .46, .892), (1.15,) * 3

# ---------------------------------------------------------------- power bank
append(r"D:\Anim\Assets\powerbank-boneka\powerbank_boneka.blend", ["PB_PowerBank"])
P0 = O["PB_Root"]
P0["warna"], P0["led"] = 0, 4
P0.update_tag()
upd()
BUANG = ("Kabel", "Pendar", "Tali", "Senter", "RigKabel", "PortDinding")


def cangkang(w):
    n = f"Shell_{w}"
    if n in bpy.data.materials:
        return bpy.data.materials[n]
    mt = bpy.data.materials["PB_Shell"].copy()
    mt.name = n
    for nd in mt.node_tree.nodes:
        if nd.type == "BSDF_PRINCIPLED":
            for lk in list(nd.inputs[0].links):
                mt.node_tree.links.remove(lk)
            nd.inputs[0].default_value = (*WR[w], 1)
    return mt


def isi(w):
    """Penampang gigitan: cangkang, sel perak, papan hijau, inti kuning menyala seperti lelehan keju."""
    def f(nt, b):
        tc, sp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ")
        ab, mu = nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMath")
        nt.links.new(tc.outputs["Object"], sp.inputs[0])
        nt.links.new(sp.outputs["Y"], ab.inputs[0])
        ab.operation, mu.operation = "ABSOLUTE", "MULTIPLY"
        nt.links.new(ab.outputs[0], mu.inputs[0])
        mu.inputs[1].default_value = 1 / .013
        r = ramp(nt, mu.outputs[0], [(0, (1, .62, .06)), (.30, (.05, .42, .16)), (.40, (.62, .64, .68)), (.70, (.20, .21, .24)), (.80, WR[w])])
        r.node.color_ramp.interpolation = "CONSTANT"
        nt.links.new(r, b.inputs["Base Color"])
        e = ramp(nt, mu.outputs[0], [(0, (1, .50, .04)), (.28, (0, 0, 0))])
        nt.links.new(e, b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = 1.1
        b.inputs["Roughness"].default_value = .45
        n = tex(nt, "ShaderNodeTexNoise", 420, Detail=3)
        bump(nt, b, n.outputs[0], .6, .002)
    return pmat(f"Isi_{w}", f)


def pb(name, w):
    q = dup(P0, name)
    q.animation_data_clear()
    q.scale = (B,) * 3
    for o in list(tree(q)):
        if o.type in ("LIGHT", "ARMATURE") or any(k in o.name for k in BUANG):
            o["mati"] = 1
            o.hide_render = o.hide_viewport = True
        for sl in getattr(o, "material_slots", ()):
            if sl.material and sl.material.name.startswith("PB_Shell"):
                sl.link = "OBJECT"
                sl.material = cangkang(w)
    return q


def gigitan(sg):
    """Bola-bola pemotong: bekas gigi bergerigi di sudut atas sisi sg."""
    c = V((sg * .034, 0, .083))
    return [(c + V((sg * -math.cos(a) * .0190, 0, -math.sin(a) * .0190)), .0098) for a in (R(-8), R(22), R(52), R(82), R(105))] + [(c, .022), (c + V((sg * .012, 0, .012)), .024)]


def tergigit(name, w, sisi):
    q = pb(name, w)
    bd = next(o for o in q.children_recursive if "PB_Body" in o.name)
    bm_ = bpy.data.meshes.new_from_object(bd.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bd.data = bm_
    bm_.materials.clear()
    bm_.materials.append(cangkang(w))
    for sl in bd.material_slots:
        sl.link = "DATA"
    bm_.materials[0] = cangkang(w)
    for sg in sisi:
        for c, r in gigitan(sg):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=18, radius=r, location=(0, 0, 0))
            k = bpy.context.object
            k.data.transform(Matrix.Diagonal((1, 3.2, 1, 1)))       # lonjong menembus tebalnya
            k.data.transform(Matrix.Translation(c))
            k.data.materials.append(isi(w))
            k.matrix_world = bd.matrix_world
            upd()
            md = bd.modifiers.new("Gigit", "BOOLEAN")
            md.operation, md.object, md.solver, md.material_mode = "DIFFERENCE", k, "EXACT", "TRANSFER"
            bpy.context.view_layer.objects.active = bd
            upd()
            hasil = bpy.data.meshes.new_from_object(bd.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            bd.modifiers.remove(md)
            bd.data = hasil
            bpy.data.objects.remove(k)
    print("GIGIT", name, len(bd.data.polygons), [x.name for x in bd.data.materials])
    assert len(bd.data.polygons) > 3000 and len(bd.data.materials) > 1
    for o in q.children_recursive:                                   # bagian kecil yang ikut termakan
        if any(k in o.name for k in ("BibirBaki", "PinTali", "PortMicro", "PortTypeC", "TombolPower")):
            o["mati"] = 1
            o.hide_render = o.hide_viewport = True
    return q


# ---------------------------------------------------------------- pose power bank
def mulut():
    upd()
    return rig.matrix_world @ hb.matrix @ MUL


def pegang(p, dist, tilt, roll, naik=0., maju=0.):
    """Matriks power bank seperti roti: sisi atas mengarah ke mulut, muka depan terlihat kamera; roll memilih sudut yang digigit."""
    a = R(tilt)
    z = V((0, -math.cos(a), math.sin(a)))
    y = -V((0, math.sin(a), math.cos(a)))
    x = y.cross(z)
    rot = Matrix((x, y, z)).transposed() @ Matrix.Rotation(R(roll), 3, "Y")
    sg = 1 if roll < 0 else -1
    q = V((sg * .034 * min(1, abs(roll) / 25), 0, .080)) * B
    return Matrix.LocRotScale(p - z * dist + V((0, maju, naik)) - rot @ q, rot, None)


def tumpuk(x, y, i, rz):
    return Matrix.LocRotScale(V((x, y, .893 + .0262 * B * (i + .5))), (Matrix.Rotation(R(rz), 3, "Z") @ Matrix.Rotation(R(-90), 3, "X")), None) @ Matrix.Translation((0, 0, -.041 * B))


def campur(m1, m2, k, busur=0.):
    a, qa, _ = m1.decompose()
    c, qc, _ = m2.decompose()
    return Matrix.LocRotScale(a.lerp(c, k) + V((0, .5 * busur, busur)) * math.sin(math.pi * k), qa.slerp(qc, k), None)


class Bank:
    def __init__(s, nama, ob, pose, sk=None):
        s.ob, s.pose, s.sk = ob, pose, sk        # ob: [(obj, dari, sampai)], pose: [(ketukan, fungsi(mulut) -> matriks)]
        s.nama = nama

    def di(s, b, p):
        ks = s.pose
        if b <= ks[0][0]:
            return ks[0][1](p)
        for (a, f), (c, g) in zip(ks, ks[1:]):
            if b < c:
                return campur(f(p), g(p), s_((b - a) / (c - a)), .05 if c - a > .8 and s.nama != "P1" else 0)
        return ks[-1][1](p)

    def genggam(s, b, p, sg):
        """Titik pegang di sisi dunia sg (+1 = tangan kanan Abel)."""
        M = s.di(b, p)
        pts = [M @ (V((k * .036, 0, .028)) * B) for k in (1, -1)]
        return max(pts, key=lambda v: v.x * sg)


H = lambda d, t=48, r=0., n=0., m=0.: (lambda p: pegang(p, d, t, r, n, m))
PM = lambda r: H(0, 104, r, -.075, .16)
T_ = lambda *a: (lambda p, M=tumpuk(*a): M)

p1a, p1b, p1c = pb("P1a", "pink"), tergigit("P1b", "pink", (1,)), tergigit("P1c", "pink", (1, -1))
SUDUT = -36
BANK = {}
BANK["P1"] = Bank("P1", [(p1a, 0, .72), (p1b, .72, 4.0), (p1c, 4.0, 7.12)],
                  [(0, H(.035, 46, SUDUT)), (.6, H(-.036, 46, SUDUT)), (.85, H(-.036, 46, SUDUT)), (1.5, PM(SUDUT * .5)), (2.5, PM(SUDUT * .2)), (3.4, H(.07, 50, -SUDUT, -.01)),
                   (3.9, H(-.036, 46, -SUDUT)), (4.15, H(-.036, 46, -SUDUT)), (4.8, PM(-SUDUT * .4)), (5.9, PM(0)), (6.6, H(.10, 50, 0, -.01)), (7.1, H(-.13, 40, 0))])
b2a, b2b = pb("B2a", "biru"), tergigit("B2b", "biru", (1,))
SX, SY = .335, .165
BANK["B2"] = Bank("B2", [(b2a, 0, 12.0), (b2b, 12.0, 15)],
                  [(9.9, T_(SX, SY, 4, 176)), (11.1, H(.09, 58, SUDUT * .5, -.03)), (11.5, H(.06, 48, SUDUT)), (11.9, H(-.036, 46, SUDUT)), (12.2, H(-.036, 46, SUDUT)), (12.9, PM(SUDUT * .5)), (15, PM(SUDUT * .2))])
KALAP = []
for k in range(5):
    sg, c = (1 if k % 2 == 0 else -1), D_ + 1 + k
    i = 3 - k // 2
    w = (("kuning", "hijau", "ungu", "oranye"), ("tosca", "pink", "kuning", "biru"))[k % 2][i]
    o = pb(f"K{k}", w)
    rz = 180 + (9, -12, 6, -8)[(i + k) % 4]
    KALAP.append((c, sg))
    BANK[f"K{k}"] = Bank(f"K{k}", [(o, 0, c + .16)], [(c - 1, T_(sg * SX + (.012 if i % 2 else -.012), SY, i, rz)), (c - .22, H(.045, 44, -sg * 18)), (c + .16, H(-.13, 36, -sg * 6))])
for i, sg, w in ((0, 1, 'kuning'), (0, -1, 'tosca'), (1, -1, 'pink')):
    pb(f'Sisa{sg}{i}', w).matrix_world = Matrix.LocRotScale(*tumpuk(sg * SX + (.012 if i % 2 else -.012), SY, i, 184).decompose()[:2], V((B,) * 3))
for j, (x, y, ws) in enumerate(((.30, .60, ("hitam", "oranye", "tosca", "pink")), (-.30, .60, ("ungu", "biru", "hijau", "kuning")), (.52, .42, ("biru", "ungu", "kuning")), (-.52, .42, ("oranye", "hitam", "pink")))):
    for i, wn in enumerate(ws):
        q = pb(f"L{j}{i}", wn)
        q.matrix_world = Matrix.LocRotScale(*tumpuk(x + (.012 if i % 2 else -.012), y, i, 180 + (9, -12, 6, -8)[(i + j) % 4]).decompose()[:2], V((B,) * 3))
        if j < 2:
            tampil(q, [(0, True), (E_, False)])
for o in tree(P0):
    o.hide_render = o.hide_viewport = True

# ---------------------------------------------------------------- kabel = mi
KAB = []
JAL = 60


def jalur(i, u, goyang=0.):
    """u: 0 ujung colokan (mangkuk) .. 1 mulut."""
    a = i * 1.7
    m0 = V((.012 * (i - 1.5), -.075, 1.392))
    dasar = V((.07 * math.cos(a), .46 + .05 * math.sin(a), 1.0))
    if u < .45:                                                      # gulungan di mangkuk
        k = u / .45
        g = V((.10 * math.cos(a + 7 * k), .46 + .10 * math.sin(a + 7 * k), .992 + .012 * i * k))
        e = V((.10 * math.cos(a + 7), .46 + .10 * math.sin(a + 7), .992 + .012 * i))
        return g
    k = (u - .45) / .55
    e = V((.10 * math.cos(a + 7), .46 + .10 * math.sin(a + 7), .992 + .012 * i))
    c1, c2 = e + V((0, -.05, .16)), m0 + V((.02 * (i - 1.5), .17, -.10))
    p = e * (1 - k) ** 3 + c1 * 3 * k * (1 - k) ** 2 + c2 * 3 * k * k * (1 - k) + m0 * k ** 3
    return p + V((.030 * math.sin(k * 9 + i * 2), .012 * math.cos(k * 8 + i), 0)) * goyang * math.sin(math.pi * k)


for i, wn in enumerate(("pink", "kuning", "tosca", "ungu")):
    cu = bpy.data.curves.new(f"Mi{i}", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", .0068, 4
    cu.bevel_factor_mapping_start = cu.bevel_factor_mapping_end = "RESOLUTION"
    sp = cu.splines.new("POLY")
    sp.points.add(JAL)
    for j, pt in enumerate(sp.points):
        pt.co = (*jalur(i, j / JAL), 1)
    sp.use_smooth = True
    cu.materials.append(clay(f"Mi_{wn}", tuple(min(1, x * 1.05 + .03) for x in WR[wn]), .35, 0))
    o = O.new(f"Mi{i}", cu)
    col.objects.link(o)
    o.shape_key_add(name="Basis")
    k = o.shape_key_add(name="goyang")
    k.slider_min, k.slider_max = -2, 2
    for j, pt in enumerate(k.data):
        pt.co = jalur(i, j / JAL, 1)
    e = C.empty(f"Colokan{i}", (0, 0, 0), None, col, .02)
    C.box(f"ColGagang{i}", (0, 0, .012), (.020, .012, .030), clay(f"Mi_{wn}", (1, 1, 1)), col, e, bevel=.003)
    lg = C.make_glossy_mat("LogamCol", (.75, .75, .78), .2)
    lg.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1
    C.box(f"ColLogam{i}", (0, 0, .036), (.015, .007, .020), lg, col, e, bevel=.001)
    KAB.append((o, cu, k, e))
for i, wn in enumerate(("pink", "kuning", "tosca", "ungu", "pink", "tosca", "kuning")):
    pt = [V((.0, .46, .990 + .004 * i)) + V((math.cos(i * 1.1 + 11 * k / 60), math.sin(i * 1.1 + 11 * k / 60), 0)) * (.035 + .013 * i + .018 * math.sin(k * .35 + i)) + V((0, 0, .006 * math.sin(k * .5 + i * 2))) for k in range(61)]
    o = kabel(f"MiDiam{i}", pt, .0068)
    o.data.materials.clear()
    o.data.materials.append(bpy.data.materials.get(f"Mi_{wn}"))
    tampil(o, [(0, True), (C_ + 3.4 if i > 3 else C_, False)])
tampil(m, [(0, True), (E_, False)])
SRUP = [(16.0, 17.6), (16.6, 18.4), (17.3, 19.2), (18.0, 20.0)]      # mulai, colokan masuk mulut

# ---------------------------------------------------------------- gerak tokoh: tiap 2 frame
GIGIT = [.6, 3.9, 11.9]
TELAN = [(7.0, 1.)] + [(c, 1.) for c, _ in KALAP]
MENGANGA = [(0, 1.45), (.45, 1.5), (.72, .55), (1.0, .05), (3.2, .05), (3.7, 1.5), (4.0, .55), (4.3, .05), (6.2, .05), (6.7, 1.7), (7.05, 1.4), (7.3, .0), (11.3, .05), (11.75, 1.5), (12.05, .55), (12.35, .05),
            (14.9, .05), (15.0, .45), (20.0, .45), (20.25, .0), (21.3, .05)]
for c, _ in KALAP:
    MENGANGA += [(c - .35, 1.6), (c + .02, 1.5), (c + .28, .15)]
MENGANGA += [(26.6, .05), (27, .0), (30.4, .0), (30.7, .1), (30.95, 1.5), (32.0, 1.3), (32.4, .1), (33, .0), (33.8, .1), (34.1, .8), (34.8, .3), (35.0, .9), (35.8, .25), (37.5, .25), (39, 0), (42, .12)]
KUNYAH = [(1.0, 3.2), (4.3, 6.2), (7.3, 8.8), (12.35, 14.9), (26.3, 27.0)]
PIPI = [(0, .15), (.7, .15), (1.0, .9), (3.2, .5), (4.0, .5), (4.3, 1.15), (6.5, .9), (7.0, .9), (7.3, 1.35), (8.6, 1.2), (9.1, 0), (12.0, 0), (12.3, 1.0), (15, .7), (15.01, .15), (16.5, .5), (20.1, 1.0), (21, .8)] + \
       [(D_ + 1 + k + .2, .85 + .07 * k) for k in range(5)] + [(27, 1.25), (27.01, 1.1), (28.2, 0), (30.2, 0), (30.8, .55), (31.0, .1), (42, 0)]
PERUT = [(0, 0), (9, .0), (9.4, .15), (21, .25), (26, .7), (27.5, .75), (28.0, 1.0), (36.5, 1.0), (39, .8), (42, .75)]
KEPALA = [(0, 4), (.6, 9), (.9, 12), (1.4, 0), (3.2, 2), (3.9, 10), (4.3, 0), (6.4, -4), (7.0, -10), (7.5, 2), (8.8, -7), (9.3, 6), (10, 9), (11.2, 2), (11.9, 10), (12.4, 0), (14.9, 2), (15, 10), (18, 7), (20.1, -6), (21, 6), (26.9, 2),
          (27, 10), (29.9, 10), (30, 2), (30.5, 5), (30.95, -9), (32.0, -6), (32.6, 0), (33, 12), (34.6, 14), (35.6, 2), (37.5, 0), (39, 6), (40.2, 16), (40.7, 9), (42, 24)]
YAW = [(0, 0), (9, 0), (9.9, -20), (10.6, -8), (11.4, 0), (21, 0), (30, 0), (31, 4), (32, 0), (35.6, 0), (36.1, -16), (36.8, -14), (37.3, 14), (38.0, 12), (38.6, 0), (42, 3)]
LIHAT = [(0, -.2), (1.2, -.7), (2.4, .1), (6.3, -.4), (7.4, .2), (9.4, -.9), (11.3, -.6), (12.4, .1), (15, -.8), (20, -.7), (20.3, .2), (21, -.8), (26.9, 0), (27, -1), (30, -.1), (31, .3), (32.4, .1), (33, -1), (35, -1), (35.8, -.1), (38.4, 0), (38.9, -1), (39.8, -1), (40.3, 0), (42, -.2)]
KEDIP = [2.1, 5.2, 8.95, 13.6, 20.35, 35.5, 38.4]
ALIS = [(0, .7), (1.2, .1), (2, .4), (3.7, .8), (4.4, .1), (6.8, 1), (7.4, .1), (9.2, .7), (11.8, 1), (12.6, .1), (15, .2), (20.1, .2), (20.3, 1), (21, .6), (27, 1), (30, .2), (30.6, .1), (31, 1), (33, 1), (35.5, 1), (36.5, .4), (38.7, .9), (40, 0), (42, 0)]
SENYUM = [(0, .2), (1.2, .6), (3.7, .2), (4.5, .7), (6.8, 0), (9.2, .9), (11.8, .2), (13, .8), (15, .0), (20.1, .0), (20.4, .9), (21, .2), (27, .1), (30, .5), (30.4, .1), (32.2, .1), (32.6, .8), (33, .3), (35.6, .2), (36.3, 1), (38.2, .9), (39.0, .1), (42, 0)]

ISTIRAHAT = {1: V((.27, .10, .935)), -1: V((-.27, .10, .935))}
MANGKUK = {1: V((.20, .30, .97)), -1: V((-.20, .30, .97))}
PERUT_T = {1: V((.262, .06, .985)), -1: V((-.262, .06, .985))}
# (ketukan, jenis, data)
TGN = {1: [(0, "g", "P1"), (6.9, "g", "P1"), (8.2, "t", ISTIRAHAT[1]), (9.0, "t", ISTIRAHAT[1]), (9.9, "g", "B2"), (14.98, "g", "B2"), (15, "t", MANGKUK[1]), (20.98, "t", MANGKUK[1]), (21, "g", "K0")],
       -1: [(0, "g", "P1"), (6.9, "g", "P1"), (8.2, "t", ISTIRAHAT[-1]), (10.0, "t", ISTIRAHAT[-1]), (11.2, "g", "B2"), (14.98, "g", "B2"), (15, "t", MANGKUK[-1]), (20.98, "t", MANGKUK[-1]), (21, "t", ISTIRAHAT[-1])]}
for k, (c, sg) in enumerate(KALAP):
    TGN[sg] += [(max(c - 1, 21.02 if sg > 0 else 0), "g", f"K{k}"), (c, "g", f"K{k}")]
for sg in (1, -1):
    TGN[sg] += [(26.98, "t", ISTIRAHAT[sg]), (27, "t", PERUT_T[sg]), (29.98, "t", PERUT_T[sg]), (30, "t", ISTIRAHAT[sg]), (42.2, "t", ISTIRAHAT[sg])]


def tangan(sg, b, p):
    """-> (pergelangan dunia, arah telapak dunia)"""
    def nilai(j, d):
        if j == "g":
            g = BANK[d].genggam(b, p, sg)
            return g + V((sg * .030, .004, -.066)), V((-sg * .18, .12, 1))
        if d is PERUT_T[sg]:
            return d + V((0, 0, .012 * math.sin(b * math.pi))), V((-sg * .75, .45, -.15))
        return d, V((-sg * .15, 1, -.12))
    ks = TGN[sg]
    i = max(j for j in range(len(ks)) if ks[j][0] <= b + 1e-6)
    a = nilai(*ks[i][1:])
    if i + 1 == len(ks):
        return a
    c = nilai(*ks[i + 1][1:])
    k = s_((b - ks[i][0]) / max(1e-6, ks[i + 1][0] - ks[i][0]))
    return a[0].lerp(c[0], k), a[1].lerp(c[1], k)


wa = lambda v: V((-v.x, -v.y, v.z))               # dunia -> ruang armature (root diputar 180)
for k, (o, a, z) in ((n, x) for bk in BANK.values() for n, x in enumerate(bk.ob)):
    o.rotation_mode = "QUATERNION"

fr = sorted(set(range(1, 901, 2)) | {900} | {F(x * Q) + d for x in (B_, C_, D_, E_, F_, G_) for d in (-1, 0)})
qlama = {}
for f in fr:
    b = min(42., (f - 1) / 60 / Q)
    # setelah pembulatan frame, potongan harus jatuh di sisi yang benar
    for x in (B_, C_, D_, E_, F_, G_):
        if f == F(x * Q):
            b = x + .001
        if f == F(x * Q) - 1:
            b = min(b, x - .021)
    ku = next(((a, z) for a, z in KUNYAH if a <= b <= z), None)
    ayun = math.sin((b - ku[0]) * 2 * math.pi * 1.5) if ku else 0
    selip = min(1, (b - ku[0]) * 3, (ku[1] - b) * 3) if ku else 0
    kepala = trek(KEPALA, b) + 1.4 * ayun * selip + .5 * math.sin(b * .9)
    for n, x, y, z in (("chest", trek(KEPALA, b) * .22, 0, 0), ("head", kepala, 0, trek(YAW, b) + 2.0 * math.sin((b - (ku[0] if ku else 0)) * math.pi * 1.5) * selip)):
        rig.pose.bones[n].rotation_quaternion = Q0[n]
        turn("ABEL", n, x=x, z=z)
        rig.pose.bones[n].keyframe_insert("rotation_quaternion", frame=f)
    p = mulut()
    for bk in BANK.values():
        a0, z0 = bk.pose[0][0], bk.ob[-1][2]
        if a0 - .4 <= b <= z0 + .4 or f == 1:
            M = bk.di(b, p)
            lo, q, _ = M.decompose()
            masuk = 0
            if bk.nama == "P1" and b > 6.6:
                masuk = s_((b - 6.65) / .45)
            if bk.nama[0] == "K":
                masuk = s_((b - (bk.ob[0][2] - .42)) / .42)
            for o, _, _ in bk.ob:
                o.location, o.rotation_quaternion = lo, q
                o.scale = V((B * (1 - .45 * masuk), B * (1 - .2 * masuk), B))
                for c in ("location", "rotation_quaternion", "scale"):
                    o.keyframe_insert(c, frame=f)
    for s, sg in (("R", 1), ("L", -1)):
        tg, ar = tangan(sg, b, p)
        ik("ABEL", s, tg, (-sg * .75, .25, -.75), wa(ar))
        for n in ("upperarm", "forearm", "hand"):
            pb_ = rig.pose.bones[f"{n}.{s}"]
            q = pb_.rotation_quaternion.copy()
            if pb_.name in qlama and q.dot(qlama[pb_.name]) < 0:
                q.negate()
                pb_.rotation_quaternion = q
            qlama[pb_.name] = q
            pb_.keyframe_insert("rotation_quaternion", frame=f)
    mb = trek(sorted(MENGANGA), b) + (.16 * (1 + ayun) * selip)
    if 16 <= b < 20.1:
        mb += .07 * math.sin(b * 14)
    if 30.95 < b < 32.0:
        mb += .16 * math.sin(b * 30)
    kd = max([0] + [.74 - .74 * abs(b - x) / .28 for x in KEDIP if abs(b - x) < .28])
    kd = max(kd, trek([(30, .1), (30.5, .55), (30.85, .8), (30.95, 0), (38.8, 0), (39.6, .62), (40.3, .5), (41.2, .74), (42, .78)], b) if b >= 30 else 0, .32 * selip, .25 if 15 <= b < 20 else 0)
    prop("ABEL", mouth_open=mb, smile=trek(SENYUM, b), brow_up=trek(ALIS, b), look_y=trek(LIHAT, b), look_x=trek([(0, 0), (9.2, 0), (9.6, -.7), (10.6, -.4), (11.3, 0), (42, 0)], b), blink=min(1, kd), t=(f - 1) / 60)
    g = trek(PIPI, b)
    for n, v in (("pipi_L", g * (1 + .22 * ayun * selip)), ("pipi_R", g * (1 - .22 * ayun * selip)), ("perut", trek(PERUT, b) + (-.05 * abs(math.sin((b - 29) * 2 * math.pi)) if 28.5 < b < 30 else 0)),
                 ("rambut", 0 if b < 30.9 else trek([(30.9, 0), (31.05, 1), (32.0, .8), (32.6, 0)], b) + .12 * math.sin(b * 25) * (31 < b < 32))):
        for k in BENTUK[n]:
            k.value = v
            k.keyframe_insert("value", frame=f)
    if C_ - .1 <= b <= D_ + .1:
        for i, (o, cu, k, e) in enumerate(KAB):
            a, z = SRUP[i]
            u = max(0, min(1, ((b - a) / (z - a)) ** 1.35 if b > a else 0))
            gy = math.sin(b * 7 + i * 1.8) * (.5 + 1.0 * u)
            k.value = gy
            k.keyframe_insert("value", frame=f)
            cu.bevel_factor_start = min(u, .999)
            cu.keyframe_insert("bevel_factor_start", frame=f)
            p0, p2 = (jalur(i, min(1, u + d), gy) for d in (0, .02))
            arah = (p0 - p2).normalized() if (p0 - p2).length > 1e-5 else V((0, 1, -.3)).normalized()
            e.location, e.rotation_mode = p0, "QUATERNION"
            e.rotation_quaternion = arah.to_track_quat("Z", "Y")
            e.keyframe_insert("location", frame=f)
            e.keyframe_insert("rotation_quaternion", frame=f)
for idb in (rig, root, *(o for bk in BANK.values() for o, _, _ in bk.ob), *(e for *_, e in KAB)):
    interp_all(idb, "LINEAR")
for bk in BANK.values():
    for o, a, z in bk.ob:
        tampil(o, ([(0, False)] if a > 0 else []) + [(a, True), (z, False)])
for i, (o, cu, k, e) in enumerate(KAB):
    interp_all(cu, "LINEAR")
    tampil(o, [(0, False), (C_, True), (SRUP[i][1], False)])
    tampil(e, [(0, False), (C_, True), (SRUP[i][1], False)])

# ---------------------------------------------------------------- remah, percikan, LED perut, sendawa
MR = [clay(f"Remah_{w}", WR[w], .5, 0) for w in ("pink", "biru", "kuning")] + [C.make_glossy_mat("RemahPerak", (.7, .7, .74), .3), clay("RemahHijau", (.05, .42, .16), .5, 0)]
API = emit("Api", (1, .62, .12), 14)


def semburan(t, n, warna, kuat=1., asal=None):
    p = V((0, .0, 1.375)) if asal is None else asal
    for i in range(n):
        api = i % 4 == 0
        r = rnd.uniform(.004, .0085) * (.6 if api else 1)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=r)
        o = bpy.context.object
        o.name = "Remah"
        o.scale = (1, rnd.uniform(.5, .9), rnd.uniform(.5, 1))
        o.data.materials.append(API if api else rnd.choice([MR[warna], MR[warna], *MR[3:]]))
        v = V((rnd.uniform(-.75, .75), rnd.uniform(.15, .8), rnd.uniform(.1, 1.0))) * kuat
        hd = rnd.uniform(.35, .6)
        for k in range(7):
            u = hd * k / 6
            key(o, "location", t + u, p + v * u + V((0, 0, -4.2 * u * u)))
            key(o, "rotation_euler", t + u, (u * 14, u * 9, u * 5))
        interp_all(o, "LINEAR")
        tampil(o, [(0, False), (t / Q, True), ((t + hd) / Q, False)] if t > .05 else [(t / Q, True), ((t + hd) / Q, False)])


def kilat(n, loc, colr, e, ts):
    l = light(n, "POINT", loc, None, 0, colr, .03)
    l.data.energy = 0
    l.data.specular_factor = 0
    l.data.use_shadow = False
    l.data.keyframe_insert("energy", frame=1)
    for t, v in ts:
        l.data.energy = e * v
        l.data.keyframe_insert("energy", frame=max(1, F(t)))
    interp_all(l.data, "LINEAR")
    return l


for x, w in ((.62, 0), (3.92, 0), (7.02, 0), (11.92, 1)):
    semburan(x * Q, 16, w)
for k, (c, sg) in enumerate(KALAP):
    semburan(c * Q, 9, (2, 1, 0)[k % 3], 1.15)
hit = [x * Q for x in (.62, 3.92, 7.02, 11.92, *(c for c, _ in KALAP))]
kilat("PercikMulut", (0, .10, 1.39), (1, .62, .2), 3.2, [y for t in hit for y in ((t - .03, 0), (t, 1), (t + .05, .3), (t + .08, .8), (t + .16, 0))])
sisa = C.empty("Sisa", (0, 0, 0), None, col, .02)          # remah berserakan di daun, makin banyak
for i in range(46):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=rnd.uniform(.004, .009), location=(rnd.uniform(-.24, .24), rnd.uniform(.13, .32), .897), rotation=(rnd.random() * 6,) * 3)
    o = bpy.context.object
    o.name, o.scale.z = "RemahMeja", .6
    o.data.materials.append(rnd.choice(MR))
    tampil(o, [(0, False), ((B_ if i < 12 else D_ + 1 + (i - 12) * .16), True)])

ISI = [27.6, 28.1, 28.6, 29.1]
HABIS = [38.7, 38.7, 37.8, 36.9]       # LED mati satu-satu selama dicolok; LED terakhir jadi merah berkedip
merah = emit('LEDMerah', (1, .02, .02), 2.2)
putih = clay("KotakLED", (.16, .11, .05), .6, 0)
hijau = emit("LEDNyala", (.02, 1, .16), 2.2)
dg = bpy.context.evaluated_depsgraph_get()
sc.frame_set(F(36 * Q))
upd()
dg = bpy.context.evaluated_depsgraph_get()
ka = O["ABL_Kaos"].evaluated_get(dg)
inv = ka.matrix_world.inverted()
for i in range(4):
    x = .078 - .052 * i
    ok, lo, no, _ = ka.ray_cast(inv @ V((x, 1, 1.0)), (inv.to_3x3() @ V((0, -1, 0))).normalized())
    assert ok
    w, nn = ka.matrix_world @ lo, (ka.matrix_world.to_3x3() @ no).normalized()
    for nm, mt, sel, rad, maju in (("Mati", putih, [(0, False), (E_, True), (ISI[i], False), (HABIS[i], True)], .0165, .007), ("Nyala", hijau, [(0, False), (ISI[i], True), (HABIS[i], False)], .0175, .009), *((("Merah", merah, [(0, False)] + [(38.7 + .4 * j, j % 2 == 0) for j in range(9)], .0175, .009),) if i == 0 else ())):
        o = C.capsule(f"LED{nm}{i}", w + nn * maju, (0, 0, 0), rad, .040, mt, None, col, 1, 16)
        o.rotation_euler = (0, 0, math.atan2(-nn.x, nn.y))
        o.scale.y *= .3
        tampil(o, sel)
kilat("PendarPerut", (0, .36, 1.0), (.25, 1, .45), 4, [(27.55 * Q, 0)] + [y for i in range(4) for y in ((ISI[i] * Q, .4 + .35 * i), ((ISI[i] + .3) * Q, .15 + .15 * i))] + [(29.9 * Q, .6), (30 * Q, 0)])

# ---------------------------------------------------------------- penutup: teman-teman ngecas di puser (mengacu S13)
ok, lo, no, _ = ka.ray_cast(inv @ V((0, 1, .925)), (inv.to_3x3() @ V((0, -1, 0))).normalized())
assert ok
PUS, NP = ka.matrix_world @ lo, (ka.matrix_world.to_3x3() @ no).normalized()
C.sphere("PuserPendar", PUS, (.052, .012, .052), emit("PuserPendar", (1, .10, .38), 1.6, .55), None, col, 1)
C.sphere("PuserInti", PUS + NP * .004, (.022, .010, .022), emit("PuserInti", (1, .40, .62), 5), None, col, 1)
for n in ("PuserPendar", "PuserInti"):
    O[n].rotation_euler = NP.to_track_quat("Y", "Z").to_euler()
    tampil(O[n], [(0, False), (G_, True)])
COLOK = dict(JULEK=33.9, ASEP=34.9)
kilat("PuserLampu", PUS + NP * .16, (1, .22, .5), 2.2, [(32.95 * Q, 0), (G_ * Q, .5), (33.88 * Q, .5), (33.92 * Q, 2.2), (34.3 * Q, .7), (34.88 * Q, .7), (34.92 * Q, 2.2), (35.3 * Q, .8), (36.9 * Q, .8), (42 * Q, .2)])
hp, = props("PROP_HP")
HPS = dict(JULEK=hp, ASEP=dup(hp, "HP_ASEP"))
for P, sx in (("JULEK", 1), ("ASEP", -1)):
    q = HPS[P]
    q.scale = (1.15,) * 3
    q.location = (sx * .345, .19, 1.215)
    face_to(q, V((sx * .05, 2.2, 1.25)))
    clay_pose(P, "idle", 0, Head=(R(10), 0, R(sx * 12)))
    clay_pose(P, "idle", 36.6 * Q, Head=(R(10), 0, R(sx * 12)))
    clay_pose(P, "idle", 37.0 * Q, Head=(R(2), R(sx * 5), R(sx * 4)))
    sd = "R" if P == "ASEP" else "L"                      # tangan sebelah dalam
    reach(P, sd, q.location + V((sx * .015, -.035, -.055)), ((-70, 0, 0), -55), 0)
    print("REACH", P, (wpos(f"{P}_Hand_{sd}") - q.location).length)
    expr(P, "kaget", 0)
    expr(P, "ketawa", (COLOK[P] + 1.3) * Q)
    penuh = COLOK[P] + 1.3
    layar(q, "Lowbat", 0)
    layar(q, "Penuh", penuh * Q)
    kilat(f"LayarHP_{P}", q.location + V((0, .10, .05)), (.35, 1, .5), .9, [(penuh * Q - .02, 0), (penuh * Q, 1.6), ((penuh + .5) * Q, .7), (15, .7)])
    bw, n = q.location + V((0, .002, -.098)), 48
    e_, c1, c2 = PUS + NP * .030, PUS + NP * .20 + V((sx * .05, 0, -.06)), bw + V((-sx * .02, .05, -.20))
    cu = bpy.data.curves.new(f"KabelPuser_{P}", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", .0062, 4
    sp = cu.splines.new("POLY")
    sp.points.add(n)
    pt = [e_ * (1 - k) ** 3 + c1 * 3 * k * (1 - k) ** 2 + c2 * 3 * k * k * (1 - k) + bw * k ** 3 for k in (j / n for j in range(n + 1))]
    pt = [V((v.x, v.y, max(v.z, .906 + .010 * (1 if v.y > .1 else 0)))) for v in pt]
    for a, v in zip(sp.points, pt):
        a.co = (*v, 1)
    sp.use_smooth = True
    cu.materials.append(clay(f"KabelP_{P}", dict(JULEK=(.95, .30, .52), ASEP=(.10, .45, .95))[P], .35, 0))
    o = O.new(f"KabelPuser_{P}", cu)
    col.objects.link(o)
    o.shape_key_add(name="Basis")
    k = o.shape_key_add(name="cabut")
    ge = NP * .16 + V((sx * .10, 0, -.01))
    for j, a in enumerate(k.data):
        a.co = pt[j] + ge * (1 - j / n) ** 2
    e = C.empty(f"Colok_{P}", e_, None, col, .02)
    e.rotation_euler = (-NP).to_track_quat("Z", "Y").to_euler()
    C.capsule(f"ColokBadan_{P}", (0, 0, .002), (0, 0, 0), .0115, .026, clay(f"KabelP_{P}", (1, 1, 1)), e, col, 1, 16)
    C.box(f"ColokLogam_{P}", (0, 0, .024), (.014, .007, .016), O["ColLogam0"].data.materials[0], col, e, bevel=.001)
    t = COLOK[P]
    for b, v in ((t - .9, 1.), (t - .35, .75), (t, -.05), (t + .15, .03), (t + .3, 0)):
        k.value = v
        k.keyframe_insert("value", frame=F(b * Q))
        key(e, "location", b * Q, e_ + ge * v)
    tampil(o, [(0, False), (G_, True)])
    tampil(e, [(0, False), (G_, True)])
    tampil_hp = V(q.location)
    r = O[f"{P}_Root"]
    for x in (r, q):                                          # menunggu di bawah tanah sampai penutup
        key(x, "location", 0, V(x.location) - V((0, 0, 40)), interp="CONSTANT")
        key(x, "location", G_ * Q, V(x.location) + V((0, 0, 40)))
    if P == "ASEP" or True:                                   # joget kecil karena baterai penuh
        z0 = V(r.location)
        for j in range(12):
            key(r, "location", (penuh + .2 + j * .5) * Q, z0 + V((0, 0, .010 * (j % 2))))

SAMBAR = emit("Sambar", (.10, .55, 1), 6)
for v in range(6):                                  # sendawa listrik: kilat kecil zigzag bergantian
    cu = bpy.data.curves.new(f"Sambar{v}", "CURVE")
    cu.dimensions, cu.bevel_depth = "3D", .0022
    for s in range(4):
        a = rnd.uniform(-1.2, 1.2) + (0 if s % 2 else math.pi)
        dr, n = V((math.sin(a) * .8, .75, math.cos(a) * .55)).normalized(), 7
        sp = cu.splines.new("POLY")
        sp.points.add(n)
        pj = rnd.uniform(.12, .23)
        for j, pt in enumerate(sp.points):
            q = V((0, -.03, 1.40)) + dr * pj * j / n + V([rnd.uniform(-.016, .016) for _ in range(3)]) * (0 < j)
            pt.co, pt.radius = (*q, 1), 1 - .8 * j / n
    cu.materials.append(SAMBAR)
    o = O.new(f"Sambar{v}", cu)
    col.objects.link(o)
    sel, b = [(0, False)], 31.0 + v * .11
    while b < 31.95:
        sel += [(b, True), (b + .11, False)]
        b += .33 + .33 * (v % 2)
    tampil(o, sel)
kilat("CahayaSendawa", (0, .16, 1.40), (.35, .75, 1), 9, [(30.95 * Q, 0)] + [((31 + .12 * i) * Q, 1 if i % 2 == 0 else .35) for i in range(8)] + [(32.1 * Q, 0)])
# ---------------------------------------------------------------- latar + cahaya + kamera
append(ASET / "SET_DesaAnu.blend", ["SET_DesaAnu"])
for o in O:
    if "preset" in o:
        o.hide_render = o.hide_viewport = o["preset"] != "siang"
light("Key", "AREA", (1.3, 1.9, 2.2), (0, .1, 1.25), 74, (1, .90, .76), .8)
light("Isi", "AREA", (-1.6, 1.5, 1.4), (0, .1, 1.2), 24, (.78, .87, 1), 1)
light("Rim", "AREA", (-.9, -1.3, 2.2), (0, -.2, 1.45), 60, (1, .82, .58), .5)

kep = V((0, -.18, 1.50))
mu = V((0, -.05, 1.40))
q_ = lambda b: b * Q
SUDUTK = [
    (A_, [(0, (.10, 1.18, 1.42), kep, (.5, .665), 55), (q_(5.9), (.05, 1.04, 1.41), kep, (.5, .665), 55)], mu, 5),
    (B_, [(q_(6), (.72, 1.62, 1.62), kep, (.52, .70), 42), (q_(14.9), (.50, 1.44, 1.56), kep, (.52, .69), 42)], mu, 6.3),
    (C_, [(q_(15), (-.46, 1.62, 1.50), mu, (.52, .655), 46), (q_(20.9), (-.36, 1.42, 1.46), mu, (.52, .650), 46)], mu, 6.3),
    (D_, [(q_(21), (.0, 1.72, 1.92), kep, (.5, .70), 38), (q_(26.9), (.0, 1.40, 1.80), kep, (.5, .68), 38)], mu, 7),
    (E_, [(q_(27), (.52, 1.22, 1.16), V((0, .06, 1.0)), (.5, .52), 50), (q_(29.9), (.40, 1.08, 1.14), V((0, .06, 1.0)), (.5, .52), 50)], V((0, .09, 1.0)), 5),
    (F_, [(q_(30), (-.16, 1.06, 1.38), kep, (.5, .655), 56), (q_(32.9), (-.08, .98, 1.38), kep, (.5, .655), 56)], mu, 5),
    (G_, [(q_(33), (.10, .92, 1.08), V((0, .08, .975)), (.5, .55), 50), (q_(34.7), (.09, .90, 1.08), V((0, .08, .975)), (.5, .55), 50), (q_(36.3), (.03, 2.22, 1.42), V((0, -.05, 1.30)), (.5, .59), 41), (q_(42), (.0, 2.10, 1.40), V((0, -.05, 1.30)), (.5, .59), 41)], V((0, .06, 1.1)), 9),
]
for b, ks, dof, fs in SUDUTK:
    co = cam(ks, dof, fs)
    co.name = f"CAM_{b:02d}"
    sc.timeline_markers.new(f"K{b}", frame=F(b * Q)).camera = co
# samakan tanda quaternion dulu, kalau tidak benda berputar penuh di antara dua key
import sys
sys.path.insert(0, str(DI))
from lurus_quat import luruskan
luruskan()
# lompatan pose di potongan jatuh DI ANTARA dua frame supaya motion blur tidak mengolesnya
for ac in bpy.data.actions:
    for ly in ac.layers:
        for st in ly.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    if fc.data_path.startswith("hide"):
                        continue
                    ks = sorted(fc.keyframe_points, key=lambda k: k.co.x)
                    for i, kp in enumerate(ks):
                        if i and any(abs(kp.co.x - F(x * Q)) < .01 for x in (B_, C_, D_, E_, F_, G_)):
                            kp.co.x -= .45
                            ks[i - 1].interpolation = "CONSTANT"
                    fc.update()
sc.camera = O["CAM_00"]
sc.frame_start, sc.frame_end = 1, 900
sc.frame_set(1)
json.dump(dict(Q=Q, gigit=[.62, 3.92, 11.92], telan=7.02, kalap=[c for c, _ in KALAP], srup=SRUP, led=ISI, habis=[36.9, 37.8, 38.7], colok=COLOK, sendawa=30.95, potong=[A_, B_, C_, D_, E_, F_, G_, Z_]), open(DI / "kejadian.json", "w"))
save(DI.parent / "scenes" / "mukbang.blend")
