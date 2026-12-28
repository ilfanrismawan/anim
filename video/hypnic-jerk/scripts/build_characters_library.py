import os
import math
import bpy

# ==============================================================================
# KONFIGURASI PROYEK (ABSOLUTE PATHS & 60 FPS)
# ==============================================================================
PROJECT_DIR = r"D:\Anim\video\hypnic-jerk"
ASSETS_DIR = os.path.join(PROJECT_DIR, "assets")
QA_DIR = os.path.join(PROJECT_DIR, "qa")
BLEND_OUT = os.path.join(ASSETS_DIR, "characters_library.blend")
QA_PNG_OUT = os.path.join(QA_DIR, "character_lineup.png")
FPS = 60

os.makedirs(ASSETS_DIR, exist_ok=True)
os.makedirs(QA_DIR, exist_ok=True)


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

    scene.eevee.taa_render_samples = 16
    scene.render.resolution_x = 1440
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.1

    world = bpy.data.worlds.new("World_QA_Studio")
    scene.world = world
    if world.node_tree is None:
        world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.045, 0.05, 0.065, 1.0)
    bg.inputs["Strength"].default_value = 0.6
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


def make_clay_material(name, base_color, roughness=0.68, sss_weight=0.0, bump_strength=0.045, specular=0.25):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    set_input_safe(bsdf, ["Specular IOR Level", "Specular"], specular)
    if sss_weight > 0.0:
        set_input_safe(bsdf, ["Subsurface Weight", "Subsurface"], sss_weight)
        set_input_safe(bsdf, ["Subsurface Radius"], (0.8, 0.35, 0.2))
        set_input_safe(bsdf, ["Subsurface Scale"], 0.015)

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 42.0
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.65

    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 85.0

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "FLOAT"
    mix.inputs["Factor"].default_value = 0.35

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_strength
    bump.inputs["Distance"].default_value = 0.004

    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(tex_coord.outputs["Object"], vor.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], mix.inputs["A"])
    nt.links.new(vor.outputs["Distance"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_glossy_eye_material(name="Mat_Clay_Eye"):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.012, 0.012, 0.015, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.06
    set_input_safe(bsdf, ["Coat Weight", "Clearcoat"], 1.0)
    set_input_safe(bsdf, ["Coat Roughness", "Clearcoat Roughness"], 0.03)
    return mat


def add_subsurf_smooth(obj, level=2):
    mod = obj.modifiers.new("Subsurf", "SUBSURF")
    mod.levels = level
    mod.render_levels = level
    for poly in obj.data.polygons:
        poly.use_smooth = True


def create_sphere(name, loc, scale, mat, col, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(mat)
    add_subsurf_smooth(obj, 2)
    link_to_col(obj, col)
    if parent:
        obj.parent = parent
    return obj


def create_capsule_limb(name, loc, radius, depth, mat, col, parent=None, rot=(0, 0, 0), bevel_ratio=0.45):
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=radius, depth=depth, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    bevel = obj.modifiers.new("Bevel", "BEVEL")
    bevel.width = radius * bevel_ratio
    bevel.segments = 4
    add_subsurf_smooth(obj, 2)
    link_to_col(obj, col)
    if parent:
        obj.parent = parent
    return obj


def build_protagonist(root_loc=(0.0, 0.0, 0.0)):
    col_main = make_collection("Char_Protagonist_Clay")
    col_body = make_collection("Asset_CharacterBody", col_main)
    col_hands = make_collection("Asset_CharacterHands", col_main)

    mat_skin = make_clay_material("Mat_Clay_Skin", (0.76, 0.55, 0.42), roughness=0.66, sss_weight=0.22, bump_strength=0.04)
    mat_hair = make_clay_material("Mat_Clay_Hair", (0.07, 0.055, 0.05), roughness=0.72, bump_strength=0.06)
    mat_shirt = make_clay_material("Mat_Clay_Shirt", (0.20, 0.30, 0.44), roughness=0.74, bump_strength=0.05)
    mat_collar = make_clay_material("Mat_Clay_Collar", (0.14, 0.22, 0.34), roughness=0.74, bump_strength=0.04)
    mat_pants = make_clay_material("Mat_Clay_Pants", (0.12, 0.13, 0.16), roughness=0.75, bump_strength=0.05)
    mat_socks = make_clay_material("Mat_Clay_Socks", (0.82, 0.80, 0.76), roughness=0.74, bump_strength=0.04)
    mat_eye = make_glossy_eye_material("Mat_Clay_Eye")
    mat_brow = make_clay_material("Mat_Clay_Brow", (0.06, 0.045, 0.04), roughness=0.70, bump_strength=0.03)
    mat_mouth = make_clay_material("Mat_Clay_Mouth", (0.42, 0.18, 0.17), roughness=0.62, bump_strength=0.02)

    root = bpy.data.objects.new("Character_Root", None)
    root.empty_display_type = "ARROWS"
    root.empty_display_size = 0.25
    root.location = root_loc
    link_to_col(root, col_body)

    # 1. Feet & Legs (Grounded at Z = 0.0)
    for side, sx in (("L", 1.0), ("R", -1.0)):
        create_sphere(f"Foot_{side}", (sx * 0.105, -0.04, 0.055), (0.065, 0.115, 0.055), mat_socks, col_body, root)
        create_capsule_limb(f"Leg_{side}", (sx * 0.105, 0.0, 0.35), 0.072, 0.58, mat_pants, col_body, root)

    # 2. Pelvis (Dirampingkan & sedikit masuk di bawah hem baju agar tidak menonjol)
    create_sphere("Pelvis_Clay", (0.0, 0.0, 0.60), (0.172, 0.135, 0.095), mat_pants, col_body, root)

    # 3. Torso + Shirt Hem (Kaos tidur sedikit lebih panjang menutupi pinggul atas)
    create_sphere("Torso_Clay", (0.0, 0.0, 0.86), (0.215, 0.165, 0.275), mat_shirt, col_body, root)
    # Hem bawah kaos (tapered cylinder lembut)
    hem = create_capsule_limb("Shirt_Hem", (0.0, 0.0, 0.665), 0.198, 0.14, mat_shirt, col_body, root, bevel_ratio=0.35)
    hem.scale = (1.0, 0.78, 1.0)
    # Kerah kaos (sedikit maju ke -Y)
    create_sphere("Collar_Rim", (0.0, -0.015, 1.115), (0.112, 0.102, 0.042), mat_collar, col_body, root)

    # 4. Neck & Head
    create_capsule_limb("Neck_Clay", (0.0, 0.0, 1.155), 0.062, 0.10, mat_skin, col_body, root)
    head_pivot = bpy.data.objects.new("Head_Pivot", None)
    head_pivot.location = (0.0, 0.0, 1.215)
    head_pivot.parent = root
    link_to_col(head_pivot, col_body)

    create_sphere("Head_Clay", (0.0, 0.0, 0.14), (0.185, 0.195, 0.205), mat_skin, col_body, head_pivot)

    for side, sx in (("L", 1.0), ("R", -1.0)):
        create_sphere(f"Ear_{side}", (sx * 0.185, 0.01, 0.135), (0.042, 0.038, 0.052), mat_skin, col_body, head_pivot)

    create_sphere("Hair_Cap", (0.0, 0.025, 0.21), (0.195, 0.205, 0.155), mat_hair, col_body, head_pivot)
    create_sphere("Hair_Bang_1", (-0.07, -0.14, 0.255), (0.075, 0.065, 0.055), mat_hair, col_body, head_pivot, rot=(0.2, 0.2, 0.3))
    create_sphere("Hair_Bang_2", (0.03, -0.16, 0.265), (0.085, 0.065, 0.055), mat_hair, col_body, head_pivot, rot=(0.25, -0.15, -0.2))
    create_sphere("Hair_Bang_3", (0.11, -0.11, 0.245), (0.065, 0.060, 0.050), mat_hair, col_body, head_pivot)

    for side, sx in (("L", 1.0), ("R", -1.0)):
        create_sphere(f"Eye_{side}", (sx * 0.068, -0.175, 0.155), (0.024, 0.018, 0.026), mat_eye, col_body, head_pivot)
        create_capsule_limb(
            f"Brow_{side}",
            (sx * 0.070, -0.182, 0.205),
            0.011,
            0.052,
            mat_brow,
            col_body,
            head_pivot,
            rot=(0.0, math.radians(90), 0.0),
        )

    create_sphere("Nose_Clay", (0.0, -0.195, 0.125), (0.022, 0.024, 0.018), mat_skin, col_body, head_pivot)
    create_sphere("Mouth_Clay", (0.0, -0.182, 0.078), (0.034, 0.015, 0.012), mat_mouth, col_body, head_pivot)

    # 5. Shoulders, Sleeves & Arms (Ditarik masuk agar menyatu halus tanpa bantalan bahu)
    for side, sx in (("L", 1.0), ("R", -1.0)):
        create_sphere(f"Shoulder_{side}", (sx * 0.182, 0.0, 1.015), (0.072, 0.070, 0.074), mat_shirt, col_body, root)
        create_capsule_limb(
            f"UpperArm_{side}",
            (sx * 0.222, 0.0, 0.90),
            0.062,
            0.22,
            mat_shirt,
            col_body,
            root,
            rot=(0.0, math.radians(sx * -10), 0.0),
        )
        create_capsule_limb(
            f"Forearm_{side}",
            (sx * 0.252, -0.015, 0.72),
            0.046,
            0.22,
            mat_skin,
            col_body,
            root,
            rot=(math.radians(8), math.radians(sx * -7), 0.0),
        )
        create_sphere(f"Hand_{side}", (sx * 0.266, -0.035, 0.59), (0.050, 0.046, 0.055), mat_skin, col_hands, root)

    return root


def build_mini_stat_figure(root_loc=(0.75, 0.0, 0.0)):
    col_mini = make_collection("Char_MiniStat_Clay")
    mat_mini = make_clay_material("Mat_MiniStat_Warm", (0.95, 0.62, 0.28), roughness=0.62, sss_weight=0.15, bump_strength=0.04)

    root = bpy.data.objects.new("MiniStat_Root", None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 0.15
    root.location = root_loc
    link_to_col(root, col_mini)

    create_sphere("Mini_Base", (0.0, 0.0, 0.05), (0.13, 0.13, 0.05), mat_mini, col_mini, root)
    create_capsule_limb("Mini_Body", (0.0, 0.0, 0.25), 0.105, 0.34, mat_mini, col_mini, root)
    create_sphere("Mini_Head", (0.0, 0.0, 0.52), (0.115, 0.115, 0.12), mat_mini, col_mini, root)
    return root


def setup_qa_studio():
    col_qa = make_collection("QA_Studio_Preview")

    mat_floor = make_clay_material("Mat_QA_Floor", (0.11, 0.12, 0.15), roughness=0.80, bump_strength=0.02)
    bpy.ops.mesh.primitive_plane_add(size=12.0, location=(0.0, 0.0, 0.0))
    floor = bpy.context.active_object
    floor.name = "QA_Floor"
    floor.data.materials.append(mat_floor)
    link_to_col(floor, col_qa)

    def add_area_light(name, loc, rot_deg, energy, size, color):
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.energy = energy
        ldata.size = size
        ldata.color = color
        lobj = bpy.data.objects.new(name=name, object_data=ldata)
        lobj.location = loc
        lobj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        link_to_col(lobj, col_qa)
        return lobj

    add_area_light("QA_Key_Warm", (-1.6, -2.2, 2.3), (58, 0, -35), 140.0, 1.4, (1.0, 0.92, 0.82))
    add_area_light("QA_Fill_Soft", (2.0, -1.8, 1.5), (70, 0, 48), 45.0, 2.0, (0.78, 0.86, 1.0))
    add_area_light("QA_Rim_Cool", (0.4, 2.1, 2.4), (125, 0, 10), 180.0, 1.2, (0.62, 0.78, 1.0))

    cam_data = bpy.data.cameras.new("QA_Camera")
    cam_data.lens = 50.0
    cam_obj = bpy.data.objects.new("QA_Camera", cam_data)
    cam_obj.location = (0.35, -3.15, 0.95)
    cam_obj.rotation_euler = (math.radians(86), 0.0, 0.0)
    link_to_col(cam_obj, col_qa)
    bpy.context.scene.camera = cam_obj


def safe_render_png(filepath):
    tmp_path = filepath + ".tmp.png"
    bpy.context.scene.render.filepath = tmp_path
    bpy.ops.render.render(write_still=True)
    if os.path.exists(tmp_path):
        os.replace(tmp_path, filepath)


def main():
    reset_scene()
    build_protagonist(root_loc=(-0.15, 0.0, 0.0))
    build_mini_stat_figure(root_loc=(0.75, 0.0, 0.0))
    setup_qa_studio()

    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    safe_render_png(QA_PNG_OUT)
    print(f"[OK] Saved polished library : {BLEND_OUT}")
    print(f"[OK] Rendered polished QA   : {QA_PNG_OUT}")


if __name__ == "__main__":
    main()