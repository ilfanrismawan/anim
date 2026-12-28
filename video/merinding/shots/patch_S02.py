import bpy
from pathlib import Path

SHOT_PATH = Path(r"D:\Anim\video\merinding\shots\shot_S02.blend")

def main():
    bpy.ops.wm.open_mainfile(filepath=str(SHOT_PATH))
    hair = bpy.data.objects.get("Gufron_HairCap")
    if hair:
        # Naikkan & mundurkan sedikit agar dahi dan alis panik terbuka jelas
        hair.location.y -= 0.018
        hair.location.z += 0.048
        hair.scale = (0.98, 1.02, 0.88)
    bpy.ops.wm.save_as_mainfile(filepath=str(SHOT_PATH))
    print(f"[OK] Patched hairline S02: {SHOT_PATH}")

if __name__ == "__main__":
    main()
