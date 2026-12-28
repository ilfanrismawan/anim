"""Check the downloaded shot MP4s BEFORE destroying the Vast.ai instance, then join them with the VO.

Usage: python scripts/verify_renders.py            -> renders/preview_final_vo.mp4
Checks every renders/final/SXX.mp4: exists, 1080x1920, 60 fps, exact frame count from shot_timing.json.
"""
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
FINAL = ROOT / "renders" / "final"
shots = json.loads((ROOT / "postproduction" / "capcut_handoff" / "shot_timing.json").read_text(encoding="utf-8"))["shots"]
bad = 0
for s in shots:
    p, n = FINAL / f"{s['shot']}.mp4", s["end_frame"] - s["start_frame"] + 1
    if not p.exists():
        print(s["shot"], "MISSING")
        bad += 1
        continue
    got = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries",
                          "stream=width,height,r_frame_rate,nb_read_packets", "-of", "csv=p=0", str(p)],
                         capture_output=True, text=True).stdout.strip()
    if got.split(",") != ["1080", "1920", "60/1", str(n)]:
        print(s["shot"], "BAD", got, "expected frames", n)
        bad += 1
if bad:
    print(f"{bad} problem(s): do not destroy the instance yet")
    sys.exit(1)
lst = FINAL / "concat.txt"
lst.write_text("".join(f"file '{s['shot']}.mp4'\n" for s in shots), encoding="utf-8")
out = ROOT / "renders" / "preview_final_vo.mp4"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-i",
                str(ROOT / "voice over begadang.mp3"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
                "-b:a", "192k", str(out)], check=True)
print(f"ALL {len(shots)} SHOTS OK -> {out}")
