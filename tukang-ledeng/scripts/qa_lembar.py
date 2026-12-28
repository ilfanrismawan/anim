"""python scripts/qa_lembar.py <awalan file> <kolom> -> qa/<awalan>_contact.png"""
import sys, pathlib
from PIL import Image, ImageDraw
Q = pathlib.Path(__file__).resolve().parents[1] / "qa"; a, k = sys.argv[1], int(sys.argv[2])
fs = sorted((Q / "tmp").glob(f"{a}*__*.png")); im = [Image.open(f).convert("RGB") for f in fs]; w, h = im[0].size
s = Image.new("RGB", (w * k, h * -(-len(im) // k)))
for i, (f, g) in enumerate(zip(fs, im)): s.paste(g, (i % k * w, i // k * h)); ImageDraw.Draw(s).text((i % k * w + 6, i // k * h + 5), f.stem.split("__")[1], fill="yellow")
s.save(Q / f"{a}_contact.png"); print(len(fs), s.size)
