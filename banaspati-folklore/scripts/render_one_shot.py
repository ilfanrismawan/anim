"""Phase 9: Render ONE self-contained shot scene (1080x1920, 60 fps, 32 Eevee samples)
to resumable PNG sequence renders/final/SHOT_XX/frame_####.png, verify all frames,
and encode that single shot's MP4 renders/final/SHOT_XX.mp4 via FFmpeg (no stitching!).
Usage:
  blender -b -P scripts/render_one_shot.py -- SHOT_01
"""
import json
import pathlib
import subprocess
import sys

import bpy

PROJECT = pathlib.Path(__file__).resolve().parents[1]
CFG = json.loads((PROJECT / "render_config.json").read_text(encoding="utf-8"))


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if not argv:
        raise SystemExit("Provide shot ID, e.g. -- SHOT_01")
    sid = argv[0]
    blend = PROJECT / "scenes" / f"shot_{sid}.blend"
    if not blend.is_file():
        raise SystemExit(f"Missing scene: {blend}")

    bpy.ops.wm.open_mainfile(filepath=str(blend))
    sc = bpy.context.scene
    sc.render.engine = CFG["engine"]
    sc.render.resolution_x, sc.render.resolution_y = CFG["resolution"]
    sc.render.resolution_percentage = 100
    sc.render.fps = int(CFG["fps"])
    sc.eevee.taa_render_samples = int(CFG["samples_final"])
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"

    out_dir = PROJECT / "renders" / "final" / sid
    out_dir.mkdir(parents=True, exist_ok=True)
    sc.render.use_overwrite = False   # resumable: skip already-rendered valid frames
    sc.render.use_placeholder = False

    f0, f1 = int(sc.frame_start), int(sc.frame_end)
    expected = f1 - f0 + 1
    existing = [f for f in range(f0, f1 + 1) if (out_dir / f"frame_{f:04d}.png").is_file() and (out_dir / f"frame_{f:04d}.png").stat().st_size > 1024]
    print(f"RENDER_START {sid}: frames {f0}..{f1} ({expected} total, {len(existing)} already valid)")

    for f in range(f0, f1 + 1):
        fp = out_dir / f"frame_{f:04d}.png"
        if fp.is_file() and fp.stat().st_size > 1024:
            continue
        sc.frame_set(f)
        sc.render.filepath = str(fp)
        bpy.ops.render.render(write_still=True)

    missing = [f for f in range(f0, f1 + 1) if not (out_dir / f"frame_{f:04d}.png").is_file() or (out_dir / f"frame_{f:04d}.png").stat().st_size <= 1024]
    if missing:
        raise SystemExit(f"Missing/empty frames in {sid}: {missing[:10]}")

    mp4 = PROJECT / "renders" / "final" / f"{sid}.mp4"
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-framerate", str(int(CFG["fps"])),
        "-start_number", str(f0),
        "-i", str(out_dir / "frame_%04d.png"),
        "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p",
        "-r", str(int(CFG["fps"])),
        str(mp4),
    ]
    subprocess.run(cmd, check=True)
    # Verify MP4 exists and is non-trivial before cleaning up PNGs
    if mp4.is_file() and mp4.stat().st_size > 10240:
        import shutil
        shutil.rmtree(out_dir)
        print(f"CLEANUP {sid}: deleted PNG sequence to free disk space")
    print(f"RENDER_COMPLETE {sid}: {expected} frames -> {mp4}")


if __name__ == "__main__":
    main()
