"""Repair of SHOT_15 (alarm + warning on the dash-mounted phone). Writes scenes/shot_15_v2.blend; replaces nothing.

Run:  blender --background --python scripts/stage_shot_15_v2.py -- <project_dir> [--blocking OUT_DIR]

Fixes found in scripts/stage_shot_15.py (near-flat frames):
  * the phone was never moved to the dash mount, so it sat at the origin inside the dash body
  * the camera looked at that origin from 1.1 m with no UI animation; it used the legacy phone_ui_alert.blend
  * CLEAN_RENDER_QA_PASSED was set without QA
This version uses the polished v2 assets, puts PHONE_Root on ANCHOR_PhoneMount (the dash asset's documented contract),
parents the UI to the phone, and frames the screen front-on (camera brief: front-on, close, locked).
Claim crash-06: alarm + on-screen warning for 10 s. The 12 countdown dots advance about one third of a turn during
this 3.73 s shot (illustrative pace; the UI is generic and icon-only, no numbers or text).
Frames 1581-1692, 30 fps, 1080x1920, Eevee.
"""
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:]
PROJECT = Path(argv[0]).resolve()
BLOCKING = Path(argv[argv.index("--blocking") + 1]) if "--blocking" in argv else None
ASSETS, SCENES = PROJECT / "assets", PROJECT / "scenes"
F0, F1 = 1581, 1692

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
w = bpy.data.worlds.new("World_Shot15_v2")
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


# warning appears on "…cocok" (~53.3 s) and stays; the alarm beat ("membunyikan alarm", ~54.5 s) pulses the screen
key(ui, "call_visible", [(F0, 0)], constant=True)
key(ui, "alert_visible", [(F0, 0), (1600, 1)], constant=True)
key(ui, "countdown", [(F0, 0.0), (1600, 0.0), (F1, 0.34)])
pulse = [(F0, 1.5), (1600, 1.5)]
for k, f in enumerate(range(1634, F1 + 1, 8)):
    pulse.append((f, 2.6 if k % 2 == 0 else 1.5))
key(ui, "ui_glow", pulse)

# camera: front-on to the screen (screen faces -X once mounted), a touch off-axis toward the driver so the dash
# reads as the same place as SHOT_03; locked
cam = bpy.data.objects.new("CAM_SHOT_15", bpy.data.cameras.new("CAM_SHOT_15"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.lens = 50
cam.data.clip_start, cam.data.clip_end = 0.01, 50
centre = mount.translation
pos = centre + Vector((-0.33, -0.07, 0.035))
cam.location = pos
cam.rotation_euler = (centre + Vector((0, 0, -0.012)) - pos).to_track_quat("-Z", "Y").to_euler()
sc["shot_id"], sc["repair_of"], sc["CLEAN_RENDER_QA_PASSED"] = "SHOT_15", "scenes/shot_15.blend", False

if BLOCKING:
    BLOCKING.mkdir(parents=True, exist_ok=True)
    sc.render.resolution_percentage, sc.eevee.taa_render_samples = 50, 24
    for f in (1585, 1605, 1638, 1660, 1690):
        sc.frame_set(f)
        sc.render.filepath = str(BLOCKING / f"shot15_v2_f{f}.png")
        bpy.ops.render.render(write_still=True)
    print("BLOCKING_DONE")
else:
    bpy.ops.wm.save_as_mainfile(filepath=str(SCENES / "shot_15_v2.blend"), check_existing=False)
    print("SAVED", SCENES / "shot_15_v2.blend")
