"""Pratinjau satu shot penuh 360x640, 20 fps (tiap frame ke-3 dari 60 fps): blender -b --factory-startup -P scripts/pratinjau.py -- S01
Hasil qa/pratinjau/frame/Sxx/f_0001.jpg dst. (nomor = frame scene); gambar yang sudah ada dilewati, jadi bisa dihentikan dan dilanjutkan."""
import pathlib, sys
import bpy
Q = pathlib.Path(__file__).resolve().parents[1]; s = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.open_mainfile(filepath=str(Q / f"scenes/shot_{s}.blend")); sc = bpy.context.scene; r = sc.render; T = Q / f"qa/pratinjau/frame/{s}"; T.mkdir(parents=True, exist_ok=True)
assert r.fps == 60; r.resolution_x, r.resolution_y, r.resolution_percentage = 360, 640, 100; sc.eevee.taa_render_samples = 8; r.use_persistent_data = True; r.use_file_extension = False; r.image_settings.file_format = "JPEG"; r.image_settings.quality = 90; n = 0
for f in range(1, sc.frame_end + 1, 3):
    p = T / f"f_{f:04}.jpg"
    if p.exists(): continue
    sc.frame_set(f); r.filepath = str(p.with_suffix(".tmp")); bpy.ops.render.render(write_still=True); p.with_suffix(".tmp").replace(p); n += 1
print("@@ pratinjau", s, n, "gambar baru")
