"""Pekerja render_penuh.py: blender -b shot.blend -P render_satu.py -- <folder PNG> <jumlah frame>. Frame yang sudah ada dilewati."""
import sys
import time
from pathlib import Path
import bpy
d, n = Path(sys.argv[sys.argv.index("--") + 1]), int(sys.argv[sys.argv.index("--") + 2])
s = bpy.context.scene; r = s.render
r.fps, r.fps_base, r.resolution_x, r.resolution_y, r.resolution_percentage = 60, 1., 1080, 1920, 100
SAMPEL = 24                                                  # 64 hampir tidak beda di mata, tapi dua kali lebih lama
s.eevee.taa_render_samples = SAMPEL
r.use_persistent_data, s.eevee.shadow_pool_size = True, "1024"
g = r.image_settings; g.file_format, g.color_mode, g.color_depth, g.compression = "PNG", "RGB", "8", 15
print("SETELAN", r.engine, "sampel", s.eevee.taa_render_samples, "raytracing", s.eevee.use_raytracing, "simplify", r.use_simplify, r.simplify_subdivision, flush=True)
KINI = [0, 0.]


def tahap(nama):
    """Kabar untuk panel render_penuh.py: nomor frame, waktu mulai, tahap."""
    try: (d / "_tahap.txt").write_text(f"{KINI[0]} {KINI[1]} {nama}")
    except OSError: pass


def kabar(x, *_):
    if "samples" in str(x): a = str(x).split(); tahap("simpan" if a[1] == a[3] else "gambar")


bpy.app.handlers.render_stats.append(kabar)
for f in range(1, n + 1):
    o = d / f"f{f:04d}.png"
    if o.exists(): continue
    KINI[:] = [f, time.time()]; tahap("siap"); s.frame_set(f); t = d / f"_tulis_{f:04d}.png"; r.filepath = str(t); bpy.ops.render.render(write_still=True); t.replace(o)      # ganti nama = tidak pernah ada frame setengah jadi
