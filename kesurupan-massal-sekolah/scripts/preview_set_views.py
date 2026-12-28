"""Shot-angle stills of SET_classroom_smp (does not save).
blender -b assets/SET_classroom_smp.blend -P scripts/preview_set_views.py -- --outdir previews/assets [--only a,b] [--res 50]
Each view: name, camera location, look-at target, lens, CTRL_Class values, hide-roof flag.
"""
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ks_look  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
outdir = os.path.abspath(args[args.index("--outdir") + 1])
only = args[args.index("--only") + 1].split(",") if "--only" in args else None
res = int(args[args.index("--res") + 1]) if "--res" in args else 50

VIEWS = [
    ("class_S02_rearcorner", (3.3, -4.2, 2.7), (-0.6, 1.5, 0.9), 18, {}, False),
    ("class_S03_rowprofile", (-3.4, -0.75, 1.0), (2.5, -0.65, 0.9), 28, {}, False),
    ("class_front_lookback", (0.3, 4.2, 1.6), (0.0, -3.0, 0.8), 18, {}, False),
    ("class_S07_dim", (-1.5, -3.8, 1.25), (-0.4, 0.5, 1.0), 26, {"dim": 1.0, "curtain_wind": 0.6}, False),
    ("class_S09_topdown", (0.0, -0.2, 11.0), (0.0, -0.2, 0.0), 22, {}, True),
    ("class_S05_cutaway", (-6.0, -9.0, 10.0), (0.0, 0.0, 1.0), 24, {}, True),
]

sc = bpy.context.scene
ks_look.apply_look(sc, "class_day", "preview")
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.resolution_percentage = res
cam_d = bpy.data.cameras.new("PREV_Cam"); cam_d.clip_end = 200
cam = bpy.data.objects.new("PREV_Cam", cam_d)
sc.collection.objects.link(cam); sc.camera = cam
ctrl = bpy.data.objects["CTRL_Class"]
defaults = {k: ctrl[k] for k in ("daylight", "dim", "neon_flicker", "curtain_wind", "fan_speed")}
roof = bpy.data.collections["SET_Roof"]
os.makedirs(outdir, exist_ok=True)
for name, loc, tgt, lens, vals, hide_roof in VIEWS:
    if only and name not in only:
        continue
    for k, v in {**defaults, **vals}.items():
        ctrl[k] = v
    roof.hide_render = hide_roof
    cam_d.lens = lens
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    ctrl.update_tag()
    sc.frame_set(12)
    sc.render.filepath = os.path.join(outdir, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("VIEW", name)
