"""Render short low-res (540x960, 16 samples, every 12th frame) motion tests for high-risk virtual camera shots.
Usage: blender -b --python-exit-code 1 -P scripts/render_motion_tests.py
"""
import pathlib
import bpy

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "previews" / "motion_tests"
OUT.mkdir(parents=True, exist_ok=True)

for sid in ("SHOT_07", "SHOT_14", "SHOT_16"):
    blend = ROOT / "scenes" / f"shot_{sid}.blend"
    bpy.ops.wm.open_mainfile(filepath=str(blend))
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = 540, 960
    sc.eevee.taa_render_samples = 16
    sc.render.image_settings.file_format = "PNG"
    n = sc.frame_end
    step = max(1, (n - 1) // 7)
    frames = sorted(set(list(range(1, n + 1, step)) + [n]))
    shot_dir = OUT / sid
    shot_dir.mkdir(parents=True, exist_ok=True)
    for idx, f in enumerate(frames, 1):
        sc.frame_set(f)
        bpy.context.view_layer.update()
        sc.render.filepath = str(shot_dir / f"m_{idx:02d}_f{f:04d}.png")
        bpy.ops.render.render(write_still=True)
    print(f"MOTION_TEST {sid}: {len(frames)} frames -> {shot_dir}")
