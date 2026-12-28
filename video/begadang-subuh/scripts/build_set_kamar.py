"""Teen gamer bedroom for begadang-subuh -> assets/SET_kamar_gamer.blend (Blender 5.2+, Eevee, 60 fps).

Run: blender -b --python scripts/build_set_kamar.py

Layout (metres, Z up, camera side = -Y, room open toward -Y):
  back wall y=+2.0 | left wall x=-2.0 | right wall x=+2.0 (window) | ceiling z=2.8
  bed against left wall (head at back), nightstand at bed head,
  desk + chair in the BACK-RIGHT corner ("pojok kamar"): chair faces the desk, so its back (and later the
  draped jacket from props_begadang.blend) faces the bed -> reads like someone sitting with their back to you.
Named anchors (ANCHOR_*) are used by the shot builder. Lights live in collection LGT_Kamar and are switched per
shot via presets (night / ceiling_on / morning) by the shot builder; nothing is baked as overlay.
"""
import math
import pathlib
import sys

import bpy

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bs_clay as C  # noqa: E402

R = math.radians
C.APPLY_BOX_SCALE = True


def light(name, kind, loc, target, energy, color, col, size=1.0, spot=None):
    """target = world point the light aims at (avoids sign mistakes with Euler rotations)."""
    from mathutils import Vector
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    ld.color = color
    if kind == "AREA":
        ld.size = size
    if kind == "SPOT" and spot:
        ld.spot_size = R(spot)
        ld.spot_blend = 0.5
    if hasattr(ld, "use_soft_falloff"):
        ld.use_soft_falloff = True
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    col.objects.link(ob)
    return ob


def build():
    C.clear_scene()
    col = bpy.data.collections.new("SET_kamar_gamer")
    bpy.context.scene.collection.children.link(col)
    lgt = bpy.data.collections.new("LGT_Kamar")
    bpy.context.scene.collection.children.link(lgt)
    root = C.empty("KAMAR_Root", (0, 0, 0), None, col, size=0.3)

    m_wall = C.make_surface_mat("KM_Wall", (0.20, 0.22, 0.30), 0.86, "plaster")
    m_trim = C.make_surface_mat("KM_Trim", (0.30, 0.31, 0.38), 0.65, "plaster")
    m_floor = C.make_surface_mat("KM_Floor", (0.24, 0.15, 0.09), 0.58, "wood")
    m_wood = C.make_surface_mat("KM_Wood", (0.30, 0.19, 0.11), 0.55, "wood")
    m_ceil = C.make_surface_mat("KM_Ceiling", (0.55, 0.55, 0.58), 0.9, "plaster")
    m_sheet = C.make_surface_mat("KM_Sheet", (0.70, 0.72, 0.78), 0.88, "fabric")
    m_blanket = C.make_surface_mat("KM_Simut", (0.16, 0.30, 0.42), 0.9, "stripe", color2=(0.12, 0.22, 0.32))
    m_rug = C.make_surface_mat("KM_Rug", (0.26, 0.20, 0.30), 0.95, "fabric")
    m_curtain = C.make_surface_mat("KM_Curtain", (0.26, 0.30, 0.42), 0.88, "fabric")
    m_black = C.make_clay_mat("KM_BlackPlastic", (0.03, 0.03, 0.035), roughness=0.45, sss_weight=0.0)
    m_grey = C.make_clay_mat("KM_GreyPlastic", (0.35, 0.36, 0.40), roughness=0.5, sss_weight=0.0)
    m_red = C.make_clay_mat("KM_RedAccent", (0.75, 0.12, 0.12), roughness=0.5, sss_weight=0.0)
    m_white = C.make_clay_mat("KM_White", (0.85, 0.85, 0.82), roughness=0.6, sss_weight=0.0)
    m_led = C.make_emit_mat("KM_LED_Purple", (0.55, 0.15, 1.0), strength=6.0)
    m_sky = C.make_emit_mat("KM_NightSky", (0.10, 0.16, 0.34), strength=1.2)
    m_lampshade = C.make_clay_mat("KM_CeilLamp", (0.92, 0.90, 0.84), roughness=0.4, sss_weight=0.2)
    m_screen_dark = C.make_clay_mat("KM_MonitorOff", (0.0, 0.0, 0.0), roughness=0.25, sss_weight=0.0)
    m_poster_a = C.make_clay_mat("KM_PosterA", (0.85, 0.35, 0.20), roughness=0.7, sss_weight=0.0)
    m_poster_b = C.make_clay_mat("KM_PosterB", (0.20, 0.55, 0.80), roughness=0.7, sss_weight=0.0)

    # ---------------------------------------------------------------- shell
    C.box("SET_Floor", (0, 0, -0.02), (4.2, 4.6, 0.04), m_floor, col, root, bevel=0)
    for i in range(10):
        C.box(f"SET_FloorSeam_{i}", (-2.0 + i * 0.42, 0, 0.001), (0.006, 4.5, 0.002), m_black, col, root, bevel=0)
    C.box("SET_Wall_Back", (0, 2.06, 1.4), (4.2, 0.12, 2.8), m_wall, col, root, bevel=0)
    C.box("SET_Wall_Left", (-2.06, 0, 1.4), (0.12, 4.6, 2.8), m_wall, col, root, bevel=0)
    # right wall with a window hole (x=2.06, window y in [-0.1, 1.1], z in [1.0, 2.2])
    C.box("SET_Wall_Right_Front", (2.06, -1.18, 1.4), (0.12, 2.16, 2.8), m_wall, col, root, bevel=0)
    C.box("SET_Wall_Right_Back", (2.06, 1.65, 1.4), (0.12, 0.9, 2.8), m_wall, col, root, bevel=0)
    C.box("SET_Wall_Right_Low", (2.06, 0.5, 0.5), (0.12, 1.2, 1.0), m_wall, col, root, bevel=0)
    C.box("SET_Wall_Right_High", (2.06, 0.5, 2.5), (0.12, 1.2, 0.6), m_wall, col, root, bevel=0)
    C.box("SET_Ceiling", (0, 0, 2.82), (4.2, 4.6, 0.04), m_ceil, col, root, bevel=0)
    # baseboards + dado rail + wainscot panels (anti-flat)
    C.box("SET_Base_Back", (0, 1.985, 0.07), (4.0, 0.03, 0.14), m_trim, col, root, bevel=0.004)
    C.box("SET_Base_Left", (-1.985, 0, 0.07), (0.03, 4.4, 0.14), m_trim, col, root, bevel=0.004)
    C.box("SET_Dado_Back", (0, 1.985, 0.95), (4.0, 0.03, 0.05), m_trim, col, root, bevel=0.004)
    C.box("SET_Dado_Left", (-1.985, 0, 0.95), (0.03, 4.4, 0.05), m_trim, col, root, bevel=0.004)
    for i, x in enumerate((-1.5, -0.5, 0.5, 1.5)):
        C.box(f"SET_Wainscot_B{i}", (x, 1.99, 0.52), (0.84, 0.02, 0.62), m_trim, col, root, bevel=0.006)
    # window frame, sky, curtains
    sky = C.plane("SET_WindowSky", (2.2, 0.5, 1.6), (1.2, 1.2), m_sky, col, root, rot=(0, R(90), 0))
    sky.visible_shadow = False  # moon/morning lights sit outside; the sky card must not block them
    for nm, loc, sc in (("T", (2.02, 0.5, 2.22), (0.1, 1.28, 0.06)), ("B", (2.0, 0.5, 0.98), (0.14, 1.3, 0.06)),
                        ("L", (2.02, -0.12, 1.6), (0.1, 0.06, 1.24)), ("R", (2.02, 1.12, 1.6), (0.1, 0.06, 1.24)),
                        ("MV", (2.03, 0.5, 1.6), (0.05, 0.04, 1.2)), ("MH", (2.03, 0.5, 1.6), (0.05, 1.2, 0.04))):
        C.box(f"SET_WindowFrame_{nm}", loc, sc, m_white, col, root, bevel=0.006)
    C.box("SET_Curtain_L", (1.93, -0.35, 1.55), (0.07, 0.34, 1.5), m_curtain, col, root, bevel=0.03)
    C.box("SET_Curtain_R", (1.93, 1.35, 1.55), (0.07, 0.34, 1.5), m_curtain, col, root, bevel=0.03)
    C.cylinder("SET_CurtainRod", (1.95, 0.5, 2.36), (R(90), 0, 0), 0.015, 2.1, m_black, root, col)
    # door on the left wall, front part
    C.box("SET_Door", (-1.99, -1.3, 1.0), (0.05, 0.85, 2.0), m_wood, col, root, bevel=0.01)
    C.sphere("SET_DoorKnob", (-1.95, -0.98, 1.0), (0.03, 0.03, 0.03), m_grey, root, col, subsurf=1)
    C.box("SET_DoorGap", (-1.96, -1.3, 0.005), (0.02, 0.8, 0.01), C.make_emit_mat("KM_DoorGap", (1.0, 0.75, 0.45), 0.0), col, root, bevel=0)

    # ---------------------------------------------------------------- bed (left wall, head at back)
    C.box("BED_Frame", (-1.38, 0.95, 0.2), (1.12, 2.05, 0.3), m_wood, col, root, bevel=0.02)
    C.box("BED_Headboard", (-1.38, 1.96, 0.6), (1.12, 0.08, 0.9), m_wood, col, root, bevel=0.02)
    C.box("BED_Mattress", (-1.38, 0.95, 0.43), (1.04, 1.96, 0.18), m_sheet, col, root, bevel=0.05)
    C.box("BED_Pillow", (-1.38, 1.68, 0.58), (0.62, 0.34, 0.14), m_sheet, col, root, bevel=0.06)
    # simut (blanket) is its own object: shot builder can scale/shape it, a headset hides under it in S12
    C.box("BED_Simut", (-1.38, 0.62, 0.56), (1.1, 1.3, 0.1), m_blanket, col, root, bevel=0.045)
    C.box("BED_SimutFold", (-1.38, 1.24, 0.62), (1.1, 0.12, 0.06), m_sheet, col, root, bevel=0.025)
    C.empty("ANCHOR_BedHead", (-1.38, 1.62, 0.62), root, col)
    C.empty("ANCHOR_BedSit", (-1.38, 1.25, 0.52), root, col)
    C.empty("ANCHOR_UnderSimut", (-1.20, 0.80, 0.55), root, col)
    # nightstand (alarm phone lies here in S03)
    C.box("NS_Body", (-0.55, 1.75, 0.28), (0.42, 0.38, 0.56), m_wood, col, root, bevel=0.015)
    C.box("NS_Drawer", (-0.55, 1.555, 0.34), (0.34, 0.01, 0.16), m_trim, col, root, bevel=0.004)
    C.empty("ANCHOR_Nightstand", (-0.55, 1.72, 0.57), root, col)

    # ---------------------------------------------------------------- desk corner (back-right)
    dx, dy = 1.30, 1.66
    C.box("DESK_Top", (dx, dy, 0.74), (1.25, 0.62, 0.04), m_wood, col, root, bevel=0.008)
    for sx in (-1, 1):
        C.box(f"DESK_Side{sx}", (dx + sx * 0.58, dy, 0.36), (0.04, 0.58, 0.72), m_wood, col, root, bevel=0.006)
    C.box("DESK_Monitor", (dx, dy + 0.16, 1.06), (0.62, 0.04, 0.36), m_black, col, root, bevel=0.012)
    C.plane("DESK_MonitorScreen", (dx, dy + 0.137, 1.06), (0.58, 0.32), m_screen_dark, col, root, rot=(R(90), 0, 0))
    C.cylinder("DESK_MonitorStem", (dx, dy + 0.2, 0.84), (0, 0, 0), 0.025, 0.16, m_black, root, col)
    C.box("DESK_MonitorFoot", (dx, dy + 0.18, 0.765), (0.22, 0.14, 0.012), m_black, col, root, bevel=0.004)
    C.box("DESK_Keyboard", (dx - 0.05, dy - 0.1, 0.77), (0.42, 0.13, 0.02), m_black, col, root, bevel=0.004)
    for i in range(5):  # RGB key row
        C.box(f"DESK_KeyGlow{i}", (dx - 0.22 + i * 0.085, dy - 0.1, 0.782), (0.07, 0.10, 0.004), m_led, col, root, bevel=0)
    C.box("DESK_Mouse", (dx + 0.3, dy - 0.1, 0.772), (0.06, 0.1, 0.03), m_grey, col, root, bevel=0.012)
    C.box("DESK_PC", (dx + 0.48, dy + 0.02, 0.24), (0.2, 0.45, 0.46), m_black, col, root, bevel=0.01)
    C.box("DESK_PCGlow", (dx + 0.375, dy + 0.02, 0.3), (0.005, 0.38, 0.3), m_led, col, root, bevel=0)
    C.box("DESK_Snack", (dx - 0.45, dy + 0.05, 0.82), (0.1, 0.06, 0.14), m_red, col, root, bevel=0.01)
    C.cylinder("DESK_Can", (dx - 0.32, dy - 0.05, 0.82), (0, 0, 0), 0.032, 0.12, m_grey, root, col)
    # chair: faces the desk (+Y); backrest on the -Y side, facing the bed/camera. Jacket attaches to ANCHOR_ChairBack.
    chx, chy = dx - 0.05, dy - 0.68
    chair = C.empty("CHAIR_Root", (chx, chy, 0), root, col, size=0.2)
    C.cylinder("CHAIR_Base", (0, 0, 0.04), (0, 0, 0), 0.28, 0.03, m_black, chair, col)
    for i in range(5):
        a = R(i * 72)
        C.capsule(f"CHAIR_Wheel{i}", (math.cos(a) * 0.27, math.sin(a) * 0.27, 0.03), (R(90), 0, a), 0.03, 0.05, m_black, chair, col)
    C.cylinder("CHAIR_Gas", (0, 0, 0.26), (0, 0, 0), 0.035, 0.42, m_grey, chair, col)
    C.box("CHAIR_Seat", (0, 0.02, 0.5), (0.5, 0.48, 0.09), m_black, col, chair, bevel=0.035)
    C.box("CHAIR_SeatStripe", (0, 0.02, 0.548), (0.12, 0.46, 0.01), m_red, col, chair, bevel=0.003)
    C.box("CHAIR_Back", (0, -0.24, 0.92), (0.48, 0.08, 0.78), m_black, col, chair, bevel=0.04)
    C.box("CHAIR_BackStripe", (0, -0.285, 0.92), (0.12, 0.01, 0.74), m_red, col, chair, bevel=0.003)
    C.box("CHAIR_Headrest", (0, -0.24, 1.36), (0.34, 0.09, 0.16), m_black, col, chair, bevel=0.04)
    for sx in (-1, 1):
        C.box(f"CHAIR_Arm{sx}", (sx * 0.27, 0.0, 0.68), (0.05, 0.34, 0.04), m_black, col, chair, bevel=0.01)
    C.empty("ANCHOR_ChairBack", (0, -0.24, 1.32), chair, col)

    # ---------------------------------------------------------------- dressing
    C.box("SET_Rug", (-0.3, 0.2, 0.006), (1.7, 1.2, 0.012), m_rug, col, root, bevel=0.004)
    C.box("SHELF_Board", (-0.2, 1.88, 1.55), (0.9, 0.22, 0.03), m_wood, col, root, bevel=0.004)
    for i in range(6):
        C.box(f"SHELF_Book{i}", (-0.55 + i * 0.07, 1.88, 1.66), (0.05, 0.18, 0.2 + 0.03 * (i % 3)),
              (m_poster_a, m_poster_b, m_grey)[i % 3], col, root, bevel=0.004)
    C.sphere("SHELF_Figure", (0.1, 1.88, 1.64), (0.06, 0.06, 0.08), m_poster_b, root, col, subsurf=1)
    C.box("POSTER_A", (0.55, 1.995, 1.75), (0.42, 0.01, 0.58), m_poster_a, col, root, bevel=0.002)
    C.box("POSTER_B", (-1.99, -0.25, 1.75), (0.01, 0.46, 0.62), m_poster_b, col, root, bevel=0.002)
    C.box("BAG_School", (-0.6, 0.55, 0.18), (0.32, 0.18, 0.36), C.make_clay_mat("KM_Bag", (0.18, 0.28, 0.20)), col, root, bevel=0.05)
    # standing fan near the window (blades with one red marker so the spin reads)
    fan = C.empty("FAN_Root", (1.45, -0.55, 0), root, col, size=0.2)
    fan.rotation_euler = (0, 0, R(140))
    C.cylinder("FAN_Base", (0, 0, 0.02), (0, 0, 0), 0.2, 0.04, m_white, fan, col)
    C.cylinder("FAN_Pole", (0, 0, 0.6), (0, 0, 0), 0.02, 1.15, m_white, fan, col)
    C.sphere("FAN_Motor", (0, 0.06, 1.22), (0.08, 0.1, 0.08), m_white, fan, col, subsurf=1)
    C.torus("FAN_Cage", (0, -0.06, 1.22), (R(90), 0, 0), 0.24, 0.008, m_grey, fan, col)
    rotor = C.empty("FAN_Rotor", (0, -0.05, 1.22), fan, col, size=0.1)
    rotor.rotation_euler = (R(90), 0, 0)
    for i in range(3):
        a = R(i * 120)
        C.sphere(f"FAN_Blade{i}", (math.cos(a) * 0.12, math.sin(a) * 0.12, 0), (0.11, 0.05, 0.008),
                 m_red if i == 0 else C.make_clay_mat("KM_FanBlade", (0.55, 0.75, 0.85), roughness=0.3, sss_weight=0.0),
                 rotor, col, subsurf=1, rot=(0, 0, a))
    # wall clock above the bed (hands on pivots, default 03:00)
    clk = C.empty("CLOCK_Root", (-1.38, 1.99, 2.05), root, col, size=0.1)
    clk.rotation_euler = (R(90), 0, 0)
    C.cylinder("CLOCK_Body", (0, 0, 0.0), (0, 0, 0), 0.17, 0.04, m_black, clk, col)
    C.cylinder("CLOCK_Face", (0, 0, 0.021), (0, 0, 0), 0.155, 0.004, m_white, clk, col)
    for i in range(12):
        a = R(i * 30)
        C.box(f"CLOCK_Tick{i:02d}", (math.sin(a) * 0.13, math.cos(a) * 0.13, 0.025), (0.008, 0.025 if i % 3 == 0 else 0.014, 0.004),
              m_black, col, clk, bevel=0, rot=(0, 0, -a))
    for nm, length, wdt in (("Hour", 0.08, 0.014), ("Minute", 0.12, 0.009), ("Second", 0.13, 0.004)):
        pv = C.empty(f"CLOCK_{nm}_Pivot", (0, 0, 0.03 + (0.003 if nm == "Second" else 0)), clk, col, size=0.03)
        C.box(f"CLOCK_{nm}", (0, length / 2, 0), (wdt, length, 0.003), m_red if nm == "Second" else m_black, col, pv, bevel=0)
    bpy.data.objects["CLOCK_Hour_Pivot"].rotation_euler = (0, 0, R(-90))   # 3 o'clock (clockwise = -Z)
    C.empty("ANCHOR_Clock", (-1.38, 1.95, 2.05), root, col)
    # LED strip along the top of the back wall + behind the desk
    C.box("LED_StripTop", (0, 1.985, 2.74), (4.0, 0.015, 0.018), m_led, col, root, bevel=0)
    C.box("LED_StripDesk", (dx, 1.985, 0.78), (1.2, 0.015, 0.015), m_led, col, root, bevel=0)
    # ceiling lamp
    C.cylinder("SET_CeilLamp", (0, 0.3, 2.77), (0, 0, 0), 0.22, 0.06, m_lampshade, root, col)
    C.empty("ANCHOR_DarkCorner", (dx - 0.05, dy - 0.92, 1.2), root, col)
    C.empty("ANCHOR_Window", (2.0, 0.5, 1.6), root, col)

    # ---------------------------------------------------------------- lights (presets switched by shot builder)
    light("LGT_Moon", "AREA", (2.6, 0.5, 1.8), (-1.0, 0.6, 0.4), 90, (0.55, 0.68, 1.0), lgt, size=1.1)
    light("LGT_MoonRim", "SPOT", (2.5, 0.5, 2.0), (0.8, 1.2, 0.8), 150, (0.55, 0.68, 1.0), lgt, spot=55)
    light("LGT_LED", "AREA", (0, 1.8, 2.6), (0, 0.2, 0.8), 30, (0.6, 0.25, 1.0), lgt, size=3.0)
    light("LGT_LEDDesk", "AREA", (dx, 1.85, 0.9), (dx, 0.8, 0.6), 8, (0.6, 0.25, 1.0), lgt, size=1.0)
    light("LGT_NightFill", "AREA", (0, -2.2, 2.2), (0, 1.0, 0.8), 25, (0.35, 0.42, 0.7), lgt, size=3.0)
    light("LGT_Ceiling", "AREA", (0, 0.3, 2.7), (0, 0.3, 0), 220, (1.0, 0.92, 0.8), lgt, size=1.2)
    light("LGT_Morning", "AREA", (2.7, 0.5, 1.9), (-1.2, 0.8, 0.3), 500, (1.0, 0.82, 0.6), lgt, size=1.3)
    # bounce fill so the room (and the jacket) is readable in the morning, not just backlit
    light("LGT_MorningFill", "AREA", (-0.6, -0.4, 2.45), (1.0, 0.9, 0.7), 160, (1.0, 0.9, 0.78), lgt, size=2.2)
    for ob in lgt.objects:
        ob["preset"] = {"LGT_Ceiling": "ceiling_on", "LGT_Morning": "morning", "LGT_MorningFill": "morning"}.get(ob.name, "night")
    for nm in ("LGT_Ceiling", "LGT_Morning", "LGT_MorningFill"):
        bpy.data.objects[nm].hide_render = True
        bpy.data.objects[nm].hide_viewport = True

    # world: very dark blue so the room never becomes a black void
    w = bpy.data.worlds.new("KM_World")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.012, 0.016, 0.03, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    bpy.context.scene.world = w

    C.save_blend(C.ASSETS_DIR / "SET_kamar_gamer.blend")


if __name__ == "__main__":
    build()
