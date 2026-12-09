"""Motion test murah untuk satu scene shot (Eevee, tanpa overlay): resolusi kecil, sampel sedikit, tiap N frame.
Usage: blender -b scenes/shot_SXX.blend -P scripts/render_motion_test.py -- OUT_DIR [step] [percent] [samples]
Menulis OUT_DIR/SXX/f####.png (nomor frame 60 fps). Resumable."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy  # noqa: E402
import bk_look  # noqa: E402

a = sys.argv[sys.argv.index("--") + 1:]
out = pathlib.Path(a[0]).resolve(); step = int(a[1]) if len(a) > 1 else 4
pct = int(a[2]) if len(a) > 2 else 20; samples = int(a[3]) if len(a) > 3 else 6
sc = bpy.context.scene
sid = sc.get("shot_id", "SXX")
bk_look.apply_look(sc, sc.get("mood", "night"), quality="preview")
sc.eevee.taa_render_samples = samples
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, pct
sc.render.image_settings.file_format = "PNG"
d = out / sid; d.mkdir(parents=True, exist_ok=True)
for f in list(range(sc.frame_start, sc.frame_end + 1, step)) + [sc.frame_end]:
    pth = d / f"f{f:04d}.png"
    if pth.exists():
        continue
    sc.frame_set(f); sc.render.filepath = str(pth); bpy.ops.render.render(write_still=True)
print("DONE", sid)
