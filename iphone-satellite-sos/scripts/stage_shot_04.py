"""Stage SHOT_04 — "Bukan ke menara HP. Tapi langsung ke satelit di luar angkasa!"
Low-angle hero from in front of the hiker's feet: starts with the hiker + phone (back of the phone) low in frame and
the peak behind, then tilts up into an empty dusk sky (no towers anywhere) where one bright point drifts across.
That point ends near frame centre for the match cut to the satellite in SHOT_05.
Frames 1-210 (3.5 s @ 60 fps, PROVISIONAL until VO). Eevee, no overlays. Claim: sos-02 (direct connection to a satellite).
The sky dot is illustrative: real satellites are much farther and usually not visible like this at dusk.

blender -b --python scripts/stage_shot_04.py -> scenes/shot_04.blend
"""
import math, sys
from pathlib import Path
import bpy
from mathutils import Vector, Euler
sys.path.insert(0, str(Path(__file__).resolve().parent))
import shot_common as S

F1 = 210
sc = S.new_scene("SHOT_04", F1)
sc.render.fps = 60
env = S.env_mountain(dusk=0.45, sat_glow=0.0)

for f, v in ((1, 0.42), (F1, 0.62)):
    env["dusk"] = v
    env.keyframe_insert('["dusk"]', frame=f)
for f, v in ((1, 0.0), (60, 0.0), (110, 60.0), (F1, 60.0)):
    env["sat_glow"] = v
    env.keyframe_insert('["sat_glow"]', frame=f)
S.ease_all(env)

rig = S.hiker("POSE_HoldPhone")
spot = bpy.data.objects["ANCHOR_HikerSpot"].matrix_world.translation
gx, gy = spot.x + 0.6, spot.y - 4.2
gz = S.ground_z(gx, gy)
rig.location = (gx, gy, gz)
rig.rotation_euler = (0, 0, math.radians(8.4))
S.phone_in_hand({"nosignal_visible": 1.0, "ui_glow": 1.6}, slide=0.05)

dot = bpy.data.objects["SKY_SatellitePoint"]
dot.scale = (2.5, 2.5, 2.5)
for f, loc in ((1, (-80.0, 140.0, 290.0)), (F1, (15.0, 150.0, 340.0))):
    dot.location = loc
    dot.keyframe_insert("location", frame=f)
for fc in (dot.animation_data.action.fcurves if hasattr(dot.animation_data.action, "fcurves") else []):
    for kp in fc.keyframe_points:
        kp.interpolation = "LINEAR"

cam = S.camera("CAM_SHOT_04", 22)
cam.location = (gx - 0.35, gy - 1.6, gz + 0.28)
yaw = math.atan2(160.0 - cam.location.y, 0.0 - cam.location.x)


def rot(pitch_deg):
    p = math.radians(pitch_deg)
    d = Vector((math.cos(yaw) * math.cos(p), math.sin(yaw) * math.cos(p), math.sin(p)))  # p in radians (was sin(pitch): global degrees -> camera aimed at the ground)
    return d.to_track_quat("-Z", "Y").to_euler()


for f, pitch in ((1, 30.0), (24, 30.0), (F1, 62.0)):
    cam.rotation_euler = rot(pitch)
    cam.keyframe_insert("rotation_euler", frame=f)
S.ease_all(cam)

for name, energy, col, rot_ in (
    ("SHOT04_Key", 1.4, (1.0, 0.82, 0.62), (58, 0, 150)),
    ("SHOT04_Rim", 0.8, (0.65, 0.75, 1.0), (60, 0, -20))
):
    Ld = bpy.data.lights.new(name, "SUN")
    Ld.energy, Ld.color, Ld.angle = energy, col, math.radians(8)
    o = bpy.data.objects.new(name, Ld)
    o.rotation_euler = tuple(math.radians(a) for a in rot_)
    sc.collection.objects.link(o)

sc["shot_id"] = "SHOT_04"
sc["fps"] = 60
sc["claims"] = "sos-02"
S.save("shot_04")
