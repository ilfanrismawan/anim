"""Build ASSET_mannequin_cloth_rig.blend (meters, Z up, Eevee Blender 5.2.3).
Organized into clean separate collections so each shot appends/enables only what it needs:
  - ASSET_mannequin_cloth_rig : White mannequin + layered shroud flaps + 5 modular rope ties
  - PROP_wooden_stretcher     : Teak wooden carrying stretcher (SHOT_08)
  - SET_clean_study_stage     : Cream study table top (SHOT_06..08)
  - STG_EarthBed              : Warm earthen trough for SHOT_09 knot untie
  - PROP_FoldedStool          : Wooden stool + neatly folded cloth & coiled rope for SHOT_18
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
import pc_common as C
import pc_mats as M

deg = math.radians
C.reset()

MAT_MANNEQUIN = M.principled("MAT_Mannequin_Matte", (0.86, 0.82, 0.75), rough=0.42, coat=0.15)
MAT_MAN_JOINT = M.principled("MAT_Mannequin_Joint", (0.65, 0.58, 0.48), rough=0.55)
MAT_CLOTH = M.cloth_cotton("MAT_Study_Cloth", (0.94, 0.93, 0.90), rough=0.88)
MAT_ROPE = M.rope_cord("MAT_Study_Rope", (0.84, 0.78, 0.65))
MAT_WOOD = M.wood_grain("MAT_Study_Wood", (0.46, 0.30, 0.17), rough=0.50)
MAT_STAGE = M.principled("MAT_Study_Stage", (0.88, 0.85, 0.80), rough=0.85)
MAT_EARTH = M.earth_soil("MAT_Study_Earth", (0.26, 0.19, 0.13), rough=0.96)

# 1) Clean Study Stage
col_stg = C.collection("SET_clean_study_stage")
stg_root = C.empty("STG_Root", col_stg, kind="CUBE", size=0.35)
C.box("STG_TableTop", col_stg, (0, 0, -0.04), (1.8, 2.6, 0.08), MAT_STAGE, parent=stg_root, bev=0.01)

# 2) Earthen Bed Trough (SHOT_09)
col_earth = C.collection("STG_EarthBed")
earth_root = C.empty("EARTH_Root", col_earth, kind="CUBE", size=0.35)
C.box("STG_EarthFloor", col_earth, (0, 0, 0.005), (1.6, 2.4, 0.02), MAT_EARTH, parent=earth_root)
for sx in (-1, 1):
    C.box(f"STG_EarthWall_{'L' if sx > 0 else 'R'}", col_earth, (sx * 0.56, 0, 0.14), (0.28, 2.4, 0.28),
          MAT_EARTH, parent=earth_root, bev=0.02)

# 3) Wooden Carrying Stretcher (SHOT_08)
col_str = C.collection("PROP_wooden_stretcher")
str_root = C.empty("STR_Root", col_str, kind="CUBE", size=0.3)
for sx in (-1, 1):
    C.cylinder_between(f"STR_Pole_{'L' if sx > 0 else 'R'}", col_str, (sx * 0.34, -1.05, 0.035), (sx * 0.34, 1.05, 0.035),
                       0.022, mat=MAT_WOOD, parent=str_root)
for i, y in enumerate((-0.72, -0.36, 0.0, 0.36, 0.72)):
    C.box(f"STR_Slat_{i}", col_str, (0, y, 0.032), (0.64, 0.08, 0.018), MAT_WOOD, parent=str_root, bev=0.004)
C.empty("EMPTY_stretcher_center", col_str, loc=(0, 0.0, 0.14), parent=str_root, size=0.18)

# 4) Main Mannequin & Layered Shroud Rig (SHOT_06, SHOT_07, SHOT_08, SHOT_09)
col = C.collection("ASSET_mannequin_cloth_rig")
root = C.empty("MAN_Root", col, kind="CIRCLE", size=0.4)
C.prop(root, "explode", 0.0, "Exploded separation for SHOT_07 (0=closed, 1=exploded)", 0.0, 1.0)
C.prop(root, "wrap_open", 0.0, "Cloth flaps open flat onto table for SHOT_06 (0=wrapped, 1=open)", 0.0, 1.0)
C.prop(root, "untie", 0.0, "Rope knot loosening & draping for SHOT_09 (0=tied, 1=untied)", 0.0, 1.0)

man = C.empty("MAN_BodyGroup", col, loc=(0, 0, 0.14), parent=root)
C.prim("sphere", "MAN_Head", col, radius=0.098, location=(0, 0.68, 0.14), parent=man)
C.assign(bpy.data.objects["MAN_Head"], MAT_MANNEQUIN)
C.cylinder_between("MAN_Neck", col, (0, 0.54, 0.13), (0, 0.61, 0.14), 0.046, MAT_MAN_JOINT, parent=man)
C.ellipsoid_between("MAN_Torso", col, (0, 0.12, 0.13), (0, 0.52, 0.13), 0.145, MAT_MANNEQUIN, parent=man)
C.ellipsoid_between("MAN_Pelvis", col, (0, -0.06, 0.12), (0, 0.12, 0.12), 0.125, MAT_MANNEQUIN, parent=man)
for sx, s in ((1, "L"), (-1, "R")):
    C.ellipsoid_between(f"MAN_Arm_{s}", col, (0.19 * sx, 0.48, 0.12), (0.17 * sx, 0.02, 0.11), 0.042, MAT_MANNEQUIN, parent=man)
    C.ellipsoid_between(f"MAN_Leg_{s}", col, (0.065 * sx, -0.08, 0.11), (0.055 * sx, -0.74, 0.09), 0.058, MAT_MANNEQUIN, parent=man)

cloth_grp = C.empty("MAN_ClothGroup", col, loc=(0, 0, 0.0), parent=man)
sheet_base = C.box("Cloth_Base", col, (0, 0.0, -0.085), (0.56, 1.78, 0.012), MAT_CLOTH, parent=cloth_grp, bev=0.005)
C.drive(sheet_base, "location", 2, root, "explode", "-0.085 - 0.14 * var")

# Hinged flaps: flap world loc = (sx*0.47, 0, -0.072) so local offset from hinge (sx*0.26) is (+sx*0.21, 0, 0).
# R_y(+sx*2.18) or R_y(-sx*2.18): in Blender R_y(a)*(x,0,0) = (x*cos(a), 0, -x*sin(a)), so a = -sx*2.18 lifts +X/-X UP (+Z) and INWARD over chest!
for sx, s in ((1, "L"), (-1, "R")):
    hinge = C.empty(f"Cloth_Hinge_{s}", col, loc=(sx * 0.26, 0.0, 0.00), parent=cloth_grp)
    flap = C.box(f"Cloth_Flap_{s}", col, (sx * 0.47, 0.0, 0.00), (0.42, 1.72, 0.014), MAT_CLOTH, parent=hinge, bev=0.005)
    # wrap_open=1 -> rot_y = 0 (flat open); wrap_open=0 -> rot_y = -sx*2.22 (wraps over top of chest/legs!)
    C.drive(hinge, "rotation_euler", 1, root, "wrap_open", f"{-sx * 2.22} * (1.0 - var)")
    C.drive(hinge, "location", 2, root, "explode", f"0.00 + {0.32 + 0.06 * sx} * var - 0.072 * 0")

cap_head = C.prim("sphere", "Cloth_HeadCap", col, radius=0.135, location=(0, 0.72, 0.02), parent=cloth_grp)
cap_head.scale = (0.95, 1.35, 0.90)
C.apply_scale(cap_head)
C.assign(cap_head, MAT_CLOTH)
C.drive(cap_head, "location", 1, root, "explode", "0.72 + 0.24 * var")
C.drive(cap_head, "location", 2, root, "wrap_open", "0.02 - 5.0 * var")

cap_foot = C.prim("sphere", "Cloth_FootCap", col, radius=0.115, location=(0, -0.76, 0.0), parent=cloth_grp)
cap_foot.scale = (0.95, 1.35, 0.85)
C.apply_scale(cap_foot)
C.assign(cap_foot, MAT_CLOTH)
C.drive(cap_foot, "location", 1, root, "explode", "-0.76 - 0.24 * var")
C.drive(cap_foot, "location", 2, root, "wrap_open", "0.0 - 5.0 * var")

tie_specs = [
    ("Tie_Head", 0.82, 0.10, 0.10, 0.24),
    ("Tie_Neck", 0.55, 0.13, 0.11, 0.30),
    ("Tie_Chest", 0.26, 0.19, 0.14, 0.36),
    ("Tie_Knee", -0.36, 0.15, 0.12, 0.28),
    ("Tie_Ankle", -0.70, 0.12, 0.10, 0.22),
]
for nm, y, rx, rz, exp_z in tie_specs:
    t_anc = C.empty(f"{nm}_Anchor", col, loc=(0, y, 0.02), parent=cloth_grp)
    fc = t_anc.driver_add("location", 2)
    d = fc.driver; d.type = "SCRIPTED"
    v_ex = d.variables.new(); v_ex.name = "ex"; v_ex.type = "SINGLE_PROP"; v_ex.targets[0].id = root; v_ex.targets[0].data_path = '["explode"]'
    v_op = d.variables.new(); v_op.name = "op"; v_op.type = "SINGLE_PROP"; v_op.targets[0].id = root; v_op.targets[0].data_path = '["wrap_open"]'
    d.expression = f"0.02 + {exp_z} * ex - 0.11 * op"

    ring = C.prim("torus", nm, col, major_radius=1.0, minor_radius=0.011, major_segments=28, minor_segments=10,
                  location=(0, y, 0.02))
    ring.rotation_euler = (deg(90), 0, 0)
    ring.scale = (rx, rz, 1.0)
    C.apply_scale(ring)
    C.assign(ring, MAT_ROPE)
    C.keep_parent(ring, t_anc)
    for ax_i, expr in (
        (0, "1.0 + 0.9 * max(op, unt)"),
        (2, "max(0.12, 1.0 - 0.88 * max(op, unt))"),
    ):
        fc = ring.driver_add("scale", ax_i)
        d = fc.driver; d.type = "SCRIPTED"
        v1 = d.variables.new(); v1.name = "op"; v1.type = "SINGLE_PROP"; v1.targets[0].id = root; v1.targets[0].data_path = '["wrap_open"]'
        v2 = d.variables.new(); v2.name = "unt"; v2.type = "SINGLE_PROP"; v2.targets[0].id = root; v2.targets[0].data_path = '["untie"]'
        d.expression = expr

    knot = C.prim("sphere", f"{nm}_Knot", col, radius=0.018, location=(0, y, 0.02 + rz + 0.012))
    C.assign(knot, MAT_ROPE)
    C.keep_parent(knot, t_anc)
    C.drive(knot, "scale", 0, root, "untie", "max(0.01, 1.0 - var)")
    C.drive(knot, "scale", 1, root, "untie", "max(0.01, 1.0 - var)")
    C.drive(knot, "scale", 2, root, "untie", "max(0.01, 1.0 - var)")
    for sx in (-1, 1):
        tail = C.cylinder_between(f"{nm}_Tail_{'L' if sx > 0 else 'R'}", col,
                                  (0, y, 0.02 + rz + 0.012), (sx * 0.08, y, 0.02 + rz + 0.03),
                                  0.007, MAT_ROPE, parent=t_anc)
        C.drive(tail, "location", 2, root, "untie", "-0.12 * var")
        C.drive(tail, "location", 0, root, "untie", f"{sx * 0.14} * var")

C.empty("EMPTY_mannequin_chest", col, loc=(0, 0.22, 0.20), parent=root, size=0.18)
C.empty("EMPTY_mannequin_ties", col, loc=(0, 0.26, 0.24), parent=root, size=0.18)
C.empty("EMPTY_knot_untie", col, loc=(0, 0.26, 0.18), parent=root, size=0.16)
C.empty("EMPTY_comparison_mid", col, loc=(0, 0, 0.90), parent=root, size=0.20)
C.stats(col)

# 5) Folded Cloth Stack & Coiled Rope on Studio Stool (SHOT_18) — own clean collection!
col_fold = C.collection("PROP_FoldedStool")
fold_root = C.empty("FOLD_Root", col_fold, loc=(0, 0, 0.0), kind="CIRCLE", size=0.25)
C.cylinder_between("Stool_Seat", col_fold, (0, 0, 0.42), (0, 0, 0.46), 0.22, MAT_WOOD, parent=fold_root, verts=28)
for a in (45, 135, 225, 315):
    rad = deg(a)
    C.cylinder_between(f"Stool_Leg_{a}", col_fold, (0.14 * math.cos(rad), 0.14 * math.sin(rad), 0.42),
                       (0.20 * math.cos(rad), 0.20 * math.sin(rad), 0.0), 0.018, MAT_WOOD, parent=fold_root)
for li, z_off in enumerate((0.485, 0.518, 0.548)):
    C.box(f"Folded_Layer_{li}", col_fold, (-0.03, 0.01, z_off), (0.24 - li * 0.01, 0.28 - li * 0.01, 0.026),
          MAT_CLOTH, parent=fold_root, bev=0.010)
coil = C.prim("torus", "Coiled_Rope", col_fold, major_radius=0.055, minor_radius=0.010,
              location=(0.11, -0.09, 0.472), parent=fold_root)
C.assign(coil, MAT_ROPE)
C.empty("EMPTY_folded_cloth", col_fold, loc=(0.0, 0.0, 0.52), parent=fold_root, size=0.16)
C.stats(col_fold)

C.save(C.ASSETS / "ASSET_mannequin_cloth_rig.blend")
