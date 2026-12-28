"""Phase 3 look-dev: body + pot + heater + sensor in one throwaway scene. Never saves.
blender -b --python preview_phase3.py"""
import math, pathlib
import bpy
from mathutils import Vector
P = pathlib.Path(__file__).resolve().parents[1]; A = P / "assets"; OUT = P / "previews" / "phase3"; OUT.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 50
sc.eevee.taa_render_samples = 48; sc.view_settings.view_transform = "AgX"
for f, c in (("rice_cooker_body", "ASSET_RiceCookerBody"), ("inner_pot", "ASSET_InnerPot"),
             ("heater_plate", "ASSET_HeaterPlate"), ("thermo_sensor", "ASSET_ThermoSensor")):
    with bpy.data.libraries.load(str(A / f"{f}.blend"), link=False) as (src, dst):
        dst.collections = [c]
    sc.collection.children.link(dst.collections[0])
O = bpy.data.objects
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.5, 0.55, 0.6, 1)
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
for nm, en, rot in (("Key", 3.5, (50, 0, -60)), ("Fill", 1.0, (-55, 0, 120)), ("Side", 2.0, (80, 0, -90))):
    d = bpy.data.lights.new(nm, "SUN"); d.energy = en; d.angle = math.radians(3)
    o = bpy.data.objects.new(nm, d); sc.collection.objects.link(o); o.rotation_euler = [math.radians(v) for v in rot]
cd = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam); sc.camera = cam; cd.clip_start = 0.001
ASSET_MESH_PREFIX = ("RC_", "POT_", "HEAT_")

def state(att=1.0, ex=0.0, cut=1, alpha=1.0, glow=0.0, others=True, lid=0.0):
    s = O["SENS_Root"]; s["attached"] = att; s["explode"] = ex; s["cutaway"] = cut
    r = O["RC_Root"]; r["cutaway"] = cut; r["lever_down"] = att; r["lamp_cook"] = att; r["lamp_warm"] = 1 - att
    r["shell_alpha"] = alpha; r["lid_open"] = lid
    O["POT_Root"]["cutaway"] = cut; O["HEAT_Root"]["cutaway"] = cut; O["HEAT_Root"]["glow"] = glow
    O["POT_Root"].location = (0, 0, 0.063); O["HEAT_Root"].location = (0, 0, 0.050)
    for o in O:
        if o.type in ("MESH", "CURVE") and o.name.startswith(ASSET_MESH_PREFIX):
            o.hide_render = not others
        if o.name.startswith("CUT_"): o.hide_render = True
        o.update_tag()
    sc.frame_set(1)

def shot(name, loc, target, lens):
    cd.lens = lens; cam.location = Vector(loc)
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = str(OUT / f"{name}.png"); bpy.ops.render.render(write_still=True); print("WROTE", name)

state(att=1.0, glow=1.0)
shot("01_section_cook", (-0.62, -0.02, 0.13), (0, -0.02, 0.10), 50)
shot("02_sensor_macro_attached", (-0.12, -0.03, 0.052), (0, 0, 0.046), 60)
state(att=0.0, glow=0.0)
shot("03_sensor_macro_released", (-0.12, -0.03, 0.052), (0, 0, 0.046), 60)
shot("04_arm_contacts_released", (-0.16, -0.09, 0.05), (0, -0.07, 0.025), 45)
state(att=1.0, glow=1.0)
shot("05_arm_contacts_cook", (-0.16, -0.09, 0.05), (0, -0.07, 0.025), 45)
state(att=1.0, ex=1.0, cut=0, others=False)
for o in O:
    if o.name.startswith(("SENS_Wire", "SENS_LinkArm", "SENS_Contact", "SENS_PushRod", "SENS_Bracket", "SENS_ArmFulcrum")): o.hide_render = True
shot("06_sensor_exploded_iso", (0.15, -0.15, 0.13), (0, 0, 0.06), 50)
for o in O:
    if o.name.startswith("SENS_"): o.hide_render = False
state(att=1.0, cut=0, others=True, alpha=0.18, lid=0.0)
shot("07_xray_front34", (0.40, -0.55, 0.30), (0, 0, 0.08), 50)
print("PREVIEW3_DONE")
