"""Phase 7 look-dev for semut-zombie (Eevee only; APU-friendly). No text/overlays are created here.
Moods: forest (humid green, dappled sun), noon (sun overhead through leaves), xray (dark navy void for cutaways),
micro (dark red hemolymph haze, 1 BU = 1 um), timelapse (lights come from FX_daynight)."""
import json
import math
import pathlib

import bpy
from mathutils import Vector

PROJ = pathlib.Path(__file__).resolve().parents[1]
CONFIG = json.loads((PROJ / "render_config.json").read_text(encoding="utf-8"))
FPS = CONFIG["fps"]
MOODS = {  # look, exposure, world rgb, world strength, bloom (threshold, strength)
    "forest": ("AgX - Medium High Contrast", 0.8, (0.30, 0.38, 0.27), 0.9, (1.2, 0.25)),
    "noon": ("AgX - Medium High Contrast", 0.3, (0.36, 0.44, 0.30), 1.0, (1.0, 0.35)),
    "xray": ("AgX - Medium High Contrast", 0.3, (0.012, 0.016, 0.03), 1.0, (0.7, 0.6)),
    "micro": ("AgX - Medium High Contrast", 0.4, (0.05, 0.008, 0.008), 1.0, (0.8, 0.45)),
    "timelapse": ("AgX - Medium High Contrast", 0.7, None, 1.0, (1.0, 0.35)),
}


def apply_look(sc, mood, quality="preview"):
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.render.fps = FPS
    look, exposure, wcol, wstr, bloom = MOODS[mood]
    vs = sc.view_settings; vs.view_transform = "AgX"
    try:
        vs.look = look
    except TypeError:
        vs.look = "None"
    vs.exposure = exposure + float(sc.get("exposure_offset", 0.0))
    e = sc.eevee
    e.use_shadows = True; e.shadow_ray_count = 1; e.shadow_step_count = 6
    e.use_raytracing = True; e.ray_tracing_method = "SCREEN"
    e.use_fast_gi = True; e.fast_gi_method = "GLOBAL_ILLUMINATION"
    e.taa_render_samples = CONFIG["samples_preview"] if quality == "preview" else CONFIG["samples_final"]
    e.shadow_resolution_scale = 0.5 if quality == "preview" else 1.0
    if wcol is not None:
        w = sc.world or bpy.data.worlds.new(f"WORLD_{mood}")
        sc.world = w; w.use_nodes = True
        bg = w.node_tree.nodes["Background"]
        bg.inputs[0].default_value = (*wcol, 1); bg.inputs[1].default_value = wstr
    _bloom(sc, *bloom)
    sc["mood"] = mood
    return sc


def _bloom(sc, threshold, strength):
    ng = bpy.data.node_groups.get("COMP_bloom") or bpy.data.node_groups.new("COMP_bloom", "CompositorNodeTree")
    ng.nodes.clear()
    if not any(i.in_out == "OUTPUT" for i in ng.interface.items_tree):
        ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl = ng.nodes.new("CompositorNodeRLayers"); rl.location = (-400, 0)
    g = ng.nodes.new("CompositorNodeGlare"); g.location = (0, 0)
    g.inputs["Type"].default_value = "Bloom"
    g.inputs["Threshold"].default_value = threshold
    g.inputs["Strength"].default_value = strength
    out = ng.nodes.new("NodeGroupOutput"); out.location = (300, 0)
    ng.links.new(rl.outputs["Image"], g.inputs["Image"]); ng.links.new(g.outputs[0], out.inputs[0])
    sc.compositing_node_group = ng
    sc.render.use_compositing = True


def canopy_dapple(coll, center=(0, 0), z=260.0, size=900.0, scale=0.012, cover=0.40):
    """Invisible-to-camera leaf canopy plane with alpha holes -> dappled sun on the floor (transparent shadows)."""
    import bmesh
    me = bpy.data.meshes.new("LOOK_canopy"); bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=size / 2); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("LOOK_canopy", me); coll.objects.link(o)
    o.location = (center[0], center[1], z)
    o.visible_camera = False; o.visible_diffuse = False; o.visible_glossy = False
    m = bpy.data.materials.new("MAT_canopy_cookie"); m.use_nodes = True
    nt, L = m.node_tree, m.node_tree.links
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale * size; nz.inputs["Detail"].default_value = 4.0
    L.new(tc.outputs["Generated"], nz.inputs["Vector"])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 1 - cover
    L.new(nz.outputs["Fac"], gt.inputs[0]); L.new(gt.outputs[0], b.inputs["Alpha"])
    b.inputs["Base Color"].default_value = (0.05, 0.12, 0.03, 1)
    try:
        m.use_transparent_shadow = True
    except AttributeError:
        pass
    o.data.materials.append(m)
    return o


def sun(coll, name, elev_deg, azim_deg, energy, color=(1.0, 0.93, 0.8), angle_deg=1.5):
    ld = bpy.data.lights.new(name, "SUN"); ld.energy = energy; ld.color = color; ld.angle = math.radians(angle_deg)
    o = bpy.data.objects.new(name, ld); coll.objects.link(o)
    el, az = math.radians(elev_deg), math.radians(azim_deg)
    d = Vector((math.cos(el) * math.sin(az), -math.cos(el) * math.cos(az), -math.sin(el)))  # light travel direction
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return o


def area(coll, name, loc, look, energy, color=(1, 1, 1), size=1.0):
    ld = bpy.data.lights.new(name, "AREA"); ld.energy = energy; ld.color = color; ld.size = size
    o = bpy.data.objects.new(name, ld); coll.objects.link(o)
    o.location = Vector(loc); o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def point(coll, name, loc, energy, color=(1, 1, 1), radius=0.1):
    ld = bpy.data.lights.new(name, "POINT"); ld.energy = energy; ld.color = color; ld.shadow_soft_size = radius
    o = bpy.data.objects.new(name, ld); coll.objects.link(o); o.location = Vector(loc)
    return o


def world_fog(sc, density, color):
    """Cheap world-volume haze (used only where depth sells scale: S02 wide, S10 micro)."""
    w = sc.world; nt = w.node_tree
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Density"].default_value = density
    vol.inputs["Color"].default_value = (*color, 1)
    nt.links.new(vol.outputs[0], nt.nodes["World Output"].inputs["Volume"])
    sc.eevee.volumetric_tile_size = "8"; sc.eevee.volumetric_samples = 32
