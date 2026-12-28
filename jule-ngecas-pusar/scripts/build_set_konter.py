"""Set luar pagi: konter pulsa di pinggir jalan -> assets/sets_jule/SET_Konter.blend
blender -b --factory-startup --python-exit-code 1 -P scripts/build_set_konter.py
ENV_Konter: kios 3,4 x 2,6 m menghadap -Y di y 2..4,6, papan "KONTER JAYA SINYAL", rolling door tergulung,
etalase kaca + rak voucher generik, spanduk "TERIMA SERVIS MANUSIA", kursi plastik, pot tanaman.
Trotoar depan kios (y ±1,3..2) = tempat Jule terkapar. Latar: jalan, rumah warga, pohon, tiang listrik JAUH di seberang.
Kontrol (KONTER_Root): lampu_etalase."""
import sys
import random
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import char_lib as LB

LB.setup("SET_Konter", "KONTER_Root", "sets_jule", dict(lampu_etalase=(1., 0., "lampu etalase konter")))
from char_lib import *
import backdrop_lib as BG

TAU = 2 * math.pi
rnd = random.Random(5)
BG.sky("siang")
c = subcollection("ENV_Konter")
bgc = subcollection("ENV_Konter_Latar")


def P(o, par=None):
    o.parent = par or ROOT
    return o


def B(n, c0, s, m, col, bev=.01):
    o = BG.bx(n, (0, 0, 0), s, m, col)
    o.location = c0
    if bev:
        mod(o, "BEVEL", width=bev, segments=2)
    return P(o)


def texmat(n, f, rough=.5, emit=0.):
    m = mat(n, (255, 255, 255), rough, bump=0)
    t, _ = img_node(m, f)
    b = m.node_tree.nodes["Principled BSDF"].inputs
    m.node_tree.links.new(t.outputs[0], b["Base Color"])
    if emit:
        m.node_tree.links.new(t.outputs[0], b["Emission Color"])
        b["Emission Strength"].default_value = emit
    return m


def quad(n, c0, w, h, m, col):
    c0 = V(c0)
    o = mesh(n, [c0 + V((-w / 2, 0, -h / 2)), c0 + V((w / 2, 0, -h / 2)), c0 + V((w / 2, 0, h / 2)), c0 + V((-w / 2, 0, h / 2))], [(0, 1, 2, 3)], m, col)
    uv = o.data.uv_layers.new(name="UVMap")
    for i, d in enumerate(uv.data):
        d.uv = [(0, 0), (1, 0), (1, 1), (0, 1)][i]
    o.data.polygons[0].use_smooth = False
    return P(o)


# ---------------------------------------------------------------- latar
BG.ground(bgc)
BG.road(bgc, -6, -.6, -40, 40, curb_side=1)            # trotoar y -.6..0.8
B("Halaman_Kios", (0, 1.4, .09), (12, 1.6, .18), BG.noisy("Paving_Kios", (190, 180, 164), (160, 150, 136), 2.2, .85, .12), bgc, 0)
BG.house_row("RumahSeberang", -30, 30, -12, bgc, haze=.15, facing=1)
BG.house_row("RumahSebelah", -22, -3.2, 5.0, bgc, haze=0., facing=-1)
BG.house_row("RumahSebelah2", 3.2, 22, 5.0, bgc, haze=0., facing=-1)
BG.power_line("TiangSeberang", -40, 40, -9, bgc)       # di seberang jalan, jauh dari tempat Jule
for x in (-9, 8):
    BG.tree_round(f"Pohon{x}", (x, 2.2, .18), 1.2, bgc)
BG.mountains("Gunung", [(-60, 160, 90, 26, (90, 120, 110)), (40, 180, 110, 30, (80, 110, 105))], bgc)
BG.clouds("Awan", [(-30, 120, 40, 6), (25, 140, 46, 8), (70, 110, 38, 5)], bgc)

# ---------------------------------------------------------------- kios
m_wall = mat("Dinding_Kios", (90, 170, 210), .85)
m_trim = mat("ListMerah_Kios", (210, 50, 50), .5, bump=0)
m_rd = mat("RollingDoor_Metal", (176, 180, 186), .4, metal=.6, bump=0)
m_floor = mat("Lantai_Kios_Keramik", (220, 216, 206), .35)
ox, oy = 0., 2.2   # muka kios
B("Kios_Lantai", (ox, oy + 1.3, .2), (3.4, 2.6, .04), m_floor, c, 0)
P(BG.wall_holes("Kios_Belakang", "x", oy + 2.6, ox - 1.7, ox + 1.7, .2, 3.0, [], .12, m_wall, c))
for s in (-1, 1):
    P(BG.wall_holes(f"Kios_Samping{s}", "y", ox + s * 1.7, oy, oy + 2.6, .2, 3.0, [], .12, m_wall, c))
B("Kios_Atap", (ox, oy + 1.2, 3.05), (3.7, 3.0, .1), mat("Kios_Atap_Concrete", (200, 200, 196), .8), c, .02)
B("Kios_ListAtas", (ox, oy - .05, 2.55), (3.5, .14, .9), m_trim, c, .02)
quad("Kios_Papan", (ox, oy - .125, 2.55), 3.3, .82, texmat("Papan_Konter", "papan_konter.png", .45, emit=.15), c)
# rolling door tergulung
cy = mesh("RollingDoor_Gulung", [V((ox + x, oy + .12 + .14 * math.cos(TAU * j / 20), 2.0 + .14 * math.sin(TAU * j / 20))) for x in (-1.6, 1.6) for j in range(20)],
          wrap(1, 20), m_rd, c)
P(cy)
for s in (-1, 1):
    B(f"RollingDoor_Rel{s}", (ox + s * 1.62, oy + .05, 1.1), (.06, .08, 1.8), m_rd, c, .005)
# etalase kaca
m_glass = mat("Etalase_Kaca_Glass", (210, 235, 245), .05, bump=0)
m_glass.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = .85
m_glass.surface_render_method = "BLENDED" if hasattr(m_glass, "surface_render_method") else None
B("Etalase_Rangka", (ox, oy + .45, .62), (2.6, .6, .06), mat("Etalase_Rangka_Silver", (200, 200, 205), .3, metal=1, bump=0), c, .005)
B("Etalase_Kaca", (ox, oy + .45, .95), (2.6, .58, .6), m_glass, c, .005)
B("Etalase_Bawah", (ox, oy + .45, .4), (2.6, .6, .4), mat("Etalase_Bawah_Plastic", (240, 240, 236), .5, bump=0), c, .01)
for i in range(6):
    B(f"Etalase_HP{i}", (ox - 1.0 + i * .4, oy + .45, .7), (.08, .15, .01), mat(f"Etalase_HP{i}_Plastic", [(40, 40, 50), (230, 230, 235), (90, 140, 230)][i % 3], .3, bump=0), c, .004)
le = BG.lamp("Etalase_Lampu", (ox, oy + .45, 1.22), 30, c, (.9, .95, 1), 2.4, size_y=.4, kind="AREA")
drive(le.data, "energy", "lampu_etalase", (0, 30))
quad("Rak_Voucher", (ox, oy + 2.52, 1.6), 2.4, 1.2, texmat("Rak_Voucher", "rak_voucher.png", .5), c)
# spanduk samping
quad("Spanduk_Servis", (ox + 2.4, oy - .2, 1.9), 1.4, .35, texmat("Spanduk_Servis", "papan_servis.png", .7), c)
for s in (-1, 1):
    B(f"Spanduk_Tiang{s}", (ox + 2.4 + s * .72, oy - .2, 1.05), (.04, .04, 2.1), m_rd, c, .004)
# kursi plastik + pot
m_ch = mat("KursiPlastik_Plastic", (220, 50, 50), .4, bump=0)
B("Kursi_Dudukan", (ox - 2.3, oy - .4, .62), (.44, .44, .04), m_ch, c, .02)
B("Kursi_Sandaran", (ox - 2.3, oy - .2, .9), (.44, .04, .5), m_ch, c, .02)
for sx in (-1, 1):
    for sy in (-1, 1):
        B(f"Kursi_Kaki{sx}{sy}", (ox - 2.3 + sx * .18, oy - .4 + sy * .18, .4), (.04, .04, .44), m_ch, c, .005)
for i, x in enumerate((ox - 1.95, ox + 1.95)):
    cyl = mesh(f"Pot{i}", [V((x + .18 * math.cos(TAU * j / 20) * (1 if z < .5 else 1.2), oy - .5 + .18 * math.sin(TAU * j / 20) * (1 if z < .5 else 1.2), z)) for z in (.18, .55) for j in range(20)],
               wrap(1, 20) + [tuple(range(20))[::-1]], mat(f"Pot{i}_Plastic", (190, 110, 70), .7, bump=0), c)
    normals(cyl)
    P(cyl)
    P(lumpy := BG.lumpy(ellip(f"Tanaman{i}", (x, oy - .5, .85), (.3, .3, .35), BG.fm("Daun_Pot", (70, 150, 70), polish=True), c), .08, .3))

finish("SET_Konter.blend")
