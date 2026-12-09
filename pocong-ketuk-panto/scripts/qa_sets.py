"""QA stills for the dressed sets (opened as the main file; nothing is saved).
Usage: blender -b assets/SET_<x>.blend --python scripts/qa_sets.py -- gang|ruangtamu|ruangbina
Output: previews/assets/set_<x>_<n>.png (9:16, 50%)"""
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
import pk_pose as P

which = sys.argv[sys.argv.index("--") + 1]
deg = math.radians
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.resolution_percentage = 50
sc.render.fps, sc.render.fps_base = 60, 1.0
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.view_settings.exposure = 0.6 if which != "ruangbina" else -0.5
e = sc.eevee
e.taa_render_samples = 16
e.use_shadows = True
e.use_raytracing = True
e.use_fast_gi = True


def pocong(loc, rotz):
    P.append_collection("CHR_pocong.blend", "CHR_pocong")
    r = bpy.data.objects["POC_Root"]; r.location = loc; r.rotation_euler = (0, 0, deg(rotz))


def shot(n, loc, tgt, lens=28):
    cd = bpy.data.cameras.new(f"QA{n}"); cam = bpy.data.objects.new(f"QA{n}", cd); sc.collection.objects.link(cam)
    cd.lens = lens; cd.clip_start = 0.02; cam.location = Vector(loc)
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam
    out = P.PROJECT / "previews" / "assets" / f"set_{which}_{n}.png"
    sc.render.filepath = str(out); bpy.ops.render.render(write_still=True); print("WROTE", out)


if which == "gang":
    pocong((1.0, 0.0, 0.12), 90)                  # at hero door A, facing the door (+X)
    shot(1, (-0.2, -7.0, 1.55), (0.4, 3.0, 1.4), 26)
    shot(2, (-0.55, -2.6, 1.45), (1.3, 0.0, 1.25), 30)
    shot(3, (2.5, -19.0, 2.2), (-2.5, -12.0, 1.0), 24)
elif which == "ruangtamu":
    pocong((0.75, -2.55, 0.0), 0)                 # outside the window, between porch bulb and glass
    shot(1, (-1.5, 1.6, 1.55), (0.6, -1.9, 1.3), 24)
    shot(2, (0.2, 0.6, 1.2), (0.75, -1.9, 1.45), 32)
elif which == "ruangbina":
    shot(1, (-2.2, -2.0, 1.7), (0.4, 1.0, 0.9), 22)
    shot(2, (1.8, 1.9, 1.6), (-0.5, -0.6, 0.6), 24)
