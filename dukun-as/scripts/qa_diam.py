"""Lembar kontak gambar diam: python scripts/qa_diam.py S01 S02 ... -> qa/diam_<awal>.png (garis sepertiga + pita subtitle + zona UI)"""
import sys, pathlib
from PIL import Image, ImageDraw
Q = pathlib.Path(__file__).resolve().parents[1] / "qa"; S = sys.argv[1:]; w, h = 270, 480; k = 9
s = Image.new("RGB", (w * k, h * -(-len(S) * 3 // k)))
for i, n in enumerate(S):
    for j in range(3):
        a = Image.open(Q / f"diam/{n}_{j}.png").convert("RGBA"); o = Image.new("RGBA", a.size); d = ImageDraw.Draw(o)
        d.rectangle((0, h * .677, w, h * .766), fill=(255, 220, 30, 60)); d.rectangle((w * .87, h * .365, w, h * .78), fill=(60, 110, 255, 60)); d.rectangle((0, h * .78, w, h), fill=(60, 110, 255, 45))
        for q in (1 / 3, 2 / 3): d.line((w * q, 0, w * q, h), fill=(255, 60, 60, 90)); d.line((0, h * q, w, h * q), fill=(255, 60, 60, 90))
        a = Image.alpha_composite(a, o); ImageDraw.Draw(a).text((5, 4), f"{n} {'awal tengah akhir'.split()[j]}", fill="yellow"); p = i * 3 + j; s.paste(a.convert("RGB"), (p % k * w, p // k * h))
s.save(Q / f"diam_{S[0]}.png"); print(s.size)
