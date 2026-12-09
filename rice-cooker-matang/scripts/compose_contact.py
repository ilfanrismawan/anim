"""Compose phase-7 contact sheets from stills (labels are added to the SHEET only, never to renders)."""
import json, pathlib
from PIL import Image, ImageDraw, ImageFont
P = pathlib.Path(__file__).resolve().parents[1]
st = P / "previews" / "phase7" / "stills"
plan = json.loads((P / "shot_plan.json").read_text(encoding="utf-8"))["shots"]
try:
    font = ImageFont.truetype("arial.ttf", 18)
except OSError:
    font = ImageFont.load_default()
def sheet(tag, name, cols=5):
    ims = []
    for s in plan:
        f = st / f"{s['id']}_{tag}.png"
        ims.append((s, Image.open(f).convert("RGB") if f.exists() else None))
    w, h = 270, 480
    rows = (len(ims) + cols - 1) // cols
    out = Image.new("RGB", (cols * w, rows * (h + 44)), (24, 24, 28))
    d = ImageDraw.Draw(out)
    for i, (s, im) in enumerate(ims):
        x, y = (i % cols) * w, (i // cols) * (h + 44)
        if im: out.paste(im.resize((w, h)), (x, y))
        d.text((x + 6, y + h + 4), f"{s['id'][5:]} {s['shot_size']} / {s['angle_family']}", fill=(235, 235, 235), font=font)
        d.text((x + 6, y + h + 23), f"{s['camera_move']}  {s['reveal_technique'] if s['reveal_technique']!='none' else ''}", fill=(160, 200, 255), font=font)
    out.save(P / "previews" / "phase7" / name); print("SHEET", name)
sheet("b", "contact_sheet_mid.png"); sheet("a", "contact_sheet_in.png"); sheet("c", "contact_sheet_out.png")
