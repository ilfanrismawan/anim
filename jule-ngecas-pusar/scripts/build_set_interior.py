"""Set interior -> assets/sets_jule/SET_Interior_Jule.blend
blender -b --factory-startup --python-exit-code 1 -P scripts/build_set_interior.py
  ENV_Dapur (x 0)       dapur rumah malam: lantai keramik, dinding, lorong (pintu di dinding kiri), konter + kompor,
                        kulkas 2 pintu (magnet "ES BATU"), rak piring. Kucing tidur di atas kulkas ditaruh di scene (z 1,78).
  ENV_MejaServis (x 8)  sudut tukang servis: meja + alas, lampu meja lengan, obeng, multimeter generik, solder,
                        rak HP rusak, papan "TERIMA SERVIS MANUSIA", bangku, kursi untuk Jule.
Depan kamera ke -Y. Kontrol (INTERIOR_Root): lampu_dapur, pintu_kulkas, lampu_meja."""
import sys
import random
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import char_lib as LB

LB.setup("SET_Interior_Jule", "INTERIOR_Root", "sets_jule", dict(
    lampu_dapur=(0., 0., "lampu langit-langit dapur (malam = 0, adegan disinari sein)"),
    pintu_kulkas=(0., 0., "pintu kulkas atas terbuka"),
    lampu_meja=(1., 0., "lampu meja servis")))
from char_lib import *
import backdrop_lib as BG

TAU = 2 * math.pi
rnd = random.Random(3)
bx = BG.bx


def P(o, par=None):
    o.parent = par or ROOT
    return o


def B(n, c, s, m, col, bev=.008, par=None):
    o = bx(n, (0, 0, 0), s, m, col)
    o.location = c
    if bev:
        mod(o, "BEVEL", width=bev, segments=2)
    return P(o, par)


def cyl(n, c, r, h, m, col, seg=24, par=None):
    vs = [V((r * math.cos(TAU * j / seg), r * math.sin(TAU * j / seg), z)) for z in (-h / 2, h / 2) for j in range(seg)]
    o = mesh(n, vs, wrap(1, seg) + [tuple(range(seg))[::-1], tuple(range(seg, 2 * seg))], m, col)
    normals(o)
    o.location = c
    return P(o, par)


def texmat(n, f, rough=.5, emit=0.):
    m = mat(n, (255, 255, 255), rough, bump=0)
    t, _ = img_node(m, f)
    b = m.node_tree.nodes["Principled BSDF"].inputs
    m.node_tree.links.new(t.outputs[0], b["Base Color"])
    if emit:
        m.node_tree.links.new(t.outputs[0], b["Emission Color"])
        b["Emission Strength"].default_value = emit
    return m


def quad(n, c, w, h, m, col, par=None):
    c = V(c)
    o = mesh(n, [c + V((-w / 2, 0, -h / 2)), c + V((w / 2, 0, -h / 2)), c + V((w / 2, 0, h / 2)), c + V((-w / 2, 0, h / 2))], [(0, 1, 2, 3)], m, col)
    uv = o.data.uv_layers.new(name="UVMap")
    for i, d in enumerate(uv.data):
        d.uv = [(0, 0), (1, 0), (1, 1), (0, 1)][i]
    o.data.polygons[0].use_smooth = False
    return P(o, par)


# ================================================================ ENV_Dapur
c = subcollection("ENV_Dapur")
m_tile = mat("Lantai_Keramik", (214, 208, 196), .35)
m_wall = mat("Dinding_Dapur", (236, 222, 186), .85)
m_wall2 = mat("Dinding_KeramikDapur", (196, 226, 222), .3)
m_wood = mat("Kayu_Konter", (150, 100, 62), .6)
m_top = mat("Konter_Granit_Concrete", (70, 72, 78), .3)
m_steel = mat("Metal_Kompor", (40, 40, 44), .3, metal=.7, bump=0)
m_fr = mat("Kulkas_Plastic", (226, 236, 240), .25, bump=0, coat=.6)
m_hd = mat("Kulkas_Handle_Silver", (190, 192, 198), .2, metal=1, bump=0)
B("Dapur_Lantai", (0, 0, -.02), (4.2, 3.6, .04), m_tile, c, 0)
P(BG.wall_holes("Dapur_DindingBelakang", "x", 1.8, -2.1, 2.1, 0, 2.7, [], .12, m_wall, c))
P(BG.wall_holes("Dapur_DindingKiri", "y", -2.1, -1.8, 1.8, 0, 2.7, [(-.4, .9, 0, 2.05)], .12, m_wall, c))   # lorong
B("Dapur_Kusen", (-2.1, -.4, 2.1), (.16, 1.04, .1), m_wood, c)
B("Dapur_Plafon", (0, 0, 2.72), (4.2, 3.6, .04), mat("Dinding_Plafon", (240, 238, 230), .9), c, 0)
# backsplash keramik
B("Dapur_Backsplash", (.6, 1.73, 1.2), (2.6, .02, .6), m_wall2, c, 0)
# konter + kompor
B("Dapur_KonterBawah", (.6, 1.45, .42), (2.6, .6, .84), m_wood, c)
B("Dapur_KonterAtas", (.6, 1.43, .865), (2.66, .66, .05), m_top, c)
for i in range(4):
    B(f"Dapur_PintuLaci{i}", (-.4 + i * .65, 1.14, .42), (.6, .02, .74), mat("Kayu_PintuLaci", (170, 118, 74), .55), c, .004)
B("Kompor_Badan", (1.2, 1.45, .93), (.7, .42, .08), m_steel, c, .01)
for s in (-1, 1):
    cyl(f"Kompor_Tungku{s}", (1.2 + s * .17, 1.45, .98), .08, .02, mat("Metal_Tungku", (22, 22, 24), .4, metal=.8, bump=0), c)
cyl("Panci_Badan", (1.03, 1.45, 1.06), .1, .14, mat("Metal_Panci_Silver", (200, 200, 205), .25, metal=1, bump=0), c)
# rak piring
B("RakPiring", (-.25, 1.6, 1.0), (.5, .22, .22), mat("RakPiring_Plastic", (90, 160, 220), .4, bump=0), c, .005)
for i in range(5):
    cyl(f"Piring{i}", (-.4 + i * .075, 1.6, 1.15), .09, .012, mat("Piring_Plastic", (246, 246, 240), .3, bump=0), c).rotation_euler.x = math.pi / 2
# kulkas 2 pintu
kx, ky = 1.55, .9
B("Kulkas_Badan", (kx, ky, .875), (.7, .66, 1.75), m_fr, c, .03)
pt = P(empty("Kulkas_EngselAtas", (kx + .35, ky - .335, 1.32), c, .05))
drive(pt, "rotation_euler", "pintu_kulkas", (0, -1.9), index=2)
B("Kulkas_PintuAtas", (-.35, -.015, 0), (.69, .03, .8), m_fr, c, .02, par=pt)
B("Kulkas_PintuBawah", (kx, ky - .35, .44), (.69, .03, .8), m_fr, c, .02)
B("Kulkas_HandleAtas", (-.62, -.05, -.25), (.025, .03, .25), m_hd, c, .008, par=pt)
B("Kulkas_HandleBawah", (kx - .27, ky - .385, .7), (.025, .03, .25), m_hd, c, .008)
quad("Kulkas_Magnet", (-.25, -.032, .18), .14, .07, texmat("Magnet_Kertas", "label_kulkas.png"), c, par=pt)
lamp = BG.lamp("Dapur_LampuPlafon", (0, .3, 2.6), 60, c, (1, .95, .85), .5, kind="AREA")
drive(lamp.data, "energy", "lampu_dapur", (0, 120))
B("Dapur_LampuKap", (0, .3, 2.66), (.5, .5, .06), mat("Lampu_Kap", (250, 250, 245), .5, bump=0, emit=.2), c, .01)

# ================================================================ ENV_MejaServis
c = subcollection("ENV_MejaServis")
ox = 8.
m_desk = mat("Kayu_MejaServis", (120, 86, 60), .55)
m_mat = mat("Alas_MejaServis_Plastic", (40, 120, 90), .7, bump=0)
B("Servis_Lantai", (ox, 0, -.02), (4.2, 3.6, .04), mat("Lantai_KeramikServis", (190, 190, 184), .4), c, 0)
P(BG.wall_holes("Servis_DindingBelakang", "x", 1.8, ox - 2.1, ox + 2.1, 0, 2.7, [], .12, mat("Dinding_Servis", (226, 232, 238), .85), c))
B("Servis_Pegboard", (ox, 1.73, 1.6), (2.0, .02, .9), mat("Pegboard_Kayu", (200, 170, 130), .7), c, 0)
for i in range(18):   # lubang pegboard (titik gelap)
    for j in range(6):
        cyl(f"Peg_{i}_{j}", (ox - .95 + i * .11, 1.715, 1.2 + j * .15), .008, .004, mat("Peg_Lubang", (60, 46, 34), .9, bump=0), c, 8).rotation_euler.x = math.pi / 2
B("Servis_MejaAtas", (ox, 1.25, .78), (1.6, .75, .05), m_desk, c)
for sx in (-1, 1):
    for sy in (-1, 1):
        B(f"Servis_KakiMeja{sx}{sy}", (ox + sx * .72, 1.25 + sy * .3, .38), (.05, .05, .76), m_desk, c, .005)
B("Servis_Alas", (ox, 1.2, .81), (1.1, .5, .008), m_mat, c, .002)
# lampu meja lengan
lb = (ox + .6, 1.45, .81)
cyl("LampuMeja_Dasar", (lb[0], lb[1], .82), .07, .02, m_steel, c)
P(tube("LampuMeja_Lengan", [V((lb[0], lb[1], .83)), V((lb[0] - .05, lb[1] + .02, 1.15)), V((lb[0] - .25, lb[1] - .05, 1.3)), V((lb[0] - .4, lb[1] - .15, 1.22))], .01, m_steel, col=c))
kap = ellip("LampuMeja_Kap", (lb[0] - .42, lb[1] - .17, 1.2), (.08, .08, .05), mat("LampuMeja_Kap_Metal", (220, 60, 50), .3, metal=.4, bump=0), c)
P(kap)
lm = BG.lamp("LampuMeja_Light", (lb[0] - .42, lb[1] - .17, 1.15), 40, c, (1, .9, .75), .08, kind="SPOT")
lm.data.spot_size = 1.4
drive(lm.data, "energy", "lampu_meja", (0, 40))
# obeng x3
for i, cc in enumerate([(220, 60, 50), (240, 190, 40), (60, 120, 220)]):
    o = cyl(f"Obeng{i}_Gagang", (ox - .45 + i * .06, 1.05, .83), .012, .09, mat(f"Obeng{i}_Plastic", cc, .35, bump=0), c)
    o.rotation_euler = (math.pi / 2, 0, .2 * i)
    s = cyl(f"Obeng{i}_Batang", (ox - .45 + i * .06, .97, .83), .003, .08, m_hd, c)
    s.rotation_euler = (math.pi / 2, 0, .2 * i)
# multimeter generik
B("Multimeter_Badan", (ox - .1, 1.32, .86), (.12, .05, .2), mat("Multimeter_Plastic", (240, 200, 40), .4, bump=0), c, .01).rotation_euler.x = -.6
B("Multimeter_Layar", (ox - .1, 1.29, .9), (.08, .005, .05), mat("Multimeter_Layar", (150, 170, 140), .2, bump=0, emit=.4), c, .002).rotation_euler.x = -.6
for s, cc in ((-1, (20, 20, 20)), (1, (210, 40, 40))):
    P(tube(f"Multimeter_Kabel{s}", [V((ox - .1 + s * .03, 1.3, .8)), V((ox + s * .15, 1.15, .815)), V((ox + s * .25, 1.0, .815))], .003, mat(f"Kabel_Probe{s}", cc, .4, bump=0), col=c))
# solder + dudukan
cyl("Solder_Dudukan", (ox + .3, 1.5, .83), .05, .03, m_steel, c)
o = cyl("Solder_Gagang", (ox + .3, 1.45, .9), .013, .16, mat("Solder_Plastic", (40, 120, 220), .4, bump=0), c)
o.rotation_euler.x = .8
# rak HP rusak
B("Rak_Papan", (ox - .7, 1.62, 1.35), (.6, .2, .03), m_desk, c, .004)
for i in range(4):
    o = B(f"HPRusak{i}", (ox - .9 + i * .13, 1.62, 1.44), (.07, .01, .15), mat("HPRusak_Plastic", (50, 54, 66), .35, bump=0), c, .006)
    o.rotation_euler.z = rnd.uniform(-.2, .2)
quad("Servis_Papan", (ox + .45, 1.715, 2.25), 1.2, .3, texmat("Papan_Servis", "papan_servis.png"), c)
# bangku tukang + kursi Jule
cyl("Bangku_Dudukan", (ox, .55, .45), .18, .04, mat("Bangku_Plastic", (220, 60, 60), .4, bump=0), c)
cyl("Bangku_Kaki", (ox, .55, .22), .03, .44, m_steel, c)
B("KursiJule_Dudukan", (ox - 1.2, .6, .44), (.45, .45, .04), mat("KursiJule_Plastic", (60, 140, 220), .4, bump=0), c, .02)
B("KursiJule_Sandaran", (ox - 1.2, .82, .72), (.45, .04, .5), mat("KursiJule_Plastic", (60, 140, 220), .4, bump=0), c, .02)
for sx in (-1, 1):
    for sy in (-1, 1):
        B(f"KursiJule_Kaki{sx}{sy}", (ox - 1.2 + sx * .19, .6 + sy * .19, .21), (.03, .03, .42), m_steel, c, .004)
BG.lamp("Servis_Plafon", (ox, .5, 2.6), 90, c, (1, .97, .92), 1.2, kind="AREA")

finish("SET_Interior_Jule.blend")
