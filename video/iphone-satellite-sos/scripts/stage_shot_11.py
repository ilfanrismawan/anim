"""Stage SHOT_11 — "Jalan ke satelit itu sempit. Hanya pesan kecil yang muat."
Front-on symmetrical view of the narrow glowing signal pipe stretching towards the satellite.
In the foreground, a large uncompressed message block (3 bubbles wide) tries to enter the pipe,
bumps against the narrow mouth rim, and gets stuck, demonstrating the bandwidth bottleneck.
Frames 1-180 (3.0 s @ 60 fps). Eevee, no overlays.
Claim: sos-03 (satellite bandwidth is extremely narrow; only small/compressed messages fit).

blender -b --python scripts/stage_shot_11.py -> scenes/shot_11.blend
"""
import math, sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
import shot_common as S

F1 = 180
sc = S.new_scene("SHOT_11", F1)
sc.render.fps = 60

# 1. Append FX_Pipe and FX_Message from fx_concepts_v2.blend
S.append("fx_concepts_v2.blend", ["FX_Pipe", "FX_Message"])

# Append satellite from space_set_v2.blend
S.append("space_set_v2.blend", ["SPACE_Satellite"])

# 2. Position assets:
pipe_root = bpy.data.objects["PIPE_Root"]
pipe_root.location = (0, 0, 0)
pipe_root.rotation_euler = (0, 0, 0)

# Unparent and position Satellite at the top end of the pipe
sat_root = bpy.data.objects["SAT_Root"]
sat_root.parent = None
sat_root.location = (0, 0.0, 7.8)
sat_root.scale = (0.60, 0.60, 0.60)
sat_root.rotation_euler = (math.radians(110), 0, math.radians(180))

# Message block: large uncompressed 3-block message
msg_root = bpy.data.objects["MSG_Root"]
msg_root.location = (0, 0, -2.0)
msg_root.rotation_euler = (0, 0, 0)

# Hide message icons in shot 11 (icons pop in later in SHOT_14)
for o in bpy.data.objects:
    if o.name.startswith("MSG_Icon_") or o.name.startswith("MSG_Pin") or o.name.startswith("MSG_Alt") or o.name.startswith("MSG_Bat"):
        o.hide_render = True
        o.hide_viewport = True

# 3. Animate Message Block bumping into the narrow pipe mouth:
msg_root.scale = (1.1, 1.1, 1.1)   # wider than the pipe mouth (inner radius 0.25) so the jam reads
msg_keyframes = [
    (1,   (0.0, 0.0, -2.0), (0.0, 0.0, 0.0)),
    (45,  (0.0, 0.0, -0.35), (0.0, 0.0, 0.0)),
    (52,  (0.0, 0.0, -0.22), (math.radians(-4), 0.0, math.radians(3))),   # hits the rim
    (62,  (0.0, 0.0, -0.42), (math.radians(2), 0.0, math.radians(-2))),   # bounces back
    (78,  (0.0, 0.0, -0.30), (0.0, 0.0, 0.0)),                            # stuck under the mouth
    (100, (0.0, 0.0, -0.30), (0.0, 0.0, 0.0)),
    (125, (-1.6, 0.25, -0.95), (0.0, 0.0, math.radians(10))),              # gives up, slides aside
    (F1,  (-1.7, 0.25, -1.0), (0.0, 0.0, math.radians(10))),
]
for f, loc, rot in msg_keyframes:
    msg_root.location = loc
    msg_root.keyframe_insert("location", frame=f)
    msg_root.rotation_euler = rot
    msg_root.keyframe_insert("rotation_euler", frame=f)
S.ease_all(msg_root)

# a small message (one bubble, same material) fits and travels up the pipe
from asset_lib import rounded_slab, prism
small = S.empty("SHOT11_SmallMsg", (0.0, 0.0, -1.3))
bub = bpy.data.materials.get("MSG_Mat_Bubble")
edge = bpy.data.materials.get("MSG_Mat_Edge")
rounded_slab("SHOT11_SmallBody", 0.34, 0.27, 0.15, 0.06, (0, 0, 0), sc.collection, bub, small, bevel=0.012)
rounded_slab("SHOT11_SmallBack", 0.355, 0.285, 0.13, 0.065, (0, 0.012, 0), sc.collection, edge, small)
prism("SHOT11_SmallTail", [(-0.10, -0.13), (-0.035, -0.13), (-0.13, -0.21)], 0.11, (0, 0, 0), sc.collection, bub, small)
for f, z, sc_ in ((1, -1.3, 0.0), (105, -1.3, 0.0), (120, -0.9, 1.0), (135, -0.35, 1.0), (F1, 4.5, 1.0)):
    small.location = (0.0, 0.0, z); small.scale = (sc_, sc_, sc_)
    small.keyframe_insert("location", frame=f); small.keyframe_insert("scale", frame=f)
S.ease_all(small)

# 4. Camera Setup: Front-on symmetry with dolly-in
tgt = S.empty("CAM_SHOT_11_Target")

cam = S.camera("CAM_SHOT_11", 30.0, clip_start=0.05, clip_end=500)
con = cam.constraints.new("TRACK_TO")
con.target = tgt
con.track_axis, con.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"

# Camera dollies in along -Y, focusing intimately on the pipe bottleneck and jammed message
for f, y, z in (
    (1,   -4.4, 0.10),
    (90,  -3.9, 0.05),
    (F1,  -4.0, 0.60),
):
    cam.location = (0.0, y, z)
    cam.keyframe_insert("location", frame=f)
for f, tz in (
    (1,   0.0),
    (100, -0.1),
    (F1,  1.2),        # follows the small message up into the pipe
):
    tgt.location = (0.0, 0.0, tz)
    tgt.keyframe_insert("location", frame=f)
S.ease_all(cam)
S.ease_all(tgt)

# Depth of field focusing on the mouth of the pipe
cd = cam.data
cd.dof.use_dof = True
cd.dof.focus_object = tgt
cd.dof.aperture_fstop = 5.6

# 5. Lighting & World
world = bpy.data.worlds.new("SHOT_11_World")
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs["Color"].default_value = (0.05, 0.07, 0.12, 1.0)
    bg.inputs["Strength"].default_value = 1.0
sc.world = world

for name, energy, col, rot in (
    ("SHOT11_Key", 3.0, (1.0, 0.95, 0.90), (45, 0, 25)),
    ("SHOT11_SatSun", 3.5, (1.0, 0.90, 0.80), (65, 0, -50)),
    ("SHOT11_Rim", 1.8, (0.4, 0.75, 1.0), (-60, 0, 160)),
    ("SHOT11_Fill", 0.9, (0.7, 0.85, 1.0), (30, 0, -80)),
):
    L = bpy.data.lights.new(name, "SUN")
    L.energy, L.color, L.angle = energy, col, math.radians(6)
    o = bpy.data.objects.new(name, L)
    o.rotation_euler = tuple(math.radians(a) for a in rot)
    sc.collection.objects.link(o)

S.macro_shadows(max_res=0.0005, filter_radius=1.5, pool="512")

sc["shot_id"] = "SHOT_11"
sc["claims"] = "sos-03"
sc["fps"] = 60
S.save("shot_11")
