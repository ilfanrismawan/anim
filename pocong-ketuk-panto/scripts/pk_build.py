"""Shared mesh/material helpers for pocong-ketuk-panto asset builders (copied from ngaca-peuting np_build.py) (copied from ketindihan kt_common.py, fps 60) (Blender 5.2, Eevee)."""
import math
import pathlib

import bmesh
import bpy
from mathutils import Vector

PROJECT = pathlib.Path(__file__).resolve().parents[1]
ASSETS = PROJECT / "assets"


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.unit_settings.system = "METRIC"
    sc.render.fps = 60
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.view_settings.view_transform = "AgX"
    return sc


def collection(name, parent=None):
    c = bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(c)
    return c


def _link(obj, coll):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    coll.objects.link(obj)
    return obj


def empty(name, coll, loc=(0, 0, 0), parent=None, kind="PLAIN_AXES", size=0.5):
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = kind
    e.empty_display_size = size
    e.location = loc
    coll.objects.link(e)
    if parent:
        e.parent = parent
    return e


def prim(kind, name, coll, parent=None, smooth=True, **kw):
    ops = {
        "cube": bpy.ops.mesh.primitive_cube_add,
        "sphere": bpy.ops.mesh.primitive_uv_sphere_add,
        "ico": bpy.ops.mesh.primitive_ico_sphere_add,
        "cyl": bpy.ops.mesh.primitive_cylinder_add,
        "cone": bpy.ops.mesh.primitive_cone_add,
        "torus": bpy.ops.mesh.primitive_torus_add,
        "plane": bpy.ops.mesh.primitive_plane_add,
        "circle": bpy.ops.mesh.primitive_circle_add,
    }
    ops[kind](**kw)
    o = bpy.context.active_object
    o.name = name
    o.data.name = name
    _link(o, coll)
    if smooth and kind not in ("cube", "plane"):
        for p in o.data.polygons:
            p.use_smooth = True
    if parent:
        keep_parent(o, parent)
    return o


def keep_parent(o, parent):
    bpy.context.view_layer.update()
    mw = o.matrix_world.copy()
    o.parent = parent
    o.matrix_world = mw


def set_smooth(o, on=True):
    for p in o.data.polygons:
        p.use_smooth = on


def subsurf(o, levels=2, render=None):
    m = o.modifiers.new("Subsurf", "SUBSURF")
    m.levels = levels
    m.render_levels = render if render is not None else levels
    return m


def bevel(o, width=0.02, segments=3):
    m = o.modifiers.new("Bevel", "BEVEL")
    m.width = width
    m.segments = segments
    m.limit_method = "ANGLE"
    return m


def apply_scale(o):
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)


def ellipsoid_between(name, coll, p0, p1, radius, mat=None, parent=None, segs=32):
    """Smooth limb-like ellipsoid whose long axis spans p0 -> p1."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    o = prim("sphere", name, coll, segments=segs, ring_count=segs // 2, radius=1.0,
             location=(p0 + p1) / 2)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = d.to_track_quat("Z", "Y")
    o.scale = (radius, radius, d.length / 2 + radius * 0.35)
    if mat:
        assign(o, mat)
    if parent:
        keep_parent(o, parent)
    return o


def assign(o, mat):
    if o.data.materials:
        o.data.materials[0] = mat
    else:
        o.data.materials.append(mat)
    return o


def principled(name, color=(0.8, 0.8, 0.8), rough=0.5, metal=0.0, emit=None, emit_strength=0.0,
               alpha=1.0, transmission=0.0, coat=0.0, ior=1.45):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["IOR"].default_value = ior
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = emit_strength
    if transmission:
        b.inputs["Transmission Weight"].default_value = transmission
    if coat:
        b.inputs["Coat Weight"].default_value = coat
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
        m.surface_render_method = "BLENDED"
    m.diffuse_color = (*color, 1)
    return m


def node(nt, kind, name=None, loc=(0, 0), **inputs):
    n = nt.nodes.new(kind)
    if name:
        n.name = n.label = name
    n.location = loc
    for k, v in inputs.items():
        n.inputs[k].default_value = v
    return n


def ramp(nt, stops, name=None, loc=(0, 0), interp="LINEAR"):
    r = nt.nodes.new("ShaderNodeValToRGB")
    if name:
        r.name = r.label = name
    r.location = loc
    cr = r.color_ramp
    cr.interpolation = interp
    while len(cr.elements) > 1:
        cr.elements.remove(cr.elements[-1])
    cr.elements[0].position = stops[0][0]
    cr.elements[0].color = (*stops[0][1], 1) if len(stops[0][1]) == 3 else stops[0][1]
    for pos, col in stops[1:]:
        e = cr.elements.new(pos)
        e.color = (*col, 1) if len(col) == 3 else col
    return r


def prop(o, key, value, desc, mn=None, mx=None, subtype=None):
    o[key] = value
    ui = o.id_properties_ui(key)
    kw = {"description": desc}
    if mn is not None:
        kw["min"] = mn
    if mx is not None:
        kw["max"] = mx
    if subtype:
        kw["subtype"] = subtype
    ui.update(**kw)


def drive(target, path, index, src, src_prop, expr="var"):
    fc = target.driver_add(path, index) if index is not None else target.driver_add(path)
    d = fc.driver
    d.type = "SCRIPTED"
    v = d.variables.new()
    v.name = "var"
    v.type = "SINGLE_PROP"
    v.targets[0].id = src
    v.targets[0].data_path = f'["{src_prop}"]'
    d.expression = expr
    return fc


def subdivide_long_edges(o, axis, cuts):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    ax = "xyz".index(axis)
    edges = [e for e in bm.edges
             if abs((e.verts[0].co - e.verts[1].co)[ax]) > 1e-6]
    bmesh.ops.subdivide_edges(bm, edges=edges, cuts=cuts, use_grid_fill=False)
    bm.to_mesh(o.data)
    bm.free()


def save(path):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.file.pack_all() if bpy.data.images else None
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True)
    print("SAVED", path)


def stats(coll):
    objs = list(coll.all_objects)
    verts = sum(len(o.data.vertices) for o in objs if o.type == "MESH")
    print(f"STATS {coll.name}: {len(objs)} objects, {verts} base verts")


deg = math.radians


# ---------------------------------------------------------------- clay helpers (from kid_core / build_np_assets)
def clay(name, color, rough=0.68, sss=0.0, bump=0.07, scale=55.0, coat=0.0):
    """Matte plasticine: Noise+Voronoi fingerprint bump, optional light subsurface."""
    m = principled(name, color, rough=rough, coat=coat)
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (0.9, 0.42, 0.28)
        b.inputs["Subsurface Scale"].default_value = 0.015
    tc = node(nt, "ShaderNodeTexCoord", loc=(-900, -300))
    nz = node(nt, "ShaderNodeTexNoise", loc=(-700, -250), Scale=scale, Detail=4.0)
    vo = node(nt, "ShaderNodeTexVoronoi", loc=(-700, -500), Scale=scale * 2.4)
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"]); nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    mx = node(nt, "ShaderNodeMath", loc=(-480, -350)); mx.operation = "MULTIPLY_ADD"
    nt.links.new(vo.outputs["Distance"], mx.inputs[0]); mx.inputs[1].default_value = 0.35; nt.links.new(nz.outputs["Fac"], mx.inputs[2])
    bp = node(nt, "ShaderNodeBump", loc=(-260, -350), Strength=bump, Distance=0.015)
    nt.links.new(mx.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def wood(name, color=(0.30, 0.17, 0.09), scale=6.0, rough=0.55):
    m = principled(name, color, rough=rough)
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = node(nt, "ShaderNodeTexCoord", loc=(-1000, 0))
    wv = node(nt, "ShaderNodeTexWave", loc=(-800, 0), Scale=scale, Distortion=6.0, Detail=3.0)
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    nz = node(nt, "ShaderNodeTexNoise", loc=(-800, -250), Scale=40.0)
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    r = ramp(nt, [(0.0, tuple(c * 0.7 for c in color)), (1.0, tuple(min(1, c * 1.35) for c in color))], loc=(-550, 0))
    nt.links.new(wv.outputs["Fac"], r.inputs["Fac"]); nt.links.new(r.outputs["Color"], b.inputs["Base Color"])
    bp = node(nt, "ShaderNodeBump", loc=(-300, -250), Strength=0.08)
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def fuse(name, coll, parts, voxel=0.006, smooth_iter=12):
    """Join ellipsoid parts [("ell", center, scale) | ("cap", p0, p1, r)], voxel-remesh, smooth -> one clay surface."""
    objs = []
    for p in parts:
        if p[0] == "cap":
            objs.append(ellipsoid_between("_tmp", coll, p[1], p[2], p[3], segs=24))
        else:
            o = prim("sphere", "_tmp", coll, segments=28, ring_count=14, radius=1.0, location=p[1]); o.scale = p[2]
            if len(p) > 3:
                o.rotation_euler = p[3]
            objs.append(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    bpy.ops.object.join()
    o = bpy.context.active_object; o.name = o.data.name = name
    rm = o.modifiers.new("Remesh", "REMESH"); rm.mode = "VOXEL"; rm.voxel_size = voxel; rm.adaptivity = 0.0
    bpy.ops.object.modifier_apply(modifier=rm.name)
    sm = o.modifiers.new("Smooth", "SMOOTH"); sm.factor = 0.6; sm.iterations = smooth_iter
    bpy.ops.object.modifier_apply(modifier=sm.name)
    set_smooth(o)
    return o


def text(name, coll, body, size=0.1, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, align="CENTER", extrude=0.0, parent=None,
         bold=False):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = body; cu.size = size; cu.extrude = extrude
    cu.align_x = align; cu.align_y = "CENTER"
    o = bpy.data.objects.new(name, cu); coll.objects.link(o)
    o.location = loc; o.rotation_euler = rot
    if mat:
        cu.materials.append(mat)
    if parent:
        keep_parent(o, parent)
    return o


def emissive(name, color, strength=1.5):
    """Screen/UI element: black base, colour only in emission (anti-glare, never > 3.0)."""
    m = principled(name, (0, 0, 0), rough=0.25, emit=color, emit_strength=strength)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Specular IOR Level"].default_value = 0.02
    return m


def rounded_rect(name, coll, w, h, r, loc=(0, 0, 0), rot=(0, 0, 0), segs=8):
    """Flat rounded rectangle in its local XY plane (normal +Z)."""
    import math as _m
    bm = bmesh.new()
    pts = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(segs + 1):
            a = _m.radians(a0 + 90 * i / segs)
            pts.append(bm.verts.new((cx + r * _m.cos(a), cy + r * _m.sin(a), 0)))
    bm.faces.new(pts)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); coll.objects.link(o)
    o.location = loc; o.rotation_euler = rot
    return o
