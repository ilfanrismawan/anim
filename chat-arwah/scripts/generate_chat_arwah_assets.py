import bpy
import math
import os

# ==========================================
# KONFIGURASI OUTPUT
# ==========================================
OUTPUT_DIR = os.path.abspath("./assets_chat_arwah")
os.makedirs(OUTPUT_DIR, exist_ok=True)
USE_VOLUME_HAZE = False  # WAJIB False di EEVEE 5.2 agar bebas artefak bintik/garis biru


# ==========================================
# HELPER KOMPATIBILITAS BLENDER 4.x / 5.x
# ==========================================
def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def set_eevee_engine(scene):
    for engine in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            scene.render.engine = engine
            break
        except TypeError:
            continue


def set_smooth(obj):
    if obj and obj.type == "MESH":
        for poly in obj.data.polygons:
            poly.use_smooth = True


def add_bevel(obj, width=0.005, segments=2):
    mod = obj.modifiers.new(name="Bevel", type="BEVEL")
    mod.width = width
    mod.segments = segments


def create_collection(name, parent=None):
    col = bpy.data.collections.new(name)
    if parent is None:
        bpy.context.scene.collection.children.link(col)
    else:
        parent.children.link(col)
    return col


def link_to_collection(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def add_box(name, size, location, col, mat=None, bevel=0.0, rot_deg=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size[0], size[1], size[2])
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    if bevel > 0:
        add_bevel(obj, width=bevel, segments=2)
    if mat:
        obj.data.materials.append(mat)
    link_to_collection(obj, col)
    return obj


def add_cyl(name, radius, depth, location, col, mat=None, rot_deg=(0, 0, 0), verts=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    set_smooth(obj)
    if mat:
        obj.data.materials.append(mat)
    link_to_collection(obj, col)
    return obj


def add_sphere(name, radius, scale, location, col, mat=None, rot_deg=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=radius, location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    set_smooth(obj)
    if mat:
        obj.data.materials.append(mat)
    link_to_collection(obj, col)
    return obj


def export_collection_blend(col, filename):
    filepath = os.path.join(OUTPUT_DIR, filename)
    bpy.data.libraries.write(filepath, {col}, fake_user=True)
    print(f"[OK] Exported: {filepath}")


# ==========================================
# MATERIAL PROSEDURAL (SHADER NODES)
# ==========================================
def make_pbr_mat(name, base_color=(0.5, 0.5, 0.5, 1.0), roughness=0.5,
                 metallic=0.0, coat=0.0, specular=0.5,
                 emission_color=None, emission_strength=0.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = base_color
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = specular
        if coat > 0 and "Coat Weight" in bsdf.inputs:
            bsdf.inputs["Coat Weight"].default_value = coat
        if emission_color and "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = emission_color
            bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def make_wood_mat(name, color_dark=(0.045, 0.025, 0.015, 1), color_light=(0.11, 0.065, 0.035, 1),
                  roughness=0.48, grain_scale=6.0, bump_strength=0.12):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (1.5, 12.0, 1.5)

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = grain_scale
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.65

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = color_dark
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = color_light

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_strength
    bump.inputs["Distance"].default_value = 0.008

    nt.links.new(tex_coord.outputs["Object"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    bsdf.inputs["Roughness"].default_value = roughness
    return mat


def make_plaster_wall_mat(name="Wall_Plaster", col_a=(0.11, 0.12, 0.145, 1), col_b=(0.17, 0.185, 0.215, 1)):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 4.5
    noise.inputs["Detail"].default_value = 10.0
    noise.inputs["Roughness"].default_value = 0.72

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.3
    ramp.color_ramp.elements[0].color = col_a
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = col_b

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.08
    bump.inputs["Distance"].default_value = 0.006

    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.88
    return mat


def make_fabric_mat(name, col_a=(0.08, 0.10, 0.14, 1), col_b=(0.14, 0.17, 0.22, 1), scale=18.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 6.0

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = col_a
    ramp.color_ramp.elements[1].color = col_b

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.14
    bump.inputs["Distance"].default_value = 0.005

    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.92
    return mat


# ==========================================
# 1. SMARTPHONE NATURAL TITANIUM + LAYAR ANTI-GLARE
# ==========================================
def build_smartphone(location=(0, 0, 0)):
    col = create_collection("Asset_Smartphone")
    # Frame Titanium cerah & metalik agar siluet bodi HP jelas di ruangan gelap
    mat_frame = make_pbr_mat("Phone_Titanium_Frame", (0.64, 0.66, 0.70, 1), roughness=0.26, metallic=0.88)
    mat_back = make_pbr_mat("Phone_Back_Glass", (0.16, 0.17, 0.20, 1), roughness=0.30, metallic=0.15, coat=0.6)
    mat_bezel = make_pbr_mat("Phone_Bezel", (0.012, 0.012, 0.015, 1), roughness=0.22, specular=0.25)

    # ANTI-GLARE SCREEN: Base Color hampir hitam + Specular 0.04 + Coat 0.0
    # Teks UI hanya datang dari Emission Color -> 0% terbakar pantulan lampu!
    mat_screen = make_pbr_mat(
        "Phone_Screen_UI",
        base_color=(0.010, 0.012, 0.016, 1),
        roughness=0.52,
        metallic=0.0,
        coat=0.0,
        specular=0.04,
        emission_color=(0.30, 0.55, 0.95, 1),
        emission_strength=1.55,
    )
    mat_cam = make_pbr_mat("Phone_Camera", (0.28, 0.30, 0.34, 1), roughness=0.22, metallic=0.85)
    mat_lens = make_pbr_mat("Phone_Lens", (0.02, 0.04, 0.09, 1), roughness=0.04, metallic=0.6, coat=1.0)

    root = bpy.data.objects.new("Smartphone_Root", None)
    root.location = location
    col.objects.link(root)

    # Bodi utama titanium + bezel tegas
    body = add_box("Phone_Body", (0.078, 0.156, 0.0095), (0, 0, 0), col, mat_frame, bevel=0.0042)
    back_glass = add_box("Phone_Back", (0.074, 0.152, 0.0012), (0, 0, -0.0044), col, mat_back, bevel=0.001)
    bezel = add_box("Phone_Bezel", (0.073, 0.150, 0.0014), (0, 0, 0.0044), col, mat_bezel, bevel=0.001)

    # Layar Plane UV 1:1 penuh
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0, 0, 0.0052))
    screen = bpy.context.active_object
    screen.name = "Phone_Screen"
    screen.scale = (0.066, 0.140, 1.0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    screen.data.materials.append(mat_screen)
    link_to_collection(screen, col)

    # Tombol samping kanan & kiri + speaker grille bawah
    btn_pwr = add_box("Phone_PowerBtn", (0.0028, 0.018, 0.0036), (0.0395, 0.018, 0), col, mat_frame, bevel=0.0008)
    btn_vol1 = add_box("Phone_VolUp", (0.0028, 0.013, 0.0036), (-0.0395, 0.024, 0), col, mat_frame, bevel=0.0008)
    btn_vol2 = add_box("Phone_VolDn", (0.0028, 0.013, 0.0036), (-0.0395, 0.006, 0), col, mat_frame, bevel=0.0008)
    port_usb = add_box("Phone_USB", (0.010, 0.001, 0.003), (0, -0.0782, 0), col, mat_bezel)

    # Modul kamera belakang (3 lensa iPhone)
    cam_bump = add_box("Phone_CamBump", (0.031, 0.031, 0.0025), (-0.018, 0.054, -0.0052), col, mat_cam, bevel=0.0025)
    lenses = [
        add_cyl("Lens_1", 0.0058, 0.0022, (-0.024, 0.060, -0.0066), col, mat_lens),
        add_cyl("Lens_2", 0.0058, 0.0022, (-0.024, 0.048, -0.0066), col, mat_lens),
        add_cyl("Lens_3", 0.0058, 0.0022, (-0.012, 0.054, -0.0066), col, mat_lens),
    ]

    for part in [body, back_glass, bezel, screen, btn_pwr, btn_vol1, btn_vol2, port_usb, cam_bump] + lenses:
        part.parent = root

    export_collection_blend(col, "smartphone.blend")
    return col, root


# ==========================================
# 2. TANGAN PENGGENGGAM SAMPING (MENEMPEL KE SMARTPHONE, TIDAK NUTUP LAYAR!)
# ==========================================
def build_gripping_hands(phone_root):
    col = create_collection("Asset_CharacterHands")
    # Warna kulit & hoodie gelap matte agar tidak silau putih di ruangan gelap
    mat_skin = make_pbr_mat("Hand_Skin_Moody", (0.055, 0.036, 0.028, 1), roughness=0.90, specular=0.06)
    mat_sleeve = make_fabric_mat("Hand_Sleeve", (0.010, 0.012, 0.018, 1), (0.020, 0.024, 0.034, 1), scale=18.0)

    hands_root = bpy.data.objects.new("Phone_Hands_Root", None)
    hands_root.parent = phone_root
    col.objects.link(hands_root)

    parts = []
    for side, sx in [("L", -1), ("R", 1)]:
        # Telapak, pergelangan & lengan saling menyambung rapat (0 celah melayang!)
        palm = add_box(f"Palm_{side}", (0.022, 0.074, 0.022), (sx * 0.045, -0.036, -0.010), col, mat_skin, bevel=0.008, rot_deg=(0, sx * 8, sx * -4))
        wrist = add_cyl(f"Wrist_{side}", 0.017, 0.075, (sx * 0.052, -0.092, -0.016), col, mat_skin, rot_deg=(84, 0, sx * -12))
        sleeve = add_cyl(f"Sleeve_{side}", 0.029, 0.280, (sx * 0.078, -0.228, -0.036), col, mat_sleeve, rot_deg=(82, 0, sx * -14))

        # Ibu jari & jari penyangga rapat di sisi/belakang frame Titanium
        thumb = add_cyl(f"Thumb_{side}", 0.0068, 0.038, (sx * 0.040, -0.020, 0.002), col, mat_skin, rot_deg=(84, 0, sx * 10))
        thumb_tip = add_sphere(f"ThumbTip_{side}", 0.0068, (0.95, 1.1, 0.85), (sx * 0.038, -0.002, 0.004), col, mat_skin)

        f1 = add_cyl(f"Finger1_{side}", 0.0062, 0.044, (sx * 0.028, -0.010, -0.013), col, mat_skin, rot_deg=(0, 90, sx * 8))
        f2 = add_cyl(f"Finger2_{side}", 0.0062, 0.046, (sx * 0.028, -0.027, -0.013), col, mat_skin, rot_deg=(0, 90, sx * 4))
        f3 = add_cyl(f"Finger3_{side}", 0.0058, 0.042, (sx * 0.029, -0.043, -0.013), col, mat_skin, rot_deg=(0, 90, 0))

        parts.extend([palm, wrist, sleeve, thumb, thumb_tip, f1, f2, f3])

    for p in parts:
        p.parent = hands_root

    export_collection_blend(col, "gripping_hands.blend")
    return col, hands_root


# ==========================================
# 3. LEMARI BAJU BERPANEL (ENGSEL PIVOT + DETAIL)
# ==========================================
def build_wardrobe(location=(-1.25, 1.55, 0)):
    col = create_collection("Asset_Wardrobe")
    mat_wood = make_wood_mat("Wardrobe_Wood", (0.045, 0.024, 0.014, 1), (0.095, 0.055, 0.030, 1), roughness=0.52)
    mat_trim = make_wood_mat("Wardrobe_Trim", (0.03, 0.016, 0.01, 1), (0.065, 0.036, 0.02, 1), roughness=0.45)
    mat_inside = make_pbr_mat("Wardrobe_Void", (0.002, 0.002, 0.003, 1), roughness=0.98)
    mat_handle = make_pbr_mat("Metal_Handle", (0.28, 0.25, 0.20, 1), roughness=0.30, metallic=0.92)
    mat_hanger = make_pbr_mat("Cloth_Dark", (0.012, 0.012, 0.016, 1), roughness=0.95)

    root = bpy.data.objects.new("Wardrobe_Root", None)
    root.location = location
    col.objects.link(root)

    w, d, h, t = 1.15, 0.56, 2.05, 0.032
    parts = [
        add_box("Wardrobe_Back", (w, t, h), (0, d/2 - t/2, h/2), col, mat_inside),
        add_box("Wardrobe_Left", (t, d, h), (-w/2 + t/2, 0, h/2), col, mat_wood, bevel=0.004),
        add_box("Wardrobe_Right", (t, d, h), (w/2 - t/2, 0, h/2), col, mat_wood, bevel=0.004),
        add_box("Wardrobe_Top", (w + 0.06, d + 0.04, 0.05), (0, -0.01, h + 0.01), col, mat_trim, bevel=0.006),
        add_box("Wardrobe_Bottom", (w, d, 0.08), (0, 0, 0.04), col, mat_trim, bevel=0.004),
        add_cyl("Wardrobe_Rail", 0.012, w - 0.1, (0, 0.02, h - 0.25), col, mat_handle, rot_deg=(0, 90, 0)),
        add_box("Inner_Coat_1", (0.08, 0.34, 0.95), (-0.28, 0.04, h - 0.78), col, mat_hanger, bevel=0.015),
        add_box("Inner_Coat_2", (0.09, 0.36, 0.85), (0.22, 0.05, h - 0.72), col, mat_hanger, bevel=0.015),
        add_box("Top_Box", (0.42, 0.34, 0.24), (0.22, 0.02, h + 0.155), col, make_pbr_mat("Cardboard", (0.18, 0.13, 0.08, 1), 0.88), bevel=0.005, rot_deg=(0, 0, 8)),
    ]
    for p in parts:
        p.parent = root

    door_w = (w - 2 * t) / 2 - 0.004
    door_h = h - 0.11

    def build_panel_door(side, hinge_x, sign):
        hinge = bpy.data.objects.new(f"Wardrobe_Hinge_{side}", None)
        hinge.location = (hinge_x, -d/2, 0.08)
        col.objects.link(hinge)
        hinge.parent = root

        cx = sign * (door_w / 2)
        base = add_box(f"Wardrobe_Door_{side}", (door_w, 0.022, door_h), (cx, 0, door_h / 2), col, mat_wood, bevel=0.003)
        p_top = add_box(f"Panel_Top_{side}", (door_w - 0.12, 0.010, door_h * 0.44), (cx, -0.012, door_h * 0.72), col, mat_trim, bevel=0.003)
        p_bot = add_box(f"Panel_Bot_{side}", (door_w - 0.12, 0.010, door_h * 0.34), (cx, -0.012, door_h * 0.24), col, mat_trim, bevel=0.003)
        hx = sign * (door_w - 0.055)
        handle = add_cyl(f"Handle_{side}", 0.008, 0.18, (hx, -0.032, door_h * 0.50), col, mat_handle)
        h_s1 = add_box(f"Handle_M1_{side}", (0.012, 0.022, 0.012), (hx, -0.020, door_h * 0.50 + 0.07), col, mat_handle)
        h_s2 = add_box(f"Handle_M2_{side}", (0.012, 0.022, 0.012), (hx, -0.020, door_h * 0.50 - 0.07), col, mat_handle)

        for item in (base, p_top, p_bot, handle, h_s1, h_s2):
            item.parent = hinge
        return hinge

    build_panel_door("Left", -w/2 + t, +1)
    build_panel_door("Right", w/2 - t, -1)

    export_collection_blend(col, "wardrobe.blend")
    return col, root


# ==========================================
# 4. KASUR, SELIMUT BERLIPAT & KARPET
# ==========================================
def build_bed(location=(0.55, -0.75, 0)):
    col = create_collection("Asset_Bed")
    mat_frame = make_wood_mat("Bed_Wood", (0.06, 0.035, 0.02, 1), (0.12, 0.075, 0.042, 1), roughness=0.45)
    mat_sheet = make_fabric_mat("Bed_Sheet", (0.11, 0.13, 0.17, 1), (0.16, 0.19, 0.24, 1), scale=22.0)
    mat_blanket = make_fabric_mat("Bed_Blanket", (0.045, 0.06, 0.09, 1), (0.085, 0.11, 0.15, 1), scale=14.0)
    mat_pillow = make_fabric_mat("Bed_Pillow", (0.24, 0.26, 0.30, 1), (0.32, 0.34, 0.38, 1), scale=26.0)
    mat_rug = make_fabric_mat("Floor_Rug", (0.08, 0.085, 0.10, 1), (0.14, 0.15, 0.18, 1), scale=35.0)

    root = bpy.data.objects.new("Bed_Root", None)
    root.location = location
    col.objects.link(root)

    parts = [
        add_box("Bed_Frame", (1.66, 2.06, 0.26), (0, 0, 0.16), col, mat_frame, bevel=0.01),
        add_box("Leg_FL", (0.07, 0.07, 0.10), (-0.76, -0.96, 0.05), col, mat_frame),
        add_box("Leg_FR", (0.07, 0.07, 0.10), (0.76, -0.96, 0.05), col, mat_frame),
        add_box("Leg_BL", (0.07, 0.07, 0.10), (-0.76, 0.96, 0.05), col, mat_frame),
        add_box("Leg_BR", (0.07, 0.07, 0.10), (0.76, 0.96, 0.05), col, mat_frame),
        add_box("Bed_Headboard", (1.70, 0.07, 1.08), (0, -1.01, 0.56), col, mat_frame, bevel=0.012),
        add_box("Headboard_Pad", (1.54, 0.04, 0.56), (0, -0.965, 0.78), col, mat_blanket, bevel=0.018),
        add_box("Bed_Mattress", (1.58, 1.98, 0.22), (0, 0, 0.39), col, mat_sheet, bevel=0.035),
        add_box("Bed_Blanket_Main", (1.64, 1.38, 0.07), (0, 0.30, 0.52), col, mat_blanket, bevel=0.025),
        add_box("Bed_Blanket_Fold", (1.62, 0.24, 0.045), (0, -0.34, 0.54), col, mat_sheet, bevel=0.018, rot_deg=(4, 0, 1)),
        add_sphere("Pillow_Left", 0.32, (0.95, 0.62, 0.26), (-0.36, -0.74, 0.58), col, mat_pillow, rot_deg=(12, 0, 4)),
        add_sphere("Pillow_Right", 0.32, (0.95, 0.62, 0.26), (0.36, -0.74, 0.58), col, mat_pillow, rot_deg=(15, 0, -6)),
        add_cyl("Bolster_Guling", 0.10, 0.82, (0.58, 0.08, 0.62), col, mat_pillow, rot_deg=(90, 0, 8)),
        add_box("Bedroom_Rug", (1.45, 2.05, 0.014), (-1.20, 0.25, 0.007), col, mat_rug, bevel=0.006),
    ]
    for p in parts:
        p.parent = root

    export_collection_blend(col, "bed_set.blend")
    return col, root


# ==========================================
# 5. TUBUH KARAKTER SILUET (TERPISAH DARI TANGAN AGAR AMAN DARI CLIPPING KAMERA)
# ==========================================
def build_character_body(location=(0.55, -1.28, 0.54)):
    col = create_collection("Asset_CharacterBody")
    mat_hoodie = make_fabric_mat("Char_Hoodie", (0.025, 0.03, 0.045, 1), (0.045, 0.055, 0.075, 1), scale=20.0)
    mat_skin = make_pbr_mat("Char_Skin_Dark", (0.20, 0.14, 0.11, 1), roughness=0.72, specular=0.25)
    mat_hair = make_pbr_mat("Char_Hair", (0.015, 0.015, 0.018, 1), roughness=0.82)

    root = bpy.data.objects.new("Character_Root", None)
    root.location = location
    col.objects.link(root)

    torso = add_sphere("Char_Torso", 0.22, (1.05, 0.65, 1.35), (0, -0.05, 0.24), col, mat_hoodie, rot_deg=(-20, 0, 0))
    shoulders = add_cyl("Char_Shoulders", 0.105, 0.44, (0, -0.08, 0.44), col, mat_hoodie, rot_deg=(0, 90, 0))

    head_pivot = bpy.data.objects.new("Char_Head_Pivot", None)
    head_pivot.location = (0, -0.08, 0.54)
    col.objects.link(head_pivot)
    head_pivot.parent = root

    neck = add_cyl("Char_Neck", 0.052, 0.10, (0, 0, 0.04), col, mat_skin)
    head = add_sphere("Char_Head", 0.112, (0.90, 1.02, 1.12), (0, 0.02, 0.16), col, mat_skin)
    hair = add_sphere("Char_Hair", 0.118, (0.94, 1.04, 0.92), (0, -0.01, 0.21), col, mat_hair)
    # Hidung & alis tipis agar siluet wajah lebih terbaca saat reverse-angle S07
    nose = add_box("Char_Nose", (0.018, 0.026, 0.032), (0, 0.125, 0.155), col, mat_skin, bevel=0.006, rot_deg=(-12, 0, 0))
    for part in (neck, head, hair, nose):
        part.parent = head_pivot

    for part in (torso, shoulders):
        part.parent = root

    export_collection_blend(col, "character_body.blend")
    return col, root


# ==========================================
# 6. MEJA NAKAS + JAM 02:00 + LAMPU + KABEL CHARGER
# ==========================================
def build_nightstand_and_clock(location=(-0.60, -1.45, 0)):
    col = create_collection("Asset_Nightstand_Clock")
    mat_wood = make_wood_mat("Nightstand_Wood", (0.06, 0.036, 0.022, 1), (0.13, 0.078, 0.044, 1), roughness=0.46)
    mat_dark = make_pbr_mat("Clock_Plastic", (0.04, 0.04, 0.048, 1), roughness=0.35)
    mat_metal = make_pbr_mat("Lamp_Metal", (0.24, 0.22, 0.18, 1), roughness=0.30, metallic=0.9)
    mat_digits = make_pbr_mat("Clock_Red_LED", (1, 0.05, 0.05, 1), emission_color=(1.0, 0.07, 0.04, 1), emission_strength=6.5)
    mat_shade = make_pbr_mat("Lamp_Shade", (0.45, 0.40, 0.32, 1), roughness=0.80, emission_color=(1.0, 0.70, 0.36, 1), emission_strength=0.0)
    mat_cable = make_pbr_mat("Cable_White", (0.68, 0.70, 0.74, 1), roughness=0.45)

    root = bpy.data.objects.new("Nightstand_Root", None)
    root.location = location
    col.objects.link(root)

    parts = [
        add_box("Nightstand_Body", (0.52, 0.46, 0.50), (0, 0, 0.27), col, mat_wood, bevel=0.008),
        add_box("Nightstand_Top", (0.56, 0.49, 0.025), (0, 0, 0.52), col, mat_wood, bevel=0.005),
        add_box("Drawer_Top", (0.45, 0.02, 0.17), (0, 0.23, 0.39), col, mat_wood, bevel=0.004),
        add_box("Drawer_Bot", (0.45, 0.02, 0.17), (0, 0.23, 0.18), col, mat_wood, bevel=0.004),
        add_cyl("Drawer_Knob1", 0.012, 0.024, (0, 0.25, 0.39), col, mat_metal, rot_deg=(90, 0, 0)),
        add_cyl("Drawer_Knob2", 0.012, 0.024, (0, 0.25, 0.18), col, mat_metal, rot_deg=(90, 0, 0)),
        # Jam digital ditaruh rapi agak ke kiri-belakang (x=+0.08, y=0.00) agar berdampingan pas dengan iPhone di S10!
        add_box("Digital_Clock", (0.145, 0.062, 0.066), (0.08, 0.00, 0.566), col, mat_dark, bevel=0.005, rot_deg=(0, 0, -10)),
        # Lampu tidur agak mundur ke sudut kiri belakang agar tidak mengganggu framing S10
        add_cyl("Lamp_Base", 0.062, 0.024, (-0.17, -0.14, 0.545), col, mat_metal),
        add_cyl("Lamp_Stem", 0.011, 0.22, (-0.17, -0.14, 0.66), col, mat_metal),
        add_cyl("Lamp_Shade", 0.092, 0.16, (-0.17, -0.14, 0.80), col, mat_shade),
        # Kabel charger & gelas
        add_cyl("Water_Glass", 0.030, 0.090, (0.19, -0.14, 0.578), col, make_pbr_mat("Glass_Cup", (0.5, 0.6, 0.7, 1), 0.15, coat=0.8)),
        add_cyl("Charger_Cable", 0.0035, 0.24, (-0.06, -0.05, 0.535), col, mat_cable, rot_deg=(90, 0, 18)),
    ]

    # Teks 3D "02:00" menempel presisi di muka depan Digital_Clock
    bpy.ops.object.text_add(location=(0.075, 0.033, 0.550), rotation=(math.radians(90), 0, math.radians(170)))
    txt = bpy.context.active_object
    txt.name = "Clock_Text_0200"
    txt.data.body = "02:00"
    txt.data.align_x = "CENTER"
    txt.data.size = 0.036
    txt.data.extrude = 0.0015
    txt.data.materials.append(mat_digits)
    link_to_collection(txt, col)
    parts.append(txt)

    for p in parts:
        p.parent = root

    export_collection_blend(col, "nightstand_clock.blend")
    return col, root


# ==========================================
# 7. PROPS KAMAR ANAK MUDA
# ==========================================
def build_room_dressing():
    col = create_collection("Asset_RoomDressing")
    mat_wood = make_wood_mat("Desk_Wood", (0.05, 0.03, 0.018, 1), (0.10, 0.06, 0.035, 1))
    mat_metal_dark = make_pbr_mat("Black_Steel", (0.04, 0.04, 0.045, 1), roughness=0.35, metallic=0.85)
    mat_ac = make_pbr_mat("AC_Plastic", (0.72, 0.74, 0.76, 1), roughness=0.35)
    mat_led_green = make_pbr_mat("AC_LED", (0.1, 1.0, 0.35, 1), emission_color=(0.15, 1.0, 0.40, 1), emission_strength=6.0)
    mat_frame = make_pbr_mat("Poster_Frame", (0.03, 0.03, 0.035, 1), roughness=0.4)
    mat_art1 = make_pbr_mat("Poster_Art1", (0.14, 0.18, 0.26, 1), roughness=0.65)
    mat_art2 = make_pbr_mat("Poster_Art2", (0.22, 0.14, 0.16, 1), roughness=0.65)
    mat_curtain = make_fabric_mat("Curtain_Fabric", (0.07, 0.08, 0.11, 1), (0.12, 0.14, 0.18, 1), scale=12.0)
    mat_door_glow = make_pbr_mat("Hallway_Glow", (1.0, 0.85, 0.65, 1), emission_color=(1.0, 0.78, 0.50, 1), emission_strength=2.0)

    # AC Dinding + LED Hijau
    add_box("AC_Unit", (0.88, 0.22, 0.28), (0.35, 1.84, 2.38), col, mat_ac, bevel=0.015)
    add_box("AC_Vent", (0.78, 0.04, 0.04), (0.35, 1.72, 2.28), col, mat_metal_dark)
    add_box("AC_LED_Dot", (0.016, 0.008, 0.008), (0.68, 1.725, 2.36), col, mat_led_green)

    # Meja Belajar + Laptop + Kursi
    desk_x, desk_y = 1.40, 1.38
    add_box("Desk_Top", (1.10, 0.58, 0.035), (desk_x, desk_y, 0.74), col, mat_wood, bevel=0.005)
    for lx in (-0.50, 0.50):
        for ly in (-0.24, 0.24):
            add_box(f"Desk_Leg_{lx}_{ly}", (0.035, 0.035, 0.73), (desk_x + lx, desk_y + ly, 0.365), col, mat_metal_dark)
    add_box("Laptop_Closed", (0.34, 0.23, 0.018), (desk_x - 0.12, desk_y, 0.768), col, mat_metal_dark, bevel=0.003, rot_deg=(0, 0, -8))
    add_box("Book_1", (0.16, 0.22, 0.035), (desk_x + 0.32, desk_y + 0.06, 0.775), col, mat_art1, rot_deg=(0, 0, 12))
    add_box("Book_2", (0.15, 0.21, 0.028), (desk_x + 0.31, desk_y + 0.05, 0.806), col, mat_art2, rot_deg=(0, 0, -5))
    add_box("Chair_Seat", (0.44, 0.42, 0.05), (desk_x - 0.05, desk_y - 0.46, 0.45), col, mat_metal_dark, bevel=0.012, rot_deg=(0, 0, 18))
    add_box("Chair_Back", (0.42, 0.04, 0.44), (desk_x + 0.02, desk_y - 0.65, 0.68), col, mat_metal_dark, bevel=0.01, rot_deg=(-8, 0, 18))
    add_cyl("Chair_Post", 0.025, 0.42, (desk_x - 0.05, desk_y - 0.46, 0.22), col, mat_metal_dark)

    # Poster Dinding
    for idx, (px, pz, art) in enumerate([(0.20, 1.68, mat_art1), (0.85, 1.68, mat_art2)]):
        add_box(f"Poster_Frame_{idx}", (0.46, 0.025, 0.62), (px, -1.93, pz), col, mat_frame, bevel=0.003)
        add_box(f"Poster_Canvas_{idx}", (0.40, 0.010, 0.56), (px, -1.916, pz), col, art)

    # Pintu Kamar + Celah Cahaya Lorong
    add_box("Room_Door_Frame", (0.06, 0.92, 2.12), (1.94, -0.15, 1.06), col, mat_wood, bevel=0.004)
    add_box("Room_Door_Leaf", (0.04, 0.84, 2.04), (1.95, -0.15, 1.03), col, mat_wood, bevel=0.004)
    add_cyl("Room_Door_Handle", 0.014, 0.12, (1.90, 0.18, 1.02), col, mat_metal_dark, rot_deg=(90, 0, 0))
    add_box("Door_Under_Glow", (0.03, 0.82, 0.008), (1.93, -0.15, 0.006), col, mat_door_glow)

    # Jendela + Palang + Gorden
    wx, wy, wz = -1.93, 0.05, 1.50
    add_box("Win_Frame_Top", (0.09, 1.32, 0.06), (wx, wy, wz + 0.65), col, mat_wood)
    add_box("Win_Frame_Bot", (0.12, 1.36, 0.06), (wx + 0.02, wy, wz - 0.65), col, mat_wood)
    add_box("Win_Frame_L", (0.09, 0.06, 1.32), (wx, wy - 0.63, wz), col, mat_wood)
    add_box("Win_Frame_R", (0.09, 0.06, 1.32), (wx, wy + 0.63, wz), col, mat_wood)
    add_box("Win_Mullion_V", (0.05, 0.04, 1.26), (wx, wy, wz), col, mat_wood)
    add_box("Win_Mullion_H", (0.05, 1.26, 0.04), (wx, wy, wz + 0.08), col, mat_wood)
    add_cyl("Curtain_Rod", 0.014, 1.68, (wx + 0.09, wy, wz + 0.76), col, mat_metal_dark, rot_deg=(90, 0, 0))

    for i in range(4):
        add_cyl(f"Curtain_L_{i}", 0.045, 1.65, (wx + 0.10, wy - 0.70 + i * 0.07, wz - 0.08), col, mat_curtain)

    curtain_pivot = bpy.data.objects.new("Curtain_Sway_Pivot", None)
    curtain_pivot.location = (wx + 0.10, wy + 0.62, wz + 0.74)
    col.objects.link(curtain_pivot)
    for i in range(4):
        c_fold = add_cyl(f"Curtain_R_{i}", 0.045, 1.65, (0, -0.14 + i * 0.07, -0.82), col, mat_curtain)
        c_fold.parent = curtain_pivot

    export_collection_blend(col, "room_dressing.blend")
    return col


# ==========================================
# 8. SAKLAR LAMPU DINDING
# ==========================================
def build_light_switch(location=(1.94, 0.42, 1.22)):
    col = create_collection("Asset_LightSwitch")
    mat_white = make_pbr_mat("Switch_Plastic", (0.76, 0.75, 0.72, 1), roughness=0.35)
    mat_trim = make_pbr_mat("Switch_Trim", (0.45, 0.45, 0.48, 1), roughness=0.4)

    root = bpy.data.objects.new("LightSwitch_Root", None)
    root.location = location
    col.objects.link(root)

    plate = add_box("Switch_Plate", (0.016, 0.090, 0.090), (0, 0, 0), col, mat_white, bevel=0.003)
    slot = add_box("Switch_Slot", (0.018, 0.032, 0.052), (-0.002, 0, 0), col, mat_trim)
    rocker = add_box("Switch_Rocker", (0.018, 0.024, 0.044), (-0.010, 0, 0), col, mat_white, bevel=0.002)
    rocker.rotation_euler = (0, math.radians(-14), 0)

    for p in (plate, slot, rocker):
        p.parent = root

    export_collection_blend(col, "light_switch.blend")
    return col, root


# ==========================================
# 9. SHELL RUANGAN + LUBANG JENDELA
# ==========================================
def build_bedroom_shell():
    col = create_collection("Asset_BedroomShell")
    mat_wall = make_plaster_wall_mat()
    mat_floor = make_wood_mat("Floor_DarkWood", (0.035, 0.022, 0.014, 1), (0.08, 0.05, 0.032, 1), roughness=0.38, grain_scale=9.0)
    mat_ceil = make_pbr_mat("Ceiling_Matte", (0.14, 0.145, 0.16, 1), roughness=0.95)
    mat_plinth = make_wood_mat("Plinth_Wood", (0.025, 0.015, 0.01, 1), (0.05, 0.03, 0.02, 1))

    w, d, h, t = 4.0, 4.0, 2.8, 0.10
    add_box("Floor", (w, d, t), (0, 0, -t/2), col, mat_floor)
    add_box("Ceiling", (w, d, t), (0, 0, h + t/2), col, mat_ceil)
    add_box("Wall_Back", (w, t, h), (0, -d/2, h/2), col, mat_wall)
    add_box("Wall_Front", (w, t, h), (0, d/2, h/2), col, mat_wall)
    add_box("Wall_Right", (t, d, h), (w/2, 0, h/2), col, mat_wall)

    add_box("Wall_Left_Back", (t, 1.40, h), (-w/2, -1.30, h/2), col, mat_wall)
    add_box("Wall_Left_Front", (t, 1.30, h), (-w/2, 1.35, h/2), col, mat_wall)
    add_box("Wall_Left_Bot", (t, 1.30, 0.85), (-w/2, 0.05, 0.425), col, mat_wall)
    add_box("Wall_Left_Top", (t, 1.30, 0.65), (-w/2, 0.05, 2.475), col, mat_wall)

    add_box("Plinth_Back", (w, 0.025, 0.09), (0, -d/2 + 0.06, 0.045), col, mat_plinth)
    add_box("Plinth_Front", (w, 0.025, 0.09), (0, d/2 - 0.06, 0.045), col, mat_plinth)
    add_box("Plinth_Left", (0.025, d, 0.09), (-w/2 + 0.06, 0, 0.045), col, mat_plinth)
    add_box("Plinth_Right", (0.025, d, 0.09), (w/2 - 0.06, 0, 0.045), col, mat_plinth)

    export_collection_blend(col, "bedroom_shell.blend")
    return col


# ==========================================
# 10. LIGHTING SINEMATIK BERSIH (NOL VOLUME ARTIFACT)
# ==========================================
def hide_light_reflections(light_obj):
    for attr in ("visible_camera", "visible_glossy"):
        if hasattr(light_obj, attr):
            setattr(light_obj, attr, False)


def setup_master_scene():
    scene = bpy.context.scene
    set_eevee_engine(scene)

    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.fps = 60

    if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = 24

    for vt in ("AgX", "Filmic"):
        try:
            scene.view_settings.view_transform = vt
            break
        except TypeError:
            continue
    for look in ("AgX - Medium High Contrast", "Medium High Contrast", "None"):
        try:
            scene.view_settings.look = look
            break
        except TypeError:
            continue
    scene.view_settings.exposure = 0.25

    # World malam bersih (tanpa Volume Scatter agar bebas bintik biru!)
    world = bpy.data.worlds.new("Horror_World")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.008, 0.013, 0.024, 1.0)
        bg.inputs["Strength"].default_value = 0.22

    # 1) Cahaya Bulan lewat jendela kiri
    moon_data = bpy.data.lights.new(name="Moonlight_Spot", type="SPOT")
    moon_data.energy = 280.0
    moon_data.color = (0.42, 0.62, 1.0)
    moon_data.spot_size = math.radians(68)
    moon_data.spot_blend = 0.35
    moon_data.shadow_soft_size = 0.06
    moon_obj = bpy.data.objects.new("Moonlight_Spot", moon_data)
    moon_obj.location = (-3.6, -0.05, 2.15)
    moon_obj.rotation_euler = (math.radians(74), 0, math.radians(-86))
    scene.collection.objects.link(moon_obj)

    # 2) Cahaya pantulan layar HP (bebas glare pada kaca layar!)
    glow_data = bpy.data.lights.new(name="Phone_Glow_Light", type="AREA")
    glow_data.energy = 10.0
    glow_data.color = (0.40, 0.70, 1.0)
    glow_data.size = 0.24
    glow_obj = bpy.data.objects.new(name="Phone_Glow_Light", object_data=glow_data)
    glow_obj.location = (0.55, -1.04, 0.99)
    glow_obj.rotation_euler = (math.radians(108), 0, 0)
    hide_light_reflections(glow_obj)
    scene.collection.objects.link(glow_obj)

    # 3) Lampu tidur hangat di nakas
    warm_data = bpy.data.lights.new(name="Bedside_Warm_Light", type="POINT")
    warm_data.energy = 0.0
    warm_data.color = (1.0, 0.68, 0.36)
    warm_data.shadow_soft_size = 0.22
    warm_obj = bpy.data.objects.new("Bedside_Warm_Light", warm_data)
    warm_obj.location = (-0.76, -1.56, 0.88)
    scene.collection.objects.link(warm_obj)

    # 4) Cahaya matahari pagi (S09)
    sun_data = bpy.data.lights.new(name="Morning_Sun_Spot", type="SPOT")
    sun_data.energy = 0.0
    sun_data.color = (1.0, 0.90, 0.74)
    sun_data.spot_size = math.radians(72)
    sun_data.spot_blend = 0.30
    sun_data.shadow_soft_size = 0.12
    sun_obj = bpy.data.objects.new("Morning_Sun_Spot", sun_data)
    sun_obj.location = (-3.5, -0.05, 2.35)
    sun_obj.rotation_euler = (math.radians(68), 0, math.radians(-85))
    scene.collection.objects.link(sun_obj)

    # 5) Ambient night fill halus dari arah jendela agar siluet meja, lemari & HP Titanium terbaca
    fill_data = bpy.data.lights.new(name="Night_Fill_Light", type="AREA")
    fill_data.energy = 16.0
    fill_data.color = (0.36, 0.52, 0.85)
    fill_data.size = 1.6
    fill_obj = bpy.data.objects.new("Night_Fill_Light", fill_data)
    fill_obj.location = (-1.45, -0.20, 1.85)
    fill_obj.rotation_euler = (math.radians(55), 0, math.radians(-58))
    hide_light_reflections(fill_obj)
    scene.collection.objects.link(fill_obj)

    # 6) Rim light lemari khusus S08 (mati default) agar celah pintu terbuka terlihat dramatis
    rim_data = bpy.data.lights.new(name="Wardrobe_Rim_Light", type="SPOT")
    rim_data.energy = 0.0
    rim_data.color = (0.48, 0.72, 1.0)
    rim_data.spot_size = math.radians(52)
    rim_data.spot_blend = 0.45
    rim_obj = bpy.data.objects.new("Wardrobe_Rim_Light", rim_data)
    rim_obj.location = (0.15, 0.25, 1.85)
    rim_obj.rotation_euler = (math.radians(70), 0, math.radians(46))
    scene.collection.objects.link(rim_obj)

    cam_data = bpy.data.cameras.new(name="Main_Camera")
    cam_data.lens = 32.0
    cam_obj = bpy.data.objects.new("Main_Camera", cam_data)
    cam_obj.location = (0.45, -0.75, 1.15)
    cam_obj.rotation_euler = (math.radians(84), 0, math.radians(38))
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj


# ==========================================
# EKSEKUSI UTAMA
# ==========================================
def main():
    clear_scene()
    build_bedroom_shell()
    build_bed(location=(0.55, -0.75, 0))
    build_character_body(location=(0.55, -1.28, 0.54))
    build_nightstand_and_clock(location=(-0.60, -1.45, 0))
    build_wardrobe(location=(-1.25, 1.55, 0))
    build_room_dressing()
    build_light_switch(location=(1.94, 0.42, 1.22))
    _, phone_root = build_smartphone(location=(0.55, -0.94, 0.96))
    build_gripping_hands(phone_root)
    setup_master_scene()

    master_path = os.path.join(OUTPUT_DIR, "master_room_scene.blend")
    bpy.ops.wm.save_as_mainfile(filepath=master_path)
    print(f"[DONE] Master scene v3 saved: {master_path}")


if __name__ == "__main__":
    main()