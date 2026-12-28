"""blender -b --factory-startup -P scripts/render_pratinjau.py -- diam|klip S01 S02 ...
diam: 3 gambar (awal, tengah, akhir) -> qa/diam. klip: 540x960, tiap 5 frame (12 fps), 8 sampel, tanpa raytracing; frame yang sudah ada dilewati -> qa/pratinjau/<shot>NNNN.jpg."""
import bpy, sys, pathlib, time
Q = pathlib.Path(__file__).resolve().parents[1]; m, *S = sys.argv[sys.argv.index("--") + 1:]
for s in S:
    t = time.time(); bpy.ops.wm.open_mainfile(filepath=str(Q / f"scenes/shot_{s}.blend")); sc = bpy.context.scene; r = sc.render; r.resolution_percentage = 100; n = sc.frame_end; sc.eevee.taa_render_samples = 8; sc.eevee.use_raytracing = False
    r.resolution_x, r.resolution_y = 270, 480
    if m == "diam":
        # mode animasi + data persisten: model dimuat sekali (±1 dtk/gambar, bukan ±40)
        r.use_persistent_data = True; h = (n - 1) // 2; sc.frame_step = h; sc.frame_end = 1 + 2 * h; r.filepath = str(Q / f"qa/diam/_{s}_"); bpy.ops.render.render(animation=True)
        for i in range(3): (Q / f"qa/diam/_{s}_{1 + i * h:04d}.png").replace(Q / f"qa/diam/{s}_{i}.png")
    else:
        # khusus pratinjau: blur tipis (f >= 5,6) dimatikan, subdivisi maksimal 1; scene tidak disimpan ulang
        d = sc.camera.data.dof; d.use_dof = d.aperture_fstop < 5.5; r.use_simplify = True; r.simplify_subdivision_render = 1
        r.resolution_x, r.resolution_y = 540, 960; r.use_persistent_data = True; sc.eevee.taa_render_samples = 8; sc.frame_step = 5; r.use_overwrite = False; r.image_settings.file_format = "JPEG"; r.image_settings.quality = 90; r.filepath = str(Q / f"qa/pratinjau/{s}"); bpy.ops.render.render(animation=True)
    print("@@", s, n, f"{time.time()-t:.0f} dtk", flush=True)
