"""Read-only structural check for generated asset library files (Blender 5.2+)."""
import json
from pathlib import Path
import bpy

PROJECT = Path(__file__).resolve().parents[1]
manifest = json.loads((PROJECT / "asset_manifest.json").read_text(encoding="utf-8"))
combined = PROJECT / manifest["combined_library"]
assert combined.is_file(), f"Missing combined file: {combined}"
missing = []
for item in manifest["assets"]:
    path = PROJECT / item["file"]
    if not path.is_file():
        missing.append(str(path)); continue
    with bpy.data.libraries.load(str(path), link=False) as (src, dst):
        assert item["collection"] in src.collections, f"{path.name}: expected collection missing"
        dst.collections = [item["collection"]]
    col = next((x for x in dst.collections if x), None)
    assert col is not None, f"{path.name}: failed to load collection"
    names = {o.name for o in col.all_objects}
    assert item["root"] in names, f"{path.name}: missing {item['root']}"
    assert len(names) >= 5, f"{path.name}: unexpectedly sparse ({len(names)} objects)"
    print(f"OK {path.name}: {len(names)} objects, root={item['root']}")
assert not missing, "Missing individual asset files: " + ", ".join(missing)
preview = PROJECT / manifest["qa_preview"]
assert preview.is_file() and preview.stat().st_size > 100_000, f"Missing/empty preview: {preview}"
print(f"OK combined library: {combined.stat().st_size} bytes")
print(f"OK QA preview: {preview.stat().st_size} bytes")
print(f"VALIDATED {len(manifest['assets'])} reusable assets")
