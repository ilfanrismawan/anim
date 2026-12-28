"""Cek tiap scene: fps, frame, titik subjek kamera di layar, wajah terlihat vs pita subtitle (y 1300-1470) dan tepi. blender -b -P cek_scene.py -- S01 ..."""
import bpy, json, sys
from pathlib import Path
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view as P
R = Path(__file__).resolve().parents[1]; PLAN = {d["id"]: d for d in json.loads((R/"shot_plan.json").read_text(encoding="utf-8"))["shot"]}
for sid in sys.argv[sys.argv.index("--")+1:]:
    bpy.ops.wm.open_mainfile(filepath=str(Path(__import__("os").environ.get("SCENES", R/"scenes"))/f"shot_{sid}.blend")); S = bpy.context.scene; d = PLAN[sid]; n = d["akhir_frame"]-d["mulai_frame"]+1; e = []
    if (S.frame_start, S.frame_end, S.render.fps, S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage) != (1, n, 60, 1080, 1920, 100): e.append("PENGATURAN")
    if any(i.source == "FILE" and i.users and not i.packed_file for i in bpy.data.images): e.append("gambar belum di-pack")
    for f in (1, n//2, n):
        S.frame_set(f); hitam = bpy.data.objects.get("SHT_Hitam")
        if hitam and not hitam.hide_render: continue
        for o in bpy.data.objects:
            if o.name.endswith("_HeadMesh") and not o.hide_render:
                q = P(S, S.camera, o.parent.matrix_world @ V((0, -.164, .17))); y = (1-q.y)*1920
                if q.z > 0 and 0 < q.x < 1 and 0 < q.y < 1:
                    if 1300 < y < 1470: e.append(f"f{f} {o.name[:-9]} di pita subtitle y={y:.0f}")
                    if not .08 < q.x < .92: e.append(f"f{f} {o.name[:-9]} mepet tepi x={q.x:.2f}")
    print("CEK", sid, n, "OK" if not e else "; ".join(e), flush=True)
