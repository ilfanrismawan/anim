"""Build Phase 2 Master Set: SET_java_1929_diorama.blend
Stylized 1929 Java village, terraced rice paddies, sugarcane rows, open-sided sugar mill,
market stalls, port dock, and Java Island relief map.
Units: meters, Z-up, base platter bottom at Z = 0.0.
Controls on DIORAMA_Root:
  - gear_spin    (0.0..100.0, default 0.0) -> rotates sugar mill gear train (rad)
  - crisis_mood  (0.0..1.0, default 0.0)   -> 0=warm prosperity, 1=cold 1929 crisis dimming
  - coin_stream  (0.0..1.0, default 1.0)   -> visibility/scale of village coin stream
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
import tf_common as C

deg = C.deg


def build():
    C.reset(fps=60)
    root_coll = C.collection("SET_java_1929_diorama")
    root = C.empty("DIORAMA_Root", root_coll, (0, 0, 0), kind="ARROWS", size=0.4)
    C.prop(root, "gear_spin", 0.0, "Sugar mill gear rotation angle in radians", 0.0, 200.0)
    C.prop(root, "crisis_mood", 0.0, "0=warm pre-crisis, 1=cold 1929 depression", 0.0, 1.0)
    C.prop(root, "coin_stream", 1.0, "Village coin stream visibility scale", 0.0, 1.0)

    mat_ocean = C.principled("MAT_OceanBase", (0.04, 0.11, 0.19), rough=0.25)
    mat_java = C.principled("MAT_JavaLand", (0.20, 0.36, 0.16), rough=0.82)
    mat_paddy = C.principled("MAT_RicePaddyGreen", (0.28, 0.52, 0.18), rough=0.78)
    mat_cane = C.principled("MAT_Sugarcane", (0.34, 0.55, 0.22), rough=0.80)
    mat_volcano = C.principled("MAT_Volcano", (0.14, 0.18, 0.14), rough=0.88)
    mat_earth = C.principled("MAT_DirtPath", (0.34, 0.23, 0.13), rough=0.90)
    mat_brick = C.principled("MAT_MillBrick", (0.48, 0.19, 0.12), rough=0.78)
    mat_roof = C.principled("MAT_TerracottaRoof", (0.58, 0.23, 0.11), rough=0.72)
    mat_thatch = C.principled("MAT_ThatchRoof", (0.46, 0.35, 0.16), rough=0.88)
    mat_wood = C.principled("MAT_VillageWood", (0.28, 0.16, 0.08), rough=0.68)
    mat_gear = C.principled("MAT_MillIron", (0.24, 0.25, 0.28), rough=0.38, metal=0.85)
    mat_brass = C.principled("MAT_MillBrass", (0.82, 0.62, 0.22), rough=0.28, metal=0.92)
    mat_sack = C.principled("MAT_SugarSack", (0.72, 0.64, 0.46), rough=0.92)
    mat_water = C.principled("MAT_CanalWater", (0.12, 0.30, 0.38), rough=0.12)
    mat_coin = C.principled("MAT_StreamCoin", (0.92, 0.90, 0.96), rough=0.2, metal=0.92,
                            emit=(0.82, 0.88, 1.0), emit_strength=0.9)

    # 1. Ocean Platter & Java Island Relief Silhouette
    c_map = C.collection("MAP_Java_1929", root_coll)
    ocean = C.prim("cube", "MAP_OceanPlatter", c_map, parent=root, size=1.0, location=(0, 0, 0.02))
    ocean.scale = (2.4, 1.35, 0.04)
    C.bevel(ocean, 0.01, 2)
    C.assign(ocean, mat_ocean)

    # Stylized curved Java landmass blocks
    island_segments = [
        ("MAP_WestJava", (-0.68, 0.06, 0.055), (0.68, 0.42, 0.035), deg(-6)),
        ("MAP_CentralJava", (0.02, -0.02, 0.055), (0.76, 0.38, 0.035), deg(-4)),
        ("MAP_EastJava", (0.68, -0.08, 0.055), (0.66, 0.34, 0.035), deg(-8)),
    ]
    for nm, loc, sc, rz in island_segments:
        seg = C.prim("cube", nm, c_map, parent=root, size=1.0, location=loc, rotation=(0, 0, rz))
        seg.scale = sc
        C.bevel(seg, 0.06, 3)
        C.subsurf(seg, levels=1)
        C.assign(seg, mat_java)

    # Volcanic peaks along Java spine
    for ix, (vx, vy, rad, h) in enumerate([(-0.72, 0.08, 0.09, 0.11), (-0.15, 0.0, 0.11, 0.14), (0.58, -0.08, 0.10, 0.13)]):
        v = C.prim("cone", f"MAP_Volcano_{ix}", c_map, parent=root, vertices=16, radius1=rad, radius2=rad * 0.22,
                   depth=h, location=(vx, vy, 0.07 + h * 0.45))
        C.assign(v, mat_volcano)

    # Irrigation canal & main dirt road
    canal = C.prim("cube", "VILLAGE_Canal", c_map, parent=root, size=1.0, location=(0.05, -0.10, 0.072), rotation=(0, 0, deg(-6)))
    canal.scale = (1.15, 0.07, 0.008)
    C.assign(canal, mat_water)
    road = C.prim("cube", "VILLAGE_MainRoad", c_map, parent=root, size=1.0, location=(0.05, 0.02, 0.073), rotation=(0, 0, deg(-4)))
    road.scale = (1.35, 0.08, 0.006)
    C.assign(road, mat_earth)

    # 2. Terraced Rice Paddies & Sugarcane Fields
    c_farm = C.collection("VILLAGE_Fields_1929", root_coll)
    for tier in range(3):
        paddy = C.prim("cube", f"FARM_PaddyTier_{tier}", c_farm, parent=root, size=1.0,
                       location=(-0.55 + tier * 0.03, -0.04, 0.074 + tier * 0.014))
        paddy.scale = (0.42 - tier * 0.08, 0.22 - tier * 0.04, 0.014)
        C.assign(paddy, mat_paddy)

    # Sugarcane stalks near sugar mill
    for row in range(4):
        for col in range(6):
            cx = 0.06 + col * 0.055
            cy = 0.12 + row * 0.045
            stalk = C.prim("cyl", f"FARM_Cane_{row}_{col}", c_farm, parent=root, vertices=8,
                           radius=0.009, depth=0.085, location=(cx, cy, 0.115))
            C.assign(stalk, mat_cane)

    # 3. Open-Sided Colonial Sugar Mill (MILL_Sugar_1929) at X = 0.42, Y = 0.08
    c_mill = C.collection("MILL_Sugar_1929", root_coll)
    mill_root = C.empty("MILL_Root", c_mill, (0.42, 0.08, 0.073), parent=root, size=0.15)
    floor = C.prim("cube", "MILL_Floor", c_mill, parent=mill_root, size=1.0, location=(0.42, 0.08, 0.08))
    floor.scale = (0.34, 0.24, 0.016)
    C.assign(floor, mat_brick)
    # Corner pillars & pitched roof (open front/side so gears read cleanly in SHOT_08!)
    for sx in (-0.15, 0.15):
        for sy in (-0.10, 0.10):
            pil = C.prim("cube", f"MILL_Pillar_{sx:+.2f}_{sy:+.2f}", c_mill, parent=mill_root, size=1.0,
                         location=(0.42 + sx, 0.08 + sy, 0.195))
            pil.scale = (0.025, 0.025, 0.22)
            C.assign(pil, mat_brick)
    back_wall = C.prim("cube", "MILL_BackWall", c_mill, parent=mill_root, size=1.0, location=(0.42, 0.185, 0.195))
    back_wall.scale = (0.32, 0.02, 0.22)
    C.assign(back_wall, mat_brick)
    roof = C.prim("cone", "MILL_Roof", c_mill, parent=mill_root, vertices=4, radius1=0.26, radius2=0.02,
                  depth=0.10, location=(0.42, 0.08, 0.355), rotation=(0, 0, deg(45)))
    roof.scale = (1.25, 0.92, 1.0)
    C.assign(roof, mat_roof)
    chimney = C.prim("cyl", "MILL_Smokestack", c_mill, parent=mill_root, vertices=16, radius=0.026,
                     depth=0.38, location=(0.54, 0.15, 0.27))
    C.assign(chimney, mat_brick)

    # Visible Gear Train (driven by DIORAMA_Root["gear_spin"])
    for gx, gz, rad, spd, gmat in [
        (0.37, 0.165, 0.058, "var", mat_brass),
        (0.475, 0.165, 0.044, "-1.318 * var", mat_gear),
    ]:
        g_piv = C.empty(f"MILL_GearPivot_{gx:.2f}", c_mill, (gx, 0.04, gz), parent=mill_root, size=0.06)
        C.drive(g_piv, "rotation_euler", 1, root, "gear_spin", spd)
        hub = C.prim("cyl", f"MILL_GearHub_{gx:.2f}", c_mill, parent=g_piv, vertices=20,
                     radius=rad, depth=0.022, location=(gx, 0.04, gz), rotation=(deg(90), 0, 0))
        C.assign(hub, gmat)
        for t in range(10):
            ang = t * (2 * math.pi / 10)
            tx = gx + math.cos(ang) * (rad + 0.008)
            tz = gz + math.sin(ang) * (rad + 0.008)
            tooth = C.prim("cube", f"MILL_Tooth_{gx:.2f}_{t}", c_mill, parent=g_piv, size=1.0,
                           location=(tx, 0.04, tz), rotation=(0, -ang, 0))
            tooth.scale = (0.014, 0.020, 0.014)
            C.assign(tooth, gmat)

    # Stacked unsold sugar sacks in front of mill (key visual for SHOT_08 crisis!)
    for row_z, cnt, y_off in ((0.095, 4, -0.05), (0.122, 3, -0.048), (0.148, 2, -0.046)):
        for i in range(cnt):
            sack = C.prim("cube", f"MILL_SugarSack_{row_z:.3f}_{i}", c_mill, parent=mill_root, size=1.0,
                          location=(0.24 + i * 0.042 + (4 - cnt) * 0.02, y_off, row_z))
            sack.scale = (0.036, 0.052, 0.024)
            C.bevel(sack, 0.006, 2)
            C.assign(sack, mat_sack)

    # 4. Village Huts, Market Stalls & Port Dock
    c_vil = C.collection("VILLAGE_Market_1929", root_coll)
    for ix, (hx, hy) in enumerate([(-0.26, 0.09), (-0.14, 0.11), (-0.06, -0.05), (0.06, -0.06)]):
        hut = C.prim("cube", f"VILLAGE_Hut_{ix}", c_vil, parent=root, size=1.0, location=(hx, hy, 0.10))
        hut.scale = (0.085, 0.065, 0.055)
        C.assign(hut, mat_wood)
        hroof = C.prim("cone", f"VILLAGE_HutRoof_{ix}", c_vil, parent=root, vertices=4, radius1=0.072,
                       radius2=0.008, depth=0.05, location=(hx, hy, 0.15), rotation=(0, 0, deg(45)))
        C.assign(hroof, mat_thatch)

    # Port dock on east edge
    dock = C.prim("cube", "VILLAGE_PortDock", c_vil, parent=root, size=1.0, location=(0.86, -0.05, 0.06))
    dock.scale = (0.18, 0.09, 0.02)
    C.assign(dock, mat_wood)

    # Coin stream markers along market -> port route (SHOT_09)
    stream_root = C.empty("FX_CoinStream", c_vil, (0.0, 0.0, 0.085), parent=root, size=0.1)
    for ax in (0, 1, 2):
        C.drive(stream_root, "scale", ax, root, "coin_stream", "max(0.001, var)")
    for i in range(14):
        t = i / 13.0
        cx = -0.08 + t * 0.94
        cy = -0.04 + math.sin(t * math.pi) * 0.04
        c = C.prim("cyl", f"STREAM_Coin_{i:02d}", c_vil, parent=stream_root, vertices=16,
                   radius=0.015, depth=0.004, location=(cx, cy, 0.095))
        C.assign(c, mat_coin)

    # Named focal anchors matching shot_plan.json
    C.empty("EMPTY_diorama_village", root_coll, (0.0, 0.0, 0.12), parent=root, size=0.25)
    C.empty("EMPTY_sugar_mill_gears", root_coll, (0.42, 0.04, 0.165), parent=root, size=0.18)
    C.empty("EMPTY_coin_stream_lead", root_coll, (0.35, -0.02, 0.10), parent=root, size=0.18)

    bpy.context.scene.frame_set(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    C.stats(root_coll)
    C.save_blend(C.ASSETS / "SET_java_1929_diorama.blend")


if __name__ == "__main__":
    build()
