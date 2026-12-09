"""Build the Indonesian ruang tengah photo set for foto-bertiga -> assets/set_foto.blend (Blender 5.2+, Eevee, 60 fps).

Adapted from kuping-ngiung/scripts/build_bedroom_set.py (procedural plaster/wood/fabric materials, box-built
furniture, window frame + mullions + curtains), re-dressed as a warm daytime living room:
- plain cream back wall = photo backdrop; wooden casement WINDOW directly behind the photo spot (x=0)
  with an outdoor yard backdrop so a face can peek in (SET_FOTO_WindowPeek empty marks the spot)
- keramik tile floor, wainscot strip, wall clock, calendar, framed family photo, bufet, potted plant,
  door opening on the right wall (indung enters here), sofa on the left
- two lighting rigs: LGT_FOTO_Day (warm afternoon sun through window + fill) and
  LGT_FOTO_Dim (dim, cool, window backlit: for the eerie zoom moment; mood only, no gore/jumpscare)
  switch with the embedded text block `set_lighting.py` -> set_lighting("day" | "dim")
Run:  blender -b --python scripts/build_set_foto.py
"""
import math
import pathlib
import sys

import bpy

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import fb_clay as C  # noqa: E402

C.APPLY_BOX_SCALE = True

R = math.radians
WIN_X, WIN_Z = 0.0, 1.55          # window centre on the back wall
WALL_Y = 2.0                       # back wall inner face ~ y=1.94

LIGHTING_TEXT = '''import bpy

def set_lighting(variant="day"):
    """Toggle LGT_FOTO_Day / LGT_FOTO_Dim collections, world strength and the yard backdrop brightness."""
    day = variant == "day"
    for name, vis in (("LGT_FOTO_Day", day), ("LGT_FOTO_Dim", not day)):
        col = bpy.data.collections.get(name)
        if col:
            col.hide_render = not vis
            col.hide_viewport = not vis
    w = bpy.context.scene.world
    if w and w.use_nodes:
        bg = w.node_tree.nodes.get("Background")
        bg.inputs[0].default_value = (1.0, 0.92, 0.80, 1) if day else (0.10, 0.13, 0.22, 1)
        bg.inputs[1].default_value = 0.22 if day else 0.06
    m = bpy.data.materials.get("SET_Yard")
    if m:
        em = m.node_tree.nodes.get("Emission")
        em.inputs["Strength"].default_value = 1.1 if day else 0.12
        em.inputs["Color"].default_value = (0.75, 0.86, 0.62, 1) if day else (0.12, 0.16, 0.26, 1)
    bpy.context.scene["lighting_variant"] = variant
'''


def look_at(obj, target):
    from mathutils import Vector
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def add_light(col, name, kind, loc, target, energy, color, size=1.0, spot=None):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    ld.color = color
    if kind == "AREA":
        ld.size = size
    if kind == "SUN":
        ld.angle = R(4)
    if kind == "SPOT" and spot:
        ld.spot_size = R(spot)
        ld.spot_blend = 0.6
    lo = bpy.data.objects.new(name, ld)
    col.objects.link(lo)
    lo.location = loc
    look_at(lo, target)
    return lo


def add_cam(col, name, loc, target, lens):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_fit = "VERTICAL"
    cam = bpy.data.objects.new(name, cd)
    col.objects.link(cam)
    cam.location = loc
    look_at(cam, target)
    return cam


def build_set():
    col = bpy.data.collections.new("SET_FOTO")
    bpy.context.scene.collection.children.link(col)
    box = C.box

    m_wall = C.make_surface_mat("SET_WallCream", (0.86, 0.78, 0.62), 0.86, "plaster")
    m_wall_side = C.make_surface_mat("SET_WallSage", (0.62, 0.70, 0.56), 0.86, "plaster")
    m_trim = C.make_surface_mat("SET_TrimWood", (0.42, 0.24, 0.12), 0.55, "wood")
    m_frame = C.make_surface_mat("SET_WindowWood", (0.48, 0.30, 0.16), 0.5, "wood")
    m_floor = C.make_surface_mat("SET_FloorKeramik", (0.86, 0.84, 0.80), 0.35, "tile", (0.55, 0.52, 0.48))
    m_sofa = C.make_surface_mat("SET_SofaFabric", (0.55, 0.22, 0.16), 0.9, "fabric")
    m_cushion = C.make_surface_mat("SET_Cushion", (0.85, 0.66, 0.30), 0.9, "fabric")
    m_curtain = C.make_surface_mat("SET_Gorden", (0.78, 0.56, 0.34), 0.88, "fabric")
    m_rug = C.make_surface_mat("SET_Karpet", (0.48, 0.18, 0.18), 0.94, "fabric", scale=0.6)
    m_metal = C.make_clay_mat("SET_Teralis", (0.12, 0.12, 0.12), 0.45, 0.0, 0.01)
    m_white = C.make_clay_mat("SET_White", (0.92, 0.91, 0.88), 0.6, 0.0, 0.01)
    m_red = C.make_clay_mat("SET_CalRed", (0.75, 0.12, 0.12), 0.6, 0.0, 0.01)
    m_pot = C.make_clay_mat("SET_Pot", (0.62, 0.32, 0.18), 0.7, 0.0)
    m_leaf = C.make_clay_mat("SET_Leaf", (0.18, 0.45, 0.20), 0.6, 0.05)
    m_dark = C.make_clay_mat("SET_DarkWood", (0.22, 0.12, 0.06), 0.55, 0.0)
    m_glass = bpy.data.materials.new("SET_Glass")
    m_glass.use_nodes = True
    b = m_glass.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.85, 0.92, 0.95, 1)
    b.inputs["Roughness"].default_value = 0.05
    b.inputs["Alpha"].default_value = 0.12
    C.set_blended(m_glass)
    m_yard = C.make_emit_mat("SET_Yard", (0.75, 0.86, 0.62), 1.6)

    # ---- floor + walls (room 5.2 wide, 4.4 deep)
    box("SET_Floor", (0, 0, -0.02), (5.2, 4.4, 0.04), m_floor, col, bevel=0.0)
    box("SET_Karpet", (0, 0.2, 0.006), (2.6, 1.7, 0.012), m_rug, col, bevel=0.004)
    # back wall built as 4 pieces around the window hole (W 1.1 x H 1.2)
    ww, wh = 1.10, 1.20
    zb, zt = WIN_Z - wh / 2, WIN_Z + wh / 2
    box("SET_WallBack_L", (-(2.6 + ww / 2) / 2 - 0.0, WALL_Y, 1.5), (2.6 - ww / 2, 0.12, 3.0), m_wall, col, bevel=0.0)
    box("SET_WallBack_R", ((2.6 + ww / 2) / 2, WALL_Y, 1.5), (2.6 - ww / 2, 0.12, 3.0), m_wall, col, bevel=0.0)
    box("SET_WallBack_Bot", (0, WALL_Y, zb / 2), (ww, 0.12, zb), m_wall, col, bevel=0.0)
    box("SET_WallBack_Top", (0, WALL_Y, (zt + 3.0) / 2), (ww, 0.12, 3.0 - zt), m_wall, col, bevel=0.0)
    box("SET_WallLeft", (-2.6, 0, 1.5), (0.12, 4.4, 3.0), m_wall_side, col, bevel=0.0)
    # right wall with a door opening (0.9 wide, 2.1 high) centred at y=0.6
    dy, dw, dh = 0.6, 0.9, 2.1
    box("SET_WallRight_Front", (2.6, (-2.2 + dy - dw / 2) / 2, 1.5), (0.12, (dy - dw / 2) + 2.2, 3.0), m_wall_side, col, bevel=0.0)
    box("SET_WallRight_Back", (2.6, (2.2 + dy + dw / 2) / 2, 1.5), (0.12, 2.2 - (dy + dw / 2), 3.0), m_wall_side, col, bevel=0.0)
    box("SET_WallRight_Top", (2.6, dy, (dh + 3.0) / 2), (0.12, dw, 3.0 - dh), m_wall_side, col, bevel=0.0)
    box("SET_Ceiling", (0, 0, 3.02), (5.2, 4.4, 0.04), m_white, col, bevel=0.0)
    # door frame + dark hallway beyond
    for nm, loc, sc in (("SET_DoorJamb_F", (2.56, dy - dw / 2 - 0.03, dh / 2), (0.16, 0.06, dh)),
                        ("SET_DoorJamb_B", (2.56, dy + dw / 2 + 0.03, dh / 2), (0.16, 0.06, dh)),
                        ("SET_DoorHead", (2.56, dy, dh + 0.03), (0.16, dw + 0.12, 0.06))):
        box(nm, loc, sc, m_trim, col, bevel=0.006)
    box("SET_Hallway", (3.4, dy, 1.5), (0.1, 2.0, 3.0), m_wall_side, col, bevel=0.0)

    # baseboards
    box("SET_Plint_Back", (0, WALL_Y - 0.07, 0.06), (5.1, 0.02, 0.12), m_trim, col, bevel=0.003)
    box("SET_Plint_Left", (-2.53, 0, 0.06), (0.02, 4.3, 0.12), m_trim, col, bevel=0.003)

    # ---- window (behind the photo spot): frame, 2 casements, glass, teralis bars, gorden
    fy = WALL_Y - 0.03
    box("SET_Window_Sill", (0, WALL_Y - 0.09, zb - 0.03), (ww + 0.26, 0.16, 0.05), m_frame, col, bevel=0.008)
    box("SET_Window_Top", (0, fy, zt + 0.04), (ww + 0.16, 0.10, 0.08), m_frame, col, bevel=0.008)
    box("SET_Window_Bot", (0, fy, zb - 0.0), (ww + 0.16, 0.10, 0.06), m_frame, col, bevel=0.008)
    box("SET_Window_SideL", (-ww / 2 - 0.04, fy, WIN_Z), (0.08, 0.10, wh + 0.12), m_frame, col, bevel=0.008)
    box("SET_Window_SideR", (ww / 2 + 0.04, fy, WIN_Z), (0.08, 0.10, wh + 0.12), m_frame, col, bevel=0.008)
    box("SET_Window_Mullion", (0, fy, WIN_Z), (0.05, 0.08, wh), m_frame, col, bevel=0.005)
    box("SET_Window_Transom", (0, fy, zt - 0.28), (ww, 0.08, 0.045), m_frame, col, bevel=0.005)
    C.plane("SET_Window_Glass", (0, WALL_Y + 0.03, WIN_Z), (ww, wh), m_glass, col, rot=(R(90), 0, 0))
    for i, x in enumerate((-0.38, -0.19, 0.19, 0.38)):
        C.cylinder(f"SET_Teralis_{i}", (x, WALL_Y + 0.05, WIN_Z - 0.1), (0, 0, 0), 0.008, wh - 0.3, m_metal, None, col, bevel=0.0, verts=12)
    # gorden (curtains) tied to both sides + rod
    for sd, sx in (("L", -0.78), ("R", 0.78)):
        cur = C.box(f"SET_Gorden_{sd}", (sx, WALL_Y - 0.14, 1.52), (0.30, 0.07, 1.55), m_curtain, col, bevel=0.03)
        C.torus(f"SET_GordenTie_{sd}", (sx, WALL_Y - 0.14, 1.20), (0, 0, 0), 0.15, 0.02, m_cushion, None, col)
        bpy.data.objects[f"SET_GordenTie_{sd}"].scale = (1.05, 0.35, 1.0)
    C.cylinder("SET_Gorden_Rod", (0, WALL_Y - 0.14, 2.33), (0, R(90), 0), 0.018, 2.0, m_dark, None, col, bevel=0.0)

    # outside yard: wall of the neighbour's house, fence, bushes, sky card (emissive so it reads through the window)
    box("SET_Yard_Card", (0, WALL_Y + 2.6, 1.6), (6.0, 0.05, 4.0), m_yard, col, bevel=0.0)
    m_bush = C.make_clay_mat("SET_Bush", (0.20, 0.42, 0.18), 0.7, 0.04)
    m_fence = C.make_clay_mat("SET_Fence", (0.82, 0.80, 0.74), 0.7, 0.0)
    box("SET_Yard_Ground", (0, WALL_Y + 1.4, -0.03), (6.0, 2.6, 0.05), C.make_clay_mat("SET_Grass", (0.30, 0.48, 0.22), 0.8), col, bevel=0.0)
    for i in range(9):
        box(f"SET_Yard_Fence_{i}", (-2.0 + i * 0.5, WALL_Y + 1.9, 0.6), (0.08, 0.05, 1.2), m_fence, col, bevel=0.01)
    box("SET_Yard_FenceRail", (0, WALL_Y + 1.9, 0.95), (4.2, 0.04, 0.06), m_fence, col, bevel=0.005)
    for i, (x, s) in enumerate(((-0.9, 0.45), (0.3, 0.55), (1.2, 0.4), (-0.2, 0.35))):
        C.sphere(f"SET_Yard_Bush_{i}", (x, WALL_Y + 1.6, s * 0.8), (s, s * 0.8, s * 0.9), m_bush, None, col, 2)

    # ---- set dressing (kept off the photo backdrop centre so the wall reads plain behind the kids)
    # wall clock (top-left of window) + calendar (right)
    C.cylinder("SET_Clock_Body", (-1.35, WALL_Y - 0.08, 2.25), (R(90), 0, 0), 0.17, 0.04, m_dark, None, col, bevel=0.01)
    C.cylinder("SET_Clock_Face", (-1.35, WALL_Y - 0.105, 2.25), (R(90), 0, 0), 0.145, 0.01, m_white, None, col, bevel=0.0)
    box("SET_Clock_HandH", (-1.35 + 0.03, WALL_Y - 0.115, 2.27), (0.07, 0.006, 0.012), m_dark, col, bevel=0.0, rot=(0, R(-30), 0))
    box("SET_Clock_HandM", (-1.35, WALL_Y - 0.117, 2.30), (0.01, 0.006, 0.11), m_dark, col, bevel=0.0)
    box("SET_Calendar", (1.35, WALL_Y - 0.065, 1.55), (0.36, 0.01, 0.52), m_white, col, bevel=0.0)
    box("SET_Calendar_Head", (1.35, WALL_Y - 0.072, 1.74), (0.36, 0.008, 0.14), m_red, col, bevel=0.0)
    for r_ in range(4):
        for c_ in range(5):
            box(f"SET_Calendar_Day_{r_}{c_}", (1.35 - 0.12 + c_ * 0.06, WALL_Y - 0.072, 1.58 - r_ * 0.07),
                (0.035, 0.004, 0.035), m_metal if (r_ + c_) % 6 else m_red, col, bevel=0.0)
    # framed family photo above the sofa (left wall)
    box("SET_FamFrame", (-2.52, -0.2, 1.85), (0.04, 0.70, 0.50), m_trim, col, bevel=0.01)
    box("SET_FamFrame_Print", (-2.50, -0.2, 1.85), (0.01, 0.60, 0.40), C.make_clay_mat("SET_FamPrint", (0.55, 0.50, 0.42), 0.5), col, bevel=0.0)
    # sofa (left), bufet (back-right), plant (back-left)
    box("SET_Sofa_Seat", (-2.05, -0.2, 0.24), (0.75, 1.7, 0.30), m_sofa, col, bevel=0.06)
    box("SET_Sofa_Back", (-2.38, -0.2, 0.62), (0.22, 1.7, 0.60), m_sofa, col, bevel=0.06)
    for sd, y in (("F", -1.12), ("B", 0.72)):
        box(f"SET_Sofa_Arm_{sd}", (-2.05, y, 0.46), (0.75, 0.18, 0.40), m_sofa, col, bevel=0.06)
    C.sphere("SET_Sofa_Pillow", (-2.18, -0.65, 0.60), (0.08, 0.22, 0.20), m_cushion, None, col, 2)
    box("SET_Bufet", (1.75, WALL_Y - 0.32, 0.45), (1.10, 0.48, 0.90), m_trim, col, bevel=0.015)
    for i, x in enumerate((1.48, 2.02)):
        box(f"SET_Bufet_Door_{i}", (x, WALL_Y - 0.565, 0.42), (0.50, 0.02, 0.70), m_frame, col, bevel=0.008)
        C.sphere(f"SET_Bufet_Knob_{i}", (x + (0.2 if i == 0 else -0.2), WALL_Y - 0.585, 0.45), (0.02, 0.02, 0.02), m_metal, None, col, 1)
    C.cylinder("SET_TV_Base", (1.75, WALL_Y - 0.32, 0.93), (0, 0, 0), 0.10, 0.03, m_metal, None, col, bevel=0.0)
    box("SET_TV", (1.75, WALL_Y - 0.32, 1.22), (0.78, 0.05, 0.46), m_metal, col, bevel=0.01)
    C.cylinder("SET_Pot", (-1.7, WALL_Y - 0.35, 0.18), (0, 0, 0), 0.17, 0.36, m_pot, None, col, bevel=0.02)
    for i in range(7):
        a = i * 2 * math.pi / 7
        C.sphere(f"SET_Plant_Leaf_{i}", (-1.7 + 0.13 * math.cos(a), WALL_Y - 0.35 + 0.13 * math.sin(a), 0.62 + 0.08 * (i % 3)),
                 (0.07, 0.07, 0.24), m_leaf, None, col, 2, rot=(R(25) * math.sin(a), R(-25) * math.cos(a), 0))

    # ---- markers for shot builders
    spot = C.empty("SET_FOTO_PhotoSpot", (0, 1.25, 0), None, col, 0.5, "CIRCLE")
    spot["note"] = "centre of the 3-person line-up; characters at x = -0.62, 0, +0.62 facing -Y"
    peek = C.empty("SET_FOTO_WindowPeek", (0.28, WALL_Y + 0.35, 0.0), None, col, 0.3, "CIRCLE")
    peek["note"] = ("put INDUNG_Root here (outside, facing -Y): her head centre lands at z~1.53, inside the window, "
                    "above Kang Guling, behind the teralis bars")
    door = C.empty("SET_FOTO_DoorEntry", (2.55, dy, 0), None, col, 0.4, "CIRCLE")
    door["note"] = "indung stands here (rotate root z=-90 deg to face into the room)"
    phone = C.empty("SET_FOTO_PhoneHold", (0, -1.0, 1.25), None, col, 0.15, "CUBE")
    phone["note"] = "where the photographer's phone sits (POV / screen push-in)"

    # ---- reference cameras (9:16)
    cams = bpy.data.collections.new("CAM_SET_FOTO")
    bpy.context.scene.collection.children.link(cams)
    sc = bpy.context.scene
    sc.camera = add_cam(cams, "CAM_SET_PhotoFront", (0, -2.2, 1.25), (0, 1.6, 1.25), 30)
    add_cam(cams, "CAM_SET_Wide", (-1.8, -2.0, 2.0), (0.4, 1.0, 1.0), 20)
    add_cam(cams, "CAM_SET_Door", (-1.2, -1.6, 1.4), (2.6, 0.7, 1.1), 24)

    # ---- lighting rigs
    day = bpy.data.collections.new("LGT_FOTO_Day")
    dim = bpy.data.collections.new("LGT_FOTO_Dim")
    sc.collection.children.link(day)
    sc.collection.children.link(dim)
    add_light(day, "LGT_Day_Sun", "SUN", (2.0, 6.0, 5.0), (0, 0, 0), 2.2, (1.0, 0.86, 0.66))
    add_light(day, "LGT_Day_WindowFill", "AREA", (0, WALL_Y - 0.2, WIN_Z), (0, -1.5, 1.0), 45, (1.0, 0.90, 0.72), 1.2)
    add_light(day, "LGT_Day_Key", "AREA", (-1.4, -2.0, 2.6), (0, 1.2, 1.0), 140, (1.0, 0.92, 0.80), 2.0)
    add_light(day, "LGT_Day_Fill", "AREA", (1.8, -1.8, 1.8), (0, 1.2, 1.0), 55, (0.92, 0.95, 1.0), 2.5)
    add_light(day, "LGT_Day_Ceiling", "AREA", (0, 0, 2.95), (0, 0, 0), 40, (1.0, 0.93, 0.82), 2.5)
    add_light(dim, "LGT_Dim_WindowBack", "AREA", (0, WALL_Y + 0.9, WIN_Z), (0, 0, 1.2), 60, (0.55, 0.65, 1.0), 1.4)
    add_light(dim, "LGT_Dim_Key", "AREA", (-1.5, -2.0, 2.4), (0, 1.2, 1.0), 45, (0.65, 0.72, 0.95), 2.0)
    add_light(dim, "LGT_Dim_PeekSpot", "SPOT", (0.6, WALL_Y + 1.2, 1.1), (0.28, WALL_Y + 0.35, 1.53), 25, (0.9, 0.85, 0.75), spot=35)
    add_light(dim, "LGT_Dim_Bounce", "POINT", (0, -0.5, 0.4), (0, 0, 0), 8, (0.9, 0.6, 0.4))

    w = bpy.data.worlds.new("SET_FOTO_World")
    w.use_nodes = True
    sc.world = w
    txt = bpy.data.texts.new("set_lighting.py")
    txt.write(LIGHTING_TEXT)
    txt.use_module = True
    ns = {}
    exec(LIGHTING_TEXT, ns)
    ns["set_lighting"]("day")


def main():
    C.clear_scene()
    build_set()
    C.save_blend(C.ASSETS_DIR / "set_foto.blend")


if __name__ == "__main__":
    main()
