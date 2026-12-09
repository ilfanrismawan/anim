"""Compose the 19-shot QA contact sheet (labels live ONLY on this QA sheet, never in rendered frames).
Usage: python scripts/make_contact_sheet.py
"""
import json
import pathlib
import textwrap
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[1]
plan = json.loads((ROOT / "shot_plan.json").read_text(encoding="utf-8"))
src = ROOT / "previews" / "contact"
TW, TH, GAP, CAP = 150, 267, 4, 92
COLS = 4
cell_w = TW * 3 + GAP * 2 + 16
cell_h = TH + CAP + 16
rows = (len(plan["shots"]) + COLS - 1) // COLS
HEAD = 60
sheet = Image.new("RGB", (cell_w * COLS, HEAD + cell_h * rows), (18, 18, 22))
d = ImageDraw.Draw(sheet)
try:
    F = ImageFont.truetype("arial.ttf", 14)
    FB = ImageFont.truetype("arialbd.ttf", 16)
    FT = ImageFont.truetype("arialbd.ttf", 21)
except OSError:
    F = FB = FT = ImageFont.load_default()

fps = plan["fps"]
d.text(
    (12, 16),
    f"POCONG FOLKLORE - 60 fps camera blocking contact sheet (QA only) - {plan['total_frames'] / fps:.2f}s ({plan['total_frames']}f) - start | mid | end",
    fill=(230, 230, 230),
    font=FT,
)
missing = []
for i, s in enumerate(plan["shots"]):
    cx, cy = (i % COLS) * cell_w + 8, HEAD + (i // COLS) * cell_h + 8
    for j, tag in enumerate("abc"):
        hits = sorted(src.glob(f"{s['id']}_{tag}_f*.png"))
        if hits:
            im = Image.open(hits[0]).convert("RGB").resize((TW, TH))
            sheet.paste(im, (cx + j * (TW + GAP), cy))
        else:
            missing.append(f"{s['id']}_{tag}")
            d.rectangle([cx + j * (TW + GAP), cy, cx + j * (TW + GAP) + TW, cy + TH], outline=(200, 60, 60))
    dur_s = (s["end_frame"] - s["start_frame"] + 1) / fps
    tech = s.get("reveal_technique", "none")
    tech = tech if tech != "none" else ""
    d.text((cx, cy + TH + 4), f"{s['id']}  {dur_s:.2f}s ({s['start_frame']}-{s['end_frame']})  {tech}", fill=(255, 210, 120), font=FB)
    d.text((cx, cy + TH + 25), f"{s['shot_size']} / {s['angle_family']} / {s['camera_move']}", fill=(170, 200, 255), font=F)
    for k, line in enumerate(textwrap.wrap(s["narration"], 56)[:2]):
        d.text((cx, cy + TH + 45 + k * 18), line, fill=(215, 215, 215), font=F)

out = ROOT / "previews" / "contact_sheet_v1_60fps.png"
sheet.save(out)
print("SAVED", out, sheet.size, "missing:", missing)
