"""Reopen an asset .blend headless and dump roots, anchors, custom-prop controls, driver count, frame-scrub determinism."""
import bpy, json, sys
out = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
info = {"file": bpy.data.filepath, "blender": bpy.app.version_string, "engine": sc.render.engine,
        "collections": [c.name for c in bpy.data.collections], "objects": len(bpy.data.objects),
        "meshes": sum(1 for o in bpy.data.objects if o.type == "MESH"),
        "anchors": sorted(o.name for o in bpy.data.objects if o.name.startswith("ANCHOR_")),
        "roots": [o.name for o in bpy.data.objects if o.parent is None and o.type == "EMPTY"],
        "controls": {}, "drivers": 0, "missing_material": [], "issues": []}
for o in bpy.data.objects:
    for k in o.keys():
        if k.startswith("_") or k in ("cycles",): continue
        v = o[k]
        if isinstance(v, (int, float)):
            ui = o.id_properties_ui(k).as_dict()
            info["controls"][f"{o.name}.{k}"] = {"default": v, "min": ui.get("min"), "max": ui.get("max"), "desc": ui.get("description")}
    if o.animation_data: info["drivers"] += len(o.animation_data.drivers)
    if o.type == "MESH" and not o.data.materials and not o.hide_render: info["missing_material"].append(o.name)
for m in bpy.data.materials:
    if m.node_tree and m.node_tree.animation_data: info["drivers"] += len(m.node_tree.animation_data.drivers)
for a in list(bpy.data.armatures) + list(bpy.data.lights):
    if a.animation_data: info["drivers"] += len(a.animation_data.drivers)
# determinism: evaluate frame 1, 50, 1 and compare world matrices
def snap():
    bpy.context.view_layer.update()
    return {o.name: [round(v, 6) for r in o.matrix_world for v in r] for o in bpy.data.objects}
sc.frame_set(1); a = snap(); sc.frame_set(50); sc.frame_set(1); b = snap()
info["scrub_deterministic"] = a == b
json.dump(info, open(out, "w", encoding="utf-8"), indent=1)
print("VERIFIED", bpy.data.filepath, info["objects"], "objs", info["drivers"], "drivers", "det", info["scrub_deterministic"], "nomat", len(info["missing_material"]))
