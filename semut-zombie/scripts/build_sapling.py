"""PROP_sapling: understory sapling (~38 cm) with geometric veins on leaf undersides.
LEAF_target's underside midrib bite point sits ~25 cm above the soil (claim c03: 25 +/- 3 cm).
ATT_bite_vein = where the mandibles close on the midrib (abaxial). ATT_stem_base = soil contact.
1 BU = 1 cm. Run: blender -b -P scripts/build_sapling.py
"""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
from mathutils import Matrix, Vector
from sz_common import *  # noqa
from sz_plants import leaf_material, vein_material, make_leaf, _tube

sc = reset()
root = collection("PROP_sapling")
att = collection("PROP_sapling_attach", root)

M_LEAF = leaf_material("MAT_sapling_leaf")
M_LEAF_OLD = leaf_material("MAT_sapling_leaf_old", top=(0.04, 0.12, 0.025), under=(0.13, 0.2, 0.07), dry=0.15)
M_VEIN = vein_material("MAT_sapling_vein", (0.24, 0.33, 0.12))
M_STEM = principled("MAT_sapling_stem", (0.12, 0.1, 0.05), rough=0.7)

H = 38.0
def stem_pt(z):
    return Vector((0.8 * math.sin(z / H * 2.2), 0.5 * math.sin(z / H * 3.1 + 1.0), z))

stem = _tube("sapling_stem", root, [stem_pt(H * k / 40) for k in range(41)], 0.32, 0.07, M_STEM, None)
stem.data.bevel_resolution = 4

# (height on stem, azimuth deg, length, width, droop, material, name)
LEAVES = [
    (9.0, 20, 9.0, 3.6, 1.6, M_LEAF_OLD, "leaf_01"),
    (15.0, 160, 10.0, 4.0, 1.8, M_LEAF_OLD, "leaf_02"),
    (18.8, 285, 10.5, 4.2, 1.6, M_LEAF, "leaf_03"),
    (24.1, 70, 11.0, 4.6, 1.7, M_LEAF, "LEAF_target"),
    (31.0, 210, 9.5, 3.8, 1.4, M_LEAF, "leaf_05"),
    (35.0, 330, 7.5, 3.0, 1.0, M_LEAF, "leaf_06"),
    (37.6, 120, 5.0, 2.0, 0.5, M_LEAF, "leaf_07_bud"),
]
target_mw = target_def = None
for z, az, ln, wd, dr, mat, nm in LEAVES:
    blade, deform = make_leaf(nm, root, length=ln, width=wd, droop=dr, cup=0.4, mat=mat, vmat=M_VEIN)
    base = stem_pt(z)
    a = math.radians(az)
    petiole_len = 1.2
    pdir = Vector((math.cos(a), math.sin(a), 0.35)).normalized()
    p_end = base + pdir * petiole_len
    _tube(f"{nm}_petiole", root, [base.lerp(p_end, k / 6) for k in range(7)], 0.1, 0.07, M_STEM, None)
    # leaf +Y must point along azimuth; small upward pitch at the petiole
    mw = Matrix.Translation(p_end) @ Matrix.Rotation(a - math.pi / 2, 4, "Z") @ Matrix.Rotation(math.radians(12), 4, "X")
    blade.matrix_world = mw
    if nm == "LEAF_target":
        target_mw, target_def, target_len = mw, deform, ln

bpy.context.view_layer.update()
bite_local = target_def(0, target_len * 0.45, -0.03 / 2 - 0.02 - 0.11)  # bottom surface of the midrib tube
bite = target_mw @ bite_local
e = empty("ATT_bite_vein", att, bite, kind="SPHERE", size=0.15)
e.parent = bpy.data.objects["LEAF_target"]; e.matrix_parent_inverse = bpy.data.objects["LEAF_target"].matrix_world.inverted()
empty("ATT_stem_base", att, (0, 0, 0), size=1.0)
root_e = empty("PROP_sapling_root", root, (0, 0, 0), kind="ARROWS", size=3)
for o in list(root.objects) + list(att.objects):
    if o is not root_e and o.parent is None:
        o.parent = root_e
root_e["bite_height_cm"] = round(bite.z, 2)
root_e["asset_scale"] = "1 BU = 1 cm nyata"
print(f"BITE HEIGHT {bite.z:.2f} BU (target 25 +/- 3)")
stats(root)
save(pathlib.Path(__file__).resolve().parents[1] / "assets" / "PROP_sapling.blend")
