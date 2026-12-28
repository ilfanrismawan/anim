"""Animatic kasar live-uji-nyali (BUKAN render final): tiap 6 frame = 10 fps, resolusi 20%, Eevee 4 sampel.

Pakai: blender -b --factory-startup --python scripts/render_animatic.py -- OUTDIR [S01 S02 ...]
Gabung dengan VO:
  ffmpeg -framerate 10 -i OUTDIR/a_%05d.png -i postproduction/capcut_handoff/voice_over_final.wav -c:v libx264 -c:a aac -crf 20 -pix_fmt yuv420p -shortest animatic.mp4
(dari begadang-subuh/scripts/render_animatic.py)
"""
import json
import pathlib
import sys

import bpy

ROOT = pathlib.Path(__file__).resolve().parents[1]
STEP = 6
args = sys.argv[sys.argv.index("--") + 1:]
out = pathlib.Path(args[0]) if pathlib.Path(args[0]).is_absolute() else (ROOT / args[0])
out.mkdir(parents=True, exist_ok=True)
shots = json.loads((ROOT / "postproduction" / "capcut_handoff" / "shot_timing.json").read_text(encoding="utf-8"))["shots"]
for row in shots:
    if args[1:] and row["shot"] not in args[1:]:
        continue
    bpy.ops.wm.open_mainfile(filepath=str(ROOT / "scenes" / f"shot_{row['shot']}.blend"))
    sc = bpy.context.scene
    sc.render.resolution_percentage = 20
    sc.render.use_motion_blur = False
    sc.render.engine = "BLENDER_EEVEE"          # Eevee murah: warna, layar HP, dan visibilitas kamera sama dengan render final
    sc.eevee.taa_render_samples = 4
    sc.frame_start = row["start_frame"] + (-(row["start_frame"] - 1)) % STEP
    sc.frame_step = STEP
    sc.render.filepath = str(out / "f_")
    bpy.ops.render.render(animation=True)
    for f in range(sc.frame_start, row["end_frame"] + 1, STEP):
        src = out / f"f_{f:04d}.png"
        if src.exists():
            src.replace(out / f"a_{(f - 1) // STEP:05d}.png")
    print(f"[animatic] {row['shot']}", flush=True)
