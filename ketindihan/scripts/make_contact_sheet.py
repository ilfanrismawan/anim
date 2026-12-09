"""Compose the review contact sheet (labels live ONLY on this QA sheet, never in rendered frames).
Usage: python scripts/make_contact_sheet.py"""
import json, pathlib, textwrap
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
    F = ImageFont.truetype("arial.ttf", 15); FB = ImageFont.truetype("arialbd.ttf", 17); FT = ImageFont.truetype("arialbd.ttf", 22)
except OSError:
    F = FB = FT = ImageFont.load_default()
d.text((12, 14), f"KETINDIHAN - camera blocking contact sheet (QA only) - VO-timed, {plan['fps']} fps, {plan['total_frames'] / plan['fps']:.1f}s - Eevee preview - frames: start | middle | end",
       fill=(230, 230, 230), font=FT)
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
    tech = s["reveal_technique"] if s["reveal_technique"] != "none" else ""
    d.text((cx, cy + TH + 4), f"{s['id']}  {s['duration_s']}s  {tech}", fill=(255, 210, 120), font=FB)
    d.text((cx, cy + TH + 26), f"{s['shot_size']} / {s['angle_family']} / {s['camera_move']}", fill=(170, 200, 255), font=F)
    for k, line in enumerate(textwrap.wrap(s.get("vo_text_spoken_here", s["narration"]), 58)[:2]):
        d.text((cx, cy + TH + 46 + k * 18), line, fill=(210, 210, 210), font=F)
out = ROOT / "previews" / "contact_sheet_v1.png"
sheet.save(out)
print("SAVED", out, sheet.size, "missing:", missing)
