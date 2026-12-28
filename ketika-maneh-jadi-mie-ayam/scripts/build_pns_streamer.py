"""PNS yang jadi streamer + set streaming -> assets/pns_streamer/CHR_PNS_Streamer.blend

blender -b --factory-startup -P scripts/build_pns_streamer.py
Tokoh & instansi fiktif, tanpa lambang resmi. Kontrol ada di custom property PNS_Root."""
import sys
import random
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils.bvhtree import BVHTree
import char_lib as LB

LB.setup("CHR_PNS_Streamer", "PNS_Root", "pns_streamer", dict(
    blink=(.12, 0., "kelopak: 0 melotot, 1 tertutup"), mouth_open=(.35, 0., "mulut terbuka"), smile=(.9, 0., "senyum"),
    frown=(0., 0., "mulut melengkung turun"), semangat=(.8, 0., "alis terangkat"), lelah=(0., 0., "alis lesu dan kantong mata tebal"),
    look_x=(0., -1., "lirikan"), look_y=(0., -1., "lirikan"), mode_streamer=(1., 0., "0 pegawai biasa, 1 headset turun dan RGB menyala"),
    rgb_fase=(0., 0., "animasikan 0 ke 1: warna RGB berputar"), ring_nyala=(1., 0., "ring light dan pantulannya di kacamata"),
    finger_heart=(1., 0., "hati kecil di ujung jari tangan kanan"), hadiah=(0., 0., "hujan gift naik, jalankan 0 ke 1")))
from char_lib import *
from face_lib import *

H = V((0, 0, 1.215))
MODE = "mode_streamer"
# ================================================================ material
SKIN = mat("MAT_PNS_Kulit", (192, 132, 92), .55, sss=.12, bump=.05)
KHAKI = mat("MAT_PNS_Seragam", (178, 146, 92), .8, bump=.10, scale=95)
KHAK2 = mat("MAT_PNS_Seragam_Lipit", (156, 124, 74), .8, bump=.10, scale=95)
KANC = mat("MAT_PNS_Kancing", (96, 72, 44), .4, bump=0, coat=.4)
EMAS = mat("MAT_PNS_Pin", (226, 176, 70), .28, metal=1, bump=0)
PECI = mat("MAT_PNS_Peci", (22, 21, 26), .95, bump=.16, scale=140)
RAMB = mat("MAT_PNS_Rambut", (28, 22, 22), .5, bump=.08, coat=.2)
KOLOR = mat("MAT_PNS_Kolor", (230, 120, 150), .8, bump=.08, scale=85)
plaid(KOLOR, ((240, 150, 172), (226, 92, 128), (250, 226, 226)), .55)
KAUS = mat("MAT_PNS_KausKaki", (40, 42, 52), .9, bump=.14, scale=110)
SOL = mat("MAT_PNS_Sandal", (64, 150, 190), .6, bump=.05)
TALI = mat("MAT_PNS_Lanyard", (176, 40, 46), .7, bump=.08, scale=120)
MATA = eye_material("MAT_PNS_Mata", "../../mie_ayam_tokoh/textures/mata_mie.png")
LIDM = mat("MAT_PNS_Kelopak", (172, 114, 80), .55, sss=.08, bump=.03)
GAR = mat("MAT_PNS_GarisMata", (34, 20, 16), .5, bump=0)
CATCH = mat("MAT_PNS_Catchlight", (255, 255, 255), .2, bump=0, emit=2.2)
BIB = mat("MAT_PNS_Bibir", (164, 88, 74), .5, bump=.03)
RONG = mat("MAT_PNS_Rongga", (54, 12, 14), .7, bump=0)
LDH = mat("MAT_PNS_Lidah", (206, 92, 92), .4, coat=.4)
GIGI = mat("MAT_PNS_Gigi", (248, 244, 232), .3, bump=0, coat=.4)
FRAME = mat("MAT_PNS_Kacamata", (30, 28, 32), .25, bump=0, coat=.6)
PLAS = mat("MAT_PNS_Headset", (34, 34, 44), .45, bump=.04, coat=.3)
PINK = mat("MAT_PNS_Headset_Telinga", (246, 138, 176), .6, bump=.06)
PUTIH = mat("MAT_PNS_Plastik_Putih", (236, 236, 240), .5, bump=.03)
HATI = mat("MAT_PNS_Hati", (240, 44, 84), .35, bump=.03, coat=.5, emit=.35)
KAYU = mat("MAT_Set_Meja", (150, 98, 58), .55, bump=.10)
BESI = mat("MAT_Set_Logam", (60, 62, 72), .4, metal=.7, bump=.03)
KURS = mat("MAT_Set_Kursi", (34, 34, 42), .6, bump=.08, coat=.15)
KURS2 = mat("MAT_Set_Kursi_Aksen", (196, 46, 86), .6, bump=.08, coat=.15)
KERT = mat("MAT_Set_Kertas", (240, 236, 224), .85, bump=.04)
KOPI = mat("MAT_Set_Kopi", (62, 34, 20), .2, bump=0, coat=.5)


def emisi(n, prop, kuat, warna=(255, 244, 226)):
    m = mat(n, warna, .5, bump=0, emit=1)
    drive(m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], "default_value", prop, (.05, kuat))
    return m


RING = emisi("MAT_Set_RingLight", "ring_nyala", 5.)
PANT = emisi("MAT_PNS_PantulanRing", "ring_nyala", 1.6)


def rgb():
    """Pelangi berjalan: hue = posisi x + rgb_fase; kuat mengikuti mode_streamer."""
    m = mat("MAT_PNS_RGB", (40, 40, 50), .4, bump=0)
    nt = m.node_tree
    N, L = nt.nodes.new, nt.links.new
    g, sp, a1, a2, fr_, v, cc = (N("ShaderNode" + q) for q in ("NewGeometry", "SeparateXYZ", "Math", "Math", "Math", "Value", "CombineColor"))
    cc.mode = "HSV"
    cc.inputs[1].default_value, cc.inputs[2].default_value = .97, 1
    a1.operation, a2.operation, fr_.operation = "MULTIPLY", "ADD", "FRACT"
    a1.inputs[1].default_value = 1.1
    drive(v.outputs[0], "default_value", "rgb_fase", (3, 2))
    b = nt.nodes["Principled BSDF"].inputs
    for p, q in ((g.outputs["Position"], sp.inputs[0]), (sp.outputs[0], a1.inputs[0]), (a1.outputs[0], a2.inputs[0]), (v.outputs[0], a2.inputs[1]), (a2.outputs[0], fr_.inputs[0]), (fr_.outputs[0], cc.inputs[0]), (cc.outputs[0], b["Emission Color"])):
        L(p, q)
    drive(b["Emission Strength"], "default_value", MODE, (.02, 1.15))
    return m


RGB = rgb()


def gambar(n, f, emit=0.):
    m = mat(n, (255, 255, 255), .45, bump=0, coat=.3)
    t, u = img_node(m, f)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"].inputs
    nt.links.new(u.outputs[0], t.inputs[0])
    nt.links.new(t.outputs[0], b["Base Color"])
    if emit:
        nt.links.new(t.outputs[0], b["Emission Color"])
        b["Emission Strength"].default_value = emit
    return m


def quad(n, c, u, v, m):
    """Bidang bergambar: c pusat, u & v setengah sumbu kanan dan atas."""
    c, u, v = V(c), V(u), V(v)
    o = mesh(n, [c - u - v, c + u - v, c + u + v, c - u + v], [(0, 1, 2, 3)], m)
    set_uv(o, [(0, 0), (1, 0), (1, 1), (0, 1)])
    return o


def box(n, c, d, m, bev=.012, rotx=0.):
    x, y, z = (q / 2 for q in d)
    R_ = Matrix.Rotation(rotx, 3, "X")
    o = mesh(n, [V(c) + R_ @ V((a * x, b * y, e * z)) for e in (-1, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m)
    mod(o, "BEVEL", True, width=bev, segments=4)
    normals(o)
    o.data.set_sharp_from_angle(angle=math.radians(40))
    return o


def hati(n, c, r, m, seg=48):
    vs = []
    for i in range(13):
        a = math.pi * i / 12
        q, th = max(1e-4, math.sin(a)) ** .8, math.cos(a)
        for j in range(seg):
            t = TAU * j / seg
            vs.append(V(c) + V((16 * math.sin(t) ** 3 * q, th * 5.2, (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t) + 2.5) * q)) * r / 16)
    o = mesh(n, vs, wrap(12, seg), m)
    normals(o)
    return o


def lingkar(c, rx, rz, n=40):
    """Titik lingkaran menghadap depan (bidang XZ)."""
    return [V(c) + V((rx * math.cos(TAU * j / n), 0, rz * math.sin(TAU * j / n))) for j in range(n)]


def clay(o, vox, it):
    mod(o, "REMESH", True, mode="VOXEL", voxel_size=vox)
    mod(o, "SMOOTH", True, factor=.5, iterations=it)
    for p in o.data.polygons:
        p.use_smooth = True


# ================================================================ rig
J = dict(S=V((.150, .005, .915)), E=V((.240, .015, .740)), W=V((.292, -.02, .575)), T=V((.308, -.03, .495)))
RIG = new_rig("PNS_Rig")
bone("pelvis", (0, 0, .50), (0, 0, .62))
bone("spine", (0, 0, .62), (0, 0, .80), "pelvis")
bone("chest", (0, 0, .80), (0, 0, .96), "spine")
bone("neck", (0, 0, .96), (0, 0, 1.04), "chest")
bone("head", (0, 0, 1.04), (0, 0, 1.42), "neck")
FING = {}
for s, k in SIDES:
    bone("upperarm." + s, mir(J["S"], k), mir(J["E"], k), "chest")
    bone("forearm." + s, mir(J["E"], k), mir(J["W"], k), "upperarm." + s)
    bone("hand." + s, mir(J["W"], k), mir(J["T"], k), "forearm." + s)
    for i, (dy, L) in enumerate(((-.034, .066), (-.012, .074), (.010, .070), (.031, .056))):
        a = V((.310, -.03 + dy, .505))
        m, e = a + V((.003, dy * .1, -L * .5)), a + V((-.002, dy * .18, -L))
        bone(f"f{i + 1}a.{s}", mir(a, k), mir(m, k), "hand." + s)
        bone(f"f{i + 1}b.{s}", mir(m, k), mir(e, k), f"f{i + 1}a.{s}")
        FING[f"f{i + 1}{s}"] = (mir(a, k), mir(m, k), mir(e, k))
    a = V((.298, -.056, .552))
    m, e = a + V((-.004, -.028, -.022)), a + V((-.008, -.042, -.050))
    bone("tha." + s, mir(a, k), mir(m, k), "hand." + s)
    bone("thb." + s, mir(m, k), mir(e, k), "tha." + s)
    FING["th" + s] = (mir(a, k), mir(m, k), mir(e, k))
    bone("thigh." + s, (.085 * k, 0, .50), (.090 * k, -.008, .30), "pelvis")
    bone("shin." + s, (.090 * k, -.008, .30), (.090 * k, 0, .085), "thigh." + s)
    bone("foot." + s, (.090 * k, 0, .085), (.094 * k, -.12, .035), "shin." + s)
end_rig()


def bodyw(c):
    ch = sm(.70, .88, c.z)
    pe = 1 - sm(.52, .68, c.z)
    return {"pelvis": pe, "chest": ch, "spine": max(0, 1 - ch - pe)}


# ================================================================ kepala
def headpt(d):
    x, y, z = d
    p = V((.163 * x, .158 * y, .188 * z))
    t = max(0, -z)
    p.x *= 1 + .05 * math.exp(-((z + .35) / .30) ** 2) - .26 * t ** 3.2
    p.y *= 1 - .03 * t
    if y < 0:
        g = lambda cx, cz, sx, sz: math.exp(-((p.x - cx) / sx) ** 2 - ((p.z - cz) / sz) ** 2)
        two = lambda cx, *r: g(cx, *r) + g(-cx, *r)
        dy = .006 * two(.060, .038, .034, .026) - .009 * two(.086, -.045, .034, .028) - .010 * g(0, -.158, .040, .020) + .005 * g(0, -.134, .05, .008)
        p.y += dy * min(1, -y * 2.5)
    return p + H


ns, nr = 150, 100
vs = [headpt((math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a))) for a in [math.pi * i / nr for i in range(nr + 1)] for b in [TAU * j / ns for j in range(ns)]]
fs = wrap(nr, ns)
BV = BVHTree.FromPolygons(vs, fs)
HD = mesh("PNS_Kepala", vs, fs, SKIN)
weld(HD)
normals(HD)
rigid(HD, "head")


def F(x, z, off=0):
    h, n, _, _ = BV.ray_cast(V((x, -1, H.z + z)), V((0, 1, 0)))
    if h is None:
        h, n, _, _ = BV.find_nearest(V((x, -.1, H.z + z)))
    if n.y > 0:
        n = -n
    return h + n * off


eyes("PNS", F, .060, .026, .0320, .0345, .0285, .105, dict(mata=MATA, kelopak=LIDM, garis=GAR, catch=CATCH), .0105)
mouth("PNS", F, -.098, .036, dict(bibir=BIB, rongga=RONG, lidah=LDH, gigi=GIGI), open_=.052)
hd = join("PNS_Hidung", [ellip("h", F(0, -.036, .008), (.021, .022, .019), SKIN), ellip("h", F(0, -.012, .002), (.012, .012, .030), SKIN)] + [ellip("h", F(k * .017, -.040, .004), (.012, .013, .011), SKIN) for _, k in SIDES])
clay(hd, .003, 6)
rigid(hd, "head")
for s, k in SIDES:
    rigid(join("PNS_Telinga_" + s, [ellip("t", H + V((k * .164, .010, .004)), (.017, .030, .040), SKIN), ellip("t", H + V((k * .175, .003, .004)), (.009, .016, .024), LIDM, seg=20)]), "head")

    def alis(semangat=0., lelah=0., k=k):
        vs = []
        for i in range(25):
            t = i / 24
            z = .074 + .016 * math.sin(math.pi * t) + .020 * semangat * (1 + .3 * math.sin(math.pi * t)) + lelah * (.012 * (1 - t) - .020 * t)
            w = .0085 * max(.02, math.sin(math.pi * min(1, .12 + t * .84))) ** .5
            vs += [F(k * (.028 + .066 * t), z + w * math.cos(a), .003 + w * .8 * math.sin(a)) for a in [TAU * j / 12 for j in range(12)]]
        return vs
    rigid(keyed("PNS_Alis_" + s, alis, wrap(24, 12), RAMB, {"semangat": dict(semangat=1.), "lelah": dict(lelah=1.)}), "head")

    def kantong(lelah=0., k=k):
        vs = []
        for i in range(25):
            t = i / 24
            q = cr([V((.036, -.006, 0)), V((.050, -.018, 0)), V((.070, -.019, 0)), V((.086, -.008, 0))], t)
            w = (.0012 + .0052 * lelah) * max(.05, math.sin(math.pi * t))
            vs += [F(k * q.x, q.y - .004 * lelah + w * math.cos(a), -.0015 + .0028 * lelah + w * math.sin(a)) for a in [TAU * j / 10 for j in range(10)]]
        return vs
    rigid(keyed("PNS_KantongMata_" + s, kantong, wrap(24, 10), LIDM, {"lelah": dict(lelah=1.)}), "head")

# rambut cepak di bawah peci
vs = []
n1, n2 = 200, 20
for i in range(n2 + 1):
    for j in range(n1 + 1):
        az = math.radians(60) + math.radians(240) * j / n1
        ed = min(j, n1 - j) / n1
        bot = 1.98 - .42 * math.exp(-(ed / .07) ** 2) + .10 * math.exp(-((ed - .16) / .05) ** 2)
        t = .95 + (bot - .95) * i / n2
        d = V((math.sin(t) * math.sin(az), -math.sin(t) * math.cos(az), math.cos(t)))
        e = max(0, math.sin(math.pi * (.35 + .65 * i / n2))) ** .4 * max(0, math.sin(math.pi * j / n1)) ** .3
        vs.append(headpt(d) + d * (.001 + .010 * e + .0012 * math.sin(az * 52 + i * .2) * e))
o = mesh("PNS_Rambut", vs, grid(n2, n1), RAMB)
normals(o)
rigid(o, "head")

# peci hitam: lonjong, puncak rata dengan lipatan tengah
PP = [(.082, .1700, .1660), (.084, .1745, .1705), (.120, .1715, .1690), (.170, .1640, .1640), (.200, .1580, .1600), (.212, .1500, .1530), (.214, .1380, .1420), (.208, .1000, .1050), (.205, .0500, .0520), (.204, .0005, .0005)]
vs = []
for z, rx, ry in PP:
    for j in range(96):
        a = TAU * j / 96
        x, y = rx * math.cos(a), ry * math.sin(a)
        naik = .010 * -math.sin(a) * sm(.08, .2, z) * min(1, abs(y) / .1)
        lip = -.010 * math.exp(-(x / .022) ** 2) if rx < .12 else 0
        vs.append(H + V((x, y + .004, z + naik + lip)))
o = mesh("PNS_Peci", vs, wrap(len(PP) - 1, 96), PECI)
normals(o)
mod(o, "SUBSURF", levels=1, render_levels=1)
rigid(o, "head")

# kacamata
g, pt = [], []
for s, k in SIDES:
    L_ = []
    for j in range(56):
        a = TAU * j / 56
        x = .060 + .047 * math.copysign(abs(math.cos(a)) ** .72, math.cos(a))
        z = .024 + .041 * math.copysign(abs(math.sin(a)) ** .72, math.sin(a))
        L_.append(V((k * x, -.186 + 1.35 * x * x, H.z + z)))
    g.append(ringcurve("g", L_, .0048, FRAME, k=8))
    g.append(tube("g", [L_[0] + V((0, 0, .012)), V((k * .150, -.110, H.z + .034)), V((k * .172, -.02, H.z + .030)), V((k * .172, .03, H.z + .012))], .0042, FRAME, 20, 8))
    c = V((k * .082, -.1815, H.z + .046))     # pantulan ring light
    pt.append(ringcurve("p", [c + V((.0098 * math.cos(a), .0012 * k * math.cos(a), .0098 * math.sin(a))) for a in [TAU * j / 32 for j in range(32)]], .0017, PANT, k=6))
g.append(tube("g", [V((-.014, -.187, H.z + .032)), V((0, -.191, H.z + .037)), V((.014, -.187, H.z + .032))], .0045, FRAME, 10, 8))
rigid(join("PNS_Kacamata", g), "head")
rigid(join("PNS_Kacamata_Pantulan", pt), "head")


# headset telinga kucing RGB: turun dari atas saat mode_streamer naik
def busur(r_, z_, a0, a1):
    return [H + V((r_ * math.cos(a), .004, .020 + z_ * max(0, math.sin(a)) ** .9)) for a in [a0 + (a1 - a0) * i / 14 for i in range(15)]]


g = [tube("h", busur(.196, .232, 0, math.pi), .0125, PLAS, 60, 14, out=lambda p: V((0, 1, 0)), th=lambda t: .020), tube("h", busur(.210, .246, .19, math.pi - .19), .0045, RGB, 60, 8)]
for s, k in SIDES:
    ax = V((k, 0, 0))
    g += [lathe("h", [(-.020, .0001), (-.020, .046), (-.008, .056), (.006, .056), (.012, .050), (.013, .0001)], ax, H + V((k * .192, .006, .004)), PINK, 40),
          lathe("h", [(0, .0001), (0, .050), (.020, .050), (.030, .042), (.032, .0001)], ax, H + V((k * .202, .006, .004)), PLAS, 40),
          ringcurve("h", [H + V((k * .232, .006 + .036 * math.cos(a), .004 + .036 * math.sin(a))) for a in [TAU * j / 40 for j in range(40)]], .0045, RGB, k=8)]
    up, sd = V((k * .42, 0, .91)), V((.91, 0, -k * .42))
    for r_, m, y in ((1., PLAS, 0), (.60, RGB, -.014)):
        c = H + V((k * .118, .004, .226))
        vs = []
        for i in range(13):
            t = i / 12
            w = .048 * r_ * (1 - t) ** .75 + .0005
            vs += [c + up * (.078 * r_ * t + .010 * (1 - r_)) + sd * w * math.cos(a) + V((0, y + .015 * r_ * (1 - .6 * t) * math.sin(a), 0)) for a in [TAU * j / 24 for j in range(24)]]
        e = mesh("h", vs, wrap(12, 24), m)
        normals(e)
        g.append(e)
g += [tube("h", [H + V((-.205, -.03, -.02)), H + V((-.200, -.11, -.075)), H + V((-.130, -.170, -.105)), H + V((-.075, -.180, -.108))], .0045, PLAS, 30, 8), ellip("h", H + V((-.066, -.180, -.108)), (.016, .012, .012), PLAS, seg=16)]
HS = join("PNS_Headset", g)
rigid(HS, "head")
for i in range(3):
    c = (H + V((0, 0, .42)))[i]
    drive(HS, "scale", MODE, (.001, .999), i)
    drive(HS, "location", MODE, (c, -c), i)

# ================================================================ badan: seragam khaki
skin(tube("PNS_Leher", [(0, .008, .93), (0, .006, .99), (0, .002, 1.08)], .062, SKIN, 16, 28), ["chest", "neck", "head"], 3)
BODY = [(1.000, .070, .068, .006), (.975, .112, .090, .004), (.935, .158, .112, .002), (.860, .176, .126, -.002), (.740, .178, .134, -.006), (.620, .180, .140, -.008), (.530, .184, .144, -.004), (.470, .188, .146, 0)]


def bp(z, a, off=0):
    e = prof(BODY, z)
    return V(((e.x + off) * math.cos(a), (e.y + off) * math.sin(a) + e.z, z))


def fr(x, z, off):
    e = prof(BODY, z)
    return V((x, e.z - (e.y + off) * math.sqrt(max(0, 1 - (x / (e.x + off)) ** 2)), z))


nz, na = 60, 120
o = mesh("PNS_Seragam", [bp(1.0 - .53 * i / nz, TAU * j / na, .0025 * math.sin(TAU * j / na * 5 + i * .5) * sm(20, 55, i)) for i in range(nz + 1) for j in range(na)], wrap(nz, na), KHAKI)
normals(o)
mod(o, "SOLIDIFY", thickness=.008, offset=-1)
gz(o, bodyw)


def tempel(n, x0, x1, z0, z1, off, th, m, bawah=0.):
    """Kain tempel di dada mengikuti lekuk badan; bawah = ujung meruncing di tengah."""
    vs = []
    for i in range(13):
        for j in range(17):
            u_ = j / 16
            zb = z1 - bawah * (1 - abs(2 * u_ - 1))
            vs.append(fr(x0 + (x1 - x0) * u_, z0 + (zb - z0) * i / 12, off))
    o = mesh(n, vs, grid(12, 16), m)
    normals(o)
    mod(o, "SOLIDIFY", thickness=th, offset=0)
    mod(o, "BEVEL", width=.002, segments=2)
    gz(o, bodyw)
    return o


tempel("PNS_Plaket", -.015, .015, .972, .475, .004, .005, KHAK2)
for i in range(6):
    gz(ellip(f"PNS_Kancing_{i + 1}", fr(0, .925 - .082 * i, .008), (.0075, .004, .0075), KANC, seg=14), bodyw)
for s, k in SIDES:
    a, b = sorted((k * .045, k * .122))
    tempel("PNS_Saku_" + s, a, b, .862, .768, .005, .006, KHAKI, .008)
    tempel("PNS_Saku_Tutup_" + s, a - .003, b + .003, .872, .838, .010, .006, KHAK2, .014)
    gz(ellip("PNS_Saku_Kancing_" + s, fr(k * .083, .838, .016), (.0065, .004, .0065), KANC, seg=14), bodyw)
    P = [V((k * .012, -.094, .966)), V((k * .040, -.088, .985)), V((k * .072, -.045, 1.008)), V((k * .082, .010, 1.018)), V((k * .060, .062, 1.018)), V((0, .084, 1.016))]
    gz(tube("PNS_Kerah_" + s, P, lambda t: .030 - .010 * t, KHAK2, 40, 14, out=lambda p: V((p.x, p.y, .06)), th=lambda t: .0055), lambda c: {"chest": 1.})
    rigid(tube("PNS_Epolet_" + s, [V((k * .090, .002, .985)), V((k * .125, .002, .972)), V((k * .158, .002, .948))], .021, KHAK2, 14, 12, out=lambda p, k=k: V((k * .4, 0, 1)), th=lambda t: .006), "chest")
    rigid(ellip("PNS_Epolet_Kancing_" + s, (k * .098, .002, .991), (.007, .007, .004), EMAS, seg=14), "chest")
rigid(lathe("PNS_Pin", [(0, .0001), (0, .012), (.004, .011), (.006, .0001)], (0, -1, 0), fr(-.083, .900, .004), EMAS, 24), "chest")
tempel("PNS_PapanNama", .048, .118, .902, .884, .006, .005, PLAS)

# lanyard + kartu identitas
for s, k in SIDES:
    P = [V((k * .050, .060, 1.022)), V((k * .088, .010, 1.012)), V((k * .084, -.066, .975)), fr(k * .062, .910, .016), fr(k * .030, .820, .020), fr(k * .004, .752, .022)]
    gz(tube("PNS_Lanyard_" + s, P, .0085, TALI, 60, 8, out=lambda p: V((p.x * .6, p.y, .25 if p.z > .97 else 0)), th=lambda t: .0022), bodyw)
c = fr(0, .690, .030)
rigid(join("PNS_Kartu", [box("k", c + V((0, .003, 0)), (.086, .006, .118), PUTIH, .002), box("k", c + V((0, .002, .066)), (.022, .008, .016), BESI, .002)]), "spine")
rigid(quad("PNS_Kartu_Muka", c + V((0, -.0006, 0)), (.0405, 0, 0), (0, 0, .0565), gambar("MAT_PNS_Kartu", "kartu.png")), "spine")

# ================================================================ lengan, tangan, kaki
for s, k in SIDES:
    Sh, El, Wr, Tp = (mir(J[x], k) for x in "SEWT")
    P = [Sh + V((-k * .058, 0, .016)), Sh + V((k * .008, 0, -.004)), Sh.lerp(El, .5), Sh.lerp(El, .86)]
    skin(tube("PNS_LenganBaju_" + s, P, lambda t: .060 + .004 * math.sin(t * 3) + .004 * sm(.8, 1, t), KHAKI, 50, 28), ["chest", "upperarm." + s], 5)
    rigid(tube("PNS_LenganBaju_Lipit_" + s, [Sh.lerp(El, .76), Sh.lerp(El, .90)], .066, KHAK2, 6, 28), "upperarm." + s)
    skin(tube("PNS_Lengan_" + s, [Sh.lerp(El, .5), El, El.lerp(Wr, .5), Wr, Wr.lerp(Tp, .25)], lambda t: .046 - .014 * t + .005 * math.exp(-((t - .4) / .12) ** 2), SKIN, 50, 22), ["upperarm." + s, "forearm." + s, "hand." + s], 6)
    parts = [ellip("h", Wr.lerp(Tp, .62) + V((0, -.002, 0)), (.023, .045, .046), SKIN)]
    for f in ("f1", "f2", "f3", "f4", "th"):
        a, m, e = FING[f + s]
        r = .0125 if f != "th" else .0145
        parts += [tube("h", [a.lerp(Wr, .33), a, m, e], lambda t, r=r: r * (1.05 - .16 * t), SKIN, 20, 12), ellip("h", e, (r * .9,) * 3, SKIN, seg=14)]
    h_ = join("PNS_Tangan_" + s, parts)
    clay(h_, .0032, 5)
    skin(h_, ["hand." + s] + [f + x + s for f in ("f1", "f2", "f3", "f4", "th") for x in ("a.", "b.")], 7)
    # kolor
    vs, uvs = [], []
    for i in range(25):
        t = i / 24
        for j in range(57):
            a = TAU * j / 56
            r0 = .082 + .010 * t + .0035 * math.sin(a * 6 + k) * t
            x = .088 * k + (r0 * math.cos(a) if math.cos(a) * k > 0 else min(r0, .085) * math.cos(a))
            vs.append(V((x, (r0 + .016 - .012 * t) * math.sin(a), .515 - .190 * t)))
            uvs.append((j / 56 * 12, t * 4))
    so = mesh("PNS_Kolor_" + s, vs, grid(24, 56), KOLOR)
    set_uv(so, uvs)
    weld(so)
    normals(so)
    mod(so, "SOLIDIFY", thickness=.007, offset=0)
    gz(so, lambda c, s=s: {"pelvis": sm(.44, .515, c.z), "thigh." + s: 1 - sm(.44, .515, c.z)})
    X = .090 * k
    skin(tube("PNS_Kaki_" + s, [(X * .97, .002, .47), (X, -.006, .36), (X, -.006, .25), (X, 0, .13)], lambda t: .078 - .046 * t ** .8, SKIN, 40, 24), ["thigh." + s, "shin." + s], 8)
    ko = join("PNS_KausKaki_" + s, [tube("k", [(X, 0, .215), (X, 0, .15), (X, .002, .07)], lambda t: .055 - .006 * sm(0, .5, t) + .002 * math.sin(t * 16), KAUS, 24, 24), ellip("k", (X * 1.02, -.044, .056), (.046, .090, .036), KAUS), ellip("k", (X, .012, .060), (.044, .052, .044), KAUS)])
    clay(ko, .005, 8)
    gz(ko, lambda c, s=s: {"shin." + s: sm(.07, .12, c.z), "foot." + s: 1 - sm(.07, .12, c.z)})
    ft = lambda a, z: V((X * 1.02 + (.056 - .006 * math.sin(a)) * math.cos(a), -.034 + .118 * math.sin(a), z))
    so = mesh("PNS_Sol", [ft(TAU * j / 48, z) for z in (0, .004, .020, .026) for j in range(48)], wrap(3, 48) + [tuple(range(48))[::-1], tuple(range(144, 192))], SOL)
    normals(so)
    st = tube("k", [(X * 1.02 + .056 * math.cos(a), -.070, .022 + .075 * math.sin(a)) for a in [math.pi * i / 10 for i in range(11)]], .032, SOL, 30, 12, out=lambda p, X=X: p - V((X, p.y, .02)), th=lambda t: .006)
    rigid(join("PNS_Sandal_" + s, [so, st]), "foot." + s)
d_ = (J["W"] - J["E"]).normalized()
cj = J["W"] - d_ * .020
rigid(join("PNS_JamTangan", [tube("j", [cj - d_ * .010, cj + d_ * .010], .0415, KURS, 4, 28), lathe("j", [(0, .0001), (0, .020), (.008, .019), (.009, .0001)], (1, 0, .25), cj + V((.038, 0, .009)), EMAS, 28)]), "forearm.L")
pg = ellip("PNS_Kolor_Pinggang", (0, 0, .485), (.160, .118, .042), KOLOR)
set_uv(pg, [(v.co.x * 30, v.co.z * 30) for v in pg.data.vertices])
rigid(pg, "pelvis")

# hati kecil di ujung jari (posisinya dipasang di pns_poses.py)
FH = hati("PNS_HatiJari", (0, 0, 0), .034, HATI)
FHE = empty("PNS_HatiJari_Pivot", size=.05)
FH.parent = FHE
FHE.parent = RIG
FHE.parent_type = "BONE"
FHE.parent_bone = "hand.R"
for i in range(3):
    drive(FH, "scale", "finger_heart", (.001, .999), i)

# ================================================================ set streaming
SETC = subcollection("PROP_SetStreaming")
SROOT = empty("SET_Root", col=SETC, size=.3)
SROOT.parent = ROOT
lama = set(bpy.data.objects)
# kursi gaming
g = [box("k", (0, .020, .385), (.420, .420, .075), KURS, .028), box("k", (0, .245, .790), (.380, .080, .760), KURS, .034, -.07)]
for _, k in SIDES:
    g += [box("k", (k * .200, .020, .405), (.060, .400, .085), KURS2, .026), box("k", (k * .185, .225, .720), (.070, .110, .480), KURS2, .030, -.07), box("k", (k * .250, .040, .590), (.060, .240, .030), KURS, .012), tube("k", [(k * .248, .08, .575), (k * .248, .09, .40)], .014, BESI, 4, 10)]
    g += [tube("k", [(k * .150, .196, .500), (k * .152, .222, .820), (k * .130, .240, 1.120)], .006, RGB, 30, 8)]
g += [box("k", (0, .208, 1.060), (.230, .060, .100), KURS2, .028), tube("k", [(0, .02, .35), (0, .02, .07)], .026, BESI, 4, 16)]
for i in range(5):
    a = TAU * i / 5 + math.pi / 2
    e = V((.225 * math.cos(a), .02 + .225 * math.sin(a), .052))
    g += [tube("k", [(0, .02, .080), e], lambda t: .020 - .006 * t, BESI, 6, 12), ellip("k", e - V((0, 0, .026)), (.020, .020, .026), KURS, seg=16)]
join("SET_Kursi", g)
# meja, sengaja terbuka di bawah supaya kolornya kelihatan
g = [box("m", (0, -.600, .640), (1.12, .400, .034), KAYU, .010)]
for x in (-.52, .52):
    g += [tube("m", [(x, y, .63), (x, y * 1.02, .0)], .016, BESI, 4, 12) for y in (-.43, -.77)]
g += [tube("m", [(-.55, -.803, .640), (0, -.803, .640), (.55, -.803, .640)], .0055, RGB, 20, 8)]
join("SET_Meja", g)
# papan nama, berkas, kopi
box("SET_PapanNama", (-.300, -.730, .690), (.260, .022, .064), KAYU, .004)
quad("SET_PapanNama_Muka", (-.300, -.7418, .690), (.125, 0, 0), (0, 0, .029), gambar("MAT_Set_Papan", "papan.png"))
join("SET_Berkas", [box("b", (.360 + .006 * math.sin(i * 2.3), -.570 + .005 * math.cos(i * 3.1), .662 + .007 * i), (.170, .230, .006), KERT if i % 4 else KURS2, .001) for i in range(14)])
g = [lathe("c", [(0, .0001), (0, .030), (.006, .036), (.080, .038), (.080, .034), (.066, .033)], (0, 0, 1), (-.420, -.560, .657), PUTIH, 36), lathe("c", [(.068, .0001), (.068, .034)], (0, 0, 1), (-.420, -.560, .657), KOPI, 36), ringcurve("c", lingkar((-.466, -.560, .698), .022, .024, 24), .0055, PUTIH, k=8)]
join("SET_Kopi", g)
# papan ketik RGB
g = [box("t", (.020, -.500, .666), (.330, .110, .018), PLAS, .005)]
for r_ in range(4):
    g += [box("t", (.020 - .146 + .0225 * i, -.540 + .026 * r_, .680), (.0185, .021, .010), RGB if (i + r_) % 5 == 0 else PUTIH if (i * 3 + r_) % 7 == 0 else KURS, .003) for i in range(14)]
join("SET_PapanKetik", g)
# mikrofon lengan ayun
MP = V((.185, -.345, 1.035))
g = [tube("m", [(.480, -.480, .655), (.500, -.470, .800), (.470, -.455, .985)], .010, BESI, 10, 12), tube("m", [(.470, -.455, .985), (.340, -.410, 1.030), MP + V((.030, -.020, -.010))], .008, BESI, 10, 12), lathe("m", [(0, .0001), (0, .026), (.030, .026), (.031, .0001)], (0, 0, 1), (.480, -.480, .655), BESI, 24)]
ax = V((-.62, .70, .18)).normalized()
Q = ax.to_track_quat("Z", "Y").to_matrix()
g += [lathe("m", [(-.075, .0001), (-.073, .020), (0, .025), (.002, .0001)], ax, MP, PLAS, 28), lathe("m", [(0, .026), (.010, .031), (.040, .031), (.058, .020), (.064, .0001)], ax, MP, BESI, 28)]
g += [ringcurve("m", [MP + Q @ V((.030 * math.cos(a), .030 * math.sin(a), .003)) for a in [TAU * j / 32 for j in range(32)]], .0045, RGB, k=8)]
join("SET_Mikrofon", g)
# ring light: kamera bisa lewat di tengahnya
RC, RR = V((0, -1.060, 1.170)), .245
g = [ringcurve("r", lingkar(RC, RR, RR, 96), .030, PUTIH, k=16)]
for p in g[0].data.vertices:
    p.co.y = RC.y + (p.co.y - RC.y) * .62
g += [tube("r", [RC + V((0, 0, -RR - .02)), (0, -1.060, .30)], .013, BESI, 6, 12), ellip("r", RC + V((0, 0, -RR - .030)), (.024, .024, .024), BESI, seg=16)]
g += [tube("r", [(0, -1.060, .32), (.26 * math.cos(a), -1.060 + .26 * math.sin(a), .010)], .010, BESI, 4, 10) for a in (.5, .5 + TAU / 3, .5 + 2 * TAU / 3)]
join("SET_RingLight", g)
ringcurve("SET_RingLight_Lampu", lingkar(RC + V((0, .014, 0)), RR, RR, 96), .021, RING, k=12)
ringcurve("SET_RingLight_LampuDepan", lingkar(RC + V((0, -.013, 0)), RR - .004, RR - .004, 96), .0155, RING, k=12)
# HP di tripod kecil, layar menghadap tokoh
PH, mi_ = V((.0, -.700, .790)), math.radians(-16)
q = Matrix.Rotation(mi_, 3, "X")
n_ = q @ V((0, 1, 0))
g = [box("p", PH, (.094, .012, .192), PLAS, .005, mi_), tube("p", [PH - n_ * .010 + V((0, 0, -.06)), (0, -.715, .665)], .008, BESI, 4, 10), lathe("p", [(0, .0001), (0, .045), (.008, .042), (.010, .0001)], (0, 0, 1), (0, -.715, .657), BESI, 28)]
g += [ellip("p", PH - n_ * .007 + q @ V((x, 0, z)), (.010, .004, .010), FRAME, seg=14) for x, z in ((.026, .070), (.026, .044))]
join("SET_HP", g)
quad("SET_HP_Layar", PH + n_ * .0068, (-.043, 0, 0), q @ V((0, 0, .091)), gambar("MAT_Set_Live", "live.png", 1.3))


def poli(o, path, i, c):
    """Driver polinomial: c0 + c1*h + c2*h^2 dengan h = hadiah."""
    drive(o, path, "hadiah", (0, 1), i)
    f = next(f for f in o.animation_data.drivers if f.data_path == path and f.array_index == i)
    f.modifiers[0].poly_order = 2
    f.modifiers[0].coefficients = c


# hujan gift: hati, koin, mawar naik dari meja lalu menghilang
MAWAR, DAUN, KOIN = mat("MAT_Gift_Mawar", (222, 36, 60), .5, bump=.05, coat=.3), mat("MAT_Gift_Daun", (54, 140, 70), .5, bump=.06), mat("MAT_Gift_Koin", (250, 190, 60), .3, metal=.7, bump=.02)
R = random.Random(11)
for i in range(18):
    if i % 3 == 0:
        o = hati("g", (0, 0, 0), .040, HATI)
    elif i % 3 == 1:
        o = join("g", [lathe("g", [(-.007, .0001), (-.007, .034), (-.004, .038), (.004, .038), (.007, .034), (.007, .0001)], (.2, -1, 0), (0, 0, 0), KOIN, 32), hati("g", (-.002, -.009, 0), .016, MAWAR, 24)])
    else:
        pl = [ellip("g", V((.013 * r_ * math.cos(a), .013 * r_ * math.sin(a), .040 + .004 * (2 - r_))), (.016, .016, .020), MAWAR, seg=14) for r_, c_ in ((0, 1), (1.1, 5)) for a in [TAU * j / c_ for j in range(c_)]]
        o = join("g", pl + [tube("g", [(0, 0, .030), (.004, 0, -.010), (0, 0, -.050)], .0035, DAUN, 10, 8), ellip("g", (.014, 0, -.012), (.014, .003, .007), DAUN, seg=12)])
    o.name = o.data.name = f"GIFT_{i + 1:02d}"
    sd = 1 if i % 2 else -1
    naik = R.uniform(.55, 1.25)
    o.location.y = R.uniform(-.74, -.30)
    o.rotation_euler = (R.uniform(-.2, .2), R.uniform(-.4, .4), R.uniform(-.5, .5))
    poli(o, "location", 0, (sd * R.uniform(.10, .46), sd * R.uniform(.02, .20), 0))
    poli(o, "location", 2, (.60, naik, -.18 * naik))
    for j in range(3):
        poli(o, "scale", j, (.0005, 3.9, -3.9))
for o in [o for o in bpy.data.objects if o not in lama]:
    COL.objects.unlink(o)
    SETC.objects.link(o)
    o.parent = SROOT
# cahaya ring light sungguhan
l = bpy.data.lights.new("SET_RingLight_Cahaya", "AREA")
l.shape, l.size, l.color = "DISK", .50, (1, .95, .88)
lo = bpy.data.objects.new("SET_RingLight_Cahaya", l)
SETC.objects.link(lo)
lo.parent = SROOT
lo.location = RC + V((0, .05, 0))
lo.rotation_euler = (V((0, 0, 1.12)) - lo.location).to_track_quat("-Z", "Y").to_euler()
drive(l, "energy", "ring_nyala", (0, 9))

exec((HERE / "pns_poses.py").read_text(encoding="utf-8"))
finish("CHR_PNS_Streamer.blend")
