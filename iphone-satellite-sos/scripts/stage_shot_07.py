"""Stage SHOT_07 — "Jadi iPhone menunjukkan arah. Geser ke kiri sedikit... ya, di situ!"
Point-of-view close-up of the iPhone held in the hiker's hand at dusk in the mountains.
Screen shows the satellite pointing interface:
  - Frames 1-50: arrow and dot indicate satellite is to the left (-50 deg).
  - Frames 51-160: hiker smoothly turns body 20 deg to the left; horizon shifts in background;
    arrow and satellite dot smoothly rotate to zenith (0 deg).
  - Frames 161-200: connected state activates (ring turns green, check mark pops in).
  - Frames 201-240: connection held steady.
Rendered at 60 fps (4.0 s, 240 frames). Eevee, no overlays.
Claim: sos-04 (iPhone points the user towards the satellite).

blender -b --python scripts/stage_shot_07.py -> scenes/shot_07.blend
"""
import math, sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
import shot_common as S

F1 = 240
sc = S.new_scene("SHOT_07", F1)
sc.render.fps = 60

# 1. Environment & Character
S.env_mountain(dusk=0.20)
rig = S.hiker("POSE_HoldPhone")
spot = bpy.data.objects["ANCHOR_HikerSpot"].matrix_world.translation

gx, gy = spot.x + 0.6, spot.y - 4.2
rig.location = (gx, gy, S.ground_z(gx, gy))
rig.rotation_euler = (0, 0, math.radians(8))

# 2. Phone + Pointing UI
proot, ui = S.phone_in_hand({
    "pointing_visible": 1.0,
    "sat_angle": -50.0,
    "arrow_angle": -50.0,
    "connected": 0.0,
    "ui_glow": 2.5
}, slide=0.085)

# Hide non-POV character meshes (head, torso, legs, pack) so valley horizon is clear
hide_keywords = (
    "Head", "Cap", "Eye", "Nose", "Mouth", "Ear", "Brow", "Collar",
    "Torso", "Backpack", "Pack", "Belt", "Buckle", "Hips",
    "Thigh", "Shin", "Foot", "Boot", "Sole", "Laces", "SleepMat",
    "JacketHem", "Strap"
)
for o in bpy.data.objects:
    if any(k in o.name for k in hide_keywords):
        o.hide_render = True
        o.hide_viewport = True

# 3. Animate Hiker turning left ("Geser ke kiri sedikit...")
# Frame 1-50: holding steady
# Frame 51-160: rotating 20 deg left (math.radians(8) -> math.radians(28))
# Frame 161-240: holding aligned position
for f, deg in ((1, 8.0), (50, 8.0), (160, 28.0), (F1, 28.0)):
    rig.rotation_euler.z = math.radians(deg)
    rig.keyframe_insert("rotation_euler", index=2, frame=f)

# 4. Animate Pointing UI
# Satellite dot angle & direction arrow angle: -50 deg -> 0 deg
for f, ang in ((1, -50.0), (50, -50.0), (160, 0.0), (F1, 0.0)):
    ui["sat_angle"] = ang
    ui.keyframe_insert('["sat_angle"]', frame=f)
    ui["arrow_angle"] = ang
    ui.keyframe_insert('["arrow_angle"]', frame=f)

# Connected indicator: 0.0 -> 1.0
for f, val in ((1, 0.0), (155, 0.0), (180, 1.0), (F1, 1.0)):
    ui["connected"] = val
    ui.keyframe_insert('["connected"]', frame=f)

# Smooth ease for rig and UI
S.ease_all(rig)
S.ease_all(ui)

# 5. Camera POV setup
screen = bpy.data.objects["ANCHOR_ScreenCenter"]
tgt = S.empty("CAM_SHOT_07_Target")
tgt.parent = screen

cam = S.camera("CAM_SHOT_07", 65)
cam.parent = rig
con = cam.constraints.new("TRACK_TO")
con.target = tgt
con.track_axis, con.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"

# Subtle handheld organic float
for f, off_z in ((1, 0.0), (60, 0.003), (120, -0.002), (180, 0.002), (F1, 0.0)):
    cam.location = (-0.02, 0.07, 1.66 + off_z)   # higher/back: hand no longer fills the lower third
    cam.keyframe_insert("location", frame=f)
S.ease_all(cam)

# Depth of field focusing on the screen
cd = cam.data
cd.dof.use_dof = True
cd.dof.focus_object = tgt
cd.dof.aperture_fstop = 3.5

# 6. Lighting (warm key from hiker side, cool mountain rim)
for name, energy, col, rot in (
    ("SHOT07_Key", 2.4, (1.0, 0.85, 0.65), (55, 0, 150)),
    ("SHOT07_Rim", 1.2, (0.65, 0.75, 1.0), (60, 0, -20))
):
    L = bpy.data.lights.new(name, "SUN")
    L.energy, L.color, L.angle = energy, col, math.radians(8)
    o = bpy.data.objects.new(name, L)
    o.rotation_euler = tuple(math.radians(a) for a in rot)
    sc.collection.objects.link(o)

S.macro_shadows(max_res=0.0001, filter_radius=2.0, pool="512")

# Reset to frame 1
sc.frame_set(1)

sc["shot_id"] = "SHOT_07"
sc["claims"] = "sos-04"
sc["fps"] = 60
S.save("shot_07")
