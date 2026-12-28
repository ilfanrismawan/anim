"""qa/pratinjau/<shot>*.jpg -> renders/pratinjau/<shot>.mp4 (12 fps, tanpa suara, durasi = shot) + qa/gerak.png (8 gambar per shot). python scripts/jadikan_mp4.py S01 S02 ....
Tidak ada video gabungan: perakitan dilakukan di Editor Video."""
import json, pathlib, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
Q = pathlib.Path(__file__).resolve().parents[1]; O = Q / "renders/pratinjau"; O.mkdir(parents=True, exist_ok=True)


def satu(s):
    n = s["shot"]; f = sorted((Q / "qa/pratinjau").glob(f"{n}[0-9]*.jpg")); N = s["frame_end"] - s["frame_start"] + 1; h = len(range(1, N + 1, 5)); assert len(f) == h, (n, len(f), h)
    lst = Q / f"qa/_l_{n}.txt"; lst.write_text("".join(f"file '{p.as_posix()}'\nduration {5/60 if i < h-1 else (N-5*(h-1))/60:.5f}\n" for i, p in enumerate(f)) + f"file '{f[-1].as_posix()}'\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-vf", "tpad=stop_mode=clone:stop_duration=1,fps=60", "-frames:v", str(N), "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", str(O / f"{n}.mp4")], check=True); lst.unlink()
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(O / f"{n}.mp4")], capture_output=True, text=True).stdout); assert abs(d - N / 60) < .01, (n, d, N / 60)
    b = Image.new("RGB", (8 * 150, 267))
    for i in range(8): a = Image.open(f[round(i * (h - 1) / 7)]).resize((150, 267)); ImageDraw.Draw(a).text((3, 2), f"{n} {round(i*(h-1)/7)*5/60:.1f}s", fill="yellow"); b.paste(a, (i * 150, 0))
    return b


W = [s for s in json.loads((Q / "shot_timing.json").read_text(encoding="utf8")) if s["shot"] in sys.argv[1:]]; B = list(ThreadPoolExecutor(2).map(satu, W))
g = Image.new("RGB", (2400, 267 * -(-len(B) // 2))); [g.paste(b, (i % 2 * 1200, i // 2 * 267)) for i, b in enumerate(B)]; g.save(Q / "qa/gerak.png")
print(len(B), "MP4,", round(sum(p.stat().st_size for p in O.glob("*.mp4")) / 1e6, 1), "MB")
