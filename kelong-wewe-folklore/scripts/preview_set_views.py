"""Shot-angle stills of a set .blend (does not save). blender -b assets/SET_x.blend -P scripts/preview_set_views.py -- --set gang|kebun --outdir previews/assets
Each view: name, camera location, look-at target, lens, control values.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
which = args[args.index("--set") + 1]
outdir = os.path.abspath(args[args.index("--outdir") + 1])
only = args[args.index("--only") + 1].split(",") if "--only" in args else None

VIEWS = {
    "gang": [
        ("gang_S01_lowground", (0.0, -0.6, 0.18), (0.2, 12, 0.9), 24, {"CTRL_Dusk": 0.0}),
        ("gang_S05_aerial", (-7, -4, 14), (0, 14, 0), 28, {"CTRL_Dusk": 0.2}),
        ("gang_S06_aren_lowangle", (1.2, 33.0, 0.6), (2.6, 38, 9.0), 20, {"CTRL_Dusk": 0.35}),
        ("gang_S14_eyelevel_colors", (-0.6, 6.5, 1.2), (1.4, 12, 1.2), 30, {"CTRL_Dusk": 0.0}),
        ("gang_S14_eyelevel_late", (-0.6, 6.5, 1.2), (1.4, 12, 1.2), 30, {"CTRL_Dusk": 1.0}),
        ("gang_S02_parentdoor", (-0.2, 5.6, 1.0), (-2.4, 1.6, 1.1), 32, {"CTRL_Dusk": 0.1}),
    ],
    "kebun": [
        ("kebun_S09_morning", None, None, 28, {"CTRL_TimeOfDay": 1.0}),
        ("kebun_S16_night", None, None, 28, {"CTRL_TimeOfDay": 0.0}),
    ],
}

sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.resolution_percentage = 50
sc.eevee.taa_render_samples = 16
cam_d = bpy.data.cameras.new("PREV_Cam"); cam = bpy.data.objects.new("PREV_Cam", cam_d)
sc.collection.objects.link(cam); sc.camera = cam
os.makedirs(outdir, exist_ok=True)
for name, loc, tgt, lens, ctrl in VIEWS[which]:
    if only and name not in only:
        continue
    for k, v in ctrl.items():
        o = bpy.data.objects.get(k)
        if o:
            o[list(o.keys())[0]] = v
    if loc is None:  # kebun: use anchors stored in the set
        cam_a = bpy.data.objects[f"ANCHOR_Cam_{name.split('_')[1]}"]; tgt_a = bpy.data.objects[f"ANCHOR_Look_{name.split('_')[1]}"]
        loc, tgt = cam_a.matrix_world.translation, tgt_a.matrix_world.translation
    cam_d.lens = lens
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.view_layer.update()
    for ob in sc.objects:  # re-evaluate drivers after property change
        ob.update_tag()
    sc.frame_set(1)
    sc.render.filepath = os.path.join(outdir, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("VIEW", name)
