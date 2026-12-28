"""Stage SHOT_09 — "Tapi kamu harus di tempat terbuka, langit terlihat jelas."
High-angle crane-down onto the mountain clearing: starts high in the air showing the clearing
ringed by trees with open sky above, then cranes down toward the hiker holding the phone,
visually emphasizing the requirement for an open sky with clear line of sight to the horizon.
Frames 1-180 (3.0 s @ 60 fps, PROVISIONAL until VO). Eevee, no overlays.
Claim: sos-05 (requires open sky with direct view).

blender -b --python scripts/stage_shot_09.py -> scenes/shot_09.blend
"""
import math, sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
import shot_common as S

F1 = 180
sc = S.new_scene("SHOT_09", F1)
sc.render.fps = 60

# 1. Mountain clearing & sky
env = S.env_mountain(dusk=0.20)
S.conform_trail()   # asset trail floats/gaps when seen from above
rig = S.hiker("POSE_HoldPhone")
spot = bpy.data.objects["ANCHOR_HikerSpot"].matrix_world.translation

gx, gy = spot.x + 0.6, spot.y - 4.2
gz = S.ground_z(gx, gy)
rig.location = (gx, gy, gz)
rig.rotation_euler = (0, 0, math.radians(28.0))

# Phone held in hand
proot, ui = S.phone_in_hand({
    "pointing_visible": 1.0,
    "sat_angle": 0.0,
    "arrow_angle": 0.0,
    "connected": 1.0,
    "ui_glow": 2.5
}, slide=0.05)

# Subtle idle life
for f, deg in ((1, 28.0), (90, 28.8), (F1, 28.2)):
    rig.rotation_euler.z = math.radians(deg)
    rig.keyframe_insert("rotation_euler", index=2, frame=f)
S.ease_all(rig)

bpy.context.view_layer.update()

# 2. Camera setup: crane-down from high-angle
hiker_target = rig.matrix_world @ Vector((0, 0, 1.0))
tgt = S.empty("CAM_SHOT_09_Target", hiker_target)

LENS = 28.0
cam = S.camera("CAM_SHOT_09", LENS, clip_start=0.1, clip_end=3000)

con = cam.constraints.new("TRACK_TO")
con.target = tgt
con.track_axis, con.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"

# Crane-down path:
# Start: High elevation (Z + 12m, Y - 14m), looking steeply down
# End: Lower elevation (Z + 3.8m, Y - 7.5m), wider view of the sky dome
start_cam = Vector((gx + 2.5, gy - 13.5, gz + 12.0))
end_cam = Vector((gx + 1.2, gy - 7.2, gz + 3.6))

for f, loc in ((1, start_cam), (F1, end_cam)):
    cam.location = loc
    cam.keyframe_insert("location", frame=f)
S.ease_all(cam)

cd = cam.data
cd.dof.use_dof = True
cd.dof.focus_object = tgt
cd.dof.aperture_fstop = 5.6

# 3. Lighting
for name, energy, col, rot in (
    ("SHOT09_Key", 2.2, (1.0, 0.85, 0.65), (55, 0, 150)),
    ("SHOT09_Rim", 1.2, (0.65, 0.75, 1.0), (60, 0, -20))
):
    L = bpy.data.lights.new(name, "SUN")
    L.energy, L.color, L.angle = energy, col, math.radians(8)
    o = bpy.data.objects.new(name, L)
    o.rotation_euler = tuple(math.radians(a) for a in rot)
    sc.collection.objects.link(o)

S.macro_shadows(max_res=0.001, filter_radius=1.5, pool="512")   # wide shot

sc["shot_id"] = "SHOT_09"
sc["fps"] = 60
sc["claims"] = "sos-05"
S.save("shot_09")
