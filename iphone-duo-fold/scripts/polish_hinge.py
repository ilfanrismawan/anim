"""blender -b --python polish_hinge.py -- <project> : assets/hinge_concept.blend -> assets/hinge_concept_v2.blend
Names, pivots, drivers untouched. Teeth are reshaped in place (tapered) so the pairs read as interlocking; right gears get a second
metal tone; screws, grooves and support ribs are added as children of existing parts. Conceptual illustration only."""
import math
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "iphone-crash-detection" / "scripts"))
from asset_lib import box, cylinder  # noqa: E402
from polish_mats import new_mat, surface  # noqa: E402

P = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
bpy.ops.wm.open_mainfile(filepath=str(P / "assets" / "hinge_concept.blend"))
coll = bpy.data.collections["ASSET_Hinge"]
root = bpy.data.objects["HINGE_Root"]
M, O = bpy.data.materials, bpy.data.objects

# ---- materials (names kept; Emission Strength drivers on the magnets untouched)
surface(M["HINGE_Mat_TitaniumCover"], color=(0.72, 0.68, 0.60), color_var=0.10, rough=0.42, rough_var=0.12, scale=60, aniso=(0.04, 1, 1), bump=0.6, bump_dist=0.01, metallic=0.9)
surface(M["HINGE_Mat_Plate"], color=(0.20, 0.24, 0.32), color_var=0.08, rough=0.42, rough_var=0.12, scale=45, aniso=(1, 0.05, 1), bump=0.4, bump_dist=0.006, metallic=0.7)
surface(M["HINGE_Mat_Gear"], color=(0.95, 0.72, 0.26), color_var=0.06, rough=0.28, rough_var=0.08, scale=60, bump=0.15, bump_dist=0.004, metallic=0.9)
gear_b = new_mat("HINGE_Mat_GearB", (0.80, 0.84, 0.90), 0.9, 0.28)  # second tone so the two meshing gears are distinguishable
surface(gear_b, color=(0.80, 0.84, 0.90), color_var=0.05, rough=0.28, rough_var=0.08, scale=60, bump=0.15, bump_dist=0.004, metallic=0.9)
surface(M["HINGE_Mat_Axle"], color=(0.85, 0.86, 0.88), rough=0.2, rough_var=0.06, scale=80, aniso=(0.03, 1, 1), bump=0.2, bump_dist=0.003, metallic=0.95)
surface(M["HINGE_Mat_Support"], color=(0.07, 0.38, 0.58), color_var=0.06, rough=0.38, rough_var=0.1, scale=50, bump=0.25, bump_dist=0.004, metallic=0.6)
m_dark = new_mat("HINGE_Mat_Groove", (0.02, 0.025, 0.035), 0.3, 0.5)
m_screw = new_mat("HINGE_Mat_Screw", (0.78, 0.78, 0.80), 1.0, 0.3)
m_rib = new_mat("HINGE_Mat_SupportRib", (0.55, 0.88, 1.0), 0.4, 0.3)

for nm, col in (("HINGE_Mat_MagnetN", (0.50, 0.06, 0.05)), ("HINGE_Mat_MagnetS", (0.06, 0.16, 0.55))):  # deeper poles; emission still driven by magnet_glow
    M[nm].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*col, 1)
    M[nm].node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.3
# ---- gears: taper every tooth (wide root, narrow tip), bevel it, and colour the right-hand gear differently
for o in list(O):
    if o.name.startswith("HINGE_Tooth_"):
        for v in o.data.vertices:
            v.co.z *= 1.45 if v.co.x < 0 else 0.55  # local x is radial, z is the tooth width
        o.data.update()
        md = o.modifiers.new("Bevel", "BEVEL")
        md.width, md.segments = 0.004, 1
        for p in o.data.polygons:
            p.use_smooth = False
        if "_R" in o.name:
            o.data.materials[0] = gear_b
    elif o.name.startswith("HINGE_Gear_R"):
        o.data.materials[0] = gear_b

# ---- screws, grooves (inlays) on the plates; ribs on the centre support
for sx, side in ((-1, "L"), (1, "R")):
    piv = O[f"HINGE_Pivot_{side}"]
    plate = O[f"HINGE_Plate_{side}"]
    n = 0
    for y in (-0.62, -0.21, 0.21, 0.62):
        n += 1
        # countersunk: head sits flush with the plate top (z 0.03) so the surface under the display stays flat
        h = cylinder(f"HINGE_Screw_{side}{n}", 0.05, 0.006, (sx * 0.72, y, 0.0300), coll, m_screw, piv, segments=20)
        md = h.modifiers.new("Bevel", "BEVEL")
        md.width, md.segments = 0.002, 1
        box(f"HINGE_ScrewSlot_{side}{n}", (0.075, 0.012, 0.002), (sx * 0.72, y, 0.0335), coll, m_dark, piv).rotation_euler = (0, 0, math.radians(35 + 40 * n))
    for k, x in enumerate((0.45, 0.98)):
        box(f"HINGE_Groove_{side}{k + 1}", (0.016, 2.05, 0.002), (sx * x, 0, 0.0305), coll, m_dark, piv)
sup = O["HINGE_CentreSupport"]
for i, y in enumerate((-0.9, -0.45, 0.0, 0.45, 0.9)):  # inlaid ribs, flush with the support top (local z 0.02)
    box(f"HINGE_SupportRib_{i + 1}", (0.24, 0.035, 0.004), (0, y, 0.0195), coll, m_rib, sup)

# ---- keep the area under the display flat: gears turn about the pivot axes (same axes, same drivers) but sit at the
# hinge ends, outside the display span (plates end at y = +-1.2). The cover, caps and axles are lengthened to house them.
# Pivots, plates, magnets and the centre support are untouched, so every control test keeps its value.
GEAR_Y = {1: -1.28, 2: -1.38, 3: 1.28}   # end slots; two pairs at the -Y end, one at +Y (room for three slots only)
for side in "LR":
    for k, y in GEAR_Y.items():
        g = O[f"HINGE_Gear_{side}{k}"]
        g.location.y = y
        g.scale.y = 0.5          # 0.16 -> 0.08 thick; teeth are children and follow
    a = O[f"HINGE_Axle_{side}"]
    a.scale = (0.8, 1.2, 0.8)    # axle radius 0.035 -> 0.028 (below the plate top), length 2.4 -> 2.88 to reach the end gears
cover = O["HINGE_Cover"]
cover.scale.y = 3.0 / 2.6        # cover 2.6 -> 3.0 long (y +-1.5)
for nm, sy in (("HINGE_CoverCap_S", -1), ("HINGE_CoverCap_N", 1)):
    O[nm].location.y = sy * 1.52

bpy.ops.wm.save_as_mainfile(filepath=str(P / "assets" / "hinge_concept_v2.blend"), check_existing=False)
print("SAVED hinge v2")
