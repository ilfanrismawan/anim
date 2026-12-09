"""Render frames of a staged shot scene.

blender -b scenes/shot_XX.blend --python scripts/render_shot.py -- OUT_DIR [pct=100] [samples=32] [pool=256] [frames=1,40,75 | range=1-75] [step=1] [skip_existing=1]
Writes OUT_DIR/####.png (scene frame numbers). Eevee only; refuses other engines.
"""
import sys
from pathlib import Path
import bpy

a = sys.argv[sys.argv.index("--") + 1:]
out = Path(a[0]).resolve(); out.mkdir(parents=True, exist_ok=True)
opt = dict(x.split("=", 1) for x in a[1:])
sc = bpy.context.scene
if "EEVEE" not in sc.render.engine:
    raise SystemExit(f"Refusing: engine {sc.render.engine} is not Eevee")
sc.render.resolution_percentage = int(opt.get("pct", 100))
sc.eevee.taa_render_samples = int(opt.get("samples", 32))
if "pool" in opt:
    sc.eevee.shadow_pool_size = opt["pool"]   # 2 GB iGPU: a big shadow pool can exhaust VRAM -> black frames
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGB"
if "frames" in opt:
    frames = [int(f) for f in opt["frames"].split(",")]
else:
    lo, hi = (int(v) for v in opt.get("range", f"{sc.frame_start}-{sc.frame_end}").split("-"))
    frames = list(range(lo, hi + 1, int(opt.get("step", 1))))
skip = opt.get("skip_existing", "0") == "1"
for f in frames:
    p = out / f"{f:04d}.png"
    if skip and p.exists() and p.stat().st_size > 0:
        continue
    sc.frame_set(f)
    sc.render.filepath = str(p)
    bpy.ops.render.render(write_still=True)
    print("FRAME", f)
