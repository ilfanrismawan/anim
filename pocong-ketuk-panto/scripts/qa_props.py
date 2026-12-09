"""QA stills for PROP_pk.blend -> previews/assets/prop_<name>.png (nothing saved).
Usage: blender -b --python scripts/qa_props.py"""
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
import pk_build as C
import pk_pose as P

deg = math.radians
sc = C.reset()
sc.render.fps_base = 1.0
sc.view_settings.look = "AgX - Medium High Contrast"
sc.eevee.taa_render_samples = 16
sc.render.resolution_percentage = 50
w = bpy.data.worlds.new("W"); sc.world = w
if w.node_tree is None:
    w.use_nodes = True
bg = w.node_tree.nodes["Background"].inputs
bg["Color"].default_value = (0.012, 0.015, 0.03, 1); bg["Strength"].default_value = 1.0
fl = C.prim("plane", "QA_Floor", sc.collection, size=40)
C.assign(fl, C.principled("QA_Floor", (0.25, 0.24, 0.22), rough=0.8))
for cn in ("PROP_phone", "PROP_posronda", "FX_map"):
    P.append_collection("PROP_pk.blend", cn)
ob = bpy.data.objects
ob["PHONE_Root"].location = (5, 0, 0.3)
ob["MAP_Root"].location = (-5, 0, 0.01)


def area(name, loc, tgt, e, col=(1, 0.95, 0.9), size=1.0):
    ld = bpy.data.lights.new(name, "AREA"); ld.energy, ld.color, ld.size = e, col, size
    o = bpy.data.objects.new(name, ld); sc.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


area("MoonPos", (-3, -4, 4), (0, 0, 1), 250, (0.6, 0.7, 1.0), 2.0)
area("FillPhone", (5.2, -0.3, 0.6), (5, 0, 0.3), 1.5, (0.8, 0.85, 1.0), 0.3)
area("KeyMap", (-4, -1.5, 2.5), (-5, 0, 0), 120, (0.7, 0.75, 1.0), 2.0)


def shot(name, loc, tgt, lens, res=(1080, 1920), exp=0.0):
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.view_settings.exposure = exp
    cd = bpy.data.cameras.new(name); cam = bpy.data.objects.new(name, cd); sc.collection.objects.link(cam)
    cd.lens = lens; cd.clip_start = 0.005; cam.location = Vector(loc)
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam
    out = P.PROJECT / "previews" / "assets" / f"prop_{name}.png"
    sc.render.filepath = str(out); bpy.ops.render.render(write_still=True); print("WROTE", out)


shot("phone", (5.0, -0.001, 0.62), (5, 0, 0.3), 50)                          # screen straight on
shot("phone34", (5.12, -0.2, 0.42), (5, 0.0, 0.3), 45)                        # 3/4, frame + glow
shot("posronda", (2.2, -4.2, 1.5), (0, 0, 0.9), 26, exp=0.3)
ob["MAP_Root"]["spread"] = 0.45
shot("map", (-5.0, -2.1, 2.2), (-5, -0.1, 0), 30, exp=0.2)
