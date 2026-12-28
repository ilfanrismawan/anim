"""Tokoh utama yang berubah jadi mie ayam -> assets/mie_ayam_tokoh/CHR_MieAyam.blend

blender -b --factory-startup -P scripts/build_mie_ayam.py
Meter, Z atas, wajah ke -Y. Semua kontrol ada di custom property MIE_Root."""
import sys
import random
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils.bvhtree import BVHTree
import char_lib as LB

LB.setup("CHR_MieAyam", "MIE_Root", "mie_ayam_tokoh", dict(
    blink=(.18, 0., "kelopak: 0 melotot, 1 tertutup"), mouth_open=(0., 0., "mulut menganga"),
    smile=(0., 0., "senyum"), frown=(0., 0., "mulut melengkung turun"), worry=(.35, 0., "alis cemas"),
    panic=(0., 0., "iris mengecil karena panik"), look_x=(0., -1., "lirikan"), look_y=(0., -1., "lirikan"),
    noodle_sway=(0., -1., "rambut mi terayun"), noodle_shock=(0., 0., "rambut mi berdiri karena kaget"),
    sweat=(0., 0., "tetes keringat kuah"), steam=(.5, 0., "kepulan uap"), steam_phase=(0., 0., "animasikan 0 ke 1 supaya uap naik")))
from char_lib import *

TAU = 2 * math.pi
SIDES = (("L", 1), ("R", -1))
BZ = 1.03                              # dasar mangkok
R = random.Random(8)

# ================================================================ material
NOOD = mat("MAT_Mie", (240, 196, 104), .36, sss=.18, bump=.03, scale=90, coat=.45)
NOOD2 = mat("MAT_Mie_Gelap", (222, 166, 74), .36, sss=.15, bump=.03, scale=90, coat=.45)
BOWL = mat("MAT_Mangkok", (240, 235, 224), .22, bump=.025, scale=30, coat=.8)
HOOD = mat("MAT_Hoodie", (44, 104, 108), .82, bump=.14, scale=85)
RIBB = mat("MAT_Hoodie_Rib", (33, 82, 88), .85, bump=.10, scale=85)
SHORT = mat("MAT_Kolor", (224, 206, 178), .8, bump=.08, scale=85)
SOCK = mat("MAT_KausKaki", (236, 232, 224), .85, bump=.12, scale=120)
SOCKR = mat("MAT_KausKaki_Garis", (188, 48, 44), .85, bump=.12, scale=120)
KECAP = mat("MAT_AyamKecap", (112, 52, 24), .28, sss=.08, bump=.30, scale=38, coat=.7)
SAWI = mat("MAT_Sawi_Daun", (64, 128, 52), .42, sss=.10, bump=.22, scale=26, coat=.4)
SAWIB = mat("MAT_Sawi_Batang", (212, 226, 176), .4, sss=.15, bump=.06, coat=.4)
BAWANG = mat("MAT_DaunBawang", (116, 176, 74), .45, sss=.1, bump=.04)
PANGSIT = mat("MAT_Pangsit", (222, 158, 78), .5, sss=.08, bump=.30, scale=48, coat=.2)
BAKSO = mat("MAT_Bakso", (170, 136, 118), .5, sss=.1, bump=.12, scale=70, coat=.3)
SAMBAL = mat("MAT_Sambal", (196, 40, 22), .25, bump=.35, scale=90, coat=.7)
KAYU = mat("MAT_Sumpit", (150, 84, 48), .5, bump=.05)
SUMPR = mat("MAT_Sumpit_Merah", (176, 34, 34), .35, bump=.02, coat=.5)
KUAH = mat("MAT_Kuah", (196, 130, 56), .12, bump=.02, coat=1)
LIDM = mat("MAT_Mie_Kelopak", (228, 218, 208), .35, bump=.02, coat=.5)
LIDL = mat("MAT_Mie_GarisMata", (40, 24, 20), .5, bump=0)
ALIS = mat("MAT_Mie_Alis", (70, 34, 18), .6, bump=.12, scale=110)
RONGGA = mat("MAT_Mie_RonggaMulut", (70, 14, 18), .6, bump=0)
BIBIR = mat("MAT_Mie_Bibir", (196, 104, 92), .4, bump=.02, coat=.4)
LIDAH = mat("MAT_Mie_Lidah", (222, 104, 104), .4, bump=.04, coat=.4)
GIGI = mat("MAT_Mie_Gigi", (248, 246, 238), .3, bump=0, coat=.5)
CATCH = mat("MAT_Mie_Catchlight", (255, 255, 255), .2, bump=0, emit=2.2)

_t, _ = img_node(BOWL, "mangkok_ayam_jago.png")
BOWL.node_tree.links.new(_t.outputs[0], BOWL.node_tree.nodes["Principled BSDF"].inputs["Base Color"])


def plaid():
    """Kotak-kotak kolor dari UV: dua arah garis saling menumpuk."""
    nt = SHORT.node_tree
    N, L = nt.nodes.new, nt.links.new
    uv, sp = N("ShaderNodeUVMap"), N("ShaderNodeSeparateXYZ")
    uv.uv_map = "UVMap"
    L(uv.outputs[0], sp.inputs[0])
    add = N("ShaderNodeMath")
    for i in (0, 1):
        fr, gt = N("ShaderNodeMath"), N("ShaderNodeMath")
        fr.operation, gt.operation = "FRACT", "GREATER_THAN"
        gt.inputs[1].default_value = .55
        L(sp.outputs[i], fr.inputs[0])
        L(fr.outputs[0], gt.inputs[0])
        L(gt.outputs[0], add.inputs[i])
    rp = N("ShaderNodeValToRGB")
    rp.color_ramp.interpolation = "CONSTANT"
    e = rp.color_ramp.elements
    e[0].position, e[0].color = 0, srgb((230, 214, 186))
    e[1].position, e[1].color = .75, srgb((112, 48, 48))
    e.new(.3).color = srgb((184, 122, 98))
    hf = N("ShaderNodeMath")
    hf.operation = "MULTIPLY"
    hf.inputs[1].default_value = .5
    L(add.outputs[0], hf.inputs[0])
    L(hf.outputs[0], rp.inputs[0])
    L(rp.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])


plaid()


def eye_mat():
    m = mat("MAT_Mie_Mata", (246, 243, 236), .07, bump=0, coat=1)
    t, u = img_node(m, "mata_mie.png")
    nt = m.node_tree
    mp = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(u.outputs[0], mp.inputs[0])
    nt.links.new(mp.outputs[0], t.inputs[0])
    b = nt.nodes["Principled BSDF"].inputs
    nt.links.new(t.outputs[0], b["Base Color"])
    nt.links.new(t.outputs[0], b["Emission Color"])
    b["Emission Strength"].default_value = .12
    for i in (0, 1):
        drive(mp.inputs["Scale"], "default_value", "panic", (1, 1.25), i)
    drive(mp.inputs["Location"], "default_value", "look_x", (.5, -.11), 0)
    drive(mp.inputs["Location"], "default_value", "look_y", (.5, -.09), 1)
    return m


MATA = eye_mat()

# ================================================================ rig
J = dict(S=V((.165, .005, .925)), E=V((.262, .015, .755)), W=V((.318, -.02, .595)), T=V((.335, -.03, .515)))
RIG = new_rig("MIE_Rig")
bone("pelvis", (0, 0, .50), (0, 0, .62))
bone("spine", (0, 0, .62), (0, 0, .80), "pelvis")
bone("chest", (0, 0, .80), (0, 0, .96), "spine")
bone("neck", (0, 0, .96), (0, 0, 1.03), "chest")
bone("head", (0, 0, 1.03), (0, 0, 1.40), "neck")
FING = {}
for s, k in SIDES:
    bone("upperarm." + s, mir(J["S"], k), mir(J["E"], k), "chest")
    bone("forearm." + s, mir(J["E"], k), mir(J["W"], k), "upperarm." + s)
    bone("hand." + s, mir(J["W"], k), mir(J["T"], k), "forearm." + s)
    for i, (dy, L) in enumerate(((-.036, .072), (-.012, .082), (.012, .078), (.034, .062))):
        a = V((.337, -.03 + dy, .525))
        m = a + V((.004, dy * .15, -L * .5))
        e = a + V((-.002, dy * .25, -L))
        bone(f"f{i + 1}a.{s}", mir(a, k), mir(m, k), "hand." + s)
        bone(f"f{i + 1}b.{s}", mir(m, k), mir(e, k), f"f{i + 1}a.{s}")
        FING[f"f{i + 1}{s}"] = (mir(a, k), mir(m, k), mir(e, k))
    a = V((.325, -.058, .570))
    m = a + V((-.004, -.030, -.024))
    e = m + V((-.004, -.014, -.032))
    bone("tha." + s, mir(a, k), mir(m, k), "hand." + s)
    bone("thb." + s, mir(m, k), mir(e, k), "tha." + s)
    FING["th" + s] = (mir(a, k), mir(m, k), mir(e, k))
    bone("thigh." + s, (.088 * k, 0, .50), (.092 * k, -.008, .30), "pelvis")
    bone("shin." + s, (.092 * k, -.008, .30), (.092 * k, 0, .085), "thigh." + s)
    bone("foot." + s, (.092 * k, 0, .085), (.095 * k, -.12, .035), "shin." + s)
end_rig()


def bodyw(c):
    ch = sm(.70, .88, c.z)
    pe = 1 - sm(.52, .68, c.z)
    return {"pelvis": pe, "chest": ch, "spine": max(0, 1 - ch - pe)}


# ================================================================ mangkok (kepala)
BP = [(.03 * i, r) for i, r in enumerate((.106, .142, .177, .204, .225, .240, .250, .257, .261, .265, .273))]


def brad(h):
    P = [V((q[1], 0, 0)) for q in BP]
    for i in range(len(BP) - 1):
        if BP[i][0] <= h <= BP[i + 1][0]:
            return cr(P, (i + (h - BP[i][0]) / (BP[i + 1][0] - BP[i][0])) / (len(BP) - 1)).x
    return BP[0][1] if h < 0 else BP[-1][1]


n, nh = 160, 60
vs, uvs = [], []
for i in range(nh + 1):
    h = .300 * i / nh
    for j in range(n + 1):
        a = TAU * (j / n - .5)
        vs.append(V((brad(h) * math.sin(a), -brad(h) * math.cos(a), BZ + h)))
        uvs.append((a * .2546 / 1.60 + .5, h / .32))
fs = grid(nh, n)
BV = BVHTree.FromPolygons(vs, fs)
BO = mesh("MIE_Mangkok", vs, fs, [BOWL])
u = BO.data.uv_layers.new(name="UVMap")
for l in BO.data.loops:
    u.data[l.index].uv = uvs[l.vertex_index]
weld(BO)
normals(BO)
if BO.data.polygons[0].normal.dot(BO.data.polygons[0].center - V((0, 0, BO.data.polygons[0].center.z))) < 0:
    BO.data.flip_normals()
mod(BO, "SOLIDIFY", thickness=.011, offset=-1)
mod(BO, "BEVEL", width=.003, segments=3)
rigid(BO, "head")
rigid(ellip("MIE_Mangkok_Dasar", (0, 0, BZ + .012), (.106, .106, .016), BOWL), "head")


def F(x, h, off=0):
    """Titik wajah: x meter dari tengah, h tinggi dari dasar mangkok."""
    r = brad(h)
    x = max(-r * .95, min(r * .95, x))
    n_ = V((x, -math.sqrt(r * r - x * x), 0)).normalized()
    sl = (brad(h + .004) - brad(h - .004)) / .008
    n_ = (n_ - V((0, 0, sl))).normalized()
    return V((x, -math.sqrt(r * r - x * x), BZ + h)) + n_ * off


# ================================================================ wajah
EX, EH = .070, .166


def eye(t):
    """t 0 dalam .. 1 luar -> x, h atas, h bawah"""
    c = 2 * t - 1
    q = max(0, 1 - abs(c) ** 2.3) ** .5
    return EX + .0355 * c, EH + .040 * q, EH - .034 * q


NU, NV = 36, 14
for s, k in SIDES:
    dome = lambda t, h, hu, hl: max(0, math.sin(math.pi * t) * math.sin(math.pi * max(0, min(1, (h - hl) / max(1e-5, hu - hl))))) ** .55
    vs, uvs = [], []
    for i in range(NU + 1):
        x, hu, hl = eye(i / NU)
        for j in range(NV + 1):
            h = hl + (hu - hl) * j / NV
            vs.append(F(k * x, h, .0012 + .0125 * dome(i / NU, h, hu, hl)))
            uvs.append(((k * x - k * EX) / .12, (h - EH) / .12))
    o = mesh("MIE_Mata_" + s, vs, grid(NU, NV), MATA)
    u = o.data.uv_layers.new(name="UVMap")
    for l in o.data.loops:
        u.data[l.index].uv = uvs[l.vertex_index]
    rigid(o, "head")

    def lid(blink=0., k=k):
        vs = []
        for i in range(NU + 1):
            t = i / NU
            x, hu, hl = eye(t)
            low = hu + (hl - hu) * (.02 + .70 * blink)
            for j in range(10):
                h = hu + .003 + (low - hu - .003) * j / 9
                vs.append(F(k * x, h, .0030 + .0138 * dome(t, h, hu, hl) + .0012 * j / 9))
        return vs

    def lidline(blink=0., k=k):
        vs = []
        for i in range(NU + 1):
            t = i / NU
            x, hu, hl = eye(t)
            h = hu + (hl - hu) * (.02 + .70 * blink)
            for j in range(6):
                a = TAU * j / 6
                vs.append(F(k * x, h + .0026 * math.cos(a), .0052 + .0138 * dome(t, h, hu, hl) + .0018 * math.sin(a)))
        return vs

    def lidbawah(blink=0., k=k):           # kelopak bawah naik menemui kelopak atas saat terpejam
        vs = []
        for i in range(NU + 1):
            t = i / NU
            x, hu, hl = eye(t)
            for j in range(7):
                h = hl - .003 + ((hu - hl) * (.02 + .27 * blink) + .003) * j / 6
                vs.append(F(k * x, h, .0028 + .0138 * dome(t, h, hu, hl)))
        return vs

    def alis(worry=0., k=k):
        vs = []
        for i in range(21):
            t = i / 20
            x = .036 + .066 * t
            h = .228 + .010 * math.sin(math.pi * t) - .006 * t + worry * (.018 * (1 - t) - .017 * t)
            w = .0088 * max(.02, math.sin(math.pi * min(1, .10 + t * .86))) ** .5
            vs += [F(k * x, h + w * math.cos(a), .002 + w * .75 * math.sin(a)) for a in [TAU * j / 10 for j in range(10)]]
        return vs

    o = keyed("MIE_Kelopak_" + s, lid, grid(NU, 9), LIDM, {"blink": dict(blink=1.)})
    mod(o, "SOLIDIFY", thickness=.002, offset=0)
    rigid(o, "head")
    o = keyed("MIE_KelopakBawah_" + s, lidbawah, grid(NU, 6), LIDM, {"blink": dict(blink=1.)})
    mod(o, "SOLIDIFY", thickness=.002, offset=0)
    rigid(o, "head")
    rigid(keyed("MIE_GarisMata_" + s, lidline, wrap(NU, 6), LIDL, {"blink": dict(blink=1.)}), "head")
    rigid(keyed("MIE_Alis_" + s, alis, wrap(20, 10), ALIS, {"worry": dict(worry=1.)}), "head")
    rigid(ellip("MIE_Catchlight_" + s, F(k * EX - .011, EH + .013, .0142), (.0046, .0016, .0054), CATCH, seg=14), "head")

MC = .078                              # tinggi pusat mulut


def mpt(a, mouth_open=0., smile=0., frown=0., grow=0.):
    w = .030 - .004 * mouth_open + .016 * smile + .004 * frown + grow
    up = .0030 + .012 * mouth_open + .002 * smile + grow
    dn = .0035 + .030 * mouth_open + .015 * smile + grow
    c, s = math.cos(a), math.sin(a)
    x = w * math.copysign(abs(c) ** .85, c)
    cu = (.020 * smile - .016 * frown - .003) * ((x / w) ** 2 - .4)
    return x, MC + cu + (up if s > 0 else dn) * s


def bibir(**p):
    vs = []
    for i in range(64):
        a = TAU * i / 64
        for j in range(8):
            b = TAU * j / 8
            x, h = mpt(a, grow=.0042 * math.cos(b), **p)
            vs.append(F(x, h, .0030 + .0038 * math.sin(b)))
    return vs


def rongga(**p):
    vs = []
    for i in range(13):
        for j in range(64):
            x0, h0 = mpt(TAU * j / 64, **p)
            q = i / 12
            vs.append(F(x0 * q, MC + (h0 - MC) * q, .0012))
    return vs


def lidah(**p):
    vs = []
    op = p.get("mouth_open", 0) + .25 * p.get("smile", 0)
    for i in range(9):
        for j in range(24):
            a, q = TAU * j / 24, i / 8
            _, lo = mpt(-math.pi / 2, **p)
            vs.append(F(.019 * q * math.cos(a) * (.5 + .5 * min(1, op)), lo + .004 + .014 * op * (1 + q * math.sin(a)) * .9, .0016 + .0055 * op * (1 - q * q)))
    return vs


def gigi(**p):
    vs = []
    op = min(1, p.get("mouth_open", 0) + .6 * p.get("smile", 0))
    for i in range(17):
        x, hu = mpt(math.pi * (.80 - .60 * i / 16), **p)
        vs += [F(x, hu - .009 * op * j / 3, .0020 + .0012 * op) for j in range(4)]
    return vs


MK = {q: {q: 1.} for q in ("mouth_open", "smile", "frown")}
tor = [(i * 8 + j, i * 8 + (j + 1) % 8, ((i + 1) % 64) * 8 + (j + 1) % 8, ((i + 1) % 64) * 8 + j) for i in range(64) for j in range(8)]
for nm, fn, fa, m in (("Bibir", bibir, tor, BIBIR), ("RonggaMulut", rongga, wrap(12, 64), RONGGA), ("Lidah", lidah, wrap(8, 24), LIDAH), ("Gigi", gigi, grid(16, 3), GIGI)):
    rigid(keyed("MIE_" + nm, fn, fa, m, MK), "head")


def tetes(sweat=0.):
    c = F(.150, .215, .006)
    vs = []
    for i in range(13):
        a = math.pi * i / 12
        for j in range(16):
            b = TAU * j / 16
            r = .013 * math.sin(a) * (1 - .45 * max(0, math.cos(a))) * sweat
            vs.append(c + V((r * math.cos(b), r * math.sin(b), (.018 * math.cos(a) + .010 * max(0, math.cos(a)) ** 3 - .03 * sweat) * sweat)))
    return vs


rigid(keyed("MIE_KeringatKuah", tetes, wrap(12, 16), KUAH, {"sweat": dict(sweat=1.)}), "head")

# ================================================================ rambut mi
RZ = BZ + .262


def D(x, y):
    """Permukaan gundukan mi."""
    q = (x * x + y * y) / .245 ** 2
    return RZ + .105 * max(0, 1 - q) ** .8


nr, na = 14, 72
vs = [V((.246 * (i / nr) * math.cos(TAU * j / na), .246 * (i / nr) * math.sin(TAU * j / na), 0)) for i in range(nr + 1) for j in range(na)]
for v in vs:
    v.z = D(v.x, v.y) - .010
DM = mesh("MIE_GundukanDasar", vs, wrap(nr, na), NOOD2)
weld(DM)
normals(DM)
rigid(DM, "head")

# lapisan atas: mi melingkar acak di gundukan
allv, allf, fm, of = [], [], [], 0


def addtube(P, r, m, seg, k=10):
    global of
    v_, f_ = tubegeo(P, lambda t: r, lambda t: r, None, seg, k, of)
    of += len(v_)
    allv.extend(v_)
    allf.extend(f_)
    fm.extend([m] * len(f_))


for i in range(96):
    a, rad = R.random() * TAU, .20 * math.sqrt(R.random())
    x, y, h = rad * math.cos(a), rad * math.sin(a), R.random() * TAU
    turn = R.choice((-1, 1)) * R.uniform(.35, .85)
    P = []
    lift = R.uniform(0, .012) + (.014 if i > 70 else 0)
    for q in range(18):
        P.append(V((x, y, D(x, y) + lift + .006 * math.sin(q * 1.7 + i))))
        h += turn * R.uniform(.5, 1.3) * .6
        nx, ny = x + .030 * math.cos(h), y + .030 * math.sin(h)
        if nx * nx + ny * ny > .226 ** 2:
            h = math.atan2(-y, -x) + R.uniform(-.7, .7)
            nx, ny = x + .030 * math.cos(h), y + .030 * math.sin(h)
        x, y = nx, ny
    addtube(P, R.uniform(.0062, .0078), int(R.random() < .28), 80)
TOP = mesh("MIE_MiAtas", allv, allf, [NOOD, NOOD2], fm=fm)
normals(TOP)
rigid(TOP, "head")

# juntaian: poni pendek di depan, makin panjang ke samping dan belakang
STR = []                               # (titik, radius, arah luar, warna)
cnt = 104
for i in range(cnt):
    a = TAU * (i + R.uniform(-.35, .35)) / cnt - math.pi            # 0 = depan
    f = abs(math.atan2(math.sin(a), math.cos(a)))
    jendela = sm(1.00, 1.16, f) * (1 - sm(1.92, 2.08, f))            # celah samping supaya motif ayam jago terlihat
    L = .036 + .026 * R.random() + .24 * sm(.62, .84, f) + .12 * sm(1.9, 2.7, f) + R.uniform(-.03, .05) * sm(.6, .9, f)
    if f < .62:
        L += .022 * sm(.10, .60, f)
    L += (R.uniform(.030, .060) - L) * jendela
    out = V((math.sin(a), -math.cos(a), 0))
    tan = V((math.cos(a), math.sin(a), 0))
    ph, off = R.random() * TAU, .009 + (i % 3) * .0075
    P = []
    geser = R.uniform(-.75, .75)
    for r_, gs in ((.150, 1.), (.195, .45), (.236, .10)):
        p = Matrix.Rotation(geser * gs, 3, "Z") @ out * r_
        P.append(V((p.x, p.y, D(p.x, p.y) + .008 + off * .5 + R.uniform(0, .008))))
    P.append(V((*(out * .262).xy, BZ + .318 + off * .6)))                 # busur halus melewati bibir mangkok
    P.append(V((*(out * (.280 + off * .9)).xy, BZ + .305 + off * .3)))
    m = 7
    for q in range(1, m + 1):
        t = q / m
        h = .292 - (L - .008) * t
        rr = max(brad(max(0, h)), .20 - .03 * t) + off + .006 * t + .006 * (1 - t)
        if f > .62:                                                # yang panjang menjuntai lurus, tidak ikut lengkung mangkok
            rr = max(rr, .262 - .030 * t + off)
        w = min(.011, L * .055) * math.sin(t * min(7.5, L * 40) + ph) * sm(0, .4, t)
        P.append(out * rr + tan * w + V((0, 0, BZ + h)))
    STR.append((P, R.uniform(.0064, .0080), out, int(R.random() < .28), ph, f))


def strands(noodle_sway=0., noodle_shock=0.):
    vs = []
    for P, r, out, c, ph, f in STR:
        Q = []
        for q, p in enumerate(P):
            p = p.copy()
            t = max(0, (q - 2) / (len(P) - 3))
            if noodle_sway:
                p += V((.085, 0, .010)) * noodle_sway * t ** 1.5 * (.35 + .65 * sm(.5, 1.3, f))
            if noodle_shock:
                ln = (P[4] - P[-1]).length + .04
                goal = P[2] + out * (.05 + ln * t * .75) + V((.015 * math.sin(ph + t * 5), .015 * math.cos(ph + t * 4), ln * (1.15 * t - .25 * t * t) + .02 * math.sin(ph)))
                p = p.lerp(goal, noodle_shock * sm(0, .35, t))
            Q.append(p)
        vs += tubegeo(Q, lambda t: r * (1 if t < .985 else .55), lambda t: r * (1 if t < .985 else .55), lambda p, o=out: o + V((0, 0, .35)), 72, 10)[0]
    return vs


fs, fm, of2 = [], [], 0
for s_ in STR:
    v_, f_ = tubegeo(s_[0], lambda t: .01, lambda t: .01, lambda p, o=s_[2]: o + V((0, 0, .35)), 72, 10, of2)
    of2 += len(v_)
    fs += f_
    fm += [s_[3]] * len(f_)
rigid(keyed("MIE_MiJuntai", strands, fs, [NOOD, NOOD2], {q: {q: 1.} for q in ("noodle_sway", "noodle_shock")}, fm=fm), "head")

# ================================================================ topping


def chunk(n, c, r, m, seed, sq=.6):
    rr = random.Random(seed)
    o = ellip(n, (0, 0, 0), (1, 1, 1), m, seg=18)
    ks = [(V((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-1, 1))).normalized(), rr.uniform(-.28, .22)) for _ in range(7)]
    for v in o.data.vertices:
        d = v.co.normalized()
        b = V([math.copysign(abs(q) ** sq, q) for q in d])
        g = 1 + sum(w * max(0, d.dot(q)) ** 5 for q, w in ks)
        v.co = V((b.x * r[0], b.y * r[1], b.z * r[2])) * g
    E = Euler((rr.uniform(-.5, .5), rr.uniform(-.5, .5), rr.random() * TAU)).to_matrix()
    for v in o.data.vertices:
        v.co = E @ v.co + V(c)
    return o


def on(x, y, up=0.):
    return V((x, y, D(x, y) + up))


ck = []
for i in range(20):
    a, q = R.random() * TAU, math.sqrt(R.random())
    x, y = -.045 + .085 * q * math.cos(a), -.085 + .062 * q * math.sin(a)
    ck.append(chunk("k", on(x, y, .020 + .026 * (1 - q)), (R.uniform(.016, .024), R.uniform(.013, .019), R.uniform(.011, .016)), KECAP, i))
rigid(join("MIE_AyamKecap", ck), "head")
db = []
for i in range(26):
    a, q = R.random() * TAU, math.sqrt(R.random())
    x, y = -.02 + .15 * q * math.cos(a), -.06 + .115 * q * math.sin(a)
    inside = ((x + .045) / .085) ** 2 + ((y + .085) / .062) ** 2
    c = on(x, y, .020 + (.034 * max(0, 1 - inside) + .012 if inside < 1 else 0))
    M = Euler((R.uniform(-.6, .6), R.uniform(-.6, .6), 0)).to_matrix()
    rr = R.uniform(.0062, .0090)
    db.append(ringcurve("b", [c + M @ V((rr * math.cos(b), rr * math.sin(b), 0)) for b in [TAU * j / 16 for j in range(16)]], .0024, BAWANG, k=6))
rigid(join("MIE_DaunBawang", db), "head")


def sawi(n, base, d, L, w, seed):
    """Batang pucat + daun hijau bergelombang yang melengkung keluar mangkok."""
    d = V(d).normalized()
    sd = d.cross(V((0, 0, 1))).normalized()
    P = [V(base), V(base) + d * L * .35 + V((0, 0, .045)), V(base) + d * L * .70 + V((0, 0, .030)), V(base) + d * L + V((0, 0, -.045))]
    st = tube("s", P[:3], lambda t: .013 - .006 * t, SAWIB, 20, 10)
    vs = []
    for i in range(25):
        t = i / 24
        c = cr(P, .25 + .75 * t)
        ww = w * max(.02, math.sin(math.pi * min(1, t * .90 + .07))) ** .7
        for j in range(17):
            u_ = j / 8 - 1
            vs.append(c + sd * u_ * ww + V((0, 0, 1)) * (-.35 * w * u_ * u_ + .009 * abs(u_) * math.sin(t * 19 + seed + u_ * 3)))
    lf = mesh("s", vs, grid(24, 16), SAWI)
    normals(lf)
    mod(lf, "SOLIDIFY", True, thickness=.004, offset=0)
    o = join(n, [lf, st])
    rigid(o, "head")


sawi("MIE_Sawi_1", on(.085, -.030, .012), (.95, -.35, 0), .22, .052, 0)
sawi("MIE_Sawi_2", on(.085, .030, .010), (.90, .45, 0), .24, .056, 2)
sawi("MIE_Sawi_3", on(.050, .075, .012), (.45, .90, 0), .21, .048, 4)


def pangsit(n, c, e, sc):
    """Pangsit goreng: kantong isi di tengah + sayap kulit renyah bergelombang."""
    vs = []
    N_ = 28
    for i in range(N_ + 1):
        for j in range(N_ + 1):
            x, y = i / N_ * 2 - 1, j / N_ * 2 - 1
            g = math.exp(-(x * x + y * y) * 5)
            vs.append(V((x * (1 - .12 * y * y), y * (1 - .12 * x * x), .46 * g + .10 * math.sin(x * 5 + y * 2) * (x * x + y * y) + .30 * (x * y))) * sc)
    o = mesh("p", vs, grid(N_, N_), PANGSIT)
    mod(o, "SOLIDIFY", True, thickness=.006, offset=0)
    b = ellip("p", (0, 0, .06 * sc), (.36 * sc, .36 * sc, .34 * sc), PANGSIT, seg=24)
    o = join(n, [o, b])
    M = Euler([math.radians(a) for a in e]).to_matrix()
    for v in o.data.vertices:
        v.co = M @ v.co + V(c)
    normals(o)
    rigid(o, "head")


pangsit("MIE_Pangsit_1", on(-.135, .060, .050), (62, -18, 40), .074)
pangsit("MIE_Pangsit_2", on(-.060, .120, .046), (58, 10, -12), .068)
for i, (x, y, r) in enumerate(((.055, -.105, .035), (.118, -.085, .029))):
    rigid(chunk(f"MIE_Bakso_{i + 1}", on(x, y, .022), (r, r, r * .94), BAKSO, 90 + i, 1.), "head")
rigid(chunk("MIE_Sambal", on(.020, -.030, .022), (.030, .026, .014), SAMBAL, 77, 1.), "head")
for i, (a, b) in enumerate((((-.010, .020, .02), (-.165, .105, 1.655)), ((.015, .035, .02), (-.095, .150, 1.675)))):
    p0 = on(*a)
    p1 = V(b)
    for nm, q0, q1, r0, r1, m in (("Kayu", 0, .80, .0062, .0088, KAYU), ("Merah", .80, 1, .0090, .0098, SUMPR)):
        rigid(tube(f"MIE_Sumpit{i + 1}_{nm}", [p0.lerp(p1, q0 + (q1 - q0) * t) for t in (0, .5, 1)], lambda t, r0=r0, r1=r1: r0 + (r1 - r0) * t, m, 12, 14), "head")

# ================================================================ uap
UAP = bpy.data.materials.new("MAT_Uap")
UAP.use_nodes = True
UAP.surface_render_method = "BLENDED"
nt = UAP.node_tree
nt.nodes.clear()
N, L = nt.nodes.new, nt.links.new
out_, mx, tr, em, at, uvn, mp, nz, rp, m1, m2 = (N("ShaderNode" + q) for q in ("OutputMaterial", "MixShader", "BsdfTransparent", "Emission", "Attribute", "UVMap", "Mapping", "TexNoise", "ValToRGB", "Math", "Math"))
em.inputs[0].default_value = (.86, .90, 1, 1)
em.inputs[1].default_value = .55
at.attribute_name = "a"
uvn.uv_map = "UVMap"
nz.inputs["Scale"].default_value = 3.2
nz.inputs["Detail"].default_value = 3
rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = .36, .72
m1.operation = m2.operation = "MULTIPLY"
drive(mp.inputs["Location"], "default_value", "steam_phase", (0, -6), 1)
drive(m2.inputs[1], "default_value", "steam", (0, .75))
L(uvn.outputs[0], mp.inputs[0])
L(mp.outputs[0], nz.inputs["Vector"])
L(nz.outputs[0], rp.inputs[0])
L(rp.outputs[0], m1.inputs[0])
L(at.outputs["Fac"], m1.inputs[1])
L(m1.outputs[0], m2.inputs[0])
L(m2.outputs[0], mx.inputs[0])
L(tr.outputs[0], mx.inputs[1])
L(em.outputs[0], mx.inputs[2])
L(mx.outputs[0], out_.inputs[0])
vs, fs, al, uvs = [], [], [], []
for i in range(7):
    a = TAU * i / 7 + .3
    x0, y0, an = .12 * math.cos(a), .12 * math.sin(a), R.random() * math.pi
    of3 = len(vs)
    for q in range(25):
        t = q / 24
        c = V((x0 + .035 * math.sin(t * 5 + i) * t, y0 + .02 * math.cos(t * 4 + i) * t, D(x0, y0) + .01 + .40 * t))
        for j in range(9):
            u_ = j / 8 - 1 / 2
            w = (.07 + .10 * t)
            vs.append(c + V((math.cos(an + t), math.sin(an + t), 0)) * u_ * 2 * w)
            al.append(math.cos(u_ * math.pi) ** 2 * math.sin(math.pi * min(1, t * 1.02)) ** 1.2 * .5)
            uvs.append((u_ * .7 + i * 3.7, t * 1.6))
    fs += grid(24, 8, of3)
UO = mesh("MIE_Uap", vs, fs, UAP)
at_ = UO.data.attributes.new("a", "FLOAT", "POINT")
for i, v in enumerate(al):
    at_.data[i].value = v
u = UO.data.uv_layers.new(name="UVMap")
for l in UO.data.loops:
    u.data[l.index].uv = uvs[l.vertex_index]
UO.visible_shadow = False
rigid(UO, "head")

# ================================================================ badan: hoodie, kolor, kaki


def bundle(n, P, r, sr, cnt, tw, m, seg=40):
    """Ikatan mi terpilin mengikuti garis P, dengan inti padat."""
    P = [V(p) for p in P]
    rf = r if callable(r) else (lambda t: r)
    ob = [tube("c", P, lambda t: rf(t) * .92, NOOD2, seg, 14)]
    for i in range(cnt):
        Q = []
        for q in range(15):
            t = q / 14
            p = cr(P, t)
            T = (cr(P, min(1, t + .02)) - cr(P, max(0, t - .02))).normalized()
            a_ = T.orthogonal().normalized()
            ref = V((1, 0, 0)) - T * T.x
            a_ = ref.normalized() if ref.length > .2 else a_
            b_ = T.cross(a_)
            an = TAU * i / cnt + tw * t
            Q.append(p + (a_ * math.cos(an) + b_ * math.sin(an)) * rf(t))
        ob.append(tube("c", Q, sr, m, seg, 8))
    return join(n, ob)


o = bundle("MIE_Leher", [(0, .004, .93), (0, .002, .99), (0, 0, 1.045)], .058, .0085, 18, 1.4, NOOD, 20)
skin(o, ["chest", "neck", "head"], 3)
BODY = [(1.005, .078, .074, .004), (.975, .128, .104, .004), (.930, .172, .128, .002), (.850, .192, .146, -.002), (.740, .204, .158, -.006), (.620, .212, .166, -.008), (.545, .208, .162, -.004), (.500, .200, .158, 0)]


def bp(z, a, off=0):
    e = prof(BODY, z)
    return V(((e.x + off) * math.cos(a), (e.y + off) * math.sin(a) + e.z, z))


nz_, na = 60, 120
vs = []
for i in range(nz_ + 1):
    z = 1.005 - .505 * i / nz_
    for j in range(na):
        a = TAU * j / na
        fold = .0045 * math.sin(a * 5 + z * 30) * (1 - sm(.56, .74, z)) + .003 * math.sin(z * 55 + a * 2) * sm(.60, .52, z)
        vs.append(bp(z, a, fold))
T_ = mesh("MIE_Hoodie", vs, wrap(nz_, na), HOOD)
normals(T_)
mod(T_, "SOLIDIFY", thickness=.010, offset=-1)
gz(T_, bodyw)
vs = []
for i in range(9):
    for j in range(na):
        a = TAU * j / na
        b = math.pi * i / 8
        vs.append(bp(.500 - .020 + .020 * math.cos(b), a, .006 + .011 * math.sin(b) + .0016 * math.cos(a * 60)))
h_ = mesh("MIE_Hoodie_RibBawah", vs, wrap(8, na), RIBB)
normals(h_)
rigid(h_, "pelvis")


def fr(x, z, off):
    e = prof(BODY, z)
    return V((x, e.z - (e.y + off) * math.sqrt(max(0, 1 - (x / (e.x + off)) ** 2)), z))


# kantong kanguru
vs = []
for i in range(21):
    z = .700 - .165 * i / 20
    w = .085 + .050 * sm(.700, .605, z)
    for j in range(31):
        vs.append(fr(w * (j / 15 - 1), z, .006 + .010 * math.sin(math.pi * j / 30) ** .5 * math.sin(math.pi * min(1, i / 20 + .06)) ** .5))
pk = mesh("MIE_Hoodie_Kantong", vs, grid(20, 30), HOOD)
normals(pk)
mod(pk, "SOLIDIFY", thickness=.007, offset=0)
mod(pk, "BEVEL", width=.002, segments=2)
gz(pk, bodyw)
for s, k in SIDES:                     # jahitan mulut kantong + tali hoodie dari mi
    gz(tube("MIE_Kantong_Jahitan_" + s, [fr(k * (.085 + .050 * sm(.700, .605, z)), z, .015) for z in (.698, .67, .64, .605)], .0045, RIBB, 20, 8), bodyw)
    ph = .6 * k
    gz(tube("MIE_TaliHoodie_" + s, [fr(k * .046, .965, .020), fr(k * .052, .92, .016), fr(k * .048 + .006 * ph, .86, .014), fr(k * .056, .80, .014), fr(k * .050, .755 - .02 * k, .014)], .0072, NOOD, 36, 10), bodyw)
# tudung di belakang leher
P = []
for i in range(25):
    a = -math.pi / 2 + .42 + (TAU - .84) * i / 24
    b = sm(-.2, 1., math.sin(a))
    P.append(V((.104 * math.cos(a) * (1 + .22 * b), .100 * math.sin(a) * (1 + .42 * b) + .004, .985 + .012 * b - .008 * (1 - b))))
th_ = tube("MIE_Hoodie_Tudung", P, lambda t: (.024 + .030 * math.sin(math.pi * t) ** 2) * max(.05, 1 - (1 - min(1, t / .035, (1 - t) / .035)) ** 2) ** .5, HOOD, 72, 20, out=lambda p: V((p.x, p.y, .5)), th=lambda t: (.022 + .018 * math.sin(math.pi * t) ** 2) * max(.05, 1 - (1 - min(1, t / .035, (1 - t) / .035)) ** 2) ** .5)
gz(th_, lambda c: {"chest": 1.})

for s, k in SIDES:
    Sh, El, Wr, Tp = (mir(J[x], k) for x in "SEWT")
    P = [Sh + V((-k * .060, 0, .020)), Sh + V((k * .010, 0, -.006)), Sh.lerp(El, .55) + V((k * .006, 0, 0)), El, El.lerp(Wr, .5), Wr.lerp(El, .16)]
    sl = tube("MIE_Lengan_" + s, P, lambda t: .070 - .004 * t + .0045 * math.sin(t * 30) * sm(.40, .75, t) + .006 * math.sin(math.pi * t) - .010 * sm(.86, 1, t), HOOD, 80, 28)
    skin(sl, ["chest", "upperarm." + s, "forearm." + s], 6)
    cu = tube("MIE_Manset_" + s, [Wr.lerp(El, q) for q in (.22, .13, .03)], lambda t: .054 + .004 * math.sin(math.pi * t), RIBB, 14, 28)
    rigid(cu, "forearm." + s)
    # tangan dari mi
    hb = ["forearm." + s, "hand." + s] + [f + x + s for f in ("f1", "f2", "f3", "f4", "th") for x in ("a.", "b.")]
    o = bundle("MIE_Pergelangan_" + s, [Wr.lerp(El, .2), Wr, Wr.lerp(Tp, .35)], lambda t: .030 + .004 * t, .0072, 13, 1.5, NOOD, 18)
    rigid(o, "hand." + s)
    pts = [chunk("h", Wr.lerp(Tp, .62), (.026, .050, .046), NOOD2, 5, 1.)]
    for q in range(7):                 # lilitan telapak
        c, w = Wr.lerp(Tp, .26 + .13 * q), .052 - .0016 * (q - 3) ** 2
        pts.append(ringcurve("h", [c + V((.0275 * math.cos(b), w * math.sin(b), .010 * math.sin(b) * (-1) ** q + .003 * math.sin(3 * b + q))) for b in [TAU * j / 30 for j in range(30)]], .0078, NOOD, k=8))
    ph_ = join("MIE_Telapak_" + s, pts)
    rigid(ph_, "hand." + s)
    for f in ("f1", "f2", "f3", "f4", "th"):
        a, m, e = FING[f + s]
        rr = .0150 if f != "th" else .0165
        fg = tube(f"MIE_Jari_{f}_{s}", [a.lerp(Tp, .5) + (a - m) * .4, a, m, e], lambda t, rr=rr: rr * (1 - .10 * t) * max(.12, math.sqrt(max(0, 1 - max(0, (t - .90) / .10) ** 2))), NOOD, 40, 14)
        skin(fg, ["hand." + s, f + "a." + s, f + "b." + s], 6)

    # kolor
    vs, uvs = [], []
    for i in range(25):
        t = i / 24
        z = .520 - .215 * t
        for j in range(57):
            a = TAU * j / 56
            r0 = .084 + .034 * t + .004 * math.sin(a * 6 + k) * t
            x = .092 * k + (r0 * math.cos(a) if math.cos(a) * k > 0 else min(r0, .0885) * math.cos(a))
            vs.append(V((x, (r0 + .022) * math.sin(a), z)))
            uvs.append((j / 56 * 14, t * 4.6))
    so = mesh("MIE_Kolor_" + s, vs, grid(24, 56), SHORT)
    u = so.data.uv_layers.new(name="UVMap")
    for l in so.data.loops:
        u.data[l.index].uv = uvs[l.vertex_index]
    weld(so)
    normals(so)
    mod(so, "SOLIDIFY", thickness=.008, offset=0)
    gz(so, lambda c, s=s: {"pelvis": sm(.45, .515, c.z), "thigh." + s: 1 - sm(.45, .515, c.z)})
    # kaki mi terpilin, kaus kaki
    X = .092 * k
    lg = bundle("MIE_Kaki_" + s, [(X * .97, .002, .47), (X, -.006, .36), (X, -.006, .25), (X, 0, .13)], lambda t: .050 - .006 * t, .0092, 17, 2.2 * k, NOOD, 46)
    skin(lg, ["thigh." + s, "shin." + s], 8)
    ks = [tube("k", [(X, 0, .205), (X, 0, .15), (X, .002, .07)], lambda t: .0575 + .003 * math.sin(t * 16), SOCK, 24, 24), ellip("k", (X * 1.02, -.048, .050), (.056, .104, .048), SOCK), ellip("k", (X, .012, .055), (.054, .060, .053), SOCK)]
    ko = join("MIE_KausKaki_" + s, ks)
    mod(ko, "REMESH", True, mode="VOXEL", voxel_size=.005)
    mod(ko, "SMOOTH", True, factor=.5, iterations=8)
    for p in ko.data.polygons:
        p.use_smooth = True
    gz(ko, lambda c, s=s: {"shin." + s: sm(.07, .12, c.z), "foot." + s: 1 - sm(.07, .12, c.z)})
    for q, z in enumerate((.188, .172)):
        rigid(ringcurve(f"MIE_KausKaki_Garis{q + 1}_{s}", [V((X + .0595 * math.cos(b), .0595 * math.sin(b), z)) for b in [TAU * j / 48 for j in range(48)]], .0048, SOCKR), "shin." + s)
rigid(ellip("MIE_Kolor_Pinggang", (0, 0, .485), (.170, .125, .045), SHORT), "pelvis")

exec((HERE / "mie_poses.py").read_text(encoding="utf-8"))
finish("CHR_MieAyam.blend")
