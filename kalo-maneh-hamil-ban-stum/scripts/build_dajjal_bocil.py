"""Dajjal Bocil (anak SD kartun bermata satu) -> assets/dajjal_bocil/CHR_Dajjal_Bocil.blend

blender -b --factory-startup --python-exit-code 1 -P scripts/build_dajjal_bocil.py
Meter, Z atas, wajah ke -Y, tinggi ±1,08 m. Desain sengaja netral: tanpa tulisan/simbol agama apa pun.
Kontrol (DAJJAL_Root): blink, grin, look_x, look_y. Pose: POSE_Netral (default), POSE_Dorong, POSE_Gandeng."""
import sys
import random
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils.bvhtree import BVHTree
import char_lib as LB

LB.setup("CHR_Dajjal_Bocil", "DAJJAL_Root", "dajjal_bocil", dict(
    blink=(.08, 0., "kelopak mata: 0 melotot, 1 tertutup"), grin=(0., 0., "nyengir lebar bergigi"),
    look_x=(0., -1., "lirikan kiri-kanan"), look_y=(0., -1., "lirikan atas-bawah")))
from char_lib import *

TAU = 2 * math.pi
SIDES = (("L", 1), ("R", -1))
H = V((0, 0, .88))

SKIN = mat("MAT_Dajjal_Skin", (236, 186, 152), .55, sss=.12, bump=.02)
HAIR = mat("MAT_Dajjal_Hair", (26, 20, 18), .55, bump=.12, scale=80)
SHIRT = mat("MAT_Dajjal_Shirt", (246, 246, 242), .7, bump=.06, scale=90)
RED = mat("MAT_Dajjal_SchoolRed", (176, 22, 30), .62, bump=.06, scale=90)
SOCK = mat("MAT_Dajjal_Sock", (250, 250, 250), .8, bump=.05, scale=120)
SHOE = mat("MAT_Dajjal_Shoe", (18, 18, 20), .3, bump=0, coat=.6)
SOLE = mat("MAT_Dajjal_Sole", (230, 230, 226), .6, bump=0)
BAG = mat("MAT_Dajjal_Bag", (40, 110, 220), .5, bump=.05, scale=70)
BAG2 = mat("MAT_Dajjal_BagTrim", (255, 200, 40), .5, bump=0)
SCL = mat("MAT_Dajjal_Sclera", (250, 248, 244), .18, bump=0, coat=1)
IRIS = mat("MAT_Dajjal_Iris", (150, 88, 36), .2, bump=0, coat=1)
PUP = mat("MAT_Dajjal_Pupil", (10, 8, 10), .15, bump=0, coat=1)
CATCH = mat("MAT_Dajjal_Catch", (255, 255, 255), .2, bump=0, emit=1.5)
LID = mat("MAT_Dajjal_Lid", (222, 168, 138), .55, sss=.1, bump=0)
LASH = mat("MAT_Dajjal_Lash", (16, 12, 12), .5, bump=0)
MOUTH = mat("MAT_Dajjal_Mouth", (90, 24, 30), .6, bump=0)
TEETH = mat("MAT_Dajjal_Teeth", (250, 248, 240), .3, bump=0, coat=.4)
BLUSH = mat("MAT_Dajjal_Blush", (246, 130, 130), .6, bump=0)

# ================================================================ rig
J = dict(S=V((.115, 0, .635)), E=V((.19, 0, .48)), W=V((.24, 0, .36)), T=V((.262, 0, .28)),
         Hp=V((.068, 0, .42)), K=V((.070, 0, .23)), A=V((.070, .005, .07)), Toe=V((.070, -.10, .03)))
RIG = new_rig("DAJJAL_Rig")
bone("pelvis", (0, 0, .40), (0, 0, .48))
bone("spine", (0, 0, .48), (0, 0, .57), "pelvis")
bone("chest", (0, 0, .57), (0, 0, .69), "spine")
bone("neck", (0, 0, .69), (0, 0, .74), "chest")
bone("head", (0, 0, .74), (0, 0, 1.06), "neck")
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
    p = V((.172 * x, .162 * y, .168 * z))
    t = max(0, -z)
    p.x *= 1 - .22 * t ** 2
    p.y *= 1 - .08 * t ** 2
    if y < 0:                                     # pipi bulat & dagu kecil
        g = lambda cx, cz, sx, sz: math.exp(-((p.x - cx) / sx) ** 2 - ((p.z - cz) / sz) ** 2)
        p.y -= (.012 * (g(.085, -.065, .04, .035) + g(-.085, -.065, .04, .035)) + .010 * g(0, -.050, .012, .014)) * min(1, -y * 2)
    return p + H


ns, nr = 96, 64
vs = [headpt((math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a)))
      for a in [math.pi * i / nr for i in range(nr + 1)] for b in [TAU * j / ns for j in range(ns)]]
fs = wrap(nr, ns)
HEAD = mesh("DAJJAL_Head", vs, fs, SKIN)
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
    rigid(ellip("DAJJAL_Ear_" + s, H + V((k * .168, .005, -.012)), (.022, .034, .046), SKIN, seg=16), "head")
    rigid(ellip("DAJJAL_Blush_" + s, F(k * .092, -.060, .0015), (.026, .004, .014), BLUSH, seg=16), "head")

# ---------------------------------------------------------------- satu mata besar di tengah
E0 = V((0, -.118, H.z + .028))
ER = V((.074, .058, .064))


rigid(ellip("DAJJAL_Sclera", E0, ER, SCL, seg=40), "head")


def irisv(look_x=0., look_y=0.):
    out = []
    ax, az = .50 * look_x, .45 * look_y            # sudut lirikan (radian)
    for lay, (rad, dep) in enumerate(((.030, .0), (.016, .0016), (.006, .0034))):
        for i in range(9):
            th = (rad / .072) * i / 8
            for j in range(24):
                ph = TAU * j / 24
                d = V((math.sin(th) * math.cos(ph), -math.cos(th), math.sin(th) * math.sin(ph)))
                d = V((d.x * math.cos(ax) - d.y * math.sin(ax), d.x * math.sin(ax) + d.y * math.cos(ax), d.z))
                d = V((d.x, d.y * math.cos(az) - d.z * math.sin(az), d.y * math.sin(az) + d.z * math.cos(az)))
                p = E0 + V((d.x * ER.x, d.y * ER.y, d.z * ER.z)) * (1.012 + dep * 6)
                if lay == 2:
                    p += V((-.012, .002, .014))
                out.append(p)
    return out


fs, fm = [], []
for lay in range(3):
    f_ = wrap(8, 24, lay * 9 * 24)
    fs += f_
    fm += [lay] * len(f_)
rigid(keyed("DAJJAL_Iris", irisv, fs, [IRIS, PUP, CATCH], {"look_x": dict(look_x=1.), "look_y": dict(look_y=1.)}, fm=fm), "head")


def lidv(blink=0.):
    """Kelopak atas turun dari atas mata; baris terakhir = garis bulu mata."""
    out = []
    lo = math.radians(52 + 128 * blink)          # tepi bawah kelopak (0 = puncak atas)
    for i in range(13):
        th = lo * i / 12
        for j in range(32):
            ph = TAU * j / 32
            d = V((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)))
            out.append(E0 + V((d.x * (ER.x + .005), d.y * (ER.y + .005), d.z * (ER.z + .005))))
    return out


fs = wrap(12, 32)
rigid(keyed("DAJJAL_Lid", lidv, fs, [LID, LASH], {"blink": dict(blink=1.)}, fm=[int(i >= 11) for i in range(12) for j in range(32)]), "head")
rigid(ringcurve("DAJJAL_EyeRim", [E0 + V((math.cos(a) * (ER.x + .004), 0, math.sin(a) * (ER.z + .004))) + V((0, -ER.y * .25 * (1 - abs(math.cos(a))), 0)) for a in [TAU * i / 48 for i in range(48)]], .004, LID), "head")
rigid(tube("DAJJAL_Brow", [F(-.070, .110, .006), F(-.030, .119, .007), F(.030, .119, .007), F(.070, .110, .006)], lambda t: .0085 - .004 * abs(t - .5), HAIR, 24, 10), "head")
rigid(ellip("DAJJAL_Nose", F(0, -.054, .004), (.012, .010, .009), SKIN, seg=16), "head")


def mouthv(grin=0.):
    mw = .034 + .030 * grin
    out = [F(0, -.088 - .012 * grin, .0015)]
    for j in range(40):
        t = TAU * j / 40
        x = mw * math.cos(t)
        up = .012 * (x / mw) ** 2 * (1 + 1.2 * grin)         # senyum, sudut naik
        h = .003 + .030 * grin
        z = -.085 + up + (h * math.sin(t) if math.sin(t) < 0 else .004 * grin * math.sin(t))
        out.append(F(x, z, .0015))
    return out


rigid(keyed("DAJJAL_Mouth", mouthv, [(0, 1 + (j + 1) % 40, 1 + j) for j in range(40)], MOUTH, {"grin": dict(grin=1.)}), "head")


def teethv(grin=0.):
    out = []
    mw = (.034 + .030 * grin) * .82
    for i in range(21):
        x = mw * (i / 10 - 1)
        top = -.085 + .012 * (x / (mw / .82)) ** 2 * (1 + 1.2 * grin) + .0005
        for j in range(3):
            out.append(F(x, top - .010 * grin * j / 2 * (1 - (x / mw) ** 4), .0024))
    return out


rigid(keyed("DAJJAL_Teeth", teethv, grid(20, 2), TEETH, {"grin": dict(grin=1.)}), "head")

# ---------------------------------------------------------------- rambut keriting (gumpalan)
rnd = random.Random(5)
curls = []
N = 230
for i in range(N):
    z = 1 - 2 * (i + .5) / N
    r = math.sqrt(1 - z * z)
    a = i * 2.39996
    d = V((r * math.cos(a), r * math.sin(a), z))
    if z < -.05 or (d.y < -.30 and z < .86) or (abs(d.x) > .80 and z < .25):
        continue
    c = headpt(d) + d * .018
    s = rnd.uniform(.030, .042)
    curls.append(ellip("c", c, (s, s, s * .9), HAIR, seg=12))
rigid(join("DAJJAL_Hair", curls), "head")

# ================================================================ badan
skin(tube("DAJJAL_Neck", [(0, .004, .66), (0, .004, .72), (0, .004, .78)], .042, SKIN, 6, 20), ["chest", "neck", "head"], 3)


def ringsect(n, tab, m, bones, off=0.):
    vs = []
    for z, rx, ry in tab:
        for j in range(48):
            a = TAU * j / 48
            vs.append(V(((rx + off) * math.cos(a), (ry + off) * math.sin(a), z)))
    o = mesh(n, vs, wrap(len(tab) - 1, 48), m)
    normals(o)
    skin(o, bones, 3)
    return o


ringsect("DAJJAL_Shirt", [(.700, .060, .056), (.690, .100, .080), (.672, .128, .094), (.640, .136, .100), (.590, .134, .104),
                          (.530, .132, .108), (.480, .128, .104), (.440, .124, .100)], SHIRT, ["chest", "spine", "pelvis"])
ringsect("DAJJAL_ShortsTop", [(.470, .130, .104), (.440, .134, .104), (.400, .138, .100), (.370, .136, .094)], RED, ["spine", "pelvis"], .004)
rigid(ringcurve("DAJJAL_Collar", [V((.070 * math.cos(a), .004 + .066 * math.sin(a), .700 - .010 * max(0, -math.sin(a)))) for a in [TAU * i / 40 for i in range(40)]], .011, SHIRT), "chest")
rigid(tube("DAJJAL_Tie", [(0, -.072, .690), (0, -.108, .640), (0, -.116, .590), (0, -.114, .555)], lambda t: .014 + .012 * t, RED, 16, 10, th=lambda t: .004), "chest")
rigid(ellip("DAJJAL_TieKnot", (0, -.074, .688), (.016, .010, .013), RED, seg=16), "chest")
rigid(ellip("DAJJAL_Patch", (.066, -.108, .618), (.018, .006, .022), RED, seg=16), "chest")
rigid(ellip("DAJJAL_PatchW", (.066, -.111, .611), (.014, .004, .009), SHIRT, seg=16), "chest")
for z in (.525, .490):
    rigid(ellip(f"DAJJAL_Button_{z}", (0, -.111, z), (.006, .004, .006), SHIRT, seg=10), "spine")

for s, k in SIDES:
    Sh, El, Wr, Tp = (mir(J[x], k) for x in "SEWT")
    skin(tube("DAJJAL_Sleeve_" + s, [Sh + V((-k * .03, 0, .015)), Sh.lerp(El, .45), Sh.lerp(El, .72)], lambda t: .056 - .004 * t, SHIRT, 12, 20), ["chest", "upperarm." + s], 3)
    skin(tube("DAJJAL_Arm_" + s, [Sh, El, Wr], lambda t: .034 - .006 * t, SKIN, 20, 16), ["upperarm." + s, "forearm." + s], 3)
    hd = Wr.lerp(Tp, .55)
    rigid(join("DAJJAL_Hand_" + s, [ellip("h", hd, (.022, .030, .040), SKIN, seg=16),
                                     ellip("h", hd + V((0, -.026, .012)), (.010, .014, .020), SKIN, seg=12)]), "hand." + s)
    Hp, K, A, Toe = (mir(J[x], k) for x in ("Hp", "K", "A", "Toe"))
    skin(tube("DAJJAL_ShortsLeg_" + s, [Hp + V((0, 0, .02)), Hp.lerp(K, .55)], lambda t: .068 - .004 * t, RED, 8, 20), ["pelvis", "thigh." + s], 3)
    skin(tube("DAJJAL_Leg_" + s, [Hp, K, A], lambda t: .042 - .010 * t, SKIN, 20, 16), ["thigh." + s, "shin." + s], 3)
    skin(tube("DAJJAL_Sock_" + s, [K.lerp(A, .45), A + V((0, 0, .012))], .036, SOCK, 8, 16), ["shin." + s], 3)
    rigid(join("DAJJAL_Shoe_" + s, [ellip("s", A + V((0, -.040, -.022)), (.048, .086, .042), SHOE, seg=20),
                                    ellip("s", A + V((0, -.040, -.058)), (.050, .090, .010), SOLE, seg=20)]), "foot." + s)

# ---------------------------------------------------------------- tas ransel biru
rigid(join("DAJJAL_Backpack", [ellip("b", (0, .150, .560), (.120, .060, .135), BAG, seg=32),
                               ellip("b", (0, .205, .520), (.085, .025, .070), BAG2, seg=24),
                               tube("b", [(-.05, .135, .695), (0, .128, .715), (.05, .135, .695)], .010, BAG2, 12, 8)]), "chest")
for s, k in SIDES:
    rigid(tube("DAJJAL_Strap_" + s, [V((k * .060, .110, .660)), V((k * .088, .010, .705)), V((k * .092, -.098, .650)),
                                     V((k * .096, -.110, .560)), V((k * .118, -.040, .480)), V((k * .090, .110, .470))], .010, BAG, 40, 8, th=lambda t: .004), "chest")

# ================================================================ pose
rot("pelvis", x=8)
rot("spine", x=10)
rot("chest", x=6)
rot("head", x=-14)
for s, k in SIDES:
    aim("upperarm." + s, (k * .25, -1, -.15))
    aim("forearm." + s, (k * .10, -1, .05))
rot("thigh.R", x=28)
rot("shin.R", x=15)
rot("thigh.L", x=-26)
rot("shin.L", x=30)
rot("foot.L", x=-10)
store("POSE_Dorong")

clear()
aim("upperarm.R", (-.55, .05, .85))
aim("forearm.R", (-.30, -.05, .95))
aim("upperarm.L", (.35, 0, -1))
aim("forearm.L", (.25, -.25, -1))
rot("head", z=10, x=-6)
store("POSE_Gandeng")

clear()
aim("upperarm.L", (.42, 0, -1))
aim("upperarm.R", (-.42, 0, -1))
store("POSE_Netral")
finish("CHR_Dajjal_Bocil.blend")
