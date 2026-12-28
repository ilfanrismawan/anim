"""Latar belakang (backdrop) supaya set tidak berdiri di ruang kosong.
Isi: langit world (gradien + awan, preset siang/sore), tanah luas, jalan + trotoar + kanstin,
deretan rumah warga, pohon (bulat, kelapa, pisang), tiang listrik + kabel, tandon air,
menara BTS, gunung, awan 3D, dan dinding berlubang jendela.
Objek jauh diberi kabut (warna dicampur ke warna cakrawala) dan ditandai polished supaya polish_lib tidak menimpanya.
Pakai: import backdrop_lib as BG; BG.sky("siang"); BG.ground(col) ... (panggil setelah LB.setup)."""
import math
import random
import bpy
from mathutils import Vector as V
import char_lib as LB

TAU = 2 * math.pi
rnd = random.Random(77)
SKY = {
    "siang": dict(zen=(58, 118, 205), mid=(120, 175, 232), hor=(214, 228, 238), gnd=(150, 160, 150), cloud=(255, 255, 255), amt=.55, k=1.0),
    "sore": dict(zen=(52, 70, 140), mid=(176, 132, 168), hor=(255, 178, 118), gnd=(120, 100, 96), cloud=(255, 206, 172), amt=.6, k=.85),
}
HAZE = SKY["siang"]["hor"]
_MC = {}


def P(o):
    o.parent = LB.ROOT
    return o


def no_shadow(o):
    o.visible_shadow = False
    return o


# ---------------------------------------------------------------- material
def hz(c, h):
    return tuple(int(a + (b - a) * h) for a, b in zip(c, HAZE))


def fm(n, c, h=0., rough=.8, emit=None, polish=False):
    """Material latar: warna dicampur kabut sebanyak h (0 dekat, 1 hilang di cakrawala)."""
    key = (n, c, round(h, 2))
    if key in _MC:
        return _MC[key]
    m = LB.mat(f"MAT_BG_{n}" + (f"_H{int(h * 100)}" if h else ""), hz(c, h), rough, bump=0, emit=emit)
    if not polish:
        m["polished"] = True
    _MC[key] = m
    return m


def noisy(n, c1, c2, scale=.4, rough=.85, bump=.15):
    """Material tanah/aspal: dua warna dicampur noise world-space."""
    m = LB.mat(f"MAT_BG_{n}", c1, rough, bump=bump, scale=scale * 40)
    nt = m.node_tree
    N, L = nt.nodes.new, nt.links.new
    tc, nz, rp = N("ShaderNodeTexCoord"), N("ShaderNodeTexNoise"), N("ShaderNodeValToRGB")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 8
    rp.color_ramp.elements[0].color = LB.srgb(c1)
    rp.color_ramp.elements[1].color = LB.srgb(c2)
    rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = .35, .7
    L(tc.outputs["Object"], nz.inputs["Vector"])
    L(nz.outputs[0], rp.inputs[0])
    L(rp.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])
    m["polished"] = True
    return m


# ---------------------------------------------------------------- langit
def sky(preset="siang", make_active=True):
    """World gradien + awan prosedural. Membuat world BG_Langit_<preset>."""
    global HAZE
    p = SKY[preset]
    w = bpy.data.worlds.new(f"BG_Langit_{preset.title()}")
    w.use_nodes = True
    nt = w.node_tree
    N, L = nt.nodes.new, nt.links.new
    bg = nt.nodes["Background"]
    tc, sep = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ")
    L(tc.outputs["Generated"], sep.inputs[0])
    mr = N("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -.08, .75
    L(sep.outputs["Z"], mr.inputs["Value"])
    rp = N("ShaderNodeValToRGB")
    els = rp.color_ramp.elements
    els[0].position, els[0].color = 0, LB.srgb(p["gnd"])
    els[1].position, els[1].color = 1, LB.srgb(p["zen"])
    for pos, c in ((.095, p["gnd"]), (.11, p["hor"]), (.3, p["mid"])):
        e = els.new(pos)
        e.color = LB.srgb(c)
    L(mr.outputs[0], rp.inputs[0])
    # awan: arah / (z + .1) -> bidang langit, noise, ambang
    ad = N("ShaderNodeMath")
    ad.operation = "ADD"
    ad.inputs[1].default_value = .1
    L(sep.outputs["Z"], ad.inputs[0])
    cb = N("ShaderNodeCombineXYZ")
    for i in range(3):
        L(ad.outputs[0], cb.inputs[i])
    dv = N("ShaderNodeVectorMath")
    dv.operation = "DIVIDE"
    L(tc.outputs["Generated"], dv.inputs[0])
    L(cb.outputs[0], dv.inputs[1])
    sc = N("ShaderNodeVectorMath")
    sc.operation = "MULTIPLY"
    sc.inputs[1].default_value = (.35, .9, 0)
    L(dv.outputs[0], sc.inputs[0])
    nz = N("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 1.3
    nz.inputs["Detail"].default_value = 7
    nz.inputs["Roughness"].default_value = .58
    L(sc.outputs[0], nz.inputs["Vector"])
    cr = N("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = .56 - .1 * p["amt"]
    cr.color_ramp.elements[1].position = .72 - .1 * p["amt"]
    L(nz.outputs[0], cr.inputs[0])
    mk = N("ShaderNodeMapRange")
    mk.inputs["From Min"].default_value, mk.inputs["From Max"].default_value = .02, .2
    L(sep.outputs["Z"], mk.inputs["Value"])
    mu = N("ShaderNodeMath")
    mu.operation = "MULTIPLY"
    L(cr.outputs[0], mu.inputs[0])
    L(mk.outputs[0], mu.inputs[1])
    mx = N("ShaderNodeMix")
    mx.data_type = "RGBA"
    L(mu.outputs[0], mx.inputs[0])
    L(rp.outputs[0], mx.inputs[6])
    mx.inputs[7].default_value = LB.srgb(p["cloud"])
    L(mx.outputs[2], bg.inputs[0])
    bg.inputs[1].default_value = p["k"]
    if make_active:
        LB.S.world = w
        HAZE = p["hor"]
    return w


# ---------------------------------------------------------------- bentuk dasar
def bx(n, c, s, m, col):
    x, y, z = (q / 2 for q in s)
    vs = [V(c) + V((sx * x, sy * y, sz * z)) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    o = LB.mesh(n, vs, fs, m, col)
    LB.normals(o)
    for p in o.data.polygons:
        p.use_smooth = False
    return o


def lumpy(o, s, size):
    t = bpy.data.textures.new(o.name + "_tx", "CLOUDS")
    t.noise_scale = size
    LB.mod(o, "DISPLACE", texture=t, strength=s, mid_level=.5)
    return o


def blade(n, pts, w, m, col, side=None, fold=.25):
    """Daun memanjang (pelepah kelapa/pisang): strip 3 baris sepanjang pts, w(t) setengah lebar."""
    vs, k = [], len(pts)
    for i, p in enumerate(pts):
        T = (pts[min(i + 1, k - 1)] - pts[max(i - 1, 0)]).normalized()
        sd = (side or T.cross(V((0, 0, 1)))).normalized()
        up = sd.cross(T).normalized()
        ww = w(i / (k - 1))
        vs += [p - sd * ww + up * ww * fold, p, p + sd * ww + up * ww * fold]
    fs = [(i * 3 + j, i * 3 + j + 1, (i + 1) * 3 + j + 1, (i + 1) * 3 + j) for i in range(k - 1) for j in range(2)]
    return LB.mesh(n, vs, fs, m, col)


def wall_holes(n, axis, fixed, a0, a1, z0, z1, holes, th, m, col):
    """Dinding tegak dengan lubang jendela/pintu. axis 'x' = dinding membentang sepanjang X (di y=fixed),
    'y' = sepanjang Y (di x=fixed). holes: [(pusat, lebar, zbawah, zatas)]."""
    cuts = sorted({a0, a1} | {h[0] - h[1] / 2 for h in holes} | {h[0] + h[1] / 2 for h in holes})
    parts = []
    for s0, s1 in zip(cuts, cuts[1:]):
        mid = (s0 + s1) / 2
        gaps = sorted((h[2], h[3]) for h in holes if h[0] - h[1] / 2 <= mid <= h[0] + h[1] / 2)
        zs, z = [], z0
        for g0, g1 in gaps:
            if g0 > z:
                zs.append((z, g0))
            z = max(z, g1)
        if z < z1:
            zs.append((z, z1))
        for za, zb in zs:
            c = (mid, fixed, (za + zb) / 2) if axis == "x" else (fixed, mid, (za + zb) / 2)
            s = (s1 - s0, th, zb - za) if axis == "x" else (th, s1 - s0, zb - za)
            parts.append(bx("w", c, s, m, col))
    return P(LB.join(n, parts))


# ---------------------------------------------------------------- tanah & jalan
def ground(col, c=(0, 0), size=420, kind="rumput"):
    m = noisy("TanahLuas", (86, 128, 62), (118, 112, 70), .08) if kind == "rumput" else noisy("TanahKering", (128, 110, 82), (96, 120, 64), .1)
    o = bx("BG_TanahLuas", (c[0], c[1], -.03), (size, size, .02), m, col)
    return P(o)


def road(col, y0, y1, x0, x1, curb_side=1, stripes=True, kind="aspal"):
    """Jalan sepanjang X antara y0..y1. curb_side: +1 trotoar di sisi y1, -1 di y0, 0 tanpa trotoar."""
    if kind == "aspal":
        m = noisy("Aspal", (58, 60, 64), (82, 82, 84), 1.5, .9, .25)
    else:
        m = noisy("JalanCor", (150, 148, 140), (118, 116, 110), .9, .85, .15)
    P(bx("BG_Jalan", ((x0 + x1) / 2, (y0 + y1) / 2, -.01), (x1 - x0, y1 - y0, .02), m, col))
    if stripes:
        wm = fm("MarkaJalan", (240, 240, 232), rough=.6)
        yc = (y0 + y1) / 2
        n = int((x1 - x0) / 4)
        P(LB.join("BG_MarkaJalan", [bx("m", (x0 + 2 + i * 4, yc, .002), (2, .12, .004), wm, col) for i in range(n)]))
    if curb_side:
        yb = y1 if curb_side > 0 else y0
        tw = 1.4
        yt = yb + curb_side * tw / 2
        side = noisy("TrotoarPaving", (176, 168, 156), (150, 140, 128), 2.5, .85, .12)
        P(bx("BG_Trotoar", ((x0 + x1) / 2, yt, .09), (x1 - x0, tw, .18), side, col))
        k1, k2 = fm("KanstinHitam", (30, 30, 32), polish=True), fm("KanstinPutih", (236, 236, 230), polish=True)
        cs = [bx("k", (x0 + .5 + i, yb + curb_side * .08, .11), (1, .16, .22), (k1, k2)[i % 2], col) for i in range(int(x1 - x0))]
        P(LB.join("BG_Kanstin", cs))
        dm = fm("Got", (40, 44, 42), rough=.4)
        P(bx("BG_Got", ((x0 + x1) / 2, yb + curb_side * (tw + .25), -.005), (x1 - x0, .4, .01), dm, col))


# ---------------------------------------------------------------- rumah warga
WALLS = [(240, 226, 190), (176, 214, 196), (246, 196, 160), (170, 200, 230), (246, 232, 150), (240, 190, 200), (220, 220, 214)]
ROOFS = [(178, 76, 46), (150, 60, 40), (80, 84, 96), (60, 100, 150), (120, 70, 50)]


def house(n, c, w, d, h, col, haze=0., wc=None, rc=None, roof_h=None, facing=-1):
    """Rumah sederhana menghadap -Y (facing -1) atau +Y: dinding, atap pelana, pintu, 2 jendela, list bawah."""
    wc = wc or rnd.choice(WALLS)
    rc = rc or rnd.choice(ROOFS)
    W, R = fm("DindingRumah", wc, haze), fm("AtapRumah", rc, haze)
    D, G, T = fm("PintuRumah", (120, 74, 44), haze), fm("JendelaRumah", (46, 60, 78), haze, rough=.2), fm("ListRumah", (250, 250, 246), haze)
    x, y, z = c
    rh = roof_h or w * .28
    ps = [bx("b", (x, y, z + h / 2), (w, d, h), W, col)]
    ov = .35
    y0, y1 = y - d / 2 - ov, y + d / 2 + ov
    vs = [V((x - w / 2 - ov, y0, z + h)), V((x + w / 2 + ov, y0, z + h)), V((x - w / 2 - ov, y, z + h + rh)),
          V((x + w / 2 + ov, y, z + h + rh)), V((x - w / 2 - ov, y1, z + h)), V((x + w / 2 + ov, y1, z + h))]
    r = LB.mesh("r", vs, [(0, 1, 3, 2), (2, 3, 5, 4)], R, col)
    LB.mod(r, "SOLIDIFY", True, thickness=.12)
    ps.append(r)
    for s in (-1, 1):
        g = LB.mesh("g", [V((x + s * w / 2, y - d / 2, z + h)), V((x + s * w / 2, y + d / 2, z + h)), V((x + s * w / 2, y, z + h + rh * .9))], [(0, 1, 2)], W, col)
        ps.append(g)
    fy = y + facing * (d / 2 + .02)
    dx = x - w * .25 if w > 3 else x
    ps.append(bx("p", (dx, fy, z + 1.0), (.9, .06, 2.0), D, col))
    if w > 3:
        for wx in (x + w * .12, x + w * .34):
            ps.append(bx("jf", (wx, fy, z + 1.45), (.9, .05, 1.0), T, col))
            ps.append(bx("j", (wx, fy + facing * .02, z + 1.45), (.76, .05, .86), G, col))
    ps.append(bx("l", (x, fy, z + .25), (w + .02, .05, .5), T if rnd.random() < .5 else R, col))
    if haze < .3 and rnd.random() < .6:                          # teras / kanopi kecil
        ps.append(bx("k", (dx + .3, fy + facing * .5, z + 2.3), (1.9, 1.0, .06), R, col))
    o = P(LB.join(n, ps))
    return o


def house_row(n, x0, x1, y, col, haze=0., depth=(3.2, 4.5), width=(3.4, 5.5), gap=(.3, 1.4), h=(2.6, 3.4), z=0., two_floor=.15, facing=-1):
    x, out = x0, []
    while x < x1:
        w = rnd.uniform(*width)
        hh = rnd.uniform(*h) * (1.9 if rnd.random() < two_floor else 1)
        out.append(house(n, (x + w / 2, y + rnd.uniform(-.4, .4), z), w, rnd.uniform(*depth), hh, col, haze, facing=facing))
        x += w + rnd.uniform(*gap)
    return out


# ---------------------------------------------------------------- tumbuhan
def tree_round(n, c, s, col, haze=0., leaf=None):
    lf = fm("DaunPohonBG", leaf or rnd.choice([(52, 116, 50), (70, 130, 56), (44, 100, 58)]), haze)
    tr = fm("BatangBG", (96, 70, 50), haze)
    x, y, z = c
    ps = [LB.tube("t", [V((x, y, z)), V((x + .1 * s, y, z + 1.4 * s)), V((x - .1 * s, y + .1 * s, z + 2.6 * s))], lambda t: (.22 - .1 * t) * s, tr, 8, 10, col=col)]
    for i in range(6):
        a = TAU * i / 6 + rnd.uniform(0, .5)
        ps.append(lumpy(LB.ellip("d", (x + math.cos(a) * .9 * s, y + math.sin(a) * .8 * s, z + (3.0 + rnd.uniform(-.2, .5)) * s), (1.05 * s, 1.0 * s, .85 * s), lf, col, seg=20), .4 * s, .6 * s))
    ps.append(lumpy(LB.ellip("d", (x, y, z + 3.9 * s), (1.15 * s, 1.1 * s, .95 * s), lf, col, seg=20), .4 * s, .6 * s))
    return P(LB.join(n, ps))


def palm(n, c, h, col, haze=0., lean=(0, 0)):
    """Pohon kelapa: batang melengkung + 10 pelepah + buah."""
    tr, lf, bu = fm("BatangKelapa", (128, 108, 84), haze), fm("DaunKelapa", (78, 138, 52), haze), fm("BuahKelapa", (100, 120, 40), haze)
    b = V(c)
    ln = V((lean[0], lean[1], 0))
    top = b + ln + V((0, 0, h))
    ps = [LB.tube("t", [b, b + ln * .15 + V((0, 0, h * .35)), b + ln * .55 + V((0, 0, h * .72)), top], lambda t: .2 - .07 * t, tr, 12, 10, col=col)]
    for i in range(10):
        a = TAU * i / 10 + rnd.uniform(-.15, .15)
        L_ = rnd.uniform(2.2, 3.0)
        dr = V((math.cos(a), math.sin(a), 0))
        lift = rnd.uniform(.3, .8)
        pts = [top + dr * L_ * t + V((0, 0, L_ * (lift * t - 1.25 * t * t))) for t in [j / 8 for j in range(9)]]
        ps.append(blade("f", pts, lambda t: .38 * math.sin(math.pi * min(1, t * 1.1)) ** .7 + .02, lf, col, fold=-.3))
    for i in range(4):
        a = TAU * i / 4
        ps.append(LB.ellip("k", top + V((math.cos(a) * .18, math.sin(a) * .18, -.15)), (.13, .13, .15), bu, col, seg=10))
    return P(LB.join(n, ps))


def banana(n, c, s, col, haze=0.):
    tr, lf = fm("BatangPisang", (110, 140, 70), haze), fm("DaunPisang", (96, 168, 64), haze)
    b = V(c)
    top = b + V((0, 0, 2.0 * s))
    ps = [LB.tube("t", [b, top], lambda t: (.16 - .05 * t) * s, tr, 2, 10, col=col)]
    for i in range(6):
        a = TAU * i / 6 + rnd.uniform(-.2, .2)
        dr = V((math.cos(a), math.sin(a), 0))
        L_ = rnd.uniform(1.4, 1.9) * s
        pts = [top + dr * L_ * t + V((0, 0, L_ * (.9 * t - .9 * t * t) - .1)) for t in [j / 8 for j in range(9)]]
        ps.append(blade("l", pts, lambda t: .3 * s * math.sin(math.pi * min(1, t * 1.05)) ** .5 + .01, lf, col, fold=.08))
    return P(LB.join(n, ps))


def bushes(n, pts, col, haze=0., r=.5):
    lf = fm("SemakBG", (60, 124, 54), haze)
    ps = []
    for c in pts:
        for i in range(3):
            q = V(c) + V((rnd.uniform(-.3, .3) * r, rnd.uniform(-.2, .2) * r, r * .5))
            ps.append(lumpy(LB.ellip("s", q, (r * rnd.uniform(.7, 1.0),) * 3, lf, col, seg=16), r * .3, r * .5))
    return P(LB.join(n, ps))


# ---------------------------------------------------------------- utilitas kota
def power_line(n, x0, x1, y, col, step=14., h=8.5, haze=0.):
    """Tiang listrik beton sepanjang X + 3 kabel melendut + kabel TV/internet tambahan."""
    pm, ins, wr = fm("TiangListrik", (170, 168, 160), haze, polish=True), fm("Isolator", (90, 90, 96), haze), fm("KabelListrik", (24, 24, 26), haze, rough=.5)
    xs = [x0 + i * step for i in range(int((x1 - x0) / step) + 1)]
    ps = []
    for x in xs:
        ps.append(LB.tube("p", [V((x, y, 0)), V((x, y, h))], lambda t: .16 - .06 * t, pm, 2, 10, col=col))
        ps.append(bx("a", (x, y, h - .4), (.1, 1.6, .1), ins, col))
        for dy in (-.7, 0, .7):
            ps.append(LB.tube("i", [V((x, y + dy, h - .35)), V((x, y + dy, h - .2))], .04, ins, 2, 6, col=col))
        ps.append(bx("trafo", (x, y + .3, h - 1.8), (.5, .45, .7), ins, col) if rnd.random() < .25 else bx("box", (x, y + .15, 3.2), (.25, .15, .35), ins, col))
    for a, b in zip(xs, xs[1:]):
        for dy, zz, sag in ((-.7, h - .2, .45), (0, h - .2, .45), (.7, h - .2, .45), (.25, h - 2.2, .8), (-.2, h - 2.5, 1.0)):
            pts = [V((a + (b - a) * t, y + dy, zz - sag * 4 * t * (1 - t))) for t in [j / 12 for j in range(13)]]
            ps.append(LB.tube("w", pts, .014, wr, 12, 4, col=col))
    return P(LB.join(n, ps))


def tandon(n, c, col, haze=0., color=(232, 130, 40)):
    """Tandon air di atas menara besi."""
    tm, st = fm("Tandon", color, haze), fm("MenaraBesi", (70, 74, 80), haze, polish=True)
    x, y, z = c
    ps = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            ps.append(LB.tube("k", [V((x + sx * .7, y + sy * .7, z)), V((x + sx * .55, y + sy * .55, z + 4.0))], .05, st, 2, 6, col=col))
    for zz in (1.3, 2.6, 4.0):
        ps.append(bx("r", (x, y, z + zz), (1.3, 1.3, .08), st, col))
    ps.append(LB.tube("t", [V((x, y, z + 4.05)), V((x, y, z + 5.4))], lambda t: .6 + .05 * math.sin(t * math.pi), tm, 6, 20, col=col))
    ps.append(LB.ellip("tt", (x, y, z + 5.4), (.62, .62, .18), tm, col, seg=20))
    return P(LB.join(n, ps))


def tower(n, c, h, col, haze=.3):
    """Menara BTS rangka (generik, tanpa logo)."""
    st, rd, wh = fm("BTSBesi", (150, 154, 160), haze), fm("BTSMerah", (200, 50, 40), haze), fm("BTSPutih", (240, 240, 236), haze)
    x, y, z = c
    ps = []
    w0, w1 = 2.2, .6
    leg = lambda sx, sy, t: V((x + sx * (w0 + (w1 - w0) * t), y + sy * (w0 + (w1 - w0) * t), z + h * t))
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for sx, sy in corners:
        ps.append(LB.tube("l", [leg(sx, sy, 0), leg(sx, sy, 1)], .07, st, 2, 6, col=col))
    k = 10
    for i in range(k):
        t0, t1 = i / k, (i + 1) / k
        for j in range(4):
            a, b = corners[j], corners[(j + 1) % 4]
            ps.append(LB.tube("x", [leg(*a, t0), leg(*b, t1)], .03, st, 2, 4, col=col))
            ps.append(LB.tube("h", [leg(*a, t1), leg(*b, t1)], .03, st, 2, 4, col=col))
    for i in range(3):
        a = TAU * i / 3
        ps.append(bx("ant", (x + math.cos(a) * .7, y + math.sin(a) * .7, z + h - .8), (.25, .1, 1.4), wh, col))
    for i, zz in enumerate((h * .85, h * .9, h * .95)):
        ps.append(LB.tube("pita", [V((x, y, z + zz)), V((x, y, z + zz + h * .05))], (w1 + .15) if i % 2 == 0 else .01, rd if i % 2 == 0 else wh, 2, 8, col=col))
    ps.append(LB.tube("tiang", [V((x, y, z + h)), V((x, y, z + h + 3))], .06, st, 2, 6, col=col))
    return P(LB.join(n, ps))


def mountains(n, specs, col, haze=.62):
    """Gunung/bukit jauh. specs: [(x, y, lebar, tinggi, warna)]."""
    out = []
    for i, (x, y, w, h, c) in enumerate(specs):
        o = LB.ellip(f"{n}_{i}", (x, y, -h * .12), (w, w * .45, h), fm("Gunung", c, haze), col, seg=48)
        lumpy(o, h * .07, w * .25)
        out.append(no_shadow(P(o)))
    return out


def clouds(n, pts, col, color=(255, 255, 255)):
    m = fm("Awan", color, 0, rough=1, emit=.35)
    out = []
    for i, (x, y, z, s) in enumerate(pts):
        ps = []
        for j in range(6):
            q = V((x + rnd.uniform(-1.6, 1.6) * s, y + rnd.uniform(-.4, .4) * s, z + rnd.uniform(-.2, .4) * s))
            ps.append(lumpy(LB.ellip("c", q, (rnd.uniform(.9, 1.5) * s, .8 * s, rnd.uniform(.5, .8) * s), m, col, seg=16), .25 * s, .5 * s))
        out.append(no_shadow(P(LB.join(f"{n}_{i}", ps))))
    return out


def boundary_wall(n, pts, h, col, haze=0., color=(210, 204, 190)):
    """Tembok pembatas antar-rumah (polyline datar), dengan kolom tiap 3 m."""
    m, cap = fm("TembokBatas", color, haze, polish=True), fm("TembokBatasTopi", (150, 146, 136), haze)
    ps = []
    for a, b in zip(pts, pts[1:]):
        a, b = V(a), V(b)
        d = b - a
        L_ = d.length
        c = (a + b) / 2
        hor = abs(d.x) > abs(d.y)
        ps.append(bx("w", (c.x, c.y, h / 2), (L_, .15, h) if hor else (.15, L_, h), m, col))
        ps.append(bx("c", (c.x, c.y, h + .05), (L_ + .1, .25, .1) if hor else (.25, L_ + .1, .1), cap, col))
        for i in range(int(L_ / 3) + 1):
            q = a + d * (i * 3 / L_)
            ps.append(bx("k", (q.x, q.y, h / 2 + .05), (.3, .3, h + .1), m, col))
    return P(LB.join(n, ps))


def lamp(n, loc, energy, col, color=(1, .95, .88), size=1., size_y=None, kind="AREA", rot=(0, 0, 0)):
    """Lampu praktis ruangan (area menghadap bawah / point). Ikut set supaya interior tidak bergantung langit."""
    l = bpy.data.lights.new(n, kind)
    l.energy, l.color = energy, color
    if kind == "AREA":
        l.size = size
        if size_y:
            l.shape, l.size_y = "RECTANGLE", size_y
    else:
        l.shadow_soft_size = size
    o = bpy.data.objects.new(n, l)
    col.objects.link(o)
    o.location, o.rotation_euler = loc, rot
    return P(o)
