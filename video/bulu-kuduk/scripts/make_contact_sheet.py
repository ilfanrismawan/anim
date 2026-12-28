"""Contact sheet pages from render_contact_frames.py output (preview only; labels exist ONLY on the review sheet,
never in shot renders). Usage: python scripts/make_contact_sheet.py previews/contact_v1 [shots_per_page]"""
import re
import sys
import pathlib

from PIL import Image, ImageDraw

src = pathlib.Path(sys.argv[1]); per = int(sys.argv[2]) if len(sys.argv) > 2 else 5
files = sorted(src.glob("S*_*.png"))
shots = {}
for f in files:
    m = re.match(r"(S\d\d)_(\w+?)_f(\d+)", f.stem)
    if m:
        shots.setdefault(m.group(1), []).append((int(m.group(3)), f))
ids = sorted(shots)
TW, TH, LAB = 216, 384, 26
for p in range(0, len(ids), per):
    page = ids[p:p + per]
    cols = max(len(shots[s]) for s in page)
    img = Image.new("RGB", (TW * cols, (TH + LAB) * len(page)), (18, 18, 18))
    d = ImageDraw.Draw(img)
    for r, sid in enumerate(page):
        for c, (fr, f) in enumerate(sorted(shots[sid])):
            im = Image.open(f).convert("RGB").resize((TW, TH))
            img.paste(im, (c * TW, r * (TH + LAB) + LAB))
            d.text((c * TW + 4, r * (TH + LAB) + 6), f"{sid} f{fr}", fill=(235, 235, 235))
    out = src / f"contact_sheet_{p // per + 1}.png"
    img.save(out); print("SHEET", out)
