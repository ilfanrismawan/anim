"""Still QA kualitas final (Eevee sampel penuh shot, resolusi 50%) satu frame di tengah tiap shot.

Pakai: blender -b --factory-startup --python scripts/render_stills.py -- [S01 S02 ...]
Hasil: qa/polish/SXX.png (lalu disusun ffmpeg jadi qa/polish_sheet.png).
"""
import json
import pathlib
import sys

import bpy

ROOT = pathlib.Path(__file__).resolve().parents[1]
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = ROOT / "qa" / "polish"
out.mkdir(parents=True, exist_ok=True)
shots = json.loads((ROOT / "postproduction" / "capcut_handoff" / "shot_timing.json").read_text(encoding="utf-8"))["shots"]
for row in shots:
    if args and row["shot"] not in args:
        continue
    bpy.ops.wm.open_mainfile(filepath=str(ROOT / "scenes" / f"shot_{row['shot']}.blend"))
    sc = bpy.context.scene
    sc.render.resolution_percentage = 50
    sc.frame_set((row["start_frame"] + row["end_frame"]) // 2)
    sc.render.filepath = str(out / f"{row['shot']}.png")
    bpy.ops.render.render(write_still=True)
    print(f"[still] {row['shot']}", flush=True)
