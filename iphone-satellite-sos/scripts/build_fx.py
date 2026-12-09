"""Asset: conceptual FX (illustrative metaphors, not real radio waves) -> assets/fx_concepts.blend

Run: blender -b --python scripts/build_fx.py
Collections (append the FX_* ones you need):
  FX_BlockerSet  SHOT_10 side-on cross-section strip, X from -12..12 m, ground Z=0, satellite direction = upper-left.
                 Four phone spots ANCHOR_Spot_Open/Tree/Hill/Building; rays FXB_Ray_* are bevelled curves.
                 Controls on FXB_Root: ray_open, ray_tree, ray_hill, ray_building (0..1 travel), block_flash (0..1)
  FX_Pipe        SHOT_11 narrow glowing tube along +Z (inner radius 0.25 m, 8 m long); PIPE_Root
  FX_Message     SHOT_13-15 three chat-bubble blocks + icons; MSG_Root controls:
                 compress (0 three blocks side by side -> 1 one block = 3x smaller in total),
                 icon_pin, icon_altitude, icon_battery (0..1 pop-in), msg_glow
Anchors: ANCHOR_Spot_*, ANCHOR_SatDirection, ANCHOR_PipeTop, ANCHOR_MsgCenter.
All visuals are labelled metaphors in claims.json (sos-03, sos-06, sos-08, sos-09).
"""
import math, sys
from pathlib import Path
import bpy, bmesh
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
from asset_lib import *

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
reset(); preview_scene_settings()

m_ground = material("FX_Mat_Ground", (0.20, 0.30, 0.18), rough=0.9)
m_sil = material("FX_Mat_Silhouette", (0.10, 0.20, 0.14), rough=0.9)
m_hill = material("FX_Mat_Hill", (0.30, 0.26, 0.20), rough=0.9)
m_bld = material("FX_Mat_Building", (0.42, 0.45, 0.52), rough=0.7)
m_win = glow("FX_Mat_Window", (1.0, 0.85, 0.5), 1.5)
m_phone = material("FX_Mat_PhoneProxy", (0.08, 0.08, 0.1), rough=0.3)
m_ray = glow("FX_Mat_RayOk", (0.2, 0.75, 1.0), 2.5)
m_rayb = glow("FX_Mat_RayBlocked", (1.0, 0.45, 0.15), 2.5)
m_flash = glow("FX_Mat_BlockFlash", (1.0, 0.3, 0.1), 3.0)


def ray(name, start, end, mat, coll, parent, root, prop):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"
    cu.bevel_depth, cu.bevel_resolution = 0.07, 3
    sp = cu.splines.new("POLY"); sp.points.add(1)
    sp.points[0].co = (*start, 1); sp.points[1].co = (*end, 1)
    cu.use_fill_caps = True
    ob = bpy.data.objects.new(name, cu); ob.data.materials.append(mat); coll.objects.link(ob); ob.parent = parent
    drive(cu, "bevel_factor_end", root, prop)
    return ob


# ================= FX_BlockerSet =================
c = new_collection("FX_BlockerSet")
root = empty("FXB_Root", (0, 0, 0), c, size=1, kind="ARROWS")
for p in ("ray_open", "ray_tree", "ray_hill", "ray_building"):
    control(root, p, 1.0, 0, 1, f"Travel of {p} (0 none -> 1 full)")
control(root, "block_flash", 1.0, 0, 1, "Size of the red stop bursts at blocked rays")
box("FXB_Ground", (36, 3, 6.0), (0, 0, -3.0), c, m_ground, root)
DIR = Vector((-0.62, 0, 0.78)).normalized()  # satellite direction (upper-left), illustrative
empty("ANCHOR_SatDirection", tuple(DIR * 20), c, root, 0.5, "SINGLE_ARROW")
spots = {"Open": -13.0, "Tree": -5.0, "Hill": 3.0, "Building": 11.0}
for k, x in spots.items():
    empty(f"ANCHOR_Spot_{k}", (x, 0, 0.9), c, root, 0.3)
    rounded_slab(f"FXB_Phone_{k}", 0.30, 0.60, 0.06, 0.07, (x, 0, 0.9), c, m_phone, root)
    cylinder(f"FXB_PhoneStand_{k}", 0.04, 0.6, (x, 0, 0.3), c, m_phone, root, segments=8)
# dense tree above/left of Tree spot
for i, (dx, s) in enumerate(((-3.6, 1.3), (-2.8, 1.6), (-4.4, 1.1))):
    x = spots["Tree"] + dx
    cylinder(f"FXB_TreeTrunk_{i}", 0.18 * s, 2.0 * s, (x, 0.3, s), c, m_hill, root, segments=6)
    for t, (r, z, h) in enumerate(((1.6, 2.6, 2.4), (1.25, 3.9, 2.1), (0.85, 5.1, 1.8))):
        o = cone(f"FXB_Tree_{i}_{t}", r * s, 0, h * s, (x, 0.3, z * s), c, m_sil, root, segments=7); flat_shade(o)
# hill to the upper-left of Hill spot
hill = ico("FXB_Hill", 1.0, (spots["Hill"] - 4.2, 0.4, 0), c, m_hill, root, subdiv=2, jitter=0.04, seed=4, scale=(4.5, 1.0, 6.0)); flat_shade(hill)
# building to the upper-left of Building spot
bx = spots["Building"] - 4.0
box("FXB_Building", (2.0, 1.6, 8.0), (bx, 0.4, 4.0), c, m_bld, root, bevel=0.05)
for fl in range(7):
    for col in (-0.5, 0.0, 0.5):
        box(f"FXB_Win_{fl}_{col}", (0.32, 0.05, 0.5), (bx + col, -0.42, 1.0 + fl * 1.0), c, m_win, root)


def hit_point(start, obs_names):
    """Ray-cast in the evaluated scene against named obstacle objects only."""
    dg = bpy.context.evaluated_depsgraph_get()
    best = None
    for n in obs_names:
        ob = bpy.data.objects[n]
        mw = ob.matrix_world; inv = mw.inverted()
        o_loc = inv @ Vector(start); d_loc = (inv.to_3x3() @ DIR).normalized()
        ok, loc, nrm, idx = ob.ray_cast(o_loc, d_loc)
        if ok:
            w = mw @ loc
            dist = (w - Vector(start)).length
            if best is None or dist < best[0]:
                best = (dist, w)
    return best


bpy.context.view_layer.update()
obs = {"Tree": [o.name for o in c.objects if o.name.startswith("FXB_Tree_")], "Hill": ["FXB_Hill"], "Building": ["FXB_Building"]}
for k, x in spots.items():
    start = Vector((x, 0, 1.25))
    prop = f"ray_{k.lower()}"
    if k == "Open":
        ray(f"FXB_Ray_{k}", tuple(start), tuple(start + DIR * 18), m_ray, c, root, root, prop)
        continue
    hp = hit_point(start, obs[k])
    end = hp[1] if hp else start + DIR * 3
    ray(f"FXB_Ray_{k}", tuple(start), tuple(end), m_rayb, c, root, root, prop)
    fl = ico(f"FXB_BlockFlash_{k}", 0.35, tuple(end), c, m_flash, root, subdiv=1, jitter=0.35, seed=len(k))
    for a in range(3):
        drive_curve(fl, "scale", root, prop, [(0.85, 0.0), (1.0, 1.0)], index=a)
    flat_shade(fl)
    root[f"hit_{k.lower()}"] = [round(v, 3) for v in end]

# ================= FX_Pipe =================
cp = new_collection("FX_Pipe")
proot = empty("PIPE_Root", (40, 0, 0), cp, size=1, kind="ARROWS")
m_pipe = glow("PIPE_Mat_Wall", (0.3, 0.8, 1.0), 0.35, base=(0.10, 0.30, 0.45))
try:
    m_pipe.surface_render_method = "BLENDED"
except Exception:
    pass
bsdf(m_pipe).inputs["Alpha"].default_value = 0.35
tube("PIPE_Wall", 0.32, 0.25, 8.0, (0, 0, 0), cp, m_pipe, proot, segments=48)
torus("PIPE_Rim", 0.285, 0.04, (0, 0, 0), cp, glow("PIPE_Mat_Rim", (0.5, 0.95, 1.0), 8.0), proot, seg_major=48, seg_minor=8)
empty("ANCHOR_PipeTop", (0, 0, 8.0), cp, proot, 0.4, "SINGLE_ARROW")
empty("ANCHOR_PipeMouth", (0, 0, 0), cp, proot, 0.4)

# ================= FX_Message =================
cm = new_collection("FX_Message")
mroot = empty("MSG_Root", (80, 0, 0), cm, size=1, kind="ARROWS")
control(mroot, "compress", 0.0, 0, 1, "0 three blocks side by side -> 1 merged into one (3x smaller in total)")
for p in ("icon_pin", "icon_altitude", "icon_battery"):
    control(mroot, p, 0.0, 0, 1, f"Pop-in of {p}")
control(mroot, "msg_glow", 2.0, 0, 20, "Edge glow of message blocks")
m_msg = material("MSG_Mat_Bubble", (0.92, 0.95, 1.0), rough=0.35)
m_edge = glow("MSG_Mat_Edge", (0.35, 0.8, 1.0), 2.0)
drive_bsdf(m_edge, "Emission Strength", mroot, "msg_glow")
m_lines = material("MSG_Mat_Lines", (0.55, 0.62, 0.75), rough=0.5)
S = 0.5


def bubble(name, x):
    g = empty(name, (x, 0, 0), cm, mroot, 0.2)
    rounded_slab(name + "_Body", S, S * 0.8, S * 0.45, S * 0.16, (0, 0, 0), cm, m_msg, g, bevel=0.03)
    prism(name + "_Tail", [(-S * 0.30, -S * 0.40), (-S * 0.10, -S * 0.40), (-S * 0.38, -S * 0.62)], S * 0.35, (0, 0, 0), cm, m_msg, g)
    for i, w in enumerate((0.70, 0.55, 0.62)):
        box(f"{name}_Line{i}", (S * w, S * 0.02, S * 0.07), (-(S * (0.70 - w)) / 2, -S * 0.235, S * 0.2 - i * S * 0.2), cm, m_lines, g)
    rounded_slab(name + "_Back", S * 1.04, S * 0.84, S * 0.40, S * 0.17, (0, 0.03, 0), cm, m_edge, g)
    return g


left, mid, right = bubble("MSG_BlockL", -0.62), bubble("MSG_BlockC", 0.0), bubble("MSG_BlockR", 0.62)
drive_curve(left, "location", mroot, "compress", [(0, -0.62), (0.7, 0.0)], index=0)
drive_curve(right, "location", mroot, "compress", [(0, 0.62), (0.7, 0.0)], index=0)
for g in (left, right):
    for a in range(3):
        drive_curve(g, "scale", mroot, "compress", [(0.45, 1.0), (0.75, 0.0)], index=a)
# middle squashes then settles (sense of squeezing)
drive_curve(mid, "scale", mroot, "compress", [(0.0, 1.0), (0.6, 1.0), (0.75, 0.75), (1.0, 1.0)], index=0)
drive_curve(mid, "scale", mroot, "compress", [(0.0, 1.0), (0.6, 1.0), (0.75, 1.15), (1.0, 1.0)], index=2)
empty("ANCHOR_MsgCenter", (0, 0, 0), cm, mid, 0.2)

m_icon = glow("MSG_Mat_Icon", (1.0, 1.0, 1.0), 1.5, base=(0.95, 0.95, 0.95))
m_pin = glow("MSG_Mat_Pin", (1.0, 0.25, 0.2), 1.5)
m_alt = glow("MSG_Mat_Alt", (0.3, 0.85, 0.4), 1.5)
m_bat = glow("MSG_Mat_Bat", (0.3, 0.9, 0.45), 1.5)
icons = {}
for key, x in (("pin", -0.38), ("altitude", 0.0), ("battery", 0.38)):
    g = empty(f"MSG_Icon_{key.capitalize()}", (x, -0.02, 0.42), cm, mid, 0.1)
    for a in range(3):
        drive_curve(g, "scale", mroot, f"icon_{key}", [(0, 0), (0.7, 1.15), (1, 1.0)], index=a)
    icons[key] = g
g = icons["pin"]
cylinder("MSG_PinHead", 0.07, 0.03, (0, 0, 0.05), cm, m_pin, g, axis="Y", segments=24)
prism("MSG_PinTip", [(-0.058, 0.02), (0.058, 0.02), (0, -0.09)], 0.03, (0, 0, 0), cm, m_pin, g)
cylinder("MSG_PinDot", 0.028, 0.035, (0, -0.004, 0.05), cm, m_icon, g, axis="Y", segments=16)
g = icons["altitude"]
prism("MSG_AltMountain", [(-0.10, -0.07), (0.10, -0.07), (0.0, 0.07)], 0.03, (0, 0, 0), cm, m_alt, g)
box("MSG_AltArrowShaft", (0.02, 0.035, 0.09), (0.12, 0, 0.0), cm, m_icon, g)
prism("MSG_AltArrowHead", [(0.085, 0.04), (0.155, 0.04), (0.12, 0.09)], 0.035, (0, 0, 0), cm, m_icon, g)
g = icons["battery"]
rounded_slab("MSG_BatBody", 0.20, 0.11, 0.03, 0.02, (0, 0, 0), cm, m_icon, g)
box("MSG_BatCap", (0.02, 0.03, 0.05), (0.11, 0, 0), cm, m_icon, g)
box("MSG_BatLevel", (0.11, 0.035, 0.075), (-0.035, -0.002, 0), cm, m_bat, g)

# ================= preview =================
c_prev = new_collection("PREVIEW_FX")
L = bpy.data.lights.new("PREVIEW_Key", "SUN"); L.energy = 3.0
lo = bpy.data.objects.new("PREVIEW_Key", L); lo.rotation_euler = (math.radians(50), 0, math.radians(-25)); c_prev.objects.link(lo)
w = bpy.data.worlds.new("PREVIEW_World"); w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.08, 0.10, 0.16, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.8
bpy.context.scene.world = w
def cam(name, loc, tgt, lens=35):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_end = 500
    o = bpy.data.objects.new(name, cd); o.location = loc; c_prev.objects.link(o)
    t = empty(name + "_T", tgt, c_prev, size=0.2)
    k = o.constraints.new("TRACK_TO"); k.target = t; k.track_axis, k.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
cam("PREVIEW_CAM_BlockersLeft", (-9, -17, 4.5), (-9, 0, 4.5), 28)
cam("PREVIEW_CAM_BlockersRight", (7, -17, 4.5), (7, 0, 4.5), 28)
cam("PREVIEW_CAM_Pipe", (40, -4.5, -1.2), (40, 0, 1.5), 30)
cam("PREVIEW_CAM_Message", (80.3, -2.6, 0.9), (80, 0, 0.1), 40)
bpy.context.scene.camera = bpy.data.objects["PREVIEW_CAM_BlockersLeft"]
save(ASSETS / "fx_concepts.blend")
