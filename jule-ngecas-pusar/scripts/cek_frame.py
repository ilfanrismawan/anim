"""Render beberapa frame global satu scene untuk cek cepat (setelan preview).
  blender -b --factory-startup --python scripts/cek_frame.py -- OUTDIR PCT SAMPLES Sxx F1 F2 ..."""
import pathlib
import sys

import bpy

ROOT = pathlib.Path(__file__).resolve().parents[1]
a = sys.argv[sys.argv.index("--") + 1:]
out, pct, samples, sid, frames = pathlib.Path(a[0]).resolve(), int(a[1]), int(a[2]), a[3], [int(x) for x in a[4:]]
out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(ROOT / "scenes" / f"{sid}.blend"))
sc = bpy.context.scene
sc.render.resolution_percentage, sc.eevee.taa_render_samples = pct, samples
sc.render.use_motion_blur = False
for k, v in (("use_raytracing", False), ("use_fast_gi", False)):
    if hasattr(sc.eevee, k):
        setattr(sc.eevee, k, v)
sc.render.use_simplify, sc.render.simplify_subdivision_render = True, 0
sc.render.image_settings.file_format = "PNG"
for f in frames:
    sc.frame_set(f)
    sc.render.filepath = str(out / f"{sid}_{f:05d}.png")
    bpy.ops.render.render(write_still=True)
