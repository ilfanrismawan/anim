"""Cek scene siap render penuh: blender -b --factory-startup -P scripts/cek_scene.py -- S01 S02 ... (frame, fps, ukuran, lensa, gambar terkemas, tanpa pustaka tertaut)."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from shot_dasar import *  # noqa: F401,F403
for s in sys.argv[sys.argv.index("--") + 1:]:
    bpy.ops.wm.open_mainfile(filepath=str(PJ / f"scenes/shot_{s}.blend")); sc = bpy.context.scene; r = sc.render; w = WAKTU[s]; e = []
    if (sc.frame_start, sc.frame_end) != (1, w["frame_end"] - w["frame_start"] + 1): e.append(f"frame {sc.frame_end}")
    if (r.fps, r.fps_base, r.resolution_x, r.resolution_y, r.resolution_percentage) != (60, 1, 1080, 1920, 100): e.append("setelan render")
    if abs(sc.camera.data.lens - SB[s][0]) > .01: e.append(f"lensa {sc.camera.data.lens}")
    if len(D.libraries): e.append("pustaka tertaut")
    e += [f"gambar luar {i.name}" for i in D.images if i.source in ("FILE", "SEQUENCE") and i.users and not i.packed_file]
    print("@@", s, "; ".join(e) or "ok", flush=True)
