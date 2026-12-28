"""Preview gerak (bukan final): scenes/anim/Sxx_anim.blend -> renders/anim_preview/Sxx/fNNNN.png, tiap STEP frame, resolusi kecil.

blender -b --factory-startup -P scripts/render_preview.py -- [STEP] [PCT] [S01 ...]
Lalu: python scripts/make_preview.py  (gabung + VO -> renders/anim_preview.mp4)"""
import sys
from pathlib import Path
import bpy

P = Path(__file__).resolve().parents[1]
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
nums = [int(x) for x in a if x.isdigit()]
STEP, PCT = (nums + [3, 20])[:2]
SEL = [x for x in a if x.startswith("S")] or [f"S{i:02d}" for i in range(1, 18)]
for sid in SEL:
    bpy.ops.wm.open_mainfile(filepath=str(P / "scenes/anim" / f"{sid}_anim.blend"))
    S = bpy.context.scene
    S.render.resolution_percentage = PCT
    S.eevee.taa_render_samples = 4
    S.render.use_motion_blur = False
    S.frame_step = STEP
    S.render.image_settings.file_format = "JPEG"
    S.render.image_settings.quality = 85
    S.render.filepath = str(P / "renders/anim_preview" / sid / "f####")
    bpy.ops.render.render(animation=True)
    print("PREVIEW", sid, flush=True)
