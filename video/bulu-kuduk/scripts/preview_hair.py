"""Preview macro HAIR_Nape: blender -b assets/FX_hair_strands.blend -P scripts/preview_hair.py -- --out X.png --stand 0 --stagger 0"""
import math, os, sys
import bpy
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
def arg(k, d): return type(d)(a[a.index(k) + 1]) if k in a else d
sc = bpy.context.scene
r = bpy.data.objects["HAIR_Nape_Root"]
r["stand"] = arg("--stand", 0.0); r["stagger"] = arg("--stagger", 0.0); r["bumps"] = arg("--stand", 0.0)
bpy.data.objects["HAIR_Arm_Root"].hide_render = True
for o in bpy.data.objects:
    if o.name.startswith("HAIR_Arm"): o.hide_render = True
sc.render.engine = "BLENDER_EEVEE"; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.resolution_percentage = 40; sc.eevee.taa_render_samples = 32
cd = bpy.data.cameras.new("Cam"); cd.lens = 100; cd.clip_start = 0.001
cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (0.0, -0.075, 0.018); cam.rotation_euler = (math.radians(80), 0, 0)
sun = bpy.data.objects.new("Rim", bpy.data.lights.new("Rim", "SUN")); sc.collection.objects.link(sun)
sun.data.energy = 4; sun.data.color = (0.55, 0.7, 1.0); sun.rotation_euler = (math.radians(-70), 0, math.radians(10))
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.03, 0.07, 1)
sc.view_settings.view_transform = "AgX"
sc.render.filepath = os.path.abspath(arg("--out", "hair.png"))
bpy.ops.render.render(write_still=True)
print("PREVIEW", sc.render.filepath)
