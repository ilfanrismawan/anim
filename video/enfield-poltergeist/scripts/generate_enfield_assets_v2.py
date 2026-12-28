import bpy
import bmesh
import math
import os
from mathutils import Vector, Euler

# ==============================================================================
# KONFIGURASI OUTPUT ASET V2 (UPGRADED & POLISHED)
# ==============================================================================
BASE_DIR = r"D:\Anim\video\enfield-poltergeist"
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
os.makedirs(ASSETS_DIR, exist_ok=True)


# ==============================================================================
# HELPER: SCENE, MATERIAL PBR + BUMP, & MESH
# ==============================================================================
def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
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


def make_pbr_mat(name, base_color, roughness=0.5, metallic=0.0, emission=None, emission_strength=0.0, bump_strength=0.0, bump_scale=25.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    if bump_strength > 0.0:
        tex_coord = nt.nodes.new("ShaderNodeTexCoord")
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = bump_scale
        noise.inputs["Detail"].default_value = 6.0
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_strength
        bump.inputs["Distance"].default_value = 0.01
        nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_wood_mat(name, col1=(0.15, 0.085, 0.042), col2=(0.065, 0.035, 0.018), roughness=0.42, bump_str=0.08):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (2.0, 14.0, 2.0)

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 7.0
    noise.inputs["Detail"].default_value = 10.0
    noise.inputs["Distortion"].default_value = 1.6

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (*col2, 1.0)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (*col1, 1.0)

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_str
    bump.inputs["Distance"].default_value = 0.008

    nt.links.new(tex_coord.outputs["Object"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


def make_brick_mat(name="Mat_LondonBrick", col1=(0.24, 0.10, 0.07), col2=(0.15, 0.06, 0.045), mortar=(0.26, 0.25, 0.22)):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.inputs["Color1"].default_value = (*col1, 1.0)
    brick.inputs["Color2"].default_value = (*col2, 1.0)
    brick.inputs["Mortar"].default_value = (*mortar, 1.0)
    brick.inputs["Scale"].default_value = 4.5
    brick.inputs["Mortar Size"].default_value = 0.025

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.22
    bump.inputs["Distance"].default_value = 0.015

    nt.links.new(tex_coord.outputs["Object"], brick.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.85
    return mat


def make_wallpaper_mat(name="Mat_Wallpaper_70s", col1=(0.22, 0.21, 0.15), col2=(0.31, 0.28, 0.20)):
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
    wave.inputs["Scale"].default_value = 20.0
    wave.inputs["Distortion"].default_value = 0.25

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.5
    noise.inputs["Detail"].default_value = 6.0

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*col1, 1.0)
    ramp.color_ramp.elements[1].color = (*col2, 1.0)

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs["Factor"].default_value = 0.35

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.06
    bump.inputs["Distance"].default_value = 0.005

    nt.links.new(tex_coord.outputs["Object"], wave.inputs["Vector"])
    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix.inputs[6])
    nt.links.new(noise.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.88
    return mat


def make_rug_mat(name="Mat_Rug_70s", col1=(0.26, 0.08, 0.07), col2=(0.42, 0.30, 0.16)):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    checker = nt.nodes.new("ShaderNodeTexChecker")
    checker.inputs["Scale"].default_value = 16.0
    checker.inputs["Color1"].default_value = (*col1, 1.0)
    checker.inputs["Color2"].default_value = (*col2, 1.0)

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.18
    bump.inputs["Distance"].default_value = 0.005

    nt.links.new(tex_coord.outputs["Object"], checker.inputs["Vector"])
    nt.links.new(checker.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(checker.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.96
    return mat


def add_box(name, size, loc, col, mat, bevel=0.006, rot=(0, 0, 0)):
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


def add_sphere(name, radius, loc, col, mat, scale=(1, 1, 1), rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=radius, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(scale=True)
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
# 1. ASET BARU: EKSTERIOR RUMAH 284 GREEN STREET, ENFIELD (1977)
# ==============================================================================
def build_enfield_house_exterior(col):
    brick = make_brick_mat("Mat_Enfield_Brick")
    roof_mat = make_pbr_mat("Mat_Roof_Slate", (0.09, 0.095, 0.11), roughness=0.75, bump_strength=0.15)
    trim = make_pbr_mat("Mat_Ext_Trim", (0.68, 0.66, 0.60), roughness=0.65)
    door_mat = make_pbr_mat("Mat_FrontDoor_Green", (0.06, 0.14, 0.10), roughness=0.45)
    dark_win = make_pbr_mat("Mat_Win_Dark", (0.02, 0.03, 0.05), roughness=0.1, metallic=0.2)
    lit_win = make_pbr_mat("Mat_Win_LitWarm", (1.0, 0.78, 0.42), roughness=0.2, emission=(1.0, 0.72, 0.30), emission_strength=5.5)
    road_mat = make_pbr_mat("Mat_WetAsphalt", (0.05, 0.052, 0.06), roughness=0.22, bump_strength=0.12, bump_scale=18.0)
    iron = make_pbr_mat("Mat_IronFence", (0.05, 0.05, 0.055), roughness=0.45, metallic=0.85)
    objs = []

    # Jalan & trotoar basah malam hari
    objs.append(add_box("Ext_Road", (18.0, 14.0, 0.1), (0, -2.5, -0.05), col, road_mat, bevel=0.0))
    objs.append(add_box("Ext_Sidewalk", (18.0, 3.2, 0.14), (0, 1.5, 0.07), col, trim, bevel=0.01))

    # Badan rumah utama 2 lantai (lebar 6.2m, tinggi 5.4m) + tetangga kiri/kanan (terrace house)
    objs.append(add_box("Ext_HouseMain", (6.2, 5.0, 5.4), (0, 5.5, 2.7), col, brick, bevel=0.02))
    objs.append(add_box("Ext_NeighborL", (5.5, 5.0, 5.4), (-5.85, 5.6, 2.7), col, brick, bevel=0.02))
    objs.append(add_box("Ext_NeighborR", (5.5, 5.0, 5.4), (5.85, 5.6, 2.7), col, brick, bevel=0.02))

    # Atap miring + cerobong asap khas London
    objs.append(add_box("Ext_RoofFront", (17.5, 3.4, 0.25), (0, 4.4, 6.25), col, roof_mat, bevel=0.02, rot=(math.radians(28), 0, 0)))
    objs.append(add_box("Ext_Chimney", (0.8, 0.8, 1.8), (1.8, 5.2, 7.1), col, brick, bevel=0.01))

    # Pintu depan nomor 284 + kanopi kecil
    objs.append(add_box("Ext_DoorFrame", (1.12, 0.15, 2.2), (-1.5, 2.98, 1.15), col, trim, bevel=0.01))
    objs.append(add_box("Ext_FrontDoor", (0.96, 0.08, 2.08), (-1.5, 2.95, 1.12), col, door_mat, bevel=0.01))
    objs.append(add_box("Ext_PorchCanopy", (1.4, 0.65, 0.12), (-1.5, 2.72, 2.30), col, trim, bevel=0.01))

    # Jendela Lantai 1 (kanan - bay window redup) & Lantai 2 (kiri gelap, kanan MENYALA kamar Janet!)
    win_specs = [
        ("Win_GroundR", (1.1, 2.96, 1.45), (1.8, 1.4), dark_win),
        ("Win_UpperL", (-1.3, 2.96, 3.95), (1.4, 1.35), dark_win),
        ("Win_UpperR_Janet", (1.2, 2.96, 3.95), (1.5, 1.35), lit_win),
    ]
    for wname, wloc, (ww, wh), wmat in win_specs:
        objs.append(add_box(f"{wname}_Frame", (ww + 0.16, 0.14, wh + 0.16), wloc, col, trim, bevel=0.008))
        objs.append(add_box(f"{wname}_Glass", (ww, 0.05, wh), (wloc[0], wloc[1] - 0.03, wloc[2]), col, wmat, bevel=0.0))
        # Palang jendela (mullion)
        objs.append(add_box(f"{wname}_BarV", (0.05, 0.08, wh), (wloc[0], wloc[1] - 0.06, wloc[2]), col, trim, bevel=0.0))
        objs.append(add_box(f"{wname}_BarH", (ww, 0.08, 0.05), (wloc[0], wloc[1] - 0.06, wloc[2] + 0.15), col, trim, bevel=0.0))

    # Pagar besi halaman depan
    objs.append(add_box("Ext_FenceWall", (6.4, 0.22, 0.55), (0.5, 1.2, 0.28), col, brick, bevel=0.01))
    for i in range(16):
        px = -2.4 + i * 0.36
        objs.append(add_cyl(f"Ext_FenceBar_{i}", 0.015, 0.72, (px, 1.2, 0.85), col, iron, verts=10))
    objs.append(add_box("Ext_FenceRail", (5.8, 0.04, 0.04), (0.3, 1.2, 1.15), col, iron, bevel=0.003))

    return parent_all_to_empty("ASSET_EnfieldHouseExterior", objs, col)


# ==============================================================================
# 2. UPGRADE RUANGAN: KAMAR TIDUR 70-AN & RUANG TAMU 70-AN
# ==============================================================================
def build_room_bedroom_70s(col):
    floor_mat = make_wood_mat("Mat_BedFloor", (0.18, 0.11, 0.06), (0.09, 0.05, 0.025), 0.52, bump_str=0.12)
    wall_mat = make_wallpaper_mat("Mat_BedWallpaper", (0.21, 0.20, 0.14), (0.30, 0.27, 0.19))
    trim_mat = make_pbr_mat("Mat_Trim_70s", (0.58, 0.55, 0.48), roughness=0.6)
    door_mat = make_wood_mat("Mat_DoorWood", (0.20, 0.12, 0.06), (0.11, 0.06, 0.03), 0.45)
    curtain_mat = make_pbr_mat("Mat_Curtain_70s", (0.45, 0.42, 0.34), roughness=0.92, bump_strength=0.12)
    rug_mat = make_rug_mat("Mat_BedRug", (0.24, 0.11, 0.08), (0.38, 0.28, 0.17))
    win_glow = make_pbr_mat("Mat_MoonGlass", (0.18, 0.28, 0.48), roughness=0.1, emission=(0.22, 0.35, 0.62), emission_strength=1.4)
    pic_frame = make_pbr_mat("Mat_PicFrame", (0.12, 0.07, 0.04), roughness=0.4)
    pic_art = make_pbr_mat("Mat_PicArt", (0.32, 0.29, 0.22), roughness=0.7)
    objs = []

    # Lantai, dinding, plafon
    objs.append(add_box("BedRoom_Floor", (4.6, 4.6, 0.1), (0, 0, -0.05), col, floor_mat, bevel=0.0))
    objs.append(add_box("BedRoom_Rug", (2.2, 1.7, 0.015), (0, 0.35, 0.008), col, rug_mat, bevel=0.005))
    objs.append(add_box("BedRoom_WallBack", (4.6, 0.12, 2.75), (0, 2.30, 1.375), col, wall_mat, bevel=0.0))
    objs.append(add_box("BedRoom_WallLeft", (0.12, 4.6, 2.75), (-2.30, 0, 1.375), col, wall_mat, bevel=0.0))
    objs.append(add_box("BedRoom_WallRight", (0.12, 4.6, 2.75), (2.30, 0, 1.375), col, wall_mat, bevel=0.0))
    objs.append(add_box("BedRoom_Ceiling", (4.6, 4.6, 0.1), (0, 0, 2.80), col, trim_mat, bevel=0.0))

    # Skirting board & cornice plafon
    objs.append(add_box("BedRoom_SkirtBack", (4.5, 0.03, 0.14), (0, 2.22, 0.07), col, trim_mat, bevel=0.004))
    objs.append(add_box("BedRoom_SkirtLeft", (0.03, 4.5, 0.14), (-2.22, 0, 0.07), col, trim_mat, bevel=0.004))
    objs.append(add_box("BedRoom_SkirtRight", (0.03, 4.5, 0.14), (2.22, 0, 0.07), col, trim_mat, bevel=0.004))
    objs.append(add_box("BedRoom_CrownBack", (4.5, 0.08, 0.08), (0, 2.20, 2.71), col, trim_mat, bevel=0.004))

    # Jendela malam + tirai di dinding kiri
    objs.append(add_box("BedRoom_WinFrame", (0.08, 1.35, 1.45), (-2.22, 0.75, 1.55), col, trim_mat, bevel=0.006))
    objs.append(add_box("BedRoom_WinGlass", (0.03, 1.20, 1.30), (-2.21, 0.75, 1.55), col, win_glow, bevel=0.0))
    objs.append(add_box("BedRoom_WinCrossV", (0.06, 0.04, 1.30), (-2.18, 0.75, 1.55), col, trim_mat, bevel=0.0))
    objs.append(add_box("BedRoom_WinCrossH", (0.06, 1.20, 0.04), (-2.18, 0.75, 1.60), col, trim_mat, bevel=0.0))
    objs.append(add_box("BedRoom_CurtainL", (0.09, 0.34, 1.75), (-2.12, 0.08, 1.48), col, curtain_mat, bevel=0.02))
    objs.append(add_box("BedRoom_CurtainR", (0.09, 0.34, 1.75), (-2.12, 1.42, 1.48), col, curtain_mat, bevel=0.02))

    # Kusen & pintu kamar sedikit terbuka di dinding kanan
    objs.append(add_box("BedRoom_DoorFrame", (0.10, 0.98, 2.12), (2.22, 0.85, 1.06), col, trim_mat, bevel=0.006))
    objs.append(add_box("BedRoom_DoorLeaf", (0.05, 0.88, 2.04), (2.02, 0.92, 1.02), col, door_mat, bevel=0.006, rot=(0, 0, math.radians(-22))))

    # Bingkai foto vintage di dinding belakang
    objs.append(add_box("BedRoom_Frame1", (0.48, 0.04, 0.62), (-0.95, 2.22, 1.72), col, pic_frame, bevel=0.006))
    objs.append(add_box("BedRoom_Art1", (0.40, 0.02, 0.54), (-0.95, 2.20, 1.72), col, pic_art, bevel=0.0))
    objs.append(add_box("BedRoom_Frame2", (0.42, 0.04, 0.34), (0.95, 2.22, 1.78), col, pic_frame, bevel=0.006))
    objs.append(add_box("BedRoom_Art2", (0.35, 0.02, 0.27), (0.95, 2.20, 1.78), col, pic_art, bevel=0.0))

    return parent_all_to_empty("ASSET_RoomBedroom70s", objs, col)


def build_room_living_70s(col):
    floor_mat = make_wood_mat("Mat_LivFloor", (0.16, 0.095, 0.05), (0.08, 0.045, 0.02), 0.48, bump_str=0.10)
    wall_mat = make_wallpaper_mat("Mat_LivWallpaper", (0.24, 0.19, 0.14), (0.34, 0.27, 0.19))
    trim_mat = make_pbr_mat("Mat_LivTrim", (0.56, 0.52, 0.45), roughness=0.6)
    rug_mat = make_rug_mat("Mat_LivRug", (0.30, 0.09, 0.08), (0.48, 0.34, 0.18))
    brick_fp = make_brick_mat("Mat_FireplaceBrick", (0.26, 0.11, 0.08), (0.16, 0.06, 0.05))
    soot = make_pbr_mat("Mat_Soot", (0.03, 0.03, 0.03), roughness=0.95)
    velvet = make_pbr_mat("Mat_Sofa_Velvet", (0.16, 0.22, 0.15), roughness=0.90, bump_strength=0.14)
    wood_mantel = make_wood_mat("Mat_MantelWood", (0.14, 0.075, 0.035), (0.07, 0.035, 0.015), 0.38)
    clock_face = make_pbr_mat("Mat_ClockFace", (0.78, 0.74, 0.64), roughness=0.4)
    curtain_mat = make_pbr_mat("Mat_LivCurtain", (0.32, 0.16, 0.13), roughness=0.92, bump_strength=0.14)
    win_glow = make_pbr_mat("Mat_LivMoon", (0.16, 0.26, 0.45), roughness=0.1, emission=(0.20, 0.32, 0.58), emission_strength=1.2)
    objs = []

    # Lantai, karpet besar, dinding, plafon
    objs.append(add_box("Liv_Floor", (5.2, 5.2, 0.1), (0, 0, -0.05), col, floor_mat, bevel=0.0))
    objs.append(add_box("Liv_Rug", (2.8, 2.2, 0.016), (0.0, 0.55, 0.008), col, rug_mat, bevel=0.006))
    objs.append(add_box("Liv_WallBack", (5.2, 0.12, 2.8), (0, 2.55, 1.4), col, wall_mat, bevel=0.0))
    objs.append(add_box("Liv_WallLeft", (0.12, 5.2, 2.8), (-2.55, 0, 1.4), col, wall_mat, bevel=0.0))
    objs.append(add_box("Liv_WallRight", (0.12, 5.2, 2.8), (2.55, 0, 1.4), col, wall_mat, bevel=0.0))
    objs.append(add_box("Liv_Ceiling", (5.2, 5.2, 0.1), (0, 0, 2.85), col, trim_mat, bevel=0.0))
    objs.append(add_box("Liv_SkirtBack", (5.1, 0.03, 0.14), (0, 2.47, 0.07), col, trim_mat, bevel=0.004))

    # Perapian bata Inggris di dinding belakang tengah + jam antik
    objs.append(add_box("Liv_FireplaceBody", (1.45, 0.42, 1.18), (0.0, 2.30, 0.59), col, brick_fp, bevel=0.01))
    objs.append(add_box("Liv_FireplaceHole", (0.72, 0.35, 0.72), (0.0, 2.15, 0.36), col, soot, bevel=0.005))
    objs.append(add_box("Liv_MantelShelf", (1.62, 0.50, 0.07), (0.0, 2.28, 1.21), col, wood_mantel, bevel=0.008))
    objs.append(add_box("Liv_ClockBody", (0.28, 0.12, 0.22), (0.0, 2.26, 1.35), col, wood_mantel, bevel=0.008))
    objs.append(add_cyl("Liv_ClockDial", 0.075, 0.02, (0.0, 2.19, 1.36), col, clock_face, rot=(math.radians(90), 0, 0)))

    # Sofa beludru hijau 70-an di kiri
    objs.append(add_box("Liv_SofaBase", (0.88, 1.85, 0.40), (-1.92, 0.85, 0.20), col, velvet, bevel=0.04))
    objs.append(add_box("Liv_SofaBack", (0.24, 1.85, 0.52), (-2.26, 0.85, 0.64), col, velvet, bevel=0.04))
    objs.append(add_box("Liv_SofaArmL", (0.88, 0.20, 0.58), (-1.92, -0.02, 0.34), col, velvet, bevel=0.03))
    objs.append(add_box("Liv_SofaArmR", (0.88, 0.20, 0.58), (-1.92, 1.72, 0.34), col, velvet, bevel=0.03))

    # Jendela & tirai di kanan
    objs.append(add_box("Liv_WinGlass", (0.04, 1.45, 1.55), (2.46, 0.85, 1.55), col, win_glow, bevel=0.0))
    objs.append(add_box("Liv_Curtain1", (0.12, 0.38, 2.10), (2.36, 0.05, 1.35), col, curtain_mat, bevel=0.025))
    objs.append(add_box("Liv_Curtain2", (0.12, 0.38, 2.10), (2.36, 1.65, 1.35), col, curtain_mat, bevel=0.025))

    return parent_all_to_empty("ASSET_RoomLiving70s", objs, col)


# ==============================================================================
# 3. ASET BARU: MEJA KERJA PENELITI, SILUET JANET (DUDUK & MELAYANG), CLIPBOARD, CCTV
# ==============================================================================
def build_writing_desk_70s(col):
    wood = make_wood_mat("Mat_Desk_Walnut", (0.19, 0.105, 0.05), (0.09, 0.048, 0.022), 0.38, bump_str=0.07)
    brass = make_pbr_mat("Mat_DeskBrass", (0.62, 0.48, 0.20), roughness=0.32, metallic=0.88)
    objs = []

    # Daun meja lebar 1.35m x 0.68m, tinggi 0.76m
    objs.append(add_box("Desk_Top", (1.35, 0.68, 0.04), (0, 0, 0.74), col, wood, bevel=0.008))
    # 4 kaki
    for sx in (-0.62, 0.62):
        for sy in (-0.28, 0.28):
            objs.append(add_box("Desk_Leg", (0.05, 0.05, 0.72), (sx, sy, 0.36), col, wood, bevel=0.005))
    # Laci samping kanan
    objs.append(add_box("Desk_DrawerBox", (0.38, 0.60, 0.42), (0.42, 0, 0.51), col, wood, bevel=0.008))
    for i, z in enumerate((0.40, 0.60), 1):
        objs.append(add_box(f"Desk_DrawerFace_{i}", (0.34, 0.025, 0.16), (0.42, -0.31, z), col, wood, bevel=0.004))
        objs.append(add_cyl(f"Desk_Knob_{i}", 0.012, 0.02, (0.42, -0.33, z), col, brass, rot=(math.radians(90), 0, 0)))

    return parent_all_to_empty("ASSET_WritingDesk70s", objs, col)


def _build_girl_parts(col, sitting=False, levitating=False):
    skin = make_pbr_mat("Mat_Girl_Skin", (0.58, 0.45, 0.38), roughness=0.68)
    hair = make_pbr_mat("Mat_Girl_Hair", (0.07, 0.05, 0.035), roughness=0.82)
    gown = make_pbr_mat("Mat_Girl_Nightgown", (0.72, 0.74, 0.76), roughness=0.90, bump_strength=0.10)
    objs = []

    if sitting:
        # Duduk kaku di kursi/kasur (pinggul di Z=0.48)
        objs.append(add_sphere("Girl_Head", 0.095, (0, -0.02, 1.12), col, skin, scale=(0.92, 1.0, 1.12)))
        objs.append(add_sphere("Girl_HairTop", 0.105, (0, 0.01, 1.15), col, hair, scale=(0.98, 1.06, 1.05)))
        objs.append(add_box("Girl_HairBack", (0.19, 0.07, 0.28), (0, 0.09, 1.00), col, hair, bevel=0.025))
        objs.append(add_cyl("Girl_Torso", 0.115, 0.44, (0, 0.02, 0.78), col, gown, verts=20))
        objs.append(add_box("Girl_SkirtLap", (0.28, 0.38, 0.16), (0, -0.14, 0.54), col, gown, bevel=0.04))
        for sx in (-0.15, 0.15):
            objs.append(add_cyl("Girl_Arm", 0.036, 0.34, (sx, -0.05, 0.72), col, gown, rot=(math.radians(28), 0, 0)))
            objs.append(add_cyl("Girl_LegLower", 0.042, 0.38, (sx * 0.55, -0.32, 0.28), col, skin))
    elif levitating:
        # Pose ikonik melayang Daily Mirror: tubuh miring terangkat di udara (pusat di Z=1.15)
        objs.append(add_sphere("Girl_Head", 0.095, (-0.36, 0.0, 1.24), col, skin, scale=(0.92, 1.0, 1.12)))
        objs.append(add_sphere("Girl_Hair", 0.108, (-0.40, 0.02, 1.22), col, hair, scale=(1.1, 1.05, 1.0)))
        objs.append(add_box("Girl_HairTrail", (0.22, 0.16, 0.12), (-0.50, 0.0, 1.14), col, hair, bevel=0.035, rot=(0, math.radians(-22), 0)))
        # Badan + gaun tidur melayang miring
        objs.append(add_cyl("Girl_Torso", 0.115, 0.50, (-0.06, 0.0, 1.15), col, gown, rot=(0, math.radians(78), 0)))
        objs.append(add_cyl("Girl_GownFlow", 0.165, 0.48, (0.26, 0.0, 1.04), col, gown, rot=(0, math.radians(70), 0)))
        # Tangan terbentang dramatis
        objs.append(add_cyl("Girl_ArmL", 0.035, 0.42, (-0.14, -0.22, 1.18), col, gown, rot=(math.radians(58), math.radians(20), 0)))
        objs.append(add_cyl("Girl_ArmR", 0.035, 0.42, (-0.14, 0.22, 1.22), col, gown, rot=(math.radians(-52), math.radians(15), 0)))
        # Kaki menggantung miring di udara
        objs.append(add_cyl("Girl_LegL", 0.040, 0.42, (0.52, -0.07, 0.90), col, skin, rot=(0, math.radians(58), 0)))
        objs.append(add_cyl("Girl_LegR", 0.040, 0.42, (0.56, 0.08, 0.95), col, skin, rot=(0, math.radians(68), 0)))

    return objs


def build_silhouette_girl_sitting(col):
    objs = _build_girl_parts(col, sitting=True)
    return parent_all_to_empty("ASSET_GirlSitting", objs, col)


def build_silhouette_girl_levitating(col):
    objs = _build_girl_parts(col, levitating=True)
    return parent_all_to_empty("ASSET_GirlLevitating", objs, col)


def build_police_clipboard(col):
    board = make_wood_mat("Mat_ClipWood", (0.28, 0.18, 0.09), (0.18, 0.11, 0.05), 0.6)
    paper = make_pbr_mat("Mat_ReportPaper", (0.82, 0.79, 0.72), roughness=0.9)
    ink = make_pbr_mat("Mat_ReportInk", (0.08, 0.09, 0.12), roughness=0.7)
    red_bar = make_pbr_mat("Mat_ReportRed", (0.55, 0.09, 0.08), roughness=0.6)
    chrome = make_pbr_mat("Mat_ClipChrome", (0.78, 0.78, 0.80), roughness=0.22, metallic=0.92)
    pen_mat = make_pbr_mat("Mat_PenBlue", (0.06, 0.14, 0.36), roughness=0.35)
    objs = []

    objs.append(add_box("Clip_Board", (0.24, 0.34, 0.008), (0, 0, 0.004), col, board, bevel=0.003))
    objs.append(add_box("Clip_Metal", (0.10, 0.04, 0.018), (0, 0.145, 0.016), col, chrome, bevel=0.003))
    objs.append(add_box("Clip_Paper", (0.21, 0.29, 0.003), (0, -0.01, 0.010), col, paper, bevel=0.0))
    # Header merah & baris teks pernyataan resmi
    objs.append(add_box("Clip_HeaderRed", (0.17, 0.022, 0.001), (0, 0.10, 0.0125), col, red_bar, bevel=0.0))
    for i in range(9):
        w = 0.165 if i % 3 != 2 else 0.115
        objs.append(add_box(f"Clip_Line_{i}", (w, 0.005, 0.001), (-0.082 + w / 2, 0.065 - i * 0.020, 0.0125), col, ink, bevel=0.0))
    # Tanda tangan di bawah + pulpen
    objs.append(add_box("Clip_Sign", (0.07, 0.012, 0.001), (0.04, -0.125, 0.0125), col, pen_mat, bevel=0.0, rot=(0, 0, math.radians(-8))))
    objs.append(add_cyl("Clip_Pen", 0.005, 0.14, (0.10, -0.06, 0.016), col, pen_mat, rot=(math.radians(90), 0, math.radians(24))))

    return parent_all_to_empty("ASSET_PoliceClipboard", objs, col)


def build_surveillance_camera(col):
    body = make_pbr_mat("Mat_CCTV_Body", (0.22, 0.23, 0.24), roughness=0.45, metallic=0.6)
    dark = make_pbr_mat("Mat_CCTV_Dark", (0.05, 0.05, 0.06), roughness=0.5, metallic=0.7)
    glass = make_pbr_mat("Mat_CCTV_Glass", (0.04, 0.08, 0.14), roughness=0.05, metallic=0.3)
    led = make_pbr_mat("Mat_CCTV_LED", (1.0, 0.06, 0.06), roughness=0.2, emission=(1.0, 0.05, 0.05), emission_strength=10.0)
    objs = []

    # Tripod 3 kaki (tinggi kepala kamera ~1.15m)
    objs.append(add_cyl("CCTV_HeadBase", 0.045, 0.05, (0, 0, 1.12), col, dark))
    for ang in (0, 120, 240):
        rad = math.radians(ang)
        lx = math.sin(rad) * 0.22
        ly = math.cos(rad) * 0.22
        objs.append(add_cyl(f"CCTV_Leg_{ang}", 0.012, 1.18, (lx, ly, 0.56), col, dark, rot=(math.radians(-18) * math.cos(rad), math.radians(18) * math.sin(rad), 0)))
    # Badan kamera CCTV 70-an
    objs.append(add_box("CCTV_Body", (0.14, 0.26, 0.12), (0, 0, 1.22), col, body, bevel=0.008))
    objs.append(add_cyl("CCTV_Lens", 0.038, 0.09, (0, -0.17, 1.22), col, dark, rot=(math.radians(90), 0, 0)))
    objs.append(add_cyl("CCTV_Glass", 0.032, 0.01, (0, -0.215, 1.22), col, glass, rot=(math.radians(90), 0, 0)))
    objs.append(add_cyl("CCTV_LED", 0.007, 0.01, (0.045, -0.132, 1.25), col, led, rot=(math.radians(90), 0, 0)))

    return parent_all_to_empty("ASSET_SurveillanceCamera", objs, col)


# ==============================================================================
# 4. UPGRADE ASET LAMA: RECORDER (SPOKES + VU + MIC), BENT SPOON (TERBACA JELAS!),
#    NEWSPAPER ARCHIVE, DRESSER, CHAIR, BED, LAMP, FLASHLIGHT, CAMERA
# ==============================================================================
def build_reel_to_reel_recorder(col):
    body_mat = make_pbr_mat("Mat_Recorder_Body", (0.12, 0.12, 0.13), roughness=0.42, metallic=0.35)
    wood_side = make_wood_mat("Mat_Recorder_Wood", (0.18, 0.095, 0.045), (0.09, 0.045, 0.02), 0.4)
    metal_mat = make_pbr_mat("Mat_Recorder_Silver", (0.72, 0.72, 0.75), roughness=0.25, metallic=0.88)
    tape_mat = make_pbr_mat("Mat_Tape_Brown", (0.07, 0.035, 0.02), roughness=0.30)
    vu_glow = make_pbr_mat("Mat_VU_Glow", (1.0, 0.78, 0.35), roughness=0.2, emission=(1.0, 0.72, 0.28), emission_strength=4.5)
    needle_mat = make_pbr_mat("Mat_Needle", (0.08, 0.02, 0.02), roughness=0.4)
    rec_led = make_pbr_mat("Mat_REC_LED", (0.95, 0.04, 0.04), roughness=0.15, emission=(1.0, 0.03, 0.03), emission_strength=14.0)
    objs = []

    # Casing utama + panel samping kayu vintage
    objs.append(add_box("Recorder_Case", (0.44, 0.34, 0.14), (0, 0, 0.07), col, body_mat, bevel=0.008))
    objs.append(add_box("Recorder_SideL", (0.025, 0.35, 0.145), (-0.225, 0, 0.072), col, wood_side, bevel=0.004))
    objs.append(add_box("Recorder_SideR", (0.025, 0.35, 0.145), (0.225, 0, 0.072), col, wood_side, bevel=0.004))
    objs.append(add_box("Recorder_Faceplate", (0.40, 0.12, 0.015), (0, -0.10, 0.145), col, metal_mat, bevel=0.003))

    # 2 Reel Pita BERJARI-JARI (spokes) agar putaran terlihat jelas saat dianimasikan!
    for idx, rx in enumerate((-0.115, 0.115), 1):
        reel_root = bpy.data.objects.new(f"Recorder_Reel_{idx}_Pivot", None)
        reel_root.location = (rx, 0.055, 0.162)
        col.objects.link(reel_root)
        objs.append(reel_root)

        # Pita gelap di dalam + cincin luar + 3 jari-jari perak
        tape = add_cyl(f"Reel_{idx}_Tape", 0.072, 0.014, (rx, 0.055, 0.156), col, tape_mat, verts=32)
        hub = add_cyl(f"Reel_{idx}_Hub", 0.024, 0.022, (rx, 0.055, 0.164), col, metal_mat, verts=20)
        parts = [tape, hub]
        for s in range(3):
            ang = math.radians(s * 120 + (20 if idx == 2 else 0))
            spoke = add_box(f"Reel_{idx}_Spoke_{s}", (0.165, 0.016, 0.005), (rx, 0.055, 0.168), col, metal_mat, bevel=0.001, rot=(0, 0, ang))
            parts.append(spoke)
        # Rim luar pakai torus
        bpy.ops.mesh.primitive_torus_add(major_radius=0.088, minor_radius=0.006, location=(rx, 0.055, 0.168))
        rim = bpy.context.active_object
        rim.name = f"Reel_{idx}_Rim"
        rim.data.materials.append(metal_mat)
        bpy.ops.object.shade_smooth()
        link_to_col(rim, col)
        parts.append(rim)

        for p in parts:
            p.parent = reel_root
            p.matrix_parent_inverse = reel_root.matrix_world.inverted()

    # Jalur pita ke tape head
    objs.append(add_box("Recorder_TapeHead", (0.08, 0.04, 0.028), (0, -0.045, 0.156), col, metal_mat, bevel=0.004))

    # VU Meter bercahaya kuning + jarum yang bisa dianimasikan!
    objs.append(add_box("Recorder_VUBack", (0.095, 0.052, 0.008), (-0.01, -0.115, 0.155), col, vu_glow, bevel=0.002))
    needle = add_box("Recorder_VU_Needle", (0.004, 0.042, 0.004), (-0.01, -0.115, 0.162), col, needle_mat, bevel=0.0)
    objs.append(needle)

    # Tombol kontrol + Lampu REC Merah
    for i in range(4):
        objs.append(add_box(f"Recorder_Btn_{i+1}", (0.025, 0.032, 0.018), (-0.16 + i * 0.034, -0.115, 0.158), col, body_mat, bevel=0.002))
    objs.append(add_cyl("Recorder_REC_Light", 0.010, 0.014, (0.145, -0.115, 0.158), col, rec_led))

    # Mikrofon retro di samping recorder (di atas meja)
    objs.append(add_cyl("Mic_Base", 0.048, 0.015, (-0.31, -0.05, 0.008), col, body_mat))
    objs.append(add_cyl("Mic_Stand", 0.007, 0.16, (-0.31, -0.05, 0.09), col, metal_mat))
    objs.append(add_sphere("Mic_Head", 0.028, (-0.31, -0.05, 0.185), col, metal_mat, scale=(0.85, 0.85, 1.35)))

    return parent_all_to_empty("ASSET_ReelToReelRecorder", objs, col)


def build_bent_spoon(col):
    """Sendok logam 3D proporsional dengan cekungan jelas & tekukan tajam 70 derajat."""
    silver = make_pbr_mat("Mat_Spoon_Chrome", (0.86, 0.86, 0.90), roughness=0.14, metallic=0.96)
    objs = []

    # 1. Gagang ramping panjang (12cm) berbaring di meja (sepanjang sumbu X)
    objs.append(add_box("Spoon_HandleEnd", (0.065, 0.018, 0.0035), (-0.068, 0, 0.004), col, silver, bevel=0.0015))
    objs.append(add_box("Spoon_HandleMid", (0.055, 0.010, 0.0035), (-0.015, 0, 0.004), col, silver, bevel=0.0012))

    # 2. Leher sendok bengkok tajam ke atas (~65 derajat!)
    objs.append(add_box("Spoon_BentNeck", (0.045, 0.009, 0.0035), (0.022, 0, 0.024), col, silver, bevel=0.0012, rot=(0, math.radians(-62), 0)))

    # 3. Kepala sendok (cekung tipis khas sendok makan menggunakan BMesh shell)
    mesh = bpy.data.meshes.new("Spoon_Bowl_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=1.0)
    # Potong bagian atas sphere agar menjadi mangkuk cekung sendok yang terbuka!
    to_del = [v for v in bm.verts if v.co.z > 0.15]
    bmesh.ops.delete(bm, geom=to_del, context='VERTS')
    for v in bm.verts:
        v.co.x *= 0.036  # panjang kepala sendok 7.2cm
        v.co.y *= 0.022  # lebar 4.4cm
        v.co.z *= 0.012  # kedalaman cekungan
    bm.to_mesh(mesh)
    bm.free()

    bowl = bpy.data.objects.new("Spoon_Bowl", mesh)
    bowl.location = (0.048, 0, 0.072)
    bowl.rotation_euler = (0, math.radians(-58), 0)
    sol = bowl.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness = 0.0025
    bowl.data.materials.append(silver)
    col.objects.link(bowl)
    for p in bowl.data.polygons:
        p.use_smooth = True
    objs.append(bowl)

    return parent_all_to_empty("ASSET_BentSpoon", objs, col)


def build_archive_stack(col):
    paper = make_pbr_mat("Mat_NewsPaper", (0.76, 0.72, 0.60), roughness=0.92, bump_strength=0.05)
    folder = make_pbr_mat("Mat_ManilaFolder", (0.62, 0.50, 0.32), roughness=0.88)
    ink = make_pbr_mat("Mat_NewsInk", (0.08, 0.08, 0.09), roughness=0.8)
    photo_bw = make_pbr_mat("Mat_PhotoBW", (0.24, 0.24, 0.26), roughness=0.3)
    cassette = make_pbr_mat("Mat_CassetteBody", (0.10, 0.10, 0.11), roughness=0.38)
    label = make_pbr_mat("Mat_CassetteLabel", (0.85, 0.82, 0.74), roughness=0.7)
    objs = []

    # Tumpukan koran & map arsip
    for i in range(5):
        rot_z = math.radians((i - 2) * 5.0)
        mat = folder if i % 2 == 0 else paper
        objs.append(add_box(f"Archive_Doc_{i+1}", (0.26, 0.34, 0.010), (0, 0, 0.005 + i * 0.011), col, mat, bevel=0.002, rot=(0, 0, rot_z)))

    # Halaman koran paling atas dengan blok headline & foto hitam-putih
    top_z = 0.062
    objs.append(add_box("News_HeadlineBar", (0.22, 0.036, 0.001), (0, 0.125, top_z), col, ink, bevel=0.0))
    objs.append(add_box("News_PhotoBox", (0.11, 0.11, 0.0015), (-0.05, 0.03, top_z), col, photo_bw, bevel=0.0))
    for r in range(6):
        objs.append(add_box(f"News_ColR_{r}", (0.085, 0.007, 0.001), (0.062, 0.075 - r * 0.018, top_z), col, ink, bevel=0.0))
    for r in range(4):
        objs.append(add_box(f"News_ColB_{r}", (0.21, 0.007, 0.001), (0, -0.055 - r * 0.020, top_z), col, ink, bevel=0.0))

    # 2 Kaset audio SPR dengan label putih
    for idx, (cx, cy, rotz) in enumerate(((0.08, -0.08, 18), (-0.06, -0.10, -24)), 1):
        objs.append(add_box(f"Cassette_{idx}", (0.10, 0.064, 0.014), (cx, cy, top_z + 0.008), col, cassette, bevel=0.002, rot=(0, 0, math.radians(rotz))))
        objs.append(add_box(f"Cassette_{idx}_Lbl", (0.082, 0.036, 0.0015), (cx, cy, top_z + 0.0155), col, label, bevel=0.0, rot=(0, 0, math.radians(rotz))))

    return parent_all_to_empty("ASSET_ArchiveStack", objs, col)


def build_chest_of_drawers(col):
    wood_dark = make_wood_mat("Mat_Wood_OakDark", (0.16, 0.09, 0.045), (0.08, 0.04, 0.02), 0.42, bump_str=0.09)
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
    wood = make_wood_mat("Mat_Wood_Chair", (0.22, 0.12, 0.055), (0.11, 0.055, 0.025), 0.46, bump_str=0.08)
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
    wood = make_wood_mat("Mat_Wood_Bed", (0.16, 0.085, 0.042), (0.075, 0.038, 0.018), 0.48, bump_str=0.08)
    mattress_mat = make_pbr_mat("Mat_Mattress_70s", (0.65, 0.62, 0.54), roughness=0.92, bump_strength=0.10)
    blanket_mat = make_pbr_mat("Mat_Blanket_Plaid", (0.32, 0.14, 0.12), roughness=0.92, bump_strength=0.14)
    pillow_mat = make_pbr_mat("Mat_Pillow", (0.78, 0.76, 0.70), roughness=0.88, bump_strength=0.08)
    objs = []
    objs.append(add_box("Bed_Frame", (0.98, 1.95, 0.14), (0, 0, 0.26), col, wood, bevel=0.01))
    objs.append(add_box("Bed_Headboard", (1.02, 0.06, 0.95), (0, 0.96, 0.475), col, wood, bevel=0.012))
    objs.append(add_box("Bed_Footboard", (1.02, 0.06, 0.58), (0, -0.96, 0.29), col, wood, bevel=0.012))
    objs.append(add_box("Bed_Mattress", (0.92, 1.88, 0.18), (0, 0, 0.41), col, mattress_mat, bevel=0.035))
    objs.append(add_box("Bed_Blanket", (0.96, 1.32, 0.06), (0, -0.26, 0.51), col, blanket_mat, bevel=0.025))
    objs.append(add_box("Bed_Pillow", (0.58, 0.36, 0.11), (0, 0.68, 0.54), col, pillow_mat, bevel=0.04))
    return parent_all_to_empty("ASSET_VintageBed", objs, col)


def build_bedside_lamp(col):
    ceramic = make_pbr_mat("Mat_Lamp_Ceramic", (0.22, 0.26, 0.20), roughness=0.25)
    shade = make_pbr_mat("Mat_Lamp_Shade", (0.88, 0.74, 0.45), roughness=0.75, emission=(1.0, 0.72, 0.30), emission_strength=4.0)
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
    metal = make_pbr_mat("Mat_Flashlight_Metal", (0.07, 0.07, 0.08), roughness=0.30, metallic=0.92)
    lens = make_pbr_mat("Mat_Flashlight_Lens", (0.98, 0.96, 0.88), roughness=0.1, emission=(1.0, 0.95, 0.82), emission_strength=8.0)
    objs = []
    objs.append(add_cyl("Flashlight_Tube", 0.022, 0.24, (0, 0, 0.022), col, metal, rot=(math.radians(90), 0, 0)))
    objs.append(add_cyl("Flashlight_Head", 0.036, 0.05, (0, -0.14, 0.022), col, metal, rot=(math.radians(90), 0, 0)))
    objs.append(add_cyl("Flashlight_Lens", 0.032, 0.008, (0, -0.166, 0.022), col, lens, rot=(math.radians(90), 0, 0)))
    return parent_all_to_empty("ASSET_PoliceFlashlight", objs, col)


def build_retro_camera(col):
    body = make_pbr_mat("Mat_Cam_Black", (0.06, 0.06, 0.065), roughness=0.50)
    chrome = make_pbr_mat("Mat_Cam_Chrome", (0.80, 0.80, 0.84), roughness=0.20, metallic=0.94)
    glass = make_pbr_mat("Mat_Cam_Glass", (0.04, 0.07, 0.12), roughness=0.05, metallic=0.2)
    flash = make_pbr_mat("Mat_Cam_Flash", (0.98, 0.98, 1.0), roughness=0.15, emission=(1.0, 1.0, 1.0), emission_strength=2.5)
    objs = []
    objs.append(add_box("Cam_Body", (0.145, 0.045, 0.085), (0, 0, 0.0425), col, body, bevel=0.005))
    objs.append(add_box("Cam_TopPlate", (0.145, 0.046, 0.02), (0, 0, 0.085), col, chrome, bevel=0.004))
    objs.append(add_cyl("Cam_LensBarrel", 0.030, 0.055, (0, -0.045, 0.045), col, body, rot=(math.radians(90), 0, 0)))
    objs.append(add_cyl("Cam_LensGlass", 0.025, 0.008, (0, -0.072, 0.045), col, glass, rot=(math.radians(90), 0, 0)))
    objs.append(add_box("Cam_FlashUnit", (0.065, 0.04, 0.055), (0, 0, 0.125), col, body, bevel=0.004))
    objs.append(add_box("Cam_FlashGlass", (0.052, 0.006, 0.032), (0, -0.021, 0.130), col, flash, bevel=0.002))
    return parent_all_to_empty("ASSET_RetroCamera", objs, col)


# ==============================================================================
# EKSEKUSI & SIMPAN SEMUA ASET V2
# ==============================================================================
BUILDERS = {
    "enfield_house_exterior": build_enfield_house_exterior,
    "room_bedroom_70s": build_room_bedroom_70s,
    "room_living_70s": build_room_living_70s,
    "writing_desk_70s": build_writing_desk_70s,
    "silhouette_girl_sitting": build_silhouette_girl_sitting,
    "silhouette_girl_levitating": build_silhouette_girl_levitating,
    "police_clipboard": build_police_clipboard,
    "surveillance_camera": build_surveillance_camera,
    "chest_of_drawers": build_chest_of_drawers,
    "wooden_chair": build_wooden_chair,
    "vintage_bed": build_vintage_bed,
    "bedside_lamp": build_bedside_lamp,
    "police_flashlight": build_police_flashlight,
    "reel_to_reel_recorder": build_reel_to_reel_recorder,
    "retro_camera": build_retro_camera,
    "bent_spoon": build_bent_spoon,
    "archive_stack": build_archive_stack,
}


def main():
    for asset_name, fn in BUILDERS.items():
        reset_scene()
        col = get_or_create_collection(asset_name)
        fn(col)
        out_path = os.path.join(ASSETS_DIR, f"{asset_name}.blend")
        bpy.ops.wm.save_as_mainfile(filepath=out_path)
        print(f"[OK] Saved V2 Asset: {out_path}")

    print(f"\n[DONE] Total {len(BUILDERS)} assets generated in {ASSETS_DIR}")


if __name__ == "__main__":
    main()
