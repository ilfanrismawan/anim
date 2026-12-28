"""Phase 4 look-dev: cooking timeline in cross-section + micro set + grain macro. Never saves.
blender -b --python preview_phase4.py"""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
import rc_behavior as RB
P = pathlib.Path(__file__).resolve().parents[1]; A = P / "assets"; OUT = P / "previews" / "phase4"; OUT.mkdir(parents=True, exist_ok=True)

def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 50
    sc.eevee.taa_render_samples = 48; sc.view_settings.view_transform = "AgX"
    w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.5, 0.55, 0.6, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
    for nm, en, rot in (("Key", 3.5, (50, 0, -60)), ("Fill", 1.0, (-55, 0, 120)), ("Side", 2.0, (80, 0, -90))):
        d = bpy.data.lights.new(nm, "SUN"); d.energy = en; d.angle = math.radians(3)
        o = bpy.data.objects.new(nm, d); sc.collection.objects.link(o); o.rotation_euler = [math.radians(v) for v in rot]
    cd = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam); sc.camera = cam
    cd.clip_start = 0.001
    return sc, cam

def load(*pairs):
    sc = bpy.context.scene
    for f, c in pairs:
        with bpy.data.libraries.load(str(A / f"{f}.blend"), link=False) as (src, dst):
            dst.collections = [c]
        sc.collection.children.link(dst.collections[0])

def shot(sc, cam, name, loc, target, lens, frame=40):
    cam.data.lens = lens; cam.location = Vector(loc)
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.frame_set(frame)
    sc.render.filepath = str(OUT / f"{name}.png"); bpy.ops.render.render(write_still=True); print("WROTE", name, flush=True)

O = bpy.data.objects
# ---- 1) cooking timeline in cross-section
sc, cam = fresh()
load(("rice_cooker_body", "ASSET_RiceCookerBody"), ("inner_pot", "ASSET_InnerPot"), ("heater_plate", "ASSET_HeaterPlate"),
     ("thermo_sensor", "ASSET_ThermoSensor"), ("water_rice", "ASSET_WaterRice"), ("steam_fx", "ASSET_SteamFX"))
O = bpy.data.objects
O["POT_Root"].location = (0, 0, 0.063); O["HEAT_Root"].location = (0, 0, 0.050)
ctrl = RB.make_controller(sc.collection)
print("WIRED", RB.wire(ctrl), flush=True)
for r in ("RC_Root", "POT_Root", "HEAT_Root", "SENS_Root", "FOOD_Root"):
    O[r]["cutaway"] = 1
O["STEAM_Root"]["inner"] = 1.0
for o in O:
    if o.name.startswith("CUT_"): o.hide_render = True
for i, t in enumerate((0.0, 0.12, 0.45, 0.76, 0.84, 0.90)):
    ctrl["cook_t"] = t
    shot(sc, cam, f"t{i}_section_cook_{t:.2f}", (-0.62, -0.02, 0.15), (0, -0.02, 0.12), 50)
    ev = ctrl.evaluated_get(bpy.context.evaluated_depsgraph_get())
    print("STATE", t, {k: round(ev[k], 3) for k in RB.FORMULAS}, "expected", {k: round(v, 3) for k, v in RB.evaluate(t).items()}, flush=True)
ctrl["cook_t"] = 0.84
shot(sc, cam, "t7_sensor_heat_macro_0.84", (-0.12, -0.03, 0.055), (0, 0, 0.048), 60)
for r in ("RC_Root", "POT_Root", "HEAT_Root", "SENS_Root", "FOOD_Root"):
    O[r]["cutaway"] = 0
O["STEAM_Root"]["inner"] = 0.0
ctrl["cook_t"] = 0.40
shot(sc, cam, "t8_steam_front34_0.40", (0.45, -0.75, 0.42), (0, 0, 0.22), 40)

# ---- 2) micro set (SHOT_06)
sc, cam = fresh(); load(("micro_water_set", "ASSET_MicroWater"))
ctrl = RB.make_controller(sc.collection); RB.wire(ctrl); ctrl["cook_t"] = 0.3
shot(sc, cam, "m1_micro_bubbles_f20", (0.0, -1.5, 0.30), (0, 0, 0.25), 24, frame=20)
shot(sc, cam, "m2_micro_bubbles_f45", (0.0, -1.5, 0.30), (0, 0, 0.25), 24, frame=45)

# ---- 3) grain macro (SHOT_08)
sc, cam = fresh(); load(("rice_grain_macro_set", "ASSET_GrainMacro"))
ctrl = RB.make_controller(sc.collection); RB.wire(ctrl)
for t in (0.10, 0.55, 0.75):
    ctrl["cook_t"] = t
    shot(sc, cam, f"g_grains_{t:.2f}", (0.10, -0.16, 0.10), (0, 0, 0.012), 50)
print("PREVIEW4_DONE", flush=True)
