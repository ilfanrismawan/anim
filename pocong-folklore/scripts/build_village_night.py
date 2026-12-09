"""Build SET_indonesia_village_night.blend (meters, Z up, Eevee Blender 5.2.3).
Rural Indonesian village path at night for SHOT_01..SHOT_05 and SHOT_19 (peaceful moonlit ending).
Zero FONT/text objects. Zero external image textures.
Controls on VIL_Root: moon_strength (0..3), porch_warmth (0..2), peaceful_bright (0..1).
"""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
import pc_common as C
import pc_mats as M

deg = math.radians
C.reset()
sc = bpy.context.scene

col = C.collection("SET_indonesia_village_night")
root = C.empty("VIL_Root", col, kind="CUBE", size=0.4)
C.prop(root, "moon_strength", 1.0, "Moonlight intensity multiplier", 0.0, 3.0)
C.prop(root, "porch_warmth", 1.0, "Warm village porch lamp multiplier", 0.0, 2.5)
C.prop(root, "peaceful_bright", 0.0, "Extra warm moon/fill clarity for SHOT_19 ending (0..1)", 0.0, 1.0)

# Materials
MAT_GROUND = M.earth_soil("MAT_Vil_Ground", (0.14, 0.12, 0.09), rough=0.96)
MAT_PATH = M.earth_soil("MAT_Vil_Path", (0.22, 0.19, 0.15), rough=0.92)
MAT_GRASS = M.principled("MAT_Vil_Grass", (0.06, 0.11, 0.05), rough=0.9)
MAT_WOOD = M.wood_grain("MAT_Vil_Wood", (0.24, 0.16, 0.10), rough=0.75)
MAT_BAMBOO = M.wood_grain("MAT_Vil_Bamboo", (0.42, 0.34, 0.20), rough=0.65, scale=15.0)
MAT_PLASTER = M.principled("MAT_Vil_Plaster", (0.72, 0.68, 0.60), rough=0.88)
MAT_ROOF = M.wood_grain("MAT_Vil_RoofTile", (0.28, 0.11, 0.08), rough=0.72, scale=12.0)
MAT_BARK = M.wood_grain("MAT_Vil_Bark", (0.16, 0.11, 0.08), rough=0.9, scale=18.0)
MAT_LEAF = M.principled("MAT_Vil_Leaf", (0.05, 0.12, 0.06), rough=0.85)
MAT_BLOSSOM = M.principled("MAT_Vil_Blossom", (0.90, 0.88, 0.78), rough=0.6)
MAT_LAMP_GLOW = M.principled("MAT_Vil_LampGlow", (1.0, 0.76, 0.42), emit=(1.0, 0.72, 0.35), emit_strength=6.0)
MAT_MOON = M.principled("MAT_Vil_MoonDisc", (0.9, 0.94, 1.0), emit=(0.82, 0.89, 1.0), emit_strength=4.5)

# Ground & village dirt/stone lane along Y
C.box("VIL_Ground", col, (0, 5.0, -0.05), (28.0, 34.0, 0.10), MAT_GROUND, parent=root)
C.box("VIL_Path", col, (0.0, 5.0, 0.005), (2.2, 32.0, 0.02), MAT_PATH, parent=root, bev=0.008)

# Stepping stones along path
rng = random.Random(42)
for i in range(28):
    y = -4.0 + i * 0.75
    x = rng.uniform(-0.55, 0.55)
    s = C.box(f"VIL_Stone_{i}", col, (x, y, 0.015), (rng.uniform(0.28, 0.45), rng.uniform(0.24, 0.38), 0.022),
              MAT_PLASTER, parent=root, bev=0.008)
    s.rotation_euler.z = rng.uniform(-0.3, 0.3)

# Low bamboo/wood fence on left side (-X) where observer kid peeks from (SHOT_02/03)
fence_x = -1.35
for i in range(11):
    y = -3.0 + i * 1.4
    C.cylinder_between(f"VIL_FencePost_{i}", col, (fence_x, y, 0.0), (fence_x, y, 0.92), 0.045, MAT_WOOD, parent=root)
for rail_z in (0.38, 0.76):
    C.cylinder_between(f"VIL_FenceRail_{rail_z}", col, (fence_x, -3.2, rail_z), (fence_x, 11.2, rail_z),
                       0.028, MAT_BAMBOO, parent=root)

# Traditional Indonesian village house on right side (+X) with warm porch lantern
hx, hy = 3.2, 3.2
C.box("VIL_HouseWall", col, (hx, hy, 1.3), (3.4, 4.6, 2.6), MAT_PLASTER, parent=root)
C.box("VIL_HouseBase", col, (hx - 0.3, hy, 0.12), (4.2, 5.0, 0.24), MAT_GROUND, parent=root)
# Porch overhang & pillars
for py in (hy - 1.9, hy + 1.9):
    C.cylinder_between(f"VIL_PorchPost_{py:.1f}", col, (hx - 2.15, py, 0.24), (hx - 2.15, py, 2.35), 0.06, MAT_WOOD, parent=root)
roof_l = C.box("VIL_HouseRoof_L", col, (hx - 0.85, hy, 3.1), (2.7, 5.2, 0.12), MAT_ROOF, parent=root)
roof_l.rotation_euler.y = deg(-26)
roof_r = C.box("VIL_HouseRoof_R", col, (hx + 0.95, hy, 3.1), (2.4, 5.2, 0.12), MAT_ROOF, parent=root)
roof_r.rotation_euler.y = deg(26)
# Door & warm window
C.box("VIL_HouseDoor", col, (hx - 1.71, hy - 0.6, 1.15), (0.06, 0.85, 1.9), MAT_WOOD, parent=root)
C.box("VIL_HouseWindow", col, (hx - 1.71, hy + 0.95, 1.45), (0.06, 0.95, 0.9), MAT_LAMP_GLOW, parent=root)
# Porch lantern hanging from beam
lantern = C.prim("sphere", "VIL_PorchLantern", col, radius=0.11, location=(hx - 2.05, hy - 0.6, 2.05), parent=root)
C.assign(lantern, MAT_LAMP_GLOW)


def add_kamboja_tree(name, base_xy, scale=1.0):
    bx, by = base_xy
    t_anc = C.empty(name, col, loc=(bx, by, 0.0), parent=root)
    # Curved trunk + 3 twisted branches (classic kamboja silhouette)
    C.cylinder_between(f"{name}_Trunk", col, (0, 0, 0), (0.12 * scale, -0.05 * scale, 1.7 * scale),
                       0.14 * scale, MAT_BARK, parent=t_anc)
    branches = [
        ((0.12, -0.05, 1.65), (-0.75, 0.35, 2.75), 0.085),
        ((0.10, -0.04, 1.65), (0.85, 0.15, 2.85), 0.080),
        ((0.12, -0.05, 1.68), (0.05, -0.70, 2.95), 0.075),
    ]
    for bi, (p0, p1, r) in enumerate(branches):
        C.cylinder_between(f"{name}_Br{bi}", col, tuple(c * scale for c in p0), tuple(c * scale for c in p1),
                           r * scale, MAT_BARK, parent=t_anc)
        # Canopy cluster + tiny pale blossoms
        cx, cy, cz = (c * scale for c in p1)
        for ci, off in enumerate(((0, 0, 0.25), (0.38, 0.2, 0.1), (-0.35, -0.2, 0.15))):
            leaf = C.prim("ico", f"{name}_Leaf_{bi}_{ci}", col, subdivisions=2, radius=0.62 * scale,
                          location=(cx + off[0] * scale, cy + off[1] * scale, cz + off[2] * scale), parent=t_anc)
            leaf.scale = (1.15, 1.15, 0.68)
            C.apply_scale(leaf)
            C.assign(leaf, MAT_LEAF)
        bl = C.prim("sphere", f"{name}_Blossom_{bi}", col, radius=0.06 * scale,
                    location=(cx, cy - 0.35 * scale, cz + 0.12 * scale), parent=t_anc)
        C.assign(bl, MAT_BLOSSOM)
    return t_anc


add_kamboja_tree("VIL_Kamboja_L1", (-3.5, 5.5), 1.05)
add_kamboja_tree("VIL_Kamboja_L2", (-3.1, 10.5), 1.25)
add_kamboja_tree("VIL_Kamboja_R1", (2.8, 9.2), 1.1)

# Stylized grass tufts along path edges
for gi in range(36):
    side = -1 if gi % 2 == 0 else 1
    gx = side * rng.uniform(1.1, 2.8)
    gy = rng.uniform(-3.0, 13.0)
    g = C.prim("cone", f"VIL_Grass_{gi}", col, vertices=5, radius1=0.14, radius2=0.01,
               depth=rng.uniform(0.28, 0.45), location=(gx, gy, 0.16), parent=root)
    g.rotation_euler = (rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), rng.uniform(0, 6.28))
    C.assign(g, MAT_GRASS)

# Moon disc high in sky
moon_disc = C.prim("sphere", "VIL_MoonDisc", col, radius=0.8, location=(-4.5, 22.0, 10.5), parent=root)
C.assign(moon_disc, MAT_MOON)

# World Sky (Deep calm tropical night)
w = bpy.data.worlds.new("WORLD_VillageNight")
sc.world = w
w.use_nodes = True
bg = w.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.014, 0.022, 0.045, 1.0)
bg.inputs["Strength"].default_value = 0.7

# Lights driven by VIL_Root controls
ld_moon = bpy.data.lights.new("LIGHT_Moon", type="SUN")
ld_moon.color = (0.68, 0.80, 1.0)
ld_moon.energy = 2.2
ld_moon.angle = deg(3.5)
l_moon = bpy.data.objects.new("LIGHT_Moon", ld_moon)
col.objects.link(l_moon)
l_moon.rotation_euler = (deg(58), deg(18), deg(-140))
C.keep_parent(l_moon, root)

fc = ld_moon.driver_add("energy")
d = fc.driver; d.type = "SCRIPTED"
v1 = d.variables.new(); v1.name = "ms"; v1.type = "SINGLE_PROP"; v1.targets[0].id = root; v1.targets[0].data_path = '["moon_strength"]'
v2 = d.variables.new(); v2.name = "pb"; v2.type = "SINGLE_PROP"; v2.targets[0].id = root; v2.targets[0].data_path = '["peaceful_bright"]'
d.expression = "2.2 * ms + 1.8 * pb"

ld_porch = bpy.data.lights.new("LIGHT_PorchWarm", type="POINT")
ld_porch.color = (1.0, 0.74, 0.40)
ld_porch.energy = 85.0
ld_porch.shadow_soft_size = 0.25
l_porch = bpy.data.objects.new("LIGHT_PorchWarm", ld_porch)
col.objects.link(l_porch)
l_porch.location = (hx - 2.05, hy - 0.6, 1.98)
C.keep_parent(l_porch, root)

fc = ld_porch.driver_add("energy")
d = fc.driver; d.type = "SCRIPTED"
v1 = d.variables.new(); v1.name = "pw"; v1.type = "SINGLE_PROP"; v1.targets[0].id = root; v1.targets[0].data_path = '["porch_warmth"]'
v2 = d.variables.new(); v2.name = "pb"; v2.type = "SINGLE_PROP"; v2.targets[0].id = root; v2.targets[0].data_path = '["peaceful_bright"]'
d.expression = "85.0 * pw + 90.0 * pb"

# Rim/fill light for observer kid & village readability
ld_fill = bpy.data.lights.new("LIGHT_NightRim", type="AREA")
ld_fill.color = (0.55, 0.72, 1.0)
ld_fill.energy = 35.0
ld_fill.size = 4.0
l_fill = bpy.data.objects.new("LIGHT_NightRim", ld_fill)
col.objects.link(l_fill)
l_fill.location = (-3.5, 4.0, 3.2)
l_fill.rotation_euler = (deg(65), 0, deg(-45))
C.keep_parent(l_fill, root)

# Named Anchors
C.empty("EMPTY_village_road_end", col, loc=(0.0, 6.0, 0.9), parent=root, size=0.25)
C.empty("ANCHOR_ObserverSpot", col, loc=(-1.05, -1.2, 0.0), parent=root, size=0.20)
C.empty("ANCHOR_PocongSpot", col, loc=(0.0, 4.2, 0.0), parent=root, size=0.20)
C.stats(col)

C.save(C.ASSETS / "SET_indonesia_village_night.blend")

