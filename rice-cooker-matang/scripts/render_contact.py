"""Render composition stills of one shot file (IN, middle, OUT) at low res. Never saves the .blend.
blender -b scenes/shots/SHOT_XX.blend --python render_contact.py -- OUT_DIR [percent] [samples]"""
import sys, pathlib
import bpy
argv = sys.argv[sys.argv.index("--") + 1:]
out = pathlib.Path(argv[0]).resolve(); out.mkdir(parents=True, exist_ok=True)   # absolute path: Blender resolves relative render paths elsewhere
pct = int(argv[1]) if len(argv) > 1 else 35
spp = int(argv[2]) if len(argv) > 2 else 32
sc = bpy.context.scene
sid = sc["shot_id"]
m = {mk.name: mk.frame for mk in sc.timeline_markers}
IN, OUT = m["IN"], m["OUT"]
sc.render.engine = "BLENDER_EEVEE"; sc.render.resolution_percentage = pct; sc.eevee.taa_render_samples = spp
sc.render.image_settings.file_format = "PNG"
for tag, fr in (("a", IN), ("b", round(IN + 0.6 * (OUT - IN))), ("c", OUT)):
    sc.frame_set(fr)
    sc.render.filepath = str(out / f"{sid}_{tag}.png")
    bpy.ops.render.render(write_still=True)
    print("WROTE", sid, tag, fr, flush=True)
