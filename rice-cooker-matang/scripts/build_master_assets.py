"""Phase 2 master assets for rice-cooker-matang (Blender 5.2, Eevee). Real-world metres, Z up, front = -Y.
Builds four independent files in assets/:
  rice_cooker_body.blend  outer shell + lid (hinged) + front panel (lever, cook/warm lamps) + cord
  inner_pot.blend         removable aluminium pot
  heater_plate.blend      heating plate with central sensor seat hole
  kitchen_set.blend       simple Indonesian kitchen counter, tiled wall, props
Shared layout: cooker origin = floor centre; cavity floor z=0.050; heater top z=0.062; pot bottom z=0.063.
Run: blender -b --python build_master_assets.py
"""
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
import rc_common as C
from rc_common import deg

# ---- shared dimensions (metres) ----
BODY_R = 0.138          # widest outer radius
BODY_TOP = 0.230        # top rim of body
CAVITY_R = 0.112        # inner wall radius of body
CAVITY_FLOOR = 0.050
HEATER_R, HEATER_T = 0.088, 0.012
HEATER_TOP = CAVITY_FLOOR + HEATER_T          # 0.062
SENSOR_HOLE_R = 0.019
POT_R, POT_H, POT_WALL = 0.104, 0.142, 0.0035
POT_BOTTOM = HEATER_TOP + 0.001               # 0.063
HINGE = Vector((0, 0.126, 0.236))

# ======================================================================
# rice_cooker_body.blend
# ======================================================================
C.reset()
col = C.collection("ASSET_RiceCookerBody")
root = C.empty("RC_Root", col, size=0.15)
C.prop(root, "lid_open", 0.0, "Lid opening 0 = closed, 1 = fully open (~100 deg)", 0.0, 1.0)
C.prop(root, "lever_down", 0.0, "Cook lever 0 = up (warm/idle), 1 = pressed down (cook)", 0.0, 1.0)
C.prop(root, "lamp_cook", 0.0, "Cook lamp brightness 0-1", 0.0, 1.0)
C.prop(root, "lamp_warm", 0.0, "Warm lamp brightness 0-1", 0.0, 1.0)
C.prop(root, "cutaway", 0, "1 = remove x<0 half for side-on cross-section", 0, 1)
C.prop(root, "shell_alpha", 1.0, "Outer shell opacity for x-ray shots (1 = opaque)", 0.0, 1.0)

M_SHELL = C.principled("MAT_RC_Shell", (0.93, 0.93, 0.91), rough=0.28, coat=0.5)
M_SHELL.surface_render_method = "DITHERED"
C.drive_socket(M_SHELL.node_tree.nodes["Principled BSDF"].inputs["Alpha"], root, "shell_alpha")
M_ACCENT = C.principled("MAT_RC_Accent", (0.42, 0.74, 0.66), rough=0.35, coat=0.4)   # mint band
M_DARK = C.principled("MAT_RC_DarkPlastic", (0.06, 0.065, 0.07), rough=0.45)
M_INNER = C.principled("MAT_RC_InnerWall", (0.55, 0.56, 0.58), rough=0.4, metal=0.6)
M_LIDINNER = C.principled("MAT_RC_LidInner", (0.72, 0.73, 0.75), rough=0.3, metal=0.9)
M_CUT = C.principled("MAT_RC_CutFace", (0.98, 0.62, 0.35), rough=0.6)  # reserved for cut faces
M_LAMP_COOK = C.principled("MAT_RC_LampCook", (0.22, 0.04, 0.03), rough=0.2, emit=(1.0, 0.06, 0.02))  # dark when off
M_LAMP_WARM = C.principled("MAT_RC_LampWarm", (0.24, 0.16, 0.03), rough=0.2, emit=(1.0, 0.50, 0.03))
C.drive_socket(M_LAMP_COOK.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], root, "lamp_cook", "var*6")
C.drive_socket(M_LAMP_WARM.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], root, "lamp_warm", "var*6")
# v2 design: light two-tone panel + teal lever, typical of Indonesian household "magic com"
M_PANEL = C.principled("MAT_RC_Panel", (0.80, 0.88, 0.86), rough=0.3, coat=0.5)
M_LEVER = C.principled("MAT_RC_Lever", (0.10, 0.48, 0.45), rough=0.35, coat=0.3)
C.prop(root, "handle_fold", 0.0, "Carry handle 0 = upright over lid, 1 = folded back behind body", 0.0, 1.0)

cutter = C.make_cutter("CUT_RC_Body", col, root)

# body shell: closed profile outer -> rim -> inner wall -> cavity floor -> axis
shell_prof = [
    (0.0, 0.004), (0.108, 0.004), (0.118, 0.0), (0.126, 0.006), (0.134, 0.030),
    (BODY_R, 0.080), (BODY_R, 0.170), (0.135, 0.205), (0.130, BODY_TOP - 0.004),
    (0.126, BODY_TOP), (0.116, BODY_TOP), (CAVITY_R, BODY_TOP - 0.006),
    (CAVITY_R, CAVITY_FLOOR + 0.004), (CAVITY_R - 0.004, CAVITY_FLOOR),
    # v3: hollow base chamber for the sensor, link arm and switch (cavity floor 3 mm, sensor hole r=0.019)
    (SENSOR_HOLE_R, CAVITY_FLOOR), (SENSOR_HOLE_R, CAVITY_FLOOR - 0.003),
    (0.120, CAVITY_FLOOR - 0.003), (0.120, 0.008), (0.0, 0.008),
]
shell = C.lathe("RC_BodyShell", col, shell_prof, segs=96)
shell.data.materials.append(M_SHELL); shell.data.materials.append(M_INNER)
# inner faces (radius <= cavity) get the inner material
for p in shell.data.polygons:
    c = p.center
    if math.hypot(c.x, c.y) <= CAVITY_R + 0.0005 and c.z > CAVITY_FLOOR - 0.001 and c.z < BODY_TOP - 0.003:
        p.material_index = 1
shell.parent = root
C.cutaway(shell, cutter, root)

band = C.lathe("RC_AccentBand", col, [(BODY_R + 0.0004, 0.118), (BODY_R + 0.0026, 0.120),
                                       (BODY_R + 0.0026, 0.132), (BODY_R + 0.0004, 0.134),
                                       (BODY_R - 0.003, 0.134), (BODY_R - 0.003, 0.118)], segs=96)
C.assign(band, M_ACCENT); band.parent = root; C.cutaway(band, cutter, root)

foot = C.lathe("RC_FootRing", col, [(0.100, 0.0), (0.112, 0.0), (0.112, 0.006), (0.100, 0.006)], segs=64)
C.assign(foot, M_DARK); foot.parent = root; C.cutaway(foot, cutter, root)

# v2: hinged carry handle (iconic on Indonesian magic com) with side mounts
HANDLE_PIVOT = Vector((0, 0, 0.190))
for side, sx in (("L", -1), ("R", 1)):
    mnt = C.prim("cyl", f"RC_HandleMount_{side}", col, vertices=24, radius=0.016, depth=0.012,
                 location=(sx * (BODY_R + 0.004), 0, HANDLE_PIVOT.z), rotation=(0, deg(90), 0))
    C.assign(mnt, M_LEVER); C.keep_parent(mnt, root); C.cutaway(mnt, cutter, root)
h_pivot = C.anchor("RC_HandlePivot", col, HANDLE_PIVOT, root, 0.03)
h_pivot.rotation_mode = "XYZ"
C.drive(h_pivot, "rotation_euler", 0, root, "handle_fold", "-var*1.66")   # ~95 deg backwards
arc = C.prim("torus", "RC_CarryHandle", col, major_radius=BODY_R + 0.010, minor_radius=0.0065,
             major_segments=96, minor_segments=14, location=HANDLE_PIVOT, rotation=(deg(90), 0, 0))
import bmesh
bm = bmesh.new(); bm.from_mesh(arc.data)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < -0.012], context="VERTS")  # keep upper half (local +Y = world up)
bm.to_mesh(arc.data); bm.free()
arc.scale = (1.0, 1.0, 1.0)
C.assign(arc, M_LEVER); C.keep_parent(arc, h_pivot); C.cutaway(arc, cutter, root)
grip = C.prim("cyl", "RC_CarryGrip", col, vertices=24, radius=0.011, depth=0.10,
              location=HANDLE_PIVOT + Vector((0, 0, BODY_R + 0.010)), rotation=(0, deg(90), 0))
C.assign(grip, M_DARK); C.keep_parent(grip, h_pivot); C.cutaway(grip, cutter, root)
root["handle_fold"] = 1.0   # set AFTER parenting so rest pose = upright (0), folded back = 1

# ---- lid (child of hinge) ----
hinge = C.anchor("RC_LidHinge", col, HINGE, root, 0.04)
hinge.rotation_mode = "XYZ"
C.drive(hinge, "rotation_euler", 0, root, "lid_open", "-var*1.745")   # 100 deg
lid_prof = [(0.0, 0.300), (0.040, 0.298), (0.085, 0.290), (0.118, 0.274), (0.134, 0.252),
            (0.139, 0.236), (0.136, 0.231), (0.124, 0.231), (0.118, 0.238), (0.0, 0.246)]
lid = C.lathe("RC_Lid", col, lid_prof, segs=96)
C.assign(lid, M_SHELL); C.keep_parent(lid, hinge); C.cutaway(lid, cutter, root)
lid_in = C.lathe("RC_LidInnerPlate", col, [(0.0, 0.2385), (0.112, 0.2385), (0.112, 0.2405), (0.0, 0.2405)], segs=64)
C.assign(lid_in, M_LIDINNER); C.keep_parent(lid_in, hinge); C.cutaway(lid_in, cutter, root)
vent = C.prim("cyl", "RC_SteamVent", col, vertices=32, radius=0.016, depth=0.010, location=(0, -0.045, 0.297))
vent.rotation_euler = (deg(-9), 0, 0)
C.assign(vent, M_DARK); C.keep_parent(vent, hinge); C.cutaway(vent, cutter, root)
vent_hole = C.prim("cyl", "RC_SteamVentHole", col, vertices=24, radius=0.007, depth=0.004, location=(0, -0.0455, 0.3025))
vent_hole.rotation_euler = (deg(-9), 0, 0)
C.assign(vent_hole, C.principled("MAT_RC_Hole", (0.01, 0.01, 0.01), rough=0.9)); C.keep_parent(vent_hole, hinge)
C.anchor("ANCHOR_SteamVent", col, (0, -0.046, 0.305), hinge, 0.02)
latch = C.prim("cube", "RC_LidLatch", col, size=1.0, location=(0, -0.140, 0.236))
latch.scale = (0.050, 0.016, 0.020); C.apply_scale(latch); C.bevel(latch, 0.006, 4)
C.assign(latch, M_LEVER); C.keep_parent(latch, hinge)   # v2: lid release button in teal
hinge_cap = C.prim("cyl", "RC_HingeCover", col, vertices=24, radius=0.012, depth=0.07, location=HINGE + Vector((0, 0.008, 0)),
                   rotation=(0, deg(90), 0))
C.assign(hinge_cap, M_DARK); C.keep_parent(hinge_cap, root)

# ---- front control panel ----
panel = C.prim("cube", "RC_FrontPanel", col, size=1.0, location=(0, -0.128, 0.078))
panel.scale = (0.096, 0.050, 0.104); C.apply_scale(panel); C.bevel(panel, 0.014, 4)
C.assign(panel, M_PANEL); C.keep_parent(panel, root)
# v2: curve the panel front to follow the body (intersect with a cylinder), so it reads as moulded, not a box
pcyl = C.prim("cyl", "CUT_RC_PanelCurve", col, vertices=128, radius=0.1515, depth=0.30, location=(0, 0, 0.08))
pcyl.display_type = "WIRE"; pcyl.hide_render = True; C.keep_parent(pcyl, root)
pm = panel.modifiers.new("PanelCurve", "BOOLEAN"); pm.operation = "INTERSECT"; pm.object = pcyl; pm.solver = "EXACT"
C.cutaway(panel, cutter, root)
win = C.prim("cube", "RC_LampWindow", col, size=1.0, location=(0, -0.1505, 0.106))
win.scale = (0.064, 0.004, 0.022); C.apply_scale(win); C.bevel(win, 0.006, 4)
C.assign(win, M_DARK); C.keep_parent(win, root)
slot = C.prim("cube", "RC_LeverSlot", col, size=1.0, location=(0, -0.1508, 0.060))
slot.scale = (0.030, 0.004, 0.044); C.apply_scale(slot)
C.assign(slot, bpy.data.materials["MAT_RC_Hole"]); C.keep_parent(slot, root)

lever_pivot = C.anchor("RC_LeverPivot", col, (0, -0.140, 0.062), root, 0.02)
lever_pivot.rotation_mode = "XYZ"
C.drive(lever_pivot, "rotation_euler", 0, root, "lever_down", "var*0.44")  # ~25 deg
lever = C.prim("cube", "RC_Lever", col, size=1.0, location=(0, -0.162, 0.062))
lever.scale = (0.026, 0.034, 0.010); C.apply_scale(lever); C.bevel(lever, 0.003, 3)
C.assign(lever, M_LEVER); C.keep_parent(lever, lever_pivot)
C.anchor("ANCHOR_LeverPress", col, (0, -0.172, 0.068), lever_pivot, 0.01)
C.anchor("ANCHOR_LeverInner", col, (0, -0.112, 0.062), root, 0.01)  # link to sensor rod (Phase 3)

for name, x, mat in (("RC_LampCook", -0.020, M_LAMP_COOK), ("RC_LampWarm", 0.020, M_LAMP_WARM)):
    lamp = C.prim("sphere", name, col, segments=24, ring_count=12, radius=0.0065, location=(x, -0.1528, 0.106))
    lamp.scale = (1, 0.45, 1)
    C.assign(lamp, mat); C.keep_parent(lamp, root)
    bezel = C.prim("torus", name + "Bezel", col, major_radius=0.0075, minor_radius=0.0015,
                   major_segments=24, minor_segments=8, location=(x, -0.1530, 0.106), rotation=(deg(90), 0, 0))
    C.assign(bezel, M_LIDINNER); C.keep_parent(bezel, root)

# power cord stub (back)
cord = C.prim("cyl", "RC_CordBoot", col, vertices=16, radius=0.008, depth=0.03, location=(0, BODY_R + 0.008, 0.035),
              rotation=(deg(90), 0, 0))
C.assign(cord, M_DARK); C.keep_parent(cord, root)

for nm, loc in (("ANCHOR_Floor", (0, 0, 0)), ("ANCHOR_CavityFloor", (0, 0, CAVITY_FLOOR)),
                ("ANCHOR_PotSeat", (0, 0, POT_BOTTOM)), ("ANCHOR_PanelFront", (0, -0.149, 0.08)),
                ("ANCHOR_LampCook", (-0.020, -0.155, 0.106)), ("ANCHOR_LampWarm", (0.020, -0.155, 0.106))):
    C.anchor(nm, col, loc, root)
root["science_note"] = "Generic mechanical rice cooker (no brand). Lever + cook/warm lamps are diegetic UI."
C.stats(col)
C.save(C.ASSETS / "rice_cooker_body.blend")

# ======================================================================
# inner_pot.blend
# ======================================================================
C.reset()
col = C.collection("ASSET_InnerPot")
root = C.empty("POT_Root", col, loc=(0, 0, POT_BOTTOM), size=0.12)
C.prop(root, "cutaway", 0, "1 = remove x<0 half", 0, 1)
M_POT_OUT = C.principled("MAT_POT_Outer", (0.78, 0.78, 0.80), rough=0.32, metal=1.0)
M_POT_IN = C.principled("MAT_POT_Inner", (0.70, 0.70, 0.72), rough=0.22, metal=1.0)
cutter = C.make_cutter("CUT_POT", col, root)
b = POT_BOTTOM; t = POT_BOTTOM + POT_H; w = POT_WALL
pot_prof = [(0.0, b), (POT_R - 0.010, b), (POT_R - 0.002, b + 0.004), (POT_R, b + 0.014),
            (POT_R, t - 0.004), (POT_R + 0.008, t - 0.002), (POT_R + 0.009, t), (POT_R - w, t),
            (POT_R - w, b + 0.015), (POT_R - w - 0.002, b + w + 0.006), (POT_R - 0.011, b + w), (0.0, b + w)]
pot = C.lathe("POT_Body", col, pot_prof, segs=96)
pot.data.materials.append(M_POT_OUT); pot.data.materials.append(M_POT_IN)
for p in pot.data.polygons:
    if (math.hypot(p.center.x, p.center.y) < POT_R - w + 0.0006 and p.center.z > b + w * 0.5) and p.normal.z > -0.5:
        p.material_index = 1
C.keep_parent(pot, root); C.cutaway(pot, cutter, root)
# water level marks (embossed rings on inner wall, diegetic)
for i, z in enumerate((0.050, 0.070, 0.090)):
    ring = C.lathe(f"POT_LevelMark_{i + 1}", col, [(POT_R - w - 0.0006, b + z), (POT_R - w + 0.0001, b + z),
                                                    (POT_R - w + 0.0001, b + z + 0.0012), (POT_R - w - 0.0006, b + z + 0.0012)], segs=96)
    C.assign(ring, M_POT_OUT); C.keep_parent(ring, root); C.cutaway(ring, cutter, root)
for nm, z in (("ANCHOR_PotBottomInner", b + w), ("ANCHOR_PotBottomOuter", b), ("ANCHOR_PotRim", t),
              ("ANCHOR_WaterStart", b + 0.075), ("ANCHOR_RiceTop", b + 0.045)):
    C.anchor(nm, col, (0, 0, z), root)
root["science_note"] = "Pot bottom contacts heater and sensor cap; its bottom temperature is what the sensor 'feels'."
C.stats(col)
C.save(C.ASSETS / "inner_pot.blend")

# ======================================================================
# heater_plate.blend
# ======================================================================
C.reset()
col = C.collection("ASSET_HeaterPlate")
root = C.empty("HEAT_Root", col, loc=(0, 0, CAVITY_FLOOR), size=0.1)
C.prop(root, "glow", 0.0, "Heating element glow 0 = off, 1 = full cook power (stylized)", 0.0, 1.0)
C.prop(root, "cutaway", 0, "1 = remove x<0 half", 0, 1)
C.prop(root, "hole_cut", 0.0, "Shot-scoped radial reveal of plate around sensor (0 = closed, 1 = open)", 0.0, 1.0)
M_PLATE = C.principled("MAT_HEAT_Plate", (0.25, 0.25, 0.27), rough=0.55, metal=0.8)
M_COIL = C.principled("MAT_HEAT_Element", (0.22, 0.12, 0.08), rough=0.5, metal=0.6, emit=(1.0, 0.32, 0.06))
C.drive_socket(M_COIL.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], root, "glow", "var*6")
cutter = C.make_cutter("CUT_HEAT", col, root)
f = CAVITY_FLOOR; tp = HEATER_TOP
plate = C.lathe("HEAT_Plate", col, [(SENSOR_HOLE_R, f), (HEATER_R - 0.004, f), (HEATER_R, f + 0.004),
                                     (HEATER_R, tp - 0.002), (HEATER_R - 0.002, tp), (SENSOR_HOLE_R + 0.002, tp),
                                     (SENSOR_HOLE_R, tp - 0.002)], segs=96, smooth=False)
C.assign(plate, M_PLATE); C.keep_parent(plate, root); C.cutaway(plate, cutter, root)
# embedded element: a ring partly exposed on the underside
coil = C.prim("torus", "HEAT_Element", col, major_radius=0.060, minor_radius=0.0055, major_segments=96,
              minor_segments=16, location=(0, 0, f - 0.0015))   # exposed on the underside
C.assign(coil, M_COIL); C.keep_parent(coil, root); C.cutaway(coil, cutter, root)
for i, x in enumerate((-1, 1)):
    term = C.prim("cyl", f"HEAT_Terminal_{i + 1}", col, vertices=12, radius=0.004, depth=0.018,
                  location=(x * 0.012, -0.060, f - 0.009))
    C.assign(term, M_PLATE); C.keep_parent(term, root)
# radial reveal cutter for SHOT_11 (scales with hole_cut); boolean only active when hole_cut > 0
rc = C.prim("cyl", "CUT_HEAT_Reveal", col, vertices=48, radius=1.0, depth=0.05, location=(0, 0, f + 0.006))
rc.display_type = "WIRE"; rc.hide_render = True; C.keep_parent(rc, root)
for i in (0, 1):
    C.drive(rc, "scale", i, root, "hole_cut", "max(0.001, var*0.07)")
m = plate.modifiers.new("RevealCut", "BOOLEAN"); m.operation = "DIFFERENCE"; m.object = rc; m.solver = "EXACT"
for path in ("show_viewport", "show_render"):
    fc = m.driver_add(path); d = fc.driver; d.type = "SCRIPTED"
    v = d.variables.new(); v.name = "var"; v.targets[0].id = root; v.targets[0].data_path = '["hole_cut"]'
    d.expression = "var > 0.001"
C.anchor("ANCHOR_SensorSeat", col, (0, 0, tp), root, 0.02)
C.anchor("ANCHOR_PlateTop", col, (0, 0, tp), root, 0.02)
root["science_note"] = "Simplified plate; real element layouts vary. Sensor sits in the central hole (Phase 3)."
C.stats(col)
C.save(C.ASSETS / "heater_plate.blend")

# ======================================================================
# kitchen_set.blend
# ======================================================================
C.reset()
col = C.collection("ASSET_KitchenSet")
root = C.empty("KIT_Root", col, size=0.3)
CT = 0.88  # counter top height
M_TOP = C.principled("MAT_KIT_Counter", (0.80, 0.77, 0.72), rough=0.35, coat=0.3)
M_CAB = C.principled("MAT_KIT_Cabinet", (0.55, 0.38, 0.24), rough=0.55)
M_KNOB = C.principled("MAT_KIT_Knob", (0.75, 0.75, 0.76), rough=0.25, metal=1.0)
M_PLATE = C.principled("MAT_KIT_Plate", (0.96, 0.95, 0.92), rough=0.2, coat=0.6)
M_PADDLE = C.principled("MAT_KIT_Paddle", (0.92, 0.92, 0.9), rough=0.4)
M_JAR = C.principled("MAT_KIT_Jar", (0.85, 0.92, 0.95), rough=0.05, transmission=0.9, ior=1.5)
M_JAR.surface_render_method = "DITHERED"
M_RICE_DRY = C.principled("MAT_KIT_DryRice", (0.93, 0.91, 0.85), rough=0.7)
# wall tiles: procedural brick texture
M_WALL = bpy.data.materials.new("MAT_KIT_WallTile"); M_WALL.use_nodes = True
nt = M_WALL.node_tree; bsdf = nt.nodes["Principled BSDF"]
brick = nt.nodes.new("ShaderNodeTexBrick"); brick.offset = 0.0
brick.inputs["Color1"].default_value = (0.86, 0.90, 0.88, 1); brick.inputs["Color2"].default_value = (0.82, 0.88, 0.86, 1)
brick.inputs["Mortar"].default_value = (0.70, 0.70, 0.68, 1); brick.inputs["Scale"].default_value = 1.0
brick.inputs["Mortar Size"].default_value = 0.004; brick.inputs["Brick Width"].default_value = 0.10
brick.inputs["Row Height"].default_value = 0.10
tc = nt.nodes.new("ShaderNodeTexCoord")
mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (math.radians(90), 0, 0)
nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], brick.inputs["Vector"]); nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
bsdf.inputs["Roughness"].default_value = 0.25; M_WALL.diffuse_color = (0.86, 0.9, 0.88, 1)

top = C.prim("cube", "KIT_CounterTop", col, size=1.0, location=(0, 0.05, CT - 0.02))
top.scale = (1.6, 0.65, 0.04); C.apply_scale(top); C.bevel(top, 0.006, 3); C.assign(top, M_TOP); C.keep_parent(top, root)
cab = C.prim("cube", "KIT_Cabinet", col, size=1.0, location=(0, 0.07, (CT - 0.04) / 2))
cab.scale = (1.58, 0.58, CT - 0.04); C.apply_scale(cab); C.assign(cab, M_CAB); C.keep_parent(cab, root)
for i, x in enumerate((-0.4, 0.0, 0.4)):
    door = C.prim("cube", f"KIT_Door_{i + 1}", col, size=1.0, location=(x, -0.222, 0.44))
    door.scale = (0.38, 0.012, 0.70); C.apply_scale(door); C.bevel(door, 0.004, 2); C.assign(door, M_CAB)
    C.keep_parent(door, root)
    knob = C.prim("cyl", f"KIT_Knob_{i + 1}", col, vertices=16, radius=0.008, depth=0.02, location=(x + 0.15, -0.235, 0.72),
                  rotation=(deg(90), 0, 0))
    C.assign(knob, M_KNOB); C.keep_parent(knob, root)
wall = C.prim("cube", "KIT_Wall", col, size=1.0, location=(0, 0.40, 1.3))
wall.scale = (3.0, 0.05, 2.6); C.apply_scale(wall); C.assign(wall, M_WALL); C.keep_parent(wall, root)
floor = C.prim("plane", "KIT_Floor", col, size=4.0, location=(0, -1.0, 0.0))
C.assign(floor, C.principled("MAT_KIT_Floor", (0.62, 0.58, 0.52), rough=0.5)); C.keep_parent(floor, root)
# props
plate = C.lathe("KIT_Plate", col, [(0.0, CT), (0.07, CT), (0.11, CT + 0.018), (0.112, CT + 0.022),
                                    (0.105, CT + 0.020), (0.068, CT + 0.005), (0.0, CT + 0.005)], segs=64)
plate.location = (0.42, -0.05, 0); C.assign(plate, M_PLATE); C.keep_parent(plate, root)
pad = C.prim("cube", "KIT_RicePaddle", col, size=1.0, location=(0.30, -0.12, CT + 0.006))
pad.scale = (0.20, 0.035, 0.008); C.apply_scale(pad); C.bevel(pad, 0.006, 3)
pad.rotation_euler = (0, 0, deg(-20)); C.assign(pad, M_PADDLE); C.keep_parent(pad, root)
head = C.prim("cylinder", "KIT_RicePaddleHead", col, vertices=32, radius=0.04, depth=0.008, location=(0.20, -0.085, CT + 0.006)) \
    if False else C.prim("cyl", "KIT_RicePaddleHead", col, vertices=32, radius=0.040, depth=0.008, location=(0.205, -0.087, CT + 0.006))
head.scale = (1.0, 0.8, 1.0); C.assign(head, M_PADDLE); C.keep_parent(head, root)
jar = C.lathe("KIT_RiceJar", col, [(0.0, CT), (0.07, CT), (0.072, CT + 0.004), (0.072, CT + 0.20),
                                    (0.068, CT + 0.20), (0.068, CT + 0.006), (0.0, CT + 0.006)], segs=48)
jar.location = (-0.45, 0.18, 0); C.assign(jar, M_JAR); C.keep_parent(jar, root)
rice = C.lathe("KIT_RiceJarFill", col, [(0.0, CT + 0.007), (0.066, CT + 0.007), (0.066, CT + 0.12), (0.0, CT + 0.125)], segs=48)
rice.location = (-0.45, 0.18, 0); C.assign(rice, M_RICE_DRY); C.keep_parent(rice, root)
C.anchor("ANCHOR_CookerSpot", col, (0, 0.05, CT), root, 0.05)
root["license_note"] = "Original procedural set built for this project; no third-party assets."
C.stats(col)
C.save(C.ASSETS / "kitchen_set.blend")
print("PHASE2_DONE")
