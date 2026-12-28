"""Repair of SHOT_13 (all sensor signals meet at one chip). Writes scenes/shot_13_v2.blend; replaces nothing.

Run:  blender --background --python scripts/stage_shot_13_v2.py -- <project_dir> [--blocking OUT_DIR]

Fixes found in scripts/stage_shot_13.py (a white cube filled the frame):
  * looked for "INT_Processor", which does not exist (the asset's chip is PHONEINT_Processor / ANCHOR_Processor),
    then created a 0.35 m cube (over twice the phone's height) with emission strength 8 as a stand-in
  * camera 2.5 m from a 0.14 m board; the signal tracer asset named in the shot plan was never used
  * CLEAN_RENDER_QA_PASSED set without QA
This version uses the existing assets only: phone_interior_concept_v2 + the signal tracers from fx_schematics_v2
(FXSIG_Root shares PHONEINT_Root axes). Isometric close; the camera starts on the motion sensor and follows its
pulse up to the processor, widening until all five paths arrive (camera brief: signal_follow). Timed to the VO
(timeline frame f <-> (f-1)/30 s): "menggabungkan" 46.28-47.04 s, "semua tanda itu" 47.04-48.06 s.
Schematic paths are drawing aids, not real circuit traces (claim crash-07, conceptual).
Frames 1369-1442, 30 fps, 1080x1920, Eevee, no overlays.
"""
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:]
PROJECT = Path(argv[0]).resolve()
BLOCKING = Path(argv[argv.index("--blocking") + 1]) if "--blocking" in argv else None
ASSETS, SCENES = PROJECT / "assets", PROJECT / "scenes"
F0, F1 = 1369, 1442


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


append("phone_interior_concept", ["ASSET_PhoneInterior"])
append("fx_schematics", ["ASSET_FX_SignalTracers"])
with bpy.data.libraries.load(str(ASSETS / "preview_lighting.blend"), link=False) as (df, dt):
    dt.collections = ["PREVIEW_LightRig"]
sc.collection.children.link(dt.collections[0])
w = bpy.data.worlds.new("World_Shot13_v2")
w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.02, 0.04, 0.08, 1)
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
sc.world = w

D = bpy.data.objects
inner, sig = D["PHONEINT_Root"], D["FXSIG_Root"]
sig.parent = inner
sig.matrix_parent_inverse = Matrix.Identity(4)
sig.location = (0, 0, 0)
bpy.context.view_layer.update()


def key(obj, prop, fv):
    for f, v in fv:
        obj[prop] = float(v)
        obj.keyframe_insert(f'["{prop}"]', frame=f)


for sid in ("accel", "gyro", "baro", "gps", "mic"):
    key(inner, f"glow_{sid}", [(F0, 2.4), (F1, 2.4)])
arrive = fr(47.05)
key(inner, "glow_processor", [(F0, 0.0), (arrive - 2, 0.0), (arrive + 6, 0.9), (F1, 0.9)])
key(sig, "strength", [(F0, 3.0), (F1, 3.0)])
key(sig, "flow", [(F0, 0.0), (fr(46.2), 0.0), (arrive, 1.0), (F1, 1.0)])

# camera: isometric view from the front-left, above; target follows the accel pulse to the processor
start = D["ANCHOR_Sensor_Accel"].matrix_world.translation.copy()
chip = D["ANCHOR_Processor"].matrix_world.translation.copy()
wide = Vector((-0.018, 0.0, -0.006))  # centre of all five paths (z -0.069 .. 0.053)
d = Vector((-0.50, -0.78, 0.38)).normalized()
cam = bpy.data.objects.new("CAM_SHOT_13", bpy.data.cameras.new("CAM_SHOT_13"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.lens = 50
cam.data.clip_start, cam.data.clip_end = 0.002, 5
for f, tgt, dist in ((F0, start, 0.075), (fr(46.2), start, 0.078), (arrive, chip, 0.12), (F1, wide.lerp(chip, 0.35), 0.215)):
    cam.location = tgt + d * dist
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)
sc["shot_id"], sc["repair_of"], sc["CLEAN_RENDER_QA_PASSED"] = "SHOT_13", "scenes/shot_13.blend", False

if BLOCKING:
    BLOCKING.mkdir(parents=True, exist_ok=True)
    sc.render.resolution_percentage, sc.eevee.taa_render_samples = 50, 24
    for f in (1371, 1390, 1405, 1415, 1428, 1441):
        sc.frame_set(f)
        sc.render.filepath = str(BLOCKING / f"shot13_v2_f{f}.png")
        bpy.ops.render.render(write_still=True)
    print("BLOCKING_DONE")
else:
    bpy.ops.wm.save_as_mainfile(filepath=str(SCENES / "shot_13_v2.blend"), check_existing=False)
    print("SAVED", SCENES / "shot_13_v2.blend")
