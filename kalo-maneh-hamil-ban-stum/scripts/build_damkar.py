"""Mobil damkar clay berwajah -> assets/damkar/PROP_Damkar.blend (S02 "jangan langsung manggil damkar")

blender -b --factory-startup --python-exit-code 1 -P scripts/build_damkar.py
Meter, Z atas, depan ke -Y (panjang ±4,6 m, lebar 2 m, tinggi kabin 2,2 m). Sub-collection PROP_Damkar, root DAMKAR_Root.
Meriam air menyembul dari mulut. Kontrol: lampu_merah, lampu_biru (nyala sirene, kunci bergantian untuk kedip), semprot (0 mati, 1 air penuh),
roda (putaran roda, 1 = satu putaran). Meriam air: objek Damkar_Meriam (pivot, arah tembak = -Y lokal);
scene mengarahkan Meriam dan mengatur panjang lewat skala Y empty Damkar_Arah (1 = 1 m).
Generik: tanpa logo instansi asli; tulisan hanya "DAMKAR" + "113"."""
import sys
import math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import char_lib as LB

LB.setup("SET_Damkar", "DAMKAR_Root", "damkar", dict(
    lampu_merah=(0., 0., "nyala lampu sirene merah"), lampu_biru=(0., 0., "nyala lampu sirene biru"),
    semprot=(0., 0., "semprotan air meriam (0 mati, 1 penuh)"), roda=(0., -1., "putaran roda (1 = satu putaran)")))
from char_lib import *

TAU = 2 * math.pi
col = subcollection("PROP_Damkar")


def put(o, parent=None):
    for c_ in list(o.users_collection):
        if c_ != col:
            c_.objects.unlink(o)
    if o.name not in col.objects:
        col.objects.link(o)
    o.parent = parent or ROOT
    return o


def box(n, c, s, m, bev=.03, seg=3):
    x, y, z = (q / 2 for q in s)
    vs = [V(c) + V((sx * x, sy * y, sz * z)) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    o = mesh(n, vs, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m)
    normals(o)
    for p in o.data.polygons:
        p.use_smooth = False
    if bev:
        mod(o, "BEVEL", width=bev, segments=seg)
    return put(o)


def cyl(n, c, r, w, m, axis="X", seg=32, bev=.02):
    """silinder (roda dll.), sumbu lokal X atau Y."""
    vs = []
    for s_ in (-w / 2, w / 2):
        for j in range(seg):
            a = TAU * j / seg
            p = V((s_, r * math.cos(a), r * math.sin(a))) if axis == "X" else V((r * math.cos(a), s_, r * math.sin(a)))
            vs.append(p)
    fs = [tuple(range(seg))[::-1], tuple(range(seg, 2 * seg))] + [(j, (j + 1) % seg, seg + (j + 1) % seg, seg + j) for j in range(seg)]
    o = mesh(n, vs, fs, m)
    normals(o)
    o.location = c
    if bev:
        mod(o, "BEVEL", width=bev, segments=2, limit_method="ANGLE")
    return put(o)


RED = mat("MAT_DK_MerahDamkar", (214, 34, 30), .38, bump=.04, coat=.5)
REDD = mat("MAT_DK_MerahTua", (150, 22, 22), .45, bump=.04)
WHITE = mat("MAT_DK_PutihStrip", (246, 244, 236), .45, bump=.02)
SILV = mat("MAT_DK_Perak", (190, 192, 196), .25, metal=.85, bump=.02)
DARK = mat("MAT_DK_Gelap", (36, 36, 42), .6, bump=.05)
TIRE = mat("MAT_DK_Ban", (26, 26, 28), .8, bump=.2, scale=90)
GLASS = mat("MAT_DK_Kaca", (40, 72, 112), .08, coat=1., bump=0)
HEAD = mat("MAT_DK_LampuDepan", (255, 238, 190), .2, bump=0, emit=2.)
EYEW = mat("MAT_DK_MataPutih", (252, 252, 252), .3, bump=0, coat=.6)
EYEB = mat("MAT_DK_Pupil", (18, 18, 22), .2, bump=0, coat=.8)
SHINE = mat("MAT_DK_Kilau", (255, 255, 255), .2, bump=0, emit=3.)
CHEEK = mat("MAT_DK_Pipi", (255, 140, 150), .5, bump=0)
SIRR = mat("MAT_DK_SireneMerah", (245, 30, 30), .2, bump=0)
SIRB = mat("MAT_DK_SireneBiru", (30, 95, 255), .2, bump=0)
for m_, k in ((SIRR, "lampu_merah"), (SIRB, "lampu_biru")):
    i = m_.node_tree.nodes["Principled BSDF"].inputs
    i["Emission Color"].default_value = m_.diffuse_color
    drive(i["Emission Strength"], "default_value", k, (.3, 22.))
WATER = mat("MAT_DK_Air", (170, 215, 255), .05, bump=0, coat=1.)
WATER.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .62
WATER.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = WATER.diffuse_color
WATER.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .35
WATER.surface_render_method = "BLENDED"

# ---------------------------------------------------------------- badan
box("Damkar_Kabin", (0, -1.55, 1.27), (2.0, 1.36, 1.86), RED, .2, 4)
box("Damkar_Bak", (0, .85, 1.05), (2.0, 3.3, 1.5), RED, .14, 4)
box("Damkar_Sasis", (0, -.1, .42), (1.8, 4.5, .3), DARK, .05)
box("Damkar_Bemper", (0, -2.3, .52), (2.12, .26, .3), SILV, .08)
box("Damkar_BemperBelakang", (0, 2.55, .5), (2.0, .16, .24), SILV, .05)
for sx in (-1, 1):                                             # strip putih, jendela samping, panel rolling door
    box(f"Damkar_Strip_{sx:+d}", (sx * 1.005, .1, .98), (.03, 4.55, .16), WHITE, .01)
    box(f"Damkar_JendelaSamping_{sx:+d}", (sx * 1.0, -1.62, 1.72), (.04, .9, .62), GLASS, .05)
    for k, y in enumerate((1.95,)):                          # 1 panel belakang; tengah untuk tulisan DAMKAR
        box(f"Damkar_Pintu_{sx:+d}_{k}", (sx * 1.005, y, 1.36), (.03, .78, .62), SILV, .02)
        for r in range(5):
            box(f"Damkar_PintuRusuk_{sx:+d}_{k}_{r}", (sx * 1.022, y, 1.12 + r * .12), (.012, .74, .02), DARK, 0)
# tulisan samping: font bawaan Blender (tanpa file font luar, aman untuk render Vast.ai)
for sx in (-1, 1):
    for txt, y, z, s_ in (("DAMKAR", .62, 1.36, .4), ("113", -1.5, 1.2, .3)):
        cu = bpy.data.curves.new(f"Damkar_Teks_{txt}_{sx:+d}", "FONT")
        cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y = txt, s_, .008, "CENTER", "CENTER"
        t = bpy.data.objects.new(cu.name, cu)
        t.data.materials.append(WHITE)
        t.location = (sx * 1.03, y, z)
        t.rotation_euler = (math.radians(90), 0, math.radians(90 * sx))
        col.objects.link(t)
        t.parent = ROOT

# ---------------------------------------------------------------- wajah (depan -Y)
F = -2.235
box("Damkar_KacaDepan", (0, F + .01, 1.68), (1.72, .04, .78), GLASS, .08)
for sx in (-1, 1):
    put(ellip(f"Damkar_MataPutih_{sx:+d}", (sx * .42, F - .03, 1.66), (.27, .035, .31), EYEW, seg=32))
    put(ellip(f"Damkar_Pupil_{sx:+d}", (sx * .38, F - .065, 1.6), (.12, .02, .14), EYEB, seg=24))
    put(ellip(f"Damkar_Kilau_{sx:+d}", (sx * .34, F - .085, 1.68), (.04, .01, .045), SHINE, seg=12))
    put(tube(f"Damkar_Alis_{sx:+d}", [(sx * .72, F - .04, 2.06), (sx * .45, F - .045, 2.03), (sx * .17, F - .04, 1.96)], .035, DARK, 12, 10))
    put(ellip(f"Damkar_Pipi_{sx:+d}", (sx * .78, F - .02, 1.12), (.13, .02, .08), CHEEK, seg=16))
    put(ellip(f"Damkar_LampuDepan_{sx:+d}", (sx * .74, F - .02, .86), (.15, .05, .15), HEAD, seg=24))
# mulut = gril senyum lebar (setengah elips) + gigi putih
mv, mf = [], []
for j in range(17):
    a = math.pi * j / 16
    mv += [V((-.5 * math.cos(a), F - .02, 1.12 - .26 * math.sin(a))), V((-.5 * math.cos(a), F - .02, 1.12))]
mv = [V((p.x, p.y, p.z)) for p in mv]
mo = mesh("Damkar_Mulut", mv + [p + V((0, .05, 0)) for p in mv],
          [(2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1) for j in range(16)], DARK)
mod(mo, "SOLIDIFY", thickness=.03)
put(mo)
box("Damkar_Gigi", (0, F - .035, 1.085), (.7, .02, .06), WHITE, .01)

# ---------------------------------------------------------------- sirene, tangga, meriam air
box("Damkar_SireneDasar", (0, -1.55, 2.24), (1.5, .36, .08), DARK, .02)
box("Damkar_SireneMerah", (-.4, -1.55, 2.36), (.66, .3, .17), SIRR, .05)
box("Damkar_SireneBiru", (.4, -1.55, 2.36), (.66, .3, .17), SIRB, .05)
cyl("Damkar_TanggaDudukan", (0, 2.05, 1.9), .3, .12, SILV, axis="Y")
bpy.data.objects["Damkar_TanggaDudukan"].rotation_euler.x = math.radians(90)
rails = [V((0, 2.1, 1.98)), V((0, -1.1, 2.42))]
for sx in (-.32, .32):
    put(tube(f"Damkar_TanggaRel_{sx:+.0f}{'L' if sx < 0 else 'R'}", [rails[0] + V((sx, 0, 0)), rails[1] + V((sx, 0, 0))], .035, SILV, 8, 10))
for k in range(11):
    p = rails[0].lerp(rails[1], (k + .5) / 11)
    put(tube(f"Damkar_TanggaAnak_{k}", [p + V((-.32, 0, 0)), p + V((.32, 0, 0))], .022, SILV, 4, 8))
# meriam air keluar dari mulut (gaya kartun): pivot di dalam kabin, laras menyembul dari gril senyum
MER = empty("Damkar_Meriam", (0, -1.95, .99), col, .2)
MER.parent = ROOT
put(tube("Damkar_MeriamLaras", [(0, 0, 0), (0, -.4, 0), (0, -.72, 0)], lambda t: .08 - .03 * t, SILV, 10, 16), MER)
put(tube("Damkar_MeriamMoncong", [(0, -.66, 0), (0, -.8, 0)], .055, RED, 4, 14), MER)
ARAH = empty("Damkar_Arah", (0, -.8, 0), col, .1)
ARAH.parent = MER


def stream(t):
    return .05 + .07 * t ** .8


P_ = [V((.015 * math.sin(i * 1.7), -i / 10, .01 * math.cos(i * 2.3))) for i in range(11)]
AIR = put(tube("Damkar_Air", P_, stream, WATER, 40, 14), ARAH)
for k in range(10):                                            # cipratan di ujung
    a = TAU * k / 10
    put(ellip(f"Damkar_Ciprat_{k}", (.16 * math.cos(a), -1.0 + .05 * math.sin(k * 3.1), .16 * math.sin(a)),
              (.035, .05, .035), WATER, seg=10), AIR)
for i, lin in ((0, (.35, .65)), (1, (0., 1.)), (2, (.35, .65))):
    drive(AIR, "scale", "semprot", lin, i)

# ---------------------------------------------------------------- roda
for y in (-1.5, .7, 1.65):
    for sx in (-1, 1):
        w = cyl(f"Damkar_Roda_{sx:+d}_{y:+.1f}", (sx * .9, y, .45), .45, .34, TIRE, seg=36, bev=.06)
        cyl(f"Damkar_Velg_{sx:+d}_{y:+.1f}", (0, 0, 0), .22, .36, SILV, seg=24, bev=.02).parent = w
        drive(w, "rotation_euler", "roda", (0., TAU), 0)   # + = maju (-Y)

for o in col.objects:
    o["style"] = "clay/stylized"
finish("PROP_Damkar.blend")
