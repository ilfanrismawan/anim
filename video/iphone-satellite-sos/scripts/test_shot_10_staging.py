import bpy, math
from pathlib import Path
from mathutils import Vector

sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.fps = 60
sc.frame_start, sc.frame_end = 1, 210

root = bpy.data.objects["FXB_Root"]
# Keyframe rays
root["ray_open"] = 1.0
root.keyframe_insert(data_path='["ray_open"]', frame=1)

# ray_tree: 0.0 at frame 10 -> 1.0 at frame 45
root["ray_tree"] = 0.0
root.keyframe_insert(data_path='["ray_tree"]', frame=1)
root.keyframe_insert(data_path='["ray_tree"]', frame=10)
root["ray_tree"] = 1.0
root.keyframe_insert(data_path='["ray_tree"]', frame=45)

# ray_hill: 0.0 at frame 55 -> 1.0 at frame 95
root["ray_hill"] = 0.0
root.keyframe_insert(data_path='["ray_hill"]', frame=1)
root.keyframe_insert(data_path='["ray_hill"]', frame=55)
root["ray_hill"] = 1.0
root.keyframe_insert(data_path='["ray_hill"]', frame=95)

# ray_building: 0.0 at frame 105 -> 1.0 at frame 150
root["ray_building"] = 0.0
root.keyframe_insert(data_path='["ray_building"]', frame=1)
root.keyframe_insert(data_path='["ray_building"]', frame=105)
root["ray_building"] = 1.0
root.keyframe_insert(data_path='["ray_building"]', frame=150)

# Camera lateral truck
cam_data = bpy.data.cameras.new("CAM_SHOT_10")
cam_data.lens = 28.0
cam = bpy.data.objects.new("CAM_SHOT_10", cam_data)
sc.collection.objects.link(cam)
sc.camera = cam

# Ease camera from X=-10.5 to X=+8.5
for f, x in ((1, -10.5), (210, 8.5)):
    cam.location = (x, -17.0, 4.0)
    cam.keyframe_insert("location", frame=f)

tgt = bpy.data.objects.new("CAM_SHOT_10_Target", None)
sc.collection.objects.link(tgt)
for f, x in ((1, -10.5), (210, 8.5)):
    tgt.location = (x, 0.0, 4.0)
    tgt.keyframe_insert("location", frame=f)

con = cam.constraints.new("TRACK_TO")
con.target = tgt
con.track_axis, con.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"

# Ease curves
for ob in (root, cam, tgt):
    ad = ob.animation_data
    if ad and ad.action:
        act = ad.action
        fcs = list(getattr(act, "fcurves", []) or [])
        if not fcs and hasattr(act, "layers"):
            for layer in act.layers:
                for strip in layer.strips:
                    for bag in strip.channelbags:
                        fcs.extend(bag.fcurves)
        for fc in fcs:
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"
                kp.easing = "EASE_IN_OUT"

out_dir = Path("D:/Anim/video/iphone-satellite-sos/previews")
out_dir.mkdir(parents=True, exist_ok=True)

for f in (1, 45, 105, 165, 210):
    sc.frame_set(f)
    bpy.context.view_layer.update()
    sc.render.filepath = str(out_dir / f"shot_10_seq_f{f:03d}.png")
    bpy.ops.render.render(write_still=True)
    print(f"Rendered frame {f}")
