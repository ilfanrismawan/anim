"""Low-res motion test of one shot: every STEP-th frame IN..OUT -> PNGs. Never saves the .blend.
blender -b scenes/shots/SHOT_XX.blend --python motion_test.py -- OUT_DIR [percent] [step] [samples]
Encode afterwards per shot (single clip, never concatenated):
ffmpeg -framerate 10 -i OUT_DIR/f%04d.png -c:v libx264 -pix_fmt yuv420p -crf 23 SHOT_XX_motion.mp4"""
import sys, pathlib
import bpy
argv = sys.argv[sys.argv.index("--") + 1:]
out = pathlib.Path(argv[0]).resolve(); out.mkdir(parents=True, exist_ok=True)   # absolute path: Blender resolves relative render paths elsewhere
pct = int(argv[1]) if len(argv) > 1 else 25
step = int(argv[2]) if len(argv) > 2 else 3
spp = int(argv[3]) if len(argv) > 3 else 16
sc = bpy.context.scene
m = {mk.name: mk.frame for mk in sc.timeline_markers}
sc.render.engine = "BLENDER_EEVEE"; sc.render.resolution_percentage = pct; sc.eevee.taa_render_samples = spp
sc.render.image_settings.file_format = "PNG"
i = 0
for fr in range(m["IN"], m["OUT"] + 1, step):
    i += 1
    p = out / f"f{i:04d}.png"
    if p.exists():
        continue
    sc.frame_set(fr); sc.render.filepath = str(p); bpy.ops.render.render(write_still=True)
print("MOTION_DONE", sc["shot_id"], i, "frames", flush=True)
