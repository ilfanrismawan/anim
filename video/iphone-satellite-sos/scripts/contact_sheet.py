"""python scripts/contact_sheet.py OUT.jpg img1.png img2.png ... (thumbnails 270x480, 6 per row)"""
import sys
from PIL import Image
out, fs = sys.argv[1], sys.argv[2:]
W, H, C = 270, 480, 6
rows = (len(fs) + C - 1) // C
s = Image.new("RGB", (W * min(C, len(fs)), H * rows), (20, 20, 20))
for i, f in enumerate(fs):
    im = Image.open(f).convert("RGB"); im.thumbnail((W, H))
    s.paste(im, ((i % C) * W, (i // C) * H))
s.save(out, quality=88); print(out, fs)
