"""Helper bersama aset batu nisan (jalan di dalam Blender 5.2). Meter, Z atas, depan ke -Y.
Semua kontrol = custom property di <ASET>_Root, digerakkan driver ekspresi sederhana (tanpa auto-run Python)."""
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector as V, noise

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TEX = ROOT / "assets" / "textures"
sys.path.insert(0, str(HERE))
sys.path.insert(1, r"D:\Anim\video\jule-ngecas-pusar\scripts")
from extra_props import clay, sph, cyl, box, tor, empty, srgb  # noqa: E402,F401
R = math.radians


def start():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"
    s.render.fps, s.render.fps_base = 60, 1.0
    s.render.resolution_x, s.render.resolution_y = 1080, 1920
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"


def newcol(n):
    c = bpy.data.collections.new(n)
    bpy.context.scene.collection.children.link(c)
    return c


def prop(root, k, d, desc, lo=0., hi=1.):
    root[k] = float(d)
    root.id_properties_ui(k).update(min=lo, max=hi, soft_min=lo, soft_max=hi, default=float(d), description=desc)


def drv(owner, path, root, expr, index=-1, **vars_):
    """expr memakai nama properti root langsung, mis. drv(o,'scale',root,'0.2+0.8*lumut',0)."""
    fc = owner.driver_add(path, index) if index >= 0 else owner.driver_add(path)
    d = fc.driver
    d.type = "SCRIPTED"
    for k in root.keys():
        if k in expr and isinstance(root[k], float):
            v = d.variables.new()
            v.name = k
            v.targets[0].id = root
            v.targets[0].data_path = f'["{k}"]'
    d.expression = expr
    return fc


def show_if(o, root, cond):
    """Tampil kalau cond benar."""
    for p in ("hide_render", "hide_viewport"):
        drv(o, p, root, f"0 if {cond} else 1")


def bsdf(m):
    return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def img(n):
    return bpy.data.images.get(n) or bpy.data.images.load(str(TEX / n))


def img_mat(name, file, emit=0., rough=.55, alpha=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt, b = m.node_tree, bsdf(m)
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image, t.extension = img(file), "EXTEND"
    t.name = "Gambar"
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Base Color"].default_value = (0, 0, 0, 1)
        b.inputs["Specular IOR Level"].default_value = .02
        nt.links.new(t.outputs[0], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit
    else:
        nt.links.new(t.outputs[0], b.inputs["Base Color"])
    if alpha:
        nt.links.new(t.outputs[1], b.inputs["Alpha"])
        m.surface_render_method = "DITHERED"      # BLENDED hilang di balik air dan kaca aquarium
    return m


def img_mix(name, a, b_, root, expr, emit=0.):
    """Dua gambar, dipilih kontrol root (0 = a, 1 = b_)."""
    m = img_mat(name, a, emit)
    nt, b = m.node_tree, bsdf(m)
    t1 = nt.nodes["Gambar"]
    t2 = nt.nodes.new("ShaderNodeTexImage")
    t2.image, t2.extension = img(b_), "EXTEND"
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    nt.links.new(t1.outputs[0], mx.inputs[6])
    nt.links.new(t2.outputs[0], mx.inputs[7])
    nt.links.new(mx.outputs[2], b.inputs["Emission Color" if emit else "Base Color"])
    drv(mx.inputs[0], "default_value", root, expr)
    return m


def plane(n, loc, w, h, m, col, par=None, rot=(R(90), 0, 0)):
    """Bidang bertekstur; default tegak menghadap -Y."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.name, o.scale = n, (w, h, 1)
    o.data.materials.append(m)
    return relink(o, col, par)


def relink(o, col, par=None):
    for c in list(o.users_collection):
        c.objects.unlink(o)
    col.objects.link(o)
    if par is not None:
        bpy.context.view_layer.update()
        o.parent = par
        o.matrix_parent_inverse = par.matrix_world.inverted()
    return o


def mesh(n, verts, faces, m, col, par=None, smooth=True, uvs=None, local=False):
    me = bpy.data.meshes.new(n)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    if uvs:
        u = me.uv_layers.new(name="UVMap")
        for l in me.loops:
            u.data[l.index].uv = uvs[l.vertex_index]
    me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = smooth
    o = bpy.data.objects.new(n, me)
    col.objects.link(o)
    if par is not None:
        o.parent = par
        if not local:
            bpy.context.view_layer.update()
            o.matrix_parent_inverse = par.matrix_world.inverted()
    return o


def join(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    for o in objs:
        if o.modifiers:
            bpy.context.view_layer.objects.active = o
            for md in list(o.modifiers):
                bpy.ops.object.modifier_apply(modifier=md.name)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)   # wajib: remesh/voxel memakai ruang lokal
    objs[0].name = name
    return objs[0]


def stone(name, a=(168, 170, 176), b=(104, 106, 116), rough=.8, bump=.35, scale=9., vein=False):
    """Batu clay prosedural (koordinat objek)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt, bs = m.node_tree, bsdf(m)
    N, L = nt.nodes.new, nt.links.new
    tc = N("ShaderNodeTexCoord")
    n1 = N("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = scale
    n1.inputs["Detail"].default_value = 6
    L(tc.outputs["Object"], n1.inputs["Vector"])
    rp = N("ShaderNodeValToRGB")
    e = rp.color_ramp.elements
    if vein:
        n1.inputs["Distortion"].default_value = 1.6
        e[0].position, e[0].color = .47, srgb(a)
        x = e.new(.5)
        x.color = srgb(b)
        e[-1].position, e[-1].color = .53, srgb(a)
    else:
        e[0].position, e[0].color = .35, srgb(b)
        e[1].position, e[1].color = .65, srgb(a)
    L(n1.outputs[0], rp.inputs[0])
    L(rp.outputs[0], bs.inputs["Base Color"])
    n2 = N("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = scale * 7
    L(tc.outputs["Object"], n2.inputs["Vector"])
    bp = N("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump
    bp.inputs["Distance"].default_value = .006
    L(n2.outputs[0], bp.inputs["Height"])
    L(bp.outputs[0], bs.inputs["Normal"])
    bs.inputs["Roughness"].default_value = rough
    return m


def trans(name, c, alpha, rough=.1, emit=0.):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = bsdf(m)
    b.inputs["Base Color"].default_value = srgb(c)
    b.inputs["Alpha"].default_value = alpha
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = srgb(c)
        b.inputs["Emission Strength"].default_value = emit
    m.surface_render_method = "BLENDED"
    m.use_transparency_overlap = False
    return m


def curve(n, pts, r, m, col, par=None):
    cu = bpy.data.curves.new(n, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", r, 3, True
    s = cu.splines.new("NURBS")
    s.points.add(len(pts) - 1)
    for p, q in zip(s.points, pts):
        p.co = (*q, 1)
    s.use_endpoint_u, s.order_u = True, min(4, len(pts))
    cu.materials.append(m)
    o = bpy.data.objects.new(n, cu)
    return relink_new(o, col, par)


def relink_new(o, col, par):
    col.objects.link(o)
    if par is not None:
        bpy.context.view_layer.update()
        o.parent = par
        o.matrix_parent_inverse = par.matrix_world.inverted()
    return o


def lamp(n, kind, loc, tgt, e, c, size, col, par=None):
    l = bpy.data.lights.new(n, kind)
    l.energy, l.color = e, c
    if kind == "AREA":
        l.size = size
    else:
        l.shadow_soft_size = size
    o = bpy.data.objects.new(n, l)
    o.location = loc
    if tgt is not None:
        o.rotation_euler = (V(tgt) - V(loc)).to_track_quat("-Z", "Y").to_euler()
    return relink_new(o, col, par)


def save(rel):
    p = ROOT / "assets" / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    for i in bpy.data.images:
        if i.source == "FILE" and not i.packed_file:
            i.pack()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(p), compress=True)
    print("SAVED", p, {c.name: len(c.all_objects) for c in bpy.data.collections})
