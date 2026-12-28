import bpy
import math
import subprocess
from pathlib import Path

PROJECT_DIR = Path(r"D:\Anim\video\merinding")
BASE_SET = PROJECT_DIR / "assets" / "gang_malam_set.blend"
SHOT_OUT = PROJECT_DIR / "shots" / "shot_S03.blend"
QA_TMP_DIR = PROJECT_DIR / "previews" / "tmp"
CONTACT_OUT = PROJECT_DIR / "previews" / "contact_S03.png"

FPS = 60
DURATION_SEC = 3.60
TOTAL_FRAMES = int(round(DURATION_SEC * FPS))  # 216 frames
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


def make_leaf_mat():
    mat = bpy.data.materials.new("Mat_DryLeaf")
    if mat.node_tree is None:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.28, 0.16, 0.07, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.85
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def add_blowing_leaves():
    col = bpy.data.collections.new("FX_Leaves_S03")
    bpy.context.scene.collection.children.link(col)
    mat_leaf = make_leaf_mat()

    leaves_cfg = [
        ("Leaf_01", (-0.85, 5.2, 0.04), (0.75, 7.8, 0.12), 0.1, 3.4),
        ("Leaf_02", (-0.60, 6.5, 0.06), (0.90, 9.2, 0.05), 0.5, 3.6),
        ("Leaf_03", (-0.40, 4.4, 0.10), (0.65, 6.8, 0.04), 0.0, 2.9),
    ]
    for name, start_loc, end_loc, t0, t1 in leaves_cfg:
        bpy.ops.mesh.primitive_circle_add(vertices=8, radius=0.055, fill_type="NGON", location=start_loc)
        leaf = bpy.context.active_object
        leaf.name = name
        leaf.scale = (1.4, 0.65, 1.0)
        leaf.data.materials.append(mat_leaf)
        for c in list(leaf.users_collection):
            c.objects.unlink(leaf)
        col.objects.link(leaf)

        leaf.location = start_loc
        leaf.rotation_euler = (0.1, 0.2, 0.0)
        leaf.keyframe_insert(data_path="location", frame=f_at(t0))
        leaf.keyframe_insert(data_path="rotation_euler", frame=f_at(t0))

        mid_loc = (
            (start_loc[0] + end_loc[0]) * 0.5,
            (start_loc[1] + end_loc[1]) * 0.5,
            max(start_loc[2], end_loc[2]) + 0.18,
        )
        leaf.location = mid_loc
        leaf.rotation_euler = (math.radians(45), math.radians(120), math.radians(180))
        leaf.keyframe_insert(data_path="location", frame=f_at((t0 + t1) * 0.5))
        leaf.keyframe_insert(data_path="rotation_euler", frame=f_at((t0 + t1) * 0.5))

        leaf.location = end_loc
        leaf.rotation_euler = (math.radians(10), math.radians(240), math.radians(360))
        leaf.keyframe_insert(data_path="location", frame=f_at(t1))
        leaf.keyframe_insert(data_path="rotation_euler", frame=f_at(t1))


def setup_s03_camera_and_flicker():
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0.0, 9.5, 1.45))
    cam_target = bpy.context.active_object
    cam_target.name = "S03_CamTarget"

    bpy.ops.object.camera_add(location=(0.0, 1.8, 1.48))
    cam = bpy.context.active_object
    cam.name = "S03_Camera"
    cam.data.lens = 32.0
    cam.data.dof.use_dof = True
    cam.data.dof.focus_object = cam_target
    cam.data.dof.aperture_fstop = 4.0

    track = cam.constraints.new(type="TRACK_TO")
    track.target = cam_target
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"
    bpy.context.scene.camera = cam

    # Slow eerie dolly-in down the empty alley
    cam.location = (-0.08, 1.6, 1.48)
    cam.keyframe_insert(data_path="location", frame=1)
    cam.location = (0.08, 3.8, 1.42)
    cam.keyframe_insert(data_path="location", frame=TOTAL_FRAMES)

    # Subtle streetlamp flicker for horror atmosphere
    l_key = bpy.data.objects.get("Light_Streetlamp_Key")
    if l_key and l_key.data:
        flicker = [
            (0.00, 160.0),
            (1.10, 160.0),
            (1.20, 75.0),
            (1.30, 175.0),
            (1.42, 95.0),
            (1.55, 160.0),
            (3.60, 160.0),
        ]
        for t, en in flicker:
            l_key.data.energy = en
            l_key.data.keyframe_insert(data_path="energy", frame=f_at(t))


def render_5frame_qa_and_stitch():
    QA_TMP_DIR.mkdir(parents=True, exist_ok=True)
    for old_png in QA_TMP_DIR.glob("s03_qa_*.png"):
        old_png.unlink()

    scene = bpy.context.scene
    qa_frames = [
        ("s03_qa_00.png", 1),
        ("s03_qa_25.png", max(1, int(round(TOTAL_FRAMES * 0.25)))),
        ("s03_qa_50.png", max(1, int(round(TOTAL_FRAMES * 0.50)))),
        ("s03_qa_75.png", max(1, int(round(TOTAL_FRAMES * 0.75)))),
        ("s03_qa_100.png", TOTAL_FRAMES),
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
    add_blowing_leaves()
    setup_s03_camera_and_flicker()

    SHOT_OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(SHOT_OUT))
    print(f"[OK] Saved shot: {SHOT_OUT} ({TOTAL_FRAMES} frames @ 60 fps)")

    render_5frame_qa_and_stitch()


if __name__ == "__main__":
    main()
