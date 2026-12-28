import bpy
import math
from pathlib import Path

PROJECT_DIR = Path(r"D:\Anim\video\merinding")
ASSET_OUT = PROJECT_DIR / "assets" / "otak_amigdala_kucing.blend"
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

    world = bpy.data.worlds.new("World_OtakKucing")
    scene.world = world
    if world.node_tree is None:
        world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.015, 0.018, 0.032, 1.0)
    bg.inputs["Strength"].default_value = 0.35
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def make_clay_mat(name, color, roughness=0.68, sss=0.15, bump_str=0.12, noise_scale=18.0):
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
    noise.inputs["Scale"].default_value = noise_scale
    noise.inputs["Detail"].default_value = 5.0

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_str
    bump.inputs["Distance"].default_value = 0.012

    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_xray_rim_mat(name, color=(0.18, 0.72, 1.0, 1.0)):
    mat = bpy.data.materials.new(name)
    if mat.node_tree is None:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = color
    em.inputs["Strength"].default_value = 2.8

    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.25

    pwr = nt.nodes.new("ShaderNodeMath")
    pwr.operation = "POWER"
    pwr.inputs[1].default_value = 3.2

    nt.links.new(lw.outputs["Facing"], pwr.inputs[0])
    nt.links.new(pwr.outputs["Value"], mix.inputs["Fac"])
    nt.links.new(transp.outputs["BSDF"], mix.inputs[1])
    nt.links.new(em.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    if hasattr(mat, "blend_method"):
        mat.blend_method = "BLEND"
    return mat


def make_emissive_mat(name, color, strength=5.5):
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


def add_subsurf(obj, levels=2):
    mod = obj.modifiers.new("Subsurf", "SUBSURF")
    mod.levels = levels
    mod.render_levels = levels


def build_otak_amigdala():
    col = bpy.data.collections.new("ASSET_OtakAmigdala")
    bpy.context.scene.collection.children.link(col)

    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0.0, 0.0, 0.0))
    root = bpy.context.active_object
    root.name = "Otak_Root"
    link_to_col(root, col)

    mat_xray = make_xray_rim_mat("Mat_HeadXRay", (0.18, 0.72, 1.0, 1.0))
    mat_brain = make_clay_mat("Mat_BrainClay", (0.85, 0.48, 0.52, 1.0), roughness=0.60, sss=0.22, bump_str=0.28, noise_scale=12.0)
    mat_amygdala = make_emissive_mat("Mat_AmygdalaPanic", (1.0, 0.08, 0.05, 1.0), strength=5.5)
    mat_impulse = make_emissive_mat("Mat_BrainImpulse", (1.0, 0.50, 0.12, 1.0), strength=4.5)

    # Procedural Clouds texture for 3D brain folds (gyri)
    tex_gyri = bpy.data.textures.new("Tex_BrainGyri", type="CLOUDS")
    tex_gyri.noise_scale = 0.14
    tex_gyri.noise_depth = 3

    # 1. X-Ray Head Shell (subtle glowing edge, clear center)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=36, ring_count=24, radius=0.54, location=(0.0, 0.0, 0.56))
    head = bpy.context.active_object
    head.name = "Head_XRay_Shell"
    head.scale = (0.86, 1.02, 1.08)
    smooth_obj(head)
    head.data.materials.append(mat_xray)
    head.parent = root
    link_to_col(head, col)

    # 2. Left & Right Brain Hemispheres with 3D Displace Folds
    for side, x_pos in [("L", -0.145), ("R", 0.145)]:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=36, ring_count=24, radius=0.25, location=(x_pos, 0.04, 0.65))
        hemi = bpy.context.active_object
        hemi.name = f"Brain_Hemi_{side}"
        hemi.scale = (0.80, 1.30, 0.94)
        bpy.ops.object.transform_apply(scale=True)
        add_subsurf(hemi, 2)
        disp = hemi.modifiers.new("BrainFolds", "DISPLACE")
        disp.texture = tex_gyri
        disp.strength = 0.032
        smooth_obj(hemi)
        hemi.data.materials.append(mat_brain)
        hemi.parent = root
        link_to_col(hemi, col)

    # 3. Brainstem
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.070, depth=0.44, location=(0.0, 0.08, 0.28), rotation=(math.radians(12), 0.0, 0.0))
    stem = bpy.context.active_object
    stem.name = "Brain_Stem"
    smooth_obj(stem)
    stem.data.materials.append(mat_brain)
    stem.parent = root
    link_to_col(stem, col)

    # 4. Glowing Amygdala Pair
    for side, x_pos in [("L", -0.105), ("R", 0.105)]:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=14, radius=0.068, location=(x_pos, -0.12, 0.47))
        amyg = bpy.context.active_object
        amyg.name = f"Amygdala_{side}"
        amyg.scale = (0.85, 1.25, 0.95)
        smooth_obj(amyg)
        amyg.data.materials.append(mat_amygdala)
        amyg.parent = root
        link_to_col(amyg, col)

    bpy.ops.object.light_add(type="POINT", location=(0.0, -0.18, 0.47))
    l_amyg = bpy.context.active_object
    l_amyg.name = "Light_Amygdala_Glow"
    l_amyg.data.energy = 3.5
    l_amyg.data.color = (1.0, 0.10, 0.06)
    l_amyg.parent = root
    link_to_col(l_amyg, col)

    # 5. Impuls Saraf
    curve_data = bpy.data.curves.new("Impulse_Curve", type="CURVE")
    curve_data.dimensions = "3D"
    curve_data.bevel_depth = 0.011
    spline = curve_data.splines.new("BEZIER")
    pts = [(0.0, -0.12, 0.47), (0.0, 0.01, 0.34), (0.0, 0.10, 0.14), (0.0, 0.12, -0.05)]
    spline.bezier_points.add(len(pts) - 1)
    for i, co in enumerate(pts):
        bp = spline.bezier_points[i]
        bp.co = co
        bp.handle_left_type = "AUTO"
        bp.handle_right_type = "AUTO"
    imp_obj = bpy.data.objects.new("Amygdala_Impulse_Path", curve_data)
    imp_obj.data.materials.append(mat_impulse)
    imp_obj.parent = root
    link_to_col(imp_obj, col)


def build_kucing_clay():
    col = bpy.data.collections.new("ASSET_KucingClay")
    bpy.context.scene.collection.children.link(col)

    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(4.0, 0.0, 0.0))
    root = bpy.context.active_object
    root.name = "Kucing_Root"
    link_to_col(root, col)

    mat_orange = make_clay_mat("Mat_CatOrange", (0.86, 0.44, 0.14, 1.0), roughness=0.70, sss=0.12, bump_str=0.14)
    mat_white = make_clay_mat("Mat_CatWhite", (0.92, 0.89, 0.84, 1.0), roughness=0.72, sss=0.12, bump_str=0.10)
    mat_eye = make_clay_mat("Mat_CatEyeGloss", (0.02, 0.02, 0.02, 1.0), roughness=0.06, sss=0.0, bump_str=0.0)
    mat_nose = make_clay_mat("Mat_CatNose", (0.88, 0.48, 0.52, 1.0), roughness=0.45, sss=0.15, bump_str=0.04)

    def add_part_sphere(name, loc, radius, scale, mat):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=18, radius=radius, location=loc)
        obj = bpy.context.active_object
        obj.name = name
        obj.scale = scale
        smooth_obj(obj)
        obj.data.materials.append(mat)
        obj.parent = root
        obj.matrix_parent_inverse = root.matrix_world.inverted()
        link_to_col(obj, col)
        return obj

    # 1. Organic Arched Body (rounded overlapping spheres + arched spine — NO flat pipe ends)
    add_part_sphere("Cat_Chest", (4.0, -0.22, 0.34), 0.145, (0.95, 1.05, 0.95), mat_orange)
    add_part_sphere("Cat_Arch_Mid", (4.0, 0.0, 0.47), 0.155, (0.92, 1.35, 1.08), mat_orange)
    add_part_sphere("Cat_Hip", (4.0, 0.23, 0.36), 0.148, (0.96, 1.08, 0.98), mat_orange)

    # 2. Head, Muzzle, Nose, Glossy Eyes, Ears
    add_part_sphere("Cat_Head", (4.0, -0.35, 0.43), 0.165, (1.08, 0.96, 0.92), mat_orange)
    add_part_sphere("Cat_Muzzle", (4.0, -0.48, 0.39), 0.068, (1.25, 0.75, 0.80), mat_white)
    add_part_sphere("Cat_Nose", (4.0, -0.53, 0.41), 0.022, (1.0, 1.0, 1.0), mat_nose)

    for side, dx in [("L", -0.068), ("R", 0.068)]:
        add_part_sphere(f"Cat_Eye_{side}", (4.0 + dx, -0.48, 0.46), 0.028, (1.0, 1.0, 1.0), mat_eye)
        bpy.ops.mesh.primitive_cone_add(
            vertices=20, radius1=0.055, depth=0.11,
            location=(4.0 + dx * 1.65, -0.33, 0.57),
            rotation=(math.radians(-10), math.radians(-22 if side == "L" else 22), 0.0),
        )
        ear = bpy.context.active_object
        ear.name = f"Cat_Ear_{side}"
        smooth_obj(ear)
        ear.data.materials.append(mat_orange)
        ear.parent = root
        ear.matrix_parent_inverse = root.matrix_world.inverted()
        link_to_col(ear, col)

    # 3. Seamless Legs (embedded into chest/hip with rounded shoulder/hip joints)
    legs = [
        ("FL", -0.085, -0.21, 0.32),
        ("FR", 0.085, -0.21, 0.32),
        ("BL", -0.085, 0.22, 0.34),
        ("BR", 0.085, 0.22, 0.34),
    ]
    for lname, dx, dy, top_z in legs:
        # Joint sphere blending leg into torso
        add_part_sphere(f"Cat_Joint_{lname}", (4.0 + dx, dy, top_z), 0.055, (1.0, 1.0, 1.0), mat_orange)
        bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.038, depth=top_z, location=(4.0 + dx, dy, top_z / 2.0 + 0.02))
        leg = bpy.context.active_object
        leg.name = f"Cat_Leg_{lname}"
        smooth_obj(leg)
        leg.data.materials.append(mat_orange)
        leg.parent = root
        leg.matrix_parent_inverse = root.matrix_world.inverted()
        link_to_col(leg, col)

        add_part_sphere(f"Cat_Paw_{lname}", (4.0 + dx, dy - 0.015, 0.032), 0.046, (1.0, 1.25, 0.68), mat_white)

    # 4. Puffed Defensive Tail with Rounded Fluffy Tip
    c_tail = bpy.data.curves.new("Cat_Tail_Curve", type="CURVE")
    c_tail.dimensions = "3D"
    c_tail.bevel_depth = 0.068
    c_tail.bevel_resolution = 8
    c_tail.use_fill_caps = True
    sp_t = c_tail.splines.new("BEZIER")
    t_pts = [(4.0, 0.27, 0.38), (4.0, 0.44, 0.60), (4.0, 0.38, 0.84)]
    sp_t.bezier_points.add(len(t_pts) - 1)
    for i, co in enumerate(t_pts):
        bp = sp_t.bezier_points[i]
        bp.co = co
        bp.handle_left_type = "AUTO"
        bp.handle_right_type = "AUTO"
    tail = bpy.data.objects.new("Cat_Puffed_Tail", c_tail)
    tail.data.materials.append(mat_orange)
    tail.parent = root
    tail.matrix_parent_inverse = root.matrix_world.inverted()
    link_to_col(tail, col)

    # Rounded fluffy cap on tail tip
    add_part_sphere("Cat_Tail_Tip", (4.0, 0.38, 0.84), 0.070, (1.0, 1.0, 1.15), mat_orange)


def setup_qa_lights():
    bpy.ops.object.light_add(type="AREA", location=(-1.2, -1.7, 1.4), rotation=(math.radians(55), 0.0, math.radians(-30)))
    l1 = bpy.context.active_object
    l1.data.energy = 42.0
    l1.data.color = (0.95, 0.92, 1.0)
    l1.data.size = 1.2

    bpy.ops.object.light_add(type="AREA", location=(2.6, -1.8, 1.4), rotation=(math.radians(58), 0.0, math.radians(-30)))
    l2 = bpy.context.active_object
    l2.data.energy = 55.0
    l2.data.color = (1.0, 0.92, 0.82)
    l2.data.size = 1.4

    bpy.ops.object.light_add(type="AREA", location=(5.2, 1.2, 1.3), rotation=(math.radians(-50), 0.0, math.radians(145)))
    l3 = bpy.context.active_object
    l3.data.energy = 35.0
    l3.data.color = (0.55, 0.75, 1.0)
    l3.data.size = 1.2


def render_qa_views():
    QA_TMP_DIR.mkdir(parents=True, exist_ok=True)
    for old_png in QA_TMP_DIR.glob("qa_otak_kucing_*.png"):
        old_png.unlink()

    bpy.ops.object.camera_add()
    cam = bpy.context.active_object
    cam.name = "QA_Camera"
    cam.data.lens = 42.0
    bpy.context.scene.camera = cam

    views = [
        ("qa_otak_kucing_01_brain_front.png", (0.0, -2.05, 0.55), (math.radians(88), 0.0, 0.0)),
        ("qa_otak_kucing_02_brain_34.png", (-1.35, -1.55, 0.72), (math.radians(82), 0.0, math.radians(-40))),
        ("qa_otak_kucing_03_cat_side.png", (1.85, 0.02, 0.46), (math.radians(86), 0.0, math.radians(-90))),
        ("qa_otak_kucing_04_cat_34.png", (2.65, -1.45, 0.58), (math.radians(82), 0.0, math.radians(-40))),
    ]

    for fname, loc, rot in views:
        cam.location = loc
        cam.rotation_euler = rot
        bpy.context.scene.render.filepath = str(QA_TMP_DIR / fname)
        bpy.ops.render.render(write_still=True)


def main():
    clear_scene()
    setup_render_eevee(samples=8, res_pct=35)
    build_otak_amigdala()
    build_kucing_clay()
    setup_qa_lights()

    ASSET_OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(ASSET_OUT))
    print(f"[OK] Saved asset: {ASSET_OUT}")

    render_qa_views()
    print(f"[OK] Rendered 4 QA views to: {QA_TMP_DIR}")


if __name__ == "__main__":
    main()
