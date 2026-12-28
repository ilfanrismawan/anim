"""Quick still preview of an asset .blend (does NOT save the .blend).
blender -b assets/X.blend -P scripts/preview_asset.py -- --out previews/assets/x.png [--yaw 30] [--pitch 12] [--sky dusk|neutral] [--res 0.5]
Auto-frames the bounding box of all visible meshes with a 50 mm camera.
"""
import math
import sys

import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(k, d):
    return type(d)(args[args.index(k) + 1]) if k in args else d
import os
out = os.path.abspath(arg("--out", "preview.png")); yaw = arg("--yaw", 30.0); pitch = arg("--pitch", 10.0)
sky = arg("--sky", "dusk"); res = arg("--res", 0.5)

sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.resolution_percentage = int(res * 100)
sc.eevee.taa_render_samples = 16
sc.view_settings.view_transform = "AgX"
bpy.context.view_layer.update()
pts = []
for o in sc.objects:
    if o.type == "MESH" and not o.hide_render:
        pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
ctr = (lo + hi) / 2; size = (hi - lo).length
cam_d = bpy.data.cameras.new("PREV_Cam"); cam_d.lens = 50
cam = bpy.data.objects.new("PREV_Cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
dist = size * 1.9
y, p = math.radians(yaw), math.radians(pitch)
cam.location = ctr + Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))) * dist
cam.rotation_euler = (ctr - cam.location).to_track_quat("-Z", "Y").to_euler()
if not any(o.type == "LIGHT" and o.data.type == "SUN" for o in sc.objects):
    s = bpy.data.objects.new("PREV_Sun", bpy.data.lights.new("PREV_Sun", "SUN")); sc.collection.objects.link(s)
    s.data.energy = 2.5 if sky == "neutral" else 3.0
    s.data.color = (1, 0.85, 0.7) if sky == "neutral" else (1.0, 0.55, 0.3)
    s.rotation_euler = (math.radians(70), 0, math.radians(yaw + 140))
if sc.world is None or "--forceworld" in args:
    w = bpy.data.worlds.new("PREV_World"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.55, 0.58, 0.62, 1) if sky == "neutral" else (0.32, 0.22, 0.35, 1)
    bg.inputs[1].default_value = 0.8
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print("PREVIEW", out)
