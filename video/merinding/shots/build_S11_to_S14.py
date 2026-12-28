import bpy
import math
import subprocess
from pathlib import Path

PROJECT_DIR = Path(r"D:\Anim\video\merinding")
SET_GANG = PROJECT_DIR / "assets" / "gang_malam_set.blend"
SET_OTAK_KUCING = PROJECT_DIR / "assets" / "otak_amigdala_kucing.blend"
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
    mat_mouth = make_clay_mat("Mat_MouthDark", (0.20, 0.05, 0.05, 1.0), roughness=0.45, sss=0.0, bump_str=0.0)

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
    add_sphere("Gufron_HairCap", (0.0, -0.028, 1.775), 0.168, (0.98, 1.02, 0.88), mat_hair, parent=head_pivot)
    add_sphere("Gufron_Nose", (0.0, 0.16, 1.68), 0.024, (0.95, 1.15, 0.90), mat_skin, parent=head_pivot)

    eyes_w = []
    for side, dx in [("L", -0.055), ("R", 0.055)]:
        ew = add_sphere(f"Gufron_EyeW_{side}", (dx, 0.135, 1.71), 0.030, (1.0, 0.72, 1.05), mat_eye_w, parent=head_pivot)
        add_sphere(f"Gufron_Pupil_{side}", (dx, 0.156, 1.71), 0.015, (1.0, 0.70, 1.0), mat_eye_p, parent=head_pivot)
        eyes_w.append(ew)

    mouth = add_sphere("Gufron_Mouth", (0.0, 0.145, 1.615), 0.024, (1.3, 0.55, 0.40), mat_mouth, parent=head_pivot)
    return root, head_pivot, eyes_w, mouth, col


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


def build_s11():
    """S11 (263 frames): X-Ray Brain Reveal - Amygdala pulses panic red."""
    total_frames = 263  # 4.39s @ 60fps
    bpy.ops.wm.open_mainfile(filepath=str(SET_OTAK_KUCING))
    setup_scene_60fps(total_frames)

    cam, target = create_tracked_camera("S11_Camera", (-1.15, -1.75, 0.72), (0.0, -0.05, 0.52), lens=44.0, fstop=2.8)

    # Smooth orbit & push-in straight to the glowing Amygdala pair
    cam.location = (-1.15, -1.75, 0.72)
    cam.keyframe_insert(data_path="location", frame=1)
    cam.location = (-0.25, -1.45, 0.54)
    cam.keyframe_insert(data_path="location", frame=f_at(2.4, total_frames))
    cam.location = (0.18, -1.28, 0.48)
    cam.keyframe_insert(data_path="location", frame=total_frames)

    # Rapid panic pulse on Amygdala scale + red point light
    amyg_l = bpy.data.objects.get("Amygdala_L")
    amyg_r = bpy.data.objects.get("Amygdala_R")
    l_amyg = bpy.data.objects.get("Light_Amygdala_Glow")
    for k in range(0, 9):
        t_k = k * 0.50
        big = (k % 2 == 1)
        s = (1.15, 1.55, 1.25) if big else (0.85, 1.25, 0.95)
        for ob in (amyg_l, amyg_r):
            if ob:
                ob.scale = s
                ob.keyframe_insert(data_path="scale", frame=f_at(t_k, total_frames))
        if l_amyg and l_amyg.data:
            l_amyg.data.energy = 8.0 if big else 2.5
            l_amyg.data.keyframe_insert(data_path="energy", frame=f_at(t_k, total_frames))

    out_blend = SHOTS_DIR / "shot_S11.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(out_blend))
    print(f"[OK] Saved {out_blend} ({total_frames} frames)")
    render_5frame_qa("S11", total_frames)


def build_s12():
    """S12 (235 frames): Looming dark predator silhouette stalking behind Gufron."""
    total_frames = 235  # 3.91s @ 60fps
    bpy.ops.wm.open_mainfile(filepath=str(SET_GANG))
    setup_scene_60fps(total_frames)

    root, _, _, _, col = build_gufron_bust(loc=(0.0, 3.5, 0.0), col_name="CHAR_Gufron_S12")

    # Looming Dark Predator Silhouette behind Gufron at Y=5.6 (facing -Y toward Gufron)
    mat_shadow = make_clay_mat("Mat_PredatorShadow", (0.015, 0.015, 0.02, 1.0), roughness=0.95, sss=0.0, bump_str=0.0)
    mat_pred_eye = make_emissive_mat("Mat_PredatorEye", (1.0, 0.25, 0.05, 1.0), strength=8.0)

    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0.0, 6.2, 0.0))
    pred_root = bpy.context.active_object
    pred_root.name = "Predator_Root"
    link_to_col(pred_root, col)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=0.55, location=(0.0, 6.2, 1.65))
    p_body = bpy.context.active_object
    p_body.name = "Predator_Body"
    p_body.scale = (1.15, 0.55, 1.65)
    smooth_obj(p_body)
    p_body.data.materials.append(mat_shadow)
    p_body.parent = pred_root
    p_body.matrix_parent_inverse = pred_root.matrix_world.inverted()
    link_to_col(p_body, col)

    for side, dx in [("L", -0.14), ("R", 0.14)]:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.045, location=(dx, 5.88, 2.05))
        pe = bpy.context.active_object
        pe.name = f"Predator_Eye_{side}"
        pe.scale = (1.4, 0.6, 0.65)
        smooth_obj(pe)
        pe.data.materials.append(mat_pred_eye)
        pe.parent = pred_root
        pe.matrix_parent_inverse = pred_root.matrix_world.inverted()
        link_to_col(pe, col)

    # Predator creeps closer & looms taller
    pred_root.location = (0.0, 6.8, -0.15)
    pred_root.scale = (0.85, 0.85, 0.85)
    pred_root.keyframe_insert(data_path="location", frame=1)
    pred_root.keyframe_insert(data_path="scale", frame=1)
    pred_root.location = (0.0, 4.7, 0.08)
    pred_root.scale = (1.20, 1.20, 1.20)
    pred_root.keyframe_insert(data_path="location", frame=total_frames)
    pred_root.keyframe_insert(data_path="scale", frame=total_frames)

    # Dramatic rim light behind predator
    bpy.ops.object.light_add(type="AREA", location=(0.0, 7.8, 2.6), rotation=(math.radians(-65), 0.0, 0.0))
    l_pred = bpy.context.active_object
    l_pred.data.energy = 60.0
    l_pred.data.color = (1.0, 0.25, 0.12)
    l_pred.data.size = 1.8

    # Camera in front of Gufron looking past him toward the looming predator behind
    cam, _ = create_tracked_camera("S12_Camera", (0.35, 2.45, 1.52), (0.0, 4.6, 1.75), lens=38.0, fstop=3.2)
    cam.location = (0.35, 2.45, 1.52)
    cam.keyframe_insert(data_path="location", frame=1)
    cam.location = (0.22, 2.75, 1.48)
    cam.keyframe_insert(data_path="location", frame=total_frames)

    out_blend = SHOTS_DIR / "shot_S12.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(out_blend))
    print(f"[OK] Saved {out_blend} ({total_frames} frames)")
    render_5frame_qa("S12", total_frames)


def build_s13():
    """S13 (306 frames): Beat INNAMAA SYUDUDUU!! - Crash dolly-in shock + puff-up silhouette."""
    total_frames = 306  # 5.10s @ 60fps
    bpy.ops.wm.open_mainfile(filepath=str(SET_GANG))
    setup_scene_60fps(total_frames)

    root, head_pivot, eyes_w, mouth, col = build_gufron_bust(loc=(0.0, 3.5, 0.0), col_name="CHAR_Gufron_S13")

    # Dramatic red-orange shock flash light
    bpy.ops.object.light_add(type="AREA", location=(0.0, 4.45, 1.85), rotation=(math.radians(65), 0.0, math.radians(180)))
    l_shock = bpy.context.active_object
    l_shock.data.energy = 16.0
    l_shock.data.color = (1.0, 0.72, 0.45)
    l_shock.data.size = 0.85

    cam, target = create_tracked_camera("S13_Camera", (0.12, 4.55, 1.66), (0.0, 3.55, 1.66), lens=42.0, fstop=2.8)

    # 1. Crash Dolly-In on "INNAMAA SYUDUDUU!!" (0.2s -> 0.8s) + Shake (0.8s -> 1.8s) + Pull-out puff-up (2.2s -> 5.1s)
    cam.location = (0.12, 4.60, 1.66)
    cam.keyframe_insert(data_path="location", frame=1)
    cam.location = (0.0, 4.02, 1.67)  # Crash in!
    cam.keyframe_insert(data_path="location", frame=f_at(0.65, total_frames))

    for idx, (dx, dz) in enumerate([(0.03, 0.02), (-0.03, -0.02), (0.025, -0.02), (-0.02, 0.02), (0.0, 0.0)]):
        cam.location = (dx, 4.02, 1.67 + dz)
        cam.keyframe_insert(data_path="location", frame=f_at(0.80 + idx * 0.18, total_frames))

    cam.location = (0.0, 4.75, 1.62)  # Pull out to show puffed-up bigger body
    cam.keyframe_insert(data_path="location", frame=total_frames)

    # 2. Shocked wide eyes & screaming mouth
    for ew in eyes_w:
        ew.scale = (1.0, 0.72, 1.05)
        ew.keyframe_insert(data_path="scale", frame=1)
        ew.scale = (1.35, 0.85, 1.45)
        ew.keyframe_insert(data_path="scale", frame=f_at(0.65, total_frames))

    mouth.scale = (1.3, 0.55, 0.40)
    mouth.keyframe_insert(data_path="scale", frame=1)
    mouth.scale = (1.45, 0.70, 2.20)  # Wide scream
    mouth.keyframe_insert(data_path="scale", frame=f_at(0.65, total_frames))
    mouth.scale = (1.20, 0.60, 1.40)
    mouth.keyframe_insert(data_path="scale", frame=total_frames)

    # 3. Torso/Root puffs up bigger ("biar tubuh kelihatan lebih gede") at 2.2s -> 4.0s
    root.scale = (1.0, 1.0, 1.0)
    root.keyframe_insert(data_path="scale", frame=1)
    root.keyframe_insert(data_path="scale", frame=f_at(2.1, total_frames))
    root.scale = (1.28, 1.15, 1.12)
    root.keyframe_insert(data_path="scale", frame=f_at(3.4, total_frames))
    root.keyframe_insert(data_path="scale", frame=total_frames)

    # 4. Red shock light spike on beat
    l_shock.data.energy = 16.0
    l_shock.data.keyframe_insert(data_path="energy", frame=1)
    l_shock.data.energy = 42.0
    l_shock.data.color = (1.0, 0.35, 0.20)
    l_shock.data.keyframe_insert(data_path="energy", frame=f_at(0.65, total_frames))
    l_shock.data.keyframe_insert(data_path="color", frame=f_at(0.65, total_frames))
    l_shock.data.energy = 22.0
    l_shock.data.color = (1.0, 0.72, 0.45)
    l_shock.data.keyframe_insert(data_path="energy", frame=f_at(2.2, total_frames))
    l_shock.data.keyframe_insert(data_path="color", frame=f_at(2.2, total_frames))

    out_blend = SHOTS_DIR / "shot_S13.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(out_blend))
    print(f"[OK] Saved {out_blend} ({total_frames} frames)")
    render_5frame_qa("S13", total_frames)


def build_s14():
    """S14 (213 frames): Match-Cut Kucing Kampung Clay puffing up defensively."""
    total_frames = 213  # 3.55s @ 60fps
    bpy.ops.wm.open_mainfile(filepath=str(SET_OTAK_KUCING))
    setup_scene_60fps(total_frames)

    # Add simple dark alley ground under the Cat (X=4.0)
    bpy.ops.mesh.primitive_plane_add(size=6.0, location=(4.0, 0.0, 0.0))
    floor = bpy.context.active_object
    floor.name = "Cat_Floor"
    floor.data.materials.append(make_clay_mat("Mat_CatFloor", (0.08, 0.085, 0.10, 1.0), roughness=0.90, sss=0.0))

    cam, target = create_tracked_camera("S14_Camera", (2.65, -1.35, 0.48), (4.0, 0.02, 0.44), lens=44.0, fstop=2.8)

    # Low-angle dramatic orbit around defensive arched cat
    cam.location = (2.65, -1.35, 0.48)
    cam.keyframe_insert(data_path="location", frame=1)
    cam.location = (2.25, -0.35, 0.44)
    cam.keyframe_insert(data_path="location", frame=f_at(1.8, total_frames))
    cam.location = (2.45, 0.55, 0.52)
    cam.keyframe_insert(data_path="location", frame=total_frames)

    # Animate Cat Arch & Puffed Tail swelling up defensively!
    arch = bpy.data.objects.get("Cat_Arch_Mid")
    tail = bpy.data.objects.get("Cat_Puffed_Tail")
    tail_tip = bpy.data.objects.get("Cat_Tail_Tip")

    if arch:
        arch.location.z = 0.43
        arch.scale = (0.92, 1.35, 1.02)
        arch.keyframe_insert(data_path="location", frame=1)
        arch.keyframe_insert(data_path="scale", frame=1)
        arch.location.z = 0.51
        arch.scale = (1.08, 1.40, 1.24)
        arch.keyframe_insert(data_path="location", frame=f_at(1.4, total_frames))
        arch.keyframe_insert(data_path="scale", frame=f_at(1.4, total_frames))

    if tail and tail.type == "CURVE":
        tail.data.bevel_depth = 0.048
        tail.data.keyframe_insert(data_path="bevel_depth", frame=1)
        tail.data.bevel_depth = 0.092  # Bottle-brush puff!
        tail.data.keyframe_insert(data_path="bevel_depth", frame=f_at(1.4, total_frames))

    if tail_tip:
        tail_tip.scale = (0.85, 0.85, 0.95)
        tail_tip.keyframe_insert(data_path="scale", frame=1)
        tail_tip.scale = (1.35, 1.35, 1.45)
        tail_tip.keyframe_insert(data_path="scale", frame=f_at(1.4, total_frames))

    out_blend = SHOTS_DIR / "shot_S14.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(out_blend))
    print(f"[OK] Saved {out_blend} ({total_frames} frames)")
    render_5frame_qa("S14", total_frames)


def main():
    SHOTS_DIR.mkdir(parents=True, exist_ok=True)
    build_s11()
    build_s12()
    build_s13()
    build_s14()
    print("[DONE] S11, S12, S13, S14 built & QA contact sheets generated!")


if __name__ == "__main__":
    main()
