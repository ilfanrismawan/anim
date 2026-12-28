"""Render QA Deyan Bonteng:
blender -b Assets/characters/deyan_bonteng/CHR_Deyan_Bonteng.blend --python-exit-code 1 -P tools/karakter/render_deyan_qa.py [-- nama_shot ...]
Hasil: Assets/characters/deyan_bonteng/qa/*.png"""
import bpy
import math
import sys
from pathlib import Path
from mathutils import Vector as V

OUT = Path(bpy.data.filepath).parent / "qa"
S = bpy.context.scene
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
S.render.resolution_x, S.render.resolution_y = 540, 960
S.eevee.taa_render_samples = 32
S.view_settings.view_transform = "AgX"
S.view_settings.look = "AgX - Medium High Contrast"
w = bpy.data.worlds.new("QA")
S.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (.30, .32, .36, 1)
R = bpy.data.objects["DEYAN_Root"]
RIG = bpy.data.objects["DEYAN_Rig"]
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
       light("AREA", (-1.6, 1.7, 1.8), (0, 0, 1.2), 55, (1, .85, .75), .7)]

cam = bpy.data.cameras.new("c")
co = bpy.data.objects.new("c", cam)
S.collection.objects.link(co)
S.camera = co
cam.clip_start = .01


def shot(n, az, dist, z, tz, lens=55, aimx=0, pose="DEYAN_POSE_Dompet", dark=False, **pr):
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
    co.rotation_euler = (V((aimx, 0, tz)) - co.location).to_track_quat("-Z", "Y").to_euler()
    cam.lens = lens
    S.frame_set(1)
    S.render.filepath = str(OUT / (n + ".png"))
    bpy.ops.render.render(write_still=True)
    for l in KEY:
        l.energy /= .12 if dark else 1
    for k, v in old.items():
        R[k] = v

bpy.ops.mesh.primitive_plane_add(size=30)
bpy.context.object.name = "QA_Lantai"

shot("01_front", 0, 4.2, 1.15, .92)
shot("02_three_quarter", 35, 4.2, 1.3, .92)
shot("03_side", 90, 4.2, 1.15, .92)
shot("04_back", 180, 4.2, 1.3, .92)
shot("05_face", 10, 1.7, 1.62, 1.55, 55)
shot("06_masker", -12, 1.7, 1.62, 1.55, 55, masker=1, smile=.6)
shot("07_pamer", 0, 3.0, 1.40, 1.25, 50, pose="DEYAN_POSE_Pamer", smile=.7, blink=.1, dompet=0)
shot("08_rebahan", 60, 4.6, 2.4, .30, 50, aimx=.0, pose="DEYAN_POSE_Rebahan", hp=0, dompet=0, masker=1)
shot("09_tanpa_prop", 20, 4.2, 1.3, .92, pose="DEYAN_POSE_Netral", hp=0, dompet=0)
shot("10_layar", 0, 1.6, 1.50, 1.42, 80, aimx=-.60, pose="DEYAN_POSE_Pamer", dompet=0)
shot("11_dompet", 10, 1.5, 1.35, 1.18, 50, aimx=.30)
shot("12_kepala_belakang", 140, 1.7, 1.75, 1.55, 50)
