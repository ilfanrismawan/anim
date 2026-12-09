"""Low-cost motion test for one shot scene (Eevee, no overlays): 25% res, few samples, every 2nd frame.
Usage: blender -b scenes/shot_SXX.blend --python scripts/render_motion_test.py -- OUT_DIR [step] [percent] [samples]
Writes OUT_DIR/SXX/f####.png (frame numbers = real 60-fps frame numbers). Resumable: skips existing frames."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
import kt_look

args = sys.argv[sys.argv.index("--") + 1:]
out = pathlib.Path(args[0]); step = int(args[1]) if len(args) > 1 else 2
pct = int(args[2]) if len(args) > 2 else 25; samples = int(args[3]) if len(args) > 3 else 8
sc = bpy.context.scene
sid = sc.get("shot_id", "SXX")
mood = "studio" if sid == "S09" else "macro" if sid == "S12" else "morning" if sid == "S13" else "night"
kt_look.apply_look(sc, mood, quality="preview")
sc.eevee.taa_render_samples = samples
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, pct
sc.render.image_settings.file_format = "PNG"
d = out / sid; d.mkdir(parents=True, exist_ok=True)
for f in range(sc.frame_start, sc.frame_end + 1, step):
    p = d / f"f{f:04d}.png"
    if p.exists():
        continue
    sc.frame_set(f)
    sc.render.filepath = str(p)
    bpy.ops.render.render(write_still=True)
print("DONE", sid, sc.frame_end, "frames step", step)
