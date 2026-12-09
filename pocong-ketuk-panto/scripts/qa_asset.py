"""Generic studio QA render for new assets (Eevee, no overlays). Collections are appended side by side along X.
Usage: blender -b --python scripts/qa_asset.py -- <blend> <coll1,coll2,...> <out_name> <cam_dist> <target_z>
           [--lens 40] [--elev 0.25] [--yaw -35] [--spacing 0.8] [--set obj.prop=value ...] [--res 1920x1080] [--dark]
Output: previews/assets/<out_name>.png"""
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
import pk_build as C
import pk_pose as P

a = sys.argv[sys.argv.index("--") + 1:]
blend, colls, out, dist, tz = a[0], a[1].split(","), a[2], float(a[3]), float(a[4])
opt = {"lens": 40.0, "elev": 0.25, "yaw": -35.0, "spacing": 0.8, "res": "1920x1080"}
sets, dark = [], False
i = 5
while i < len(a):
    if a[i] == "--set":
        sets.append(a[i + 1]); i += 2
    elif a[i] == "--dark":
        dark = True; i += 1
    else:
        opt[a[i][2:]] = a[i + 1]; i += 2
deg = math.radians

sc = C.reset()
sc.render.fps_base = 1.0
sc.view_settings.look = "AgX - Medium High Contrast" if dark else "AgX - Base Contrast"
sc.view_settings.exposure = -0.2
sc.eevee.taa_render_samples = 16
rx, ry = (int(v) for v in opt["res"].split("x"))
sc.render.resolution_x, sc.render.resolution_y = rx, ry
sc.render.resolution_percentage = 50
w = bpy.data.worlds.new("WORLD_QA"); sc.world = w
if w.node_tree is None:
    w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.01, 0.012, 0.02, 1) if dark else (0.05, 0.055, 0.07, 1)
st = C.collection("QA_Stage")
C.assign(C.prim("plane", "QA_Floor", st, size=30), C.principled("QA_Floor", (0.18, 0.18, 0.2), rough=0.85))
bd = C.prim("plane", "QA_Back", st, size=30, location=(0, 6, 5), rotation=(deg(90), 0, 0))
C.assign(bd, C.principled("QA_Back", (0.13, 0.14, 0.17), rough=0.9))


def area(name, loc, tgt, e, col, size):
    ld = bpy.data.lights.new(name, "AREA"); ld.energy, ld.color, ld.size = e, col, size
    o = bpy.data.objects.new(name, ld); sc.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


k = 0.15 if dark else 1.0
S = max(1.0, dist / 3.0)
area("K", (2.2 * S, -3.0 * S, 3.0 * S), (0, 0, tz), 260 * S * S * k, (1.0, 0.93, 0.85), 2.0 * S)
area("F", (-3.0 * S, -2.0 * S, 1.6 * S), (0, 0, tz), 90 * S * S * k, (0.75, 0.82, 1.0), 2.5 * S)
area("R", (-0.8 * S, 3.0 * S, 2.8 * S), (0, 0, tz), 160 * S * S * k, (0.6, 0.7, 1.0), 1.5 * S)
sp = float(opt["spacing"])
n = len(colls)
for j, cn in enumerate(colls):
    before = set(bpy.data.objects)
    c = P.append_collection(blend, cn)
    roots = [o for o in c.all_objects if o.parent is None]
    for o in roots:
        o.location.x += (j - (n - 1) / 2) * sp
for s in sets:
    lhs, val = s.split("=")
    on, pr = lhs.rsplit(".", 1)
    v = float(val)
    o = bpy.data.objects[on]
    if pr.startswith("["):
        o[pr[1:-1]] = v
    else:
        setattr(o, pr, v)
yaw, el = deg(float(opt["yaw"])), float(opt["elev"])
loc = Vector((math.sin(-yaw) * dist * -1, -math.cos(yaw) * dist, tz + el * dist))
cd = bpy.data.cameras.new("QA"); cam = bpy.data.objects.new("QA", cd); sc.collection.objects.link(cam)
cd.lens = float(opt["lens"]); cd.clip_start = 0.01; cam.location = loc
cam.rotation_euler = (Vector((0, 0, tz)) - loc).to_track_quat("-Z", "Y").to_euler()
sc.camera = cam
outp = P.PROJECT / "previews" / "assets" / f"{out}.png"
outp.parent.mkdir(parents=True, exist_ok=True)
sc.render.filepath = str(outp)
bpy.ops.render.render(write_still=True)
print("WROTE", outp)
