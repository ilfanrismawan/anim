"""Repair of SHOT_18 (ending: sensors work together, shell closes). Writes scenes/shot_18_v2.blend; replaces nothing.

Run:  blender --background --python scripts/stage_shot_18_v2.py -- <project_dir> [--blocking OUT_DIR]

Fixes found in scripts/stage_shot_18.py (phone rendered as a speck):
  * camera 1.8-3.2 m from a 0.15 m phone at 50 mm
  * rotated "PHONE_Body", which does not exist; no shell_opacity / glow animation, so nothing in the brief happened
  * CLEAN_RENDER_QA_PASSED set without QA
This version: v2 phone + interior + signal tracers (all existing assets, attached by their documented roots),
three-quarter close with a slow dolly-pull (camera brief), timed to the measured VO
(postproduction/vo_word_timings.json; timeline frame f <-> (f-1)/30 s):
  63.9 s "Jadi, alat-alat kecil"  -> sensors light one after another inside the see-through phone
  65.5 s "bekerja sama"           -> pulses run from every sensor to the processor, processor lights
  66.8 s after "bantuan."         -> shell closes back to an ordinary phone while the camera pulls back
Conceptual illustration (claim crash-07): part shapes/positions are not Apple's. Glow kept low (no burnt white).
Frames 1910-2067, 30 fps, 1080x1920, Eevee, no overlays.
"""
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:]
PROJECT = Path(argv[0]).resolve()
BLOCKING = Path(argv[argv.index("--blocking") + 1]) if "--blocking" in argv else None
ASSETS, SCENES = PROJECT / "assets", PROJECT / "scenes"
F0, F1 = 1910, 2067


def fr(sec):
    return int(round(sec * 30)) + 1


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
sc.eevee.taa_render_samples = 96  # see-through shell uses dithered alpha; more samples keep it clean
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


append("phone_exterior", ["ASSET_Phone"])
append("phone_interior_concept", ["ASSET_PhoneInterior"])
append("fx_schematics", ["ASSET_FX_SignalTracers"])
with bpy.data.libraries.load(str(ASSETS / "preview_lighting.blend"), link=False) as (df, dt):
    dt.collections = ["PREVIEW_LightRig"]
sc.collection.children.link(dt.collections[0])
w = bpy.data.worlds.new("World_Shot18_v2")
w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.02, 0.04, 0.08, 1)
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
sc.world = w

D = bpy.data.objects
phone, inner, sig = D["PHONE_Root"], D["PHONEINT_Root"], D["FXSIG_Root"]
for child in (inner, sig):  # interior sits on ANCHOR_Interior (phone origin); tracers share the interior axes
    child.parent = phone
    child.matrix_parent_inverse = Matrix.Identity(4)
    child.location, child.rotation_euler = (0, 0, 0), (0, 0, 0)


def key(obj, prop, fv):
    for f, v in fv:
        obj[prop] = float(v)
        obj.keyframe_insert(f'["{prop}"]', frame=f)


close0, close1 = fr(66.95), fr(68.0)
key(phone, "shell_opacity", [(F0, 0.14), (close0, 0.14), (close1, 1.0), (F1, 1.0)])
key(phone, "screen_glow", [(F0, 0.0), (close1, 0.0), (F1, 0.6)])
order = ["accel", "gyro", "baro", "gps", "mic"]
for k, sid in enumerate(order):  # one after another on "alat-alat kecil"
    on = fr(64.0) + 6 * k
    key(inner, f"glow_{sid}", [(F0, 0.0), (on, 0.0), (on + 5, 2.4), (fr(66.5), 2.4), (close1, 0.0), (F1, 0.0)])
key(inner, "glow_processor", [(F0, 0.0), (fr(66.0), 0.0), (fr(66.4), 1.6), (close0 + 6, 1.6), (close1, 0.0), (F1, 0.0)])
key(sig, "flow", [(F0, 0.0), (fr(65.45), 0.0), (fr(66.4), 1.0), (F1, 1.0)])
key(sig, "strength", [(F0, 0.0), (fr(65.3), 0.0), (fr(65.45), 3.0), (close0, 3.0), (close1, 0.0), (F1, 0.0)])

cam = bpy.data.objects.new("CAM_SHOT_18", bpy.data.cameras.new("CAM_SHOT_18"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.lens = 50
cam.data.clip_start, cam.data.clip_end = 0.005, 10
tgt = Vector((0.0, 0.0, 0.0))
d = Vector((0.36, -0.92, 0.14)).normalized()  # three-quarter front, slightly above (screen faces -Y)
for f, dist in ((F0, 0.27), (fr(66.6), 0.30), (F1, 0.43)):
    cam.location = tgt + d * dist
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)
sc["shot_id"], sc["repair_of"], sc["CLEAN_RENDER_QA_PASSED"] = "SHOT_18", "scenes/shot_18.blend", False

if BLOCKING:
    BLOCKING.mkdir(parents=True, exist_ok=True)
    sc.render.resolution_percentage, sc.eevee.taa_render_samples = 50, 32
    for f in (1912, 1935, 1975, 2000, 2025, 2066):
        sc.frame_set(f)
        sc.render.filepath = str(BLOCKING / f"shot18_v2_f{f}.png")
        bpy.ops.render.render(write_still=True)
    print("BLOCKING_DONE")
else:
    bpy.ops.wm.save_as_mainfile(filepath=str(SCENES / "shot_18_v2.blend"), check_existing=False)
    print("SAVED", SCENES / "shot_18_v2.blend")
