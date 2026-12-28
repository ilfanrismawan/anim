"""Kain lurik guling, balon chat keluarga (tanpa logo aplikasi), dan pusaran air."""
import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

T = Path(__file__).resolve().parents[1] / "assets/guling/textures"
T.mkdir(parents=True, exist_ok=True)


def F(s, b=True):
    return ImageFont.truetype("C:/Windows/Fonts/segoeui%s.ttf" % ("b" if b else ""), s)


# garis kasur jadul: berulang 12 kali keliling guling
W, H = 1536, 1024
im = Image.new("RGB", (W, H), (246, 238, 220))
d = ImageDraw.Draw(im)
for i in range(12):
    x = i * 128
    d.rectangle((x + 22, 0, x + 58, H), fill=(58, 92, 158))
    d.rectangle((x + 66, 0, x + 72, H), fill=(58, 92, 158))
    d.rectangle((x + 96, 0, x + 106, H), fill=(206, 70, 74))
a = np.asarray(im).astype(float)
rng = np.random.default_rng(5)
a *= (.965 + .05 * rng.random((H, 1, 1))) * (.965 + .05 * rng.random((1, W, 1)))   # serat benang
Image.fromarray(np.clip(a, 0, 255).astype("uint8")).save(T / "lurik.png")


def chat(n, bg, nama, warna, teks, jam, centang):
    im = Image.new("RGB", (900, 520), bg)
    d = ImageDraw.Draw(im)
    d.text((60, 44), nama, font=F(66), fill=warna)
    for i, s in enumerate(teks):
        d.text((60, 122 + i * 136), s, font=F(122), fill=(28, 34, 36))
    d.text((610, 420), jam, font=F(46, False), fill=(110, 130, 120))
    if centang:
        for q in (0, 26):
            d.line([(752 + q, 452), (768 + q, 468), (802 + q, 430)], fill=(70, 160, 226), width=8)
    im.save(T / n)


chat("chat_om.png", (255, 255, 255), "Om Grup", (214, 92, 60), ["Yang bersih", "atuh!"], "05.02", False)
chat("chat_kamu.png", (218, 247, 200), "Tante Stiker", (40, 130, 96), ["Siap, Om!", "Gantian ya"], "05.03", True)

N = 1024
yy, xx = np.mgrid[0:N, 0:N] / N * 2 - 1
r, th = np.hypot(xx, yy), np.arctan2(yy, xx)
n = np.asarray(Image.fromarray((rng.random((20, 20)) * 255).astype("uint8")).resize((N, N), Image.BICUBIC)).astype(float) / 255
k = np.clip((np.sin(3 * th + 11 * np.sqrt(r + .02) + 1.6 * n) - .35) * 2.2, 0, 1)[..., None]
c = np.array([74, 166, 214.]) * (.8 + .3 * n[..., None]) * (1 - .7 * k) + np.array([238, 250, 255.]) * .7 * k
Image.fromarray(np.clip(c, 0, 255).astype("uint8")).save(T / "air.png")
