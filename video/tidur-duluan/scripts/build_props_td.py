"""Props for tidur-duluan -> assets/props_tidur.blend (Blender 5.2+, Eevee, 60 fps, Clay/Stylized, no brand logos).

Every prop sits under one root empty named PROP_* with obj["prop"] = its name. Animatable custom properties on
the root (drivers already wired, so the shot builder only keys the property):
  PROP_Spidol     ["tutup"]  1 = cap on, 0 = cap pulled off (tip visible)
  PROP_Helm       ["visor"]  0 = visor closed, 1 = fully open; ~0.18 = "dibuka saeutik" (S13/S28 gap)
                  origin = head pivot of a clay character: parent to "{P}_Head" with zero offset; hide "{P}_Quiff*"/
                  "{P}_Spike_*" hair while worn
  PROP_Galon_A/B  ["isi"]    coffee level 0..1 (A full, B empty and ready to roll)
  PROP_Arwah      ["pudar"]  0..1 fades the ghost (0 = solid pastel, 1 = invisible)
  PROP_HP         screen shows a generic video-call UI (no app logo); Jule is composited as 3D in the shot
Others: PROP_Camilan, PROP_LampuTidur, PROP_Bantal, PROP_SelimutOtak, PROP_Puzzle, PROP_GelembungMimpi (fish +
mini helmet), PROP_PetaTerbalik (child of PROP_Arwah hand, map with the compass upside down).\nv6 meme inserts: PROP_SireumGajah (ant with an elephant trunk), PROP_RumahKardus, PROP_Dompet (+ moth),\nPROP_PlangGarut (road sign), PROP_Meja (low table with a bite mark).

Run: blender -b --factory-startup --python-exit-code 1 -P video/tidur-duluan/scripts/build_props_td.py
"""
import math
import pathlib
import sys

import bpy

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import td_common as T  # noqa: E402

C = T.C
R = math.radians

# name: (camera target offset from root, distance, camera height above target, extra)
QA_VIEWS = {
    "PROP_Spidol": ((0, 0, 0.07), 0.42, 0.10, {"props": {"tutup": 0.0}}),
    "PROP_Helm": ((0, 0, 0.22), 1.25, 0.15, {"props": {"visor": 0.0}}),
    "PROP_Helm_open": ((0, 0, 0.22), 1.25, 0.25, {"show": ["PROP_Helm"], "props": {"visor": 0.18}}),
    "PROP_Galon_A": ((0.18, 0, 0.25), 1.35, 0.35, {"show": ["PROP_Galon_A", "PROP_Galon_B"], "props": {"isi": 0.85}}),
    "PROP_HP": ((0, 0, 0.0), 0.36, 0.05, {}),
    "PROP_Arwah": ((0, 0, 0.45), 1.9, 0.15, {"props": {"pudar": 0.25}}),
    "PROP_GelembungMimpi": ((0, 0, 0.18), 1.2, 0.05, {}),
    "PROP_SelimutOtak": ((0, 0, 0.05), 1.0, 0.45, {"show": ["PROP_SelimutOtak", "PROP_Puzzle"]}),
    "PROP_LampuTidur": ((0.05, 0.1, 0.12), 1.4, 0.35, {"show": ["PROP_LampuTidur", "PROP_Camilan", "PROP_Bantal"]}),
    "PROP_SireumGajah": ((0, 0.03, 0.08), 0.75, 0.25, {}),
    "PROP_RumahKardus": ((0, 0, 0.45), 2.6, 0.5, {}),
    "PROP_Dompet": ((0, 0, 0.04), 0.45, 0.25, {}),
    "PROP_PlangGarut": ((0.2, 0, 1.4), 3.2, 0.3, {}),
    "PROP_Meja": ((0, 0, 0.25), 1.3, 0.45, {}),
}


def root_empty(name, loc, col):
    r = C.empty(name, loc, None, col, 0.15, "CUBE")
    r["prop"] = name
    return r


def drive(obj, path, index, expr, root, prop):
    fc = obj.driver_add(path, index) if index is not None else obj.driver_add(path)
    d = fc.driver
    d.type = "SCRIPTED"
    v = d.variables.new()
    v.name = "p"
    v.targets[0].id = root
    v.targets[0].data_path = f'["{prop}"]'
    d.expression = expr


def prop_float(root, name, val, lo=0.0, hi=1.0):
    root[name] = val
    ui = root.id_properties_ui(name)
    ui.update(min=lo, max=hi, soft_min=lo, soft_max=hi)


def glassy(name, color, transmission=0.85, rough=0.12, alpha=1.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    b = mat.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Transmission Weight"].default_value = transmission
    b.inputs["IOR"].default_value = 1.45
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
        C.set_blended(mat)
    return mat


# ---------------------------------------------------------------- textures (no PIL)
def tex_call_ui(path):
    w, h = 270, 560

    def px(x, y):
        yy = y
        r, g, b = int(28 + 30 * yy / h), int(30 + 22 * yy / h), int(48 + 40 * yy / h)  # dark call background
        if 18 < x < 252 and 70 < yy < 470:          # remote video area (Jule's 3D face is put in front in the shot)
            r, g, b = 60, 66, 92
        if 178 < x < 250 and 80 < yy < 190:          # self-view PIP
            r, g, b = 120, 110, 100
            if abs(x - 214) < 3 or abs(yy - 135) < 3:
                r, g, b = 150, 140, 130
        for cx, col in ((80, (215, 60, 60)), (190, (240, 240, 240))):  # end call + mute buttons
            if (x - cx) ** 2 + (yy - 515) ** 2 < 24 ** 2:
                r, g, b = col
        if 105 < x < 165 and 8 < yy < 13:             # notch line
            r, g, b = 10, 10, 12
        if 30 < x < 120 and 30 < yy < 42:            # caller name bar (no text)
            r, g, b = 210, 210, 220
        return (r, g, b, 255)
    C.write_png(path, w, h, px)


def tex_map(path):
    w, h = 320, 240

    def px(x, y):
        r, g, b = 236, 226, 196                       # paper
        if (x // 40 + y // 40) % 2 == 0:
            r, g, b = 230, 218, 186
        if abs(y - (120 + 40 * math.sin(x / 45))) < 5 or abs(x - (160 + 30 * math.sin(y / 30))) < 4:
            r, g, b = 230, 140, 70                    # roads
        if (x - 250) ** 2 + (y - 60) ** 2 < 30 ** 2:
            r, g, b = 120, 180, 120                   # park
        if (x - 70) ** 2 + (y - 180) ** 2 < 9 ** 2:
            r, g, b = 200, 40, 50                     # pin
        # compass in the corner with the arrow pointing DOWN (peta terbalik)
        cx, cy = 280, 195
        if (x - cx) ** 2 + (y - cy) ** 2 < 26 ** 2:
            r, g, b = 250, 250, 245
            if y > cy and abs(x - cx) < (cy + 24 - y) * 0.35:
                r, g, b = 200, 40, 50
        return (r, g, b, 255)
    C.write_png(path, w, h, px)


# ---------------------------------------------------------------- builders
def build_spidol(col, x):
    root = root_empty("PROP_Spidol", (x, 0, 0), col)
    prop_float(root, "tutup", 1.0)
    m_body = C.make_clay_mat("PR_SpidolBody", (0.92, 0.92, 0.90), 0.45, 0.0, 0.01)
    m_black = C.make_clay_mat("PR_SpidolBlack", (0.02, 0.02, 0.025), 0.35, 0.0, 0.006)
    C.cylinder("PROP_Spidol_Body", (0, 0, 0.065), (0, 0, 0), 0.0115, 0.13, m_body, root, col, bevel=0.003)
    C.cylinder("PROP_Spidol_Band", (0, 0, 0.055), (0, 0, 0), 0.0118, 0.035, m_black, root, col, bevel=0.001)
    C.cylinder("PROP_Spidol_End", (0, 0, 0.002), (0, 0, 0), 0.0105, 0.006, m_black, root, col, bevel=0.002)
    C.cone("PROP_Spidol_Neck", (0, 0, 0.138), (0, 0, 0), 0.0105, 0.005, 0.016, m_body, root, col)
    C.cylinder("PROP_Spidol_Tip", (0, 0, 0.152), (0, 0, 0), 0.0035, 0.014, m_black, root, col, bevel=0.0015)
    cap = C.empty("PROP_Spidol_CapPivot", (0, 0, 0.135), root, col, 0.02)
    C.cylinder("PROP_Spidol_Cap", (0, 0, 0.018), (0, 0, 0), 0.0128, 0.04, m_black, cap, col, bevel=0.003)
    C.box("PROP_Spidol_Clip", (0.013, 0, 0.012), (0.004, 0.006, 0.03), m_black, col, cap, bevel=0.001)
    drive(cap, "location", 2, "0.135 + (1 - p) * 0.045", root, "tutup")
    drive(cap, "rotation_euler", 1, "(1 - p) * 0.6", root, "tutup")
    drive(cap, "location", 0, "(1 - p) * 0.05", root, "tutup")
    return root


def build_helm(col, x):
    root = root_empty("PROP_Helm", (x, 0, 0), col)
    prop_float(root, "visor", 0.0)
    m_shell = C.make_clay_mat("PR_HelmShell", (0.70, 0.08, 0.09), 0.30, 0.0, 0.006)
    m_stripe = C.make_clay_mat("PR_HelmStripe", (0.93, 0.92, 0.88), 0.35, 0.0, 0.006)
    m_liner = C.make_clay_mat("PR_HelmLiner", (0.08, 0.08, 0.09), 0.85, 0.0, 0.03)
    m_visor = glassy("PR_HelmVisor", (0.10, 0.13, 0.18), 0.75, 0.04)
    ctr, rad = (0, 0.005, 0.225), (0.285, 0.282, 0.300)

    def window(x_, y_, z_):
        return y_ < -0.03 and abs(x_) < 0.165 and 0.120 < z_ < 0.330

    shell = C.shell_from_ellipsoid("PROP_Helm_Shell", ctr, rad, lambda x_, y_, z_: z_ > -0.045 and not window(x_, y_, z_),
                                   0.022, m_shell, root, col, 2, 64, 40)
    shell.modifiers["Solid"].offset = -1.0
    C.shell_from_ellipsoid("PROP_Helm_Liner", ctr, tuple(r - 0.024 for r in rad), lambda x_, y_, z_: z_ > -0.04 and not window(x_, y_, z_),
                           0.012, m_liner, root, col, 1, 48, 32).modifiers["Solid"].offset = -1.0
    st = C.shell_from_ellipsoid("PROP_Helm_Stripe", ctr, tuple(r + 0.002 for r in rad),
                                lambda x_, y_, z_: abs(x_) < 0.035 and z_ > 0.20 and y_ > -0.10, 0.004, m_stripe, root, col, 1, 64, 40)
    st.modifiers["Solid"].offset = 1.0
    rim = C.torus("PROP_Helm_NeckRim", (0, 0.005, -0.035), (0, 0, 0), 0.235, 0.022, m_liner, root, col)
    rim.scale = (1.0, 0.98, 0.6)
    hinge = C.empty("PROP_Helm_VisorHinge", (0, 0.0, 0.235), root, col, 0.05)
    vis = C.shell_from_ellipsoid("PROP_Helm_Visor", (ctr[0] - 0, ctr[1] - 0.0, ctr[2] - 0.235),
                                 tuple(r + 0.012 for r in rad),
                                 lambda x_, y_, z_: y_ < 0.0 and abs(x_) < 0.205 and -0.125 < z_ < 0.11, 0.006, m_visor, hinge, col, 2, 64, 40)
    vis.modifiers["Solid"].offset = 1.0
    for sg in (1, -1):
        C.cylinder(f"PROP_Helm_Pivot_{'L' if sg > 0 else 'R'}", (0.29 * sg, -0.02, 0.0), (0, R(90), 0), 0.028, 0.014, m_liner, hinge, col)
    drive(hinge, "rotation_euler", 0, "-p * 1.35", root, "visor")
    return root


def build_galon(col, x, name, isi):
    root = root_empty(name, (x, 0, 0), col)
    prop_float(root, "isi", isi)
    m_plastic = glassy(f"PR_Galon_{name}", (0.60, 0.80, 0.95), 0.0, 0.08, 0.22)
    m_cap = C.make_clay_mat("PR_GalonCap", (0.12, 0.36, 0.80), 0.4, 0.0, 0.01)
    m_kopi = C.make_clay_mat("PR_Kopi", (0.30, 0.11, 0.025), 0.15, 0.0, 0.002)
    prof = [(0.0, 0.0), (0.128, 0.0), (0.136, 0.015), (0.136, 0.30), (0.128, 0.36), (0.09, 0.42), (0.045, 0.45), (0.040, 0.48)]
    C.lathe(f"{name}_Body", prof, m_plastic, root, col, 48, 1.0, 0.004, 2)
    for i, z in enumerate((0.07, 0.15, 0.23)):
        C.torus(f"{name}_Rib{i}", (0, 0, z), (0, 0, 0), 0.137, 0.005, m_plastic, root, col)
    C.cylinder(f"{name}_Cap", (0, 0, 0.49), (0, 0, 0), 0.046, 0.03, m_cap, root, col, bevel=0.006)
    kopi_pv = C.empty(f"{name}_KopiPivot", (0, 0, 0.006), root, col, 0.05)
    k = C.lathe(f"{name}_Kopi", [(0.0, 0.0), (0.126, 0.0), (0.130, 0.012), (0.130, 0.33), (0.0, 0.33)], m_kopi, kopi_pv, col, 48, 1.0, 0.0, 0)
    drive(kopi_pv, "scale", 2, "max(p, 0.001)", root, "isi")
    drive(k, "hide_render", None, "p < 0.01", root, "isi")
    return root


def build_hp(col, x):
    root = root_empty("PROP_HP", (x, 0, 0), col)
    p = T.TEX_DIR / "hp_videocall.png"
    tex_call_ui(p)
    m_body = C.make_clay_mat("PR_HPBody", (0.08, 0.08, 0.09), 0.35, 0.0, 0.004)
    m_scr = C.make_image_mat("PR_HPScreen", str(p), emission_strength=1.6)
    C.box("PROP_HP_Body", (0, 0, 0), (0.075, 0.009, 0.156), m_body, col, root, bevel=0.008)
    scr = C.plane("PROP_HP_Screen", (0, -0.0047, 0), (0.068, 0.142), m_scr, col, root, rot=(R(90), 0, 0))
    return root


def build_camilan(col, x):
    root = root_empty("PROP_Camilan", (x, 0, 0), col)
    m = C.make_clay_mat("PR_Keripik", (0.95, 0.55, 0.10), 0.35, 0.0, 0.01)
    m2 = C.make_clay_mat("PR_KeripikBand", (0.85, 0.15, 0.12), 0.35, 0.0, 0.01)
    C.sphere("PROP_Camilan_Bag", (0, 0, 0.06), (0.09, 0.045, 0.12), m, root, col, 2)
    C.box("PROP_Camilan_Seal", (0, 0, 0.175), (0.15, 0.02, 0.02), m, col, root, bevel=0.006)
    C.sphere("PROP_Camilan_Band", (0, -0.03, 0.05), (0.07, 0.02, 0.03), m2, root, col, 1)
    m_chip = C.make_clay_mat("PR_Chip", (0.96, 0.78, 0.35), 0.5, 0.05, 0.02)
    for i in range(4):
        C.sphere(f"PROP_Camilan_Chip{i}", (0.13 + 0.03 * i, -0.04 + 0.02 * (i % 2), 0.006), (0.025, 0.02, 0.004), m_chip, root, col, 1,
                 rot=(R(10 * i), 0, R(37 * i)))
    return root


def build_lampu(col, x):
    root = root_empty("PROP_LampuTidur", (x, 0, 0), col)
    m_base = C.make_clay_mat("PR_LampBase", (0.92, 0.88, 0.80), 0.5, 0.05, 0.01)
    m_shade = C.make_emit_mat("PR_LampShade", (1.0, 0.70, 0.38), 3.0)
    C.cylinder("PROP_Lampu_Base", (0, 0, 0.03), (0, 0, 0), 0.06, 0.06, m_base, root, col, bevel=0.01)
    C.cylinder("PROP_Lampu_Stem", (0, 0, 0.09), (0, 0, 0), 0.015, 0.08, m_base, root, col)
    C.sphere("PROP_Lampu_Shade", (0, 0, 0.16), (0.085, 0.085, 0.06), m_shade, root, col, 2)
    ld = bpy.data.lights.new("PROP_Lampu_Light", "POINT")
    ld.energy, ld.color, ld.shadow_soft_size = 18, (1.0, 0.68, 0.38), 0.08
    lo = bpy.data.objects.new("PROP_Lampu_Light", ld)
    lo.location, lo.parent = (0, 0, 0.17), root
    col.objects.link(lo)
    return root


def build_bantal(col, x):
    root = root_empty("PROP_Bantal", (x, 0, 0), col)
    m = C.make_surface_mat("PR_Bantal", (0.86, 0.80, 0.70), 0.9, "fabric")
    C.sphere("PROP_Bantal_Body", (0, 0, 0.07), (0.30, 0.18, 0.07), m, root, col, 2)
    return root


def build_arwah(col, x):
    """Lucu, bukan seram: pastel ghost blob with bead eyes and nub arms; holds the upside-down map."""
    root = root_empty("PROP_Arwah", (x, 0, 0), col)
    prop_float(root, "pudar", 0.0)
    mat = bpy.data.materials.new("PR_Arwah")
    mat.use_nodes = True
    b = mat.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.86, 0.92, 1.0, 1)
    b.inputs["Roughness"].default_value = 0.55
    b.inputs["Emission Color"].default_value = (0.75, 0.85, 1.0, 1)
    b.inputs["Emission Strength"].default_value = 0.35
    C.set_blended(mat)
    fc = mat.node_tree.driver_add('nodes["Principled BSDF"].inputs[4].default_value')  # Alpha
    v = fc.driver.variables.new()
    v.name, v.targets[0].id, v.targets[0].data_path = "p", root, '["pudar"]'
    fc.driver.expression = "0.85 * (1 - p)"
    m_eye = C.make_glossy_mat("PR_ArwahEye", (0.02, 0.02, 0.03), 0.05)
    m_blush = C.make_clay_mat("PR_ArwahBlush", (0.98, 0.60, 0.70), 0.7, 0.0, 0.0)
    prof = [(0.0, 0.88), (0.10, 0.86), (0.18, 0.78), (0.22, 0.62), (0.23, 0.42), (0.25, 0.22), (0.30, 0.08), (0.27, 0.03), (0.0, 0.05)]

    def wobble(x_, y_, z_):  # wavy hem
        if z_ < 0.12:
            z_ += 0.03 * math.sin(math.atan2(y_, x_) * 5)
        return x_, y_, z_
    C.lathe("PROP_Arwah_Body", prof, mat, root, col, 48, 0.9, 0.0, 2, wobble)
    for sg in (1, -1):
        C.sphere(f"PROP_Arwah_Eye_{sg}", (0.075 * sg, -0.19, 0.64), (0.028, 0.02, 0.036), m_eye, root, col, 1)
        C.sphere(f"PROP_Arwah_Blush_{sg}", (0.13 * sg, -0.175, 0.57), (0.03, 0.01, 0.018), m_blush, root, col, 1)
        C.sphere(f"PROP_Arwah_Arm_{sg}", (0.25 * sg, -0.05, 0.42), (0.09, 0.05, 0.045), mat, root, col, 2, rot=(0, R(-25 * sg), 0))
    C.sphere("PROP_Arwah_Mouth", (0, -0.2, 0.55), (0.018, 0.01, 0.014), m_eye, root, col, 1)
    # map held between both hands, upside down
    p = T.TEX_DIR / "peta_terbalik.png"
    tex_map(p)
    m_map = C.make_image_mat("PR_Peta", str(p))
    mp = C.plane("PROP_PetaTerbalik", (0, -0.27, 0.40), (0.40, 0.30), m_map, col, root, rot=(R(80), 0, R(180)))
    mp["hide_default"] = False
    return root


def build_gelembung(col, x, helm_src):
    root = root_empty("PROP_GelembungMimpi", (x, 0, 0), col)
    m_bub = glassy("PR_Gelembung", (0.92, 0.96, 1.0), 0.6, 0.05, 0.35)
    C.sphere("PROP_Gelembung_Big", (0, 0, 0.20), (0.24, 0.12, 0.17), m_bub, root, col, 2)
    for i, (dx, dz, s) in enumerate(((-0.22, -0.02, 0.035), (-0.29, -0.08, 0.022))):
        C.sphere(f"PROP_Gelembung_Small{i}", (dx, 0, dz), (s, s, s), m_bub, root, col, 1)
    m_fish = C.make_clay_mat("PR_Ikan", (0.98, 0.50, 0.15), 0.55, 0.1, 0.02)
    m_eye = C.make_glossy_mat("PR_IkanEye", (0.02, 0.02, 0.02), 0.05)
    C.sphere("PROP_Ikan_Body", (-0.07, 0, 0.20), (0.075, 0.03, 0.045), m_fish, root, col, 2)
    C.cone("PROP_Ikan_Tail", (0.02, 0, 0.20), (0, R(90), 0), 0.045, 0.0, 0.06, m_fish, root, col, 4, 1)
    C.sphere("PROP_Ikan_Eye", (-0.115, -0.025, 0.215), (0.008, 0.006, 0.008), m_eye, root, col, 1)
    # mini helmet: linked duplicates of the real helmet meshes (stays in sync)
    mini = C.empty("PROP_Gelembung_MiniHelm", (0.11, 0, 0.13), root, col, 0.05)
    mini.scale = (0.28, 0.28, 0.28)
    for ob in helm_src.children_recursive:
        if ob.type == "MESH":
            d = ob.copy()
            d.animation_data_clear()
            d.name = ob.name.replace("PROP_Helm", "PROP_Gelembung_Helm")
            col.objects.link(d)
            d.parent = mini
            d.matrix_parent_inverse.identity()
            d.matrix_basis = ob.matrix_basis.copy() if ob.parent == helm_src else (ob.parent.matrix_basis @ ob.matrix_basis)
    return root


def build_selimut_otak(col, x):
    root = root_empty("PROP_SelimutOtak", (x, 0, 0), col)
    m = C.make_surface_mat("PR_SelimutOtak", (0.95, 0.70, 0.75), 0.9, "stripe", color2=(0.85, 0.55, 0.62))
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=24, y_subdivisions=18, size=1.0)
    ob = bpy.context.active_object
    ob.scale = (0.5, 0.36, 1.0)
    for v in ob.data.vertices:
        u, w = v.co.x, v.co.y
        v.co.z = 0.04 * math.sin(u * 9) * math.cos(w * 7) - 0.25 * (u * u) - 0.12 * max(0.0, abs(w) - 0.3)
    so = ob.modifiers.new("Solid", "SOLIDIFY")
    so.thickness = 0.04
    C.add_subsurf(ob, 2)
    C._finish(ob, "PROP_SelimutOtak_Cloth", m, root, col)
    ob.location = (0, 0, 0.1)
    return root


def build_puzzle(col, x):
    root = root_empty("PROP_Puzzle", (x, 0, 0), col)
    cols = [(0.95, 0.75, 0.30), (0.45, 0.75, 0.95), (0.95, 0.50, 0.55), (0.55, 0.85, 0.55)]
    for i, c in enumerate(cols):
        m = C.make_clay_mat(f"PR_Puzzle{i}", c, 0.55, 0.02, 0.01)
        px, py = (i % 2) * 0.13 - 0.065, (i // 2) * 0.13 - 0.065
        pc = C.empty(f"PROP_Puzzle_Piece{i}", (px, py, 0.012), root, col, 0.03)
        C.box(f"PROP_Puzzle_Piece{i}_Body", (0, 0, 0), (0.11, 0.11, 0.022), m, col, pc, bevel=0.008)
        C.cylinder(f"PROP_Puzzle_Piece{i}_Knob", (0.065 if i % 2 == 0 else -0.065, 0, 0), (0, 0, 0), 0.022, 0.022, m, pc, col, bevel=0.004)
    return root


# ---------------------------------------------------------------- v6 (rekaman 19 Des): sisipan meme
def build_sireum_gajah(col, x):
    """S19 'kepala berat seberat sireum gajah': a big clay ant with an elephant trunk + ears, sits on a head."""
    root = root_empty("PROP_SireumGajah", (x, 0, 0), col)
    body = C.make_clay_mat("PR_Sireum", (0.16, 0.09, 0.06), 0.55, 0.02, 0.02)
    ear = C.make_clay_mat("PR_SireumEar", (0.55, 0.42, 0.40), 0.6, 0.04, 0.02)
    white = C.make_clay_mat("PR_SireumEye", (0.97, 0.97, 0.95), 0.4, 0, 0)
    black = C.make_glossy_mat("PR_SireumPupil", (0.01, 0.01, 0.01), 0.08)
    C.sphere("PROP_Sireum_Abdomen", (0, 0.13, 0.07), (0.075, 0.10, 0.065), body, root, col)
    C.sphere("PROP_Sireum_Thorax", (0, 0.02, 0.07), (0.045, 0.055, 0.045), body, root, col)
    C.sphere("PROP_Sireum_Head", (0, -0.075, 0.09), (0.06, 0.055, 0.055), body, root, col)
    for sx in (-1, 1):
        C.sphere(f"PROP_Sireum_Eye_{sx}", (0.028 * sx, -0.122, 0.105), (0.014, 0.008, 0.016), white, root, col, 1)
        C.sphere(f"PROP_Sireum_Pupil_{sx}", (0.028 * sx, -0.129, 0.103), (0.006, 0.004, 0.007), black, root, col, 1)
        C.sphere(f"PROP_Sireum_Ear_{sx}", (0.065 * sx, -0.07, 0.10), (0.008, 0.04, 0.045), ear, root, col, 1, rot=(0, 0, R(25 * sx)))
        C.capsule(f"PROP_Sireum_Antena_{sx}", (0.025 * sx, -0.09, 0.16), (R(-30), R(20 * sx), 0), 0.005, 0.07, body, root, col)
        for k, yy in enumerate((-0.01, 0.02, 0.05)):
            C.capsule(f"PROP_Sireum_Leg_{sx}_{k}", (0.06 * sx, yy, 0.035), (0, R(55 * sx), R((k - 1) * 25 * sx)), 0.007, 0.10, body, root, col)
    # trunk (belalai) as a chain of shrinking spheres curling down
    for i in range(6):
        t = i / 5
        C.sphere(f"PROP_Sireum_Belalai_{i}", (0, -0.125 - 0.03 * t, 0.075 - 0.06 * t + 0.02 * t * t), (0.017 - 0.008 * t,) * 3, body, root, col, 1)
    return root


def build_rumah_kardus(col, x):
    """S22B/S24B 'rumah kardus': open-front cardboard box house with a flap roof and a thin rag blanket."""
    root = root_empty("PROP_RumahKardus", (x, 0, 0), col)
    m = C.make_surface_mat("PR_Kardus", (0.62, 0.45, 0.27), 0.85, "plaster")
    tape = C.make_clay_mat("PR_Lakban", (0.78, 0.68, 0.48), 0.5, 0, 0.01)
    rag = C.make_surface_mat("PR_Kain", (0.45, 0.42, 0.50), 0.9, "fabric")
    W, D, H = 0.95, 1.05, 0.75
    C.box("PROP_Kardus_Back", (0, D / 2, H / 2), (W, 0.02, H), m, col, root, bevel=0.004)
    C.box("PROP_Kardus_L", (-W / 2, 0, H / 2), (0.02, D, H), m, col, root, bevel=0.004)
    C.box("PROP_Kardus_R", (W / 2, 0, H / 2), (0.02, D, H), m, col, root, bevel=0.004)
    C.box("PROP_Kardus_Floor", (0, 0, 0.01), (W, D, 0.02), m, col, root, bevel=0.004)
    for sx in (-1, 1):
        C.box(f"PROP_Kardus_Roof_{sx}", (0.24 * sx, 0, H + 0.12), (0.56, D + 0.08, 0.02), m, col, root, bevel=0.004, rot=(0, R(-28 * sx), 0))
        C.box(f"PROP_Kardus_Flap_{sx}", (W / 2 * sx + 0.12 * sx, -D / 2 - 0.02, 0.35), (0.26, 0.02, 0.62), m, col, root, bevel=0.004,
              rot=(0, 0, R(-35 * sx)))
    C.box("PROP_Kardus_Lakban", (0, D / 2 - 0.012, H - 0.06), (W * 0.7, 0.01, 0.05), tape, col, root, bevel=0.002)
    C.box("PROP_Kardus_Kain", (0.05, 0.05, 0.035), (0.75, 0.85, 0.025), rag, col, root, bevel=0.01, rot=(0, 0, R(4)))
    return root


def build_dompet(col, x):
    """S23B 'kalo maneh masih miskin': open empty wallet with a moth flying out."""
    root = root_empty("PROP_Dompet", (x, 0, 0), col)
    m = C.make_clay_mat("PR_Dompet", (0.32, 0.20, 0.12), 0.55, 0.02, 0.02)
    inner = C.make_clay_mat("PR_DompetDalam", (0.20, 0.12, 0.08), 0.7, 0, 0.01)
    C.box("PROP_Dompet_L", (-0.055, 0, 0.004), (0.11, 0.09, 0.008), m, col, root, bevel=0.003, rot=(0, R(-12), 0))
    C.box("PROP_Dompet_R", (0.055, 0, 0.004), (0.11, 0.09, 0.008), m, col, root, bevel=0.003, rot=(0, R(12), 0))
    C.box("PROP_Dompet_Slot", (-0.055, -0.005, 0.012), (0.09, 0.06, 0.003), inner, col, root, bevel=0.001, rot=(0, R(-12), 0))
    moth = C.empty("PROP_Dompet_Ngengat", (0.0, 0.0, 0.09), root, col, 0.02)
    mb = C.make_clay_mat("PR_Ngengat", (0.55, 0.50, 0.42), 0.8, 0, 0.02)
    C.capsule("PROP_Ngengat_Body", (0, 0, 0), (R(90), 0, 0), 0.006, 0.028, mb, moth, col)
    for sx in (-1, 1):
        C.sphere(f"PROP_Ngengat_Wing_{sx}", (0.018 * sx, 0, 0.004), (0.02, 0.014, 0.002), mb, moth, col, 1, rot=(0, R(-20 * sx), 0))
    return root


def build_plang_garut(col, x):
    """S26B 'kaki udah bisa jalan ke Garut': green road direction sign on a pole (not a brand)."""
    root = root_empty("PROP_PlangGarut", (x, 0, 0), col)
    pole = C.make_clay_mat("PR_Tiang", (0.62, 0.64, 0.66), 0.4, 0, 0.005)
    green = C.make_clay_mat("PR_PlangHijau", (0.04, 0.36, 0.20), 0.45, 0, 0.005)
    white = C.make_clay_mat("PR_PlangPutih", (0.95, 0.95, 0.92), 0.4, 0, 0)
    C.cylinder("PROP_Plang_Tiang", (0, 0.03, 1.05), (0, 0, 0), 0.03, 2.1, pole, root, col)
    C.box("PROP_Plang_Papan", (0.25, 0, 1.85), (0.95, 0.03, 0.42), green, col, root, bevel=0.02)
    C.box("PROP_Plang_Bingkai", (0.25, -0.006, 1.85), (0.89, 0.025, 0.36), white, col, root, bevel=0.015)
    C.box("PROP_Plang_Dalam", (0.25, -0.012, 1.85), (0.85, 0.02, 0.32), green, col, root, bevel=0.012)
    t = C.text_obj("PROP_Plang_Teks", "GARUT", (0.17, -0.024, 1.80), (R(90), 0, 0), 0.17, white, col, root, extrude=0.0012)
    t.data.font = bpy.data.fonts.load(r"C:\Windows\Fonts\arialbd.ttf", check_existing=True)
    C.cone("PROP_Plang_Panah", (0.60, -0.024, 1.85), (0, R(90), 0), 0.07, 0.0, 0.09, white, root, col, 3)
    C.box("PROP_Plang_PanahBatang", (0.52, -0.024, 1.85), (0.08, 0.012, 0.04), white, col, root, bevel=0.002)
    return root


def build_meja(col, x):
    """S30B 'kalo ada makanan di meja, mejanya aku makan': low folding table with snacks and a bitten corner."""
    root = root_empty("PROP_Meja", (x, 0, 0), col)
    wood = C.make_surface_mat("PR_MejaKayu", (0.58, 0.40, 0.24), 0.6, "wood")
    leg = C.make_clay_mat("PR_MejaKaki", (0.25, 0.20, 0.17), 0.6, 0, 0.01)
    C.box("PROP_Meja_Top", (0, 0, 0.30), (0.62, 0.42, 0.03), wood, col, root, bevel=0.008)
    for sx in (-1, 1):
        for sy in (-1, 1):
            C.box(f"PROP_Meja_Kaki_{sx}{sy}", (0.27 * sx, 0.17 * sy, 0.145), (0.03, 0.03, 0.29), leg, col, root, bevel=0.005)
    # bite mark: dark crescent on the front-right corner (top surface), crumbs below
    bite = C.make_clay_mat("PR_MejaGigit", (0.30, 0.20, 0.12), 0.8, 0, 0.02)
    for i in range(3):
        C.sphere(f"PROP_Meja_Gigit_{i}", (0.27 - 0.035 * i, -0.21, 0.31), (0.022, 0.022, 0.02), bite, root, col, 1)
    plate = C.make_clay_mat("PR_Piring", (0.95, 0.95, 0.92), 0.35, 0, 0)
    C.cylinder("PROP_Meja_Piring", (-0.12, 0.03, 0.322), (0, 0, 0), 0.10, 0.012, plate, root, col)
    snack = C.make_clay_mat("PR_Gorengan", (0.80, 0.55, 0.22), 0.6, 0.02, 0.03)
    for i, (dx, dy) in enumerate(((-0.15, 0.04), (-0.10, 0.0), (-0.12, 0.08))):
        C.sphere(f"PROP_Meja_Gorengan_{i}", (dx, dy, 0.345), (0.04, 0.025, 0.015), snack, root, col, 1, rot=(0, 0, R(30 * i)))
    for i in range(6):
        C.sphere(f"PROP_Meja_Remah_{i}", (0.22 + 0.02 * (i % 3), -0.26 - 0.015 * (i // 3), 0.005), (0.008,) * 3, wood, root, col, 1)
    return root


def main():
    C.clear_scene()
    C.APPLY_BOX_SCALE = True
    col = bpy.data.collections.new("PROPS_tidur")
    bpy.context.scene.collection.children.link(col)
    build_spidol(col, 0.0)
    helm = build_helm(col, 1.5)
    build_galon(col, 3.0, "PROP_Galon_A", 1.0)
    gb = build_galon(col, 3.36, "PROP_Galon_B", 0.0)
    gb.rotation_euler = (0, R(90), R(20))   # kosong, rebah, siap menggelinding
    gb.location.z = 0.137
    build_hp(col, 4.5)
    build_camilan(col, 7.65)
    build_lampu(col, 7.4)
    build_bantal(col, 7.4)
    bpy.data.objects["PROP_Bantal"].location = (7.75, 0.35, 0)
    bpy.data.objects["PROP_Camilan"].location = (7.05, -0.12, 0)
    build_arwah(col, 9.0)
    build_gelembung(col, 10.8, helm)
    build_selimut_otak(col, 12.5)
    build_puzzle(col, 12.9)
    bpy.data.objects["PROP_Puzzle"].location = (12.95, -0.3, 0)
    build_sireum_gajah(col, 14.5)
    build_rumah_kardus(col, 16.0)
    build_dompet(col, 17.6)
    build_plang_garut(col, 19.0)
    build_meja(col, 20.8)
    C.save_blend(T.ASSETS_DIR / "props_tidur.blend")


if __name__ == "__main__":
    main()
