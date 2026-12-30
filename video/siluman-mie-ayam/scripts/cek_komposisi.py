"""sh scripts/run.sh cek_komposisi S01 S02 ...   posisi mata tokoh di layar (u kanan, v atas) pada 5 frame; tandai bila masuk zona terlarang."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from adegan import *  # noqa: F403
from bpy_extras.object_utils import world_to_camera_view as W
B = {"atas": (0, .917, 1, 1), "SUBTITLE": (0, .234, 1, .323), "caption": (0, 0, 1, .22), "tombol": (.87, .22, 1, .635)}
for sid in sys.argv[sys.argv.index("--") + 1:]:
    bpy.ops.wm.open_mainfile(filepath=str(ROOT / f"scenes/shot_{sid}.blend")); s = bpy.context.scene; n = panjang(sid)
    for P in MATA:
        r = bpy.data.objects.get(P + "_Root")
        if not r: continue
        out = []
        for f in (1, n // 4, n // 2, 3 * n // 4, n):
            s.frame_set(f); c = W(s, s.camera, mata(P)); z = [k for k, b in B.items() if b[0] <= c.x <= b[2] and b[1] <= c.y <= b[3]]
            out.append(f"{c.x:.2f},{c.y:.2f}{'!' + z[0] if z else ''}{'!LUAR' if not (0 < c.x < 1 and 0 < c.y < 1) or c.z < 0 else ''}")
        print("QA", sid, f"{s.camera.data.lens:.0f}mm", P, " ".join(out))
print("QA JADI")
