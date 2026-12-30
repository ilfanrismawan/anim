"""Cek wajah tiap shot terhadap peta layar TikTok (tanpa render): blender -b -P scripts/cek_komposisi.py"""
import sys, bpy
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view as W
sys.path.insert(0, str(Path(__file__).parent)); Q = Path(__file__).resolve().parents[1]
from mathutils import Vector
KEP = {"JULE": "JULEK_HijabDome", "ASEP": "ASEP_Hair", "ABEL": "ABL_Head"}
for p in sorted((Q / "scenes").glob("shot_S*.blend")):
    bpy.ops.wm.open_mainfile(filepath=str(p)); s = bpy.context.scene; n = s.frame_end; H = []
    for f in (1, n // 2, n):
        s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        for k, o in KEP.items():
            o = bpy.data.objects.get(o)
            if not o or o.hide_render: continue
            e = o.evaluated_get(dg); c = [W(s, s.camera, e.matrix_world @ Vector(v)) for v in e.bound_box]
            if min(q.z for q in c) < 0: continue
            x, y = sum(q.x for q in c) / 8, sum(q.y for q in c) / 8
            if -.1 < x < 1.1 and -.1 < y < 1.1: H.append((k, f, round(x, 2), round(y, 2)))
    B = [h for h in H if h[3] < .34 or h[2] > .92 or h[2] < .04]
    print("CEK", p.stem[5:], "ok" if not B else B, flush=True)
