"""Check that every scenes/shot_*.blend is ready for the vast.ai batch (tools/vast_render): self-contained,
Eevee, 1080x1920 @100%, 60 fps, final samples, frame range = shot_plan. Writes reports/render_ready.json.
Usage: blender -b --factory-startup --python scripts/check_render_ready.py"""
import json
import pathlib

import bpy

PROJECT = pathlib.Path(__file__).resolve().parents[1]
plan = json.loads((PROJECT / "shot_plan.json").read_text(encoding="utf-8"))
rows, bad = [], 0
for s in plan["shots"]:
    f = PROJECT / "scenes" / f"shot_{s['id']}.blend"
    bpy.ops.wm.open_mainfile(filepath=str(f))
    sc = bpy.context.scene; r = sc.render
    ext = [i.filepath for i in bpy.data.images if i.source in ("FILE", "SEQUENCE", "MOVIE") and i.filepath and not i.packed_file]
    n = sc.frame_end - sc.frame_start + 1
    row = {"id": s["id"], "frames": n, "plan_frames": s["end_frame"] - s["start_frame"] + 1,
           "engine": r.engine, "res": [r.resolution_x, r.resolution_y, r.resolution_percentage],
           "fps": r.fps / r.fps_base, "samples": sc.eevee.taa_render_samples, "camera": sc.camera.name if sc.camera else None,
           "libraries": [l.filepath for l in bpy.data.libraries], "external_images": ext}
    row["ok"] = (row["frames"] == row["plan_frames"] and r.engine.startswith("BLENDER_EEVEE")
                 and row["res"] == [1080, 1920, 100] and row["fps"] == 60 and row["samples"] >= 32
                 and row["camera"] and not row["libraries"])
    bad += not row["ok"]; rows.append(row)
    print("READY" if row["ok"] else "NOT_READY", s["id"], n, row["samples"], row["res"], len(ext))
total = sum(x["frames"] for x in rows)
out = PROJECT / "reports" / "render_ready.json"
out.write_text(json.dumps({"shots": len(rows), "not_ready": bad, "total_frames": total, "rows": rows}, indent=1), encoding="utf-8")
print("SUMMARY", len(rows), "shots", total, "frames", bad, "not ready")
