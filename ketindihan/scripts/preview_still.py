"""Render QA stills of an asset file with temporary preview cameras (not saved back to the asset).
Usage: blender -b ASSET.blend --python preview_still.py -- OUT_PREFIX JSON_VIEWS
JSON_VIEWS = [{"name":..,"loc":[x,y,z],"target":[x,y,z],"lens":24,"props":{"SET_Root.moon":1.0},"frame":1}]"""
import sys, json, pathlib
import bpy
from mathutils import Vector
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import kt_look

argv = sys.argv[sys.argv.index("--") + 1:]
out_prefix, views = argv[0], json.loads(pathlib.Path(argv[1]).read_text(encoding="utf-8"))
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.render.resolution_percentage = 100
sc.eevee.taa_render_samples = 16
kt_look.apply_look(sc, "night")
sc.render.image_settings.file_format = "PNG"

cd = bpy.data.cameras.new("QA_Cam")
cam = bpy.data.objects.new("QA_Cam", cd)
sc.collection.objects.link(cam)
sc.camera = cam
for v in views:
    for k, val in v.get("props", {}).items():
        obj, key = k.split(".", 1)
        o = bpy.data.objects[obj]
        if key in o.keys():
            o[key] = val
        else:
            setattr(o, key, val)
    kt_look.apply_look(sc, v.get("mood", "night"))
    sc.frame_set(v.get("frame", 1))
    cam.location = Vector(v["loc"])
    d = Vector(v["target"]) - cam.location
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    cd.lens = v.get("lens", 24)
    cd.clip_start = v.get("clip_start", 0.01)
    bpy.context.view_layer.update()
    sc.render.filepath = f"{out_prefix}_{v['name']}.png"
    bpy.ops.render.render(write_still=True)
    print("WROTE", sc.render.filepath)
