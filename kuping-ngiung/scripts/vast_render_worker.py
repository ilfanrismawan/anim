"""Vast.ai Linux headless EEVEE render worker for kuping-ngiung (Blender 5.2.3+, 60 fps).

Usage:
  blender -b -P /workspace/kuping-ngiung/scripts/vast_render_worker.py -- S01
"""
import pathlib
import shutil
import subprocess
import sys
import bpy

WORKSPACE_PROJ = pathlib.Path("/workspace/kuping-ngiung")
RENDERS_DIR = WORKSPACE_PROJ / "renders"
RENDERS_DIR.mkdir(parents=True, exist_ok=True)


def remap_path(raw_path: str) -> str:
    norm = raw_path.replace("\\", "/")
    marker = "kuping-ngiung/"
    if marker in norm:
        rel = norm.split(marker, 1)[1]
        return str(WORKSPACE_PROJ / rel)
    return raw_path


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if not argv:
        raise ValueError("Pass shot ID, e.g. -- S01")
    sid = argv[0]

    blend_path = WORKSPACE_PROJ / "scenes" / f"shot_{sid}.blend"
    bpy.ops.wm.open_mainfile(filepath=str(blend_path))

    # Remap Windows paths in images & libraries to Linux /workspace/kuping-ngiung/...
    for lib in bpy.data.libraries:
        new_p = remap_path(lib.filepath)
        if new_p != lib.filepath and pathlib.Path(new_p).exists():
            lib.filepath = new_p
            lib.reload()
    for img in bpy.data.images:
        if img.filepath:
            new_p = remap_path(img.filepath)
            if new_p != img.filepath and pathlib.Path(new_p).exists():
                img.filepath = new_p
                img.reload()

    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x = 1080
    sc.render.resolution_y = 1920
    sc.render.resolution_percentage = 100
    sc.render.fps = 60
    sc.render.fps_base = 1.0
    sc.eevee.taa_render_samples = 24
    sc.render.image_settings.file_format = "PNG"

    fdir = pathlib.Path(f"/tmp/frames/{sid}")
    if fdir.exists():
        shutil.rmtree(fdir)
    fdir.mkdir(parents=True, exist_ok=True)

    sf, ef = sc.frame_start, sc.frame_end
    for idx, f in enumerate(range(sf, ef + 1), 1):
        sc.frame_set(f)
        sc.render.filepath = str(fdir / f"frame_{idx:04d}.png")
        bpy.ops.render.render(write_still=True)

    out_mp4 = RENDERS_DIR / f"shot_{sid}.mp4"
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error", "-framerate", "60",
            "-pattern_type", "glob", "-i", str(fdir / "frame_*.png"),
            "-c:v", "libx264", "-preset", "fast", "-crf", "15",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart",
            str(out_mp4),
        ],
        check=True,
    )
    shutil.rmtree(fdir, ignore_errors=True)
    print(f"[DONE] {sid}: {out_mp4} ({ef - sf + 1} frames @ 60fps)")


if __name__ == "__main__":
    main()
