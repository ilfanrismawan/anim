"""
build_characters_library.py
Fase 2C — Asset Builder: Reusable Clay / Stylized Character Library
Proyek: D:\Anim\video\panggilan-nama
Standar: Blender 5.2+ Eevee | 1080x1920 (9:16) | 60 FPS | AgX | USE_VOLUME_HAZE = False
Karakter:
  1. Char_Main (Remaja/Anak Muda — kaos tidur santai + celana santai, alis terpisah ekspresif)
     - Decoupled collections: Asset_CharacterBody & Asset_CharacterHands
  2. Char_Crowd_Silhouette (Figur gelap untuk S08 Cocktail Party Effect)
Output:
  - D:\Anim\video\panggilan-nama\assets\characters_library.blend
  - D:\Anim\video\panggilan-nama\qa\tmp_characters\qa_01..04.png
"""

import math
import os
import bpy
from mathutils import Vector

PROJECT_DIR = r"D:\Anim\video\panggilan-nama"
ASSETS_DIR = os.path.join(PROJECT_DIR, "assets")
QA_DIR = os.path.join(PROJECT_DIR, "qa", "tmp_characters")
BLEND_OUT = os.path.join(ASSETS_DIR, "characters_library.blend")

FPS = 60
USE_VOLUME_HAZE = False


def ensure_dirs():
    os.makedirs(ASSETS_DIR, exist_ok=True)
    os.makedirs(QA_DIR, exist_ok=True)
    for fname in os.listdir(QA_DIR):
        if fname.lower().endswith(".png"):
            try:
                os.remove(os.path.join(QA_DIR, fname))
            except OSError:
                pass


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def get_or_create_collection(name: str, parent=None):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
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


def set_smooth(obj):
    if obj.type == "MESH" and obj.data:
        for poly in obj.data.polygons:
            poly.use_smooth = True


def add_subsurf(obj, levels=2):
    mod = obj.modifiers.new(name="Subsurf", type="SUBSURF")
    mod.levels = levels
    mod.render_levels = levels
    return mod


def make_clay_mat(
    name: str,
    base_color=(0.82, 0.62, 0.50, 1.0),
    roughness=0.68,
    sss_weight=0.18,
    bump_strength=0.045,
    noise_scale=24.0,
    specular=0.25,
):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (620, 0)

    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (260, 0)
    bsdf.inputs["Roughness"].default_value = roughness
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = specular
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = sss_weight

    # Subtle AO for clay folds
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.location = (-260, 220)
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.14
    ao.inputs["Color"].default_value = base_color

    dark_col = (base_color[0] * 0.62, base_color[1] * 0.62, base_color[2] * 0.62, 1.0)
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.location = (0, 200)
    mix_ao.inputs["A"].default_value = dark_col
    mix_ao.inputs["B"].default_value = base_color
    nt.links.new(ao.outputs["AO"], mix_ao.inputs["Factor"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

    # Procedural Clay / Fingerprint Bump (Noise + Voronoi)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tc.location = (-680, -140)

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.location = (-380, -80)
    noise.inputs["Scale"].default_value = noise_scale
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])

    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.location = (-380, -300)
    vor.inputs["Scale"].default_value = noise_scale * 1.4
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])

    mix_b = nt.nodes.new("ShaderNodeMath")
    mix_b.operation = "MULTIPLY_ADD"
    mix_b.location = (-140, -160)
    mix_b.inputs[1].default_value = 0.65
    nt.links.new(noise.outputs["Fac"], mix_b.inputs[0])
    nt.links.new(vor.outputs["Distance"], mix_b.inputs[2])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.location = (40, -150)
    bump.inputs["Strength"].default_value = bump_strength
    bump.inputs["Distance"].default_value = 0.008
    nt.links.new(mix_b.outputs["Value"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_glossy_eye_mat(name="Mat_ClayEye_Black"):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.015, 0.015, 0.018, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.06
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 1.0
    return mat


def add_sphere(name, loc, scale, col, mat, parent=None, subsurf=2, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    set_smooth(obj)
    if subsurf > 0:
        add_subsurf(obj, levels=subsurf)
    if mat:
        obj.data.materials.append(mat)
    link_to_col(obj, col)
    if parent:
        obj.parent = parent
    return obj


def add_capsule(name, radius, length, loc, col, mat, parent=None, rot=(0, 0, 0), subsurf=2):
    """Organic rounded limb segment using subdivided cylinder + end spheres merged visually."""
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=radius, depth=length, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    set_smooth(obj)
    if subsurf > 0:
        add_subsurf(obj, levels=subsurf)
    if mat:
        obj.data.materials.append(mat)
    link_to_col(obj, col)
    if parent:
        obj.parent = parent
    return obj


def setup_render_and_world():
    scene = bpy.context.scene
    for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            scene.render.engine = eng
            break
        except Exception:
            continue

    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.resolution_percentage = 50
    scene.render.fps = FPS
    scene.render.fps_base = 1.0
    scene.render.image_settings.file_format = "PNG"

    if hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = 14
    if hasattr(scene.eevee, "use_gtao"):
        scene.eevee.use_gtao = True

    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = 0.15

    world = bpy.data.worlds.new("World_CharLineup")
    scene.world = world
    if world.node_tree is None:
        world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.04, 0.05, 0.08, 1.0)
    bg.inputs["Strength"].default_value = 0.65
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def build_main_character(col_body, col_hands, mats):
    """
    Clay / Stylized Main Character (height ~1.58m, faces -Y).
    - Slightly chubby/organic proportions, larger stylized head
    - Separate Eyebrows (Brow_L, Brow_R) for easy expression keyframes
    - Hands placed in separate Asset_CharacterHands collection
    """
    root = bpy.data.objects.new("Character_Root", None)
    root.location = (0.0, 0.0, 0.0)
    link_to_col(root, col_body)

    # Hip Pivot (lower this for sitting/lying poses without scaling!)
    hips = bpy.data.objects.new("Char_Hips_Pivot", None)
    hips.location = (0.0, 0.0, 0.72)
    hips.parent = root
    link_to_col(hips, col_body)

    # Pelvis / Shorts top
    add_sphere("Char_Pelvis", (0.0, 0.0, 0.0), (0.165, 0.125, 0.11), col_body, mats["pants"], parent=hips)

    # Torso (Cozy oversized sleep t-shirt)
    add_sphere("Char_Torso_Lower", (0.0, 0.0, 0.14), (0.175, 0.135, 0.16), col_body, mats["shirt"], parent=hips)
    add_sphere("Char_Torso_Upper", (0.0, 0.0, 0.30), (0.185, 0.138, 0.155), col_body, mats["shirt"], parent=hips)

    # Collar rim pushed slightly -Y so it never sinks into torso
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.072, minor_radius=0.018, major_segments=24, minor_segments=12,
        location=(0.0, -0.008, 0.435), rotation=(math.radians(8), 0, 0)
    )
    collar = bpy.context.active_object
    collar.name = "Char_Shirt_Collar"
    set_smooth(collar)
    collar.data.materials.append(mats["shirt_trim"])
    link_to_col(collar, col_body)
    collar.parent = hips

    # Neck
    add_capsule("Char_Neck", 0.052, 0.10, (0.0, 0.0, 0.48), col_body, mats["skin"], parent=hips, subsurf=1)

    # Head Pivot
    head_piv = bpy.data.objects.new("Char_Head_Pivot", None)
    head_piv.location = (0.0, 0.0, 0.53)
    head_piv.parent = hips
    link_to_col(head_piv, col_body)

    # Head (Clay chubby stylized)
    add_sphere("Char_Head", (0.0, 0.0, 0.15), (0.175, 0.178, 0.185), col_body, mats["skin"], parent=head_piv)

    # Ears
    for side, sx in (("L", -1.0), ("R", 1.0)):
        add_sphere(f"Char_Ear_{side}", (sx * 0.175, 0.01, 0.14), (0.032, 0.028, 0.045), col_body, mats["skin"], parent=head_piv)

    # Stylized Clay Hair Cap + Front Bangs
    add_sphere("Char_Hair_Main", (0.0, 0.025, 0.215), (0.186, 0.188, 0.155), col_body, mats["hair"], parent=head_piv)
    for i, (hx, hy, hz, rx) in enumerate((
        (-0.085, -0.135, 0.265, 0.055),
        (-0.015, -0.155, 0.275, 0.062),
        (0.065, -0.142, 0.268, 0.058),
        (0.135, -0.095, 0.235, 0.048),
        (-0.140, -0.095, 0.235, 0.048),
    )):
        add_sphere(f"Char_Hair_Tuft_{i}", (hx, hy, hz), (rx, rx * 0.72, rx * 0.85), col_body, mats["hair"], parent=head_piv)

    # Minimalist Expressive Face (facing -Y)
    # Glossy Bead Eyes
    for side, sx in (("L", -1.0), ("R", 1.0)):
        add_sphere(f"Char_Eye_{side}", (sx * 0.058, -0.165, 0.155), (0.020, 0.016, 0.024), col_body, mats["eye"], parent=head_piv, subsurf=1)

    # Cute Rounded Nose
    add_sphere("Char_Nose", (0.0, -0.182, 0.122), (0.022, 0.024, 0.019), col_body, mats["skin"], parent=head_piv, subsurf=1)

    # Separate Keyframeable Eyebrows (Brow_L, Brow_R)
    for side, sx in (("L", -1.0), ("R", 1.0)):
        brow = add_sphere(
            f"Char_Brow_{side}",
            (sx * 0.058, -0.168, 0.205),
            (0.032, 0.012, 0.011),
            col_body,
            mats["hair"],
            parent=head_piv,
            subsurf=1,
            rot=(0.0, math.radians(sx * -6.0), 0.0),
        )

    # Subtle Mouth
    add_sphere("Char_Mouth", (0.0, -0.172, 0.078), (0.026, 0.010, 0.008), col_body, mats["mouth"], parent=head_piv, subsurf=1)

    # Arms (Seamless Shoulder -> Sleeve -> Forearm -> Decoupled Hand)
    for side, sx in (("L", -1.0), ("R", 1.0)):
        sh_piv = bpy.data.objects.new(f"Char_Shoulder_{side}", None)
        sh_piv.location = (sx * 0.195, 0.0, 0.365)
        sh_piv.parent = hips
        link_to_col(sh_piv, col_body)

        # Sleeve puff
        add_sphere(f"Char_Sleeve_{side}", (sx * 0.02, 0.0, -0.045), (0.072, 0.070, 0.095), col_body, mats["shirt"], parent=sh_piv)
        # Upper Arm + Elbow sphere (connected, no floating gap)
        add_capsule(f"Char_UpperArm_{side}", 0.044, 0.18, (sx * 0.04, 0.0, -0.15), col_body, mats["skin"], parent=sh_piv, rot=(0, math.radians(sx * -8), 0))
        add_sphere(f"Char_Elbow_{side}", (sx * 0.052, 0.0, -0.24), (0.044, 0.044, 0.044), col_body, mats["skin"], parent=sh_piv, subsurf=1)
        # Forearm
        add_capsule(f"Char_Forearm_{side}", 0.040, 0.19, (sx * 0.062, -0.02, -0.33), col_body, mats["skin"], parent=sh_piv, rot=(math.radians(10), math.radians(sx * -4), 0))

        # Decoupled Hand in Asset_CharacterHands
        hand_piv = bpy.data.objects.new(f"Char_Hand_Pivot_{side}", None)
        hand_piv.location = (sx * 0.068, -0.04, -0.435)
        hand_piv.parent = sh_piv
        link_to_col(hand_piv, col_hands)

        add_sphere(f"Char_Hand_Palm_{side}", (0.0, 0.0, -0.02), (0.042, 0.032, 0.052), col_hands, mats["skin"], parent=hand_piv)
        add_sphere(f"Char_Hand_Thumb_{side}", (-sx * 0.032, -0.015, -0.015), (0.018, 0.016, 0.028), col_hands, mats["skin"], parent=hand_piv, subsurf=1)

    # Legs (Hip -> Thigh -> Knee -> Calf -> Rounded Clay Slippers/Feet)
    for side, sx in (("L", -1.0), ("R", 1.0)):
        leg_piv = bpy.data.objects.new(f"Char_Leg_Pivot_{side}", None)
        leg_piv.location = (sx * 0.095, 0.0, -0.04)
        leg_piv.parent = hips
        link_to_col(leg_piv, col_body)

        add_capsule(f"Char_Thigh_{side}", 0.068, 0.28, (0.0, 0.0, -0.15), col_body, mats["pants"], parent=leg_piv)
        add_sphere(f"Char_Knee_{side}", (0.0, 0.0, -0.29), (0.062, 0.062, 0.062), col_body, mats["pants"], parent=leg_piv, subsurf=1)
        add_capsule(f"Char_Calf_{side}", 0.056, 0.28, (0.0, 0.0, -0.44), col_body, mats["pants"], parent=leg_piv)
        # Rounded Foot / Sock
        add_sphere(f"Char_Foot_{side}", (0.0, -0.045, -0.61), (0.062, 0.105, 0.048), col_body, mats["socks"], parent=leg_piv)

    return root


def build_crowd_silhouette(col_crowd, mats):
    """
    Dark Clay Crowd Silhouette for S08 (Cocktail Party Effect).
    Placed at X = 0.85 so lineup QA shows both Main Character & Crowd Silhouette side by side.
    """
    root = bpy.data.objects.new("Char_Crowd_Silhouette_Root", None)
    root.location = (0.85, 0.0, 0.0)
    link_to_col(root, col_crowd)

    m = mats["crowd_dark"]
    add_sphere("Crowd_Torso", (0.0, 0.0, 0.92), (0.18, 0.13, 0.26), col_crowd, m, parent=root)
    add_sphere("Crowd_Head", (0.0, 0.0, 1.34), (0.155, 0.155, 0.165), col_crowd, m, parent=root)
    for side, sx in (("L", -1.0), ("R", 1.0)):
        add_capsule(f"Crowd_Arm_{side}", 0.045, 0.42, (sx * 0.22, 0.0, 0.88), col_crowd, m, parent=root, rot=(0, math.radians(sx * -8), 0))
        add_capsule(f"Crowd_Leg_{side}", 0.062, 0.62, (sx * 0.09, 0.0, 0.34), col_crowd, m, parent=root)
    return root


def build_lineup_studio(col_light):
    # Subtle matte studio floor disc
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=2.5, depth=0.04, location=(0.35, 0.0, -0.02))
    floor = bpy.context.active_object
    floor.name = "QA_Studio_Floor"
    floor.data.materials.append(make_clay_mat("Mat_StudioFloor", (0.14, 0.16, 0.20, 1.0), roughness=0.85, sss_weight=0.0, bump_strength=0.02))
    link_to_col(floor, col_light)

    # 3-Point Studio Lighting
    key_d = bpy.data.lights.new("Light_Lineup_Key", type="AREA")
    key_d.energy = 110.0
    key_d.color = (1.0, 0.94, 0.88)
    key_d.size = 1.6
    key_o = bpy.data.objects.new("Light_Lineup_Key", key_d)
    key_o.location = (-1.6, -2.2, 2.2)
    key_o.rotation_euler = (Vector((0.2, 0.0, 0.9)) - key_o.location).to_track_quat("-Z", "Y").to_euler()
    link_to_col(key_o, col_light)

    rim_d = bpy.data.lights.new("Light_Lineup_Rim", type="AREA")
    rim_d.energy = 120.0
    rim_d.color = (0.55, 0.78, 1.0)
    rim_d.size = 1.8
    rim_o = bpy.data.objects.new("Light_Lineup_Rim", rim_d)
    rim_o.location = (0.6, 2.2, 2.1)
    rim_o.rotation_euler = (Vector((0.2, 0.0, 0.9)) - rim_o.location).to_track_quat("-Z", "Y").to_euler()
    link_to_col(rim_o, col_light)

    fill_d = bpy.data.lights.new("Light_Lineup_Fill", type="AREA")
    fill_d.energy = 40.0
    fill_d.color = (0.78, 0.85, 1.0)
    fill_d.size = 2.0
    fill_o = bpy.data.objects.new("Light_Lineup_Fill", fill_d)
    fill_o.location = (1.8, -1.8, 1.2)
    fill_o.rotation_euler = (Vector((0.2, 0.0, 0.9)) - fill_o.location).to_track_quat("-Z", "Y").to_euler()
    link_to_col(fill_o, col_light)


def render_qa_angles(col_qa):
    cam_d = bpy.data.cameras.new("QA_Camera")
    cam_o = bpy.data.objects.new("QA_Camera", cam_d)
    link_to_col(cam_o, col_qa)
    bpy.context.scene.camera = cam_o

    shots = [
        ("qa_01_front_full.png", (0.0, -2.65, 0.92), (0.0, 0.0, 0.82), 45.0),
        ("qa_02_face_closeup.png", (-0.28, -0.95, 1.44), (0.0, -0.05, 1.38), 55.0),
        ("qa_03_side_34.png", (-1.85, -1.85, 1.05), (0.0, 0.0, 0.85), 45.0),
        ("qa_04_lineup_both.png", (0.42, -3.15, 0.95), (0.42, 0.0, 0.82), 42.0),
    ]

    for fname, loc, target, lens in shots:
        cam_d.lens = lens
        cam_o.location = Vector(loc)
        cam_o.rotation_euler = (Vector(target) - cam_o.location).to_track_quat("-Z", "Y").to_euler()
        bpy.context.scene.render.filepath = os.path.join(QA_DIR, fname)
        bpy.ops.render.render(write_still=True)


def main():
    ensure_dirs()
    clear_scene()
    setup_render_and_world()

    col_body = get_or_create_collection("Asset_CharacterBody")
    col_hands = get_or_create_collection("Asset_CharacterHands")
    col_crowd = get_or_create_collection("Asset_CrowdSilhouette")
    col_light = get_or_create_collection("QA_Studio_Lighting")
    col_qa = get_or_create_collection("QA_Cameras")

    mats = {
        "skin": make_clay_mat("Mat_ClaySkin", (0.86, 0.65, 0.52, 1.0), roughness=0.66, sss_weight=0.22, bump_strength=0.04),
        "hair": make_clay_mat("Mat_ClayHair", (0.08, 0.07, 0.075, 1.0), roughness=0.72, sss_weight=0.0, bump_strength=0.06),
        "shirt": make_clay_mat("Mat_ClayShirt", (0.18, 0.34, 0.42, 1.0), roughness=0.74, sss_weight=0.0, bump_strength=0.06),
        "shirt_trim": make_clay_mat("Mat_ClayShirtTrim", (0.12, 0.24, 0.31, 1.0), roughness=0.74, sss_weight=0.0, bump_strength=0.05),
        "pants": make_clay_mat("Mat_ClayPants", (0.15, 0.16, 0.20, 1.0), roughness=0.75, sss_weight=0.0, bump_strength=0.06),
        "socks": make_clay_mat("Mat_ClaySocks", (0.76, 0.75, 0.72, 1.0), roughness=0.75, sss_weight=0.0, bump_strength=0.05),
        "mouth": make_clay_mat("Mat_ClayMouth", (0.42, 0.22, 0.20, 1.0), roughness=0.65, sss_weight=0.0, bump_strength=0.02),
        "eye": make_glossy_eye_mat("Mat_ClayEye_Black"),
        "crowd_dark": make_clay_mat("Mat_CrowdSilhouette", (0.06, 0.07, 0.09, 1.0), roughness=0.78, sss_weight=0.0, bump_strength=0.04),
    }

    build_main_character(col_body, col_hands, mats)
    build_crowd_silhouette(col_crowd, mats)
    build_lineup_studio(col_light)

    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    render_qa_angles(col_qa)
    print(f"[OK] Saved: {BLEND_OUT}")
    print(f"[OK] QA renders saved in: {QA_DIR}")


if __name__ == "__main__":
    main()
