"""Ban Stum (silinder besi mesin setum, versi "bayi") -> assets/ban_stum/PROP_BanStum.blend

blender -b --factory-startup --python-exit-code 1 -P scripts/build_ban_stum.py
Meter, Z atas, sumbu gelinding = Y, wajah di tutup samping menghadap -Y.
Kontrol (custom property BANSTUM_Root): roll (0..1 = satu putaran), blink, cry, look_x, dot (dot bayi), squash."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import char_lib as LB

LB.setup("PROP_BanStum", "BANSTUM_Root", "ban_stum", dict(
    roll=(0., 0., "putaran gelinding, 1 = satu putaran penuh"), blink=(0., 0., "kedip"),
    cry=(0., 0., "nangis: mulut terbuka + air mata"), look_x=(0., -1., "lirikan kiri-kanan"),
    dot=(1., 0., "dot bayi di mulut"), squash=(0., -1., "gepeng saat mendarat (-) / melar (+)")))
from char_lib import *

TAU = 2 * math.pi
R, W = .26, .23                     # jari-jari & setengah lebar silinder (skala "bayi"; skala di scene bebas)
C = V((0, 0, R))

STEEL = mat("MAT_BanStum_Steel", (148, 152, 160), .38, metal=.85, bump=.10, scale=30)
YEL = mat("MAT_BanStum_Yellow", (238, 182, 26), .45, bump=.05, scale=40, coat=.3)
BLK = mat("MAT_BanStum_Black", (22, 22, 26), .5, bump=.04)
HUB = mat("MAT_BanStum_Hub", (52, 52, 58), .35, metal=.7, bump=.03)
WHITE = mat("MAT_BanStum_EyeWhite", (250, 250, 248), .2, bump=0, coat=1)
PUPIL = mat("MAT_BanStum_Pupil", (14, 12, 18), .15, bump=0, coat=1)
CATCH = mat("MAT_BanStum_Catch", (255, 255, 255), .2, bump=0, emit=1.5)
BLUSH = mat("MAT_BanStum_Blush", (246, 120, 140), .6, bump=0)
MOUTH = mat("MAT_BanStum_Mouth", (60, 14, 24), .6, bump=0)
PINK = mat("MAT_BanStum_DotPink", (255, 160, 190), .25, bump=0, coat=1)
TEAR = mat("MAT_BanStum_Tear", (150, 210, 255), .05, bump=0, coat=1)
TEAR.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = .6

SQ = empty("BANSTUM_Squash", (0, 0, 0), size=.4)          # pivot di tanah: gepeng tanpa melayang
SQ.parent = ROOT
drive(SQ, "scale", "squash", (1, .22), 2)
drive(SQ, "scale", "squash", (1, -.10), 0)
drive(SQ, "scale", "squash", (1, -.10), 1)
SPIN = empty("BANSTUM_Spin", C, size=.3)
SPIN.parent = SQ
drive(SPIN, "rotation_euler", "roll", (0, TAU), 1)


def par(o):
    """Bekukan ke koordinat lokal Spin lalu parent."""
    for v in o.data.vertices:
        v.co = v.co - C
    if o.data.shape_keys:
        for kb in o.data.shape_keys.key_blocks:
            for d in kb.data:
                d.co = d.co - C
    o.parent = SPIN
    return o


# ---------------------------------------------------------------- silinder besi (revolusi di sumbu Y)
PROF = [(R - .028, -W + .006), (R - .012, -W - .002), (R - .002, -W + .008), (R + .002, -W + .040),
        (R + .006, 0), (R + .002, W - .040), (R - .002, W - .008), (R - .012, W + .002), (R - .028, W - .006)]
NA = 96
vs = []
for r, y in [cr([V((r, y, 0)) for r, y in PROF], i / 40)[:2] for i in range(41)]:
    for j in range(NA):
        a = TAU * j / NA
        vs.append(V((r * math.cos(a), y, R + r * math.sin(a))))
par(mesh("BANSTUM_Shell", vs, wrap(40, NA), STEEL))
# garis las & baret melingkar
for y in (-.11, .11):
    par(ringcurve(f"BANSTUM_Weld_{'L' if y < 0 else 'R'}", [V(((R + .0055) * math.cos(TAU * i / 96), y, R + (R + .0055) * math.sin(TAU * i / 96))) for i in range(96)], .0028, STEEL))

# ---------------------------------------------------------------- tutup samping kuning + strip hazard
for s, k in (("F", -1), ("B", 1)):
    vs, fs, fm = [], [], []
    rings = [0, .06, .12, R - .075, R - .050, R - .030]
    n = 96
    for i, rr in enumerate(rings):
        dome = .010 * (1 - (rr / R) ** 2)
        for j in range(n):
            a = TAU * j / n
            vs.append(V((rr * math.cos(a), k * (W - .008 + dome), R + rr * math.sin(a))))
    fs = wrap(len(rings) - 1, n)
    for i in range(len(rings) - 1):
        for j in range(n):
            fm.append(2 if i == 3 and (j // 6) % 2 else (1 if i == 3 else 0))   # strip hazard hitam-kuning
    o = mesh("BANSTUM_Cap_" + s, vs, fs, [YEL, YEL, BLK], fm=fm)
    weld(o)
    normals(o)
    par(o)
    # hub + baut (hub di belakang lebih menonjol; depan dipakai wajah, hub kecil di tengah dahi)
    if k > 0:
        hub = [V((0, k * (W + .004), R)), V((0, k * (W + .045), R)), V((0, k * (W + .060), R))]
        par(tube("BANSTUM_Hub_B", hub, lambda t: .060 - .020 * t, HUB, 8, 32))
        for b in range(6):
            a = TAU * b / 6
            par(ellip(f"BANSTUM_Bolt_{b}", (.090 * math.cos(a), k * (W + .004), R + .090 * math.sin(a)), (.011, .008, .011), HUB, seg=12))
    else:
        for b in range(8):
            a = TAU * b / 8 + .2
            par(ellip(f"BANSTUM_FBolt_{b}", ((R - .045) * math.cos(a), -W - .0005, R + (R - .045) * math.sin(a)), (.0075, .005, .0075), HUB, seg=10))

# ---------------------------------------------------------------- wajah bayi di tutup depan (-Y)
FY = -W - .004                                     # permukaan tutup depan (sedikit menonjol ke -Y)
EX, EZ = .072, .040


def eyes(blink=0., look_x=0.):
    vs = []
    for k in (1, -1):
        cx, cz = k * EX, EZ
        sz = 1 - .92 * blink
        for lay, (rx, rz, dep, ox, oz) in enumerate(((.040, .050, .018, 0, 0), (.026, .032, .022, .012 * look_x, -.004), (.008, .010, .0245, .012 * look_x - .010, .008))):
            for i in range(9):
                a = math.pi / 2 * i / 8
                for j in range(24):
                    b = TAU * j / 24
                    x = cx + ox + rx * math.sin(a) * math.cos(b)
                    z = cz + (oz + rz * math.sin(a) * math.sin(b)) * sz
                    vs.append(V((x, FY - dep * math.cos(a) * .55 - .002 - .0015 * lay, R + z)))
    return vs


fs, fm = [], []
for e in range(2):
    for lay in range(3):
        off = (e * 3 + lay) * 9 * 24
        f_ = wrap(8, 24, off)
        fs += f_
        fm += [lay] * len(f_)
par(keyed("BANSTUM_Eyes", eyes, fs, [WHITE, PUPIL, CATCH], {"blink": dict(blink=1.), "look_x": dict(look_x=1.)}, fm=fm))

for k in (1, -1):
    par(ellip(f"BANSTUM_Blush_{'L' if k > 0 else 'R'}", (k * .125, FY - .001, R - .012), (.030, .003, .016), BLUSH, seg=16))
    par(tube(f"BANSTUM_Brow_{'L' if k > 0 else 'R'}", [V((k * (EX - .030), FY - .004, R + .110)), V((k * EX, FY - .005, R + .122)), V((k * (EX + .030), FY - .004, R + .114))], .0045, BLK, 12, 8))


def mouth(cry=0.):
    vs = [V((0, FY - .003, R - .070 - .020 * cry))]
    for j in range(40):
        t = TAU * j / 40
        mw = .036 + .012 * cry
        x = mw * math.cos(t)
        curve = (.30 - 1.0 * cry) * (x / mw) ** 2 * .022           # senyum -> sudut turun saat nangis
        h = .006 + .040 * cry
        z = -.070 + curve + h * math.sin(t) * (1 if math.sin(t) < 0 else .35) - .020 * cry
        vs.append(V((x, FY - .003, R + z)))
    return vs


par(keyed("BANSTUM_Mouth", mouth, [(0, 1 + j, 1 + (j + 1) % 40) for j in range(40)][::-1], MOUTH, {"cry": dict(cry=1.)}))

# dot bayi (bisa dimatikan lewat 'dot')
DOT = join("BANSTUM_Dot", [ellip("d", (0, FY - .012, R - .070), (.040, .010, .026), PINK, seg=24),
                           ellip("d", (0, FY - .022, R - .070), (.012, .010, .012), PINK, seg=16),
                           ringcurve("d", [V((.020 * math.cos(TAU * i / 32), FY - .036, R - .070 + .020 * math.sin(TAU * i / 32))) for i in range(32)], .0042, PINK)])
par(DOT)
for i in range(3):
    drive(DOT, "scale", "dot", None, i)

# air mata (muncul saat cry)
TE = []
for k in (1, -1):
    P = [V((k * (EX + .032), FY - .012, R + .020)), V((k * (EX + .050), FY - .018, R - .040)), V((k * (EX + .060), FY - .020, R - .110))]
    TE.append(tube("t", P, lambda t: .006 + .006 * t, TEAR, 16, 10))
TEARS = par(join("BANSTUM_Tears", TE))
for i in range(3):
    drive(TEARS, "scale", "cry", None, i)

finish("PROP_BanStum.blend")
