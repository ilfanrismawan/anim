"""Kunti Baddie (kuntilanak) -> assets/kunti_baddie/CHR_Kunti_Baddie.blend

blender -b --factory-startup -P scripts/build_kunti_baddie.py
Meter, Z atas, wajah ke -Y. Semua kontrol ada di custom property KUNTI_Root (daftar di docs/KUNTI_BADDIE_DESIGN.md).
Jalankan paint_kunti_textures.py dulu kalau bentuk mata/bibir di kunti_face.py berubah."""
import sys
import random
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils.bvhtree import BVHTree
import char_lib as LB
from kunti_face import eye, brow, lip, LIP_Z

LB.setup("CHR_Kunti_Baddie", "KUNTI_Root", "kunti_baddie", dict(
    blink=(.42, 0., "kelopak: 0 melotot, 1 tertutup"), mouth_open=(0., 0., "mulut terbuka"),
    creepy_smile=(0., 0., "senyum lebar 'hihihi'"), eye_glow=(0., 0., "softlens merah menyala"),
    brow_angry=(0., 0., "alis menukik"), hair_cover=(0., 0., "rambut depan jatuh menutupi wajah"),
    hair_sway=(0., -1., "rambut terayun"), hair_float=(0., 0., "rambut melayang"), skirt_sway=(0., -1., "gaun terayun"),
    look_x=(0., -1., "lirikan"), look_y=(0., -1., "lirikan"), levitate=(0., 0., "melayang 0..45 cm")))
from char_lib import *

H = V((0, 0, 1.50))                    # pusat kepala
SIDES = (("L", 1), ("R", -1))
TAU = 2 * math.pi

# ================================================================ material
SKIN = mat("MAT_Kunti_Skin", (228, 214, 216), .56, sss=.14, bump=.03)
FACE = mat("MAT_Kunti_FaceMakeup", (228, 214, 216), .40, sss=.10, bump=.02)
HAIR = mat("MAT_Kunti_Hair", (10, 9, 12), .32, bump=0, coat=.4)
STREAK = mat("MAT_Kunti_MoneyPiece", (226, 224, 230), .34, bump=0, coat=.35)
GOWN = mat("MAT_Kunti_Gown", (238, 234, 230), .74, sss=.06, bump=.09, scale=70)
CHIF = mat("MAT_Kunti_Chiffon", (244, 242, 240), .80, sss=.18, bump=.05, scale=90)
SATIN = mat("MAT_Kunti_CorsetSatin", (236, 230, 222), .26, sss=.04, bump=.04, scale=40, coat=.5)
BLACK = mat("MAT_Kunti_BlackRibbon", (16, 14, 18), .34, bump=.06, coat=.4)
SILV = mat("MAT_Kunti_Silver", (216, 216, 226), .18, metal=1, bump=0)
PEARL = mat("MAT_Kunti_Pearl", (240, 234, 228), .14, sss=.2, bump=0, coat=1)
NAIL = mat("MAT_Kunti_Nail", (10, 8, 12), .08, bump=0, coat=1)
LIPM = mat("MAT_Kunti_LipGloss", (170, 94, 100), .10, bump=0, coat=1, sss=.06)
LINER = mat("MAT_Kunti_LipLiner", (118, 58, 64), .30, bump=0, coat=.6)
LASH = mat("MAT_Kunti_Lash", (6, 5, 7), .5, bump=0)
BROW = mat("MAT_Kunti_Brow", (30, 22, 22), .7, bump=.05, scale=200)
LID = mat("MAT_Kunti_LidShadow", (112, 76, 72), .42, bump=0, coat=.2)
NAVSH = mat("MAT_Kunti_NavelShade", (96, 66, 74), .7, bump=0)
MOUTH = mat("MAT_Kunti_MouthVoid", (12, 3, 6), .8, bump=0)
TEETH = mat("MAT_Kunti_Teeth", (228, 222, 210), .3, bump=0, coat=.5)
CATCH = mat("MAT_Kunti_Catchlight", (255, 255, 255), .2, bump=0, emit=1.6)
PETAL = mat("MAT_Melati_Petal", (250, 248, 238), .6, sss=.2, bump=.03)
CORE = mat("MAT_Melati_Core", (236, 196, 70), .6)

_t, _ = img_node(FACE, "kunti_face.png")
FACE.node_tree.links.new(_t.outputs[0], FACE.node_tree.nodes["Principled BSDF"].inputs["Base Color"])


def gown_dirt(m, lo_col):
    """Ujung bawah kusam dari atribut 'dirt'."""
    nt = m.node_tree
    N, L = nt.nodes.new, nt.links.new
    at, nz, tc, a, s, r = N("ShaderNodeAttribute"), N("ShaderNodeTexNoise"), N("ShaderNodeTexCoord"), N("ShaderNodeMath"), N("ShaderNodeMath"), N("ShaderNodeValToRGB")
    at.attribute_name = "dirt"
    nz.inputs["Scale"].default_value = 12
    nz.inputs["Detail"].default_value = 8
    L(tc.outputs["Object"], nz.inputs["Vector"])
    a.operation = "MULTIPLY_ADD"
    L(nz.outputs[0], a.inputs[0])
    a.inputs[1].default_value = 1.3
    a.inputs[2].default_value = -.65
    L(a.outputs[0], s.inputs[0])
    L(at.outputs["Fac"], s.inputs[1])
    e = r.color_ramp.elements
    e[0].position, e[0].color = .12, m.diffuse_color
    e[1].position, e[1].color = 1, srgb(lo_col)
    e.new(.5).color = srgb((176, 168, 170))
    L(s.outputs[0], r.inputs[0])
    L(r.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])


gown_dirt(GOWN, (92, 86, 92))


def softlens():
    m = mat("MAT_Kunti_Softlens", (232, 224, 228), .08, bump=0, coat=1)
    t, u = img_node(m, "kunti_softlens.png")
    nt = m.node_tree
    mp = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(u.outputs[0], mp.inputs[0])
    nt.links.new(mp.outputs[0], t.inputs[0])
    pb = nt.nodes["Principled BSDF"].inputs
    nt.links.new(t.outputs[0], pb["Base Color"])
    sp, sub, mx = nt.nodes.new("ShaderNodeSeparateColor"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMix")
    nt.links.new(t.outputs[0], sp.inputs[0])
    sub.operation = "DIVIDE"
    nt.links.new(sp.outputs[1], sub.inputs[0])
    nt.links.new(sp.outputs[0], sub.inputs[1])          # G/R: iris merah ~0, sklera & urat ~0.5..1
    ma = nt.nodes.new("ShaderNodeMath")
    ma.operation = "MULTIPLY_ADD"
    ma.use_clamp = True
    ma.inputs[1].default_value = -2.5
    ma.inputs[2].default_value = 1.
    nt.links.new(sub.outputs[0], ma.inputs[0])
    sub = ma
    mx.data_type = "RGBA"
    mx.inputs[6].default_value = (0, 0, 0, 1)
    mx.inputs[7].default_value = (1., .03, .04, 1)
    nt.links.new(sub.outputs[0], mx.inputs[0])
    nt.links.new(mx.outputs[2], pb["Emission Color"])
    pb["Emission Strength"].default_value = .4
    drive(pb["Emission Strength"], "default_value", "eye_glow", (.4, 1.6))
    drive(mp.inputs["Location"], "default_value", "look_x", (0, -.17), 0)
    drive(mp.inputs["Location"], "default_value", "look_y", (-.030, -.10), 1)
    return m


EYEM = softlens()

# ================================================================ rig
J = dict(S=V((.152, .005, 1.19)), E=V((.205, .02, .955)), W=V((.232, -.01, .735)), T=V((.24, -.02, .645)))
RIG = new_rig("KUNTI_Rig")

bone("pelvis", (0, 0, .74), (0, 0, .86))
bone("spine", (0, 0, .86), (0, 0, 1.02), "pelvis")
bone("chest", (0, 0, 1.02), (0, 0, 1.235), "spine")
bone("neck", (0, 0, 1.235), (0, 0, 1.33), "chest")
bone("head", (0, 0, 1.33), (0, 0, 1.70), "neck")
FINGER = {}
for s, k in SIDES:
    bone("upperarm." + s, mir(J["S"], k), mir(J["E"], k), "chest")
    bone("forearm." + s, mir(J["E"], k), mir(J["W"], k), "upperarm." + s)
    bone("hand." + s, mir(J["W"], k), mir(J["T"], k), "forearm." + s)
    for i, (dy, L) in enumerate(((-.030, .062), (-.010, .072), (.010, .066), (.028, .052))):
        a = V((.241, -.02 + dy, .655))
        m = a + V((.003, dy * .12, -L * .52))
        e = a + V((.001, dy * .2, -L))
        nm = f"f{i + 1}"
        bone(f"{nm}a.{s}", mir(a, k), mir(m, k), "hand." + s)
        bone(f"{nm}b.{s}", mir(m, k), mir(e, k), f"{nm}a.{s}")
        FINGER[nm + s] = (mir(a, k), mir(m, k), mir(e, k), .0092 - .0006 * i)
    a = V((.232, -.045, .70))
    m = a + V((-.004, -.022, -.024))
    e = m + V((-.003, -.010, -.028))
    bone("tha." + s, mir(a, k), mir(m, k), "hand." + s)
    bone("thb." + s, mir(m, k), mir(e, k), "tha." + s)
    FINGER["th" + s] = (mir(a, k), mir(m, k), mir(e, k), .0106)
    bone("leg." + s, (.062 * k, 0, .72), (.066 * k, 0, .12), "pelvis")   # tanpa kaki terlihat; tulang dipertahankan untuk gaun
end_rig()
drive(RIG, "location", "levitate", (0, .45), 2)

# ================================================================ kepala & wajah


def headpt(d):
    x, y, z = d
    p = V((.160 * x, .158 * y, .196 * z))
    t = max(0, -z)
    p.x *= 1 - .42 * t ** 1.6
    p.y *= 1 - .10 * t ** 2
    if y < 0:
        g = lambda cx, cz, sx, sz: math.exp(-((p.x - cx) / sx) ** 2 - ((p.z - cz) / sz) ** 2)
        two = lambda cx, *r: g(cx, *r) + g(-cx, *r)
        dy = -.018 * g(0, -.050, .0115, .013) - .008 * g(0, -.018, .009, .035) - .006 * two(.0115, -.056, .007, .007)   # hidung kecil
        dy += .008 * two(.068, 0, .036, .024) - .008 * two(.104, -.036, .028, .016) + .003 * two(.086, -.094, .026, .022) - .004 * two(.080, -.050, .024, .018)  # rongga mata, tulang pipi tinggi, apel pipi
        dy += -.008 * g(0, -.176, .024, .020) - .007 * g(0, LIP_Z, .045, .02) - .004 * g(0, .058, .1, .018)
        p.y += dy * min(1, -y * 2.5)
    return p + H


ns, nr = 200, 140
vs = [headpt((math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a)))
      for a in [math.pi * i / nr for i in range(nr + 1)] for b in [TAU * j / ns for j in range(ns)]]
fs = wrap(nr, ns)
HEAD = mesh("KUNT_Head", vs, fs, [FACE, SKIN])
BV = BVHTree.FromPolygons(vs, fs)
uv = HEAD.data.uv_layers.new(name="UVMap")
for p in HEAD.data.polygons:
    if p.center.y > .02:
        p.material_index = 1
    for l in p.loop_indices:
        c = HEAD.data.vertices[HEAD.data.loops[l].vertex_index].co - H
        uv.data[l].uv = (c.x / .44 + .5, c.z / .44 + .5)
weld(HEAD)
rigid(HEAD, "head")


def F(x, z, off=0):
    """Titik di permukaan wajah dari koordinat depan (x, z)."""
    h, n, _, _ = BV.ray_cast(V((x, -1, H.z + z)), V((0, 1, 0)))
    if h is None:
        h, n, _, _ = BV.find_nearest(V((x, -.1, H.z + z)))
    if n.y > 0:
        n = -n
    return h + n * off


NU, NV = 36, 12
NL = 28
for s, k in SIDES:
    vs, uvs = [], []
    for i in range(NU + 1):
        x, zu, zl = eye(i / NU)
        for j in range(NV + 1):
            z = zl + (zu - zl) * j / NV
            d = max(0, math.sin(math.pi * i / NU) * math.sin(math.pi * j / NV))
            vs.append(F(k * x, z, .0012 + .0088 * d ** .6))
            uvs.append(((k * x - k * .068) / .10 + .5, (z - .006) / .10 + .5))
    o = mesh("KUNT_Eye_" + s, vs, grid(NU, NV), EYEM)
    u = o.data.uv_layers.new(name="UVMap")
    for l in o.data.loops:
        u.data[l.index].uv = uvs[l.vertex_index]
    rigid(o, "head")

    def lidz(t, blink):
        x, zu, zl = eye(t)
        return x, zu, zl, zu + (zl - zu) * (.02 + .98 * blink)

    def dome(t, z, zu, zl):
        q = max(0, min(1, (z - zl) / max(1e-5, zu - zl)))
        return max(0, math.sin(math.pi * t) * math.sin(math.pi * q)) ** .6

    def lid(blink=0., k=k):
        vs = []
        for i in range(NU + 1):
            t = i / NU
            x, zu, zl, low = lidz(t, blink)
            for j in range(9):
                z = zu + .0035 + (low - zu - .0035) * j / 8
                vs.append(F(k * x, z, .0030 + .0098 * dome(t, z, zu, zl) + .0012 * j / 8))
        return vs

    def lash(blink=0., k=k):
        vs = []
        for i in range(NL):
            t = .06 + .94 * i / (NL - 1)
            x, zu, zl, z = lidz(t, blink)
            L = (.012 + .027 * t ** 1.2) * (1.25, .78, 1.0)[i % 3]
            b = F(k * x, z, .0045 + .0098 * dome(t, z, zu, zl))
            lift = 1 - 1.5 * blink
            for q in range(6):
                f = q / 5
                w = .0021 * (1 - f) ** .7 + .00012
                c = b + V((k * L * f * (.10 + .80 * t), -L * .62 * math.sin(f * 1.5), L * lift * f ** 1.6 * .80))
                vs += [c + V((-w, 0, 0)), c + V((0, -w * .6, w * .5)), c + V((w, 0, 0)), c + V((0, w * .6, -w * .5))]
        return vs

    def browv(brow_angry=0., k=k):
        vs = []
        for i in range(31):
            t = i / 30
            x, z, w = brow(t)
            z += brow_angry * (-.018 * (1 - t) + .008 * t)
            vs += [F(k * x, z + w * math.cos(a), .0012 + .0030 * math.sin(a) * min(1, w / .004)) for a in [TAU * j / 8 for j in range(8)]]
        return vs

    o = keyed("KUNT_Lid_" + s, lid, grid(NU, 8), LID, {"blink": dict(blink=1.)})
    mod(o, "SOLIDIFY", thickness=.0016, offset=0)
    rigid(o, "head")
    rigid(keyed("KUNT_Lash_" + s, lash, [f for i in range(NL) for f in wrap(5, 4, i * 24)], LASH, {"blink": dict(blink=1.)}), "head")
    rigid(keyed("KUNT_Brow_" + s, browv, wrap(30, 8), BROW, {"brow_angry": dict(brow_angry=1.)}), "head")
    rigid(ellip("KUNT_Catchlight_" + s, F(k * .068 - .006, .0150, .0118), (.0021, .0008, .0024), CATCH, seg=12), "head")
    rigid(ellip("KUNT_Ear_" + s, H + V((k * .157, .008, -.012)), (.018, .026, .038), SKIN), "head")
    # anting mutiara jatuh
    top = H + V((k * .170, -.004, -.050))
    rigid(join("KUNT_PearlDrop_" + s, [ellip("p", top, (.0055,) * 3, SILV, seg=12),
                                        tube("p", [top, top + V((0, 0, -.030)), top + V((0, 0, -.060))], .0012, SILV, 12, 6),
                                        ellip("p", top + V((0, 0, -.074)), (.0125, .0125, .0150), PEARL, seg=20)]), "head")

N = 40


def lips(mouth_open=0., creepy_smile=0.):
    vs = []
    for top in (1, 0):
        for i in range(N + 1):
            s = (i / N * 2 - 1) * .995
            x, a, b, c, d = lip(s, creepy_smile, mouth_open)
            hi, lo = (a, b) if top else (c, d)
            puff = .0120 * (1 - abs(s) ** 3) + .0012
            vs += [F(x, hi + (lo - hi) * j / 8, puff * max(0, math.sin(math.pi * j / 8)) ** .7 + .0006) for j in range(9)]
    return vs


def cav(mouth_open=0., creepy_smile=0.):
    vs = []
    for i in range(N + 1):
        x, a, b, c, d = lip((i / N * 2 - 1) * .99, creepy_smile, mouth_open)
        vs += [F(x, b + .0015 + (c - b - .003) * j / 4, .0014) for j in range(5)]
    return vs


def teeth(mouth_open=0., creepy_smile=0.):
    vs = []
    for i in range(12):
        for e in range(5):
            x, a, b, c, d = lip(((i + .06 + .88 * e / 4) / 12 * 2 - 1) * .86, creepy_smile, mouth_open)
            h = min(.013, max(0, (b - c) * .8)) * (1.35 if i in (3, 8) else 1)        # taring kecil
            vs += [F(x, b + .001 - h * j / 3 * (1 - .06 * abs(e - 2)), .0022 + .0012 * math.sin(math.pi * e / 4)) for j in range(4)]
    return vs


MK = {"mouth_open": dict(mouth_open=1.), "creepy_smile": dict(creepy_smile=1.)}
rigid(keyed("KUNT_Lips", lips, grid(N, 8) + grid(N, 8, (N + 1) * 9), [LIPM, LINER], MK, fm=[int(j == 0) for i in range(N) for j in range(8)] + [int(j == 7) for i in range(N) for j in range(8)]), "head")
rigid(keyed("KUNT_MouthVoid", cav, grid(N, 4), MOUTH, MK), "head")
rigid(keyed("KUNT_Teeth", teeth, [f for i in range(12) for f in grid(4, 3, i * 20)], TEETH, MK), "head")
skin(tube("KUNT_Neck", [(0, .012, 1.17), (0, .010, 1.25), (0, .006, 1.33), (0, .004, 1.40)], lambda t: .044 - .004 * math.sin(math.pi * t), SKIN), ["chest", "neck", "head"], 3)

# ================================================================ gaun panjang (menutup kaki: kunti melayang)
BODY = [(1.262, .047, .046, .010), (1.235, .070, .056, .008), (1.205, .118, .072, .004), (1.16, .138, .086, 0), (1.10, .132, .094, -.004),
        (1.03, .114, .086, 0), (.95, .090, .076, .002), (.90, .088, .074, .002), (.83, .110, .092, .004), (.76, .130, .108, .006), (.66, .136, .114, .008),
        (.52, .140, .124, .012), (.42, .150, .136, .016), (.30, .182, .168, .030), (.18, .228, .214, .055), (.07, .282, .272, .090)]


def bodypt(z, a, off=0):
    p = prof(BODY, z)
    return V(((p.x + off) * math.cos(a), (p.y + off) * math.sin(a) + p.z, z))


def front(x, z, off):
    e = prof(BODY, z)
    return V((x, e.z - (e.y + off) * math.sqrt(max(0, 1 - (x / (e.x + off)) ** 2)), z))


rnd = random.Random(7)
na = 160
jag = [rnd.random() for _ in range(na)]


def ring_rows(z0, z1, nz, off_fn, hem):
    vs = []
    for i in range(nz + 1):
        z = z0 - (z0 - z1) * i / nz
        for j in range(na + 1):
            a = -math.pi / 2 + TAU * j / na
            p = bodypt(z, a, off_fn(z, a))
            if hem and i > nz - 12:                           # ujung compang-camping panjang
                p.z += .13 * ((i - nz + 12) / 12) * jag[j % na] ** 2 * (1 if j % 4 else .15)
            vs.append(p)
    return vs


# atasan crop: badan atas sampai bawah dada (kerah tegak tetap)
TOP = mesh("KUNT_CropTop", ring_rows(1.262, 1.030, 30, lambda z, a: 0, False), grid(30, na), GOWN)
weld(TOP)
normals(TOP)
mod(TOP, "SOLIDIFY", thickness=.006, offset=1)
gz(TOP, spinew)

# perut terlihat di antara crop top dan rok, pusar kelihatan (+ tindik pusar mutiara)
NAVEL = .936


def belly_off(z, x):
    u, v = x / .0056, (z - NAVEL + .0010) / .0086
    r2 = u * u + v * v
    dent = .0080 * max(0, 1 - r2) ** .45                                        # lubang pusar
    hood = .0024 * math.exp(-(x / .0064) ** 2 - ((z - NAVEL - .0082) / .0034) ** 2)   # lipatan atas pusar
    groove = .0009 * math.exp(-(x / .0034) ** 2) * sm(NAVEL + .010, NAVEL + .030, z) * (1 - sm(.995, 1.035, z))   # garis tengah perut
    return .001 - dent + hood - groove


nz, nb = 130, 480
vs = []
for i in range(nz + 1):
    z = 1.060 - (1.060 - .885) * i / nz
    for j in range(nb + 1):
        a = math.pi / 2 + TAU * j / nb                    # sambungan di belakang, pusar di depan tanpa jahitan
        q = bodypt(z, a, .001)
        vs.append(bodypt(z, a, belly_off(z, q.x) if q.y < 0 else .001))
MID = mesh("KUNT_Midriff", vs, grid(nz, nb), SKIN)
weld(MID)
normals(MID)
gz(MID, spinew)
pc = []
pc.append(ellip("n", front(0, NAVEL + .0118, .0016), (.0027,) * 3, SILV, seg=12))         # bola atas
pc.append(tube("n", [front(0, NAVEL + .0102, .0010), front(0, NAVEL + .002, -.003), front(0, NAVEL - .0092, .0004)], .0009, SILV, 8, 6))
pc.append(ellip("n", front(0, NAVEL - .0102, .0026), (.0031,) * 3, SILV, seg=12))         # bola bawah di bibir bawah pusar
pc.append(tube("n", [front(0, NAVEL - .0125, .0032), front(0, NAVEL - .0160, .0036)], .0007, SILV, 8, 6))
pc.append(ellip("n", front(0, NAVEL - .0192, .0044), (.0034, .0034, .0040), PEARL, seg=16))   # mutiara jatuh
gz(join("KUNT_NavelPiercing", pc), spinew)
gz(ellip("KUNT_NavelShade", front(0, NAVEL + .0004, -.0068), (.0040, .0012, .0068), NAVSH, seg=16), spinew)   # bayangan dalam pusar

# rok high-waist panjang (menutup kaki: kunti melayang)
nz = 80
G = mesh("KUNT_Skirt", ring_rows(.902, .06, nz, lambda z, a: (1 - sm(.06, .55, z)) * (.020 * math.sin(a * 9) + .010 * math.sin(a * 21 + 1)), True), grid(nz, na), GOWN)
weld(G)
normals(G)
at = G.data.attributes.new("dirt", "FLOAT", "POINT")
for v in G.data.vertices:
    at.data[v.index].value = .70 * (1 - sm(.06, .40, v.co.z)) + .02
G.shape_key_add(name="Basis")
sk = G.shape_key_add(name="skirt_sway", from_mix=False)
for v in sk.data:
    low = 1 - sm(.06, .55, v.co.z)
    v.co = v.co + V((.065 * low ** 1.3, .018 * low, .015 * low))
sk.slider_min = -1
drive(sk, "value", "skirt_sway")
mod(G, "SOLIDIFY", thickness=.006, offset=1)
gz(G, spinew)
gz(ringcurve("KUNT_Waistband", [bodypt(.898, TAU * i / 96, .012) for i in range(96)], .0085, BLACK), spinew)
gz(ringcurve("KUNT_CropHem", [bodypt(1.036 - .022 * max(0, -math.sin(TAU * i / 120)) ** 8, TAU * i / 120, .022) for i in range(120)], .0042, BLACK), spinew)

# kerah tegak renda tipis
rigid(ringcurve("KUNT_Collar", [V((.052 * math.cos(a), .010 + .050 * math.sin(a), 1.262 + .004 * math.sin(a))) for a in [TAU * i / 60 for i in range(60)]], .007, CHIF), "neck")

# ================================================================ bustier satin crop
nz, na = 30, 120
vs = []
for i in range(nz + 1):
    f = i / nz
    for j in range(na):
        a = TAU * j / na
        fr = max(0, -math.sin(a))
        ztop = 1.150 - .028 * fr ** 6 - .035 * (1 - fr) ** 2
        zbot = 1.036 - .022 * fr ** 8
        z = ztop + (zbot - ztop) * f
        vs.append(bodypt(z, a, .0135))
CO = mesh("KUNT_Corset", vs, wrap(nz, na), SATIN)
normals(CO)
mod(CO, "SOLIDIFY", thickness=.007, offset=1)
mod(CO, "BEVEL", width=.002, segments=2)
gz(CO, spinew)
bon = []
for a in (-1.15, -.62, .62, 1.15, 2.1, 2.6, 3.68, 4.18):
    ang = -math.pi / 2 + a
    bon.append(tube("b", [bodypt(z, ang, .021) for z in (1.13, 1.09, 1.045)], .0024, PEARL, 16, 8))
gz(join("KUNT_CorsetBoning", bon), spinew)
bk = []
for i in range(4):
    z = 1.122 - .026 * i
    for k in (1, -1):
        bk.append(ringcurve("k", [front(k * .015, z, .022) + V((math.cos(a) * .0050, 0, math.sin(a) * .0050)) for a in [TAU * q / 16 for q in range(16)]], .0018, SILV))
        if i < 3:
            bk.append(tube("k", [front(k * .015, z, .024), front(0, z - .013, .026), front(-k * .015, z - .026, .024)], .0021, BLACK, 8, 8))
bk.append(tube("k", [front(0, 1.044, .026), front(-.010, 1.03, .030), front(-.016, .998, .026), front(-.014, .975, .022)], .0024, BLACK, 16, 8))   # tali pita menjuntai di atas perut
bk.append(tube("k", [front(0, 1.044, .026), front(.012, 1.03, .030), front(.020, 1.0, .026), front(.024, .982, .022)], .0024, BLACK, 16, 8))
gz(join("KUNT_CorsetLacing", bk), spinew)


def pearls(n, P, r, step, b, m=PEARL):
    P = [V(p) for p in P]
    L = sum((cr(P, (i + 1) / 80) - cr(P, i / 80)).length for i in range(80))
    c = max(2, int(L / step))
    rigid(join(n, [ellip("p", cr(P, (i + .5) / c), (r,) * 3, m, seg=12) for i in range(c)]), b)


for i, (d, r) in enumerate(((.060, .0052), (.105, .0062))):
    pearls(f"KUNT_HipPearls_{i + 1}", [front(-.105, .835, .020), front(-.070, .830 - d * .75, .024), front(0, .830 - d, .028), front(.070, .830 - d * .75, .024), front(.105, .835, .020)], r, r * 2.15, "pelvis")
# (rantai perut lama dibuang: diganti tindik pusar)
# pearls("KUNT_BellyPearls", [front(-.088, .985, .006), front(-.050, .962, .008), front(0, .952, .010), front(.050, .962, .008), front(.088, .985, .006)], .0034, .0074, "spine")
pearls("KUNT_PearlChoker", [V((.060 * math.cos(a), .010 + .058 * math.sin(a), 1.282)) for a in [TAU * i / 48 for i in range(49)]], .0060, .0122, "neck")
rigid(ellip("KUNT_ChokerCross", (0, -.056, 1.262), (.004, .004, .016), SILV, seg=12), "neck")
rigid(ellip("KUNT_ChokerCross2", (0, -.057, 1.266), (.011, .004, .0035), SILV, seg=12), "neck")

# ================================================================ lengan lonceng chiffon + tangan
for s, k in SIDES:
    Sh, El, Wr, Tp = (mir(J[x], k) for x in "SEWT")
    d = (Wr - El).normalized()
    P = [Sh + V((-k * .040, 0, .030)), Sh + V((k * .012, 0, -.002)), Sh.lerp(El, .5) + V((k * .008, 0, 0)), El, El.lerp(Wr, .55), Wr, Wr + d * .045]
    w = lambda t: .044 + .010 * math.sin(math.pi * min(1, t * 1.3)) + .040 * sm(.55, 1, t) ** 1.8
    v_, f_ = tubegeo(P, w, w, None, 80, 32)
    for i in range(81):                                  # tepi lonceng bergelombang lembut + sisi bawah menjuntai
        t = i / 80
        c, q = cr(P, t), sm(.62, 1, t)
        for j in range(32):
            v = v_[i * 32 + j]
            r = v - c
            v_[i * 32 + j] = c + r * (1 + .16 * q * math.sin(j * TAU * 7 / 32)) + d * (.030 * q * max(0, -r.normalized().z))
    sl = mesh("KUNT_Sleeve_" + s, v_, f_[:-1], CHIF)              # ujung lonceng terbuka
    normals(sl)
    mod(sl, "SOLIDIFY", thickness=.004, offset=1)
    skin(sl, ["chest", "upperarm." + s, "forearm." + s], 6)
    rigid(ringcurve("KUNT_SleeveHem_" + s, [cr(P, 1) + (V((math.cos(a), math.sin(a), 0)) - d * V((math.cos(a), math.sin(a), 0)).dot(d)).normalized() * (w(1) + .003)
                                            for a in [TAU * i / 48 for i in range(48)]], .0030, PEARL), "forearm." + s)

    # tangan kurus + kuku stiletto hitam panjang
    parts = [ellip("h", Wr.lerp(Tp, .50) + V((0, -.002, 0)), (.0155, .038, .046), SKIN), tube("h", [El.lerp(Wr, .6), Wr, Wr.lerp(Tp, .4)], .025, SKIN, 16)]
    nails = []
    for f in ("f1", "f2", "f3", "f4", "th"):
        a, m, e, r = FINGER[f + s]
        parts.append(tube("h", [a.lerp(Wr, .33), a, m, e], lambda t, r=r: r * (1.05 - .30 * t), SKIN, 22, 12))
        parts.append(ellip("h", e, (r * .8,) * 3, SKIN, seg=14))
        dd = (e - m).normalized()
        u = V((k, 0, 0)) if f != "th" else V((k * .5, -.85, 0))
        Pn = [e - dd * .011 + u * r * .55, e + u * r * .62 + dd * .006, e + dd * .032 + u * r * .40, e + dd * .066 + u * r * .05]
        nails.append((("thb." if f == "th" else f + "b.") + s, tube("n", Pn, lambda t, r=r: max(.0008, r * .78 * (1 - t ** 1.6)), NAIL, 20, 12, out=lambda p, u=u: u, th=lambda t: .0022 * (1 - t * .6))))
    hd = join("KUNT_Hand_" + s, parts)
    mod(hd, "REMESH", True, mode="VOXEL", voxel_size=.0025)
    mod(hd, "SMOOTH", True, factor=.5, iterations=6)
    for p in hd.data.polygons:
        p.use_smooth = True
    skin(hd, ["forearm." + s, "hand." + s] + [f + x + s for f in ("f1", "f2", "f3", "f4", "th") for x in ("a.", "b.")], 7)
    for i, (bn, nl) in enumerate(nails):
        nl.name = f"KUNT_Nail{i + 1}_{s}"
        rigid(nl, bn)
    # cincin perak di jari tengah & telunjuk
    for f in ("f1", "f2"):
        a, m, e, r = FINGER[f + s]
        dd = (m - a).normalized()
        c = a.lerp(m, .45)
        x0 = V((1, 0, 0)) - dd * dd.x
        x0.normalize()
        y0 = dd.cross(x0)
        rigid(ringcurve(f"KUNT_Ring_{f}_{s}", [c + (x0 * math.cos(q) + y0 * math.sin(q)) * r * 1.12 for q in [TAU * i / 20 for i in range(20)]], .0017, SILV), f + "a." + s)


def melati(n, c, nrm, sc, b):
    q = V(nrm).normalized().to_track_quat("Z", "Y").to_matrix()
    ob = []
    for ly, (ln, ti) in enumerate(((1, .28), (.68, .75))):
        for i in range(6):
            a = TAU * (i + .5 * ly) / 6
            d = V((math.cos(a), math.sin(a), 0))
            M = Matrix((d * math.cos(ti) + V((0, 0, math.sin(ti))), V((-d.y, d.x, 0)), V((0, 0, math.cos(ti))) - d * math.sin(ti))).transposed()
            ob.append(ellip("p", V(c) + q @ (M @ V((sc * ln * .62, 0, 0))), (sc * ln * .55, sc * ln * .30, sc * .07), PETAL, rot=q @ M, seg=14))
    ob.append(ellip("p", V(c) + q @ V((0, 0, sc * .16)), (sc * .16,) * 3, CORE, seg=12))
    rigid(join(n, ob), b)


melati("KUNT_Melati_1", H + V((-.150, -.070, .078)), (-.75, -.65, .2), .038, "head")
melati("KUNT_Melati_2", H + V((-.166, -.026, .036)), (-.95, -.3, 0), .028, "head")
melati("KUNT_Melati_3", H + V((-.134, -.050, .124)), (-.6, -.5, .6), .023, "head")
melati("KUNT_Melati_Corset", front(.060, 1.13, .030), (.2, -1, .1), .022, "chest")

# ================================================================ rambut: hitam sangat panjang + money piece putih
HO = H + V((0, .012, .004))
hr = V((.173, .172, .208))


def sph(az, t):
    return V((math.sin(t) * math.sin(az), -math.sin(t) * math.cos(az), math.cos(t)))      # azimut 0 = depan (-Y)


def hairline(a):
    f = abs(math.atan2(math.sin(a), math.cos(a)))
    return .86 - .10 * math.exp(-(f / .10) ** 2) + .42 * sm(.45, 1.25, f) + .75 * sm(1.25, 2.0, f)


n1, n2 = 96, 60
vs = []
for i in range(n2 + 1):
    for j in range(n1):
        az = TAU * j / n1
        t = hairline(az) * i / n2
        d = sph(az, t)
        part = .0045 * math.exp(-(math.sin(t) * math.sin(az) / .035) ** 2) * (1 if math.cos(az) > -.2 else 0)
        st = .0016 * math.sin(az * 34) * math.sin(t)
        vs.append(HO + V((d.x * (hr.x + st), d.y * (hr.y + st), d.z * hr.z)) - d * part)
CAP = mesh("KUNT_HairCap", vs, wrap(n2, n1), HAIR)
weld(CAP)
normals(CAP)
mod(CAP, "SOLIDIFY", thickness=.010, offset=-1)
rigid(CAP, "head")


def outh(p):
    q = sm(1.20, 1.46, p.z)
    a = V((p.x, p.y, max(0, p.z - H.z) * .9)).normalized()
    b = V((p.x * 1.2, 1. if p.y > 0 else -1., 0)).normalized()
    return a * q + b * (1 - q)


def onhead(az, t, k=1.02):
    d = sph(az, t)
    return HO + V((d.x * hr.x * k, d.y * hr.y * k, d.z * hr.z * k))


LOCKS = []                              # (titik, lebar, sisi, jenis, putih, fase)
rr = random.Random(33)
for layer, (cnt, k0) in enumerate(((19, 1.005), (16, 1.05))):
    for i in range(cnt):
        u = (i + .5) / cnt if layer else i / (cnt - 1)
        az = math.pi * (.56 + .88 * u)
        xs, bkw = math.sin(az), -math.cos(az)
        Y = .126 + .014 * layer + .012 * bkw
        X = .150 * xs
        end = .16 + .10 * abs(xs) + rr.uniform(-.05, .05)          # sampai betis
        P = [onhead(az * .9 + math.pi * .1, .30, .93), onhead(az, .62, .965), onhead(az, 1.0, k0), onhead(az, 1.45, k0), onhead(az, 1.95, k0 + .02),
             V((X * .98, max(.075, Y * .95 * bkw + .045), 1.28)), V((X, Y + .012, 1.17)), V((X * 1.02, Y + .010, 1.02)), V((X * 1.08, Y + .006, .84)),
             V((X * 1.16, Y + .020, .64)), V((X * 1.26, Y + .040, .42)), V((X * 1.34, Y + .060, end))]
        LOCKS.append((P, (.026 - .004 * layer) * (1 + rr.uniform(-.12, .15)), 1 if xs >= 0 else -1, "back", 0, rr.random() * 6))
for k in (1, -1):                       # tirai depan membingkai wajah; helai pertama = money piece putih
    for q, (dx, w, white, L) in enumerate(((0, .0130, 1, .62), (.013, .0140, 0, .56), (.026, .0150, 0, .66))):
        P = [onhead(k * .12, .74 - .12 * q, .97), onhead(k * .62, .88 - .07 * q, 1.03), onhead(k * 1.02, 1.08, 1.045), V((k * (.160 + dx * .35), -.080 + dx * 1.3, 1.455)),
             V((k * (.158 + dx * .4), -.078 + dx, 1.36)), V((k * (.138 + dx), -.098 + dx * .5, 1.25)), V((k * (.112 + dx * 1.2), -.128 + dx * .5, 1.13)),
             V((k * (.110 + dx * 1.2), -.128 + dx * .3, .95)), V((k * (.118 + dx), -.124, .78)), V((k * (.124 + dx), -.120, L))]
        LOCKS.append((P, w, k, "front", white, q))


def hairverts(hair_cover=0., hair_sway=0., hair_float=0.):
    vs = []
    for P, w, side, kind, white, ph in LOCKS:
        Q = []
        for i, p in enumerate(P):
            p = p.copy()
            low = 1 - sm(.55, 1.34, p.z)
            if kind == "front" and i >= 3:
                c = hair_cover * sm(1.0, 1.25, p.z)            # helai turun menutup wajah
                tx = side * (.020 + .028 * ph)
                p.x += (tx - p.x) * c
                p.y += (-.200 - .006 * ph - p.y) * c * (1 - sm(1.60, 1.66, p.z))
            p.x += hair_sway * .16 * low ** 1.4
            p.y += abs(hair_sway) * .02 * low
            p.x += hair_float * side * low * (.18 + .06 * math.sin(ph))
            p.y += hair_float * low * (.18 if kind == "back" else -.06)
            p.z += hair_float * low * (.30 + .08 * math.sin(ph * 2))
            Q.append(p)
        f = lambda t, w=w: w * min(1, .35 + t * 3) * (1 - sm(.66, 1, t) * .93)
        vs += tubegeo(Q, f, lambda t, f=f: f(t) * .42 + .0006, outh, 56, 10)[0]
    return vs


fs, fm, of = [], [], 0
for L in LOCKS:
    v_, f_ = tubegeo(L[0], lambda t: .01, lambda t: .01, outh, 56, 10, of)
    of += len(v_)
    fs += f_
    fm += [L[4]] * len(f_)
HL = keyed("KUNT_HairLong", hairverts, fs, [HAIR, STREAK], {k: {k: 1.} for k in ("hair_cover", "hair_sway", "hair_float")}, fm=fm)
gz(HL, lambda c: {"head": sm(1.20, 1.36, c.z), "chest": 1 - sm(1.20, 1.36, c.z)})

# ================================================================ pose
exec((HERE / "kunti_poses.py").read_text(encoding="utf-8"))
finish("CHR_Kunti_Baddie.blend")
