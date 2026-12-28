"""Render QA aset: blender -b <aset>.blend --python-exit-code 1 -P scripts/render_qa.py -- [nama view ...]
Hasil di qa/<folder aset>/. Preset kamera per root di PRESETS."""
import bpy
import math
import sys
from pathlib import Path
from mathutils import Vector as V

OUT = Path(__file__).resolve().parents[1] / "qa" / Path(bpy.data.filepath).parent.name
S = bpy.context.scene
ROOTS = [o for o in bpy.data.objects if o.name.endswith("_Root")]
args = [a for a in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []) if not a.startswith("--")]
S.render.resolution_x, S.render.resolution_y = 720, 1280
S.eevee.taa_render_samples = 24
S.view_settings.view_transform = "AgX"
S.view_settings.look = "AgX - Medium High Contrast"
LATAR = bool(S.world and S.world.name.startswith("BG_Langit"))     # set punya langit + tanah sendiri
if "--sore" in sys.argv and "BG_Langit_Sore" in bpy.data.worlds:
    S.world = bpy.data.worlds["BG_Langit_Sore"]
if "--siang" in sys.argv and "BG_Langit_Siang" in bpy.data.worlds:
    S.world = bpy.data.worlds["BG_Langit_Siang"]
if not LATAR:
    w = bpy.data.worlds.new("QA")
    S.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (.035, .04, .06, 1)
    m = bpy.data.materials.new("QA_floor")
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.05, .055, .075, 1)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .55
    bpy.ops.mesh.primitive_plane_add(size=40)
    bpy.context.object.data.materials.append(m)
cam_clip = 2000 if LATAR else 200
rig = bpy.data.objects.new("QA_Rig", None)
S.collection.objects.link(rig)
SC = 1.


def area(loc, tgt, e, size, col):
    l = bpy.data.lights.new("a", "AREA")
    l.energy, l.size, l.color = e, size, col
    o = bpy.data.objects.new("a", l)
    S.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (V(tgt) - V(loc)).to_track_quat("-Z", "Y").to_euler()
    o.parent = rig


def lights(k):
    if LATAR:                                   # set berlatar: matahari + langit world saja
        sw = S.world.name.endswith("Sore")
        l = bpy.data.lights.new("sun", "SUN")
        l.energy, l.angle = (2.2, .08) if sw else (3.2, .05)
        l.color = (1, .72, .5) if sw else (1, .95, .88)
        o = bpy.data.objects.new("sun", l)
        S.collection.objects.link(o)
        o.rotation_euler = (math.radians(72 if sw else 50), 0, math.radians(-35 if sw else 30))
        return
    rig.scale = (k,) * 3
    area((-1.5, -2.2, 2.5), (0, 0, 1.2), 75, 1.1, (1, .90, .82))
    area((1.9, -1.5, 1.3), (0, 0, 1.0), 22, 1.6, (.62, .72, 1))
    area((1.5, 1.9, 2.3), (0, 0, 1.1), 95, .8, (.45, .62, 1))
    area((-1.6, 1.7, 1.8), (0, 0, 1.2), 55, .7, (1, .30, .40))
    for o in rig.children:
        o.data.energy *= k * k


cam = bpy.data.cameras.new("c")
co = bpy.data.objects.new("c", cam)
S.collection.objects.link(co)
S.camera = co
cam.clip_start = .01
cam.clip_end = cam_clip


def shot(n, az, dist, z, tz, lens=50, pose=None, root=None, bidik=(0, 0), hide=(), **pr):
    if args and n not in args:
        return
    R = bpy.data.objects[root] if root else ROOTS[0]
    RIG = next((c for c in R.children if c.type == "ARMATURE"), None)
    act = RIG.animation_data.action if RIG and RIG.animation_data else None
    if pose:
        RIG.animation_data.action = bpy.data.actions[pose]
    old = {k: R[k] for k in pr}
    for k, v in pr.items():
        R[k] = float(v)
    R.update_tag()
    hid = [c for c in bpy.data.collections if c.name in hide]
    for c in hid:
        c.hide_render = True
    a = math.radians(az)
    rig.rotation_euler.z = a
    rig.location = (bidik[0], bidik[1], 0)
    t = V((*bidik, tz))
    co.location = V((math.sin(a) * dist + bidik[0], -math.cos(a) * dist + bidik[1], z))
    co.rotation_euler = (t - co.location).to_track_quat("-Z", "Y").to_euler()
    cam.lens = lens
    S.frame_set(1)
    S.render.filepath = str(OUT / (n + ".png"))
    bpy.ops.render.render(write_still=True)
    for k, v in old.items():
        R[k] = v
    for c in hid:
        c.hide_render = False
    if RIG and pose:
        RIG.animation_data.action = act


names = {r.name for r in ROOTS}
if "PROPS_Root" in names:
    lights(.5)
    shot("01_lineup", 4, 7.5, 1.2, .35, 24, bidik=(1.6, 0))
    shot("02_hp_depan", 0, .42, .09, .08, 50, bidik=(-3, 0))
    shot("03_hp_belakang", 180, .42, .09, .07, 50, bidik=(-3, 0))
    shot("04_kabel_pusar", 30, .9, .8, .72, 45, bidik=(-1.9, -.1), spark=1)
    shot("05_kabel_lepas_mati", 30, .9, .8, .72, 45, bidik=(-1.9, -.1), glow=0, colok=0)
    shot("06_charger3", 15, 1.1, .45, .08, 40, bidik=(-.95, 0))
    shot("07_nota", 0, .1, .32, 0, 50, bidik=(0, 0))
    shot("08_jam", 0, .8, .0, 0, 50, bidik=(.8, 0))
    shot("09_voicenote", 0, 3.0, .65, .6, 50, bidik=(2.4, 0), wave=.8)
    shot("10_xray_tulang", 0, 1.4, 1.0, .98, 50, bidik=(5, 0), baterai=0)
    shot("11_xray_baterai", 20, 1.4, 1.0, .98, 50, bidik=(5, 0), baterai=1, globe_spin=.3)
    shot("12_kacamata", 0, .35, .21, .2, 50, bidik=(6.5, 0))
elif "INTERIOR_Root" in names:
    lights(2.5)
    shot("01_dapur", 0, 4.2, 1.5, 1.1, 24, bidik=(0, .3), lampu_dapur=1)
    shot("02_dapur_kulkas", -35, 2.6, 1.7, 1.2, 30, bidik=(1.4, .8), lampu_dapur=1, pintu_kulkas=.6)
    shot("03_dapur_lorong", 55, 3.6, 1.4, 1.1, 24, bidik=(-1.2, .2), lampu_dapur=1)
    shot("04_servis", 0, 3.4, 1.4, 1.0, 26, bidik=(8, .8))
    shot("05_servis_meja", 20, 1.5, 1.3, .85, 35, bidik=(8, 1.2))
elif "KONTER_Root" in names:
    lights(1)
    shot("01_konter_depan", 0, 7.5, 1.4, 1.5, 26, bidik=(0, 2.5))
    shot("02_konter_trotoar", -30, 4.0, .6, .5, 24, bidik=(0, 1.2))
    shot("03_konter_lebar", 15, 16, 3.5, 2.5, 24, bidik=(0, 2))
    shot("04_papan", 0, 3.0, 2.4, 2.4, 35, bidik=(.8, 2.2))
