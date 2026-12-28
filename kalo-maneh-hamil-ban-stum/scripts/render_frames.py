"""Render beberapa frame scene ke folder: blender -b X.blend -P scripts/render_frames.py -- out_dir pct f1 f2 ..."""
import sys
from pathlib import Path
import bpy
a = sys.argv[sys.argv.index("--") + 1:]
out, pct, frames = Path(a[0]), int(a[1]), [int(x) for x in a[2:]]
out.mkdir(parents=True, exist_ok=True)
S = bpy.context.scene
S.render.resolution_percentage = pct
S.eevee.taa_render_samples = 16
for f in frames:
    S.frame_set(f)
    S.render.filepath = str(out / f"f{f:04d}.png")
    bpy.ops.render.render(write_still=True)
