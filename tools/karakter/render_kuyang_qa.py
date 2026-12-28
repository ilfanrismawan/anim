"""Render QA Kuyang Introvert:
blender -b Assets/characters/kuyang_introvert/CHR_Kuyang_Introvert.blend --python-exit-code 1 -P tools/karakter/render_kuyang_qa.py [-- nama_shot ...]
Hasil: Assets/characters/kuyang_introvert/qa/*.png"""
import bpy
import math
import sys
from pathlib import Path
from mathutils import Vector as V

OUT = Path(bpy.data.filepath).parent / "qa"
S = bpy.context.scene
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
S.render.resolution_x, S.render.resolution_y = 720, 1280
S.eevee.taa_render_samples = 32
S.view_settings.view_transform = "AgX"
S.view_settings.look = "AgX - Medium High Contrast"
w = bpy.data.worlds.new("QA")
S.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (.035, .04, .06, 1)
R = bpy.data.objects["KUYANG_Root"]
RIG = bpy.data.objects["KUYANG_Rig"]
rig = bpy.data.objects.new("QA_Rig", None)
S.collection.objects.link(rig)


def light(kind, loc, tgt, e, col, size=1.):
    l = bpy.data.lights.new("l", kind)
    l.energy, l.color = e, col
    if kind == "AREA":
        l.size = size
    else:
        l.shadow_soft_size = size
    o = bpy.data.objects.new("l", l)
    S.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (V(tgt) - V(loc)).to_track_quat("-Z", "Y").to_euler()
    o.parent = rig
    return l


KEY = [light("AREA", (-1.5, -2.2, 2.6), (0, 0, 1.2), 75, (1, .90, .82), 1.1),
       light("AREA", (1.9, -1.5, 1.4), (0, 0, 1.1), 22, (.62, .72, 1), 1.6),
       light("AREA", (1.5, 1.9, 2.3), (0, 0, 1.2), 95, (.45, .62, 1), .8),
       light("AREA", (-1.6, 1.7, 1.8), (0, 0, 1.2), 55, (1, .30, .40), .7)]
SCR = light("POINT", (.07, -.30, 1.16), (0, 0, 1.4), 1.2, (.6, .78, 1), .05)     # pantulan layar HP ke wajah

cam = bpy.data.cameras.new("c")
co = bpy.data.objects.new("c", cam)
S.collection.objects.link(co)
S.camera = co
cam.clip_start = .01


def shot(n, az, dist, z, tz, lens=55, pose="KUYANG_POSE_MainHP", dark=False, **pr):
    if args and n not in args:
        return
    RIG.animation_data.action = bpy.data.actions[pose]
    old = {k: R[k] for k in pr}
    for k, v in pr.items():
        R[k] = float(v)
    R.update_tag()
    for l in KEY:
        l.energy *= .12 if dark else 1
    a = math.radians(az)
    rig.rotation_euler.z = a
    co.location = V((math.sin(a) * dist, -math.cos(a) * dist, z))
    co.rotation_euler = (V((0, 0, tz)) - co.location).to_track_quat("-Z", "Y").to_euler()
    cam.lens = lens
    S.frame_set(1)
    S.render.filepath = str(OUT / (n + ".png"))
    bpy.ops.render.render(write_still=True)
    for l in KEY:
        l.energy /= .12 if dark else 1
    for k, v in old.items():
        R[k] = v


shot("01_front", 0, 3.0, 1.15, 1.10)
shot("02_three_quarter", 35, 3.0, 1.25, 1.10)
shot("03_side", 90, 3.0, 1.15, 1.10)
shot("04_back", 180, 3.0, 1.25, 1.10)
shot("05_face", 8, 1.05, 1.40, 1.37, 60)
shot("06_face_awkward", -15, 1.05, 1.40, 1.37, 60, awkward=1, sweat=1, look_x=-.7, look_y=-.1, blink=.25)
shot("07_sembunyi", 15, 2.0, 1.30, 1.22, 55, pose="KUYANG_POSE_Sembunyi", look_y=-.2, look_x=.5, sweat=1)
shot("08_glow_terbang", -25, 3.0, 1.15, 1.10, pose="KUYANG_POSE_Netral", dark=True, glow=1, look_y=0, look_x=0, blink=.15)
shot("09_netral_face", 0, 1.3, 1.36, 1.32, 60, pose="KUYANG_POSE_Netral", look_y=0, look_x=0, blink=.3)
