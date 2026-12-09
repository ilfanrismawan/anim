"""Final Eevee render of ONE shot with the project preset (60 fps via time remap), resumable (skips existing PNGs).
blender -b scenes/shots/SHOT_XX.blend --python scripts/final_render.py -- [--still FRAME60] [--range A B]
Never saves the .blend. Output: renders/final/SHOT_XX/f####.png (60 fps frame numbers)."""
import json, pathlib, sys, time
import bpy
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import render_preset

PROJ = pathlib.Path(__file__).resolve().parents[1]
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
sc = bpy.context.scene
info = render_preset.apply(sc)
assert sc.render.engine == "BLENDER_EEVEE", sc.render.engine
assert not [o for o in sc.objects if o.type == "FONT" and not o.hide_render], "text objects must not render"
sc.render.use_stamp = False
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGB"
sc.render.image_settings.color_depth = "8"
out = PROJ / "renders" / "final" / sc.get("shot_id", sc.name)
out.mkdir(parents=True, exist_ok=True)
(out / "render_info.json").write_text(json.dumps({**info, "shot": sc.name, "source": bpy.data.filepath,
    "samples": sc.eevee.taa_render_samples, "blender": bpy.app.version_string}, indent=1), encoding="utf-8")

if "--still" in argv:
    f = int(argv[argv.index("--still") + 1])
    sc.frame_set(f)
    sc.render.filepath = str(PROJ / "renders" / "final_stills" / f"{sc.get('shot_id', sc.name)}_f{f:04d}.png")
    t = time.time(); bpy.ops.render.render(write_still=True)
    print(f"STILL {sc.render.filepath} {time.time() - t:.1f}s")
else:
    a, b = info["range_60"]
    if "--range" in argv:
        i = argv.index("--range"); a, b = int(argv[i + 1]), int(argv[i + 2])
    t0 = time.time(); done = 0
    for f in range(a, b + 1):
        p = out / f"f{f:04d}.png"
        if p.exists() and p.stat().st_size > 0:
            continue
        sc.frame_set(f)
        sc.render.filepath = str(p)
        t = time.time(); bpy.ops.render.render(write_still=True); done += 1
        print(f"FRAME {f} {time.time() - t:.1f}s", flush=True)
    print(f"RENDER_DONE {sc.name} frames {a}-{b} rendered_now {done} total {time.time() - t0:.0f}s")
