"""Asset: diegetic phone screens, icon-only (no text, no Apple UI copy) -> assets/phone_ui_sos.blend

Run: blender -b --python scripts/build_ui.py
Same axes as phone_exterior_v2 (screen faces -Y, plane XZ, 66.5 x 141.5 mm). Parent PHONEUI_SOS_Root to PHONE_Root.
Groups and controls on PHONEUI_SOS_Root (each *_visible 0/1):
  nosignal_visible            empty signal bars + red cross (SHOT_02)
  pointing_visible            target ring, satellite dot, direction arrow (SHOT_07)
     sat_angle  deg  position of the satellite dot on the ring (0 = top, +90 = right)
     arrow_angle deg rotation of the arrow (0 = up, +90 = right)
     connected  0..1 ring turns green, check mark pops
  questions_visible           question card + three answer pills (SHOT_12)
     answer_1, answer_2, answer_3  0..1 highlight of each pill
  sent_visible                bubble icon + 12-dot progress ring + check (SHOT_16, SHOT_18)
     progress 0..1, sent 0..1 (check pop)
  ui_glow                     background brightness for all groups
Stylised illustration: it does not reproduce Apple's real interface.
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
c = new_collection("ASSET_PhoneUI_SOS")
root = empty("PHONEUI_SOS_Root", (0, 0, 0), c, size=0.03)
Y0, T = -0.0046, 0.0002
L1, L2, L3 = Y0 - 0.0003, Y0 - 0.0006, Y0 - 0.0009
for key in ("nosignal", "pointing", "questions", "sent"):
    control(root, f"{key}_visible", 0.0, 0, 1, f"Show the {key} screen")
control(root, "sat_angle", -60.0, -180, 180, "Satellite dot position on ring (deg, 0 = top)")
control(root, "arrow_angle", -60.0, -180, 180, "Arrow rotation (deg, 0 = up)")
control(root, "connected", 0.0, 0, 1, "Connected state")
for i in (1, 2, 3):
    control(root, f"answer_{i}", 0.0, 0, 1, f"Highlight answer {i}")
control(root, "progress", 0.0, 0, 1, "Sending progress")
control(root, "sent", 0.0, 0, 1, "Sent check mark")
control(root, "ui_glow", 1.5, 0, 10, "Screen brightness")

white = glow("PHONEUI_SOS_Mat_White", (1, 1, 1), 2.0, base=(0.9, 0.9, 0.9))
dim = glow("PHONEUI_SOS_Mat_Dim", (0.35, 0.37, 0.42), 1.0, base=(0.2, 0.2, 0.22))
red = glow("PHONEUI_SOS_Mat_Red", (0.9, 0.06, 0.04), 1.3)
green = glow("PHONEUI_SOS_Mat_Green", (0.05, 0.85, 0.25), 1.3)
cyan = glow("PHONEUI_SOS_Mat_Cyan", (0.1, 0.6, 1.0), 1.3)
bg_dark = glow("PHONEUI_SOS_Mat_BgDark", (0.03, 0.05, 0.10), 1.5, base=(0.01, 0.01, 0.02))
bg_light = glow("PHONEUI_SOS_Mat_BgLight", (0.80, 0.83, 0.88), 0.45, base=(0.6, 0.6, 0.65))
grey = glow("PHONEUI_SOS_Mat_Grey", (0.55, 0.58, 0.66), 1.0)
drive_bsdf(bg_dark, "Emission Strength", root, "ui_glow")
drive_bsdf(bg_light, "Emission Strength", root, "ui_glow", gain=0.3)


def group(key):
    g = empty(f"PHONEUI_SOS_{key.capitalize()}", (0, 0, 0), c, root, 0.02)
    for a in range(3):
        drive(g, "scale", root, f"{key}_visible", a)
    return g


def bars(prefix, g, x0, z0, mat, h=0.010):
    for i in range(4):
        hh = h * (0.35 + 0.22 * i)
        box(f"{prefix}_Bar{i}", (0.0032, T, hh), (x0 + i * 0.0045, L1, z0 + hh / 2), c, mat, g)


# ---------- no signal ----------
g = group("nosignal")
rounded_slab("PHONEUI_SOS_NoSigBg", 0.0665, 0.1415, T, 0.0098, (0, Y0, 0), c, bg_dark, g)
bars("PHONEUI_SOS_NoSigSmall", g, 0.016, 0.061, dim, h=0.006)
bars("PHONEUI_SOS_NoSigBig", g, -0.009, 0.0, dim, h=0.030)
for k, ang in enumerate((45, -45)):
    b = box(f"PHONEUI_SOS_NoSigCross{k}", (0.026, T, 0.0042), (0.0, L2, 0.010), c, red, g)
    b.rotation_euler = (0, math.radians(ang), 0)
box("PHONEUI_SOS_NoSigWifiOff", (0.020, T, 0.003), (0, L1, -0.030), c, dim, g)
for k, r in enumerate((0.006, 0.011, 0.016)):
    arc_band(f"PHONEUI_SOS_NoSigWifi{k}", r, r + 0.002, 50, 130, T, (0, L1, -0.045), c, dim, g)

# ---------- pointing ----------
g = group("pointing")
rounded_slab("PHONEUI_SOS_PointBg", 0.0665, 0.1415, T, 0.0098, (0, Y0, 0), c, bg_dark, g)
ring_mat = glow("PHONEUI_SOS_Mat_Ring", (0.1, 0.6, 1.0), 1.5)
for idx, (a, b_) in enumerate(((0.1, 0.05), (0.6, 0.85), (1.0, 0.25))):  # cyan -> green
    drive_curve(ring_mat.node_tree, bsdf_path(ring_mat, "Emission Color"), root, "connected", [(0, a), (1, b_)], index=idx)
arc_band("PHONEUI_SOS_Ring", 0.0215, 0.0235, 0, 360, T, (0, L1, 0.005), c, ring_mat, g, steps=64)
dotp = empty("PHONEUI_SOS_SatPivot", (0, L2, 0.005), c, g, 0.01)
d = dotp.driver_add("rotation_euler", 1).driver
d.type = "SCRIPTED"; v = d.variables.new(); v.name = "a"; v.targets[0].id = root; v.targets[0].data_path = '["sat_angle"]'
d.expression = "a*0.0174533"
cylinder("PHONEUI_SOS_SatDot", 0.0034, T, (0, 0, 0.0225), c, white, dotp, axis="Y", segments=20)
arp = empty("PHONEUI_SOS_ArrowPivot", (0, L2, 0.005), c, g, 0.01)
d = arp.driver_add("rotation_euler", 1).driver
d.type = "SCRIPTED"; v = d.variables.new(); v.name = "a"; v.targets[0].id = root; v.targets[0].data_path = '["arrow_angle"]'
d.expression = "a*0.0174533"
box("PHONEUI_SOS_ArrowShaft", (0.0040, T, 0.012), (0, 0, 0.002), c, white, arp)
prism("PHONEUI_SOS_ArrowHead", [(-0.0065, 0.008), (0.0065, 0.008), (0, 0.0165)], T, (0, 0, 0), c, white, arp)
for a in range(3):
    drive_curve(arp, "scale", root, "connected", [(0, 1), (0.4, 0)], index=a)
chk = empty("PHONEUI_SOS_PointCheck", (0, L2, 0.005), c, g, 0.01)
box("PHONEUI_SOS_CheckA", (0.0042, T, 0.009), (-0.0050, 0, -0.0020), c, green, chk).rotation_euler = (0, math.radians(-45), 0)
box("PHONEUI_SOS_CheckB", (0.0042, T, 0.017), (0.0037, 0, 0.0013), c, green, chk).rotation_euler = (0, math.radians(40), 0)
for a in range(3):
    drive_curve(chk, "scale", root, "connected", [(0.5, 0), (0.85, 1.2), (1, 1)], index=a)
# small phone silhouette + horizon line hint at bottom
box("PHONEUI_SOS_Horizon", (0.050, T, 0.0012), (0, L1, -0.040), c, grey, g)
rounded_slab("PHONEUI_SOS_PhoneHint", 0.007, 0.013, T, 0.0015, (0, L1, -0.050), c, grey, g)

# ---------- questions ----------
g = group("questions")
rounded_slab("PHONEUI_SOS_QBg", 0.0665, 0.1415, T, 0.0098, (0, Y0, 0), c, bg_light, g)
rounded_slab("PHONEUI_SOS_QCard", 0.054, 0.034, T, 0.005, (0, L1, 0.040), c, white, g)
for k, w in enumerate((0.040, 0.030)):
    box(f"PHONEUI_SOS_QLine{k}", (w, T, 0.0030), (-(0.040 - w) / 2, L2, 0.046 - k * 0.008), c, grey, g)
cylinder("PHONEUI_SOS_QMark", 0.0045, T, (0.020, L2, 0.030), c, red, g, axis="Y", segments=16)
for i in (1, 2, 3):
    z = 0.008 - (i - 1) * 0.020
    pm = glow(f"PHONEUI_SOS_Mat_Pill{i}", (0.25, 0.30, 0.40), 1.0)
    for idx, (a, b_) in enumerate(((0.25, 0.05), (0.30, 0.45), (0.40, 1.0))):
        drive_curve(pm.node_tree, bsdf_path(pm, "Emission Color"), root, f"answer_{i}", [(0, a), (1, b_)], index=idx)
    drive_curve(pm.node_tree, bsdf_path(pm, "Emission Strength"), root, f"answer_{i}", [(0, 1.0), (1, 1.6)])
    rounded_slab(f"PHONEUI_SOS_Pill{i}", 0.052, 0.014, T, 0.006, (0, L1, z), c, pm, g)
    cylinder(f"PHONEUI_SOS_PillIcon{i}", 0.0028, T, (-0.019, L2, z), c, white, g, axis="Y", segments=16)
    box(f"PHONEUI_SOS_PillLine{i}", (0.026, T, 0.0026), (0.002, L2, z), c, white, g)

# ---------- sent ----------
g = group("sent")
rounded_slab("PHONEUI_SOS_SentBg", 0.0665, 0.1415, T, 0.0098, (0, Y0, 0), c, bg_dark, g)
rounded_slab("PHONEUI_SOS_SentBubble", 0.026, 0.017, T, 0.005, (0, L1, 0.040), c, white, g)
prism("PHONEUI_SOS_SentTail", [(-0.009, 0.033), (-0.004, 0.033), (-0.011, 0.028)], T, (0, L1, 0), c, white, g)
for i in range(12):
    ang = math.pi / 2 - 2 * math.pi * i / 12
    m = glow(f"PHONEUI_SOS_Mat_SentDot_{i + 1:02d}", (0.3, 0.8, 1.0), 0.1, base=(0.1, 0.12, 0.15))
    cylinder(f"PHONEUI_SOS_SentDot_{i + 1:02d}", 0.0024, T, (0.0165 * math.cos(ang), L1, -0.008 + 0.0165 * math.sin(ang)), c, m, g, axis="Y", segments=20)
    clamp(drive(m.node_tree, bsdf_path(m, "Emission Strength"), root, "progress", offset=-3.0 * i, gain=36.0), 0.1, 3.0)
sc = empty("PHONEUI_SOS_SentCheck", (0, L2, -0.008), c, g, 0.01)
box("PHONEUI_SOS_SCheckA", (0.0042, T, 0.009), (-0.0050, 0, -0.0020), c, green, sc).rotation_euler = (0, math.radians(-45), 0)
box("PHONEUI_SOS_SCheckB", (0.0042, T, 0.017), (0.0037, 0, 0.0013), c, green, sc).rotation_euler = (0, math.radians(40), 0)
for a in range(3):
    drive_curve(sc, "scale", root, "sent", [(0, 0), (0.7, 1.2), (1, 1)], index=a)

# ---------- preview with phone ----------
PHONE = ROOT.parent / "iphone-crash-detection" / "assets" / "phone_exterior_v2.blend"
c_prev = new_collection("PREVIEW_UI")
with bpy.data.libraries.load(str(PHONE), link=False) as (src, dst):
    dst.collections = ["ASSET_Phone"]
c_prev.children.link(dst.collections[0])
root.parent = bpy.data.objects["PHONE_Root"]
L = bpy.data.lights.new("PREVIEW_Key", "SUN"); L.energy = 2.0
lo = bpy.data.objects.new("PREVIEW_Key", L); lo.rotation_euler = (math.radians(60), 0, math.radians(20)); c_prev.objects.link(lo)
w = bpy.data.worlds.new("PREVIEW_World"); w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.05, 0.06, 1)
bpy.context.scene.world = w
cd = bpy.data.cameras.new("PREVIEW_CAM_Front"); cd.lens = 50; cd.clip_start = 0.01
cam = bpy.data.objects.new("PREVIEW_CAM_Front", cd); cam.location = (0, -0.36, 0); cam.rotation_euler = (math.pi / 2, 0, 0)
c_prev.objects.link(cam)
bpy.context.scene.camera = cam
save(ASSETS / "phone_ui_sos.blend")
