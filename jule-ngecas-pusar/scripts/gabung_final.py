"""Periksa potongan segmen dari Vast.ai lalu gabung dengan VO. Jalankan SEBELUM instance di-destroy.

python scripts/gabung_final.py  ->  renders/jule_final_mix.mp4
Cek tiap renders/final/OS##.mp4: ada, 1080x1920, 60 fps, jumlah frame = segments.txt."""
import subprocess
import sys
from pathlib import Path

A = Path(__file__).resolve().parents[1]
F = A / "renders/final"
seg = [b.split() for b in (A / "segments.txt").read_text(encoding="utf-8").splitlines() if b.strip() and not b.startswith("#")]


def probe(p):
    return subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries", "stream=width,height,r_frame_rate,nb_read_packets",
                           "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout.strip().split(",")


buruk, harap = 0, 1
for i, _, a, b in seg:
    assert int(a) == harap, f"{i}: mulai {a}, seharusnya {harap}"
    harap = int(b) + 1
    p, n = F / f"{i}.mp4", int(b) - int(a) + 1
    hasil = probe(p) if p.exists() else "TIDAK ADA"
    if hasil != ["1080", "1920", "60/1", str(n)]:
        print(i, hasil, "seharusnya", n, "frame")
        buruk += 1
if buruk:
    sys.exit(f"{buruk} potongan bermasalah: jangan destroy instance dulu")
(F / "concat.txt").write_text("".join(f"file '{s[0]}.mp4'\n" for s in seg), encoding="utf-8")
out = A / "renders/jule_final_mix.mp4"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(F / "concat.txt"), "-i", str(A / "postproduction/capcut_handoff/mix_final_jule.m4a"), "-map", "0:v", "-map", "1:a",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{(harap - 1) / 60:.3f}", "-movflags", "+faststart", str(out)], check=True)
assert probe(out)[3] == str(harap - 1), probe(out)
print(f"SEMUA {len(seg)} POTONGAN OK, {harap - 1} frame -> {out}")
