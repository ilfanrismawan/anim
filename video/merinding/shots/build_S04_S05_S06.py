import bpy
import math
import subprocess
from pathlib import Path

PROJECT_DIR = Path(r"D:\Anim\video\merinding")
BASE_ASSET = PROJECT_DIR / "assets" / "anatomi_kulit_piloerection.blend"
SHOTS_DIR = PROJECT_DIR / "shots"
QA_TMP_DIR = PROJECT_DIR / "previews" / "tmp"
PREVIEWS_DIR = PROJECT_DIR / "previews"

FPS = 60
USE_VOLUME_HAZE = False


def f_at(sec: float, total_frames: int) -> int:
    return max(1, min(total_frames, int(round(sec * FPS))))


def open_base_and_setup(total_frames: int, samples=8, res_pct=35):
    if not BASE_ASSET.exists():
        raise FileNotFoundError(f"Asset tidak ditemukan: {BASE_ASSET}")
    bpy.ops.wm.open_mainfile(filepath=str(BASE_ASSET))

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

    # Rapikan posisi otot Arrector Pili agar menempel organik di sisi kanan folikel (tidak menembus batang rambut)
    muscle = bpy.data.objects.get("Muscle_ArrectorPili")
    if muscle:
        muscle.location = (0.30, -0.53, 0.12)
        muscle.rotation_euler = (0.0, math.radians(-42), 0.0)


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


def build_s04():
    total_frames = 222  # 3.70s @ 60fps
    open_base_and_setup(total_frames)

    pivot = bpy.data.objects.get("Hair_Pivot")
    if pivot:
        pivot.rotation_euler = (0.0, math.radians(32), 0.0)

    cam, target = create_tracked_camera("S04_Camera", (-0.95, -2.10, 1.35), (0.0, -0.45, 0.35), lens=38.0, fstop=3.2)

    # Microscopic fly-through diving from skin surface down to cutaway front
    cam.location = (-1.10, -2.05, 1.45)
    cam.keyframe_insert(data_path="location", frame=1)
    cam.location = (-0.35, -2.35, 0.78)
    cam.keyframe_insert(data_path="location", frame=f_at(1.85, total_frames))
    cam.location = (0.0, -2.45, 0.25)
    cam.keyframe_insert(data_path="location", frame=total_frames)

    target.location = (0.0, -0.42, 0.42)
    target.keyframe_insert(data_path="location", frame=1)
    target.location = (0.05, -0.50, 0.12)
    target.keyframe_insert(data_path="location", frame=total_frames)

    out_blend = SHOTS_DIR / "shot_S04.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(out_blend))
    print(f"[OK] Saved {out_blend} ({total_frames} frames)")
    render_5frame_qa("S04", total_frames)


def build_s05():
    total_frames = 362  # 6.04s @ 60fps
    open_base_and_setup(total_frames)

    pivot = bpy.data.objects.get("Hair_Pivot")
    if pivot:
        pivot.rotation_euler = (0.0, math.radians(32), 0.0)

    cam, target = create_tracked_camera("S05_Camera", (0.0, -2.45, 0.22), (0.05, -0.50, 0.12), lens=45.0, fstop=2.8)

    # Smooth push-in & pan toward the Arrector Pili muscle
    cam.location = (0.0, -2.45, 0.22)
    cam.keyframe_insert(data_path="location", frame=1)
    cam.location = (0.28, -1.75, 0.14)
    cam.keyframe_insert(data_path="location", frame=f_at(3.0, total_frames))
    cam.location = (0.42, -1.55, 0.10)
    cam.keyframe_insert(data_path="location", frame=total_frames)

    target.location = (0.05, -0.50, 0.12)
    target.keyframe_insert(data_path="location", frame=1)
    target.location = (0.26, -0.53, 0.12)
    target.keyframe_insert(data_path="location", frame=f_at(3.2, total_frames))
    target.keyframe_insert(data_path="location", frame=total_frames)

    # Subtle spotlight pulse on Muscle_ArrectorPili so viewers recognize it immediately
    muscle = bpy.data.objects.get("Muscle_ArrectorPili")
    if muscle:
        for t, s in [(0.0, 1.0), (2.8, 1.0), (3.5, 1.14), (4.2, 1.0), (4.9, 1.12), (6.04, 1.0)]:
            muscle.scale = (s, 0.55 * s, 1.0)
            muscle.keyframe_insert(data_path="scale", frame=f_at(t, total_frames))

    out_blend = SHOTS_DIR / "shot_S05.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(out_blend))
    print(f"[OK] Saved {out_blend} ({total_frames} frames)")
    render_5frame_qa("S05", total_frames)


def build_s06():
    total_frames = 378  # 6.30s @ 60fps
    open_base_and_setup(total_frames)

    pivot = bpy.data.objects.get("Hair_Pivot")
    muscle = bpy.data.objects.get("Muscle_ArrectorPili")
    mound = bpy.data.objects.get("Goosebump_Mound")

    cam, target = create_tracked_camera("S06_Camera", (0.22, -2.15, 0.18), (0.08, -0.50, 0.14), lens=44.0, fstop=2.8)

    # 1. Animate Adrenalin Orbs racing along nerve path (0.2s -> 2.4s)
    path_pts = [(-0.72, -0.56, -0.22), (-0.32, -0.57, -0.14), (0.04, -0.58, 0.00), (0.28, -0.57, 0.12)]
    for i in range(1, 5):
        orb = bpy.data.objects.get(f"Adrenalin_Orb_{i}")
        if not orb:
            continue
        t_off = (i - 1) * 0.35
        for p_idx, co in enumerate(path_pts):
            t_k = min(6.2, 0.2 + t_off + p_idx * 0.55)
            orb.location = co
            orb.keyframe_insert(data_path="location", frame=f_at(t_k, total_frames))

    # 2. Muscle contracts (shortens Z, thickens X/Y) at 2.3s -> 3.6s
    if muscle:
        muscle.scale = (1.0, 0.55, 1.0)
        muscle.location = (0.30, -0.53, 0.12)
        muscle.keyframe_insert(data_path="scale", frame=1)
        muscle.keyframe_insert(data_path="scale", frame=f_at(2.3, total_frames))
        muscle.keyframe_insert(data_path="location", frame=f_at(2.3, total_frames))

        muscle.scale = (1.32, 0.72, 0.78)  # Contracted & bulged
        muscle.location = (0.24, -0.53, 0.16)
        muscle.keyframe_insert(data_path="scale", frame=f_at(3.5, total_frames))
        muscle.keyframe_insert(data_path="location", frame=f_at(3.5, total_frames))
        muscle.keyframe_insert(data_path="scale", frame=total_frames)

    # 3. Hair pulls upright from 32 deg -> 0 deg (erect 90 deg) with crisp overshoot
    if pivot:
        pivot.rotation_euler = (0.0, math.radians(32), 0.0)
        pivot.keyframe_insert(data_path="rotation_euler", frame=1)
        pivot.keyframe_insert(data_path="rotation_euler", frame=f_at(2.4, total_frames))

        pivot.rotation_euler = (0.0, math.radians(-3), 0.0)  # Slight overshoot
        pivot.keyframe_insert(data_path="rotation_euler", frame=f_at(3.6, total_frames))

        pivot.rotation_euler = (0.0, 0.0, 0.0)  # Locked erect
        pivot.keyframe_insert(data_path="rotation_euler", frame=f_at(4.1, total_frames))
        pivot.keyframe_insert(data_path="rotation_euler", frame=total_frames)

    # 4. Goosebump Mound rises up on epidermis surface
    if mound:
        mound.scale = (1.0, 1.0, 0.65)
        mound.keyframe_insert(data_path="scale", frame=1)
        mound.keyframe_insert(data_path="scale", frame=f_at(2.4, total_frames))
        mound.scale = (1.15, 1.05, 1.65)
        mound.keyframe_insert(data_path="scale", frame=f_at(3.7, total_frames))
        mound.keyframe_insert(data_path="scale", frame=total_frames)

    # 5. Camera pulls back slightly as hair stands erect to show full silhouette
    cam.location = (0.22, -2.05, 0.16)
    cam.keyframe_insert(data_path="location", frame=1)
    cam.location = (0.05, -2.55, 0.30)
    cam.keyframe_insert(data_path="location", frame=f_at(4.2, total_frames))
    cam.location = (-0.10, -2.65, 0.34)
    cam.keyframe_insert(data_path="location", frame=total_frames)

    out_blend = SHOTS_DIR / "shot_S06.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(out_blend))
    print(f"[OK] Saved {out_blend} ({total_frames} frames)")
    render_5frame_qa("S06", total_frames)


def main():
    SHOTS_DIR.mkdir(parents=True, exist_ok=True)
    build_s04()
    build_s05()
    build_s06()
    print("[DONE] S04, S05, S06 built & QA contact sheets generated!")


if __name__ == "__main__":
    main()
