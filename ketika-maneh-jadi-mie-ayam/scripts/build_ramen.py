"""Ramen matcha yang ternyata menyimpan KTP hidup -> assets/ramen/CHR_Ramen.blend

blender -b --factory-startup -P scripts/build_ramen.py
Kontrol ada di custom property RAMEN_Root. RAMEN_Rig = rig KTP-nya."""
import random
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import noise
from mathutils.bvhtree import BVHTree
import char_lib as LB

LB.setup("CHR_Ramen", "RAMEN_Root", "ramen", dict(
    blink=(.12, 0., "kelopak: 0 melotot, 1 tertutup"), mouth_open=(.1, 0., "mulut terbuka"), smile=(.5, 0., "senyum"),
    frown=(0., 0., "mulut melengkung turun"), kaget=(0., 0., "alis terangkat"), lesu=(0., 0., "alis turun ke luar"),
    look_x=(0., -1., "lirikan"), look_y=(0., -1., "lirikan"),
    sumpit=(0., 0., "0 sumpit di luar frame, 1 menjepit tepi atas KTP"),
    angkat=(0., 0., "0 KTP tenggelam tak terlihat, 1 terangkat di atas kuah"),
    lumer=(0., 0., "KTP melengkung lemas, tintanya luntur, menetes"), keringat=(0., 0., "tetes keringat di foto"),
    aduk=(0., 0., "kuah berputar: 0 ke 1 = satu putaran"), uap=(.6, 0., "uap panas"), uap_fase=(0., 0., "animasikan 0 ke 1"),
    sedot=(0., 0., "uap tersedot ke +X (jembatan ke kipas)")))
from char_lib import *
from face_lib import *

random.seed(17)

# ================================================================ material
KERAMIK = mat("MAT_Ramen_Keramik", (34, 40, 58), .28, bump=.05, scale=30, coat=.8)
DALAM = mat("MAT_Ramen_Dalam", (240, 234, 216), .25, bump=.02, coat=.8)
LIS = mat("MAT_Ramen_Lis", (222, 176, 84), .3, metal=.6, bump=0, coat=.5)
MIE = mat("MAT_Ramen_Mie", (244, 208, 120), .35, sss=.18, bump=.03, scale=90, coat=.5)
MIE2 = mat("MAT_Ramen_Mie2", (226, 180, 88), .35, sss=.15, bump=.03, scale=90, coat=.5)
PUTIH = mat("MAT_Ramen_PutihTelur", (250, 244, 232), .35, sss=.25, bump=.02, coat=.5)
KUNING = mat("MAT_Ramen_Kuning", (244, 140, 26), .18, sss=.25, bump=.04, coat=.9)
NARU = mat("MAT_Ramen_Naruto", (250, 244, 240), .5, sss=.15, bump=.05)
PINK = mat("MAT_Ramen_NarutoPink", (240, 104, 138), .5, bump=.03)
NORI = mat("MAT_Ramen_Nori", (20, 44, 30), .5, bump=.45, scale=60, coat=.3)
BAWANG = mat("MAT_Ramen_Bawang", (110, 184, 66), .4, sss=.1, bump=.03, coat=.3)
SUMPIT = mat("MAT_Ramen_Sumpit", (150, 84, 48), .45, bump=.05, coat=.3)
SUMPR = mat("MAT_Ramen_SumpitMerah", (190, 34, 34), .3, bump=.02, coat=.6)
KARTU = mat("MAT_KTP", (255, 255, 255), .3, bump=0, coat=.6)
SISI = mat("MAT_KTP_Sisi", (150, 196, 224), .35, bump=.02, coat=.5)
WAJAH = mat("MAT_KTP_Mangkok", (242, 237, 226), .25, bump=.02, scale=30, coat=.7)
BIRU = mat("MAT_KTP_LisBiru", (42, 92, 168), .3, bump=0, coat=.6)
HOOD = mat("MAT_KTP_Hoodie", (44, 104, 108), .82, bump=.14, scale=85)
MATA = eye_material("MAT_KTP_Mata", "../../mie_ayam_tokoh/textures/mata_mie.png")
LIDM = mat("MAT_KTP_Kelopak", (228, 218, 208), .35, bump=.02, coat=.5)
GAR = mat("MAT_KTP_GarisMata", (40, 24, 20), .5, bump=0)
CATCH = mat("MAT_KTP_Catchlight", (255, 255, 255), .2, bump=0, emit=2.2)
ALIS = mat("MAT_KTP_Alis", (70, 34, 18), .6, bump=.1)
BIB = mat("MAT_KTP_Bibir", (196, 104, 92), .4, bump=.02, coat=.4)
RONG = mat("MAT_KTP_Rongga", (70, 14, 18), .6, bump=0)
LDH = mat("MAT_KTP_Lidah", (222, 104, 104), .4, coat=.4)
GIGI = mat("MAT_KTP_Gigi", (248, 246, 238), .3, bump=0, coat=.5)
AIR = mat("MAT_KTP_Keringat", (170, 216, 246), .05, sss=.1, bump=0, coat=1)
TINTA = mat("MAT_KTP_Tinta", (40, 78, 120), .12, bump=0, coat=1)
HANDUK = mat("MAT_KTP_Handuk", (250, 250, 246), .95, bump=.35, scale=120)
UAP = smoke_material("MAT_Ramen_Uap", "uap", "uap_fase", .75, -4)

# kartu: campuran gambar utuh dan luntur
nt = KARTU.node_tree
t1, _ = img_node(KARTU, "ktp.png")
t2, _ = img_node(KARTU, "ktp_luntur.png")
mx = nt.nodes.new("ShaderNodeMix")
mx.data_type = "RGBA"
nt.links.new(t1.outputs[0], mx.inputs[6])
nt.links.new(t2.outputs[0], mx.inputs[7])
drive(mx.inputs[0], "default_value", "lumer", (0, .92))
nt.links.new(mx.outputs[2], nt.nodes["Principled BSDF"].inputs["Base Color"])
KUAH = mat("MAT_Ramen_Kuah", (130, 168, 70), .16, sss=.1, bump=0, coat=.9)
t, u = img_node(KUAH, "kuah.png")
nt = KUAH.node_tree
mp = nt.nodes.new("ShaderNodeMapping")
mp.inputs["Location"].default_value = (.5, .5, 0)
drive(mp.inputs["Rotation"], "default_value", "aduk", (0, TAU), 2)
nt.links.new(u.outputs[0], mp.inputs[0])
nt.links.new(mp.outputs[0], t.inputs[0])
nt.links.new(t.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])


def ke(o, p=None):
    o.parent = p or ROOT
    return o


# ================================================================ mangkok dan kuah
ZK = .345                                # tinggi kuah
P = [(0, .070), (.20, .075), (.38, .140), (.50, .250), (.575, .410), (.590, .426), (.606, .414), (.545, .245), (.415, .105), (.262, .040), (.250, .0005), (0, .0005)]
Q_ = [cr([V((r, 0, z)) for r, z in P], i / 110) for i in range(111)]
vs = [V((max(1e-4, c.x) * math.cos(b), max(1e-4, c.x) * math.sin(b), max(.0004, c.z))) for c in Q_ for b in [TAU * j / 112 for j in range(112)]]


def bahan(i):
    f = i / 110 * 11
    return 1 if f < 4.1 else (2 if f < 5.75 else 0)


o = mesh("RAMEN_Mangkok", vs, wrap(110, 112), [KERAMIK, DALAM, LIS], fm=[bahan(i) for i in range(110) for _ in range(112)])
normals(o)
ke(o)
for r, z, w in ((.571, .300, .0045), (.557, .270, .0030)):   # garis emas di luar
    ke(ringcurve("RAMEN_Garis", [V((r * math.cos(a), r * math.sin(a), z)) for a in [TAU * j / 112 for j in range(112)]], w, LIS, k=8))
vs = [V((.552 * i / 40 * math.cos(b) + 1e-5 * math.cos(b), .552 * i / 40 * math.sin(b) + 1e-5 * math.sin(b), ZK + .004 * math.sin(i * .9) * (i / 40))) for i in range(41) for b in [TAU * j / 112 for j in range(112)]]
o = mesh("RAMEN_Kuah", vs, wrap(40, 112), KUAH)
if o.data.polygons[500].normal.z < 0:
    o.data.flip_normals()
set_uv(o, [(v.x / 1.104, v.y / 1.104) for v in vs])
ke(o)

# mi ditata berlarik di bagian belakang; depan dibiarkan terbuka untuk KTP
g1, g2 = [], []
for b, (cx, cy, an, L) in enumerate(((-.04, .16, 12, .84), (.14, .25, -24, .62), (-.26, .13, 62, .56), (.30, .08, 104, .50), (-.02, .33, 2, .58), (.06, .10, -8, .80))):
    a = math.radians(an)
    e, n = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0))
    for k in range(13):
        of = (k - 6) * .0165 + random.uniform(-.003, .003)
        fs_ = random.uniform(-.2, .2)
        ps = []
        for i in range(15):
            t = i / 14
            q = V((cx, cy, 0)) + e * (t - .5) * L * (1 + random.uniform(-.02, .02)) + n * (of + .030 * math.sin(TAU * t + b + fs_))
            r = q.length
            q *= (1 + (r / .53) ** 7) ** (-1 / 7)      # membelok halus di tepi mangkok
            q.z = ZK - .022 + (.040 + (0, .030, .014, .018, .004, .046)[b]) * math.sin(math.pi * t) ** .6 + .010 * noise.noise(q * 14 + V((b, k * .3, 0))) + .010 * math.cos(of * 14)
            ps.append(q)
        (g2 if random.random() < .28 else g1).append(tube("m", ps, .0098, MIE, 56, 8, out=lambda p: V((0, 0, 1))))
ke(join("RAMEN_Mie", g1))
m2 = join("RAMEN_Mie_Gelap", g2)
m2.data.materials.clear()
m2.data.materials.append(MIE2)
ke(m2)


def taruh(o, pos, rx=0, ry=0, rz=0):
    M = Matrix.Translation(pos) @ Euler([math.radians(q) for q in (rx, ry, rz)]).to_matrix().to_4x4()
    for v in o.data.vertices:
        v.co = M @ v.co
    return ke(o)


for i, (pos, r) in enumerate((((-.325, -.200, .372), (22, -10, 30)), ((-.175, -.345, .366), (26, -4, -12)))):   # telur belah
    a = ellip("t", (0, 0, 0), (.100, .078, .066), PUTIH, seg=40)
    for v in a.data.vertices:
        v.co.x *= 1 + .9 * v.co.x
        v.co.z = min(v.co.z, .004 - .6 * max(0, math.hypot(v.co.x / .1, v.co.y / .078) - .86) * .1)
    taruh(join(f"RAMEN_Telur_{i + 1}", [a, ellip("t", (.006, 0, .002), (.050, .046, .015), KUNING, seg=32)]), pos, *r)
for i, (pos, r) in enumerate((((.285, -.245, .374), (24, 10, 10)), ((.395, -.110, .382), (16, 22, 40)))):       # naruto
    vs = []
    for z, s in ((-.013, .0), (-.013, .96), (0, 1.), (.013, .96), (.013, .0)):
        vs += [V((s * (.072 + .0055 * math.cos(b * 12)) * math.cos(b) + 1e-5 * math.cos(b), s * (.072 + .0055 * math.cos(b * 12)) * math.sin(b) + 1e-5 * math.sin(b), z)) for b in [TAU * j / 96 for j in range(96)]]
    a = mesh("n", vs, wrap(4, 96), NARU)
    weld(a)
    normals(a)
    a.data.set_sharp_from_angle(angle=math.radians(60))
    sp = tube("n", [V(((.006 + .046 * t) * math.cos(t * 13), (.006 + .046 * t) * math.sin(t * 13), .0135)) for t in [q / 60 for q in range(61)]], .0058, PINK, 140, 8, out=lambda p: V((0, 0, 1)), th=lambda t: .0022)
    taruh(join(f"RAMEN_Naruto_{i + 1}", [a, sp]), pos, *r)
for i, (x, rz, ry) in enumerate(((.10, -8, 4), (.28, -24, 9))):   # nori
    vs = [V((.115 * (q / 6 - 1), .010 * math.sin(q * .9 + p * .5) + .004 * noise.noise(V((q * .5, p * .5, i))), .34 * p / 14)) for p in range(15) for q in range(13)]
    a = mesh(f"RAMEN_Nori_{i + 1}", vs, grid(14, 12), NORI)
    normals(a)
    mod(a, "SOLIDIFY", True, thickness=.004, offset=0)
    taruh(a, (x, .455 - .07 * i, .310), -14, ry, rz)
g = []
for i in range(34):
    r, b = .50 * math.sqrt(random.random()), random.uniform(0, TAU)
    x, y = r * math.cos(b), r * math.sin(b)
    if y > -.02 and i % 2:
        continue
    z = ZK + .006 if y < -.04 else ZK + .050
    R_ = random.uniform(.011, .018)
    M = Euler((random.uniform(-.4, .4), random.uniform(-.4, .4), 0)).to_matrix()
    g.append(ringcurve("d", [V((x, y, z)) + M @ V((R_ * math.cos(q), R_ * math.sin(q), 0)) for q in [TAU * j / 18 for j in range(18)]], .0042, BAWANG, k=8))
ke(join("RAMEN_DaunBawang", g))

# ================================================================ KTP: dibangun 2x ukuran, digantung di tepi atas
E1 = ke(empty("RAMEN_KTP_Angkat"))
E1.scale = (.5, .5, .5)
E1.location = (0, -.13, 0)
ZA = [(0, .310), (.25, .40), (1, .815)]
ramp(E1, "location", "angkat", ZA, 2)
ramp(E1, "rotation_euler", "angkat", [(0, math.radians(74)), (.30, math.radians(62)), (.78, math.radians(-9)), (1, 0)], 0)
RIG = new_rig("RAMEN_Rig")
RIG.parent = E1
bone("kartu", (0, 0, 0), (0, 0, -.30))
bone("head", (.245, 0, -.47), (.245, 0, -.20), "kartu")
end_rig()
KW, KH, KT = .46, .58, .011


def lemas(p):
    """Sisi kiri kartu terkulai dan tepi bawah bergelombang."""
    q = max(0, (.06 - p.x) / .52)
    w = max(0, -p.z / KH)
    return V((p.x + .05 * q * q, p.y - .16 * q ** 2 * (.35 + .65 * w) + .018 * w * math.sin(p.x * 15) * min(1, q * 3), p.z - .085 * q ** 1.7 - .020 * w * max(0, math.sin(p.x * 19 + 1)) * min(1, q * 3)))


vs, uv, fs, fm = [], [], [], []
NU, NV = 56, 36
for s in (-1, 1):
    for i in range(NU + 1):
        for j in range(NV + 1):
            x, z = KW * (2 * i / NU - 1), -KH * j / NV
            r, cx, cz = .045, KW - .045, KH / 2 - .045
            dx, dz = abs(x) - cx, abs(z + KH / 2) - cz
            if dx > 0 and dz > 0 and math.hypot(dx, dz) > 1e-6:
                k = max(dx, dz) / math.hypot(dx, dz)
                x, z = math.copysign(cx + dx * k, x), -KH / 2 + math.copysign(cz + dz * k, z + KH / 2)
            vs.append(V((x, s * KT, z)))
            uv.append((x / (2 * KW) + .5, 1 + z / KH))
of = (NU + 1) * (NV + 1)
fs = grid(NU, NV) + [tuple(of + q for q in t[::-1]) for t in grid(NU, NV)]
fm = [0] * (NU * NV) + [1] * (NU * NV)
lp = [i * (NV + 1) for i in range(NU + 1)] + [NU * (NV + 1) + j for j in range(1, NV + 1)] + [i * (NV + 1) + NV for i in range(NU - 1, -1, -1)] + list(range(NV - 1, 0, -1))
for p, q in zip(lp, lp[1:] + lp[:1]):
    fs.append((p, q, of + q, of + p))
    fm.append(1)
kt = mesh("KTP_Kartu", vs, fs, [KARTU, SISI], fm=fm)
normals(kt)
kt.data.set_sharp_from_angle(angle=math.radians(50))
set_uv(kt, uv)
morph(kt, "lumer", lemas)
rigid(kt, "kartu")

# ---------------------------------------------------------------- foto yang hidup: mangkok mi berhoodie, timbul dari kartu
HX, HT, HB = .245, -.205, -.455          # pusat x, bibir mangkok, dasar mangkok
BP = [V((r, 0, z)) for r, z in ((.052, HB), (.094, HB + .022), (.130, HB + .085), (.148, HB + .165), (.156, HT), (.159, HT + .005))]
vs = []
for i in range(41):
    c = cr(BP, i / 40)
    vs += [V((HX + c.x * math.cos(b), -.010 + c.x * (.62 if math.sin(b) < 0 else .10) * math.sin(b), c.z)) for b in [TAU * j / 80 for j in range(80)]]
fs = wrap(40, 80) + [tuple(range(80)), tuple(40 * 80 + j for j in range(80))]
BV = BVHTree.FromPolygons(vs, fs)
kp = mesh("KTP_Kepala", vs, fs, WAJAH)
normals(kp)
kp.data.set_sharp_from_angle(angle=math.radians(60))
rigid(kp, "head")
FZ = -.335


def F(x, z, off=0):
    h, n, _, _ = BV.ray_cast(V((HX + x, -1, FZ + z)), V((0, 1, 0)))
    if h is None:
        h, n, _, _ = BV.find_nearest(V((HX + x, -.10, FZ + z)))
    if n.y > 0:
        n = -n
    return h + n * off


eyes("KTP", F, .058, .030, .0390, .0420, .0340, .125, dict(mata=MATA, kelopak=LIDM, garis=GAR, catch=CATCH), .0165)
mouth("KTP", F, -.058, .028, dict(bibir=BIB, rongga=RONG, lidah=LDH, gigi=GIGI), open_=.034)
for s, k in SIDES:
    def alis(kaget=0., lesu=0., k=k):
        vs = []
        for i in range(25):
            t = i / 24
            z = .084 + .006 * math.sin(math.pi * t) + .012 * kaget + lesu * (.010 * (1 - t) - .018 * t)
            w = .0080 * max(.02, math.sin(math.pi * min(1, .12 + t * .84))) ** .5
            vs += [F(k * (.026 + .060 * t), z + w * math.cos(a), .006 + w * .9 * math.sin(a)) for a in [TAU * j / 12 for j in range(12)]]
        return vs
    rigid(keyed("KTP_Alis_" + s, alis, wrap(24, 12), ALIS, {"kaget": dict(kaget=1.), "lesu": dict(lesu=1.)}), "head")
rigid(tube("KTP_LisMangkok", [F(x, .104 + .001 * abs(x), .001) for x in [-.146 + .292 * i / 24 for i in range(25)]], .0030, BIRU, 60, 8), "head")
g = []
for i in range(38):                      # poni mi
    x = -.150 + .300 * i / 37 + random.uniform(-.003, .003)
    y = -.010 - .62 * math.sqrt(max(0, .159 ** 2 - x * x))
    L = random.uniform(.020, .042) + .085 * max(0, abs(x) / .15 - .72) / .28 * random.uniform(.6, 1.2)
    g.append(tube("r", [V((HX + x * .5, y * .3, HT + .042 + random.uniform(0, .012))), V((HX + x * .88, y * .75, HT + .034)), V((HX + x * 1.02, y - .012, HT + .006)), V((HX + x * 1.03, y - .014, HT - L * .5)), V((HX + x * 1.02, y - .010, HT - L))], .0068, MIE if i % 4 else MIE2, 26, 8))
for i in range(22):                      # gundukan di atas mangkok
    b = random.uniform(0, TAU)
    g.append(tube("r", [V((HX + .12 * math.cos(b + q) * (1 - .25 * abs(q)), -.045 + .040 * math.sin(b + q), HT + .020 + .030 * math.cos(q) + random.uniform(0, .016))) for q in (-1.3, -.6, 0, .6, 1.3)], .0070, MIE if i % 3 else MIE2, 24, 8))
g.append(ellip("r", (HX, -.036, HT + .010), (.135, .046, .030), MIE2))
rigid(join("KTP_RambutMie", g), "head")
bh = ellip("KTP_Bahu", (HX, -.012, -.548), (.158, .062, .108), HOOD, seg=48)
for v in bh.data.vertices:
    v.co.z = max(v.co.z, -.528)
    v.co.y = min(v.co.y, .004)
rigid(bh, "kartu")
g = [tube("y", [V((HX + k * .040, -.066, -.462)), V((HX + k * .044, -.074, -.490)), V((HX + k * .040, -.072, -.522))], .0055, MIE, 14, 8) for _, k in SIDES]
g.append(tube("y", [V((HX + .075 * math.cos(a), -.018 - .058 * math.sin(a), -.452 - .006 * math.sin(a))) for a in [math.pi * i / 12 for i in range(13)]], .016, HOOD, 30, 12))
rigid(join("KTP_Kerah", g), "kartu")


def tetes(n, fp, R_, L_, prop, m, b, lem=False):
    """Tetes yang membesar mengikuti prop; fp() = titik gantung."""
    def f(q=0.):
        c, L, r_ = fp(), .003 + L_ * q, .0002 + R_ * q
        ps = [c + V((r_ * math.cos(w) * math.sin(math.pi * t) ** .6 * (.4 + .8 * t), r_ * math.sin(w) * math.sin(math.pi * t) ** .6 * (.4 + .8 * t), -L * t)) for t in [i / 12 for i in range(13)] for w in [TAU * j / 14 for j in range(14)]]
        return [lemas(p) for p in ps] if lem and q else ps
    rigid(keyed(n, f, wrap(12, 14), m, {prop: dict(q=1.)}), b)


for i, (x, z, r, l) in enumerate(((-.108, .062, .0095, .036), (.112, .040, .0085, .030), (.100, -.040, .0075, .026), (-.098, -.030, .0065, .022))):
    tetes(f"KTP_Keringat_{i + 1}", lambda x=x, z=z: F(x, z, .006), r, l, "keringat", AIR, "head")
for i, (x, r, l) in enumerate(((-.39, .016, .10), (-.27, .012, .065), (-.16, .018, .13), (-.03, .013, .075), (.10, .010, .05))):
    tetes(f"KTP_Luntur_{i + 1}", lambda x=x: V((x, -.004, -KH + .010)), r, l, "lumer", TINTA, "kartu", True)

# mi yang nyangkut dan handuk onsen di tepi atas
g = []
for x, a, b in ((-.440, .14, .12), (-.424, .22, .10), (.443, .15, .24), (.425, .08, .30)):
    g.append(tube("m", [V((x + .010, -.018, -a)), V((x - .008, -.020, -a * .55)), V((x, -.020, -.020)), V((x, 0, .009)), V((x, .020, -.020)), V((x + .008, .020, -b * .6)), V((x - .006, .018, -b))], .0100, MIE, 50, 10))
mk = join("KTP_MieNyangkut", g)
morph(mk, "lumer", lemas)
rigid(mk, "kartu")
g = []
for k, (z, h) in enumerate(((.012, .011), (.034, .011), (.055, .010))):
    vs = []
    for i in range(17):
        for j in range(20):
            w = TAU * j / 20
            c, s = math.cos(w), math.sin(w)
            q = (abs(c) ** 5 + abs(s) ** 5) ** (-1 / 5)
            x = .078 * (i / 8 - 1)
            vs.append(V((-.265 + x + (.004 if k == 1 else 0), .052 * c * q, z + h * s * q + .002 * math.sin(x * 60 + k))))
    a = mesh("h", vs, wrap(16, 20) + [tuple(range(20)), tuple(16 * 20 + j for j in range(20))], HANDUK)
    normals(a)
    g.append(a)
hd = join("KTP_Handuk", g)
morph(hd, "lumer", lemas)
rigid(hd, "kartu")

# ================================================================ sumpit
ES = ke(empty("RAMEN_Sumpit_Ikut"))
ES.location = (-.045, -.13, 0)
ramp(ES, "location", "angkat", ZA, 2)
ES2 = ke(empty("RAMEN_Sumpit"), ES)
for i, v in enumerate((.95, .55, 1.75)):
    ramp(ES2, "location", "sumpit", [(0, v), (.72, v * .06 + (.05 if i == 2 else 0)), (1, 0)], i)
for s in (-1, 1):
    A, B = V((0, s * .0135, -.026)), V((.44 + .03 * s, .22 + .055 * s, .98))
    a = tube("s", [A, A.lerp(B, .5), B], lambda t: .0075 + .0075 * t, SUMPIT, 30, 12)
    b = tube("s", [A.lerp(B, .78), A.lerp(B, .9), B + (B - A) * .004], lambda t: .0140 + .0022 * t, SUMPR, 10, 12)
    o = ke(join("RAMEN_Sumpit_" + ("Depan" if s < 0 else "Belakang"), [a, b]), ES2)
    ramp(o, "rotation_euler", "sumpit", [(0, -s * .10), (.80, -s * .10), (1, 0)], 0)

# ================================================================ uap
vs, fs, al, uv = [], [], [], []
for c in range(8):
    of, q = len(vs), c * 2.39996
    bx, by = .30 * math.cos(q) * (c / 8) ** .5, .30 * math.sin(q) * (c / 8) ** .5 + .05
    w_ = V((math.cos(q * .4), math.sin(q * .4) * .5, 0))
    for i in range(31):
        t = i / 30
        for j in range(7):
            u_ = j / 3 - 1
            vs.append(V((bx + .06 * math.sin(t * 5 + q), by + .05 * math.cos(t * 4 + q), ZK + .05 + 1.15 * t)) + w_ * u_ * (.07 + .11 * t))
            al.append(math.cos(u_ * math.pi / 2) ** 2 * math.sin(math.pi * min(1, .05 + t * .95)) ** .8)
            uv.append((u_ * .35 + c * 2.7, t * .9))
    fs += grid(30, 6, of)
o = mesh("RAMEN_Uap", vs, fs, UAP)
float_attr(o, "a", al)
set_uv(o, uv)
o.visible_shadow = False
morph(o, "sedot", lambda p: V((p.x + 1.9 * max(0, p.z - ZK) ** 1.5, p.y * (1 - .5 * min(1, p.z - ZK)), ZK + (p.z - ZK) * (1 - .30 * min(1, p.z - ZK)))))
ke(o)

# ================================================================ pose
rot("kartu", y=11)
rot("head", y=-6)
store("POSE_Ayun_Kiri")
clear()
rot("kartu", y=-11)
rot("head", y=6)
store("POSE_Ayun_Kanan")
clear()
rot("kartu", x=-5, y=2)
rot("head", y=7, x=-4)                   # menikmati, kepala miring
store("POSE_Santai")
clear()
rot("kartu", x=7)
rot("head", x=6)                         # menunduk, melihat tintanya luntur
store("POSE_Nengok_Bawah")
clear()
store("POSE_Gantung")
finish("CHR_Ramen.blend")
