"""Explicit-camera Eevee previews (non-destructive). Usage:
blender -b FILE.blend --python preview_shotcam.py -- OUT_PREFIX "x,y,z>tx,ty,tz@lens;..." [hide_coll,hide_coll]"""
import sys, pathlib, math
import bpy
from mathutils import Vector
argv = sys.argv[sys.argv.index("--") + 1:]
out = pathlib.Path(argv[0]).resolve(); out.parent.mkdir(parents=True, exist_ok=True)
hide = argv[2].split(",") if len(argv) > 2 and argv[2] else []
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 48
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 50
sc.view_settings.view_transform = "AgX"
if sc.world is None: sc.world = bpy.data.worlds.new("LookdevWorld")
sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.012, 0.014, 0.025, 1)
for name in hide:
    c = bpy.data.collections.get(name)
    if c: c.hide_render = True
if not any(o.type == "LIGHT" for o in sc.objects):
    ld = bpy.data.lights.new("LD_Sun", "SUN"); ld.energy = 4
    lo = bpy.data.objects.new("LD_Sun", ld); sc.collection.objects.link(lo); lo.rotation_euler = (0.9, 0.2, -0.6)
cd = bpy.data.cameras.new("LD_Cam"); cd.sensor_fit = "HORIZONTAL"; cd.clip_start = 0.01; cd.clip_end = 5000
cam = bpy.data.objects.new("LD_Cam", cd); sc.collection.objects.link(cam); sc.camera = cam
for i, spec in enumerate(argv[1].split(";")):
    pos, rest = spec.split(">"); tgt, lens = rest.split("@")
    cam.location = Vector([float(v) for v in pos.split(",")]); t = Vector([float(v) for v in tgt.split(",")])
    cd.lens = float(lens)
    cam.rotation_euler = (t - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = f"{out}_v{i + 1}.png"
    bpy.ops.render.render(write_still=True); print("WROTE", sc.render.filepath)
