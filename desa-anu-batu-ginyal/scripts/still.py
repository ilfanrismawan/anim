"""Preview beberapa frame per shot: -- <persen> <sample> S01:0,.5,1 S02 ... -> qa/still/Sxx_k.png (posisi = pecahan durasi)."""
import pathlib, sys, bpy
ROOT = pathlib.Path(__file__).resolve().parent.parent
a = sys.argv[sys.argv.index("--") + 1:]
pct, smp = int(a[0]), int(a[1])
(ROOT / "qa/still").mkdir(parents=True, exist_ok=True)
for it in a[2:]:
    sid, _, ks = it.partition(":")
    bpy.ops.wm.open_mainfile(filepath=str(ROOT / "scenes" / f"shot_{sid}.blend"))
    sc = bpy.context.scene
    sc.render.resolution_percentage, sc.eevee.taa_render_samples = pct, smp
    sc.render.use_motion_blur = False
    sc.eevee.volumetric_tile_size, sc.eevee.volumetric_samples = "16", 32
    for i, k in enumerate(ks.split(",") if ks else ("0.02", "0.5", "0.97")):
        sc.frame_set(int(sc.frame_start + (sc.frame_end - sc.frame_start) * float(k)))
        sc.render.filepath = str(ROOT / "qa/still" / f"{sid}_{i}.png")
        bpy.ops.render.render(write_still=True)
        print("STILL", sid, i, sc.frame_current)
