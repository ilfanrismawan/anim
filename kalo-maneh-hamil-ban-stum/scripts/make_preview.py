"""Gabung renders/anim_preview/Sxx/fNNNN.jpg (frame 60 fps, bisa loncat-loncat) + VO utama -> renders/anim_preview.mp4"""
import json
import subprocess
from pathlib import Path

P = Path(__file__).resolve().parents[1]
T = json.loads((P / "postproduction/vo_alignment/beat_timing.json").read_text(encoding="utf-8"))
frames = sorted((int(f.stem[1:]), f) for f in (P / "renders/anim_preview").glob("S*/f*.jpg"))
end = round(T["end_sec"] * 60) + 1
lines = []
for i, (n, f) in enumerate(frames):
    nxt = frames[i + 1][0] if i + 1 < len(frames) else end
    lines += [f"file '{f.as_posix()}'", f"duration {max(nxt - n, 1) / 60:.5f}"]
lines.append(lines[-2])
lst = P / "renders/anim_preview_list.txt"
lst.write_text("\n".join(lines) + "\n", encoding="utf-8")
out = P / "renders/anim_preview.mp4"
subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                "-i", str(P / T.get("vo_file", "voice over (1).mp3")), "-vf", "scale=360:640,fps=30,format=yuv420p",
                "-c:v", "libx264", "-crf", "24", "-c:a", "aac", "-b:a", "128k", "-shortest", str(out)], check=True)
print("PREVIEW", out, len(frames), "frame")
