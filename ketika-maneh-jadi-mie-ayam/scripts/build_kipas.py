"""Kipas angin yang kecanduan scroll, bisa masuk angin -> assets/kipas/CHR_Kipas.blend

blender -b --factory-startup -P scripts/build_kipas.py
Kontrol ada di custom property KIPAS_Root. Colokannya berperan sebagai jari."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils.bvhtree import BVHTree
import char_lib as LB

LB.setup("CHR_Kipas", "KIPAS_Root", "kipas", dict(
    blink=(.38, 0., "kelopak: 0 melotot, 1 tertutup"), mouth_open=(.15, 0., "mulut terbuka"), smile=(.5, 0., "senyum"),
    frown=(0., 0., "mulut melengkung turun"), kaget=(0., 0., "alis terangkat"), lesu=(0., 0., "alis turun ke luar"),
    look_x=(-.1, -1., "lirikan"), look_y=(-.2, -1., "lirikan"), putar=(0., 0., "baling-baling: 0 ke 1 = 10 putaran; kelipatan .1 = sela tepat di lubang kamera"),
    kabur=(0., 0., "piringan kabur saat putaran cepat"), grill_buka=(0., 0., "jeruji melebar jadi lubang untuk kamera"),
    swipe=(0., 0., "colokan mengusap layar dari bawah ke atas"), scroll=(0., 0., "isi feed: 0, 1/3, 2/3, 1 = video ke-1 sampai ke-4"),
    layar_nyala=(1., 0., "cahaya layar HP ke wajah"), kabel_santai=(0., 0., "kabel turun ke lantai; pakai bersama swipe 0"),
    masuk_angin=(0., 0., "pucat, hidung merah, koyo, kerokan, syal sarung"), ingus=(0., 0., "tetes ingus"),
    angin=(0., 0., "embusan di depan kipas"), angin_fase=(0., 0., "animasikan 0 ke 1 supaya embusan bergerak")))
from char_lib import *
from face_lib import *

SAKIT = "masuk_angin"
C = V((0, -.02, 1.060))                 # pusat sangkar
RS = .290                               # jari-jari sangkar
HR, HA, HL = .210, math.radians(-20), .066   # lubang kamera: jarak, sudut, jari-jari

# ================================================================ material
KRIM = mat("MAT_Kipas_Krim", (236, 222, 190), .45, bump=.04, coat=.3)
mix_color(KRIM, [(SAKIT, (190, 206, 160), .75)])
TOSKA = mat("MAT_Kipas_Toska", (40, 150, 146), .4, bump=.04, coat=.35)
KAWAT = mat("MAT_Kipas_Kawat", (226, 224, 214), .3, metal=.5, bump=0)
BALING = mat("MAT_Kipas_Baling", (74, 190, 182), .3, bump=.02, coat=.4)
MERAH = mat("MAT_Kipas_Merah", (206, 54, 48), .4, bump=.03, coat=.3)
HIDG = mat("MAT_Kipas_Hidung", (40, 150, 146), .4, bump=.03, coat=.4)
mix_color(HIDG, [(SAKIT, (226, 60, 52), 1)])
MATA = eye_material("MAT_Kipas_Mata", "../../mie_ayam_tokoh/textures/mata_mie.png")
LIDM = mat("MAT_Kipas_Kelopak", (206, 188, 150), .5, bump=.03)
mix_color(LIDM, [(SAKIT, (150, 150, 130), .8)])
GAR = mat("MAT_Kipas_GarisMata", (40, 30, 26), .5, bump=0)
CATCH = mat("MAT_Kipas_Catchlight", (255, 255, 255), .2, bump=0, emit=2.2)
ALIS = mat("MAT_Kipas_Alis", (38, 34, 38), .5, bump=.06, coat=.2)
BIB = mat("MAT_Kipas_Bibir", (30, 120, 118), .45, bump=.03)
RONG = mat("MAT_Kipas_Rongga", (44, 14, 18), .7, bump=0)
LDH = mat("MAT_Kipas_Lidah", (206, 92, 92), .4, coat=.4)
GIGI = mat("MAT_Kipas_Gigi", (248, 244, 232), .3, bump=0, coat=.4)
KABEL = mat("MAT_Kipas_Kabel", (34, 34, 40), .55, bump=.05)
KUN = mat("MAT_Kipas_Kuningan", (216, 176, 96), .25, metal=1, bump=0)
PLAS = mat("MAT_Kipas_HP", (34, 34, 44), .4, bump=.03, coat=.4)
KOYO = mat("MAT_Kipas_Koyo", (226, 178, 128), .85, bump=.16, scale=160)
KEROK = mat("MAT_Kipas_Kerokan", (196, 46, 46), .6, bump=.03)
SYAL = mat("MAT_Kipas_Syal", (120, 60, 70), .85, bump=.12, scale=110)
plaid(SYAL, ((132, 50, 62), (46, 60, 104), (226, 196, 130)), .62)
INGUS = mat("MAT_Kipas_Ingus", (176, 214, 120), .08, sss=.2, bump=0, coat=1)
ANGIN = smoke_material("MAT_Kipas_Angin", "angin", "angin_fase", .9, -7)

# ================================================================ rig
RIG = new_rig("KIPAS_Rig")
bone("tiang1", (0, .03, .05), (0, .03, .46))
bone("tiang2", (0, .03, .46), (0, .03, .86), "tiang1")
bone("head", (0, .05, .88), (0, .05, 1.16), "tiang2")
end_rig()


def tiangw(c):
    a = sm(.36, .56, c.z)
    return {"tiang1": 1 - a, "tiang2": a}


def objek_driven(o, pusat, path, prop, lin, idx):
    """Pindahkan origin ke pusat lalu pasang driver transform."""
    for v in o.data.vertices:
        v.co -= pusat
    o.location = pusat
    for i in idx:
        drive(o, path, prop, lin, i)


# ================================================================ wajah = penutup tengah sangkar
FC = C + V((0, -.112, 0))
vs, fs = [], wrap(60, 96)
for i in range(61):
    a = math.pi * i / 60
    for j in range(96):
        b = TAU * j / 96
        d = V((math.sin(a) * math.cos(b), -math.cos(a), math.sin(a) * math.sin(b)))
        vs.append(FC + V((.138 * d.x, (.046 if d.y < 0 else .020) * d.y, .132 * d.z)))
BV = BVHTree.FromPolygons(vs, fs)
MK = mesh("KIPAS_Muka", vs, fs, KRIM)
weld(MK)
normals(MK)
rigid(MK, "head")
rigid(ringcurve("KIPAS_Muka_Lis", [FC + V((.139 * math.cos(a), .002, .133 * math.sin(a))) for a in [TAU * j / 96 for j in range(96)]], .0075, TOSKA, k=12), "head")


def F(x, z, off=0):
    h, n, _, _ = BV.ray_cast(V((x, -1, FC.z + z)), V((0, 1, 0)))
    if h is None:
        h, n, _, _ = BV.find_nearest(V((x, FC.y - .03, FC.z + z)))
    if n.y > 0:
        n = -n
    return h + n * off


eyes("KIPAS", F, .054, .028, .0380, .0420, .0340, .122, dict(mata=MATA, kelopak=LIDM, garis=GAR, catch=CATCH), .0165)
mouth("KIPAS", F, -.072, .032, dict(bibir=BIB, rongga=RONG, lidah=LDH, gigi=GIGI), open_=.040)
rigid(ellip("KIPAS_Hidung", F(0, -.018, .008), (.0185, .019, .0165), HIDG), "head")
for s, k in SIDES:
    def alis(kaget=0., lesu=0., k=k):
        vs = []
        for i in range(25):
            t = i / 24
            z = .082 + .010 * math.sin(math.pi * t) + .016 * kaget + lesu * (.010 * (1 - t) - .020 * t)
            w = .0088 * max(.02, math.sin(math.pi * min(1, .12 + t * .84))) ** .5
            vs += [F(k * (.022 + .060 * t), z + w * math.cos(a), .006 + w * .9 * math.sin(a)) for a in [TAU * j / 12 for j in range(12)]]
        return vs
    rigid(keyed("KIPAS_Alis_" + s, alis, wrap(24, 12), ALIS, {"kaget": dict(kaget=1.), "lesu": dict(lesu=1.)}), "head")


def tetes(ingus=0.):
    c = F(.010, -.034, .006)
    L = .004 + .042 * ingus
    r_ = .0002 + .0075 * ingus
    return [c + V((r_ * math.cos(b) * math.sin(math.pi * t) ** .6 * (.45 + .75 * t), -.004 * ingus + r_ * math.sin(b) * math.sin(math.pi * t) ** .6 * (.45 + .75 * t), -L * t)) for t in [i / 14 for i in range(15)] for b in [TAU * j / 16 for j in range(16)]]


rigid(keyed("KIPAS_Ingus", tetes, wrap(14, 16), INGUS, {"ingus": dict(ingus=1.)}), "head")


# ================================================================ sangkar: kawat yang bisa melebar jadi lubang kamera
def lengkung(q):
    """Tonjolan halus yang selalu di luar lingkaran lubang, tanpa sudut patah."""
    return HL * 1.06 * max(0, math.cos(math.pi / 2 * min(1, abs(q) / (1.7 * HL)))) ** 1.4


def dorong(r, a, g, kawat):
    """Titik polar -> posisi XZ; kawat radial digeser menyamping, kawat melingkar digeser keluar/masuk."""
    da = math.atan2(math.sin(a - HA), math.cos(a - HA))
    u, v = r * math.cos(da) - HR, r * math.sin(da)
    if g and abs(da) < 1.2:
        if kawat:
            h = lengkung(u)
            W = HL * 1.9
            if abs(v) < W:
                v += g * math.copysign(h * (1 - abs(v) / W), v)
        else:
            h = lengkung(v)
            u += g * math.copysign(h * .9, u)
    x, z = u + HR, v
    return V((x * math.cos(HA) - z * math.sin(HA), 0, x * math.sin(HA) + z * math.cos(HA)))


def kedalaman(r, depan):
    """Bentuk kubah sangkar: y relatif terhadap pusat pada jarak r."""
    if depan:
        return -.104 * max(0, 1 - ((r - .120) / (RS - .120)) ** 2.4) ** .75
    return .080 * max(0, 1 - ((r - .075) / (RS - .075)) ** 2.4) ** .75


def sangkar(depan):
    n, r0 = 36, (.125 if depan else .075)
    cincin = (.182, .240) if depan else (.130, .182, .240)

    def bentuk(g=0.):
        vs = []
        for i in range(n):
            a = HA + TAU * (i + .5) / n
            P = []
            for j in range(29):
                r = r0 + (RS - r0) * (1 - (1 - j / 28) ** 1.25)
                P.append(C + dorong(r, a, g, True) + V((0, kedalaman(r, depan), 0)))
            vs += tubegeo(P, lambda t: .0024, lambda t: .0024, lambda p: V((0, 1, .01)), 28, 6)[0]
        for r in cincin:
            for j in range(144):
                a = TAU * j / 144
                c = C + dorong(r, a, g, False) + V((0, kedalaman(r, depan) + (.004 if depan else -.004), 0))
                e = V((math.cos(a), 0, math.sin(a)))
                vs += [c + e * .0026 * math.cos(b) + V((0, .0026 * math.sin(b), 0)) for b in [TAU * q / 6 for q in range(6)]]
        return vs
    fs, of = [], 0
    P = [V((0, 0, i / 28)) for i in range(29)]
    for i in range(n):
        v_, f_ = tubegeo(P, lambda t: .01, lambda t: .01, None, 28, 6, of)
        of += len(v_)
        fs += f_
    for _ in cincin:
        fs += [(of + i * 6 + j, of + i * 6 + (j + 1) % 6, of + ((i + 1) % 144) * 6 + (j + 1) % 6, of + ((i + 1) % 144) * 6 + j) for i in range(144) for j in range(6)]
        of += 144 * 6
    o = keyed("KIPAS_Sangkar_" + ("Depan" if depan else "Belakang"), bentuk, fs, KAWAT, {"grill_buka": dict(g=1.)})
    rigid(o, "head")


sangkar(True)
sangkar(False)
rigid(ringcurve("KIPAS_Bingkai", [C + V((RS * math.cos(a), 0, RS * math.sin(a))) for a in [TAU * j / 120 for j in range(120)]], .0115, TOSKA, k=14), "head")
rigid(join("KIPAS_Klip", [ellip("k", C + V((RS * 1.02 * math.cos(a), 0, RS * 1.02 * math.sin(a))), (.016, .018, .016), MERAH, seg=14) for a in [HA + math.pi / 3 * (i + .5) for i in range(6)]]), "head")

# baling-baling: di putar=0 (dan tiap kelipatan .1) selanya tepat di lubang kamera
CB = C + V((0, -.030, 0))
g = []
for i in range(3):
    a0 = HA + TAU * (i + .5) / 3
    vs = []
    for p in range(17):
        t = p / 16
        r = .050 + .212 * t
        hw = math.radians(16 + 27 * math.sin(math.pi * min(1, .10 + .72 * t)) ** .8) * (1 - .55 * t ** 9)
        for q in range(15):
            u_ = q / 7 - 1
            a = a0 + hw * u_ + .16 * t
            vs.append(CB + V((r * math.cos(a), .030 * u_ * (1 - .35 * t), r * math.sin(a))))
    b_ = mesh("b", vs, grid(16, 14), BALING)
    normals(b_)
    mod(b_, "SOLIDIFY", True, thickness=.006, offset=0)
    g.append(b_)
g.append(lathe("b", [(-.030, .0001), (-.030, .048), (-.022, .056), (.022, .056), (.030, .048), (.031, .0001)], (0, 1, 0), CB, MERAH, 40))
bl = join("KIPAS_Baling", g)
objek_driven(bl, CB, "rotation_euler", "putar", (0, TAU * 10), [1])
rigid(bl, "head")
# piringan kabur
KBR = bpy.data.materials.new("MAT_Kipas_Kabur")
KBR.use_nodes = True
KBR.surface_render_method = "BLENDED"
nt = KBR.node_tree
nt.nodes.clear()
ou, mx, tr, df, at, ml = (nt.nodes.new("ShaderNode" + q) for q in ("OutputMaterial", "MixShader", "BsdfTransparent", "BsdfDiffuse", "Attribute", "Math"))
df.inputs[0].default_value = srgb((110, 206, 198))
at.attribute_name = "a"
ml.operation = "MULTIPLY"
drive(ml.inputs[1], "default_value", "kabur", (0, .62))
for a, b in ((at.outputs["Fac"], ml.inputs[0]), (ml.outputs[0], mx.inputs[0]), (tr.outputs[0], mx.inputs[1]), (df.outputs[0], mx.inputs[2]), (mx.outputs[0], ou.inputs[0])):
    nt.links.new(a, b)
vs = [CB + V((r * math.cos(b), -.012, r * math.sin(b))) for r in [.05 + .212 * i / 12 for i in range(13)] for b in [TAU * j / 72 for j in range(72)]]
o = mesh("KIPAS_Kabur", vs, wrap(12, 72), KBR)
float_attr(o, "a", [(.55 + .45 * math.sin(i * 2.1)) * (1 if 0 < i < 12 else .2) for i in range(13) for _ in range(72)])
o.visible_shadow = False
rigid(o, "head")

# ================================================================ rumah motor, tiang, dudukan
MP_ = [V((y, r, 0)) for y, r in ((.055, .078), (.064, .090), (.110, .094), (.165, .086), (.205, .064), (.225, .034), (.230, .0001))]
mt = lathe("KIPAS_Motor", [(.055, .0001)] + [(q.x, max(.0001, q.y)) for q in [cr(MP_, i / 40) for i in range(41)]], (0, 1, 0), C, KRIM, 56)
rigid(mt, "head")
g = [ringcurve("m", [C + V((r * math.cos(a), y, r * math.sin(a))) for a in [TAU * j / 56 for j in range(56)]], .0042, TOSKA, k=8) for y, r in ((.092, .0945), (.128, .0930))]
g += [tube("m", [C + V((0, .135, .085)), C + V((0, .135, .128))], .010, KAWAT, 4, 14), ellip("m", C + V((0, .135, .136)), (.022, .022, .015), MERAH, seg=20)]
g += [lathe("m", [(-.030, .0001), (-.030, .030), (-.024, .036), (.024, .036), (.030, .030), (.030, .0001)], (1, 0, 0), (0, .050, .900), TOSKA, 36), tube("m", [(0, .052, .900), (0, .080, .960), (0, .095, 1.0)], .026, KRIM, 10, 18)]
rigid(join("KIPAS_Motor_Detail", g), "head")
gz(tube("KIPAS_Tiang", [(0, .03, .05), (0, .03, .25), (0, .03, .46), (0, .03, .68), (0, .035, .885)], lambda t: .0195 if t > .52 else .0245, KAWAT, 60, 20), tiangw)
gz(join("KIPAS_Tiang_Detail", [lathe("t", [(0, .0001), (0, .030), (.006, .034), (.040, .034), (.046, .030), (.047, .0001)], (0, 0, 1), (0, .03, .455), TOSKA, 36), ellip("t", (.042, .03, .478), (.016, .013, .013), MERAH, seg=16)]), tiangw)
g = [lathe("d", [(0, .0001), (0, .188), (.006, .198), (.022, .198), (.034, .186), (.044, .120), (.056, .052), (.072, .040), (.074, .0001)], (0, 0, 1), (0, .03, 0), KRIM, 72), ringcurve("d", [V((.197 * math.cos(a), .03 + .197 * math.sin(a), .013)) for a in [TAU * j / 72 for j in range(72)]], .0075, TOSKA, k=10)]
for i in range(4):
    x = -.060 + .040 * i
    g.append(lathe("d", [(0, .0001), (0, .0150), (.014, .0150), (.018, .011), (.019, .0001)], (0, -.25, 1), (x, -.100 + .0016 * abs(i - 1.5), .030), MERAH if i == 0 else TOSKA, 24))
dd = join("KIPAS_Dudukan", g)
rigid(dd, "tiang1")

# ================================================================ HP di leher angsa; menghadap wajah kipas
HPC = subcollection("PROP_HP_Kipas")
lama = set(bpy.data.objects)
PH = V((-.370, -.440, 1.030))
N_ = (V((0, .10, 1.15)) - PH).normalized()       # arah layar
UP = (V((0, 0, 1)) - N_ * N_.z).normalized()
RT = UP.cross(N_)                                      # kanan layar dilihat dari depan layar
QM = Matrix((RT, N_, UP)).transposed()                # lokal (kanan, keluar, atas) -> dunia
W2, H2 = .090, .180


def rbox(n, w, h, d, r_, m, y=0.):
    """Pelat bersudut bulat di bidang HP."""
    pts = [V((sx * (w - r_) + r_ * math.cos(a), 0, sz * (h - r_) + r_ * math.sin(a))) for sx, sz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in [math.radians(a0 + 15 * i) for i in range(7)]]
    c = len(pts)
    o = mesh(n, [PH + QM @ (p + V((0, y + q, 0))) for q in (0, d) for p in pts], [tuple(range(c)), tuple(range(c, 2 * c))] + [(i, (i + 1) % c, c + (i + 1) % c, c + i) for i in range(c)], m)
    normals(o)
    o.data.set_sharp_from_angle(angle=math.radians(40))
    return o


g = [rbox("h", W2 + .006, H2 + .006, .014, .016, PLAS, -.015), ellip("h", PH + QM @ V((0, -.038, 0)), (.030, .030, .030), TOSKA, seg=20)]
g += [ellip("h", PH + QM @ V((-.045, -.016, z)), (.013, .013, .013), KABEL, seg=14) for z in (.110, .075)]
rigid(join("HP_Badan", g), "tiang1")
gz(tube("HP_LeherAngsa", [(0, .03, .390), (-.10, .00, .350), (-.28, -.16, .370), (-.46, -.44, .560), (-.47, -.54, .860), PH + QM @ V((0, -.046, 0))], .0095, KAWAT, 90, 12), lambda c: {"tiang1": 1.})
gz(lathe("HP_Klem", [(0, .0001), (0, .030), (.034, .030), (.035, .0001)], (0, 0, 1), (0, .03, .373), MERAH, 28), tiangw)
LAY = mat("MAT_HP_Layar", (255, 255, 255), .2, bump=0, coat=.6)
t_, u_n = img_node(LAY, "feed.png")
nt = LAY.node_tree
mp = nt.nodes.new("ShaderNodeMapping")
nt.links.new(u_n.outputs[0], mp.inputs[0])
nt.links.new(mp.outputs[0], t_.inputs[0])
b = nt.nodes["Principled BSDF"].inputs
nt.links.new(t_.outputs[0], b["Base Color"])
nt.links.new(t_.outputs[0], b["Emission Color"])
drive(b["Emission Strength"], "default_value", "layar_nyala", (.05, 1.25))
drive(mp.inputs["Location"], "default_value", "scroll", (0, -.75), 1)
LY = mesh("HP_Layar", [PH + QM @ V((x, .0008, z)) for x, z in ((-W2, -H2), (W2, -H2), (W2, H2), (-W2, H2))], [(0, 1, 2, 3)], LAY)
set_uv(LY, [(1, .75), (0, .75), (0, 1), (1, 1)] if (QM @ V((1, 0, 0))).dot(UP.cross(N_)) < 0 else [(0, .75), (1, .75), (1, 1), (0, 1)])
rigid(LY, "tiang1")
l = bpy.data.lights.new("HP_Cahaya", "AREA")
l.shape, l.size, l.size_y, l.color = "RECTANGLE", .14, .28, (.72, .86, 1)
lo = bpy.data.objects.new("HP_Cahaya", l)
COL.objects.link(lo)
lo.location = PH + N_ * .02
lo.rotation_euler = N_.to_track_quat("-Z", "Y").to_euler()
lo.parent = ROOT
drive(l, "energy", "layar_nyala", (0, 1.6))
for o in [o for o in bpy.data.objects if o not in lama]:
    COL.objects.unlink(o)
    HPC.objects.link(o)


# ================================================================ kabel & colokan sebagai jari
def colokan(sw=0., santai=0.):
    """(posisi ujung pin, arah colokan) untuk sebuah keadaan."""
    if santai:
        return V((.060, -.420, .020)), V((-.95, -.30, 0)).normalized()
    return PH + UP * (-.115 + .140 * sw) + N_ * .004 + RT * .010, (-N_ * .86 - UP * -.62 + RT * -.10).normalized()


def jalur(sw=0., santai=0.):
    T_, ax = colokan(sw, santai)
    e = T_ - ax * .082
    if santai:
        return [V((0, .01, .425)), V((.09, -.05, .380)), V((.22, -.10, .170)), V((.34, -.16, .016)), V((.36, -.34, .009)), V((.24, -.40, .009)), e - ax * .05, e]
    return [V((0, .01, .425)), V((.09, -.10, .390)), V((.12, -.24, .450)), V((.02, -.31, .600)), V((-.12, -.24, .770 + .03 * sw)), e - ax * .10, e - ax * .03, e]


def kabel(sw=0., santai=0.):
    return tubegeo(jalur(sw, santai), lambda t: .0088, lambda t: .0088, lambda p: V((.2, .3, 1)), 130, 10)[0]


gz(keyed("KIPAS_Kabel", kabel, tubegeo(jalur(), lambda t: .01, lambda t: .01, lambda p: V((.2, .3, 1)), 130, 10)[1], KABEL, {"swipe": dict(sw=1.), "kabel_santai": dict(santai=1.)}), lambda c: {"tiang1": 1.})


def mcolok(**p):
    T_, ax = colokan(**p)
    M = ax.to_track_quat("Z", "Y").to_matrix().to_4x4()
    M.translation = T_
    return M


g = [lathe("c", [(-.088, .0001), (-.086, .011), (-.070, .014), (-.062, .024), (-.034, .027), (-.026, .024), (-.025, .0001)], (0, 0, 1), (0, 0, 0), KABEL, 32), ringcurve("c", [V((.0272 * math.cos(a), .0272 * math.sin(a), -.040)) for a in [TAU * j / 32 for j in range(32)]], .0028, MERAH, k=8)]
g += [lathe("c", [(-.026, .0052), (-.004, .0052), (0, .0030), (.0005, .0001)], (0, 0, 1), (x, 0, 0), KUN, 14) for x in (-.0105, .0105)]
ck = join("KIPAS_Colokan", g)
M0 = mcolok()
for v in ck.data.vertices:
    v.co = M0 @ v.co
for pr, kw in (("swipe", dict(sw=1.)), ("kabel_santai", dict(santai=1.))):
    M1 = mcolok(**kw) @ M0.inverted()
    morph(ck, pr, lambda p, M1=M1: M1 @ p)
rigid(ck, "tiang1")


# ================================================================ masuk angin: koyo, kerokan, syal sarung
def muncul(o, pusat, b):
    """Objek mengembang dari nol saat masuk_angin naik."""
    objek_driven(o, V(pusat), "scale", SAKIT, (.001, .999), [0, 1, 2])
    (gz if callable(b) else rigid)(o, b)


def koyo(n, f, w, h, b, pusat):
    """Plester koyo: f(u, v, off) memetakan -1..1 ke permukaan."""
    vs = []
    for i in range(11):
        for j in range(11):
            u_, v = i / 5 - 1, j / 5 - 1
            q = max(0, (abs(u_) ** 6 + abs(v) ** 6) ** (1 / 6))
            s_ = 1 if q <= 1 else 1 / q
            vs.append(f(u_ * s_ * w, v * s_ * h, .0035 if q < .95 else .001))
    o = mesh(n, vs, grid(10, 10), KOYO)
    normals(o)
    mod(o, "SOLIDIFY", thickness=.003, offset=0)
    muncul(o, pusat, b)


cs, sn = math.cos(.35), math.sin(.35)
koyo("KIPAS_Koyo_Dahi", lambda u, v, o: F(.004 + u * cs - v * sn, .106 + u * sn + v * cs, o + .001), .022, .013, "head", F(.004, .106))
koyo("KIPAS_Koyo_Pipi", lambda u, v, o: F(.098 + u * cs + v * sn, -.052 - u * sn + v * cs, o + .001), .019, .016, "head", F(.098, -.052))


def punggung(x, z, off):
    """Permukaan belakang rumah motor."""
    r = math.hypot(x, z)
    R_, Y = [(.094, .110), (.086, .165), (.064, .205), (.034, .225), (0, .230)], .110
    for (r1, y1), (r2, y2) in zip(R_, R_[1:]):
        if r1 >= r >= r2:
            Y = y1 + (y2 - y1) * (r1 - r) / (r1 - r2)
    return C + V((x, Y + off, z))


g = [tube("k", [punggung(k * (.008 + .050 * t), .052 - .024 * i - .020 * t, .001) for t in (0, .33, .66, 1)], lambda t: .0052 * max(.1, math.sin(math.pi * min(1, .15 + .75 * t))), KEROK, 16, 8) for i in range(5) for _, k in SIDES]
g.append(tube("k", [punggung(0, z, .001) for z in (.066, .03, -.01, -.06)], .0042, KEROK, 20, 8))
muncul(join("KIPAS_Kerokan", g), C + V((0, .20, 0)), "head")

# syal sarung melilit tiang di bawah kepala
vs, uvs = [], []
for i in range(161):
    t = i / 160
    a = TAU * 2.2 * t - 1.2
    c = V((0, .032, .735 + .075 * t + .006 * math.sin(a * 2)))
    r_ = .058 + .008 * math.sin(t * 9)
    for j in range(17):
        b = TAU * j / 16
        vs.append(c + V((math.cos(a), math.sin(a), 0)) * (r_ + .020 * math.cos(b) + .003 * math.sin(b * 3 + t * 30)) + V((0, 0, .036 * math.sin(b))))
        uvs.append((t * 22, j / 16 * 3))
o1 = mesh("s", vs, grid(160, 16), SYAL)
set_uv(o1, uvs)
ob = [o1]
for k, L, x0 in ((1, .26, .030), (-1, .20, -.016)):
    vs, uvs = [], []
    for i in range(31):
        t = i / 30
        for j in range(13):
            u_ = j / 6 - 1
            vs.append(V((x0 + k * .030 * t + u_ * (.030 + .010 * t), -.048 - .022 * math.sin(math.pi * min(1, t * 1.4)) + .006 * math.sin(u_ * 5 + t * 6), .765 - L * t)))
            uvs.append((u_ * 2, t * L * 34))
    e = mesh("s", vs, grid(30, 12), SYAL)
    set_uv(e, uvs)
    ob.append(e)
for o in ob:
    normals(o)
sy = join("KIPAS_Syal", ob)
mod(sy, "SOLIDIFY", thickness=.006, offset=0)
muncul(sy, (0, .03, .76), tiangw)

# embusan angin di depan sangkar
vs, fs, al, uvs = [], [], [], []
for c in range(7):
    of = len(vs)
    an = TAU * c / 7 + .3
    e = V((math.cos(an), 0, math.sin(an)))
    n_ = V((-math.sin(an), 0, math.cos(an)))
    for i in range(25):
        t = i / 24
        cc = C + e * (.17 + .12 * t) + V((0, -.13 - 1.05 * t, 0))
        for j in range(7):
            u_ = j / 3 - 1
            vs.append(cc + (n_ * math.cos(t * 1.5) + e * math.sin(t * 1.5)) * u_ * (.035 + .075 * t))
            al.append(math.cos(u_ * math.pi / 2) ** 2 * math.sin(math.pi * min(1, .06 + t * .94)) ** .8)
            uvs.append((u_ * .35 + c * 2.7, t * .9))
    fs += grid(24, 6, of)
o = mesh("KIPAS_Angin", vs, fs, ANGIN)
float_attr(o, "a", al)
set_uv(o, uvs)
o.visible_shadow = False
rigid(o, "head")

# ================================================================ pose
store("POSE_Depan")
clear()
rot("tiang2", x=12, y=7)                # lemas, kepala terkulai; tiang1 selalu tegak (HP & kabel ikut tiang1)
rot("head", x=16, y=9)
store("POSE_Masuk_Angin")
clear()
rot("tiang2", x=-5)
rot("head", z=-34, x=-9)                # tersentak melihat layar
store("POSE_Kaget")
clear()
rot("tiang2", x=5, y=-3)                # membungkuk ke layar, default
rot("head", z=-38, x=4, y=-4)
store("POSE_Scroll")
finish("CHR_Kipas.blend")
