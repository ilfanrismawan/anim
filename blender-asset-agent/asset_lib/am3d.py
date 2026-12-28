"""am3d — stable high-level helper DSL for LLM-written Blender asset scripts (Blender 4.2+/5.x, Eevee/Cycles).

Why a DSL: models write far more reliable code against a small, stable API than against raw bpy, whose
names change between Blender versions. Every public function below is listed automatically in the coder
prompt (signature + first docstring line), so keep docstrings short and precise.

Conventions: meters, Z up, the asset's front faces -Y, the asset stands on the ground (lowest point z = 0).
"""
import math

import bmesh
import bpy
from mathutils import Vector

_ROOT = None
IGNORED = []   # API warnings collected during a run (read by the runner)


# --------------------------------------------------------------------------- scene / structure
def new_asset(name):
    """Start a fresh asset: clears the scene and returns the root empty that every part must be parented to."""
    global _ROOT
    bpy.ops.wm.read_factory_settings(use_empty=True)
    coll = bpy.data.collections.new("ASSET")
    bpy.context.scene.collection.children.link(coll)
    _ROOT = bpy.data.objects.new(f"{name}_Root", None)
    _ROOT.empty_display_type = "PLAIN_AXES"
    coll.objects.link(_ROOT)
    _ROOT["asset_name"] = name
    return _ROOT


def _coll():
    return bpy.data.collections["ASSET"]


def _finish(o, name, mat, parent, smooth):
    o.name = name
    if o.data is not None:
        o.data.name = name
    for c in list(o.users_collection):
        c.objects.unlink(o)
    _coll().objects.link(o)
    if mat is not None and o.data is not None:
        o.data.materials.clear()
        o.data.materials.append(mat)
    if smooth and o.type == "MESH":
        for p in o.data.polygons:
            p.use_smooth = True
    attach(o, parent or _ROOT)
    return o


def attach(child, parent):
    """Parent `child` to `parent` keeping its world transform."""
    bpy.context.view_layer.update()
    mw = child.matrix_world.copy()
    child.parent = parent
    child.matrix_world = mw
    return child


def anchor(name, loc, parent=None):
    """Named empty marking an attachment point (e.g. 'ANCHOR_Seat'); used by later animation/assembly."""
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = 0.05
    e.location = loc
    _coll().objects.link(e)
    return attach(e, parent or _ROOT)


# --------------------------------------------------------------------------- primitives
def box(name, size, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, bevel=0.0, parent=None):
    """Box with exact `size`=(x,y,z) meters centered at `loc`; optional rounded edges `bevel` (meters)."""
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bevel = min(bevel, 0.45 * min(size))  # a bevel wider than half the thinnest side collapses faces
    if bevel > 0:
        m = o.modifiers.new("Bevel", "BEVEL"); m.width = bevel; m.segments = 3; m.limit_method = "ANGLE"
    return _finish(o, name, mat, parent, smooth=bevel > 0)


def cylinder(name, radius, depth, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, verts=48, bevel=0.0, parent=None):
    """Cylinder along local Z (use rot to orient); `depth` is its length."""
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
    o = bpy.context.active_object
    if bevel > 0:
        m = o.modifiers.new("Bevel", "BEVEL"); m.width = bevel; m.segments = 3; m.limit_method = "ANGLE"
    return _finish(o, name, mat, parent, smooth=True)


def sphere(name, radius, loc=(0, 0, 0), scale=(1, 1, 1), mat=None, parent=None, bevel=0.0):
    """UV sphere; non-uniform `scale` makes ellipsoids (good for organic stylized parts). `bevel` is ignored."""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=radius, location=loc)
    o = bpy.context.active_object
    o.scale = scale
    return _finish(o, name, mat, parent, smooth=True)


def torus(name, major, minor, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, parent=None, bevel=0.0):
    """Full ring lying flat in XY (rims, tires, foot rings). For handles use arc(). `bevel` is ignored."""
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, location=loc, rotation=rot,
                                     major_segments=64, minor_segments=16)
    return _finish(bpy.context.active_object, name, mat, parent, smooth=True)


def rod(name, p0, p1, radius, mat=None, parent=None, verts=24, bevel=0.0):
    """Cylinder spanning from point p0 to point p1 (legs, pipes, struts, branches)."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    o = cylinder(name, radius, d.length, loc=(p0 + p1) / 2, mat=mat, verts=verts, parent=parent)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = d.to_track_quat("Z", "Y")
    return o


def lathe(name, profile, loc=(0, 0, 0), mat=None, steps=64, parent=None):
    """Surface of revolution around Z from a 2D profile [(radius, z), ...] bottom→top (vases, cups, bottles)."""
    bm = bmesh.new()
    rings = []
    for i in range(steps):
        a = 2 * math.pi * i / steps
        rings.append([bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for r, z in profile])
    for i in range(steps):
        r0, r1 = rings[i], rings[(i + 1) % steps]
        for j in range(len(profile) - 1):
            bm.faces.new((r0[j], r1[j], r1[j + 1], r0[j + 1]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    o.location = loc
    bpy.context.scene.collection.objects.link(o)
    return _finish(o, name, mat, parent, smooth=True)


def arc(name, center, *, radius, thickness, start_deg=-90, end_deg=90, plane="XZ", mat=None, parent=None, steps=32):
    """Curved tube (handles, hooks, arches): `radius` = size of the curve, `thickness` = tube radius (a few mm).
    Mug handle on the +X side of a body with outer radius R at height h:
    arc("Handle", (R, 0, h), radius=0.025, thickness=0.005, start_deg=-90, end_deg=90, plane="XZ")."""
    if thickness > radius * 0.6:
        IGNORED.append(f"am3d.arc('{name}'): thickness {thickness:.3f} m is very large for radius {radius:.3f} m; "
                       "thickness is the tube radius (usually 3-8 mm)")
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"; cu.bevel_depth = thickness; cu.bevel_resolution = 4; cu.use_fill_caps = True
    sp = cu.splines.new("POLY"); sp.points.add(steps)
    for i in range(steps + 1):
        a = math.radians(start_deg + (end_deg - start_deg) * i / steps)
        u, v = radius * math.cos(a), radius * math.sin(a)
        off = {"XZ": (u, 0, v), "YZ": (0, u, v), "XY": (u, v, 0)}[plane]
        sp.points[i].co = (center[0] + off[0], center[1] + off[1], center[2] + off[2], 1)
    o = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.convert(target="MESH")
    return _finish(o, name, mat, parent, smooth=True)


def vessel(name, *, radius, height, wall=0.004, base=0.006, top_scale=1.0, loc=(0, 0, 0), mat=None, parent=None, steps=64):
    """Hollow round container standing on z=loc[2] (mugs, cups, bowls, pots, vases): outer radius at the bottom
    `radius`, at the top `radius*top_scale`, with real wall thickness and a rounded rim. Returns the object."""
    if wall > radius * 0.3:
        IGNORED.append(f"am3d.vessel('{name}'): wall {wall:.3f} m is too thick for radius {radius:.3f} m")
    r0, r1 = radius, radius * top_scale
    lip = min(wall * 0.6, 0.003)
    prof = [(0.0, 0.0), (r0 * 0.92, 0.0), (r0, base * 0.5), (r1, height - lip), (r1 - wall * 0.5, height),
            (r1 - wall, height - lip), (r0 - wall, base + wall), (r0 * 0.85, base), (0.0, base)]
    return lathe(name, prof, loc=loc, mat=mat, steps=steps, parent=parent)


def subdivide(o, levels=2):
    """Smooth an object with a Subdivision Surface modifier."""
    m = o.modifiers.new("Subsurf", "SUBSURF"); m.levels = levels; m.render_levels = levels
    return o


def array(o, count, offset):
    """Repeat `o` `count` times with constant world `offset`=(x,y,z) between copies (slats, steps, rails)."""
    m = o.modifiers.new("Array", "ARRAY")
    m.count = count
    m.use_relative_offset = False; m.use_constant_offset = True
    m.constant_offset_displace = offset
    return o


def mirror_x(o):
    """Mirror `o` across the asset's X=0 plane (left/right symmetric parts)."""
    m = o.modifiers.new("MirrorX", "MIRROR"); m.use_axis[0] = True
    m.mirror_object = _ROOT
    return o


# --------------------------------------------------------------------------- materials (procedural, render-ready)
def _bsdf(m):
    return m.node_tree.nodes["Principled BSDF"]


def color(c):
    """Accept '#RRGGBB' (sRGB, as designers write it) or an (r,g,b) linear tuple; returns linear (r,g,b) for Blender."""
    if isinstance(c, str):
        h = c.lstrip("#")
        srgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in srgb)
    return tuple(c[:3])


def material(name, color, rough=0.5, metal=0.0, emit=None, emit_strength=0.0, transmission=0.0, coat=0.0):
    """Plain Principled material. color='#RRGGBB' or (r,g,b) linear 0–1."""
    color = globals()["color"](color)
    if emit is not None:
        emit = globals()["color"](emit)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = _bsdf(m)
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = emit_strength
    if transmission:
        b.inputs["Transmission Weight"].default_value = transmission
    if coat:
        b.inputs["Coat Weight"].default_value = coat
    m.diffuse_color = (*color, 1)
    return m


def _noise_into(m, scale, detail, to_input, ramp, bump=0.0, stretch=(1, 1, 1)):
    nt = m.node_tree; b = _bsdf(m)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = stretch
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = detail
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (*ramp[0], 1); cr.color_ramp.elements[1].color = (*ramp[1], 1)
    nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], b.inputs[to_input])
    if bump:
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump
        nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])


def mat_wood(name="Wood", light=(0.45, 0.27, 0.13), dark=(0.22, 0.12, 0.05), rough=0.55, grain_axis="Z", ring_scale=9.0):
    """Procedural plank wood with long grain along the part's local `grain_axis` ('Z' for legs/rods made with rod(), 'X' or 'Y' for flat boards/seats)."""
    light, dark = color(light), color(dark)
    m = material(name, light, rough=rough)
    nt = m.node_tree; b = _bsdf(m)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    # the tree's pith sits outside the part, so its growth rings cut the surface as long parallel grain lines
    off = {"X": (0.0, 0.31, 0.47), "Y": (0.31, 0.0, 0.47), "Z": (0.47, 0.31, 0.0)}[grain_axis]
    mp.inputs["Location"].default_value = off
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "RINGS"; wv.rings_direction = grain_axis
    wv.inputs["Scale"].default_value = ring_scale
    wv.inputs["Distortion"].default_value = 3.0
    wv.inputs["Detail"].default_value = 3.0
    wv.inputs["Detail Scale"].default_value = 1.2
    nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.25; cr.color_ramp.elements[0].color = (*dark, 1)
    cr.color_ramp.elements[1].position = 0.75; cr.color_ramp.elements[1].color = (*light, 1)
    nt.links.new(wv.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])
    rr = nt.nodes.new("ShaderNodeMapRange")  # darker latewood is slightly glossier
    rr.inputs["To Min"].default_value = rough * 0.8; rr.inputs["To Max"].default_value = min(1.0, rough * 1.2)
    nt.links.new(wv.outputs["Fac"], rr.inputs["Value"]); nt.links.new(rr.outputs["Result"], b.inputs["Roughness"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.05
    nt.links.new(wv.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def mat_metal(name="Metal", color=(0.8, 0.8, 0.82), rough=0.3, brushed=True):
    """Metal (steel/aluminium by default); `brushed` adds anisotropic-looking streaks."""
    color = globals()["color"](color)
    m = material(name, color, rough=rough, metal=1.0)
    if brushed:
        _noise_into(m, 40.0, 4.0, "Roughness", ((rough * 0.7,) * 3, (min(1, rough * 1.4),) * 3), stretch=(0.05, 1, 1))
    return m


def mat_fabric(name="Fabric", color=(0.25, 0.32, 0.45)):
    """Soft fabric with fine weave bump."""
    color = globals()["color"](color)
    m = material(name, color, rough=0.95)
    _noise_into(m, 180.0, 2.0, "Base Color", (tuple(c * 0.85 for c in color), color), bump=0.15)
    return m


def mat_ceramic(name="Ceramic", color=(0.9, 0.88, 0.82)):
    """Glazed ceramic (glossy coat)."""
    return material(name, color, rough=0.25, coat=1.0)


def mat_concrete(name="Concrete", color=(0.5, 0.49, 0.47)):
    """Rough concrete/stone with blotchy color and bump."""
    color = globals()["color"](color)
    m = material(name, color, rough=0.9)
    _noise_into(m, 4.0, 10.0, "Base Color", (tuple(c * 0.75 for c in color), color), bump=0.25)
    return m


def mat_glass(name="Glass", tint=(0.9, 0.95, 1.0)):
    """Clear glass (best in Cycles; Eevee needs raytracing for refraction)."""
    return material(name, tint, rough=0.02, transmission=1.0)


def mat_plastic(name="Plastic", color=(0.8, 0.1, 0.1), rough=0.35):
    """Plastic."""
    return material(name, color, rough=rough)


def finish():
    """Call last. Validates nothing itself; the runner checks geometry, renders fixed views and saves."""
    bpy.context.view_layer.update()
    return _ROOT


# --------------------------------------------------------------------------- leniency
# Small models often pass a style argument a function does not take (e.g. bevel= on a torus). Instead of failing
# the whole iteration, unknown keyword arguments are dropped and reported back to the coder as warnings.
import functools as _functools
import inspect as _inspect


def _lenient(fn):
    sig = _inspect.signature(fn)
    if any(p.kind == p.VAR_KEYWORD for p in sig.parameters.values()):
        return fn

    @_functools.wraps(fn)
    def wrapper(*args, **kwargs):
        for k in [k for k in kwargs if k not in sig.parameters]:
            IGNORED.append(f"am3d.{fn.__name__}(): unknown argument '{k}' was ignored")
            kwargs.pop(k)
        return fn(*args, **kwargs)
    return wrapper


for _n, _f in list(globals().items()):
    if not _n.startswith("_") and _inspect.isfunction(_f) and _f.__module__ == __name__:
        globals()[_n] = _lenient(_f)
