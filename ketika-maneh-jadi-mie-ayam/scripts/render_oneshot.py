"""Pratinjau one-shot: blender -b scenes/ONESHOT.blend -P scripts/render_oneshot.py -- AWAL AKHIR LANGKAH [persen] [sampel]

Keluaran renders/oneshot_preview/f####.png (nomor = frame asli)."""
import sys
import time
from pathlib import Path
import bpy

a = sys.argv[sys.argv.index("--") + 1:]
S = bpy.context.scene
S.frame_start, S.frame_end, S.frame_step = int(a[0]), int(a[1]), int(a[2])
S.render.resolution_percentage = int(a[3]) if len(a) > 3 else 30
S.eevee.taa_render_samples = int(a[4]) if len(a) > 4 else 6
D = Path(__file__).resolve().parents[1] / "renders/oneshot_preview"
D.mkdir(parents=True, exist_ok=True)
S.render.filepath = str(D / "f")
t = time.time()
bpy.ops.render.render(animation=True)
n = len(range(int(a[0]), int(a[1]) + 1, int(a[2])))
print(f"SELESAI {n} frame, {(time.time() - t) / n:.2f} dtk/frame")
