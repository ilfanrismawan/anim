"""Preview gerak SATU shot (kualitas rendah, Eevee, tanpa overlay) -> PNG sequence untuk di-encode jadi MP4 per shot.
Bukan render final: 50% resolusi, 8 sampel, tiap 2 frame (30 fps dari scene 60 fps).
blender -b scenes/shot_SXX.blend -P scripts/render_preview_mp4.py -- OUT_DIR [percent] [step]
Encode (per shot, JANGAN digabung):  ffmpeg -framerate 30 -i OUT_DIR/f%04d.png -c:v libx264 -crf 20 -pix_fmt yuv420p SXX_preview.mp4
"""
import sys
import pathlib

import bpy

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ks_look  # noqa: E402

a = sys.argv[sys.argv.index("--") + 1:]
out = pathlib.Path(a[0]).resolve(); out.mkdir(parents=True, exist_ok=True)
pct = int(a[1]) if len(a) > 1 else 50
step = int(a[2]) if len(a) > 2 else 2
sc = bpy.context.scene
ks_look.apply_look(sc, sc.get("mood", "class_day"), quality="preview")
sc.eevee.taa_render_samples = 8
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, pct
sc.render.image_settings.file_format = "PNG"
i = 0
for f in range(sc.frame_start, sc.frame_end + 1, step):
    i += 1
    p = out / f"f{i:04d}.png"
    if p.exists():
        continue
    sc.frame_set(f)
    sc.render.filepath = str(p)
    bpy.ops.render.render(write_still=True)
print("DONE", sc.get("shot_id"), i, "frames ->", out)
