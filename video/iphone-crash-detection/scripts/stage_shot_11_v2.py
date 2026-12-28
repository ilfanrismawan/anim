"""Repair of SHOT_11 (microphone hears a very loud sound). Writes scenes/shot_11_v2.blend; replaces nothing.

Run:  blender --background --python scripts/stage_shot_11_v2.py -- <project_dir> [--blocking OUT_DIR]

Fixes found in scripts/stage_shot_11.py (small phone in an empty dark frame):
  * camera 0.9-1.8 m from a 0.15 m phone
  * the sound ripple asset named in the shot plan was never appended (an empty stood in for it)
  * CLEAN_RENDER_QA_PASSED set without QA
This version: phone_exterior_v2 + the sound ripple from fx_schematics_v2 placed under ANCHOR_MicHole (the phone
asset's documented anchor), profile-macro from below/front with a slow dolly-push to the mic hole (camera brief).
Timed to the VO (timeline frame f <-> (f-1)/30 s): "mendengar" 39.48 s, "keras" 40.88 s; the rings collapse onto the
hole twice. Ripples are an illustrative drawing aid for sound, not a visible thing (claim crash-05).
Frames 1166-1239, 30 fps, 1080x1920, Eevee, no overlays.
"""
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:]
PROJECT = Path(argv[0]).resolve()
BLOCKING = Path(argv[argv.index("--blocking") + 1]) if "--blocking" in argv else None
ASSETS, SCENES = PROJECT / "assets", PROJECT / "scenes"
F0, F1 = 1166, 1239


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


append("phone_exterior", ["ASSET_Phone"])
append("fx_schematics", ["ASSET_FX_SoundRipple"])
with bpy.data.libraries.load(str(ASSETS / "preview_lighting.blend"), link=False) as (df, dt):
    dt.collections = ["PREVIEW_LightRig"]
sc.collection.children.link(dt.collections[0])
w = bpy.data.worlds.new("World_Shot11_v2")
w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.02, 0.04, 0.08, 1)
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
sc.world = w

D = bpy.data.objects
bpy.context.view_layer.update()
mic = D["ANCHOR_MicHole"].matrix_world.translation.copy()
ripple = D["FXSOUND_Root"]
ripple.matrix_world = Matrix.Translation(mic + Vector((0, 0, -0.006)))
D["PHONE_Root"]["screen_glow"] = 0.0


def key(obj, prop, fv, constant_at=()):
    for f, v in fv:
        obj[prop] = float(v)
        obj.keyframe_insert(f'["{prop}"]', frame=f)


# two collapses onto the hole; the jump back to wide rings happens in one frame (rings start again outside)
c0, c1, c2 = fr(39.45), fr(40.4), fr(41.25)
key(ripple, "phase", [(F0, 0.0), (c0, 0.0), (c1, 1.0), (c1 + 1, 0.0), (min(c2, F1), 1.0), (F1, 1.0)])
key(ripple, "strength", [(F0, 0.0), (c0 - 3, 0.0), (c0, 1.1), (fr(40.85), 1.1), (fr(40.95), 1.7), (F1, 1.7)])
for ring in [o for o in D if o.name.startswith("FXSOUND_Ring_")]:  # rings appear only when the sound starts
    for f, hidden in ((F0, True), (c0 - 3, False)):
        ring.hide_render = hidden
        ring.keyframe_insert("hide_render", frame=f)

cam = bpy.data.objects.new("CAM_SHOT_11", bpy.data.cameras.new("CAM_SHOT_11"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.lens = 50
cam.data.clip_start, cam.data.clip_end = 0.002, 5
d = Vector((0.20, -0.42, -0.88)).normalized()  # from below and in front of the bottom edge
for f, dist, look in ((F0, 0.13, Vector((0.006, 0, 0.004))), (F1, 0.055, Vector((0.0, 0, -0.002)))):
    tgt = mic + look
    cam.location = tgt + d * dist
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)
sc["shot_id"], sc["repair_of"], sc["CLEAN_RENDER_QA_PASSED"] = "SHOT_11", "scenes/shot_11.blend", False

if BLOCKING:
    BLOCKING.mkdir(parents=True, exist_ok=True)
    sc.render.resolution_percentage, sc.eevee.taa_render_samples = 50, 24
    for f in (1168, 1192, 1205, 1215, 1228, 1238):
        sc.frame_set(f)
        sc.render.filepath = str(BLOCKING / f"shot11_v2_f{f}.png")
        bpy.ops.render.render(write_still=True)
    print("BLOCKING_DONE")
else:
    bpy.ops.wm.save_as_mainfile(filepath=str(SCENES / "shot_11_v2.blend"), check_existing=False)
    print("SAVED", SCENES / "shot_11_v2.blend")
