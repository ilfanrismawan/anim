"""QA stills for the last Phase-2 assets: S17 (kid sits up, warm lamp), S19 (kid + parent), S20 (pull-back
from inside the room, through the window, to the house exterior). Usage: blender -b --python scripts/preview_final_assets.py"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
import kt_pose as P
import kt_look

OUT = P.PROJECT / "previews" / "assets"
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 540, 960
kt_look.apply_look(sc, "night")
P.append_collection("SET_bedroom.blend", "SET_bedroom"); P.set_world_from("SET_bedroom.blend", "WORLD_Night")
P.append_collection("SET_house_exterior.blend", "SET_house_exterior")
P.append_collection("CHR_kid.blend", "CHR_kid")
P.append_collection("CHR_parent.blend", "CHR_parent")
setr = bpy.data.objects["SET_Root"]; kid = bpy.data.objects["KID_Root"]; par = bpy.data.objects["PAR_Root"]

cd = bpy.data.cameras.new("QA"); cam = bpy.data.objects.new("QA", cd); sc.collection.objects.link(cam); sc.camera = cam
def W(n):
    bpy.context.view_layer.update(); return bpy.data.objects[n].matrix_world.translation.copy()
def shot(name, loc, target, lens=30):
    sc.frame_set(1)
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cd.lens = lens; cd.clip_start = 0.01; cd.clip_end = 300
    bpy.context.view_layer.update()
    sc.render.filepath = str(OUT / f"final_{name}.png")
    bpy.ops.render.render(write_still=True); print("WROTE", sc.render.filepath)

# S17: kid sits up, lamp warm, figure gone; low-angle hero from the bed foot
par.location = (50, 50, -50)              # parent off-stage
setr["lamp_on"] = 1.0; setr["blanket_covered"] = 1.0
P.place_kid_sitting()
kid["brow_worry"] = 0.3; kid["eye_look_y"] = -0.1
head = W("ANCHOR_HeadCenter")
shot("s17_sitting", (0.75, -0.2, 0.78), head + Vector((0, 0, -0.08)), 30)
# S19: parent on the bed edge, hand on the kid's lap; eye-level three-quarter
kid["brow_worry"] = 0.0; kid["eye_look_x"] = 0.6
lap = W("KID_Root") + Vector((0, -0.35, 0.58 + 0.12))
P.place_parent_on_bed_edge(seat=(0.17, 0.62), reach_target=lap)
par["smile"] = 0.8; par["eye_look_x"] = -0.3
shot("s19_parent", (0.05, -1.05, 1.12), (0.42, 0.78, 0.85), 26)
# S20: pull-back - start inside (window side looking at the bed), through the window, end outside
par.location = (50, 50, -50)
P.place_kid_lying(); kid["eyes_open"] = 0.0; kid["brow_worry"] = 0.0; kid["eye_look_x"] = 0.0
bpy.data.objects["SET_WindowSky"].hide_render = True
bpy.data.objects["EXT_Root"]["other_windows"] = 0.0
win = W("ANCHOR_ExtKidWindow")
shot("s20_start_inside", (1.55, 0.65, 1.55), (0.6, 1.05, 0.7), 24)
shot("s20_mid_window", win + Vector((0.9, 0.0, 0.0)), (0.6, 0.9, 0.9), 24)
shot("s20_end_outside", W("ANCHOR_ExtPullbackEnd"), (0.0, 0.3, 1.9), 24)
