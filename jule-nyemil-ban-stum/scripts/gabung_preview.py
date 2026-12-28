"""Preview PERIKSA saja (bukan hasil serahan): frame preview + VO + subtitle -> previews/preview_banstum.mp4
python scripts/gabung_preview.py OUTDIR STEP"""
import subprocess, sys, glob, os
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
d, step = Path(sys.argv[1]).resolve(), int(sys.argv[2])
fs = sorted(glob.glob(str(d / "p_*.png")))
lst = d / "list.txt"
with open(lst, "w") as f:
    for p in fs:
        f.write(f"file '{Path(p).as_posix()}'\nduration {step / 60}\n")
os.chdir(ROOT / "postproduction" / "capcut_handoff")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(ROOT / "voice over.mp3"),
                "-vf", "scale=1080:1920:flags=lanczos,fps=30,ass=subtitle_banstum.ass", "-c:v", "libx264", "-crf", "23", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-shortest", str(ROOT / "previews" / "preview_banstum.mp4")], check=True)
print("OK", len(fs), "frame")
