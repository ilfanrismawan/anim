"""Posisi mata/kepala tokoh terhadap zona aman di awal, tengah, akhir shot: -- S01 S02 ..."""
import pathlib, sys, bpy
R = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, r"D:\Anim\.agents\skills\educational-3d-director\scripts")
sys.path.insert(0, str(R / "scripts"))
from bpy_extras.object_utils import world_to_camera_view as wv
import compose_camera as cc
import shot_lib as sl
for s in sys.argv[sys.argv.index("--") + 1:]:
    bpy.ops.wm.open_mainfile(filepath=str(R / "scenes" / f"shot_{s}.blend"))
    sc = bpy.context.scene
    out = []
    for k in (.02, .5, .97):
        sc.frame_set(int(sc.frame_start + (sc.frame_end - sc.frame_start) * k))
        bpy.context.view_layer.update()
        for P in ("DEYAN", "JULE", "ASEP", "ABEL", "SUNDEL"):
            if P + "_Root" not in bpy.data.objects: continue
            try: h = sl.head(P)
            except Exception: continue
            p = wv(sc, sc.camera, h)
            if p.z < 0 or not (0 < p.x < 1 and 0 < p.y < 1): continue
            z = [n for n, (a, b, c, d) in cc.BAD_ZONES.items() if a <= p.x <= c and b <= p.y <= d]
            out.append(f"{P}@{k}({p.x:.2f},{p.y:.2f}){'!' + '/'.join(z) if z else ''}")
    print("KOMP", s, sc.frame_start, sc.frame_end, " ".join(out))
