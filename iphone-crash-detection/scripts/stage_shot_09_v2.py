"""Repair of SHOT_09 (barometer membrane macro). Replaces nothing: writes scenes/shot_09_v2.blend.

Run:  blender --background --python scripts/stage_shot_09_v2.py -- <project_dir> [--blocking OUT_DIR]

Fixes found in scripts/stage_shot_09.py (rendered all-flat frames):
  * animated a non-existent property "deflection"; the asset control is "pressure" (-1..1)
  * scaled the 2.6-unit package 1.5x and put the camera at y=-1.8, i.e. inside the package wall
  * set CLEAN_RENDER_QA_PASSED without any QA
This version uses assets/sensor_baro_concept_v2.blend (polished, height-coloured membrane), keeps the camera locked
outside the package at a high macro angle so the dip reads in 9:16, and leaves the chip wall edge in frame as the
spatial anchor (camera brief). Frames 939-1059, 30 fps, 1080x1920, Eevee, no overlays.
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
PROJECT = Path(argv[0]).resolve()
BLOCKING = Path(argv[argv.index("--blocking") + 1]) if "--blocking" in argv else None
ASSETS, SCENES = PROJECT / "assets", PROJECT / "scenes"

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps, sc.frame_start, sc.frame_end = 30, 939, 1059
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

src = ASSETS / "sensor_baro_concept_v2.blend"
with bpy.data.libraries.load(str(src), link=False) as (df, dt):
    dt.collections = ["ASSET_SensorBaro"]
sc.collection.children.link(dt.collections[0])
root = bpy.data.objects["BARO_Root"]  # left at the origin, scale 1: no change to the asset itself

# lighting: same three-sun rig as the asset previews, on the episode's dark navy background
with bpy.data.libraries.load(str(ASSETS / "preview_lighting.blend"), link=False) as (df, dt):
    dt.collections = ["PREVIEW_LightRig"]
sc.collection.children.link(dt.collections[0])
w = bpy.data.worlds.new("World_Shot09_v2")
w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.02, 0.04, 0.08, 1)
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
sc.world = w

# membrane: flat -> pushed in (the "DUARR" beat) -> small rebound -> flat. Glow kept low so colours do not burn out.
for f, p, g in ((939, 0.0, 0.0), (962, 0.0, 0.0), (980, 1.0, 0.6), (1008, -0.3, 0.25), (1032, 0.0, 0.0), (1059, 0.0, 0.0)):
    root["pressure"], root["membrane_glow"] = p, g
    root.keyframe_insert('["pressure"]', frame=f)
    root.keyframe_insert('["membrane_glow"]', frame=f)

cam = bpy.data.objects.new("CAM_SHOT_09", bpy.data.cameras.new("CAM_SHOT_09"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.lens = 40
cam.data.clip_start, cam.data.clip_end = 0.01, 50
pos, tgt = Vector((0.0, -1.75, 3.05)), Vector((0.0, 0.05, 0.30))
cam.location = pos
cam.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
sc["shot_id"] = "SHOT_09"
sc["repair_of"] = "scenes/shot_09.blend"
sc["CLEAN_RENDER_QA_PASSED"] = False  # set only after frames are inspected

if BLOCKING:
    BLOCKING.mkdir(parents=True, exist_ok=True)
    sc.render.resolution_percentage = 50
    sc.eevee.taa_render_samples = 24
    for f in (939, 970, 980, 1008, 1059):
        sc.frame_set(f)
        sc.render.filepath = str(BLOCKING / f"shot09_v2_f{f}.png")
        bpy.ops.render.render(write_still=True)
    print("BLOCKING_DONE")
else:
    SCENES.mkdir(exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(SCENES / "shot_09_v2.blend"), check_existing=False)
    print("SAVED", SCENES / "shot_09_v2.blend")
