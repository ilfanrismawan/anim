"""python scripts/lembar_klip.py <keluaran> S01 ... : cek klip pratinjau (jumlah gambar = shot_timing) dan lembar 6 gambar merata per shot -> qa/<keluaran>.png"""
import json, pathlib, sys
from PIL import Image, ImageDraw
Q = pathlib.Path(__file__).resolve().parents[1]; W = {s["shot"]: s["frame_end"] - s["frame_start"] + 1 for s in json.loads((Q / "shot_timing.json").read_text(encoding="utf8"))}
S = sys.argv[2:]; w, h, k = 170, 302, 12; s = Image.new("RGB", (w * k, h * -(-len(S) * 6 // k)))
for i, n in enumerate(S):
    f = sorted((Q / f"qa/pratinjau/frame/{n}").glob("f_*.jpg")); harus = len(range(1, W[n] + 1, 3))
    if len(f) != harus: print("JUMLAH SALAH", n, len(f), harus)
    for j in range(6):
        a = Image.open(f[round(j * (len(f) - 1) / 5)]).resize((w, h)); d = ImageDraw.Draw(a); d.line((0, h * .677, w, h * .677), fill=(200, 180, 30)); d.text((4, 3), f"{n}.{j}", fill="yellow"); p = i * 6 + j; s.paste(a, (p % k * w, p // k * h))
s.save(Q / f"qa/{sys.argv[1]}.png"); print(s.size)
