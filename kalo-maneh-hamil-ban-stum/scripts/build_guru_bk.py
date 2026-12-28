"""Guru BK (pria paruh baya, clay/stylized) sebelum berubah jadi bel sekolah -> assets/guru_bk/CHR_GuruBK.blend

blender -b --factory-startup --python-exit-code 1 -P scripts/build_guru_bk.py
Rig & proporsi diturunkan dari Abel (build_abel.py), tinggi ±1,62 m (skala di scene bebas). Wajah ke -Y.
Ciri yang sama dengan bel (CHR_BelGuruBK): kacamata hitam bulat, kumis tebal, lanyard biru + kartu ID polos.
Seragam khaki generik (tanpa logo/tulisan), celana panjang gelap, sepatu pantofel. Prefix objek GBK_.
Kontrol GBK_Root: blink, smile, mouth_open, brow_up (-1 = alis menukik marah), look_x, look_y, gembung (badan & perut menggembung).
Pose (GBK_Rig): POSE_Netral, POSE_Tunjuk (menunjuk ke depan, tangan kiri di pinggang), POSE_Marah (default: dua tangan di pinggang)."""
import sys
import random
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils.bvhtree import BVHTree
import char_lib as LB

LB.setup("CHR_GuruBK", "GBK_Root", "guru_bk", dict(
    blink=(.10, 0., "kelopak: 0 melotot, 1 tertutup"), smile=(0., 0., "senyum"),
    mouth_open=(.3, 0., "mulut terbuka (membentak)"), brow_up=(-1., -1., "alis naik (+) / menukik marah (-)"),
    look_x=(0., -1., "lirikan kiri-kanan"), look_y=(0., -1., "lirikan atas-bawah"),
    gembung=(0., 0., "badan menggembung sebelum berubah jadi bel")))
from char_lib import *

TAU = 2 * math.pi
SIDES = (("L", 1), ("R", -1))
H = V((0, 0, 1.50))
rnd = random.Random(21)

SKIN = mat("MAT_GBK_Skin", (196, 140, 104), .55, sss=.12, bump=.02)
HAIR = mat("MAT_GBK_Hair", (46, 40, 38), .5, bump=.1, scale=90, coat=.2)
GREY = mat("MAT_GBK_Uban", (150, 146, 144), .55, bump=.1, scale=90)
KHAKI = mat("MAT_GBK_Khaki", (178, 150, 102), .78, bump=.08, scale=90)
KHAKI_D = mat("MAT_GBK_KhakiTua", (150, 124, 82), .78, bump=.08, scale=90)
PANTS = mat("MAT_GBK_Celana", (46, 44, 48), .75, bump=.08, scale=80)
SHOE = mat("MAT_GBK_Pantofel", (16, 14, 16), .22, bump=0, coat=.8)
BELT = mat("MAT_GBK_Sabuk", (26, 22, 20), .4, bump=0, coat=.4)
GOLD = mat("MAT_GBK_Gesper", (214, 176, 80), .25, metal=1, bump=0)
BLK = mat("MAT_GBK_Black", (18, 18, 22), .3, bump=0, coat=.5)
LAN = mat("MAT_GBK_Lanyard", (30, 90, 170), .5, bump=0)
CARD = mat("MAT_GBK_IDCard", (250, 250, 250), .4, bump=0)
PEN = mat("MAT_GBK_Pulpen", (30, 60, 160), .3, bump=0, coat=.5)
BTN = mat("MAT_GBK_Kancing", (236, 230, 214), .3, bump=0, coat=.5)
SCL = mat("MAT_GBK_Sclera", (250, 248, 244), .18, bump=0, coat=1)
IRIS = mat("MAT_GBK_Iris", (70, 44, 26), .2, bump=0, coat=1)
PUP = mat("MAT_GBK_Pupil", (10, 8, 10), .15, bump=0, coat=1)
CATCH = mat("MAT_GBK_Catch", (255, 255, 255), .2, bump=0, emit=1.5)
LID = mat("MAT_GBK_Lid", (180, 124, 92), .55, sss=.1, bump=0)
LASH = mat("MAT_GBK_Lash", (20, 14, 12), .5, bump=0)
MOUTH = mat("MAT_GBK_Mouth", (96, 30, 34), .6, bump=0)
TEETH = mat("MAT_GBK_Teeth", (250, 248, 240), .3, bump=0, coat=.4)
RED = mat("MAT_GBK_Merah", (220, 70, 60), .6, bump=0)
for m in (SKIN, HAIR, SCL, IRIS, PUP, LID):
    m["polished"] = True

# ================================================================ rig (dari Abel, pinggul sedikit lebih lebar)
J = dict(S=V((.19, 0, 1.285)), E=V((.27, .01, 1.04)), W=V((.30, -.01, .83)), T=V((.315, -.02, .73)),
         Hp=V((.095, 0, .86)), K=V((.100, -.005, .48)), A=V((.100, .01, .085)), Toe=V((.105, -.14, .025)))
RIG = new_rig("GBK_Rig")
bone("pelvis", (0, 0, .84), (0, 0, .96))
bone("spine", (0, 0, .96), (0, 0, 1.12), "pelvis")
bone("chest", (0, 0, 1.12), (0, 0, 1.30), "spine")
bone("neck", (0, 0, 1.30), (0, 0, 1.37), "chest")
bone("head", (0, 0, 1.37), (0, 0, 1.72), "neck")
for s, k in SIDES:
    bone("upperarm." + s, mir(J["S"], k), mir(J["E"], k), "chest")
    bone("forearm." + s, mir(J["E"], k), mir(J["W"], k), "upperarm." + s)
    bone("hand." + s, mir(J["W"], k), mir(J["T"], k), "forearm." + s)
    bone("thigh." + s, mir(J["Hp"], k), mir(J["K"], k), "pelvis")
    bone("shin." + s, mir(J["K"], k), mir(J["A"], k), "thigh." + s)
    bone("foot." + s, mir(J["A"], k), mir(J["Toe"], k), "shin." + s)
end_rig()

# ================================================================ kepala (lebih lebar, rahang kotak, pipi tembam)


def headpt(d, gembung=0.):
    x, y, z = d
    p = V((.164 * x, .156 * y, .172 * z))
    t = max(0, -z)
    p.x *= 1 - .12 * t ** 1.8 + .10 * gembung * t
    p.y *= 1 - .05 * t ** 2
    if y < 0:
        g = lambda cx, cz, sx, sz: math.exp(-((p.x - cx) / sx) ** 2 - ((p.z - cz) / sz) ** 2)
        dy = (.014 + .030 * gembung) * (g(.080, -.065, .045, .040) + g(-.080, -.065, .045, .040))   # pipi
        dy += .016 * g(0, -.040, .014, .018) + .007 * g(0, -.012, .010, .025)                      # hidung besar
        dy -= .006 * (g(.060, .012, .030, .016) + g(-.060, .012, .030, .016))
        p.y -= dy * min(1, -y * 2)
    return p + H


ns, nr = 120, 80
SPH = [(math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a))
       for a in [math.pi * i / nr for i in range(nr + 1)] for b in [TAU * j / ns for j in range(ns)]]
fs = wrap(nr, ns)
vs = [headpt(d) for d in SPH]
HEAD = mesh("GBK_Head", vs, fs, SKIN)
BV = BVHTree.FromPolygons(vs, fs)
weld(HEAD)
rigid(HEAD, "head")


def F(x, z, off=0):
    h, n, _, _ = BV.ray_cast(V((x, -1, H.z + z)), V((0, 1, 0)))
    if h is None:
        h, n, _, _ = BV.find_nearest(V((x, -.1, H.z + z)))
    if n.y > 0:
        n = -n
    return h + n * off


for s, k in SIDES:
    rigid(join("GBK_Ear_" + s, [ellip("e", H + V((k * .162, .010, -.010)), (.022, .032, .048), SKIN, seg=16),
                                ellip("e", H + V((k * .172, .002, -.010)), (.008, .020, .030), LID, seg=12)]), "head")

# ---------------------------------------------------------------- mata
ER = V((.029, .019, .032))


def irisv(E0, look_x=0., look_y=0.):
    out = []
    ax, az = .45 * look_x, .40 * look_y
    for lay, (rad, dep) in enumerate(((.017, .0), (.0085, .0012), (.004, .0026))):
        for i in range(7):
            th = (rad / ER.x) * .95 * i / 6
            for j in range(20):
                ph = TAU * j / 20
                d = V((math.sin(th) * math.cos(ph), -math.cos(th), math.sin(th) * math.sin(ph)))
                d = V((d.x * math.cos(ax) - d.y * math.sin(ax), d.x * math.sin(ax) + d.y * math.cos(ax), d.z))
                d = V((d.x, d.y * math.cos(az) - d.z * math.sin(az), d.y * math.sin(az) + d.z * math.cos(az)))
                p = E0 + V((d.x * ER.x, d.y * ER.y, d.z * ER.z)) * (1.015 + dep * 5)
                if lay == 2:
                    p += V((-.006, -.001, .008))
                out.append(p)
    return out


def lidv(E0, blink=0.):
    out = []
    lo = math.radians(70 + 110 * blink)                     # kelopak sedikit turun: tampang galak
    for i in range(11):
        th = lo * i / 10
        for j in range(28):
            ph = TAU * j / 28
            d = V((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)))
            out.append(E0 + V((d.x * (ER.x + .004), d.y * (ER.y + .004), d.z * (ER.z + .004))))
    return out


EYE = {}
for s, k in SIDES:
    E0 = F(k * .060, .012, -.009)
    EYE[s] = E0
    rigid(ellip("GBK_Sclera_" + s, E0, ER, SCL, seg=32), "head")
    fs, fm = [], []
    for lay in range(3):
        f_ = wrap(6, 20, lay * 7 * 20)
        fs += f_
        fm += [lay] * len(f_)
    rigid(keyed("GBK_Iris_" + s, lambda look_x=0., look_y=0., E0=E0: irisv(E0, look_x, look_y), fs, [IRIS, PUP, CATCH],
                {"look_x": dict(look_x=1.), "look_y": dict(look_y=1.)}, fm=fm), "head")
    rigid(keyed("GBK_Lid_" + s, lambda blink=0., E0=E0: lidv(E0, blink), wrap(10, 28), [LID, LASH], {"blink": dict(blink=1.)},
                fm=[int(i >= 9) for i in range(10) for j in range(28)]), "head")

    def browv(brow_up=0., k=k):                             # alis tebal; brow_up -1 = ujung dalam turun (marah)
        pts = ((.026, .070), (.050, .080), (.076, .080), (.098, .070))
        return [F(k * x, z + .014 * brow_up * (1 - 1.3 * t) * (1 if brow_up > 0 else 1.4), .007) for t, (x, z) in [(i / 3, p) for i, p in enumerate(pts)]]
    P0 = browv()
    o = keyed("GBK_Brow_" + s, lambda brow_up=0., k=k: tubegeo(browv(brow_up, k), lambda t: .012 - .003 * abs(t - .4), lambda t: .008, None, 16, 10)[0],
              tubegeo(P0, lambda t: .01, lambda t: .01, None, 16, 10)[1], HAIR, {"brow_up": dict(brow_up=1.)})
    o.data.shape_keys.key_blocks["brow_up"].slider_min = -1
    rigid(o, "head")

# kacamata bulat hitam (sama dengan bel)
gl = []
for s, k in SIDES:
    E0 = EYE[s]
    c = E0 + V((0, -.034, .002))
    gl.append(ringcurve("g", [c + V((.040 * math.cos(a), 0, .034 * math.sin(a))) for a in [TAU * i / 40 for i in range(40)]], .0042, BLK))
    gl.append(tube("g", [c + V((k * .040, 0, .010)), H + V((k * .160, -.030, .018)), H + V((k * .166, .040, .010))], .0035, BLK, 12, 8))
mid = (EYE["L"] + EYE["R"]) / 2 + V((0, -.040, .010))
gl.append(tube("g", [mid + V((-.022, .004, 0)), mid + V((0, -.002, .006)), mid + V((.022, .004, 0))], .0035, BLK, 8, 8))
rigid(join("GBK_Kacamata", gl), "head")


def mouthv(smile=0., mouth_open=0.):
    mw = .034 + .012 * smile + .006 * mouth_open
    out = [F(0, -.100 - .016 * mouth_open, .0015)]
    for j in range(40):
        t = TAU * j / 40
        x = mw * math.cos(t)
        up = (.010 * (1 + 1.3 * smile) - .016 * (1 - smile)) * (x / mw) ** 2        # default cemberut
        h = .003 + .016 * smile + .030 * mouth_open
        z = -.096 + up + (h * math.sin(t) if math.sin(t) < 0 else (.003 * smile + .008 * mouth_open) * math.sin(t))
        out.append(F(x, z, .0015))
    return out


MK = {"smile": dict(smile=1.), "mouth_open": dict(mouth_open=1.)}
rigid(keyed("GBK_Mouth", mouthv, [(0, 1 + (j + 1) % 40, 1 + j) for j in range(40)], MOUTH, MK), "head")


def teethv(smile=0., mouth_open=0.):
    out = []
    mw = (.034 + .012 * smile) * .70
    for i in range(21):
        x = mw * (i / 10 - 1)
        top = -.096 + .003 * smile + .008 * mouth_open - .0005
        for j in range(3):
            out.append(F(x, top - .008 * mouth_open * j / 2 * (1 - (x / mw) ** 4), .0024))
    return out


rigid(keyed("GBK_Teeth", teethv, grid(20, 2), TEETH, MK), "head")
rigid(ellip("GBK_Nose", F(0, -.045, .002), (.018, .014, .014), SKIN, seg=16), "head")
# kumis tebal melengkung (sama dengan bel)
rigid(join("GBK_Kumis", [tube("k", [F(k * .004, -.070, .006), F(k * .036, -.076, .010), F(k * .058, -.094, .008)],
                              lambda t: .013 - .007 * t, HAIR, 14, 10) for k in (1, -1)]), "head")

# ---------------------------------------------------------------- rambut: botak tengah, sisa di samping & belakang, uban
hairs = []
N = 520
for i in range(N):
    z = 1 - 2 * (i + .5) / N
    r = math.sqrt(1 - z * z)
    a = i * 2.39996
    d = V((r * math.cos(a), r * math.sin(a), z))
    if z < -.20 or z > .62 or d.y < -.30:
        continue
    if z > .30 and d.y < .25 and abs(d.x) < .70:          # ubun-ubun & dahi botak
        continue
    c = headpt(d) + d * .010
    s = rnd.uniform(.022, .028)
    uban = abs(d.x) > .75 and d.y < .1 and z > -.05         # uban di pelipis
    hairs.append(ellip("h", c, (s, s, s * .7), GREY if uban else HAIR, seg=10))
rigid(join("GBK_Hair", hairs), "head")
rigid(join("GBK_Rambut3Helai", [tube("r", [H + V((.03 * q - .03, -.02, .172)), H + V((.03 * q - .02, -.05, .190)), H + V((.03 * q + .01, -.09, .182))],
                                      .0022, HAIR, 12, 6) for q in range(3)]), "head")     # 3 helai sisiran (gag)

# ================================================================ badan & seragam khaki
skin(tube("GBK_Neck", [(0, .006, 1.26), (0, .006, 1.33), (0, .004, 1.40)], .060, SKIN, 6, 20), ["chest", "neck", "head"], 3)


def torsov(tab, off=0., gembung=0.):
    vs = []
    for z, rx, ry, belly in tab:
        for j in range(56):
            a = TAU * j / 56
            sy = math.sin(a)
            b = (belly + .05 * gembung) * max(0, -sy) ** 1.5      # perut buncit hanya di depan (-Y)
            g = 1 + .25 * gembung
            vs.append(V(((rx + off) * g * math.cos(a), ((ry + off) * g + b) * sy + .008, z)))
    return vs


SHIRT = [(1.335, .066, .062, 0), (1.318, .135, .098, 0), (1.290, .212, .120, 0), (1.240, .222, .130, .005), (1.12, .218, .136, .030),
         (1.00, .226, .138, .060), (.90, .226, .140, .052), (.84, .220, .138, .030), (.80, .218, .136, .020)]


def ringsect(n, tab, m, bones, off=0., p=3):
    o = keyed(n, lambda gembung=0.: torsov(tab, off, gembung), wrap(len(tab) - 1, 56), m, {"gembung": dict(gembung=1.)})
    normals(o)
    skin(o, bones, p)
    return o


ringsect("GBK_Kemeja", SHIRT, KHAKI, ["chest", "spine", "pelvis"])


def front(z, x=0., off=.004):
    """titik di permukaan depan kemeja pada ketinggian z (interpolasi tabel)."""
    for (z0, rx0, ry0, b0), (z1, rx1, ry1, b1) in zip(SHIRT, SHIRT[1:]):
        if z1 <= z <= z0:
            t = (z0 - z) / (z0 - z1)
            ry, b, rx = ry0 + (ry1 - ry0) * t, b0 + (b1 - b0) * t, rx0 + (rx1 - rx0) * t
            u = min(.95, abs(x) / rx)
            return V((x, -(ry + b) * math.sqrt(1 - u * u) - off + .008, z))
    return V((x, -.15, z))


# kerah runcing, kancing, saku dada + pulpen, papan nama polos, epolet
kr = []
for k in (1, -1):
    kr.append(tube("c", [V((k * .060, .030, 1.345)), V((k * .062, -.040, 1.330)), V((k * .030, -.085, 1.290)), V((k * .012, -.094, 1.262))],
                   lambda t: .016 - .006 * t, KHAKI_D, 16, 8))
rigid(join("GBK_Kerah", kr), "chest")
skin(join("GBK_Kancing", [ellip("b", front(z), (.008, .004, .008), BTN, seg=12) for z in (1.22, 1.13, 1.04, .95, .87)]), ["chest", "spine", "pelvis"], 3)
skin(join("GBK_GarisKancing", [tube("p", [front(1.27, 0, .002), front(1.05, 0, .002), front(.82, 0, .002)], .006, KHAKI_D, 20, 6)]), ["chest", "spine", "pelvis"], 3)
pc = front(1.17, .095, .004)
rigid(join("GBK_SakuDada", [ellip("s", pc, (.042, .006, .046), KHAKI_D, seg=18),
                            ellip("s", pc + V((0, -.004, .040)), (.044, .007, .012), KHAKI_D, seg=14),
                            tube("s", [pc + V((.018, -.006, .030)), pc + V((.018, -.007, .080))], .0045, PEN, 6, 8),
                            ellip("s", pc + V((.018, -.008, .082)), (.005, .005, .005), BLK, seg=8)]), "chest")
rigid(join("GBK_PapanNama", [ellip("n", front(1.18, -.095, .004), (.040, .004, .012), BLK, seg=14)]), "chest")
for s, k in SIDES:
    Sh = mir(J["S"], k)
    rigid(tube("GBK_Epolet_" + s, [Sh + V((-k * .110, -.010, .040)), Sh + V((-k * .010, -.010, .050))], .012, KHAKI_D, 6, 10), "chest")
# lanyard biru + kartu ID polos
ln = [front(1.30, .055, .010), front(1.18, .045, .020), front(1.05, 0, .026)]
lnL = [front(1.30, -.055, .010), front(1.18, -.045, .020), front(1.05, 0, .026)]
rigid(join("GBK_Lanyard", [tube("l", ln, .0045, LAN, 12, 6), tube("l", lnL, .0045, LAN, 12, 6)]), "chest")
cardc = front(.98, 0, .030)
rigid(join("GBK_IDCard", [ellip("c", cardc, (.034, .004, .046), CARD, seg=16),
                          ellip("c", cardc + V((0, -.004, .012)), (.014, .002, .017), SKIN, seg=12),
                          ellip("c", cardc + V((0, -.004, -.026)), (.022, .002, .004), RED, seg=10)]), "chest")

# celana panjang + sabuk
ringsect("GBK_CelanaAtas", [(.84, .222, .140, .020), (.78, .214, .136, .010), (.72, .206, .128, 0)], PANTS, ["pelvis"], .006)
ringsect("GBK_Sabuk", [(.845, .226, .143, .022), (.815, .226, .143, .020)], BELT, ["pelvis"], .010)
rigid(ellip("GBK_Gesper", front(.83, 0, .016), (.026, .006, .018), GOLD, seg=14), "pelvis")
for s, k in SIDES:
    Sh, El, Wr, Tp = (mir(J[x], k) for x in "SEWT")
    skin(tube("GBK_Lengan_" + s, [Sh + V((-k * .040, 0, -.012)), Sh.lerp(El, .45), Sh.lerp(El, .80)],
              lambda t: (.068 + .016 * math.sin(math.pi * min(1, t * 1.6))) * (1 - .05 * t), KHAKI, 14, 22), ["chest", "upperarm." + s], 3)
    skin(tube("GBK_Arm_" + s, [Sh, El, Wr], lambda t: .050 - .010 * t, SKIN, 20, 16), ["upperarm." + s, "forearm." + s], 3)
    hd = Wr.lerp(Tp, .5)
    rigid(join("GBK_Hand_" + s, [ellip("h", hd, (.027, .040, .054), SKIN, seg=18),
                                 tube("h", [hd + V((-k * .004, -.024, .020)), hd + V((-k * .006, -.044, .002)), hd + V((-k * .004, -.048, -.018))], lambda t: .013 - .003 * t, SKIN, 10, 10)]), "hand." + s)
    if k < 0:
        rigid(tube("GBK_Jam", [Wr + V((0, 0, .032)), Wr + V((0, 0, .012))], .040, BLK, 2, 20), "forearm." + s)
    Hp, K, A, Toe = (mir(J[x], k) for x in ("Hp", "K", "A", "Toe"))
    skin(tube("GBK_CelanaKaki_" + s, [Hp + V((k * .018, 0, .02)), Hp.lerp(K, .5), K, K.lerp(A, .5), A + V((0, 0, .02))],
              lambda t: .104 - .030 * t, PANTS, 20, 22), ["pelvis", "thigh." + s, "shin." + s], 3)
    rigid(join("GBK_Pantofel_" + s, [ellip("s", A + V((0, -.050, -.058)), (.054, .118, .030), SHOE, seg=22),
                                     ellip("s", A + V((0, -.050, -.082)), (.056, .122, .008), BLK, seg=22)]), "foot." + s)

# ================================================================ pose


def hips():
    """dua tangan di pinggang (siku keluar)."""
    for s, k in SIDES:
        aim("upperarm." + s, (k * .80, .10, -.55))
        aim("forearm." + s, (-k * .65, -.30, -.70))
        aim("hand." + s, (-k * .50, -.20, -.80), (k, 0, 0))


clear()
aim("upperarm.L", (.30, .05, -1))
aim("forearm.L", (.25, -.10, -1))
aim("upperarm.R", (-.30, .05, -1))
aim("forearm.R", (-.25, -.10, -1))
store("POSE_Netral")

clear()
hips()
aim("upperarm.R", (-.35, -1, .15))
aim("forearm.R", (-.10, -1, .20))
aim("hand.R", (0, -1, .10), (0, 0, 1))
rot("chest", x=8)
rot("head", x=-6, z=6)
store("POSE_Tunjuk")

clear()
hips()
rot("spine", x=6)
rot("chest", x=6)
rot("head", x=-8)
store("POSE_Marah")
finish("CHR_GuruBK.blend")
