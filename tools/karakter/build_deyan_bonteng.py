"""Deyan Bonteng -> Assets/characters/deyan_bonteng/CHR_Deyan_Bonteng.blend

blender -b --factory-startup --python-exit-code 1 -P tools/karakter/build_deyan_bonteng.py
QA:  blender -b Assets/characters/deyan_bonteng/CHR_Deyan_Bonteng.blend --python-exit-code 1 -P tools/karakter/render_deyan_qa.py

Mahasiswa yang sedang KKN, gendut banget dan super kikir: dompetnya dirantai dan digembok. Bonteng = timun.
Kaus motif kulit bonteng, jas almamater yang tidak bisa dikancing, kartu KKN, bando + dua irisan bonteng di dahi.
Meter, Z atas, wajah ke -Y, tinggi ±1,85 m sampai ujung sulur. Prefix objek DEYAN_.

Kontrol (DEYAN_Root):
  blink .25 default, smile, mouth_open, brow_up, look_x, look_y
  masker  0 irisan bonteng di dahi .. 1 menutup mata (pakai sebagai toggle/gerak cepat)
  hp, dompet   1 tampil / 0 sembunyi (sembunyikan dompet di pose selain Dompet)
Pose (aksi di DEYAN_Rig): DEYAN_POSE_Dompet (default: dompet digembok + HP), DEYAN_POSE_Pamer (layar HP ke kamera),
DEYAN_POSE_Rebahan (telentang di lantai z=0; + masker = pura-pura tidur saat ditagih), DEYAN_POSE_Netral."""
import sys
import math
import random
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "video" / "kalo-maneh-hamil-ban-stum" / "scripts"))
from mathutils.bvhtree import BVHTree
import char_lib as LB

LB.setup("CHR_Deyan_Bonteng", "DEYAN_Root", "deyan_bonteng", dict(
    blink=(.25, 0., "kelopak: 0 melotot, .3 sayu santai, 1 merem"), smile=(.40, 0., "senyum lebar bergigi"),
    mouth_open=(0., 0., "mulut terbuka (bicara)"), brow_up=(.25, -1., "alis naik (+) / turun (-)"),
    look_x=(0., -1., "lirikan kiri-kanan"), look_y=(0., -1., "lirikan atas-bawah"),
    masker=(0., 0., "iris bonteng: 0 di dahi, 1 menutup mata"),
    hp=(1., 0., "HP tampil (1) / sembunyi (0)"), dompet=(1., 0., "dompet digembok tampil (1) / sembunyi (0)")))
from char_lib import *
LB.OUT = REPO / "Assets" / "characters" / "deyan_bonteng"

TAU = 2 * math.pi
SIDES = (("L", 1), ("R", -1))
rnd = random.Random(14)


H = V((0, 0, 1.545))

SKIN = mat("MAT_Deyan_Skin", (218, 162, 122), .55, sss=.12, bump=.02)
LID = mat("MAT_Deyan_Lid", (204, 148, 110), .55, sss=.1, bump=0)
HAIR = mat("MAT_Deyan_Hair", (34, 26, 24), .5, bump=.1, scale=90, coat=.2)
TEE = mat("MAT_Deyan_KausBontengKain", (62, 118, 58), .78, bump=.08, scale=90)
STRIPE = mat("MAT_Deyan_KausGarisKain", (158, 196, 104), .78, bump=.08, scale=90)
FLESH = mat("MAT_Deyan_KausManset", (222, 236, 186), .78, bump=.08, scale=90)
SHORT = mat("MAT_Deyan_CelanaKKN", (58, 60, 70), .8, bump=.1, scale=70)
SHORT2 = mat("MAT_Deyan_CelanaLipatan", (92, 95, 108), .8, bump=.1, scale=70)
ALMA = mat("MAT_Deyan_AlmamaterKain", (44, 78, 152), .8, bump=.08, scale=110)
ALMA2 = mat("MAT_Deyan_AlmamaterKerahKain", (28, 50, 108), .8, bump=.08, scale=110)
GOLD = mat("MAT_Deyan_Kancing", (226, 178, 70), .3, metal=1, bump=0)
LANY = mat("MAT_Deyan_Lanyard", (240, 190, 60), .7, bump=0)
CARD = mat("MAT_Deyan_KertasKartu", (250, 250, 246), .5, bump=0)
WALLET = mat("MAT_Deyan_DompetKulit", (122, 66, 36), .5, bump=.25, scale=120, coat=.2)
WALLET2 = mat("MAT_Deyan_DompetJahitan", (222, 176, 112), .7, bump=0)
CHAINM = mat("MAT_Deyan_Rantai", (196, 198, 206), .25, metal=1, bump=0)
HOLE = mat("MAT_Deyan_LubangKunci", (18, 16, 18), .5, bump=0)
BANDO = mat("MAT_Deyan_BandoKain", (250, 246, 236), .92, bump=.25, scale=160)
SOLE = mat("MAT_Deyan_SandalSol", (246, 244, 238), .6, bump=0)
STRAP = mat("MAT_Deyan_SandalTali", (54, 132, 72), .45, bump=0)
SCL = mat("MAT_Deyan_Sclera", (250, 248, 244), .18, bump=0, coat=1)
IRIS = mat("MAT_Deyan_Iris", (92, 58, 32), .2, bump=0, coat=1)
PUP = mat("MAT_Deyan_Pupil", (10, 8, 10), .15, bump=0, coat=1)
CATCH = mat("MAT_Deyan_Catch", (255, 255, 255), .2, bump=0, emit=1.5)
LASH = mat("MAT_Deyan_Lash", (20, 14, 12), .5, bump=0)
MOUTH = mat("MAT_Deyan_Mouth", (96, 30, 34), .6, bump=0)
TEETH = mat("MAT_Deyan_Teeth", (250, 248, 240), .3, bump=0, coat=.4)
BLUSH = mat("MAT_Deyan_Blush", (232, 124, 100), .6, bump=0)
SL_SKIN = mat("MAT_Deyan_IrisanKulit", (48, 104, 46), .4, bump=0, coat=.4)
SL_FLESH = mat("MAT_Deyan_IrisanDaging", (206, 230, 158), .3, sss=.15, bump=0, coat=.6)
SL_CORE = mat("MAT_Deyan_IrisanTengah", (228, 242, 196), .22, sss=.2, bump=0, coat=.8)
SL_SEED = mat("MAT_Deyan_IrisanBiji", (250, 244, 206), .3, bump=0, coat=.6)
CASE = mat("MAT_Deyan_HPCase", (246, 200, 70), .4, bump=0, coat=.3)
SCREEN = mat("MAT_Deyan_HPLayar", (24, 34, 36), .15, bump=0, emit=.6)
B_IN = mat("MAT_Deyan_HPLayarMasuk", (70, 84, 88), .3, bump=0, emit=.8)
B_OUT = mat("MAT_Deyan_HPLayarKeluar", (60, 170, 84), .3, bump=0, emit=.8)
TXT = mat("MAT_Deyan_HPLayarTeks", (255, 255, 255), .3, bump=0, emit=1.2)
LENS = mat("MAT_Deyan_HPKamera", (20, 20, 24), .15, bump=0, coat=1)
for m in (SKIN, HAIR, SCL, IRIS, PUP, LID, BLUSH, SL_SKIN, SL_FLESH, SL_CORE, SL_SEED, CASE, LENS, WALLET2, CHAINM, HOLE, GOLD):
    m["polished"] = True

# ================================================================ rig
J = dict(S=V((.262, 0, 1.225)), E=V((.450, .01, 1.015)), W=V((.555, -.02, .800)), T=V((.575, -.04, .685)),
         Hp=V((.165, 0, .66)), K=V((.180, -.005, .38)), A=V((.180, .01, .085)), Toe=V((.186, -.15, .025)))
RIG = new_rig("DEYAN_Rig")
bone("pelvis", (0, 0, .66), (0, 0, .82))
bone("spine", (0, 0, .82), (0, 0, 1.03), "pelvis")
bone("chest", (0, 0, 1.03), (0, 0, 1.30), "spine")
bone("neck", (0, 0, 1.30), (0, 0, 1.40), "chest")
bone("head", (0, 0, 1.40), (0, 0, 1.76), "neck")
for s, k in SIDES:
    bone("upperarm." + s, mir(J["S"], k), mir(J["E"], k), "chest")
    bone("forearm." + s, mir(J["E"], k), mir(J["W"], k), "upperarm." + s)
    bone("hand." + s, mir(J["W"], k), mir(J["T"], k), "forearm." + s)
    bone("thigh." + s, mir(J["Hp"], k), mir(J["K"], k), "pelvis")
    bone("shin." + s, mir(J["K"], k), mir(J["A"], k), "thigh." + s)
    bone("foot." + s, mir(J["A"], k), mir(J["Toe"], k), "shin." + s)
end_rig()

# ================================================================ kepala (tembam)


def headpt(d):
    x, y, z = d
    p = V((.176 * x, .166 * y, .184 * z))
    t = max(0, -z)
    p.x *= 1 + .16 * math.sin(math.pi * min(1, t * 1.15)) - .10 * t ** 3
    p.y *= 1 - .08 * t ** 2
    if y < 0:
        g = lambda cx, cz, sx, sz: math.exp(-((p.x - cx) / sx) ** 2 - ((p.z - cz) / sz) ** 2)
        dy = .020 * (g(.092, -.066, .05, .042) + g(-.092, -.066, .05, .042))
        dy += .012 * g(0, -.040, .011, .016) + .006 * g(0, -.012, .009, .025)
        dy -= .006 * (g(.058, .012, .030, .016) + g(-.058, .012, .030, .016))
        p.y -= dy * min(1, -y * 2)
    return p + H


ns, nr = 120, 80
vs = [headpt((math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a)))
      for a in [math.pi * i / nr for i in range(nr + 1)] for b in [TAU * j / ns for j in range(ns)]]
fs = wrap(nr, ns)
HEAD = mesh("DEYAN_Head", vs, fs, SKIN)
BV = BVHTree.FromPolygons(vs, fs)
weld(HEAD)
rigid(HEAD, "head")


def Fn(x, z):
    h, n, _, _ = BV.ray_cast(V((x, -1, H.z + z)), V((0, 1, 0)))
    if h is None:
        h, n, _, _ = BV.find_nearest(V((x, -.1, H.z + z)))
    return h, (-n if n.y > 0 else n)


def F(x, z, off=0):
    h, n = Fn(x, z)
    return h + n * off


for s, k in SIDES:
    rigid(join("DEYAN_Ear_" + s, [ellip("e", H + V((k * .176, .012, -.010)), (.020, .030, .046), SKIN, seg=16),
                                  ellip("e", H + V((k * .187, .004, -.010)), (.008, .018, .029), LID, seg=12)]), "head")
    rigid(ellip("DEYAN_Blush_" + s, F(k * .108, -.052, .0012), (.026, .004, .013), BLUSH, seg=16), "head")

# ---------------------------------------------------------------- mata
ER = V((.030, .020, .034))


def irisv(E0, look_x=0., look_y=0.):
    out = []
    ax, az = .45 * look_x, .40 * look_y
    for lay, (rad, dep) in enumerate(((.019, .0), (.0095, .0012), (.0045, .0026))):
        for i in range(7):
            th = (rad / ER.x) * .95 * i / 6
            for j in range(20):
                ph = TAU * j / 20
                d = V((math.sin(th) * math.cos(ph), -math.cos(th), math.sin(th) * math.sin(ph)))
                d = V((d.x * math.cos(ax) - d.y * math.sin(ax), d.x * math.sin(ax) + d.y * math.cos(ax), d.z))
                d = V((d.x, d.y * math.cos(az) - d.z * math.sin(az), d.y * math.sin(az) + d.z * math.cos(az)))
                p = E0 + V((d.x * ER.x, d.y * ER.y, d.z * ER.z)) * (1.015 + dep * 5)
                if lay == 2:
                    p += V((-.006, -.001, .004))
                out.append(p)
    return out


def lidv(E0, blink=0.):
    out = []
    lo = math.radians(58 + 122 * blink)
    for i in range(11):
        th = lo * i / 10
        for j in range(28):
            ph = TAU * j / 28
            d = V((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)))
            out.append(E0 + V((d.x * (ER.x + .004), d.y * (ER.y + .004), d.z * (ER.z + .004))))
    return out


for s, k in SIDES:
    E0 = F(k * .058, .012, -.009)
    rigid(ellip("DEYAN_Sclera_" + s, E0, ER, SCL, seg=32), "head")
    fs, fm = [], []
    for lay in range(3):
        f_ = wrap(6, 20, lay * 7 * 20)
        fs += f_
        fm += [lay] * len(f_)
    rigid(keyed("DEYAN_Iris_" + s, lambda look_x=0., look_y=0., E0=E0: irisv(E0, look_x, look_y), fs, [IRIS, PUP, CATCH],
                {"look_x": dict(look_x=1.), "look_y": dict(look_y=1.)}, fm=fm), "head")
    rigid(keyed("DEYAN_Lid_" + s, lambda blink=0., E0=E0: lidv(E0, blink), wrap(10, 28), [LID, LASH], {"blink": dict(blink=1.)},
                fm=[int(i >= 9) for i in range(10) for j in range(28)]), "head")

    def browv(brow_up=0., k=k):                     # alis datar = kalem
        return [F(k * x, z + .012 * brow_up, .006) for x, z in ((.030, .064), (.052, .068), (.074, .067), (.094, .059))]
    P0 = browv()
    o = keyed("DEYAN_Brow_" + s, lambda brow_up=0., k=k: tubegeo(browv(brow_up, k), lambda t: .0085 - .003 * abs(t - .4), lambda t: .006, None, 16, 10)[0],
              tubegeo(P0, lambda t: .01, lambda t: .01, None, 16, 10)[1], HAIR, {"brow_up": dict(brow_up=1.)})
    rigid(o, "head")
for o in COL.objects:                               # lirikan & alis boleh negatif
    if o.type == "MESH" and o.data.shape_keys:
        for kb in o.data.shape_keys.key_blocks:
            if kb.name in ("look_x", "look_y", "brow_up"):
                kb.slider_min = -1

MZ = -.092


def mouthv(smile=0., mouth_open=0.):
    mw = .030 + .022 * smile
    out = [F(0, MZ - .004 - .010 * smile - .010 * mouth_open, .0015)]
    for j in range(40):
        t = TAU * j / 40
        x = mw * math.cos(t)
        up = .010 * (x / mw) ** 2 * (1 + 1.3 * smile)
        h = .003 + .020 * smile + .024 * mouth_open
        out.append(F(x, MZ + up + (h * math.sin(t) if math.sin(t) < 0 else (.003 * smile + .006 * mouth_open) * math.sin(t)), .0015))
    return out


def teethv(smile=0., mouth_open=0.):
    out = []
    mw = (.030 + .022 * smile) * .80
    for i in range(21):
        x = mw * (i / 10 - 1)
        top = MZ + .010 * (x / (mw / .80)) ** 2 * (1 + 1.3 * smile) + .003 * smile + .0005
        for j in range(3):
            out.append(F(x, top - .009 * smile * j / 2 * (1 - (x / mw) ** 4), .0024))
    return out


MK = {"smile": dict(smile=1.), "mouth_open": dict(mouth_open=1.)}
rigid(keyed("DEYAN_Mouth", mouthv, [(0, 1 + (j + 1) % 40, 1 + j) for j in range(40)], MOUTH, MK), "head")
rigid(keyed("DEYAN_Teeth", teethv, grid(20, 2), TEETH, MK), "head")
rigid(ellip("DEYAN_Nose", F(0, -.042, .002), (.013, .011, .010), SKIN, seg=16), "head")

# ---------------------------------------------------------------- rambut disibak bando + sulur
BZ = .56                                            # tinggi bando (arah z pada bola)
hairs = []
cap = lambda d: d.z > .66 or (d.y > .42 and d.z > -.20)     # alas rambut supaya kulit kepala tidak bocor
dirs = [V((math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a)))
        for a in [math.pi * i / 60 for i in range(61)] for b in [TAU * j / 80 for j in range(80)]]
cf = [f for f in wrap(60, 80) if all(cap(dirs[i]) for i in f)]
hairs.append(mesh("h", [headpt(d) + d * .013 for d in dirs], cf, HAIR))
for i in range(13):                                 # helai lurus disibak dari bando ke tengkuk (beda dari ikal Abel)
    ph = math.radians(-48 + 8 * i)
    t0 = math.asin(min(1, .68 / math.cos(ph)))
    t1 = math.radians(rnd.uniform(194, 208))
    P = []
    for q in range(9):
        u = q / 8
        th = t0 + (t1 - t0) * u
        d = V((math.sin(ph), -math.cos(ph) * math.cos(th), math.cos(ph) * math.sin(th)))
        lift = .012 + (.034 - .02 * abs(ph)) * math.sin(math.pi * min(1, u * 1.5)) * (1 + .25 * (i % 2))
        P.append(headpt(d) + d * (lift + (.018 if q == 8 else 0)))
    hairs.append(tube("h", P, lambda t: .031 * (1 - .75 * max(0, t - .55) / .45) * (.75 + .25 * min(1, t * 6)), HAIR, 40, 14))
for k in (1, -1):                                   # samping: helai menyapu dari atas telinga ke belakang
    for q in range(6):
        z0 = .50 - .115 * q
        P = []
        for u in [i / 6 for i in range(7)]:
            az = math.radians(12 + 6 * (q > 2) + 58 * u)
            z = z0 - .20 * u
            r = math.sqrt(1 - z * z)
            d = V((k * r * math.cos(az), r * math.sin(az), z))
            P.append(headpt(d) + d * (.014 + .006 * u))
        hairs.append(tube("h", P, lambda t: .021 * (1 - .8 * max(0, t - .5) / .5) * (.6 + .4 * min(1, t * 5)), HAIR, 24, 12))
for k in (1, -1):
    hairs.append(tube("c", [headpt(V((k * math.sqrt(1 - .05 - z * z), -.224, z))) for z in (.46, .20, -.06)],
                      lambda t: .014 * (1 - .6 * t), HAIR, 10, 10))
rigid(join("DEYAN_Hair", hairs), "head")
cur = [V((.0, .01, H.z + .190)), V((.004, .0, H.z + .250))]        # sulur bonteng: satu ikal di ubun-ubun
for i in range(15):
    a = -math.pi / 2 + i * TAU * 1.35 / 14
    rr = .034 * (1 - i / 20)
    cur.append(V((.012 + rr * math.cos(a) + .010, -.004 - .0012 * i, H.z + .292 + rr * math.sin(a))))
rigid(tube("DEYAN_Sulur", cur, lambda t: .0115 * (1 - .55 * t), HAIR, 90, 12, out=lambda p: V((0, -1, 0))), "head")

band = []
for i in range(64):
    a = TAU * i / 64
    z = BZ - .10 * max(0, math.sin(a)) - .02
    r = math.sqrt(1 - z * z)
    d = V((r * math.cos(a), r * math.sin(a), z))
    band.append(headpt(d) + d * .008)
rigid(ringcurve("DEYAN_Bando", band, .024, BANDO, k=16), "head")

# ---------------------------------------------------------------- dua iris bonteng (dahi <-> mata)
SR, STH = .047, .0065
loc, sfs, sfm = [], [], []
rings = [(0., 1), (.30, 1), (.50, 1), (.88, 1), (.95, 1), (1., .8), (1., -.8), (.95, -1), (.5, -1), (0., -1)]
for r, w in rings:
    for j in range(40):
        a = TAU * j / 40
        loc.append(V((SR * r * math.cos(a), SR * r * math.sin(a), STH * w)))
sfs = wrap(len(rings) - 1, 40)
sfm = [m for m in (2, 2, 1, 0, 0, 0, 0, 1, 2) for _ in range(40)]
for q in range(8):                                  # biji
    a = TAU * q / 8 + .2
    off = len(loc)
    for i in range(7):
        th = math.pi * i / 6
        for j in range(10):
            ph = TAU * j / 10
            u, v = .0075 * math.cos(th), .0036 * math.sin(th) * math.cos(ph)
            loc.append(V(((SR * .40 + u) * math.cos(a) - v * math.sin(a), (SR * .40 + u) * math.sin(a) + v * math.cos(a),
                          STH + .0018 * math.sin(th) * math.sin(ph))))
    f_ = wrap(6, 10, off)
    sfs += f_
    sfm += [3] * len(f_)


def slicev(k, masker=0.):
    if masker:
        c, n = F(k * .058, .012) + V((0, -.034, 0)), V((k * .10, -1, .02)).normalized()
    else:
        h, n = Fn(k * .054, .108)
        c, n = h + n * .042, (n + V((k * .05, -.5, 0))).normalized()
    up = V((0, 0, 1))
    up = (up - n * up.dot(n)).normalized()
    rt = up.cross(n)
    return [c + rt * p.x + up * p.y + n * p.z for p in loc]


for s, k in SIDES:
    o = keyed("DEYAN_IrisanBonteng_" + s, lambda masker=0., k=k: slicev(k, masker), sfs, [SL_SKIN, SL_FLESH, SL_CORE, SL_SEED],
              {"masker": dict(masker=1.)}, fm=sfm)
    rigid(o, "head")

# ================================================================ badan gendut & kaus motif bonteng
rigid(ellip("DEYAN_DaguGanda", H + V((0, -.022, -.150)), (.128, .118, .052), SKIN, seg=32), "head")
skin(tube("DEYAN_Neck", [(0, .010, 1.27), (0, .008, 1.34), (0, .004, H.z - .10)], .090, SKIN, 6, 24), ["chest", "neck", "head"], 3)
# (z, setengah lebar, setengah tebal, geser y): perut maju ke depan
BODY = [(1.345, .092, .086, .010), (1.325, .175, .125, .010), (1.28, .255, .168, .005), (1.20, .302, .218, -.015), (1.08, .352, .288, -.050),
        (.95, .396, .348, -.080), (.84, .405, .358, -.085), (.75, .378, .325, -.065), (.70, .350, .292, -.045)]


def ringsect(n, tab, ms, bones, off=0., p=3, rows=48, seg=144, fmf=None):
    vs, zz = [], []
    P = [V(q) for q in tab]
    for i in range(rows + 1):
        q = cr(P, i / rows)
        zz.append(q[0])
        for j in range(seg):
            a = TAU * j / seg
            vs.append(V(((q[1] + off) * math.cos(a), (q[2] + off) * math.sin(a) + q[3], q[0])))
    fm = [fmf(j, zz[i]) for i in range(rows) for j in range(seg)] if fmf else None
    f_ = wrap(rows, seg)
    o = mesh(n, vs, f_, ms, fm=fm)
    normals(o)
    skin(o, bones, p)
    return vs, f_


STR = {}                                            # garis kulit bonteng, panjang selang-seling
for q in range(18):
    for w in range(3 if q % 2 else 2):
        STR[(q * 8 + w + 107) % 144] = (1.22, .73) if q % 2 else (1.13, .79)
tv, tf = ringsect("DEYAN_Kaus", BODY, [TEE, STRIPE], ["chest", "spine", "pelvis"],
                  fmf=lambda j, z: int(j in STR and STR[j][1] < z < STR[j][0]))
TB = BVHTree.FromPolygons(tv, tf)
ringsect("DEYAN_KausBawah", [(.722, .364, .306, -.054), (.70, .350, .292, -.045), (.692, .340, .284, -.043)], FLESH, ["spine", "pelvis"], .006, rows=6)
rigid(ringcurve("DEYAN_KerahKaus", [V((.094 * math.cos(a), .010 + .088 * math.sin(a), 1.342 - .014 * max(0, -math.sin(a))))
                                    for a in [TAU * i / 48 for i in range(48)]], .012, FLESH), "chest")
bump = []
while len(bump) < 40:                               # bintil bonteng di perut depan
    a, z = rnd.uniform(-2.35, -.79), rnd.uniform(.76, 1.12)
    h, n, _, _ = TB.ray_cast(V((math.cos(a), math.sin(a), z)), V((-math.cos(a), -math.sin(a), 0)))
    bump.append(ellip("b", h, (.008, .008, .008), STRIPE, seg=10))
skin(join("DEYAN_KausBintil", bump), ["chest", "spine", "pelvis"], 3)

# ---------------------------------------------------------------- jas almamater, tidak bisa dikancing
JZ0, JZ1 = 1.332, .675
JR, JS = 60, 110


def body_at(z):
    if z < BODY[-1][0]:
        return V(BODY[-1][1:])
    P = [V(q) for q in BODY]
    lo, hi = 0., 1.
    for _ in range(30):
        m_ = (lo + hi) / 2
        lo, hi = (m_, hi) if cr(P, m_)[0] > z else (lo, m_)
    q = cr(P, lo)
    return V((q[1], q[2], q[3]))


def gap(z):                                         # setengah bukaan depan (derajat)
    return 26 + 14 * (1 - sm(.84, 1.20, z)) + 10 * sm(1.27, 1.335, z) if z > .84 else 40 + 6 * (1 - sm(.675, .84, z))


def jpt(z, a, off=.016):
    b = body_at(z)
    return V(((b.x + off) * math.cos(a), (b.y + off) * math.sin(a) + b.z, z))


jv = []
for i in range(JR + 1):
    z = JZ0 + (JZ1 - JZ0) * i / JR
    g = math.radians(gap(z))
    for j in range(JS + 1):
        jv.append(jpt(z, -math.pi / 2 + g + (TAU - 2 * g) * j / JS))
jf = grid(JR, JS)
jas = mesh("DEYAN_Almamater", jv, jf, ALMA)
normals(jas)
JB = BVHTree.FromPolygons(jv, jf)
mod(jas, "SOLIDIFY", True, thickness=.012, offset=1)
skin(jas, ["chest", "spine", "pelvis"], 3)
for s, k in SIDES:                                  # kerah lapel + tepi depan
    E = [jpt(z, -math.pi / 2 + k * math.radians(gap(z) + 1), .030) for z in [JZ0 - (JZ0 - JZ1) * i / 14 for i in range(15)]]
    skin(tube("DEYAN_AlmamaterLapel_" + s, E, lambda t: .011 + .034 * math.sin(math.pi * min(1, .12 + t * 1.75)) * (t < .52), ALMA2, 80, 14,
              out=lambda p: V((p.x, p.y + .06, 0)), th=lambda t: .008), ["chest", "spine", "pelvis"], 3)
rigid(tube("DEYAN_AlmamaterKerah", [jpt(JZ0 + .016, -math.pi / 2 + math.radians(34 + (360 - 68) * i / 16), .014) for i in range(17)],
           lambda t: .024, ALMA2, 60, 14, out=lambda p: V((p.x, p.y, .05)), th=lambda t: .009), "chest")
btn = []
for i in range(3):                                  # kancing nganggur di satu sisi
    z = 1.04 - .11 * i
    btn.append(ellip("k", jpt(z, -math.pi / 2 + math.radians(gap(z) + 6), .030), (.013, .008, .013), GOLD, seg=16))
skin(join("DEYAN_AlmamaterKancing", btn), ["chest", "spine", "pelvis"], 3)


def fontmesh(t, size, m, fn):
    cu = bpy.data.curves.new("t", "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y = t, size, "CENTER", "CENTER"
    cu.offset = size * .018
    o = bpy.data.objects.new("t", cu)
    COL.objects.link(o)
    upd()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    for v in me.vertices:
        v.co = fn(v.co.x, v.co.y)
    me.materials.clear()
    me.materials.append(m)
    q = bpy.data.objects.new("t", me)
    COL.objects.link(q)
    return q


def backpt(x, z, off):                              # x = kanan pembaca dari belakang
    h, _, _, _ = JB.ray_cast(V((-x, 1.2, z)), V((0, -1, 0)))
    return h + V((0, off, 0))


o = fontmesh("KKN", .20, FLESH, lambda x, y: backpt(x, 1.07 + y, .021))
o.name = "DEYAN_AlmamaterTeksKKN"
skin(o, ["chest", "spine"], 3)

# ---------------------------------------------------------------- lanyard + kartu panitia


def tsurf(x, z, off):
    h, _, _, _ = TB.ray_cast(V((x, -1.2, z)), V((0, 1, 0)))
    return h + V((0, -off, 0))


CZ = 1.035
for s, k in SIDES:
    rigid(tube("DEYAN_Lanyard_" + s, [V((k * .092, .030, 1.362)), V((k * .098, -.050, 1.350))] +
               [tsurf(k * x, z, .008) for x, z in ((.090, 1.29), (.062, 1.21), (.032, 1.14), (.006, CZ + .066))],
               lambda t: .010, LANY, 50, 10, out=lambda p: V((p.x * .3, -1, .5)), th=lambda t: .003), "chest")


def cardpt(x, y, off):
    c0, c1 = tsurf(0, CZ + .06, 0), tsurf(0, CZ - .06, 0)
    up = (c0 - c1).normalized()
    n = V((1, 0, 0)).cross(up)
    return (c0 + c1) / 2 + V((x, 0, 0)) + up * y + n * off


def card(hw, hh, r, n0, n1, m, cy=0):
    pts = []
    for q, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for i in range(7):
            a = math.pi / 2 * (q + i / 6)
            pts.append((sx * (hw - r) + r * math.cos(a), cy + sy * (hh - r) + r * math.sin(a)))
    c = len(pts)
    o = mesh("c", [cardpt(x, y, n) for n in (n0, n1) for x, y in pts],
             [tuple(range(c))[::-1], tuple(range(c, 2 * c))] + [(i, (i + 1) % c, c + (i + 1) % c, c + i) for i in range(c)], m)
    for p in o.data.polygons:
        p.use_smooth = False
    return o


rigid(join("DEYAN_KartuKKN", [card(.050, .066, .008, .010, .016, CARD), card(.050, .017, .006, .016, .0172, ALMA2, .049),
                              fontmesh("KKN", .046, ALMA2, lambda x, y: cardpt(x, y + .006, .0168)),
                              fontmesh("DEYAN", .020, ALMA2, lambda x, y: cardpt(x, y - .038, .0168))]), "chest")

# ---------------------------------------------------------------- celana, lengan, kaki
ringsect("DEYAN_CelanaAtas", [(.80, .330, .270, -.040), (.72, .335, .270, -.030), (.62, .318, .225, -.005), (.54, .262, .165, .0)], SHORT, ["pelvis"], 0, rows=14)
for s, k in SIDES:
    Sh, El, Wr, Tp = (mir(J[x], k) for x in "SEWT")
    skin(tube("DEYAN_AlmamaterLengan_" + s, [Sh + V((-k * .070, 0, .000)), Sh.lerp(El, .35), El, El.lerp(Wr, .88)],
              lambda t: .098 + .016 * math.sin(math.pi * min(1, t * 1.5)) - .026 * t, ALMA, 30, 26), ["chest", "upperarm." + s, "forearm." + s], 3)
    skin(tube("DEYAN_AlmamaterManset_" + s, [El.lerp(Wr, .80), El.lerp(Wr, .92)], .079, ALMA2, 4, 26), ["forearm." + s], 3)
    skin(tube("DEYAN_Arm_" + s, [El.lerp(Wr, .62), El.lerp(Wr, .8), Wr], lambda t: .056 - .008 * t, SKIN, 12, 18), ["forearm." + s], 3)
    hd = Wr.lerp(Tp, .5)
    rigid(join("DEYAN_Hand_" + s, [ellip("h", hd, (.034, .050, .062), SKIN, seg=20),
                                   tube("h", [hd + V((-k * .004, -.030, .020)), hd + V((-k * .010, -.056, .002)), hd + V((-k * .014, -.060, -.020))],
                                        lambda t: .018 - .004 * t, SKIN, 10, 12)]), "hand." + s)
    Hp, K, A, Toe = (mir(J[x], k) for x in ("Hp", "K", "A", "Toe"))
    skin(tube("DEYAN_CelanaKaki_" + s, [Hp + V((0, 0, .02)), K, K.lerp(A, .74)], lambda t: .172 - .060 * t, SHORT, 24, 28),
         ["pelvis", "thigh." + s, "shin." + s], 3)
    skin(tube("DEYAN_CelanaLipat_" + s, [K.lerp(A, .66), K.lerp(A, .80)], .120, SHORT2, 4, 28), ["shin." + s], 3)
    skin(tube("DEYAN_Leg_" + s, [K, K.lerp(A, .6), A], lambda t: .080 - .016 * t, SKIN, 14, 18), ["shin." + s], 3)
    rigid(join("DEYAN_Sandal_" + s, [ellip("s", A + V((0, -.046, -.070)), (.072, .128, .014), SOLE, seg=24),
                                     ellip("s", A + V((0, -.038, -.034)), (.060, .106, .040), SKIN, seg=20),
                                     tube("s", [A + V((-.062, .000, -.056)), A + V((-.040, -.056, .002)), A + V((0, -.112, -.022))], .009, STRAP, 14, 8),
                                     tube("s", [A + V((.062, .000, -.056)), A + V((.040, -.056, .002)), A + V((0, -.112, -.022))], .009, STRAP, 14, 8)]), "foot." + s)

# ================================================================ HP (telapak kanan; layar menghadap +X saat istirahat)
Wr, Tp = mir(J["W"], -1), mir(J["T"], -1)
PC = Wr.lerp(Tp, .5) + V((.044, 0, -.034))
UX, UY, UN = V((0, -1, 0)), V((0, 0, -1)), V((1, 0, 0))


def slab(cx, cy, hw, hh, r, n0, n1, m, seg=8):
    """Kotak bersudut bulat di bidang layar."""
    pts = []
    for q, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for i in range(seg + 1):
            a = math.pi / 2 * (q + i / seg)
            pts.append((cx + sx * (hw - r) + r * math.cos(a), cy + sy * (hh - r) + r * math.sin(a)))
    c = len(pts)
    vs = [PC + UX * x + UY * y + UN * n for n in (n0, n1) for x, y in pts]
    o = mesh("s", vs, [tuple(range(c))[::-1], tuple(range(c, 2 * c))] + [(i, (i + 1) % c, c + (i + 1) % c, c + i) for i in range(c)], m)
    for p in o.data.polygons:
        p.use_smooth = False
    return o


HPP = [slab(0, 0, .049, .094, .013, -.006, .005, CASE), slab(0, 0, .045, .090, .010, .005, .0056, SCREEN),
       slab(.027, .068, .014, .018, .006, -.0085, -.006, LENS)]
for cx, cy, w, m, t in ((-.011, .058, .031, B_IN, "iuran mana?"), (.018, .030, .024, B_OUT, "besok ya"),
                        (-.008, .002, .034, B_IN, "iuran mana??"), (.008, -.026, .035, B_OUT, "dompet hilang")):
    HPP += [slab(cx, cy, w, .0115, .006, .0056, .0062, m),
            fontmesh(t, .0098, TXT, lambda x, y, cx=cx, cy=cy: PC + UX * (cx + x) + UY * (cy + y) + UN * .0066)]
hp = join("DEYAN_HP", HPP)
rigid(hp, "hand.R")


# ================================================================ pose
def turun(s):
    k = 1 if s == "L" else -1
    aim("upperarm." + s, (k * 1.0, .05, -1))
    aim("forearm." + s, (k * .62, -.15, -1))


def attach(o, b):
    """o dibuat di posisi dunia saat pose aktif -> dikembalikan ke posisi istirahat tulang b."""
    upd()
    M = RIG.pose.bones[b].matrix @ RIG.data.bones[b].matrix_local.inverted()
    o.data.transform(M.inverted())
    rigid(o, b)


clear()
turun("L")
turun("R")
store("DEYAN_POSE_Netral")

clear()                                             # layar HP ke kamera
turun("L")
aim("upperarm.R", (-.80, -.40, -.45))
aim("forearm.R", (-.12, -.50, 1))
aim("hand.R", (.04, -.12, 1), (0, 1, 0))
rot("head", x=-2, z=5, y=4)
store("DEYAN_POSE_Pamer")

clear()                                             # telentang
pb = RIG.pose.bones["pelvis"]
rot("pelvis", x=-90)
pb.matrix = Matrix.Translation(V((0, 0, .292 - pb.head.z))) @ pb.matrix
upd()
for s, k in SIDES:
    aim("thigh." + s, (k * .30, -1, -.36))
    aim("shin." + s, (k * .10, -1, -.16))
for s, k in SIDES:
    aim("upperarm." + s, (k, .20, -.28))
    aim("forearm." + s, (k * .80, .60 if k < 0 else -.45, -.12))
rot("head", x=14)
store("DEYAN_POSE_Rebahan")

clear()                                             # default: dompet di tangan kiri, HP di tangan kanan
aim("upperarm.L", (.62, -.55, -.62))
aim("forearm.L", (-.28, -1, .42))
aim("hand.L", (-.20, -1, .05), (0, 0, -1))
aim("upperarm.R", (-.70, -.35, -.75))
aim("forearm.R", (.16, -.75, .85))
aim("hand.R", (.18, -.60, .85), (0, -.85, -.6))
rot("head", x=3, z=-4)
upd()
pb = RIG.pose.bones["hand.L"]
C = pb.head.lerp(pb.tail, .62) + V((0, -.005, .100))   # dompet berdiri di telapak, muka ke -Y


def box(hw, hh, r, y0, y1, m, cx=0, cz=0, bev=0):
    pts = []
    for q, (sx, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for i in range(7):
            a = math.pi / 2 * (q + i / 6)
            pts.append((cx + sx * (hw - r) + r * math.cos(a), cz + sz * (hh - r) + r * math.sin(a)))
    c = len(pts)
    o = mesh("d", [C + V((x, y, z)) for y in (y0, y1) for x, z in pts],
             [tuple(range(c)), tuple(range(c, 2 * c))[::-1]] + [(i, c + i, c + (i + 1) % c, (i + 1) % c) for i in range(c)], m)
    normals(o)
    if bev:
        mod(o, "BEVEL", True, width=bev, segments=3)
    return o


W_, Z_ = .092, .068
dp = [box(W_, Z_, .016, -.021, -.001, WALLET, bev=.006), box(W_, Z_, .016, .001, .021, WALLET, bev=.006)]
for i in range(26):                                 # jahitan keliling
    u = i / 26 * 4
    q, f = int(u), (u - int(u)) * 2 - 1
    x, z = ((f * .074, .056), (.080, -f * .050), (-f * .074, -.056), (-.080, f * .050))[q]
    dp.append(ellip("d", C + V((x, -.0212, z)), (.0050, .0012, .0014) if q % 2 == 0 else (.0014, .0012, .0050), WALLET2, seg=8))
for k in (1, -1):                                   # rantai menyilang, ujungnya melingkar ke belakang
    dp.append(chain("d", [C + V((k * .099, .012, .040)), C + V((k * .096, -.020, .036)), C + V((k * .045, -.030, .017)), C + V((0, -.032, 0)),
                          C + V((-k * .045, -.030, -.017)), C + V((-k * .096, -.020, -.036)), C + V((-k * .099, .012, -.040))], .0098, .0030, CHAINM))
dp += [box(.030, .025, .007, -.056, -.034, GOLD, cz=-.014, bev=.004),
       tube("d", [C + V((.019 * math.cos(a), -.045, .010 + .026 * max(0, math.sin(a)))) for a in [math.pi * i / 12 for i in range(13)]], .0052, CHAINM, 30, 12),
       ellip("d", C + V((0, -.0565, -.009)), (.0062, .0016, .0062), HOLE, seg=16), box(.0026, .008, .001, -.0580, -.0555, HOLE, cz=-.018)]
dompet = join("DEYAN_Dompet", dp)
attach(dompet, "hand.L")
store("DEYAN_POSE_Dompet")

for o, pr in ((hp, "hp"), (dompet, "dompet")):
    for path in ("hide_render", "hide_viewport"):
        drive(o, path, pr, lin=(1, -1))
finish("CHR_Deyan_Bonteng.blend")
