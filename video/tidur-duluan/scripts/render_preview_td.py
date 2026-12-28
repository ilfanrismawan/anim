"""Low-res preview stills of the shot scenes + contact sheets + a held-still animatic (FFmpeg, no PIL).

Renders 3 frames per shot (15 %, 50 %, 85 % of the shot = A/B/C cuts in multi-cut shots) at 270x480.
Outputs: qa/tmp/prev_<shot>_<k>.png, qa/shots_mid.png (all shots, middle frame), qa/shots_<n>.png
(8 shots x 3 frames per sheet), qa/animatic_vo.mp4 (stills held for each shot length, 60 fps, with the VO once timing is locked).

Usage: blender -b --factory-startup --python-exit-code 1 -P video/tidur-duluan/scripts/render_preview_td.py [-- S01 S02 ... | -- sheets]
"""
import json
import pathlib
import sys

import bpy

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import td_common as T  # noqa: E402

SCENES = T.ROOT / "scenes"
TIMING = json.loads((T.ROOT / "postproduction" / "shot_timing.json").read_text(encoding="utf-8"))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SHEETS_ONLY = ARGS == ["sheets"]          # only rebuild contact sheets + animatic from existing stills
SHOTS = [] if SHEETS_ONLY else [s for s in TIMING["shots"] if not ARGS or s["shot"] in ARGS]
PCTS = (0.15, 0.5, 0.85)

for s in SHOTS:
    for old in T.TMP_DIR.glob(f"prev_{s['shot']}_*.png"):
        old.unlink()
    bpy.ops.wm.open_mainfile(filepath=str(SCENES / f"shot_{s['shot']}.blend"))
    sc = bpy.context.scene
    sc.render.resolution_percentage = 25
    sc.eevee.taa_render_samples = 12
    sc.render.use_motion_blur = False
    for k, p in enumerate(PCTS):
        f = int(round(s["start_frame"] + p * (s["end_frame"] - s["start_frame"])))
        sc.frame_set(f)
        sc.render.filepath = str(T.TMP_DIR / f"prev_{s['shot']}_{k}.png")
        bpy.ops.render.render(write_still=True)
    print(f"[prev] {s['shot']}", flush=True)

if not ARGS or SHEETS_ONLY:
    allshots = TIMING["shots"]
    T.stack([T.TMP_DIR / f"prev_{s['shot']}_1.png" for s in allshots], T.QA_DIR / "shots_mid.png", 8)
    for n in range(0, len(allshots), 8):
        files = [T.TMP_DIR / f"prev_{s['shot']}_{k}.png" for s in allshots[n:n + 8] for k in range(3)]
        T.stack(files, T.QA_DIR / f"shots_{n // 8 + 1}.png", 6)
    lst = T.TMP_DIR / "animatic.txt"
    lines = []
    for s in allshots:
        d = (s["end_s"] - s["start_s"]) / 3
        for k in range(3):
            lines += [f"file 'prev_{s['shot']}_{k}.png'", f"duration {d:.3f}"]
    lines.append(f"file 'prev_{allshots[-1]['shot']}_2.png'")
    lst.write_text("\n".join(lines), encoding="utf-8")
    vo = T.ROOT / "voice over.mp3"
    name = "animatic_estimasi.mp4" if TIMING.get("estimasi") else "animatic_vo.mp4"
    audio = ["-i", str(vo), "-c:a", "aac", "-b:a", "160k"] if vo.exists() and not TIMING.get("estimasi") else []
    T.ffmpeg(["-f", "concat", "-safe", "0", "-i", str(lst), *audio, "-vf", "fps=60,format=yuv420p", "-r", "60",
              str(T.QA_DIR / name)])
    print("animatic", T.QA_DIR / name)
