"""Fast low-res motion check of the shot scenes (NOT the final render): every 6th frame = 10 fps, 20% res,
Workbench engine with flat material colours (fast on an integrated GPU; lighting/glow are not shown).

Usage: blender -b --python scripts/render_animatic.py -- OUTDIR [S01 S02 ...]
Frames: OUTDIR/a_00000.png (numbered by VO time). Join with the VO:
  ffmpeg -framerate 10 -i OUTDIR/a_%05d.png -i "voice over begadang.mp3" -c:v libx264 -crf 20 -pix_fmt yuv420p -shortest animatic.mp4
"""
import json
import pathlib
import sys

import bpy

ROOT = pathlib.Path(__file__).resolve().parents[1]
STEP = 6
args = sys.argv[sys.argv.index("--") + 1:]
out = pathlib.Path(args[0])
out.mkdir(parents=True, exist_ok=True)
shots = json.loads((ROOT / "postproduction" / "capcut_handoff" / "shot_timing.json").read_text(encoding="utf-8"))["shots"]
for row in shots:
    if args[1:] and row["shot"] not in args[1:]:
        continue
    bpy.ops.wm.open_mainfile(filepath=str(ROOT / "scenes" / f"shot_{row['shot']}.blend"))
    sc = bpy.context.scene
    sc.render.resolution_percentage = 20
    sc.render.use_motion_blur = False
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light, sh.color_type, sh.show_shadows, sh.show_cavity = "STUDIO", "TEXTURE", False, False
    sc.view_settings.view_transform = "Standard"
    for m in bpy.data.materials:
        for n in (m.node_tree.nodes if m.node_tree else []):
            nm = {"BSDF_PRINCIPLED": "Base Color", "EMISSION": "Color"}.get(n.type)
            if nm:
                m.diffuse_color = n.inputs[nm].default_value[:]
            if n.type == "TEX_IMAGE":
                m.node_tree.nodes.active = n
    sc.frame_start = row["start_frame"] + (-(row["start_frame"] - 1)) % STEP
    sc.frame_step = STEP
    sc.render.use_persistent_data = True
    sc.render.filepath = str(out / "f_")
    bpy.ops.render.render(animation=True)          # one depsgraph for the whole shot: much faster than frame by frame
    for f in range(sc.frame_start, row["end_frame"] + 1, STEP):
        (out / f"f_{f:04d}.png").replace(out / f"a_{(f - 1) // STEP:05d}.png")
    print(f"[animatic] {row['shot']}", flush=True)
