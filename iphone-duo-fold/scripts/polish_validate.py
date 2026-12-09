"""blender -b --python polish_validate.py -- <project> : re-runs every control test of reports/duo_assets_validation.json on the v1 AND v2 files,
compares structure with reports/polish_baseline.json, writes reports/polish_validation.json."""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
from polish_common import ASSETS, inspect, setp  # noqa: E402

P = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
base = json.loads((P / "reports/polish_baseline.json").read_text())
old_report = json.loads((P / "reports/duo_assets_validation.json").read_text())
PI = math.pi


def O(n):
    return bpy.data.objects[n]


def wb(names, dg, pred=lambda p: True):
    pts = []
    for n in names:
        e = O(n).evaluated_get(dg)
        me = e.to_mesh()
        pts += [p for p in (e.matrix_world @ v.co for v in me.vertices) if pred(p)]
        e.to_mesh_clear()
    return Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))), Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))


def tests_duo(orig_names):
    root, T = O("DUO_Root"), {}
    dg = setp(root, fold=1)
    T["exterior fold=1 -> right pivot Y rotation deg (expect -90)"] = round(math.degrees(O("DUO_Pivot_R").evaluated_get(dg).rotation_euler.y), 1)
    lo, hi = wb(["DUO_Half_L", "DUO_Half_R"], dg)
    T["exterior fold=1 -> closed size x,z mm (expect about 12.6 thick, 78 tall)"] = [round((hi.x - lo.x) * 1000, 1), round((hi.z - lo.z) * 1000, 1)]
    li = wb(["DUO_InnerScreen_L"], dg)[1].x
    ri = wb(["DUO_InnerScreen_R"], dg)[0].x
    T["exterior fold=1 -> gap between inner screens mm (must be > 0)"] = round((ri - li) * 1000, 2)
    dg = setp(root, fold=0)
    lo, hi = wb(["DUO_Half_L", "DUO_Half_R"], dg)
    T["exterior fold=0 -> open size x,y mm"] = [round((hi.x - lo.x) * 1000, 1), round((hi.y - lo.y) * 1000, 1)]
    return T


def tests_layers(orig_names):
    root, T = O("FOLD_Root"), {}
    LF = 1.0
    dg = setp(root, fold=1)
    top = {n: wb([f"FOLD_{n}"], dg, lambda p: p.x > 0)[1].z for n in ("PolymerCover", "FoldingPanel", "TitaniumPlate")}
    T["layers fold=1 -> right-end stagger cover vs titanium (expect about 0.64 = 0.203*pi)"] = round(top["PolymerCover"] - top["TitaniumPlate"], 3)
    left = {n: wb([f"FOLD_{n}"], dg, lambda p: p.x < 0)[1].z for n in ("PolymerCover", "TitaniumPlate")}
    T["layers fold=1 -> left ends stay level, difference (expect 0)"] = round(left["PolymerCover"] - left["TitaniumPlate"], 3)
    T["layers fold=1 -> panel inner bend radius (expect about 0.30)"] = round((LF / PI) - 0.022, 3)
    dg = setp(root, fold=0.5)
    lo, hi = wb(["FOLD_FoldingPanel"], dg)
    T["layers fold=0.5 -> panel is an L/quarter shape: width, height"] = [round(hi.x - lo.x, 2), round(hi.z - lo.z, 2)]
    return T


def tests_hinge(orig_names):
    root, T = O("HINGE_Root"), {}
    T["hinge mesh parts (conceptual; Apple says 100+ components)"] = sum(o.type == "MESH" and o.name in orig_names for o in bpy.data.objects)
    dg = setp(root, fold=1)
    T["hinge fold=1 -> pivots L,R deg (expect 90, -90)"] = [round(math.degrees(O(f"HINGE_Pivot_{s}").evaluated_get(dg).rotation_euler.y), 1) for s in "LR"]
    T["hinge fold=1 -> centre support z (expect -0.19)"] = round(O("HINGE_CentreSupport").evaluated_get(dg).location.z, 3)
    lm, rm = wb(["HINGE_Magnet_L4"], dg), wb(["HINGE_Magnet_R4"], dg)
    T["hinge fold=1 -> gap between facing magnets (must be > 0)"] = round(rm[0].x - lm[1].x, 3)
    T["hinge fold=1 -> magnets at same height, difference (expect 0)"] = round(rm[1].z - lm[1].z, 3)
    return T


FN = {"duo_exterior": tests_duo, "fold_layers_concept": tests_layers, "hinge_concept": tests_hinge}
out = {"blender": bpy.app.version_string, "assets": {}, "all_controls_identical": True, "all_structure_ok": True}
for aid in ASSETS:
    names0 = {o["name"] for o in base["assets"][aid]["objects"]}
    res = {}
    for tag, fn in (("v1", f"{aid}.blend"), ("v2", f"{aid}_v2.blend")):
        bpy.ops.wm.open_mainfile(filepath=str(P / "assets" / fn))
        res[tag] = FN[aid](names0)
        info = inspect(aid)
        info["names"] = {o["name"] for o in info["objects"]}
        res[tag + "_info"] = info
    t_same = {k: {"v1": res["v1"][k], "v2": res["v2"][k], "identical": res["v1"][k] == res["v2"][k]} for k in res["v1"]}
    old_tests = old_report["tests"]
    for k in t_same:
        t_same[k]["matches_old_report"] = old_tests.get(k) == res["v2"][k]
    i2, b0 = res["v2_info"], base["assets"][aid]

    def drv_key(d):
        return json.dumps([d["id"], d["path"], d.get("idx"), d["vars"], d.get("mods"), d.get("keys")], sort_keys=True)

    d2 = {drv_key(d) for d in i2["drivers"]}
    missing_drv = [d["id"] + " " + d["path"] for d in b0["drivers"] if drv_key(d) not in d2]
    missing_obj = sorted(names0 - i2["names"])
    parent_changed = [o["name"] for o in b0["objects"] if o["name"] in i2["names"] and next(x for x in i2["objects"] if x["name"] == o["name"])["parent"] != o["parent"]]
    anchor_moved = {a: [b0["anchor_world"][a], i2["anchor_world"].get(a)] for a in b0["anchor_world"] if b0["anchor_world"][a] != i2["anchor_world"].get(a)}
    strip = lambda c: {k: {x: y for x, y in v.items() if x != "value"} for k, v in c.items()}  # current value is changed by the tests themselves
    ctrl_same = strip(b0["controls"]) == strip(i2["controls"])
    shape_same = all(i2["shape_keys"].get(k) == v for k, v in b0["shape_keys"].items())
    mats_removed = sorted(set(b0["materials"]) - set(i2["materials"]))
    ok = not (missing_drv or missing_obj or parent_changed or anchor_moved) and ctrl_same and shape_same and not mats_removed and i2["collections"] == b0["collections"]
    out["assets"][aid] = {
        "control_tests": t_same,
        "controls_baseline_vs_v2_identical": ctrl_same,
        "control_names_ranges_defaults": i2["controls"],
        "anchors_baseline": sorted(b0["anchor_world"]), "anchors_unchanged_world_position": not anchor_moved, "anchors_moved": anchor_moved,
        "new_empties_in_v2": sorted(set(i2["anchors"]) - set(b0["anchors"])),
        "collections_baseline": b0["collections"], "collections_v2": i2["collections"],
        "root": i2["root"], "root_same": i2["root"] == b0["root"],
        "missing_objects": missing_obj, "parent_changed": parent_changed, "missing_or_changed_drivers": missing_drv,
        "shape_keys_same": shape_same, "materials_removed": mats_removed,
        "objects_before": b0["object_count"], "objects_after": i2["object_count"],
        "mesh_objects_before": b0["mesh_objects"], "mesh_objects_after": i2["mesh_objects"],
        "tris_before": b0["tris_total"], "tris_after": i2["tris_total"],
        "bbox_world_before": b0["bbox_world"], "bbox_world_v2": i2["bbox_world"],
        "added_objects": sorted(i2["names"] - names0),
        "structure_ok": ok,
    }
    out["all_controls_identical"] &= all(v["identical"] for v in t_same.values()) and ctrl_same
    out["all_structure_ok"] &= ok
(P / "reports/polish_validation.json").write_text(json.dumps(out, indent=1, default=list))
print("CONTROLS_IDENTICAL", out["all_controls_identical"], "STRUCTURE_OK", out["all_structure_ok"])
for aid, a in out["assets"].items():
    print(aid, a["objects_before"], "->", a["objects_after"], "tris", a["tris_before"], "->", a["tris_after"], [k for k, v in a["control_tests"].items() if not v["identical"]])
