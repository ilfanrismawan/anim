"""Satu gambar 1080x1920 kualitas penuh per shot. blender -b --factory-startup -P scripts/render_uji.py -- S17:20 S22:118 [akhiran]"""
import bpy, sys, pathlib, time
Q = pathlib.Path(__file__).resolve().parents[1]; A = sys.argv[sys.argv.index("--") + 1:]; akhir = "".join("_" + a for a in A if ":" not in a)
for a in (a for a in A if ":" in a):
    s, f = a.split(":"); t = time.time(); bpy.ops.wm.open_mainfile(filepath=str(Q / f"scenes/shot_{s}.blend")); sc = bpy.context.scene; e = sc.eevee; r = sc.render
    print("@@ SETELAN", s, r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps, "sampel", e.taa_render_samples, "raytracing", e.use_raytracing, "bayangan", e.shadow_ray_count, e.shadow_step_count, "clamp", e.clamp_surface_direct, e.clamp_surface_indirect, flush=True)
    sc.frame_set(int(f)); r.filepath = str(Q / f"renders/uji/{s}{akhir}.png"); bpy.ops.render.render(write_still=True); print("@@", s, f, f"{time.time()-t:.0f} dtk", flush=True)
