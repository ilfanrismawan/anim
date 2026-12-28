"""Render preview stills of an asset .blend from its PREVIEW_CAM_* cameras.

blender -b assets/X.blend --python scripts/render_preview.py -- OUT_DIR [prop=value ...] [cams=A,B] [tag=suffix]
prop=value sets custom properties on the first object whose name ends with _Root and owns that property.
"""
import sys
from pathlib import Path
import bpy

args = sys.argv[sys.argv.index("--") + 1:]
out = Path(args[0]).resolve(); out.mkdir(parents=True, exist_ok=True)
cams, tag = None, ""
for a in args[1:]:
    k, v = a.split("=", 1)
    if k == "cams":
        cams = v.split(",")
    elif k == "tag":
        tag = "_" + v
    else:
        for ob in bpy.data.objects:
            if k in ob.keys():
                ob[k] = float(v)
                ob.update_tag()
sc = bpy.context.scene
for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try:
        sc.render.engine = eng; break
    except Exception:
        pass
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 540, 960, 100
try:
    sc.eevee.taa_render_samples = 16
except Exception:
    pass
sc.frame_set(sc.frame_current)
bpy.context.view_layer.update()
stem = Path(bpy.data.filepath).stem
for cam in [o for o in bpy.data.objects if o.type == "CAMERA" and o.name.startswith("PREVIEW_CAM_")]:
    if cams and cam.name.replace("PREVIEW_CAM_", "") not in cams:
        continue
    sc.camera = cam
    sc.render.filepath = str(out / f"{stem}__{cam.name.replace('PREVIEW_CAM_', '')}{tag}.png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", sc.render.filepath)
