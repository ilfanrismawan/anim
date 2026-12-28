"""Cek kontinuitas one-shot: blender -b scenes/ONESHOT.blend -P scripts/check_oneshot.py

Tiap objek yang muncul/hilang diuji: 3 frame di sekitarnya dirender, lalu beda gambar saat kejadian dibandingkan dengan beda gerak biasa."""
import bpy
import numpy as np
from pathlib import Path

S = bpy.context.scene
D = Path(__file__).resolve().parents[1] / "renders/oneshot_cek"
D.mkdir(parents=True, exist_ok=True)
kej = {}
for o in bpy.data.objects:
    if o.animation_data and o.animation_data.action:
        for ly in o.animation_data.action.layers:
            for st in ly.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        if fc.data_path == "hide_render":
                            for k in fc.keyframe_points:
                                f = round(k.co.x)
                                if 1 < f <= S.frame_end:
                                    kej.setdefault(f, set()).add(o.name.split("_")[0])
S.render.resolution_percentage = 20
S.eevee.taa_render_samples = 8


def gbr(f):
    S.frame_set(f)
    S.render.filepath = str(D / f"c{f:04d}.png")
    bpy.ops.render.render(write_still=True)
    i = bpy.data.images.load(S.render.filepath)
    a = np.array(i.pixels[:]).reshape(i.size[1], i.size[0], 4)[..., :3]
    bpy.data.images.remove(i)
    h, w = a.shape[0] // 8 * 8, a.shape[1] // 8 * 8          # rata-rata blok 8x8 supaya noise tidak terhitung
    return a[:h, :w].reshape(h // 8, 8, w // 8, 8, 3).mean((1, 3, 4))


for f, n in sorted(kej.items()):
    a, b, c = gbr(f - 2), gbr(f - 1), gbr(f)
    g, k = np.abs(b - a), np.abs(c - b)
    print(f"CEK {f} ({(f - 1) / 60:.2f}) {'PERIKSA' if k.max() > g.max() * 2 + .06 else 'ok'} gerak {g.max():.3f} kejadian {k.max():.3f} {sorted(n)}")
