"""Render start / middle / end preview frames (270x480, 16 Eevee samples) for every shot scene.
Usage: blender -b --python-exit-code 1 -P scripts/render_contact_frames.py
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
PLAN = json.loads((ROOT / "shot_plan.json").read_text(encoding="utf-8"))
OUT = ROOT / "previews" / "contact"
OUT.mkdir(parents=True, exist_ok=True)

import bpy

for s in PLAN["shots"]:
    sid = s["id"]
    blend = ROOT / "scenes" / f"shot_{sid}.blend"
    bpy.ops.wm.open_mainfile(filepath=str(blend))
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = 270, 480
    sc.render.resolution_percentage = 100
    sc.eevee.taa_render_samples = 16
    sc.render.image_settings.file_format = "PNG"
    n = sc.frame_end
    samples = [("a", 1), ("b", max(1, (1 + n) // 2)), ("c", n)]
    for tag, f in samples:
        sc.frame_set(f)
        bpy.context.view_layer.update()
        out_p = OUT / f"{sid}_{tag}_f{f:04d}.png"
        sc.render.filepath = str(out_p)
        bpy.ops.render.render(write_still=True)
    print(f"CONTACT {sid}: rendered 3 frames (1, {(1+n)//2}, {n})")
