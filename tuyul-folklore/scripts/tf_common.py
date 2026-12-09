"""Shared Blender 5.2.3 LTS Eevee helpers for tuyul-folklore (60 fps, 1080x1920)."""
import math
import pathlib

import bmesh
import bpy
from mathutils import Vector

PROJECT = pathlib.Path(__file__).resolve().parents[1]
ASSETS = PROJECT / "assets"
PREVIEWS = PROJECT / "previews" / "assets"
deg = math.radians


def reset(fps=60, width=1080, height=1920):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.unit_settings.system = "METRIC"
    sc.render.fps = fps
    sc.render.resolution_x = width
    sc.render.resolution_y = height
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Base Contrast"
    return sc


def collection(name, parent=None):
    c = bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(c)
    return c


def link_to(obj, coll):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    coll.objects.link(obj)
    return obj


def keep_parent(obj, parent):
    bpy.context.view_layer.update()
    mw = obj.matrix_world.copy()
    obj.parent = parent
    obj.matrix_world = mw


def empty(name, coll, loc=(0, 0, 0), parent=None, kind="PLAIN_AXES", size=0.35):
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = kind
    e.empty_display_size = size
    e.location = loc
    coll.objects.link(e)
    if parent:
        keep_parent(e, parent)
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
    link_to(o, coll)
    if smooth and kind not in ("cube", "plane"):
        for p in o.data.polygons:
            p.use_smooth = True
    if parent:
        keep_parent(o, parent)
    return o


def set_smooth(o, on=True):
    for p in o.data.polygons:
        p.use_smooth = on


def subsurf(o, levels=2, render=None):
    m = o.modifiers.new("Subsurf", "SUBSURF")
    m.levels = levels
    m.render_levels = render if render is not None else levels
    return m


def bevel(o, width=0.015, segments=2):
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


def assign(o, mat):
    if o.data.materials:
        o.data.materials[0] = mat
    else:
        o.data.materials.append(mat)
    return o


def principled(name, color=(0.8, 0.8, 0.8), rough=0.5, metal=0.0, emit=None,
               emit_strength=0.0, alpha=1.0, transmission=0.0, ior=1.45):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*color, 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["IOR"].default_value = ior
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1.0)
        b.inputs["Emission Strength"].default_value = emit_strength
    if transmission:
        b.inputs["Transmission Weight"].default_value = transmission
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
        m.surface_render_method = "BLENDED"
    m.diffuse_color = (*color, 1.0)
    return m


def prop(o, key, value, desc, mn=None, mx=None):
    o[key] = value
    ui = o.id_properties_ui(key)
    kw = {"description": desc}
    if mn is not None:
        kw["min"] = mn
    if mx is not None:
        kw["max"] = mx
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


def ellipsoid_between(name, coll, p0, p1, radius, mat=None, parent=None, segs=24):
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


def save_blend(path):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.file.pack_all() if bpy.data.images else None
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True)
    print("SAVED", path)


def stats(coll):
    objs = list(coll.all_objects)
    verts = sum(len(o.data.vertices) for o in objs if o.type == "MESH")
    print(f"STATS {coll.name}: {len(objs)} objects, {verts} base verts")
