"""Still preview from an explicit camera (does NOT save the .blend). Can append other asset .blend collections.
blender -b assets/SET.blend -P scripts/preview_cam.py -- --out x.png --loc 0,-30,8 --look 0,0,2 --lens 50 [--res 0.4]
   [--append assets/CHR_ant.blend:CHR_ant@8,6,25.5:rz=90] [--dof 1.4]
"""
import math, os, sys
import bpy
from mathutils import Matrix, Vector

a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(k, d=None, many=False):
    if many:
        return [a[i + 1] for i, x in enumerate(a) if x == k]
    return a[a.index(k) + 1] if k in a else d
vec = lambda s: Vector(tuple(float(v) for v in s.split(",")))
sc = bpy.context.scene
for spec in arg("--append", many=True):
    path, rest = spec.split(":", 1)
    parts = rest.split(":")
    cname, loc = parts[0].split("@")
    rz = next((float(p[3:]) for p in parts[1:] if p.startswith("rz=")), 0.0)
    rx = next((float(p[3:]) for p in parts[1:] if p.startswith("rx=")), 0.0)
    ry = next((float(p[3:]) for p in parts[1:] if p.startswith("ry=")), 0.0)
    with bpy.data.libraries.load(os.path.abspath(path), link=False) as (src, dst):
        dst.collections = [cname]
    col = dst.collections[0]
    inst = bpy.data.objects.new(f"INST_{cname}", None); inst.instance_type = "COLLECTION"; inst.instance_collection = col
    sc.collection.objects.link(inst)
    inst.matrix_world = Matrix.Translation(vec(loc)) @ Matrix.Rotation(math.radians(rz), 4, "Z") @ Matrix.Rotation(math.radians(rx), 4, "X") @ Matrix.Rotation(math.radians(ry), 4, "Y")
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.resolution_percentage = int(float(arg("--res", "0.4")) * 100)
sc.eevee.taa_render_samples = 24
sc.view_settings.view_transform = "AgX"
cd = bpy.data.cameras.new("PREV_Cam"); cd.lens = float(arg("--lens", "50")); cd.clip_start = 0.01; cd.clip_end = 5000
cam = bpy.data.objects.new("PREV_Cam", cd); sc.collection.objects.link(cam); sc.camera = cam
cam.location = vec(arg("--loc")); look = vec(arg("--look"))
cam.rotation_euler = (look - cam.location).to_track_quat("-Z", "Y").to_euler()
if arg("--dof"):
    cd.dof.use_dof = True; cd.dof.focus_distance = (look - cam.location).length; cd.dof.aperture_fstop = float(arg("--dof"))
if sc.world is None:
    w = bpy.data.worlds.new("PREV_World"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.5, 0.53, 0.55, 1)
if not any(o.type == "LIGHT" for o in sc.objects):
    s = bpy.data.objects.new("PREV_Sun", bpy.data.lights.new("PREV_Sun", "SUN")); sc.collection.objects.link(s)
    s.data.energy = 3.0; s.rotation_euler = (math.radians(35), 0, math.radians(40))
sc.render.filepath = os.path.abspath(arg("--out", "preview.png"))
bpy.ops.render.render(write_still=True)
print("PREVIEW", sc.render.filepath)
