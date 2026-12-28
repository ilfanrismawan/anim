import bpy
import math
from pathlib import Path

PROJECT_DIR = Path(r"D:\Anim\video\merinding")
ASSET_OUT = PROJECT_DIR / "assets" / "kamar_mandi_indo.blend"
QA_TMP_DIR = PROJECT_DIR / "previews" / "tmp"

FPS = 60
USE_VOLUME_HAZE = False


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def setup_render_eevee(samples=8, res_pct=35):
    scene = bpy.context.scene
    scene.render.engine = (
        "BLENDER_EEVEE_NEXT"
        if "BLENDER_EEVEE_NEXT" in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items
        else "BLENDER_EEVEE"
    )
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.resolution_percentage = res_pct
    scene.render.fps = FPS
    scene.render.fps_base = 1.0
    scene.eevee.taa_render_samples = samples
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass

    world = bpy.data.worlds.new("World_KamarMandi")
    scene.world = world
    if world.node_tree is None:
        world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.015, 0.022, 0.032, 1.0)
    bg.inputs["Strength"].default_value = 0.30
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def make_tile_mat(name, col_a, col_b, scale=8.0, roughness=0.32):
    mat = bpy.data.materials.new(name)
    if mat.node_tree is None:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Specular IOR Level"].default_value = 0.45

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.inputs["Scale"].default_value = scale
    brick.inputs["Mortar Size"].default_value = 0.025
    brick.inputs["Mortar Smooth"].default_value = 0.1
    brick.inputs["Brick Width"].default_value = 0.5
    brick.inputs["Row Height"].default_value = 0.5
    brick.inputs["Color1"].default_value = col_a
    brick.inputs["Color2"].default_value = col_b
    brick.inputs["Mortar"].default_value = (0.18, 0.20, 0.22, 1.0)

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.15
    bump.inputs["Distance"].default_value = 0.01

    nt.links.new(tex_coord.outputs["Object"], brick.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_clay_mat(name, color, roughness=0.68, sss=0.10, bump_str=0.10):
    mat = bpy.data.materials.new(name)
    if mat.node_tree is None:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = roughness
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = sss

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 18.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_str
    bump.inputs["Distance"].default_value = 0.008

    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_emissive_mat(name, color, strength=4.0):
    mat = bpy.data.materials.new(name)
    if mat.node_tree is None:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = color
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat


def link_to_col(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def smooth_obj(obj):
    if obj.type == "MESH":
        for p in obj.data.polygons:
            p.use_smooth = True


def add_box(name, loc, scale, mat, col, bevel=0.012):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    if bevel > 0:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 2
    if mat:
        obj.data.materials.append(mat)
    link_to_col(obj, col)
    return obj


def build_kamar_mandi():
    col = bpy.data.collections.new("ENV_KamarMandi")
    bpy.context.scene.collection.children.link(col)

    # Materials
    mat_tile_wall = make_tile_mat("Mat_WallTile", (0.72, 0.82, 0.84, 1), (0.66, 0.77, 0.80, 1), scale=5.5, roughness=0.28)
    mat_tile_floor = make_tile_mat("Mat_FloorTile", (0.36, 0.42, 0.45, 1), (0.32, 0.38, 0.41, 1), scale=6.0, roughness=0.42)
    mat_plaster = make_clay_mat("Mat_UpperPlaster", (0.78, 0.76, 0.72, 1), roughness=0.85)
    mat_bak = make_tile_mat("Mat_BakMandi", (0.28, 0.56, 0.64, 1), (0.24, 0.50, 0.58, 1), scale=7.0, roughness=0.25)
    mat_water = make_clay_mat("Mat_Water", (0.18, 0.55, 0.68, 1), roughness=0.08, sss=0.25, bump_str=0.04)
    mat_gayung = make_clay_mat("Mat_GayungPink", (0.86, 0.28, 0.42, 1), roughness=0.42, sss=0.10, bump_str=0.04)
    mat_pvc = make_clay_mat("Mat_DoorPVC", (0.84, 0.86, 0.88, 1), roughness=0.45)
    mat_chrome = make_clay_mat("Mat_Chrome", (0.78, 0.80, 0.82, 1), roughness=0.18, sss=0.0, bump_str=0.02)
    mat_warm_orb = make_emissive_mat("Mat_WarmSteamOrb", (1.0, 0.58, 0.22, 1.0), strength=3.5)
    mat_cool_orb = make_emissive_mat("Mat_CoolAirOrb", (0.25, 0.78, 1.0, 1.0), strength=3.5)

    # 1. Room Shell (2.2m wide X, 2.4m deep Y, 2.6m high Z)
    add_box("KM_Floor", (0.0, 0.0, -0.05), (2.4, 2.6, 0.10), mat_tile_floor, col, bevel=0.0)
    add_box("KM_Ceiling", (0.0, 0.0, 2.65), (2.4, 2.6, 0.10), mat_plaster, col, bevel=0.0)

    # Back Wall (Y = +1.2) — lower tile + upper plaster
    add_box("Wall_Back_Tile", (0.0, 1.22, 0.80), (2.4, 0.12, 1.60), mat_tile_wall, col, bevel=0.005)
    add_box("Wall_Back_Upper", (0.0, 1.24, 2.10), (2.4, 0.12, 1.05), mat_plaster, col, bevel=0.005)

    # Left Wall (X = -1.1)
    add_box("Wall_Left_Tile", (-1.12, 0.0, 0.80), (0.12, 2.6, 1.60), mat_tile_wall, col, bevel=0.005)
    add_box("Wall_Left_Upper", (-1.14, 0.0, 2.10), (0.12, 2.6, 1.05), mat_plaster, col, bevel=0.005)

    # Right Wall (X = +1.1) with Door Opening at Y = -0.35
    add_box("Wall_Right_Back", (1.12, 0.75, 1.30), (0.12, 1.0, 2.60), mat_tile_wall, col, bevel=0.005)
    add_box("Wall_Right_Header", (1.12, -0.35, 2.35), (0.12, 1.2, 0.50), mat_plaster, col, bevel=0.005)

    # 2. Classic Indonesian Bak Mandi (corner Left-Back) + Water + Gayung + Kran
    add_box("Bak_Wall_Front", (-0.65, 0.35, 0.42), (0.90, 0.10, 0.84), mat_bak, col, bevel=0.015)
    add_box("Bak_Wall_Right", (-0.25, 0.78, 0.42), (0.10, 0.86, 0.84), mat_bak, col, bevel=0.015)
    add_box("Bak_Water", (-0.66, 0.78, 0.68), (0.80, 0.78, 0.06), mat_water, col, bevel=0.0)

    # Gayung (Scoop resting on bak rim)
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.075, depth=0.12, location=(-0.38, 0.35, 0.90))
    gayung_cup = bpy.context.active_object
    gayung_cup.name = "Gayung_Cup"
    smooth_obj(gayung_cup)
    gayung_cup.data.materials.append(mat_gayung)
    link_to_col(gayung_cup, col)

    add_box("Gayung_Handle", (-0.24, 0.35, 0.91), (0.18, 0.028, 0.022), mat_gayung, col, bevel=0.006)

    # Faucet (Kran Air)
    add_box("Kran_Pipe", (-0.65, 1.08, 1.06), (0.04, 0.18, 0.04), mat_chrome, col, bevel=0.008)
    add_box("Kran_Spout", (-0.65, 1.00, 1.01), (0.036, 0.04, 0.08), mat_chrome, col, bevel=0.008)

    # 3. PVC Bathroom Door (slightly ajar ~28 deg for cool draft entry)
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(1.08, 0.15, 0.0))
    hinge = bpy.context.active_object
    hinge.name = "Door_Hinge_Pivot"
    hinge.rotation_euler = (0.0, 0.0, math.radians(-28))
    link_to_col(hinge, col)

    door = add_box("KM_Door_PVC", (1.08, -0.25, 1.05), (0.05, 0.80, 2.08), mat_pvc, col, bevel=0.01)
    door.parent = hinge
    door.matrix_parent_inverse = hinge.matrix_world.inverted()

    # 4. Warm Steam & Cool Draft Micro-Temperature Particles (for S15)
    for i, loc in enumerate([(-0.55, 0.72, 1.05), (-0.42, 0.58, 1.25), (-0.25, 0.65, 1.42)]):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=0.045, location=loc)
        orb = bpy.context.active_object
        orb.name = f"Warm_Steam_Orb_{i+1}"
        smooth_obj(orb)
        orb.data.materials.append(mat_warm_orb)
        link_to_col(orb, col)

    for i, loc in enumerate([(0.72, -0.35, 1.15), (0.45, -0.22, 1.28), (0.20, -0.10, 1.38)]):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=0.040, location=loc)
        orb = bpy.context.active_object
        orb.name = f"Cool_Draft_Orb_{i+1}"
        smooth_obj(orb)
        orb.data.materials.append(mat_cool_orb)
        link_to_col(orb, col)

    # 5. Lighting: Warm Bathroom Ceiling Key + Cool Blue Hallway Spill through Ajar Door
    bpy.ops.object.light_add(type="AREA", location=(-0.2, 0.2, 2.48), rotation=(0.0, 0.0, 0.0))
    l_key = bpy.context.active_object
    l_key.name = "Light_KM_WarmKey"
    l_key.data.energy = 65.0
    l_key.data.color = (1.0, 0.86, 0.68)
    l_key.data.size = 0.9

    bpy.ops.object.light_add(type="SPOT", location=(1.45, -0.55, 1.65), rotation=(math.radians(78), 0.0, math.radians(72)))
    l_cool = bpy.context.active_object
    l_cool.name = "Light_Hallway_CoolDraft"
    l_cool.data.energy = 85.0
    l_cool.data.color = (0.38, 0.72, 1.0)
    l_cool.data.spot_size = math.radians(65)
    l_cool.data.spot_blend = 0.5


def render_qa_views():
    QA_TMP_DIR.mkdir(parents=True, exist_ok=True)
    for old_png in QA_TMP_DIR.glob("qa_km_*.png"):
        old_png.unlink()

    bpy.ops.object.camera_add()
    cam = bpy.context.active_object
    cam.name = "QA_Camera"
    cam.data.lens = 32.0
    bpy.context.scene.camera = cam

    views = [
        ("qa_km_01_wide.png", (0.25, -1.15, 1.42), (math.radians(84), 0.0, math.radians(12))),
        ("qa_km_02_bak.png", (0.45, -0.45, 1.32), (math.radians(76), 0.0, math.radians(38))),
        ("qa_km_03_door.png", (-0.55, -0.95, 1.35), (math.radians(86), 0.0, math.radians(-48))),
        ("qa_km_04_temp.png", (0.05, -0.85, 1.28), (math.radians(88), 0.0, math.radians(-8))),
    ]

    for fname, loc, rot in views:
        cam.location = loc
        cam.rotation_euler = rot
        bpy.context.scene.render.filepath = str(QA_TMP_DIR / fname)
        bpy.ops.render.render(write_still=True)


def main():
    clear_scene()
    setup_render_eevee(samples=8, res_pct=35)
    build_kamar_mandi()

    ASSET_OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(ASSET_OUT))
    print(f"[OK] Saved asset: {ASSET_OUT}")

    render_qa_views()
    print(f"[OK] Rendered 4 QA views to: {QA_TMP_DIR}")


if __name__ == "__main__":
    main()
