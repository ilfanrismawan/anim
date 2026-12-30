"""Tekstur 2D (PIL) -> assets/textures/*.png"""
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
OUT = Path(__file__).resolve().parents[1] / "assets" / "textures"
F = lambda n, s: ImageFont.truetype(rf"C:\Windows\Fonts\{n}", s)
BLK, BOLD, COMIC, SEG = "ariblk.ttf", "arialbd.ttf", "comicbd.ttf", "segoeuib.ttf"


def ct(d, xy, s, n, size, fill, maxw=None, **k):
    while maxw and d.textlength(s, font=F(n, size)) > maxw:
        size -= 2
    d.text(xy, s, font=F(n, size), fill=fill, anchor="mm", **k)


# papan larangan (rasio 1.10 x .72)
W, H = 1100, 720
im = Image.new("RGB", (W, H), (238, 226, 196)); d = ImageDraw.Draw(im); random.seed(3)
for _ in range(500):
    x, y = random.randrange(W), random.randrange(H); d.line((x, y, x + random.randrange(20, 160), y), fill=(226, 212, 180), width=2)
d.rectangle((18, 18, W - 18, H - 18), outline=(170, 34, 30), width=14)
ct(d, (W / 2, 135), "DILARANG", BLK, 150, (178, 28, 26), 960)
ct(d, (W / 2, 290), "MENYALAKAN API", BLK, 110, (34, 28, 26), 960)
ct(d, (W / 2, 415), "DEKAT POHON BERINGIN", BLK, 78, (34, 28, 26), 960)
ct(d, (W / 2, 520), "apalagi malam tahun baru", COMIC, 62, (178, 28, 26), 940)
ct(d, (W / 2, 625), "ttd. Pak RT (serius ini)", COMIC, 50, (60, 52, 46), 900)
im.save(OUT / "papan_larangan.png")
# spanduk (rasio 3.0 x .8)
W, H = 1800, 480
im = Image.new("RGB", (W, H), (190, 32, 40)); d = ImageDraw.Draw(im)
d.rectangle((0, 0, W, 34), fill=(250, 200, 60)); d.rectangle((0, H - 34, W, H), fill=(250, 200, 60)); random.seed(5)
for _ in range(90):
    x, y, r = random.randrange(W), random.randrange(50, H - 50), random.randrange(4, 11); d.ellipse((x, y, x + r, y + r), fill=random.choice([(250, 200, 60), (255, 255, 255), (90, 190, 220)]))
ct(d, (W / 2, 175), "SELAMAT TAHUN BARU 2027", BLK, 130, (255, 255, 255), 1640, stroke_width=8, stroke_fill=(110, 12, 20))
ct(d, (W / 2, 340), "Karang Taruna Kampung Beringin", COMIC, 84, (255, 226, 120), 1500, stroke_width=5, stroke_fill=(110, 12, 20))
im.save(OUT / "spanduk.png")
# layar HP (rasio .066 x .140)
for jam, tgl, n, c in (("23:59", "Kamis, 31 Desember", "hp_2359.png", (14, 18, 40)), ("00:00", "Jumat, 1 Januari 2027", "hp_0000.png", (70, 24, 96))):
    im = Image.new("RGB", (780, 1654), c); d = ImageDraw.Draw(im); random.seed(9)
    for y in range(1654):
        k = y / 1654; d.line((0, y, 780, y), fill=tuple(int(v * (1.5 - k)) for v in c))
    if jam == "00:00":
        import math
        for cx, cy, R, col in ((200, 1050, 190, (255, 200, 80)), (560, 1240, 230, (255, 110, 150)), (420, 900, 120, (120, 220, 255))):
            for i in range(22):
                a = i * math.tau / 22; d.line((cx + math.cos(a) * R * .3, cy + math.sin(a) * R * .3, cx + math.cos(a) * R, cy + math.sin(a) * R), fill=col, width=9)
    ct(d, (390, 400), jam, SEG, 250, (255, 255, 255)); ct(d, (390, 580), tgl, SEG, 54, (225, 225, 240), 700)
    im.save(OUT / n)
# label korek kayu (rasio .056 x .036) & kotak kembang api (.30 x .22)
im = Image.new("RGB", (840, 540), (206, 44, 36)); d = ImageDraw.Draw(im)
d.rectangle((24, 24, 816, 516), outline=(255, 214, 90), width=12); d.ellipse((290, 130, 550, 390), fill=(255, 214, 90))
d.polygon([(420, 150), (490, 280), (470, 360), (370, 360), (350, 280)], fill=(226, 84, 30)); d.polygon([(420, 230), (455, 300), (440, 350), (400, 350), (385, 300)], fill=(255, 240, 170))
ct(d, (420, 78), "KOREK API", BLK, 82, (255, 255, 255)); ct(d, (420, 452), "CAP SOMPRAL", BLK, 82, (255, 255, 255), 740)
im.save(OUT / "label_korek.png")
im = Image.new("RGB", (900, 660), (36, 30, 92)); d = ImageDraw.Draw(im); random.seed(2)
for _ in range(120):
    x, y = random.randrange(900), random.randrange(660); d.ellipse((x, y, x + 7, y + 7), fill=random.choice([(255, 210, 80), (255, 110, 140), (110, 220, 255)]))
ct(d, (450, 200), "KEMBANG API", BLK, 120, (255, 214, 80), 820, stroke_width=8, stroke_fill=(150, 20, 50))
ct(d, (450, 350), "16 TEMBAKAN", BLK, 84, (255, 255, 255), 780); ct(d, (450, 510), "jauhkan dari jurig", COMIC, 66, (255, 170, 190), 780)
im.save(OUT / "label_kembangapi.png")
