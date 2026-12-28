import os
import math
import bpy

PROJECT_DIR = r"D:\Anim\video\hypnic-jerk"
ASSETS_DIR = os.path.join(PROJECT_DIR, "assets")
TEX_DIR = os.path.join(ASSETS_DIR, "textures")
QA_DIR = os.path.join(PROJECT_DIR, "qa")
BLEND_OUT = os.path.join(ASSETS_DIR, "bedroom_set.blend")
QA_WIDE_OUT = os.path.join(QA_DIR, "bedroom_upgraded_wide.png")
QA_CLOSEUP_OUT = os.path.join(QA_DIR, "bedroom_nightstand_closeup.png")
FPS = 60
USE_VOLUME_HAZE = False

os.makedirs(ASSETS_DIR, exist_ok=True)
os.makedirs(TEX_DIR, exist_ok=True)
os.makedirs(QA_DIR, exist_ok=True)


# ==============================================================================
# PURE-PYTHON PROCEDURAL UI TEXTURES (ZERO PIL DEPENDENCY)
# ==============================================================================
def draw_rect(buf, w, h, x0, y0, x1, y1, rgba):
    x0, x1 = max(0, int(x0)), min(w, int(x1))
    y0, y1 = max(0, int(y0)), min(h, int(y1))
    r, g, b, a = rgba
    for y in range(y0, y1):
        row = y * w * 4
        for x in range(x0, x1):
            idx = row + x * 4
            buf[idx] = r
            buf[idx + 1] = g
            buf[idx + 2] = b
            buf[idx + 3] = a


def draw_7seg_digit(buf, w, h, digit, ox, oy, dw, dh, th, color):
    # Segments: a(top), b(tr), c(br), d(bot), e(bl), f(tl), g(mid)
    seg_map = {
        "0": "abcdef",
        "3": "abcdg",
    }
    segs = seg_map.get(digit, "")
    mh = dh // 2
    if "a" in segs:
        draw_rect(buf, w, h, ox, oy + dh - th, ox + dw, oy + dh, color)
    if "d" in segs:
        draw_rect(buf, w, h, ox, oy, ox + dw, oy + th, color)
    if "g" in segs:
        draw_rect(buf, w, h, ox, oy + mh - th // 2, ox + dw, oy + mh + th // 2, color)
    if "f" in segs:
        draw_rect(buf, w, h, ox, oy + mh, ox + th, oy + dh, color)
    if "e" in segs:
        draw_rect(buf, w, h, ox, oy, ox + th, oy + mh, color)
    if "b" in segs:
        draw_rect(buf, w, h, ox + dw - th, oy + mh, ox + dw, oy + dh, color)
    if "c" in segs:
        draw_rect(buf, w, h, ox + dw - th, oy, ox + dw, oy + mh, color)


def generate_clock_0300_texture():
    w, h = 512, 256
    buf = [0.01, 0.01, 0.015, 1.0] * (w * h)
    red = (1.0, 0.14, 0.10, 1.0)
    # 0 3 : 0 0
    draw_7seg_digit(buf, w, h, "0", 42, 48, 76, 160, 16, red)
    draw_7seg_digit(buf, w, h, "3", 138, 48, 76, 160, 16, red)
    # Colon
    draw_rect(buf, w, h, 246, 148, 266, 168, red)
    draw_rect(buf, w, h, 246, 88, 266, 108, red)
    draw_7seg_digit(buf, w, h, "0", 296, 48, 76, 160, 16, red)
    draw_7seg_digit(buf, w, h, "0", 392, 48, 76, 160, 16, red)

    img = bpy.data.images.new("UI_Clock_0300", width=w, height=h, alpha=True)
    img.pixels.foreach_set(buf)
    path = os.path.join(TEX_DIR, "clock_0300.png")
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()
    return img


def generate_phone_notif_texture():
    w, h = 390, 827
    # Dark mode wallpaper gradient-like solid
    buf = [0.03, 0.04, 0.08, 1.0] * (w * h)
    white = (0.94, 0.96, 1.0, 1.0)
    card_bg = (0.12, 0.15, 0.22, 1.0)
    line_hi = (0.78, 0.84, 0.95, 1.0)
    line_lo = (0.45, 0.52, 0.65, 1.0)
    badge_red = (0.95, 0.24, 0.24, 1.0)
    badge_green = (0.20, 0.82, 0.42, 1.0)
    badge_blue = (0.24, 0.58, 0.98, 1.0)
    badge_amber = (0.96, 0.68, 0.18, 1.0)

    # Top Lock Screen Time "03:00"
    draw_7seg_digit(buf, w, h, "0", 62, 650, 48, 92, 10, white)
    draw_7seg_digit(buf, w, h, "3", 122, 650, 48, 92, 10, white)
    draw_rect(buf, w, h, 188, 708, 200, 720, white)
    draw_rect(buf, w, h, 188, 670, 200, 682, white)
    draw_7seg_digit(buf, w, h, "0", 218, 650, 48, 92, 10, white)
    draw_7seg_digit(buf, w, h, "0", 278, 650, 48, 92, 10, white)

    # 4 Notification Cards stacked vertically
    badges = [badge_red, badge_green, badge_blue, badge_amber]
    for i, bcol in enumerate(badges):
        cy = 500 - i * 122
        draw_rect(buf, w, h, 24, cy, 366, cy + 102, card_bg)
        # App icon square
        draw_rect(buf, w, h, 42, cy + 28, 86, cy + 72, bcol)
        # Notification title & body bars
        draw_rect(buf, w, h, 104, cy + 58, 285, cy + 72, line_hi)
        draw_rect(buf, w, h, 104, cy + 32, 338, cy + 44, line_lo)

    # Bottom home indicator bar
    draw_rect(buf, w, h, 125, 22, 265, 30, (0.7, 0.75, 0.85, 1.0))

    img = bpy.data.images.new("UI_Phone_Notif", width=w, height=h, alpha=True)
    img.pixels.foreach_set(buf)
    path = os.path.join(TEX_DIR, "phone_notif.png")
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()
    return img


# ==============================================================================
# SCENE & MATERIALS
# ==============================================================================
def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.render.fps_base = 1.0
    for engine in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            scene.render.engine = engine
            break
        except TypeError:
            continue
    scene.eevee.taa_render_samples = 20
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.05

    world = bpy.data.worlds.new("World_Night_Bedroom")
    scene.world = world
    if world.node_tree is None:
        world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.015, 0.022, 0.042, 1.0)
    bg.inputs["Strength"].default_value = 0.25
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def make_collection(name, parent=None):
    col = bpy.data.collections.new(name)
    if parent is None:
        bpy.context.scene.collection.children.link(col)
    else:
        parent.children.link(col)
    return col


def link_to_col(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def set_input_safe(node, names, value):
    for n in names:
        if n in node.inputs:
            node.inputs[n].default_value = value
            return


def make_procedural_mat(
    name,
    color_a,
    color_b,
    roughness=0.72,
    bump_strength=0.04,
    use_wave=False,
    wave_scale=18.0,
    wave_mix=0.35,
    metallic=0.0,
):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 24.0
    noise.inputs["Detail"].default_value = 6.0

    mix_col = nt.nodes.new("ShaderNodeMix")
    mix_col.data_type = "RGBA"
    mix_col.inputs["A"].default_value = (*color_a, 1.0)
    mix_col.inputs["B"].default_value = (*color_b, 1.0)

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = 0.35

    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.42

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_strength
    bump.inputs["Distance"].default_value = 0.004

    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
    if use_wave:
        wave = nt.nodes.new("ShaderNodeTexWave")
        wave.inputs["Scale"].default_value = wave_scale
        wave.inputs["Distortion"].default_value = 4.5
        wave.inputs["Detail"].default_value = 4.0
        nt.links.new(tex_coord.outputs["Object"], wave.inputs["Vector"])
        mix_fac = nt.nodes.new("ShaderNodeMix")
        mix_fac.data_type = "FLOAT"
        mix_fac.inputs["Factor"].default_value = wave_mix
        nt.links.new(noise.outputs["Fac"], mix_fac.inputs["A"])
        nt.links.new(wave.outputs["Fac"], mix_fac.inputs["B"])
        nt.links.new(mix_fac.outputs["Result"], mix_col.inputs["Factor"])
        nt.links.new(mix_fac.outputs["Result"], bump.inputs["Height"])
    else:
        nt.links.new(noise.outputs["Fac"], mix_col.inputs["Factor"])
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])

    nt.links.new(mix_col.outputs["Result"], mix_ao.inputs["A"])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs["B"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_emissive_mat(name, color, strength=2.2):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    set_input_safe(bsdf, ["Emission Color", "Emission"], (*color, 1.0))
    set_input_safe(bsdf, ["Emission Strength"], strength)
    bsdf.inputs["Roughness"].default_value = 0.35
    return mat


def make_oled_screen_mat(name, image, strength=1.55):
    # OLED Anti-Glare Guardrail
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.0, 0.0, 0.0, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.25
    set_input_safe(bsdf, ["Specular IOR Level", "Specular"], 0.02)
    set_input_safe(bsdf, ["Coat Weight", "Clearcoat"], 0.0)
    set_input_safe(bsdf, ["Emission Strength"], strength)

    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = image
    tex.extension = "CLIP"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def add_bevel(obj, width=0.015, segments=3):
    mod = obj.modifiers.new("Bevel", "BEVEL")
    mod.width = width
    mod.segments = segments
    for p in obj.data.polygons:
        p.use_smooth = True


def add_subsurf(obj, level=2):
    mod = obj.modifiers.new("Subsurf", "SUBSURF")
    mod.levels = level
    mod.render_levels = level
    for p in obj.data.polygons:
        p.use_smooth = True


def add_box(name, loc, scale, mat, col, bevel=0.012, subsurf=0, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(mat)
    if bevel > 0:
        add_bevel(obj, bevel, 3)
    if subsurf > 0:
        add_subsurf(obj, subsurf)
    link_to_col(obj, col)
    return obj


def build_bedroom():
    col_room = make_collection("Set_Bedroom_Master")
    col_arch = make_collection("Bedroom_Architecture", col_room)
    col_furn = make_collection("Bedroom_Furniture", col_room)
    col_props = make_collection("Bedroom_Props", col_room)
    col_lights = make_collection("Bedroom_Lights", col_room)

    # Generate UI textures
    img_clock = generate_clock_0300_texture()
    img_phone = generate_phone_notif_texture()

    # Materials
    mat_floor = make_procedural_mat("Mat_Wood_Floor", (0.14, 0.09, 0.06), (0.10, 0.065, 0.042), roughness=0.58, bump_strength=0.04, use_wave=True, wave_scale=16.0, wave_mix=0.40)
    mat_wall_upper = make_procedural_mat("Mat_Wall_Upper", (0.14, 0.17, 0.23), (0.12, 0.15, 0.20), roughness=0.82, bump_strength=0.025)
    mat_wall_lower = make_procedural_mat("Mat_Wall_Wainscot", (0.08, 0.10, 0.14), (0.07, 0.09, 0.12), roughness=0.72, bump_strength=0.02)
    mat_trim = make_procedural_mat("Mat_Wall_Trim", (0.20, 0.22, 0.26), (0.17, 0.19, 0.23), roughness=0.65, bump_strength=0.018)
    mat_wood_dark = make_procedural_mat("Mat_Wood_Furniture", (0.15, 0.095, 0.062), (0.125, 0.078, 0.050), roughness=0.55, bump_strength=0.022, use_wave=True, wave_scale=22.0, wave_mix=0.25)
    mat_mattress = make_procedural_mat("Mat_Mattress", (0.78, 0.76, 0.72), (0.72, 0.70, 0.66), roughness=0.88, bump_strength=0.035)
    mat_blanket = make_procedural_mat("Mat_Blanket_Navy", (0.14, 0.22, 0.36), (0.11, 0.18, 0.30), roughness=0.88, bump_strength=0.055)
    mat_cuff = make_procedural_mat("Mat_Blanket_Cuff", (0.84, 0.80, 0.74), (0.78, 0.74, 0.68), roughness=0.86, bump_strength=0.045)
    mat_pillow = make_procedural_mat("Mat_Pillow", (0.86, 0.84, 0.80), (0.80, 0.78, 0.74), roughness=0.86, bump_strength=0.035)
    mat_curtain = make_procedural_mat("Mat_Curtain", (0.17, 0.21, 0.28), (0.13, 0.16, 0.23), roughness=0.90, bump_strength=0.05)
    mat_rug = make_procedural_mat("Mat_Rug", (0.22, 0.18, 0.16), (0.17, 0.14, 0.12), roughness=0.92, bump_strength=0.07)
    mat_lamp_shade = make_emissive_mat("Mat_Lamp_Shade_Warm", (1.0, 0.76, 0.44), strength=2.4)
    mat_metal = make_procedural_mat("Mat_Dark_Metal", (0.14, 0.14, 0.17), (0.10, 0.10, 0.13), roughness=0.32, bump_strength=0.015, metallic=0.82)
    mat_mug = make_procedural_mat("Mat_Coffee_Mug", (0.85, 0.81, 0.75), (0.78, 0.74, 0.68), roughness=0.30, bump_strength=0.012)
    mat_coffee = make_procedural_mat("Mat_Coffee_Liquid", (0.08, 0.04, 0.02), (0.05, 0.025, 0.01), roughness=0.18, bump_strength=0.005)
    mat_ac = make_procedural_mat("Mat_AC_White", (0.82, 0.84, 0.86), (0.76, 0.78, 0.80), roughness=0.45, bump_strength=0.01)
    mat_ac_led = make_emissive_mat("Mat_AC_LED", (0.2, 0.95, 0.4), strength=1.2)
    mat_pot = make_procedural_mat("Mat_Clay_Pot", (0.62, 0.34, 0.22), (0.54, 0.28, 0.18), roughness=0.75, bump_strength=0.04)
    mat_leaf = make_procedural_mat("Mat_Clay_Leaf", (0.18, 0.42, 0.24), (0.13, 0.34, 0.18), roughness=0.68, bump_strength=0.03)
    mat_book1 = make_procedural_mat("Mat_Book_Red", (0.55, 0.18, 0.18), (0.45, 0.14, 0.14), roughness=0.72, bump_strength=0.02)
    mat_book2 = make_procedural_mat("Mat_Book_Gold", (0.72, 0.54, 0.20), (0.62, 0.44, 0.16), roughness=0.72, bump_strength=0.02)
    mat_book3 = make_procedural_mat("Mat_Book_Teal", (0.16, 0.40, 0.44), (0.12, 0.32, 0.36), roughness=0.72, bump_strength=0.02)
    mat_slipper = make_procedural_mat("Mat_Slipper", (0.36, 0.42, 0.52), (0.28, 0.34, 0.44), roughness=0.85, bump_strength=0.04)
    mat_laptop_scr = make_emissive_mat("Mat_Laptop_Screen", (0.18, 0.28, 0.48), strength=0.9)

    mat_clock_oled = make_oled_screen_mat("Mat_Clock_OLED", img_clock, strength=1.6)
    mat_phone_oled = make_oled_screen_mat("Mat_Phone_OLED", img_phone, strength=1.55)

    # Poster Materials
    mat_poster_bg = make_procedural_mat("Mat_Poster_Sky", (0.06, 0.08, 0.16), (0.04, 0.06, 0.12), roughness=0.78, bump_strength=0.015)
    mat_poster_hill1 = make_procedural_mat("Mat_Poster_Hill1", (0.14, 0.20, 0.30), (0.11, 0.16, 0.25), roughness=0.75, bump_strength=0.015)
    mat_poster_hill2 = make_procedural_mat("Mat_Poster_Hill2", (0.22, 0.28, 0.38), (0.18, 0.24, 0.34), roughness=0.75, bump_strength=0.015)
    mat_poster_moon = make_emissive_mat("Mat_Poster_Moon", (0.98, 0.86, 0.58), strength=1.1)

    # 1. Floor, Rug, Walls, Wainscoting
    add_box("Bedroom_Floor", (0.0, 0.0, -0.05), (5.2, 5.2, 0.10), mat_floor, col_arch, bevel=0.0)
    add_box("Bedroom_Rug", (0.0, -0.35, 0.008), (2.4, 1.6, 0.016), mat_rug, col_arch, bevel=0.005)
    add_box("Wall_Back", (0.0, 1.85, 1.65), (5.2, 0.12, 3.3), mat_wall_upper, col_arch, bevel=0.0)
    add_box("Wall_Left", (-2.25, 0.0, 1.65), (0.12, 5.2, 3.3), mat_wall_upper, col_arch, bevel=0.0)
    add_box("Wall_Right", (2.25, 0.0, 1.65), (0.12, 5.2, 3.3), mat_wall_upper, col_arch, bevel=0.0)
    add_box("Bedroom_Ceiling", (0.0, 0.0, 3.30), (5.2, 5.2, 0.12), mat_wall_upper, col_arch, bevel=0.0)

    add_box("Wainscot_Back", (0.0, 1.77, 0.48), (4.6, 0.04, 0.96), mat_wall_lower, col_arch, bevel=0.005)
    add_box("Baseboard_Back", (0.0, 1.74, 0.07), (4.6, 0.05, 0.14), mat_trim, col_arch, bevel=0.006)
    add_box("DadoRail_Back", (0.0, 1.74, 0.97), (4.6, 0.06, 0.05), mat_trim, col_arch, bevel=0.006)
    for px in (-1.8, -0.9, 0.0, 0.9, 1.8):
        add_box(f"Pilaster_Back_{px:.1f}", (px, 1.75, 0.50), (0.06, 0.05, 0.86), mat_trim, col_arch, bevel=0.005)

    add_box("Wainscot_Left", (-2.17, 0.0, 0.48), (0.04, 4.6, 0.96), mat_wall_lower, col_arch, bevel=0.005)
    add_box("Baseboard_Left", (-2.14, 0.0, 0.07), (0.05, 4.6, 0.14), mat_trim, col_arch, bevel=0.006)
    add_box("DadoRail_Left", (-2.14, 0.0, 0.97), (0.06, 4.6, 0.05), mat_trim, col_arch, bevel=0.006)

    # Window + Curtains
    mat_moon_glass = make_emissive_mat("Mat_Window_Moonlight", (0.38, 0.56, 0.92), strength=1.4)
    add_box("Window_Glass", (-2.16, 0.45, 1.75), (0.03, 1.20, 1.30), mat_moon_glass, col_arch, bevel=0.0)
    add_box("Window_Frame_Top", (-2.12, 0.45, 2.42), (0.09, 1.32, 0.07), mat_trim, col_arch, bevel=0.008)
    add_box("Window_Frame_Bot", (-2.12, 0.45, 1.08), (0.11, 1.36, 0.08), mat_trim, col_arch, bevel=0.008)
    add_box("Window_Mullion_V", (-2.13, 0.45, 1.75), (0.06, 0.04, 1.30), mat_trim, col_arch, bevel=0.004)
    add_box("Window_Mullion_H", (-2.13, 0.45, 1.75), (0.06, 1.22, 0.04), mat_trim, col_arch, bevel=0.004)
    add_box("Curtain_Left", (-2.04, -0.22, 1.72), (0.10, 0.28, 1.55), mat_curtain, col_arch, bevel=0.025)
    add_box("Curtain_Right", (-2.04, 1.12, 1.72), (0.10, 0.28, 1.55), mat_curtain, col_arch, bevel=0.025)

    # 2. Bed
    add_box("Bed_Headboard", (-0.15, 1.62, 0.68), (1.42, 0.09, 1.15), mat_wood_dark, col_furn, bevel=0.022)
    add_box("Bed_Frame", (-0.15, 0.62, 0.22), (1.38, 2.02, 0.24), mat_wood_dark, col_furn, bevel=0.015)
    for lx in (-0.78, 0.48):
        for ly in (-0.32, 1.54):
            add_box(f"Bed_Leg_{lx:.2f}_{ly:.2f}", (lx, ly, 0.08), (0.08, 0.08, 0.16), mat_wood_dark, col_furn, bevel=0.008)
    add_box("Bed_Mattress", (-0.15, 0.62, 0.42), (1.30, 1.94, 0.24), mat_mattress, col_furn, bevel=0.055, subsurf=1)
    add_box("Bed_Blanket", (-0.15, 0.30, 0.555), (1.36, 1.34, 0.13), mat_blanket, col_furn, bevel=0.055, subsurf=2)
    add_box("Bed_Blanket_Cuff", (-0.15, 0.94, 0.575), (1.37, 0.26, 0.135), mat_cuff, col_furn, bevel=0.055, subsurf=2)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=18, radius=1.0, location=(-0.15, 1.30, 0.60))
    pillow = bpy.context.active_object
    pillow.name = "Bed_Pillow"
    pillow.scale = (0.38, 0.22, 0.095)
    pillow.data.materials.append(mat_pillow)
    add_subsurf(pillow, 2)
    link_to_col(pillow, col_furn)

    # 3. Nightstand / Nakas
    add_box("Nightstand_Body", (0.92, 1.36, 0.34), (0.56, 0.48, 0.52), mat_wood_dark, col_furn, bevel=0.015)
    add_box("Nightstand_Top", (0.92, 1.36, 0.61), (0.62, 0.54, 0.04), mat_wood_dark, col_furn, bevel=0.010)
    add_box("Nightstand_Drawer", (0.92, 1.11, 0.42), (0.48, 0.03, 0.18), mat_wood_dark, col_furn, bevel=0.006)
    add_box("Nightstand_Knob", (0.92, 1.08, 0.42), (0.04, 0.04, 0.04), mat_metal, col_furn, bevel=0.010)

    # 4. Hero Props on Nightstand (Upgraded with 1:1 UV OLED Screens)
    # Lamp
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.075, depth=0.04, location=(1.06, 1.46, 0.65))
    o = bpy.context.active_object; o.name = "Lamp_Base"; o.data.materials.append(mat_metal); link_to_col(o, col_props)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.015, depth=0.22, location=(1.06, 1.46, 0.77))
    o = bpy.context.active_object; o.name = "Lamp_Stem"; o.data.materials.append(mat_metal); link_to_col(o, col_props)
    bpy.ops.mesh.primitive_cone_add(vertices=28, radius1=0.14, radius2=0.09, depth=0.20, location=(1.06, 1.46, 0.94))
    o = bpy.context.active_object; o.name = "Lamp_Shade"; o.data.materials.append(mat_lamp_shade); link_to_col(o, col_props)

    # Alarm Clock with 03:00 1:1 UV Plane
    clock_rot = (0.0, 0.0, math.radians(-16))
    add_box("Alarm_Clock_Body", (0.74, 1.42, 0.68), (0.145, 0.07, 0.09), mat_metal, col_props, bevel=0.010, rot=clock_rot)
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.730, 1.383, 0.68), rotation=(math.radians(90), 0.0, math.radians(-16)))
    c_scr = bpy.context.active_object
    c_scr.name = "Alarm_Clock_Screen"
    c_scr.scale = (0.12, 0.06, 1.0)
    c_scr.data.materials.append(mat_clock_oled)
    link_to_col(c_scr, col_props)

    # Coffee Mug + Dark Coffee Surface inside
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.042, depth=0.095, location=(0.80, 1.21, 0.678))
    mug = bpy.context.active_object; mug.name = "Coffee_Mug"; mug.data.materials.append(mat_mug); add_bevel(mug, 0.006, 2); link_to_col(mug, col_props)
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.036, depth=0.006, location=(0.80, 1.21, 0.724))
    cof = bpy.context.active_object; cof.name = "Coffee_Surface"; cof.data.materials.append(mat_coffee); link_to_col(cof, col_props)

    # Smartphone with 1:1 UV Notification Plane
    phone_rot = (0.0, 0.0, math.radians(14))
    add_box("Phone_Body", (1.03, 1.22, 0.636), (0.074, 0.152, 0.010), mat_metal, col_props, bevel=0.003, rot=phone_rot)
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(1.03, 1.22, 0.6425), rotation=phone_rot)
    p_scr = bpy.context.active_object
    p_scr.name = "Phone_Screen"
    p_scr.scale = (0.066, 0.140, 1.0)
    p_scr.data.materials.append(mat_phone_oled)
    link_to_col(p_scr, col_props)

    # 5. NEW ADDITIONS: Wall Shelf + Books + Clay Potted Plant (Above Nightstand)
    add_box("Wall_Shelf", (0.96, 1.66, 1.52), (0.68, 0.22, 0.035), mat_wood_dark, col_furn, bevel=0.006)
    # 3 Clay Books standing on left side of shelf
    add_box("Book_1", (0.72, 1.66, 1.63), (0.045, 0.15, 0.18), mat_book1, col_props, bevel=0.005)
    add_box("Book_2", (0.77, 1.66, 1.62), (0.042, 0.14, 0.16), mat_book2, col_props, bevel=0.005)
    add_box("Book_3", (0.83, 1.66, 1.625), (0.044, 0.145, 0.17), mat_book3, col_props, bevel=0.005, rot=(0, math.radians(10), 0))
    # Small Clay Potted Plant on right side of shelf
    bpy.ops.mesh.primitive_cone_add(vertices=20, radius1=0.048, radius2=0.062, depth=0.10, location=(1.12, 1.66, 1.59))
    pot = bpy.context.active_object; pot.name = "Clay_Plant_Pot"; pot.data.materials.append(mat_pot); add_bevel(pot, 0.005, 2); link_to_col(pot, col_props)
    for i, ang in enumerate((0, 75, 150, 225, 300)):
        rad = math.radians(ang)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=1.0, location=(1.12 + math.cos(rad)*0.04, 1.66 + math.sin(rad)*0.04, 1.68 + (i % 2)*0.025))
        leaf = bpy.context.active_object
        leaf.name = f"Clay_Leaf_{i}"
        leaf.scale = (0.032, 0.022, 0.065)
        leaf.rotation_euler = (math.radians(28), math.radians(18), rad)
        leaf.data.materials.append(mat_leaf)
        add_subsurf(leaf, 1)
        link_to_col(leaf, col_props)

    # 6. NEW ADDITION: Wall AC Unit (Top Left Back Wall)
    add_box("Wall_AC_Body", (-1.18, 1.68, 2.52), (0.86, 0.22, 0.26), mat_ac, col_props, bevel=0.025)
    add_box("Wall_AC_Vent", (-1.18, 1.565, 2.45), (0.76, 0.02, 0.045), mat_metal, col_props, bevel=0.004)
    add_box("Wall_AC_LED", (-0.82, 1.565, 2.53), (0.025, 0.01, 0.012), mat_ac_led, col_props, bevel=0.002)

    # 7. NEW ADDITION: Bedroom Slippers on Rug near Bed
    for sx, name in ((0.64, "Slipper_L"), (0.78, "Slipper_R")):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=1.0, location=(sx, 0.28, 0.032))
        sl = bpy.context.active_object
        sl.name = name
        sl.scale = (0.055, 0.125, 0.026)
        sl.rotation_euler = (0.0, 0.0, math.radians(-12 if name == "Slipper_L" else -4))
        sl.data.materials.append(mat_slipper)
        add_subsurf(sl, 1)
        link_to_col(sl, col_props)

    # 8. NEW ADDITION: Study Desk + Laptop + Chair (Left Wall)
    add_box("Study_Desk_Top", (-1.78, -0.68, 0.74), (0.62, 1.08, 0.04), mat_wood_dark, col_furn, bevel=0.008)
    for dx in (-2.04, -1.52):
        for dy in (-1.16, -0.20):
            add_box(f"Desk_Leg_{dx:.2f}_{dy:.2f}", (dx, dy, 0.36), (0.045, 0.045, 0.72), mat_wood_dark, col_furn, bevel=0.005)
    # Laptop on Desk
    add_box("Laptop_Base", (-1.78, -0.68, 0.77), (0.24, 0.34, 0.015), mat_metal, col_props, bevel=0.003)
    add_box("Laptop_Lid", (-1.90, -0.68, 0.88), (0.012, 0.34, 0.22), mat_metal, col_props, bevel=0.003, rot=(0, math.radians(-12), 0))
    add_box("Laptop_Screen", (-1.892, -0.68, 0.88), (0.004, 0.31, 0.19), mat_laptop_scr, col_props, bevel=0.0, rot=(0, math.radians(-12), 0))
    # Study Chair facing desk (-X)
    add_box("Chair_Seat", (-1.22, -0.68, 0.44), (0.42, 0.42, 0.05), mat_wood_dark, col_furn, bevel=0.012)
    add_box("Chair_Back", (-1.03, -0.68, 0.68), (0.05, 0.40, 0.46), mat_wood_dark, col_furn, bevel=0.012)
    for cx in (-1.40, -1.04):
        for cy in (-0.86, -0.50):
            add_box(f"Chair_Leg_{cx:.2f}_{cy:.2f}", (cx, cy, 0.22), (0.035, 0.035, 0.44), mat_wood_dark, col_furn, bevel=0.004)

    # 9. Wall Poster
    add_box("Wall_Poster_Frame", (-0.15, 1.76, 1.85), (0.64, 0.04, 0.82), mat_wood_dark, col_props, bevel=0.008)
    add_box("Wall_Poster_Bg", (-0.15, 1.735, 1.85), (0.56, 0.012, 0.74), mat_poster_bg, col_props, bevel=0.0)
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.095, depth=0.01, location=(-0.29, 1.725, 2.04), rotation=(math.radians(90), 0, 0))
    o = bpy.context.active_object; o.name = "Poster_Moon"; o.data.materials.append(mat_poster_moon); link_to_col(o, col_props)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1.0, location=(-0.24, 1.728, 1.62))
    o = bpy.context.active_object; o.name = "Poster_Hill_1"; o.scale = (0.20, 0.012, 0.14); o.data.materials.append(mat_poster_hill2); link_to_col(o, col_props)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1.0, location=(-0.03, 1.724, 1.58))
    o = bpy.context.active_object; o.name = "Poster_Hill_2"; o.scale = (0.18, 0.012, 0.11); o.data.materials.append(mat_poster_hill1); link_to_col(o, col_props)

    # 10. Lighting
    l_lamp_data = bpy.data.lights.new("Light_Nightstand_Warm", type="POINT")
    l_lamp_data.energy = 42.0
    l_lamp_data.color = (1.0, 0.72, 0.42)
    l_lamp_data.shadow_soft_size = 0.18
    l_lamp = bpy.data.objects.new("Light_Nightstand_Warm", l_lamp_data)
    l_lamp.location = (1.06, 1.46, 0.90)
    link_to_col(l_lamp, col_lights)

    l_moon_data = bpy.data.lights.new("Light_Window_Moon", type="AREA")
    l_moon_data.energy = 95.0
    l_moon_data.size = 1.1
    l_moon_data.color = (0.45, 0.68, 1.0)
    l_moon = bpy.data.objects.new("Light_Window_Moon", l_moon_data)
    l_moon.location = (-1.95, 0.45, 1.80)
    l_moon.rotation_euler = (math.radians(65), 0.0, math.radians(-80))
    link_to_col(l_moon, col_lights)

    l_fill_data = bpy.data.lights.new("Light_Soft_Fill", type="AREA")
    l_fill_data.energy = 26.0
    l_fill_data.size = 2.4
    l_fill_data.color = (0.65, 0.74, 0.92)
    l_fill = bpy.data.objects.new("Light_Soft_Fill", l_fill_data)
    l_fill.location = (0.4, -1.6, 2.3)
    l_fill.rotation_euler = (math.radians(52), 0.0, math.radians(15))
    link_to_col(l_fill, col_lights)

    # Cameras for QA
    cam_wide_d = bpy.data.cameras.new("QA_Cam_Wide")
    cam_wide_d.lens = 24.0
    cam_wide = bpy.data.objects.new("QA_Cam_Wide", cam_wide_d)
    cam_wide.location = (0.45, -2.55, 1.52)
    cam_wide.rotation_euler = (math.radians(78), 0.0, math.radians(8))
    link_to_col(cam_wide, col_room)

    cam_cu_d = bpy.data.cameras.new("QA_Cam_Nightstand")
    cam_cu_d.lens = 45.0
    cam_cu = bpy.data.objects.new("QA_Cam_Nightstand", cam_cu_d)
    cam_cu.location = (0.86, 0.56, 1.02)
    cam_cu.rotation_euler = (math.radians(62), 0.0, math.radians(-4))
    link_to_col(cam_cu, col_room)

    return cam_wide, cam_cu


def safe_render_png(filepath):
    tmp_path = filepath + ".tmp.png"
    bpy.context.scene.render.filepath = tmp_path
    bpy.ops.render.render(write_still=True)
    if os.path.exists(tmp_path):
        os.replace(tmp_path, filepath)


def main():
    reset_scene()
    cam_wide, cam_cu = build_bedroom()

    bpy.context.scene.camera = cam_wide
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    safe_render_png(QA_WIDE_OUT)

    bpy.context.scene.camera = cam_cu
    safe_render_png(QA_CLOSEUP_OUT)

    print(f"[OK] Upgraded bedroom set : {BLEND_OUT}")
    print(f"[OK] QA Wide              : {QA_WIDE_OUT}")
    print(f"[OK] QA Close-up Nakas    : {QA_CLOSEUP_OUT}")


if __name__ == "__main__":
    main()
