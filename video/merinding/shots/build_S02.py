import bpy
import math
import subprocess
from pathlib import Path

PROJECT_DIR = Path(r"D:\Anim\video\merinding")
BASE_SET = PROJECT_DIR / "assets" / "gang_malam_set.blend"
SHOT_OUT = PROJECT_DIR / "shots" / "shot_S02.blend"
QA_TMP_DIR = PROJECT_DIR / "previews" / "tmp"
CONTACT_OUT = PROJECT_DIR / "previews" / "contact_S02.png"

FPS = 60
DURATION_SEC = 5.85
TOTAL_FRAMES = int(round(DURATION_SEC * FPS))  # 351 frames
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


def make_clay_mat(name, color, roughness=0.68, sss=0.18, bump_str=0.08):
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
        bsdf.inputs["Subsurface Scale"].default_value = 0.03

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 26.0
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


def build_gufron_s02():
    """
    Clay / Stylized Gufron standing in the alley at Y=3.5 facing +Y.
    Full expressive face (eyes, brows, mouth, sweat drop) + head/torso pivots for panic look-back.
    """
    col = bpy.data.collections.new("CHAR_Gufron_S02")
    bpy.context.scene.collection.children.link(col)

    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0.0, 3.5, 0.0))
    root = bpy.context.active_object
    root.name = "Gufron_Root"
    link_to_col(root, col)

    mat_skin = make_clay_mat("Mat_GufronSkin", (0.70, 0.46, 0.33, 1.0), roughness=0.66, sss=0.20, bump_str=0.06)
    mat_shirt = make_clay_mat("Mat_GufronShirt", (0.11, 0.16, 0.28, 1.0), roughness=0.80, sss=0.04, bump_str=0.12)
    mat_collar = make_clay_mat("Mat_GufronCollar", (0.08, 0.11, 0.20, 1.0), roughness=0.78, sss=0.04, bump_str=0.10)
    mat_hair = make_clay_mat("Mat_GufronHair", (0.03, 0.025, 0.025, 1.0), roughness=0.48, sss=0.0, bump_str=0.05)
    mat_eye_w = make_clay_mat("Mat_EyeWhite", (0.94, 0.94, 0.92, 1.0), roughness=0.12, sss=0.05, bump_str=0.0)
    mat_eye_p = make_clay_mat("Mat_EyePupil", (0.02, 0.02, 0.02, 1.0), roughness=0.06, sss=0.0, bump_str=0.0)
    mat_mouth = make_clay_mat("Mat_MouthDark", (0.18, 0.05, 0.05, 1.0), roughness=0.45, sss=0.0, bump_str=0.0)
    mat_sweat = make_clay_mat("Mat_SweatDrop", (0.70, 0.88, 1.0, 1.0), roughness=0.05, sss=0.10, bump_str=0.0)

    def add_sphere(name, loc, radius, scale, mat, parent=root):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=18, radius=radius, location=loc)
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
    add_sphere("Gufron_Torso", (0.0, 3.5, 1.15), 0.24, (1.12, 0.76, 1.28), mat_shirt)
    add_sphere("Gufron_Shoulder_L", (-0.23, 3.5, 1.31), 0.11, (1.0, 0.90, 0.90), mat_shirt)
    add_sphere("Gufron_Shoulder_R", (0.23, 3.5, 1.31), 0.11, (1.0, 0.90, 0.90), mat_shirt)

    # Collar & Neck
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.095, minor_radius=0.024,
        major_segments=28, minor_segments=12,
        location=(0.0, 3.5, 1.40)
    )
    collar = bpy.context.active_object
    collar.name = "Gufron_Collar"
    smooth_obj(collar)
    collar.data.materials.append(mat_collar)
    collar.parent = root
    collar.matrix_parent_inverse = root.matrix_world.inverted()
    link_to_col(collar, col)

    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.072, depth=0.18, location=(0.0, 3.5, 1.49))
    neck = bpy.context.active_object
    neck.name = "Gufron_Neck"
    smooth_obj(neck)
    neck.data.materials.append(mat_skin)
    neck.parent = root
    neck.matrix_parent_inverse = root.matrix_world.inverted()
    link_to_col(neck, col)

    # Head Pivot
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0.0, 3.5, 1.56))
    head_pivot = bpy.context.active_object
    head_pivot.name = "Gufron_Head_Pivot"
    head_pivot.parent = root
    head_pivot.matrix_parent_inverse = root.matrix_world.inverted()
    link_to_col(head_pivot, col)

    # Head, Ears, Hair Cap, Nose (facing +Y initially)
    add_sphere("Gufron_Head", (0.0, 3.5, 1.69), 0.162, (0.94, 1.00, 1.05), mat_skin, parent=head_pivot)
    add_sphere("Gufron_Ear_L", (-0.152, 3.5, 1.68), 0.036, (0.65, 0.85, 1.15), mat_skin, parent=head_pivot)
    add_sphere("Gufron_Ear_R", (0.152, 3.5, 1.68), 0.036, (0.65, 0.85, 1.15), mat_skin, parent=head_pivot)
    add_sphere("Gufron_HairCap", (0.0, 3.485, 1.73), 0.172, (0.99, 1.05, 0.98), mat_hair, parent=head_pivot)
    add_sphere("Gufron_Nose", (0.0, 3.66, 1.68), 0.024, (0.95, 1.15, 0.90), mat_skin, parent=head_pivot)

    # Eyes (facing +Y)
    brows = []
    for side, dx in [("L", -0.055), ("R", 0.055)]:
        add_sphere(f"Gufron_EyeW_{side}", (dx, 3.635, 1.71), 0.030, (1.0, 0.72, 1.05), mat_eye_w, parent=head_pivot)
        add_sphere(f"Gufron_Pupil_{side}", (dx, 3.656, 1.71), 0.016, (1.0, 0.70, 1.0), mat_eye_p, parent=head_pivot)

        # Expressive Eyebrows
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(dx, 3.645, 1.755))
        brow = bpy.context.active_object
        brow.name = f"Gufron_Brow_{side}"
        brow.scale = (0.048, 0.014, 0.012)
        bpy.ops.object.transform_apply(scale=True)
        mod = brow.modifiers.new("Bevel", "BEVEL")
        mod.width = 0.004
        mod.segments = 2
        smooth_obj(brow)
        brow.data.materials.append(mat_hair)
        brow.parent = head_pivot
        brow.matrix_parent_inverse = head_pivot.matrix_world.inverted()
        link_to_col(brow, col)
        brows.append(brow)

    # Mouth (animatable scale for shock gasp)
    mouth = add_sphere("Gufron_Mouth", (0.0, 3.645, 1.615), 0.022, (1.2, 0.55, 0.45), mat_mouth, parent=head_pivot)

    # Sweat Drop on right temple ("cuaca panas pisan")
    sweat = add_sphere("Gufron_SweatDrop", (0.115, 3.61, 1.73), 0.012, (0.75, 0.75, 1.45), mat_sweat, parent=head_pivot)

    return root, head_pivot, brows, mouth, sweat


def setup_s02_lights_and_camera():
    # Calibrated moody face/rim lighting
    bpy.ops.object.light_add(type="AREA", location=(-0.75, 4.15, 2.05), rotation=(math.radians(58), 0.0, math.radians(-145)))
    l_key = bpy.context.active_object
    l_key.name = "Light_S02_WarmKey"
    l_key.data.energy = 16.0
    l_key.data.color = (1.0, 0.76, 0.46)
    l_key.data.size = 0.75

    bpy.ops.object.light_add(type="AREA", location=(0.70, 2.90, 1.75), rotation=(math.radians(75), 0.0, math.radians(38)))
    l_rim = bpy.context.active_object
    l_rim.name = "Light_S02_CoolRim"
    l_rim.data.energy = 10.0
    l_rim.data.color = (0.45, 0.70, 1.0)
    l_rim.data.size = 0.70

    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0.0, 3.55, 1.66))
    cam_target = bpy.context.active_object
    cam_target.name = "S02_CamTarget"

    # Hero Camera: 3/4 Front-Side Medium Close-Up showing face & dark alley behind him
    bpy.ops.object.camera_add(location=(0.55, 4.45, 1.68))
    cam = bpy.context.active_object
    cam.name = "S02_Camera"
    cam.data.lens = 45.0
    cam.data.dof.use_dof = True
    cam.data.dof.focus_object = cam_target
    cam.data.dof.aperture_fstop = 2.8

    track = cam.constraints.new(type="TRACK_TO")
    track.target = cam_target
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"

    bpy.context.scene.camera = cam
    return cam, cam_target


def animate_s02(root, head_pivot, brows, mouth, sweat, cam, cam_target):
    # 1. Sweat drop slides down temple during "Padahal cuaca panas pisan" (0.0s - 2.0s)
    sweat.location = (0.115, 3.61, 1.735)
    sweat.keyframe_insert(data_path="location", frame=1)
    sweat.location = (0.120, 3.61, 1.665)
    sweat.keyframe_insert(data_path="location", frame=f_at(2.10))

    # 2. Head & Torso: looking forward uneasy (0.0s - 2.1s), then SHARP whip-turn looking back over right shoulder (2.1s - 2.65s)
    head_pivot.rotation_euler = (math.radians(-4), 0.0, math.radians(8))
    head_pivot.keyframe_insert(data_path="rotation_euler", frame=1)
    head_pivot.keyframe_insert(data_path="rotation_euler", frame=f_at(2.05))

    # Whip turn to look back (-Y direction -> Z rot ~ -118 deg)
    head_pivot.rotation_euler = (math.radians(5), 0.0, math.radians(-118))
    head_pivot.keyframe_insert(data_path="rotation_euler", frame=f_at(2.65))
    # Slight tense tremble holding gaze back
    head_pivot.rotation_euler = (math.radians(4), 0.0, math.radians(-112))
    head_pivot.keyframe_insert(data_path="rotation_euler", frame=f_at(4.20))
    head_pivot.rotation_euler = (math.radians(6), 0.0, math.radians(-122))
    head_pivot.keyframe_insert(data_path="rotation_euler", frame=TOTAL_FRAMES)

    # Torso twists slightly to follow head turn
    root.rotation_euler = (0.0, 0.0, 0.0)
    root.keyframe_insert(data_path="rotation_euler", frame=1)
    root.keyframe_insert(data_path="rotation_euler", frame=f_at(2.10))
    root.rotation_euler = (0.0, 0.0, math.radians(-38))
    root.keyframe_insert(data_path="rotation_euler", frame=f_at(2.85))
    root.keyframe_insert(data_path="rotation_euler", frame=TOTAL_FRAMES)

    # 3. Facial Expression: Brows raise & tilt in panic + mouth opens in gasp at 2.15s
    brow_l, brow_r = brows[0], brows[1]
    for b, sign in [(brow_l, 1), (brow_r, -1)]:
        b.rotation_euler = (0.0, 0.0, 0.0)
        b.keyframe_insert(data_path="rotation_euler", frame=f_at(2.00))
        b.rotation_euler = (0.0, math.radians(18 * sign), 0.0)
        b.keyframe_insert(data_path="rotation_euler", frame=f_at(2.55))

    mouth.scale = (1.2, 0.55, 0.45)
    mouth.keyframe_insert(data_path="scale", frame=f_at(2.05))
    mouth.scale = (1.1, 0.65, 1.35)  # Shocked open mouth
    mouth.keyframe_insert(data_path="scale", frame=f_at(2.60))
    mouth.scale = (1.0, 0.60, 1.15)
    mouth.keyframe_insert(data_path="scale", frame=TOTAL_FRAMES)

    # 4. Camera orbits smoothly from front-3/4 to dramatic OTS looking past Gufron into the dark alley
    cam_keys = [
        (0.00, (0.58, 4.42, 1.69)),
        (2.05, (0.48, 4.25, 1.67)),
        (3.10, (0.62, 4.02, 1.66)),
        (5.85, (0.42, 3.88, 1.65)),
    ]
    for t, loc in cam_keys:
        cam.location = loc
        cam.keyframe_insert(data_path="location", frame=f_at(t))

    cam_target.location = (0.0, 3.55, 1.66)
    cam_target.keyframe_insert(data_path="location", frame=f_at(2.10))
    cam_target.location = (-0.08, 3.25, 1.64)
    cam_target.keyframe_insert(data_path="location", frame=f_at(3.50))


def render_5frame_qa_and_stitch():
    QA_TMP_DIR.mkdir(parents=True, exist_ok=True)
    for old_png in QA_TMP_DIR.glob("s02_qa_*.png"):
        old_png.unlink()

    scene = bpy.context.scene
    qa_frames = [
        ("s02_qa_00.png", 1),
        ("s02_qa_25.png", max(1, int(round(TOTAL_FRAMES * 0.25)))),
        ("s02_qa_50.png", max(1, int(round(TOTAL_FRAMES * 0.50)))),
        ("s02_qa_75.png", max(1, int(round(TOTAL_FRAMES * 0.75)))),
        ("s02_qa_100.png", TOTAL_FRAMES),
    ]
    paths = []
    for fname, fr in qa_frames:
        out_p = QA_TMP_DIR / fname
        scene.frame_set(fr)
        scene.render.filepath = str(out_p)
        bpy.ops.render.render(write_still=True)
        paths.append(str(out_p))

    cmd = [
        "ffmpeg", "-y",
        "-i", paths[0], "-i", paths[1], "-i", paths[2], "-i", paths[3], "-i", paths[4],
        "-filter_complex", "[0:v][1:v][2:v][3:v][4:v]hstack=inputs=5",
        str(CONTACT_OUT)
    ]
    subprocess.run(cmd, check=True)
    print(f"[OK] Contact sheet saved: {CONTACT_OUT}")


def main():
    if not BASE_SET.exists():
        raise FileNotFoundError(f"Base set tidak ditemukan: {BASE_SET}")
    bpy.ops.wm.open_mainfile(filepath=str(BASE_SET))

    qa_cam = bpy.data.objects.get("QA_Camera")
    if qa_cam:
        bpy.data.objects.remove(qa_cam, do_unlink=True)

    setup_scene_60fps(samples=8, res_pct=35)
    root, head_pivot, brows, mouth, sweat = build_gufron_s02()
    cam, cam_target = setup_s02_lights_and_camera()
    animate_s02(root, head_pivot, brows, mouth, sweat, cam, cam_target)

    SHOT_OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(SHOT_OUT))
    print(f"[OK] Saved shot: {SHOT_OUT} ({TOTAL_FRAMES} frames @ 60 fps)")

    render_5frame_qa_and_stitch()


if __name__ == "__main__":
    main()
