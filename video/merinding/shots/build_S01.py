import bpy
import math
from pathlib import Path

PROJECT_DIR = Path(r"D:\Anim\video\merinding")
BASE_SET = PROJECT_DIR / "assets" / "gang_malam_set.blend"
SHOT_OUT = PROJECT_DIR / "shots" / "shot_S01.blend"
QA_TMP_DIR = PROJECT_DIR / "previews" / "tmp"

FPS = 60
DURATION_SEC = 5.65
TOTAL_FRAMES = int(round(DURATION_SEC * FPS))  # 339 frames
USE_VOLUME_HAZE = False


def f_at(sec: float) -> int:
    return max(1, min(TOTAL_FRAMES, int(round(sec * FPS))))


def setup_scene_60fps(samples=8, res_pct=35):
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
    scene.frame_start = 1
    scene.frame_end = TOTAL_FRAMES
    scene.eevee.taa_render_samples = samples
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass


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
    bsdf.inputs["Specular IOR Level"].default_value = 0.18
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = sss
        bsdf.inputs["Subsurface Scale"].default_value = 0.03

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 28.0
    noise.inputs["Detail"].default_value = 4.0

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_str
    bump.inputs["Distance"].default_value = 0.006

    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def link_to_col(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def smooth_obj(obj):
    if obj.type == "MESH":
        for p in obj.data.polygons:
            p.use_smooth = True


def build_gufron_nape_hero():
    col = bpy.data.collections.new("CHAR_Gufron_S01")
    bpy.context.scene.collection.children.link(col)

    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0.0, 3.2, 0.0))
    root = bpy.context.active_object
    root.name = "Gufron_Root"
    link_to_col(root, col)

    mat_skin = make_clay_mat("Mat_GufronSkin", (0.68, 0.44, 0.31, 1.0), roughness=0.68, sss=0.18, bump_str=0.08)
    mat_shirt = make_clay_mat("Mat_GufronShirt", (0.11, 0.16, 0.28, 1.0), roughness=0.80, sss=0.04, bump_str=0.14)
    mat_collar = make_clay_mat("Mat_GufronCollar", (0.08, 0.11, 0.20, 1.0), roughness=0.78, sss=0.04, bump_str=0.12)
    mat_hair = make_clay_mat("Mat_GufronHair", (0.03, 0.025, 0.025, 1.0), roughness=0.50, sss=0.0, bump_str=0.06)

    def add_sphere(name, loc, radius, scale, mat, parent=root):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=radius, location=loc)
        obj = bpy.context.active_object
        obj.name = name
        obj.scale = scale
        smooth_obj(obj)
        obj.data.materials.append(mat)
        obj.parent = parent
        obj.matrix_parent_inverse = parent.matrix_world.inverted()
        link_to_col(obj, col)
        return obj

    # Torso & Shoulders
    add_sphere("Gufron_Torso", (0.0, 3.2, 1.15), 0.24, (1.12, 0.76, 1.28), mat_shirt)
    add_sphere("Gufron_Shoulder_L", (-0.23, 3.2, 1.31), 0.11, (1.0, 0.90, 0.90), mat_shirt)
    add_sphere("Gufron_Shoulder_R", (0.23, 3.2, 1.31), 0.11, (1.0, 0.90, 0.90), mat_shirt)

    # Shirt Collar
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.095, minor_radius=0.024,
        major_segments=32, minor_segments=14,
        location=(0.0, 3.2, 1.40)
    )
    collar = bpy.context.active_object
    collar.name = "Gufron_Collar"
    smooth_obj(collar)
    collar.data.materials.append(mat_collar)
    collar.parent = root
    collar.matrix_parent_inverse = root.matrix_world.inverted()
    link_to_col(collar, col)

    # Neck
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.072, depth=0.18, location=(0.0, 3.2, 1.49))
    neck = bpy.context.active_object
    neck.name = "Gufron_Neck"
    smooth_obj(neck)
    neck.data.materials.append(mat_skin)
    neck.parent = root
    neck.matrix_parent_inverse = root.matrix_world.inverted()
    link_to_col(neck, col)

    # Head Pivot
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0.0, 3.2, 1.56))
    head_pivot = bpy.context.active_object
    head_pivot.name = "Gufron_Head_Pivot"
    head_pivot.parent = root
    head_pivot.matrix_parent_inverse = root.matrix_world.inverted()
    link_to_col(head_pivot, col)

    # Head + Ears + Full Dark Hair Cap covering back of head cleanly
    add_sphere("Gufron_Head", (0.0, 3.2, 1.69), 0.162, (0.94, 1.00, 1.05), mat_skin, parent=head_pivot)
    add_sphere("Gufron_Ear_L", (-0.152, 3.2, 1.68), 0.036, (0.65, 0.85, 1.15), mat_skin, parent=head_pivot)
    add_sphere("Gufron_Ear_R", (0.152, 3.2, 1.68), 0.036, (0.65, 0.85, 1.15), mat_skin, parent=head_pivot)
    add_sphere("Gufron_HairCap", (0.0, 3.185, 1.72), 0.172, (0.99, 1.05, 1.00), mat_hair, parent=head_pivot)

    # 15 Animatable Nape Hairs (bulu kuduk) positioned cleanly on neck skin (Z=1.455..1.515)
    hair_pivots = []
    rows = [1.455, 1.485, 1.515]
    cols = [-0.036, -0.018, 0.0, 0.018, 0.036]
    idx = 0
    for r_i, z_pos in enumerate(rows):
        for c_i, x_pos in enumerate(cols):
            idx += 1
            y_surf = 3.2 - math.sqrt(max(0.0001, 0.072**2 - x_pos**2))
            bpy.ops.object.empty_add(type="PLAIN_AXES", location=(x_pos, y_surf, z_pos))
            hp = bpy.context.active_object
            hp.name = f"Nape_Hair_Pivot_{idx:02d}"
            hp.parent = root
            hp.matrix_parent_inverse = root.matrix_world.inverted()
            link_to_col(hp, col)

            # Tapered hair strand pointing outward (-Y) when X_rot = 0
            bpy.ops.mesh.primitive_cone_add(
                vertices=10, radius1=0.0024, radius2=0.0004, depth=0.028,
                location=(x_pos, y_surf - 0.013, z_pos),
                rotation=(math.radians(-90), 0.0, 0.0)
            )
            strand = bpy.context.active_object
            strand.name = f"Nape_Hair_{idx:02d}"
            smooth_obj(strand)
            strand.data.materials.append(mat_hair)
            strand.parent = hp
            strand.matrix_parent_inverse = hp.matrix_world.inverted()
            link_to_col(strand, col)

            hair_pivots.append((r_i, hp))

    return root, head_pivot, hair_pivots


def setup_s01_lights_and_camera():
    # Calibrated moody close-range lights (anti-blowout)
    bpy.ops.object.light_add(type="AREA", location=(-0.65, 2.85, 1.85), rotation=(math.radians(62), 0.0, math.radians(-52)))
    l_nape_rim = bpy.context.active_object
    l_nape_rim.name = "Light_S01_NapeRim"
    l_nape_rim.data.energy = 10.0
    l_nape_rim.data.color = (1.0, 0.76, 0.48)
    l_nape_rim.data.size = 0.60

    bpy.ops.object.light_add(type="AREA", location=(0.65, 2.65, 1.55), rotation=(math.radians(82), 0.0, math.radians(48)))
    l_cool_edge = bpy.context.active_object
    l_cool_edge.name = "Light_S01_CoolEdge"
    l_cool_edge.data.energy = 5.5
    l_cool_edge.data.color = (0.42, 0.70, 1.0)
    l_cool_edge.data.size = 0.65

    # Camera Target Empty at nape of neck
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0.0, 3.13, 1.50))
    cam_target = bpy.context.active_object
    cam_target.name = "S01_CamTarget"

    # Hero Camera at 3/4 side-back profile so standing hairs silhouette cleanly against dark alley
    bpy.ops.object.camera_add(location=(0.44, 2.82, 1.52))
    cam = bpy.context.active_object
    cam.name = "S01_Camera"
    cam.data.lens = 55.0
    cam.data.dof.use_dof = True
    cam.data.dof.focus_object = cam_target
    cam.data.dof.aperture_fstop = 3.2

    track = cam.constraints.new(type="TRACK_TO")
    track.target = cam_target
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"

    bpy.context.scene.camera = cam
    return cam, cam_target, l_cool_edge


def animate_s01(root, head_pivot, hair_pivots, cam, l_cool_edge):
    # 1. Camera creeping 3/4 side-profile push-in (0.00s -> 2.80s), then slight arc around neck
    cam_keys = [
        (0.00, (0.46, 2.78, 1.53)),
        (1.20, (0.38, 2.90, 1.51)),
        (2.80, (0.32, 2.96, 1.50)),
        (5.65, (0.28, 2.74, 1.55)),
    ]
    for t, loc in cam_keys:
        cam.location = loc
        cam.keyframe_insert(data_path="location", frame=f_at(t))

    # 2. Goosebump wave on nape hairs (relaxed -62 deg -> erect 0 deg) at 0.9s - 2.2s
    for r_i, hp in hair_pivots:
        t_start = 0.90 + r_i * 0.25
        t_peak = t_start + 0.35

        hp.rotation_euler = (math.radians(-62), 0.0, 0.0)
        hp.keyframe_insert(data_path="rotation_euler", frame=1)
        hp.keyframe_insert(data_path="rotation_euler", frame=f_at(t_start))

        hp.rotation_euler = (math.radians(5), 0.0, 0.0)
        hp.keyframe_insert(data_path="rotation_euler", frame=f_at(t_peak))

        hp.rotation_euler = (0.0, 0.0, 0.0)
        hp.keyframe_insert(data_path="rotation_euler", frame=f_at(t_peak + 0.25))
        hp.keyframe_insert(data_path="rotation_euler", frame=TOTAL_FRAMES)

    # 3. Subtle chill shiver at 1.4s - 2.1s
    root.location = (0.0, 3.2, 0.0)
    root.keyframe_insert(data_path="location", frame=f_at(1.30))
    for i, dx in enumerate([0.005, -0.005, 0.004, -0.003, 0.0]):
        root.location = (dx, 3.2, 0.003 if i < 4 else 0.0)
        root.keyframe_insert(data_path="location", frame=f_at(1.42 + i * 0.14))

    # 4. Head tense twitch near end leading into S02
    head_pivot.rotation_euler = (0.0, 0.0, 0.0)
    head_pivot.keyframe_insert(data_path="rotation_euler", frame=1)
    head_pivot.keyframe_insert(data_path="rotation_euler", frame=f_at(4.10))
    head_pivot.rotation_euler = (math.radians(4), 0.0, math.radians(-22))
    head_pivot.keyframe_insert(data_path="rotation_euler", frame=f_at(5.20))
    head_pivot.keyframe_insert(data_path="rotation_euler", frame=TOTAL_FRAMES)

    # 5. Subtle cool chill light pulse
    l_cool_edge.data.energy = 5.0
    l_cool_edge.data.keyframe_insert(data_path="energy", frame=f_at(0.80))
    l_cool_edge.data.energy = 11.0
    l_cool_edge.data.keyframe_insert(data_path="energy", frame=f_at(1.80))
    l_cool_edge.data.energy = 6.5
    l_cool_edge.data.keyframe_insert(data_path="energy", frame=f_at(3.20))


def render_5frame_qa():
    QA_TMP_DIR.mkdir(parents=True, exist_ok=True)
    for old_png in QA_TMP_DIR.glob("s01_qa_*.png"):
        old_png.unlink()

    scene = bpy.context.scene
    qa_frames = [
        ("s01_qa_00.png", 1),
        ("s01_qa_25.png", max(1, int(round(TOTAL_FRAMES * 0.25)))),
        ("s01_qa_50.png", max(1, int(round(TOTAL_FRAMES * 0.50)))),
        ("s01_qa_75.png", max(1, int(round(TOTAL_FRAMES * 0.75)))),
        ("s01_qa_100.png", TOTAL_FRAMES),
    ]
    for fname, fr in qa_frames:
        scene.frame_set(fr)
        scene.render.filepath = str(QA_TMP_DIR / fname)
        bpy.ops.render.render(write_still=True)


def main():
    if not BASE_SET.exists():
        raise FileNotFoundError(f"Base set tidak ditemukan: {BASE_SET}")
    bpy.ops.wm.open_mainfile(filepath=str(BASE_SET))

    qa_cam = bpy.data.objects.get("QA_Camera")
    if qa_cam:
        bpy.data.objects.remove(qa_cam, do_unlink=True)

    setup_scene_60fps(samples=8, res_pct=35)
    root, head_pivot, hair_pivots = build_gufron_nape_hero()
    cam, _, l_cool_edge = setup_s01_lights_and_camera()
    animate_s01(root, head_pivot, hair_pivots, cam, l_cool_edge)

    SHOT_OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(SHOT_OUT))
    print(f"[OK] Saved shot: {SHOT_OUT} ({TOTAL_FRAMES} frames @ 60 fps)")

    render_5frame_qa()
    print(f"[OK] Rendered 5-frame QA to: {QA_TMP_DIR}")


if __name__ == "__main__":
    main()
