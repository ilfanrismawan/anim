"""Build SET_folklore_wedon_stage.blend (meters, Z up, Eevee Blender 5.2.3).
Traditional old Javanese pendopo courtyard lit by warm amber oil lamps (lampu teplok)
for SHOT_10 (portal_matchcut) & SHOT_11 (wedon floating gently above grass).
"""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
import pc_common as C
import pc_mats as M

deg = math.radians
C.reset()
sc = bpy.context.scene

col = C.collection("SET_folklore_wedon_stage")
root = C.empty("WEDSET_Root", col, kind="CUBE", size=0.4)
C.prop(root, "amber_warmth", 1.0, "Warm oil-lamp intensity multiplier", 0.2, 2.5)

MAT_EARTH = M.earth_soil("MAT_Wed_Earth", (0.20, 0.14, 0.09), rough=0.95)
MAT_TEAK = M.wood_grain("MAT_Wed_Teak", (0.25, 0.14, 0.07), rough=0.6)
MAT_BAMBOO_WALL = M.wood_grain("MAT_Wed_Gedek", (0.38, 0.28, 0.16), rough=0.82, scale=22.0)
MAT_GRASS = M.principled("MAT_Wed_Grass", (0.10, 0.11, 0.04), rough=0.9)
MAT_STONE = M.principled("MAT_Wed_Stone", (0.32, 0.28, 0.23), rough=0.88)
MAT_OIL_FLAME = M.principled("MAT_Wed_OilFlame", (1.0, 0.65, 0.22), emit=(1.0, 0.58, 0.16), emit_strength=12.0)
MAT_LAMP_GLASS = M.principled("MAT_Wed_LampGlass", (0.95, 0.80, 0.55), rough=0.2, alpha=0.35, blended=True)

# Packed earth courtyard + stone edge
C.box("WED_Courtyard", col, (0, 2.5, -0.05), (16.0, 18.0, 0.10), MAT_EARTH, parent=root)
C.box("WED_PendopoPlatform", col, (-2.6, 3.8, 0.12), (4.0, 5.2, 0.24), MAT_STONE, parent=root, bev=0.02)

# Pendopo wooden pillars & bamboo wall (gedek) in background
for px in (-4.2, -1.0):
    for py in (1.5, 5.8):
        C.box(f"WED_Pillar_{px}_{py}", col, (px, py, 1.45), (0.18, 0.18, 2.7), MAT_TEAK, parent=root, bev=0.015)
C.box("WED_PendopoRoof", col, (-2.6, 3.65, 3.0), (4.6, 5.8, 0.18), MAT_TEAK, parent=root)
C.box("WED_GedekWall", col, (1.8, 6.5, 1.1), (6.5, 0.12, 2.2), MAT_BAMBOO_WALL, parent=root)

# Hanging oil lamps (lampu teplok)
for idx, loc in enumerate(((-1.05, 1.55, 2.05), (1.35, 5.8, 1.55))):
    lx, ly, lz = loc
    C.cylinder_between(f"WED_LampCord_{idx}", col, (lx, ly, lz + 0.18), (lx, ly, lz + 0.85), 0.008, MAT_TEAK, parent=root)
    C.cylinder_between(f"WED_LampBase_{idx}", col, (lx, ly, lz - 0.08), (lx, ly, lz - 0.02), 0.07, MAT_TEAK, parent=root)
    fl = C.prim("sphere", f"WED_LampFlame_{idx}", col, radius=0.032, location=(lx, ly, lz + 0.02), parent=root)
    C.assign(fl, MAT_OIL_FLAME)
    gl = C.prim("sphere", f"WED_LampGlass_{idx}", col, radius=0.075, location=(lx, ly, lz + 0.03), parent=root)
    gl.scale = (0.85, 0.85, 1.35)
    C.apply_scale(gl)
    C.assign(gl, MAT_LAMP_GLASS)

    ld = bpy.data.lights.new(f"LIGHT_Teplok_{idx}", type="POINT")
    ld.color = (1.0, 0.62, 0.25)
    ld.energy = 150.0
    ld.shadow_soft_size = 0.20
    lo = bpy.data.objects.new(f"LIGHT_Teplok_{idx}", ld)
    col.objects.link(lo)
    lo.location = (lx, ly, lz)
    C.keep_parent(lo, root)
    fc = ld.driver_add("energy")
    d = fc.driver; d.type = "SCRIPTED"
    v = d.variables.new(); v.name = "aw"; v.type = "SINGLE_PROP"; v.targets[0].id = root; v.targets[0].data_path = '["amber_warmth"]'
    d.expression = "150.0 * aw"

# Stylized grass tufts so the wedon floating gap is super readable in SHOT_11
rng = random.Random(108)
for gi in range(42):
    gx = rng.uniform(-1.5, 3.0)
    gy = rng.uniform(-0.8, 5.5)
    g = C.prim("cone", f"WED_Grass_{gi}", col, vertices=5, radius1=0.11, radius2=0.01,
               depth=rng.uniform(0.14, 0.24), location=(gx, gy, 0.09), parent=root)
    g.rotation_euler = (rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), rng.uniform(0, 6.28))
    C.assign(g, MAT_GRASS)

# Warm folklore night world + cool moon fill for silhouette separation
w = bpy.data.worlds.new("WORLD_FolkloreWedon")
sc.world = w
w.use_nodes = True
bg = w.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.045, 0.028, 0.015, 1.0)
bg.inputs["Strength"].default_value = 0.65

ld_rim = bpy.data.lights.new("LIGHT_FolkloreRim", type="SUN")
ld_rim.color = (0.95, 0.78, 0.55)
ld_rim.energy = 1.1
l_rim = bpy.data.objects.new("LIGHT_FolkloreRim", ld_rim)
col.objects.link(l_rim)
l_rim.rotation_euler = (deg(62), 0, deg(145))
C.keep_parent(l_rim, root)

C.empty("ANCHOR_WedonStart", col, loc=(0.0, 2.2, 0.0), parent=root, size=0.22)
C.empty("ANCHOR_WedonEnd", col, loc=(1.1, 2.4, 0.0), parent=root, size=0.22)
C.stats(col)

C.save(C.ASSETS / "SET_folklore_wedon_stage.blend")

