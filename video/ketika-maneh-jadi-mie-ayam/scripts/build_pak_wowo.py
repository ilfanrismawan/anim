"""Pak Wowo, penjual bubur galak yang berubah jadi masjid bertoa -> assets/pak_wowo/CHR_PakWowo.blend

blender -b --factory-startup -P scripts/build_pak_wowo.py
Tokoh fiktif; jangan diarahkan mirip orang nyata. Kontrol ada di custom property WOWO_Root."""
import sys
import random
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh
from mathutils.bvhtree import BVHTree
import char_lib as LB

LB.setup("CHR_PakWowo", "WOWO_Root", "pak_wowo", dict(
    blink=(.22, 0., "kelopak: 0 melotot, 1 tertutup"), mouth_open=(0., 0., "mulut terbuka"), smile=(0., 0., "senyum"),
    frown=(.6, 0., "mulut melengkung turun"), galak=(.45, 0., "alis menukik"), marah=(0., 0., "wajah memerah, urat dan rambut naik"),
    look_x=(0., -1., "lirikan"), look_y=(0., -1., "lirikan"), asap_kuping=(0., 0., "asap dari telinga"), asap_fase=(0., 0., "animasikan 0 ke 1 supaya asap menyembur"),
    jadi_masjid=(0., 0., "0 orang, 1 masjid dengan toa; pakai POSE_Tegak saat berubah"), gelombang=(0., 0., "cincin suara keluar dari corong, jalankan 0 ke 1")))
from char_lib import *
from face_lib import *

PCOL = subcollection("PROP_Centong")
H = V((0, 0, 1.235))
R = random.Random(5)
SPK = "jadi_masjid"

# ================================================================ material
ABU, HIJAU = (186, 190, 188), (24, 112, 82)
SKIN = mat("MAT_Wowo_Kulit", (172, 112, 76), .55, sss=.12, bump=.05)
mix_color(SKIN, [("marah", (206, 48, 34), .72), (SPK, HIJAU, 1)], rough=(SPK, .55, .36))
SING = mat("MAT_Wowo_Singlet", (236, 232, 220), .82, bump=.10, scale=95)
SARG = mat("MAT_Wowo_Sarung", (70, 96, 72), .8, bump=.08, scale=85)
plaid(SARG, ((62, 92, 74), (112, 64, 52), (206, 178, 112)), .70)
HAND = mat("MAT_Wowo_Handuk", (238, 234, 226), .92, bump=.30, scale=130)
HANDR = mat("MAT_Wowo_Handuk_Garis", (44, 96, 160), .92, bump=.30, scale=130)
RAMB = mat("MAT_Wowo_Rambut", (26, 22, 22), .5, bump=.08, coat=.2)
MATA = eye_material("MAT_Wowo_Mata", "../../mie_ayam_tokoh/textures/mata_mie.png", panic="marah")
LIDM = mat("MAT_Wowo_Kelopak", (150, 94, 62), .55, sss=.08, bump=.03)
mix_color(LIDM, [("marah", (176, 40, 30), .7), (SPK, HIJAU, 1)])
GAR = mat("MAT_Wowo_GarisMata", (34, 20, 16), .5, bump=0)
CATCH = mat("MAT_Wowo_Catchlight", (255, 255, 255), .2, bump=0, emit=2.2)
BIB = mat("MAT_Wowo_Bibir", (134, 70, 58), .5, bump=.03)
RONG = mat("MAT_Wowo_Rongga", (54, 12, 14), .7, bump=0)
LDH = mat("MAT_Wowo_Lidah", (196, 88, 86), .4, coat=.4)
GIGI = mat("MAT_Wowo_Gigi", (238, 228, 200), .35, bump=0, coat=.4)
URAT = mat("MAT_Wowo_Urat", (168, 30, 26), .5, bump=.02)
KARET = mat("MAT_Wowo_Sandal", (40, 88, 160), .6, bump=.05)
SOL = mat("MAT_Wowo_SandalSol", (236, 232, 222), .7, bump=.06)
TOA = mat("MAT_Toa_Corong", ABU, .40, metal=.55, bump=.03, scale=40)
TOAD = mat("MAT_Toa_Dalam", (112, 118, 122), .5, metal=.4, bump=.03)
TEMB = mat("MAT_Masjid_Tembok", (238, 230, 212), .78, bump=.06, scale=50)
TRIM = mat("MAT_Masjid_Hijau", HIJAU, .42, bump=.04, coat=.3)
LANT = mat("MAT_Masjid_Lantai", (198, 190, 176), .6, bump=.05)
EMAS = mat("MAT_Masjid_Emas", (226, 170, 58), .26, metal=1, bump=.02)
PINT = mat("MAT_Masjid_Pintu", (112, 62, 34), .5, bump=.10)
KACA = mat("MAT_Masjid_Jendela", (255, 158, 58), .4, bump=0, emit=1.1)
KABEL = mat("MAT_Toa_Kabel", (24, 24, 28), .6, bump=.03)
LOGAM = mat("MAT_Centong_Logam", (206, 208, 212), .25, metal=1, bump=.02)
KAYU = mat("MAT_Centong_Gagang", (134, 78, 44), .55, bump=.08)
BUBUR = mat("MAT_Bubur", (246, 240, 226), .30, sss=.2, bump=.06, coat=.5)

# ================================================================ rig
J = dict(S=V((.188, .005, .965)), E=V((.285, .015, .770)), W=V((.335, -.02, .585)), T=V((.350, -.03, .500)))
RIG = new_rig("WOWO_Rig")
bone("pelvis", (0, 0, .50), (0, 0, .62))
bone("spine", (0, 0, .62), (0, 0, .82), "pelvis")
bone("chest", (0, 0, .82), (0, 0, 1.00), "spine")
bone("neck", (0, 0, 1.00), (0, 0, 1.07), "chest")
bone("head", (0, 0, 1.07), (0, 0, 1.45), "neck")
FING = {}
for s, k in SIDES:
    bone("upperarm." + s, mir(J["S"], k), mir(J["E"], k), "chest")
    bone("forearm." + s, mir(J["E"], k), mir(J["W"], k), "upperarm." + s)
    bone("hand." + s, mir(J["W"], k), mir(J["T"], k), "forearm." + s)
    for i, (dy, L) in enumerate(((-.037, .062), (-.013, .070), (.011, .066), (.034, .054))):
        a = V((.351, -.03 + dy, .512))
        m, e = a + V((.003, dy * .1, -L * .5)), a + V((-.002, dy * .15, -L))
        bone(f"f{i + 1}a.{s}", mir(a, k), mir(m, k), "hand." + s)
        bone(f"f{i + 1}b.{s}", mir(m, k), mir(e, k), f"f{i + 1}a.{s}")
        FING[f"f{i + 1}{s}"] = (mir(a, k), mir(m, k), mir(e, k))
    a = V((.338, -.060, .560))
    m, e = a + V((-.004, -.028, -.022)), a + V((-.008, -.040, -.050))
    bone("tha." + s, mir(a, k), mir(m, k), "hand." + s)
    bone("thb." + s, mir(m, k), mir(e, k), "tha." + s)
    FING["th" + s] = (mir(a, k), mir(m, k), mir(e, k))
    bone("foot." + s, (.085 * k, 0, .20), (.095 * k, -.06, .03), "pelvis")
end_rig()


def bodyw(c):
    ch = sm(.74, .92, c.z)
    pe = 1 - sm(.52, .70, c.z)
    return {"pelvis": pe, "chest": ch, "spine": max(0, 1 - ch - pe)}


def kempis(p):
    """Bagian badan menyusut dan hilang di dalam bangunan."""
    d = V((p.x, p.y, 0))
    r = d.length
    if r > 1e-6:
        d *= .046 * min(1, r / .20) / r
    return V((d.x, d.y, p.z))


BADAN = []                              # objek badan yang menyusut jadi tiang (didaftarkan sebelum di-skin)


def body(o, w):
    morph(o, SPK, kempis)
    w(o)
    return o


# ================================================================ kepala
def headpt(d):
    x, y, z = d
    p = V((.186 * x, .172 * y, .196 * z))
    t = max(0, -z)
    p.x *= 1 + .10 * math.exp(-((z + .42) / .30) ** 2) - .16 * t ** 5           # pipi & rahang gembul
    p.y *= 1 + .04 * t
    if y < 0:
        g = lambda cx, cz, sx, sz: math.exp(-((p.x - cx) / sx) ** 2 - ((p.z - cz) / sz) ** 2)
        two = lambda cx, *r: g(cx, *r) + g(-cx, *r)
        dy = .006 * two(.066, .055, .034, .024) - .011 * two(.098, -.040, .040, .032) - .010 * g(0, -.160, .050, .022) + .006 * g(0, -.134, .060, .008) - .006 * g(0, .100, .11, .02)
        p.y += dy * min(1, -y * 2.5)
    return p + H


ns, nr = 160, 110
vs = [headpt((math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a))) for a in [math.pi * i / nr for i in range(nr + 1)] for b in [TAU * j / ns for j in range(ns)]]
fs = wrap(nr, ns)
BV = BVHTree.FromPolygons(vs, fs)
HD = mesh("WOWO_Kepala", vs, fs, SKIN)
weld(HD)
normals(HD)
KUB, KZ = [V((x, 0, z)) for x, z in ((.262, 0), (.292, .050), (.306, .120), (.286, .210), (.222, .300), (.126, .372), (.048, .420), (.0005, .462))], 1.03


def kubah(p):
    """Kepala -> kubah bawang. Bagian atas kepala jadi badan kubah, bagian bawah jadi alasnya."""
    d = V(((p.x - H.x) / .186, (p.y - H.y) / .172, (p.z - H.z) / .196)).normalized()
    t, az = math.acos(max(-1, min(1, d.z))), math.atan2(d.y, d.x)
    if t < 2.0:
        q = cr(KUB, 1 - t / 2.0)
        q.x *= 1 + .022 * abs(math.cos(az * 10)) * min(1, t)
    else:
        q = V((.262 * (math.pi - t) / (math.pi - 2), 0, 0))
    return V((q.x * math.cos(az), q.x * math.sin(az), KZ + q.z))


morph(HD, SPK, kubah)
rigid(HD, "head")


def F(x, z, off=0):
    h, n, _, _ = BV.ray_cast(V((x, -1, H.z + z)), V((0, 1, 0)))
    if h is None:
        h, n, _, _ = BV.find_nearest(V((x, -.1, H.z + z)))
    if n.y > 0:
        n = -n
    return h + n * off


eyes("WOWO", F, .064, .056, .0330, .0330, .0270, .105, dict(mata=MATA, kelopak=LIDM, garis=GAR, catch=CATCH), .0115)
mouth("WOWO", F, -.102, .043, dict(bibir=BIB, rongga=RONG, lidah=LDH, gigi=GIGI), open_=.085)
hidung = [ellip("h", F(0, -.012, .012), (.029, .027, .027), SKIN), ellip("h", F(0, .022, .002), (.016, .014, .034), SKIN)] + [ellip("h", F(k * .025, -.018, .005), (.017, .017, .015), SKIN) for _, k in SIDES]
hd = join("WOWO_Hidung", hidung)
mod(hd, "REMESH", True, mode="VOXEL", voxel_size=.003)
mod(hd, "SMOOTH", True, factor=.5, iterations=6)
for p in hd.data.polygons:
    p.use_smooth = True
rigid(hd, "head")

TC = H + V((0, -.150, -.104))          # pangkal corong mulut
TR, TL = .128, .30                     # radius & panjang corong
for s, k in SIDES:
    rigid(join("WOWO_Telinga_" + s, [ellip("t", H + V((k * .190, .010, .010)), (.020, .034, .046), SKIN), ellip("t", H + V((k * .203, .002, .010)), (.010, .018, .028), LIDM, seg=20)]), "head")
    # kantong mata
    rigid(tube("WOWO_KantongMata_" + s, [F(k * x, z, .002) for x, z in ((.036, .024), (.052, .014), (.074, .013), (.094, .024))], lambda t: .0015 + .0050 * max(0, math.sin(math.pi * t)), SKIN, 24, 10), "head")

    def alis(galak=0., marah=0., k=k):
        vs = []
        for i in range(25):
            t = i / 24
            g = galak + .35 * marah
            x = .022 + .084 * t - .006 * g
            z = .112 + .012 * math.sin(math.pi * t) - .004 * t + g * (-.030 * (1 - t) + .014 * t)
            w = .0130 * max(.02, math.sin(math.pi * min(1, .12 + t * .84))) ** .5 * (1 + .10 * math.sin(t * 40))
            vs += [F(k * x, z + w * math.cos(a), .003 + w * .85 * math.sin(a)) for a in [TAU * j / 12 for j in range(12)]]
        return vs
    rigid(keyed("WOWO_Alis_" + s, alis, wrap(24, 12), RAMB, {"galak": dict(galak=1.), "marah": dict(marah=1.)}), "head")

    P = [F(k * .001, -.052, .016), F(k * .026, -.056, .017), F(k * .054, -.070, .013), F(k * .080, -.092, .010), F(k * .096, -.086, .010)]
    ku = tube("WOWO_Kumis_" + s, P, lambda t: .0185 * max(.06, (1 - t ** 2.4)) * (1 + .05 * math.sin(t * 46)), RAMB, 48, 16, out=lambda p: V((0, -1, 0)))
    rigid(ku, "head")

    # urat marah di pelipis
    def urat(marah=0., k=k):
        vs = []
        for c in range(3):
            P_ = [((.070, .166), (.088, .161), (.100, .147), (.112, .142), (.124, .128)), ((.100, .147), (.110, .157), (.124, .159), (.134, .152)), ((.112, .142), (.115, .131), (.121, .121), (.122, .112))][c]
            for i in range(13):
                t = i / 12
                PP = [V((*a, 0)) for a in P_]
                q = cr(PP, t)
                T = (cr(PP, min(1, t + .02)) - cr(PP, max(0, t - .02))).normalized()
                r = (.0062 if c == 0 else .0046) * marah * (1 - .65 * t) + 1e-5
                vs += [F(k * (q.x - T.y * r * math.cos(a)), q.y + T.x * r * math.cos(a), -.002 + .003 * marah + r * .8 * math.sin(a)) for a in [TAU * j / 8 for j in range(8)]]
        return vs
    rigid(keyed("WOWO_Urat_" + s, urat, [f for c in range(3) for f in wrap(12, 8, c * 104)], URAT, {"marah": dict(marah=1.)}), "head")

# rambut: pinggir tebal + beberapa helai disisir menutupi botak (berdiri saat marah)
vs, fs = [], []
n1, n2 = 220, 22
for i in range(n2 + 1):
    for j in range(n1 + 1):
        az = math.radians(62) + math.radians(236) * j / n1                        # 0 = depan, lewat belakang
        top = 1.18 + .10 * math.sin(az * 3)
        ed = min(j, n1 - j) / n1
        top += .22 * math.exp(-(ed / .07) ** 2)
        bot = 2.02 - .40 * math.exp(-(ed / .075) ** 2)
        t = top + (bot - top) * i / n2
        d = V((math.sin(t) * math.sin(az), -math.sin(t) * math.cos(az), math.cos(t)))
        e = max(0, math.sin(math.pi * i / n2)) ** .4 * max(0, math.sin(math.pi * j / n1)) ** .3
        vs.append(headpt(d) + V((d.x, d.y, d.z)) * (.001 + .016 * e + .0026 * (math.sin(az * 44 + i * .16) + .5 * math.sin(az * 71 - i * .1)) * e))
rp_ = mesh("WOWO_RambutPinggir", vs, grid(n2, n1), RAMB)
normals(rp_)
rigid(rp_, "head")
HEL = []
for i in range(11):
    y0 = -.098 + .0185 * i
    P = []
    for q in range(8):
        a = -1.16 + 2.10 * q / 7
        d = V((math.sin(a) * .98, (y0 * (.62 + .55 * q / 7) + .012) / .172, math.cos(a))).normalized()
        P.append(headpt(d) + d * (.006 + .003 * (i % 2)))
    HEL.append((P, R.random() * 6))


def helai(marah=0.):
    vs = []
    for P, ph in HEL:
        Q = [p + V((.05 * t * math.sin(ph), .03 * math.cos(ph) * t, .19 * t ** 1.5 - .0)) * marah - V((.10 * t ** 1.5 * marah, 0, 0)) for p, t in [(p, i / 7) for i, p in enumerate(P)]]
        vs += tubegeo(Q, lambda t: .0098 * (1 - .75 * t ** 3), lambda t: .0030 * (1 - .75 * t ** 3), lambda p: p - H, 40, 8)[0]
    return vs


fs, of = [], 0
for P, _ in HEL:
    v_, f_ = tubegeo(P, lambda t: .01, lambda t: .01, lambda p: p - H, 40, 8, of)
    of += len(v_)
    fs += f_
rigid(keyed("WOWO_RambutHelai", helai, fs, RAMB, {"marah": dict(marah=1.)}), "head")

# ================================================================ badan
body(tube("WOWO_Leher", [(0, .010, .96), (0, .008, 1.02), (0, .004, 1.10)], .086, SKIN, 14, 32), lambda o: skin(o, ["chest", "neck", "head"], 3))
BODY = [(1.035, .084, .078, .008), (1.005, .140, .100, .006), (.955, .184, .124, .002), (.880, .196, .148, -.010), (.790, .208, .182, -.032), (.700, .212, .198, -.042), (.620, .196, .180, -.030), (.560, .180, .158, -.010), (.500, .172, .148, 0)]


def bp(z, a, off=0):
    e = prof(BODY, z)
    return V(((e.x + off) * math.cos(a), (e.y + off) * math.sin(a) + e.z, z))


nz, na = 60, 96
o = mesh("WOWO_Badan", [bp(1.035 - .535 * i / nz, TAU * j / na) for i in range(nz + 1) for j in range(na)], wrap(nz, na), SKIN)
normals(o)
body(o, lambda o: gz(o, bodyw))
# singlet: cangkang badan dengan potongan leher dan ketiak
nz, na = 110, 200
o = mesh("WOWO_Singlet", [bp(1.030 - .415 * i / nz, TAU * j / na, .0075 + .0022 * math.sin(TAU * j / na * 9 + i * .12) * sm(40, 90, i)) for i in range(nz + 1) for j in range(na)], wrap(nz, na), SING)
bm = bmesh.new()
bm.from_mesh(o.data)


def buang(c):
    leher = (c.x / .088) ** 2 + ((c.z - 1.035) / (.125 if c.y < 0 else .075)) ** 2 < 1
    ketiak = ((abs(c.x) - .222) / .078) ** 2 + ((c.z - .965) / .105) ** 2 < 1
    return leher or ketiak or c.z > 1.022


bmesh.ops.delete(bm, geom=[f for f in bm.faces if buang(f.calc_center_median())], context="FACES")
for _ in range(14):                     # haluskan tepi potongan
    new = {}
    for v in bm.verts:
        if v.is_boundary and v.co.z > .60:
            nb = [e.other_vert(v).co for e in v.link_edges if e.is_boundary]
            if len(nb) == 2:
                new[v] = (v.co + (nb[0] + nb[1]) * .5) / 2
    for v, c in new.items():
        v.co = c
bm.to_mesh(o.data)
bm.free()
for p in o.data.polygons:
    p.use_smooth = True
normals(o)
morph(o, SPK, kempis)
mod(o, "SOLIDIFY", thickness=.007, offset=1)
gz(o, bodyw)

# sarung
SP = [(.640, .200, .186, -.030), (.600, .200, .184, -.030), (.520, .196, .172, -.014), (.400, .192, .160, -.004), (.280, .196, .156, 0), (.165, .206, .164, 0)]
nz, na = 60, 140
vs, uvs = [], []
for i in range(nz + 1):
    z = .640 - .475 * i / nz
    e = prof(SP, z)
    for j in range(na + 1):
        a = TAU * j / na - math.pi / 2
        low = sm(.60, .20, z) if z < .6 else 0
        f = .010 * low * math.sin(a * 7 + .6) + .020 * math.exp(-((math.sin((a + math.pi / 2 - .28) / 2)) / .10) ** 2) * (.4 + .6 * low)
        vs.append(V(((e.x + f) * math.cos(a), (e.y + f) * math.sin(a) + e.z, z + .006 * math.sin(a * 3) * low)))
        uvs.append((j / na * 16, i / nz * 6))
o = mesh("WOWO_Sarung", vs, grid(nz, na), SARG)
set_uv(o, uvs)
weld(o)
normals(o)
morph(o, SPK, kempis)
mod(o, "SOLIDIFY", thickness=.008, offset=0)
rigid(o, "pelvis")
vs, uvs = [], []                        # gulungan sarung di pinggang
for i in range(13):
    b = TAU * i / 12
    for j in range(na + 1):
        a = TAU * j / na - math.pi / 2
        e = prof(SP, .628)
        rr = .020 + .004 * math.sin(a * 5)
        vs.append(V(((e.x + .006 + rr * math.cos(b)) * math.cos(a), (e.y + .006 + rr * math.cos(b)) * math.sin(a) + e.z, .622 + .018 * math.sin(a) ** 2 * (math.sin(a) < 0) * -1 + rr * 1.2 * math.sin(b))))
        uvs.append((j / na * 16, i / 12 * 1.3))
o = mesh("WOWO_Sarung_Gulungan", vs, grid(12, na), SARG)
set_uv(o, uvs)
weld(o)
normals(o)
body(o, lambda o: rigid(o, "pelvis"))

# handuk di leher: tetap tergantung di tiang setelah berubah
HP = [V(q) for q in ((.120, -.196, .740), (.116, -.178, .850), (.112, -.140, .950), (.112, -.070, 1.022), (.098, .030, 1.052), (.050, .098, 1.055), (0, .112, 1.050), (-.050, .098, 1.055), (-.098, .030, 1.052), (-.112, -.070, 1.022), (-.114, -.146, .940), (-.120, -.190, .810), (-.124, -.200, .680))]
vs, uvs, fm, fs = [], [], [], []
n_, w_ = 130, 16
for i in range(n_ + 1):
    t = i / n_
    p = cr(HP, t)
    T = (cr(HP, min(1, t + .01)) - cr(HP, max(0, t - .01))).normalized()
    out = V((p.x * .55, p.y + (.0 if p.z > 1.03 else -.10), .0 if p.z < .98 else (p.z - .98) * 4)).normalized()
    out = (out - T * out.dot(T)).normalized()
    sd = T.cross(out)
    for j in range(w_ + 1):
        u_ = j / w_ * 2 - 1
        hw = .046 + .006 * math.cos(t * TAU)
        vs.append(p + sd * u_ * hw + out * (.010 + .007 * math.sin(u_ * 5 + t * 20) * .6 - .010 * u_ * u_))
fs = grid(n_, w_)
fm = [int(i in (5, 6, 9, n_ - 6, n_ - 7, n_ - 10)) for i in range(n_) for j in range(w_)]
o = mesh("WOWO_Handuk", vs, fs, [HAND, HANDR], fm=fm)
normals(o)
morph(o, SPK, kempis)
mod(o, "SOLIDIFY", thickness=.010, offset=0)
mod(o, "SUBSURF", levels=1, render_levels=1)
gz(o, bodyw)

for s, k in SIDES:
    Sh, El, Wr, Tp = (mir(J[x], k) for x in "SEWT")
    P = [Sh + V((-k * .070, 0, .014)), Sh + V((k * .004, 0, -.004)), Sh.lerp(El, .55), El, El.lerp(Wr, .45), Wr, Wr.lerp(Tp, .25)]
    body(tube("WOWO_Lengan_" + s, P, lambda t: .062 - .022 * t + .007 * math.exp(-((t - .60) / .10) ** 2), SKIN, 60, 24), lambda o: skin(o, ["chest", "upperarm." + s, "forearm." + s, "hand." + s], 6))
    parts = [ellip("h", Wr.lerp(Tp, .62) + V((0, -.002, 0)), (.027, .050, .050), SKIN)]
    for f in ("f1", "f2", "f3", "f4", "th"):
        a, m, e = FING[f + s]
        r = .0155 if f != "th" else .0175
        parts.append(tube("h", [a.lerp(Wr, .33), a, m, e], lambda t, r=r: r * (1.05 - .16 * t), SKIN, 20, 12))
        parts.append(ellip("h", e, (r * .90,) * 3, SKIN, seg=14))
    h_ = join("WOWO_Tangan_" + s, parts)
    mod(h_, "REMESH", True, mode="VOXEL", voxel_size=.0036)
    mod(h_, "SMOOTH", True, factor=.5, iterations=5)
    for p in h_.data.polygons:
        p.use_smooth = True
    body(h_, lambda o: skin(o, ["hand." + s] + [f + x + s for f in ("f1", "f2", "f3", "f4", "th") for x in ("a.", "b.")], 7))
    # kaki menyusut; sandal jepit bergeser rapi ke depan tangga masjid
    X = .092 * k
    kk = join("WOWO_Kaki_" + s, [tube("k", [(X * .95, .012, .30), (X * .97, .012, .18), (X, .012, .07)], lambda t: .052 - .012 * t, SKIN, 20, 20), ellip("k", (X, -.030, .056), (.044, .084, .030), SKIN), ellip("k", (X, .030, .058), (.038, .042, .036), SKIN)]
              + [ellip("k", (X + k * (.026 - .0165 * i) * -1, -.108 - (.010 if i == 0 else .006 * (2 - i) if i < 3 else -.008 * (i - 2)), .046), (.0150 if i == 0 else .0105, .019, .0135), SKIN, seg=14) for i in range(5)])
    mod(kk, "REMESH", True, mode="VOXEL", voxel_size=.004)
    mod(kk, "SMOOTH", True, factor=.5, iterations=4)
    for p in kk.data.polygons:
        p.use_smooth = True
    morph(kk, SPK, lambda p: kempis(p) * 1. if p.z > .02 else V((p.x * .2, p.y * .2, p.z)))
    rigid(kk, "foot." + s)
    ft = lambda a: V((X + k * .004 + (.050 - .006 * math.sin(a)) * math.cos(a), -.028 + .116 * math.sin(a), 0))
    vv = [ft(TAU * j / 48) * 1. + V((0, 0, z)) for z in (0., .004, .016, .020, .024, .028) for j in range(48)]
    so = mesh("WOWO_Sandal_" + s, vv, wrap(5, 48) + [tuple(range(48))[::-1], tuple(range(240, 288))], [KARET, SOL], fm=[int(i >= 2) for i in range(5) for _ in range(48)] + [0, 1])
    normals(so)
    lepas = lambda p: p + V((-k * .022, -.66, 0))
    morph(so, SPK, lepas)
    rigid(so, "foot." + s)
    st = join("WOWO_Sandal_Tali_" + s, [tube("s", [(X - k * .012, -.092, .026), (X - k * .006, -.074, .080), (X + q * .030, -.030, .084), (X + q * .046, .016, .028)], .0072, KARET, 24, 10) for q in (1, -1)])
    morph(st, SPK, lepas)
    rigid(st, "foot." + s)

# ================================================================ speaker masjid


def corong(n, c0, ax0, c, ax, R_, L_):
    """Toa: corong luar melebar + kerucut dalam + rumah belakang. Tumbuh dari nol lewat jadi_masjid."""
    ax, ax0, c, c0 = V(ax).normalized(), V(ax0).normalized(), V(c), V(c0)
    pf = [(L_ * t, .030 + (R_ - .030) * (.16 * t + .84 * t ** 2.6)) for t in [i / 20 for i in range(21)]]
    luar = lathe(n + "_Luar", pf, ax, c, TOA, 72)
    bibir = ringcurve(n + "_Bibir", [c + ax * L_ + ax.to_track_quat("Z", "Y").to_matrix() @ V((R_ * math.cos(a), R_ * math.sin(a), 0)) for a in [TAU * j / 72 for j in range(72)]], .0075, TOA, k=12)
    dalam = lathe(n + "_Dalam", [(L_ * .10, .020), (L_ * .62, .026), (L_ * .66, .050), (L_ * .74, .054), (L_ * .80, .044), (L_ * .84, .018), (L_ * .85, .0001)], ax, c, TOAD, 48)
    rumah = lathe(n + "_Rumah", [(-.050, .0001), (-.048, .040), (-.030, .050), (.020, .050), (.034, .040), (.040, .030)], ax, c, TOAD, 48)
    mod(luar, "SOLIDIFY", thickness=.005, offset=0)
    for o in (luar, bibir, dalam, rumah):
        # basis = kecil tersembunyi di dalam kepala; key = ukuran penuh
        full = [v.co.copy() for v in o.data.vertices]
        pusat = c0 - ax0 * .075
        for v in o.data.vertices:
            v.co = pusat + (v.co - c) * .02
        o.shape_key_add(name="Basis")
        sk = o.shape_key_add(name=SPK, from_mix=False)
        for q, co in zip(sk.data, full):
            q.co = co
        drive(sk, "value", SPK)
        rigid(o, "head")


MX, MY = .545, -.270                    # posisi menara
TOAS = [(V((0, -.400, .955)), V((0, -1, .04)), TR, TL)] + [(V((k * (MX + .035), MY - .045, 1.215)), V((k * .62, -.78, .05)), .105, .21) for _, k in SIDES]
corong("TOA_Mulut", TC, (0, -1, 0), *TOAS[0])
for i, (s, k) in enumerate(SIDES):
    corong("TOA_Telinga_" + s, H + V((k * .170, .010, .010)), (k, -.28, .06), *TOAS[1 + i])


def tumbuh(o, basis):
    full = [v.co.copy() for v in o.data.vertices]
    for v in o.data.vertices:
        v.co = basis(v.co)
    o.shape_key_add(name="Basis")
    sk = o.shape_key_add(name=SPK, from_mix=False)
    for q, co in zip(sk.data, full):
        q.co = co
    drive(sk, "value", SPK)




def M_(o):
    """Daftarkan bagian masjid: terlipat kecil di dalam badan, mengembang saat jadi_masjid naik."""
    o.data.set_sharp_from_angle(angle=math.radians(32))
    tumbuh(o, lambda p: V((p.x * .12, p.y * .12, .175 + .24 * p.z)))
    rigid(o, "pelvis")
    return o


def box(n, c, d, m, bev=.012):
    x, y, z = (q / 2 for q in d)
    o = mesh(n, [V(c) + V((a * x, b * y, e * z)) for e in (-1, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m)
    mod(o, "BEVEL", True, width=bev, segments=3)
    normals(o)
    return o


def lengkung(w, h, n=12):
    """Garis pintu/jendela lengkung runcing, urut berlawanan jarum jam dari kiri bawah."""
    hs = h * .58
    ki = [(-w, 0)] + [(-w * (1 - (i / n) ** 1.8), hs + (h - hs) * i / n) for i in range(n + 1)]
    return ki + [(-x, z) for x, z in reversed(ki[:-1])]


def arch(n, w, h, d, m, P, at=0):
    """Panel lengkung tebal d; P(u, keluar, z) -> posisi dunia."""
    L = lengkung(w, h)
    c = len(L)
    o = mesh(n, [P(u, at + q, z) for q in (0, d) for u, z in L], [tuple(range(c)), tuple(range(c, 2 * c))] + [(i, (i + 1) % c, c + (i + 1) % c, c + i) for i in range(c)], m)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    for p in o.data.polygons:
        p.use_smooth = False
    return o


def kusen(n, w, h, r_, m, P, at=0):
    L = lengkung(w, h)
    return ringcurve(n, [P(u, at, z) for u, z in L], r_, m, k=8)


BW, BD = .430, .330                     # setengah lebar & dalam ruang utama
M_(join("MASJID_Lantai", [box("l", (0, -.02, .020), (1.26, .92, .040), LANT), box("l", (0, -.01, .058), (1.14, .80, .040), LANT), box("l", (0, -.50, .012), (.46, .10, .024), LANT, .006)]))
M_(box("MASJID_Ruang", (0, 0, .440), (BW * 2, BD * 2, .74), TEMB, .020))
M_(join("MASJID_Lis", [box("t", (0, 0, .815), (BW * 2 + .05, BD * 2 + .05, .034), TRIM, .008), box("t", (0, 0, .100), (BW * 2 + .016, BD * 2 + .016, .050), TRIM, .006)]))
depan = lambda cx, y, z0: (lambda u, q, z: V((cx + u, -y - q, z0 + z)))
blk = lambda cx, y, z0: (lambda u, q, z: V((cx - u, y + q, z0 + z)))
smp = lambda k, cy, x, z0: (lambda u, q, z: V((k * (x + q), cy + k * u, z0 + z)))
# deretan ornamen runcing di tepi atap
pg = []
for i in range(15):
    x = -BW + 2 * BW * i / 14
    pg += [arch("p", .022, .058, .016, TEMB, depan(x, BD, .830)), arch("p", .022, .058, .016, TEMB, blk(x, BD, .830))]
for i in range(1, 11):
    pg += [arch("p", .022, .058, .016, TEMB, smp(k, -BD + 2 * BD * i / 11, BW, .830)) for _, k in SIDES]
M_(join("MASJID_OrnamenAtap", pg))
# jendela depan, samping, belakang
jd = []
for P in [depan(x, BD, .28) for x in (-.335, -.245, .245, .335)] + [smp(k, y, BW, .28) for _, k in SIDES for y in (-.19, 0, .19)] + [blk(x, BD, .28) for x in (-.28, -.14, 0, .14, .28)]:
    jd += [arch("j", .032, .300, .004, KACA, P), kusen("j", .034, .304, .0065, TRIM, P, .004), tube("j", [P(0, .006, 0), P(0, .006, .15), P(0, .006, .290)], .0035, TRIM, 4, 6)] + [tube("j", [P(-.032, .006, z), P(0, .006, z), P(.032, .006, z)], .0035, TRIM, 4, 6) for z in (.06, .12, .175)]
M_(join("MASJID_Jendela", jd))
# gerbang & pintu
PD = BD + .070
g = [box("g", (0, -BD - .030, .430), (.360, .080, .720), TEMB, .012), box("g", (0, -BD - .030, .800), (.390, .100, .030), TRIM, .008)]
P = depan(0, PD, .078)
g += [arch("g", .125, .560, .004, KACA, P), kusen("g", .128, .566, .013, TRIM, P, .004), kusen("g", .150, .610, .006, EMAS, P, .002)]
for q in (-1, 1):
    g += [box("g", (q * .060, -PD - .010, .235), (.112, .016, .310), PINT, .004)] + [box("g", (q * .060, -PD - .019, z), (.078, .008, .120), PINT, .004) for z in (.160, .305)] + [ellip("g", (q * .014, -PD - .026, .235), (.008, .008, .008), EMAS, seg=12)]
g += [box("g", (0, -PD - .010, .398), (.240, .020, .016), TRIM, .004)]
M_(join("MASJID_Gerbang", g))
# leher kubah
g = [lathe("k", [(0, .0001), (0, .292), (.020, .296), (.030, .270), (.180, .262), (.190, .290), (.212, .290), (.216, .0001)], (0, 0, 1), (0, 0, .828), TEMB, 72)]
for i in range(14):
    a = TAU * (i + .5) / 14
    e1, e2 = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0))
    g += [arch("k", .024, .110, .005, KACA, lambda u, q, z, e1=e1, e2=e2: e1 * (.264 + q) + e2 * u + V((0, 0, .880 + z)))]
g += [ringcurve("k", [V((.292 * math.cos(a), .292 * math.sin(a), 1.030)) for a in [TAU * j / 72 for j in range(72)]], .010, EMAS)]
M_(join("MASJID_LeherKubah", g))


def mustaka(x, y, z, q):
    """Pucuk bola bertumpuk dan bulan sabit."""
    o = [lathe("m", [(0, .010), (.02, .020), (.035, .008), (.045, .008), (.058, .015), (.072, .006), (.11, .004)], (0, 0, 1), (0, 0, 0), EMAS, 20)]
    vs = []
    for i in range(25):                  # sabit membuka ke atas, menipis di ujung
        a = math.radians(-232 + 284 * i / 24)
        rr = .0075 * math.sin(math.pi * (i + .6) / 25.2) ** .7
        c = V((.030 * math.cos(a), 0, .138 + .030 * math.sin(a)))
        e = V((math.cos(a), 0, math.sin(a)))
        vs += [c + e * rr * math.cos(b) + V((0, rr * .7 * math.sin(b), 0)) for b in [TAU * j / 8 for j in range(8)]]
    o.append(mesh("m", vs, wrap(24, 8), EMAS))
    o = join("m", o)
    for v in o.data.vertices:
        v.co = v.co * q + V((x, y, z))
    return o


M_(mustaka(0, 0, KZ + .448, 1.25)).name = "MASJID_Mustaka"
# menara kiri kanan, tempat toa
for s, k in SIDES:
    X = k * MX
    g = [box("n", (X, MY, .115), (.150, .150, .090), TRIM, .010),
         lathe("n", [(0, .0001), (0, .058), (.46, .052), (.465, .062), (.485, .062), (.49, .050), (.90, .046), (.91, .0001)], (0, 0, 1), (X, MY, .15), TEMB, 36),
         lathe("n", [(0, .046), (.030, .090), (.046, .092), (.050, .0001)], (0, 0, 1), (X, MY, 1.030), TRIM, 36),
         lathe("n", [(0, .0001), (0, .040), (.20, .038), (.205, .060), (.222, .060), (.226, .0001)], (0, 0, 1), (X, MY, 1.080), TEMB, 32),
         lathe("n", [(0, .050), (.022, .062), (.052, .060), (.092, .038), (.122, .014), (.140, .0005)], (0, 0, 1), (X, MY, 1.302), TRIM, 36),
         mustaka(X, MY, 1.428, .75), ringcurve("n", [V((X + .088 * math.cos(a), MY + .088 * math.sin(a), 1.125)) for a in [TAU * j / 36 for j in range(36)]], .0045, EMAS)]
    g += [tube("n", [(X + .088 * math.cos(a), MY + .088 * math.sin(a), z) for z in (1.078, 1.10, 1.125)], .0035, EMAS, 2, 6) for a in [TAU * j / 12 for j in range(12)]]
    g += [arch("n", .018, .12, .004, KACA, depan(X, -MY + .053 - .003 * q, .30 + .40 * q)) for q in (0, 1)]
    M_(join("MASJID_Menara_" + s, g))
# dudukan toa depan + kabel
M_(join("MASJID_DudukanToa", [box("d", (0, -.365, .862), (.085, .070, .070), TRIM, .008), tube("d", [(0, -.35, .95), (.10, -.30, .90), (.30, -.29, .865), (.48, -.27, .90), (.50, -.26, 1.04)], .005, KABEL, 50, 8)]))

# cincin suara
GEL = bpy.data.materials.new("MAT_GelombangSuara")
GEL.use_nodes = True
GEL.surface_render_method = "BLENDED"
nt = GEL.node_tree
nt.nodes.clear()
ou, mx, tr, em, at, rp, dv = (nt.nodes.new("ShaderNode" + q) for q in ("OutputMaterial", "MixShader", "BsdfTransparent", "Emission", "Attribute", "ValToRGB", "Value"))
em.inputs[0].default_value = (1, .86, .50, 1)
em.inputs[1].default_value = 1.6
e = rp.color_ramp.elements                                                    # muncul lalu memudar
e[0].position, e[0].color = 0, (0, 0, 0, 1)
e[1].position, e[1].color = 1, (0, 0, 0, 1)
e.new(.15).color = (.75, .75, .75, 1)
e.new(.6).color = (.35, .35, .35, 1)
drive(dv.outputs[0], "default_value", "gelombang")
for a, b in ((dv.outputs[0], rp.inputs[0]), (rp.outputs[0], mx.inputs[0]), (tr.outputs[0], mx.inputs[1]), (em.outputs[0], mx.inputs[2]), (mx.outputs[0], ou.inputs[0])):
    nt.links.new(a, b)
for h, (c, ax, R_, L_) in enumerate(TOAS):
    Q = ax.normalized().to_track_quat("Z", "Y").to_matrix()
    for i in range(3 if h == 0 else 2):
        d0, d1, r0, r1 = L_ * (.45 + .25 * i), L_ + .16 + .20 * i, .025 + .025 * i, R_ * (1.2 + .40 * i)
        titik = lambda d, r_: [c + Q @ V((r_ * math.cos(a), r_ * math.sin(a), d)) for a in [TAU * j / 64 for j in range(64)]]
        o = ringcurve(f"TOA_Gelombang_{h + 1}{i + 1}", titik(d0, r0), .0045, GEL)
        b = ringcurve("sem", titik(d1, r1), .0045, GEL)
        o.shape_key_add(name="Basis")
        sk = o.shape_key_add(name="gelombang", from_mix=False)
        for q, v in zip(sk.data, b.data.vertices):
            q.co = v.co
        bpy.data.objects.remove(b)
        drive(sk, "value", "gelombang")
        o.visible_shadow = False
        rigid(o, "head")

# asap telinga
ASAP = smoke_material("MAT_AsapKuping", "asap_kuping", "asap_fase", 1.5, -9)
vs, fs, al, uvs = [], [], [], []
for s, k in SIDES:
    for c in range(3):
        of = len(vs)
        an = math.pi * c / 3
        for i in range(21):
            t = i / 20
            cc = H + V((k * (.205 + .36 * t), .01, .012 + .16 * t * t))
            for j in range(9):
                u_ = j / 8 * 2 - 1
                vs.append(cc + V((0, math.cos(an), math.sin(an))) * u_ * (.020 + .125 * t ** .8))
                al.append(math.cos(u_ * math.pi / 2) ** 2 * math.sin(math.pi * min(1, .10 + t * .90)) ** .8)
                uvs.append((u_ * .5 + c * 2.3 + k, t * 1.5))
        fs += grid(20, 8, of)
o = mesh("WOWO_AsapKuping", vs, fs, ASAP)
float_attr(o, "a", al)
set_uv(o, uvs)
o.visible_shadow = False
rigid(o, "head")

# ================================================================ centong bubur (origin = genggaman, gagang sumbu Z)
PROOT = empty("CENTONG_Root", col=PCOL, size=.12)
tube("CENTONG_Gagang", [(0, 0, -.07), (0, 0, .05), (0, 0, .15)], lambda t: .0115 - .003 * t, KAYU, 20, 14, col=PCOL)
tube("CENTONG_Batang", [(0, 0, .14), (0, 0, .24), (0, -.004, .31)], .0055, LOGAM, 16, 10, col=PCOL)
m_ = lathe("CENTONG_Mangkuk", [(0, .0001), (.004, .020), (.014, .036), (.030, .047), (.046, .050)], (0, -1, .25), (0, .006, .335), LOGAM, 40, PCOL)
mod(m_, "SOLIDIFY", thickness=.003)
b_ = lathe("CENTONG_Bubur", [(.010, .0001), (.020, .038), (.040, .046), (.050, .038), (.056, .020), (.058, .0001)], (0, -1, .25), (0, .006, .335), BUBUR, 36, PCOL)
ts = tube("CENTONG_Tetes", [(0, -.034, .300), (.002, -.042, .278), (.001, -.040, .250)], lambda t: .010 - .005 * t + .004 * t ** 4, BUBUR, 20, 12, col=PCOL)
for o in list(PCOL.objects):
    if o is not PROOT:
        o.parent = PROOT
        morph(o, SPK, lambda p: V((0, 0, 0)))
PROOT.parent = RIG
PROOT.parent_type = "BONE"
PROOT.parent_bone = "hand.R"

# wajah mengecil di permukaan depan kubah; rambut dan telinga tertelan ke dalam
PD_, PW = V((0, 0, KZ + .12)), V((0, -.300, KZ + .13))
for o in bpy.data.objects:
    if o.name.startswith(tuple("WOWO_" + q for q in ("Mata_", "Kelopak", "GarisMata", "Catchlight", "Bibir", "RonggaMulut", "Lidah", "Gigi", "Hidung", "Telinga", "KantongMata", "Alis", "Kumis", "Urat", "Rambut"))):
        for i in range(3):
            drive(o, "scale", SPK, (1, -.999), i)
            drive(o, "location", SPK, (0, .999 * (PD_ if o.name.startswith(("WOWO_Telinga", "WOWO_Rambut")) else PW)[i]), i)

exec((HERE / "wowo_poses.py").read_text(encoding="utf-8"))
finish("CHR_PakWowo.blend")
