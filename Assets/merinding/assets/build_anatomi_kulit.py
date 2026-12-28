import bpy
import math
from pathlib import Path

PROJECT_DIR = Path(r"D:\Anim\video\merinding")
ASSET_OUT = PROJECT_DIR / "assets" / "anatomi_kulit_piloerection.blend"
QA_TMP_DIR = PROJECT_DIR / "previews" / "tmp"

FPS = 60
USE_VOLUME_HAZE = False


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def setup_render_eevee(samples=8, res_pct=35):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items else "BLENDER_EEVEE"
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

    world = bpy.data.worlds.new("World_Anatomi")
    scene.world = world
    if world.node_tree is None:
        world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.025, 0.022, 0.038, 1.0)
    bg.inputs["Strength"].default_value = 0.45
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def make_clay_mat(name, color, roughness=0.68, sss=0.18, bump_str=0.10):
    mat = bpy.data.materials.new(name)
    if mat.node_tree is None:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Specular IOR Level"].default_value = 0.20
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = sss
        bsdf.inputs["Subsurface Scale"].default_value = 0.04

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 22.0
    noise.inputs["Detail"].default_value = 4.0

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_str
    bump.inputs["Distance"].default_value = 0.008

    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_emissive_mat(name, color, strength=5.0):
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


def build_anatomi_kulit():
    col = bpy.data.collections.new("ASSET_AnatomiKulit")
    bpy.context.scene.collection.children.link(col)

    # Materials (Clay / Stylized)
    mat_epidermis = make_clay_mat("Mat_Epidermis", (0.76, 0.54, 0.42, 1.0), roughness=0.66, sss=0.22)
    mat_dermis = make_clay_mat("Mat_Dermis", (0.68, 0.30, 0.28, 1.0), roughness=0.70, sss=0.25)
    mat_hypodermis = make_clay_mat("Mat_Hypodermis", (0.85, 0.68, 0.28, 1.0), roughness=0.72, sss=0.15)
    mat_hair = make_clay_mat("Mat_HairShaft", (0.04, 0.035, 0.035, 1.0), roughness=0.45, sss=0.0, bump_str=0.04)
    mat_follicle = make_clay_mat("Mat_FollicleSheath", (0.55, 0.20, 0.22, 1.0), roughness=0.65, sss=0.20)
    mat_muscle = make_clay_mat("Mat_ArrectorPili", (0.86, 0.14, 0.16, 1.0), roughness=0.55, sss=0.20, bump_str=0.14)
    mat_nerve = make_emissive_mat("Mat_NerveGlow", (0.18, 0.88, 1.0, 1.0), strength=4.5)
    mat_adrenalin = make_emissive_mat("Mat_AdrenalinGlow", (1.0, 0.68, 0.12, 1.0), strength=6.5)

    # 1. Cutaway Skin Layers (front face sits at Y = -0.50)
    def add_layer(name, z_loc, height, mat):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, z_loc))
        obj = bpy.context.active_object
        obj.name = name
        obj.scale = (1.6, 1.0, height)
        bpy.ops.object.transform_apply(scale=True)
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = 0.015
        mod.segments = 2
        obj.data.materials.append(mat)
        link_to_col(obj, col)
        return obj

    add_layer("Skin_Epidermis", 0.34, 0.14, mat_epidermis)
    add_layer("Skin_Dermis", 0.02, 0.50, mat_dermis)
    add_layer("Skin_Hypodermis", -0.34, 0.22, mat_hypodermis)

    # 2. Goosebump Mound (on top surface, centered over front cutaway Y=-0.46)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.18, location=(0.0, -0.44, 0.40))
    mound = bpy.context.active_object
    mound.name = "Goosebump_Mound"
    mound.scale = (1.1, 0.9, 0.38)
    bpy.ops.object.transform_apply(scale=True)
    smooth_obj(mound)
    mound.data.materials.append(mat_epidermis)
    link_to_col(mound, col)

    # 3. Hair Follicle Pivot (PROUD on cutaway face at Y = -0.51, rotation 0 = ERECT)
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0.0, -0.51, -0.14))
    pivot = bpy.context.active_object
    pivot.name = "Hair_Pivot"
    pivot.rotation_euler = (0.0, 0.0, 0.0)
    link_to_col(pivot, col)

    # Follicle Sheath (cup around root)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=0.10, location=(0.0, -0.50, -0.14))
    sheath = bpy.context.active_object
    sheath.name = "Hair_FollicleSheath"
    sheath.scale = (1.0, 0.65, 1.45)
    smooth_obj(sheath)
    sheath.data.materials.append(mat_follicle)
    sheath.parent = pivot
    sheath.matrix_parent_inverse = pivot.matrix_world.inverted()
    link_to_col(sheath, col)

    # Hair Bulb (Root)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=0.072, location=(0.0, -0.52, -0.14))
    bulb = bpy.context.active_object
    bulb.name = "Hair_Bulb"
    bulb.scale = (1.0, 0.70, 1.30)
    smooth_obj(bulb)
    bulb.data.materials.append(mat_hair)
    bulb.parent = pivot
    bulb.matrix_parent_inverse = pivot.matrix_world.inverted()
    link_to_col(bulb, col)

    # Hair Shaft
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.032, depth=1.18, location=(0.0, -0.52, 0.44))
    shaft = bpy.context.active_object
    shaft.name = "Hair_Shaft"
    smooth_obj(shaft)
    shaft.data.materials.append(mat_hair)
    shaft.parent = pivot
    shaft.matrix_parent_inverse = pivot.matrix_world.inverted()
    link_to_col(shaft, col)

    # Set default relaxed tilt AFTER parenting
    pivot.rotation_euler = (0.0, math.radians(32), 0.0)

    # 4. Arrector Pili Muscle (PROUD on cutaway face Y = -0.53, connecting follicle to upper epidermis)
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.048, depth=0.58, location=(0.24, -0.53, 0.14), rotation=(0.0, math.radians(-48), 0.0))
    muscle = bpy.context.active_object
    muscle.name = "Muscle_ArrectorPili"
    muscle.scale = (1.0, 0.55, 1.0)
    mod_sub = muscle.modifiers.new("Subsurf", "SUBSURF")
    mod_sub.levels = 2
    mod_sub.render_levels = 2
    smooth_obj(muscle)
    muscle.data.materials.append(mat_muscle)
    link_to_col(muscle, col)

    # 5. Sympathetic Nerve Fiber + Adrenaline/Frisson Glow Particles (PROUD at Y = -0.55)
    curve_data = bpy.data.curves.new("Nerve_Curve", type="CURVE")
    curve_data.dimensions = "3D"
    curve_data.bevel_depth = 0.014
    spline = curve_data.splines.new("BEZIER")
    pts = [(-0.72, -0.54, -0.22), (-0.32, -0.55, -0.14), (0.04, -0.56, 0.00), (0.24, -0.55, 0.14)]
    spline.bezier_points.add(len(pts) - 1)
    for i, co in enumerate(pts):
        bp = spline.bezier_points[i]
        bp.co = co
        bp.handle_left_type = "AUTO"
        bp.handle_right_type = "AUTO"
    nerve_obj = bpy.data.objects.new("Sympathetic_Nerve", curve_data)
    nerve_obj.data.materials.append(mat_nerve)
    link_to_col(nerve_obj, col)

    for idx, p in enumerate([(-0.56, -0.56, -0.18), (-0.22, -0.57, -0.10), (0.04, -0.58, 0.00), (0.20, -0.57, 0.10)]):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=0.028, location=p)
        orb = bpy.context.active_object
        orb.name = f"Adrenalin_Orb_{idx+1}"
        smooth_obj(orb)
        orb.data.materials.append(mat_adrenalin)
        link_to_col(orb, col)

    # 6. 3-Point Studio/Macro Lighting
    bpy.ops.object.light_add(type="AREA", location=(-1.1, -1.9, 1.3), rotation=(math.radians(58), 0.0, math.radians(-28)))
    l_key = bpy.context.active_object
    l_key.name = "Light_Macro_Key"
    l_key.data.energy = 45.0
    l_key.data.color = (1.0, 0.94, 0.88)
    l_key.data.size = 1.2

    bpy.ops.object.light_add(type="AREA", location=(1.2, -1.3, 0.9), rotation=(math.radians(65), 0.0, math.radians(38)))
    l_fill = bpy.context.active_object
    l_fill.name = "Light_Macro_Fill"
    l_fill.data.energy = 20.0
    l_fill.data.color = (0.72, 0.84, 1.0)
    l_fill.data.size = 1.4

    bpy.ops.object.light_add(type="AREA", location=(0.0, 1.2, 1.5), rotation=(math.radians(-45), 0.0, 0.0))
    l_rim = bpy.context.active_object
    l_rim.name = "Light_Macro_Rim"
    l_rim.data.energy = 35.0
    l_rim.data.color = (1.0, 0.80, 0.65)
    l_rim.data.size = 1.2


def render_qa_views():
    QA_TMP_DIR.mkdir(parents=True, exist_ok=True)
    for old_png in QA_TMP_DIR.glob("qa_kulit_*.png"):
        old_png.unlink()

    bpy.ops.object.camera_add()
    cam = bpy.context.active_object
    cam.name = "QA_Camera"
    cam.data.lens = 42.0
    bpy.context.scene.camera = cam

    views = [
        ("qa_kulit_01_front.png", (0.0, -2.60, 0.22), (math.radians(88), 0.0, 0.0)),
        ("qa_kulit_02_muscle.png", (0.28, -1.65, 0.10), (math.radians(88), 0.0, math.radians(10))),
        ("qa_kulit_03_angle.png", (-1.15, -2.15, 0.68), (math.radians(74), 0.0, math.radians(-28))),
        ("qa_kulit_04_erect.png", (0.0, -2.50, 0.28), (math.radians(86), 0.0, 0.0)),
    ]

    pivot = bpy.data.objects.get("Hair_Pivot")
    for fname, loc, rot in views:
        if fname == "qa_kulit_04_erect.png" and pivot:
            pivot.rotation_euler = (0.0, 0.0, 0.0)  # Erect 90 deg state
        elif pivot:
            pivot.rotation_euler = (0.0, math.radians(32), 0.0)  # Relaxed tilt
        cam.location = loc
        cam.rotation_euler = rot
        bpy.context.scene.render.filepath = str(QA_TMP_DIR / fname)
        bpy.ops.render.render(write_still=True)


def main():
    clear_scene()
    setup_render_eevee(samples=8, res_pct=35)
    build_anatomi_kulit()

    ASSET_OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(ASSET_OUT))
    print(f"[OK] Saved asset: {ASSET_OUT}")

    render_qa_views()
    print(f"[OK] Rendered 4 QA views to: {QA_TMP_DIR}")


if __name__ == "__main__":
    main()
