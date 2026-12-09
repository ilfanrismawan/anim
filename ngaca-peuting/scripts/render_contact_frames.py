"""Contact-sheet gate: render 5 frames (0/25/50/75/100 %) of a shot scene at preview quality (Eevee, no overlays).
Usage: blender -b scenes/shot_<ID>.blend --python scripts/render_contact_frames.py -- OUT_DIR"""
import sys, os, json, pathlib
import bpy

ROOT = pathlib.Path(__file__).resolve().parents[1]
CFG = json.loads((ROOT / "render_config.json").read_text(encoding="utf-8"))
out = pathlib.Path(sys.argv[sys.argv.index("--") + 1]); out.mkdir(parents=True, exist_ok=True)
sc = bpy.context.scene
sid = sc.get("shot_id", "SXX")
sc.eevee.taa_render_samples = CFG["samples_contact"]
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.resolution_percentage = CFG["contact_scale_pct"]
sc.render.image_settings.file_format = "PNG"
n = sc.frame_end
for pct in (0, 25, 50, 75, 100):
    fr = 1 + round((n - 1) * pct / 100)
    sc.frame_set(fr)
    final = out / f"{sid}_p{pct:03d}.png"
    tmp = out / f"{sid}_p{pct:03d}_tmp.png"
    sc.render.filepath = str(tmp)
    bpy.ops.render.render(write_still=True)
    try:
        os.replace(tmp, final)
    except OSError:
        os.replace(tmp, out / f"{sid}_p{pct:03d}_new.png")
    print("WROTE", final, "frame", fr)
