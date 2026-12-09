"""Build Phase 2/3 Mechanism Set: ASSET_trade_exploded_set.blend
1929 merchant trading house/warehouse with non-destructive exploded-layer control:
  - explode_factor (0.0..1.0, default 0.75) -> lifts roof and front wall to expose
    internal ledger desk, miniature trading ship, and under-floor coin channels.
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
    coll = C.collection("ASSET_trade_exploded_set")
    root = C.empty("TRADE_Root", coll, (0, 0, 0), kind="ARROWS", size=0.35)
    C.prop(root, "explode_factor", 0.0, "0=closed warehouse, 1=fully exploded layers", 0.0, 1.0)

    mat_floor = C.principled("MAT_TradeFloor", (0.22, 0.12, 0.06), rough=0.68)
    mat_wall = C.principled("MAT_TradeWall", (0.86, 0.82, 0.72), rough=0.78)
    mat_roof = C.principled("MAT_TradeRoof", (0.58, 0.22, 0.11), rough=0.72)
    mat_desk = C.principled("MAT_TradeDesk", (0.30, 0.16, 0.07), rough=0.55)
    mat_paper = C.principled("MAT_LedgerPaper", (0.92, 0.88, 0.76), rough=0.80)
    mat_gold = C.principled("MAT_TradeGold", (0.95, 0.75, 0.20), rough=0.22, metal=0.92)
    mat_channel = C.principled("MAT_TradeChannel", (0.25, 0.80, 1.0), rough=0.2,
                               emit=(0.25, 0.80, 1.0), emit_strength=1.8)
    mat_ship = C.principled("MAT_ShipWood", (0.35, 0.20, 0.10), rough=0.65)
    mat_sail = C.principled("MAT_ShipSail", (0.94, 0.92, 0.86), rough=0.85)

    # Base foundation + under-floor coin channel layer (Z = 0..0.12)
    plinth = C.prim("cube", "TRADE_BasePlinth", coll, parent=root, size=1.0, location=(0, 0, 0.04))
    plinth.scale = (1.3, 1.0, 0.08)
    C.assign(plinth, mat_floor)

    for ix, y_off in enumerate((-0.22, 0.0, 0.22)):
        ch = C.prim("cyl", f"TRADE_CoinChannel_{ix}", coll, parent=root, vertices=16, radius=0.016,
                    depth=1.15, location=(0, y_off, 0.09), rotation=(0, deg(90), 0))
        C.assign(ch, mat_channel)

    # Interior floor & working desk layer (rises slightly on explode)
    floor_piv = C.empty("TRADE_FloorLayer", coll, (0, 0, 0.12), parent=root, size=0.12)
    C.drive(floor_piv, "location", 2, root, "explode_factor", "0.12 + 0.18 * var")
    floor = C.prim("cube", "TRADE_WoodFloor", coll, parent=floor_piv, size=1.0, location=(0, 0, 0.13))
    floor.scale = (1.22, 0.92, 0.025)
    C.assign(floor, mat_floor)

    desk = C.prim("cube", "TRADE_Desk", coll, parent=floor_piv, size=1.0, location=(0, 0.02, 0.28))
    desk.scale = (0.62, 0.34, 0.26)
    C.bevel(desk, 0.008, 2)
    C.assign(desk, mat_desk)

    # Open ledger book on desk
    for sx, ang in ((-0.085, deg(-8)), (0.085, deg(8))):
        page = C.prim("cube", f"TRADE_LedgerPage_{sx:+.2f}", coll, parent=floor_piv, size=1.0,
                      location=(-0.12 + sx, -0.02, 0.422), rotation=(0, ang, 0))
        page.scale = (0.16, 0.22, 0.015)
        C.assign(page, mat_paper)

    # Miniature trading ship & coin stacks on right side of desk
    hull = C.prim("cube", "TRADE_MiniShipHull", coll, parent=floor_piv, size=1.0, location=(0.18, 0.0, 0.435))
    hull.scale = (0.16, 0.055, 0.035)
    C.bevel(hull, 0.01, 2)
    C.assign(hull, mat_ship)
    mast = C.prim("cyl", "TRADE_MiniShipMast", coll, parent=floor_piv, vertices=10, radius=0.006,
                  depth=0.14, location=(0.18, 0.0, 0.51))
    C.assign(mast, mat_ship)
    sail = C.prim("cube", "TRADE_MiniShipSail", coll, parent=floor_piv, size=1.0, location=(0.18, 0.0, 0.52))
    sail.scale = (0.008, 0.09, 0.08)
    C.assign(sail, mat_sail)
    for i in range(6):
        c = C.prim("cyl", f"TRADE_DeskCoin_{i}", coll, parent=floor_piv, vertices=18, radius=0.022,
                   depth=0.006, location=(0.06, -0.08, 0.413 + i * 0.006))
        C.assign(c, mat_gold)

    # Walls layer (splits outward cleanly)
    walls_piv = C.empty("TRADE_WallsLayer", coll, (0, 0, 0.14), parent=root, size=0.12)
    C.drive(walls_piv, "location", 2, root, "explode_factor", "0.14 + 0.32 * var")
    for nm, loc, sc in [
        ("TRADE_WallBack", (0, 0.43, 0.42), (1.22, 0.04, 0.54)),
        ("TRADE_WallLeft", (-0.59, 0, 0.42), (0.04, 0.90, 0.54)),
        ("TRADE_WallRight", (0.59, 0, 0.42), (0.04, 0.90, 0.54)),
    ]:
        w = C.prim("cube", nm, coll, parent=walls_piv, size=1.0, location=loc)
        w.scale = sc
        C.assign(w, mat_wall)

    front_piv = C.empty("TRADE_FrontWallLayer", coll, (0, -0.43, 0.14), parent=walls_piv, size=0.1)
    C.drive(front_piv, "location", 1, root, "explode_factor", "-0.43 - 0.90 * var")
    fw = C.prim("cube", "TRADE_WallFront", coll, parent=front_piv, size=1.0, location=(0, -0.43, 0.42))
    fw.scale = (1.22, 0.04, 0.54)
    C.assign(fw, mat_wall)

    # Roof layer (rises high to give clean exploded_flight corridor!)
    roof_piv = C.empty("TRADE_RoofLayer", coll, (0, 0, 0.70), parent=root, size=0.12)
    C.drive(roof_piv, "location", 2, root, "explode_factor", "0.70 + 1.35 * var")
    roof = C.prim("cone", "TRADE_Roof", coll, parent=roof_piv, vertices=4, radius1=0.98, radius2=0.05,
                  depth=0.42, location=(0, 0, 0.90), rotation=(0, 0, deg(45)))
    roof.scale = (1.18, 0.95, 1.0)
    C.assign(roof, mat_roof)

    C.empty("EMPTY_trade_ledger", coll, (0.0, 0.0, 0.45), parent=floor_piv, size=0.18)
    root["explode_factor"] = 0.75
    bpy.context.scene.frame_set(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    C.stats(coll)
    C.save_blend(C.ASSETS / "ASSET_trade_exploded_set.blend")


if __name__ == "__main__":
    build()
