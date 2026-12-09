"""Inventory + control sweep for one .blend; merges a record into OUT.json under the file stem with '_v2' stripped.

blender -b assets/X.blend --python scripts/polish_inspect.py -- OUT.json
Record: objects (type, parent, bbox dims), roots, anchors, controls (value, min, max), drivers (data_path, var target),
triangles, and control tests: for every control on a *_Root object, set 0 / 0.5 / 1 (scaled to its UI range) and store
world translation + scale of every driven object and the value of every driven material socket.
"""
import json, re, sys
from pathlib import Path
import bpy

out = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
stem = Path(bpy.data.filepath).stem
key = stem[:-3] if stem.endswith("_v2") else stem
R = lambda v: [round(x, 5) for x in v]

objs = {}
for o in bpy.data.objects:
    objs[o.name] = {"type": o.type, "parent": o.parent.name if o.parent else "", "parent_bone": o.parent_bone, "dims": R(o.dimensions)}
roots = sorted(o.name for o in bpy.data.objects if o.name.endswith("_Root"))
anchors = sorted(o.name for o in bpy.data.objects if o.name.startswith(("ANCHOR_", "CAM_Target")))
controls = {}
for o in bpy.data.objects:
    for p in o.keys():
        if isinstance(o[p], (int, float)) and not p.startswith("_"):
            try:
                ui = o.id_properties_ui(p).as_dict()
            except Exception:
                continue
            controls[f"{o.name}.{p}"] = {"value": round(float(o[p]), 5), "min": ui.get("min"), "max": ui.get("max")}
drivers, driven = [], []
def scan(idb, label):
    ad = getattr(idb, "animation_data", None)
    if not ad:
        return
    for fc in ad.drivers:
        tg = [f"{t.id.name if t.id else None}{t.data_path}" for v in fc.driver.variables for t in v.targets]
        drivers.append({"owner": label, "path": fc.data_path, "index": fc.array_index, "targets": tg})
        driven.append((idb, fc.data_path, fc.array_index, label))
for o in bpy.data.objects:
    scan(o, "OB:" + o.name)
    if o.type in ("CURVE", "LIGHT") and o.data:
        scan(o.data, "DATA:" + o.data.name)
for m in bpy.data.materials:
    if m.node_tree:
        scan(m.node_tree, "MAT:" + m.name)
for w in bpy.data.worlds:
    if w.node_tree:
        scan(w.node_tree, "WORLD:" + w.name)
tris = sum(sum(len(p.vertices) - 2 for p in me.polygons) for me in bpy.data.meshes if me.users)


def norm(idb, path):
    """Principled socket by index -> by name, so v1 (index) and v2 (name) keys compare."""
    m = re.match(r'nodes\["(.+?)"\]\.inputs\[(\d+)\]\.default_value', path)
    if m and hasattr(idb, "nodes"):
        n = idb.nodes.get(m.group(1))
        if n is not None and n.type == "BSDF_PRINCIPLED":
            return f'nodes["{m.group(1)}"].inputs["{n.inputs[int(m.group(2))].name}"].default_value'
    return path


def sample():
    bpy.context.view_layer.update()
    res = {}
    for idb, path, idx, label in driven:
        try:
            val = idb.path_resolve(path)
            try:
                val = val[idx] if hasattr(val, "__len__") and not isinstance(val, str) else val
            except Exception:
                pass
            res[f"{label}:{norm(idb, path)}[{idx}]"] = round(float(val), 4)
        except Exception as e:
            res[f"{label}:{norm(idb, path)}[{idx}]"] = f"ERR {type(e).__name__}"
    for o in bpy.data.objects:
        if o.type in ("MESH", "EMPTY", "CURVE"):
            res["WT:" + o.name] = R(o.matrix_world.translation) + R(o.matrix_world.to_scale())
    return res


tests = {}
for ck, info in controls.items():
    ob_name, prop = ck.split(".", 1)
    ob = bpy.data.objects[ob_name]
    lo = info["min"] if info["min"] is not None else 0.0
    hi = info["max"] if info["max"] is not None else 1.0
    if hi - lo > 50:  # angle-like ranges: test -90/0/90
        vals = [-90.0, 0.0, 90.0]
    else:
        vals = [lo, lo + (hi - lo) * 0.5, hi] if hi - lo <= 1.0001 else [0.0, 0.5, 1.0]
    orig = ob[prop]
    tests[ck] = {}
    for v in vals:
        ob[prop] = float(v)
        ob.update_tag()  # without this, drivers reading the custom property are NOT re-evaluated
        bpy.context.scene.frame_set(bpy.context.scene.frame_current)
        tests[ck][str(v)] = sample()
    ob[prop] = orig
    ob.update_tag()
bpy.context.view_layer.update()
rec = {"file": bpy.data.filepath, "objects": objs, "roots": roots, "anchors": anchors, "controls": controls, "drivers": drivers,
       "triangles": tris, "object_count": len(objs), "tests": tests}
data = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
data[key] = rec
out.write_text(json.dumps(data, indent=0), encoding="utf-8")
print("INSPECT", key, len(objs), "objects", tris, "tris", len(controls), "controls", len(drivers), "drivers")
