"""Tekstur tukang-ledeng (Pillow): python scripts/make_ui.py -> assets/tex/ui/*.png. Bahasa Indonesia, tanpa merek, lambang resmi, atau alamat."""
import calendar, pathlib, random
from PIL import Image, ImageDraw, ImageFont
OUT = pathlib.Path(__file__).resolve().parents[1] / "assets/tex/ui"; OUT.mkdir(parents=True, exist_ok=True)
def F(s, n="arialbd.ttf"): return ImageFont.truetype(rf"C:\Windows\Fonts\{n}", s)
def K(w, h, c): im = Image.new("RGB", (w, h), c); return im, ImageDraw.Draw(im)
def S(im, n): im.save(OUT / f"{n}.png")
TINTA, rnd = (30, 38, 78), random.Random(3)
# surat protes: ditulis bertahap (surat_00 kosong .. surat_24 selesai); surat_24 = surat utuh
L = [("SALURAN KAMI", 100), ("MAMPET.", 150), ("MOHON SEGERA", 92), ("DIPERBAIKI.", 92)]; total = sum(len(t) for t, _ in L)
for f in range(25):
    im, d = K(1000, 1400, (236, 228, 204)); n = round(total * f / 24); y = 170
    for i in range(16): d.line((70, 330 + i * 66, 930, 330 + i * 66), fill=(206, 200, 184), width=3)
    for t, s in L:
        d.text((90, y), t[:max(0, n)], font=F(s, "segoeprb.ttf"), fill=TINTA); n -= len(t); y += round(s * 1.55)
    S(im, f"surat_{f:02d}")
im, d = K(1080, 1350, (240, 234, 218)); d.rectangle((0, 0, 1080, 520), fill=(150, 34, 28)); d.text((540, 145), "FEBRUARI", font=F(170), fill=(250, 242, 226), anchor="mm"); d.text((540, 365), "1983", font=F(300), fill=(250, 242, 226), anchor="mm")
for i, h in enumerate(("S", "S", "R", "K", "J", "S", "M")): d.text((120 + i * 140, 610), h, font=F(66), fill=(150, 34, 28) if i == 6 else (70, 62, 58), anchor="mm")
for r, w in enumerate(calendar.monthcalendar(1983, 2)):
    for i, t in enumerate(w):
        if t: d.text((120 + i * 140, 740 + r * 125), str(t), font=F(76), fill=(150, 34, 28) if i == 6 else (44, 40, 40), anchor="mm")
S(im, "kalender_1983")
im, d = K(1000, 1400, (232, 226, 210)); d.text((500, 120), "HASIL PERIKSA", font=F(108), fill=(44, 40, 44), anchor="mm"); d.line((70, 205, 930, 205), fill=(44, 40, 44), width=8)
d.text((80, 290), "Jenis daging:", font=F(70, "arial.ttf"), fill=(80, 74, 70)); d.text((500, 520), "AYAM", font=F(250), fill=(36, 34, 40), anchor="mm")
for i in range(8): d.rounded_rectangle((80, 760 + i * 70, 80 + 840 * rnd.uniform(.55, 1), 780 + i * 70), 8, fill=(178, 170, 156))
S(im, "formulir")
im, d = K(1200, 420, (238, 230, 208)); d.rectangle((14, 14, 1186, 406), outline=(120, 36, 30), width=10); d.text((600, 150), "DENNIS NILSEN", font=F(136), fill=(34, 32, 36), anchor="mm"); d.text((600, 310), "1983", font=F(140), fill=(120, 36, 30), anchor="mm"); S(im, "label_map")
im, d = K(700, 300, (232, 226, 210)); d.text((350, 150), "BUKTI", font=F(170), fill=(120, 36, 30), anchor="mm"); S(im, "label_bukti")
im, d = K(800, 800, (196, 176, 146))   # kertas dinding rumah lama
for y in range(8):
    for x in range(8): a, b = x * 100 + (y % 2) * 50, y * 100; d.ellipse((a + 34, b + 26, a + 66, b + 74), fill=(178, 146, 116)); d.ellipse((a + 43, b + 40, a + 57, b + 60), fill=(150, 108, 86))
S(im, "wallpaper")
print(len(list(OUT.glob("*.png"))), "tekstur")
