"""Isi kotak kecil video call (self-view) di S04: kamera depan HP maneh, BUKAN layar penuh.

blender -b --factory-startup --python-exit-code 1 -P scripts/build_selfview_td.py
-> scenes/selfview_S04.blend (sengaja bukan shot_*.blend: tidak ikut bundle Vast.ai)
Render: renders/selfview/selfview_S04.mp4 (540x800, 60 fps, rasio kotak CAM_SelfView 0,675) + selfview_S04.png.
Ditempel di CapCut di atas kotak abu-abu kanan atas S04 (permintaan pemilik 20 Des).
Isi: maneh duduk di kasur malam, wajah diterangi HP, kaget/cemas mendengar Jule; Asep Stum mengintip di belakang.
"""
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, __import__("os").path.dirname(__file__))
import build_shot_scenes_td as B  # noqa: E402

sh = B.Shot("S04")
sc = B.new_scene(sh, "malam")
sc.name = "selfview_S04"
sc.render.resolution_x, sc.render.resolution_y = 540, 800
B.three_on_mattresses(abel="lie", maneh="sit", asep="sit", sh=sh)
B.sit("MANEH", y=-0.05, p=B.SIT_HUG)
B.expr("MANEH", "kaget")
B.sit("ASEP", x=B.KX["MANEH"] + 0.55, y=0.35, rz=-15)
B.expr("ASEP", "kaget")
hc = B.head_c("MANEH")
cam = B.camera("CAM_Shot", 22)
tgt = hc + Vector((0.14, 0, -0.08))
B.cam_key(cam, sh.f0, hc + Vector((0.14, -0.82, -0.12)), tgt, 22)
B.cam_key(cam, sh.f1, hc + Vector((0.12, -0.76, -0.11)), tgt, 22)
B.handheld(cam, sh.f0, sh.f1, 0.008, 0.8, seed=9, step=9)       # HP dipegang tangan: goyang sedikit
B.hp_glow(hc + Vector((0.05, -0.40, -0.12)), 6.0)                 # cahaya layar HP ke wajah
B.alive(sh)
sc.view_settings.exposure = 0.3
sc.frame_set(sh.f0)
try:
    bpy.ops.file.pack_all()
except RuntimeError as e:
    print("[pack]", e)
p = B.SCENES / "selfview_S04.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(p), compress=True)
print("[selfview] saved", p, sh.f0, sh.f1, flush=True)
