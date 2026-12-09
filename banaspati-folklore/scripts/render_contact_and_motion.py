"""Phase 8 QA helpers:
1) Render 1 representative mid-frame from each of the 18 shot scenes (360x640, 16 Eevee samples)
   into previews/contact_frames/SHOT_XX.png, then combine them into a diagnostic contact sheet
   (previews/contact_sheet_18shots.png) using FFmpeg (labels only on diagnostic contact sheet, NEVER on shots).
2) Render low-res motion test MP4s (540x960, 16 Eevee samples, frame_step=2 -> 30fps preview) for high-risk
   shots (SHOT_03, SHOT_06, SHOT_12, SHOT_15) into previews/motion_tests/.
Usage:
  blender -b -P scripts/render_contact_and_motion.py -- [--contact] [--motion SHOT_03 SHOT_06 ...]
"""
import pathlib
import subprocess
import sys

import bpy

PROJECT = pathlib.Path(__file__).resolve().parents[1]
SCENES = PROJECT / "scenes"
CONTACT_DIR = PROJECT / "previews" / "contact_frames"
MOTION_DIR = PROJECT / "previews" / "motion_tests"


def render_contact_frames():
    CONTACT_DIR.mkdir(parents=True, exist_ok=True)
    for i in range(1, 19):
        sid = f"SHOT_{i:02d}"
        bpy.ops.wm.open_mainfile(filepath=str(SCENES / f"shot_{sid}.blend"))
        sc = bpy.context.scene
        sc.render.engine = "BLENDER_EEVEE"
        sc.render.resolution_x = 360
        sc.render.resolution_y = 640
        sc.render.resolution_percentage = 100
        sc.eevee.taa_render_samples = 16
        sc.render.image_settings.file_format = "PNG"
        mid = max(1, (sc.frame_start + sc.frame_end) // 2)
        sc.frame_set(mid)
        out = CONTACT_DIR / f"{sid}.png"
        sc.render.filepath = str(out)
        bpy.ops.render.render(write_still=True)
        print("CONTACT_FRAME", sid, "frame", mid)


def build_contact_sheet():
    sheet = PROJECT / "previews" / "contact_sheet_18shots.png"
    # Tile 6x3 using FFmpeg (pure diagnostic grid)
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-start_number", "1", "-i", str(CONTACT_DIR / "SHOT_%02d.png"),
        "-vf", "tile=6x3:padding=8:color=0x111824",
        str(sheet),
    ]
    subprocess.run(cmd, check=True)
    print("CONTACT_SHEET", sheet)


def render_motion_tests(shot_ids):
    MOTION_DIR.mkdir(parents=True, exist_ok=True)
    for sid in shot_ids:
        bpy.ops.wm.open_mainfile(filepath=str(SCENES / f"shot_{sid}.blend"))
        sc = bpy.context.scene
        sc.render.engine = "BLENDER_EEVEE"
        sc.render.resolution_x = 540
        sc.render.resolution_y = 960
        sc.render.resolution_percentage = 100
        sc.eevee.taa_render_samples = 16
        sc.render.image_settings.file_format = "PNG"
        seq_dir = MOTION_DIR / sid
        seq_dir.mkdir(parents=True, exist_ok=True)
        for old in list(seq_dir.glob("*.png")):
            old.unlink()
        sc.frame_step = 2   # 30 fps preview of 60 fps scene
        sc.render.filepath = str(seq_dir / "f_")
        bpy.ops.render.render(animation=True)
        mp4 = MOTION_DIR / f"{sid}_motion_test.mp4"
        pngs = sorted(seq_dir.glob("f_*.png"))
        for idx, p in enumerate(pngs, 1):
            p.rename(seq_dir / f"seq_{idx:04d}.png")
        cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-framerate", "30",
            "-start_number", "1", "-i", str(seq_dir / "seq_%04d.png"),
            "-c:v", "libx264", "-crf", "20", "-preset", "fast", "-pix_fmt", "yuv420p",
            str(mp4),
        ]
        subprocess.run(cmd, check=True)
        print("MOTION_TEST", mp4, f"frames={len(pngs)}")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["--contact"]
    if "--contact" in argv:
        render_contact_frames()
        build_contact_sheet()
    if "--motion" in argv:
        idx = argv.index("--motion")
        ids = [a for a in argv[idx + 1:] if not a.startswith("--")] or ["SHOT_03", "SHOT_06", "SHOT_12", "SHOT_15"]
        render_motion_tests(ids)


if __name__ == "__main__":
    main()
