"""Sundel Bolong Baddie v2 (outfit streetwear serba hitam, ref Pinterest 19 Des) -> assets/sundel_baddie_v2/CHR_Sundel_Baddie.blend
Sumber v1 (ep. mie ayam) tidak diubah: ../ketika-maneh-jadi-mie-ayam/scripts/build_sundel_baddie.py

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

LB.setup("CHR_Sundel_Baddie", "SUNDEL_Root", "sundel_baddie_v2", dict(
    blink=(.30, 0., "kelopak: 0 melotot, 1 tertutup"), mouth_open=(0., 0., "mulut terbuka"),
    creepy_smile=(0., 0., "senyum melebar tidak wajar"), ghost_eyes=(0., 0., "0 softlens abu, 1 hitam penuh"),
    brow_angry=(0., 0., "alis menukik"), hair_reveal=(0., 0., "rambut belakang tersibak, lubang terlihat"),
    hair_sway=(0., -1., "rambut terayun"), hair_float=(0., 0., "rambut melayang"), skirt_sway=(0., -1., "flanel pinggang terayun"),
    look_x=(0., -1., "lirikan"), look_y=(0., -1., "lirikan"), hole_glow=(0., 0., "bara redup di dalam lubang")))
from char_lib import *
HCOL = subcollection("PROP_Helm_Bogo")

H = V((0, 0, 1.50))                    # pusat kepala
HOLE = V((0, .095, .985))              # pusat lubang punggung (v2: punggung bawah, di antara crop tee & celana)
HR = (.062, .060)                      # radius lubang (x, z)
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

# ================================================================ badan, lubang punggung (outfit v2: streetwear serba hitam)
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
    """Lubangi punggung DAN perut depan (tembus) berbentuk elips lalu rapikan tepinya."""
    q = lambda c: math.sqrt((c.x / HR[0]) ** 2 + ((c.z - HOLE.z) / HR[1]) ** 2) / k
    bm = bmesh.new()
    bm.from_mesh(o.data)
    near = [e for e in bm.edges if all(q(v.co) < 1.45 for v in e.verts)]
    bmesh.ops.subdivide_edges(bm, edges=near, cuts=3, use_grid_fill=True)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if q(f.calc_center_median()) < 1], context="FACES")
    for v in bm.verts:
        if v.is_boundary and .8 < q(v.co) < 1.2:
            r = q(v.co)
            v.co.x /= r
            v.co.z = HOLE.z + (v.co.z - HOLE.z) / r
    bm.to_mesh(o.data)
    bm.free()
    for p in o.data.polygons:
        p.use_smooth = True


def ringmesh(n, z0, z1, nz, na, offf, m, gap=0.):
    vs = []
    for i in range(nz + 1):
        z = z0 - (z0 - z1) * i / nz
        for j in range(na + 1):
            a = -math.pi / 2 + gap + (TAU - 2 * gap) * j / na
            vs.append(bodypt(z, a, offf(z, a)))
    o = mesh(n, vs, grid(nz, na), m)
    weld(o)
    normals(o)
    return o


# torso kulit (perut & punggung bawah terbuka karena crop tee) + lubang sundel bolong
TOR = ringmesh("SUND_Torso", 1.25, .80, 70, 128, lambda z, a: 0, SKIN)
cut(TOR)
gz(TOR, spinew)
for p in TOR.data.polygons:
    p.use_smooth = True

def backpt(x, z, off):
    e = prof(BODY, z)
    return V((x, e.z + (e.y + off) * math.sqrt(max(0, 1 - (x / (e.x + off)) ** 2)), z))


n1, n2 = 64, 24                                          # terowongan tembus punggung -> perut depan
vs = []
for i in range(n2 + 1):
    t = i / n2
    r = 1.03 * (1 - .10 * math.sin(math.pi * t))
    for j in range(n1):
        a = TAU * j / n1
        rip = 1 + .04 * math.sin(a * 7 + t * 9) * math.sin(math.pi * t)
        x, z = HR[0] * r * rip * math.cos(a), HOLE.z + HR[1] * r * rip * math.sin(a)
        vs.append(backpt(x, z, .001).lerp(front(x, z, .001), t))
CAV = mesh("SUND_Hole_Cavity", vs, wrap(n2, n1), VOID)
at = CAV.data.attributes.new("deep", "FLOAT", "POINT")
for i in range(len(vs)):
    at.data[i].value = math.sin(math.pi * (i // n1) / n2) ** 2
gz(CAV, spinew)
ribs = [tube("rib", [HOLE + V((k * .058, -.030, z + .006)), HOLE + V((k * .052, -.024, z + .002)), HOLE + V((k * .043, -.026, z - .003))],
             lambda t: .0048 * (1 - .45 * t), RIBM, 12, 10) for z in (-.030, -.010, .010, .030) for k in (1, -1)]
gz(join("SUND_Hole_Ribs", ribs), spinew)
gz(ringcurve("SUND_Hole_Rim", [backpt(HR[0] * 1.02 * math.cos(a), HOLE.z + HR[1] * 1.02 * math.sin(a), .001) for a in [TAU * i / 64 for i in range(64)]], .0035, LID), spinew)
gz(ringcurve("SUND_Hole_RimDepan", [front(HR[0] * 1.02 * math.cos(a), HOLE.z + HR[1] * 1.02 * math.sin(a), .001) for a in [TAU * i / 64 for i in range(64)]], .0035, LID), spinew)

# crop baby tee hitam (ref 3) + sablon pudar
TEE = mat("MAT_Sundel_CropTeeHitam", (22, 21, 24), .82, bump=.10, scale=110)
TEEP = mat("MAT_Sundel_SablonPudar", (150, 148, 150), .85, bump=.05, scale=60)
nt = TEEP.node_tree
_tc, _nz, _rp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeValToRGB")
_nz.inputs["Scale"].default_value = 38
_nz.inputs["Detail"].default_value = 10
_rp.color_ramp.elements[0].position, _rp.color_ramp.elements[0].color = .46, srgb((22, 21, 24))
_rp.color_ramp.elements[1].position, _rp.color_ramp.elements[1].color = .56, srgb((170, 168, 170))
nt.links.new(_tc.outputs["Object"], _nz.inputs["Vector"])
nt.links.new(_nz.outputs[0], _rp.inputs[0])
nt.links.new(_rp.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])
TEEP["polished"] = True
TT = ringmesh("SUND_CropTee", 1.262, 1.075, 28, 128, lambda z, a: .010 + .006 * sm(1.12, 1.075, z) * (1 - .6 * max(0, math.sin(a))), TEE)
mod(TT, "SOLIDIFY", thickness=.006, offset=1)
gz(TT, spinew)
pr = []
for i in range(7):
    for j in range(5):
        x, z = -.075 + .025 * i, 1.19 - .024 * j
        if (i * 3 + j * 5) % 7 == 0:
            continue
        pr.append(ellip("p", front(x, z, .0185), (.011, .002, .009), TEEP, seg=10, rot=Matrix.Rotation(-math.asin(max(-1, min(1, x / .14))), 3, "Z")))
gz(join("SUND_TeeSablon", pr), spinew)
rigid(ringcurve("SUND_TeeKerah", [V((.060 * math.cos(a), .010 + .054 * math.sin(a), 1.258 - .016 * max(0, -math.sin(a)))) for a in [TAU * i / 48 for i in range(48)]], .0055, TEE), "chest")

# celana cargo hitam super baggy (ref 1 & 3) + karet boxer putih + sabuk bermata ayam
PANT = mat("MAT_Sundel_CargoHitamPudar", (40, 40, 44), .86, bump=.14, scale=55)
WBAND = mat("MAT_Sundel_KaretPutih", (240, 238, 232), .7, bump=.04, scale=150)
BELT = mat("MAT_Sundel_SabukAbu", (120, 116, 112), .5, bump=.06, coat=.3)
SHO = mat("MAT_Sundel_SneakerPutih", (244, 244, 240), .45, bump=.03, coat=.3)
SHOS = mat("MAT_Sundel_SneakerSol", (232, 228, 220), .6, bump=0)
WB = ringmesh("SUND_KaretBoxer", .905, .875, 3, 128, lambda z, a: .006, WBAND)
gz(WB, spinew)
PU = ringmesh("SUND_CelanaAtas", .878, .70, 12, 128, lambda z, a: .016 + .045 * sm(.86, .70, z), PANT)
mod(PU, "SOLIDIFY", thickness=.006, offset=1)
gz(PU, lambda c: {"pelvis": 1.})
for s, k in SIDES:
    # ujung celana miring: depan berhenti di atas sneaker, samping & belakang menjuntai sampai tanah
    nL, nA, vv = 44, 40, []
    for i in range(nL + 1):
        t = i / nL
        cx, cy = k * (.086 + .024 * min(1, t * 1.6)), .004
        for j in range(nA):
            a = TAU * j / nA
            fr = max(0., -math.sin(a))                                   # 1 = tepat di depan (-Y)
            hem = .012 + .123 * sm(.30, .92, fr)
            z = .74 + (hem - .74) * t
            r = .102 + .030 * t + .010 * math.sin(t * 26) * t + .014 * (1 - fr) * t ** 6
            vv.append(V((cx + r * math.cos(a), cy + r * math.sin(a) * .98, z)))
    lg = mesh("SUND_CelanaKaki_" + s, vv, wrap(nL, nA), PANT)
    normals(lg)
    mod(lg, "SOLIDIFY", thickness=.005, offset=1)
    skin(lg, ["pelvis", "leg." + s], 4)
    rigid(join("SUND_SakuCargo_" + s, [ellip("c", (k * .218, .004, .46), (.022, .075, .085), PANT, seg=16),
                                       ellip("c", (k * .224, .004, .530), (.018, .078, .022), PANT, seg=12),
                                       ellip("c", (k * .236, -.004, .530), (.006, .008, .008), SILV, seg=8)]), "leg." + s)
    rigid(join("SUND_Sneaker_" + s, [ellip("b", (.074 * k, -.050, .080), (.058, .108, .060), SHO, seg=24), ellip("b", (.073 * k, .010, .090), (.054, .060, .066), SHO, seg=20)]), "foot." + s)
    sq = lambda c: math.copysign(abs(c) ** .72, c)
    vv = [V((.074 * k + .064 * e * sq(math.cos(a)), -.034 + .122 * e * sq(math.sin(a)), z)) for z, e in ((0., .97), (.006, 1), (.050, 1), (.060, .97)) for a in [TAU * j / 48 for j in range(48)]]
    so = mesh("SUND_SneakerSol_" + s, vv, wrap(3, 48) + [tuple(range(48))[::-1], tuple(range(144, 192))], SHOS)
    normals(so)
    rigid(so, "foot." + s)
nz_, na_ = 4, 128
BL = ringmesh("SUND_Sabuk", .872, .842, nz_, na_, lambda z, a: .060 + .003 * math.sin(a), BELT)
gz(BL, lambda c: {"pelvis": 1.})
def grom(a0, z, off, r=.0075):
    c = bodypt(z, a0, off)
    t, u = V((-math.sin(a0), math.cos(a0), 0)), V((0, 0, 1))
    return ringcurve("g", [c + t * math.cos(b) * r + u * math.sin(b) * r for b in [TAU * q / 14 for q in range(14)]], .0024, SILV)


gz(join("SUND_SabukMataAyam", [grom(-math.pi / 2 + i * .17, .857, .064) for i in range(-16, 17) if abs(i) > 1]), lambda c: {"pelvis": 1.})
gz(join("SUND_SabukGesper", [ringcurve("g", [bodypt(.857, -math.pi / 2, .070) + V((.028 * math.cos(b), 0, .020 * math.sin(b))) for b in [TAU * q / 24 for q in range(24)]], .0035, SILV)]), lambda c: {"pelvis": 1.})

# kemeja flanel kotak hitam-putih diikat di pinggang (ref 3)
def plaid_mat(n, uv):
    """Kotak-kotak flanel hitam-putih: 2 pita (lebar + garis tipis) di dua arah. uv=True pakai UV, else koordinat objek X/Z."""
    m = mat(n, (230, 230, 226), .85, bump=.08, scale=80)
    nt = m.node_tree
    N_, L_ = nt.nodes.new, nt.links.new
    sx = N_("ShaderNodeSeparateXYZ")
    if uv:
        u = N_("ShaderNodeUVMap")
        u.uv_map = "UVMap"
        L_(u.outputs[0], sx.inputs[0])
        sc = (("X", 22.), ("Y", 13.))
    else:
        tc = N_("ShaderNodeTexCoord")
        L_(tc.outputs["Object"], sx.inputs[0])
        sc = (("X", 14.), ("Z", 14.))
    tot = None
    for comp, k in sc:
        for w, th, wt in ((1., .42, 1.), (1., .80, .35)):          # pita lebar + garis tipis
            mu, fr, lt = N_("ShaderNodeMath"), N_("ShaderNodeMath"), N_("ShaderNodeMath")
            mu.operation, fr.operation, lt.operation = "MULTIPLY", "FRACT", "GREATER_THAN"
            mu.inputs[1].default_value = k * w
            L_(sx.outputs[comp], mu.inputs[0])
            L_(mu.outputs[0], fr.inputs[0])
            lt.inputs[1].default_value = th if wt == 1 else .93
            L_(fr.outputs[0], lt.inputs[0])
            ml = N_("ShaderNodeMath")
            ml.operation = "MULTIPLY"
            ml.inputs[1].default_value = wt
            L_(lt.outputs[0], ml.inputs[0])
            if tot is None:
                tot = ml
            else:
                ad = N_("ShaderNodeMath")
                ad.operation = "ADD"
                L_(tot.outputs[0], ad.inputs[0])
                L_(ml.outputs[0], ad.inputs[1])
                tot = ad
    rpp = N_("ShaderNodeValToRGB")
    e_ = rpp.color_ramp.elements
    rpp.color_ramp.interpolation = "CONSTANT"
    e_[0].position, e_[0].color = 0, srgb((236, 234, 230))
    e_[1].position, e_[1].color = .5, srgb((70, 68, 70))
    e_.new(.9).color = srgb((14, 14, 16))
    mr_ = N_("ShaderNodeMath")
    mr_.operation = "MULTIPLY"
    mr_.inputs[1].default_value = .5
    L_(tot.outputs[0], mr_.inputs[0])
    L_(mr_.outputs[0], rpp.inputs[0])
    L_(rpp.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])
    m["polished"] = True
    return m


PLAID, PLAID2 = plaid_mat("MAT_Sundel_FlanelKotak", True), plaid_mat("MAT_Sundel_FlanelKotakLengan", False)


def flanel(skirt_sway=0.):
    vs = []
    nz, na = 26, 80
    g = .88
    for i in range(nz + 1):
        z = .875 - (.875 - .50) * i / nz
        low = i / nz
        for j in range(na + 1):
            a = -math.pi / 2 + g + (TAU - 2 * g) * j / na
            e = prof(BODY, max(z, .70))
            r = .075 + .05 * low + .012 * math.sin(a * 9) * low
            p = V(((e.x + r) * math.cos(a), (e.y + r) * math.sin(a) + e.z, z))
            p.x += .06 * skirt_sway * low ** 1.3
            p.y += .015 * abs(skirt_sway) * low
            if i == nz:
                p.z += .03 * math.sin(a * 5)
            vs.append(p)
    return vs


FL = keyed("SUND_FlanelPinggang", flanel, grid(26, 80), PLAID, {"skirt_sway": dict(skirt_sway=1.)})
FL.data.shape_keys.key_blocks["skirt_sway"].slider_min = -1
_uv = FL.data.uv_layers.new(name="UVMap")
for l in FL.data.loops:
    q = l.vertex_index
    _uv.data[l.index].uv = ((q % 81) / 80, 1 - (q // 81) / 26)
mod(FL, "SOLIDIFY", thickness=.006, offset=1)
gz(FL, lambda c: {"pelvis": 1 - .6 * sm(.75, .40, c.z), "leg.L": .6 * sm(.75, .40, c.z) * (c.x > 0), "leg.R": .6 * sm(.75, .40, c.z) * (c.x <= 0)})
knot = [ellip("k", front(0, .862, .085), (.040, .024, .030), PLAID2, seg=18)]
for k in (1, -1):
    knot.append(tube("s", [bodypt(.865, -math.pi / 2 + k * .88, .080), bodypt(.866, -math.pi / 2 + k * .45, .086), front(k * .020, .862, .088)], .026, PLAID2, 16, 14))
    knot.append(tube("s", [front(k * .012, .850, .092), front(k * .034, .780, .090), front(k * .042, .690, .095), front(k * .036, .610, .095)],
                     lambda t: .026 * (1 - .25 * t), PLAID2, 20, 14, out=lambda p: V((p.x, 0, 0)), th=lambda t: .010))
gz(join("SUND_FlanelSimpul", knot), lambda c: {"pelvis": 1.})

# lengan: kulit + lengan pendek tee, tangan & kuku stiletto (dari v1)
for s, k in SIDES:
    Sh, El, Wr, Tp = (mir(J[x], k) for x in "SEWT")
    skin(tube("SUND_Arm_" + s, [Sh + V((-k * .02, 0, 0)), El, Wr + V((0, 0, .02))], lambda t: .036 - .010 * t, SKIN, 24, 16), ["chest", "upperarm." + s, "forearm." + s], 6)
    skin(tube("SUND_LenganTee_" + s, [Sh + V((-k * .030, 0, .018)), Sh + V((k * .005, 0, -.004)), Sh.lerp(El, .30)], lambda t: .050 + .004 * t, TEE, 14, 22), ["chest", "upperarm." + s], 6)

for s, k in SIDES:
    Sh, El, Wr, Tp = (mir(J[x], k) for x in "SEWT")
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

# ================================================================ aksesori v2: topi, headphone, tas studded, kalung
CAPM = mat("MAT_Sundel_TopiHitam", (26, 26, 30), .75, bump=.12, scale=90)
HPM = mat("MAT_Sundel_Headphone", (20, 20, 24), .35, bump=0, coat=.4)
BAGM = mat("MAT_Sundel_TasKulit", (18, 18, 20), .32, bump=.12, scale=50, coat=.5)
cap_c = HO + V((0, .006, .006))
cr_ = V((hr.x * 1.075, hr.y * 1.075, hr.z * 1.07))
TILT = Matrix.Rotation(math.radians(-8), 3, "X")
vs = []
for i in range(23):
    t = 1.18 * i / 22
    for j in range(64):
        az = TAU * j / 64
        d = sph(az, t)
        vs.append(cap_c + TILT @ V((d.x * cr_.x, d.y * cr_.y, d.z * cr_.z)))
CP = mesh("SUND_Topi", vs, wrap(22, 64), CAPM)
weld(CP)
normals(CP)
mod(CP, "SOLIDIFY", thickness=.008, offset=-1)
rigid(CP, "head")
rim = [cap_c + TILT @ V((sph(TAU * j / 64, 1.18).x * cr_.x, sph(TAU * j / 64, 1.18).y * cr_.y, sph(TAU * j / 64, 1.18).z * cr_.z)) for j in range(64)]
rigid(ringcurve("SUND_TopiTepi", rim, .006, CAPM), "head")
vs = []
for i in range(9):
    for j in range(25):
        u = j / 24 * 2 - 1
        x = u * .150 * (1 - .25 * (i / 8) ** 2)
        base = cap_c + TILT @ V((x, -cr_.y * math.sqrt(max(0, 1 - (x / cr_.x) ** 2)) * math.sin(1.18), cr_.z * math.cos(1.18)))
        vs.append(base + TILT @ V((0, -.105 * i / 8 * (1 - .35 * u * u), -.018 * (i / 8) - .012 * u * u)))
BR = mesh("SUND_TopiLidah", vs, grid(8, 24), CAPM)
mod(BR, "SOLIDIFY", thickness=.007)
rigid(BR, "head")
rigid(ellip("SUND_TopiKancing", cap_c + TILT @ V((0, 0, cr_.z)), (.014, .014, .007), CAPM, seg=12), "head")
rigid(join("SUND_TopiJahitan", [tube("j", [cap_c + TILT @ V((sph(az, t).x * cr_.x * 1.003, sph(az, t).y * cr_.y * 1.003, sph(az, t).z * cr_.z * 1.003)) for t in [1.15 * q / 10 + .03 for q in range(11)]], .0016, HPM, 12, 5)
                                for az in [TAU * q / 6 for q in range(6)]]), "head")

hp_ = []                                                     # headphone dikalungkan di leher
band = [V((.088 * math.cos(a), .022 + .074 * math.sin(a), 1.226 + .014 * math.sin(a))) for a in [math.radians(d) for d in range(-25, 206, 10)]]
hp_.append(tube("b", band, .010, HPM, 30, 10))
for k in (1, -1):
    c = V((k * .090, -.038, 1.205))
    hp_.append(tube("c", [c + V((0, .012, .018)), c + V((0, -.006, -.010))], .036, HPM, 4, 24))
    hp_.append(tube("c", [c + V((0, -.006, -.010)), c + V((0, -.010, -.016))], .031, SILV, 2, 24))
rigid(join("SUND_Headphone", hp_), "chest")
rigid(chain("SUND_KalungPanjang", [V((-.075, -.030, 1.262)), V((-.062, -.080, 1.205)), V((0, -.116, 1.160)), V((.062, -.080, 1.205)), V((.075, -.030, 1.262))], .011, .0019, SILV), "chest")

bg = [ellip("t", (-.232, .020, .955), (.052, .085, .092), BAGM, seg=28)]           # tas bahu studded (bahu kanan)
for i in range(7):
    for j in range(3):
        a = -1.0 + .33 * i
        bg.append(ellip("s", (-.232 - .052 * math.cos(a) * 1.02, .020 + .085 * math.sin(a) * 1.02 * .0 - .085 * math.sin(a) * 0 + .085 * math.sin(a), .955 + .060 - .045 * j) if False else
                        (-.232 - .053 * math.cos(a), .020 + .086 * math.sin(a) * .9, 1.000 - .040 * j), (.0055, .0055, .0055), SILV, seg=8))
bg.append(tube("str", [(-.215, .010, 1.03), (-.180, .010, 1.15), (-.150, .030, 1.262), (-.110, .070, 1.30), (-.060, .085, 1.27)], .009, BAGM, 30, 8, out=lambda p: V((0, 1, 0)), th=lambda t: .003))
rigid(join("SUND_TasStudded", bg), "chest")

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
