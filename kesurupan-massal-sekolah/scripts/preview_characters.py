"""Lineup preview of CHR_students (+ teacher) standing, front and 3/4 (does not save).
blender -b assets/CHR_students.blend -P scripts/preview_characters.py -- --out previews/assets/x.png --yaw 0 [--seated 0]"""
import math, os, sys
import bpy
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
g = lambda k, d: type(d)(a[a.index(k) + 1]) if k in a else d
out = os.path.abspath(g("--out", "x.png")); yaw = math.radians(g("--yaw", 0.0)); seated = g("--seated", 0.0)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 16
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080; sc.render.resolution_percentage = 60
for o in sc.objects:
    if o.name.endswith("_Root") and "seated" in o.keys():
        o["seated"] = seated
cam = bpy.data.objects.new("C", bpy.data.cameras.new("C")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 50
ctr = Vector((0, 0, 0.8)); d = 9.5
cam.location = ctr + Vector((math.sin(yaw), -math.cos(yaw), 0.08)) * d
cam.rotation_euler = (ctr - cam.location).to_track_quat("-Z", "Y").to_euler()
s = bpy.data.objects.new("S", bpy.data.lights.new("S", "SUN")); sc.collection.objects.link(s); s.data.energy = 3
s.rotation_euler = (math.radians(55), 0, math.radians(-30))
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.58, 0.62, 1)
sc.view_settings.view_transform = "AgX"; sc.frame_set(1)
sc.render.filepath = out; bpy.ops.render.render(write_still=True); print("PREVIEW", out)
