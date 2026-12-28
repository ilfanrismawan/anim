import bpy
import bmesh
import math
import os
from mathutils import Vector, Euler

# ==============================================================================
# KONFIGURASI OUTPUT
# ==============================================================================
BASE_DIR = r"D:\Anim\video\enfield-poltergeist"
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
os.makedirs(ASSETS_DIR, exist_ok=True)


# ==============================================================================
# HELPER: SCENE, MATERIAL & MESH
# ==============================================================================
def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    # Kompatibel Blender 4.x / 5.x
    for engine in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            scene.render.engine = engine
            break
        except Exception:
            pass


def get_or_create_collection(name):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def link_to_col(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def make_pbr_mat(name, base_color, roughness=0.5, metallic=0.0, emission=None, emission_strength=0.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def make_wood_mat(name, col1=(0.14, 0.08, 0.04), col2=(0.07, 0.04, 0.02), roughness=0.45):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (2.0, 12.0, 2.0)

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 6.0
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Distortion"].default_value = 1.5

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (*col2, 1.0)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (*col1, 1.0)

    nt.links.new(tex_coord.outputs["Object"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


def make_wallpaper_mat(name="Mat_Wallpaper_70s"):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = 'BANDS'
    wave.bands_direction = 'X'
    wave.inputs["Scale"].default_value = 18.0
    wave.inputs["Distortion"].default_value = 0.3

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.24, 0.23, 0.17, 1.0)  # olive kusam
    ramp.color_ramp.elements[1].color = (0.34, 0.31, 0.23, 1.0)  # krem pudar

    nt.links.new(tex_coord.outputs["Object"], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.85
    return mat


def add_box(name, size, loc, col, mat, bevel=0.008, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel > 0:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 2
    obj.data.materials.append(mat)
    link_to_col(obj, col)
    return obj


def add_cyl(name, radius, depth, loc, col, mat, verts=24, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    link_to_col(obj, col)
    return obj


def parent_all_to_empty(name, objs, col, origin=(0, 0, 0)):
    empty = bpy.data.objects.new(name, None)
    empty.empty_display_type = 'PLAIN_AXES'
    empty.empty_display_size = 0.25
    empty.location = origin
    col.objects.link(empty)
    for o in objs:
        o.parent = empty
    return empty


# ==============================================================================
# BUILDER ASET 3D ENFIELD POLTERGEIST
# ==============================================================================
def build_chest_of_drawers(col):
    wood_dark = make_wood_mat("Mat_Wood_OakDark", (0.16, 0.09, 0.045), (0.08, 0.04, 0.02), 0.42)
    brass = make_pbr_mat("Mat_Brass_Aged", (0.58, 0.44, 0.18), roughness=0.35, metallic=0.88)
    objs = []

    objs.append(add_box("Dresser_Body", (0.95, 0.48, 0.96), (0, 0, 0.56), col, wood_dark, bevel=0.01))
    objs.append(add_box("Dresser_Top", (1.00, 0.52, 0.035), (0, 0, 1.055), col, wood_dark, bevel=0.008))

    for sx in (-0.42, 0.42):
        for sy in (-0.19, 0.19):
            objs.append(add_box("Dresser_Leg", (0.06, 0.06, 0.08), (sx, sy, 0.04), col, wood_dark, bevel=0.004))

    for i in range(4):
        z = 0.21 + i * 0.225
        objs.append(add_box(f"Dresser_Drawer_{i+1}", (0.86, 0.03, 0.19), (0, -0.245, z), col, wood_dark, bevel=0.006))
        for hx in (-0.22, 0.22):
            objs.append(add_cyl(f"Dresser_Knob_{i+1}", 0.016, 0.025, (hx, -0.27, z), col, brass, rot=(math.radians(90), 0, 0)))

    return parent_all_to_empty("ASSET_ChestOfDrawers", objs, col)


def build_wooden_chair(col):
    wood = make_wood_mat("Mat_Wood_Chair", (0.20, 0.11, 0.05), (0.10, 0.05, 0.025), 0.48)
    objs = []

    objs.append(add_box("Chair_Seat", (0.44, 0.44, 0.035), (0, 0, 0.45), col, wood, bevel=0.008))
    for sx in (-0.19, 0.19):
        for sy in (-0.19, 0.19):
            objs.append(add_box("Chair_Leg", (0.04, 0.04, 0.44), (sx, sy, 0.22), col, wood, bevel=0.004))
    for sx in (-0.19, 0.19):
        objs.append(add_box("Chair_BackPost", (0.04, 0.04, 0.48), (sx, 0.19, 0.69), col, wood, bevel=0.004))
    for z in (0.62, 0.75, 0.88):
        objs.append(add_box("Chair_Slat", (0.36, 0.022, 0.065), (0, 0.19, z), col, wood, bevel=0.004))

    return parent_all_to_empty("ASSET_WoodenChair", objs, col)


def build_vintage_bed(col):
    wood = make_wood_mat("Mat_Wood_Bed", (0.15, 0.08, 0.04), (0.07, 0.035, 0.018), 0.5)
    mattress_mat = make_pbr_mat("Mat_Mattress_70s", (0.62, 0.59, 0.50), roughness=0.92)
    blanket_mat = make_pbr_mat("Mat_Blanket_Plaid", (0.28, 0.14, 0.12), roughness=0.90)
    pillow_mat = make_pbr_mat("Mat_Pillow", (0.76, 0.74, 0.68), roughness=0.88)
    objs = []

    objs.append(add_box("Bed_Frame", (0.98, 1.95, 0.14), (0, 0, 0.26), col, wood, bevel=0.01))
    objs.append(add_box("Bed_Headboard", (1.02, 0.06, 0.95), (0, 0.96, 0.475), col, wood, bevel=0.012))
    objs.append(add_box("Bed_Footboard", (1.02, 0.06, 0.58), (0, -0.96, 0.29), col, wood, bevel=0.012))
    objs.append(add_box("Bed_Mattress", (0.92, 1.88, 0.18), (0, 0, 0.41), col, mattress_mat, bevel=0.035))
    objs.append(add_box("Bed_Blanket", (0.95, 1.32, 0.06), (0, -0.26, 0.51), col, blanket_mat, bevel=0.025))
    objs.append(add_box("Bed_Pillow", (0.58, 0.36, 0.11), (0, 0.68, 0.54), col, pillow_mat, bevel=0.04))

    return parent_all_to_empty("ASSET_VintageBed", objs, col)


def build_bedside_lamp(col):
    ceramic = make_pbr_mat("Mat_Lamp_Ceramic", (0.22, 0.26, 0.20), roughness=0.25)
    shade = make_pbr_mat("Mat_Lamp_Shade", (0.85, 0.72, 0.45), roughness=0.75, emission=(1.0, 0.72, 0.32), emission_strength=3.5)
    objs = []

    objs.append(add_cyl("Lamp_Base", 0.08, 0.04, (0, 0, 0.02), col, ceramic))
    objs.append(add_cyl("Lamp_Body", 0.055, 0.18, (0, 0, 0.13), col, ceramic))
    bpy.ops.mesh.primitive_cone_add(vertices=28, radius1=0.14, radius2=0.075, depth=0.19, location=(0, 0, 0.30))
    sh = bpy.context.active_object
    sh.name = "Lamp_Shade"
    sh.data.materials.append(shade)
    bpy.ops.object.shade_smooth()
    link_to_col(sh, col)
    objs.append(sh)

    return parent_all_to_empty("ASSET_BedsideLamp", objs, col)


def build_police_flashlight(col):
    metal = make_pbr_mat("Mat_Flashlight_Metal", (0.06, 0.06, 0.07), roughness=0.32, metallic=0.92)
    lens = make_pbr_mat("Mat_Flashlight_Lens", (0.95, 0.95, 0.85), roughness=0.1, emission=(1.0, 0.95, 0.8), emission_strength=6.0)
    objs = []

    objs.append(add_cyl("Flashlight_Tube", 0.022, 0.24, (0, 0, 0.022), col, metal, rot=(math.radians(90), 0, 0)))
    objs.append(add_cyl("Flashlight_Head", 0.036, 0.05, (0, -0.14, 0.022), col, metal, rot=(math.radians(90), 0, 0)))
    objs.append(add_cyl("Flashlight_Lens", 0.032, 0.008, (0, -0.166, 0.022), col, lens, rot=(math.radians(90), 0, 0)))

    return parent_all_to_empty("ASSET_PoliceFlashlight", objs, col)


def build_reel_to_reel_recorder(col):
    body_mat = make_pbr_mat("Mat_Recorder_Body", (0.14, 0.14, 0.15), roughness=0.45, metallic=0.35)
    metal_mat = make_pbr_mat("Mat_Recorder_Silver", (0.68, 0.68, 0.70), roughness=0.28, metallic=0.85)
    tape_mat = make_pbr_mat("Mat_Tape_Brown", (0.09, 0.05, 0.03), roughness=0.35)
    rec_led = make_pbr_mat("Mat_REC_LED", (0.9, 0.05, 0.05), roughness=0.2, emission=(1.0, 0.04, 0.04), emission_strength=12.0)
    objs = []

    objs.append(add_box("Recorder_Case", (0.42, 0.34, 0.14), (0, 0, 0.07), col, body_mat, bevel=0.01))
    objs.append(add_box("Recorder_Faceplate", (0.38, 0.11, 0.015), (0, -0.10, 0.145), col, metal_mat, bevel=0.003))

    for idx, rx in enumerate((-0.11, 0.11), 1):
        objs.append(add_cyl(f"Recorder_Reel_{idx}_Flange", 0.088, 0.012, (rx, 0.05, 0.155), col, metal_mat, verts=32))
        objs.append(add_cyl(f"Recorder_Reel_{idx}_Tape", 0.068, 0.016, (rx, 0.05, 0.155), col, tape_mat, verts=32))

    for i in range(4):
        objs.append(add_box(f"Recorder_Btn_{i+1}", (0.028, 0.035, 0.018), (-0.12 + i * 0.045, -0.12, 0.158), col, body_mat, bevel=0.002))
    objs.append(add_cyl("Recorder_REC_Light", 0.009, 0.012, (0.14, -0.11, 0.156), col, rec_led))

    return parent_all_to_empty("ASSET_ReelToReelRecorder", objs, col)


def build_retro_camera(col):
    body = make_pbr_mat("Mat_Cam_Black", (0.05, 0.05, 0.055), roughness=0.55)
    chrome = make_pbr_mat("Mat_Cam_Chrome", (0.78, 0.78, 0.80), roughness=0.22, metallic=0.92)
    glass = make_pbr_mat("Mat_Cam_Glass", (0.04, 0.07, 0.10), roughness=0.05, metallic=0.2)
    flash = make_pbr_mat("Mat_Cam_Flash", (0.95, 0.95, 0.95), roughness=0.15, emission=(1.0, 1.0, 1.0), emission_strength=2.0)
    objs = []

    objs.append(add_box("Cam_Body", (0.145, 0.045, 0.085), (0, 0, 0.0425), col, body, bevel=0.005))
    objs.append(add_box("Cam_TopPlate", (0.145, 0.046, 0.02), (0, 0, 0.085), col, chrome, bevel=0.004))
    objs.append(add_cyl("Cam_LensBarrel", 0.030, 0.055, (0, -0.045, 0.045), col, body, rot=(math.radians(90), 0, 0)))
    objs.append(add_cyl("Cam_LensGlass", 0.025, 0.008, (0, -0.072, 0.045), col, glass, rot=(math.radians(90), 0, 0)))
    objs.append(add_box("Cam_FlashUnit", (0.065, 0.04, 0.055), (0, 0, 0.125), col, body, bevel=0.004))
    objs.append(add_box("Cam_FlashGlass", (0.052, 0.006, 0.032), (0, -0.021, 0.130), col, flash, bevel=0.002))

    return parent_all_to_empty("ASSET_RetroCamera", objs, col)


def build_bent_spoon(col):
    silver = make_pbr_mat("Mat_Spoon_Silver", (0.80, 0.80, 0.82), roughness=0.18, metallic=0.95)
    objs = []

    objs.append(add_box("Spoon_Handle", (0.012, 0.10, 0.003), (0, 0.05, 0.003), col, silver, bevel=0.001))
    objs.append(add_box("Spoon_NeckBent", (0.010, 0.045, 0.003), (0, -0.015, 0.018), col, silver, bevel=0.001, rot=(math.radians(42), 0, 0)))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=0.022, location=(0, -0.045, 0.038))
    bowl = bpy.context.active_object
    bowl.name = "Spoon_Bowl"
    bowl.scale = (0.85, 1.35, 0.25)
    bowl.rotation_euler = (math.radians(42), 0, 0)
    bpy.ops.object.transform_apply(scale=True)
    bowl.data.materials.append(silver)
    bpy.ops.object.shade_smooth()
    link_to_col(bowl, col)
    objs.append(bowl)

    return parent_all_to_empty("ASSET_BentSpoon", objs, col)


def build_archive_stack(col):
    paper = make_pbr_mat("Mat_Paper_Aged", (0.72, 0.67, 0.54), roughness=0.92)
    folder = make_pbr_mat("Mat_Folder_Manila", (0.64, 0.54, 0.36), roughness=0.88)
    cassette = make_pbr_mat("Mat_Cassette_Plastic", (0.12, 0.12, 0.13), roughness=0.4)
    objs = []

    for i in range(6):
        rot_z = math.radians((i - 2.5) * 4.2)
        mat = folder if i % 2 == 0 else paper
        objs.append(add_box(f"Archive_Doc_{i+1}", (0.24, 0.32, 0.012), (0, 0, 0.006 + i * 0.013), col, mat, bevel=0.002, rot=(0, 0, rot_z)))
    objs.append(add_box("Archive_Cassette_1", (0.10, 0.064, 0.014), (0.04, -0.03, 0.090), col, cassette, bevel=0.002, rot=(0, 0, math.radians(15))))
    objs.append(add_box("Archive_Cassette_2", (0.10, 0.064, 0.014), (-0.05, 0.04, 0.090), col, cassette, bevel=0.002, rot=(0, 0, math.radians(-22))))

    return parent_all_to_empty("ASSET_ArchiveStack", objs, col)


def build_room_shell_70s(col):
    floor_mat = make_wood_mat("Mat_Floor_Planks", (0.18, 0.11, 0.06), (0.09, 0.05, 0.025), 0.58)
    wall_mat = make_wallpaper_mat("Mat_Wallpaper_70s")
    trim_mat = make_pbr_mat("Mat_Trim_OffWhite", (0.55, 0.52, 0.45), roughness=0.65)
    objs = []

    objs.append(add_box("Room_Floor", (4.5, 4.5, 0.1), (0, 0, -0.05), col, floor_mat, bevel=0.0))
    objs.append(add_box("Room_Wall_Back", (4.5, 0.12, 2.7), (0, 2.25, 1.35), col, wall_mat, bevel=0.0))
    objs.append(add_box("Room_Wall_Left", (0.12, 4.5, 2.7), (-2.25, 0, 1.35), col, wall_mat, bevel=0.0))
    objs.append(add_box("Room_Wall_Right", (0.12, 4.5, 2.7), (2.25, 0, 1.35), col, wall_mat, bevel=0.0))
    objs.append(add_box("Room_Ceiling", (4.5, 4.5, 0.1), (0, 0, 2.75), col, trim_mat, bevel=0.0))
    objs.append(add_box("Room_Skirt_Back", (4.5, 0.03, 0.12), (0, 2.18, 0.06), col, trim_mat, bevel=0.003))
    objs.append(add_box("Room_Skirt_Left", (0.03, 4.5, 0.12), (-2.18, 0, 0.06), col, trim_mat, bevel=0.003))

    return parent_all_to_empty("ASSET_RoomShell70s", objs, col)


# ==============================================================================
# EKSEKUSI & EKSPOR PER ASET + MASTER LIBRARY
# ==============================================================================
BUILDERS = {
    "chest_of_drawers": build_chest_of_drawers,
    "wooden_chair": build_wooden_chair,
    "vintage_bed": build_vintage_bed,
    "bedside_lamp": build_bedside_lamp,
    "police_flashlight": build_police_flashlight,
    "reel_to_reel_recorder": build_reel_to_reel_recorder,
    "retro_camera": build_retro_camera,
    "bent_spoon": build_bent_spoon,
    "archive_stack": build_archive_stack,
    "room_shell_70s": build_room_shell_70s,
}


def main():
    for asset_name, fn in BUILDERS.items():
        reset_scene()
        col = get_or_create_collection(asset_name)
        fn(col)
        out_path = os.path.join(ASSETS_DIR, f"{asset_name}.blend")
        bpy.ops.wm.save_as_mainfile(filepath=out_path)
        print(f"[OK] Saved: {out_path}")

    reset_scene()
    offset_x = 0.0
    for asset_name, fn in BUILDERS.items():
        if asset_name == "room_shell_70s":
            continue
        col = get_or_create_collection(asset_name)
        root = fn(col)
        root.location.x = offset_x
        offset_x += 1.5

    master_path = os.path.join(ASSETS_DIR, "enfield_asset_library.blend")
    bpy.ops.wm.save_as_mainfile(filepath=master_path)
    print(f"[OK] Saved Master Library: {master_path}")


if __name__ == "__main__":
    main()
