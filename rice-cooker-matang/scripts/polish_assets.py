"""Phase 2 polish pass: detail geometry + procedural shading/texturing on the four master assets.
Pipeline: build_master_assets.py  ->  polish_assets.py  (both are re-runnable; build regenerates clean files).
Run: blender -b --python polish_assets.py"""
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
import rc_common as C
import rc_materials as M
from rc_common import deg

A = C.ASSETS
MARK = "polish_v1"


def open_asset(name):
    bpy.ops.wm.open_mainfile(filepath=str(A / f"{name}.blend"))
    if bpy.context.scene.get(MARK):
        raise SystemExit(f"{name} already polished; rebuild with build_master_assets.py first")
    return bpy.data.collections


def mat(name):
    return bpy.data.materials[name]


def finish(name):
    bpy.context.scene[MARK] = True
    bpy.ops.wm.save_as_mainfile(filepath=str(A / f"{name}.blend"), compress=True)
    print("POLISHED", name)


# ---------------------------------------------------------------- rice cooker body
open_asset("rice_cooker_body")
col = bpy.data.collections["ASSET_RiceCookerBody"]
O = bpy.data.objects
root, hinge, cutter = O["RC_Root"], O["RC_LidHinge"], O["CUT_RC_Body"]
M.moulded_plastic(mat("MAT_RC_Shell"))
M.moulded_plastic(mat("MAT_RC_Accent"), peel_strength=0.04)
M.moulded_plastic(mat("MAT_RC_Panel"), peel_scale=1200, peel_strength=0.05)
M.moulded_plastic(mat("MAT_RC_Lever"), peel_strength=0.04)
M.soft_touch(mat("MAT_RC_DarkPlastic"))
M.spun_metal(mat("MAT_RC_LidInner"), ring_scale=700)
M.spun_metal(mat("MAT_RC_InnerWall"), ring_scale=500, strength=0.05)
M.cut_face(mat("MAT_CutFace"))
# lamps: glassy lens over the emitter
for nm in ("MAT_RC_LampCook", "MAT_RC_LampWarm"):
    b = mat(nm).node_tree.nodes["Principled BSDF"]
    b.inputs["Coat Weight"].default_value = 1.0; b.inputs["Coat Roughness"].default_value = 0.02
M_RUBBER = C.principled("MAT_RC_Rubber", (0.03, 0.03, 0.035), rough=0.75); M.soft_touch(M_RUBBER, scale=2500, strength=0.2)
O["RC_FootRing"].data.materials[0] = M_RUBBER

gasket = C.prim("torus", "RC_LidGasket", col, major_radius=0.1165, minor_radius=0.0032, major_segments=96,
                minor_segments=12, location=(0, 0, 0.2372))
C.assign(gasket, M_RUBBER); C.keep_parent(gasket, hinge); C.cutaway(gasket, cutter, root)
rib = C.prim("torus", "RC_VentRib", col, major_radius=0.0165, minor_radius=0.0018, major_segments=48,
             minor_segments=8, location=(0, -0.045, 0.3020))
rib.rotation_euler = (deg(-9), 0, 0)
C.assign(rib, mat("MAT_RC_Lever")); C.keep_parent(rib, hinge); C.cutaway(rib, cutter, root)
# rim trim where lid meets body (thin metallic ring), and pivot screws on handle mounts
trim = C.lathe("RC_RimTrim", col, [(0.127, 0.2295), (0.1315, 0.2295), (0.1315, 0.2315), (0.127, 0.2315)], segs=96)
C.assign(trim, mat("MAT_RC_LidInner")); C.keep_parent(trim, root); C.cutaway(trim, cutter, root)
for side, sx in (("L", -1), ("R", 1)):
    s = C.prim("cyl", f"RC_HandleScrew_{side}", col, vertices=16, radius=0.0045, depth=0.003,
               location=(sx * (0.138 + 0.0115), 0, 0.190), rotation=(0, deg(90), 0))
    C.assign(s, mat("MAT_RC_LidInner")); C.keep_parent(s, root)
# lever slot: soft-touch inner shadow already black; add a thin bezel around the lamp window
bz = C.prim("cube", "RC_LampWindowBezel", col, size=1.0, location=(0, -0.1503, 0.106))
bz.scale = (0.069, 0.003, 0.027); C.apply_scale(bz); C.bevel(bz, 0.007, 4)
C.assign(bz, mat("MAT_RC_LidInner")); C.keep_parent(bz, root)
root["polish"] = "v1: orange-peel plastic, soft-touch darks, spun metal, rubber gasket/foot, rim trim, hatch cut faces"
finish("rice_cooker_body")

# ---------------------------------------------------------------- inner pot
open_asset("inner_pot")
col = bpy.data.collections["ASSET_InnerPot"]; O = bpy.data.objects
root, cutter = O["POT_Root"], O["CUT_POT"]
M.spun_metal(mat("MAT_POT_Outer"), ring_scale=800)
M.spun_metal(mat("MAT_POT_Inner"), ring_scale=1100, strength=0.05)
# per-asset section colour so pot / heater / body read as separate layers in cross-sections
cm = C.principled("MAT_CutFace_Pot", (0.70, 0.80, 0.90), rough=0.7); M.cut_face(cm); cutter.data.materials[0] = cm
rim_z = O["ANCHOR_PotRim"].matrix_world.translation.z
for side, sx in (("L", -1), ("R", 1)):
    ear = C.prim("cube", f"POT_RimEar_{side}", col, size=1.0, location=(sx * 0.118, 0, rim_z - 0.004))
    ear.scale = (0.022, 0.034, 0.004); C.apply_scale(ear); C.bevel(ear, 0.0018, 3)
    C.assign(ear, mat("MAT_POT_Outer")); C.keep_parent(ear, root); C.cutaway(ear, cutter, root)
root["polish"] = "v1: spun aluminium (concentric micro-rings, anisotropy, smudges), rim ears"
finish("inner_pot")

# ---------------------------------------------------------------- heater plate
open_asset("heater_plate")
col = bpy.data.collections["ASSET_HeaterPlate"]; O = bpy.data.objects
root, cutter = O["HEAT_Root"], O["CUT_HEAT"]
M.cast_metal(mat("MAT_HEAT_Plate"))
M.heat_element(mat("MAT_HEAT_Element"))
cm = C.principled("MAT_CutFace_Heater", (0.42, 0.40, 0.40), rough=0.7); M.cut_face(cm); cutter.data.materials[0] = cm
M_STEEL = C.principled("MAT_HEAT_Screw", (0.7, 0.7, 0.72), rough=0.3, metal=1.0)
top = O["ANCHOR_PlateTop"].matrix_world.translation.z
for i in range(3):
    a = deg(90 + i * 120)
    s = C.prim("cyl", f"HEAT_Screw_{i + 1}", col, vertices=16, radius=0.0042, depth=0.0016,
               location=(0.072 * math.cos(a), 0.072 * math.sin(a), top + 0.0004))
    C.assign(s, M_STEEL); C.keep_parent(s, root); C.cutaway(s, cutter, root)
    slot = C.prim("cube", f"HEAT_ScrewSlot_{i + 1}", col, size=1.0, location=(0.072 * math.cos(a), 0.072 * math.sin(a), top + 0.0012))
    slot.scale = (0.006, 0.0008, 0.0006); C.apply_scale(slot); slot.rotation_euler = (0, 0, a)
    C.assign(slot, C.principled("MAT_HEAT_SlotDark", (0.02, 0.02, 0.02), rough=0.9) if i == 0 else mat("MAT_HEAT_SlotDark"))
    C.keep_parent(slot, root)
root["polish"] = "v1: sand-cast plate, oxidised element, screws, hatch cut faces"
finish("heater_plate")

# ---------------------------------------------------------------- kitchen
open_asset("kitchen_set")
col = bpy.data.collections["ASSET_KitchenSet"]; O = bpy.data.objects
root = O["KIT_Root"]
M.stone_counter(mat("MAT_KIT_Counter"))
M.wood(mat("MAT_KIT_Cabinet"))
M.tile_wall(mat("MAT_KIT_WallTile"))
M.floor_tiles(mat("MAT_KIT_Floor"))
M.glaze(mat("MAT_KIT_Plate"))
M.moulded_plastic(mat("MAT_KIT_Paddle"), peel_strength=0.03)
M.spun_metal(mat("MAT_KIT_Knob"))
M.grains(mat("MAT_KIT_DryRice"))
spot = O["ANCHOR_CookerSpot"].matrix_world.translation.copy()
CT = spot.z
# backsplash trim strip
tr = C.prim("cube", "KIT_BacksplashTrim", col, size=1.0, location=(0, 0.372, CT + 0.008))
tr.scale = (1.6, 0.012, 0.016); C.apply_scale(tr); C.bevel(tr, 0.003, 2)
C.assign(tr, mat("MAT_KIT_Counter")); C.keep_parent(tr, root)
# wall socket + cooker cord (cord starts at the cooker's back cord boot when the cooker sits on ANCHOR_CookerSpot)
M_SOCK = C.principled("MAT_KIT_Socket", (0.94, 0.94, 0.92), rough=0.3)
M.moulded_plastic(M_SOCK)
sock = C.prim("cube", "KIT_WallSocket", col, size=1.0, location=(0.30, 0.372, CT + 0.17))
sock.scale = (0.075, 0.012, 0.075); C.apply_scale(sock); C.bevel(sock, 0.006, 3); C.assign(sock, M_SOCK); C.keep_parent(sock, root)
for dx in (-0.0095, 0.0095):
    h = C.prim("cyl", "KIT_SocketHole", col, vertices=12, radius=0.0025, depth=0.004, location=(0.30 + dx, 0.366, CT + 0.17),
               rotation=(deg(90), 0, 0))
    C.assign(h, C.principled("MAT_KIT_Hole", (0.01, 0.01, 0.01), rough=0.9) if dx < 0 else mat("MAT_KIT_Hole")); C.keep_parent(h, root)
cd = bpy.data.curves.new("KIT_CookerCord", "CURVE"); cd.dimensions = "3D"; cd.bevel_depth = 0.0032; cd.bevel_resolution = 3
sp = cd.splines.new("BEZIER")
pts = [spot + Vector((0, 0.161, 0.035)), spot + Vector((0.05, 0.25, 0.004)), spot + Vector((0.22, 0.30, 0.004)),
       Vector((0.30, 0.355, CT + 0.17))]
sp.bezier_points.add(len(pts) - 1)
for bp, p in zip(sp.bezier_points, pts):
    bp.co = p; bp.handle_left_type = bp.handle_right_type = "AUTO"
cord = bpy.data.objects.new("KIT_CookerCord", cd); col.objects.link(cord); cord.parent = root
cord.data.materials.append(C.principled("MAT_KIT_Cord", (0.05, 0.05, 0.055), rough=0.6))
M.soft_touch(mat("MAT_KIT_Cord"))
root["polish"] = "v1: stone counter, wood grain, glazed tiles with mortar bump, floor tiles, socket + cord, trim"
finish("kitchen_set")
print("POLISH_DONE")
