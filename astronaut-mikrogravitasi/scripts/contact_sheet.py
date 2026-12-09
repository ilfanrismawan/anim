"""Tile PNG stills into a labeled review contact sheet (review aid only; labels never enter shot renders)."""
import sys, pathlib
from PIL import Image, ImageDraw
src = sorted(pathlib.Path(sys.argv[1]).glob(sys.argv[3] if len(sys.argv) > 3 else "*.png"))
out = pathlib.Path(sys.argv[2]); cols = int(sys.argv[4]) if len(sys.argv) > 4 else 6
w, h = 270, 480
rows = (len(src) + cols - 1) // cols
sheet = Image.new("RGB", (cols * w, rows * (h + 22)), (25, 25, 28))
d = ImageDraw.Draw(sheet)
for i, p in enumerate(src):
    im = Image.open(p).convert("RGB").resize((w, h))
    x, y = (i % cols) * w, (i // cols) * (h + 22)
    sheet.paste(im, (x, y + 22)); d.text((x + 4, y + 4), p.stem, fill=(230, 230, 230))
out.parent.mkdir(parents=True, exist_ok=True); sheet.save(out); print("SHEET", out, len(src))
