"""Stage SHOT_02 — "Kamu mau minta tolong, tapi tidak ada sinyal sama sekali."
Over-the-shoulder medium close-up, slow dolly-in from shoulder to the phone screen showing the no-signal UI
(empty bars + red cross, Wi-Fi off). Same clearing and light as SHOT_01; the hiker faces down the valley
(toward -Y), so the dusk valley is the background. Frames 1-210 (3.5 s @ 60 fps, PROVISIONAL until VO). Eevee, no overlays.
Claim: sos-01 (needs no cellular/Wi-Fi coverage).

blender -b --python scripts/stage_shot_02.py -> scenes/shot_02.blend
"""
import math, sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
import shot_common as S

F1 = 210
sc = S.new_scene("SHOT_02", F1)
sc.render.fps = 60
S.env_mountain(dusk=0.20)
rig = S.hiker("POSE_HoldPhone")
spot = bpy.data.objects["ANCHOR_HikerSpot"].matrix_world.translation

gx, gy = spot.x + 0.6, spot.y - 4.2
rig.location = (gx, gy, S.ground_z(gx, gy))
rig.rotation_euler = (0, 0, math.radians(8))
proot, ui = S.phone_in_hand({"nosignal_visible": 1.0, "ui_glow": 1.6}, slide=0.05)

# Breathing sway across 210 frames
for f, deg in ((1, 8.0), (104, 9.2), (F1, 8.4)):
    rig.rotation_euler.z = math.radians(deg)
    rig.keyframe_insert("rotation_euler", index=2, frame=f)

cam = S.camera("CAM_SHOT_02", 62)
cam.parent = rig
bpy.context.view_layer.update()
screen = bpy.data.objects["ANCHOR_ScreenCenter"]
tgt = S.empty("CAM_SHOT_02_Target")
tgt.parent = screen
con = cam.constraints.new("TRACK_TO")
con.target = tgt
con.track_axis, con.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"

for f, loc in ((1, (-0.50, 0.38, 2.04)), (F1, (-0.30, -0.04, 1.66))):
    cam.location = loc
    cam.keyframe_insert("location", frame=f)
S.ease_all(cam)

cd = cam.data
cd.dof.use_dof = True
cd.dof.focus_object = tgt
cd.dof.aperture_fstop = 2.8

for name, energy, col, rot in (
    ("SHOT02_Key", 2.2, (1.0, 0.82, 0.62), (58, 0, 150)),
    ("SHOT02_Rim", 1.0, (0.65, 0.75, 1.0), (60, 0, -20))
):
    L = bpy.data.lights.new(name, "SUN")
    L.energy, L.color, L.angle = energy, col, math.radians(8)
    o = bpy.data.objects.new(name, L)
    o.rotation_euler = tuple(math.radians(a) for a in rot)
    sc.collection.objects.link(o)

sc["shot_id"] = "SHOT_02"
sc["fps"] = 60
sc["claims"] = "sos-01"
S.save("shot_02")
