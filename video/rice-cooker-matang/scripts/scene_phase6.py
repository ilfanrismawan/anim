"""Assemble the full 'observable response' scene used by Phase 6 tests/previews (and as a template for shot files).
Imported by test_response.py and preview_phase6.py; never saves anything itself."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
import rc_behavior as RB
import rc_response as RR

P = pathlib.Path(__file__).resolve().parents[1]
A = P / "assets"
ASSETS = (("kitchen_set", "ASSET_KitchenSet"), ("rice_cooker_body", "ASSET_RiceCookerBody"), ("inner_pot", "ASSET_InnerPot"),
          ("heater_plate", "ASSET_HeaterPlate"), ("thermo_sensor", "ASSET_ThermoSensor"), ("water_rice", "ASSET_WaterRice"),
          ("steam_fx", "ASSET_SteamFX"), ("circuit_tracer", "ASSET_CircuitTracer"))


def build(preview_res=50, with_hand=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, preview_res
    sc.eevee.taa_render_samples = 48; sc.view_settings.view_transform = "AgX"
    for f, c in ASSETS:
        with bpy.data.libraries.load(str(A / f"{f}.blend"), link=False) as (src, dst):
            dst.collections = [c]
        sc.collection.children.link(dst.collections[0])
    O = bpy.data.objects
    for o in O:
        if o.name.startswith("CUT_"):
            o.hide_render = True
    bpy.context.view_layer.update()
    spot = O["ANCHOR_CookerSpot"].matrix_world.translation.copy()
    RR.place_cooker(spot)
    ctrl = RB.make_controller(sc.collection)
    RB.wire(ctrl)
    O["TRACE_Root"].hide_render = True          # tracer is for SHOT_16 only
    for o in O:
        if o.name.startswith("TRACE_"):
            o.hide_render = True
    O["STEAM_Root"]["inner"] = 0.0
    RR.add_lamp_lights()
    RR.vent_steam_follows_lid()
    mount = None
    if with_hand:
        ctrl["cook_t"] = 1.0
        for o in O: o.update_tag()
        sc.frame_set(1); bpy.context.view_layer.update()
        mount = RR.add_hand(ctrl)
    # simple daylight kitchen look-dev lighting (final lighting is Phase 7)
    w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.75, 0.82, 0.9, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.5
    d = bpy.data.lights.new("Window", "AREA"); d.energy = 120; d.size = 1.2; d.color = (1.0, 0.95, 0.88)
    lo = bpy.data.objects.new("Window", d); sc.collection.objects.link(lo)
    lo.location = spot + Vector((-1.2, -1.0, 1.0)); lo.rotation_euler = (Vector(spot) - lo.location).to_track_quat("-Z", "Y").to_euler()
    d2 = bpy.data.lights.new("Fill", "AREA"); d2.energy = 25; d2.size = 1.0
    l2 = bpy.data.objects.new("Fill", d2); sc.collection.objects.link(l2)
    l2.location = spot + Vector((1.0, -1.2, 0.6)); l2.rotation_euler = (Vector(spot) - l2.location).to_track_quat("-Z", "Y").to_euler()
    cd = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam); sc.camera = cam
    cd.clip_start = 0.002
    return sc, cam, ctrl, mount, spot


def refresh(sc, frame=1):
    for o in bpy.data.objects:
        o.update_tag()
    sc.frame_set(frame)
    bpy.context.view_layer.update()


def ev(o):
    return o.evaluated_get(bpy.context.evaluated_depsgraph_get())
