"""python qa/lihat.py <keluaran.png> <kolom> <lebar sel> <pola glob> ... -> lembar kontak dari qa/tmp"""
import sys, pathlib
from PIL import Image, ImageDraw
Q = pathlib.Path(__file__).resolve().parent; o, k, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); fs = [f for p in sys.argv[4:] for f in sorted((Q / "tmp").glob(p + ".png"))]; im = []
for f in fs: m = Image.open(f).convert("RGB"); im.append((f, m.resize((w, round(w * m.height / m.width)))))
h = max(m.height for _, m in im); s = Image.new("RGB", (w * k, h * -(-len(im) // k)), (20, 20, 24)); d = ImageDraw.Draw(s)
for i, (f, m) in enumerate(im): s.paste(m, (i % k * w, i // k * h)); d.text((i % k * w + 5, i // k * h + 4), "/".join(f.stem.split("__")), fill="yellow")
s.save(Q / o); print(len(im), s.size)
