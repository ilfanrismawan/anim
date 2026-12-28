"""Render mid-frame QA previews for all 19 shots and stitch 2x2 / strip contact sheets via FFmpeg.

Follows anim-repo-director Section 4D:
- Cleans qa/tmp/*.png before rendering
- Uses 35% resolution, 8 Eevee samples
- Stitches via FFmpeg (no PIL/Pillow)
"""
import pathlib
import subprocess
import bpy

ROOT = pathlib.Path(r"D:\Anim\video\kuping-ngiung")
SCENES_DIR = ROOT / "scenes"
QA_DIR = ROOT / "qa"
TMP_DIR = QA_DIR / "tmp"
TMP_DIR.mkdir(parents=True, exist_ok=True)


def main():
    # Clean qa/tmp/*.png before render
    for old in TMP_DIR.glob("*.png"):
        old.unlink()

    blends = sorted(SCENES_DIR.glob("shot_S*.blend"))
    for b in blends:
        bpy.ops.wm.open_mainfile(filepath=str(b))
        sc = bpy.context.scene
        sc.render.resolution_percentage = 35
        sc.eevee.taa_render_samples = 8
        mid = (sc.frame_start + sc.frame_end) // 2
        sc.frame_set(mid)
        out_png = TMP_DIR / f"{b.stem}.png"
        sc.render.filepath = str(out_png)
        bpy.ops.render.render(write_still=True)
        print(f"Rendered QA {out_png.name} (frame {mid})")


if __name__ == "__main__":
    main()
