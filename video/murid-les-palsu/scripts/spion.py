"""Isi kaca spion S05: penumpang mengangkat koper ke bagasi, 186 gambar 620x180 -> scenes/spion/s_0001.png ... ; blender -b --factory-startup -P scripts/spion.py -- [awal akhir]"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from shot_dasar import *  # noqa: F401,F403
t0, t1 = mulai("S05", "dalam_taksi"); sembunyi("Jok", "Spion", "Atap", "Bangku_Sandar", "RakBelakang", "Rangka"); aset("CHR_Pelaku", "PROP_koper"); [fx(x, False) for x in ("tetes", "genangan", "basah")]; letak("PELAKU", (-.10, 3.12, 0), 0, "idle", Spine=(14, 0, 0), Head=(8, 0, 0)); q = "PROP_koper"
for t, y, z, r in ((t0, 2.80, .46, 0), (t0 + .4, 2.80, .48, 3), (t0 + 1.5, 2.74, .70, -6), (t0 + 2.1, 2.66, .74, -3), (t1, 2.52, .70, 8)): k(q, t, loc=(-.10, y, z), rot=(r, 0, 0))
for t, s in ((t0, 26), (t0 + 1.5, 8), (t1, 14)): k("PELAKU_Spine", t, rot=(s, 0, 0))
for s, x in (("L", .235), ("R", -.235)): ikut("PELAKU", s, q, (x, .03, .44), t0, t1)
t, i = t0, 0
while t < t1 + .1: k("Koper_Gantungan_Pivot", t, rot=(0, 12 * math.sin(i * 1.4), 0)); t += .2; i += 1
lampu("Rim", "SPOT", (1.7, 4.2, 2.3), (-.1, 3, 1.2), 260, MALAM, .3, 60); lampu("Rim2", "SPOT", (-1.8, 4.0, 2.2), (-.1, 3, 1.2), 160, MALAM, .3, 60); lampu("Pink", "SPOT", (.5, .6, 1.8), (-.04, 2.6, 1.25), 34, (1, .94, .9), .2, 24)
d = D.cameras.new("Q"); o = D.objects.new("Q", d); kol().objects.link(o); d.lens = 62; o.location = (0, -.25, 1.62); o.rotation_euler = (V3((-.06, 3.0, 1.22)) - o.location).to_track_quat("-Z", "Y").to_euler(); s = bpy.context.scene; s.camera = o; r = s.render; r.engine = "BLENDER_EEVEE"; s.eevee.taa_render_samples = 16; r.resolution_x, r.resolution_y = 620, 180; r.use_persistent_data = True; r.image_settings.file_format = "PNG"
import numpy as np
A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; a, b = (int(A[0]), int(A[1])) if len(A) > 1 else (1, KINI["n"]); T = PJ / "scenes/spion"; T.mkdir(parents=True, exist_ok=True)
for f in range(a, b + 1):
    p = T / f"s_{f:04}.png"
    if p.exists(): continue
    s.frame_set(f); r.filepath = str(p); bpy.ops.render.render(write_still=True); im = D.images.load(str(p)); w, h = im.size; z = np.array(im.pixels[:]).reshape(h, w, 4)[:, ::-1]; im.pixels[:] = z.ravel(); im.save(); D.images.remove(im)
print("@@ spion", a, b)
