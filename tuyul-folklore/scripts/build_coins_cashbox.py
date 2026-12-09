"""Build Phase 2/3 Hero Props: ASSET_coins_and_cashbox.blend
Contains modular props sharing clean metric scale (1 BU = 1m):
  - PROP_Cashbox_Modern (lid_open 0..1)
  - PROP_Coin_1929 (silver colonial guilder-style coin with 3D raised '1929' relief, no 2D overlay)
  - PROP_MerchantChest_Xray (xray_alpha 0..1 cutaway front panel, coin_fill 0..1)
  - PROP_VillageScale (tilt_angle -0.4..0.4 rad, rice vs coins contrast)
  - PROP_SchematicBoard (for orthographic comparison SHOT_13 & SHOT_14)
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
import tf_common as C

deg = C.deg


def add_coin_stack(coll, parent, name_prefix, loc, count, radius, thickness, mat):
    objs = []
    for i in range(count):
        ox = math.sin(i * 1.9) * radius * 0.08
        oy = math.cos(i * 2.3) * radius * 0.08
        c = C.prim("cyl", f"{name_prefix}_{i:02d}", coll, parent=parent, vertices=24,
                   radius=radius, depth=thickness,
                   location=(loc[0] + ox, loc[1] + oy, loc[2] + (i + 0.5) * thickness))
        C.assign(c, mat)
        objs.append(c)
    return objs


def build():
    C.reset(fps=60)
    root_coll = C.collection("ASSET_coins_and_cashbox")

    mat_wood = C.principled("MAT_TeakWood", (0.26, 0.13, 0.055), rough=0.58)
    mat_wood_dark = C.principled("MAT_DarkWood", (0.12, 0.06, 0.025), rough=0.65)
    mat_brass = C.principled("MAT_BrassTrim", (0.85, 0.64, 0.20), rough=0.28, metal=0.92)
    mat_silver = C.principled("MAT_Silver1929", (0.82, 0.84, 0.88), rough=0.20, metal=0.95)
    mat_silver_glow = C.principled("MAT_CoinGlow", (0.90, 0.92, 0.96), rough=0.18, metal=0.90,
                                   emit=(0.85, 0.90, 1.0), emit_strength=0.45)
    mat_gold = C.principled("MAT_GoldCoin", (0.95, 0.74, 0.20), rough=0.20, metal=0.95)
    mat_rice = C.principled("MAT_RicePaddy", (0.86, 0.74, 0.34), rough=0.78)
    mat_rope = C.principled("MAT_Rope", (0.45, 0.33, 0.18), rough=0.85)
    mat_board = C.principled("MAT_SchematicDark", (0.04, 0.05, 0.08), rough=0.60)
    mat_line_glow = C.principled("MAT_FlowLineGlow", (0.25, 0.75, 1.0), rough=0.2,
                                 emit=(0.25, 0.75, 1.0), emit_strength=2.2)

    # 1. PROP_Cashbox_Modern (at X = -1.2)
    c_mod = C.collection("PROP_Cashbox_Modern", root_coll)
    cb_root = C.empty("CASHBOX_Root", c_mod, (-1.2, 0, 0), size=0.15)
    C.prop(cb_root, "lid_open", 0.0, "0=closed, 1=open", 0.0, 1.0)
    base = C.prim("cube", "CASHBOX_Base", c_mod, parent=cb_root, size=1.0, location=(-1.2, 0, 0.045))
    base.scale = (0.24, 0.16, 0.09)
    C.bevel(base, 0.005, 2)
    C.assign(base, mat_wood)
    cavity = C.prim("cube", "CASHBOX_Interior", c_mod, parent=cb_root, size=1.0, location=(-1.2, 0, 0.075))
    cavity.scale = (0.21, 0.13, 0.04)
    C.assign(cavity, mat_wood_dark)
    hinge = C.empty("CASHBOX_LidHinge", c_mod, (-1.2, 0.08, 0.09), parent=cb_root, size=0.08)
    C.drive(hinge, "rotation_euler", 0, cb_root, "lid_open", "-1.35 * var")
    lid = C.prim("cube", "CASHBOX_Lid", c_mod, parent=hinge, size=1.0, location=(-1.2, 0.0, 0.105))
    lid.scale = (0.242, 0.162, 0.03)
    C.bevel(lid, 0.005, 2)
    C.assign(lid, mat_wood)
    clasp = C.prim("cube", "CASHBOX_Clasp", c_mod, parent=cb_root, size=1.0, location=(-1.2, -0.082, 0.07))
    clasp.scale = (0.035, 0.01, 0.045)
    C.assign(clasp, mat_brass)
    add_coin_stack(c_mod, cb_root, "CASHBOX_Coin", (-1.14, 0.0, 0.092), 5, 0.016, 0.004, mat_gold)

    # 2. PROP_Coin_1929 (at X = -0.5, diameter 0.16m hero macro scale)
    c_coin = C.collection("PROP_Coin_1929", root_coll)
    coin_root = C.empty("COIN1929_Root", c_coin, (-0.5, 0, 0.08), size=0.12)
    disc = C.prim("cyl", "COIN1929_Disc", c_coin, parent=coin_root, vertices=48,
                  radius=0.08, depth=0.012, location=(-0.5, 0, 0.08), rotation=(deg(90), 0, 0))
    C.bevel(disc, 0.002, 2)
    C.assign(disc, mat_silver_glow)
    rim = C.prim("torus", "COIN1929_Rim", c_coin, parent=coin_root, major_radius=0.076,
                 minor_radius=0.005, location=(-0.5, -0.005, 0.08), rotation=(deg(90), 0, 0))
    C.assign(rim, mat_silver)
    # Diegetic 3D engraved year "1929" directly on the physical coin face
    bpy.ops.object.text_add(location=(-0.5, -0.0065, 0.068), rotation=(deg(90), 0, 0))
    txt = bpy.context.active_object
    txt.name = "COIN1929_Engraving"
    txt.data.body = "1929"
    txt.data.align_x = "CENTER"
    txt.data.size = 0.038
    txt.data.extrude = 0.002
    C.link_to(txt, c_coin)
    C.keep_parent(txt, coin_root)
    C.assign(txt, mat_silver)

    # 3. PROP_MerchantChest_Xray (at X = 0.25)
    c_chest = C.collection("PROP_MerchantChest_Xray", root_coll)
    ch_root = C.empty("CHEST_Root", c_chest, (0.25, 0, 0), size=0.15)
    C.prop(ch_root, "xray_alpha", 0.25, "Front panel alpha: 1=opaque, 0.15=X-ray cutaway", 0.05, 1.0)
    C.prop(ch_root, "coin_fill", 1.0, "Coin pile fill height scale", 0.05, 1.0)

    # X-ray front glass/wood blendable material driven by xray_alpha
    mat_xray_front = bpy.data.materials.new("MAT_ChestFront_Xray")
    mat_xray_front.use_nodes = True
    mat_xray_front.surface_render_method = "BLENDED"
    b = mat_xray_front.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.22, 0.11, 0.045, 1.0)
    b.inputs["Roughness"].default_value = 0.45
    fc_a = b.inputs["Alpha"].driver_add("default_value")
    d = fc_a.driver
    d.type = "SCRIPTED"
    v = d.variables.new()
    v.name = "xa"
    v.type = "SINGLE_PROP"
    v.targets[0].id = ch_root
    v.targets[0].data_path = '["xray_alpha"]'
    d.expression = "xa"

    # Build chest out of back/sides/bottom/top + separate front panel so X-ray never causes inner z-fighting
    for name, loc, sc_v in [
        ("CHEST_Bottom", (0.25, 0, 0.015), (0.34, 0.22, 0.03)),
        ("CHEST_Back", (0.25, 0.10, 0.11), (0.34, 0.02, 0.19)),
        ("CHEST_Left", (0.09, 0.0, 0.11), (0.02, 0.22, 0.19)),
        ("CHEST_Right", (0.41, 0.0, 0.11), (0.02, 0.22, 0.19)),
        ("CHEST_Top", (0.25, 0, 0.215), (0.35, 0.23, 0.035)),
    ]:
        p = C.prim("cube", name, c_chest, parent=ch_root, size=1.0, location=loc)
        p.scale = sc_v
        C.bevel(p, 0.004, 2)
        C.assign(p, mat_wood)

    front = C.prim("cube", "CHEST_FrontXray", c_chest, parent=ch_root, size=1.0, location=(0.25, -0.10, 0.11))
    front.scale = (0.30, 0.018, 0.17)
    C.assign(front, mat_xray_front)

    # Brass bands & padlock (remain solid even in X-ray!)
    for sx in (-0.11, 0.11):
        band = C.prim("cube", f"CHEST_Band_{sx:+.2f}", c_chest, parent=ch_root, size=1.0,
                      location=(0.25 + sx, 0.0, 0.115))
        band.scale = (0.025, 0.232, 0.225)
        C.assign(band, mat_brass)
    lock_body = C.prim("cube", "CHEST_Padlock", c_chest, parent=ch_root, size=1.0, location=(0.25, -0.125, 0.145))
    lock_body.scale = (0.048, 0.022, 0.055)
    C.bevel(lock_body, 0.004, 2)
    C.assign(lock_body, mat_brass)
    lock_ring = C.prim("torus", "CHEST_PadlockRing", c_chest, parent=ch_root, major_radius=0.018,
                       minor_radius=0.0045, location=(0.25, -0.125, 0.18), rotation=(deg(90), 0, 0))
    C.assign(lock_ring, mat_brass)

    coin_pile = C.empty("CHEST_CoinPile", c_chest, (0.25, 0, 0.03), parent=ch_root, size=0.08)
    C.drive(coin_pile, "scale", 2, ch_root, "coin_fill", "max(0.05, var)")
    for ix, (ox, oy, cnt) in enumerate([(-0.07, -0.02, 12), (0.0, 0.01, 16), (0.07, -0.01, 14), (-0.03, 0.04, 10), (0.04, 0.04, 11)]):
        add_coin_stack(c_chest, coin_pile, f"CHEST_Stack_{ix}", (0.25 + ox, oy, 0.03), cnt, 0.022, 0.007, mat_gold)

    # 4. PROP_VillageScale (at X = 1.0)
    c_scale = C.collection("PROP_VillageScale", root_coll)
    sc_root = C.empty("SCALE_Root", c_scale, (1.0, 0, 0), size=0.15)
    C.prop(sc_root, "tilt_angle", 0.0, "Balance beam tilt in rad (negative = heavy left rice)", -0.45, 0.45)
    stand_base = C.prim("cyl", "SCALE_Base", c_scale, parent=sc_root, vertices=24, radius=0.11, depth=0.025, location=(1.0, 0, 0.0125))
    C.assign(stand_base, mat_wood_dark)
    pillar = C.prim("cyl", "SCALE_Pillar", c_scale, parent=sc_root, vertices=16, radius=0.018, depth=0.36, location=(1.0, 0, 0.19))
    C.assign(pillar, mat_wood)
    beam_piv = C.empty("SCALE_BeamPivot", c_scale, (1.0, 0, 0.36), parent=sc_root, size=0.08)
    C.drive(beam_piv, "rotation_euler", 1, sc_root, "tilt_angle", "var")
    beam = C.prim("cube", "SCALE_Beam", c_scale, parent=beam_piv, size=1.0, location=(1.0, 0, 0.36))
    beam.scale = (0.44, 0.022, 0.022)
    C.assign(beam, mat_wood)

    # Left pan (abundant rice sheaves)
    pan_l = C.empty("SCALE_PanL", c_scale, (0.80, 0, 0.36), parent=beam_piv, size=0.06)
    C.drive(pan_l, "rotation_euler", 1, sc_root, "tilt_angle", "-var")
    C.prim("cyl", "SCALE_BowlL", c_scale, parent=pan_l, vertices=20, radius=0.085, depth=0.015, location=(0.80, 0, 0.22))
    C.assign(bpy.data.objects["SCALE_BowlL"], mat_brass)
    C.prim("cyl", "SCALE_RodL", c_scale, parent=pan_l, vertices=8, radius=0.004, depth=0.14, location=(0.80, 0, 0.29))
    C.assign(bpy.data.objects["SCALE_RodL"], mat_rope)
    rice = C.prim("cyl", "SCALE_RiceBundle", c_scale, parent=pan_l, vertices=18, radius=0.055, depth=0.09,
                  location=(0.80, 0, 0.26), rotation=(0, deg(15), 0))
    C.assign(rice, mat_rice)

    # Right pan (almost empty coins)
    pan_r = C.empty("SCALE_PanR", c_scale, (1.20, 0, 0.36), parent=beam_piv, size=0.06)
    C.drive(pan_r, "rotation_euler", 1, sc_root, "tilt_angle", "-var")
    C.prim("cyl", "SCALE_BowlR", c_scale, parent=pan_r, vertices=20, radius=0.085, depth=0.015, location=(1.20, 0, 0.22))
    C.assign(bpy.data.objects["SCALE_BowlR"], mat_brass)
    C.prim("cyl", "SCALE_RodR", c_scale, parent=pan_r, vertices=8, radius=0.004, depth=0.14, location=(1.20, 0, 0.29))
    C.assign(bpy.data.objects["SCALE_RodR"], mat_rope)
    add_coin_stack(c_scale, pan_r, "SCALE_FewCoin", (1.20, 0, 0.228), 2, 0.018, 0.004, mat_silver)

    # 5. PROP_SchematicBoard (at X = 2.0, for orthographic comparison SHOT_13 & SHOT_14)
    c_sch = C.collection("PROP_SchematicBoard", root_coll)
    sch_root = C.empty("SCHEMATIC_Root", c_sch, (2.0, 0, 0), size=0.15)
    board = C.prim("cube", "SCHEMATIC_Base", c_sch, parent=sch_root, size=1.0, location=(2.0, 0, 0.01))
    board.scale = (0.90, 1.35, 0.02)
    C.assign(board, mat_board)
    divider = C.prim("cube", "SCHEMATIC_Divider", c_sch, parent=sch_root, size=1.0, location=(2.0, 0, 0.026))
    divider.scale = (0.015, 1.25, 0.012)
    C.assign(divider, mat_brass)
    for name, x_pos, cnt, mat_c in (("SCHEMATIC_BoxVillager", 1.72, 1, mat_silver), ("SCHEMATIC_BoxMarket", 2.28, 12, mat_gold)):
        bx = C.prim("cube", name, c_sch, parent=sch_root, size=1.0, location=(x_pos, 0, 0.055))
        bx.scale = (0.22, 0.22, 0.07)
        C.assign(bx, mat_wood)
        add_coin_stack(c_sch, sch_root, f"{name}_Coin", (x_pos, 0, 0.09), cnt, 0.024, 0.006, mat_c)
    flow_rail = C.prim("cyl", "SCHEMATIC_FlowLine", c_sch, parent=sch_root, vertices=16, radius=0.008,
                       depth=0.52, location=(2.0, 0, 0.055), rotation=(0, deg(90), 0))
    C.assign(flow_rail, mat_line_glow)

    cb_root["lid_open"] = 0.65
    sc_root["tilt_angle"] = -0.22
    bpy.context.scene.frame_set(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    C.stats(root_coll)
    C.save_blend(C.ASSETS / "ASSET_coins_and_cashbox.blend")


if __name__ == "__main__":
    build()
