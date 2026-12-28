"""QA stills for CHR_kid_xray (+ brain, nerve path, breathing anatomy) in the bedroom: S11, S13, S14, S15 looks.
Usage: blender -b --python scripts/preview_xray.py"""
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
import kt_pose as P
import kt_look
import kt_neuro as N
import kt_xray as X

OUT = P.PROJECT / "previews" / "assets"
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 540, 960
kt_look.apply_look(sc, "night")

P.append_collection("SET_bedroom.blend", "SET_bedroom"); P.set_world_from("SET_bedroom.blend", "WORLD_Night")
P.append_collection("CHR_kid.blend", "CHR_kid")
P.place_kid_lying()
N.append_brain(); N.append_path(); X.append_xray()
N.attach_brain_to_kid(); N.attach_path_to_kid(); X.attach_xray_to_kid()
X.apply_xray_skin(density=0.5)
X.ghost_set_objects(("BED_Pillow",))
setr = bpy.data.objects["SET_Root"]; kid = bpy.data.objects["KID_Root"]
br = bpy.data.objects["BRAIN_Root"]; pr = bpy.data.objects["NPATH_Root"]
bpy.data.objects["BED_Blanket"].hide_render = True          # shot-scoped: x-ray shots show the body
setr["front_wall_visible"] = 0; setr["moon"] = 0.6

cd = bpy.data.cameras.new("QA"); cam = bpy.data.objects.new("QA", cd); sc.collection.objects.link(cam); sc.camera = cam
def W(n):
    bpy.context.view_layer.update(); return bpy.data.objects[n].matrix_world.translation.copy()
def shot(name, loc, target, lens=35, ortho=None, frame=30):
    sc.frame_set(frame)
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    if ortho:
        cd.type = "ORTHO"; cd.ortho_scale = ortho
    else:
        cd.type = "PERSP"; cd.lens = lens
    cd.clip_start = 0.005
    bpy.context.view_layer.update()
    sc.render.filepath = str(OUT / f"xray_{name}.png")
    bpy.ops.render.render(write_still=True); print("WROTE", sc.render.filepath)

head = W("BRAIN_Root"); lumbar = W("ANCHOR_Lumbar"); chest = W("ANCHOR_DiaphragmTop")
# S11: hold pulse travelling down, isometric-ish
br["hold_signal"] = 1.0; pr["signal_pos"] = 0.6; pr["gate_closed"] = 1.0
mid = (head + lumbar) / 2
shot("s11_iso", mid + Vector((0.75, -0.75, 0.75)), mid, 35)
# S13: top-down ortho, morning, gate open
setr["morning"] = 1.0; br["hold_signal"] = 0.0; pr["signal_on"] = 0.0; pr["gate_closed"] = 0.0; br["gate_closed"] = 0.0
kt_look.apply_look(sc, "morning")
shot("s13_topdown_ortho", (head.x, (head.y + lumbar.y) / 2 - 0.15, 2.2), (head.x, (head.y + lumbar.y) / 2 - 0.15, 0), ortho=1.25)
# S14: head/neck x-ray three-quarter, awake glow + hold + cervical gate closed
setr["morning"] = 0.0; kt_look.apply_look(sc, "night")
br["awake_glow"] = 1.0; br["hold_signal"] = 1.0; br["gate_closed"] = 1.0
shot("s14_head", head + Vector((0.38, -0.3, 0.16)), head + Vector((0, -0.04, -0.03)), 40)
# S15: side cross-section of the chest, breath out vs in
br["awake_glow"] = 0.0; br["hold_signal"] = 0.0
for b in (0.0, 1.0):
    kid["breath"] = b
    shot(f"s15_breath{int(b)}", chest + Vector((0.55, 0.0, 0.05)), chest + Vector((0, 0.0, 0.02)), 40)
