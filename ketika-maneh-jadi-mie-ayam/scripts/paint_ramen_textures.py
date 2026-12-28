"""KTP parodi ("Kartu Tanda Pangsit", utuh dan luntur) serta permukaan kuah matcha berbusa.

Sengaja tidak meniru KTP asli: tanpa lambang negara, tanpa nomor dan data orang sungguhan."""
import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

T = Path(__file__).resolve().parents[1] / "assets/ramen/textures"
T.mkdir(parents=True, exist_ok=True)
W, H = 1200, 756


def F(s, b=True):
    return ImageFont.truetype("C:/Windows/Fonts/segoeui%s.ttf" % ("b" if b else ""), s)


im = Image.new("RGB", (W, H), (176, 214, 236))
d = ImageDraw.Draw(im)
for i in range(26):                      # pola gelombang mi
    y0 = i * 32 - 20
    d.line([(x, y0 + 12 * math.sin(x / 46 + i * .9)) for x in range(0, W + 8, 8)], fill=(158, 201, 228), width=7)
d.rectangle((0, 0, W, 118), fill=(38, 92, 148))
s = "KARTU TANDA PANGSIT"
d.text((84, 22), s, font=F(64), fill=(255, 255, 255))
d.text((892, 46), "KOTA MANGKOK", font=F(27), fill=(255, 226, 120))
INK = (22, 34, 62)
for i, (a, b) in enumerate((("Nama", "MANEH"), ("Alamat", "MANGKOK NO. 2"), ("Pekerjaan", "MIE AYAM"), ("Status", "HANEUT"), ("Berlaku", "SAMPAI KENYANG"))):
    y = 156 + i * 100
    d.text((84, y), a, font=F(32, False), fill=(50, 70, 104))
    d.text((84, y + 32), b, font=F(54), fill=INK)
d.rounded_rectangle((690, 150, 1150, 690), 18, fill=(206, 48, 44), outline=(255, 255, 255), width=10)
im.save(T / "ktp.png")

# luntur: tinta meleleh ke bawah dan ternoda matcha
a = np.asarray(im).astype(float)
rng = np.random.default_rng(7)
g = np.convolve(np.repeat(rng.random(W // 10 + 8), 10), np.ones(21) / 21, "same")[:W]
out = a.copy()
for x in range(W):
    L = int(30 + 150 * max(0, g[x] - .28))
    k = np.exp(-np.arange(L) / (L * .45))
    kol = a[:, x, :]
    gelap = 255 - kol
    for c in range(3):
        m = np.convolve(gelap[:, c], k / k.sum() * 1.0, "full")[:H]
        out[:, x, c] = 255 - np.maximum(m, gelap[:, c] * .25)
noda = np.asarray(Image.fromarray((rng.random((12, 18)) * 255).astype("uint8")).resize((W, H), Image.BICUBIC)).astype(float)[..., None] / 255
hijau = np.array([128, 172, 84.])
mx = np.clip(noda * 1.1 - .25, 0, .7)
out = out * (1 - mx) + hijau * mx
Image.fromarray(np.clip(out, 0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(2.2)).save(T / "ktp_luntur.png")

# kuah matcha: pusaran krim dan gelembung busa
N = 1024
yy, xx = np.mgrid[0:N, 0:N] / N * 2 - 1
r, th = np.hypot(xx, yy), np.arctan2(yy, xx)
n = np.asarray(Image.fromarray((rng.random((24, 24)) * 255).astype("uint8")).resize((N, N), Image.BICUBIC)).astype(float) / 255
s = np.sin(2 * th + 9 * r + 2.2 * n)
k = np.clip((s - .45) * 3, 0, 1) * np.clip((r - .06) * 8, 0, 1) * np.clip((.98 - r) * 6, 0, 1)
c = np.array([112, 152, 52.]) * (.86 + .25 * n[..., None])
c = c * (1 - .72 * k[..., None]) + np.array([222, 232, 176.]) * .72 * k[..., None]
im = Image.fromarray(np.clip(c, 0, 255).astype("uint8"))
d = ImageDraw.Draw(im, "RGBA")
for _ in range(900):
    q, t = math.sqrt(rng.random()) * .97, rng.random() * 2 * math.pi
    if q < .72 and rng.random() < .75:
        continue
    x, y, z = N / 2 * (1 + q * math.cos(t)), N / 2 * (1 + q * math.sin(t)), rng.uniform(2, 9)
    d.ellipse((x - z, y - z, x + z, y + z), fill=(214, 228, 160, 150), outline=(240, 246, 206, 220))
im.save(T / "kuah.png")
