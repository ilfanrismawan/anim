"""Stage SHOT_01 — "Bayangkan kamu tersesat di gunung."
Wide establishing, locked camera. Small hiker in the lower third of a misty late-afternoon mountain clearing;
the hiker stands and looks left-right (ANIM_LookAround). Frames 1-150 (2.5 s @ 60 fps, PROVISIONAL until VO).
1080x1920, Eevee only, no overlays.

blender -b --python scripts/stage_shot_01.py -> scenes/shot_01.blend
"""
import math, sys
from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
ASSETS, SCENES = ROOT / "assets", ROOT / "scenes"
SCENES.mkdir(exist_ok=True)
F0, F1 = 1, 150

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.name = "SHOT_01"
for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try:
        sc.render.engine = eng; break
    except Exception:
        pass
sc.render.fps, sc.frame_start, sc.frame_end = 60, F0, F1
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.eevee.taa_render_samples = 32
sc.view_settings.view_transform = "Standard"
sc.view_settings.look = "Medium High Contrast"
sc.render.film_transparent = False

# --- environment (collections + world, appended together so drivers remap to the appended ENV_Root)
with bpy.data.libraries.load(str(ASSETS / "env_mountain_v2.blend"), link=False) as (src, dst):
    dst.collections = ["ENV_Mountain", "ENV_Sky"]
    dst.worlds = ["ENV_World_Sky"]
for c in dst.collections:
    sc.collection.children.link(c)
sc.world = dst.worlds[0]
env = bpy.data.objects["ENV_Root"]
env["dusk"] = 0.18      # golden late afternoon, sun low
env["sat_glow"] = 0.0   # no satellite yet

# --- hiker
with bpy.data.libraries.load(str(ASSETS / "char_hiker_v2.blend"), link=False) as (src, dst):
    dst.collections = ["CHAR_Hiker"]
    dst.actions = ["ANIM_LookAround"]
sc.collection.children.link(dst.collections[0])
rig = bpy.data.objects["HIKER_Rig"]
spot = bpy.data.objects["ANCHOR_HikerSpot"].matrix_world.translation
rig.location = (spot.x + 0.6, spot.y + 0.4, spot.z)
rig.rotation_euler = (0, 0, math.radians(-25))  # three-quarter toward camera
rig.animation_data_create()
act = bpy.data.actions["ANIM_LookAround"]
rig.animation_data.action = act

# start the look-around after a short beat: scale keys to fill 150 frames @ 60 fps
fcs = []
try:
    fcs = list(act.fcurves)
except AttributeError:
    for layer in act.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                fcs.extend(bag.fcurves)
for fc in fcs:
    for kp in fc.keyframe_points:
        if kp.co.x > 1.5:
            f = 12 + (kp.co.x - 1) * 2.10
            kp.handle_left.x += f - kp.co.x; kp.handle_right.x += f - kp.co.x; kp.co.x = f
        kp.interpolation = "BEZIER"; kp.easing = "EASE_IN_OUT"

# body turn so the "looking around" reads at this distance (head action alone is too small in a wide)
for f, deg in ((1, -25), (16, -25), (56, -75), (104, 20), (F1, 5)):
    rig.rotation_euler = (0, 0, math.radians(deg)); rig.keyframe_insert("rotation_euler", index=2, frame=f)
ad = rig.animation_data
for fc in fcs + [c for c in (getattr(rig.animation_data.action, "fcurves", None) or []) if c not in fcs]:
    for kp in fc.keyframe_points:
        kp.interpolation = "BEZIER"; kp.easing = "EASE_IN_OUT"

# --- camera: wide from down the valley, slow drift
bpy.context.view_layer.update()
ter = bpy.data.objects["ENV_Terrain"]
def ground(x, y):
    inv = ter.matrix_world.inverted()
    ok, loc, n, i = ter.ray_cast(inv @ Vector((x, y, 300)), (inv.to_3x3() @ Vector((0, 0, -1))).normalized())
    return (ter.matrix_world @ loc).z if ok else 0.0

LENS = 26.0
cd = bpy.data.cameras.new("CAM_SHOT_01")
cd.lens, cd.clip_start, cd.clip_end, cd.sensor_fit = LENS, 0.1, 3000, "AUTO"
vfov = 2 * math.atan(18.0 / LENS)
hiker = Vector(rig.location) + Vector((0, 0, 1.0))


def aim(pos, hiker_frac=0.30, yaw_off=-7.0):
    """Rotation that keeps the hiker at `hiker_frac` from the bottom of the 9:16 frame."""
    flat = Vector((hiker.x - pos.x, hiker.y - pos.y, 0))
    yaw = math.atan2(flat.y, flat.x) + math.radians(yaw_off)
    e_h = math.atan2(hiker.z - pos.z, flat.length)
    pitch = e_h + (0.5 - hiker_frac) * vfov
    d = Vector((math.cos(yaw) * math.cos(pitch), math.sin(yaw) * math.cos(pitch), math.sin(pitch)))
    return d.to_track_quat("-Z", "Y").to_euler()


# slow drone-style drift (user note 2026-11-19: SHOT_01 was too static): the camera glides ~9 m up the valley
# toward the hiker, rises 1.5 m and arcs slightly, keeping the hiker in the lower third the whole time.
cx, cy = 9.0, -32.0
start = Vector((cx, cy, max(ground(cx, cy) + 2.2, 4.0)))
ex, ey = 6.0, -23.5
end = Vector((ex, ey, max(ground(ex, ey) + 2.2, start.z + 1.5)))
cam = bpy.data.objects.new("CAM_SHOT_01", cd)
sc.collection.objects.link(cam)
for f, pos, frac, yo in ((1, start, 0.30, -7.0), (F1, end, 0.27, -4.0)):
    cam.location = pos; cam.rotation_euler = aim(pos, frac, yo)
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
for fc in (getattr(cam.animation_data.action, "fcurves", None) or []):
    for kp in fc.keyframe_points:
        kp.interpolation = "BEZIER"; kp.easing = "EASE_OUT"   # already moving on frame 1, settles at the end
if not getattr(cam.animation_data.action, "fcurves", None):
    for layer in cam.animation_data.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for kp in fc.keyframe_points:
                        kp.interpolation = "BEZIER"; kp.easing = "EASE_OUT"
sc.camera = cam
print("CAM01", [round(v, 2) for v in start], "->", [round(v, 2) for v in end])

sc["shot_id"] = "SHOT_01"
sc["fps"] = 60
sc["timing_status"] = "provisional (no VO yet)"
sc["overlays_in_blender"] = "none"
bpy.ops.wm.save_as_mainfile(filepath=str(SCENES / "shot_01.blend"), check_existing=False)
print("SAVED", SCENES / "shot_01.blend")
