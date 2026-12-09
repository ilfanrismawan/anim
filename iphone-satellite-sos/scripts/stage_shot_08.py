"""Stage SHOT_08 — "Pegang saja seperti biasa. Tidak perlu diangkat tinggi."
Side-on profile medium shot of the hiker holding the iPhone normally in front of the chest.
Background features the misty mountain path, pine trees, and distant peak at dusk.
Camera is locked to emphasize the relaxed posture and clear demonstration that lifting
the arm up high is unnecessary.
Frames 1-210 (3.5 s @ 60 fps, PROVISIONAL until VO). Eevee, no overlays.
Claim: sos-05 (hold naturally, no need to raise arm high).

blender -b --python scripts/stage_shot_08.py -> scenes/shot_08.blend
"""
import math, sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
import shot_common as S

F1 = 210
sc = S.new_scene("SHOT_08", F1)
sc.render.fps = 60

# 1. Environment & Character setup
S.env_mountain(dusk=0.20)
rig = S.hiker("POSE_HoldPhone")
spot = bpy.data.objects["ANCHOR_HikerSpot"].matrix_world.translation

gx, gy = spot.x + 0.6, spot.y - 4.2
gz = S.ground_z(gx, gy)
rig.location = (gx, gy, gz)
yaw_deg = 28.0
rig.rotation_euler = (0, 0, math.radians(yaw_deg))

# Subtle breathing and idle posture life across 210 frames
for f, deg in ((1, 28.0), (105, 29.0), (F1, 28.2)):
    rig.rotation_euler.z = math.radians(deg)
    rig.keyframe_insert("rotation_euler", index=2, frame=f)
S.ease_all(rig)

# 2. Phone + Connected Pointing UI
proot, ui = S.phone_in_hand({
    "pointing_visible": 1.0,
    "sat_angle": 0.0,
    "arrow_angle": 0.0,
    "connected": 1.0,
    "ui_glow": 2.5
}, slide=0.05)

bpy.context.view_layer.update()

# shows the claim ("no need to hold it up high"): phone starts held up high, then comes down to a relaxed chest hold
S.raise_then_lower_phone(rig, [(1, 1.0), (40, 1.0), (75, 0.95), (135, 0.0), (F1, 0.0)])
bpy.context.view_layer.update()
# 3. Camera setup: side-on locked medium shot
hiker_torso = rig.matrix_world @ Vector((0, 0, 1.10))
tgt = S.empty("CAM_SHOT_08_Target", hiker_torso)

cam_dist = 2.8
LENS = 40.0
cam = S.camera("CAM_SHOT_08", LENS, clip_start=0.1, clip_end=1000)

cam_local = Vector((-cam_dist, -0.6, 1.15))
cam.location = rig.matrix_world @ cam_local

con = cam.constraints.new("TRACK_TO")
con.target = tgt
con.track_axis, con.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"

# Camera is locked! Keyframe at frame 1 and F1
cam.keyframe_insert("location", frame=1)
cam.keyframe_insert("location", frame=F1)

# Depth of field
cd = cam.data
cd.dof.use_dof = True
cd.dof.focus_object = tgt
cd.dof.aperture_fstop = 4.0

# 4. Lighting (warm key from front-right, cool mountain rim from behind)
for name, energy, col, rot in (
    ("SHOT08_Key", 2.2, (1.0, 0.85, 0.65), (55, 0, 150)),
    ("SHOT08_Rim", 1.2, (0.65, 0.75, 1.0), (60, 0, -20))
):
    L = bpy.data.lights.new(name, "SUN")
    L.energy, L.color, L.angle = energy, col, math.radians(8)
    o = bpy.data.objects.new(name, L)
    o.rotation_euler = tuple(math.radians(a) for a in rot)
    sc.collection.objects.link(o)

S.macro_shadows(max_res=0.0008, filter_radius=1.5, pool="512")   # medium shot: macro texels not needed

sc["shot_id"] = "SHOT_08"
sc["fps"] = 60
sc["claims"] = "sos-05"
S.save("shot_08")
