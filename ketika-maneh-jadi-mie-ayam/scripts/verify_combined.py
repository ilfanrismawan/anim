"""Read-only check of the combined scene, its source collections and preview instances."""
import json
from pathlib import Path
import bpy

PROJECT = Path(__file__).resolve().parents[1]
manifest = json.loads((PROJECT / "asset_manifest.json").read_text(encoding="utf-8"))
combined = PROJECT / manifest["combined_library"]
bpy.ops.wm.open_mainfile(filepath=str(combined))
scene = bpy.context.scene
assert scene.render.fps == manifest["fps"] and scene.render.fps_base == 1.0, "Combined scene is not 60 fps"
assert scene.render.engine == "BLENDER_EEVEE", f"Unexpected engine: {scene.render.engine}"
for item in manifest["assets"]:
    col = bpy.data.collections.get(item["collection"])
    assert col is not None, f"Combined file: missing {item['collection']}"
    names = {o.name for o in col.all_objects}
    assert item["root"] in names, f"Combined file: missing {item['root']}"
    print(f"OK {item['collection']}: {len(names)} objects")
assert sum(o.name.startswith("QA_Instance_") for o in bpy.data.objects) == len(manifest["assets"]), "Lineup instances missing"
print(f"OK combined scene: {scene.render.engine}, {scene.render.fps} fps, {len(manifest['assets'])} lineup instances")
