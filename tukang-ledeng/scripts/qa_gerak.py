"""6 gambar per shot dari qa/pratinjau -> qa/gerak_<awal>.png. python scripts/qa_gerak.py S31 S32 ..."""
import sys, pathlib
from PIL import Image, ImageDraw
Q = pathlib.Path(__file__).resolve().parents[1] / "qa"; S = sys.argv[1:]; w, h, k = 200, 356, 12
g = Image.new("RGB", (w * k, h * -(-len(S) // 2)))
for i, s in enumerate(S):
    f = sorted((Q / "pratinjau").glob(f"{s}[0-9]*.jpg"))
    for j in range(6):
        p = f[round(j * (len(f) - 1) / 5)]; a = Image.open(p).convert("RGB").resize((w, h)); d = ImageDraw.Draw(a); d.text((4, 3), f"{s} f{int(p.stem[3:])}", fill="yellow"); d.line((0, h * .677, w, h * .677), fill=(255, 220, 30)); d.line((0, h * .766, w, h * .766), fill=(255, 220, 30)); g.paste(a, ((i % 2 * 6 + j) * w, i // 2 * h))
g.save(Q / f"gerak_{S[0]}.png"); print(g.size)
