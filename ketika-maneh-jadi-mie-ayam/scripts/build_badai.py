"""Badai cicilan: awan imut "CICILAN 0%" yang membesar jadi badai pita struk -> assets/badai/CHR_Badai.blend

blender -b --factory-startup -P scripts/build_badai.py
Kontrol ada di custom property BADAI_Root."""
import random
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import noise
from mathutils.bvhtree import BVHTree
import char_lib as LB

LB.setup("CHR_Badai", "BADAI_Root", "badai", dict(
    blink=(.08, 0., "kelopak: 0 melotot, 1 tertutup"), mouth_open=(0., 0., "mulut terbuka"), smile=(.8, 0., "senyum"),
    frown=(0., 0., "mulut melengkung turun"), marah=(0., 0., "alis menukik"), lesu=(0., 0., "alis turun ke luar"),
    look_x=(0., -1., "lirikan"), look_y=(0., -1., "lirikan"),
    mengamuk=(0., 0., "0 awan kecil imut, 1 badai besar"), papan=(0., 0., "papan: 0 'CICILAN 0%', 1 '*S&K BERLAKU'"),
    putar=(0., 0., "putaran badai: 0 ke 1 = 6 putaran"), tiup=(0., -1., "terdorong angin: -1 ke kiri, 1 ke kanan"),
    petir=(0., 0., "petir keluar dari awan")))
from char_lib import *
from face_lib import *

random.seed(44)

# ================================================================ material
def bergambar(n, f, rough=.6, **k):
    m = mat(n, (255, 255, 255), rough, **k)
    t, _ = img_node(m, f)
    t.extension = "REPEAT"
    m.node_tree.links.new(t.outputs[0], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    return m


AWAN = mat("MAT_Badai_Awan", (240, 244, 250), .85, sss=.15, bump=.12, scale=34)
mix_color(AWAN, [("mengamuk", (74, 80, 112), 1)])
KELOPAK = mat("MAT_Badai_Kelopak", (214, 222, 236), .85, bump=.08, scale=90)
mix_color(KELOPAK, [("mengamuk", (56, 60, 88), 1)])
PIPI = mat("MAT_Badai_Pipi", (250, 160, 166), .85, bump=.06, scale=90)
mix_color(PIPI, [("mengamuk", (176, 70, 92), 1)])
MATA = eye_material("MAT_Badai_Mata", "../../mie_ayam_tokoh/textures/mata_mie.png")
GAR = mat("MAT_Badai_GarisMata", (34, 28, 40), .5, bump=0)
CATCH = mat("MAT_Badai_Catchlight", (255, 255, 255), .2, bump=0, emit=2.2)
ALIS = mat("MAT_Badai_Alis", (34, 34, 52), .8, bump=.1)
BIB = mat("MAT_Badai_Bibir", (186, 78, 92), .6, bump=.04)
RONG = mat("MAT_Badai_Rongga", (54, 16, 28), .7, bump=0)
LDH = mat("MAT_Badai_Lidah", (222, 104, 112), .4, coat=.4)
GIGI = mat("MAT_Badai_Gigi", (248, 244, 232), .3, bump=0, coat=.4)
STRUK = bergambar("MAT_Badai_Struk", "struk.png", .75, bump=.05, scale=90)
ANGIN = mat("MAT_Badai_Angin", (128, 138, 172), .7, bump=.06)
DEBU = mat("MAT_Badai_Debu", (150, 148, 168), .9, bump=.12, scale=30)
EMAS = mat("MAT_Badai_Koin", (246, 190, 64), .28, metal=.75, bump=.02, coat=.4)
PETIR = mat("MAT_Badai_Petir", (255, 222, 70), .4, bump=0, emit=3.5)
TALI = mat("MAT_Badai_Tali", (196, 52, 60), .8, bump=.08)
KARDUS = mat("MAT_Badai_Kardus", (196, 146, 92), .9, bump=.10)
LAKBAN = mat("MAT_Badai_Lakban", (232, 206, 150), .35, bump=.02, coat=.4)
HITAM = mat("MAT_Badai_Hitam", (30, 32, 42), .3, bump=.02, coat=.6)
LAYAR = mat("MAT_Badai_Layar", (96, 190, 246), .2, bump=0, emit=1.1)
GELAS = mat("MAT_Badai_Boba", (216, 168, 122), .2, bump=.02, coat=.9)
TUTUP = mat("MAT_Badai_Tutup", (250, 226, 234), .3, bump=.02, coat=.6)
PINK = mat("MAT_Badai_Pink", (242, 98, 150), .4, bump=.03, coat=.5)


def ke(o, p=None):
    o.parent = p or ROOT
    return o


def kotak(n, c, h, r, m, seg=4):
    vs = [V(c) + V((x * h[0], y * h[1], z * h[2])) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    o = mesh(n, vs, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m)
    normals(o)
    mod(o, "BEVEL", True, width=r, segments=seg)
    o.data.set_sharp_from_angle(angle=math.radians(50))
    return o


def muka(n, h, y, m, balik=False):
    """Bidang bergambar menghadap -Y (atau +Y bila balik)."""
    k = -1 if balik else 1
    o = mesh(n, [(k * x * h[0], y, z * h[1]) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], m)
    set_uv(o, [(0, 0), (1, 0), (1, 1), (0, 1)])
    return o


# ================================================================ susunan: condong > awan (kecil -> besar), corong (tumbuh dari awan)
ZC = 1.78                                # pangkal corong di perut awan
CD = ke(empty("BADAI_Condong"))
drive(CD, "rotation_euler", "tiup", (0, math.radians(24)), 1)
drive(CD, "location", "tiup", (0, .30), 0)
AW = ke(empty("BADAI_Awan"), CD)
ramp(AW, "location", "mengamuk", [(0, 1.45), (1, 2.02)], 2)
for q in range(3):
    ramp(AW, "scale", "mengamuk", [(0, 1), (.75, 2.95), (1, 2.75)], q)
CR = ke(empty("BADAI_Corong"), CD)
ramp(CR, "location", "mengamuk", [(0, 1.25), (.6, 1.42), (1, ZC)], 2)
for q in range(3):
    ramp(CR, "scale", "mengamuk", [(0, .001), (.25, .001), (1, 1)], q)
PUT = []
for i, n in enumerate((6, 4, 9)):        # kelipatan bulat supaya 0 dan 1 sambung
    e = ke(empty(f"BADAI_Putar_{i + 1}"), CR)
    drive(e, "rotation_euler", "putar", (0, TAU * n), 2)
    PUT.append(e)

# ================================================================ awan dan wajah (ukuran kecil, dibesarkan lewat BADAI_Awan)
RIG = new_rig("BADAI_Rig")
RIG.parent = AW
bone("head", (0, 0, 0), (0, 0, .20))
end_rig()
g = [ellip("a", (0, 0, 0), (.150, .110, .105), AWAN, seg=40)]
for x, y, z, r in ((-.135, .02, -.030, .078), (.140, .02, -.025, .082), (-.085, .02, .080, .080), (.015, .025, .118, .092), (.100, .02, .075, .076), (-.195, .03, -.048, .050), (.205, .03, -.045, .052),
                   (-.06, .07, .01, .10), (.07, .07, .01, .10), (-.08, .02, -.070, .060), (.08, .02, -.070, .060), (0, .03, -.075, .065)):
    g.append(ellip("a", (x, y, z), (r, r * .92, r), AWAN, seg=24))
o = join("BADAI_Awan_Badan", g)
mod(o, "REMESH", True, mode="VOXEL", voxel_size=.006)
mod(o, "SMOOTH", True, iterations=14, factor=.5)
for p in o.data.polygons:
    p.use_smooth = True
BV = BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
rigid(o, "head")


def F(x, z, off=0):
    h, n, _, _ = BV.ray_cast(V((x, -1, z)), V((0, 1, 0)))
    if h is None:
        h, n, _, _ = BV.find_nearest(V((x, -.12, z)))
    n = V((h.x / .0225, h.y / .0121 - 4, h.z / .0110)).normalized()      # arah halus, tidak ikut benjolan awan
    return h + n * off


eyes("BADAI", F, .054, .020, .0360, .0380, .0320, .116, dict(mata=MATA, kelopak=KELOPAK, garis=GAR, catch=CATCH), .0150)
mouth("BADAI", F, -.052, .026, dict(bibir=BIB, rongga=RONG, lidah=LDH, gigi=GIGI), open_=.034)
for s, k in SIDES:
    def alis(marah=0., lesu=0., k=k):
        vs = []
        for i in range(25):
            t = i / 24
            z = .076 + .007 * math.sin(math.pi * t) + marah * (-.026 * (1 - t) + .012 * t) + lesu * (.010 * (1 - t) - .018 * t)
            w = .0095 * max(.02, math.sin(math.pi * min(1, .12 + t * .84))) ** .5
            vs += [F(k * (.020 + .062 * t), z + w * math.cos(a), .012 + w * .9 * math.sin(a)) for a in [TAU * j / 12 for j in range(12)]]
        return vs
    rigid(keyed("BADAI_Alis_" + s, alis, wrap(24, 12), ALIS, {"marah": dict(marah=1.), "lesu": dict(lesu=1.)}), "head")
    vs = []
    for i in range(11):
        q = i / 10
        vs += [F(k * .094 + .017 * q * math.cos(b), -.028 + .013 * q * math.sin(b), .0006 + .005 * math.sqrt(max(0, 1 - q * q))) for b in [TAU * j / 28 for j in range(28)]]
    o = mesh("BADAI_Pipi_" + s, vs, wrap(10, 28), PIPI)
    normals(o)
    rigid(o, "head")

# papan menggantung: berbalik saat papan naik
PT = ke(empty("BADAI_Papan_Gantung"), AW)
PP = ke(empty("BADAI_Papan"), PT)
PT.location = (0, -.125, -.185)
for q in range(3):                       # saat badai besar, papannya tidak ikut membesar penuh
    ramp(PT, "scale", "mengamuk", [(0, 1), (1, .72)], q)
ramp(PT, "location", "mengamuk", [(0, -.185), (1, -.160)], 2)
ramp(PT, "location", "mengamuk", [(0, -.125), (.5, -.150), (1, -.215)], 1)
ramp(PP, "rotation_euler", "papan", [(0, 0), (.8, math.pi * 1.08), (1, math.pi)], 2)
g = [kotak("p", (0, 0, 0), (.104, .009, .060), .0085, TALI)]
ke(join("BADAI_Papan_Badan", g), PP)
ke(join("BADAI_Papan_Tali", [tube("p", [(k * .092, 0, .050), (k * .095, .03, .095), (k * .094, .13, .125), (k * .090, .25, .140)], .0035, TALI, 20, 8) for _, k in SIDES]), PT)
ke(muka("BADAI_Papan_Depan", (.098, .055), -.0095, bergambar("MAT_Papan_Depan", "papan_depan.png", .5, bump=0)), PP)
ke(muka("BADAI_Papan_Belakang", (.098, .055), .0095, bergambar("MAT_Papan_Belakang", "papan_belakang.png", .5, bump=0), True), PP)

# petir
for i, (x, z, s, r) in enumerate(((-.165, -.085, 1., .25), (.175, -.080, 1.1, -.2), (-.215, -.02, .7, .9))):
    P2 = [(.012, .0), (-.030, -.062), (-.004, -.062), (-.022, -.130), (.036, -.046), (.010, -.046), (.034, 0)]
    vs = [V((a * s, y, b * s)) for y in (-.008, .008) for a, b in P2]
    n = len(P2)
    o = mesh(f"BADAI_Petir_{i + 1}", vs, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(j, j + n, (j + 1) % n + n, (j + 1) % n) for j in range(n)], PETIR)
    normals(o)
    mod(o, "BEVEL", True, width=.003, segments=2)
    ke(o, AW).location = (x, -.05, z)
    o.rotation_euler = (0, r, 0)
    for q in range(3):
        ramp(o, "scale", "petir", [(0, .001), (.2 + .2 * i, .001), (.5 + .2 * i, 1.25), (.6 + .2 * i, 1)], q)


# ================================================================ corong (koordinat lokal: z 0 di awan, -ZC di lantai)
def rad(q):                              # q 0 di lantai, 1 di awan
    return .085 + .10 * q + .25 * q ** 2.2


def sumbu(q):
    return V((.055 * math.sin(q * 5.2) * (1 - q), .055 * math.cos(q * 4.3) * (1 - q), 0))


for i in range(3):                       # tiga pita struk memanjat searah putaran
    N_, T_ = 300, 2.35
    vs, uv, L, lama = [], [], 0, None
    for a in range(N_ + 1):
        t = a / N_
        q = .03 + .95 * t
        b = TAU * (T_ * t + i / 3)
        w = (.048 + .052 * q) * min(1, .25 + t * 9, .25 + (1 - t) * 9)
        r = rad(q) + .012 * math.sin(b * 3 + i)
        c = sumbu(q)
        p = c + V((r * math.cos(b), r * math.sin(b), (q - 1) * ZC))
        L += (p - lama).length if lama else 0
        lama = p
        for j in range(5):
            u = j / 2 - 1
            vs.append(c + V(((r + .014 * u * u + .020 * u) * math.cos(b), (r + .014 * u * u + .020 * u) * math.sin(b), (q - 1) * ZC + w * u)))
            uv.append((L / (.16 * 16) + i * .31, j / 4))
    o = mesh(f"BADAI_Struk_{i + 1}", vs, grid(N_, 4), STRUK)
    set_uv(o, uv)
    mod(o, "SOLIDIFY", thickness=.004, offset=0)
    ke(o, PUT[0])
g = []
for i in range(7):                       # garis angin
    q0 = random.uniform(.05, .75)
    b0, n, k = random.uniform(0, TAU), random.uniform(.5, .9), random.uniform(.07, .15)
    g.append(tube("w", [sumbu(q0 + k * t) + V(((rad(q0 + k * t) + .05) * math.cos(b0 + TAU * n * t), (rad(q0 + k * t) + .05) * math.sin(b0 + TAU * n * t), (q0 + k * t - 1) * ZC)) for t in [s / 12 for s in range(13)]], lambda t: .0085 * max(.05, math.sin(math.pi * t)) ** .7, ANGIN, 60, 8))
ke(join("BADAI_Angin", g), PUT[2])
g = []
for i in range(26):                      # debu di kaki badai
    b, r = i * 2.39996, random.uniform(.10, .30)
    s = random.uniform(.025, .060)
    g.append(ellip("d", (r * math.cos(b), r * math.sin(b), -ZC + s * .7), (s, s, s * .8), DEBU, seg=14))
ke(join("BADAI_Debu", g), PUT[1])

# ---------------------------------------------------------------- koin dan barang cicilan yang ikut terputar
c = bpy.data.curves.new("rp", "FONT")
c.body, c.size, c.extrude, c.align_x, c.align_y = "Rp", .052, .004, "CENTER", "CENTER"
c.font = bpy.data.fonts.load("C:/Windows/Fonts/segoeuib.ttf")
t = bpy.data.objects.new("rp", c)
COL.objects.link(t)
upd()
huruf = bpy.data.meshes.new_from_object(t)
bpy.data.objects.remove(t)
g = [lathe("k", [(-.007, .0001), (-.007, .034), (-.010, .036), (-.010, .042), (-.006, .045), (.006, .045), (.010, .042), (.010, .036), (.007, .034), (.007, .0001)], (0, 1, 0), (0, 0, 0), EMAS, 40)]
for k in (1, -1):
    e = mesh("k", [V((k * v.co.x, -k * (.007 + v.co.z), v.co.y)) for v in huruf.vertices], [tuple(p.vertices) for p in huruf.polygons], EMAS)
    for p in e.data.polygons:
        p.use_smooth = False
    g.append(e)
KOIN = join("BADAI_Koin_01", g)


def orbit(o, q, b, jauh, e, rot_=(0, 0, 0)):
    r = rad(q) + jauh
    o.location = sumbu(q) + V((r * math.cos(b), r * math.sin(b), (q - 1) * ZC))
    o.rotation_euler = (rot_[0], rot_[1], b + math.pi / 2 + rot_[2])      # muka menghadap keluar
    return ke(o, e)


for i in range(26):
    o = KOIN if i == 0 else KOIN.copy()
    if i:
        o.name = f"BADAI_Koin_{i + 1:02d}"
        COL.objects.link(o)
    s = random.uniform(.8, 1.35)
    o.scale = (s, s, s)
    orbit(o, .08 + .86 * (i + .5) / 26, i * 2.39996, random.uniform(.08, .20), PUT[i % 2], (random.uniform(-.5, .5), random.uniform(-.5, .5), random.uniform(-.7, .7)))
B = []
B.append(join("BADAI_Paket", [kotak("b", (0, 0, 0), (.075, .055, .055), .006, KARDUS), kotak("b", (0, 0, 0), (.016, .0562, .0562), .004, LAKBAN)]))
B.append(join("BADAI_HP", [kotak("b", (0, 0, 0), (.045, .007, .088), .0065, HITAM), kotak("b", (0, -.0045, 0), (.040, .0032, .080), .003, LAYAR)]))
g = [lathe("b", [(-.075, .0001), (-.075, .036), (-.070, .039), (.050, .052), (.052, .0001)], (0, 0, 1), (0, 0, 0), GELAS, 40),
     lathe("b", [(.050, .0001), (.050, .056), (.060, .056), (.080, .044), (.088, .020), (.089, .0001)], (0, 0, 1), (0, 0, 0), TUTUP, 40), tube("b", [(0, 0, .06), (.008, 0, .11), (.022, 0, .16)], .009, PINK, 8, 12)]
g += [ellip("b", (.037 * math.cos(a), .037 * math.sin(a), z), (.0095,) * 3, HITAM, seg=10) for z, o_ in ((-.058, 0), (-.042, .3)) for a in [TAU * j / 10 + o_ for j in range(10)]]
B.append(join("BADAI_Boba", g))
g = [kotak("b", (0, 0, 0), (.066, .008, .072), .006, TUTUP), muka("b", (.062, .068), -.0085, bergambar("MAT_Badai_Kalender", "kalender.png", .6, bump=0))]
for e in (g[0],):
    if not e.data.uv_layers:
        e.data.uv_layers.new(name="UVMap")
g += [ringcurve("b", [V((x, .012 * math.cos(a), .070 + .012 * math.sin(a))) for a in [TAU * j / 16 for j in range(16)]], .003, HITAM, k=6) for x in (-.035, .035)]
B.append(join("BADAI_Kalender", g))
g = [tube("b", [V((.062 * math.cos(a), 0, .062 * math.sin(a))) for a in [math.pi * j / 10 for j in range(11)]], .009, PINK, 40, 12)]
g += [ellip("b", (k * .060, 0, -.012), (.018, .032, .036), m, seg=20) for k in (1, -1) for m in (PINK,)] + [ellip("b", (k * .044, 0, -.012), (.012, .027, .030), HITAM, seg=20) for k in (1, -1)]
B.append(join("BADAI_Headphone", g))
for o, q, b, j, e in zip(B, (.80, .56, .70, .40, .25), (3.9, 5.1, 1.4, 4.4, .6), (.17, .16, .18, .16, .17), (1, 1, 1, 1, 1)):
    s = 1.35 if o.name != "BADAI_Paket" else 1.2
    o.scale = (s, s, s)
    orbit(o, q, b, j, PUT[e], (random.uniform(-.25, .25), random.uniform(-.35, .35), 0))

# ================================================================ pose
rot("head", x=9)
store("POSE_Nengok_Bawah")
clear()
rot("head", x=4, y=12)
store("POSE_Miring")
clear()
rot("head", x=-14, y=-8)
store("POSE_Terdorong")
clear()
store("POSE_Tegak")
finish("CHR_Badai.blend")
