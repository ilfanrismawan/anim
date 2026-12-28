import bpy
from pathlib import Path

SHOT_PATH = Path(r"D:\Anim\video\merinding\shots\shot_S06.blend")

def main():
    bpy.ops.wm.open_mainfile(filepath=str(SHOT_PATH))
    mound = bpy.data.objects.get("Goosebump_Mound")
    if mound:
        # Turunkan Z agar tetap tertanam rapat di epidermis saat scale Z membesar
        mound.location.z = 0.375
    bpy.ops.wm.save_as_mainfile(filepath=str(SHOT_PATH))
    print(f"[OK] Patched Goosebump_Mound S06: {SHOT_PATH}")

if __name__ == "__main__":
    main()
