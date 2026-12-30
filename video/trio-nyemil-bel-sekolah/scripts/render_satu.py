"""Pekerja render_penuh.py: blender -b shot.blend -P render_satu.py -- <folder PNG> <jumlah frame>. Frame yang sudah ada dilewati."""
import sys
from pathlib import Path
import bpy
d, n = Path(sys.argv[sys.argv.index("--") + 1]), int(sys.argv[sys.argv.index("--") + 2])
s = bpy.context.scene; r = s.render
r.fps, r.fps_base, r.resolution_x, r.resolution_y, r.resolution_percentage = 60, 1., 1080, 1920, 100
SAMPEL = 24 if d.name == "S01" else 16                       # S01 sudah separuh jadi dengan 24; 16 hampir tidak beda di mata
s.eevee.taa_render_samples = SAMPEL
r.use_persistent_data, s.eevee.shadow_pool_size = True, "1024"
g = r.image_settings; g.file_format, g.color_mode, g.color_depth, g.compression = "PNG", "RGB", "8", 15
print("SETELAN", r.engine, "sampel", s.eevee.taa_render_samples, "raytracing", s.eevee.use_raytracing, "simplify", r.use_simplify, r.simplify_subdivision, flush=True)
sys.path.insert(0, str(Path(__file__).resolve().parent))
from kunci_bentuk import kunci
kunci(s)                                                     # tanpa ini tiap frame membuang ±8 detik
for f in range(1, n + 1):
    o = d / f"f{f:04d}.png"
    if o.exists(): continue
    s.frame_set(f); t = d / f"_tulis_{f:04d}.png"; r.filepath = str(t); bpy.ops.render.render(write_still=True); t.replace(o)      # ganti nama = tidak pernah ada frame setengah jadi
