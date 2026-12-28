"""Bendera tusuk gigi (dua sisi) dan pelat nomor risoles. Tanpa merek motor."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

T = Path(__file__).resolve().parents[1] / "assets/risoles/textures"
T.mkdir(parents=True, exist_ok=True)


def F(s):
    return ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", s)


def kartu(n, w, h, bg, fg, baris, tepi):
    im = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((14, 14, w - 14, h - 14), 22, outline=tepi, width=9)
    y = (h - sum(z * 1.14 for _, z in baris)) / 2 - 8
    for s, z in baris:
        d.text(((w - d.textlength(s, font=F(z))) / 2, y), s, font=F(z), fill=fg)
        y += z * 1.14
    im.save(T / n)


kartu("bendera_isi.png", 800, 480, (255, 244, 214), (170, 40, 30), [("RISOLES", 140), ("ISI: ???", 130)], (214, 60, 44))
kartu("bendera_wowo.png", 800, 480, (255, 255, 250), (24, 92, 62), [("BUBUR LEMU", 108), ("PUNYA", 80), ("PAK WOWO", 116)], (36, 130, 84))
kartu("pelat.png", 560, 200, (24, 24, 28), (245, 245, 240), [("R 160 LES", 104)], (245, 245, 240))
