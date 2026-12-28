"""Abel Gehu + Pohon Toge + Rumah Abel -> assets/gehu_toge/SET_PohonToge_AbelGehu.blend

blender -b --factory-startup --python-exit-code 1 -P scripts/build_gehu_toge.py
Meter, Z atas, depan ke -Y. Tiga sub-collection: CHR_AbelGehu (di titik asal), ENV_PohonToge (x -3), ENV_RumahAbel (belakang).
Kontrol (GEHU_Root): wave (Abel melambai), smile, blink, sway (pucuk toge bergoyang, -1..1)."""
import sys
import random
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils.bvhtree import BVHTree
import char_lib as LB
import backdrop_lib as BG

LB.setup("SET_PohonToge_AbelGehu", "GEHU_Root", "gehu_toge", dict(
    wave=(0., 0., "Abel melambai"), smile=(0., 0., "senyum lebar"), blink=(0., 0., "kedip"),
    sway=(0., -1., "pucuk pohon toge bergoyang")))
from char_lib import *

TAU = 2 * math.pi
CA, CT, CR = subcollection("CHR_AbelGehu"), subcollection("ENV_PohonToge"), subcollection("ENV_RumahAbel")

CRUST = mat("MAT_Gehu_Crust", (204, 136, 50), .62, sss=.05, bump=.35, scale=26)
CRISP = mat("MAT_Gehu_Crisp", (150, 86, 30), .55, bump=.3, scale=30)
TAHU = mat("MAT_Gehu_TahuInside", (248, 236, 196), .7, sss=.2, bump=.05)
STEM = mat("MAT_Toge_Stem", (244, 244, 230), .35, sss=.35, bump=.04, scale=20, coat=.3)
BEAN = mat("MAT_Toge_Bean", (238, 214, 108), .45, sss=.15, bump=.03, coat=.2)
HULL = mat("MAT_Toge_Hull", (128, 158, 70), .55, bump=.05)
ROOTM = mat("MAT_Toge_Root", (232, 226, 204), .6, sss=.2, bump=.02)
WHITE = mat("MAT_Gehu_EyeWhite", (250, 250, 248), .2, bump=0, coat=1)
BLACK = mat("MAT_Gehu_Pupil", (14, 12, 14), .2, bump=0, coat=1)
CATCH = mat("MAT_Gehu_Catch", (255, 255, 255), .2, bump=0, emit=1.5)
MOUTH = mat("MAT_Gehu_Mouth", (90, 30, 20), .6, bump=0)
SHOE = mat("MAT_Gehu_Sandal", (40, 120, 70), .5, bump=0)
WALL = mat("MAT_Rumah_Wall", (238, 224, 190), .85, bump=.08, scale=8)
ROOF = mat("MAT_Rumah_Genteng", (190, 82, 46), .6, bump=.2, scale=12)
WOOD = mat("MAT_Rumah_Wood", (122, 74, 40), .6, bump=.12, scale=20)
GLASS = mat("MAT_Rumah_Glass", (40, 58, 86), .08, bump=0, coat=1)
TRIM = mat("MAT_Rumah_Trim", (250, 250, 246), .6, bump=.03)
FLOOR = mat("MAT_Rumah_Keramik", (200, 196, 186), .3, bump=.02, scale=6)
LEAF = mat("MAT_Rumah_Leaf", (60, 130, 60), .6, bump=.05)
POT = mat("MAT_Rumah_Pot", (176, 96, 60), .7, bump=.05)


def ellv(c, r, seg=24, sz=1.):
    rg = seg // 2
    return [V(c) + V((r[0] * math.sin(math.pi * i / rg) * math.cos(TAU * j / seg), r[1] * math.sin(math.pi * i / rg) * math.sin(TAU * j / seg),
                      r[2] * math.cos(math.pi * i / rg) * sz)) for i in range(rg + 1) for j in range(seg)]


def box(n, c, s, m, col, bev=.02):
    x, y, z = (q / 2 for q in s)
    vs = [V(c) + V((sx * x, sy * y, sz * z)) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    o = mesh(n, vs, fs, m, col)
    normals(o)
    for p in o.data.polygons:
        p.use_smooth = False
    if bev:
        mod(o, "BEVEL", width=bev, segments=3)
    return o


# ================================================================ Abel Gehu (titik asal)
GC = V((0, 0, .34))
GR = V((.20, .14, .23))
rnd = random.Random(3)
ph = [rnd.uniform(0, TAU) for _ in range(12)]


def gehupt(d):
    x, y, z = d
    lump = 1 + .045 * math.sin(7 * x + ph[0]) * math.sin(6 * z + ph[1]) + .03 * math.sin(13 * y + 9 * z + ph[2]) + .02 * math.sin(21 * x + 17 * z + ph[3])
    p = V((GR.x * x * (1 - .18 * max(0, z)), GR.y * y * (1 - .10 * max(0, z)), GR.z * z * (1 - .12 * max(0, -z))))  # pundak sedikit mengecil
    return GC + p * lump


nr, ns = 48, 72
vs = [gehupt((math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a))) for a in [math.pi * i / nr for i in range(nr + 1)] for b in [TAU * j / ns for j in range(ns)]]
fs = wrap(nr, ns)
fm = [1 if i > nr - 6 else 0 for i in range(nr) for j in range(ns)]
BODY = mesh("ABEL_Body", vs, fs, [CRUST, CRISP], CA, fm=fm)
BV = BVHTree.FromPolygons(vs, fs)
weld(BODY)
BODY.parent = ROOT
# remah kriuk di permukaan
cr_ = []
for i in range(90):
    a, b = rnd.uniform(.2, math.pi - .2), rnd.uniform(0, TAU)
    d = V((math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a)))
    if d.y < -.30 and abs(d.z) < .72:
        continue                                                      # wajah dibiarkan bersih
    s = rnd.uniform(.010, .022)
    cr_.append(ellip("c", gehupt(d) + d * .004, (s, s * .7, s * .55), CRISP, CA, seg=8))
join("ABEL_Crumbs", cr_).parent = ROOT
# toge mencuat di kepala (isi gehu)
tg = []
for i in range(9):
    a = -1.1 + 2.2 * i / 8 + rnd.uniform(-.1, .1)
    base = gehupt((math.sin(a) * .5, rnd.uniform(-.2, .3), .86))
    tip = base + V((math.sin(a) * .10, rnd.uniform(-.03, .05), .09 + rnd.uniform(0, .06)))
    mid = base.lerp(tip, .5) + V((0, 0, .03))
    tg.append(tube("t", [base - V((0, 0, .03)), mid, tip], lambda t: .0075 - .002 * t, STEM, 16, 8, col=CA))
    tg.append(ellip("b", tip + (tip - mid).normalized() * .012, (.014, .011, .018), BEAN, CA, seg=12))
join("ABEL_TogeHair", tg).parent = ROOT
# potongan tahu terlihat di sisi (gigitan)
ellip("ABEL_TahuBite", gehupt((.95, .1, .25)) + V((-.012, 0, 0)), (.020, .045, .040), TAHU, CA, seg=16).parent = ROOT


def FF(x, z, off=0):
    h, n, _, _ = BV.ray_cast(V((x, -1, GC.z + z)), V((0, 1, 0)))
    if n.y > 0:
        n = -n
    return h + n * off


def eyes(blink=0.):
    out = []
    for k in (1, -1):
        c = FF(k * .060, .045, -.004)
        out += ellv(c, (.034, .018, .040), 24, 1 - .9 * blink)
        out += ellv(c + V((0, -.014, -.004)), (.017, .010, .021), 16, 1 - .9 * blink)
        out += ellv(c + V((-.007, -.022, .008 * (1 - .9 * blink))), (.006, .004, .007), 12, 1 - .9 * blink)
    return out


fs, fm, off = [], [], 0
for k in range(2):
    for seg, m in ((24, 0), (16, 1), (12, 2)):
        f_ = wrap(seg // 2, seg, off)
        fs += f_
        fm += [m] * len(f_)
        off += (seg // 2 + 1) * seg
keyed("ABEL_Eyes", eyes, fs, [WHITE, BLACK, CATCH], {"blink": dict(blink=1.)}, fm=fm).parent = ROOT


def mouth(smile=0.):
    mw = .040 + .022 * smile
    out = [FF(0, -.050 - .012 * smile, .005)]
    for j in range(36):
        t = TAU * j / 36
        x = mw * math.cos(t)
        up = .016 * (x / mw) ** 2
        h = .006 + .030 * smile
        out.append(FF(x, -.040 + up + (h * math.sin(t) if math.sin(t) < 0 else .003 * math.sin(t)), .005))
    return out


keyed("ABEL_Mouth", mouth, [(0, 1 + (j + 1) % 36, 1 + j) for j in range(36)], MOUTH, {"smile": dict(smile=1.)}).parent = ROOT
for o in ("ABEL_Eyes", "ABEL_Mouth"):
    ob = bpy.data.objects[o]
    COL.objects.unlink(ob)
    CA.objects.link(ob)


def arms(wave=0.):
    out = []
    for k in (1, -1):
        sh = GC + V((k * .185, -.01, .03))
        if k == -1:                                   # lengan kanan (sisi -X) melambai
            e = math.radians(-60 + 150 * wave)
            h = e - math.radians(25 * wave)
            el = sh + V((-math.cos(e) * .13, -.03, math.sin(e) * .13))
            hd = el + V((-math.cos(h) * .09, -.02, math.sin(h) * .09))
        else:
            el = sh + V((.05, -.01, -.09))
            hd = el + V((.03, -.02, -.09))
        v, f = tubegeo([sh, el, hd], lambda t: .014 + .016 * sm(.80, 1, t) * math.sin(math.pi * min(1, (t - .8) / .2 * .5 + .5)) if t > .8 else .014,
                       lambda t: .014 + .012 * sm(.80, 1, t) if t > .8 else .014, None, 20, 10)
        out += v
    return out


_, f1 = tubegeo([V((0, 0, 0)), V((0, 0, 1)), V((0, 0, 2))], lambda t: 1, lambda t: 1, None, 20, 10)
_, f2 = tubegeo([V((0, 0, 0)), V((0, 0, 1)), V((0, 0, 2))], lambda t: 1, lambda t: 1, None, 20, 10, off=21 * 10)
keyed("ABEL_Arms", arms, f1 + f2, CRUST, {"wave": dict(wave=1.)}).parent = ROOT
COL.objects.unlink(bpy.data.objects["ABEL_Arms"])
CA.objects.link(bpy.data.objects["ABEL_Arms"])
for k in (1, -1):
    tube(f"ABEL_Leg_{k}", [GC + V((k * .07, 0, -.18)), V((k * .075, 0, .06)), V((k * .078, 0, .03))], .018, CRUST, 10, 10, col=CA).parent = ROOT
    ellip(f"ABEL_Sandal_{k}", (k * .078, -.025, .014), (.034, .060, .014), SHOE, CA, seg=16).parent = ROOT

# ================================================================ Pohon Toge raksasa (x -3)
TP = V((-3.0, .8, 0))
trunk = [TP + V((.10, 0, .0)), TP + V((-.05, 0, .9)), TP + V((.12, .05, 1.9)), TP + V((-.02, 0, 2.9)), TP + V((.05, 0, 3.55))]
tube("TOGE_Trunk", trunk, lambda t: .17 - .05 * t + .05 * (1 - sm(0, .08, t)), STEM, 48, 28, col=CT).parent = ROOT
TOP = trunk[-1]
ellip("TOGE_TopBean", TOP + V((0, 0, .14)), (.26, .22, .30), BEAN, CT, seg=32).parent = ROOT
for i, s in enumerate((1, -1)):
    ellip(f"TOGE_TopHull_{i}", TOP + V((s * .20, -.02, .30)), (.16, .07, .10), HULL, CT, rot=Matrix.Rotation(s * .6, 3, "Y"), seg=20).parent = ROOT
# akar serabut
rr = []
for i in range(14):
    a = TAU * i / 14 + rnd.uniform(-.15, .15)
    L = rnd.uniform(.45, .9)
    P = [TP + V((.10 + math.cos(a) * .10, math.sin(a) * .10, .10)), TP + V((math.cos(a) * L * .5, math.sin(a) * L * .5, .04)),
         TP + V((math.cos(a + .3) * L, math.sin(a + .3) * L, .01))]
    rr.append(tube("r", P, lambda t: .030 * (1 - t) + .006, ROOTM, 16, 8, col=CT))
join("TOGE_Roots", rr).parent = ROOT

# mahkota: tunas toge melengkung ke luar lalu menunduk (seperti air mancur)
CROWN = []
for i in range(44):
    ring = i % 3
    a = i * 2.39996
    L = rnd.uniform(1.1, 1.8) * (1 - .15 * ring)
    up = rnd.uniform(.35, .75) - .15 * ring
    CROWN.append((a, L, up, rnd.uniform(-.25, .25), rnd.uniform(.85, 1.15)))


def crown(sway=0.):
    out = []
    for a, L, up, tw, sc in CROWN:
        d = V((math.cos(a), math.sin(a), 0))
        base = TOP + V((0, 0, .05)) + d * .12
        P = [base, base + d * L * .30 + V((0, 0, up * .9)), base + d * L * .65 + V((0, 0, up * .55)),
             base + d * L * .95 + V((0, 0, -.15)), base + d * L * 1.05 + V((0, 0, -.55))]
        P = [p + V((sway * .25, sway * .06, 0)) * (q / 4) ** 1.5 for q, p in enumerate(P)]
        v, _ = tubegeo(P, lambda t: (.050 - .022 * t) * sc, lambda t: (.050 - .022 * t) * sc, None, 24, 10)
        out += v
        tip = P[-1]
        dirn = (P[-1] - P[-2]).normalized()
        c = tip + dirn * .11 * sc
        out += [c + q for q in ellv((0, 0, 0), (.12 * sc, .10 * sc, .15 * sc), 16)]
        out += [c + q + V((.0, -.05, .07)) * sc for q in ellv((0, 0, 0), (.090 * sc, .040 * sc, .065 * sc), 12)]
    return out


fs, fm, off = [], [], 0
for _ in CROWN:
    _, f_ = tubegeo([V((0, 0, 0)), V((0, 0, 1)), V((0, 0, 2))], lambda t: 1, lambda t: 1, None, 24, 10, off=off)
    fs += f_
    fm += [0] * len(f_)
    off += 25 * 10
    f_ = wrap(8, 16, off)
    fs += f_
    fm += [1] * len(f_)
    off += 9 * 16
    f_ = wrap(6, 12, off)
    fs += f_
    fm += [2] * len(f_)
    off += 7 * 12
CRW = keyed("TOGE_Crown", crown, fs, [STEM, BEAN, HULL], {"sway": dict(sway=1.)}, fm=fm)
COL.objects.unlink(CRW)
CT.objects.link(CRW)
CRW.parent = ROOT
mod(CRW, "SUBSURF", levels=1, render_levels=1)

# ================================================================ Rumah Abel (belakang, menghadap -Y)
HX, HY = 1.4, 2.6
WW, WD, WH = 5.0, 3.4, 2.7
parts = [box("w", (HX, HY, WH / 2), (WW, WD, WH), WALL, CR, .03),
         box("f", (HX, HY - .4, .06), (WW + .8, WD + 1.6, .12), FLOOR, CR, .01),
         box("d", (HX - 1.3, HY - WD / 2 - .035, 1.05), (.95, .06, 2.0), WOOD, CR, .015),
         box("dt", (HX - 1.3, HY - WD / 2 - .012, 1.08), (1.08, .05, 2.14), TRIM, CR, .01),
         box("wg", (HX + 1.0, HY - WD / 2 - .02, 1.55), (1.5, .05, 1.05), GLASS, CR, .01),
         box("wt", (HX + 1.0, HY - WD / 2 - .01, 1.55), (1.66, .04, 1.21), TRIM, CR, .01),
         box("ws", (HX + 1.0, HY - WD / 2 - .08, .98), (1.8, .18, .07), TRIM, CR, .01),
         box("wm", (HX + 1.0, HY - WD / 2 - .05, 1.55), (.06, .05, 1.05), TRIM, CR, 0),
         box("nm", (HX - .2, HY - WD / 2 - .03, 2.15), (.55, .03, .22), WOOD, CR, .01)]          # papan nama polos (tanpa tulisan)
for o in parts:
    o.parent = ROOT
# atap pelana genteng
for s in (1, -1):
    vs = []
    for i in range(9):
        x = HX - WW / 2 - .45 + (WW + .9) * i / 8
        for j in range(7):
            t = j / 6
            y = HY + s * (WD / 2 + .55) * (1 - t)
            z = WH + .05 + 1.35 * t + .03 * math.sin(j * math.pi) * 0
            vs.append(V((x, y, z)))
    o = mesh(f"RUMAH_Roof_{'F' if s < 0 else 'B'}", vs, grid(8, 6), ROOF, CR)
    normals(o)
    mod(o, "SOLIDIFY", thickness=.10, offset=0)
    o.parent = ROOT
# deret genteng (alur)
rows = []
for j in range(1, 7):
    t = j / 6.5
    for s in (1, -1):
        y = HY + s * (WD / 2 + .55) * (1 - t)
        rows.append(tube("g", [V((HX - WW / 2 - .45, y, WH + .12 + 1.35 * t)), V((HX + WW / 2 + .45, y, WH + .12 + 1.35 * t))], .03, ROOF, 2, 8, col=CR))
rows.append(tube("g", [V((HX - WW / 2 - .5, HY, WH + 1.47)), V((HX + WW / 2 + .5, HY, WH + 1.47))], .09, ROOF, 2, 12, col=CR))
join("RUMAH_RoofRidges", rows).parent = ROOT
# segitiga dinding atas (gable) kiri-kanan
for s in (1, -1):
    x = HX + s * WW / 2
    o = mesh(f"RUMAH_Gable_{s}", [V((x, HY - WD / 2, WH)), V((x, HY + WD / 2, WH)), V((x, HY, WH + 1.3))], [(0, 1, 2)], WALL, CR)
    mod(o, "SOLIDIFY", thickness=.06, offset=0)
    o.parent = ROOT
# pagar besi putih + pot tanaman
fe = []
for i in range(19):
    x = HX - WW / 2 + i * WW / 18
    fe.append(tube("p", [V((x, HY - WD / 2 - 1.35, .12)), V((x, HY - WD / 2 - 1.35, .95))], .022, TRIM, 2, 8, col=CR))
for z in (.30, .85):
    fe.append(tube("p", [V((HX - WW / 2, HY - WD / 2 - 1.35, z)), V((HX + WW / 2, HY - WD / 2 - 1.35, z))], .02, TRIM, 2, 8, col=CR))
join("RUMAH_Pagar", fe).parent = ROOT
for i, x in enumerate((HX + 2.0, HX - .3)):
    tube(f"RUMAH_Pot_{i}", [V((x, HY - WD / 2 - .45, .12)), V((x, HY - WD / 2 - .45, .45))], lambda t: .16 + .04 * t, POT, 4, 20, col=CR).parent = ROOT
    lv = [ellip("l", (x + math.cos(a) * .12, HY - WD / 2 - .45 + math.sin(a) * .12, .60 + .1 * math.sin(a * 3)), (.10, .05, .18), LEAF, CR, seg=12, rot=Matrix.Rotation(.5, 3, "X"))
          for a in [TAU * q / 7 for q in range(7)]]
    join(f"RUMAH_Plant_{i}", lv).parent = ROOT

# ================================================================ DETAIL (polish pass)
def P(o):
    o.parent = ROOT
    return o


GRASS = mat("MAT_Rumah_Rumput", (78, 140, 60), .7, bump=0)
SOIL = mat("MAT_Toge_Tanah", (92, 66, 46), .9, bump=.25, scale=18)
DARKW = mat("MAT_Rumah_WallBawah", (150, 140, 120), .85, bump=.08, scale=8)
METALH = mat("MAT_Rumah_Metal", (60, 62, 66), .35, metal=.8, bump=0)
WHITEP = mat("MAT_Rumah_PlasticWhite", (236, 236, 232), .4, bump=0)
MATC = mat("MAT_Rumah_KesetKain", (150, 60, 50), .9, bump=0)
SANDAL = [mat("MAT_Rumah_SandalPlastic", (40, 110, 200), .5, bump=0), mat("MAT_Rumah_SandalTali", (240, 240, 240), .5, bump=0)]
LAMP = mat("MAT_Rumah_Lampu", (255, 236, 190), .2, bump=0, emit=4)
FY_ = HY - WD / 2


def lumpy(o, s=.1, size=.3):
    t = bpy.data.textures.new(o.name + "_tx", "CLOUDS")
    t.noise_scale = size
    mod(o, "DISPLACE", True, texture=t, strength=s, mid_level=.5)
    return o


dt = []
dt.append(box("plint", (HX, FY_ - .015, .35), (WW + .04, .04, .5), DARKW, CR, .01))
dt.append(box("undak", (HX - 1.3, FY_ - .35, .17), (1.4, .5, .1), FLOOR, CR, .01))
dt.append(box("keset", (HX - 1.3, FY_ - .35, .225), (.7, .4, .015), MATC, CR, .005))
for k, dx in enumerate((-.12, .1)):                     # sandal jepit sepasang
    c = V((HX - 1.85 + dx, FY_ - .38, .23))
    dt.append(lumpy(ellip("sandal", c, (.05, .12, .01), SANDAL[0], CR, rot=Matrix.Rotation(.15 * (k * 2 - 1), 3, "Z"), seg=16), .002, .1))
    dt.append(tube("tali", [c + V((-.045, .02, .005)), c + V((0, -.06, .02)), c + V((.045, .02, .005))], .007, SANDAL[1], 8, 6, col=CR))
dt.append(ellip("gagang", (HX - 1.0, FY_ - .1, 1.0), (.03, .03, .03), METALH, CR, seg=12))
dt.append(box("lampuDasar", (HX - 1.95, FY_ - .04, 2.2), (.12, .06, .12), METALH, CR, .01))
dt.append(ellip("lampu", (HX - 1.95, FY_ - .12, 2.17), (.07, .07, .09), LAMP, CR, seg=16))
dt.append(box("meteran", (HX - .45, FY_ - .06, 1.55), (.22, .1, .32), WHITEP, CR, .015))
dt.append(box("meteranKaca", (HX - .45, FY_ - .115, 1.6), (.14, .01, .1), GLASS, CR, 0))
dt.append(tube("kabelMeter", [V((HX - .45, FY_ - .06, 1.71)), V((HX - .45, FY_ - .06, WH))], .012, METALH, 2, 6, col=CR))
for i in range(6):                                       # teralis jendela
    x = HX + 1.0 - .62 + i * .25
    dt.append(tube("teralis", [V((x, FY_ - .09, 1.05)), V((x, FY_ - .09, 2.05))], .011, METALH, 2, 6, col=CR))
for z in (1.3, 1.8):
    dt.append(tube("teralis", [V((HX + .3, FY_ - .09, z)), V((HX + 1.7, FY_ - .09, z))], .011, METALH, 2, 6, col=CR))
dt.append(tube("talang", [V((HX - WW / 2 - .45, FY_ - .6, WH + .05)), V((HX + WW / 2 + .45, FY_ - .6, WH + .05))], .05, WHITEP, 2, 10, col=CR))
dt.append(tube("pipaTurun", [V((HX + WW / 2 + .3, FY_ - .6, WH)), V((HX + WW / 2 + .1, FY_ - .1, WH - .3)), V((HX + WW / 2 + .1, FY_ - .1, .12))], .04, WHITEP, 8, 10, col=CR))
P(join("RUMAH_Detail", dt))
# halaman rumput + tanah pohon toge
P(lumpy(ellip("RUMAH_Rumput", (-.8, -.6, -.03), (5.5, 2.6, .05), GRASS, CR, seg=64), .03, .25))
P(lumpy(ellip("TOGE_GundukTanah", (-3, .8, -.05), (1.0, .9, .18), SOIL, CT, seg=40), .05, .3))
tufts = []
for i in range(70):
    a = rnd.uniform(0, TAU)
    r = rnd.uniform(.3, 3.5)
    c = V((-1.5 + math.cos(a) * r * 1.4, -.5 + math.sin(a) * r * .6, 0))
    for q in range(3):
        b = rnd.uniform(0, TAU)
        tufts.append(tube("t", [c, c + V((math.cos(b) * .03, math.sin(b) * .03, .1 + rnd.uniform(0, .07)))], lambda t: .01 * (1 - t) + .001, GRASS, 2, 4, col=CR))
P(join("RUMAH_RumputTuft", tufts))
fall = []                                                 # toge rontok di tanah
for i in range(9):
    a = rnd.uniform(0, TAU)
    c = V((-3 + math.cos(a) * rnd.uniform(.9, 1.8), .8 + math.sin(a) * rnd.uniform(.7, 1.4), .03))
    d = V((math.cos(a + 1.3), math.sin(a + 1.3), 0))
    fall.append(tube("s", [c, c + d * .12 + V((0, 0, .02)), c + d * .25], .018, STEM, 8, 8, col=CT))
    fall.append(ellip("b", c + d * .3, (.045, .04, .05), BEAN, CT, seg=12))
P(join("TOGE_Rontok", fall))

# ================================================================ LATAR (backdrop: gang, tetangga, kebun, kampung, gunung)
CB = subcollection("ENV_LatarKampung")
BG.sky("siang", make_active=False)
BG.sky("sore")                                                   # world aktif = sore; BG_Langit_Siang cadangan
BG.ground(CB)
BG.road(CB, -6.2, -3.7, -45, 45, curb_side=0, stripes=False, kind="cor")       # gang cor
P(join("BG_Selokan", [BG.bx("s", (0, -3.45, -.005), (90, .4, .01), BG.fm("Got", (40, 44, 42), rough=.4), CB),
                      BG.bx("s", (0, -3.22, .04), (90, .08, .1), BG.fm("BibirSelokan", (160, 156, 148), polish=True), CB),
                      BG.bx("s", (0, -3.68, .04), (90, .08, .1), BG.fm("BibirSelokan", (160, 156, 148), polish=True), CB)]))
BG.power_line("BG_TiangListrik", -35, 45, -6.7, CB, step=13, h=8.0)
# tetangga kiri-kanan + tembok pembatas
for x, w, h in ((-8.6, 4.6, 2.9), (-14.2, 5.0, 5.4), (-19.8, 4.4, 3.0), (7.0, 4.2, 3.0), (12.2, 5.0, 5.6), (17.6, 4.4, 2.8)):
    BG.house("BG_RumahTetangga", (x, 2.4 + BG.rnd.uniform(-.4, .6), 0), w, 3.8, h, CB)
BG.boundary_wall("BG_TembokTetangga", [(4.4, -1.2), (4.4, 5.0)], 1.6, CB, color=(226, 214, 196))
BG.boundary_wall("BG_TembokTetangga", [(-5.6, -1.2), (-5.6, 5.0)], 1.6, CB, color=(206, 210, 196))
BG.boundary_wall("BG_TembokTetangga", [(-5.6, 5.0), (4.4, 5.0)], 1.8, CB, color=(214, 206, 192))
# kebun belakang: pisang, kelapa, pohon bulat, tandon
for x, y, sc in ((-1.6, 6.2, 1.2), (5.2, 6.0, 1.1), (-4.6, 6.4, 1.0), (1.2, 7.0, 1.3)):
    BG.banana("BG_Pisang", (x, y, 0), sc, CB)
for x, y, h, ln in ((-6.8, 7.5, 9.5, (-.6, 0)), (3.4, 8.2, 10.8, (.5, .2)), (9.0, 9.0, 8.8, (.4, 0)), (-12.0, 9.5, 10.0, (-.3, 0))):
    BG.palm("BG_Kelapa", (x, y, 0), h, CB, lean=ln)
for x, y, sc in ((-10.0, 7.5, 1.6), (12.5, 7.0, 1.8), (-2.5, 9.5, 1.7), (16.5, 9.0, 1.5)):
    BG.tree_round("BG_PohonKebun", (x, y, 0), sc, CB)
BG.tandon("BG_Tandon", (3.6, 5.8, 0), CB, color=(60, 120, 200))
BG.house_row("BG_KampungBelakang", -30, 30, 12.5, CB, two_floor=.3)
BG.house_row("BG_KampungJauh1", -60, 60, 24, CB, haze=.22, two_floor=.35)
for i in range(8):
    BG.tree_round("BG_PohonJauh", (-50 + i * 14 + BG.rnd.uniform(-4, 4), 30 + BG.rnd.uniform(-3, 3), 0), BG.rnd.uniform(2.0, 2.8), CB, haze=.3)
BG.house_row("BG_KampungJauh2", -90, 90, 46, CB, haze=.42, width=(5, 8), two_floor=.45)
BG.tower("BG_MenaraBTS", (-22, 62, 0), 30, CB, haze=.4)
BG.mountains("BG_Gunung", [(-120, 300, 150, 110, (84, 96, 110)), (40, 330, 180, 140, (78, 90, 110)), (180, 290, 120, 80, (90, 100, 110)),
                          (-20, 220, 80, 36, (90, 110, 90))], CB)
BG.clouds("BG_Awan", [(-60, 260, 85, 13), (40, 280, 105, 17), (130, 250, 80, 11)], CB, color=(255, 222, 200))

for o in list(COL.objects):
    if o is not ROOT and o.name.startswith(("ABEL", "TOGE", "RUMAH")):
        COL.objects.unlink(o)
        (CA if o.name.startswith("ABEL") else CT if o.name.startswith("TOGE") else CR).objects.link(o)
finish("SET_PohonToge_AbelGehu.blend")
