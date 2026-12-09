"""Stage SHOT_06 — "Dan ia bergerak sangat cepat."
Front-on-symmetry medium shot in the space set: camera is locked with the blue curved Earth
in the lower ~65% of the frame and deep space with stars above. The satellite sweeps rapidly
across the frame from right to left (entering outside the right edge at frame 1, passing through
center at frame 75, and clearing the left edge at frame 150), demonstrating that the satellite
is a fast-moving orbital target.
Frames 1-150 (2.5 s @ 60 fps, PROVISIONAL until VO). Eevee, no overlays.
Claim: sos-03 (satellites move at orbital velocity). Not to scale.

blender -b --python scripts/stage_shot_06.py -> scenes/shot_06.blend
"""
import math, sys
from pathlib import Path
import bpy
from mathutils import Vector, Matrix
sys.path.insert(0, str(Path(__file__).resolve().parent))
import shot_common as S

F1 = 150
sc = S.new_scene("SHOT_06", F1)
sc.render.fps = 60
d = S.append("space_set_v2.blend", ["SPACE_Earth", "SPACE_Satellite", "SPACE_Light"], ["SPACE_World"])
sc.world = d.worlds[0]
sc.view_settings.view_transform = "AgX"
root = bpy.data.objects["SPACE_Root"]
sat = bpy.data.objects["SAT_Orbit"]
pivot = bpy.data.objects["SAT_OrbitPivot"]

# Asset bug fix: apply Z (orbit) first, then X tilt
pivot.rotation_mode = "ZXY"

# Match earth_spin and clouds from shot_05 for continuity
root["earth_spin"] = 247.26
root["cloud_amount"] = 0.45

center_deg = 128.5
delta_deg = 6.5
start_deg = center_deg - delta_deg
end_deg = center_deg + delta_deg

# 1. First, calculate midpoint geometry for camera placement BEFORE adding keyframes
root["orbit_deg"] = center_deg
root.update_tag()
bpy.context.view_layer.update()

P_mid = sat.matrix_world.translation.copy()
R = P_mid.normalized()

root["orbit_deg"] = center_deg + 1.0
root.update_tag()
bpy.context.view_layer.update()

P_next = sat.matrix_world.translation.copy()
T = (P_next - P_mid).normalized()
N = R.cross(T).normalized()

# 2. Setup locked camera: front-on-symmetry medium shot
LENS = 40.0
cam = S.camera("CAM_SHOT_06", LENS, clip_start=0.01, clip_end=1000)
c_pos = P_mid + R * 2.8 + N * 1.8
target = P_mid - R * 0.4


def make_cam_quat(fwd, up_ref):
    fwd = fwd.normalized()
    right = fwd.cross(up_ref).normalized()
    up = right.cross(fwd).normalized()
    R_mat = Matrix((right, up, -fwd)).transposed()
    return R_mat.to_quaternion()


q = make_cam_quat(target - c_pos, R)
cam.location = c_pos
cam.rotation_mode = "QUATERNION"
cam.rotation_quaternion = q

# Keyframe locked camera at start and end
cam.keyframe_insert("location", frame=1)
cam.keyframe_insert("rotation_quaternion", frame=1)
cam.keyframe_insert("location", frame=F1)
cam.keyframe_insert("rotation_quaternion", frame=F1)

# 3. Animate orbit_deg with linear motion across frames 1 to F1
root["orbit_deg"] = start_deg
root.keyframe_insert('["orbit_deg"]', frame=1)
root["orbit_deg"] = end_deg
root.keyframe_insert('["orbit_deg"]', frame=F1)

# Linear interpolation for constant velocity
ad = root.animation_data
if ad and ad.action:
    fcs = list(getattr(ad.action, "fcurves", []) or [])
    if not fcs and hasattr(ad.action, "layers"):
        for layer in ad.action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    fcs.extend(bag.fcurves)
    for fc in fcs:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"

# Reset scene to frame 1
sc.frame_set(1)

# Eevee shadow optimizations to avoid GPU memory exhaustion / black frames
for n in ("EARTH_Clouds", "EARTH_Atmosphere"):
    bpy.data.objects[n].visible_shadow = False
for o in bpy.data.objects:
    if o.type == "LIGHT":
        o.data.shadow_maximum_resolution = 0.02
sc.eevee.shadow_pool_size = "256"

sc["shot_id"] = "SHOT_06"
sc["fps"] = 60
sc["claims"] = "sos-03"
sc["scale_note"] = "Earth radius 10 units; orbit radius 14.5; satellite enlarged. Not to scale."
S.save("shot_06")
