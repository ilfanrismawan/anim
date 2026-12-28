from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
root = Path(__file__).resolve().parents[1]
render_root = root / 'renders' / 'blocking'
out_root = root / 'previews' / 'blocking'
out_root.mkdir(parents=True, exist_ok=True)
shots = sorted(render_root.glob('S*'))
font_path = Path('C:/Windows/Fonts/arial.ttf')
font = ImageFont.truetype(str(font_path), 26) if font_path.exists() else ImageFont.load_default()
small_font = ImageFont.truetype(str(font_path), 18) if font_path.exists() else ImageFont.load_default()
thumb_w, thumb_h = 216, 384
for shot in shots:
    files = sorted(shot.glob('*.png'))
    strip = Image.new('RGB', (thumb_w * len(files), thumb_h + 52), (24, 26, 32))
    draw = ImageDraw.Draw(strip)
    draw.text((12, 12), f'{shot.name}  |  blocking samples', font=font, fill=(245, 245, 245))
    for i, path in enumerate(files):
        with Image.open(path) as im:
            im = im.convert('RGB').resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
        strip.paste(im, (i * thumb_w, 52))
    strip.save(out_root / f'{shot.name}_contact.png', optimize=True)

cols, rows = 4, 4
cell_w, cell_h, label_h = 270, 480, 42
master = Image.new('RGB', (cols * cell_w, rows * (cell_h + label_h)), (20, 22, 28))
draw = ImageDraw.Draw(master)
for idx, shot in enumerate(shots):
    files = sorted(shot.glob('*.png'))
    if not files:
        continue
    mid = len(files) // 2
    with Image.open(files[mid]) as im:
        im = im.convert('RGB').resize((cell_w, cell_h), Image.Resampling.LANCZOS)
    x, y = (idx % cols) * cell_w, (idx // cols) * (cell_h + label_h)
    master.paste(im, (x, y + label_h))
    draw.text((x + 10, y + 8), f'{shot.name}  |  {files[mid].stem}', font=small_font, fill=(245, 245, 245))
master.save(out_root / 'contact_MASTER_ALL.png', optimize=True)
print(f'Wrote {len(shots)} per-shot contacts and master to {out_root}')
