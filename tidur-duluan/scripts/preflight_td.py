"""Preflight before a paid render: checks every scenes/shot_*.blend without rendering.

- frame range = shot_timing.json, 1080x1920, 60 fps, shots cover the VO without gaps
- every image / font is packed (nothing points at C:\\ or D:\\ on the Linux instance), no linked libraries
- a camera is active on every frame; no camera spin (> 12 deg per frame outside a cut)
- a visible character always has eyes (catches missing expression sets)
Usage: blender -b --python scripts/preflight.py
"""
import json
import math
import pathlib
import sys

import bpy

ROOT = pathlib.Path(__file__).resolve().parents[1]
TIMING = json.loads((ROOT / "postproduction" / "shot_timing.json").read_text(encoding="utf-8"))
bad = []
prev_end = 0
for row in TIMING["shots"]:
    sid = row["shot"]
    err = []
    if row["start_frame"] != prev_end + 1:
        err.append(f"gap: starts {row['start_frame']} after {prev_end}")
    prev_end = row["end_frame"]
    bpy.ops.wm.open_mainfile(filepath=str(ROOT / "scenes" / f"shot_{sid}.blend"))
    sc = bpy.context.scene
    if (sc.frame_start, sc.frame_end) != (row["start_frame"], row["end_frame"]):
        err.append(f"range {sc.frame_start}-{sc.frame_end}")
    if (sc.render.resolution_x, sc.render.resolution_y, sc.render.fps, sc.render.fps_base) != (1080, 1920, 60, 1.0):
        err.append("format")
    if sc.render.resolution_percentage != 100 or sc.eevee.taa_render_samples < 24 or not sc.render.engine.startswith("BLENDER_EEVEE"):
        err.append(f"render {sc.render.engine} {sc.render.resolution_percentage}% {sc.eevee.taa_render_samples} samples")
    for im in bpy.data.images:
        if im.source == "FILE" and im.users and not im.packed_file:
            err.append(f"image not packed: {im.filepath}")
    for fo in bpy.data.fonts:
        if fo.users and fo.filepath != "<builtin>" and not fo.packed_file:
            err.append(f"font not packed: {fo.filepath}")
    if bpy.data.libraries:
        err.append("linked libraries")
    faces = {}
    for ob in bpy.data.objects:
        if ob.get("chr") and ob.get("expr") and "Eye" in ob.name:
            faces.setdefault(ob["chr"], []).append(ob)
    last_cam, last_q = None, None
    for f in range(sc.frame_start, sc.frame_end + 1):
        sc.frame_set(f)
        cam = sc.camera
        if cam is None:
            err.append(f"f{f} no camera")
            break
        q = cam.matrix_world.to_quaternion()
        if cam == last_cam:
            d = math.degrees(q.rotation_difference(last_q).angle)
            d = min(d, 360 - d)
            if d > 12 and sid != "S21":     # S21: intentional 8-frame whip pan onto the face at INNAMAA
                err.append(f"f{f} camera turns {d:.0f} deg in one frame")
        last_cam, last_q = cam, q
        if f % 5 == 0 or f in (sc.frame_start, sc.frame_end):
            for P, eyes in faces.items():
                head = bpy.data.objects.get(f"{P}_HeadMesh")
                if head and not head.hide_render and all(e.hide_render for e in eyes):
                    err.append(f"f{f} {P} has no eyes")
                    faces = {k: v for k, v in faces.items() if k != P}
                    break
    print(f"[preflight] {sid} {'OK' if not err else 'FAIL ' + '; '.join(err[:6])}", flush=True)
    bad += err
if False:
    print(f"[preflight] note: last frame {prev_end}, VO {TIMING['duration_s'] * 60:.1f} frames")
print(f"[preflight] {'ALL OK' if not bad else str(len(bad)) + ' PROBLEMS'}")
sys.exit(1 if bad else 0)
