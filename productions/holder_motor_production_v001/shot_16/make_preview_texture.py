"""Generates S16_preview_soft.png (run with system Python + Pillow before build_shot_16.py)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
ROOT = Path(__file__).parent
# ---------------------------------------------------------------- preview texture (generated)
W, H = 640, 1120
img = Image.new('RGB', (W, H), (122, 148, 150))
d = ImageDraw.Draw(img)
for y in range(H):  # soft wall gradient
    c = int(150 - 40 * y / H); d.line([(0, y), (W, y)], fill=(c - 25, c, c + 2))
d.rectangle([0, 760, W, H], fill=(70, 78, 76))                      # table top
d.polygon([(205, 600), (435, 600), (405, 840), (235, 840)], fill=(168, 74, 48))   # terracotta pot
d.rectangle([195, 585, 445, 615], fill=(184, 84, 55))                # pot rim
d.ellipse([215, 588, 425, 606], fill=(52, 34, 22))                   # soil
d.line([(320, 595), (320, 400)], fill=(48, 78, 30), width=10)        # stem
for (cx, cy, rx, ry, col) in [(250, 520, 70, 30, (30, 110, 55)), (390, 505, 70, 30, (60, 140, 60)),
                               (265, 445, 62, 26, (60, 140, 60)), (375, 430, 64, 27, (30, 110, 55)),
                               (300, 380, 55, 24, (30, 110, 55)), (345, 360, 52, 22, (60, 140, 60))]:
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=col)
img = img.filter(ImageFilter.GaussianBlur(9))                          # the "kurang jelas" result
ui = ImageDraw.Draw(img)                                              # sharp UI marks over the soft image
ui.ellipse([W / 2 - 52, H - 150, W / 2 + 52, H - 46], outline=(245, 245, 245), width=9)
ui.ellipse([W / 2 - 38, H - 136, W / 2 + 38, H - 60], fill=(245, 245, 245))
for x in (W / 3, 2 * W / 3): ui.line([(x, 90), (x, H - 190)], fill=(235, 235, 235), width=2)
for y in (90 + (H - 280) / 3, 90 + 2 * (H - 280) / 3): ui.line([(0, y), (W, y)], fill=(235, 235, 235), width=2)
ui.rectangle([0, 0, W, 70], fill=(18, 18, 20)); ui.rectangle([0, H - 200, W, H - 196], fill=(18, 18, 20))
tex_path = ROOT / 'S16_preview_soft.png'; img.save(tex_path)

img = img.transpose(Image.FLIP_TOP_BOTTOM)  # plane is rotated 180 deg about X to face -Z
img.save(tex_path)
