"""Preview FX_ancestor_shadow: CHR_kid (ketindihan) + dinding + lampu sorot (TIDAK menyimpan .blend).
blender -b -P scripts/preview_ancestor_shadow.py -- --out X.png --furry 0..1 [--pose sit]"""
import math, os, sys, pathlib
import bpy
from mathutils import Vector
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bk_fx as F
a = sys.argv[sys.argv.index("--") + 1:]
def arg(k, d): return type(d)(a[a.index(k) + 1]) if k in a else d
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
F.append_collection("CHR_kid.blend", "CHR_kid", F.PROJECT.parent / "ketindihan" / "assets")
F.append_collection("FX_ancestor_shadow.blend", "FX_ancestor_shadow")
kr = bpy.data.objects["KID_Root"]; kr.rotation_euler = (0, 0, math.radians(-90))  # profil: menghadap +X... kepala ke kanan layar
F.attach_ancestor_shadow()
bpy.data.objects["ANC_Root"]["furry"] = arg("--furry", 0.0)
show_shell = "--showshell" in a
if show_shell:
    for o in bpy.data.objects:
        if o.name.startswith("ANC_") and o.type == "MESH": o.visible_camera = True
# dinding di +Y (belakang anak), lampu sorot di -Y
bpy.ops.mesh.primitive_plane_add(size=4, location=(0, 0.6, 1.0), rotation=(math.radians(90), 0, 0))
wall = bpy.context.active_object
m = bpy.data.materials.new("Wall"); m.use_nodes = True
m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.55, 0.6, 0.75, 1); wall.data.materials.append(m)
bpy.ops.mesh.primitive_plane_add(size=4, location=(0, 0, 0))
floor = bpy.context.active_object
L = bpy.data.objects.new("Lamp", bpy.data.lights.new("Lamp", "SPOT")); sc.collection.objects.link(L)
L.data.energy = 300; L.data.spot_size = math.radians(70); L.data.shadow_soft_size = 0.02; L.data.color = (1.0, 0.85, 0.65)
L.location = (0.25, -1.6, 0.9); L.rotation_euler = (Vector((0, 0.6, 0.85)) - L.location).to_track_quat("-Z", "Y").to_euler()
if "--nolink" not in a:
    F.split_light_for_ancestor_shadow("Lamp", [wall], extra_kid_receivers=[floor])
cd = bpy.data.cameras.new("Cam"); cd.lens = 35
cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (1.6, -1.9, 0.95); cam.rotation_euler = (Vector((0.15, 0.4, 0.75)) - cam.location).to_track_quat("-Z", "Y").to_euler()
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.01, 0.012, 0.02, 1)
sc.render.engine = "BLENDER_EEVEE"; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.resolution_percentage = 40; sc.eevee.taa_render_samples = 32; sc.view_settings.view_transform = "AgX"
sc.frame_set(1)
sc.render.filepath = os.path.abspath(arg("--out", "anc.png")); bpy.ops.render.render(write_still=True)
print("PREVIEW", sc.render.filepath)
