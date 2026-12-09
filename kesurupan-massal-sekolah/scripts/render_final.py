"""Phase 9 FINAL render of ONE shot (Eevee, 1080x1920, 60 fps, final samples, no overlays).
Usage: blender -b scenes/shot_SXX.blend -P scripts/render_final.py -- [first last]
Writes renders/final/SXX/f####.png. Resumable: existing frames are skipped (delete a frame to re-render it).
Never concatenates shots; encode with ffmpeg per shot afterwards (render_config.json -> output.ffmpeg)."""
import sys
import time
import pathlib

import bpy

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ks_look  # noqa: E402

PROJECT = pathlib.Path(__file__).resolve().parents[1]
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
sc = bpy.context.scene
sid = sc["shot_id"]
ks_look.apply_look(sc, sc.get("mood", "class_day"), quality="final")
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.render.fps = ks_look.FPS
sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_depth = "8"
sc.render.image_settings.compression = 30
f0 = int(args[0]) if args else sc.frame_start
f1 = int(args[1]) if len(args) > 1 else sc.frame_end
out = PROJECT / "renders" / "final" / sid; out.mkdir(parents=True, exist_ok=True)
t0 = time.time(); done = 0
for f in range(f0, f1 + 1):
    p = out / f"f{f:04d}.png"
    if p.exists():
        continue
    sc.frame_set(f)
    sc.render.filepath = str(p)
    bpy.ops.render.render(write_still=True)
    done += 1
    el = time.time() - t0
    print(f"FRAME {sid} {f}/{f1}  {el / done:.1f}s/frame  eta {(f1 - f) * el / done / 60:.1f} min", flush=True)
print("FINAL_DONE", sid, f0, f1, "rendered", done)
