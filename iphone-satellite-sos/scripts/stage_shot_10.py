"""Stage SHOT_10 — "Pohon lebat, bukit, dan gedung tinggi bisa menghalangi."
Side-on cross-section strip showing why obstacles block satellite signal.
Lateral truck camera move reveals three obstacles in sequence:
  - Frames 1-45: Open spot ray clear; Tree spot ray strikes pine trees -> orange block flash.
  - Frames 46-100: Camera trucks to Hill; ray strikes rocky mountain slope -> orange block flash.
  - Frames 101-160: Camera trucks to Building; ray strikes tall apartment building -> orange block flash.
  - Frames 161-210: Settles on blocked obstacles with glowing flash warnings held steady.
Rendered at 60 fps (3.5 s, 210 frames). Eevee, no overlays.
Claim: sos-06 (dense foliage, hills, and buildings can obstruct satellite signal).

blender -b --python scripts/stage_shot_10.py -> scenes/shot_10.blend
"""
import math, sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
import shot_common as S

F1 = 210
sc = S.new_scene("SHOT_10", F1)
sc.render.fps = 60

# 1. Append FX_BlockerSet
S.append("fx_concepts_v2.blend", ["FX_BlockerSet"])

root = bpy.data.objects["FXB_Root"]

# 2. Animate ray travel properties on FXB_Root
# ray_open: clear unobstructed beam from the start
root["ray_open"] = 1.0
root.keyframe_insert(data_path='["ray_open"]', frame=1)

# ray_tree: 0.0 at frame 1..10 -> 1.0 at frame 45 (strikes tree)
for f, val in ((1, 0.0), (10, 0.0), (45, 1.0), (F1, 1.0)):
    root["ray_tree"] = val
    root.keyframe_insert(data_path='["ray_tree"]', frame=f)

# ray_hill: 0.0 at frame 1..50 -> 1.0 at frame 95 (strikes hill)
for f, val in ((1, 0.0), (50, 0.0), (95, 1.0), (F1, 1.0)):
    root["ray_hill"] = val
    root.keyframe_insert(data_path='["ray_hill"]', frame=f)

# ray_building: 0.0 at frame 1..105 -> 1.0 at frame 150 (strikes building)
for f, val in ((1, 0.0), (105, 0.0), (150, 1.0), (F1, 1.0)):
    root["ray_building"] = val
    root.keyframe_insert(data_path='["ray_building"]', frame=f)

# block_flash: held at 1.0 for full visual warning
root["block_flash"] = 1.0
root.keyframe_insert(data_path='["block_flash"]', frame=1)

S.ease_all(root)

# 3. Camera setup: CAM_SHOT_10
LENS = 28.0
cam = S.camera("CAM_SHOT_10", LENS, clip_start=0.1, clip_end=500)
tgt = S.empty("CAM_SHOT_10_Target")

con = cam.constraints.new("TRACK_TO")
con.target = tgt
con.track_axis, con.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"

# Camera truck keyframes:
# Rhythmically tracks from Open/Tree (-11.0) -> Tree hit (-6.5) -> Hill hit (+1.0) -> Building hit (+8.5) -> Settle (+9.0)
cam_track = [
    (1,   -11.0),
    (45,  -6.5),
    (100,  1.0),
    (155,  8.5),
    (210,  9.0),
]

for f, x in cam_track:
    cam.location = (x, -17.0, 4.0)
    cam.keyframe_insert("location", frame=f)
    tgt.location = (x, 0.0, 4.0)
    tgt.keyframe_insert("location", frame=f)

S.ease_all(cam)
S.ease_all(tgt)

# Depth of field: subtle soft focus on distant backdrop
cd = cam.data
cd.dof.use_dof = True
cd.dof.focus_object = tgt
cd.dof.aperture_fstop = 5.6

# 4. Lighting: Sun key light for clean shadows + cool sky rim
world = bpy.data.worlds.new("SHOT_10_World")
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs["Color"].default_value = (0.08, 0.10, 0.16, 1.0)
    bg.inputs["Strength"].default_value = 1.0
sc.world = world

for name, energy, col, rot in (
    ("SHOT10_SunKey", 3.2, (1.0, 0.95, 0.88), (52, 0, 40)),
    ("SHOT10_SkyRim", 1.0, (0.65, 0.78, 1.0), (60, 0, -140)),
):
    L = bpy.data.lights.new(name, "SUN")
    L.energy, L.color, L.angle = energy, col, math.radians(6)
    o = bpy.data.objects.new(name, L)
    o.rotation_euler = tuple(math.radians(a) for a in rot)
    sc.collection.objects.link(o)

S.macro_shadows(max_res=0.0001, filter_radius=2.0, pool="512")

sc["shot_id"] = "SHOT_10"
sc["claims"] = "sos-06"
sc["fps"] = 60
S.save("shot_10")
