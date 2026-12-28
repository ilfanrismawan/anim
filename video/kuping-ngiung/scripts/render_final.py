"""Render final 1080x1920 @ 60 fps PNG sequences & encode individual MP4s via FFmpeg for kuping-ngiung.

Usage (inside Blender):
  blender -b -P scripts/render_final.py -- --shots S01
  blender -b -P scripts/render_final.py -- --shots S01 S02 S05
  blender -b -P scripts/render_final.py -- --all
"""
import argparse
import pathlib
import subprocess
import sys
import bpy

ROOT = pathlib.Path(r"D:\Anim\video\kuping-ngiung")
SCENES_DIR = ROOT / "scenes"
RENDERS_DIR = ROOT / "renders"
FRAMES_DIR = RENDERS_DIR / "frames"
RENDERS_DIR.mkdir(parents=True, exist_ok=True)
FRAMES_DIR.mkdir(parents=True, exist_ok=True)


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--shots", nargs="*", default=[])
    ap.add_argument("--all", action="store_true")
    return ap.parse_args(argv)


def render_shot(sid: str):
    blend_path = SCENES_DIR / f"shot_{sid}.blend"
    if not blend_path.exists():
        raise FileNotFoundError(f"Missing scene: {blend_path}")

    bpy.ops.wm.open_mainfile(filepath=str(blend_path))
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x = 1080
    sc.render.resolution_y = 1920
    sc.render.resolution_percentage = 100
    sc.render.fps = 60
    sc.render.fps_base = 1.0
    sc.eevee.taa_render_samples = 24
    sc.render.image_settings.file_format = "PNG"

    out_dir = FRAMES_DIR / sid
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("*.png"):
        old.unlink()

    sf, ef = sc.frame_start, sc.frame_end
    for idx, f in enumerate(range(sf, ef + 1), 1):
        sc.frame_set(f)
        sc.render.filepath = str(out_dir / f"f_{idx:04d}.png")
        bpy.ops.render.render(write_still=True)

    mp4_out = RENDERS_DIR / f"shot_{sid}.mp4"
    subprocess.run(
        [
            "ffmpeg", "-y", "-framerate", "60",
            "-i", str(out_dir / "f_%04d.png"),
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart",
            str(mp4_out),
        ],
        check=True,
    )
    print(f"Encoded final 60fps MP4: {mp4_out} ({ef - sf + 1} frames)")


def main():
    args = parse_args()
    if args.all:
        targets = [p.stem.replace("shot_", "") for p in sorted(SCENES_DIR.glob("shot_S*.blend"))]
    elif args.shots:
        targets = args.shots
    else:
        targets = ["S01"]

    for sid in targets:
        render_shot(sid)


if __name__ == "__main__":
    main()
