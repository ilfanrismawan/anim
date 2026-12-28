"""Abel Gehu v2 (cowok remaja, clay/stylized) yang MEMEGANG gehu hidup lama -> assets/abel/CHR_Abel.blend

blender -b --factory-startup --python-exit-code 1 -P scripts/build_abel.py
Butuh assets/gehu_toge/SET_PohonToge_AbelGehu.blend (gehu hidup lama di-append dari sana; file set tidak diubah).
Meter, Z atas, wajah ke -Y, tinggi ±1,62 m. Prefix objek baru ABL_ (ABEL_* = gehu lama yang dipegang).
Kontrol ABEL_Root: blink, smile, mouth_open, brow_up, look_x, look_y.
Gehu yang dipegang: GEHU_Root (wave, smile, blink tetap jalan), menempel di tulang hand.R.
Pose (ABEL_Rig): POSE_Netral, POSE_Lambai (pegang gehu + melambai), POSE_Pamer (menyodorkan gehu ke kamera), POSE_Pegang (default)."""
import sys
import random
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils.bvhtree import BVHTree
import char_lib as LB

LB.setup("CHR_Abel", "ABEL_Root", "abel", dict(
    blink=(.10, 0., "kelopak: 0 melotot, 1 tertutup"), smile=(.35, 0., "senyum lebar bergigi"),
    mouth_open=(0., 0., "mulut terbuka (bicara)"), brow_up=(0., -1., "alis naik (+) / turun (-)"),
    look_x=(0., -1., "lirikan kiri-kanan"), look_y=(0., -1., "lirikan atas-bawah")))
from char_lib import *

TAU = 2 * math.pi
SIDES = (("L", 1), ("R", -1))
H = V((0, 0, 1.50))
rnd = random.Random(9)

SKIN = mat("MAT_Abel_Skin", (226, 172, 134), .55, sss=.12, bump=.02)
HAIR = mat("MAT_Abel_Hair", (40, 28, 22), .5, bump=.1, scale=90, coat=.2)
TEE = mat("MAT_Abel_KaosKuningGehu", (236, 184, 92), .78, bump=.08, scale=90)
CRUST = mat("MAT_Abel_KaosCoklatGehu", (150, 88, 40), .78, bump=.08, scale=90)
SHORT = mat("MAT_Abel_CelanaCargo", (98, 104, 76), .8, bump=.1, scale=70)
POCK = mat("MAT_Abel_SakuCargo", (84, 90, 64), .8, bump=.1, scale=70)
SOCK = mat("MAT_Abel_KausKaki", (246, 246, 242), .85, bump=.06, scale=120)
SANDAL = mat("MAT_Abel_SandalSol", (40, 90, 170), .5, bump=0)
STRAP = mat("MAT_Abel_SandalTali", (250, 250, 250), .45, bump=0)
SILV = mat("MAT_Abel_Perak", (210, 210, 218), .22, metal=1, bump=0)
BAND = mat("MAT_Abel_GelangHitam", (24, 24, 28), .5, bump=0)
SCL = mat("MAT_Abel_Sclera", (250, 248, 244), .18, bump=0, coat=1)
IRIS = mat("MAT_Abel_Iris", (110, 66, 30), .2, bump=0, coat=1)
PUP = mat("MAT_Abel_Pupil", (10, 8, 10), .15, bump=0, coat=1)
CATCH = mat("MAT_Abel_Catch", (255, 255, 255), .2, bump=0, emit=1.5)
LID = mat("MAT_Abel_Lid", (214, 160, 124), .55, sss=.1, bump=0)
LASH = mat("MAT_Abel_Lash", (20, 14, 12), .5, bump=0)
MOUTH = mat("MAT_Abel_Mouth", (96, 30, 34), .6, bump=0)
TEETH = mat("MAT_Abel_Teeth", (250, 248, 240), .3, bump=0, coat=.4)
BLUSH = mat("MAT_Abel_Blush", (236, 130, 110), .6, bump=0)
for m in (SKIN, HAIR, SCL, IRIS, PUP, LID, BLUSH):
    m["polished"] = True                                    # kulit/rambut/mata tetap clay bersih

# ================================================================ rig
J = dict(S=V((.17, 0, 1.285)), E=V((.245, .01, 1.04)), W=V((.285, -.01, .83)), T=V((.30, -.02, .73)),
         Hp=V((.085, 0, .86)), K=V((.092, -.005, .48)), A=V((.095, .01, .085)), Toe=V((.10, -.13, .025)))
RIG = new_rig("ABEL_Rig")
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

# ================================================================ kepala


def headpt(d):
    x, y, z = d
    p = V((.158 * x, .152 * y, .178 * z))
    t = max(0, -z)
    p.x *= 1 - .30 * t ** 1.8                    # rahang mengecil
    p.y *= 1 - .08 * t ** 2
    if y < 0:
        g = lambda cx, cz, sx, sz: math.exp(-((p.x - cx) / sx) ** 2 - ((p.z - cz) / sz) ** 2)
        dy = .010 * (g(.075, -.060, .04, .035) + g(-.075, -.060, .04, .035))            # pipi
        dy += .012 * g(0, -.040, .011, .016) + .006 * g(0, -.012, .009, .025)           # hidung
        dy -= .006 * (g(.060, .012, .030, .016) + g(-.060, .012, .030, .016))           # rongga mata
        p.y -= dy * min(1, -y * 2)
    return p + H


ns, nr = 120, 80
vs = [headpt((math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a)))
      for a in [math.pi * i / nr for i in range(nr + 1)] for b in [TAU * j / ns for j in range(ns)]]
fs = wrap(nr, ns)
HEAD = mesh("ABL_Head", vs, fs, SKIN)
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
    rigid(join("ABL_Ear_" + s, [ellip("e", H + V((k * .156, .010, -.010)), (.020, .030, .044), SKIN, seg=16),
                                ellip("e", H + V((k * .166, .002, -.010)), (.008, .018, .028), LID, seg=12)]), "head")
    rigid(ellip("ABL_Blush_" + s, F(k * .088, -.052, .0012), (.024, .004, .012), BLUSH, seg=16), "head")

# ---------------------------------------------------------------- mata (dua)
ER = V((.031, .020, .036))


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
                    p += V((-.006, -.001, .008))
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
    E0 = F(k * .060, .012, -.009)
    rigid(ellip("ABL_Sclera_" + s, E0, ER, SCL, seg=32), "head")
    fs, fm = [], []
    for lay in range(3):
        f_ = wrap(6, 20, lay * 7 * 20)
        fs += f_
        fm += [lay] * len(f_)
    rigid(keyed("ABL_Iris_" + s, lambda look_x=0., look_y=0., E0=E0: irisv(E0, look_x, look_y), fs, [IRIS, PUP, CATCH],
                {"look_x": dict(look_x=1.), "look_y": dict(look_y=1.)}, fm=fm), "head")
    rigid(keyed("ABL_Lid_" + s, lambda blink=0., E0=E0: lidv(E0, blink), wrap(10, 28), [LID, LASH], {"blink": dict(blink=1.)},
                fm=[int(i >= 9) for i in range(10) for j in range(28)]), "head")

    def browv(brow_up=0., k=k):
        return [F(k * x, z + .012 * brow_up * (1 - .4 * t), .006) for t, (x, z) in
                [(i / 3, p) for i, p in enumerate(((.030, .066), (.052, .074), (.076, .073), (.096, .064)))]]
    P0 = browv()
    o = keyed("ABL_Brow_" + s, lambda brow_up=0., k=k: tubegeo(browv(brow_up, k), lambda t: .0085 - .003 * abs(t - .4), lambda t: .006, None, 16, 10)[0],
              tubegeo(P0, lambda t: .01, lambda t: .01, None, 16, 10)[1], HAIR, {"brow_up": dict(brow_up=1.)})
    o.data.shape_keys.key_blocks["brow_up"].slider_min = -1
    rigid(o, "head")


def mouthv(smile=0., mouth_open=0.):
    mw = .030 + .022 * smile
    out = [F(0, -.088 - .010 * smile - .010 * mouth_open, .0015)]
    for j in range(40):
        t = TAU * j / 40
        x = mw * math.cos(t)
        up = .010 * (x / mw) ** 2 * (1 + 1.3 * smile)
        h = .003 + .020 * smile + .024 * mouth_open
        z = -.084 + up + (h * math.sin(t) if math.sin(t) < 0 else (.003 * smile + .006 * mouth_open) * math.sin(t))
        out.append(F(x, z, .0015))
    return out


MK = {"smile": dict(smile=1.), "mouth_open": dict(mouth_open=1.)}
rigid(keyed("ABL_Mouth", mouthv, [(0, 1 + (j + 1) % 40, 1 + j) for j in range(40)], MOUTH, MK), "head")


def teethv(smile=0., mouth_open=0.):
    out = []
    mw = (.030 + .022 * smile) * .80
    for i in range(21):
        x = mw * (i / 10 - 1)
        top = -.084 + .010 * (x / (mw / .80)) ** 2 * (1 + 1.3 * smile) + .003 * smile + .0005
        for j in range(3):
            out.append(F(x, top - .009 * smile * j / 2 * (1 - (x / mw) ** 4), .0024))
    return out


rigid(keyed("ABL_Teeth", teethv, grid(20, 2), TEETH, MK), "head")
rigid(ellip("ABL_Nose", F(0, -.042, .002), (.013, .011, .010), SKIN, seg=16), "head")

# ---------------------------------------------------------------- rambut: comma hair Gen Z, poni belah tengah
hairs = []
N = 190
for i in range(N):
    z = 1 - 2 * (i + .5) / N
    r = math.sqrt(1 - z * z)
    a = i * 2.39996
    d = V((r * math.cos(a), r * math.sin(a), z))
    if z < -.15 or (d.y < -.25 and z < .80) or (abs(d.x) > .82 and z < .30 and d.y < .2):
        continue
    c = headpt(d) + d * .020
    s = rnd.uniform(.046, .060)
    hairs.append(ellip("h", c, (s, s, s * .8), HAIR, seg=12))
for k in (1, -1):                                   # poni tirai: belah tengah, melengkung ke pelipis
    for q in range(4):
        x0 = k * (.008 + .024 * q)
        P = [F(x0 * .5, .170, .030), F(x0, .135, .026), F(x0 * 1.4 + k * .012, .085, .016), F(x0 * 1.8 + k * .028, .055 - .004 * q, .012)]
        hairs.append(tube("p", P, lambda t: (.020 - .002 * q) * (1 - .75 * t ** 1.5) + .003, HAIR, 16, 10))
for k in (1, -1):                                   # cambang
    hairs.append(tube("c", [H + V((k * .150, -.040, .070)), H + V((k * .156, -.045, .010)), H + V((k * .150, -.040, -.035))], lambda t: .016 * (1 - .6 * t), HAIR, 10, 10))
rigid(join("ABL_Hair", hairs), "head")

# ================================================================ badan & baju
skin(tube("ABL_Neck", [(0, .006, 1.26), (0, .006, 1.33), (0, .004, 1.40)], .050, SKIN, 6, 20), ["chest", "neck", "head"], 3)


def ringsect(n, tab, m, bones, off=0., p=3):
    vs = []
    for z, rx, ry in tab:
        for j in range(56):
            a = TAU * j / 56
            vs.append(V(((rx + off) * math.cos(a), (ry + off) * math.sin(a) + .008, z)))
    o = mesh(n, vs, wrap(len(tab) - 1, 56), m)
    normals(o)
    skin(o, bones, p)
    return o


TEE_TAB = [(1.335, .062, .058), (1.318, .125, .090), (1.290, .196, .112), (1.240, .206, .122), (1.12, .196, .126),
           (1.00, .192, .126), (.90, .196, .130), (.82, .200, .134), (.79, .200, .134)]
ringsect("ABL_Kaos", TEE_TAB, TEE, ["chest", "spine", "pelvis"])
ringsect("ABL_KaosBawah", [(.860, .199, .133), (.79, .201, .135)], CRUST, ["spine", "pelvis"], .004)      # pita coklat = kulit gehu
rigid(ringcurve("ABL_KerahKaos", [V((.066 * math.cos(a), .010 + .062 * math.sin(a), 1.330 - .012 * max(0, -math.sin(a)))) for a in [TAU * i / 40 for i in range(40)]], .009, CRUST), "chest")
toge = []                                           # bordir toge kecil di dada kiri (tanpa tulisan)
for i in range(3):
    b = V((.075 + .014 * i, -.128, 1.17 + .006 * i))
    toge.append(tube("t", [b, b + V((.004, -.002, .028)), b + V((.012, -.002, .040))], .0028, mat("MAT_Abel_BordirToge", (250, 246, 226), .6, bump=0), 10, 6))
    toge.append(ellip("t", b + V((.013, -.003, .043)), (.006, .004, .005), CRUST, seg=10))
rigid(join("ABL_BordirToge", toge), "chest")
rigid(chain("ABL_Kalung", [V((-.064, -.030, 1.335)), V((-.052, -.060, 1.312)), V((0, -.080, 1.296)), V((.052, -.060, 1.312)), V((.064, -.030, 1.335))], .010, .0018, SILV), "chest")

# celana cargo selutut
ringsect("ABL_CelanaAtas", [(.86, .190, .128), (.80, .196, .132), (.74, .190, .124)], SHORT, ["pelvis"], .006)
for s, k in SIDES:
    Sh, El, Wr, Tp = (mir(J[x], k) for x in "SEWT")
    skin(tube("ABL_Lengan_" + s, [Sh + V((-k * .035, 0, -.012)), Sh.lerp(El, .45), Sh.lerp(El, .84)], lambda t: (.060 + .016 * math.sin(math.pi * min(1, t * 1.6))) * (1 - .05 * t), TEE, 14, 22), ["chest", "upperarm." + s], 3)
    skin(tube("ABL_Arm_" + s, [Sh, El, Wr], lambda t: .044 - .010 * t, SKIN, 20, 16), ["upperarm." + s, "forearm." + s], 3)
    hd = Wr.lerp(Tp, .5)
    rigid(join("ABL_Hand_" + s, [ellip("h", hd, (.024, .036, .050), SKIN, seg=18),
                                 tube("h", [hd + V((-k * .004, -.022, .020)), hd + V((-k * .006, -.040, .002)), hd + V((-k * .004, -.044, -.018))], lambda t: .012 - .003 * t, SKIN, 10, 10)]), "hand." + s)
    rigid(tube("ABL_Gelang_" + s, [Wr + V((0, 0, .030)), Wr + V((0, 0, .012))], .036, BAND if k > 0 else SILV, 2, 20), "forearm." + s)
    Hp, K, A, Toe = (mir(J[x], k) for x in ("Hp", "K", "A", "Toe"))
    skin(tube("ABL_CelanaKaki_" + s, [Hp + V((k * .015, 0, .02)), Hp.lerp(K, .5), Hp.lerp(K, 1.05)], lambda t: .094 + .006 * t, SHORT, 12, 22), ["pelvis", "thigh." + s, "shin." + s], 3)
    rigid(join("ABL_SakuCargo_" + s, [ellip("p", Hp.lerp(K, .62) + V((k * .098, -.005, 0)), (.020, .060, .070), POCK, seg=16),
                                      ellip("p", Hp.lerp(K, .62) + V((k * .104, -.005, .055)), (.016, .062, .018), POCK, seg=12)]), "thigh." + s)
    skin(tube("ABL_Leg_" + s, [Hp.lerp(K, .6), K, A], lambda t: .058 - .016 * t, SKIN, 20, 16), ["thigh." + s, "shin." + s], 3)
    skin(tube("ABL_KausKaki_" + s, [K.lerp(A, .72), A + V((0, 0, .010))], .040, SOCK, 8, 16), ["shin." + s], 3)
    rigid(join("ABL_Sandal_" + s, [ellip("s", A + V((0, -.046, -.066)), (.050, .110, .012), SANDAL, seg=22),
                                   ellip("s", A + V((0, -.040, -.040)), (.040, .090, .030), SOCK, seg=18),
                                   tube("s", [A + V((-.036, -.010, -.050)), A + V((0, -.085, -.030)), A + V((.036, -.010, -.050))], .007, STRAP, 14, 8)]), "foot." + s)

# ================================================================ gehu hidup lama (di-append, dipegang)
SET = HERE.parent / "assets/gehu_toge/SET_PohonToge_AbelGehu.blend"
GCOL = subcollection("PROP_GehuDipegang")
with bpy.data.libraries.load(str(SET), link=False) as (src, dst):
    dst.objects = [n for n in src.objects if n.startswith("ABEL_") or n == "GEHU_Root"]
for o in dst.objects:
    GCOL.objects.link(o)
GR = bpy.data.objects["GEHU_Root"]
for k in ("sway",):
    if k in GR.keys():
        del GR[k]
GR.empty_display_size = .1


def hold(loc, rotz=0, sc=.30):
    """Tempel gehu ke tulang hand.R pada posisi dunia loc (dipanggil saat pose pegang aktif)."""
    GR.parent = RIG
    GR.parent_type = "BONE"
    GR.parent_bone = "hand.R"
    upd()
    GR.matrix_world = Matrix.Translation(V(loc)) @ Matrix.Rotation(math.radians(rotz), 4, "Z") @ Matrix.Scale(sc, 4)
    upd()


def handpos(s="R"):
    upd()
    pb = RIG.pose.bones["hand." + s]
    return RIG.matrix_world @ pb.head.lerp(pb.tail, .5)


# ================================================================ pose
clear()
aim("upperarm.L", (.40, .05, -1))
aim("forearm.L", (.30, -.10, -1))
aim("upperarm.R", (-.40, .05, -1))
aim("forearm.R", (-.30, -.10, -1))
store("POSE_Netral")

clear()                                             # pegang gehu di depan dada, tangan kanan seperti nampan
aim("upperarm.R", (-.30, -.25, -1))
aim("forearm.R", (-.05, -1, .30))
aim("hand.R", (.10, -1, .05), (0, 0, -1))
aim("upperarm.L", (.40, .05, -1))
aim("forearm.L", (.30, -.10, -1))
rot("head", x=4, z=-6)
hold(handpos() + V((0, -.012, .028)), 0)
store("POSE_Pegang_tmp")

clear()                                             # pegang + lambai
aim("upperarm.R", (-.30, -.25, -1))
aim("forearm.R", (-.05, -1, .30))
aim("hand.R", (.10, -1, .05), (0, 0, -1))
aim("upperarm.L", (.75, -.10, .35))
aim("forearm.L", (.10, -.15, 1))
aim("hand.L", (0, -.20, 1), (0, 1, 0))
rot("head", x=2, z=8, y=-4)
store("POSE_Lambai")

clear()                                             # sodorkan gehu ke kamera
aim("upperarm.R", (-.20, -1, -.10))
aim("forearm.R", (-.02, -1, .12))
aim("hand.R", (0, -1, .05), (0, 0, -1))
aim("upperarm.L", (.40, .05, -1))
aim("forearm.L", (.30, -.10, -1))
rot("chest", x=6)
rot("head", x=-4, z=-4)
store("POSE_Pamer")

bpy.data.actions.remove(bpy.data.actions["POSE_Pegang_tmp"])
clear()
aim("upperarm.R", (-.30, -.25, -1))
aim("forearm.R", (-.05, -1, .30))
aim("hand.R", (.10, -1, .05), (0, 0, -1))
aim("upperarm.L", (.40, .05, -1))
aim("forearm.L", (.30, -.10, -1))
rot("head", x=4, z=-6)
store("POSE_Pegang")
finish("CHR_Abel.blend")
