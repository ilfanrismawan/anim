import bpy
from pathlib import Path

SHOTS = [
    Path(r"D:\Anim\video\merinding\shots\shot_S06.blend"),
    Path(r"D:\Anim\video\merinding\shots\shot_S16.blend"),
]

def fix_mound(blend_path: Path):
    if not blend_path.exists():
        print(f"[SKIP] Tidak ditemukan: {blend_path}")
        return
    bpy.ops.wm.open_mainfile(filepath=str(blend_path))
    mound = bpy.data.objects.get("Goosebump_Mound")
    if mound:
        # Hapus animasi lama & reset lokasi/skala agar kembali ke posisi menempel epidermis
        mound.animation_data_clear()
        mound.location = (0.0, -0.44, 0.40)
        mound.scale = (1.0, 1.0, 1.0)
        bpy.ops.object.select_all(action="DESELECT")
        mound.select_set(True)
        bpy.context.view_layer.objects.active = mound
        bpy.ops.object.origin_set(type="ORIGIN_GEOMETRY", center="BOUNDS")
        # Kunci menempel rapat di permukaan epidermis (top epidermis = Z 0.41)
        mound.location = (0.0, -0.44, 0.415)
        mound.scale = (1.0, 1.0, 0.75)
        mound.keyframe_insert(data_path="scale", frame=144)
        mound.scale = (1.12, 1.05, 1.35)
        mound.keyframe_insert(data_path="scale", frame=225)
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    print(f"[OK] Fixed Goosebump_Mound: {blend_path.name}")

def main():
    for p in SHOTS:
        fix_mound(p)

if __name__ == "__main__":
    main()
