"""Compare reports/polish_baseline.json (v1) with reports/polish_after_inventory.json (v2) -> reports/polish_validation.json"""
import json
from pathlib import Path
b = json.loads(Path("reports/polish_baseline.json").read_text(encoding="utf-8"))
a = json.loads(Path("reports/polish_after_inventory.json").read_text(encoding="utf-8"))
out, ok_all = {}, True
for k, B in b.items():
    A = a[k]; r = {"errors": [], "notes": []}
    miss = [o for o in B["objects"] if o not in A["objects"]]
    if miss: r["errors"].append(f"missing objects: {miss[:10]} (+{max(0, len(miss)-10)})")
    for o, info in B["objects"].items():
        if o in A["objects"] and (A["objects"][o]["parent"], A["objects"][o]["parent_bone"]) != (info["parent"], info["parent_bone"]):
            r["errors"].append(f"parent changed: {o}")
    if B["roots"] != A["roots"]: r["errors"].append(f"roots differ {set(B['roots']) ^ set(A['roots'])}")
    if B["anchors"] != A["anchors"]: r["errors"].append(f"anchors differ {set(B['anchors']) ^ set(A['anchors'])}")
    for ck, ci in B["controls"].items():
        ai = A["controls"].get(ck)
        if not ai or (ai["min"], ai["max"], ai["value"]) != (ci["min"], ci["max"], ci["value"]):
            r["errors"].append(f"control changed: {ck} {ci} -> {ai}")
    extra = sorted(set(A["controls"]) - set(B["controls"]))
    if extra: r["notes"].append(f"new info properties (not controls of old assets): {extra}")
    n_cmp = n_diff = 0; diffs = []
    for ck, vals in B["tests"].items():
        for v, samp in vals.items():
            av = A["tests"].get(ck, {}).get(v)
            if av is None:
                r["errors"].append(f"test missing {ck}={v}"); continue
            for key, val in samp.items():
                n_cmp += 1
                if av.get(key) != val:
                    n_diff += 1
                    if len(diffs) < 8: diffs.append(f"{ck}={v} {key}: {val} -> {av.get(key)}")
    if n_diff: r["errors"].append(f"{n_diff}/{n_cmp} control-test values differ: {diffs}")
    r.update({"control_tests": len(B["tests"]), "compared_values": n_cmp, "differing_values": n_diff,
              "objects_before": B["object_count"], "objects_after": A["object_count"],
              "triangles_before": B["triangles"], "triangles_after": A["triangles"],
              "status": "PASS" if not r["errors"] else "FAIL"})
    ok_all &= not r["errors"]
    out[k] = r
    print(k, r["status"], f"tests={len(B['tests'])} values={n_cmp} diff={n_diff} obj {B['object_count']}->{A['object_count']} tris {B['triangles']}->{A['triangles']}", r["errors"][:3])
Path("reports/polish_validation.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print("ALL", "PASS" if ok_all else "FAIL")
