"""Phase 2 look-dev: append the four master assets into a throwaway scene and render state checks.
Never saves. blender -b --python preview_phase2.py"""
import math, pathlib, sys
import bpy
from mathutils import Vector

P = pathlib.Path(__file__).resolve().parents[1]
A = P / "assets"; OUT = P / "previews" / "phase2"; OUT.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 50
sc.eevee.taa_render_samples = 48
sc.view_settings.view_transform = "AgX"

def append(fname, coll):
    with bpy.data.libraries.load(str(A / fname), link=False) as (src, dst):
        dst.collections = [coll]
    c = dst.collections[0]; sc.collection.children.link(c); return c

append("rice_cooker_body.blend", "ASSET_RiceCookerBody")
append("inner_pot.blend", "ASSET_InnerPot")
append("heater_plate.blend", "ASSET_HeaterPlate")
kit = append("kitchen_set.blend", "ASSET_KitchenSet")
O = bpy.data.objects
bpy.context.view_layer.update()
CT = O["ANCHOR_CookerSpot"].matrix_world.translation.copy()
print("COOKER_SPOT", tuple(CT))
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.55, 0.6, 0.65, 1)
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
for nm, en, rot, col in (("Key", 3.5, (50, 0, -35), (1, 0.95, 0.88)), ("Fill", 0.8, (-55, 0, 150), (0.7, 0.8, 1))):
    d = bpy.data.lights.new(nm, "SUN"); d.energy = en; d.color = col; d.angle = math.radians(3)
    o = bpy.data.objects.new(nm, d); sc.collection.objects.link(o); o.rotation_euler = [math.radians(v) for v in rot]
cd = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam); sc.camera = cam
cd.clip_start = 0.002

def state(lid=0.0, lever=0.0, cook=0.0, warm=0.0, cut=0, alpha=1.0, glow=0.0, hole=0.0, kitchen=False, offset=Vector()):
    r = O["RC_Root"]; r["lid_open"] = lid; r["lever_down"] = lever; r["lamp_cook"] = cook; r["lamp_warm"] = warm
    r["cutaway"] = cut; r["shell_alpha"] = alpha
    O["POT_Root"]["cutaway"] = cut
    h = O["HEAT_Root"]; h["cutaway"] = cut; h["glow"] = glow; h["hole_cut"] = hole
    for root in (r,):
        root.location = offset
    O["POT_Root"].location = offset + Vector((0, 0, 0.063))
    h.location = offset + Vector((0, 0, 0.050))
    kit.hide_render = not kitchen
    for ob in [x for x in O if x.name.startswith("KIT_")]: ob.hide_render = not kitchen
    for ob in bpy.data.objects: ob.update_tag()
    sc.frame_set(1)

def shot(name, loc, target, lens):
    cd.lens = lens
    cam.location = Vector(loc); cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = str(OUT / f"{name}.png"); bpy.ops.render.render(write_still=True); print("WROTE", name)

state(cook=1.0, lever=1.0)
shot("01_hero_cook", (0.42, -0.62, 0.36), (0, 0, 0.14), 50)
state(warm=1.0)
shot("02_panel_warm", (0.12, -0.42, 0.14), (0, -0.14, 0.085), 85)
state(lid=1.0, warm=1.0)
shot("03_lid_open_top", (0.0, -0.18, 0.75), (0, 0.0, 0.15), 40)
state(cut=1, glow=1.0, cook=1.0, lever=1.0)
shot("04_cutaway_side", (-0.70, -0.05, 0.16), (0, 0, 0.14), 50)
# macro of the pot-bottom / heater / sensor-seat interface, framed on the section plane (x=0)
shot("05_cutaway_bottom_macro", (-0.11, -0.05, 0.072), (0.0, -0.035, 0.058), 60)
state(cut=0, hole=0.35, glow=0.3)
O["RC_Root"].hide_render = False
for nm in [o.name for o in O if o.name.startswith(("RC_", "POT_"))]:
    if O[nm].type == "MESH": O[nm].hide_render = True
shot("06_heater_hole_reveal", (0.0, -0.20, 0.20), (0, 0, 0.055), 50)
state(cut=0, hole=0.0, glow=1.0)
shot("06b_heater_glow", (0.0, -0.20, 0.20), (0, 0, 0.055), 50)
for nm in [o.name for o in O if o.name.startswith(("RC_", "POT_"))]:
    if O[nm].type == "MESH" and not nm.startswith("CUT_"): O[nm].hide_render = False
for nm in ("CUT_RC_Body", "CUT_POT"):
    O[nm].hide_render = True
state(cook=1.0, lever=1.0, kitchen=True, offset=CT)
shot("07_kitchen_wide", (0.55, -1.55, 1.30), CT + Vector((0, 0.05, 0.12)), 35)
print("PREVIEW_DONE")
