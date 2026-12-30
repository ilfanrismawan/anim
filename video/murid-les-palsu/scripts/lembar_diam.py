"""python scripts/lembar_diam.py <keluaran> S01 S02 ... -> qa/<keluaran>.png (3 gambar per shot, garis sepertiga, pita subtitle, zona tombol)"""
import sys, pathlib
from PIL import Image, ImageDraw
Q = pathlib.Path(__file__).resolve().parents[1] / "qa"; S = sys.argv[2:]; w, h, k = 236, 420, 9
s = Image.new("RGB", (w * k, h * -(-len(S) * 3 // k)))
for i, n in enumerate(S):
    for j in range(3):
        a = Image.open(Q / f"diam/{n}_{j}.png").convert("RGBA").resize((w, h)); o = Image.new("RGBA", a.size); d = ImageDraw.Draw(o)
        d.rectangle((0, h * .677, w, h * .766), fill=(255, 220, 30, 45)); d.rectangle((w * .87, h * .365, w, h * .78), fill=(60, 110, 255, 45)); d.rectangle((0, h * .78, w, h), fill=(60, 110, 255, 30))
        for q in (1 / 3, 2 / 3): d.line((w * q, 0, w * q, h), fill=(255, 60, 60, 60)); d.line((0, h * q, w, h * q), fill=(255, 60, 60, 60))
        a = Image.alpha_composite(a, o); ImageDraw.Draw(a).text((5, 4), f"{n} {'awal tengah akhir'.split()[j]}", fill="yellow"); p = i * 3 + j; s.paste(a.convert("RGB"), (p % k * w, p // k * h))
s.save(Q / f"{sys.argv[1]}.png"); print(s.size)
