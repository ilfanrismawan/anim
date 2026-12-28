"""Risoles raksasa isi skuter 160cc yang lumer jadi bubur lemu -> assets/risoles/CHR_Risoles.blend

blender -b --factory-startup -P scripts/build_risoles.py
Kontrol ada di custom property RISOL_Root. RISOL_Rig = rig skuternya."""
import random
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import noise
from mathutils.bvhtree import BVHTree
import char_lib as LB

LB.setup("CHR_Risoles", "RISOL_Root", "risoles", dict(
    blink=(.12, 0., "kelopak: 0 melotot, 1 tertutup"), mouth_open=(.25, 0., "mulut terbuka"), smile=(.7, 0., "senyum"),
    frown=(0., 0., "mulut melengkung turun"), kaget=(0., 0., "alis terangkat"), lesu=(0., 0., "alis turun ke luar"),
    look_x=(0., -1., "lirikan"), look_y=(0., -1., "lirikan"),
    getar=(0., -1., "risoles bergoyang; bolak-balik -1..1"), jebol=(0., 0., "0 utuh, .13 retak, 1 ujungnya pecah dan serpihan mendarat"),
    vario_keluar=(0., 0., "0 skuter sembunyi di dalam, 1 nongol separuh; naikkan bersama jebol .13-.6"),
    roda=(0., 0., "roda: 0 ke 1 = 5 putaran"), lampu=(0., 0., "lampu depan skuter"),
    asap=(0., 0., "asap knalpot"), asap_fase=(0., 0., "animasikan 0 ke 1"),
    uap=(0., 0., "uap hangat di atas risoles/bubur"), uap_fase=(0., 0., "animasikan 0 ke 1"),
    jadi_bubur=(0., 0., "risoles lumer, piring jadi mangkok bubur lemu, skuter tercebur, bendera berbalik")))
from char_lib import *
from face_lib import *

BB = "jadi_bubur"
random.seed(160)


def morph_ramp(o, fn, pts, nama="jadi_bubur"):
    if not o.data.shape_keys:
        o.shape_key_add(name="Basis")
    sk = o.shape_key_add(name=nama, from_mix=False)
    for a, b in zip(sk.data, o.data.shape_keys.reference_key.data):
        a.co = fn(b.co.copy())
    ramp(sk, "value", BB, pts)


def putihkan(m, warna, pts):
    """Campur warna dasar ke warna bubur mengikuti jadi_bubur."""
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"].inputs["Base Color"]
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    if b.links:
        nt.links.new(b.links[0].from_socket, mx.inputs[6])
    else:
        mx.inputs[6].default_value = b.default_value[:]
    mx.inputs[7].default_value = srgb(warna)
    ramp(mx.inputs[0], "default_value", BB, pts)
    nt.links.new(mx.outputs[2], b)


def belang(m, c1, c2, skala, lo=.35, hi=.65):
    """Warna dasar bernoda dari noise."""
    nt = m.node_tree
    tc, nz, rp = (nt.nodes.new("ShaderNode" + q) for q in ("Attribute", "TexNoise", "ValToRGB"))
    tc.attribute_name = "asal"
    nz.inputs["Scale"].default_value = skala
    nz.inputs["Detail"].default_value = 5
    e = rp.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = lo, srgb(c1), hi, srgb(c2)
    nt.links.new(tc.outputs["Vector"], nz.inputs["Vector"])
    nt.links.new(nz.outputs[0], rp.inputs[0])
    nt.links.new(rp.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])


# ================================================================ material
PUTIH = (250, 244, 232)
LUMER = [(.04, 0), (.40, 1)]
KULIT = mat("MAT_Risol_Kulit", (206, 128, 48), .72, sss=.08, bump=.5, scale=46)
belang(KULIT, (170, 88, 26), (232, 164, 74), 7)
REMAH = mat("MAT_Risol_Remah", (240, 184, 96), .8, bump=.1)
belang(REMAH, (196, 112, 36), (246, 190, 100), 24)
DADAR = mat("MAT_Risol_Dadar", (250, 218, 140), .6, sss=.15, bump=.06)
ISI = mat("MAT_Risol_Isi", (252, 238, 204), .35, sss=.2, bump=.12, scale=22, coat=.5)
WORTEL = mat("MAT_Risol_Wortel", (238, 124, 34), .4, sss=.1, coat=.4)
KACANG = mat("MAT_Risol_KacangPolong", (104, 170, 58), .4, sss=.1, coat=.4)
for m in (KULIT, REMAH, DADAR, ISI, WORTEL, KACANG):
    putihkan(m, PUTIH, LUMER)
BUBUR = mat("MAT_Bubur", PUTIH, .22, sss=.3, bump=.05, scale=12, coat=.7)
GULA = mat("MAT_GulaMerah", (110, 46, 14), .12, bump=0, coat=1)
ENAMEL = mat("MAT_Mangkok", (244, 242, 232), .22, bump=.02, coat=.8)
LIS = mat("MAT_Mangkok_Lis", (34, 120, 82), .25, bump=.02, coat=.8)
CABE = mat("MAT_Cabe", (66, 150, 46), .25, bump=.02, coat=.8)
LIDI = mat("MAT_Lidi", (222, 184, 120), .7)
MERAH = mat("MAT_Vario_Merah", (206, 32, 30), .3, bump=.02, coat=.7)
HITAM = mat("MAT_Vario_Hitam", (34, 34, 40), .5, bump=.04, coat=.2)
JOK = mat("MAT_Vario_Jok", (44, 40, 44), .8, bump=.12, scale=130)
BAN = mat("MAT_Vario_Ban", (26, 26, 30), .85, bump=.08)
ABU = mat("MAT_Vario_Perak", (196, 198, 204), .25, metal=.9, bump=0)
KACA = mat("MAT_Vario_Kaca", (150, 190, 214), .05, metal=.8, bump=0)
REM = mat("MAT_Vario_LampuRem", (255, 40, 30), .2, bump=0, emit=1.4)
SEIN = mat("MAT_Vario_Sein", (255, 150, 30), .2, bump=0, emit=.6)
LED = mat("MAT_Vario_Lampu", (255, 246, 220), .1, bump=0, coat=1, emit=1)
drive(LED.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], "default_value", "lampu", (.12, 9))
MATA = eye_material("MAT_Vario_Mata", "../../mie_ayam_tokoh/textures/mata_mie.png")
LIDM = mat("MAT_Vario_Kelopak", (166, 22, 24), .35, bump=.02, coat=.5)
GAR = mat("MAT_Vario_GarisMata", (30, 16, 16), .5, bump=0)
CATCH = mat("MAT_Vario_Catchlight", (255, 255, 255), .2, bump=0, emit=2.2)
BIB = mat("MAT_Vario_Bibir", (120, 14, 18), .4, bump=.02)
RONG = mat("MAT_Vario_Rongga", (40, 10, 14), .7, bump=0)
LDH = mat("MAT_Vario_Lidah", (226, 110, 110), .4, coat=.4)
GIGI = mat("MAT_Vario_Gigi", (248, 244, 232), .3, bump=0, coat=.4)
ASAP = smoke_material("MAT_Vario_Asap", "asap", "asap_fase", .8, -5)
UAP = smoke_material("MAT_Risol_Uap", "uap", "uap_fase", .55, -4)


def gambar(n, f):
    m = mat(n, (255, 255, 255), .6, bump=0)
    t, _ = img_node(m, f)
    m.node_tree.links.new(t.outputs[0], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    return m


def ke_root(o):
    o.parent = ROOT
    return o


KLT = ke_root(empty("RISOL_Goyang"))     # semua bagian risoles ikut bergoyang
drive(KLT, "rotation_euler", "getar", (0, math.radians(2.2)), 1)
drive(KLT, "location", "getar", (0, .012), 0)


def ke_kulit(o):
    o.parent = KLT
    return o


def asal(o):
    """Simpan posisi awal untuk pola warna."""
    at = o.data.attributes.new("asal", "FLOAT_VECTOR", "POINT")
    for i, v in enumerate(o.data.vertices):
        at.data[i].vector = v.co


def tertutup(o):
    """Selama utuh, isi yang menjulur ditarik ke dalam dinding."""
    sk = o.shape_key_add(name="utuh", from_mix=False)
    for a, b in zip(sk.data, o.data.shape_keys.reference_key.data):
        p = b.co.copy()
        x, z = p.x / RI[0], (p.z - CZ) / RI[1]
        n = (abs(x) ** EX + abs(z) ** EX) ** (1 / EX)
        q = min(1, .90 / max(n, 1e-4))
        a.co = V((p.x * q, p.y + .10, CZ + (p.z - CZ) * q))
    ramp(sk, "value", "jebol", [(.13, 1), (.34, 0)])


# ================================================================ risoles: terowongan berkulit tepung roti
CZ, BK = .440, 1.00                      # tinggi sumbu, ujung belakang
RO, RI = (.460, .420), (.400, .370)     # jari-jari luar dan dalam (x, z)
EX = 2.5


def arah(a):
    c, s = math.cos(a), math.sin(a)
    q = (abs(c) ** EX + abs(s) ** EX) ** (-1 / EX)
    return c * q, s * q


def bibir_y(a):
    """Tepi gigitan: lekuk gigi, bagian atas lebih habis."""
    gig = .055 * abs(math.sin(a * 3.5 + .6)) ** .7
    return -.62 + .15 * max(0, math.sin(a)) ** 1.5 - gig + .05 * noise.noise(V((math.cos(a) * 1.7, math.sin(a) * 1.7, 4)))


def kcap(f, c):
    return (1 - (1 - min(1, f / c)) ** EX) ** (1 / EX)


NS = 132
baris, jenis = [], []                    # baris: (f, jari-jari x, z, bk, mode)
for i in range(25):
    baris.append((.15 * (1 - math.cos(math.pi / 2 * i / 24)), RO, BK, 0))
for i in range(1, 72):
    baris.append((.15 + .85 * i / 71, RO, BK, 0))
TEB = 8
for i in range(1, TEB):
    u = i / TEB
    baris.append((1 + .016 * math.sin(math.pi * u), tuple(RO[q] + (RI[q] - RO[q]) * u for q in (0, 1)), BK, 1 if i <= 3 else 2))
for i in range(60):
    baris.append((1 - (1 - .05) * i / 59, RI, BK - .02, 2))


def titik(f, R_, bk, md, a):
    cx, cz = arah(a)
    k = kcap(f, .15) if md == 0 else (kcap(max(0, f - .05), .12) if md == 2 and f < 1 else 1)
    k *= 1 + .025 * math.sin(math.pi * min(1, f)) + .012 * noise.noise(V((f * 5, cx, cz)))
    p = V((R_[0] * cx * k, bk + (bibir_y(a) - bk) * f, CZ + R_[1] * cz * k))
    n = V((cx, 0, cz)).normalized()
    if md == 0:
        p += n * (.011 * noise.noise(p * 17) + .007 * noise.noise(p * 43))
    elif md == 2:
        p += n * .014 * noise.noise(p * 9)
    if p.z < .020:
        p.z = .020 + (p.z - .020) * .1
    return p


vs = [titik(*b, TAU * j / NS) for b in baris for j in range(NS)]
fm = [(0, 1, 2)[baris[i + 1][3]] for i in range(len(baris) - 1) for _ in range(NS)]


def lumer(p):
    """Posisi akhir: gumpalan rendah yang tertutup permukaan bubur."""
    x, y = p.x * .88, (p.y - .17) * .55
    r = math.hypot(x, y)
    if r > .40:
        s = (.40 + .05 * (1 - math.exp(-(r - .40) * 6))) / r
        x, y = x * s, y * s
    return V((x, y, .135 + .13 * p.z / .86 + .012 * noise.noise(p * 6)))


SL = [(0, 0), (.46, 1)]
bd = mesh("RISOL_Badan", vs, wrap(len(baris) - 1, NS), [KULIT, DADAR, ISI], fm=fm)
normals(bd)
weld(bd)
asal(bd)
morph_ramp(bd, lumer, SL)
ke_kulit(bd)
# remah tepung roti
vs, fs = [], []
for _ in range(8000):
    a, f = random.uniform(0, TAU), random.uniform(.004, .995)
    if math.sin(a) < -.80:
        continue
    p = titik(f, RO, BK, 0, a)
    Q = Euler([random.uniform(0, 6) for _ in range(3)]).to_matrix()
    e = [random.uniform(.0022, .0085) for _ in range(3)]
    of = len(vs)
    vs += [p + Q @ V((sx * e[0], sy * e[1], sz * e[2])) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    fs += [tuple(of + q for q in t) for t in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
rm = mesh("RISOL_Remah", vs, fs, REMAH)
asal(rm)
morph_ramp(rm, lumer, SL)
ke_kulit(rm)
# potongan wortel dan kacang polong di isi
g = []
for i in range(64):
    a = i * 2.39996
    f = random.uniform(.90, 1.) if i < 38 else random.uniform(.35, .9)
    p = titik(f, RI if i % 3 else tuple((x + y) / 2 for x, y in zip(RI, RO)), BK - .02, 2, a)
    if i % 3 == 0:
        p.y = bibir_y(a) - .008
    if i % 2:
        g.append(ellip("w", p, [random.uniform(.013, .017)] * 3, KACANG, seg=12))
    else:
        Q = Euler([random.uniform(0, 6) for _ in range(3)]).to_matrix()
        s = random.uniform(.013, .018)
        g.append(mesh("w", [p + Q @ V((x * s, y * s, z * s)) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], WORTEL))
        mod(g[-1], "BEVEL", True, width=.004, segments=2)
st = join("RISOL_Sayur", g)
morph_ramp(st, lumer, SL)
tertutup(st)
ke_kulit(st)
# mayo meleleh di bibir bawah
LB_ = [math.radians(200 + 140 * i / 12) for i in range(13)]
RM = [.030, .022, .034, .024, .040, .028, .044, .030, .046, .026, .036, .022, .028]
PM = [V((1.04 * RI[0] * arah(a)[0], bibir_y(a) - .012, CZ + 1.04 * RI[1] * arah(a)[1] - .004)) for a in LB_]
g = [tube("y", PM, lambda t: cr([V((r, 0, 0)) for r in RM], t).x * max(.08, math.sin(math.pi * min(1, .04 + .92 * t))) ** .4, ISI, 160, 18)]
for i in (2, 10):                 # lelehan jatuh ke piring
    p = PM[i]
    g.append(tube("y", [p + V((0, -.004, .004)), p + V((0, -.022, -.4 * (p.z - .02))), V((p.x, p.y - .034, .022))], lambda t: (.026 - .010 * math.sin(math.pi * t) + .012 * t) * max(.1, min(1, t * 5)) ** .5, ISI, 16, 14))
    g.append(ellip("y", (p.x, p.y - .045, .020), (.050 + .008 * (i % 4), .040, .013), ISI, seg=24))
for v in (my := join("RISOL_Mayo", g)).data.vertices:
    v.co.z = max(v.co.z, .0175)
morph_ramp(my, lumer, SL)
tertutup(my)
ke_kulit(my)

# ================================================================ ujung depan yang pecah jadi serpihan
YB, YF = -.80, -1.05                     # mulai membulat, ujung depan
PCH = ke_kulit(empty("RISOL_Pecahan"))
for q in range(3):                       # serpihan ikut tersedot ke bubur
    ramp(PCH, "scale", BB, [(.02, 1), (.42, .02)], q)


def tutup(u, a, dalam=False):
    """Permukaan ujung depan: u 0 di bekas gigitan, 1 di pucuk."""
    cx, cz = arah(a)
    R_ = RI if dalam else RO
    ya = bibir_y(a)
    if u < .5:
        y, k = ya + (YB - ya) * u * 2, 1.
    else:
        ph = (u - .5) * math.pi
        y, k = YB + (YF - YB) * math.sin(ph) * (.80 if dalam else 1), max(0, 1 - math.sin(ph) ** EX) ** (1 / EX)
    k *= 1 + .012 * noise.noise(V((5, cx, cz)))
    p = V((R_[0] * cx * k, y, CZ + R_[1] * cz * k))
    n = V((cx * k, -(1 - k) * 1., cz * k))
    p += n * (.014 * noise.noise(p * 9) if dalam else .011 * noise.noise(p * 17) + .007 * noise.noise(p * 43))
    if p.z < .020:
        p.z = .020 + (p.z - .020) * .1
    return p


def zig(x, s):
    """Garis retak bergerigi."""
    return .55 * math.sin(x * 15 + s * 2.3) + .30 * math.sin(x * 34 + s * 4.1) + .15 * math.sin(x * 61 + s)


NW = 6
for w in range(NW):
    for dpn in (0, 1):
        def uv2(i, j, w=w, dpn=dpn):
            """(i, j) 0..1 -> (u, sudut) dengan batas bergerigi yang sama persis dengan tetangganya."""
            def a_di(u):
                A = [TAU * (w + q) / NW + .3 + .20 * zig(u, (w + q) % NW) * (1 - u * .5) for q in (0, 1)]
                return A[0] + (A[1] - A[0]) * j
            a = a_di(.5)
            for _ in range(6):
                uc = .50 + .10 * zig(math.sin(a) * .5 + .3 * math.cos(a), 9)
                u = uc * i if not dpn else uc + (1 - uc) * i
                a = a_di(u)
            return u, a
        NU, NV = 36, 26
        gr = [[uv2(i / NU, j / NV) for j in range(NV + 1)] for i in range(NU + 1)]
        vs = [tutup(u, a, d) for d in (False, True) for r in gr for u, a in r]
        of = (NU + 1) * (NV + 1)
        fs = grid(NU, NV) + [tuple(of + q for q in t[::-1]) for t in grid(NU, NV)]
        fm = [0] * (NU * NV) + [2] * (NU * NV)
        tepi = [i * (NV + 1) for i in range(NU + 1)], [i * (NV + 1) + NV for i in range(NU + 1)], list(range(NV + 1)), [NU * (NV + 1) + j for j in range(NV + 1)]
        for t in tepi:
            for p, q in zip(t, t[1:]):
                fs.append((p, q, of + q, of + p))
                fm.append(1)
        o = mesh("p", vs, fs, [KULIT, DADAR, ISI], fm=fm)
        weld(o)
        normals(o)
        o.data.set_sharp_from_angle(angle=math.radians(48))
        asal(o)
        rv, rf = [], []
        for _ in range(430):
            u, a = uv2(random.random(), random.random())
            if math.sin(a) < -.80 and u < .7:
                continue
            p = tutup(u, a)
            Q = Euler([random.uniform(0, 6) for _ in range(3)]).to_matrix()
            e = [random.uniform(.0022, .0085) for _ in range(3)]
            k = len(rv)
            rv += [p + Q @ V((sx * e[0], sy * e[1], sz * e[2])) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
            rf += [tuple(k + q for q in t) for t in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
        r = mesh("p", rv, rf, REMAH)
        asal(r)
        c = sum((v.co for v in o.data.vertices), V()) / len(o.data.vertices)
        o = join(f"RISOL_Serpihan_{w + 1}{'ab'[dpn]}", [o, r])
        for v in o.data.vertices:
            v.co -= c
        o.parent = PCH
        o.location = c
        n = V((c.x, -.25 - .5 * dpn, c.z - CZ)).normalized()
        sg = 1 if c.x > 0 else -1
        L = V((sg * random.uniform(.50, .86), -.28 - .16 * ((w * 2 + dpn) % 5) + random.uniform(-.05, .05), .085))
        if math.hypot(L.x, L.y) > .97:
            L.x, L.y = L.x * .97 / math.hypot(L.x, L.y), L.y * .97 / math.hypot(L.x, L.y)
        md = V(((c.x + L.x) / 2 + n.x * .22, c.y - .34 - .2 * dpn, max(c.z, .45) + .20 + .25 * random.random()))
        rt = -math.atan2(c.x, c.z - CZ + 1e-4) * .92
        er = (TAU * random.choice((-1, 1)) * (random.random() > .4), rt, random.uniform(-.8, .8))
        for q in range(3):
            ramp(o, "location", "jebol", [(0, c[q]), (.12, c[q] + n[q] * .016), (.34, md[q]), (.66, L[q]), (.76, L[q] + (.045 if q == 2 else .01 * sg * (q == 0))), (.88, L[q])], q)
            ramp(o, "rotation_euler", "jebol", [(0, 0), (.12, .02 * sg), (.66, er[q]), (.76, er[q] + .10), (.88, er[q])], q)

l = bpy.data.lights.new("RISOL_CahayaRetak", "POINT")      # bocor lewat retakan sebelum jebol
l.color, l.shadow_soft_size = (1, .78, .42), .05
lo = bpy.data.objects.new("RISOL_CahayaRetak", l)
COL.objects.link(lo)
ke_kulit(lo).location = (0, -.62, .46)
ramp(l, "energy", "jebol", [(.02, 0), (.12, 55), (.20, 55), (.40, 0)])

# ================================================================ piring -> mangkok, bubur, gula merah
P0 = [(0, .012), (.35, .012), (.70, .014), (.92, .030), (1.08, .062), (1.10, .066), (1.102, .060), (1.07, .046), (.90, .012), (.70, .0005), (0, .0005)]
P1 = [(0, .060), (.22, .064), (.43, .125), (.57, .240), (.655, .400), (.670, .414), (.684, .404), (.610, .235), (.48, .085), (.33, .0005), (0, .0005)]
NP = 80


def putar_profil(P):
    q = [cr([V((r, 0, z)) for r, z in P], i / NP) for i in range(NP + 1)]
    return [V((max(1e-4, c.x) * math.cos(b), max(1e-4, c.x) * math.sin(b), max(.0004, c.z))) for c in q for b in [TAU * j / 96 for j in range(96)]]


o = mesh("RISOL_PiringMangkok", putar_profil(P0), wrap(NP, 96), [ENAMEL, LIS], fm=[1 if 4.2 < i / NP * 10 < 6.6 else 0 for i in range(NP) for _ in range(96)])
normals(o)
B1 = putar_profil(P1)
o.shape_key_add(name="Basis")
sk = o.shape_key_add(name="jadi_bubur", from_mix=False)
for v, c in zip(sk.data, B1):
    v.co = c
ramp(sk, "value", BB, [(.10, 0), (.56, 1)])
ke_root(o)


def zb(x, y):
    """Tinggi permukaan bubur."""
    r = math.hypot(x, y)
    return .352 + .012 * (1 - (r / .62) ** 2) + .007 * math.sin(r * 34 + 2 * math.atan2(y, x)) * sm(0, .12, r) * (1 - sm(.5, .62, r))


def naik(p):
    return V((p.x / .46, p.y / .46, zb(p.x / .46, p.y / .46) + (p.z - .036)))


NK = [(.26, 0), (.80, 1)]
vs = [V((.46 * .628 * i / 40 * math.cos(b) if i else 1e-5 * math.cos(b), .46 * .628 * i / 40 * math.sin(b) if i else 1e-5 * math.sin(b), .036)) for i in range(41) for b in [TAU * j / 96 for j in range(96)]]
bu = mesh("RISOL_Bubur", vs, wrap(40, 96), BUBUR)
for q in bu.data.polygons:
    if q.normal.z < 0:
        bu.data.flip_normals()
        break
morph_ramp(bu, naik, NK)
ke_root(bu)
pts = []
for i in range(91):                      # siraman gula merah melingkar
    t = i / 90
    a = -2.5 + TAU * 1.55 * t
    r = (.50 - .16 * t + .022 * math.sin(t * 31)) * .46
    pts.append(V((r * math.cos(a), r * math.sin(a), .038)))
gl = tube("RISOL_GulaMerah", pts, lambda t: .46 * (.030 + .010 * math.sin(t * 37)) * max(.06, math.sin(math.pi * min(1, .04 + t * .93))) ** .5, GULA, 220, 14, out=lambda p: V((0, 0, 1)), th=lambda t: .009)
morph_ramp(gl, naik, NK)
ke_root(gl)
# cabe rawit teman risoles, menyusut saat berubah
for i, (x, y, r) in enumerate(((.72, -.42, .5), (.80, -.28, -.2))):
    Q = Matrix.Rotation(r, 3, "Z")
    g = [tube("c", [Q @ V(q) for q in ((-.085, 0, .018), (-.03, .012, .022), (.03, .010, .022), (.085, -.012, .016))], lambda t: .019 * max(.05, math.sin(math.pi * min(1, .20 + .78 * t))) ** .6, CABE, 30, 14), tube("c", [Q @ V(q) for q in ((-.08, 0, .018), (-.105, -.004, .022), (-.13, -.018, .032))], .005, LIDI, 8, 8)]
    o = join(f"RISOL_Cabe_{i + 1}", g)
    ke_root(o).location = (x, y, .022)
    for q in range(3):
        ramp(o, "scale", BB, [(.0, 1), (.16, .001)], q)

# bendera lidi: sisi depan "RISOLES ISI: ???", berbalik jadi "PUNYA PAK WOWO"
bn = ke_root(empty("RISOL_Bendera"))
for i, q in enumerate(((.10, .16, .34), (.42, .16, .30), (.79, .24, .315))):   # ikut turun bersama kulit
    ramp(bn, "location", BB, list(zip((0, .46, .80), q)), i)
ramp(bn, "rotation_euler", BB, [(.45, 0), (.88, math.pi)], 2)
drive(bn, "rotation_euler", "getar", (0, math.radians(5)), 1)
g = [tube("RISOL_Bendera_Lidi", [(0, 0, 0), (0, 0, .2), (0, 0, .46)], .0055, LIDI, 8, 10), ellip("RISOL_Bendera_Ujung", (0, 0, .465), (.013, .013, .013), MERAH, seg=14)]
for nm, f, s in (("Isi", "bendera_isi.png", -1), ("Wowo", "bendera_wowo.png", 1)):
    vs, uv = [], []
    for i in range(21):
        for j in range(9):
            u, v = i / 20 - .5, j / 8
            vs.append(V((u * .40, .012 * math.sin(u * 7 + v) + s * .0015 - .007, .21 + .24 * v)))
            uv.append((i / 20 if s < 0 else 1 - i / 20, v))
    o = mesh("RISOL_Bendera_" + nm, vs, grid(20, 8), gambar("MAT_Bendera_" + nm, f))
    if (o.data.polygons[0].normal.y > 0) != (s > 0):
        o.data.flip_normals()
    set_uv(o, uv)
    g.append(o)
for o in g:
    o.parent = bn

# ================================================================ rig skuter di dalam dua empty (keluar, tercebur)
E1 = ke_root(empty("RISOL_Vario_Keluar"))
E1.location.z = .060
drive(E1, "location", "vario_keluar", (.36, -.89), 1)
E2 = empty("RISOL_Vario_Cebur")
E2.parent = E1
TC = [(.22, 0), (.50, .65), (.74, 1.06), (.90, 1)]
ramp(E2, "location", BB, [(a, .50 * b) for a, b in TC], 1)
ramp(E2, "location", BB, [(.22, 0), (.40, .10), (.70, -.035), (.90, 0)], 2)
ramp(E2, "rotation_euler", BB, [(a, math.radians(-20) * b) for a, b in TC], 0)
for q in range(3):
    ramp(E2, "scale", BB, [(.22, 1), (.80, .85)], q)
RIG = new_rig("RISOL_Rig")
RIG.parent = E2
bone("head", (0, .33, .13), (0, .33, .40))          # seluruh bodi; berputar di roda belakang
bone("setang", (0, -.205, .54), (0, -.205, .66), "head")
end_rig()


def loft(n, st, m, sumbu="y", seg=40, rows=40, ex=2.6):
    """st: [(posisi sepanjang sumbu, pusat sumbu lain, setengah lebar x, setengah tinggi/tebal)]"""
    P, R_ = [V((a, b, 0)) for a, b, _, _ in st], [V((c, d, 0)) for _, _, c, d in st]
    vs = []
    for i in range(rows + 1):
        p, r = cr(P, i / rows), cr(R_, i / rows)
        for j in range(seg):
            a = TAU * j / seg
            c, s = math.cos(a), math.sin(a)
            q = (abs(c) ** ex + abs(s) ** ex) ** (-1 / ex)
            x, h = max(.001, r.x) * c * q, max(.001, r.y) * s * q
            vs.append(V((x, p.x, p.y + h)) if sumbu == "y" else V((x, p.y + h, p.x)))
    fs = wrap(rows, seg) + [tuple(range(seg)), tuple(rows * seg + j for j in range(seg))]
    o = mesh(n, vs, fs, m)
    normals(o)
    return o


def objek_driven(o, pusat, path, prop, lin, idx):
    for v in o.data.vertices:
        v.co -= pusat
    o.location = pusat
    for i in idx:
        drive(o, path, prop, lin, i)


# ---------------------------------------------------------------- bodi
tameng = loft("VARIO_Tameng", [(.195, -.200, .050, .030), (.215, -.212, .085, .052), (.26, -.228, .125, .074), (.33, -.242, .156, .088), (.41, -.246, .168, .092), (.48, -.236, .156, .086), (.525, -.220, .112, .060), (.540, -.214, .050, .026)], MERAH, "z", 72, 60, 2.8)
BV = BVHTree.FromPolygons([v.co.copy() for v in tameng.data.vertices], [tuple(p.vertices) for p in tameng.data.polygons])
rigid(tameng, "head")
FZ = .405


def F(x, z, off=0):
    h, n, _, _ = BV.ray_cast(V((x, -1, FZ + z)), V((0, 1, 0)))
    if h is None:
        h, n, _, _ = BV.find_nearest(V((x, -.33, FZ + z)))
    if n.y > 0:
        n = -n
    return h + n * off


eyes("VARIO", F, .064, .022, .0430, .0480, .0380, .138, dict(mata=MATA, kelopak=LIDM, garis=GAR, catch=CATCH), .018)
mouth("VARIO", F, -.072, .036, dict(bibir=BIB, rongga=RONG, lidah=LDH, gigi=GIGI), open_=.040)
for s, k in SIDES:
    def alis(kaget=0., lesu=0., k=k):
        vs = []
        for i in range(25):
            t = i / 24
            z = .083 + .008 * math.sin(math.pi * t) + .012 * kaget + lesu * (.010 * (1 - t) - .022 * t)
            w = .0088 * max(.02, math.sin(math.pi * min(1, .12 + t * .84))) ** .5
            vs += [F(k * (.026 + .070 * t), z + w * math.cos(a), .005 + w * .9 * math.sin(a)) for a in [TAU * j / 12 for j in range(12)]]
        return vs
    rigid(keyed("VARIO_Alis_" + s, alis, wrap(24, 12), HITAM, {"kaget": dict(kaget=1.), "lesu": dict(lesu=1.)}), "head")
    rigid(ellip("VARIO_Sein_" + s, F(k * .128, -.055, .002), (.017, .009, .026), SEIN, rot=Matrix.Rotation(k * .5, 3, "Y"), seg=20), "head")
g = [loft("b", [(-.24, .165, .080, .020), (-.15, .150, .118, .030), (.0, .148, .120, .032), (.12, .170, .100, .050)], HITAM),
     loft("b", [(.020, .250, .030, .050), (.045, .270, .084, .100), (.15, .300, .112, .110), (.28, .325, .118, .098), (.40, .370, .090, .062), (.475, .405, .050, .030), (.492, .412, .012, .008)], MERAH),
     loft("b", [(.06, .165, .070, .040), (.20, .165, .082, .062), (.34, .170, .060, .050)], HITAM)]
rigid(join("VARIO_Bodi", g), "head")
rigid(loft("VARIO_Jok", [(.010, .385, .030, .018), (.035, .400, .078, .034), (.15, .420, .096, .038), (.25, .438, .098, .036), (.28, .450, .094, .038), (.40, .466, .070, .030), (.440, .464, .020, .010)], JOK), "head")
for s, k in SIDES:                       # strip samping
    rigid(tube("VARIO_Strip_" + s, [(k * .100, .06, .300), (k * .117, .15, .318), (k * .124, .28, .338), (k * .096, .40, .376), (k * .060, .465, .402)], .0065, ABU, 40, 10), "head")
g = [ellip("b", (0, .484, .398), (.044, .016, .020), REM, seg=24)] + [ellip("b", (k * .062, .455, .385), (.016, .014, .012), SEIN, seg=16) for _, k in SIDES]
rigid(join("VARIO_LampuBelakang", g), "head")
rigid(loft("VARIO_SpakborBelakang", [(.40, .330, .035, .012), (.47, .290, .036, .008), (.515, .225, .034, .006)], HITAM), "head")
vs = [V((x, .530 - .20 * (z - .225), z)) for x, z in ((.062, .222), (-.062, .222), (-.062, .268), (.062, .268))]
o = mesh("VARIO_Pelat", vs, [(0, 1, 2, 3)], gambar("MAT_Vario_Pelat", "pelat.png"))
if o.data.polygons[0].normal.y < 0:
    o.data.flip_normals()
set_uv(o, [(0, 0), (1, 0), (1, 1), (0, 1)])
rigid(o, "head")
g = [tube("b", [(-.07, .12, .115), (-.105, .20, .105), (-.118, .30, .135)], .014, ABU, 20, 12), lathe("b", [(-.12, .0001), (-.118, .026), (-.10, .036), (.09, .038), (.115, .030), (.118, .018), (.10, .015), (.099, .0001)], (-.05, 1, .30), (-.124, .37, .165), HITAM, 32), lathe("b", [(-.085, .0375), (-.083, .0395), (.02, .0410), (.022, .0385)], (-.05, 1, .30), (-.124, .37, .165), ABU, 32)]
rigid(join("VARIO_Knalpot", g), "head")
rigid(loft("VARIO_CVT", [(.06, .125, .020, .035), (.10, .125, .026, .052), (.22, .128, .026, .046), (.36, .130, .026, .050), (.40, .130, .018, .030)], ABU), "head")
for v in bpy.data.objects["VARIO_CVT"].data.vertices:
    v.co.x += .078


def roda(n, hub, b):
    R_ = .098
    g = [ringcurve("r", [hub + V((0, R_ * math.cos(a), R_ * math.sin(a))) for a in [TAU * j / 60 for j in range(60)]], .032, BAN, k=18)]
    g += [lathe("r", [(-.024, .070), (-.026, .076), (.026, .076), (.024, .070), (-.024, .070)], (1, 0, 0), hub, ABU, 48), lathe("r", [(-.030, .0001), (-.030, .020), (.030, .020), (.030, .0001)], (1, 0, 0), hub, ABU, 24)]
    for i in range(5):
        a = TAU * i / 5
        d = V((0, math.cos(a), math.sin(a)))
        g.append(tube("r", [hub + d * .015, hub + d * .045, hub + d * .073], .009, ABU, 6, 8))
    for i in range(22):                  # kembang ban
        a = TAU * i / 22
        d = V((0, math.cos(a), math.sin(a)))
        for k in (1, -1):
            g.append(ellip("r", hub + d * .1265 + V((k * .012, 0, 0)), (.010, .005, .005), BAN, seg=8))
    o = join(n, g)
    objek_driven(o, hub, "rotation_euler", "roda", (0, TAU * 5), [0])
    rigid(o, b)


HF, HB = V((0, -.340, .130)), V((0, .330, .130))
roda("VARIO_RodaDepan", HF, "setang")
roda("VARIO_RodaBelakang", HB, "head")
g = [tube("s", [(k * .046, -.340, .130), (k * .046, -.315, .20), (k * .040, -.255, .30)], .011, ABU, 12, 12) for _, k in SIDES]
vs = []
for i in range(25):                      # spakbor depan
    a = math.radians(20 + 125 * i / 24)
    w = .045 * max(.12, math.sin(math.pi * (.08 + .84 * i / 24))) ** .4
    for j in range(13):
        u = j / 6 - 1
        r = .150 - .020 * abs(u) ** 2.5
        vs.append(HF + V((w * u, -r * math.cos(a), r * math.sin(a))))
o = mesh("s", vs, grid(24, 12), MERAH)
normals(o)
mod(o, "SOLIDIFY", True, thickness=.006, offset=0)
rigid(join("VARIO_Garpu", g + [o]), "setang")
# setang, spion, lampu, speedometer
g = [ellip("h", (0, -.212, .556), (.100, .052, .040), MERAH), ellip("h", (0, -.196, .580), (.060, .034, .022), HITAM, rot=Matrix.Rotation(.5, 3, "X"), seg=24)]
for _, k in SIDES:
    g += [tube("h", [(k * .07, -.205, .562), (k * .15, -.195, .572), (k * .225, -.175, .566)], .011, ABU, 16, 12),
          tube("h", [(k * .135, -.199, .571), (k * .18, -.188, .571), (k * .232, -.172, .565)], lambda t: .0185 + .003 * math.sin(t * 40) * (t < .95), HITAM, 40, 14),
          tube("h", [(k * .12, -.215, .566), (k * .16, -.236, .562), (k * .215, -.222, .556)], .0055, ABU, 14, 8),
          tube("h", [(k * .085, -.200, .578), (k * .115, -.200, .625), (k * .150, -.205, .650)], .0055, HITAM, 14, 8),
          ellip("h", (k * .158, -.205, .662), (.045, .015, .028), MERAH, seg=24), ellip("h", (k * .158, -.194, .662), (.038, .007, .022), KACA, seg=24)]
rigid(join("VARIO_Setang", g), "setang")
rigid(ellip("VARIO_LampuDepan", (0, -.252, .556), (.050, .022, .021), LED, seg=28), "setang")
l = bpy.data.lights.new("VARIO_Sorot", "SPOT")
l.spot_size, l.spot_blend, l.color, l.shadow_soft_size = math.radians(62), .7, (1, .93, .78), .04
lo = bpy.data.objects.new("VARIO_Sorot", l)
COL.objects.link(lo)
lo.parent = RIG
lo.location = (0, -.285, .556)
lo.rotation_euler = V((0, -1, -.12)).to_track_quat("-Z", "Y").to_euler()
drive(l, "energy", "lampu", (0, 60))
# mayo yang masih menempel di skuter
g = [ellip("y", (.0, .10, .452), (.066, .060, .020), ISI), ellip("y", (.060, .13, .430), (.030, .030, .034), ISI), ellip("y", (-.052, .05, .430), (.030, .028, .030), ISI),
     ellip("y", (.075, -.215, .590), (.030, .026, .012), ISI), ellip("y", (.096, -.236, .576), (.014, .012, .022), ISI)]
rigid(join("VARIO_Mayo", g), "head")

# ================================================================ asap knalpot dan uap
def lembar(n, jalur, m, parent=None, tulang=None):
    """jalur: [(fungsi pusat(t), arah lebar, fungsi lebar(t), acak)]"""
    vs, fs, al, uv = [], [], [], []
    for c, (fp, sp, fw, sd) in enumerate(jalur):
        of = len(vs)
        for i in range(25):
            t = i / 24
            for j in range(7):
                u = j / 3 - 1
                vs.append(fp(t) + V(sp) * u * fw(t))
                al.append(math.cos(u * math.pi / 2) ** 2 * math.sin(math.pi * min(1, .06 + t * .94)) ** .8)
                uv.append((u * .35 + sd, t * .8))
        fs += grid(24, 6, of)
    o = mesh(n, vs, fs, m)
    float_attr(o, "a", al)
    set_uv(o, uv)
    o.visible_shadow = False
    if tulang:
        rigid(o, tulang)
    else:
        ke_root(o)


lembar("VARIO_Asap", [(lambda t, q=q: V((-.13 + .06 * q * t, .49 + .50 * t, .205 + .22 * t + .03 * math.sin(t * 6 + q))), sp, lambda t: .020 + .10 * t, q * 3.1) for q, sp in ((-1, (1, 0, 0)), (0, (0, -.4, 1)), (1, (.7, 0, .7)))], ASAP, tulang="head")
lembar("RISOL_Uap", [(lambda t, q=q: V((-.34 + .17 * q + .05 * math.sin(t * 5 + q * 2), .06 * math.cos(q * 2.4), .50 + 1.0 * t)), (1, .3 * (q % 2), 0), lambda t: .05 + .09 * t, q * 2.3) for q in range(5)], UAP)
ramp(bpy.data.objects["RISOL_Uap"], "location", BB, [(0, .36), (.7, 0)], 2)

# ================================================================ pose
rot("setang", z=-24)
rot("head", y=5)
store("POSE_Belok")
clear()
rot("head", x=-13)                       # roda depan terangkat
store("POSE_Ngegas")
clear()
rot("head", x=3)                         # mengerem, hidung menukik
store("POSE_Ngerem")
clear()
rot("setang", z=15)
rot("head", y=-7)                        # miring pasrah di dalam bubur
store("POSE_Pasrah")
clear()
store("POSE_Tegak")
finish("CHR_Risoles.blend")
