"""Render first / middle / last frame (plus optional extra frames) of a shot scene for the contact sheet.
Eevee preview quality, no overlays. Usage:
  blender -b scenes/shot_SXX.blend -P scripts/render_contact_frames.py -- OUT_DIR [percent] [extra_frame ...]"""
import sys
import pathlib

import bpy

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sz_look as kw_look  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
out = pathlib.Path(args[0]).resolve(); out.mkdir(parents=True, exist_ok=True)
pct = int(args[1]) if len(args) > 1 else 30
extra = [int(a) for a in args[2:]]
sc = bpy.context.scene
sid = sc.get("shot_id", "SXX")
kw_look.apply_look(sc, sc.get("mood", "forest"), quality="preview")
sc.eevee.taa_render_samples = 12
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, pct
sc.render.image_settings.file_format = "PNG"
n = sc.frame_end
frames = [("a", 1), ("b", (1 + n) // 2), ("c", n)] + [(f"x{f}", f) for f in extra]
for tag, f in frames:
    p = out / f"{sid}_{tag}_f{f:04d}.png"
    if p.exists():
        continue
    sc.frame_set(f)
    sc.render.filepath = str(p)
    bpy.ops.render.render(write_still=True)
    print("WROTE", p)
