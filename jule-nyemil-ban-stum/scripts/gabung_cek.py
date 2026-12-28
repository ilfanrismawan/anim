"""Gabung PNG cek jadi satu lembar: python scripts/gabung_cek.py OUT.png pola_glob"""
import glob, sys
from PIL import Image, ImageDraw
ps = sorted(glob.glob(sys.argv[2]))
ims = [Image.open(p).convert("RGB") for p in ps]
h = 640
ims = [i.resize((int(i.width * h / i.height), h)) for i in ims]
cols = min(8, len(ims)); rows = (len(ims) + cols - 1) // cols
s = Image.new("RGB", (cols * ims[0].width, rows * h), "white")
for k, (i, p) in enumerate(zip(ims, ps)):
    x, y = (k % cols) * ims[0].width, (k // cols) * h
    s.paste(i, (x, y)); ImageDraw.Draw(s).text((x + 4, y + 4), p.replace("\\", "/").split("/")[-1][:-4], fill="yellow")
s.save(sys.argv[1])
