"""Render the 'eye screen' textures for the inside-the-head shots (S17-S19) from already built shot scenes.

Square 720x720 stills -> scenes/tex/eye_*.png:
  eye_board.png        S05 board mid-wobble (1 malam: benda mati kayak gerak)
  eye_jacket_dark.png  S08B jacket in the dark (reads as someone sitting)
  eye_jacket_lit.png   S16 orbit, lights on (just a hoodie)
Run after build_shot_scenes.py S05 S08B S16:  blender -b --python scripts/prep_eye_tex.py
"""
import pathlib

import bpy

ROOT = pathlib.Path(r"D:\Anim\video\begadang-subuh")
OUT = ROOT / "scenes" / "tex"
OUT.mkdir(parents=True, exist_ok=True)
JOBS = [("S05", 1520, "eye_board.png"), ("S08B", 2700, "eye_jacket_dark.png"), ("S16", 5360, "eye_jacket_lit.png")]

for sid, f, name in JOBS:
    bpy.ops.wm.open_mainfile(filepath=str(ROOT / "scenes" / f"shot_{sid}.blend"))
    sc = bpy.context.scene
    sc.render.resolution_x = sc.render.resolution_y = 720
    sc.render.resolution_percentage = 100
    sc.eevee.taa_render_samples = 24
    sc.frame_set(f)
    sc.render.filepath = str(OUT / name)
    bpy.ops.render.render(write_still=True)
    print("[eye]", name, flush=True)
