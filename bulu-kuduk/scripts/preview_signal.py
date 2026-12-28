"""Preview FX_nerve_signal dengan konteks otak + tulang belakang ketindihan (TIDAK menyimpan .blend).
blender -b assets/FX_nerve_signal.blend -P scripts/preview_signal.py -- --out X.png --set prop=val ... [--yaw 90]"""
import math, os, pathlib, sys
import bpy
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
def arg(k, d): return type(d)(a[a.index(k) + 1]) if k in a else d
K = pathlib.Path(bpy.data.filepath).resolve().parents[2] / "ketindihan" / "assets"
sc = bpy.context.scene
for f, c in (("ASSET_neuro.blend", "NEURO_brain"), ("ASSET_xray.blend", "XRAY_body")):
    with bpy.data.libraries.load(str(K / f), link=False) as (src, dst):
        dst.collections = [c]
    for col in dst.collections:
        sc.collection.children.link(col)
br = bpy.data.objects["BRAIN_Root"]; br.location = (0, 0, 1.01); br["cutaway"] = arg("--cutaway", 1.0)
for o in bpy.data.objects:
    if o.name.startswith("BRAIN_Gate"): o.hide_render = True  # gerbang ketindihan, tidak dipakai
for o in bpy.data.objects:
    if o.name.startswith("XRAY_") and o.type == "MESH" and not o.name.startswith("XRAY_Vert"):
        o.hide_render = True  # hanya tulang belakang sebagai konteks
r = bpy.data.objects["SIG_Root"]
for i, x in enumerate(a):
    if x == "--set":
        k, v = a[i + 1].split("="); r[k] = float(v)
sc.render.engine = "BLENDER_EEVEE"; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.resolution_percentage = 40; sc.eevee.taa_render_samples = 32
sc.view_settings.view_transform = "AgX"
if hasattr(sc.eevee, "use_bloom"): sc.eevee.use_bloom = True
cd = bpy.data.cameras.new("Cam"); cd.lens = 50; cd.clip_start = 0.005
cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam); sc.camera = cam
ctr = Vector((0, 0.04, 0.88)); yaw = math.radians(arg("--yaw", -90.0)); dist = arg("--dist", 0.75)
cam.location = ctr + Vector((math.sin(yaw), -math.cos(yaw), 0.12)) * dist
cam.rotation_euler = (ctr - cam.location).to_track_quat("-Z", "Y").to_euler()
L = bpy.data.objects.new("Key", bpy.data.lights.new("Key", "SUN")); sc.collection.objects.link(L)
L.data.energy = 1.5; L.data.color = (0.6, 0.7, 1.0); L.rotation_euler = (math.radians(50), 0, math.radians(60))
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.01, 0.015, 0.035, 1)
sc.frame_set(1)
sc.render.filepath = os.path.abspath(arg("--out", "sig.png"))
bpy.ops.render.render(write_still=True); print("PREVIEW", sc.render.filepath)
