"""Sundel Bolong Baddie -> assets/sundel_baddie/CHR_Sundel_Baddie.blend

blender -b --factory-startup -P scripts/build_sundel_baddie.py
Meter, Z atas, wajah ke -Y. Semua kontrol ada di custom property SUNDEL_Root (daftar di bawah).
Jalankan paint_sundel_textures.py dulu kalau bentuk mata/bibir di sundel_face.py berubah."""
import sys
import random
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh
from mathutils.bvhtree import BVHTree
import char_lib as LB
from sundel_face import eye, brow, lip, LIP_Z

LB.setup("CHR_Sundel_Baddie", "SUNDEL_Root", "sundel_baddie", dict(
    blink=(.30, 0., "kelopak: 0 melotot, 1 tertutup"), mouth_open=(0., 0., "mulut terbuka"),
    creepy_smile=(0., 0., "senyum melebar tidak wajar"), ghost_eyes=(0., 0., "0 softlens abu, 1 hitam penuh"),
    brow_angry=(0., 0., "alis menukik"), hair_reveal=(0., 0., "rambut belakang tersibak, lubang terlihat"),
    hair_sway=(0., -1., "rambut terayun"), hair_float=(0., 0., "rambut melayang"), skirt_sway=(0., -1., "rok terayun"),
    look_x=(0., -1., "lirikan"), look_y=(0., -1., "lirikan"), hole_glow=(0., 0., "bara redup di dalam lubang")))
from char_lib import *
HCOL = subcollection("PROP_Helm_Bogo")

H = V((0, 0, 1.50))                    # pusat kepala
HOLE = V((0, .115, 1.045))             # pusat lubang punggung
HR = (.078, .098)                      # radius lubang (x, z)
SIDES = (("L", 1), ("R", -1))
TAU = 2 * math.pi

# ================================================================ material
SKIN = mat("MAT_Sundel_Skin", (206, 192, 198), .58, sss=.12, bump=.035)
FACE = mat("MAT_Sundel_FaceMakeup", (206, 192, 198), .50, sss=.10, bump=.02)
HAIR = mat("MAT_Sundel_Hair", (13, 11, 15), .34, bump=0, coat=.35)
STREAK = mat("MAT_Sundel_HairStreak", (128, 16, 34), .36, bump=0, coat=.3)
GOWN = mat("MAT_Sundel_Gown", (232, 226, 218), .78, sss=.05, bump=.10, scale=70)
JACK = mat("MAT_Sundel_JacketCherry", (92, 12, 28), .34, bump=.14, scale=46, coat=.45)
JTRIM = mat("MAT_Sundel_JacketTrim", (58, 7, 18), .4, bump=.08, coat=.3)
BLACK = mat("MAT_Sundel_BlackLeather", (20, 18, 22), .36, bump=.10, coat=.35)
SOLE = mat("MAT_Sundel_Sole", (30, 28, 32), .7)
SILV = mat("MAT_Sundel_Silver", (214, 214, 222), .2, metal=1, bump=0)
NAIL = mat("MAT_Sundel_Nail", (120, 8, 28), .1, bump=0, coat=1)
LIPM = mat("MAT_Sundel_LipGloss", (150, 30, 52), .16, bump=0, coat=1, sss=.05)
LINER = mat("MAT_Sundel_LipLiner", (52, 12, 24), .42, bump=0, coat=.3)
LASH = mat("MAT_Sundel_Lash", (8, 6, 8), .5, bump=0)
BROW = mat("MAT_Sundel_Brow", (24, 14, 18), .7, bump=.05, scale=200)
LID = mat("MAT_Sundel_LidShadow", (74, 18, 34), .38, bump=0, coat=.25)
MOUTH = mat("MAT_Sundel_MouthVoid", (14, 3, 7), .8, bump=0)
TEETH = mat("MAT_Sundel_Teeth", (226, 220, 206), .3, bump=0, coat=.5)
CATCH = mat("MAT_Sundel_Catchlight", (255, 255, 255), .2, bump=0, emit=1.6)
PETAL = mat("MAT_Melati_Petal", (250, 248, 238), .6, sss=.2, bump=.03)
CORE = mat("MAT_Melati_Core", (236, 196, 70), .6)
RIBM = mat("MAT_Sundel_Rib", (120, 100, 108), .75, bump=.1)
VOID = mat("MAT_Sundel_HoleVoid", (20, 8, 14), .92, bump=.2, scale=30)
_b = VOID.node_tree.nodes["Principled BSDF"].inputs
_n = VOID.node_tree.nodes
_at, _rp = _n.new("ShaderNodeAttribute"), _n.new("ShaderNodeValToRGB")          # bara hanya di bagian terdalam
_at.attribute_name = "deep"
_rp.color_ramp.elements[0].position, _rp.color_ramp.elements[0].color = .15, (0, 0, 0, 1)
_rp.color_ramp.elements[1].color = (.55, .02, .03, 1)
VOID.node_tree.links.new(_at.outputs["Fac"], _rp.inputs[0])
VOID.node_tree.links.new(_rp.outputs[0], _b["Emission Color"])
_b["Specular IOR Level"].default_value = .1
drive(_b["Emission Strength"], "default_value", "hole_glow")

_t, _ = img_node(FACE, "sundel_face.png")
FACE.node_tree.links.new(_t.outputs[0], FACE.node_tree.nodes["Principled BSDF"].inputs["Base Color"])


def gown_dirt():
    """Kotor di ujung bawah gaun dan di sekitar lubang, dari atribut 'dirt'."""
    nt = GOWN.node_tree
    N, L = nt.nodes.new, nt.links.new
    at, nz, tc, a, s, r = N("ShaderNodeAttribute"), N("ShaderNodeTexNoise"), N("ShaderNodeTexCoord"), N("ShaderNodeMath"), N("ShaderNodeMath"), N("ShaderNodeValToRGB")
    at.attribute_name = "dirt"
    nz.inputs["Scale"].default_value = 14
    nz.inputs["Detail"].default_value = 8
    L(tc.outputs["Object"], nz.inputs["Vector"])
    a.operation = "MULTIPLY_ADD"
    L(nz.outputs[0], a.inputs[0])
    a.inputs[1].default_value = 1.3
    a.inputs[2].default_value = -.65
    L(a.outputs[0], s.inputs[0])
    L(at.outputs["Fac"], s.inputs[1])
    e = r.color_ramp.elements
    e[0].position, e[0].color = .12, srgb((232, 226, 218))
    e[1].position, e[1].color = 1, srgb((58, 48, 50))
    e.new(.5).color = srgb((158, 142, 134))
    L(s.outputs[0], r.inputs[0])
    L(r.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])


gown_dirt()


def softlens():
    m = mat("MAT_Sundel_Softlens", (226, 214, 214), .08, bump=0, coat=1)
    t, u = img_node(m, "sundel_softlens.png")
    nt = m.node_tree
    mp = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(u.outputs[0], mp.inputs[0])
    nt.links.new(mp.outputs[0], t.inputs[0])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    nt.links.new(t.outputs[0], mx.inputs[6])
    mx.inputs[7].default_value = (.002, .001, .002, 1)
    pb = nt.nodes["Principled BSDF"].inputs
    nt.links.new(mx.outputs[2], pb["Base Color"])
    nt.links.new(mx.outputs[2], pb["Emission Color"])
    pb["Emission Strength"].default_value = .10
    drive(mx.inputs[0], "default_value", "ghost_eyes")
    drive(mp.inputs["Location"], "default_value", "look_x", (0, -.17), 0)
    drive(mp.inputs["Location"], "default_value", "look_y", (-.030, -.10), 1)
    return m


EYEM = softlens()

# ================================================================ rig
J = dict(S=V((.152, .005, 1.19)), E=V((.205, .02, .955)), W=V((.232, -.01, .735)), T=V((.24, -.02, .645)))
RIG = new_rig("SUNDEL_Rig")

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
    for i, (dy, L) in enumerate(((-.030, .060), (-.010, .068), (.010, .063), (.028, .050))):
        a = V((.241, -.02 + dy, .655))
        m = a + V((.003, dy * .12, -L * .52))
        e = a + V((.001, dy * .2, -L))
        nm = f"f{i + 1}"
        bone(f"{nm}a.{s}", mir(a, k), mir(m, k), "hand." + s)
        bone(f"{nm}b.{s}", mir(m, k), mir(e, k), f"{nm}a.{s}")
        FINGER[nm + s] = (mir(a, k), mir(m, k), mir(e, k), .0098 - .0006 * i)
    a = V((.232, -.045, .70))
    m = a + V((-.004, -.022, -.024))
    e = m + V((-.003, -.010, -.028))
    bone("tha." + s, mir(a, k), mir(m, k), "hand." + s)
    bone("thb." + s, mir(m, k), mir(e, k), "tha." + s)
    FINGER["th" + s] = (mir(a, k), mir(m, k), mir(e, k), .0112)
    bone("leg." + s, (.062 * k, 0, .72), (.066 * k, 0, .12), "pelvis")
    bone("foot." + s, (.066 * k, 0, .12), (.07 * k, -.11, .05), "leg." + s)
end_rig()

# ================================================================ kepala & wajah


def headpt(d):
    x, y, z = d
    p = V((.163 * x, .158 * y, .192 * z))
    t = max(0, -z)
    p.x *= 1 - .40 * t ** 1.7
    p.y *= 1 - .10 * t ** 2
    if y < 0:
        g = lambda cx, cz, sx, sz: math.exp(-((p.x - cx) / sx) ** 2 - ((p.z - cz) / sz) ** 2)
        two = lambda cx, *r: g(cx, *r) + g(-cx, *r)
        dy = -.020 * g(0, -.050, .0125, .013) - .009 * g(0, -.018, .010, .035) - .007 * two(.0125, -.056, .007, .007)   # hidung
        dy += .007 * two(.066, 0, .034, .022) - .007 * two(.10, -.040, .028, .016) + .008 * two(.085, -.092, .026, .022)  # rongga mata, tulang pipi, pipi tirus
        dy += -.009 * g(0, -.172, .026, .020) - .006 * g(0, LIP_Z, .045, .02) - .004 * g(0, .055, .1, .018)              # dagu, bibir, dahi
        p.y += dy * min(1, -y * 2.5)
    return p + H


ns, nr = 200, 140
vs = [headpt((math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a)))
      for a in [math.pi * i / nr for i in range(nr + 1)] for b in [TAU * j / ns for j in range(ns)]]
fs = wrap(nr, ns)
HEAD = mesh("SUND_Head", vs, fs, [FACE, SKIN])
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
for s, k in SIDES:
    vs, uvs = [], []
    for i in range(NU + 1):
        x, zu, zl = eye(i / NU)
        for j in range(NV + 1):
            z = zl + (zu - zl) * j / NV
            d = max(0, math.sin(math.pi * i / NU) * math.sin(math.pi * j / NV))
            vs.append(F(k * x, z, .0012 + .0085 * d ** .6))
            uvs.append(((k * x - k * .066) / .10 + .5, (z - .004) / .10 + .5))
    o = mesh("SUND_Eye_" + s, vs, grid(NU, NV), EYEM)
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
                vs.append(F(k * x, z, .0030 + .0095 * dome(t, z, zu, zl) + .0012 * j / 8))
        return vs

    def lash(blink=0., k=k):
        vs = []
        for i in range(17):
            t = .10 + .90 * i / 16
            x, zu, zl, z = lidz(t, blink)
            L = (.010 + .020 * t ** 1.4) * (1.12 if i % 2 else .82)
            b = F(k * x, z, .0045 + .0095 * dome(t, z, zu, zl))
            lift = 1 - 1.5 * blink
            for q in range(6):
                f = q / 5
                w = .0021 * (1 - f) ** .7 + .00012
                c = b + V((k * L * f * (.12 + .75 * t), -L * .62 * math.sin(f * 1.5), L * lift * f ** 1.6 * .85))
                vs += [c + V((-w, 0, 0)), c + V((0, -w * .6, w * .5)), c + V((w, 0, 0)), c + V((0, w * .6, -w * .5))]
        return vs

    def browv(brow_angry=0., k=k):
        vs = []
        for i in range(31):
            t = i / 30
            x, z, w = brow(t)
            z += brow_angry * (-.016 * (1 - t) + .007 * t)
            w *= .28 if abs(t - .70) < .022 else 1          # slit
            vs += [F(k * x, z + w * math.cos(a), .0012 + .0034 * math.sin(a) * min(1, w / .005)) for a in [TAU * j / 8 for j in range(8)]]
        return vs

    o = keyed("SUND_Lid_" + s, lid, grid(NU, 8), LID, {"blink": dict(blink=1.)})
    mod(o, "SOLIDIFY", thickness=.0016, offset=0)
    rigid(o, "head")
    rigid(keyed("SUND_Lash_" + s, lash, [f for i in range(17) for f in wrap(5, 4, i * 24)], LASH, {"blink": dict(blink=1.)}), "head")
    rigid(keyed("SUND_Brow_" + s, browv, wrap(30, 8), BROW, {"brow_angry": dict(brow_angry=1.)}), "head")
    rigid(ellip("SUND_Catchlight_" + s, F(k * .066 - .006, .0115, .0112), (.0021, .0008, .0024), CATCH, seg=12), "head")
    rigid(ellip("SUND_Ear_" + s, H + V((k * .160, .008, -.012)), (.018, .026, .038), SKIN), "head")
    c, rr = H + V((k * .176, -.004, -.112)), .056
    rigid(ringcurve("SUND_Hoop_" + s, [c + V((math.sin(a) * rr * .35 * k, math.sin(a) * rr * .94, math.cos(a) * rr)) for a in [TAU * i / 48 for i in range(48)]], .0042, SILV), "head")

N = 40


def lips(mouth_open=0., creepy_smile=0.):
    vs = []
    for top in (1, 0):
        for i in range(N + 1):
            s = (i / N * 2 - 1) * .995
            x, a, b, c, d = lip(s, creepy_smile, mouth_open)
            hi, lo = (a, b) if top else (c, d)
            puff = .0088 * (1 - abs(s) ** 3) + .0012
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
            h = min(.013, max(0, (b - c) * .8)) * (1.25 if i in (3, 8) else 1)
            vs += [F(x, b + .001 - h * j / 3 * (1 - .06 * abs(e - 2)), .0022 + .0012 * math.sin(math.pi * e / 4)) for j in range(4)]
    return vs


MK = {"mouth_open": dict(mouth_open=1.), "creepy_smile": dict(creepy_smile=1.)}
rigid(keyed("SUND_Lips", lips, grid(N, 8) + grid(N, 8, (N + 1) * 9), [LIPM, LINER], MK, fm=[int(j == 0) for i in range(N) for j in range(8)] + [int(j == 7) for i in range(N) for j in range(8)]), "head")
rigid(keyed("SUND_MouthVoid", cav, grid(N, 4), MOUTH, MK), "head")
rigid(keyed("SUND_Teeth", teeth, [f for i in range(12) for f in grid(4, 3, i * 20)], TEETH, MK), "head")
skin(tube("SUND_Neck", [(0, .012, 1.17), (0, .010, 1.25), (0, .006, 1.33), (0, .004, 1.40)], lambda t: .046 - .004 * math.sin(math.pi * t), SKIN), ["chest", "neck", "head"], 3)

# ================================================================ gaun & lubang
BODY = [(1.262, .047, .046, .010), (1.235, .070, .056, .008), (1.205, .118, .072, .004), (1.16, .140, .088, 0), (1.10, .136, .098, -.004),
        (1.03, .118, .090, 0), (.95, .094, .078, .002), (.90, .090, .076, .002), (.83, .112, .094, .004), (.76, .133, .110, .006), (.66, .134, .112, .006),
        (.52, .118, .104, .008), (.42, .116, .106, .014), (.30, .150, .140, .030), (.18, .205, .195, .060), (.07, .262, .262, .100)]


def bodypt(z, a, off=0):
    p = prof(BODY, z)
    return V(((p.x + off) * math.cos(a), (p.y + off) * math.sin(a) + p.z, z))


def front(x, z, off):
    e = prof(BODY, z)
    return V((x, e.z - (e.y + off) * math.sqrt(max(0, 1 - (x / (e.x + off)) ** 2)), z))


def cut(o, k=1.):
    """Lubangi punggung berbentuk elips lalu rapikan tepinya."""
    q = lambda c: math.sqrt((c.x / HR[0]) ** 2 + ((c.z - HOLE.z) / HR[1]) ** 2) / k
    bm = bmesh.new()
    bm.from_mesh(o.data)
    near = [e for e in bm.edges if all(v.co.y > 0 and q(v.co) < 1.45 for v in e.verts)]
    bmesh.ops.subdivide_edges(bm, edges=near, cuts=3, use_grid_fill=True)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().y > 0 and q(f.calc_center_median()) < 1], context="FACES")
    for v in bm.verts:
        if v.is_boundary and v.co.y > 0 and .8 < q(v.co) < 1.2:
            r = q(v.co)
            v.co.x /= r
            v.co.z = HOLE.z + (v.co.z - HOLE.z) / r
    bm.to_mesh(o.data)
    bm.free()
    for p in o.data.polygons:
        p.use_smooth = True


nz, na = 90, 144
rnd = random.Random(4)
jag = [rnd.random() for _ in range(na)]
vs = []
for i in range(nz + 1):
    z = 1.262 - (1.262 - .07) * i / nz
    gap = .62 * sm(.50, .16, z) if z < .5 else 0
    for j in range(na + 1):
        a = -math.pi / 2 + gap + (TAU - 2 * gap) * j / na
        low = 1 - sm(.07, .48, z)
        p = bodypt(z, a, low * (.016 * math.sin(a * 11) + .008 * math.sin(a * 23 + 1)))
        if i > nz - 8:
            p.z += .085 * ((i - nz + 8) / 8) * jag[j % na] ** 2 * (1 if j % 3 else .2)
        vs.append(p)
G = mesh("SUND_Gown", vs, grid(nz, na), GOWN)
weld(G)
normals(G)
cut(G)
at = G.data.attributes.new("dirt", "FLOAT", "POINT")
for v in G.data.vertices:
    c = v.co
    q = math.sqrt((c.x / HR[0]) ** 2 + ((c.z - HOLE.z) / HR[1]) ** 2) if c.y > 0 else 9
    at.data[v.index].value = max(.85 * (1 - sm(.08, .42, c.z)), .8 * (1 - sm(1., 1.5, q))) + .02
G.shape_key_add(name="Basis")
sk = G.shape_key_add(name="skirt_sway", from_mix=False)
for v in sk.data:
    low = 1 - sm(.07, .48, v.co.z)
    v.co = v.co + V((.055 * low ** 1.3, .012 * low, 0))
sk.slider_min = -1
drive(sk, "value", "skirt_sway")
mod(G, "SOLIDIFY", thickness=.006, offset=1)
gz(G, spinew)

n1, n2 = 64, 22
vs = []
for i in range(n2 + 1):
    t = i / n2
    r = (1 - .10 * t) * max(0, math.cos(t * math.pi / 2)) ** .75
    rip = 1 + .05 * math.sin(t * 26) if i else 1
    for j in range(n1):
        a = TAU * j / n1
        x, z = HR[0] * 1.03 * r * rip * math.cos(a), HOLE.z + HR[1] * 1.03 * r * rip * math.sin(a)
        e = prof(BODY, z)
        vs.append(V((x, e.z + e.y * math.sqrt(max(0, 1 - (x / e.x) ** 2)) + .002 - .155 * t, z)))
CAV = mesh("SUND_Hole_Cavity", vs, wrap(n2, n1), VOID)
at = CAV.data.attributes.new("deep", "FLOAT", "POINT")
for i in range(len(vs)):
    at.data[i].value = (i // n1 / n2) ** 2.5
gz(CAV, spinew)
ribs = [tube("rib", [HOLE + V((k * .070, -.050, z + .012)), HOLE + V((k * .056, -.034, z + .004)), HOLE + V((k * .036, -.034, z - .006)), HOLE + V((k * .018, -.046, z - .012))],
             lambda t: .0062 * (1 - .45 * t), RIBM, 16, 10) for z in (-.055, -.022, .012, .046) for k in (1, -1)]
gz(join("SUND_Hole_Ribs", ribs), spinew)

# ================================================================ jaket crop
nz, na = 44, 120
vs = []
for i in range(nz + 1):
    z = 1.238 - (1.238 - .945) * i / nz
    g = .42 + .42 * sm(1.0, 1.22, z)
    p = prof(BODY, z)
    off = .016 + .012 * (1 - sm(.955, 1.0, z))
    for j in range(na + 1):
        a = -math.pi / 2 + g + (TAU - 2 * g) * j / na
        vs.append(V(((p.x + off) * math.cos(a), (p.y + off) * math.sin(a) + p.z, z)))
JK = mesh("SUND_Jacket", vs, grid(nz, na), JACK)
JB = BVHTree.FromPolygons(vs, grid(nz, na))
normals(JK)
cut(JK, 1.08)
mod(JK, "SOLIDIFY", thickness=.011, offset=1)
mod(JK, "BEVEL", width=.003, segments=2)
gz(JK, spinew)


def back(x, z, off):
    h, n, _, _ = JB.ray_cast(V((x, 1, z)), V((0, -1, 0)))
    if h is None:
        h, n, _, _ = JB.find_nearest(V((x, .12, z)))
    return h + (n if n.y > 0 else -n) * off


def hring(q, off, n):
    return [back(HR[0] * q * math.cos(TAU * i / n), HOLE.z + HR[1] * q * math.sin(TAU * i / n), off) for i in range(n)]


gz(ringcurve("SUND_Hole_Piping", hring(1.12, .010, 72), .0062, BLACK), spinew)
gz(join("SUND_Hole_Grommets", [ringcurve("g", [p + V((math.cos(a) * .0085, 0, math.sin(a) * .0085)) for a in [TAU * i / 20 for i in range(20)]], .0029, SILV)
                               for p in hring(1.30, .0125, 14)]), spinew)
gz(chain("SUND_Hole_Chain", [back(-.10, 1.0, .016), back(-.06, .965, .02), back(0, .952, .024), back(.06, .965, .02), back(.10, 1.0, .016)], .011, .0019, SILV), spinew)

for s, k in SIDES:
    q = [V((k * .066, .030, 1.262)), V((k * .082, -.030, 1.245)), V((k * .072, -.083, 1.195)), V((k * .066, -.104, 1.13)), V((k * .054, -.106, 1.04)), V((k * .048, -.094, .955))]
    gz(tube("SUND_Lapel_" + s, q, lambda t: .030 * max(0, math.sin(math.pi * min(1, .18 + t * .95))) ** .8 + .005, JTRIM, 40, 12, out=lambda p: V((p.x * .6, p.y, 0)), th=lambda t: .0075), spinew)
    gz(tube("SUND_Zip_" + s, [p + V((-k * .014, -.010, 0)) for p in q[2:]], .0030, SILV, 40, 8), spinew)
    Sh, El, Wr, Tp = (mir(J[x], k) for x in "SEWT")
    P = [Sh + V((-k * .040, 0, .030)), Sh + V((k * .012, 0, -.002)), Sh.lerp(El, .5) + V((k * .008, 0, 0)), El, El.lerp(Wr, .5), Wr + V((0, 0, .018))]
    sl = tube("SUND_Sleeve_" + s, P, lambda t: .046 + .016 * math.sin(math.pi * min(1, t * 1.15)) + .0028 * math.sin(t * 34) * sm(.45, .6, t) - .016 * sm(.75, 1, t), JACK, 72, 24)
    skin(sl, ["chest", "upperarm." + s, "forearm." + s], 6)
    rigid(tube("SUND_Cuff_" + s, [Wr + V((0, 0, .040)), Wr + V((0, 0, .026)), Wr + V((0, 0, .010))], lambda t: .044 - .004 * abs(t - .5), JTRIM, 12, 24), "forearm." + s)

    # tangan menyatu + kuku stiletto
    parts = [ellip("h", Wr.lerp(Tp, .50) + V((0, -.002, 0)), (.0165, .040, .048), SKIN), tube("h", [El.lerp(Wr, .6), Wr, Wr.lerp(Tp, .4)], .027, SKIN, 16)]
    nails = []
    for f in ("f1", "f2", "f3", "f4", "th"):
        a, m, e, r = FINGER[f + s]
        parts.append(tube("h", [a.lerp(Wr, .33), a, m, e], lambda t, r=r: r * (1.06 - .28 * t), SKIN, 22, 12))
        parts.append(ellip("h", e, (r * .8,) * 3, SKIN, seg=14))
        d = (e - m).normalized()
        u = V((k, 0, 0)) if f != "th" else V((k * .5, -.85, 0))
        P = [e - d * .011 + u * r * .55, e + u * r * .62 + d * .004, e + d * .020 + u * r * .45, e + d * .042 + u * r * .10]
        nails.append((("thb." if f == "th" else f + "b.") + s, tube("n", P, lambda t, r=r: max(.0009, r * .80 * (1 - t ** 1.8)), NAIL, 18, 12, out=lambda p, u=u: u, th=lambda t: .0024 * (1 - t * .6))))
    hd = join("SUND_Hand_" + s, parts)
    mod(hd, "REMESH", True, mode="VOXEL", voxel_size=.0026)
    mod(hd, "SMOOTH", True, factor=.5, iterations=6)
    for p in hd.data.polygons:
        p.use_smooth = True
    skin(hd, ["forearm." + s, "hand." + s] + [f + x + s for f in ("f1", "f2", "f3", "f4", "th") for x in ("a.", "b.")], 7)
    for i, (bn, nl) in enumerate(nails):
        nl.name = f"SUND_Nail{i + 1}_{s}"
        rigid(nl, bn)

    # kaki & platform boots
    rigid(tube("SUND_Leg_" + s, [(.062 * k, .004, .72), (.066 * k, .004, .45), (.068 * k, .004, .26), (.068 * k, .004, .14)], lambda t: .046 - .004 * t, BLACK), "leg." + s)
    rigid(join("SUND_Boot_" + s, [tube("b", [(.072 * k, .006, .34), (.072 * k, .006, .24), (.072 * k, .004, .12)], lambda t: .056 + .006 * abs(t - .4), BLACK),
                                  ellip("b", (.074 * k, -.050, .108), (.054, .098, .058), BLACK), ellip("b", (.073 * k, .012, .115), (.052, .056, .07), BLACK)]), "foot." + s)
    sq = lambda c: math.copysign(abs(c) ** .72, c)
    vv = [V((.074 * k + .062 * e * sq(math.cos(a)), -.030 + .118 * e * sq(math.sin(a)), z)) for z, e in ((0., .97), (.006, 1), (.058, 1), (.068, .97)) for a in [TAU * j / 48 for j in range(48)]]
    so = mesh("SUND_Sole_" + s, vv, wrap(3, 48) + [tuple(range(48))[::-1], tuple(range(144, 192))], SOLE)
    normals(so)
    rigid(so, "foot." + s)
    rigid(join("SUND_BootLaces_" + s, [tube("l", [(.072 * k - .034, -.040 + .004 * i, .165 + .028 * i), (.072 * k, -.060 + .004 * i, .165 + .028 * i + .010 * (-1) ** i), (.072 * k + .034, -.040 + .004 * i, .165 + .028 * i)],
                                            .0034, SILV if i % 2 else SOLE, 12, 8) for i in range(6)]), "foot." + s)

# ================================================================ corset belt, rantai, choker, melati
nz, na = 20, 96
vs = []
for i in range(nz + 1):
    z = .985 - .155 * i / nz
    for j in range(na):
        a = TAU * j / na
        pk = max(0, -math.sin(a)) ** 6
        zz = z - .022 * pk * i / nz + (.016 * pk - .052 * max(0, math.sin(a)) ** .6) * (1 - i / nz)
        vs.append(bodypt(zz, a, .0145 + .002 * math.cos(a * 18)))
CO = mesh("SUND_CorsetBelt", vs, wrap(nz, na), BLACK)
normals(CO)
mod(CO, "SOLIDIFY", thickness=.007, offset=1)
gz(CO, spinew)
bk = []
for i in range(5):
    z = .972 - .030 * i
    for k in (1, -1):
        bk.append(ringcurve("k", [front(k * .016, z, .024) + V((math.cos(a) * .006, 0, math.sin(a) * .006)) for a in [TAU * q / 16 for q in range(16)]], .0021, SILV))
        if i < 4:
            bk.append(tube("k", [front(k * .016, z, .026), front(0, z - .015, .028), front(-k * .016, z - .030, .026)], .0021, SILV, 8, 8))
gz(join("SUND_CorsetLacing", bk), spinew)
for i, (d, lnk) in enumerate(((.075, .012), (.125, .0135))):
    rigid(chain(f"SUND_HipChain_{i + 1}", [front(-.092, .850, .018), front(-.060, .845 - d * .75, .022), front(0, .845 - d, .026), front(.060, .845 - d * .75, .022), front(.092, .850, .018)], lnk, .0022, SILV), "pelvis")


def neckring(n, z, rx, r, m):
    rigid(ringcurve(n, [V((rx * math.cos(a), .008 + rx * math.sin(a), z + .006 * math.sin(a))) for a in [TAU * i / 60 for i in range(60)]], r, m), "neck")


neckring("SUND_Choker", 1.276, .050, .0105, BLACK)
neckring("SUND_ChokerChain", 1.256, .066, .0022, SILV)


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


melati("SUND_Melati_Choker", (0, -.054, 1.270), (0, -1, .15), .017, "neck")
melati("SUND_Melati_Ear1", H + V((.152, -.072, .070)), (.75, -.65, .2), .040, "head")
melati("SUND_Melati_Ear2", H + V((.166, -.030, .030)), (.95, -.3, 0), .029, "head")
melati("SUND_Melati_Ear3", H + V((.140, -.050, .118)), (.6, -.5, .6), .024, "head")

# ================================================================ rambut
HO = H + V((0, .012, .004))
hr = V((.176, .172, .204))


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
        part = .0045 * math.exp(-(math.sin(t) * math.sin(az) / .035) ** 2) * (1 if math.cos(az) > -.2 else 0)      # belah tengah
        st = .0016 * math.sin(az * 34) * math.sin(t)
        vs.append(HO + V((d.x * (hr.x + st), d.y * (hr.y + st), d.z * hr.z)) - d * part)
CAP = mesh("SUND_HairCap", vs, wrap(n2, n1), HAIR)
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


LOCKS = []                              # (titik, lebar, sisi, jenis, merah, fase)
rr = random.Random(21)
for layer, (cnt, k0) in enumerate(((17, 1.005), (14, 1.05))):
    for i in range(cnt):
        u = (i + .5) / cnt if layer else i / (cnt - 1)
        az = math.pi * (.56 + .88 * u)
        xs, bkw = math.sin(az), -math.cos(az)
        Y = .128 + .014 * layer + .012 * bkw
        X = .150 * xs
        end = .50 + .10 * abs(xs) + rr.uniform(-.05, .05)
        P = [onhead(az * .9 + math.pi * .1, .30, .93), onhead(az, .62, .965), onhead(az, 1.0, k0), onhead(az, 1.45, k0), onhead(az, 1.95, k0 + .02),
             V((X * .98, max(.075, Y * .95 * bkw + .045), 1.28)), V((X, Y + .012, 1.17)), V((X, Y + .006, 1.02)), V((X * .96, Y - .004, .86)), V((X * .95, Y + .014, .70)), V((X * .9, Y + .02, end))]
        LOCKS.append((P, (.026 - .004 * layer) * (1 + rr.uniform(-.12, .15)), 1 if xs >= 0 else -1, "back", int(i in (2, 14) and layer == 0), rr.random() * 6))
for k in (1, -1):                       # money piece membingkai wajah
    for q, (dx, w, red, L) in enumerate(((0, .0125, 1, .86), (.013, .0135, 0, .80), (.026, .0145, 0, .90))):
        P = [onhead(k * .12, .74 - .12 * q, .97), onhead(k * .62, .88 - .07 * q, 1.03), onhead(k * 1.02, 1.08, 1.045), V((k * (.162 + dx * .35), -.080 + dx * 1.3, 1.455)),
             V((k * (.160 + dx * .4), -.078 + dx, 1.36)), V((k * (.138 + dx), -.098 + dx * .5, 1.25)), V((k * (.112 + dx * 1.2), -.128 + dx * .5, 1.13)), V((k * (.108 + dx * 1.2), -.126 + dx * .3, 1.0)), V((k * (.116 + dx), -.118, L))]
        LOCKS.append((P, w, k, "front", red, q))


def hairverts(hair_reveal=0., hair_sway=0., hair_float=0.):
    vs = []
    for P, w, side, kind, red, ph in LOCKS:
        Q = []
        for p in P:
            p = p.copy()
            low = 1 - sm(.55, 1.34, p.z)
            if kind == "back":
                r = (1 - sm(1.17, 1.36, p.z)) * hair_reveal
                p.x += (side * (.125 + .175 * abs(p.x)) - p.x) * r
                p.y += .022 * r * (1 - abs(p.x) / .2)
            p.x += hair_sway * .16 * low ** 1.4
            p.y += abs(hair_sway) * .02 * low
            p.x += hair_float * side * low * (.16 + .06 * math.sin(ph))
            p.y += hair_float * low * (.16 if kind == "back" else -.06)
            p.z += hair_float * low * (.26 + .08 * math.sin(ph * 2))
            Q.append(p)
        f = lambda t, w=w: w * min(1, .35 + t * 3) * (1 - sm(.62, 1, t) * .93)
        vs += tubegeo(Q, f, lambda t, f=f: f(t) * .42 + .0006, outh, 44, 10)[0]
    return vs


fs, fm, of = [], [], 0
for L in LOCKS:
    v_, f_ = tubegeo(L[0], lambda t: .01, lambda t: .01, outh, 44, 10, of)
    of += len(v_)
    fs += f_
    fm += [L[4]] * len(f_)
HL = keyed("SUND_HairLong", hairverts, fs, [HAIR, STREAK], {k: {k: 1.} for k in ("hair_reveal", "hair_sway", "hair_float")}, fm=fm)
gz(HL, lambda c: {"head": sm(1.20, 1.36, c.z), "chest": 1 - sm(1.20, 1.36, c.z)})

# ================================================================ helm bogo (bukaan ke -Y)
BLUE = mat("MAT_Bogo_Blue", (62, 132, 196), .2, bump=.02, coat=1)
LIN = mat("MAT_Bogo_Lining", (60, 48, 44), .9)
TRIM = mat("MAT_Bogo_Trim", (112, 72, 48), .5, bump=.1)
VIS = mat("MAT_Bogo_Visor", (40, 60, 70), .05, bump=0, coat=1)
VIS.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .42
VIS.surface_render_method = "BLENDED"
HROOT = empty("HELM_Root", col=HCOL, size=.15)


def hp(az, t, k=1.):
    d = sph(az, t)
    return V((.158 * k * d.x, .172 * k * d.y, .162 * k * d.z))


def hl(az):
    f = abs(math.atan2(math.sin(az), math.cos(az)))
    return 1.20 + .92 * sm(.95, 1.30, f)


n1, n2 = 96, 40
SH = mesh("HELM_Shell", [hp(TAU * j / n1, hl(TAU * j / n1) * i / n2) for i in range(n2 + 1) for j in range(n1)], wrap(n2, n1), [BLUE, LIN], HCOL)
weld(SH)
normals(SH)
mod(SH, "SOLIDIFY", thickness=.018, offset=-1, material_offset=1)
ringcurve("HELM_Trim", [hp(TAU * j / n1, hl(TAU * j / n1), .965) for j in range(n1)], .0095, TRIM, HCOL)
vs = []
for i in range(17):
    for j in range(33):
        az = -1.12 + 2.24 * j / 32
        p = hp(az, 1.02 + .86 * i / 16, 1.03)
        p.y -= .034 * math.cos(az / 1.12 * math.pi / 2) * math.sin(math.pi * min(1, i / 16 * .8 + .15))
        vs.append(p)
mod(mesh("HELM_Visor", vs, grid(16, 32), VIS, HCOL), "SOLIDIFY", thickness=.003)
for k in (1, -1):
    ellip(f"HELM_Button_{k}", (k * .158, -.035, .028), (.008, .016, .016), SILV, HCOL, seg=16)
for i, az in enumerate((-.55, 0, .55)):
    ellip(f"HELM_Snap_{i + 1}", hp(az, 1.0, 1.02), (.009, .006, .009), SILV, HCOL, seg=14)
tube("HELM_Strap", [(.140, -.01, -.075), (.10, -.02, -.135), (0, -.03, -.165), (-.10, -.02, -.135), (-.140, -.01, -.075)], .008, TRIM, 30, 10, out=lambda p: V((p.x, 0, p.z)), col=HCOL, th=lambda t: .0025)
for o in list(HCOL.objects):
    if o is not HROOT:
        o.parent = HROOT
HROOT.parent = RIG
HROOT.parent_type = "BONE"
HROOT.parent_bone = "forearm.L"

# ================================================================ pose
def place_helm(loc, e):
    upd()
    HROOT.matrix_world = Matrix.Translation(V(loc)) @ Euler([math.radians(a) for a in e]).to_matrix().to_4x4()
    upd()


exec((HERE / "sundel_poses.py").read_text(encoding="utf-8"))
finish("CHR_Sundel_Baddie.blend")
