import bpy
from pathlib import Path

ASSET_PATH = Path(r"D:\Anim\video\merinding\assets\kamar_mandi_indo.blend")

def main():
    bpy.ops.wm.open_mainfile(filepath=str(ASSET_PATH))

    # 1. Ubah koordinat Brick Texture dari Object -> UV agar keramik dinding & bak kotak-kotak rapi
    for mat_name in ["Mat_WallTile", "Mat_BakMandi", "Mat_FloorTile"]:
        mat = bpy.data.materials.get(mat_name)
        if not mat or not mat.node_tree:
            continue
        nt = mat.node_tree
        tex_coord = next((n for n in nt.nodes if n.type == "TEX_COORD"), None)
        brick = next((n for n in nt.nodes if n.type == "TEX_BRICK"), None)
        if tex_coord and brick:
            nt.links.new(tex_coord.outputs["UV"], brick.inputs["Vector"])
            brick.inputs["Scale"].default_value = 6.0 if mat_name != "Mat_BakMandi" else 4.5

    # 2. Perbaiki shading hitam alas Gayung_Cup dengan Bevel tipis
    gayung = bpy.data.objects.get("Gayung_Cup")
    if gayung and gayung.type == "MESH":
        mod = gayung.modifiers.new("Bevel", "BEVEL")
        mod.width = 0.008
        mod.segments = 2

    bpy.ops.wm.save_as_mainfile(filepath=str(ASSET_PATH))
    print(f"[OK] Patched & saved: {ASSET_PATH}")

if __name__ == "__main__":
    main()
