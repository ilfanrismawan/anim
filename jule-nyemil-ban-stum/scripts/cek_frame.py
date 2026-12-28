"""Render beberapa frame cepat untuk cek: blender -b --factory-startup -P scripts/cek_frame.py -- OUTDIR PCT SAMPLES S01 t1,t2,..  [S02 t..]
Waktu dalam detik global. Hasil OUTDIR/<seg>_<t>.png"""
import pathlib, sys
import bpy
ROOT = pathlib.Path(__file__).resolve().parents[1]
a = sys.argv[sys.argv.index("--") + 1:]
out, pct, smp = (ROOT / a[0]), int(a[1]), int(a[2])
out.mkdir(parents=True, exist_ok=True)
for seg, ts in zip(a[3::2], a[4::2]):
    bpy.ops.wm.open_mainfile(filepath=str(ROOT / "scenes" / f"{seg}.blend"))
    sc = bpy.context.scene
    sc.render.resolution_percentage, sc.eevee.taa_render_samples = pct, smp
    sc.render.use_simplify, sc.render.simplify_subdivision_render = True, 0
    for t in ts.split(","):
        f = max(sc.frame_start, min(sc.frame_end, int(round(float(t) * 60)) + 1))
        sc.frame_set(f)
        sc.render.filepath = str(out / f"{seg}_{float(t):06.2f}.png")
        bpy.ops.render.render(write_still=True)
