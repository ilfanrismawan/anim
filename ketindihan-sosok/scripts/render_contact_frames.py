"""QA only (not the final render): 5 stills per shot at 0/25/50/75/100% of the shot, 25% resolution, low samples.
Output: previews/shots/SXX_{0..4}.png  (sheet via ffmpeg, see scripts/contact_sheet.sh)
Usage: blender -b --factory-startup --python scripts/render_contact_frames.py -- S01 [S02 ...]"""
import pathlib
import sys

import bpy

PROJECT = pathlib.Path(__file__).resolve().parents[1]
OUT = PROJECT / "previews" / "shots"
OUT.mkdir(parents=True, exist_ok=True)

ids = sys.argv[sys.argv.index("--") + 1:]
for sid in ids:
    bpy.ops.wm.open_mainfile(filepath=str(PROJECT / "scenes" / f"shot_{sid}.blend"))
    sc = bpy.context.scene
    sc.render.resolution_percentage = 25
    try:
        sc.eevee.taa_render_samples = 16
    except AttributeError:
        pass
    n = sc.frame_end
    for i, p in enumerate((0, 0.25, 0.5, 0.75, 1.0)):
        sc.frame_set(max(1, round(1 + p * (n - 1))))
        sc.render.filepath = str(OUT / f"{sid}_{i}.png")
        bpy.ops.render.render(write_still=True)
    print("CONTACT", sid)
