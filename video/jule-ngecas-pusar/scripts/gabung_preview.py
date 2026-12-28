"""Gabung frame preview PC + audio mix + subtitle -> renders/jule_preview.mp4 (720x1280, BUKAN final).

python scripts/gabung_preview.py [FRAMEDIR] [STEP]
FRAMEDIR default renders/preview_frames (dari scripts/render_preview.py), STEP default 2 (= 30 fps).
Frame yang belum ada (render belum selesai) diisi frame terakhir yang ada, jadi timing tetap pas dengan VO.
"""
import subprocess
import sys
from pathlib import Path

A = Path(__file__).resolve().parents[1]
FR = Path(sys.argv[1]) if len(sys.argv) > 1 else A / "renders/preview_frames"
STEP = int(sys.argv[2]) if len(sys.argv) > 2 else 2
HO = A / "postproduction/capcut_handoff"
seg = [b.split() for b in (A / "segments.txt").read_text(encoding="utf-8").splitlines() if b.strip() and not b.startswith("#")]
akhir = int(seg[-1][3])

ada = {int(p.stem[2:]): p for p in FR.glob("p_*.png")}
assert ada, f"tidak ada frame di {FR}"
baris, terakhir, kosong = [], None, 0
for f in range(1, akhir + 1, STEP):
    if f in ada:
        terakhir = ada[f]
    else:
        kosong += 1
    p = terakhir or ada[min(ada)]
    baris.append(f"file '{p.as_posix()}'\nduration {STEP / 60:.6f}\n")
baris.append(f"file '{p.as_posix()}'\n")
lst = FR / "concat.txt"
lst.write_text("".join(baris), encoding="utf-8")

out = A / "renders/jule_preview.mp4"
dur = akhir / 60
# subtitle .ass dibakar; path relatif + cwd supaya filter ass tidak bingung dengan "D:" di Windows
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(HO / "mix_final_jule.m4a"),
                "-vf", f"scale=720:1280:flags=bicubic,fps={60 // STEP},ass=postproduction/capcut_handoff/subtitle_jule.ass",
                "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "fast", "-crf", "22", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "160k", "-t", f"{dur:.3f}", "-movflags", "+faststart", str(out)], check=True, cwd=A)
print(f"{out} ({dur:.1f} dtk, {len(ada)} frame ada, {kosong} frame belum dirender diisi frame sebelumnya)")
