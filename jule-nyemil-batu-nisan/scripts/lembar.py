"""python lembar.py keluaran.png kolom file..."""
import sys
from PIL import Image, ImageDraw, ImageFont
o, k, fs = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
W, H = 360, 640
im = Image.new("RGB", (W * k, H * ((len(fs) + k - 1) // k)), (90, 90, 90)); d = ImageDraw.Draw(im); F = ImageFont.truetype("arialbd.ttf", 30)
for i, f in enumerate(fs):
    p = (i % k * W, i // k * H); im.paste(Image.open(f).convert("RGB").resize((W, H), Image.LANCZOS), p)
    d.text((p[0] + 8, p[1] + 6), f.split("/")[-1][:-4], font=F, fill="white", stroke_width=3, stroke_fill="black")
im.save(o)
