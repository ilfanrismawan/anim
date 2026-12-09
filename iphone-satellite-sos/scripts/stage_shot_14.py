"""Stage SHOT_14 — "Pesan itu juga membawa lokasimu, ketinggian, dan sisa baterai."
Hero medium shot of the compressed emergency message block.
Three 3D payload metadata icons pop in sequentially with bounce:
  - Frames 1-35: Compressed message block centered in frame ("Pesan itu juga membawa...").
  - Frames 36-65: Location pin icon pops in with bounce ("...lokasimu...").
  - Frames 75-105: Elevation / mountain arrow icon pops in with bounce ("...ketinggian...").
  - Frames 115-145: Battery status icon pops in with bounce ("...dan sisa baterai.").
  - Frames 146-240: Complete payload package floats stably with subtle organic glow.
Frames 1-240 (4.0 s @ 60 fps). Eevee, no overlays.
Claim: sos-09 (emergency message payload includes precise GPS location, altitude, and phone battery percentage).

blender -b --python scripts/stage_shot_14.py -> scenes/shot_14.blend
"""
import math, sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
import shot_common as S

F1 = 240
sc = S.new_scene("SHOT_14", F1)
sc.render.fps = 60

# 1. Append FX_Message from fx_concepts_v2.blend
S.append("fx_concepts_v2.blend", ["FX_Message"])

msg_root = bpy.data.objects["MSG_Root"]
msg_root.location = (0, 0, 0)
msg_root.rotation_euler = (0, 0, 0)

# Start with single compressed block (held from shot 13)
msg_root["compress"] = 1.0
msg_root.keyframe_insert(data_path='["compress"]', frame=1)

# Subtle organic hover across 240 frames
for f, z in ((1, 0.0), (60, 0.03), (120, -0.01), (180, 0.03), (F1, 0.0)):
    msg_root.location.z = z
    msg_root.keyframe_insert("location", index=2, frame=f)

# 2. Sequential icon pop-in animation:
# icon_pin: 0 -> 1 (frames 36 to 65)
for f, val in ((1, 0.0), (35, 0.0), (65, 1.0), (F1, 1.0)):
    msg_root["icon_pin"] = val
    msg_root.keyframe_insert(data_path='["icon_pin"]', frame=f)

# icon_altitude: 0 -> 1 (frames 75 to 105)
for f, val in ((1, 0.0), (75, 0.0), (105, 1.0), (F1, 1.0)):
    msg_root["icon_altitude"] = val
    msg_root.keyframe_insert(data_path='["icon_altitude"]', frame=f)

# icon_battery: 0 -> 1 (frames 115 to 145)
for f, val in ((1, 0.0), (115, 0.0), (145, 1.0), (F1, 1.0)):
    msg_root["icon_battery"] = val
    msg_root.keyframe_insert(data_path='["icon_battery"]', frame=f)

S.ease_all(msg_root)

# 3. Camera Setup: Hero 3/4 angle
tgt = S.empty("CAM_SHOT_14_Target", (0.06, 0, 0.25))

cam = S.camera("CAM_SHOT_14", 35.0, clip_start=0.1, clip_end=500)   # 45 mm cropped the battery icon
con = cam.constraints.new("TRACK_TO")
con.target = tgt
con.track_axis, con.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"

# Camera gently dollies in
for f, dist in ((1, 2.8), (F1, 2.3)):
    cam.location = (0.7 * (dist / 2.5), -2.2 * (dist / 2.5), 1.0 * (dist / 2.5))
    cam.keyframe_insert("location", frame=f)

S.ease_all(cam)

# Depth of field focusing on the message and icons
cd = cam.data
cd.dof.use_dof = True
cd.dof.focus_object = tgt
cd.dof.aperture_fstop = 4.0

# 4. Lighting: Hero product studio lighting
world = bpy.data.worlds.new("SHOT_14_World")
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs["Color"].default_value = (0.04, 0.05, 0.09, 1.0)
    bg.inputs["Strength"].default_value = 1.0
sc.world = world

for name, energy, col, rot in (
    ("SHOT14_Key", 3.2, (1.0, 0.96, 0.90), (50, 0, 30)),
    ("SHOT14_RimL", 2.0, (0.4, 0.75, 1.0), (-45, 0, 140)),
    ("SHOT14_Fill", 1.0, (0.7, 0.85, 1.0), (35, 0, -80)),
):
    L = bpy.data.lights.new(name, "SUN")
    L.energy, L.color, L.angle = energy, col, math.radians(6)
    o = bpy.data.objects.new(name, L)
    o.rotation_euler = tuple(math.radians(a) for a in rot)
    sc.collection.objects.link(o)

S.macro_shadows(max_res=0.0005, filter_radius=1.5, pool="512")

sc["shot_id"] = "SHOT_14"
sc["claims"] = "sos-09"
sc["fps"] = 60
S.save("shot_14")
