"""QA stills: kid alone (expressions) + kid lying in the bedroom. Renders to previews/assets/kid_*.png.
Usage: blender -b --python scripts/preview_kid.py"""
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
import kt_pose as P
import kt_look

OUT = P.PROJECT / "previews" / "assets"
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.eevee.taa_render_samples = 16
sc.view_settings.view_transform = "AgX"
kt_look.apply_look(sc, "night")

P.append_collection("SET_bedroom.blend", "SET_bedroom")
P.set_world_from("SET_bedroom.blend", "WORLD_Night")
P.append_collection("CHR_kid.blend", "CHR_kid")
kid = bpy.data.objects["KID_Root"]; setr = bpy.data.objects["SET_Root"]

cd = bpy.data.cameras.new("QA"); cam = bpy.data.objects.new("QA", cd); sc.collection.objects.link(cam); sc.camera = cam
def shot(name, loc, target, lens, **props):
    for k, v in props.items():
        (setr if k in setr.keys() else kid)[k] = v
    sc.frame_set(1)
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cd.lens = lens; cd.clip_start = 0.01
    bpy.context.view_layer.update()
    sc.render.filepath = str(OUT / f"kid_{name}.png")
    bpy.ops.render.render(write_still=True); print("WROTE", sc.render.filepath)

# 1) standing in room centre, morning light: full body + face expressions
kid.location = (-0.3, -0.4, 0); kid.rotation_euler = (0, 0, 0)
setr["front_wall_visible"] = 0; setr["blanket_covered"] = 0.0
kt_look.apply_look(sc, "morning")
shot("stand_full", (-0.3, -2.4, 0.75), (-0.3, -0.4, 0.6), 35, morning=1.0)
shot("face_neutral", (-0.3, -0.95, 1.02), (-0.3, -0.4, 1.0), 50)
shot("face_scared", (-0.3, -0.95, 1.02), (-0.3, -0.4, 1.0), 50, mouth_open=0.5, brow_worry=1.0, eye_look_x=0.8)
shot("face_closed", (-0.3, -0.95, 1.02), (-0.3, -0.4, 1.0), 50, mouth_open=0.0, brow_worry=0.0, eye_look_x=0.0, eyes_open=0.0)

# 2) lying in bed at night
kt_look.apply_look(sc, "night")
kid["eyes_open"] = 1.0; kid["eye_look_x"] = 0.0
setr["morning"] = 0.0; setr["blanket_covered"] = 1.0; setr["front_wall_visible"] = 1
P.place_kid_lying()
shot("bed_topdown", (0.6, 0.55, 2.6), (0.6, 0.56, 0.0), 22)
head = bpy.data.objects["ANCHOR_HeadCenter"].matrix_world.translation
shot("bed_face_above", head + Vector((0, -0.03, 0.55)), head, 50, eye_look_x=0.7, brow_worry=0.8, mouth_open=0.45)
P.pose_hand_on_blanket("L")
hand = bpy.data.objects["ANCHOR_HandL"].matrix_world.translation
shot("bed_hand", hand + Vector((0.25, -0.2, 0.3)), hand, 50, eye_look_x=0.0, brow_worry=0.0, mouth_open=0.0)
shot("bed_hand_s03", hand + Vector((-0.05, -0.12, 0.42)), hand, 50)
shot("bed_side", (-0.35, 0.4, 0.95), (0.6, 0.75, 0.6), 24, eye_look_y=0.0, brow_worry=0.0)
