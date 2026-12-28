"""Read-only validation for the non-destructive polished asset deliverables."""
import json
from pathlib import Path
import bpy

PROJECT=Path(__file__).resolve().parents[1]
manifest=json.loads((PROJECT/"asset_manifest.json").read_text(encoding="utf-8"))
polish=json.loads((PROJECT/"polished_manifest.json").read_text(encoding="utf-8"))
combined=PROJECT/polish["combined_output"]
preview=PROJECT/polish["preview"]
assert combined.is_file() and preview.is_file() and preview.stat().st_size>100_000
for item in manifest["assets"]:
    path=PROJECT/"assets"/"polished"/(item["collection"].lower()+"_polished.blend")
    assert path.is_file(), f"Missing polished collection file: {path.name}"
    with bpy.data.libraries.load(str(path),link=False) as (src,dst):
        assert item["collection"] in src.collections, f"Missing collection in {path.name}"
        dst.collections=[item["collection"]]
    col=next((c for c in dst.collections if c),None)
    assert col and item["root"] in {o.name for o in col.all_objects}, f"Broken root in {path.name}"
    print(f"OK {path.name}: {len(col.all_objects)} objects")
bpy.ops.wm.open_mainfile(filepath=str(combined))
scene=bpy.context.scene
assert scene.render.fps==manifest["fps"] and scene.render.fps_base==1.0
assert scene.render.engine=="BLENDER_EEVEE"
expected={"SUND_UpperTorso","VARIO_Spoke_-1_1","VARIO_Headlight","WC_Cistern","RAMEN_Steam_1","WIND_Gust_1","MIE_Brow_1"}
names={o.name for o in bpy.data.objects}
assert expected<=names, "Missing polish details: "+", ".join(sorted(expected-names))
print(f"OK polished scene: {scene.render.engine}, {scene.render.fps} fps")
print(f"OK preview: {preview.stat().st_size} bytes")
print("VALIDATED POLISHED LIBRARY")
