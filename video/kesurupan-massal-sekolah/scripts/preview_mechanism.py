"""Uji mekanisme Fase 3-4 di kelas (tidak menyimpan .blend). 3 still: S12 dua wajah + benang + riak, S11 x-ray kepala, S13 jaring dari atas.
blender -b -P scripts/preview_mechanism.py -- --outdir previews/mechanism [--res 40] [--frame 20]"""
import os, sys
import bpy
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ks_common as C
import ks_pose as P
import ks_fx as F
import ks_xray as X
import ks_look

a = sys.argv[sys.argv.index("--") + 1:]
outdir = os.path.abspath(a[a.index("--outdir") + 1]); res = int(a[a.index("--res") + 1]) if "--res" in a else 40
frame = int(a[a.index("--frame") + 1]) if "--frame" in a else 20
os.makedirs(outdir, exist_ok=True)
sc = C.reset()
P.append_collection("SET_classroom_smp.blend", "SET_classroom_smp")
P.append_world("SET_classroom_smp.blend")
ctrl = bpy.data.objects["CTRL_Class"]; ctrl["dim"] = 0.7; ctrl["fan_speed"] = 0.0
seats = {"STU00": "SEAT_r3_c2_R", "STU01": "SEAT_r3_c2_L", "STU02": "SEAT_r3_c3_L", "STU03": "SEAT_r2_c2_R",
         "STU04": "SEAT_r4_c2_L", "STU05": "SEAT_r3_c1_R", "STU06": "SEAT_r2_c3_L", "STU07": "SEAT_r4_c3_L"}
for pre, seat in seats.items():
    P.append_collection("CHR_students.blend", f"CHR_{pre}")
    r = bpy.data.objects[f"{pre}_Root"]; r.location = (0, 0, 0); r.scale = (1.25,) * 3
    if "seated" in r.keys():
        r["seated"] = 1.0
    po = P.Poser(pre); po.sit_chair(P.W(seat), 180.0)
    r["brow_worry"] = 0.5
s0 = bpy.data.objects["STU00_Root"]; s0["brow_worry"] = 1.0; s0["mouth_open"] = 0.8; s0["eyes_open"] = 1.0
s1 = bpy.data.objects["STU01_Root"]; s1["brow_worry"] = 0.8; s1["mouth_open"] = 0.3; s1["eye_look_x"] = 0.8
bpy.context.view_layer.update()
fx = C.collection("FX_preview")
# inti cahaya di dada semua siswa; level beda
levels = {"STU00": 1.0, "STU01": 0.7, "STU02": 0.5, "STU03": 0.5, "STU04": 0.35, "STU05": 0.3, "STU06": 0.2, "STU07": 0.0}
for pre, lv in levels.items():
    if lv > 0:
        F.add_core(bpy.data.objects[f"ANCHOR_{pre}_Chest"], fear_level=lv, coll=fx, scale=1.25)
# benang dari wajah STU00 ke mata teman
src = bpy.data.objects["ANCHOR_STU00_Mouth"]
threads = []
for pre in ("STU01", "STU02", "STU03", "STU04", "STU05"):
    threads.append(F.add_thread(src, bpy.data.objects[f"ANCHOR_{pre}_EyeL"], name=f"THR_{pre}", coll=fx, sag=0.06, thickness=0.009))
rip = F.add_ripples(src, bpy.data.objects["STU01_Ear.L"], name="RIP_00_01", coll=fx)
ks_look.apply_look(sc, "class_dim", "preview")
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.resolution_percentage = res
cam = bpy.data.objects.new("PREV_Cam", bpy.data.cameras.new("PREV_Cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.clip_start = 0.01
def shot(name, loc, tgt, lens, setup=None):
    if setup:
        setup()
    cam.data.lens = lens; cam.location = Vector(loc); cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    sc.frame_set(frame); sc.render.filepath = os.path.join(outdir, name + ".png"); bpy.ops.render.render(write_still=True); print("SHOT", name)
h0 = P.W("ANCHOR_STU00_HeadCenter"); h1 = P.W("ANCHOR_STU01_HeadCenter"); mid = (h0 + h1) / 2
shot("mech_S12_twoshot", mid + Vector((0.0, 1.25, 0.02)), mid + Vector((0, 0, -0.1)), 35)
shot("mech_S13_web", (-3.2, -4.0, 2.9), (-0.6, -0.4, 0.7), 22)
def xray():
    X.append_brain(); X.attach_brain("STU01"); X.apply_xray_skin("STU01_", density=0.45)
    b = bpy.data.objects["BRAIN_Root"]; b["fear_glow"] = 0.8
    for t in threads:
        t["curve"].hide_render = True
    for o in rip["rig"].objects:
        o.hide_render = True
shot("mech_S11_xray", h1 + Vector((-0.45, 0.75, 0.08)), h1 + Vector((0, 0, -0.05)), 50, xray)
