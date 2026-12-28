"""Pratinjau gerak S05 (3,75 dtk, frame lokal 1-225): blender -P pratinjau_s05.py -- <awal> <akhir> <langkah>. Bukan render final."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib_trio import *  # noqa
import kepsek_api as K
a, z, st = map(int, sys.argv[-3:])
start()
s = bpy.context.scene
s.render.resolution_x, s.render.resolution_y, s.eevee.taa_render_samples = 432, 768, 8
C = newcol("PRATINJAU")
K.load(K.TOKOH, "CHR_jule_kerudung", "CHR_asep", "CHR_Abel")
K.load(K.MINI, *[f"CHR_KepsekMini_{p}" for p in K.DUDUK])
O = bpy.data.objects
for n, x in (("JULEK_Root", 0), ("ASEP_Root", .45), ("ABEL_Root", -.45)):
    O[n].location.x = x
for p in K.DUDUK:
    K.pasang(p)
for p, f in (("JULE", 13), ("ASEP", 28), ("ABEL", 43)):
    K.cangkok(p, f, f + 150)
for p, f in (("JULE", 172), ("ASEP", 187), ("ABEL", 202)):       # selesai: melipat tangan, galak
    K.set(f"KEPSEK_{p}_Root", "lipat", 0, f=f)
    K.set(f"KEPSEK_{p}_Root", "lipat", 1, f=f + 12)
ab = O["ABEL_Root"]
for k in ("brow_up", "mouth_open"):
    ab[k] = 0.; ab.keyframe_insert(f'["{k}"]', frame=196)
    ab[k] = .7; ab.keyframe_insert(f'["{k}"]', frame=206)
# latar: matahari melintas pelan 3 kali selama timelapse, lalu berhenti di pagi hari
bpy.ops.mesh.primitive_plane_add(size=40); bpy.context.object.data.materials.append(clay("PR_Lantai", (142, 156, 120), .9))
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 1.6, 1.0), rotation=(R(90), 0, 0)); bpy.context.object.scale = (9, 2.0, 1)
bpy.context.object.data.materials.append(clayb("PR_Pagar", (206, 178, 128), .85, .3))
w = bpy.data.worlds.new("W"); s.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]
ml = bpy.data.lights.new("Matahari", "SUN"); ml.angle = .05
sun = bpy.data.objects.new("Matahari", ml); C.objects.link(sun)
for f in range(1, 226, 3):
    u = min(1, (f - 1) / 186)
    h = 3 * u + .30                                                # fase hari; .30 = pagi
    siang = .5 + .5 * math.sin(math.tau * (h - .05))
    k = .35 + .65 * siang
    sun.rotation_euler = (R(48), 0, R(-70 + 140 * (h % 1)))
    sun.keyframe_insert("rotation_euler", frame=f)
    ml.energy, ml.color = 3.4 * k, (1, .82 + .14 * siang, .62 + .32 * siang)
    ml.keyframe_insert("energy", frame=f); ml.keyframe_insert("color", frame=f)
    bg.inputs[0].default_value = (.14 + .36 * siang, .20 + .44 * siang, .42 + .38 * siang, 1)
    bg.inputs[1].default_value = .45 + .35 * siang
    bg.inputs[0].keyframe_insert("default_value", frame=f); bg.inputs[1].keyframe_insert("default_value", frame=f)
lamp("Depan", "AREA", (-1.4, -3, 2.4), (0, 0, 1.6), 55, (1, .95, .9), 2., C)
cd = bpy.data.cameras.new("K"); cam = bpy.data.objects.new("K", cd); C.objects.link(cam); s.camera = cam
cd.lens, cd.sensor_fit, cd.sensor_height = 50, "VERTICAL", 36
for f, zc, d in ((1, 1.18, 3.75), (150, 1.26, 3.75), (225, 1.30, 3.55)):
    cam.location = (0, -d, zc - .45); cam.rotation_euler = (V((0, 0, zc)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
o = ROOT / "qa/s05"; o.mkdir(parents=True, exist_ok=True)
for f in range(a, z + 1, st):
    s.frame_set(f); s.render.filepath = str(o / f"f{f:04d}.png"); bpy.ops.render.render(write_still=True)
