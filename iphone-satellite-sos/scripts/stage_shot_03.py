"""Stage SHOT_03 — "Ternyata, iPhone 14 dan yang lebih baru masih bisa mengirim pesan."
Close-up macro of the phone's side profile in the hiker's hand. Camera trucks from the rear camera bump along the
phone's long edge and eases back until the whole profile and the thumb are in frame; a warm light sweeps across the
body. Frames 1-210 (3.5 s @ 60 fps, PROVISIONAL until VO). Eevee, no overlays. Claim: sos-01 (iPhone 14 or later).
Generic phone model (not an exact iPhone 14 replica); no logos.

blender -b --python scripts/stage_shot_03.py -> scenes/shot_03.blend
"""
import math, sys
from pathlib import Path
import bpy
from mathutils import Matrix, Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
import shot_common as S

F1 = 210
sc = S.new_scene("SHOT_03", F1)
sc.render.fps = 60
S.env_mountain(dusk=0.22)
rig = S.hiker("POSE_HoldPhone")
spot = bpy.data.objects["ANCHOR_HikerSpot"].matrix_world.translation
gx, gy = spot.x + 0.6, spot.y - 4.2
rig.location = (gx, gy, S.ground_z(gx, gy))
rig.rotation_euler = (0, 0, math.radians(8.4))
proot, ui = S.phone_in_hand({"nosignal_visible": 1.0, "ui_glow": 1.6}, slide=0.05)

cam = S.camera("CAM_SHOT_03", 70)
cam.parent = proot
tgt = S.empty("CAM_SHOT_03_Target", parent=proot)


def look(p, t, up=Vector((0, 0, 1))):
    zc = (Vector(p) - Vector(t)).normalized()
    xc = up.cross(zc).normalized()
    yc = zc.cross(xc)
    return Matrix((xc, yc, zc)).transposed().to_euler()


for f, cl, tl in (
    (1, (0.085, 0.045, 0.068), (0.020, 0.005, 0.056)),
    (F1, (0.270, 0.300, 0.060), (0.000, 0.000, 0.012))
):
    cam.location = cl
    cam.rotation_euler = look(cl, tl)
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)
    tgt.location = tl
    tgt.keyframe_insert("location", frame=f)

S.ease_all(cam)
S.ease_all(tgt)
cam.data.dof.use_dof = True
cam.data.dof.focus_object = tgt
cam.data.dof.aperture_fstop = 8.0

L = bpy.data.lights.new("SHOT03_Sweep", "AREA")
L.energy, L.size, L.color = 1.2, 0.08, (1.0, 0.80, 0.55)
sw = bpy.data.objects.new("SHOT03_Sweep", L)
sc.collection.objects.link(sw)
sw.parent = proot
con = sw.constraints.new("TRACK_TO")
con.target = tgt
con.track_axis, con.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"

for f, z in ((1, 0.20), (F1, -0.16)):
    sw.location = (0.16, -0.06, z)
    sw.keyframe_insert("location", frame=f)
S.ease_all(sw)

for name, energy, col, rot in (
    ("SHOT03_Key", 2.0, (1.0, 0.82, 0.62), (58, 0, 150)),
    ("SHOT03_Rim", 1.0, (0.65, 0.75, 1.0), (60, 0, -20))
):
    Ld = bpy.data.lights.new(name, "SUN")
    Ld.energy, Ld.color, Ld.angle = energy, col, math.radians(8)
    o = bpy.data.objects.new(name, Ld)
    o.rotation_euler = tuple(math.radians(a) for a in rot)
    sc.collection.objects.link(o)

sw.data.use_shadow = False
S.macro_shadows()

sc["shot_id"] = "SHOT_03"
sc["fps"] = 60
sc["claims"] = "sos-01"
S.save("shot_03")
