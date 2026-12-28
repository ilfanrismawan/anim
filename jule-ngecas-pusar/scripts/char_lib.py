"""Helper mesh, material, dan rig untuk semua karakter project ini (Blender 5.2)."""
import math
from pathlib import Path
import bpy
from mathutils import Euler, Matrix, Vector as V

HERE = Path(__file__).resolve().parent
S = COL = ROOT = OUT = TEX = RIG = None
SEG = {}


def empty(n, loc=(0, 0, 0), col=None, size=.1):
    o = bpy.data.objects.new(n, None)
    o.location = loc
    o.empty_display_size = size
    (col or COL).objects.link(o)
    return o


def setup(coll, root, folder, props):
    """Panggil sekali sebelum `from char_lib import *`. props: {nama: (default, min, keterangan)}"""
    global S, COL, ROOT, OUT, TEX
    OUT = HERE.parent / "assets" / folder
    TEX = OUT / "textures"
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S = bpy.context.scene
    S.render.engine = "BLENDER_EEVEE"
    S.render.fps = 60
    COL = bpy.data.collections.new(coll)
    S.collection.children.link(COL)
    ROOT = empty(root, size=.35)
    for k, (d, lo, desc) in props.items():
        ROOT[k] = float(d)
        ROOT.id_properties_ui(k).update(min=lo, max=1., soft_min=lo, soft_max=1., default=float(d), description=desc)


def subcollection(n):
    c = bpy.data.collections.new(n)
    COL.children.link(c)
    return c


def drive(target, path, prop, lin=None, index=-1):
    """Driver tanpa python (aman walau auto-run mati). lin=(offset, skala)."""
    fc = target.driver_add(path, index) if index >= 0 else target.driver_add(path)
    dr = fc.driver
    dr.type = "AVERAGE"
    v = dr.variables.new()
    v.name = "v"
    v.targets[0].id = ROOT
    v.targets[0].data_path = f'["{prop}"]'
    if lin:
        for m in list(fc.modifiers):
            fc.modifiers.remove(m)
        fc.modifiers.new("GENERATOR").coefficients = lin


# ---------------------------------------------------------------- material
def srgb(c):
    return tuple((x / 255 / 12.92 if x / 255 <= .04045 else ((x / 255 + .055) / 1.055) ** 2.4) for x in c) + (1,)


def mat(n, c, rough=.66, metal=0, sss=0, bump=.07, scale=60, coat=0, emit=None):
    m = bpy.data.materials.new(n)
    m.use_nodes = True
    m.diffuse_color = srgb(c)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    i = b.inputs
    i["Base Color"].default_value = srgb(c)
    i["Roughness"].default_value = rough
    i["Metallic"].default_value = metal
    i["Coat Weight"].default_value = coat
    i["Coat Roughness"].default_value = .12
    if sss:
        i["Subsurface Weight"].default_value = sss
        i["Subsurface Radius"].default_value = (.6, .35, .45)
        i["Subsurface Scale"].default_value = .012
    if emit:
        i["Emission Color"].default_value = srgb(c)
        i["Emission Strength"].default_value = emit
    if bump:
        N = nt.nodes.new
        L = nt.links.new
        tc, nz, vo, ma, bp = N("ShaderNodeTexCoord"), N("ShaderNodeTexNoise"), N("ShaderNodeTexVoronoi"), N("ShaderNodeMath"), N("ShaderNodeBump")
        nz.inputs["Scale"].default_value = scale
        nz.inputs["Detail"].default_value = 4
        vo.inputs["Scale"].default_value = scale * 2.2
        ma.operation = "MULTIPLY_ADD"
        ma.inputs[1].default_value = .35
        bp.inputs["Strength"].default_value = bump
        bp.inputs["Distance"].default_value = .012
        L(tc.outputs["Object"], nz.inputs["Vector"])
        L(tc.outputs["Object"], vo.inputs["Vector"])
        L(vo.outputs["Distance"], ma.inputs[0])
        L(nz.outputs[0], ma.inputs[2])
        L(ma.outputs[0], bp.inputs["Height"])
        L(bp.outputs["Normal"], i["Normal"])
    return m


def img_node(m, f):
    nt = m.node_tree
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(str(TEX / f))
    t.extension = "EXTEND"
    u = nt.nodes.new("ShaderNodeUVMap")
    u.uv_map = "UVMap"
    nt.links.new(u.outputs[0], t.inputs[0])
    return t, u


# ---------------------------------------------------------------- mesh
def mesh(n, vs, fs, ms, col=None, fm=None):
    me = bpy.data.meshes.new(n)
    me.from_pydata([tuple(v) for v in vs], [], fs)
    me.update()
    for m in (ms if isinstance(ms, (list, tuple)) else [ms]):
        me.materials.append(m)
    o = bpy.data.objects.new(n, me)
    (col or COL).objects.link(o)
    for i, p in enumerate(me.polygons):
        p.use_smooth = True
        if fm:
            p.material_index = fm[i]
    return o


def normals(o):
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()


def mod(o, t, ap=False, **k):
    m = o.modifiers.new(t.title(), t)
    for a, v in k.items():
        setattr(m, a, v)
    if ap:
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier=m.name)
    return m


def weld(o):
    mod(o, "WELD", True, merge_threshold=1e-5)


def ellip(n, c, r, m, col=None, rot=None, seg=32):
    vs, fs, rg = [], [], seg // 2
    for i in range(rg + 1):
        a = math.pi * i / rg
        for j in range(seg):
            b = 2 * math.pi * j / seg
            p = V((r[0] * math.sin(a) * math.cos(b), r[1] * math.sin(a) * math.sin(b), r[2] * math.cos(a)))
            vs.append((rot @ p if rot else p) + V(c))
    fs = wrap(rg, seg)
    o = mesh(n, vs, fs, m, col)
    weld(o)
    return o


def grid(nu, nv, off=0):
    return [(off + i * (nv + 1) + j, off + i * (nv + 1) + j + 1, off + (i + 1) * (nv + 1) + j + 1, off + (i + 1) * (nv + 1) + j)
            for i in range(nu) for j in range(nv)]


def wrap(nu, n, off=0):
    """nu baris kuad di antara cincin tertutup n titik."""
    return [(off + i * n + j, off + (i + 1) * n + j, off + (i + 1) * n + (j + 1) % n, off + i * n + (j + 1) % n)
            for i in range(nu) for j in range(n)]


def cr(P, t):
    """Catmull-Rom, t 0..1"""
    n = len(P) - 1
    x = min(max(t, 0) * n, n - 1e-6)
    i = int(x)
    f = x - i
    a, b, c, d = (P[max(0, min(n, q))] for q in (i - 1, i, i + 1, i + 2))
    return .5 * ((2 * b) + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3)


def tubegeo(P, w, th, out=None, n=24, k=10, off=0):
    """Tabung pipih: w = setengah lebar, th = setengah tebal (arah out)."""
    vs = []
    for i in range(n + 1):
        t = i / n
        p = cr(P, t)
        T = (cr(P, min(1, t + .02)) - cr(P, max(0, t - .02))).normalized()
        o = out(p) if out else V((.3, .9, .2))
        o = (o - T * o.dot(T)).normalized()
        s = T.cross(o)
        for j in range(k):
            a = 2 * math.pi * j / k
            vs.append(p + s * math.cos(a) * w(t) + o * math.sin(a) * th(t))
    fs = wrap(n, k, off)
    fs.append(tuple(off + j for j in range(k))[::-1])
    fs.append(tuple(off + n * k + j for j in range(k)))
    return vs, fs


def tube(n, P, r, m, seg=40, k=14, out=None, col=None, th=None):
    f = r if callable(r) else (lambda t: r)
    vs, fs = tubegeo([V(p) for p in P], f, th or f, out, seg, k)
    o = mesh(n, vs, fs, m, col)
    normals(o)
    return o


def ringcurve(n, pts, r, m, col=None, k=10):
    """Piping tertutup mengikuti titik."""
    c = len(pts)
    ce = sum(pts, V((0, 0, 0))) / c
    vs = []
    for i, p in enumerate(pts):
        T = (pts[(i + 1) % c] - pts[i - 1]).normalized()
        o = p - ce
        o = (o - T * o.dot(T)).normalized()
        s = T.cross(o)
        for j in range(k):
            a = 2 * math.pi * j / k
            vs.append(p + o * math.cos(a) * r + s * math.sin(a) * r)
    fs = [(i * k + j, i * k + (j + 1) % k, ((i + 1) % c) * k + (j + 1) % k, ((i + 1) % c) * k + j) for i in range(c) for j in range(k)]
    o = mesh(n, vs, fs, m, col)
    normals(o)
    return o


def join(n, objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = o.data.name = n
    return o


def chain(n, P, link, r, m):
    P = [V(p) for p in P]
    L = sum((cr(P, (i + 1) / 60) - cr(P, i / 60)).length for i in range(60))
    c = max(3, int(L / (link * 1.45)))
    ob = []
    for i in range(c):
        t = (i + .5) / c
        p = cr(P, t)
        T = (cr(P, min(1, t + .01)) - cr(P, max(0, t - .01))).normalized()
        s = T.cross(V((0, 1, .01))).normalized()
        if not i % 2:
            s = T.cross(s)
        ob.append(ringcurve("c", [p + T * math.cos(a) * link + s * math.sin(a) * link * .55
                                  for a in [2 * math.pi * q / 14 for q in range(14)]], r, m, k=6))
    return join(n, ob)


def keyed(n, fn, fs, ms, keys, fm=None):
    """fn(**param) -> titik; keys {custom_property: param} menjadi shape key ber-driver."""
    o = mesh(n, fn(), fs, ms, fm=fm)
    normals(o)
    o.shape_key_add(name="Basis")
    for prop, par in keys.items():
        sk = o.shape_key_add(name=prop, from_mix=False)
        for v, c in zip(sk.data, fn(**par)):
            v.co = c
        sk.slider_min = -1 if "sway" in prop else 0
        sk.slider_max = 1
        drive(sk, "value", prop)
    return o


def sm(a, b, x):
    t = max(0, min(1, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def prof(tab, z):
    """Interpolasi halus tabel [(z,a,b,c)] menurun."""
    P = [V(q[1:4]) for q in tab]
    for i in range(len(tab) - 1):
        if tab[i][0] >= z >= tab[i + 1][0]:
            t = (tab[i][0] - z) / (tab[i][0] - tab[i + 1][0])
            return cr(P, (i + t) / (len(tab) - 1))
    return P[0] if z > tab[0][0] else P[-1]


# ---------------------------------------------------------------- rig
def skin(o, bones, p=4.):
    g = {b: o.vertex_groups.new(name=b) for b in bones}
    for v in o.data.vertices:
        w = {}
        for b in bones:
            a, e = SEG[b]
            ab = e - a
            t = max(0, min(1, (v.co - a).dot(ab) / ab.length_squared))
            w[b] = 1 / max(1e-4, (v.co - a - ab * t).length) ** p
        s = sum(w.values())
        for b, x in w.items():
            if x / s > .01:
                g[b].add([v.index], x / s, "REPLACE")
    bind(o)


def bind(o):
    o.parent = RIG
    mod(o, "ARMATURE", object=RIG)


def rigid(o, b):
    o.vertex_groups.new(name=b).add(list(range(len(o.data.vertices))), 1, "REPLACE")
    bind(o)


def gz(o, f):
    """Bobot dari fungsi posisi -> {tulang: bobot}."""
    for v in o.data.vertices:
        for b, w in f(v.co).items():
            if w > 0:
                (o.vertex_groups.get(b) or o.vertex_groups.new(name=b)).add([v.index], w, "REPLACE")
    bind(o)


def spinew(c):
    ch = sm(.93, 1.08, c.z)
    pe = 1 - sm(.80, .92, c.z)
    return {"pelvis": pe, "chest": ch, "spine": max(0, 1 - ch - pe)}


# ---------------------------------------------------------------- rig & pose
def new_rig(n):
    global RIG
    ad = bpy.data.armatures.new(n)
    RIG = bpy.data.objects.new(n, ad)
    COL.objects.link(RIG)
    RIG.parent = ROOT
    ad.display_type = "STICK"
    bpy.context.view_layer.objects.active = RIG
    bpy.ops.object.mode_set(mode="EDIT")
    return RIG


def bone(n, h, t, p=None):
    eb = RIG.data.edit_bones
    b = eb.new(n)
    b.head, b.tail = h, t
    SEG[n] = (V(h), V(t))
    if p:
        b.parent = eb[p]


def mir(v, k):
    return V((v[0] * k, v[1], v[2]))


def end_rig():
    bpy.ops.object.mode_set(mode="OBJECT")
    for b in RIG.pose.bones:
        b.rotation_mode = "QUATERNION"


def upd():
    bpy.context.view_layer.update()


def aim(b, d, palm=None):
    """Arahkan tulang ke arah d; palm = arah PUNGGUNG tangan."""
    upd()
    pb = RIG.pose.bones[b]
    d = V(d).normalized()
    M = (pb.tail - pb.head).normalized().rotation_difference(d).to_matrix() @ pb.matrix.to_3x3()
    if palm is not None:
        now = M @ (RIG.data.bones[b].matrix_local.to_3x3().inverted() @ V((1 if b.endswith("L") else -1, 0, 0)))
        r = V(palm)
        r = (r - d * r.dot(d)).normalized()
        now = (now - d * now.dot(d)).normalized()
        M = Matrix.Rotation(math.atan2(now.cross(r).dot(d), now.dot(r)), 3, d) @ M
    M = M.to_4x4()
    M.translation = pb.head
    pb.matrix = M
    upd()


def spin(b, R3):
    upd()
    pb = RIG.pose.bones[b]
    h = pb.head.copy()
    pb.matrix = Matrix.Translation(h) @ R3.to_4x4() @ Matrix.Translation(-h) @ pb.matrix
    upd()


def rot(b, x=0, y=0, z=0):
    spin(b, Euler([math.radians(a) for a in (x, y, z)]).to_matrix())


def curl(s, a1, a2, spread=0):
    """Tekuk jari ke arah telapak (derajat)."""
    for i in range(1, 5):
        for x, a in (("a", a1), ("b", a2)):
            R0 = RIG.pose.bones["hand." + s].matrix.to_3x3() @ RIG.data.bones["hand." + s].matrix_local.to_3x3().inverted()
            spin(f"f{i}{x}.{s}", Matrix.Rotation(math.radians(a * (1 + .1 * (i - 2) * spread)), 3, R0 @ V((0, 1 if s == "L" else -1, 0))))


def store(name):
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    RIG.animation_data_create()
    RIG.animation_data.action = act
    for b in RIG.pose.bones:
        b.keyframe_insert("rotation_quaternion", frame=1)
        b.keyframe_insert("location", frame=1)


def clear():
    if RIG.animation_data:
        RIG.animation_data.action = None
    for b in RIG.pose.bones:
        b.matrix_basis = Matrix()
    upd()


POLISH = True


def finish(fname):
    ROOT["style"] = "clay/stylized; karakter fiksi, bukan kemiripan orang nyata"
    OUT.mkdir(parents=True, exist_ok=True)
    if POLISH:
        from polish_lib import polish_all
        polish_all()
    for i in bpy.data.images:
        if i.source == "FILE":
            i.pack()
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / fname), compress=True)
    print("BUILT", len(COL.all_objects), "objek", sum(len(o.data.polygons) for o in COL.all_objects if o.type == "MESH"), "poligon")
