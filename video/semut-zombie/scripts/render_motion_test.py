"""Low-res motion test of ONE shot scene (preview only, never a final). Every Nth frame -> PNGs.
blender -b scenes/shot_SXX.blend -P scripts/render_motion_test.py -- OUT_DIR [step=4] [percent=25]
Encode afterwards (single shot only): ffmpeg -framerate 60/step -i OUT_DIR/SXX/m%04d.png ... SXX_motiontest.mp4"""
import pathlib, sys
import bpy
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sz_look  # noqa: E402

a = sys.argv[sys.argv.index("--") + 1:]
sc = bpy.context.scene; sid = sc.get("shot_id", "SXX")
out = pathlib.Path(a[0]).resolve() / sid; out.mkdir(parents=True, exist_ok=True)
step = int(a[1]) if len(a) > 1 else 4; pct = int(a[2]) if len(a) > 2 else 25
sz_look.apply_look(sc, sc.get("mood", "forest"), quality="preview")
sc.eevee.taa_render_samples = 8
sc.render.resolution_percentage = pct; sc.render.image_settings.file_format = "PNG"
for i, f in enumerate(range(sc.frame_start, sc.frame_end + 1, step)):
    p = out / f"m{i:04d}.png"
    if p.exists():
        continue
    sc.frame_set(f); sc.render.filepath = str(p); bpy.ops.render.render(write_still=True)
print("MOTION", sid, i + 1, "frames ->", out)
