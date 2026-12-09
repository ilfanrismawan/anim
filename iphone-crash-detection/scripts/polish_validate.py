"""Polish phase: compare baseline vs v2 inventories and control tests -> reports/polish_validation.json

Run:  python scripts/polish_validate.py <project_dir> <after_inventory_json>
Plain Python (no Blender). Reads reports/polish_baseline.json, reports/polish_controls_before.json,
reports/polish_controls_after.json, and the earlier phase reports for the original Blender 5.3 numbers.
"""
import json
import re
import sys
from pathlib import Path

PROJECT, AFTER = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
R = PROJECT / "reports"
base = json.loads((R / "polish_baseline.json").read_text(encoding="utf-8"))["files"]
after = json.loads(AFTER.read_text(encoding="utf-8"))["files"]
cb = json.loads((R / "polish_controls_before.json").read_text(encoding="utf-8"))["tests"]
ca = json.loads((R / "polish_controls_after.json").read_text(encoding="utf-8"))["tests"]
IDX = {"31": "Emission Strength", "4": "Alpha"}

# original numbers as written by the earlier phase reports (Blender 5.3)
orig = {}
m = json.loads((R / "master_assets_validation.json").read_text(encoding="utf-8"))["assets"]
for stem, e in m.items():
    for k, v in e["control_tests"].items():
        orig[f"{stem}: {k}"] = v
mech = json.loads((R / "mechanism_assets_validation.json").read_text(encoding="utf-8"))["assets"]
short = {"sensor_accel_concept": "sensor_accel", "sensor_gyro_concept": "sensor_gyro", "sensor_baro_concept": "sensor_baro"}
for stem, e in mech.items():
    for k, v in e["control_tests"].items():
        orig[f"{short.get(stem, stem)}: {k}"] = v
orig["phone_interior_concept: fits_inside_phone_shell"] = mech["phone_interior_concept"]["fits_inside_phone_shell"]
orig.update(json.loads((R / "support_assets_validation.json").read_text(encoding="utf-8"))["tests"])


def norm_path(p):
    return re.sub(r"inputs\[(\d+)\]", lambda mm: f'inputs["{IDX.get(mm.group(1), mm.group(1))}"]', p)


def dkey(d):
    return (d["owner"], norm_path(d["path"]), d["index"], tuple((v["name"], v["type"], tuple((t["id"], t["path"]) for t in v["targets"])) for v in d["vars"]),
            tuple(d["modifiers"]), d["keyframes"])


out = {"blender_used": "5.2.3 LTS (originals were written by 5.3; see notes)", "files": {}, "control_tests": {}, "summary": {}}
all_ok = True
for rel, b in base.items():
    a = after.get(rel, {})
    if "missing" in a or not a:
        out["files"][rel] = {"polished": False, "reason": "no _v2 file (intentionally not polished)"}
        continue
    e = {"polished": True, "v2_file": a["file"]}
    e["anchors_compared"] = {n: {"before": b["anchors"][n], "after": a["anchors"].get(n), "same": b["anchors"][n] == a["anchors"].get(n)} for n in b["anchors"]}
    e["controls_compared"] = {n: {"before": {k: b["controls"][n][k] for k in ("min", "max", "default")},
                                  "after": {k: a["controls"].get(n, {}).get(k) for k in ("min", "max", "default")}} for n in b["controls"]}
    for n, v in e["controls_compared"].items():
        v["same"] = v["before"] == v["after"]
    e["controls_added"] = sorted(set(a["controls"]) - set(b["controls"]))
    e["collections_same_names"] = sorted(b["collections"]) == sorted(a["collections"])
    e["collection_members_removed"] = {c: sorted(set(m) - set(a["collections"].get(c, []))) for c, m in b["collections"].items() if set(m) - set(a["collections"].get(c, []))}
    db, da = {dkey(d) for d in b["drivers"]}, {dkey(d) for d in a["drivers"]}
    e["drivers_before"], e["drivers_after"] = len(db), len(da)
    e["drivers_missing_after"] = [list(k[:3]) for k in sorted(db - da)]
    e["drivers_added"] = [list(k[:3]) for k in sorted(da - db)]
    e["drivers_repointed_by_socket_name"] = sum(1 for d in b["drivers"] if re.search(r"inputs\[\d+\]", d["path"]) and d["owner"].startswith("MAT:"))
    e["shape_keys_same"] = b["shape_keys"] == a["shape_keys"]
    e["objects"] = {"before": b["object_count"], "after": a["object_count"]}
    e["triangles_render"] = {"before": b["tris_render"], "after": a["tris_render"], "under_300k": a["tris_render"] < 300000}
    e["bbox_size"] = {"before": b.get("bbox_size"), "after": a.get("bbox_size")}
    e["ok"] = (all(v["same"] for v in e["anchors_compared"].values()) and all(v["same"] for v in e["controls_compared"].values())
               and not e["controls_added"] and e["collections_same_names"] and not e["collection_members_removed"]
               and not e["drivers_missing_after"] and e["shape_keys_same"] and e["triangles_render"]["under_300k"])
    all_ok &= e["ok"]
    out["files"][rel] = e

ident = True
for k, v in ca.items():
    o = orig.get(k.split(": ", 1)[1] if k not in orig and ": " in k and k.split(": ", 1)[1] in orig else k)
    rec = {"original_report_5_3": o, "originals_in_5_2": cb.get(k), "v2_in_5_2": v}
    if o is not None:
        rec["v2_equals_original_report"] = v == o
        ident &= v == o
    else:
        rec["v2_equals_originals_in_5_2"] = v == cb.get(k)
        rec["note"] = "check added in polish phase (not in earlier reports)"
    out["control_tests"][k] = rec
out["summary"] = {"structure_ok_all_files": all_ok, "all_old_control_tests_identical_to_original_reports": ident,
                  "tests_compared_with_original_reports": sum("v2_equals_original_report" in r for r in out["control_tests"].values())}
out["notes"] = [
    "Originals were saved by Blender 5.3; only 5.2.3 is installed here. In 5.2.3 the original files' material drivers "
    "(inputs[31], inputs[4]) hit the wrong Principled socket, so emission tests on the ORIGINAL files give wrong numbers in 5.2 "
    "(column originals_in_5_2). The v2 files address the same sockets by name, so they match the 5.3 report numbers.",
    "Controlling property, target socket, generator offset/gain and clamps are unchanged; only the path text changed from index to name.",
    "drivers_added lists the stop-marker drivers in fx_schematics_v2 (same rule as FXGPS_Dot_14).",
]
(R / "polish_validation.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
print("structure ok:", all_ok, "| control tests identical to original reports:", ident, "|", out["summary"]["tests_compared_with_original_reports"], "compared")
for rel, e in out["files"].items():
    if e.get("polished"):
        print(rel, "ok" if e["ok"] else "PROBLEM", e["objects"], e["triangles_render"], "drv+", len(e["drivers_added"]), "drv-", len(e["drivers_missing_after"]))
for k, r in out["control_tests"].items():
    if r.get("v2_equals_original_report") is False:
        print("MISMATCH", k, r)
