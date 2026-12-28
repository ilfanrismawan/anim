import bpy
import math
import subprocess
from pathlib import Path

PROJECT_DIR = Path(r"D:\Anim\video\merinding")
SET_GANG = PROJECT_DIR / "assets" / "gang_malam_set.blend"
SET_KULIT = PROJECT_DIR / "assets" / "anatomi_kulit_piloerection.blend"
SHOTS_DIR = PROJECT_DIR / "shots"
QA_TMP_DIR = PROJECT_DIR / "previews" / "tmp"
PREVIEWS_DIR = PROJECT_DIR / "previews"

FPS = 60
USE_VOLUME_HAZE = False


def f_at(sec: float, total_frames: int) -> int:
    return max(1, min(total_frames, int(round(sec * FPS))))


def setup_scene_60fps(total_frames: int, samples=8, res_pct=35):
    qa_cam = bpy.data.objects.get("QA_Camera")
    if qa_cam:
        bpy.data.objects.remove(qa_cam, do_unlink=True)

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
    scene.frame_end = total_frames
    scene.eevee.taa_render_samples = samples
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass


def make_clay_mat(name, color, roughness=0.68, sss=0.16, bump_str=0.08):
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
    noise.inputs["Scale"].default_value = 24.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_str
    bump.inputs["Distance"].default_value = 0.006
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


def create_tracked_camera(name, loc, target_loc, lens=45.0, fstop=2.8):
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=target_loc)
    target = bpy.context.active_object
    target.name = f"{name}_Target"

    bpy.ops.object.camera_add(location=loc)
    cam = bpy.context.active_object
    cam.name = name
    cam.data.lens = lens
    cam.data.dof.use_dof = True
    cam.data.dof.focus_object = target
    cam.data.dof.aperture_fstop = fstop

    track = cam.constraints.new(type="TRACK_TO")
    track.target = target
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"
    bpy.context.scene.camera = cam
    return cam, target


def build_gufron_bust(loc=(0.0, 3.5, 0.0), col_name="CHAR_Gufron"):
    col = bpy.data.collections.new(col_name)
    bpy.context.scene.collection.children.link(col)

    bpy.ops.object.empty_add(type="PLAIN_AXES", location=loc)
    root = bpy.context.active_object
    root.name = "Gufron_Root"
    link_to_col(root, col)

    mat_skin = make_clay_mat("Mat_GufronSkin", (0.70, 0.46, 0.33, 1.0), roughness=0.66, sss=0.20)
    mat_shirt = make_clay_mat("Mat_GufronShirt", (0.11, 0.16, 0.28, 1.0), roughness=0.80, sss=0.04)
    mat_hair = make_clay_mat("Mat_GufronHair", (0.03, 0.025, 0.025, 1.0), roughness=0.48, sss=0.0)
    mat_eye_w = make_clay_mat("Mat_EyeWhite", (0.94, 0.94, 0.92, 1.0), roughness=0.12, sss=0.05, bump_str=0.0)
    mat_eye_p = make_clay_mat("Mat_EyePupil", (0.02, 0.02, 0.02, 1.0), roughness=0.06, sss=0.0, bump_str=0.0)
    mat_mouth = make_clay_mat("Mat_MouthDark", (0.22, 0.08, 0.08, 1.0), roughness=0.45, sss=0.0, bump_str=0.0)

    x0, y0, z0 = loc

    def add_sphere(name, offset, radius, scale, mat, parent=root):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=18, radius=radius, location=(x0 + offset[0], y0 + offset[1], z0 + offset[2]))
        obj = bpy.context.active_object
        obj.name = name
        obj.scale = scale
        smooth_obj(obj)
        obj.data.materials.append(mat)
        obj.parent = parent
        obj.matrix_parent_inverse = parent.matrix_world.inverted()
        link_to_col(obj, col)
        return obj

    add_sphere("Gufron_Torso", (0.0, 0.0, 1.15), 0.24, (1.12, 0.76, 1.28), mat_shirt)
    add_sphere("Gufron_Shoulder_L", (-0.23, 0.0, 1.31), 0.11, (1.0, 0.90, 0.90), mat_shirt)
    add_sphere("Gufron_Shoulder_R", (0.23, 0.0, 1.31), 0.11, (1.0, 0.90, 0.90), mat_shirt)

    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.072, depth=0.18, location=(x0, y0, z0 + 1.49))
    neck = bpy.context.active_object
    neck.name = "Gufron_Neck"
    smooth_obj(neck)
    neck.data.materials.append(mat_skin)
    neck.parent = root
    neck.matrix_parent_inverse = root.matrix_world.inverted()
    link_to_col(neck, col)

    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(x0, y0, z0 + 1.56))
    head_pivot = bpy.context.active_object
    head_pivot.name = "Gufron_Head_Pivot"
    head_pivot.parent = root
    head_pivot.matrix_parent_inverse = root.matrix_world.inverted()
    link_to_col(head_pivot, col)

    add_sphere("Gufron_Head", (0.0, 0.0, 1.69), 0.162, (0.94, 1.00, 1.05), mat_skin, parent=head_pivot)
    add_sphere("Gufron_Ear_L", (-0.152, 0.0, 1.68), 0.036, (0.65, 0.85, 1.15), mat_skin, parent=head_pivot)
    add_sphere("Gufron_Ear_R", (0.152, 0.0, 1.68), 0.036, (0.65, 0.85, 1.15), mat_skin, parent=head_pivot)
    # Fixed hairline (raised & slightly back so forehead & brows are clearly visible)
    add_sphere("Gufron_HairCap", (0.0, -0.028, 1.775), 0.168, (0.98, 1.02, 0.88), mat_hair, parent=head_pivot)
    add_sphere("Gufron_Nose", (0.0, 0.16, 1.68), 0.024, (0.95, 1.15, 0.90), mat_skin, parent=head_pivot)

    for side, dx in [("L", -0.055), ("R", 0.055)]:
        add_sphere(f"Gufron_EyeW_{side}", (dx, 0.135, 1.71), 0.028, (1.0, 0.72, 1.05), mat_eye_w, parent=head_pivot)
        add_sphere(f"Gufron_Pupil_{side}", (dx, 0.155, 1.71), 0.015, (1.0, 0.70, 1.0), mat_eye_p, parent=head_pivot)

    mouth = add_sphere("Gufron_Mouth", (0.0, 0.145, 1.615), 0.024, (1.3, 0.55, 0.40), mat_mouth, parent=head_pivot)
    return root, head_pivot, mouth, col


def render_5frame_qa(shot_id: str, total_frames: int):
    QA_TMP_DIR.mkdir(parents=True, exist_ok=True)
    for old_png in QA_TMP_DIR.glob(f"{shot_id.lower()}_qa_*.png"):
        old_png.unlink()

    scene = bpy.context.scene
    qa_frames = [
        (f"{shot_id.lower()}_qa_00.png", 1),
        (f"{shot_id.lower()}_qa_25.png", max(1, int(round(total_frames * 0.25)))),
        (f"{shot_id.lower()}_qa_50.png", max(1, int(round(total_frames * 0.50)))),
        (f"{shot_id.lower()}_qa_75.png", max(1, int(round(total_frames * 0.75)))),
        (f"{shot_id.lower()}_qa_100.png", total_frames),
    ]
    paths = []
    for fname, fr in qa_frames:
        out_p = QA_TMP_DIR / fname
        scene.frame_set(fr)
        scene.render.filepath = str(out_p)
        bpy.ops.render.render(write_still=True)
        paths.append(str(out_p))

    contact_out = PREVIEWS_DIR / f"contact_{shot_id}.png"
    cmd = [
        "ffmpeg", "-y",
        "-i", paths[0], "-i", paths[1], "-i", paths[2], "-i", paths[3], "-i", paths[4],
        "-filter_complex", "[0:v][1:v][2:v][3:v][4:v]hstack=inputs=5",
        str(contact_out),
    ]
    subprocess.run(cmd, check=True)
    print(f"[OK] Contact sheet saved: {contact_out}")


def build_s07():
    """S07 (183 frames): Comedy Beat (Arabic Joke) - Gufron chilling with warm coffee mug."""
    total_frames = 183  # 3.04s @ 60fps
    bpy.ops.wm.open_mainfile(filepath=str(SET_GANG))
    setup_scene_60fps(total_frames)

    root, head_pivot, _, col = build_gufron_bust(loc=(0.0, 3.5, 0.0), col_name="CHAR_Gufron_S07")

    # Coffee Mug + Rising Steam Orbs
    mat_mug = make_clay_mat("Mat_CoffeeMug", (0.90, 0.85, 0.76, 1.0), roughness=0.35, sss=0.05)
    mat_coffee = make_clay_mat("Mat_CoffeeLiquid", (0.10, 0.05, 0.02, 1.0), roughness=0.12, sss=0.0, bump_str=0.0)
    mat_steam = make_emissive_mat("Mat_CoffeeSteam", (1.0, 0.94, 0.85, 1.0), strength=1.8)

    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0.14, 3.74, 1.46))
    mug_pivot = bpy.context.active_object
    mug_pivot.name = "Mug_Pivot"
    link_to_col(mug_pivot, col)

    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.048, depth=0.11, location=(0.14, 3.74, 1.46))
    mug = bpy.context.active_object
    mug.name = "Coffee_Mug"
    smooth_obj(mug)
    mug.data.materials.append(mat_mug)
    mug.parent = mug_pivot
    mug.matrix_parent_inverse = mug_pivot.matrix_world.inverted()
    link_to_col(mug, col)

    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.042, depth=0.01, location=(0.14, 3.74, 1.51))
    liq = bpy.context.active_object
    liq.name = "Coffee_Liquid"
    liq.data.materials.append(mat_coffee)
    liq.parent = mug_pivot
    liq.matrix_parent_inverse = mug_pivot.matrix_world.inverted()
    link_to_col(liq, col)

    # Cozy warm comedy lighting
    bpy.ops.object.light_add(type="AREA", location=(-0.55, 4.30, 1.95), rotation=(math.radians(60), 0.0, math.radians(-145)))
    l_warm = bpy.context.active_object
    l_warm.data.energy = 26.0
    l_warm.data.color = (1.0, 0.80, 0.50)
    l_warm.data.size = 0.85

    cam, _ = create_tracked_camera("S07_Camera", (0.28, 4.48, 1.66), (0.04, 3.58, 1.62), lens=48.0, fstop=2.8)

    # Animate relaxed sip + satisfied head nod
    mug_pivot.location = (0.14, 3.74, 1.44)
    mug_pivot.keyframe_insert(data_path="location", frame=1)
    mug_pivot.location = (0.04, 3.72, 1.56)  # Raise mug to sip
    mug_pivot.keyframe_insert(data_path="location", frame=f_at(1.2, total_frames))
    mug_pivot.location = (0.14, 3.74, 1.46)
    mug_pivot.keyframe_insert(data_path="location", frame=total_frames)

    head_pivot.rotation_euler = (0.0, 0.0, math.radians(10))
    head_pivot.keyframe_insert(data_path="rotation_euler", frame=1)
    head_pivot.rotation_euler = (math.radians(-8), 0.0, math.radians(6))
    head_pivot.keyframe_insert(data_path="rotation_euler", frame=f_at(1.4, total_frames))
    head_pivot.rotation_euler = (math.radians(6), 0.0, math.radians(14))
    head_pivot.keyframe_insert(data_path="rotation_euler", frame=total_frames)

    # Steam rising
    for i in range(3):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.018, location=(0.14, 3.74, 1.55))
        st = bpy.context.active_object
        st.name = f"Steam_{i+1}"
        smooth_obj(st)
        st.data.materials.append(mat_steam)
        link_to_col(st, col)
        st.location = (0.14 + (i - 1) * 0.015, 3.74, 1.55 + i * 0.04)
        st.keyframe_insert(data_path="location", frame=1)
        st.location = (0.14 + (i - 1) * 0.025, 3.74, 1.82 + i * 0.04)
        st.keyframe_insert(data_path="location", frame=total_frames)

    cam.location = (0.28, 4.48, 1.66)
    cam.keyframe_insert(data_path="location", frame=1)
    cam.location = (0.18, 4.32, 1.64)
    cam.keyframe_insert(data_path="location", frame=total_frames)

    out_blend = SHOTS_DIR / "shot_S07.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(out_blend))
    print(f"[OK] Saved {out_blend} ({total_frames} frames)")
    render_5frame_qa("S07", total_frames)


def build_s08():
    """S08 (247 frames): Adrenalin Surge racing along sympathetic nerve."""
    total_frames = 247  # 4.12s @ 60fps
    bpy.ops.wm.open_mainfile(filepath=str(SET_KULIT))
    setup_scene_60fps(total_frames)

    cam, target = create_tracked_camera("S08_Camera", (-0.65, -1.55, -0.05), (-0.45, -0.55, -0.15), lens=50.0, fstop=2.2)

    # Camera tracks fast along the glowing nerve fiber from left to right
    cam.location = (-0.80, -1.45, -0.10)
    cam.keyframe_insert(data_path="location", frame=1)
    cam.location = (0.25, -1.42, 0.16)
    cam.keyframe_insert(data_path="location", frame=total_frames)

    target.location = (-0.58, -0.56, -0.18)
    target.keyframe_insert(data_path="location", frame=1)
    target.location = (0.22, -0.56, 0.12)
    target.keyframe_insert(data_path="location", frame=total_frames)

    # Rapid wave of Adrenalin Orbs racing along nerve
    pts = [(-0.72, -0.56, -0.22), (-0.32, -0.57, -0.14), (0.04, -0.58, 0.00), (0.28, -0.57, 0.12)]
    for i in range(1, 5):
        orb = bpy.data.objects.get(f"Adrenalin_Orb_{i}")
        if not orb:
            continue
        orb.scale = (1.35, 1.35, 1.35)
        t_start = (i - 1) * 0.45
        for p_idx, co in enumerate(pts):
            t_k = min(4.10, t_start + p_idx * 0.72)
            orb.location = co
            orb.keyframe_insert(data_path="location", frame=f_at(t_k, total_frames))

    out_blend = SHOTS_DIR / "shot_S08.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(out_blend))
    print(f"[OK] Saved {out_blend} ({total_frames} frames)")
    render_5frame_qa("S08", total_frames)


def build_s09():
    """S09 (300 frames): Signal-Follow - Infrasound rings (<20 Hz) entering Gufron's ear."""
    total_frames = 300  # 5.00s @ 60fps
    bpy.ops.wm.open_mainfile(filepath=str(SET_GANG))
    setup_scene_60fps(total_frames)

    root, _, _, col = build_gufron_bust(loc=(0.0, 3.5, 0.0), col_name="CHAR_Gufron_S09")
    mat_wave = make_emissive_mat("Mat_InfrasoundRing", (0.28, 0.80, 1.0, 1.0), strength=4.5)

    # 4 expanding infrasound torus rings traveling from behind (+Y or -Y) into Gufron's right ear (X=0.152, Y=3.5, Z=1.68)
    for i in range(4):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=0.18, minor_radius=0.008,
            major_segments=32, minor_segments=10,
            location=(0.15, 2.2, 1.68),
            rotation=(math.radians(90), 0.0, 0.0),
        )
        ring = bpy.context.active_object
        ring.name = f"Infrasound_Ring_{i+1}"
        smooth_obj(ring)
        ring.data.materials.append(mat_wave)
        link_to_col(ring, col)

        t0 = i * 0.85
        t1 = min(5.0, t0 + 2.2)
        ring.location = (0.18, 1.6, 1.68)
        ring.scale = (2.4, 2.4, 2.4)
        ring.keyframe_insert(data_path="location", frame=f_at(t0, total_frames))
        ring.keyframe_insert(data_path="scale", frame=f_at(t0, total_frames))

        ring.location = (0.155, 3.50, 1.68)  # Converges right into the ear
        ring.scale = (0.22, 0.22, 0.22)
        ring.keyframe_insert(data_path="location", frame=f_at(t1, total_frames))
        ring.keyframe_insert(data_path="scale", frame=f_at(t1, total_frames))

    bpy.ops.object.light_add(type="AREA", location=(0.75, 3.10, 1.85), rotation=(math.radians(72), 0.0, math.radians(65)))
    l_ear = bpy.context.active_object
    l_ear.data.energy = 14.0
    l_ear.data.color = (0.55, 0.82, 1.0)
    l_ear.data.size = 0.65

    cam, _ = create_tracked_camera("S09_Camera", (0.78, 2.65, 1.68), (0.14, 3.48, 1.68), lens=50.0, fstop=2.8)
    cam.location = (0.82, 2.55, 1.68)
    cam.keyframe_insert(data_path="location", frame=1)
    cam.location = (0.58, 3.15, 1.68)
    cam.keyframe_insert(data_path="location", frame=total_frames)

    out_blend = SHOTS_DIR / "shot_S09.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(out_blend))
    print(f"[OK] Saved {out_blend} ({total_frames} frames)")
    render_5frame_qa("S09", total_frames)


def build_s10():
    """S10 (213 frames): Infrasound Sources - Vibrating Door Slit -> Distant Trafo Box."""
    total_frames = 213  # 3.55s @ 60fps
    bpy.ops.wm.open_mainfile(filepath=str(SET_GANG))
    setup_scene_60fps(total_frames)

    col = bpy.data.collections.new("FX_Infrasound_S10")
    bpy.context.scene.collection.children.link(col)
    mat_wave = make_emissive_mat("Mat_SourceWave", (0.35, 0.85, 1.0, 1.0), strength=4.0)

    # 1. Subtle vibration on Door_Leaf (0.0s - 1.8s)
    door = bpy.data.objects.get("Door_Leaf")
    if door:
        base_x = door.location.x
        for k in range(0, 18):
            t_k = k * 0.10
            door.location.x = base_x + (0.012 if k % 2 == 0 else -0.012)
            door.keyframe_insert(data_path="location", frame=f_at(t_k, total_frames))

    # 2. Expanding wave ring from Door Slit + wave ring from Distant Trafo
    bpy.ops.mesh.primitive_torus_add(major_radius=0.15, minor_radius=0.008, location=(-1.22, 4.5, 0.25), rotation=(0.0, math.radians(90), 0.0))
    r_door = bpy.context.active_object
    r_door.name = "Wave_Door"
    smooth_obj(r_door)
    r_door.data.materials.append(mat_wave)
    link_to_col(r_door, col)
    r_door.scale = (0.3, 0.3, 0.3)
    r_door.keyframe_insert(data_path="scale", frame=1)
    r_door.scale = (3.5, 3.5, 3.5)
    r_door.keyframe_insert(data_path="scale", frame=f_at(1.8, total_frames))

    bpy.ops.mesh.primitive_torus_add(major_radius=0.22, minor_radius=0.012, location=(-0.65, 13.1, 2.2), rotation=(math.radians(90), 0.0, 0.0))
    r_trafo = bpy.context.active_object
    r_trafo.name = "Wave_Trafo"
    smooth_obj(r_trafo)
    r_trafo.data.materials.append(mat_wave)
    link_to_col(r_trafo, col)
    r_trafo.scale = (0.3, 0.3, 0.3)
    r_trafo.keyframe_insert(data_path="scale", frame=f_at(1.6, total_frames))
    r_trafo.scale = (4.0, 4.0, 4.0)
    r_trafo.keyframe_insert(data_path="scale", frame=total_frames)

    # Camera starts looking at vibrating Door Slit, then glides down alley to Trafo Box
    cam, target = create_tracked_camera("S10_Camera", (0.55, 3.2, 1.15), (-1.25, 4.5, 0.85), lens=36.0, fstop=3.5)

    cam.location = (0.55, 3.2, 1.15)
    cam.keyframe_insert(data_path="location", frame=1)
    cam.location = (0.45, 3.6, 1.20)
    cam.keyframe_insert(data_path="location", frame=f_at(1.5, total_frames))
    cam.location = (0.25, 9.8, 1.95)
    cam.keyframe_insert(data_path="location", frame=total_frames)

    target.location = (-1.25, 4.5, 0.85)
    target.keyframe_insert(data_path="location", frame=1)
    target.location = (-1.25, 4.5, 0.85)
    target.keyframe_insert(data_path="location", frame=f_at(1.5, total_frames))
    target.location = (-0.85, 13.3, 2.20)
    target.keyframe_insert(data_path="location", frame=total_frames)

    out_blend = SHOTS_DIR / "shot_S10.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(out_blend))
    print(f"[OK] Saved {out_blend} ({total_frames} frames)")
    render_5frame_qa("S10", total_frames)


def main():
    SHOTS_DIR.mkdir(parents=True, exist_ok=True)
    build_s07()
    build_s08()
    build_s09()
    build_s10()
    print("[DONE] S07, S08, S09, S10 built & QA contact sheets generated!")


if __name__ == "__main__":
    main()
