"""-- <persen> <sample> <ketukan,ketukan,...> -> ../qa/still_<ketukan>.png"""
import bpy, sys, pathlib, time
D = pathlib.Path(__file__).resolve().parent.parent
a = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.open_mainfile(filepath=str(D / "scenes/mukbang.blend"))
sc = bpy.context.scene
sc.render.resolution_percentage, sc.eevee.taa_render_samples = int(a[0]), int(a[1])
sc.render.use_motion_blur = len(a) > 3
for b in a[2].split(","):
    sc.frame_set(min(900, int(round(float(b) * 60 / 168 * 60)) + 1))
    sc.render.filepath = str(D / f"qa/still_{float(b):05.2f}.png")
    t = time.time(); bpy.ops.render.render(write_still=True)
    print("STILL", b, sc.frame_current, round(time.time() - t, 1), flush=True)
