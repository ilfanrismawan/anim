"""Ban Stum v2: mesin gilas jalan (setum / stoomwals) mini UTUH versi "bayi" -> assets/ban_stum/PROP_BanStum.blend

blender -b --factory-startup --python-exit-code 1 -P scripts/build_ban_stum.py
Revisi 19 Des (pemilik): v1 hanya silinder drum dan terbaca seperti barbel, jadi sekarang dibuat utuh: drum baja depan +
spatbor kuning, badan mesin, kanopi operator, roda karet belakang, cerobong. Wajah bayi di panel depan (di atas drum).
v1 disimpan: scripts/build_ban_stum_v1_silinder.py, assets/ban_stum/PROP_BanStum_v1_silinder.blend.
Meter, Z atas, depan (arah maju & wajah) ke -Y, tanah z 0. Panjang ±0,66, lebar ±0,46, tinggi ±0,80.
Kontrol BANSTUM_Root (nama sama dengan v1 supaya blocking tetap jalan):
roll (1 = drum satu putaran), blink, cry, look_x, dot (dot bayi), squash (- gepeng / + melar, pivot tanah), asap (kepulan cerobong)."""
import sys
import random
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import char_lib as LB

LB.setup("PROP_BanStum", "BANSTUM_Root", "ban_stum", dict(
    roll=(0., 0., "putaran drum & roda, 1 = satu putaran drum"), blink=(0., 0., "kedip"),
    cry=(0., 0., "nangis: mulut terbuka + air mata"), look_x=(0., -1., "lirikan kiri-kanan"),
    dot=(1., 0., "dot bayi di mulut"), squash=(0., -1., "gepeng saat mendarat (-) / melar (+)"),
    asap=(0., 0., "kepulan asap kecil dari cerobong")))
from char_lib import *

TAU = 2 * math.pi
rnd = random.Random(3)

STEEL = mat("MAT_BanStum_Steel", (148, 152, 160), .38, metal=.85, bump=.10, scale=30)
YEL = mat("MAT_BanStum_Yellow", (238, 182, 26), .45, bump=.05, scale=40, coat=.3)
YEL_D = mat("MAT_BanStum_YellowDark", (206, 146, 18), .5, bump=.05, scale=40)
BLK = mat("MAT_BanStum_Black", (22, 22, 26), .5, bump=.04)
RUB = mat("MAT_BanStum_Rubber", (30, 30, 34), .85, bump=.15, scale=60)
HUB = mat("MAT_BanStum_Hub", (52, 52, 58), .35, metal=.7, bump=.03)
SEAT = mat("MAT_BanStum_Jok", (40, 40, 46), .6, bump=.05)
GLASS = mat("MAT_BanStum_Lampu", (255, 250, 220), .1, bump=0, coat=1, emit=.6)
WHITE = mat("MAT_BanStum_EyeWhite", (250, 250, 248), .2, bump=0, coat=1)
PUPIL = mat("MAT_BanStum_Pupil", (14, 12, 18), .15, bump=0, coat=1)
CATCH = mat("MAT_BanStum_Catch", (255, 255, 255), .2, bump=0, emit=1.5)
BLUSH = mat("MAT_BanStum_Blush", (246, 120, 140), .6, bump=0)
MOUTH = mat("MAT_BanStum_Mouth", (60, 14, 24), .6, bump=0)
PINK = mat("MAT_BanStum_DotPink", (255, 160, 190), .25, bump=0, coat=1)
TEAR = mat("MAT_BanStum_Tear", (150, 210, 255), .05, bump=0, coat=1)
TEAR.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = .6
SMOKE = mat("MAT_BanStum_Asap", (90, 90, 96), .9, sss=.2, bump=.1, scale=20)

SQ = empty("BANSTUM_Squash", (0, 0, 0), size=.4)          # pivot di tanah: gepeng tanpa melayang
SQ.parent = ROOT
drive(SQ, "scale", "squash", (1, .22), 2)
drive(SQ, "scale", "squash", (1, -.10), 0)
drive(SQ, "scale", "squash", (1, -.10), 1)


def P(o, par=SQ):
    o.parent = par
    return o


def rbox(n, c, size, m, p=5., seg=24, fm=None):
    """kotak membulat (superellipsoid) ukuran penuh size."""
    rx, ry, rz = (s / 2 for s in size)
    e = 2 / p
    sg = lambda x: math.copysign(abs(x) ** e, x)
    vs = []
    nr = seg // 2
    for i in range(nr + 1):
        a = -math.pi / 2 + math.pi * i / nr
        for j in range(seg):
            b = -math.pi + TAU * j / seg
            vs.append(V(c) + V((rx * sg(math.cos(a)) * sg(math.cos(b)), ry * sg(math.cos(a)) * sg(math.sin(b)), rz * sg(math.sin(a)))))
    o = mesh(n, vs, wrap(nr, seg), m)
    weld(o)
    normals(o)
    return o


def revolve_x(n, prof, center, m, na=72, fm_fn=None):
    """Profil [(x, r)] diputar di sumbu X (sumbu drum/roda)."""
    vs = []
    for x, r in prof:
        for j in range(na):
            a = TAU * j / na
            vs.append(V(center) + V((x, r * math.cos(a), r * math.sin(a))))
    fs = wrap(len(prof) - 1, na)
    o = mesh(n, vs, fs, m if not fm_fn else [m] + list(fm_fn[0]),
             fm=None if not fm_fn else [fm_fn[1](i, j) for i in range(len(prof) - 1) for j in range(na)])
    normals(o)
    return o


def disc_x(n, x, center, r, m, na=48, dome=.0):
    vs = [V(center) + V((x + dome, 0, 0))]
    for j in range(na):
        a = TAU * j / na
        vs.append(V(center) + V((x, r * math.cos(a), r * math.sin(a))))
    o = mesh(n, vs, [(0, 1 + j, 1 + (j + 1) % na) if x > 0 else (0, 1 + (j + 1) % na, 1 + j) for j in range(na)], m)
    return o


# ================================================================ drum baja depan (berputar lewat roll)
DC, DR, DW = V((0, -.20, .16)), .16, .19
DRUM = empty("BANSTUM_Spin", DC, size=.3)                 # nama v1 dipertahankan
P(DRUM)
drive(DRUM, "rotation_euler", "roll", (0, -TAU), 0)


def pd(o):
    for v in o.data.vertices:
        v.co = v.co - DC
    o.parent = DRUM
    return o


prof = [(-DW, DR - .030), (-DW - .004, DR - .010), (-DW + .006, DR + .002), (-DW + .03, DR + .004), (0, DR + .006),
        (DW - .03, DR + .004), (DW - .006, DR + .002), (DW + .004, DR - .010), (DW, DR - .030)]
pd(revolve_x("BANSTUM_Drum", prof, DC, STEEL, 96))
for x in (-.09, .09):
    pd(ringcurve(f"BANSTUM_Weld_{'L' if x < 0 else 'R'}", [DC + V((x, (DR + .006) * math.cos(TAU * i / 96), (DR + .006) * math.sin(TAU * i / 96))) for i in range(96)], .0028, STEEL))
for k in (1, -1):
    cap = disc_x(f"BANSTUM_DrumCap_{'L' if k > 0 else 'R'}", k * (DW - .002), DC, DR - .026, YEL_D, 48, k * .006)
    pd(cap)
    for b in range(6):                                      # baut di tutup drum (kelihatan berputar)
        a = TAU * b / 6
        pd(ellip(f"BANSTUM_DrumBolt_{k}_{b}", DC + V((k * (DW + .004), .085 * math.cos(a), .085 * math.sin(a))), (.006, .011, .011), HUB, seg=10))
    pd(ellip(f"BANSTUM_DrumHub_{k}", DC + V((k * (DW + .008), 0, 0)), (.014, .040, .040), HUB, seg=20))

# rangka garpu + spatbor kuning di atas drum
for k in (1, -1):
    P(rbox(f"BANSTUM_Garpu_{'L' if k > 0 else 'R'}", DC + V((k * (DW + .030), .02, .07)), (.030, .11, .22), YEL, 4, 20))
    P(ellip(f"BANSTUM_GarpuAs_{k}", DC + V((k * (DW + .048), 0, 0)), (.012, .030, .030), HUB, seg=16))
FR_R = DR + .040
fender = []
na = 30
for side, r in (("o", FR_R + .016), ("i", FR_R)):
    for i in range(2):
        x = (-1 if i == 0 else 1) * (DW + .045)
        for j in range(na + 1):
            a = math.radians(10 + 160 * j / na)
            fender.append(DC + V((x, -r * math.cos(a) * 1.0, r * math.sin(a))))
nn = na + 1
fs = []
for j in range(na):                                          # luar, dalam, dan dua sisi
    fs.append((j, j + 1, nn + j + 1, nn + j))
    o2 = 2 * nn
    fs.append((o2 + j, o2 + nn + j, o2 + nn + j + 1, o2 + j + 1))
    fs.append((j, o2 + j, o2 + j + 1, j + 1))
    fs.append((nn + j, nn + j + 1, o2 + nn + j + 1, o2 + nn + j))
FEN = mesh("BANSTUM_Spatbor", fender, fs, YEL)
normals(FEN)
mod(FEN, "BEVEL", True, width=.006, segments=2)
P(FEN)
# strip hazard di bibir depan spatbor
hz = []
for q in range(8):
    x0 = -DW - .045 + (2 * DW + .09) * q / 8
    if q % 2:
        continue
    a = math.radians(12)
    c = DC + V((x0 + (2 * DW + .09) / 16, -(FR_R + .017) * math.cos(a), (FR_R + .017) * math.sin(a)))
    hz.append(rbox("h", c, ((2 * DW + .09) / 8 * .9, .006, .05), BLK, 6, 12))
P(join("BANSTUM_Hazard", hz))

# ================================================================ badan mesin + panel wajah
BODY_C = V((0, .10, .40))
P(rbox("BANSTUM_Badan", BODY_C, (.42, .40, .36), YEL, 5, 32))
P(rbox("BANSTUM_Kap", BODY_C + V((0, .02, .155)), (.38, .34, .03), YEL_D, 6, 24))
FY = BODY_C.y - .20                                           # muka depan badan (-Y)
FZ = .485                                                    # pusat wajah
P(rbox("BANSTUM_PanelWajah", V((0, FY + .004, FZ - .005)), (.36, .02, .26), YEL, 6, 28))
FY -= .010
for k in (1, -1):                                            # kisi samping + lampu kecil di sudut bawah
    for q in range(3):
        P(rbox(f"BANSTUM_Kisi_{k}_{q}", BODY_C + V((k * .212, .04 + .045 * q, -.02)), (.006, .028, .12), BLK, 6, 12))
    P(ellip(f"BANSTUM_Lampu_{k}", (k * .150, FY - .004, .300), (.026, .010, .020), GLASS, seg=18))
    P(ringcurve(f"BANSTUM_LampuBingkai_{k}", [V((k * .150 + .028 * math.cos(TAU * i / 24), FY - .006, .300 + .022 * math.sin(TAU * i / 24))) for i in range(24)], .004, BLK))

# ---------------------------------------------------------------- wajah bayi di panel depan (-Y)
EX, EZ = .075, .035


def eyes(blink=0., look_x=0.):
    vs = []
    for k in (1, -1):
        cx, cz = k * EX, EZ
        sz = 1 - .92 * blink
        for lay, (rx, rz, dep, ox, oz) in enumerate(((.042, .052, .018, 0, 0), (.027, .033, .022, .012 * look_x, -.004), (.008, .010, .0245, .012 * look_x - .010, .008))):
            for i in range(9):
                a = math.pi / 2 * i / 8
                for j in range(24):
                    b = TAU * j / 24
                    x = cx + ox + rx * math.sin(a) * math.cos(b)
                    z = cz + (oz + rz * math.sin(a) * math.sin(b)) * sz
                    vs.append(V((x, FY - dep * math.cos(a) * .55 - .002 - .0015 * lay, FZ + z)))
    return vs


fs, fm = [], []
for e in range(2):
    for lay in range(3):
        off = (e * 3 + lay) * 9 * 24
        f_ = wrap(8, 24, off)
        fs += f_
        fm += [lay] * len(f_)
P(keyed("BANSTUM_Eyes", eyes, fs, [WHITE, PUPIL, CATCH], {"blink": dict(blink=1.), "look_x": dict(look_x=1.)}, fm=fm))
for k in (1, -1):
    P(ellip(f"BANSTUM_Blush_{'L' if k > 0 else 'R'}", (k * .128, FY - .001, FZ - .030), (.030, .003, .016), BLUSH, seg=16))
    P(tube(f"BANSTUM_Brow_{'L' if k > 0 else 'R'}", [V((k * (EX - .030), FY - .004, FZ + .105)), V((k * EX, FY - .005, FZ + .117)), V((k * (EX + .030), FY - .004, FZ + .109))], .0045, BLK, 12, 8))


def mouth(cry=0.):
    vs = [V((0, FY - .003, FZ - .070 - .020 * cry))]
    for j in range(40):
        t = TAU * j / 40
        mw = .036 + .012 * cry
        x = mw * math.cos(t)
        curve = (.30 - 1.0 * cry) * (x / mw) ** 2 * .022
        h = .006 + .040 * cry
        z = -.070 + curve + h * math.sin(t) * (1 if math.sin(t) < 0 else .35) - .020 * cry
        vs.append(V((x, FY - .003, FZ + z)))
    return vs


P(keyed("BANSTUM_Mouth", mouth, [(0, 1 + j, 1 + (j + 1) % 40) for j in range(40)][::-1], MOUTH, {"cry": dict(cry=1.)}))
DOT = join("BANSTUM_Dot", [ellip("d", (0, FY - .012, FZ - .070), (.040, .010, .026), PINK, seg=24),
                           ellip("d", (0, FY - .022, FZ - .070), (.012, .010, .012), PINK, seg=16),
                           ringcurve("d", [V((.020 * math.cos(TAU * i / 32), FY - .036, FZ - .070 + .020 * math.sin(TAU * i / 32))) for i in range(32)], .0042, PINK)])
P(DOT)
for i in range(3):
    drive(DOT, "scale", "dot", None, i)
TE = []
for k in (1, -1):
    Q = [V((k * (EX + .034), FY - .012, FZ + .020)), V((k * (EX + .052), FY - .018, FZ - .040)), V((k * (EX + .062), FY - .020, FZ - .110))]
    TE.append(tube("t", Q, lambda t: .006 + .006 * t, TEAR, 16, 10))
TEARS = P(join("BANSTUM_Tears", TE))
for i in range(3):
    drive(TEARS, "scale", "cry", None, i)

# ================================================================ kanopi operator, jok, setir, cerobong
TOP = BODY_C.z + .20
for kx in (1, -1):
    for ky in (-1, 1):
        P(tube(f"BANSTUM_Tiang_{kx}_{ky}", [V((kx * .175, BODY_C.y + ky * .150, TOP - .01)), V((kx * .172, BODY_C.y + ky * .150, TOP + .26))], .011, BLK, 4, 10))
P(rbox("BANSTUM_Atap", V((0, BODY_C.y, TOP + .27)), (.44, .40, .035), YEL, 6, 28))
P(rbox("BANSTUM_AtapBingkai", V((0, BODY_C.y, TOP + .25)), (.40, .36, .015), BLK, 6, 24))
P(rbox("BANSTUM_Jok", V((0, BODY_C.y + .07, TOP + .03)), (.16, .12, .05), SEAT, 4, 16))
P(rbox("BANSTUM_Sandaran", V((0, BODY_C.y + .13, TOP + .09)), (.16, .03, .12), SEAT, 4, 16))
P(tube("BANSTUM_TiangSetir", [V((0, BODY_C.y - .05, TOP)), V((0, BODY_C.y - .02, TOP + .10))], .008, BLK, 4, 8))
P(ringcurve("BANSTUM_Setir", [V((0, BODY_C.y - .02, TOP + .10)) + V((.045 * math.cos(TAU * i / 24), .012 * math.sin(TAU * i / 24), .040 * math.sin(TAU * i / 24))) for i in range(24)], .006, BLK))
EXH = V((.13, BODY_C.y + .10, TOP))
P(tube("BANSTUM_Cerobong", [EXH, EXH + V((0, 0, .14)), EXH + V((0, -.01, .19))], .016, BLK, 8, 14))
P(ellip("BANSTUM_CerobongTutup", EXH + V((0, -.012, .195)), (.022, .010, .022), BLK, seg=16))
puffs = [ellip("s", EXH + V((rnd.uniform(-.02, .02), rnd.uniform(-.02, .02), .24 + .05 * q)), (s, s, s * .9), SMOKE, seg=12)
         for q, s in enumerate((.030, .040, .050))]
SM = P(join("BANSTUM_Asap", puffs))
for i in range(3):
    drive(SM, "scale", "asap", None, i)

# ================================================================ roda karet belakang (ikut roll)
WC, WR = V((0, .25, .12)), .12
for k in (1, -1):
    pv = empty(f"BANSTUM_RodaPivot_{k}", WC + V((k * .20, 0, 0)), size=.1)
    P(pv)
    drive(pv, "rotation_euler", "roll", (0, -TAU * DR / WR), 0)
    c = WC + V((k * .20, 0, 0))
    tire = revolve_x(f"BANSTUM_Ban_{k}", [(-.045, WR - .045), (-.048, WR - .010), (-.040, WR), (0, WR + .004), (.040, WR), (.048, WR - .010), (.045, WR - .045)], c, RUB, 64)
    hub = ellip(f"BANSTUM_Velg_{k}", c + V((k * .044, 0, 0)), (.010, .060, .060), YEL, seg=20)
    nut = ellip(f"BANSTUM_VelgMur_{k}", c + V((k * .052, 0, 0)), (.008, .018, .018), HUB, seg=12)
    for o in (tire, hub, nut):
        for v in o.data.vertices:
            v.co = v.co - c
        o.parent = pv
    P(rbox(f"BANSTUM_SpatborBlk_{k}", c + V((0, -.01, WR + .045)), (.11, .22, .03), YEL_D, 5, 16))

finish("PROP_BanStum.blend")
