"""Stage SHOT_13 — "Lalu pesanmu diperkecil. Rata-rata jadi tiga kali lebih kecil."
Isometric medium shot of three emergency message blocks sitting on a subtle reference grid.
The three blocks slide inwards and compress 3x into a single compact message bubble:
  - Frames 1-50: Three message bubbles float side-by-side ("Lalu pesanmu diperkecil...").
  - Frames 51-120: Compression animation: side blocks slide into center, squash & stretch pop into 1 block (3x smaller).
  - Frames 121-180: Compact block glows with verification energy.
  - Frames 181-240: Compact block lifts upward as camera pedestals up, ready to receive payload metadata.
Frames 1-240 (4.0 s @ 60 fps). Eevee, no overlays.
Claim: sos-08 (emergency SOS messages are compressed on average 3x smaller to fit narrow bandwidth).

blender -b --python scripts/stage_shot_13.py -> scenes/shot_13.blend
"""
import math, sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
import shot_common as S

F1 = 240
sc = S.new_scene("SHOT_13", F1)
sc.render.fps = 60

# 1. Append FX_Message from fx_concepts_v2.blend
S.append("fx_concepts_v2.blend", ["FX_Message"])

msg_root = bpy.data.objects["MSG_Root"]
msg_root.location = (0, 0, 0)
msg_root.rotation_euler = (0, 0, 0)

# Hide metadata icons in shot 13 (they pop in during shot 14)
for o in bpy.data.objects:
    if o.name.startswith("MSG_Icon_") or o.name.startswith("MSG_Pin") or o.name.startswith("MSG_Alt") or o.name.startswith("MSG_Bat"):
        o.hide_render = True
        o.hide_viewport = True

# 2. Add subtle reference grid floor
grid_mat = bpy.data.materials.new("SHOT13_GridMat")
grid_mat.use_nodes = True
g_nodes = grid_mat.node_tree.nodes
g_links = grid_mat.node_tree.links
bsdf = g_nodes.get("Principled BSDF")
if bsdf:
    bsdf.inputs["Base Color"].default_value = (0.08, 0.11, 0.18, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.85

bpy.ops.mesh.primitive_plane_add(size=120.0, location=(0, 0, -0.45))   # 8 m plane showed its far edge in frame
grid_floor = bpy.context.active_object
grid_floor.name = "SHOT13_GridFloor"
grid_floor.data.materials.append(grid_mat)

# 3. Animate Compression & Lift on MSG_Root
# compress: 0.0 -> 1.0 across frames 50 to 110
for f, val in ((1, 0.0), (50, 0.0), (110, 1.0), (F1, 1.0)):
    msg_root["compress"] = val
    msg_root.keyframe_insert(data_path='["compress"]', frame=f)

# Message lift: gentle float, then lift up on frames 170-230
for f, z in ((1, 0.0), (50, 0.02), (110, 0.0), (170, 0.0), (230, 0.35), (F1, 0.35)):
    msg_root.location.z = z
    msg_root.keyframe_insert("location", index=2, frame=f)

S.ease_all(msg_root)

# 4. Camera Setup: Isometric 3/4 angle with pedestal-up
tgt = S.empty("CAM_SHOT_13_Target", (0, 0, 0.1))

cam = S.camera("CAM_SHOT_13", 38.0, clip_start=0.1, clip_end=500)   # 50 mm cropped the outer bubbles
con = cam.constraints.new("TRACK_TO")
con.target = tgt
con.track_axis, con.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"

# Camera pedestals up along Z as the compressed block lifts
cam_y = -2.6
cam_x = 1.4
for f, cz, tz in (
    (1,   1.2, 0.1),
    (150, 1.25, 0.1),
    (F1,  1.55, 0.4),
):
    cam.location = (cam_x, cam_y, cz)
    cam.keyframe_insert("location", frame=f)
    tgt.location = (0.14, 0.0, tz)
    tgt.keyframe_insert("location", frame=f)

S.ease_all(cam)
S.ease_all(tgt)

# Depth of field
cd = cam.data
cd.dof.use_dof = True
cd.dof.focus_object = tgt
cd.dof.aperture_fstop = 4.5

# 5. Lighting: Crisp isometric tech-product lighting
world = bpy.data.worlds.new("SHOT_13_World")
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs["Color"].default_value = (0.035, 0.05, 0.085, 1.0)
    bg.inputs["Strength"].default_value = 1.0
sc.world = world

for name, energy, col, rot in (
    ("SHOT13_Key", 3.0, (1.0, 0.98, 0.92), (55, 0, 35)),
    ("SHOT13_Rim", 1.8, (0.4, 0.75, 1.0), (-50, 0, 150)),
    ("SHOT13_Fill", 0.9, (0.7, 0.85, 1.0), (35, 0, -75)),
):
    L = bpy.data.lights.new(name, "SUN")
    L.energy, L.color, L.angle = energy, col, math.radians(6)
    o = bpy.data.objects.new(name, L)
    o.rotation_euler = tuple(math.radians(a) for a in rot)
    sc.collection.objects.link(o)

S.macro_shadows(max_res=0.0005, filter_radius=1.5, pool="512")

sc["shot_id"] = "SHOT_13"
sc["claims"] = "sos-08"
sc["fps"] = 60
S.save("shot_13")
