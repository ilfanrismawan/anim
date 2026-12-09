"""Render 1 representative mid-frame blocking still per shot (540x960 Eevee)
and tile into previews/contact_sheet_blocking.png for QA before final render.
Usage: python contact_sheet.py
"""
import pathlib
import subprocess
import sys
from PIL import Image, ImageDraw

PROJ = pathlib.Path(__file__).resolve().parents[1]
BLENDER = r"C:\Users\user\AppData\Local\Programs\Blender\blender-5.2.3-windows-x64\blender.exe"
SHOTS_DIR = PROJ / "scenes" / "shots"
STILLS_DIR = PROJ / "previews" / "blocking_stills"
STILLS_DIR.mkdir(parents=True, exist_ok=True)

EXPR = (
    "import bpy, sys; "
    "sc=bpy.context.scene; "
    "mid=(sc.frame_start+sc.frame_end)//2; "
    "sc.frame_set(mid); "
    "sc.render.resolution_x=540; sc.render.resolution_y=960; sc.render.resolution_percentage=100; "
    "sc.eevee.taa_render_samples=16; "
    "sc.render.filepath=sys.argv[-1]; "
    "bpy.ops.render.render(write_still=True)"
)

blends = sorted(SHOTS_DIR.glob("SHOT_*.blend"))
for b in blends:
    out_png = STILLS_DIR / f"{b.stem}.png"
    cmd = [BLENDER, "-b", "-y", str(b), "--python-expr", EXPR, "--", str(out_png)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0 or not out_png.is_file():
        print("FAIL", b.name, r.stderr[-400:])
        sys.exit(1)
    print("STILL", out_png.name)

# Tile into 6x3 contact sheet
src = sorted(STILLS_DIR.glob("SHOT_*.png"))
cols = 6
w, h = 270, 480
rows = (len(src) + cols - 1) // cols
sheet = Image.new("RGB", (cols * w, rows * (h + 24)), (22, 22, 26))
d = ImageDraw.Draw(sheet)
for i, p in enumerate(src):
    im = Image.open(p).convert("RGB").resize((w, h))
    x, y = (i % cols) * w, (i // cols) * (h + 24)
    sheet.paste(im, (x, y + 24))
    d.text((x + 6, y + 5), p.stem, fill=(235, 235, 240))
out_sheet = PROJ / "previews" / "contact_sheet_blocking.png"
sheet.save(out_sheet)
print("CONTACT_SHEET", out_sheet, len(src))
