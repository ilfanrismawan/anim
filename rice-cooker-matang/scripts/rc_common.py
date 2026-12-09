"""Shared helpers for rice-cooker-matang asset builders (copied from astronaut project) (Blender 5.2, Eevee)."""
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
    sc.render.fps = 30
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


def lathe(name, coll, profile, segs=64, smooth=True):
    """Revolve a (radius, z) profile around Z. Points with radius 0 collapse to the axis.
    The profile is treated as a closed loop (last point connects to first)."""
    bm = bmesh.new()
    rings = []
    for r, z in profile:
        if r < 1e-7:
            rings.append([bm.verts.new((0, 0, z))])
        else:
            rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / segs),
                                         r * math.sin(2 * math.pi * i / segs), z)) for i in range(segs)])
    n = len(rings)
    for k in range(n):
        a, b = rings[k], rings[(k + 1) % n]
        if len(a) == 1 and len(b) == 1:
            continue
        for i in range(segs):
            j = (i + 1) % segs
            if len(a) == 1:
                bm.faces.new((a[0], b[i], b[j]))
            elif len(b) == 1:
                bm.faces.new((a[i], b[0], a[j]))
            else:
                bm.faces.new((a[i], b[i], b[j], a[j]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    coll.objects.link(o)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
        try:
            me.set_sharp_from_angle(angle=math.radians(35))
        except Exception:
            pass
    return o


def cutaway(target, cutter, root, key="cutaway", solver="EXACT"):
    """Non-destructive boolean cutaway toggled by root[key] (0 = intact, 1 = cut).
    Starts disabled so heavy meshes are not re-booleaned on every build-time depsgraph update."""
    m = target.modifiers.new("Cutaway", "BOOLEAN")
    m.show_viewport = False
    m.show_render = False
    m.operation = "DIFFERENCE"
    m.object = cutter
    m.solver = solver
    try:
        m.material_mode = "TRANSFER"   # cut faces take the cutter's material
    except Exception:
        pass
    for path in ("show_viewport", "show_render"):
        fc = m.driver_add(path)
        d = fc.driver
        d.type = "SCRIPTED"
        v = d.variables.new()
        v.name = "var"
        v.type = "SINGLE_PROP"
        v.targets[0].id = root
        v.targets[0].data_path = f'["{key}"]'
        d.expression = "var > 0.5"
    return m


def make_cutter(name, coll, parent, half="-X", size=2.0):
    """Hidden box removing one half-space (default x<0) for side-on cross-sections."""
    c = bpy.data.objects.new(name, bpy.data.meshes.new(name))
    coll.objects.link(c)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.to_mesh(c.data); bm.free()
    ax = "XYZ".index(half[1]); sign = -1 if half[0] == "-" else 1
    loc = [0.0, 0.0, 0.0]; loc[ax] = sign * size / 2
    c.location = loc
    c.scale = (size, size, size)
    c.display_type = "WIRE"
    c.hide_render = True
    c.parent = parent
    cm = bpy.data.materials.get("MAT_CutFace") or principled("MAT_CutFace", (0.96, 0.84, 0.66), rough=0.7)
    c.data.materials.append(cm)
    c["note"] = "Cutaway cutter; move/rotate per shot. Never rendered."
    return c


def drive_socket(socket, root, key, expr="var"):
    fc = socket.driver_add("default_value")
    d = fc.driver
    d.type = "SCRIPTED"
    v = d.variables.new()
    v.name = "var"
    v.type = "SINGLE_PROP"
    v.targets[0].id = root
    v.targets[0].data_path = f'["{key}"]'
    d.expression = expr
    return fc


def anchor(name, coll, loc, parent, size=0.015):
    """Empty at a WORLD location, parented while keeping that world location."""
    e = empty(name, coll, loc=loc, size=size)
    if parent is not None:
        keep_parent(e, parent)
    return e


def drive_multi(target, path, index, variables, expr):
    """Scripted driver with several custom-property variables: variables = {name: (id, prop)}."""
    fc = target.driver_add(path, index) if index is not None else target.driver_add(path)
    d = fc.driver
    d.type = "SCRIPTED"
    for name, (idb, prop_name) in variables.items():
        v = d.variables.new()
        v.name = name
        v.type = "SINGLE_PROP"
        v.targets[0].id = idb
        v.targets[0].data_path = f'["{prop_name}"]'
    d.expression = expr
    return fc


def helix(name, coll, radius, wire, z0, length, turns, res=24):
    """Coil spring as a bevelled 3D curve starting at z0 (object origin) running +Z for `length`."""
    cd = bpy.data.curves.new(name, "CURVE")
    cd.dimensions = "3D"
    cd.bevel_depth = wire
    cd.bevel_resolution = 2
    sp = cd.splines.new("POLY")
    n = int(turns * res)
    sp.points.add(n)
    for i in range(n + 1):
        t = i / n
        a = 2 * math.pi * turns * t
        sp.points[i].co = (radius * math.cos(a), radius * math.sin(a), length * t, 1)
    o = bpy.data.objects.new(name, cd)
    coll.objects.link(o)
    o.location = (0, 0, z0)
    return o
