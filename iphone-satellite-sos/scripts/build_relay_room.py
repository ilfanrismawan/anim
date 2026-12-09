"""Asset: emergency relay room (illustrative, not a real Apple facility) -> assets/relay_room.blend

Run after build_characters.py:  blender -b --python scripts/build_relay_room.py
Collections:
  ENV_RelayRoom   room shell, three desks with monitors, chairs, wall display, lights
  CHAR_Operator   appended from assets/char_operator.blend (main operator at desk 2) with POSE_SitDesk
Controls on RELAY_Root:
  msg_on_screen  0..1 chat bubble pops onto the main monitor (the arriving satellite message)
  screen_glow    monitor brightness
Anchors: ANCHOR_MainMonitor (where the message lands), ANCHOR_OperatorSeat, CAM_Target_Operator.
Screens show abstract shapes only (no text, no logos).
"""
import math, sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
from asset_lib import *

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
reset(); preview_scene_settings()
c = new_collection("ENV_RelayRoom")
root = empty("RELAY_Root", (0, 0, 0), c, size=1, kind="ARROWS")
control(root, "msg_on_screen", 0.0, 0, 1, "Chat bubble appears on the main monitor")
control(root, "screen_glow", 1.5, 0, 10, "Monitor brightness")

m_floor = material("RELAY_Mat_Floor", (0.22, 0.24, 0.28), rough=0.6)
m_wall = material("RELAY_Mat_Wall", (0.55, 0.58, 0.62), rough=0.8)
m_desk = material("RELAY_Mat_Desk", (0.80, 0.78, 0.74), rough=0.5)
m_metal = material("RELAY_Mat_Metal", (0.15, 0.15, 0.17), metallic=0.6, rough=0.4)
m_chair = material("RELAY_Mat_Chair", (0.12, 0.13, 0.16), rough=0.7)
m_scr = glow("RELAY_Mat_Screen", (0.08, 0.20, 0.38), 1.5, base=(0.02, 0.04, 0.08))
m_scr_el = glow("RELAY_Mat_ScreenShape", (0.3, 0.7, 1.0), 1.5)
m_scr_map = glow("RELAY_Mat_ScreenMap", (0.25, 0.65, 0.3), 1.2)
m_bubble = glow("RELAY_Mat_Bubble", (0.95, 0.97, 1.0), 2.0)
m_wall_map = glow("RELAY_Mat_WallMap", (0.15, 0.45, 0.25), 0.8, base=(0.05, 0.15, 0.08))
m_wall_disp = glow("RELAY_Mat_WallDisplay", (0.05, 0.14, 0.30), 1.0, base=(0.02, 0.04, 0.08))
for m in (m_scr, m_scr_el, m_scr_map, m_bubble):
    drive_bsdf(m, "Emission Strength", root, "screen_glow")

box("RELAY_Floor", (9, 8, 0.1), (0, 1, -0.05), c, m_floor, root)
box("RELAY_WallBack", (9, 0.2, 3.2), (0, 4.0, 1.6), c, m_wall, root)
box("RELAY_WallLeft", (0.2, 8, 3.2), (-4.5, 1, 1.6), c, m_wall, root)
box("RELAY_WallDisplay", (4.0, 0.06, 1.6), (0, 3.88, 1.9), c, m_wall_disp, root, bevel=0.02)
for k, (x, z, r) in enumerate(((-0.9, 1.9, 0.5), (0.6, 2.1, 0.35), (1.3, 1.6, 0.3))):
    cylinder(f"RELAY_WallDisplayBlob_{k}", r, 0.02, (x, 3.84, z), c, m_wall_map, root, axis="Y", segments=20)
for k in range(5):
    box(f"RELAY_WallDisplayLine_{k}", (3.8, 0.02, 0.01), (0, 3.84, 1.25 + k * 0.3), c, m_scr_el, root)


def desk(i, x):
    g = empty(f"RELAY_Desk_{i}", (x, 1.6, 0), c, root, 0.3)
    box(f"RELAY_DeskTop_{i}", (1.6, 0.8, 0.05), (0, 0, 0.74), c, m_desk, g, bevel=0.01)
    for sx in (-0.72, 0.72):
        box(f"RELAY_DeskLeg_{i}_{sx}", (0.05, 0.7, 0.72), (sx, 0, 0.36), c, m_metal, g)
    for j, dx in enumerate((-0.38, 0.38)):
        mon = empty(f"RELAY_Monitor_{i}_{j}", (dx, 0.18, 0.77), c, g, 0.1)
        box(f"RELAY_MonStand_{i}_{j}", (0.06, 0.06, 0.25), (0, 0.04, 0.12), c, m_metal, mon)
        box(f"RELAY_MonFrame_{i}_{j}", (0.62, 0.04, 0.38), (0, 0, 0.42), c, m_metal, mon, bevel=0.008)
        box(f"RELAY_MonScreen_{i}_{j}", (0.58, 0.01, 0.34), (0, -0.022, 0.42), c, m_scr, mon)
        for k in range(3):
            box(f"RELAY_MonShape_{i}_{j}_{k}", (0.42 - k * 0.1, 0.006, 0.03), (-0.05 + k * 0.05, -0.03, 0.52 - k * 0.07), c, m_scr_el, mon)
        cylinder(f"RELAY_MonMap_{i}_{j}", 0.07, 0.006, (0.17, -0.03, 0.33), c, m_scr_map, mon, axis="Y", segments=16)
    box(f"RELAY_Keyboard_{i}", (0.45, 0.15, 0.02), (0, -0.15, 0.775), c, m_metal, g)
    ch = empty(f"RELAY_Chair_{i}", (0, -0.65, 0), c, g, 0.2)
    box(f"RELAY_ChairSeat_{i}", (0.48, 0.46, 0.08), (0, 0, 0.47), c, m_chair, ch, bevel=0.02)
    box(f"RELAY_ChairBack_{i}", (0.46, 0.07, 0.55), (0, -0.22, 0.82), c, m_chair, ch, bevel=0.02)
    cylinder(f"RELAY_ChairPost_{i}", 0.03, 0.42, (0, 0, 0.22), c, m_metal, ch, segments=8)
    cylinder(f"RELAY_ChairBase_{i}", 0.25, 0.03, (0, 0, 0.03), c, m_metal, ch, segments=5)
    return g


desks = [desk(i, x) for i, x in enumerate((-2.0, 0.0, 2.0))]
main = bpy.data.objects["RELAY_Monitor_1_0"]
bub = empty("RELAY_MsgBubble", (0, -0.035, 0.42), c, main, 0.05)
rounded_slab("RELAY_MsgBubbleBody", 0.30, 0.17, 0.008, 0.04, (0, 0, 0.02), c, m_bubble, bub)
prism("RELAY_MsgBubbleTail", [(-0.10, -0.06), (-0.04, -0.06), (-0.12, -0.11)], 0.008, (0, 0, 0), c, m_bubble, bub)
for a in range(3):
    drive_curve(bub, "scale", root, "msg_on_screen", [(0, 0), (0.7, 1.15), (1, 1.0)], index=a)
empty("ANCHOR_MainMonitor", (0, -0.05, 0.42), c, main, 0.1, "SINGLE_ARROW")
seat = empty("ANCHOR_OperatorSeat", (0, 0, 0.51), c, bpy.data.objects["RELAY_Chair_1"], 0.2)

# lights
for k, (x, e) in enumerate(((-2.0, 120), (0.0, 160), (2.0, 120))):
    L = bpy.data.lights.new(f"RELAY_Ceiling_{k}", "AREA"); L.energy = e; L.size = 1.2; L.color = (1.0, 0.95, 0.88)
    o = bpy.data.objects.new(f"RELAY_Ceiling_{k}", L); o.location = (x, 1.2, 3.0); c.objects.link(o); o.parent = root
w = bpy.data.worlds.new("RELAY_World"); w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.06, 0.08, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.5
bpy.context.scene.world = w

# operator from char_operator.blend, seated on chair 1, facing the desk (+Y): character faces -Y -> rotate 180
with bpy.data.libraries.load(str(ASSETS / "char_operator.blend"), link=False) as (src, dst):
    dst.collections = ["CHAR_Operator"]
    dst.actions = ["POSE_SitDesk"]
bpy.context.scene.collection.children.link(dst.collections[0])
rig = bpy.data.objects["OPERATOR_Rig"]
rig.animation_data_create(); rig.animation_data.action = bpy.data.actions["POSE_SitDesk"]
bpy.context.view_layer.update()
seat_w = seat.matrix_world.translation
rig.location = (seat_w.x, seat_w.y + 0.12, 0.0)
rig.rotation_euler = (0, 0, math.pi)
bpy.context.view_layer.update()
empty("CAM_Target_Operator", (seat_w.x, seat_w.y, 1.15), c, root, 0.1)

c_prev = new_collection("PREVIEW_Relay")
def cam(name, loc, tgt, lens=35):
    cd = bpy.data.cameras.new(name); cd.lens = lens
    o = bpy.data.objects.new(name, cd); o.location = loc; c_prev.objects.link(o)
    t = empty(name + "_T", tgt, c_prev, size=0.2)
    k = o.constraints.new("TRACK_TO"); k.target = t; k.track_axis, k.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
cam("PREVIEW_CAM_Wide", (2.6, -3.2, 2.0), (0, 1.5, 1.1), 24)
cam("PREVIEW_CAM_OverOperator", (0.70, 0.55, 1.50), (-0.38, 1.76, 1.19), 35)
bpy.context.scene.camera = bpy.data.objects["PREVIEW_CAM_Wide"]
save(ASSETS / "relay_room.blend")
