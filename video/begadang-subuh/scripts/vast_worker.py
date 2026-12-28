"""Final render of ONE shot (Eevee, 1080x1920, 60 fps) to PNG; works on the Vast.ai instance and on the local PC.

Usage: blender -b scenes/shot_SXX.blend --python scripts/vast_worker.py -- SXX FRAMEDIR [samples] [first last]
Output: FRAMEDIR/SXX/SXX_####.png (absolute VO frame numbers). Resumable: frames already on disk are skipped.
Exit code 1 if any frame is missing. The .blend files are self-contained (textures + fonts packed).
"""
import pathlib
import sys

import bpy

a = sys.argv[sys.argv.index("--") + 1:]
shot, out = a[0], pathlib.Path(a[1]) / a[0]
samples = int(a[2]) if len(a) > 2 else 32
out.mkdir(parents=True, exist_ok=True)
sc = bpy.context.scene
assert sc.get("shot") == shot, f"wrong file for {shot}"
r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps, r.fps_base = 60, 1.0
r.use_persistent_data = True               # keep the evaluated scene between frames (big CPU saving)
if len(a) > 4:
    sc.frame_start, sc.frame_end = int(a[3]), int(a[4])      # partial test
r.use_overwrite, r.use_placeholder = False, False
r.image_settings.file_format = "PNG"
r.image_settings.color_mode = "RGB"
r.image_settings.color_depth = "8"
r.image_settings.compression = 15
sc.eevee.taa_render_samples = samples
r.filepath = str(out / f"{shot}_")


def ok(f):
    p = out / f"{shot}_{f:04d}.png"
    return p.exists() and p.stat().st_size > 2000


for f in range(sc.frame_start, sc.frame_end + 1):          # a killed run can leave a truncated PNG behind
    p = out / f"{shot}_{f:04d}.png"
    if p.exists() and not ok(f):
        p.unlink()
bpy.ops.render.render(animation=True)
missing = [f for f in range(sc.frame_start, sc.frame_end + 1) if not ok(f)]
print(f"[worker] {shot} {'DONE' if not missing else f'MISSING {len(missing)}'}", flush=True)
if missing:
    sys.exit(1)
