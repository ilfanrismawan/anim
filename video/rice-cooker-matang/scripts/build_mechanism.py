"""Phase 3 mechanism: magnetic thermo-sensor + link arm + switch contacts -> assets/thermo_sensor.blend
Coordinates = cooker space (same origin as RC_Root: floor centre, Z up, front = -Y), so it drops in with no offset.
Arrangement is a stylised reconstruction of the magnet/magnetic-member/spring sensor described in
US4234783 (2nd embodiment) and US4315138; exact layout of real products varies (see research/claims.json C3-C5).

Controls on SENS_Root:
  attached  1 = magnet held against the special metal disc (cooking), 0 = released & pulled down by the spring
  explode   0..1 pulls the stack apart along Z for SHOT_12 (pure presentation, not a physical state)
  cutaway   1 = cut cap/housing/bracket at x<0 so the inside reads in side-on shots
Integration note: drive RC_Root.lever_down from SENS_Root.attached (same value) in shot scenes.
Run: blender -b --python build_mechanism.py
"""
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
import rc_common as C
import rc_materials as M
from rc_common import deg

POT_BOTTOM = 0.063
CAP_R, CAP_TOP, CAP_BOT = 0.0165, POT_BOTTOM, 0.050
DISC_R, DISC_TOP, DISC_T = 0.0110, 0.0618, 0.0048
MAG_R, MAG_H = 0.0095, 0.0100
MAG_TOP_HELD = DISC_TOP - DISC_T            # 0.057: magnet top touches disc underside
TRAVEL = 0.009                              # drop when released
ROD_R, ROD_LEN = 0.0025, 0.025
HOUSING_RI, HOUSING_RO, HOUSING_BOT, HOUSING_TOP = 0.0125, 0.0137, 0.024, 0.050
COLLAR_Z = HOUSING_BOT + 0.002
ARM_PIVOT = Vector((0, -0.050, 0.020))
ARM_REAR_Y, ARM_FRONT_Y = 0.006, -0.115
ARM_ANGLE = math.asin(TRAVEL / (0 - ARM_PIVOT.y))   # rotation when released (rad)
CONTACT_Y = -0.095

C.reset()
col = C.collection("ASSET_ThermoSensor")
root = C.empty("SENS_Root", col, size=0.04)
C.prop(root, "attached", 1.0, "1 = magnet held to special metal (cook), 0 = released (pulled down by spring)", 0.0, 1.0)
C.prop(root, "explode", 0.0, "Presentation explode along Z for SHOT_12 (0 = assembled)", 0.0, 1.0)
C.prop(root, "cutaway", 0, "1 = cut cap/housing/bracket at x<0", 0, 1)
cutter = C.make_cutter("CUT_SENS", col, root)
cm = C.principled("MAT_CutFace_Sensor", (0.98, 0.90, 0.72), rough=0.7); M.cut_face(cm); cutter.data.materials[0] = cm

# ---------------- materials
M_CAP = C.principled("MAT_SENS_Cap", (0.66, 0.67, 0.70), rough=0.40, metal=1.0); M.spun_metal(M_CAP, ring_scale=1500)
M_DISC = C.principled("MAT_SENS_SpecialMetal", (0.20, 0.18, 0.17), rough=0.55, metal=0.3); M.cast_metal(M_DISC, scale=900)
M_MAG_N = C.principled("MAT_SENS_MagnetRed", (0.80, 0.08, 0.06), rough=0.3, coat=0.6)
M_MAG_S = C.principled("MAT_SENS_MagnetBlue", (0.08, 0.22, 0.65), rough=0.3, coat=0.6)
M_STEEL = C.principled("MAT_SENS_Steel", (0.72, 0.72, 0.74), rough=0.28, metal=1.0); M.spun_metal(M_STEEL, ring_scale=2000, strength=0.04)
M_SPRING = C.principled("MAT_SENS_Spring", (0.62, 0.64, 0.66), rough=0.22, metal=1.0)
M_HOUSING = C.principled("MAT_SENS_Housing", (0.30, 0.18, 0.10), rough=0.5)   # bakelite-like brown
M.moulded_plastic(M_HOUSING, peel_strength=0.03)
M_CONTACT = C.principled("MAT_SENS_Contact", (0.93, 0.93, 0.95), rough=0.15, metal=1.0)   # silver contact (reads clearly)
M_WIRE_R = C.principled("MAT_SENS_WireRed", (0.65, 0.05, 0.04), rough=0.5); M.soft_touch(M_WIRE_R)
M_WIRE_K = C.principled("MAT_SENS_WireBlack", (0.03, 0.03, 0.03), rough=0.5); M.soft_touch(M_WIRE_K)

# ---------------- static parts (fixed to the cooker)
cap = C.lathe("SENS_Cap", col, [(0.0, CAP_TOP), (CAP_R - 0.0015, CAP_TOP), (CAP_R, CAP_TOP - 0.0015), (CAP_R, CAP_BOT),
                                 (CAP_R - 0.0010, CAP_BOT), (CAP_R - 0.0010, CAP_TOP - 0.0012), (0.0, CAP_TOP - 0.0012)], segs=64)
cap_carrier = C.anchor("SENS_CapCarrier", col, (0, 0, 0), root, 0.01)
C.drive(cap_carrier, "location", 2, root, "explode", "var*0.050")
C.assign(cap, M_CAP); C.keep_parent(cap, cap_carrier); C.cutaway(cap, cutter, root)
cap["role"] = "touches the pot bottom; heat flows from pot -> cap -> special metal"

disc = C.prim("cyl", "SENS_SpecialMetal", col, vertices=48, radius=DISC_R, depth=DISC_T,
              location=(0, 0, DISC_TOP - DISC_T / 2))
C.assign(disc, M_DISC); C.bevel(disc, 0.0006, 2)
disc_carrier = C.anchor("SENS_DiscCarrier", col, (0, 0, 0), root, 0.01)
C.drive(disc_carrier, "location", 2, root, "explode", "var*0.032")
C.keep_parent(disc, disc_carrier)
disc["role"] = "'logam khusus': stops being attracted by the magnet once it gets hotter than boiling water"

housing = C.lathe("SENS_Housing", col, [(ROD_R + 0.0008, HOUSING_BOT), (HOUSING_RO, HOUSING_BOT), (HOUSING_RO, HOUSING_TOP),
                                         (HOUSING_RI, HOUSING_TOP), (HOUSING_RI, HOUSING_BOT + 0.002),
                                         (ROD_R + 0.0008, HOUSING_BOT + 0.002)], segs=64)
housing_carrier = C.anchor("SENS_HousingCarrier", col, (0, 0, 0), root, 0.01)
C.drive(housing_carrier, "location", 2, root, "explode", "var*-0.030")
C.assign(housing, M_HOUSING); C.keep_parent(housing, housing_carrier); C.cutaway(housing, cutter, root)

cap_spring = C.helix("SENS_CapSpring", col, radius=0.0150, wire=0.0006, z0=HOUSING_TOP - 0.020, length=0.019, turns=5)
cap_spring.data.materials.append(M_SPRING); C.keep_parent(cap_spring, housing_carrier)
cap_spring["role"] = "pushes the cap up so it always presses against the pot bottom"

# ---------------- moving stack: magnet + rod (+ spring top end)
mag_carrier = C.anchor("SENS_MagnetCarrier", col, (0, 0, 0), root, 0.01)
C.drive_multi(mag_carrier, "location", 2, {"att": (root, "attached"), "ex": (root, "explode")},
              f"-(1-att)*{TRAVEL} + ex*0.012")
mag_top = C.prim("cyl", "SENS_MagnetN", col, vertices=48, radius=MAG_R, depth=MAG_H / 2,
                 location=(0, 0, MAG_TOP_HELD - MAG_H / 4))
C.assign(mag_top, M_MAG_N); C.bevel(mag_top, 0.0007, 2); C.keep_parent(mag_top, mag_carrier)
mag_bot = C.prim("cyl", "SENS_MagnetS", col, vertices=48, radius=MAG_R, depth=MAG_H / 2,
                 location=(0, 0, MAG_TOP_HELD - 3 * MAG_H / 4))
C.assign(mag_bot, M_MAG_S); C.bevel(mag_bot, 0.0007, 2); C.keep_parent(mag_bot, mag_carrier)
mag_top["science_note"] = mag_bot["science_note"] = "Red/blue colouring is a stylised 'magnet' cue for kids, not real product colour"
rod_top = MAG_TOP_HELD - MAG_H
rod = C.prim("cyl", "SENS_Rod", col, vertices=24, radius=ROD_R, depth=ROD_LEN, location=(0, 0, rod_top - ROD_LEN / 2))
C.assign(rod, M_STEEL); C.keep_parent(rod, mag_carrier)
foot = C.prim("cyl", "SENS_RodFoot", col, vertices=24, radius=0.0045, depth=0.003, location=(0, 0, rod_top - ROD_LEN + 0.0015))
C.assign(foot, M_STEEL); C.keep_parent(foot, mag_carrier)

# return spring: from housing collar up to magnet bottom; stretches/compresses with the magnet
L0 = rod_top - COLLAR_Z
ret = C.helix("SENS_ReturnSpring", col, radius=0.0062, wire=0.00065, z0=COLLAR_Z, length=L0, turns=8)
ret.data.materials.append(M_SPRING); C.keep_parent(ret, housing_carrier)
C.drive_multi(ret, "scale", 2, {"att": (root, "attached"), "ex": (root, "explode")},
              f"max(0.2, ({L0} - (1-att)*{TRAVEL}) / {L0}) + 0*ex")   # explode: spring keeps rest length
ret["role"] = "'per': pulls the magnet down as soon as the special metal lets go"

# ---------------- link arm, push rod to the front lever, switch contacts
arm_pivot = C.anchor("SENS_ArmPivot", col, ARM_PIVOT, root, 0.01)
arm_pivot.rotation_mode = "XYZ"
C.drive_multi(arm_pivot, "rotation_euler", 0, {"att": (root, "attached"), "ex": (root, "explode")},
              f"-(1-att)*{ARM_ANGLE:.5f} * (1-ex)")
arm = C.prim("cube", "SENS_LinkArm", col, size=1.0,
             location=(0, (ARM_REAR_Y + ARM_FRONT_Y) / 2, ARM_PIVOT.z))
arm.scale = (0.008, ARM_REAR_Y - ARM_FRONT_Y, 0.0035); C.apply_scale(arm); C.bevel(arm, 0.0008, 2)
C.assign(arm, M_STEEL); C.keep_parent(arm, arm_pivot)
fulcrum = C.prim("cyl", "SENS_ArmFulcrum", col, vertices=16, radius=0.0025, depth=0.016, location=ARM_PIVOT,
                 rotation=(0, deg(90), 0))
C.assign(fulcrum, M_STEEL); C.keep_parent(fulcrum, root)
bracket = C.prim("cube", "SENS_Bracket", col, size=1.0, location=(0, ARM_PIVOT.y, ARM_PIVOT.z - 0.006))
bracket.scale = (0.020, 0.010, 0.010); C.apply_scale(bracket); C.assign(bracket, M_HOUSING); C.keep_parent(bracket, root)
C.cutaway(bracket, cutter, root)
push = C.prim("cyl", "SENS_PushRod", col, vertices=16, radius=0.0022, depth=0.042, location=(0, -0.112, 0.041))
C.assign(push, M_STEEL); C.keep_parent(push, arm_pivot)
C.anchor("ANCHOR_PushRodTop", col, (0, -0.112, 0.062), arm_pivot, 0.006)

# v2 (Phase 5): bridge switch -- two fixed pads (A: supply, B: heater) bridged by the moving contact on the arm.
import rc_layout as L
mov = C.prim("cube", "SENS_ContactMoving", col, size=1.0, location=(0, L.CONTACT_Y, L.MOV_Z))
mov.scale = (2 * L.PAD_X + 0.006, 0.006, 0.0025); C.apply_scale(mov); C.bevel(mov, 0.0006, 2)
C.assign(mov, M_CONTACT); C.keep_parent(mov, arm_pivot)
fix_z = L.FIX_TOP
for tag, sx in (("A", -1), ("B", 1)):
    fx = C.prim("cube", f"SENS_ContactFixed_{tag}", col, size=1.0, location=(sx * L.PAD_X, L.CONTACT_Y, L.FIX_Z))
    fx.scale = (0.0048, 0.006, 0.0025); C.apply_scale(fx); C.bevel(fx, 0.0006, 2)
    C.assign(fx, M_CONTACT); C.keep_parent(fx, root)
    post = C.prim("cube", f"SENS_ContactPost_{tag}", col, size=1.0,
                  location=(sx * L.PAD_X, L.CONTACT_Y, (L.FIX_Z - 0.00125 + 0.008) / 2))
    post.scale = (0.006, 0.008, L.FIX_Z - 0.00125 - 0.008); C.apply_scale(post); C.assign(post, M_HOUSING)
    C.keep_parent(post, root)
C.anchor("ANCHOR_ContactGap", col, (0, L.CONTACT_Y, fix_z), root, 0.006)

# wiring follows rc_layout exactly (the current tracer uses the same samples)
def wire(name, pts, mat):
    cd = bpy.data.curves.new(name, "CURVE"); cd.dimensions = "3D"; cd.bevel_depth = 0.0011; cd.bevel_resolution = 2
    smp = L.catmull(pts)
    sp = cd.splines.new("POLY"); sp.points.add(len(smp) - 1)
    for pt, v in zip(sp.points, smp):
        pt.co = (v.x, v.y, v.z, 1.0)
    o = bpy.data.objects.new(name, cd); col.objects.link(o); o.parent = root; o.data.materials.append(mat)
    return o
wire("SENS_WireSupply", L.SUPPLY, M_WIRE_K)
wire("SENS_WireToHeater", L.HEATER, M_WIRE_R)
wire("SENS_WireReturn", L.RETURN, M_WIRE_K)

for nm, loc in (("ANCHOR_SensorTop", (0, 0, CAP_TOP)), ("ANCHOR_MagnetContact", (0, 0, MAG_TOP_HELD)),
                ("ANCHOR_SensorCenter", (0, 0, 0.045))):
    C.anchor(nm, col, loc, root, 0.008)
root["science_note"] = ("Stylised reconstruction of a mechanical rice-cooker thermo-sensor (patents US4234783, US4315138). "
                        "Real layouts vary; no temperatures or brand implied.")
root["arm_angle_rad"] = ARM_ANGLE
C.stats(col)
C.save(C.ASSETS / "thermo_sensor.blend")
print("PHASE3_DONE")
