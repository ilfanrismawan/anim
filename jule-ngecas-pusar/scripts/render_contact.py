"""Contact sheet blocking: blender -b scenes/Sxx.blend --python-exit-code 1 -P scripts/render_contact.py [-- 5]
5 frame merata (25% resolusi, 8 sampel) -> previews/contact/Sxx_k.png"""
import sys
from pathlib import Path
import bpy
S = bpy.context.scene
n = int(sys.argv[sys.argv.index("--") + 1]) if "--" in sys.argv and len(sys.argv) > sys.argv.index("--") + 1 else 5
out = Path(bpy.data.filepath).parents[1] / "previews" / "contact"
out.mkdir(parents=True, exist_ok=True)
S.render.resolution_percentage = 25
S.eevee.taa_render_samples = 8
a, b = S.frame_start, S.frame_end
for k in range(n):
    f = round(a + (b - a) * k / (n - 1))
    S.frame_set(f)
    S.render.filepath = str(out / f"{S.name}_{k}.png")
    bpy.ops.render.render(write_still=True)
