"""Low-res motion test of one shot (every STEP frames over the full handle range). Never saves the .blend.
-- OUT_DIR [pct] [samples] [step]"""
import sys, pathlib, bpy
argv = sys.argv[sys.argv.index("--") + 1:]
out = pathlib.Path(argv[0]).resolve(); out.mkdir(parents=True, exist_ok=True)
pct, smp, step = (int(argv[i]) if len(argv) > i else d for i, d in ((1, 25), (2, 8), (3, 2)))
sc = bpy.context.scene
sc.render.resolution_percentage = pct; sc.eevee.taa_render_samples = smp
for i, f in enumerate(range(sc.frame_start, sc.frame_end + 1, step)):
    sc.frame_set(f)
    sc.render.filepath = str(out / f"m{i:04d}.png")
    bpy.ops.render.render(write_still=True)
print("MOTION_DONE", sc.name, i + 1, "frames")
