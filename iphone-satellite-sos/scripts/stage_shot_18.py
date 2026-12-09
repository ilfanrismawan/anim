"""Stage SHOT_18 — "Tapi di negara yang sudah bisa, satelit sejauh itu bisa jadi penolongmu."
Grand finale shot:
  - Frames 1-35: Close-up on the iPhone screen held by the hiker; circular progress ring finishes.
  - Frames 36-70: "Pesan Terkirim" confirmation: vibrant green check mark pops in with bounce (sent: 0 -> 1).
  - Frames 71-210: Camera smoothly tilts up from the iPhone screen toward the vast mountain horizon and starry night sky,
    where the distant satellite orbits as an invisible lifeline.
Frames 1-210 (3.5 s @ 60 fps). Eevee, no overlays.
Claim: sos-01 (Emergency SOS via satellite serves as an accessible lifeline in supported countries).

blender -b --python scripts/stage_shot_18.py -> scenes/shot_18.blend
"""
import math, sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
import shot_common as S

F1 = 210
sc = S.new_scene("SHOT_18", F1)
sc.render.fps = 60

# 1. Environment & Character setup at night
env = S.env_mountain(dusk=0.95, sat_glow=1.0)
S.conform_trail()   # trail draped on the terrain (was a floating slab, as in SHOT_09)
# the dirt base (0.52, 0.44, 0.33) reads as a pale concrete strip next to the night grass: darken it in this shot
_dirt = bpy.data.materials["ENV_Mat_Dirt"].node_tree.nodes["Mix"]
_sa = [i for i in _dirt.inputs if i.name == "A" and i.enabled and i.type == "RGBA"][0]
_sa.default_value = (0.27, 0.22, 0.16, 1.0)
rig = S.hiker("POSE_HoldPhone")
spot = bpy.data.objects["ANCHOR_HikerSpot"].matrix_world.translation

gx, gy = spot.x + 0.6, spot.y - 4.2
rig.location = (gx, gy, S.ground_z(gx, gy))
rig.rotation_euler = (0, 0, math.radians(20))

# 2. Phone + Sent UI
proot, ui = S.phone_in_hand({
    "nosignal_visible": 0.0,
    "pointing_visible": 0.0,
    "questions_visible": 0.0,
    "sent_visible": 1.0,
    "progress": 1.0,
    "sent": 0.0,
    "ui_glow": 3.2
}, slide=0.085)

# (No hiding: the old name filter also hid the phone's battery cap - 'Cap' - and left a headless hiker on the pull-out.)

# 3. Animate Check Mark Pop-In
for f, val in ((1, 0.0), (35, 0.0), (55, 1.0), (F1, 1.0)):
    ui["sent"] = val
    ui.keyframe_insert('["sent"]', frame=f)

S.ease_all(ui)

# 4. Camera: over the right shoulder, close on the screen while the check pops (f1-70), then dolly out back and up
#    while tilting to the night sky ahead of the hiker, where the satellite glows (f70-210).
bpy.context.view_layer.update()  # appended objects: matrix_world is stale (0,0,0) until the depsgraph runs
screen = bpy.data.objects["ANCHOR_ScreenCenter"]
scr = screen.matrix_world.translation.copy()
R = rig.matrix_world.to_3x3()
fwd = (R @ Vector((0, -1, 0))).normalized()        # hiker faces -Y of the rig (phone sits on that side)
right = fwd.cross(Vector((0, 0, 1))).normalized()
base = rig.matrix_world.translation.copy()
head = base + Vector((0, 0, 1.62))

cam = S.camera("CAM_SHOT_18", 50.0, clip_start=0.02, clip_end=3000)
tgt = S.empty("CAM_SHOT_18_Target")
con = cam.constraints.new("TRACK_TO"); con.target = tgt
con.track_axis, con.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"

c_close = head - fwd * 0.16 + right * 0.20 + Vector((0, 0, 0.10))
c_end_xy = base - fwd * 3.6 + right * 1.1
c_end = Vector((c_end_xy.x, c_end_xy.y, S.ground_z(c_end_xy.x, c_end_xy.y) + 2.0))
sky = base + fwd * 60.0 + Vector((0, 0, 13.0))   # ~11 deg up: hiker stays in the lower third
for f, c, t in ((1, c_close, scr), (70, c_close + (c_close - scr).normalized() * 0.04, scr),
                (140, base - fwd * 2.2 + right * 0.7 + Vector((0, 0, 1.9)), base + fwd * 6.0 + Vector((0, 0, 1.6))),  # hiker stays in view
                (F1, c_end, sky)):
    cam.location = c; tgt.location = t
    cam.keyframe_insert("location", frame=f); tgt.keyframe_insert("location", frame=f)
for f, L in ((1, 50.0), (70, 50.0), (140, 30.0), (F1, 22.0)):   # widen during the pull-out so hiker + sky + satellite all fit
    cam.data.lens = L
    cam.data.keyframe_insert("lens", frame=f)
S.ease_all(cam); S.ease_all(tgt); S.ease_all(cam.data)

# satellite point in the sky ahead (illustrative, not to scale), drifting slowly
dot = bpy.data.objects["SKY_SatellitePoint"]
dot.scale = (2.5, 2.5, 2.5)
s0 = base + fwd * 330.0 + right * 40.0 + Vector((0, 0, 170.0))
for f, k in ((1, 0.0), (F1, 1.0)):
    dot.location = s0 - right * (25.0 * k)
    dot.keyframe_insert("location", frame=f)
for f, v in ((1, 0.0), (90, 0.0), (160, 60.0), (F1, 60.0)):
    env["sat_glow"] = v
    env.keyframe_insert('["sat_glow"]', frame=f)
S.ease_all(env)

cd = cam.data
cd.dof.use_dof = True
cd.dof.focus_object = tgt
cd.dof.aperture_fstop = 2.8

# 5. Night Lighting (soft moon key, cool ambient fill)
for name, energy, col, rot in (
    ("SHOT18_MoonKey", 1.2, (0.8, 0.9, 1.0), (60, 0, 140)),
    ("SHOT18_Rim", 0.6, (0.5, 0.7, 1.0), (45, 0, -30)),
):
    L = bpy.data.lights.new(name, "SUN")
    L.energy, L.color, L.angle = energy, col, math.radians(8)
    o = bpy.data.objects.new(name, L)
    o.rotation_euler = tuple(math.radians(a) for a in rot)
    sc.collection.objects.link(o)

S.macro_shadows(max_res=0.0006, filter_radius=1.5, pool="512")  # whole mountain in view: 0.1 mm texels overflow the 2 GB pool

sc["shot_id"] = "SHOT_18"
sc["claims"] = "sos-01"
sc["fps"] = 60
S.save("shot_18")
