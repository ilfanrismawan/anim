"""Sets for tidur-duluan -> assets/SET_tidur.blend (Blender 5.2+, Eevee, 60 fps, Clay/Stylized).

Starts from begadang-subuh/assets/SET_kamar_gamer.blend (re-used shell, desk, fan, clock, window, LED) and turns it
into Asep Stum's room for a sleepover:
  - single bed + nightstand removed; three floor mattresses (kasur lantai) side by side, heads toward +Y
  - warmer wall/trim/curtain colours, larger rug, clock at 21:00, night lamp + snack + charger dressing
New collections (same file, metres, Z up, camera side -Y):
  SET_wc      x 7.2..8.8, y 0..2.0: tiled bathroom, mirror + sink on the back wall (y=2), toilet left, bak mandi
              + gayung right, door opening in the front wall toward the corridor, ceiling bulb + switch
  SET_lorong  x 7.4..8.6, y -4..0: corridor to the WC with wainscoting, side door, small ceiling lamp
Anchors (empties): ANCHOR_Kasur_MANEH/ABEL/ASEP (mattress top centre), ANCHOR_Bantal_*, ANCHOR_Cermin (mirror
centre), ANCHOR_WC_Pintu, ANCHOR_Lorong_Satpam (S10 spot), ANCHOR_Clock, ANCHOR_Window.
Light presets: apply_light_preset(name) with name in LIGHT_PRESETS (malam, lampu_kamar, pagi, wc_gelap, wc_nyala).
Mirror: needs Eevee raytracing (scene.eevee.use_raytracing = True); a planar light probe sits on the mirror.

Run: blender -b --factory-startup --python-exit-code 1 -P video/tidur-duluan/scripts/build_set_td.py
"""
import math
import pathlib
import sys

import bpy

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import td_common as T  # noqa: E402

C = T.C
R = math.radians
SRC = pathlib.Path(r"D:\Anim\video\begadang-subuh\assets\SET_kamar_gamer.blend")

KASUR = {"MANEH": -1.45, "ABEL": -0.50, "ASEP": 0.45}   # mattress centre x; y centre 0.05, head toward +Y
KASUR_Y, KASUR_TOP = 0.05, 0.13

# preset name -> light "preset" tags that are switched on
LIGHT_PRESETS = {
    "malam": {"night", "lampu_tidur", "lorong"},
    "lampu_kamar": {"night", "ceiling_on", "lampu_tidur", "lorong"},
    "pagi": {"morning", "lorong"},
    "wc_gelap": {"night", "lorong", "wc_off"},
    "wc_nyala": {"night", "lorong", "wc_on"},
}

# QA views for render_qa_td.py: name -> (camera loc, target, lens, light preset)
QA_VIEWS = {
    "kamar_wide": ((0.9, -3.6, 1.9), (-0.5, 0.5, 0.3), 24, "malam"),
    "kamar_topdown": ((-0.5, 0.05, 2.7), (-0.5, 0.06, 0.0), 16, "lampu_kamar"),
    "kasur_close": ((-0.4, -1.6, 0.9), (-0.9, 0.7, 0.2), 30, "lampu_kamar"),
    "kamar_pagi": ((0.9, -3.6, 1.9), (-0.5, 0.5, 0.3), 24, "pagi"),
    "lorong": ((8.0, -3.8, 0.45), (8.0, 0.5, 1.2), 22, "wc_nyala"),
    "wc_gelap": ((8.0, -0.6, 1.6), (8.0, 2.0, 1.2), 22, "wc_gelap"),
    "wc_cermin": ((8.0, 0.9, 1.6), (8.0, 2.0, 1.45), 30, "wc_nyala"),
    "wc_sisi": ((8.55, 0.15, 1.9), (7.6, 1.5, 0.6), 20, "wc_nyala"),
}


def light(name, kind, loc, target, energy, color, col, preset, size=1.0, spot=None):
    from mathutils import Vector
    ld = bpy.data.lights.new(name, kind)
    ld.energy, ld.color = energy, color
    if kind == "AREA":
        ld.size = size
    if kind == "SPOT" and spot:
        ld.spot_size, ld.spot_blend = R(spot), 0.5
    if kind == "POINT":
        ld.shadow_soft_size = size
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    ob["preset"] = preset
    col.objects.link(ob)
    return ob


def apply_light_preset(name):
    on = LIGHT_PRESETS[name]
    for ob in bpy.data.objects:
        if ob.type == "LIGHT" and "preset" in ob:
            vis = ob["preset"] in on
            ob.hide_render = not vis
            ob.hide_viewport = not vis


def append_props(names):
    path = T.ASSETS_DIR / "props_tidur.blend"
    with bpy.data.libraries.load(str(path), link=False) as (src, dst):
        dst.objects = [n for n in src.objects]
    col = bpy.data.collections["SET_kamar_gamer"]
    keep = set()
    for ob in dst.objects:
        if ob is None:
            continue
        top = ob
        while top.parent is not None:
            top = top.parent
        if top.name in names:
            col.objects.link(ob)
            keep.add(ob.name)
        else:
            bpy.data.objects.remove(ob)
    return [bpy.data.objects[n] for n in names]


# ---------------------------------------------------------------- kamar Asep Stum
def rework_kamar():
    bpy.ops.wm.open_mainfile(filepath=str(SRC))
    C.APPLY_BOX_SCALE = True
    col = bpy.data.collections["SET_kamar_gamer"]
    lgt = bpy.data.collections["LGT_Kamar"]
    root = bpy.data.objects["KAMAR_Root"]
    for ob in list(bpy.data.objects):
        if ob.name.startswith(("BED_", "NS_", "ANCHOR_Bed", "BAG_School", "SET_Rug")):
            bpy.data.objects.remove(ob)

    warm = {"KM_Wall": C.make_surface_mat("TD_WallWarm", (0.46, 0.36, 0.27), 0.86, "plaster"),
            "KM_Trim": C.make_surface_mat("TD_TrimWarm", (0.62, 0.52, 0.40), 0.65, "plaster"),
            "KM_Curtain": C.make_surface_mat("TD_Curtain", (0.55, 0.30, 0.22), 0.88, "fabric")}
    for ob in bpy.data.objects:
        if ob.type == "MESH":
            for slot in ob.material_slots:
                if slot.material and slot.material.name in warm:
                    slot.material = warm[slot.material.name]
    bpy.data.objects["CLOCK_Hour_Pivot"].rotation_euler = (0, 0, R(90))     # 9 o'clock (clockwise = -Z)
    bpy.data.objects["CLOCK_Minute_Pivot"].rotation_euler = (0, 0, 0)

    C.box("TD_Rug", (-0.5, 0.05, 0.006), (3.2, 2.3, 0.012), C.make_surface_mat("TD_Rug", (0.42, 0.30, 0.24), 0.95, "fabric"), col, root, bevel=0.004)
    colors = {"MANEH": ((0.30, 0.45, 0.70), (0.22, 0.34, 0.55)), "ABEL": ((0.85, 0.55, 0.30), (0.70, 0.42, 0.22)),
              "ASEP": ((0.36, 0.58, 0.40), (0.26, 0.45, 0.30))}
    m_foam = C.make_surface_mat("TD_KasurBusa", (0.86, 0.84, 0.78), 0.9, "fabric")
    m_pillow = C.make_surface_mat("TD_Bantal", (0.92, 0.90, 0.84), 0.9, "fabric")
    for P, x in KASUR.items():
        c1, c2 = colors[P]
        m_sheet = C.make_surface_mat(f"TD_Sprei_{P}", c1, 0.9, "fabric")
        m_blank = C.make_surface_mat(f"TD_Simut_{P}", c2, 0.92, "fabric")
        C.box(f"KASUR_{P}_Busa", (x, KASUR_Y, 0.06), (0.88, 1.92, 0.10), m_foam, col, root, bevel=0.035)
        C.box(f"KASUR_{P}_Sprei", (x, KASUR_Y, 0.075), (0.90, 1.94, 0.10), m_sheet, col, root, bevel=0.04)
        C.sphere(f"KASUR_{P}_Bantal", (x, KASUR_Y + 0.78, KASUR_TOP + 0.05), (0.30, 0.17, 0.06), m_pillow, root, col, 2)
        C.capsule(f"KASUR_{P}_Guling", (x + 0.36, KASUR_Y + 0.05, KASUR_TOP + 0.08), (R(90), 0, 0), 0.08, 0.90, m_pillow, root, col)
        C.box(f"KASUR_{P}_SimutLipat", (x, KASUR_Y - 0.78, KASUR_TOP + 0.04), (0.84, 0.32, 0.07), m_blank, col, root, bevel=0.03)
        C.empty(f"ANCHOR_Kasur_{P}", (x, KASUR_Y - 0.1, KASUR_TOP), root, col)
        C.empty(f"ANCHOR_Bantal_{P}", (x, KASUR_Y + 0.78, KASUR_TOP + 0.10), root, col)
    # dressing: charger cables by the pillows
    m_cable = C.make_clay_mat("TD_Kabel", (0.92, 0.92, 0.90), 0.5, 0.0, 0.005)
    for i, x in enumerate((-1.0, 0.0)):
        cu = bpy.data.curves.new(f"TD_Kabel{i}", "CURVE")
        cu.dimensions, cu.bevel_depth = "3D", 0.004
        sp = cu.splines.new("BEZIER")
        sp.bezier_points.add(2)
        for bp, co in zip(sp.bezier_points, ((x, 1.95, 0.3), (x + 0.1, 1.5, 0.01), (x - 0.15, 1.05, 0.015))):
            bp.co = co
            bp.handle_left_type = bp.handle_right_type = "AUTO"
        ob = bpy.data.objects.new(f"TD_Kabel{i}", cu)
        ob.data.materials.append(m_cable)
        col.objects.link(ob)
    props = append_props(["PROP_LampuTidur", "PROP_Camilan"])
    props[0].location = (-0.97, 1.2, 0.0)
    props[1].location = (0.05, -1.15, 0.0)
    props[1].rotation_euler = (0, 0, R(25))
    for ob in bpy.data.objects:
        if ob.name == "PROP_Lampu_Light":
            ob["preset"] = "lampu_tidur"
            ob.data.energy = 25
            if ob.name not in lgt.objects:
                lgt.objects.link(ob)
    return col


# ---------------------------------------------------------------- WC + lorong
def build_wc():
    col = bpy.data.collections.new("SET_wc")
    bpy.context.scene.collection.children.link(col)
    lgt = bpy.data.collections["LGT_Kamar"]
    root = C.empty("WC_Root", (8.0, 0.0, 0.0), None, col, 0.3)
    m_tile = C.make_surface_mat("TD_WCTile", (0.70, 0.80, 0.82), 0.35, "tile", scale=0.5)
    m_floor = C.make_surface_mat("TD_WCFloor", (0.45, 0.50, 0.55), 0.45, "tile", scale=0.4)
    m_paint = C.make_surface_mat("TD_WCPaint", (0.82, 0.80, 0.72), 0.85, "plaster")
    m_white = C.make_clay_mat("TD_Porselen", (0.93, 0.93, 0.92), 0.22, 0.02, 0.004)
    m_metal = bpy.data.materials.new("TD_Chrome")
    m_metal.use_nodes = True
    b = m_metal.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.85, 0.86, 0.88, 1)
    b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value = 1.0, 0.15
    m_mirror = bpy.data.materials.new("TD_Cermin")
    m_mirror.use_nodes = True
    b = m_mirror.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.92, 0.94, 0.95, 1)
    b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value = 1.0, 0.02
    m_frame = C.make_surface_mat("TD_FrameKayu", (0.42, 0.27, 0.15), 0.5, "wood")
    m_water = bpy.data.materials.new("TD_Air")
    m_water.use_nodes = True
    b = m_water.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.55, 0.75, 0.80, 1)
    b.inputs["Roughness"].default_value, b.inputs["Transmission Weight"].default_value = 0.03, 0.9
    m_gayung = C.make_clay_mat("TD_Gayung", (0.15, 0.55, 0.85), 0.35, 0.0, 0.006)

    # shell: x -0.8..0.8 local, y 0..2, z 0..2.5 ; front wall has a door opening x -0.4..0.4
    C.box("WC_Floor", (0, 1.0, -0.02), (1.7, 2.1, 0.04), m_floor, col, root, bevel=0)
    C.box("WC_Ceiling", (0, 1.0, 2.52), (1.7, 2.1, 0.04), m_paint, col, root, bevel=0)
    for nm, loc, sc in (("Back", (0, 2.05, 1.25), (1.7, 0.1, 2.5)), ("Left", (-0.85, 1.0, 1.25), (0.1, 2.1, 2.5)),
                        ("Right", (0.85, 1.0, 1.25), (0.1, 2.1, 2.5)), ("FrontL", (-0.62, -0.05, 1.25), (0.46, 0.1, 2.5)),
                        ("FrontR", (0.62, -0.05, 1.25), (0.46, 0.1, 2.5)), ("FrontTop", (0, -0.05, 2.27), (0.8, 0.1, 0.46))):
        C.box(f"WC_Wall_{nm}", loc, sc, m_paint, col, root, bevel=0)
    # tile wainscot (1.4 m) on the three inner walls + tile cap rail
    for nm, loc, sc in (("Back", (0, 1.995, 0.7), (1.6, 0.02, 1.4)), ("Left", (-0.795, 1.0, 0.7), (0.02, 2.0, 1.4)),
                        ("Right", (0.795, 1.0, 0.7), (0.02, 2.0, 1.4))):
        C.box(f"WC_Tile_{nm}", loc, sc, m_tile, col, root, bevel=0)
        cap = (sc[0] + 0.01, sc[1] + 0.02, 0.03) if sc[0] > 0.1 else (sc[0] + 0.02, sc[1], 0.03)
        C.box(f"WC_TileCap_{nm}", (loc[0], loc[1], 1.415), cap, m_white, col, root, bevel=0.006)
    # door frame (to the corridor)
    for sx in (-0.42, 0.42):
        C.box(f"WC_DoorJamb_{sx:+.0f}", (sx, -0.05, 1.02), (0.05, 0.14, 2.04), m_frame, col, root, bevel=0.006)
    C.box("WC_DoorHead", (0, -0.05, 2.06), (0.89, 0.14, 0.05), m_frame, col, root, bevel=0.006)
    door_piv = C.empty("WC_DoorPivot", (-0.40, -0.02, 0.0), root, col, 0.1)
    door_piv.rotation_euler = (0, 0, R(100))   # open into the room, against the left wall
    C.box("WC_Door", (0.39, 0, 1.0), (0.78, 0.04, 2.0), m_frame, col, door_piv, bevel=0.008)
    C.sphere("WC_DoorKnob", (0.70, -0.04, 1.0), (0.025, 0.025, 0.025), m_metal, door_piv, col, 1)
    # sink + mirror on the back wall
    C.box("WC_Wastafel", (0, 1.82, 0.82), (0.52, 0.36, 0.14), m_white, col, root, bevel=0.05)
    C.box("WC_WastafelBak", (0, 1.80, 0.875), (0.40, 0.24, 0.04), C.make_clay_mat("TD_BakDalam", (0.80, 0.82, 0.83), 0.2, 0.0, 0.003),
          col, root, bevel=0.015)
    C.cylinder("WC_WastafelKaki", (0, 1.9, 0.38), (0, 0, 0), 0.07, 0.76, m_white, root, col)
    C.cylinder("WC_Keran", (0, 1.95, 0.97), (0, 0, 0), 0.016, 0.12, m_metal, root, col)
    C.cylinder("WC_KeranMulut", (0, 1.91, 1.02), (R(90), 0, 0), 0.012, 0.09, m_metal, root, col)
    C.box("WC_CerminFrame", (0, 1.985, 1.48), (0.62, 0.03, 0.82), m_frame, col, root, bevel=0.012)
    mir = C.box("WC_Cermin", (0, 1.965, 1.48), (0.54, 0.012, 0.74), m_mirror, col, root, bevel=0.003)
    C.box("WC_RakKecil", (0, 1.93, 1.03), (0.5, 0.12, 0.02), m_white, col, root, bevel=0.005)
    C.cylinder("WC_SikatGelas", (0.17, 1.93, 1.09), (0, 0, 0), 0.03, 0.10, C.make_clay_mat("TD_Gelas", (0.95, 0.55, 0.60), 0.3, 0.0, 0.004),
               root, col)
    C.box("WC_Sabun", (-0.17, 1.93, 1.055), (0.09, 0.05, 0.03), C.make_clay_mat("TD_Sabun", (0.55, 0.85, 0.65), 0.3, 0.05, 0.004),
          col, root, bevel=0.01)
    C.empty("ANCHOR_Cermin", (8.0, 1.96, 1.48), None, col)
    pr = bpy.data.lightprobes.new("WC_CerminProbe", "PLANE")
    po = bpy.data.objects.new("WC_CerminProbe", pr)
    po.location, po.rotation_euler, po.scale = (8.0, 1.958, 1.48), (R(-90), 0, 0), (0.28, 0.38, 1.0)  # -90: tested, +90 stays black
    col.objects.link(po)
    # toilet (left) and bak mandi + gayung (right)
    kl = C.empty("WC_Kloset", (-0.55, 1.45, 0), root, col, 0.1)
    kl.rotation_euler = (0, 0, R(-90))
    C.box("WC_KlosetTangki", (0, 0.22, 0.62), (0.38, 0.16, 0.34), m_white, col, kl, bevel=0.03)
    C.cylinder("WC_KlosetKaki", (0, -0.05, 0.2), (0, 0, 0), 0.14, 0.4, m_white, kl, col)
    seat = C.torus("WC_KlosetDudukan", (0, -0.08, 0.42), (0, 0, 0), 0.15, 0.04, m_white, kl, col)
    seat.scale = (1.0, 1.25, 1.0)
    C.box("WC_BakMandi", (0.52, 0.95, 0.42), (0.5, 0.8, 0.84), m_tile, col, root, bevel=0.01)
    C.box("WC_BakAir", (0.52, 0.95, 0.76), (0.42, 0.72, 0.02), m_water, col, root, bevel=0)
    g = C.empty("WC_Gayung", (0.52, 0.75, 0.86), root, col, 0.05)
    g.rotation_euler = (R(8), 0, R(30))
    C.cylinder("WC_GayungBadan", (0, 0, 0.05), (0, 0, 0), 0.08, 0.10, m_gayung, g, col)
    C.capsule("WC_GayungGagang", (0.14, 0, 0.08), (0, R(70), 0), 0.018, 0.16, m_gayung, g, col)
    # lamp + switch
    C.cylinder("WC_Fitting", (0, 1.0, 2.48), (0, 0, 0), 0.04, 0.05, m_white, root, col)
    C.sphere("WC_Bohlam", (0, 1.0, 2.40), (0.05, 0.05, 0.06), C.make_emit_mat("TD_Bohlam", (1.0, 0.95, 0.85), 3.0), root, col, 1)
    C.box("WC_Saklar", (0.55, 0.005, 1.3), (0.08, 0.02, 0.12), m_white, col, root, bevel=0.005)
    C.box("WC_SaklarTombol", (0.55, -0.008, 1.31), (0.03, 0.01, 0.05), C.make_clay_mat("TD_Tombol", (0.8, 0.8, 0.78), 0.4, 0.0, 0.003),
          col, root, bevel=0.003)
    C.box("WC_Ventilasi", (0, 2.0, 2.25), (0.5, 0.12, 0.2), C.make_emit_mat("TD_VentMalam", (0.08, 0.12, 0.25), 0.8), col, root, bevel=0)
    light("LGT_WC_Bohlam", "POINT", (8.0, 1.0, 2.25), (8.0, 1.0, 0.0), 90, (1.0, 0.93, 0.80), lgt, "wc_on", size=0.08)
    light("LGT_WC_Fill", "AREA", (8.0, 0.2, 2.2), (8.0, 1.8, 1.3), 40, (1.0, 0.95, 0.88), lgt, "wc_on", size=1.2)
    light("LGT_WC_Bulan", "AREA", (8.0, 1.9, 2.2), (8.0, 0.4, 0.8), 14, (0.45, 0.55, 0.95), lgt, "wc_off", size=0.5)

    # corridor
    lr = C.empty("LORONG_Root", (8.0, 0.0, 0.0), None, col, 0.3)
    m_lwall = C.make_surface_mat("TD_LorongWall", (0.55, 0.47, 0.36), 0.86, "plaster")
    m_lwain = C.make_surface_mat("TD_LorongWainscot", (0.36, 0.26, 0.18), 0.6, "wood")
    m_lfloor = C.make_surface_mat("TD_LorongLantai", (0.62, 0.56, 0.48), 0.5, "tile", scale=0.8)
    C.box("LORONG_EndWall", (0, -4.0, 1.25), (1.3, 0.1, 2.5), m_lwall, col, lr, bevel=0)
    C.box("LORONG_Floor", (0, -2.0, -0.02), (1.3, 4.0, 0.04), m_lfloor, col, lr, bevel=0)
    C.box("LORONG_Ceiling", (0, -2.0, 2.52), (1.3, 4.0, 0.04), m_lwall, col, lr, bevel=0)
    for sx in (-0.65, 0.65):
        side = "L" if sx < 0 else "R"
        C.box(f"LORONG_Wall_{side}", (sx, -2.0, 1.25), (0.1, 4.0, 2.5), m_lwall, col, lr, bevel=0)
        ix = sx - 0.06 if sx > 0 else sx + 0.06
        C.box(f"LORONG_Wainscot_{side}", (ix, -2.0, 0.45), (0.02, 4.0, 0.9), m_lwain, col, lr, bevel=0)
        C.box(f"LORONG_Rail_{side}", (ix - 0.005 * (1 if sx > 0 else -1), -2.0, 0.92), (0.035, 4.0, 0.04), m_lwain, col, lr, bevel=0.006)
        C.box(f"LORONG_Plint_{side}", (ix, -2.0, 0.05), (0.03, 4.0, 0.1), m_lwain, col, lr, bevel=0.004)
    # side door (kamar) on the left wall + framed picture on the right
    C.box("LORONG_PintuKamar", (-0.585, -2.6, 1.0), (0.04, 0.8, 2.0), m_frame, col, lr, bevel=0.01)
    C.box("LORONG_PintuKamarGap", (-0.56, -2.6, 0.006), (0.01, 0.75, 0.012), C.make_emit_mat("TD_GapHangat", (1.0, 0.7, 0.4), 2.0),
          col, lr, bevel=0)
    C.box("LORONG_Pigura", (0.585, -1.8, 1.55), (0.03, 0.45, 0.35), m_frame, col, lr, bevel=0.01)
    C.box("LORONG_PiguraIsi", (0.565, -1.8, 1.55), (0.01, 0.38, 0.28), C.make_surface_mat("TD_Lukisan", (0.35, 0.55, 0.45), 0.8, "fabric"),
          col, lr, bevel=0)
    C.cylinder("LORONG_Lampu", (0, -2.2, 2.47), (0, 0, 0), 0.12, 0.05, C.make_emit_mat("TD_LorongLampu", (1.0, 0.85, 0.65), 1.5), lr, col)
    light("LGT_Lorong", "AREA", (8.0, -2.2, 2.4), (8.0, -2.2, 0.0), 45, (1.0, 0.82, 0.62), lgt, "lorong", size=0.4)
    C.empty("ANCHOR_WC_Pintu", (8.0, -0.15, 0.0), None, col)
    C.empty("ANCHOR_Lorong_Satpam", (8.0, -0.45, 0.0), None, col)


def main():
    rework_kamar()
    build_wc()
    sc = bpy.context.scene
    sc.render.fps, sc.render.fps_base = 60, 1.0
    if hasattr(sc.eevee, "use_raytracing"):
        sc.eevee.use_raytracing = True
    apply_light_preset("malam")
    C.save_blend(T.ASSETS_DIR / "SET_tidur.blend")


if __name__ == "__main__":
    main()
