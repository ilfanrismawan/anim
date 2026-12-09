"""Repair of SHOT_03 (hook: the dash-mounted phone calls for help by itself). Writes scenes/shot_03_v2.blend; replaces nothing.

Run:  blender --background --python scripts/stage_shot_03_v2.py -- <project_dir> [--blocking OUT_DIR]

Fixes found in scripts/stage_shot_03.py (very dark; alert only at the frame edge):
  * the phone was never moved to the dash mount, so it sat at the origin inside the dash body
  * the camera looked at that origin from 1.1 m with no UI animation; it used the legacy phone_ui_alert.blend
  * CLEAN_RENDER_QA_PASSED was set without QA
This version uses the polished v2 assets, puts PHONE_Root on ANCHOR_PhoneMount (the dash asset's documented contract),
parents the UI to the phone, and frames the screen front-on (camera brief: front-on, close, locked).
  (old script also keyed "alert_glow", which the UI asset does not have)
Claim crash-06: warning + countdown, then an automatic call. Hook version: the countdown ring is almost full, then the
screen switches to the generic call screen on the word "menelepon" (9.04 s, timeline frame f <-> (f-1)/30 s).
Over-shoulder from the driver's side (no person), slow dolly-push until the screen fills the middle third.
Frames 218-315, 30 fps, 1080x1920, Eevee.
"""
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:]
PROJECT = Path(argv[0]).resolve()
BLOCKING = Path(argv[argv.index("--blocking") + 1]) if "--blocking" in argv else None
ASSETS, SCENES = PROJECT / "assets", PROJECT / "scenes"
F0, F1 = 218, 315

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps, sc.frame_start, sc.frame_end = 30, F0, F1
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try:
        sc.render.engine = eng
        break
    except Exception:
        continue
assert "EEVEE" in sc.render.engine
sc.eevee.taa_render_samples = 64
sc.view_settings.view_transform = "Standard"
try:
    sc.view_settings.look = "Medium High Contrast"
except Exception:
    pass


def append(stem, names):
    p = ASSETS / f"{stem}_v2.blend"
    with bpy.data.libraries.load(str(p if p.is_file() else ASSETS / f"{stem}.blend"), link=False) as (df, dt):
        dt.collections = names
    for c in dt.collections:
        sc.collection.children.link(c)


append("car_interior_dash", ["ASSET_CarDash"])
append("phone_exterior", ["ASSET_Phone"])
append("phone_ui_screens", ["ASSET_PhoneUI"])
with bpy.data.libraries.load(str(ASSETS / "preview_lighting.blend"), link=False) as (df, dt):
    dt.collections = ["PREVIEW_LightRig"]
sc.collection.children.link(dt.collections[0])
w = bpy.data.worlds.new("World_Shot03_v2")
w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.02, 0.04, 0.08, 1)
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
sc.world = w

D = bpy.data.objects
bpy.context.view_layer.update()
mount = D["ANCHOR_PhoneMount"].matrix_world.copy()
phone, ui = D["PHONE_Root"], D["PHONEUI_Root"]
phone.matrix_world = mount
ui.parent = phone
ui.matrix_parent_inverse = Matrix.Identity(4)
ui.location, ui.rotation_euler = (0, 0, 0), (0, 0, 0)
phone["screen_glow"] = 0.0
bpy.context.view_layer.update()


def key(obj, prop, frames_values, constant=False):
    for f, v in frames_values:
        obj[prop] = float(v)
        obj.keyframe_insert(f'["{prop}"]', frame=f)
    if constant and obj.animation_data and obj.animation_data.action:
        act = obj.animation_data.action
        fcs = list(getattr(act, "fcurves", []))
        if not fcs and hasattr(act, "layers"):
            fcs = [fc for l in act.layers for s in l.strips for b in s.channelbags for fc in b.fcurves]
        for fc in fcs:
            if fc.data_path == f'["{prop}"]':
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"


call_at = 272  # "menelepon" starts at 9.04 s
key(ui, "alert_visible", [(F0, 1), (call_at, 0)], constant=True)
key(ui, "call_visible", [(F0, 0), (call_at, 1)], constant=True)
key(ui, "countdown", [(F0, 0.80), (call_at - 1, 1.0)])
key(ui, "ui_glow", [(F0, 1.5), (F1, 1.5)])

# camera: from the driver's side (toward ANCHOR_DriverEye, no person), steering wheel in the foreground, slow push in
cam = bpy.data.objects.new("CAM_SHOT_03", bpy.data.cameras.new("CAM_SHOT_03"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.lens = 40
cam.data.clip_start, cam.data.clip_end = 0.01, 50
centre = mount.translation.copy()
eye = D["ANCHOR_DriverEye"].matrix_world.translation.copy()
d = (eye - centre).normalized()
for f, dist, look in ((F0, 0.62, Vector((0, 0, -0.03))), (F1, 0.33, Vector((0, 0, -0.008)))):
    cam.location = centre + d * dist
    cam.rotation_euler = (centre + look - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)
sc["shot_id"], sc["repair_of"], sc["CLEAN_RENDER_QA_PASSED"] = "SHOT_03", "scenes/shot_03.blend", False

if BLOCKING:
    BLOCKING.mkdir(parents=True, exist_ok=True)
    sc.render.resolution_percentage, sc.eevee.taa_render_samples = 50, 24
    for f in (219, 250, 271, 273, 314):
        sc.frame_set(f)
        sc.render.filepath = str(BLOCKING / f"shot03_v2_f{f}.png")
        bpy.ops.render.render(write_still=True)
    print("BLOCKING_DONE")
else:
    bpy.ops.wm.save_as_mainfile(filepath=str(SCENES / "shot_03_v2.blend"), check_existing=False)
    print("SAVED", SCENES / "shot_03_v2.blend")
