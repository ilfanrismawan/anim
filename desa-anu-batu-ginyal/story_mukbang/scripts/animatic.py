"""-- <awal> <akhir> : frame tiap 5, 18% -> ../qa/anim/f####.png"""
import bpy, sys, pathlib
D = pathlib.Path(__file__).resolve().parent.parent
a, z = map(int, sys.argv[-2:])
bpy.ops.wm.open_mainfile(filepath=str(D / "scenes/mukbang.blend"))
sc = bpy.context.scene
sc.render.resolution_percentage, sc.eevee.taa_render_samples, sc.render.use_motion_blur = 18, 3, False
for f in range(a, z, 5):
    sc.frame_set(f); sc.render.filepath = str(D / f"qa/anim/f{f // 5:04d}.png"); bpy.ops.render.render(write_still=True)
