"""Final full-res render of ONE shot scene (Eevee, 1080x1920, 60 fps) to a PNG sequence.

Usage: blender -b scenes/shot_SXX.blend --python scripts/render_final.py -- SXX [samples]
Output: postproduction/renders/SXX/SXX_####.png (absolute VO frame numbers from shot_timing.json).
Resumable: existing frames are skipped (render.use_overwrite = False), so a rerun continues where it stopped.
Progress per frame is appended to postproduction/renders/render_log.txt.
Driven by scripts/render_final_all.sh (all 25 shots, encode, preview with VO).
"""
import bpy
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "postproduction" / "renders"
LOG = OUT / "render_log.txt"

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
shot = argv[0]
samples = int(argv[1]) if len(argv) > 1 else 16

timing = json.loads((ROOT / "postproduction" / "vo_alignment" / "shot_timing.json").read_text(encoding="utf-8"))
row = [s for s in timing["shots"] if s["shot"] == shot][0]
sc = bpy.context.scene
assert (sc.frame_start, sc.frame_end) == (row["start_frame"], row["end_frame"]), \
    f"{shot}: scene {sc.frame_start}-{sc.frame_end} != timing {row['start_frame']}-{row['end_frame']}"

r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps, r.fps_base = 60, 1.0
r.use_overwrite = False
r.use_placeholder = False
r.use_file_extension = True
r.image_settings.file_format = "PNG"
r.image_settings.color_mode = "RGB"
r.image_settings.color_depth = "8"
r.image_settings.compression = 15
sc.eevee.taa_render_samples = samples
(OUT / shot).mkdir(parents=True, exist_ok=True)
r.filepath = str(OUT / shot / f"{shot}_")

t0 = [time.time()]


def log(msg):
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(time.strftime("%Y-%m-%d %H:%M:%S ") + msg + "\n")


def on_post(scene, *_):
    now = time.time()
    log(f"{shot} f{scene.frame_current} ({scene.frame_current - sc.frame_start + 1}/{sc.frame_end - sc.frame_start + 1}) {now - t0[0]:.1f}s")
    t0[0] = now


bpy.app.handlers.render_post.append(on_post)
log(f"{shot} START frames {sc.frame_start}-{sc.frame_end} samples {samples}")
bpy.ops.render.render(animation=True)
missing = [f for f in range(sc.frame_start, sc.frame_end + 1) if not (OUT / shot / f"{shot}_{f:04d}.png").exists()]
log(f"{shot} {'DONE' if not missing else 'INCOMPLETE missing ' + str(len(missing))}")
