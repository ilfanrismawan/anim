"""Make labelled-free contact sheets (review only) from a preview folder: python polish_contact_sheet.py <dir> <out_prefix> <glob> [cols]"""
import sys, pathlib
from PIL import Image
d, out, pat = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3]
cols = int(sys.argv[4]) if len(sys.argv) > 4 else 6
files = sorted(d.glob(pat))
w, h = 270, 480
rows = (len(files) + cols - 1) // cols
sheet = Image.new("RGB", (cols * w, rows * h), (128, 128, 128))
for i, f in enumerate(files):
    sheet.paste(Image.open(f).convert("RGB").resize((w, h)), ((i % cols) * w, (i // cols) * h))
sheet.save(out)
print(out, [f.name for f in files])
