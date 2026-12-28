"""Pita struk cicilan, papan '0%' bolak-balik, dan kalender jatuh tempo (semua fiktif, tanpa merek)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

T = Path(__file__).resolve().parents[1] / "assets/badai/textures"
T.mkdir(parents=True, exist_ok=True)


def F(s):
    return ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", s)


# pita struk: berulang sepanjang pita, perbandingan 16:1
W, H = 4096, 256
im = Image.new("RGB", (W, H), (252, 248, 236))
d = ImageDraw.Draw(im)
for y in (16, 236):
    for x in range(0, W, 64):
        d.rectangle((x, y, x + 36, y + 6), fill=(150, 150, 160))
for x, s, c in ((90, "CICILAN KE-7 DARI 99", (36, 40, 56)), (1500, "Rp 99.000", (206, 48, 52)), (2160, "JATUH TEMPO: HARI INI", (36, 40, 56)), (3700, "LAGI", (206, 48, 52))):
    d.text((x, 122), s, font=F(124), fill=c, anchor="lm")
im.save(T / "struk.png")


def papan(n, bg, fg, a, b, sa, sb):
    im = Image.new("RGB", (900, 520), bg)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((22, 22, 878, 498), 46, outline=fg, width=12)
    d.text((450, 160), a, font=F(sa), fill=fg, anchor="mm")
    d.text((450, 340), b, font=F(sb), fill=fg, anchor="mm")
    im.save(T / n)


papan("papan_depan.png", (255, 226, 92), (196, 52, 60), "CICILAN", "0%*", 140, 250)
papan("papan_belakang.png", (196, 40, 48), (255, 244, 214), "*S&K", "BERLAKU", 190, 170)

im = Image.new("RGB", (512, 560), (252, 250, 244))
d = ImageDraw.Draw(im)
d.rectangle((0, 0, 512, 130), fill=(206, 48, 52))
d.text((256, 64), "TANGGAL", font=F(82), fill=(255, 255, 255), anchor="mm")
d.text((256, 330), "25", font=F(300), fill=(36, 40, 56), anchor="mm")
d.ellipse((58, 160, 454, 530), outline=(206, 48, 52), width=18)
im.save(T / "kalender.png")
