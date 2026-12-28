import bpy
import math
import subprocess
from pathlib import Path

PROJECT_DIR = Path(r"D:\Anim\video\merinding")
SET_KM = PROJECT_DIR / "assets" / "kamar_mandi_indo.blend"
SET_KULIT = PROJECT_DIR / "assets" / "anatomi_kulit_piloerection.blend"
SET_GANG = PROJECT_DIR / "assets" / "gang_malam_set.blend"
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


def make_emissive_mat(name, color, strength=6.5):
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


def create_tracked_camera(name, loc, target_loc, lens=42.0, fstop=2.8):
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


def build_s15():
    """S15 (250 frames): Kamar Mandi Indonesia - Micro temperature shift (warm steam meets cool draft)."""
    total_frames = 250  # 4.16s @ 60fps
    bpy.ops.wm.open_mainfile(filepath=str(SET_KM))
    setup_scene_60fps(total_frames)

    # Animate PVC door swinging wider from -22 deg to -62 deg
    hinge = bpy.data.objects.get("Door_Hinge_Pivot")
    if hinge:
        hinge.rotation_euler = (0.0, 0.0, math.radians(-22))
        hinge.keyframe_insert(data_path="rotation_euler", frame=1)
        hinge.rotation_euler = (0.0, 0.0, math.radians(-62))
        hinge.keyframe_insert(data_path="rotation_euler", frame=f_at(2.8, total_frames))

    # Animate Warm Steam Orbs drifting up & right
    for i in range(1, 4):
        orb = bpy.data.objects.get(f"Warm_Steam_Orb_{i}")
        if orb:
            start = orb.location.copy()
            orb.keyframe_insert(data_path="location", frame=1)
            orb.location = (start.x + 0.35, start.y - 0.15, start.z + 0.38)
            orb.keyframe_insert(data_path="location", frame=total_frames)

    # Animate Cool Draft Orbs sweeping in from doorway toward center
    for i in range(1, 4):
        orb = bpy.data.objects.get(f"Cool_Draft_Orb_{i}")
        if orb:
            start = orb.location.copy()
            orb.location = (start.x + 0.35, start.y - 0.10, start.z)
            orb.keyframe_insert(data_path="location", frame=1)
            orb.location = (start.x - 0.55, start.y + 0.25, start.z + 0.08)
            orb.keyframe_insert(data_path="location", frame=total_frames)

    # Camera glides from bak mandi/gayung toward the opening door where warm & cool particles meet
    cam, target = create_tracked_camera("S15_Camera", (0.20, -1.05, 1.38), (-0.15, 0.45, 1.15), lens=32.0, fstop=3.2)
    cam.location = (0.20, -1.05, 1.38)
    cam.keyframe_insert(data_path="location", frame=1)
    cam.location = (-0.28, -0.92, 1.32)
    cam.keyframe_insert(data_path="location", frame=total_frames)

    target.location = (-0.25, 0.55, 1.12)
    target.keyframe_insert(data_path="location", frame=1)
    target.location = (0.45, -0.10, 1.25)
    target.keyframe_insert(data_path="location", frame=total_frames)

    out_blend = SHOTS_DIR / "shot_S15.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(out_blend))
    print(f"[OK] Saved {out_blend} ({total_frames} frames)")
    render_5frame_qa("S15", total_frames)


def build_s16():
    """S16 (395 frames): Frisson Golden Emotion Wave triggering the exact same piloerection reflex."""
    total_frames = 395  # 6.59s @ 60fps
    bpy.ops.wm.open_mainfile(filepath=str(SET_KULIT))
    setup_scene_60fps(total_frames)

    # Recolor nerve & orbs to radiant Golden Frisson color!
    mat_gold_nerve = make_emissive_mat("Mat_FrissonGoldNerve", (1.0, 0.78, 0.18, 1.0), strength=6.0)
    mat_gold_orb = make_emissive_mat("Mat_FrissonGoldOrb", (1.0, 0.90, 0.35, 1.0), strength=8.0)

    nerve = bpy.data.objects.get("Sympathetic_Nerve")
    if nerve:
        nerve.data.materials.clear()
        nerve.data.materials.append(mat_gold_nerve)

    # Fix mound Z so it never floats
    mound = bpy.data.objects.get("Goosebump_Mound")
    if mound:
        mound.location.z = 0.375

    # Position muscle cleanly
    muscle = bpy.data.objects.get("Muscle_ArrectorPili")
    if muscle:
        muscle.location = (0.30, -0.53, 0.12)
        muscle.rotation_euler = (0.0, math.radians(-42), 0.0)

    # Animate golden Frisson orbs racing along nerve
    pts = [(-0.72, -0.56, -0.22), (-0.32, -0.57, -0.14), (0.04, -0.58, 0.00), (0.28, -0.57, 0.12)]
    for i in range(1, 5):
        orb = bpy.data.objects.get(f"Adrenalin_Orb_{i}")
        if not orb:
            continue
        orb.data.materials.clear()
        orb.data.materials.append(mat_gold_orb)
        orb.scale = (1.35, 1.35, 1.35)
        t_off = (i - 1) * 0.45
        for p_idx, co in enumerate(pts):
            t_k = min(6.5, 0.2 + t_off + p_idx * 0.65)
            orb.location = co
            orb.keyframe_insert(data_path="location", frame=f_at(t_k, total_frames))

    # Hair stands erect from 32 deg -> 0 deg
    pivot = bpy.data.objects.get("Hair_Pivot")
    if pivot:
        pivot.rotation_euler = (0.0, math.radians(32), 0.0)
        pivot.keyframe_insert(data_path="rotation_euler", frame=1)
        pivot.keyframe_insert(data_path="rotation_euler", frame=f_at(2.6, total_frames))
        pivot.rotation_euler = (0.0, 0.0, 0.0)
        pivot.keyframe_insert(data_path="rotation_euler", frame=f_at(4.0, total_frames))
        pivot.keyframe_insert(data_path="rotation_euler", frame=total_frames)

    if mound:
        mound.scale = (1.0, 1.0, 0.65)
        mound.keyframe_insert(data_path="scale", frame=f_at(2.6, total_frames))
        mound.scale = (1.15, 1.05, 1.50)
        mound.keyframe_insert(data_path="scale", frame=f_at(4.0, total_frames))

    cam, target = create_tracked_camera("S16_Camera", (-0.65, -2.15, 0.18), (0.0, -0.50, 0.16), lens=44.0, fstop=2.8)
    cam.location = (-0.65, -2.15, 0.18)
    cam.keyframe_insert(data_path="location", frame=1)
    cam.location = (0.28, -2.45, 0.30)
    cam.keyframe_insert(data_path="location", frame=total_frames)

    out_blend = SHOTS_DIR / "shot_S16.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(out_blend))
    print(f"[OK] Saved {out_blend} ({total_frames} frames)")
    render_5frame_qa("S16", total_frames)


def build_s17():
    """S17 (497 frames): Ending Tuntas + KEPROK ATUH! - Calm smiling Gufron claps at the end."""
    total_frames = 497  # 8.28s @ 60fps
    bpy.ops.wm.open_mainfile(filepath=str(SET_GANG))
    setup_scene_60fps(total_frames)

    col = bpy.data.collections.new("CHAR_Gufron_S17")
    bpy.context.scene.collection.children.link(col)

    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0.0, 3.5, 0.0))
    root = bpy.context.active_object
    root.name = "Gufron_Root"
    link_to_col(root, col)

    mat_skin = make_clay_mat("Mat_GufronSkin", (0.72, 0.48, 0.34, 1.0), roughness=0.66, sss=0.20)
    mat_shirt = make_clay_mat("Mat_GufronShirt", (0.12, 0.18, 0.32, 1.0), roughness=0.78, sss=0.04)
    mat_hair = make_clay_mat("Mat_GufronHair", (0.03, 0.025, 0.025, 1.0), roughness=0.48, sss=0.0)
    mat_eye_w = make_clay_mat("Mat_EyeWhite", (0.94, 0.94, 0.92, 1.0), roughness=0.12, sss=0.05, bump_str=0.0)
    mat_eye_p = make_clay_mat("Mat_EyePupil", (0.02, 0.02, 0.02, 1.0), roughness=0.06, sss=0.0, bump_str=0.0)
    mat_mouth = make_clay_mat("Mat_SmileMouth", (0.28, 0.08, 0.08, 1.0), roughness=0.45, sss=0.0, bump_str=0.0)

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

    add_sphere("Gufron_Torso", (0.0, 3.5, 1.15), 0.24, (1.12, 0.76, 1.28), mat_shirt)
    add_sphere("Gufron_Shoulder_L", (-0.23, 3.5, 1.31), 0.11, (1.0, 0.90, 0.90), mat_shirt)
    add_sphere("Gufron_Shoulder_R", (0.23, 3.5, 1.31), 0.11, (1.0, 0.90, 0.90), mat_shirt)

    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.072, depth=0.18, location=(0.0, 3.5, 1.49))
    neck = bpy.context.active_object
    neck.name = "Gufron_Neck"
    smooth_obj(neck)
    neck.data.materials.append(mat_skin)
    neck.parent = root
    neck.matrix_parent_inverse = root.matrix_world.inverted()
    link_to_col(neck, col)

    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0.0, 3.5, 1.56))
    head_pivot = bpy.context.active_object
    head_pivot.name = "Gufron_Head_Pivot"
    head_pivot.parent = root
    head_pivot.matrix_parent_inverse = root.matrix_world.inverted()
    link_to_col(head_pivot, col)

    add_sphere("Gufron_Head", (0.0, 3.5, 1.69), 0.162, (0.94, 1.00, 1.05), mat_skin, parent=head_pivot)
    add_sphere("Gufron_Ear_L", (-0.152, 3.5, 1.68), 0.036, (0.65, 0.85, 1.15), mat_skin, parent=head_pivot)
    add_sphere("Gufron_Ear_R", (0.152, 3.5, 1.68), 0.036, (0.65, 0.85, 1.15), mat_skin, parent=head_pivot)
    add_sphere("Gufron_HairCap", (0.0, 3.472, 1.775), 0.168, (0.98, 1.02, 0.88), mat_hair, parent=head_pivot)
    add_sphere("Gufron_Nose", (0.0, 3.66, 1.68), 0.024, (0.95, 1.15, 0.90), mat_skin, parent=head_pivot)

    for side, dx in [("L", -0.055), ("R", 0.055)]:
        add_sphere(f"Gufron_EyeW_{side}", (dx, 3.635, 1.71), 0.028, (1.0, 0.72, 1.05), mat_eye_w, parent=head_pivot)
        add_sphere(f"Gufron_Pupil_{side}", (dx, 3.655, 1.71), 0.015, (1.0, 0.70, 1.0), mat_eye_p, parent=head_pivot)

    # Friendly Smile
    add_sphere("Gufron_Smile", (0.0, 3.645, 1.615), 0.028, (1.6, 0.50, 0.45), mat_mouth, parent=head_pivot)

    # Two Clay Hands for "KEPROK ATUH!" clap at 7.0s - 8.2s
    hand_l = add_sphere("Gufron_Hand_L", (-0.22, 3.72, 1.28), 0.052, (0.75, 1.15, 1.10), mat_skin)
    hand_r = add_sphere("Gufron_Hand_R", (0.22, 3.72, 1.28), 0.052, (0.75, 1.15, 1.10), mat_skin)

    # Warm reassuring key light
    bpy.ops.object.light_add(type="AREA", location=(-0.55, 4.45, 2.00), rotation=(math.radians(58), 0.0, math.radians(-145)))
    l_warm = bpy.context.active_object
    l_warm.data.energy = 26.0
    l_warm.data.color = (1.0, 0.82, 0.56)
    l_warm.data.size = 0.95

    # Animate calm nod (0.0s - 6.8s)
    for t, rx in [(0.0, 0.0), (1.8, -6), (3.5, 4), (5.2, -5), (6.8, 0.0), (8.28, -4)]:
        head_pivot.rotation_euler = (math.radians(rx), 0.0, math.radians(4))
        head_pivot.keyframe_insert(data_path="rotation_euler", frame=f_at(t, total_frames))

    # Animate "KEPROK ATUH!" clapping hands (6.7s -> 8.1s)
    hand_l.location = (-0.24, 3.70, 1.18)
    hand_r.location = (0.24, 3.70, 1.18)
    hand_l.keyframe_insert(data_path="location", frame=1)
    hand_r.keyframe_insert(data_path="location", frame=1)
    hand_l.keyframe_insert(data_path="location", frame=f_at(6.6, total_frames))
    hand_r.keyframe_insert(data_path="location", frame=f_at(6.6, total_frames))

    # 3 brisk claps!
    clap_times = [
        (6.90, 0.14), (7.12, 0.032),
        (7.32, 0.14), (7.52, 0.032),
        (7.72, 0.14), (7.95, 0.032),
    ]
    for t_c, dx in clap_times:
        hand_l.location = (-dx, 3.78, 1.44)
        hand_r.location = (dx, 3.78, 1.44)
        hand_l.keyframe_insert(data_path="location", frame=f_at(t_c, total_frames))
        hand_r.keyframe_insert(data_path="location", frame=f_at(t_c, total_frames))

    cam, _ = create_tracked_camera("S17_Camera", (0.22, 4.55, 1.62), (0.0, 3.55, 1.56), lens=44.0, fstop=2.8)
    cam.location = (0.22, 4.55, 1.62)
    cam.keyframe_insert(data_path="location", frame=1)
    cam.location = (-0.12, 4.72, 1.58)
    cam.keyframe_insert(data_path="location", frame=total_frames)

    out_blend = SHOTS_DIR / "shot_S17.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(out_blend))
    print(f"[OK] Saved {out_blend} ({total_frames} frames)")
    render_5frame_qa("S17", total_frames)


def main():
    SHOTS_DIR.mkdir(parents=True, exist_ok=True)
    build_s15()
    build_s16()
    build_s17()
    print("[DONE] S15, S16, S17 built & QA contact sheets generated! ALL 17 SHOTS COMPLETE!")


if __name__ == "__main__":
    main()
