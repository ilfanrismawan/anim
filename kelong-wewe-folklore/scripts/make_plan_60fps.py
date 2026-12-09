"""Derive postproduction/shot_plan_60fps.json (cumulative 60-fps frames) from shot_plan.json for the CapCut handoff tools.
shot_plan.json stays the timing source of truth (same seconds). Usage: python scripts/make_plan_60fps.py"""
import json
import pathlib

P = pathlib.Path(__file__).resolve().parents[1]
plan = json.loads((P / "shot_plan.json").read_text(encoding="utf-8-sig"))
f = 1
for s in plan["shots"]:
    n = round(s["duration_s"] * 60)
    s["start_frame"], s["end_frame"] = f, f + n - 1
    f += n
    s["source_video"] = "clips/" + s["id"] + ".mp4"
    s["source_sequence"] = "renders/final/" + s["id"] + "/f####.png"
plan["fps"] = 60
plan["total_frames"] = f - 1
plan["note_60fps"] = "Turunan shot_plan.json untuk handoff CapCut 60 fps. Sumber timing tetap shot_plan.json (detik sama)."
out = P / "postproduction" / "shot_plan_60fps.json"
out.write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
print("total frames", f - 1, "->", out)
