"""python scripts/lembar_aset.py <keluaran.png> <kolom> <pola> [pola ...]  (dari qa/tmp/aset)"""
import pathlib, sys
from PIL import Image, ImageDraw
Q = pathlib.Path(__file__).resolve().parents[1] / "qa"; k = int(sys.argv[2]); fs = [f for a in sys.argv[3:] for f in sorted((Q / "tmp/aset").glob(a + ".png"))]; w, h = Image.open(fs[0]).size; s = Image.new("RGB", (w * k, h * -(-len(fs) // k)))
for i, f in enumerate(fs):
    g = Image.open(f).convert("RGB"); g.thumbnail((w, h)); s.paste(g, (i % k * w, i // k * h)); ImageDraw.Draw(s).text((i % k * w + 6, i // k * h + 5), f.stem.replace("SET_", "").replace("__", "/"), fill="yellow")
s.save(Q / sys.argv[1]); print(len(fs), s.size)
