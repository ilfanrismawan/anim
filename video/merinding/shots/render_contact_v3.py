"""Contact sheet QC v3: 5 frame (0/25/50/75/100%) @35% / 8 sample, TANPA menyimpan .blend.

Pakai: blender -b shot_SXX.blend --python render_contact_v3.py -- SXX
Hasil frame: previews/tmp/v3_SXX_NN.png ; ffmpeg hstack -> previews/contact_SXX_v3.png
"""
import bpy
import subprocess
import sys
from pathlib import Path

SHOT = sys.argv[sys.argv.index("--") + 1].upper()
PREV = Path(r"D:\Anim\video\merinding\previews")
TMP = PREV / "tmp"
TMP.mkdir(parents=True, exist_ok=True)
for old in TMP.glob(f"v3_{SHOT}_*.png"):
    old.unlink()

sc = bpy.context.scene
sc.render.resolution_percentage = 35
sc.eevee.taa_render_samples = 8
sc.render.image_settings.file_format = "PNG"
fs, fe = sc.frame_start, sc.frame_end
n = fe - fs + 1
frames = [fs, fs + round((n - 1) * 0.25), fs + round((n - 1) * 0.5), fs + round((n - 1) * 0.75), fe]
paths = []
for i, fr in enumerate(frames):
    sc.frame_set(fr)
    out = TMP / f"v3_{SHOT}_{i}.png"
    sc.render.filepath = str(out)
    bpy.ops.render.render(write_still=True)
    paths.append(str(out))

cmd = ["ffmpeg", "-y", "-loglevel", "error"]
for p in paths:
    cmd += ["-i", p]
cmd += ["-filter_complex", "hstack=inputs=5", str(PREV / f"contact_{SHOT}_v3.png")]
subprocess.run(cmd, check=True)
print(f"[QCv3] contact {SHOT} frames {frames}")
# NOTE: no save — override settings stay out of the .blend
