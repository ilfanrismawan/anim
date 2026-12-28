"""Phase 5 look-dev: current tracer with bridge closed vs open. Never saves. blender -b --python preview_phase5.py"""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
import rc_behavior as RB
P = pathlib.Path(__file__).resolve().parents[1]; A = P / "assets"; OUT = P / "previews" / "phase5"; OUT.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 50
sc.eevee.taa_render_samples = 48; sc.view_settings.view_transform = "AgX"
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.42, 0.46, 0.52, 1)
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.5
for nm, en, rot in (("Key", 3.0, (50, 0, -60)), ("Fill", 0.8, (-55, 0, 120)), ("Under", 1.5, (150, 0, -30))):
    d = bpy.data.lights.new(nm, "SUN"); d.energy = en; d.angle = math.radians(3)
    o = bpy.data.objects.new(nm, d); sc.collection.objects.link(o); o.rotation_euler = [math.radians(v) for v in rot]
cd = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam); sc.camera = cam; cd.clip_start = 0.001
for f, c in (("rice_cooker_body", "ASSET_RiceCookerBody"), ("inner_pot", "ASSET_InnerPot"), ("heater_plate", "ASSET_HeaterPlate"),
             ("thermo_sensor", "ASSET_ThermoSensor"), ("water_rice", "ASSET_WaterRice"), ("circuit_tracer", "ASSET_CircuitTracer")):
    with bpy.data.libraries.load(str(A / f"{f}.blend"), link=False) as (src, dst):
        dst.collections = [c]
    sc.collection.children.link(dst.collections[0])
O = bpy.data.objects
O["POT_Root"].location = (0, 0, 0.063); O["HEAT_Root"].location = (0, 0, 0.050)
ctrl = RB.make_controller(sc.collection); print("WIRED", RB.wire(ctrl), flush=True)
for r in ("RC_Root", "POT_Root", "HEAT_Root", "SENS_Root", "FOOD_Root", "TRACE_Root"):
    O[r]["cutaway"] = 1
for o in O:
    if o.name.startswith("CUT_"): o.hide_render = True

def shot(name, loc, target, lens, t, frame):
    ctrl["cook_t"] = t
    for o in O: o.update_tag()
    cam.data.lens = lens; cam.location = Vector(loc)
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.frame_set(frame); sc.render.filepath = str(OUT / f"{name}.png"); bpy.ops.render.render(write_still=True)
    print("WROTE", name, flush=True)

# SHOT_16-style diagonal on the bridge contact (closed vs open)
shot("01_contact_closed_f20", (-0.10, -0.17, 0.06), (0, -0.09, 0.016), 45, 0.84, 20)
shot("02_contact_closed_f26", (-0.10, -0.17, 0.06), (0, -0.09, 0.016), 45, 0.84, 26)
shot("03_contact_open", (-0.10, -0.17, 0.06), (0, -0.09, 0.016), 45, 0.90, 26)
# whole loop in cross-section
shot("04_loop_section_on", (-0.55, -0.03, 0.10), (0, -0.01, 0.045), 50, 0.40, 20)
shot("05_loop_section_off", (-0.55, -0.03, 0.10), (0, -0.01, 0.045), 50, 0.90, 20)
# from below (body base hidden) to show the full element ring lit
for o in O:
    if o.name in ("RC_BodyShell", "RC_FootRing", "RC_FrontPanel"): o.hide_render = True
for r in ("HEAT_Root", "TRACE_Root"): O[r]["cutaway"] = 0
shot("06_ring_from_below_on", (0.12, -0.20, -0.12), (0, -0.02, 0.04), 40, 0.40, 20)
print("PREVIEW5_DONE", flush=True)
