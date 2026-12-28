"""Set sekolah -> assets/env_sekolah/ENV_Sekolah.blend   (butuh assets/sekolah_props/textures/spanduk.png dari paint_props.py)
blender -b --factory-startup --python-exit-code 1 -P scripts/build_env_sekolah.py
Sub-collection: ENV_DepanSekolah (titik asal; gerbang y -4, gedung y +6), ENV_Kelas (x +25), ENV_Kantin (x -25). Kamera dari -Y.
Kontrol (SEKOLAH_Root): angin (bendera & spanduk berkibar)."""
import sys
import random
import shutil
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import char_lib as LB
import backdrop_lib as BG

LB.setup("ENV_Sekolah", "SEKOLAH_Root", "env_sekolah", dict(angin=(0., -1., "bendera & spanduk berkibar")))
from char_lib import *

TAU = 2 * math.pi
rnd = random.Random(21)
LB.TEX.mkdir(parents=True, exist_ok=True)
shutil.copy(HERE.parent / "assets/sekolah_props/textures/spanduk.png", LB.TEX / "spanduk.png")
CD, CK, CN = subcollection("ENV_DepanSekolah"), subcollection("ENV_Kelas"), subcollection("ENV_Kantin")


def box(n, c, s, m, col, bev=.02, seg=2):
    x, y, z = (q / 2 for q in s)
    vs = [V(c) + V((sx * x, sy * y, sz * z)) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    o = mesh(n, vs, fs, m, col)
    normals(o)
    for p in o.data.polygons:
        p.use_smooth = False
    if bev:
        mod(o, "BEVEL", width=bev, segments=seg)
    o.parent = ROOT
    return o


def P(o):
    o.parent = ROOT
    return o


WALL = mat("MAT_S_Dinding", (242, 230, 198), .85, bump=.06, scale=6)
TRIM = mat("MAT_S_ListHijau", (46, 130, 90), .6, bump=.03)
WHITE = mat("MAT_S_Putih", (248, 248, 244), .6, bump=.02)
GLASS = mat("MAT_S_Kaca", (60, 86, 120), .06, bump=0, coat=1)
ROOF = mat("MAT_S_Genteng", (176, 74, 44), .6, bump=.2, scale=10)
CONC = mat("MAT_S_Halaman", (150, 150, 152), .85, bump=.12, scale=4)
PAINT = mat("MAT_S_GarisLapangan", (250, 250, 250), .7, bump=0)
IRON = mat("MAT_S_PagarBesi", (40, 110, 80), .4, metal=.6, bump=.02)
POLE = mat("MAT_S_Tiang", (210, 212, 218), .25, metal=1, bump=0)
FRED = mat("MAT_S_BenderaMerah", (214, 20, 30), .6, bump=.02)
FWHITE = mat("MAT_S_BenderaPutih", (250, 250, 250), .6, bump=.02)
NET = mat("MAT_S_Net", (20, 20, 20), .6, bump=0)
BALL = mat("MAT_S_Bola", (250, 220, 60), .5, bump=0)
BALL2 = mat("MAT_S_Bola2", (40, 90, 200), .5, bump=0)
TILE = mat("MAT_S_Keramik", (226, 222, 214), .3, bump=.04, scale=2)
WOOD = mat("MAT_S_Kayu", (160, 104, 60), .6, bump=.12, scale=20)
METAL = mat("MAT_S_KakiBesi", (60, 62, 70), .35, metal=.8, bump=0)
BOARD = mat("MAT_S_PapanTulis", (246, 248, 250), .2, bump=0, coat=.3)
MARK = mat("MAT_S_Spidol", (30, 60, 160), .5, bump=0)
STEEL = mat("MAT_S_Stainless", (200, 202, 208), .25, metal=1, bump=.02)
JAR = mat("MAT_S_Toples", (236, 240, 246), .03, bump=0, coat=1)
JAR.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .28
KRUP = mat("MAT_S_Kerupuk", (246, 214, 150), .6, bump=.1)
GREEN = mat("MAT_S_KeramikHijau", (120, 176, 150), .3, bump=.03, scale=3)
SP = mat("MAT_S_Spanduk", (255, 255, 255), .7, bump=0)
t, _ = img_node(SP, "spanduk.png")
SP.node_tree.links.new(t.outputs[0], SP.node_tree.nodes["Principled BSDF"].inputs["Base Color"])


def flag(n, c, w, h, mats, col, nu=24, nv=8, uvs=False, sway_amp=.12):
    """Kain berkibar: shape key 'angin' ber-driver."""
    def fn(angin=0.):
        vs = []
        for i in range(nu + 1):
            u = i / nu
            for j in range(nv + 1):
                v = j / nv
                vs.append(V(c) + V((u * w, sway_amp * angin * u * math.sin(u * 7 + v * 2), v * h - .05 * angin * u * u)))
        return vs
    fm = [0 if (j / nv) >= .5 else 1 for i in range(nu) for j in range(nv)] if len(mats) > 1 else None
    o = keyed(n, fn, grid(nu, nv), mats, {"angin": dict(angin=1.)}, fm=fm)
    if uvs:
        uv = o.data.uv_layers.new(name="UVMap")
        for l in o.data.loops:
            q = l.vertex_index
            uv.data[l.index].uv = ((q // (nv + 1)) / nu, (q % (nv + 1)) / nv)
    mod(o, "SOLIDIFY", thickness=.01)
    COL.objects.unlink(o)
    col.objects.link(o)
    return P(o)


# ================================================================ depan sekolah
box("Depan_Halaman", (0, 0, -.05), (24, 22, .1), CONC, CD, 0)
for x0, x1, y0, y1 in ((-7, -1, -1, 3), ):
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        box("Depan_GarisLapangan", ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, .002), (abs(b[0] - a[0]) + .06, abs(b[1] - a[1]) + .06, .004), PAINT, CD, 0)
box("Depan_GarisTengah", (-4, 1, .002), (.06, 4, .004), PAINT, CD, 0)
# gedung 2 lantai
GY, GW, GD, GH = 6.0, 16.0, 3.0, 7.0
box("Gedung_Dinding", (0, GY + GD / 2, GH / 2), (GW, GD, GH), WALL, CD, .03)
box("Gedung_ListLantai", (0, GY - .02, 3.5), (GW + .1, .12, .25), TRIM, CD, .01)
box("Gedung_ListBawah", (0, GY - .02, .35), (GW + .1, .1, .7), TRIM, CD, .01)
win = []
for fl, zc in enumerate((1.9, 5.2)):
    for i in range(8):
        x = -GW / 2 + 1.0 + i * (GW - 2) / 7
        if fl == 0 and i in (3, 4):
            win.append(box("pintu", (x, GY - .03, 1.25), (1.2, .06, 2.3), WOOD, CD, .01))
            win.append(box("pintuB", (x, GY - .02, 1.30), (1.36, .05, 2.46), WHITE, CD, .01))
            continue
        win.append(box("kaca", (x, GY - .04, zc), (1.2, .05, 1.3), GLASS, CD, .005))
        win.append(box("bingkai", (x, GY - .03, zc), (1.36, .05, 1.46), WHITE, CD, .005))
        win.append(box("tengah", (x, GY - .06, zc), (.05, .04, 1.3), WHITE, CD, 0))
P(join("Gedung_JendelaPintu", win))
for s in (1, -1):
    vs = []
    for i in range(2):
        for j in range(2):
            vs.append(V((-GW / 2 - .5 + (GW + 1) * i, GY + GD / 2 + s * (GD / 2 + .6) * (1 - j), GH + 1.4 * j)))
    o = mesh(f"Gedung_Atap_{s}", vs, [(0, 2, 3, 1)], ROOF, CD)
    normals(o)
    mod(o, "SOLIDIFY", thickness=.12, offset=0)
    P(o)
for s in (1, -1):
    x = s * GW / 2
    o = mesh(f"Gedung_Gable_{s}", [V((x, GY, GH)), V((x, GY + GD, GH)), V((x, GY + GD / 2, GH + 1.35))], [(0, 1, 2)], WALL, CD)
    mod(o, "SOLIDIFY", thickness=.06, offset=0)
    P(o)
# gerbang + pagar
FY = -4.0
for x in (-1.9, 1.9):
    box("Gerbang_Pilar", (x, FY, 1.0), (.5, .5, 2.0), WALL, CD, .02)
    box("Gerbang_PilarTopi", (x, FY, 2.06), (.62, .62, .14), TRIM, CD, .02)
bars = []
for side, (xa, xb) in enumerate(((-9, -2.15), (2.15, 9), (-1.65, 1.65))):
    n = int((xb - xa) / .16)
    for i in range(n + 1):
        x = xa + (xb - xa) * i / n
        bars.append(tube("b", [V((x, FY, .05)), V((x, FY, 1.55 if side < 2 else 1.75))], .014, IRON, 2, 6, col=CD))
    for z in (.25, 1.4 if side < 2 else 1.6):
        bars.append(tube("b", [V((xa, FY, z)), V((xb, FY, z))], .022, IRON, 2, 8, col=CD))
P(join("Gerbang_Pagar", bars))
# tiang bendera merah putih
P(tube("Bendera_Tiang", [(5.0, 1.0, 0), (5.0, 1.0, 7.0)], lambda t: .06 - .03 * t, POLE, 2, 16, col=CD))
P(ellip("Bendera_Pucuk", (5.0, 1.0, 7.05), (.08, .08, .08), POLE, CD, seg=16))
box("Bendera_Dasar", (5.0, 1.0, .15), (1.0, 1.0, .3), WALL, CD, .02)
flag("Bendera_Kain", (5.05, 1.0, 5.9), 1.5, 1.0, [FRED, FWHITE], CD, sway_amp=.18)
# spanduk class meeting di antara dua tiang
for x in (-2.4, 2.4):                                   # spanduk di atas gerbang
    P(tube("Spanduk_Tiang", [(x, FY - .25, 0), (x, FY - .25, 3.55)], .045, POLE, 2, 12, col=CD))
sp = flag("Spanduk_Kain", (-2.35, FY - .25, 2.3), 4.7, 1.17, [SP], CD, 30, 8, True, .08)
# net voli + bola
for x in (-7.3, -.7):
    P(tube("Voli_Tiang", [(x, 1, 0), (x, 1, 2.45)], .04, POLE, 2, 12, col=CD))
nt = []
for i in range(34):
    x = -7.3 + 6.6 * i / 33
    nt.append(tube("n", [V((x, 1, 1.55)), V((x, 1, 2.40))], .004, NET, 2, 4, col=CD))
for z in [1.55 + .85 * j / 8 for j in range(9)]:
    nt.append(tube("n", [V((-7.3, 1, z)), V((-.7, 1, z))], .004 if .0 < (z - 1.55) < .84 else .02, NET if .0 < (z - 1.55) < .84 else FWHITE, 2, 4, col=CD))
P(join("Voli_Net", nt))
bl = [ellip("b", (-2.2, -1.2, .11), (.11, .11, .11), BALL, CD, seg=24)]
for a in (0, 1.05, 2.1):
    bl.append(ringcurve("b", [V((-2.2 + .112 * math.cos(t_) * math.cos(a), -1.2 + .112 * math.cos(t_) * math.sin(a), .11 + .112 * math.sin(t_))) for t_ in [TAU * i / 32 for i in range(32)]], .012, BALL2, CD))
P(join("Voli_Bola", bl))

# ================================================================ kelas (x +25)
KX = 25.0
box("Kelas_Lantai", (KX, -1.5, -.05), (8.0, 12.0, .1), TILE, CK, 0)
grout = []
for i in range(17):
    grout.append(box("g", (KX - 4 + i * .5, -1.5, .001), (.012, 12.0, .002), WALL, CK, 0))
for j in range(25):
    grout.append(box("g", (KX, -7.5 + j * .5, .001), (8.0, .012, .002), WALL, CK, 0))
P(join("Kelas_Nat", grout))
box("Kelas_DindingBelakang", (KX, 4.55, 1.6), (8.0, .1, 3.2), WALL, CK, .01)
KACA_T = mat("MAT_S_KacaJendelaKelas", (190, 215, 235), .04, bump=0, coat=1)       # kaca tembus pandang
KACA_T.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .14
BG.wall_holes("Kelas_DindingKiri", "y", KX - 4.05, -7.5, 4.6, 0, 3.2, [(-1.2 + i * 2.0, 1.2, 1.1, 2.3) for i in range(-2, 3)], .1, WALL, CK)
box("Kelas_ListBawah", (KX, 4.48, .45), (8.0, .05, .9), GREEN, CK, .005)
box("Kelas_PapanTulis", (KX, 4.47, 1.65), (3.4, .05, 1.2), BOARD, CK, .01)
box("Kelas_BingkaiPapan", (KX, 4.49, 1.65), (3.55, .04, 1.35), METAL, CK, .01)
P(join("Kelas_Coretan", [tube("c", [V((KX - 1.3 + .5 * i, 4.43, 1.95 - .03 * (i % 2))), V((KX - 1.0 + .5 * i, 4.43, 1.92 + .03 * (i % 2)))], .008, MARK, 2, 6, col=CK) for i in range(5)]
                          + [tube("c", [V((KX - 1.3, 4.43, 1.55 - .25 * r)), V((KX + .6 - .4 * r, 4.43, 1.55 - .25 * r))], .008, MARK, 2, 6, col=CK) for r in range(3)]))
for i in range(-2, 3):
    zc = 1.7
    y = -1.2 + i * 2.0
    box("Kelas_JendelaKaca", (KX - 4.05, y, zc), (.02, 1.2, 1.2), KACA_T, CK, 0)
    fr = [box("f", (KX - 4.05, y, zc + s_ * .63), (.14, 1.34, .08), WHITE, CK, .005) for s_ in (-1, 1)]
    fr += [box("f", (KX - 4.05, y + s_ * .63, zc), (.14, .08, 1.34), WHITE, CK, .005) for s_ in (-1, 0, 1)]
    fr += [box("f", (KX - 4.05, y, zc + .2), (.1, 1.2, .04), WHITE, CK, 0)]
    P(join("Kelas_JendelaBingkai", fr))
box("Kelas_MejaGuru", (KX + 2.6, 3.6, .76), (1.3, .7, .06), WOOD, CK, .01)
box("Kelas_MejaGuruBadan", (KX + 2.6, 3.6, .38), (1.2, .6, .72), WOOD, CK, .01)
for r in range(2):
    for c in range(3):
        x, y = KX - 2.2 + c * 2.2, 1.6 - r * 1.8
        box("Kelas_MejaMurid", (x, y, .72), (1.1, .55, .04), WOOD, CK, .008)
        for sx in (-1, 1):
            for sy in (-1, 1):
                box("Kelas_KakiMeja", (x + sx * .5, y + sy * .22, .36), (.035, .035, .72), METAL, CK, .004)
        for sx in (-.27, .27):
            box("Kelas_Kursi", (x + sx, y - .48, .44), (.4, .38, .04), WOOD, CK, .006)
            box("Kelas_SandaranKursi", (x + sx, y - .66, .70), (.4, .03, .32), WOOD, CK, .006)
            for qx in (-1, 1):
                for qy in (-1, 1):
                    box("Kelas_KakiKursi", (x + sx + qx * .17, y - .48 + qy * .16, .22), (.025, .025, .44), METAL, CK, .003)

# ================================================================ kantin (x -25)
NX = -25.0
box("Kantin_Lantai", (NX, -1.5, -.05), (8.0, 12.0, .1), TILE, CN, 0)
box("Kantin_DindingBelakang", (NX, 4.55, 1.6), (8.0, .1, 3.2), GREEN, CN, .01)
box("Kantin_Konter", (NX, 2.8, .5), (5.0, .8, 1.0), WOOD, CN, .02)
box("Kantin_KonterAtas", (NX, 2.8, 1.03), (5.1, .9, .06), STEEL, CN, .01)
for i in range(6):
    x = NX - 2.0 + i * .8
    P(tube("Kantin_Toples", [V((x, 2.75, 1.06)), V((x, 2.75, 1.36))], lambda t: .14 - .02 * t, JAR, 4, 20, col=CN))
    P(ellip("Kantin_TutupToples", (x, 2.75, 1.38), (.13, .13, .03), TRIM, CN, seg=16))
    P(join("Kantin_Kerupuk", [ellip("k", (x + rnd.uniform(-.07, .07), 2.75 + rnd.uniform(-.07, .07), 1.12 + .05 * q), (.06, .04, .012), KRUP, CN,
                                    rot=Matrix.Rotation(rnd.uniform(0, 3), 3, "Z"), seg=10) for q in range(4)]))
box("Kantin_Kompor", (NX + 2.6, 4.1, .45), (.9, .6, .9), STEEL, CN, .01)
P(tube("Kantin_Ceret", [V((NX + 2.6, 4.1, .92)), V((NX + 2.6, 4.1, 1.12))], lambda t: .14 - .05 * t, STEEL, 4, 20, col=CN))
P(tube("Kantin_CeretCerat", [V((NX + 2.48, 4.05, 1.0)), V((NX + 2.35, 3.95, 1.12))], .02, STEEL, 2, 8, col=CN))
box("Kantin_PapanMenu", (NX - 1.5, 4.48, 2.2), (1.6, .05, 1.0), BOARD, CN, .01)       # papan menu polos
# ================================================================ DETAIL (polish pass)
LEAF = mat("MAT_S_DaunSemak", (64, 132, 58), .6, bump=0)
LEAF2 = mat("MAT_S_DaunPohon", (52, 116, 50), .6, bump=0)
TRUNK = mat("MAT_S_BatangPohon", (96, 70, 50), .8, bump=0)
SOIL = mat("MAT_S_Tanah", (70, 50, 36), .9, bump=.2, scale=20)
PVC = mat("MAT_S_PipaPVC", (150, 152, 156), .4, bump=0)
BINS = [mat(f"MAT_S_Tong{n}", c, .4, bump=0) for n, c in (("Hijau", (40, 140, 70)), ("Kuning", (240, 190, 30)), ("Merah", (200, 40, 40)))]
CURT = mat("MAT_S_Gorden", (120, 170, 210), .8, bump=0)
CORK = mat("MAT_S_Gabus", (190, 140, 90), .9, bump=0)
PAPER = [mat(f"MAT_S_Kertas{i}", c, .7, bump=0) for i, c in enumerate(((250, 250, 245), (255, 240, 150), (190, 230, 255), (255, 200, 210)))]
BOOKS = [mat(f"MAT_S_Buku{i}", c, .6, bump=.02) for i, c in enumerate(((200, 50, 50), (40, 100, 190), (240, 180, 40), (60, 150, 90), (140, 80, 170), (240, 120, 40)))]
PL = [mat(f"MAT_S_Plastic{i}", c, .35, bump=0) for i, c in enumerate(((210, 40, 40), (40, 110, 210), (60, 170, 90), (245, 190, 40), (240, 120, 170)))]
LPG = mat("MAT_S_TabungGasHijau", (90, 170, 70), .35, bump=0, coat=.5)
BULB = mat("MAT_S_LampuBohlam", (255, 240, 200), .2, bump=0, emit=6)
CLOCK = mat("MAT_S_JamMuka", (252, 252, 250), .3, bump=0)
SACH = [mat(f"MAT_S_Sachet{i}", c, .25, bump=0, coat=.8) for i, c in enumerate(((220, 30, 40), (250, 200, 20), (30, 120, 210), (120, 60, 30), (40, 170, 80), (240, 110, 20)))]
FOIL = mat("MAT_S_SachetFoil", (210, 210, 220), .2, metal=1, bump=0)
DARK = mat("MAT_S_Selokan", (40, 42, 44), .7, bump=.1)


def lumpy(o, s=.15, size=.35):
    t = bpy.data.textures.new(o.name + "_tx", "CLOUDS")
    t.noise_scale = size
    mod(o, "DISPLACE", True, texture=t, strength=s, mid_level=.5)
    return o


def bush(n, c, r, m, col, k=5):
    obs = []
    for i in range(k):
        a = TAU * i / k + rnd.uniform(0, .6)
        q = V(c) + V((math.cos(a) * r * .55, math.sin(a) * r * .35, rnd.uniform(-.1, .2) * r))
        obs.append(lumpy(ellip("b", q, (r * rnd.uniform(.6, .8),) * 3, m, col, seg=24), r * .35, r * .45))
    obs.append(lumpy(ellip("b", V(c) + V((0, 0, r * .3)), (r * .8,) * 3, m, col, seg=24), r * .35, r * .45))
    return P(join(n, obs))


def clock(n, c, r, col, ny=-1):
    obs = [tube("j", [V(c) + V((0, .02, 0)), V(c) + V((0, -.02, 0))], r, METAL, 2, 32, col=col),
           tube("j", [V(c) + V((0, -.021, 0)), V(c) + V((0, -.023, 0))], r * .9, CLOCK, 2, 32, col=col)]
    for h in range(12):
        a = TAU * h / 12
        obs.append(box("t", V(c) + V((math.sin(a) * r * .75, -.026, math.cos(a) * r * .75)), (r * .06, .004, r * .16), BLK2, col, 0))
    obs.append(box("h", V(c) + V((r * .18, -.03, r * .12)), (r * .5, .004, r * .06), BLK2, col, 0))
    obs.append(box("m", V(c) + V((-r * .05, -.032, r * .32)), (r * .05, .004, r * .7), BLK2, col, 0))
    return P(join(n, obs))


BLK2 = mat("MAT_S_Hitam", (25, 25, 28), .4, bump=0)

# ---------- depan sekolah
dd = []
for fl, zc in enumerate((1.9, 5.2)):
    for i in range(8):
        x = -GW / 2 + 1.0 + i * (GW - 2) / 7
        if fl == 0 and i in (3, 4):
            dd.append(box("plat", (x, GY - .05, 2.78), (.9, .04, .24), WHITE, CD, .01))          # papan nama ruang polos
            dd.append(box("platb", (x, GY - .04, 2.78), (.98, .03, .30), TRIM, CD, .01))
            dd.append(box("gagang", (x + .45 * (1 if i == 3 else -1), GY - .09, 1.1), (.04, .05, .2), METAL, CD, .005))
            continue
        dd.append(box("sill", (x, GY - .10, zc - .74), (1.5, .22, .07), WHITE, CD, .01))
        dd.append(box("lintel", (x, GY - .06, zc + .77), (1.5, .12, .09), TRIM, CD, .01))
        dd.append(box("silang", (x, GY - .06, zc + .25), (1.2, .03, .04), WHITE, CD, 0))
for i in range(9):
    x = -GW / 2 + i * GW / 8
    dd.append(box("pilaster", (x, GY - .07, GH / 2), (.28, .14, GH), WALL, CD, .02))
for x in (-5, 3):                                                  # AC + pipa
    dd.append(box("ac", (x, GY - .16, 6.32), (.85, .24, .3), WHITE, CD, .03))
    dd.append(box("acgrill", (x, GY - .285, 6.28), (.7, .01, .05), BLK2, CD, 0))
    dd.append(tube("acpipe", [V((x + .35, GY - .1, 6.2)), V((x + .45, GY - .08, 6.0)), V((x + .45, GY - .08, 4.0))], .025, PVC, 8, 8, col=CD))
dd.append(clock("jam", (0, GY - .08, 3.05), .28, CD))
P(join("Depan_DetailGedung", dd))
P(tube("Depan_Talang", [(-GW / 2 - .5, GY - .66, 6.95), (GW / 2 + .5, GY - .66, 6.95)], .07, PVC, 2, 12, col=CD))
for x in (-GW / 2 - .3, GW / 2 + .3):
    P(tube("Depan_PipaTurun", [(x, GY - .66, 6.95), (x, GY - .3, 6.6), (x, GY - .3, .05)], .05, PVC, 8, 10, col=CD))
P(tube("Depan_Bubungan", [(-GW / 2 - .5, GY + GD / 2, GH + 1.42), (GW / 2 + .5, GY + GD / 2, GH + 1.42)], .12, ROOF, 2, 12, col=CD))
for xa, xb in ((-GW / 2, -1.85), (1.85, GW / 2)):                 # bak tanaman + semak
    box("Depan_BakTanaman", ((xa + xb) / 2, GY - .5, .2), (xb - xa, .6, .4), TRIM, CD, .02)
    box("Depan_TanahBak", ((xa + xb) / 2, GY - .5, .39), (xb - xa - .1, .5, .04), SOIL, CD, 0)
    for k in range(int((xb - xa) / .9)):
        bush("Depan_Semak", ((xa + .45 + k * .9), GY - .5, .55), .34, LEAF, CD)
for tx, ty in ((-10.3, 4.5), (10.0, 3.8)):                        # pohon
    P(tube("Depan_BatangPohon", [(tx, ty, 0), (tx + .1, ty, 1.6), (tx - .1, ty + .1, 3.2)], lambda t: .2 - .08 * t, TRUNK, 12, 14, col=CD))
    obs = []
    for i in range(7):
        a = TAU * i / 7
        obs.append(lumpy(ellip("d", (tx + math.cos(a) * .9, ty + math.sin(a) * .7, 3.6 + rnd.uniform(-.2, .5)), (1.0, 1.0, .85), LEAF2, CD, seg=28), .4, .6))
    obs.append(lumpy(ellip("d", (tx, ty, 4.4), (1.1, 1.1, .9), LEAF2, CD, seg=28), .4, .6))
    P(join("Depan_DaunPohon", obs))
    P(ringcurve("Depan_PembatasPohon", [V((tx + .6 * math.cos(a), ty + .6 * math.sin(a), .1)) for a in [TAU * i / 24 for i in range(24)]], .08, WALL, CD))
for i, m in enumerate(BINS):                                       # tong sampah 3 warna
    c = V((2.7 + i * .55, -3.35, 0))
    P(tube("Depan_TongSampah", [c, c + V((0, 0, .72))], lambda t: .2 + .03 * t, m, 4, 24, col=CD))
    P(ellip("Depan_TutupTong", c + V((0, 0, .74)), (.24, .24, .06), m, CD, seg=20))
    box("Depan_LabelTong", c + V((0, -.215, .45)), (.16, .01, .12), WHITE, CD, .003)
box("Depan_BangkuDuduk", (5.8, 5.0, .45), (1.8, .4, .06), WOOD, CD, .01)
for x in (5.1, 6.5):
    box("Depan_KakiBangku", (x, 5.0, .22), (.08, .35, .44), METAL, CD, .01)
box("Depan_Selokan", (0, FY + .45, .002), (18, .32, .01), DARK, CD, 0)
P(join("Depan_GrilSelokan", [box("g", (-8.9 + i * .3, FY + .45, .012), (.04, .3, .02), METAL, CD, 0) for i in range(60)]))
for x in (-1.9, 1.9):
    P(ellip("Depan_LampuPilar", (x, FY, 2.28), (.13, .13, .16), BULB, CD, seg=16))
    box("Depan_DasarLampu", (x, FY, 2.16), (.2, .2, .06), BLK2, CD, .01)
for (x, y) in ((-6, -6.5), (6.5, -7.5), (-9, -2.0), (8.5, -1.0)):       # petak rumput
    P(lumpy(ellip("Depan_Rumput", (x, y, -.02), (1.2, .9, .06), LEAF, CD, seg=24), .04, .15))

# ---------- kelas
kk = []
kk.append(box("tray", (KX, 4.42, 1.02), (3.4, .1, .03), METAL, CK, .005))
for i, m in enumerate((BOOKS[1], BOOKS[0], BLK2)):
    kk.append(tube("spidol", [V((KX + 1.0 + i * .14, 4.41, 1.045)), V((KX + 1.12 + i * .14, 4.41, 1.045))], .012, m, 2, 8, col=CK))
kk.append(box("penghapus", (KX - 1.2, 4.41, 1.06), (.16, .06, .05), BLK2, CK, .005))
kk.append(clock("jamkelas", (KX, 4.5, 2.65), .22, CK))
kk.append(box("gabus", (KX - 2.8, 4.48, 1.75), (1.1, .03, .8), CORK, CK, .01))
kk.append(box("gabusb", (KX - 2.8, 4.49, 1.75), (1.18, .03, .88), WOOD, CK, .01))
for i in range(6):
    kk.append(box("kertas", (KX - 3.15 + (i % 3) * .35, 4.455, 1.95 - (i // 3) * .38), (.26, .005, .3), PAPER[i % 4], CK, 0))
    kk.append(ellip("pin", (KX - 3.15 + (i % 3) * .35, 4.448, 2.08 - (i // 3) * .38), (.012, .01, .012), BOOKS[i % 6], CK, seg=8))
for j, (x, m) in enumerate(((KX + 2.85, BOOKS[2]), (KX + 3.55, BOOKS[3]))):     # poster abstrak
    kk.append(box("poster", (x, 4.48, 2.0), (.55, .02, .75), PAPER[0], CK, .005))
    kk.append(box("posterisi", (x, 4.465, 2.05), (.45, .01, .45), m, CK, 0))
    kk.append(ellip("posterbulat", (x, 4.455, 2.08), (.12, .01, .12), PAPER[j + 1], CK, seg=16))
    for r in range(2):
        kk.append(box("posterteks", (x, 4.465, 1.73 - r * .07), (.4, .005, .03), BLK2, CK, 0))
# lemari buku pojok kiri
kk.append(box("lemari", (KX - 3.35, 4.15, .9), (1.1, .45, 1.8), WOOD, CK, .015))
for z in (.35, .8, 1.25):
    kk.append(box("rak", (KX - 3.35, 3.93, z), (1.0, .02, .02), DWOOD if False else WOOD, CK, 0))
    x = KX - 3.82
    while x < KX - 2.9:
        w = rnd.uniform(.03, .06)
        h = rnd.uniform(.25, .36)
        kk.append(box("buku", (x + w / 2, 4.05, z + .01 + h / 2), (w, .25, h), BOOKS[rnd.randrange(6)], CK, .003))
        x += w + .006
kk.append(box("lemariGelap", (KX - 3.35, 4.37, .9), (1.0, .01, 1.7), BLK2, CK, 0))
# tong sampah + sapu
kk.append(tube("tong", [V((KX - 3.6, 3.3, 0)), V((KX - 3.6, 3.3, .42))], lambda t: .14 + .03 * t, PL[1], 4, 20, col=CK))
kk.append(tube("sapuGagang", [V((KX - 3.85, 2.85, .1)), V((KX - 3.93, 2.95, 1.35))], .014, PL[3], 2, 8, col=CK))
for i in range(18):
    a = (i / 17 - .5) * .9
    kk.append(tube("ijuk", [V((KX - 3.85, 2.85, .2)), V((KX - 3.85 + math.sin(a) * .16, 2.82, .0))], .006, TRUNK, 2, 5, col=CK))
# meja guru: buku + gelas pena
for i in range(4):
    kk.append(box("bukuguru", (KX + 2.3, 3.55, .80 + i * .035), (.32, .24, .03), BOOKS[i], CK, .003))
kk.append(tube("gelaspena", [V((KX + 2.85, 3.6, .79)), V((KX + 2.85, 3.6, .92))], .04, PL[0], 2, 16, col=CK))
for i in range(3):
    kk.append(tube("pena", [V((KX + 2.85, 3.6, .82)), V((KX + 2.85 + (i - 1) * .02, 3.6 + .01 * i, 1.0))], .007, BOOKS[i + 1], 2, 6, col=CK))
# laci meja murid + barang
for r in range(2):
    for c in range(3):
        x, y = KX - 2.2 + c * 2.2, 1.6 - r * 1.8
        kk.append(box("laci", (x, y + .02, .58), (1.0, .45, .02), WOOD, CK, .004))
        kk.append(box("laciBelakang", (x, y + .24, .64), (1.0, .02, .13), WOOD, CK, .004))
        if (r + c) % 2 == 0:
            kk.append(box("bukutulis", (x - .2, y, .755), (.25, .33, .012), PAPER[(r + c) % 4], CK, .002))
            kk.append(tube("botol", [V((x + .35, y + .1, .74)), V((x + .35, y + .1, .94))], .035, PL[(c + 1) % 5], 2, 14, col=CK))
            kk.append(ellip("tutupbotol", (x + .35, y + .1, .955), (.025, .025, .02), BLK2, CK, seg=10))
        else:
            kk.append(box("kotakpensil", (x + .1, y - .05, .77), (.22, .07, .05), PL[(r + c) % 5], CK, .015))
        if c != 1 or r == 1:                                         # tas di kursi
            tp = V((x - .27 + .54 * (c % 2), y - .55, .63))
            kk.append(lumpy(ellip("tas", tp, (.17, .1, .2), PL[(c + 2 * r) % 5], CK, seg=20), .015, .2))
            kk.append(tube("talitas", [tp + V((-.08, .06, .18)), tp + V((-.08, .15, .05)), tp + V((-.06, .1, -.15))], .015, BLK2, 8, 6, col=CK))
P(join("Kelas_Detail", kk))
# gorden jendela kiri
for i in range(-2, 3):
    y0 = -1.2 + i * 2.0
    for s in (-1, 1):
        def cfn(y0=y0, s=s):
            vs = []
            for a in range(17):
                u = a / 16
                for b in range(7):
                    v = b / 6
                    vs.append(V((KX - 3.92 + .035 * math.sin(u * 14) * (1 - .4 * v), y0 + s * (.70 - .32 * u * (1 - .35 * v)), 2.4 - v * 1.45)))
            return vs
        o = mesh("Kelas_Gorden", cfn(), grid(16, 6), CURT, CK)
        mod(o, "SOLIDIFY", thickness=.01)
        P(o)
    P(tube("Kelas_RelGorden", [(KX - 3.92, y0 - .8, 2.42), (KX - 3.92, y0 + .8, 2.42)], .012, METAL, 2, 8, col=CK))
box("Kelas_DindingListKiri", (KX - 3.98, -1.45, .45), (.04, 12.1, .9), GREEN, CK, .005)

# ---------- kantin
nn = []
nn.append(tube("bar", [V((NX + .3, 4.35, 2.65)), V((NX + 1.9, 4.35, 2.65))], .015, METAL, 2, 8, col=CN))
for k in range(6):
    xs = NX + .4 + k * .28
    for q in range(7):
        m = SACH[(k + q // 3) % 6] if q % 2 == 0 else SACH[k % 6]
        c = V((xs, 4.33, 2.52 - q * .19))
        rot = Matrix.Rotation(.05 * math.sin(q + k), 3, "Y")
        nn.append(box("sachet", c, (.17, .012, .18), m, CN, .005))
        nn.append(box("sachetfoil", c + V((0, -.007, .07)), (.17, .003, .025), FOIL, CN, 0))
# menu board: baris garis
for r in range(6):
    nn.append(box("menu", (NX - 1.5 - .2 * (r % 2), 4.445, 2.55 - r * .12), (.9 - .3 * (r % 3) / 2, .004, .03), BLK2, CN, 0))
    nn.append(box("harga", (NX - .95, 4.445, 2.55 - r * .12), (.18, .004, .03), BOOKS[0], CN, 0))
# tabung gas 3 kg + selang
g = V((NX + 3.35, 3.7, 0))
nn.append(tube("lpg", [g + V((0, 0, .05)), g + V((0, 0, .32))], .15, LPG, 2, 24, col=CN))
nn.append(ellip("lpgatas", g + V((0, 0, .32)), (.15, .15, .1), LPG, CN, seg=20))
nn.append(ellip("lpgbawah", g + V((0, 0, .06)), (.15, .15, .07), LPG, CN, seg=20))
nn.append(ringcurve("lpgcincin", [g + V((.13 * math.cos(a), .13 * math.sin(a), .03)) for a in [TAU * i / 20 for i in range(20)]], .02, LPG, CN))
nn.append(tube("regulator", [g + V((0, 0, .41)), g + V((0, 0, .48))], .03, METAL, 2, 10, col=CN))
nn.append(tube("selanggas", [g + V((0, 0, .48)), g + V((-.15, .1, .55)), V((NX + 3.0, 4.0, .4))], .012, BOOKS[0], 12, 6, col=CN))
# rak botol minum
nn.append(box("rakbotol", (NX - 3.2, 4.35, 1.6), (1.2, .35, .03), WOOD, CN, .005))
for i in range(8):
    x = NX - 3.7 + i * .14
    nn.append(tube("botolminum", [V((x, 4.35, 1.62)), V((x, 4.35, 1.86))], lambda t: .04 - .02 * max(0, t - .7) / .3, PL[i % 5], 6, 12, col=CN))
    nn.append(ellip("tutup", (x, 4.35, 1.88), (.016, .016, .015), WHITE, CN, seg=8))
# lampu gantung
nn.append(tube("kabel", [V((NX - .5, 1.8, 3.4)), V((NX - .5, 1.8, 2.75))], .006, BLK2, 2, 6, col=CN))
nn.append(tube("fitting", [V((NX - .5, 1.8, 2.78)), V((NX - .5, 1.8, 2.7))], .03, BLK2, 2, 10, col=CN))
nn.append(ellip("bohlam", (NX - .5, 1.8, 2.63), (.06, .06, .08), BULB, CN, seg=16))
# meja + kursi plastik
for tx, cc in ((NX - 1.4, 0), (NX + 1.5, 1)):
    nn.append(box("mejaplastik", (tx, .5, .72), (1.0, .7, .04), PL[cc], CN, .02))
    for sx in (-1, 1):
        for sy in (-1, 1):
            nn.append(tube("kakimeja", [V((tx + sx * .42, .5 + sy * .28, .7)), V((tx + sx * .46, .5 + sy * .31, 0))], .025, PL[cc], 2, 8, col=CN))
    for sx in (-.75, .75):
        s0 = V((tx + sx, .5, 0))
        nn.append(tube("kursiplastik", [s0, s0 + V((0, 0, .45))], lambda t: .2 - .05 * t, PL[(cc + 3) % 5], 2, 20, col=CN))
        nn.append(ellip("dudukan", s0 + V((0, 0, .45)), (.17, .17, .025), PL[(cc + 3) % 5], CN, seg=20))
# kotak es + krat
nn.append(box("kotakes", (NX + 3.4, 2.3, .3), (.6, .45, .6), PL[1], CN, .04))
nn.append(box("tutupes", (NX + 3.4, 2.3, .62), (.62, .47, .05), WHITE, CN, .02))
nn.append(box("krat", (NX - 3.5, 2.8, .2), (.5, .35, .4), PL[3], CN, .01))
for i in range(6):
    nn.append(tube("botolkrat", [V((NX - 3.68 + (i % 3) * .18, 2.72 + (i // 3) * .16, .3)), V((NX - 3.68 + (i % 3) * .18, 2.72 + (i // 3) * .16, .55))], .035, BOOKS[3], 2, 10, col=CN))
P(join("Kantin_Detail", nn))
box("Kantin_DindingKiri", (NX - 4.05, -1.45, 1.6), (.1, 12.1, 3.2), GREEN, CN, .01)
box("Kantin_DindingAtas", (NX, 4.52, 2.6), (8.0, .05, 1.2), WALL, CN, .005)

# ================================================================ LATAR (backdrop: langit, jalan, kampung, gunung)
CB = subcollection("ENV_Latar")
BG.sky("sore", make_active=False)
BG.sky("siang")                                                  # world aktif = siang; BG_Langit_Sore cadangan
BG.ground(CB)
BG.road(CB, -17.6, -12.2, -70, 70, curb_side=1)
BG.road(CB, -23.4, -17.6, -70, 70, curb_side=-1, stripes=False)  # lajur seberang + trotoar seberang
BG.power_line("BG_TiangListrik", -63, 64, -11.9, CB)
BG.house_row("BG_RumahSeberang", -70, 70, -27.5, CB, facing=1)     # rumah di seberang jalan (belakang kamera)
# samping sekolah: tembok pembatas + rumah tetangga
BG.boundary_wall("BG_TembokSekolah", [(-9, -4), (-12.2, -4), (-12.2, 11), (12.2, 11), (12.2, -4), (9, -4)], 2.2, CB)
for sx in (-1, 1):
    for y in (-8.5, -3.8, 1.0, 5.8):
        BG.house("BG_RumahSamping", (sx * 14.6, y, 0), 3.6, 4.0, BG.rnd.choice((2.8, 3.2, 5.6)), CB)
# belakang sekolah: pohon menyembul di atas atap, kampung, tandon, menara
for x, h, ln in ((-5.5, 11.5, (.6, 0)), (3.5, 12.5, (-.8, .3)), (9.5, 10.5, (.4, 0)), (-10.5, 10.0, (-.5, 0))):
    BG.palm("BG_Kelapa", (x, 11.8, 0), h, CB, lean=ln)
for x, sc in ((-13.5, 2.1), (13.5, 2.3), (-1.0, 2.2), (7.0, 1.9)):
    BG.tree_round("BG_PohonBelakang", (x, 13.5, 0), sc, CB)
BG.house_row("BG_RumahBelakang", -18, 18, 16.5, CB, two_floor=.4)
BG.tandon("BG_Tandon", (-8.0, 20.0, 0), CB)
BG.house_row("BG_KampungJauh1", -75, 75, 32, CB, haze=.22, two_floor=.35)
for i in range(9):
    BG.tree_round("BG_PohonJauh", (-60 + i * 15 + BG.rnd.uniform(-4, 4), 38 + BG.rnd.uniform(-3, 3), 0), BG.rnd.uniform(2.2, 3.0), CB, haze=.3)
BG.house_row("BG_KampungJauh2", -110, 110, 58, CB, haze=.4, width=(5, 8), two_floor=.5)
BG.tower("BG_MenaraBTS", (24, 72, 0), 34, CB, haze=.38)
BG.mountains("BG_Gunung", [(-150, 330, 150, 105, (74, 112, 96)), (10, 360, 190, 135, (70, 104, 100)), (190, 320, 130, 85, (84, 118, 96)),
                          (-40, 250, 90, 40, (78, 124, 84)), (95, 240, 80, 34, (82, 128, 80))], CB)
BG.clouds("BG_Awan", [(-70, 280, 95, 14), (30, 300, 120, 18), (120, 270, 88, 12), (-150, 300, 115, 16)], CB)
# luar jendela kelas (kiri, x < KX-4) dan koridor kanan
BG.boundary_wall("BG_TembokKelas", [(KX - 7.5, -8), (KX - 7.5, 8)], 2.0, CK)
BG.bushes("BG_SemakKelas", [(KX - 5.0, y, 0) for y in (-6, -4, -2, 0, 2, 4)], CK)
BG.tree_round("BG_PohonKelas", (KX - 6.3, -2.5, 0), 1.25, CK)
BG.tree_round("BG_PohonKelas", (KX - 6.5, 3.2, 0), 1.1, CK)
BG.banana("BG_PisangKelas", (KX - 5.6, .4, 0), 1.1, CK)
BG.palm("BG_KelapaKelas", (KX - 6.8, -6.0, 0), 9.0, CK, lean=(-.5, 0))
# kelas: plafon, lampu TL, kipas, dinding kanan + pintu, koridor
box("Kelas_Plafon", (KX, -1.45, 3.25), (8.2, 12.2, .1), WHITE, CK, 0)
P(join("Kelas_GarisPlafon", [box("g", (KX - 4 + i * 1.0, -1.45, 3.195), (.02, 12.2, .01), WALL, CK, 0) for i in range(9)]
                       + [box("g", (KX, -7.5 + j * 1.0, 3.195), (8.2, .02, .01), WALL, CK, 0) for j in range(13)]))
TL = mat("MAT_S_LampuTL", (250, 252, 255), .2, bump=0, emit=8)
for y in (-4.5, -.5, 3.0):
    for x in (KX - 1.6, KX + 1.6):
        box("Kelas_LampuTLRumah", (x, y, 3.16), (1.3, .16, .05), WHITE, CK, .01)
        P(tube("Kelas_LampuTL", [(x - .6, y, 3.11), (x + .6, y, 3.11)], .022, TL, 2, 10, col=CK))
fan = [tube("f", [V((KX, -.5, 3.2)), V((KX, -.5, 2.85))], .02, METAL, 2, 8, col=CK), ellip("f", (KX, -.5, 2.82), (.12, .12, .07), WHITE, CK, seg=16)]
for i in range(3):
    a = TAU * i / 3 + .4
    fan.append(box("f", (KX + math.cos(a) * .5, -.5 + math.sin(a) * .5, 2.8), (.8 if abs(math.cos(a)) > .5 else .14, .14 if abs(math.cos(a)) > .5 else .8, .015), WHITE, CK, .01))
P(join("Kelas_KipasAngin", fan))
for y in (-4.5, -.5, 3.0):
    for x in (KX - 1.6, KX + 1.6):
        BG.lamp("Kelas_CahayaTL", (x, y, 3.05), 140, CK, (1, .96, .9), 1.3, .35)
BG.lamp("Kelas_CahayaIsi", (KX, -1.5, 3.0), 500, CK, (1, .93, .85), 7.0, 11.0)
BG.wall_holes("Kelas_DindingKanan", "y", KX + 4.05, -7.5, 4.6, 0, 3.2, [(-4.6, 1.0, 0, 2.15), (-2.2, 1.5, 1.2, 2.4), (.6, 1.5, 1.2, 2.4), (3.2, 1.2, 1.2, 2.4)], .1, WALL, CK)
box("Kelas_ListKanan", (KX + 3.98, -1.45, .45), (.04, 12.1, .9), GREEN, CK, .005)
box("Kelas_Pintu", (KX + 4.05, -4.6, 1.07), (.05, .96, 2.12), WOOD, CK, .01)
box("Kelas_PintuKaca", (KX + 4.02, -4.6, 1.65), (.02, .5, .55), KACA_T, CK, 0)
for y, w in ((-2.2, 1.5), (.6, 1.5), (3.2, 1.2)):
    box("Kelas_JendelaKananKaca", (KX + 4.05, y, 1.8), (.02, w, 1.2), KACA_T, CK, 0)
    fr = [box("f", (KX + 4.05, y, 1.8 + s_ * .63), (.14, w + .14, .08), WHITE, CK, .005) for s_ in (-1, 1)]
    fr += [box("f", (KX + 4.05, y + s_ * (w / 2 + .03), 1.8), (.14, .08, 1.34), WHITE, CK, .005) for s_ in (-1, 0, 1)]
    P(join("Kelas_JendelaKananBingkai", fr))
box("Kelas_LantaiKoridor", (KX + 5.6, -1.45, .06), (3.0, 12.2, .12), CONC, CK, .01)
for y in (-7.2, -3.6, 0, 3.6):
    box("Kelas_PilarKoridor", (KX + 6.9, y, 1.65), (.25, .25, 3.3), WALL, CK, .01)
box("Kelas_TembokKoridor", (KX + 6.9, -1.45, .5), (.15, 12.2, .8), TRIM, CK, .01)
box("Kelas_AtapKoridor", (KX + 5.6, -1.45, 3.35), (3.4, 12.4, .12), ROOF, CK, .01)
BG.tree_round("BG_PohonKoridor", (KX + 10.5, -3.0, 0), 1.6, CK)
BG.tree_round("BG_PohonKoridor", (KX + 11.0, 2.8, 0), 1.4, CK)
BG.palm("BG_KelapaKoridor", (KX + 9.5, -.2, 0), 10.0, CK, lean=(.6, 0))
BG.house_row("BG_RumahKoridor", KX + 13, KX + 30, -9, CK, haze=.15)
# kantin: atap asbes + kasau, pilar sisi kanan terbuka, halaman samping
ASB = mat("MAT_S_AtapAsbes", (214, 210, 200), .8, bump=.1, scale=3)
ASB["polished"] = True
box("Kantin_Atap", (NX, -1.45, 3.3), (8.4, 12.4, .06), ASB, CN, 0)
P(join("Kantin_Kasau", [box("k", (NX, -7.3 + j * 1.2, 3.22), (8.2, .1, .1), WOOD, CN, .005) for j in range(11)]
                    + [box("k", (NX + x, -1.45, 3.15), (.12, 12.2, .12), WOOD, CN, .005) for x in (-2.5, 0, 2.5)]))
for y in (-7.2, -3.6, 0, 3.6):
    box("Kantin_Pilar", (NX + 4.0, y, 1.6), (.22, .22, 3.2), WALL, CN, .01)
box("Kantin_TembokRendah", (NX + 4.0, -1.45, .35), (.15, 12.2, .7), GREEN, CN, .01)
BG.lamp("Kantin_CahayaIsi", (NX, -1.5, 3.05), 1000, CN, (1, .88, .72), 7.0, 11.0)
BG.lamp("Kantin_CahayaBohlam", (NX - .5, 1.8, 2.5), 60, CN, (1, .8, .55), .08, kind="POINT")
BG.boundary_wall("BG_TembokKantin", [(NX + 8.5, -8), (NX + 8.5, 8)], 2.0, CN)
BG.tree_round("BG_PohonKantin", (NX + 6.5, -4.2, 0), 1.5, CN)
BG.tree_round("BG_PohonKantin", (NX + 7.0, 2.5, 0), 1.3, CN)
BG.banana("BG_PisangKantin", (NX + 5.8, -.8, 0), 1.2, CN)
BG.bushes("BG_SemakKantin", [(NX + 5.0, y, 0) for y in (-6.5, -2.5, 1.5, 4.0)], CN)

for o in list(COL.objects):
    if o is not ROOT and o.name.split("_")[0] in ("Depan", "Gedung", "Gerbang", "Bendera", "Spanduk", "Voli"):
        COL.objects.unlink(o)
        CD.objects.link(o)
finish("ENV_Sekolah.blend")
