"""QA stills for FX_dream in the bedroom with the lying kid (approximates S05, S06, S07, S10, S16 framings).
Usage: blender -b --python scripts/preview_fx.py"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
import kt_pose as P
import kt_look
import kt_fx as F

OUT = P.PROJECT / "previews" / "assets"
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.eevee.taa_render_samples = 16
sc.view_settings.view_transform = "AgX"
sc.render.fps = 30
kt_look.apply_look(sc, "night")

P.append_collection("SET_bedroom.blend", "SET_bedroom")
P.set_world_from("SET_bedroom.blend", "WORLD_Night")
P.append_collection("CHR_kid.blend", "CHR_kid")
F.append_fx()
kid = bpy.data.objects["KID_Root"]; setr = bpy.data.objects["SET_Root"]
P.place_kid_lying()
fig = F.place_shadow_figure()
cw = F.bpy.data.objects["FX_ChestWeight"]; cw["fx_form"] = 0.0          # hidden unless a shot needs it
bpy.data.objects["FX_DreamStream"].hide_render = True

cd = bpy.data.cameras.new("QA"); cam = bpy.data.objects.new("QA", cd); sc.collection.objects.link(cam); sc.camera = cam
def W(name):
    bpy.context.view_layer.update(); return bpy.data.objects[name].matrix_world.translation.copy()
def shot(name, loc, target, lens, frame=40):
    sc.frame_set(frame)
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cd.lens = lens; cd.clip_start = 0.01
    bpy.context.view_layer.update()
    sc.render.filepath = str(OUT / f"fx_{name}.png")
    bpy.ops.render.render(write_still=True); print("WROTE", sc.render.filepath)

head = W("ANCHOR_HeadCenter"); fhead = W("ANCHOR_FigureHead"); corner = W("ANCHOR_DarkCorner")
kid["eye_look_x"] = 0.7; kid["brow_worry"] = 1.0
# S05-like POV (eye height just above the face), figure forming
pov = head + Vector((0, -0.05, 0.16))
for f in (0.35, 1.0):
    fig["fx_form"] = f
    shot(f"s05_pov_form{int(f*100)}", pov, fhead - Vector((0, 0, 0.35)), 24)
# S07-like wide from high rear 3/4
shot("s07_wide", (1.55, 1.45, 2.45), (-0.3, -0.6, 0.8), 16)
# S06-like low angle from the bed foot, chest weight on
fig["fx_form"] = 0.0; cw["fx_form"] = 1.0; F.place_chest_weight()
shot("s06_chest", W("ANCHOR_BedFoot") + Vector((0.05, 0.25, 0.3)), W("ANCHOR_Chest") + Vector((0, 0, 0.05)), 35)
cw["fx_form"] = 0.0
# S16-like over-the-shoulder: particle stream from the head to the figure
fig["fx_form"] = 0.8
bpy.data.objects["FX_DreamStream"].hide_render = False
F.set_stream(head + Vector((0, -0.05, 0.08)), fhead, Count=260, Arc=0.35, Spread=0.07, Size=0.008, Grow=1.0)
shot("s16_stream", head + Vector((0.32, 0.05, 0.42)), (head + fhead) / 2, 22)
bpy.data.objects["FX_DreamStream"].hide_render = True; fig["fx_form"] = 0.0
# S10-like: kid asleep, dream projection runs above the bed
kid["eyes_open"] = 0.0; kid["brow_worry"] = 0.0; kid["eye_look_x"] = 0.0
setr["front_wall_visible"] = 0
groot, grig = F.make_dream_projection(density=0.6)
groot.location = (0.6, 0.55, 0.62); groot["eyes_open"] = 1.0; groot["mouth_open"] = 0.3
F.pose_running(grig.name, facing=(-1, 0, 0), phase=0.0)
shot("s10_dream", (-0.9, -1.9, 1.15), (0.5, 0.6, 0.85), 30)
