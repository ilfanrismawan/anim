"""Animatic blocking: still render tiap beat (renders/blocking/Sxx/fNNNN.png) ditahan sesuai timing VO,
digabung dengan VO utama (beat_timing.json "vo_file") -> renders/animatic_blocking.mp4 (360x640, 30 fps cukup untuk cek timing).

python scripts/make_animatic.py
"""
import json
import subprocess
from pathlib import Path

P = Path(__file__).resolve().parents[1]
T = json.loads((P / "postproduction/vo_alignment/beat_timing.json").read_text(encoding="utf-8"))
ids = list(T["beats"])
starts = [T["beats"][k][0] for k in ids] + [T["end_sec"]]
lines = []
for i, sid in enumerate(ids):
    frames = sorted((P / "renders/blocking" / sid).glob("f*.png"))
    if not frames:
        raise SystemExit(f"render {sid} belum ada")
    # tiap still ditahan sampai still berikutnya (frame render = frame timeline 60 fps)
    fno = [int(f.stem[1:]) for f in frames]
    t0, t1 = starts[i], starts[i + 1]
    for j, f in enumerate(frames):
        a = t0 if j == 0 else (fno[j] - 1) / 60
        b = t1 if j == len(frames) - 1 else (fno[j + 1] - 1) / 60
        lines += [f"file '{f.as_posix()}'", f"duration {max(b - a, 1 / 30):.4f}"]
lines.append(lines[-2])                       # concat demuxer: file terakhir diulang tanpa durasi
lst = P / "renders/animatic_list.txt"
lst.write_text("\n".join(lines) + "\n", encoding="utf-8")
out = P / "renders/animatic_blocking.mp4"
subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                "-i", str(P / T.get("vo_file", "voice over (1).mp3")), "-vf", "scale=360:640,fps=30,format=yuv420p",
                "-c:v", "libx264", "-crf", "23", "-c:a", "aac", "-b:a", "128k", "-shortest", str(out)], check=True)
print("ANIMATIC", out)
