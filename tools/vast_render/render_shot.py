"""Render ONE shot scene to a PNG sequence (Eevee, settings already stored in the .blend).
Resumable: frames that already exist are skipped (use_overwrite=False + placeholders).

Usage (inside the cloud box):
  blender -b scenes/shot_SHOT_01.blend --python render_shot.py -- /abs/out/SHOT_01 [--samples N] [--scale 100]
Never assembles shots: one .blend in -> one PNG folder out.
"""
import sys, pathlib, time
import bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if not argv:
    raise SystemExit("usage: ... -- <out_dir> [--samples N] [--scale PCT]")
out = pathlib.Path(argv[0]).resolve()
out.mkdir(parents=True, exist_ok=True)
opt = {argv[i]: argv[i + 1] for i in range(1, len(argv) - 1, 2)}

sc = bpy.context.scene
assert sc.render.engine.startswith("BLENDER_EEVEE"), f"engine is {sc.render.engine}, expected Eevee"
sc.render.fps, sc.render.fps_base = 60, 1.0
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.resolution_percentage = int(opt.get("--scale", 100))
sc.eevee.shadow_pool_size = opt.get("--shadow-pool", "1024")     # MB; 512 overflows ("Shadow buffer full") on dense sets and drops shadows
if "--samples" in opt:           # default: keep the samples each project stored in its .blend
    sc.eevee.taa_render_samples = int(opt["--samples"])
missing = [i.filepath for i in bpy.data.images if i.source == "FILE" and i.filepath and not i.packed_file]
assert not missing, f"unpacked external images (pack them with make_bundle.sh): {missing}"
print("SETTINGS", sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage, "% samples", sc.eevee.taa_render_samples)
if "--frames" in opt:            # test only, e.g. --frames 1-3
    a, b = (int(x) for x in opt["--frames"].split("-"))
    sc.frame_start, sc.frame_end = a, b
r = sc.render
r.image_settings.file_format = "PNG"
r.image_settings.color_mode = "RGB"
r.image_settings.color_depth = "8"
r.image_settings.compression = 15
r.use_overwrite = False          # resume after a crash / preempted instance
r.use_placeholder = True         # lets several processes share one shot safely
r.use_file_extension = True
r.filepath = str(out / "f####")

n = sc.frame_end - sc.frame_start + 1
(out / ".expected_frames").write_text(f"{sc.frame_start} {sc.frame_end} {n}\n")
t0 = time.time()
bpy.ops.render.render(animation=True)
try:
    import gpu
    print("GPU_RENDERER", gpu.platform.renderer_get(), "|", gpu.platform.backend_type_get())
except Exception as e:      # printed after rendering, when the GPU context exists
    print("GPU_RENDERER unknown", e)

print(f"SHOT_DONE {out.name} frames={n} seconds={time.time() - t0:.1f}")
