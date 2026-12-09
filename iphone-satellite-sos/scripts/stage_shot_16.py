"""Stage SHOT_16 — "Ini butuh waktu. Bisa setengah menit, bisa juga beberapa menit."
Close-up of the iPhone 14 screen showing the satellite transmission latency:
  - 12-dot circular progress ring rotates sequentially as the message data packets are beamed to orbit.
  - Demonstrates that satellite communication requires patience due to extreme distance and low bandwidth.
  - Frames 1-210: progress smoothly advances from 0.05 to 0.80; sent check remains unpopped.
Frames 1-210 (3.5 s @ 60 fps). Eevee, no overlays.
Claim: sos-11 (satellite transmission takes time, typically 15 seconds to a few minutes).

blender -b --python scripts/stage_shot_16.py -> scenes/shot_16.blend
"""
import math, sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
import shot_common as S

F1 = 210
sc = S.new_scene("SHOT_16", F1)
sc.render.fps = 60

# 1. Append Phone and PhoneUI_SOS
S.append("phone_ui_sos_v2.blend", ["ASSET_Phone", "ASSET_PhoneUI_SOS"])

proot = bpy.data.objects["PHONE_Root"]
proot.location = (0, 0, 0)
proot.rotation_euler = (0, 0, 0)

ui = bpy.data.objects["PHONEUI_SOS_Root"]

# Configure UI: sent screen active, but check mark not popped yet
ui["nosignal_visible"] = 0.0
ui["pointing_visible"] = 0.0
ui["questions_visible"] = 0.0
ui["sent_visible"] = 1.0
ui["sent"] = 0.0
ui["ui_glow"] = 3.0

# 2. Animate sending progress ring rotating sequentially
for f, val in ((1, 0.05), (F1, 0.80)):
    ui["progress"] = val
    ui.keyframe_insert('["progress"]', frame=f)

# Subtle organic breathing float on phone
for f, dy in ((1, 0.0), (105, 0.0004), (F1, 0.0)):
    proot.location.y = dy
    proot.keyframe_insert("location", index=1, frame=f)

S.ease_all(ui)
S.ease_all(proot)

# 3. Camera Setup: Top-down orthographic locked framing
cd = bpy.data.cameras.new("CAM_SHOT_16")
cd.type = "ORTHO"
cd.ortho_scale = 0.165
cd.clip_start = 0.01
cd.clip_end = 10.0

cam = bpy.data.objects.new("CAM_SHOT_16", cd)
sc.collection.objects.link(cam)
sc.camera = cam

cam.location = (0.0, -0.40, 0.0)
cam.rotation_euler = (math.pi / 2, 0, 0)

# 4. Lighting: Clean studio product lighting
world = bpy.data.worlds.new("SHOT_16_World")
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs["Color"].default_value = (0.04, 0.04, 0.06, 1.0)
    bg.inputs["Strength"].default_value = 1.0
sc.world = world

for name, energy, col, rot in (
    ("SHOT16_FrontKey", 2.2, (1.0, 0.98, 0.95), (60, 0, 30)),
    ("SHOT16_RimL", 1.2, (0.6, 0.8, 1.0), (45, 0, -120)),
    ("SHOT16_RimR", 1.2, (0.8, 0.9, 1.0), (-45, 0, 120)),
):
    L = bpy.data.lights.new(name, "SUN")
    L.energy, L.color, L.angle = energy, col, math.radians(10)
    o = bpy.data.objects.new(name, L)
    o.rotation_euler = tuple(math.radians(a) for a in rot)
    sc.collection.objects.link(o)

S.macro_shadows(max_res=0.0001, filter_radius=2.0, pool="512")

sc["shot_id"] = "SHOT_16"
sc["claims"] = "sos-11"
sc["fps"] = 60
S.save("shot_16")
