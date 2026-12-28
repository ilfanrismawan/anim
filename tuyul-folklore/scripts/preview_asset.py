"""Low-res Eevee look-dev previews of one asset file (non-destructive: never saves the .blend).
blender -b ASSET.blend --python preview_asset.py -- OUT_PREFIX "az,el;az,el" [lens] [focus_obj]"""
import math
import pathlib
import sys
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
out = pathlib.Path(argv[0]).resolve()
out.parent.mkdir(parents=True, exist_ok=True)
views = [tuple(float(v) for v in p.split(",")) for p in argv[1].split(";")]
lens = float(argv[2]) if len(argv) > 2 else 50.0
focus = argv[3] if len(argv) > 3 else None

sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 50
sc.eevee.taa_render_samples = 32
sc.view_settings.view_transform = "AgX"
sc.render.image_settings.file_format = "PNG"
if sc.world is None:
    sc.world = bpy.data.worlds.new("LookdevWorld")
w = sc.world
w.use_nodes = True
bg = w.node_tree.nodes.get("Background")
bg.inputs["Color"].default_value = (0.015, 0.018, 0.030, 1)
bg.inputs["Strength"].default_value = 1.0

sc.frame_set(sc.frame_current)
bpy.context.view_layer.update()
objs = [o for o in sc.objects if o.type == "MESH" and not o.hide_render]
if focus:
    objs = [o for o in objs if o.name.startswith(focus)] or objs
pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
lo = Vector([min(p[i] for p in pts) for i in range(3)])
hi = Vector([max(p[i] for p in pts) for i in range(3)])
center = (lo + hi) / 2
radius = max(0.05, (hi - lo).length / 2)
print("BBOX", tuple(round(v, 3) for v in lo), tuple(round(v, 3) for v in hi))

sun_d = bpy.data.lights.new("LD_Sun", "SUN")
sun_d.energy = 4.0
sun_d.angle = math.radians(1.0)
sun = bpy.data.objects.new("LD_Sun", sun_d)
sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(-35))

fill_d = bpy.data.lights.new("LD_Fill", "SUN")
fill_d.energy = 0.8
fill_d.color = (0.65, 0.78, 1.0)
fill = bpy.data.objects.new("LD_Fill", fill_d)
sc.collection.objects.link(fill)
fill.rotation_euler = (math.radians(-60), 0, math.radians(150))

cd = bpy.data.cameras.new("LD_Cam")
cd.lens = lens
cd.sensor_fit = "HORIZONTAL"
cd.clip_start = max(radius / 2000, 0.001)
cd.clip_end = radius * 50
cam = bpy.data.objects.new("LD_Cam", cd)
sc.collection.objects.link(cam)
sc.camera = cam
hfov = 2 * math.atan(cd.sensor_width / 2 / lens)
dist = radius / math.sin(hfov / 2) * 1.15
for i, (az, el) in enumerate(views):
    a, e = math.radians(az), math.radians(el)
    cam.location = center + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * dist
    cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = f"{out}_v{i + 1}.png"
    bpy.ops.render.render(write_still=True)
    print("WROTE", sc.render.filepath)
