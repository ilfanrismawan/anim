"""Low-res motion-test MP4s for key foto-bertiga shots (NOT final render).

Renders every STEP-th frame at PCT% resolution with few Eevee samples and encodes at 60/STEP fps, so playback speed
equals real time. Output: qa/motion_test_SXX.mp4 (one per shot).
Usage: blender -b --python scripts/render_motion_test.py [-- S01 S09 S12 S24]
"""
import pathlib
import subprocess
import sys

import bpy

ROOT = pathlib.Path(r"D:\Anim\video\foto-bertiga")
SCENES = ROOT / "scenes"
QA = ROOT / "qa"
TMP = QA / "tmp" / "motion"
STEP = 3          # 60 fps / 3 = 20 fps preview
PCT = 30          # 324x576
SAMPLES = 4
DEFAULT = ["S01", "S09", "S12", "S24"]


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for sid in args or DEFAULT:
        seq = TMP / sid
        seq.mkdir(parents=True, exist_ok=True)
        for p in seq.glob("*.png"):
            p.unlink()
        bpy.ops.wm.open_mainfile(filepath=str(SCENES / f"shot_{sid}.blend"))
        sc = bpy.context.scene
        sc.render.resolution_percentage = PCT
        sc.eevee.taa_render_samples = SAMPLES
        n = 0
        for f in range(sc.frame_start, sc.frame_end + 1, STEP):
            sc.frame_set(f)
            sc.render.filepath = str(seq / f"f_{n:04d}.png")
            bpy.ops.render.render(write_still=True)
            n += 1
        out = QA / f"motion_test_{sid}.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(60 // STEP), "-i", str(seq / "f_%04d.png"),
                        "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "22",
                        "-movflags", "+faststart", str(out)], check=True, capture_output=True)
        print(f"[motion] {out.name} ({n} frames @ {60 // STEP} fps)", flush=True)


if __name__ == "__main__":
    main()
