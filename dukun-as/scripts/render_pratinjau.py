"""blender -b --factory-startup -P scripts/render_pratinjau.py -- diam|klip S01 S02 ...
diam: 3 gambar (awal, tengah, akhir) -> qa/diam. klip: 540x960, tiap 5 frame (12 fps), 8 sampel, tanpa raytracing; frame yang sudah ada dilewati -> qa/pratinjau/<shot>NNNN.jpg."""
import bpy, sys, pathlib, time
Q = pathlib.Path(__file__).resolve().parents[1]; m, *S = sys.argv[sys.argv.index("--") + 1:]
for s in S:
    t = time.time(); bpy.ops.wm.open_mainfile(filepath=str(Q / f"scenes/shot_{s}.blend")); sc = bpy.context.scene; r = sc.render; r.resolution_percentage = 100; n = sc.frame_end; sc.eevee.taa_render_samples = 8; sc.eevee.use_raytracing = False
    r.resolution_x, r.resolution_y = 270, 480
    if m == "diam":
        for i, f in enumerate((1, max(1, n // 2), n)): sc.frame_set(f); r.filepath = str(Q / f"qa/diam/{s}_{i}.png"); bpy.ops.render.render(write_still=True)
    else: r.resolution_x, r.resolution_y = 540, 960; r.use_persistent_data = True; sc.eevee.taa_render_samples = 8; sc.frame_step = 5; r.use_overwrite = False; r.image_settings.file_format = "JPEG"; r.image_settings.quality = 90; r.filepath = str(Q / f"qa/pratinjau/{s}"); bpy.ops.render.render(animation=True)
    print("@@", s, n, f"{time.time()-t:.0f} dtk", flush=True)
