"""Perakit aset: induk selalu dengan posisi lokal eksplisit (tanpa matrix_parent_inverse), jadi aman dipakai bersama driver."""
import lib_trio as T
from lib_trio import *  # noqa
POS = {}


def pas(o, par):
    if par is not None:
        o.parent = par
        o.matrix_parent_inverse.identity()
        o.location = V(o.location) - POS[par.name]
    return o


def sph(n, loc, s, m, col, par=None, seg=32, rot=None):
    o = pas(T.sph(n, loc, s, m, col, None, seg), par)
    if rot:
        o.rotation_euler = rot
    return o


def cyl(n, loc, r, d, m, col, rot=(0, 0, 0), par=None, seg=24): return pas(T.cyl(n, loc, r, d, m, col, rot, None, seg), par)  # noqa: E704
def box(n, loc, s, m, col, par=None, bev=.01, rot=(0, 0, 0)): return pas(T.box(n, loc, s, m, col, None, bev, rot), par)  # noqa: E704
def tor(n, loc, a, b, m, col, rot=(0, 0, 0), par=None): return pas(T.tor(n, loc, a, b, m, col, rot, None), par)  # noqa: E704


def empty(n, loc, col, par=None):
    e = T.empty(n, loc, col, None)
    POS[e.name] = V(loc)
    return pas(e, par)


def vas(n, loc, prof, m, col, par=None, seg=48):
    o = T.putar(n, prof, m, col, None, seg)
    o.location = loc
    return pas(o, par)


def bantal(n, loc, s, m, col, par=None, e=.38, seg=40):
    """Balok empuk (superelips) berukuran s, untuk tas dan benda kain."""
    f = lambda v, p: math.copysign(abs(v) ** p, v)  # noqa: E731
    A, vs, fs = seg // 2, [], []
    for i in range(A + 1):
        t = math.pi * (i / A - .5)
        for j in range(seg):
            a = math.tau * j / seg
            vs.append((s[0] / 2 * f(math.cos(t), e) * f(math.cos(a), e), s[1] / 2 * f(math.cos(t), e) * f(math.sin(a), e), s[2] / 2 * f(math.sin(t), e)))
    for i in range(A):
        for j in range(seg):
            fs.append((i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j))
    o = mesh(n, vs, fs, m, col)
    o.location = loc
    return pas(o, par)


def teks(n, kata, loc, ukuran, m, col, par=None, rot=(R(90), 0, 0), rata="CENTER"):
    cu = bpy.data.curves.new(n, "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y, cu.extrude, cu.space_line = kata, ukuran, rata, "CENTER", .0008, 1.3
    cu.materials.append(m)
    o = bpy.data.objects.new(n, cu)
    col.objects.link(o)
    o.location, o.rotation_euler = loc, rot
    return pas(o, par)


def bulu(n, loc, pj, lb, m, col, par=None, rot=(0, 0, 0), lengkung=.3, pangkal=.10):
    """Bulu/daun: pangkal di loc, memanjang +Z lokal, melengkung ke +Y lokal."""
    vs, fs, A, S = [], [], 10, 4
    for i in range(A + 1):
        u = i / A
        w = lb * math.sin(math.pi * min(1, pangkal + u * (1 - pangkal))) ** .7
        for j in range(S + 1):
            q = j / S * 2 - 1
            vs.append((q * w, lengkung * pj * u * u + .10 * abs(q) * w, u * pj * (1 - .35 * lengkung * u)))
    for i in range(A):
        for j in range(S):
            k = i * (S + 1) + j
            fs.append((k, k + 1, k + S + 2, k + S + 1))
    o = mesh(n, vs, fs, m, col)
    md = o.modifiers.new("Tebal", "SOLIDIFY")
    md.thickness = min(.012, lb * .35)
    md.offset = 0
    o.location, o.rotation_euler = loc, rot
    return pas(o, par)


def ik(sh, tgt, pole, L1, L2):
    d = V(tgt) - V(sh)
    n = min(d.length, L1 + L2 - .002)
    d.normalize()
    p = V(pole) - d * V(pole).dot(d)
    p.normalize()
    ca = (L1 * L1 + n * n - L2 * L2) / (2 * L1 * n)
    el = d * (L1 * ca) + p * (L1 * math.sqrt(max(0, 1 - ca * ca)))
    q1 = V((0, 0, -1)).rotation_difference(el)
    return q1.to_euler(), (q1.inverted() @ V((0, 0, -1)).rotation_difference(d * n - el)).to_euler()


def ayam_piala(n, loc, s, m, col, par=None):
    """Siluet ayam jago kecil untuk puncak piala."""
    x, y, z = loc
    G = [T.sph("a", (x, y, z + .10 * s), (.07 * s, .10 * s, .075 * s), m, col, None, 20), T.sph("a", (x, y - .085 * s, z + .20 * s), (.038 * s, .042 * s, .042 * s), m, col, None, 16),
         T.sph("a", (x, y - .06 * s, z + .15 * s), (.036 * s, .045 * s, .06 * s), m, col, None, 16), T.sph("a", (x, y - .135 * s, z + .195 * s), (.012 * s, .026 * s, .012 * s), m, col, None, 10)]
    G += [T.sph("a", (x, y - (.105 - .03 * i) * s, z + (.243 + .006 * (i == 1)) * s), (.010 * s, .018 * s, .020 * s), m, col, None, 10) for i in range(3)]
    G += [T.sph("a", (x + dx * s, y + .115 * s, z + (.17 + .02 * k) * s), (.012 * s, .035 * s, .075 * s), m, col, None, 12) for k, dx in enumerate((-.03, 0, .03))]
    G += [T.cyl("a", (x + dx * s, y, z + .02 * s), .009 * s, .06 * s, m, col, (0, 0, 0), None, 10) for dx in (-.03, .03)]
    for o in G:
        o.data = o.data.copy()
    o = T.join(G, n)
    bpy.context.view_layer.update()
    return pas(o, par)


def piala(n, loc, s, m, dasar, col, par=None):
    """Piala bertelinga dengan ayam di puncak; tinggi total ±0,62*s m. Mengembalikan daftar objek."""
    x, y, z = loc
    A = [T.box(n + "_Dasar", (x, y, z + .04 * s), (.17 * s, .17 * s, .08 * s), dasar, col, None, .008 * s)]
    c = T.putar(n + "_Cawan", [(0, .08), (.055, .08), (.055, .095), (.018, .12), (.016, .17), (.03, .185), (.075, .23), (.098, .31), (.104, .375), (.095, .378), (.085, .32), (0, .30)], m, col, None, 40)
    c.scale, c.location = (s, s, s), (x, y, z)
    A += [c] + [T.tor(n + f"_Telinga{k}", (x + k * .115 * s, y, z + .305 * s), .042 * s, .009 * s, m, col, (R(90), 0, 0)) for k in (-1, 1)]
    a = ayam_piala(n + "_Ayam", (x, y, z + .355 * s), s * 1.05, m, col)
    a.rotation_euler.z = R(-62)                                  # serong supaya siluet ayam terbaca
    A.append(a)
    return [pas(o, par) for o in A]
