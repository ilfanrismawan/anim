"""Polish phase helper: headless inventory of asset .blend files (read-only).

Run:  blender --background --python scripts/polish_inspect.py -- <project_dir> <out_json> [suffix]
  suffix ""   -> inspects the manifest's original files  (baseline)
  suffix "_v2" -> inspects assets/<stem>_v2.blend           (after polish)

Records per file: collections, objects (type, parent, location), roots, anchors, control properties with
their UI ranges, drivers, shape keys, world bounding box and evaluated triangle count. Never saves a .blend.
"""
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
PROJECT, OUT = Path(argv[0]).resolve(), Path(argv[1])
SUFFIX = argv[2] if len(argv) > 2 else ""
manifest = json.loads((PROJECT / "asset_manifest.json").read_text(encoding="utf-8"))
files = {}
for a in manifest["assets"]:
    if a.get("phase") == "polish":
        continue
    files.setdefault(a["path"], []).append(a)


def r(v, n=5):
    return [round(x, n) for x in v]


def drivers_of(idb, label):
    out = []
    ad = getattr(idb, "animation_data", None)
    if not ad:
        return out
    for fc in ad.drivers:
        d = fc.driver
        out.append({"owner": label, "path": fc.data_path, "index": fc.array_index, "type": d.type,
                    "vars": [{"name": v.name, "type": v.type,
                              "targets": [{"id": t.id.name if t.id else None, "path": t.data_path} for t in v.targets]} for v in d.variables],
                    "modifiers": [m.type for m in fc.modifiers], "keyframes": len(fc.keyframe_points)})
    return out


result = {"blender": bpy.app.version_string, "suffix": SUFFIX, "files": {}}
for rel, entries in files.items():
    path = PROJECT / rel
    if SUFFIX:
        path = path.with_name(path.stem + SUFFIX + ".blend")
    if not path.is_file():
        result["files"][rel] = {"missing": str(path)}
        continue
    bpy.ops.wm.open_mainfile(filepath=str(path))
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    info = {"file": str(path.relative_to(PROJECT)).replace("\\", "/"), "asset_ids": [e["id"] for e in entries],
            "collections": {}, "objects": {}, "controls": {}, "drivers": [], "shape_keys": {}, "anchors": {}}
    for c in bpy.data.collections:
        info["collections"][c.name] = sorted(o.name for o in c.all_objects)
    tris_total, pts = 0, []
    for o in bpy.data.objects:
        e = {"type": o.type, "parent": o.parent.name if o.parent else None, "loc": r(o.location), "hide_render": o.hide_render}
        if o.type == "MESH":
            ev = o.evaluated_get(dg)
            me = ev.to_mesh()
            me.calc_loop_triangles()
            e["tris"] = len(me.loop_triangles)
            e["materials"] = [m.name if m else None for m in o.data.materials]
            ev.to_mesh_clear()
            if not o.hide_render:
                tris_total += e["tris"]
                pts += [ev.matrix_world @ Vector(c) for c in ev.bound_box]
        info["objects"][o.name] = e
        info["drivers"] += drivers_of(o, f"OB:{o.name}")
        if o.type == "MESH" and o.data.shape_keys:
            sk = o.data.shape_keys
            info["shape_keys"][o.name] = [{"name": k.name, "min": k.slider_min, "max": k.slider_max} for k in sk.key_blocks]
            info["drivers"] += drivers_of(sk, f"KEY:{o.name}")
        for k in o.keys():
            if k.startswith("_") or k in ("cycles",):
                continue
            try:
                ui = o.id_properties_ui(k).as_dict()
            except Exception:
                ui = {}
            info["controls"][f"{o.name}.{k}"] = {"value": o[k] if isinstance(o[k], (int, float)) else str(o[k]),
                                                   "min": ui.get("min"), "max": ui.get("max"), "default": ui.get("default")}
    for m in bpy.data.materials:
        if m.node_tree:
            info["drivers"] += drivers_of(m.node_tree, f"MAT:{m.name}")
    for e in entries:
        for key, name in (e.get("anchors") or {}).items():
            n = name.split(" ")[0]
            if "<" in n:
                continue
            o = bpy.data.objects.get(n)
            info["anchors"][n] = None if o is None else {"world": r(o.matrix_world.translation), "rot": r(o.rotation_euler, 4)}
    if pts:
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        info["bbox_min"], info["bbox_max"], info["bbox_size"] = r(lo, 4), r(hi, 4), r(hi - lo, 4)
    info["object_count"] = len(bpy.data.objects)
    info["mesh_count"] = sum(o.type == "MESH" for o in bpy.data.objects)
    info["tris_render"] = tris_total
    info["driver_count"] = len(info["drivers"])
    info["materials"] = sorted(m.name for m in bpy.data.materials)
    result["files"][rel] = info

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
print("INSPECT_DONE", len(result["files"]), OUT)
