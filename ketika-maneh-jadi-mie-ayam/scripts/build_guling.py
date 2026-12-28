"""Guling ngambek yang dipakai jadi sikat WC oleh grup chat keluarga -> assets/guling/CHR_Guling.blend

blender -b --factory-startup -P scripts/build_guling.py
Kontrol ada di custom property GULING_Root."""
import random
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import noise
from mathutils.bvhtree import BVHTree
import char_lib as LB

LB.setup("CHR_Guling", "GULING_Root", "guling", dict(
    blink=(.28, 0., "kelopak: 0 melotot, 1 tertutup"), mouth_open=(0., 0., "mulut terbuka"), smile=(0., 0., "senyum"),
    frown=(.9, 0., "mulut melengkung turun"), marah=(.8, 0., "alis menukik"), lesu=(0., 0., "alis turun ke luar"),
    manyun=(.8, 0., "pipi menggembung merah"), urat=(0., 0., "tanda kesal di dahi"),
    look_x=(0., -1., "lirikan"), look_y=(0., -1., "lirikan"),
    hadap=(1., 0., "0 membelakangi kamera (terlihat seperti sikat biasa), 1 menghadap kamera"),
    lipat_tangan=(1., 0., "0 tangan turun, 1 bersedekap"), gosok=(0., 0., "menyikat memutar: 0 ke 1 = 6 putaran"),
    angkat=(0., 0., "0 ujungnya di dalam WC, 1 terangkat keluar"), basah=(.7, 0., "kain bagian bawah basah"),
    chat=(1., 0., "0 balon chat di luar frame, 1 memegangi guling"), busa=(.8, 0., "busa sabun"), bersih=(0., 0., "0 berkerak, 1 bersih"),
    kinclong=(0., 0., "bintang kilau"), siram=(0., 0., "air jadi corong terbuka untuk kamera"), siram_fase=(0., 0., "putaran air: 0 ke 1 = 3 putaran")))
from char_lib import *
from face_lib import *

random.seed(43)

# ================================================================ material
def bergambar(n, f, rough=.8, bump=.0, **k):
    m = mat(n, (255, 255, 255), rough, bump=bump, **k)
    t, u = img_node(m, f)
    t.extension = "REPEAT"
    m.node_tree.links.new(t.outputs[0], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    return m, t, u


KAIN, _, _ = bergambar("MAT_Guling_Lurik", "lurik.png", .9, .16, scale=120)
nt = KAIN.node_tree                      # bagian bawah basah: lebih gelap dan mengilap
at, ml, mx = (nt.nodes.new("ShaderNode" + q) for q in ("Attribute", "Math", "Mix"))
at.attribute_name = "bawah"
ml.operation = "MULTIPLY"
drive(ml.inputs[1], "default_value", "basah", (0, .72))
mx.data_type = "RGBA"
mx.blend_type = "MULTIPLY"
mx.inputs[7].default_value = srgb((120, 150, 176))
b = nt.nodes["Principled BSDF"].inputs
nt.links.new(at.outputs["Fac"], ml.inputs[0])
nt.links.new(ml.outputs[0], mx.inputs[0])
nt.links.new(b["Base Color"].links[0].from_socket, mx.inputs[6])
nt.links.new(mx.outputs[2], b["Base Color"])
PITA = mat("MAT_Guling_Pita", (206, 70, 74), .8, bump=.1, scale=110)
LENGAN = mat("MAT_Guling_Lengan", (246, 238, 220), .9, bump=.16, scale=120)
TAMBAL = mat("MAT_Guling_Tambalan", (236, 176, 70), .9, bump=.16, scale=110)
BENANG = mat("MAT_Guling_Benang", (60, 44, 40), .7, bump=0)
PIPI = mat("MAT_Guling_Pipi", (244, 150, 140), .85, sss=.1, bump=.08, scale=120)
MATA = eye_material("MAT_Guling_Mata", "../../mie_ayam_tokoh/textures/mata_mie.png")
LIDM = mat("MAT_Guling_Kelopak", (226, 206, 178), .85, bump=.08, scale=110)
GAR = mat("MAT_Guling_GarisMata", (40, 26, 26), .5, bump=0)
CATCH = mat("MAT_Guling_Catchlight", (255, 255, 255), .2, bump=0, emit=2.2)
ALIS = mat("MAT_Guling_Alis", (44, 34, 40), .8, bump=.1)
BIB = mat("MAT_Guling_Bibir", (190, 84, 84), .6, bump=.04)
RONG = mat("MAT_Guling_Rongga", (60, 16, 22), .7, bump=0)
LDH = mat("MAT_Guling_Lidah", (222, 104, 104), .4, coat=.4)
GIGI = mat("MAT_Guling_Gigi", (248, 244, 232), .3, bump=0, coat=.4)
URAT = mat("MAT_Guling_Urat", (226, 44, 50), .4, bump=0, coat=.5, emit=.4)
KER = mat("MAT_WC_Keramik", (236, 238, 238), .14, bump=.015, scale=20, coat=1)
KOTOR = mat("MAT_WC_Dalam", (236, 238, 238), .25, bump=.04, scale=20, coat=.8)
nt = KOTOR.node_tree                     # kerak air kekuningan yang hilang saat bersih naik
tc, nz, rp, ml, mx = (nt.nodes.new("ShaderNode" + q) for q in ("TexCoord", "TexNoise", "ValToRGB", "Math", "Mix"))
nz.inputs["Scale"].default_value = 11
nz.inputs["Detail"].default_value = 5
rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = .38, .62
ml.operation = "MULTIPLY"
drive(ml.inputs[1], "default_value", "bersih", (.75, -.75))
mx.data_type = "RGBA"
mx.inputs[6].default_value, mx.inputs[7].default_value = srgb((236, 238, 238)), srgb((186, 170, 112))
for p, q in ((tc.outputs["Object"], nz.inputs["Vector"]), (nz.outputs[0], rp.inputs[0]), (rp.outputs[0], ml.inputs[0]), (ml.outputs[0], mx.inputs[0]), (mx.outputs[2], nt.nodes["Principled BSDF"].inputs["Base Color"])):
    nt.links.new(p, q)
GELAP = mat("MAT_WC_Lubang", (4, 6, 10), .9, bump=0)
DUDUK = mat("MAT_WC_Dudukan", (92, 170, 176), .25, bump=.015, coat=.8)
KROM = mat("MAT_WC_Krom", (214, 218, 224), .12, metal=1, bump=0)
BUSA = mat("MAT_WC_Busa", (250, 252, 255), .25, sss=.3, bump=.10, scale=70, coat=.6)
AIR, t, u = bergambar("MAT_WC_Air", "air.png", .05, 0, coat=1)
nt = AIR.node_tree
mp = nt.nodes.new("ShaderNodeMapping")
mp.inputs["Location"].default_value = (.5, .5, 0)
drive(mp.inputs["Rotation"], "default_value", "siram_fase", (0, -TAU * 3), 2)
nt.links.new(u.outputs[0], mp.inputs[0])
nt.links.new(mp.outputs[0], t.inputs[0])
KARET = mat("MAT_Sarung_Karet", (250, 204, 44), .35, bump=.04, coat=.5)
HIJAU = mat("MAT_Chat_Hijau", (218, 247, 200), .45, bump=.02, coat=.3)
PUTIH = mat("MAT_Chat_Putih", (252, 252, 252), .45, bump=.02, coat=.3)
KILAU = mat("MAT_Kilau", (255, 250, 214), .3, bump=0, emit=5)
UBIN = mat("MAT_KM_Ubin", (150, 204, 206), .2, bump=.03, scale=20, coat=.7)
UBIN2 = mat("MAT_KM_Ubin2", (232, 238, 234), .2, bump=.03, scale=20, coat=.7)
NAT = mat("MAT_KM_Nat", (120, 128, 130), .9)
EMBER = mat("MAT_KM_Ember", (40, 104, 196), .35, bump=.03, coat=.4)
GAYUNG = mat("MAT_KM_Gayung", (242, 98, 150), .3, bump=.03, coat=.5)


def ke(o, p=None):
    o.parent = p or ROOT
    return o


def superel(a, rx, ry, ex=2.2):
    c, s = math.cos(a), math.sin(a)
    q = (abs(c) ** ex + abs(s) ** ex) ** (-1 / ex)
    return rx * c * q, ry * s * q


def kotak(n, c, h, r, m, seg=5):
    """Balok bersudut bulat."""
    vs = [V(c) + V((x * h[0], y * h[1], z * h[2])) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    o = mesh(n, vs, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m)
    normals(o)
    mod(o, "BEVEL", True, width=r, segments=seg)
    o.data.set_sharp_from_angle(angle=math.radians(50))
    return o


# ================================================================ WC duduk (dibangun lalu diskala 1,15)
WC = ke(empty("GULING_WC"))
WC.scale = (1.15, 1.15, 1.15)
st = [(0, .130, .205, .06), (.02, .135, .210, .06), (.10, .112, .180, .06), (.20, .115, .185, .05), (.30, .170, .232, .02), (.365, .200, .258, 0), (.392, .205, .262, 0), (.403, .196, .252, 0),
      (.400, .168, .222, 0), (.380, .156, .208, 0), (.320, .150, .198, 0), (.250, .118, .150, 0), (.200, .078, .092, 0), (.165, .062, .066, 0), (.10, .060, .062, 0), (-.20, .060, .062, 0)]
A, B = [V((q[0], q[3], 0)) for q in st], [V((q[1], q[2], 0)) for q in st]
NR = 150
vs = []
for i in range(NR + 1):
    p, r = cr(A, i / NR), cr(B, i / NR)
    for j in range(80):
        x, y = superel(TAU * j / 80, r.x, r.y)
        vs.append(V((x, y + p.y, max(p.x, .0005) if i < 60 else p.x)))
o = mesh("WC_Badan", vs, wrap(NR, 80), [KER, KOTOR, GELAP], fm=[0 if i / NR * 15 < 8 else (1 if i / NR * 15 < 12.6 else 2) for i in range(NR) for _ in range(80)])
normals(o)
ke(o, WC)
vs = []
for i in range(96):
    x, y = superel(TAU * i / 96, .180, .234)
    n = V((x / .180 ** 2, y / .234 ** 2, 0)).normalized()
    vs += [V((x, y, .416)) + n * .027 * math.cos(w) + V((0, 0, .0125 * math.sin(w))) for w in [TAU * j / 14 for j in range(14)]]
o = mesh("WC_Dudukan", vs, [(i * 14 + j, i * 14 + (j + 1) % 14, ((i + 1) % 96) * 14 + (j + 1) % 14, ((i + 1) % 96) * 14 + j) for i in range(96) for j in range(14)], DUDUK)
normals(o)
ke(o, WC)
vs = []
for y, s in ((.268, .0), (.266, .94), (.272, 1.), (.284, 1.), (.291, .95), (.291, .0)):
    for j in range(72):
        x, z = superel(TAU * j / 72, .205 * s + 1e-5, .235 * s + 1e-5)
        vs.append(V((x, y + .10 * (z + .235) / .47, .665 + z)))
o = mesh("WC_Tutup", vs, wrap(5, 72), DUDUK)
weld(o)
normals(o)
ke(o, WC)
g = [kotak("k", (0, .465, .610), (.215, .075, .185), .030, KER), kotak("k", (0, .465, .805), (.226, .084, .020), .012, KER), kotak("k", (0, .350, .300), (.120, .150, .105), .030, KER)]
ke(join("WC_Tangki", g), WC)
g = [lathe("k", [(0, .0001), (0, .034), (.008, .034), (.012, .028), (.012, .0001)], (0, 0, 1), (0, .465, .824), KROM, 32)]
g += [tube("k", [(k * .075, .262, .418), (k * .075, .285, .432), (k * .075, .292, .446)], .012, KROM, 8, 12) for _, k in SIDES]
ke(join("WC_Krom", g), WC)


def air(siram=0.):
    vs = []
    for i in range(31):
        q = i / 30
        r = .40 * siram + (1 - .40 * siram) * q
        rx, ry = .141 * r + 1e-4, .185 * r + 1e-4
        z = .300 - siram * .150 * (1 - q) ** 1.3
        vs += [V((rx * math.cos(b), ry * math.sin(b), z + .003 * math.sin(q * 20 + b * 3 * siram))) for b in [TAU * j / 72 for j in range(72)]]
    return vs


o = keyed("WC_Air", air, wrap(30, 72), AIR, {"siram": dict(siram=1.)})
set_uv(o, [(i / 60 * math.cos(b), i / 60 * math.sin(b)) for i in range(31) for b in [TAU * j / 72 for j in range(72)]])
ke(o, WC)


# busa
def busa(n, titik, pusat, pts):
    g = [ellip("b", V(p) - V(pusat), (r, r, r * .86), BUSA, seg=14) for p, r in titik]
    o = ke(join(n, g), WC)
    o.location = pusat
    for q in range(3):
        ramp(o, "scale", "busa", pts, q)


T1, T2, T3 = [], [], []
for i in range(80):
    b = i * 2.39996
    q = .55 + .45 * random.random()
    T1.append(((.150 * q * math.cos(b), .200 * q * math.sin(b), .335 + random.uniform(0, .045) * q), random.uniform(.014, .034)))
for i in range(44):
    b = random.uniform(math.pi * 1.08, math.pi * 1.92) if i < 34 else random.uniform(0, TAU)
    x, y = superel(b, .186, .240)
    T2.append(((x, y, .432 + random.uniform(-.004, .016)), random.uniform(.012, .030)))
for i in range(26):                      # meleleh di sisi depan
    b = -math.pi / 2 + (.55 if i % 2 else -.35) + random.uniform(-.13, .13)
    t = random.random() ** 1.5
    x, y = superel(b, .212, .268)
    T3.append(((x * (1 - .31 * t), y * (1 - .30 * t), .405 - .16 * t), random.uniform(.012, .024) * (1 - .45 * t)))
busa("WC_Busa_Dalam", T1, (0, 0, .30), [(0, .001), (.4, 1)])
busa("WC_Busa_Bibir", T2, (0, 0, .42), [(.2, .001), (.3, .85), (.7, 1)])
busa("WC_Busa_Leleh", T3, (0, -.24, .41), [(.45, .001), (1, 1)])

# bintang kilau
g = []
for i, (x, y, z, s) in enumerate(((-.20, -.245, .40, .075), (.215, -.10, .30, .050), (.13, .36, .80, .060), (-.17, .24, .84, .045), (.02, -.275, .24, .040))):
    vs = [V((0, -.006, 0)), V((0, .006, 0))]
    for k in range(16):
        r = (s if k % 4 == 0 else (s * .40 if k % 4 == 2 and False else s * (.16 if k % 2 == 0 else .13)))
        vs.append(V((r * math.sin(TAU * k / 16), 0, r * math.cos(TAU * k / 16))))
    o = mesh(f"WC_Kilau_{i + 1}", vs, [(0, 2 + k, 2 + (k + 1) % 16) for k in range(16)] + [(1, 2 + (k + 1) % 16, 2 + k) for k in range(16)], KILAU)
    ke(o, WC).location = (x, y - .03, z)
    for q in range(3):
        ramp(o, "scale", "kinclong", [(.08 * i, .001), (.08 * i + .35, 1.15), (.08 * i + .6, 1)], q)
    ramp(o, "rotation_euler", "kinclong", [(0, -1.2), (1, .2)], 1)

# ================================================================ kamar mandi: lantai, dinding, ember, gayung
KM = subcollection("PROP_KamarMandi")
lama = set(bpy.data.objects)
g1, g2 = [], []
for i in range(7):
    for j in range(7):
        g = g1 if (i + j) % 2 else g2
        g.append(kotak("u", ((i - 3) * .36, -1.35 + j * .36 - .10, -.008), (.176, .176, .012), .006, UBIN if (i + j) % 2 else UBIN2, 2))
    for j in range(6):
        g2.append(kotak("u", ((i - 3) * .36, .985, .18 + j * .36), (.176, .012, .176), .006, UBIN if j == 3 else UBIN2, 2))
ke(join("KM_Ubin_A", g1))
ke(join("KM_Ubin_B", g2))
ke(join("KM_Nat", [kotak("u", (0, -.36, -.030), (1.27, 1.36, .014), .004, NAT, 1), kotak("u", (0, 1.008, 1.07), (1.27, .012, 1.09), .004, NAT, 1)]))
EP = V((.66, .30, 0))
ke(lathe("KM_Ember", [(0, .0001), (0, .135), (.01, .142), (.30, .178), (.305, .190), (.325, .190), (.328, .178), (.30, .170), (.02, .134), (.018, .0001)], (0, 0, 1), EP, EMBER, 56))
ke(lathe("KM_Ember_Air", [(0, .0001), (.001, .160)], (0, 0, 1), EP + V((0, 0, .235)), AIR, 48))
set_uv(bpy.data.objects["KM_Ember_Air"], [(v.co.x * .6, v.co.y * .6) for v in bpy.data.objects["KM_Ember_Air"].data.vertices])
GP = EP + V((-.06, -.06, .245))
g = [lathe("g", [(0, .0001), (0, .062), (.085, .076), (.090, .080), (.094, .074), (.010, .058), (.009, .0001)], (.1, -.1, 1), GP, GAYUNG, 40), tube("g", [GP + V((-.060, -.030, .080)), GP + V((-.14, -.075, .098)), GP + V((-.235, -.125, .100))], lambda t: .017 - .003 * t, GAYUNG, 16, 12, th=lambda t: .009)]
ke(join("KM_Gayung", g))
for o in [o for o in bpy.data.objects if o not in lama]:
    COL.objects.unlink(o)
    KM.objects.link(o)

# ================================================================ rig guling: angkat > gosok > hadap
GX = ke(empty("GULING_Angkat"))
ramp(GX, "location", "angkat", [(0, 0), (1, 1.05)], 2)
GS = ke(empty("GULING_Gosok"), GX)
GS.location = (0, 0, .36)                # poros putar di mulut WC
N6 = 6 * 12
for ax, ph, am in ((0, 0, 9), (1, math.pi / 2, 8)):
    ramp(GS, "rotation_euler", "gosok", [(i / N6, math.radians(am) * math.sin(TAU * i / 12 + ph) * min(1, i / 8, (N6 - i) / 8)) for i in range(N6 + 1)], ax)
ramp(GS, "location", "gosok", [(i / N6, .36 + .030 * abs(math.sin(TAU * i / 24)) * min(1, i / 8, (N6 - i) / 8)) for i in range(N6 + 1)], 2)
GH = ke(empty("GULING_Hadap"), GS)
GH.location = (0, 0, -.36)
ramp(GH, "rotation_euler", "hadap", [(0, math.pi), (1, 0)], 2)
RIG = new_rig("GULING_Rig")
RIG.parent = GH
bone("b1", (0, 0, .33), (0, 0, .60))
bone("b2", (0, 0, .60), (0, 0, .88), "b1")
bone("head", (0, 0, .88), (0, 0, 1.40), "b2")
end_rig()


def bw(c):
    a, h = sm(.48, .72, c.z), sm(.80, .95, c.z)
    return {"b1": (1 - a), "b2": a * (1 - h), "head": h}


# ---------------------------------------------------------------- badan
Z0, Z1, RG = .440, 1.280, .132
PR = [(.315, .100), (.350, .082), (.385, .040), (.405, .020), (.420, .024), (.436, .070), (.462, .112), (.52, .130), (.68, .134), (.86, .130), (1.04, .135), (1.18, .130), (1.255, .108), (1.282, .066), (1.297, .024), (1.312, .020), (1.335, .042), (1.372, .078), (1.400, .088)]
NB, NK = 220, 144


def badan(i, b):
    c = cr([V((z, r, 0)) for z, r in PR], i / NB)
    z, r = c.x, c.y
    kr = max(0, 1 - min(abs(z - .42), abs(z - 1.297)) / .115)    # kerut dekat ikatan
    ru = 1 if z < .405 or z > 1.312 else 0
    r *= 1 + .060 * kr ** 1.4 * math.sin(b * 18) * (1 if not ru else 2.2) + .05 * ru * math.sin(b * 7 + 1)
    r += (1 - kr) * (.0050 * noise.noise(V((math.cos(b) * 1.3, math.sin(b) * 1.3, z * 5))) + .0018 * noise.noise(V((math.cos(b) * 4, math.sin(b) * 4, z * 22))))
    return V((r * math.cos(b), r * math.sin(b), z + .010 * ru * math.sin(b * 9)))


vs = [badan(i, TAU * j / NK) for i in range(NB + 1) for j in range(NK)]
fs = wrap(NB, NK)
BV = BVHTree.FromPolygons(vs, fs)
o = mesh("GULING_Badan", vs, fs, KAIN)
normals(o)
uv = o.data.uv_layers.new(name="UVMap")
for p in o.data.polygons:
    js = [o.data.loops[l].vertex_index % NK for l in p.loop_indices]
    for l, j in zip(p.loop_indices, js):
        uv.data[l].uv = ((j + (NK if j == 0 and max(js) == NK - 1 else 0)) / NK, o.data.vertices[o.data.loops[l].vertex_index].co.z)
float_attr(o, "bawah", [1 - sm(.50, .86, v.z + .05 * noise.noise(v * 12)) for v in vs])
mod(o, "SOLIDIFY", thickness=.004, offset=-1)
gz(o, bw)
g = []
for z in (.406, 1.306):
    g += [ringcurve("p", [V((.0245 * math.cos(b), .0245 * math.sin(b), z + q)) for b in [TAU * j / 28 for j in range(28)]], .0072, PITA, k=10) for q in (-.006, .006)]
for k in (1, -1):                        # pita atas
    g.append(tube("p", [(0, -.024, 1.306), (k * .035, -.048, 1.330), (k * .064, -.050, 1.312), (k * .036, -.046, 1.292), (0, -.026, 1.304)], .0055, PITA, 40, 10))
    g.append(tube("p", [(0, -.026, 1.304), (k * .020, -.062, 1.282), (k * .034, -.098, 1.262)], .0050, PITA, 16, 10))
gz(join("GULING_Pita", g), bw)
FZ = 1.085


def F(x, z, off=0):
    h, n, _, _ = BV.ray_cast(V((x, -1, FZ + z)), V((0, 1, 0)))
    if h is None:
        h, n, _, _ = BV.find_nearest(V((x, -.12, FZ + z)))
    if n.y > 0:
        n = -n
    return h + n * off


eyes("GULING", F, .052, .022, .0375, .0400, .0330, .120, dict(mata=MATA, kelopak=LIDM, garis=GAR, catch=CATCH), .0165)
mouth("GULING", F, -.066, .027, dict(bibir=BIB, rongga=RONG, lidah=LDH, gigi=GIGI), open_=.036)
for s, k in SIDES:
    def alis(marah=0., lesu=0., k=k):
        vs = []
        for i in range(25):
            t = i / 24
            z = .082 + .006 * math.sin(math.pi * t) + marah * (-.026 * (1 - t) + .014 * t) + lesu * (.010 * (1 - t) - .018 * t)
            w = .0090 * max(.02, math.sin(math.pi * min(1, .12 + t * .84))) ** .5
            vs += [F(k * (.020 + .064 * t), z + w * math.cos(a), .010 + w * .9 * math.sin(a)) for a in [TAU * j / 12 for j in range(12)]]
        return vs
    rigid(keyed("GULING_Alis_" + s, alis, wrap(24, 12), ALIS, {"marah": dict(marah=1.), "lesu": dict(lesu=1.)}), "head")

    def pipi(manyun=0., k=k):
        vs = []
        for i in range(13):
            q = i / 12
            for j in range(32):
                b = TAU * j / 32
                r = (.018 + .011 * manyun) * q
                vs.append(F(k * .076 + r * math.cos(b), -.045 + r * .86 * math.sin(b), .0006 + (.003 + .020 * manyun) * math.sqrt(max(0, 1 - q * q))))
        return vs
    rigid(keyed("GULING_Pipi_" + s, pipi, wrap(12, 32), PIPI, {"manyun": dict(manyun=1.)}), "head")
# tanda kesal
c = F(.078, .108, .006)
g = []
for a in range(4):
    Q = Matrix.Rotation(math.pi / 2 * a + .2, 3, "Y")
    g.append(tube("u", [Q @ V(p) for p in ((.006, 0, .030), (.009, -.002, .012), (.013, -.002, .008), (.030, 0, .006))], .0042, URAT, 20, 8))
o = join("GULING_Urat", g)
o.location = c
for q in range(3):
    ramp(o, "scale", "urat", [(0, .001), (.7, 1.2), (1, 1)], q)
rigid(o, "head")
# tambalan berjahit
for nm, x0, z0, w, h, ro in (("A", .045, -.38, .036, .030, .2),):
    def P_(u, v, off):
        return F(x0 + u * w * math.cos(ro) - v * h * math.sin(ro), z0 + u * w * math.sin(ro) + v * h * math.cos(ro), off)
    vs = []
    for i in range(11):
        for j in range(11):
            u, v = i / 5 - 1, j / 5 - 1
            q = max(1, (abs(u) ** 6 + abs(v) ** 6) ** (1 / 6))
            vs.append(P_(u / q, v / q, .010))
    g = [mesh("t", vs, grid(10, 10), TAMBAL)]
    normals(g[0])
    for i in range(5):
        t = i / 2.5 - .8
        for a, b in (((t, .80), (t, 1.18)), ((t, -.80), (t, -1.18)), ((.80, t), (1.18, t)), ((-.80, t), (-1.18, t))):
            g.append(tube("t", [P_(*a, .011), P_((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, .0125), P_(*b, .006)], .0017, BENANG, 6, 6))
    gz(join("GULING_Tambalan_" + nm, g), bw)

# ---------------------------------------------------------------- tangan kain: turun atau bersedekap
for s, k in SIDES:
    dz, dy = (.022, -.014) if k > 0 else (-.016, .016)

    def tgn(lipat=0., k=k, dz=dz, dy=dy):
        A = [(.112, -.010, .900), (.170, -.020, .845), (.186, -.035, .765), (.176, -.060, .690)]
        B = [(.112, -.010, .900), (.192, -.065, .825), (.110, -.172 + dy, .775 + dz), (-.040, -.178 + dy, .800 + dz)]
        P_ = [V((k * (a[0] + (b[0] - a[0]) * lipat), a[1] + (b[1] - a[1]) * lipat, a[2] + (b[2] - a[2]) * lipat)) for a, b in zip(A, B)]
        vs = tubegeo(P_, lambda t: .0240 + .004 * math.sin(math.pi * t), lambda t: .0240 + .004 * math.sin(math.pi * t), lambda p: V((.1, -.3, 1)), 40, 16)[0]
        e, d = P_[-1], (P_[-1] - P_[-2]).normalized()
        M = d.to_track_quat("Z", "Y").to_matrix()
        for c_, r in (((0, 0, .018), (.033, .028, .038)), ((.026 * k, -.012, .004), (.013, .013, .024))):
            vs += [e + M @ (V(c_) + V((r[0] * math.sin(a) * math.cos(b) + 1e-6 * math.cos(b), r[1] * math.sin(a) * math.sin(b), r[2] * math.cos(a)))) for a in [math.pi * i / 14 for i in range(15)] for b in [TAU * j / 20 for j in range(20)]]
        return vs
    n0 = 41 * 16
    fs = tubegeo([V((0, 0, i * .1)) for i in range(4)], lambda t: .02, lambda t: .02, lambda p: V((.1, -.3, 1)), 40, 16)[1] + wrap(14, 20, n0) + wrap(14, 20, n0 + 300)
    gz(keyed("GULING_Tangan_" + s, tgn, fs, LENGAN, {"lipat_tangan": dict(lipat=1.)}), lambda c: {"b2": 1.} if False else {"b2": .6, "head": .4})

# ================================================================ balon chat bersarung tangan karet
for s, k, f, bg in (("Om", -1, "chat_om.png", PUTIH), ("Tante", 1, "chat_kamu.png", HIJAU)):
    E = ke(empty("CHAT_" + s), GS)
    ramp(E, "location", "chat", [(0, k * 1.7), (.75, k * .02), (1, 0)], 0)
    C = V((k * .415, -.030, 1.02 - .36 + (.05 if k > 0 else 0)))
    W2, H2 = .200, .1156
    g = [kotak("c", C, (W2 + .012, .026, H2 + .012), .0245, bg, 6)]
    vs = [C + V((k * x, y, z)) for y in (-.018, .018) for x, z in ((W2 - .07, -H2), (W2 + .055, -H2 - .060), (W2 - .005, -H2 + .05))]
    e = mesh("c", vs, [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], bg)
    normals(e)
    g.append(e)
    ke(join("CHAT_Balon_" + s, g), E)
    m, _, _ = bergambar("MAT_Chat_" + s, f, .45, 0, coat=.3)
    o = mesh("CHAT_Teks_" + s, [C + V((x * W2 * .97, -.0268, z * H2 * .95)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], m)
    set_uv(o, [(0, 0), (1, 0), (1, 1), (0, 1)])
    ke(o, E)
    g = []
    for q, (z0, zt, yt) in enumerate(((-.085, -.235, -.075), (-.095, -.335, .055))):
        a = C + V((-k * (.05 + .06 * q), 0, z0))
        h = V((k * .158, yt, C.z + zt))
        g.append(tube("s", [a, a + V((-k * .03, -.03 + .06 * q, -.10)), h + V((k * .075, 0, .035)), h + V((k * .012, 0, .004))], lambda t: .021 - .002 * t, KARET, 36, 14))
        g.append(ringcurve("s", [a + V((.025 * math.cos(w), .025 * math.sin(w), -.030)) for w in [TAU * j / 24 for j in range(24)]], .0075, KARET, k=8))
        g.append(ellip("s", h, (.026, .038, .036), KARET, seg=20))
        for i in range(4):               # jari mencengkeram kain
            z = .024 - .016 * i
            sy = -1 if q == 0 else 1
            g.append(tube("s", [h + V((0, sy * .020, z)), h + V((-k * .016, sy * .046, z)), h + V((-k * .050, sy * .058, z * .9))], .0088, KARET, 12, 10))
        g.append(tube("s", [h + V((0, 0, .030)), h + V((-k * .012, -sy * .030, .040)), h + V((-k * .030, -sy * .044, .030))], .0092, KARET, 12, 10))
    ke(join("CHAT_Sarung_" + s, g), E)

# ================================================================ pose
rot("b2", x=4)
rot("head", x=-6, y=7, z=30)             # buang muka, dagu naik
store("POSE_Buang_Muka")
clear()
rot("b1", x=3)
rot("b2", x=9)
rot("head", x=12)                        # didorong menyikat
store("POSE_Menyikat")
clear()
rot("b2", x=-4)
rot("head", x=9, y=-4)                   # menatap tajam dari bawah alis
store("POSE_Melotot")
clear()
store("POSE_Tegak")
finish("CHR_Guling.blend")
