"""Render preview still(s) of a shot file without saving it. -- OUT_DIR [pct] [samples] [frame|mid]"""
import sys, pathlib, bpy
argv = sys.argv[sys.argv.index("--") + 1:]
out = pathlib.Path(argv[0]).resolve(); out.mkdir(parents=True, exist_ok=True)
pct = int(argv[1]) if len(argv) > 1 else 50
smp = int(argv[2]) if len(argv) > 2 else 16
sc = bpy.context.scene
m = {mk.name: mk.frame for mk in sc.timeline_markers}
fr = argv[3] if len(argv) > 3 else "mid"
frames = {"mid": [(m["IN"] + m["OUT"]) // 2], "inout": [m["IN"], m["OUT"]]}.get(fr) or [int(fr)]
sc.render.resolution_percentage = pct; sc.eevee.taa_render_samples = smp
for f in frames:
    sc.frame_set(f)
    sc.render.filepath = str(out / f"{sc.name}_f{f:04d}.png")
    bpy.ops.render.render(write_still=True)
    print("STILL", sc.render.filepath)
