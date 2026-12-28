"""Render first / middle / last frame of a shot scene for the contact sheet (Eevee preview quality, no overlays).
Usage: blender -b scenes/shot_SXX.blend --python scripts/render_contact_frames.py -- OUT_DIR"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
import kt_look

out = pathlib.Path(sys.argv[sys.argv.index("--") + 1]); out.mkdir(parents=True, exist_ok=True)
sc = bpy.context.scene
sid = sc.get("shot_id", "SXX")
mood = "studio" if sid in ("S09",) else "macro" if sid == "S12" else "morning" if sid == "S13" else "night"
kt_look.apply_look(sc, mood, quality="preview")
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 50
sc.render.image_settings.file_format = "PNG"
n = sc.frame_end
for tag, f in (("a", 1), ("b", (1 + n) // 2), ("c", n)):
    sc.frame_set(f)
    sc.render.filepath = str(out / f"{sid}_{tag}_f{f:03d}.png")
    bpy.ops.render.render(write_still=True)
    print("WROTE", sc.render.filepath)
