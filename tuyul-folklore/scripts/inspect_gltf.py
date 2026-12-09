"""Inspect GLTF/GLB assets inside Blender headless and write summary JSON."""
import json
import pathlib
import sys
import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
gltf_path = pathlib.Path(args[args.index("--gltf") + 1]).resolve()
output = pathlib.Path(args[args.index("--output") + 1]).resolve()

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(gltf_path))
bpy.context.view_layer.update()

meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
bbox = {}
if pts:
    lo = [round(min(p[i] for p in pts), 4) for i in range(3)]
    hi = [round(max(p[i] for p in pts), 4) for i in range(3)]
    dims = [round(hi[i] - lo[i], 4) for i in range(3)]
    bbox = {"min": lo, "max": hi, "dimensions": dims}

info = {
    "blender_version": bpy.app.version_string,
    "gltf_path": str(gltf_path),
    "object_count": len(bpy.context.scene.objects),
    "mesh_count": len(meshes),
    "bbox": bbox,
    "objects": [
        {
            "name": o.name,
            "type": o.type,
            "dimensions": [round(float(v), 4) for v in o.dimensions],
            "location": [round(float(v), 4) for v in o.location],
            "parent": o.parent.name if o.parent else None,
        }
        for o in bpy.context.scene.objects[:80]
    ],
}
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(json.dumps(info, indent=2), encoding="utf-8")
print(f"Wrote: {output}, {info['object_count']} objects, bbox={bbox}")
