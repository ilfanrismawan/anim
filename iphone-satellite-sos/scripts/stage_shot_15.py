"""Stage SHOT_15 — "Lewat satelit, pesanmu sampai ke petugas yang bisa memanggil bantuan."
Over-the-shoulder view of the emergency relay center operator sitting at their multi-monitor desk.
As the camera slowly pushes in, the emergency SOS message arrives and pops onto the main monitor screen:
  - Frames 1-45: Operator at console monitoring incoming satellite feeds ("Lewat satelit...").
  - Frames 46-75: Satellite SOS message packet lands and pops onto the central monitor with alert pulse ("...pesanmu sampai ke petugas...").
  - Frames 76-160: Operator leans forward slightly, confirming emergency coordinates and battery telemetry.
  - Frames 161-240: Dispatch status activates on wall display ("...yang bisa memanggil bantuan.").
Frames 1-240 (4.0 s @ 60 fps). Eevee, no overlays.
Claim: sos-10 (satellite relay operators receive the distress packet and dispatch local search and rescue).

blender -b --python scripts/stage_shot_15.py -> scenes/shot_15.blend
"""
import math, sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
import shot_common as S

F1 = 240
sc = S.new_scene("SHOT_15", F1)
sc.render.fps = 60

# 1. Append ENV_RelayRoom and CHAR_Operator from relay_room_v2.blend
S.append("relay_room_v2.blend", ["ENV_RelayRoom", "CHAR_Operator"])

root = bpy.data.objects["RELAY_Root"]
root["screen_glow"] = 1.6

# 2. Animate incoming message on main monitor:
# msg_on_screen: 0.0 -> 1.0 across frames 45 to 70
for f, val in ((1, 0.0), (45, 0.0), (70, 1.0), (F1, 1.0)):
    root["msg_on_screen"] = val
    root.keyframe_insert(data_path='["msg_on_screen"]', frame=f)

S.ease_all(root)

# Main monitor: the idle text bars and map dot sit on the same plane as the arriving bubble and showed through it.
# Clear them as the bubble pops (f52), so the message reads as one clean shape.
for o in bpy.data.objects:
    if o.name.startswith(("RELAY_MonShape_1_0_", "RELAY_MonMap_1_0")):
        for f, h in ((1, False), (51, False), (52, True)):
            o.hide_render = h
            o.keyframe_insert("hide_render", frame=f)

# 3. Animate subtle breathing / posture life on OPERATOR_Rig
if "OPERATOR_Rig" in bpy.data.objects:
    op_rig = bpy.data.objects["OPERATOR_Rig"]
    # Operator leans subtly toward screen upon message arrival
    y0 = op_rig.location.y   # lean relative to the asset's own placement (absolute 0/0.02 moved the operator)
    for f, lean in ((1, 0.0), (50, 0.0), (100, 0.02), (F1, 0.02)):
        op_rig.location.y = y0 + lean
        op_rig.keyframe_insert("location", index=1, frame=f)
    S.ease_all(op_rig)

# 4. Camera Setup: Over-the-shoulder push-in
bpy.context.view_layer.update()  # appended objects: matrix_world is stale (0,0,0) until the depsgraph runs
mon = bpy.data.objects.get("ANCHOR_MainMonitor")
tgt_loc = mon.matrix_world.translation.copy() if mon else Vector((-0.38, 1.76, 1.19))
tgt = S.empty("CAM_SHOT_15_Target", tgt_loc)

cam = S.camera("CAM_SHOT_15", lens=30.0, clip_start=0.05, clip_end=500)
con = cam.constraints.new("TRACK_TO")
con.target = tgt
con.track_axis, con.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"

# Camera slowly pushes in over operator's shoulder
# Over the operator's right shoulder (head at x 0, y 0.69, z 1.58): a small arc toward the monitor that keeps
# the head and shoulder in the left foreground the whole time (the old path flew past the operator).
for f, pos in (
    (1,  (0.62, 0.05, 1.80)),
    (F1, (0.56, 0.30, 1.76)),   # stays right of the headset so the bubble is never covered
):
    cam.location = pos
    cam.keyframe_insert("location", frame=f)

S.ease_all(cam)

# Depth of field focusing on main monitor
cd = cam.data
cd.dof.use_dof = True
cd.dof.focus_object = tgt
cd.dof.aperture_fstop = 3.5

# 5. Lighting: Office interior ambient + monitor glow
world = bpy.data.worlds.new("SHOT_15_World")
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs["Color"].default_value = (0.05, 0.06, 0.08, 1.0)
    bg.inputs["Strength"].default_value = 0.6
sc.world = world

for name, energy, col, rot in (
    ("SHOT15_CeilingKey", 0.9, (0.95, 0.98, 1.0), (75, 0, 15)),
    ("SHOT15_Fill", 0.35, (0.8, 0.85, 1.0), (45, 0, -110)),
):
    L = bpy.data.lights.new(name, "SUN")
    L.energy, L.color, L.angle = energy, col, math.radians(12)
    o = bpy.data.objects.new(name, L)
    o.rotation_euler = tuple(math.radians(a) for a in rot)
    sc.collection.objects.link(o)

S.macro_shadows(max_res=0.003, filter_radius=2.0, pool="512")  # room scale: 0.1 mm texels overflow the 2 GB pool

sc["shot_id"] = "SHOT_15"
sc["claims"] = "sos-10"
sc["fps"] = 60
S.save("shot_15")
