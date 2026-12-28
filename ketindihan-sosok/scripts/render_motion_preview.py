"""Motion test (PREVIEW ONLY, not the final render): every 3rd frame (20 fps), 25% res, 4 samples.
Settings are changed in memory only; the scene files keep their final settings.
Output: previews/motion/<ID>/m####.png  -> scripts/motion_preview.sh builds MP4s + one VO-synced review MP4.
Usage: blender -b --factory-startup --python scripts/render_motion_preview.py -- [S01 S02 ...]  (none = all)"""
import json
import pathlib
import sys

import bpy

PROJECT = pathlib.Path(__file__).resolve().parents[1]
PLAN = json.loads((PROJECT / "shot_plan.json").read_text(encoding="utf-8"))
ids = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ids = ids or [s["id"] for s in PLAN["shots"]]
STEP = 3
for sid in ids:
    bpy.ops.wm.open_mainfile(filepath=str(PROJECT / "scenes" / f"shot_{sid}.blend"))
    sc = bpy.context.scene
    sc.render.resolution_percentage = 25
    sc.eevee.taa_render_samples = 4
    out = PROJECT / "previews" / "motion" / sid
    out.mkdir(parents=True, exist_ok=True)
    for k, f in enumerate(range(sc.frame_start, sc.frame_end + 1, STEP)):
        p = out / f"m{k:04d}.png"
        if p.exists():
            continue
        sc.frame_set(f)
        sc.render.filepath = str(p)
        bpy.ops.render.render(write_still=True)
    print("MOTION", sid, flush=True)
