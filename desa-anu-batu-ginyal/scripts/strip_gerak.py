"""Strip gerakan 8 frame per shot -> qa/gerak/Sxx_k.png: -- S01 S20 ..."""
import pathlib, sys, bpy
R = pathlib.Path(__file__).resolve().parent.parent
(R / "qa/gerak").mkdir(parents=True, exist_ok=True)
for s in sys.argv[sys.argv.index("--") + 1:]:
    bpy.ops.wm.open_mainfile(filepath=str(R / "scenes" / f"shot_{s}.blend"))
    sc = bpy.context.scene
    sc.render.resolution_percentage, sc.eevee.taa_render_samples = 15, 4
    sc.render.use_motion_blur = False
    sc.eevee.volumetric_tile_size, sc.eevee.volumetric_samples = "16", 16
    for i in range(8):
        sc.frame_set(int(sc.frame_start + (sc.frame_end - sc.frame_start) * i / 7))
        sc.render.filepath = str(R / "qa/gerak" / f"{s}_{i}.png")
        bpy.ops.render.render(write_still=True)
