"""Tekstur set one-shot: formulir, poster, dinding, layar grup keluarga, balon chat. Semua fiktif, tanpa logo."""
import random
import shutil
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import paint_guling_textures as G

T = Path(__file__).resolve().parents[1] / "assets/set_oneshot/textures"
T.mkdir(parents=True, exist_ok=True)
random.seed(7)


def F(s, b=True):
    return ImageFont.truetype("C:/Windows/Fonts/segoeui%s.ttf" % ("b" if b else ""), s)


# formulir izin
im = Image.new("RGB", (900, 1260), (252, 249, 238))
d = ImageDraw.Draw(im)
K = (36, 40, 56)
d.rectangle((34, 34, 866, 1226), outline=K, width=6)
d.text((450, 130), "FORMULIR IZIN", font=F(92), fill=K, anchor="mm")
d.text((450, 232), "JADI MIE AYAM", font=F(100), fill=(196, 48, 52), anchor="mm")
d.line((80, 310, 820, 310), fill=K, width=6)
for i, (a, b) in enumerate((("Nama", "MANEH"), ("Penyebab", "KETIDURAN"), ("Topping", "LENGKAP"))):
    d.text((90, 360 + i * 130), a, font=F(44, False), fill=(110, 112, 124))
    d.text((90, 404 + i * 130), b, font=F(68), fill=K)
d.text((450, 820), "Mengetahui,", font=F(48, False), fill=K, anchor="mm")
d.line((180, 1080, 720, 1080), fill=K, width=5)
d.text((450, 1140), "TIHANG LISTRIK", font=F(70), fill=K, anchor="mm")
im.save(T / "formulir.png")

# poster kamar
im = Image.new("RGB", (700, 980), (232, 84, 62))
d = ImageDraw.Draw(im)
d.text((350, 120), "MIE AYAM", font=F(128), fill=(255, 236, 190), anchor="mm")
d.ellipse((90, 330, 610, 850), fill=(246, 200, 96))
d.pieslice((130, 420, 570, 900), 0, 180, fill=(250, 248, 240))
for i in range(16):
    d.arc((150 + i * 12, 500 + (i % 3) * 22, 400 + i * 10, 700), 180, 360, fill=(214, 150, 50), width=9)
d.text((350, 915), "JANGAN DIMAKAN MALAM", font=F(46), fill=(255, 236, 190), anchor="mm")
im.save(T / "poster.png")

# layar chat
W, H = 1000, 2160
im = Image.new("RGB", (W, H), (232, 224, 210))
d = ImageDraw.Draw(im)
for i in range(420):
    x, y, r = random.randint(0, W), random.randint(250, H), random.randint(10, 26)
    c = (222, 213, 197)
    if i % 3 == 0:
        d.ellipse((x - r, y - r, x + r, y + r), outline=c, width=5)
    elif i % 3 == 1:
        d.arc((x - r, y - r, x + r, y + r), 20, 260, fill=c, width=6)
    else:
        d.line((x - r, y, x + r, y - r), fill=c, width=6)
d.rectangle((0, 0, W, 250), fill=(34, 110, 98))
d.ellipse((50, 66, 190, 206), fill=(246, 200, 96))
d.text((120, 134), "K", font=F(90), fill=(34, 110, 98), anchor="mm")
d.text((225, 96), "Alumni Grup Keluarga", font=F(66), fill=(255, 255, 255), anchor="lm")
d.text((225, 174), "Om Grup, Tante Stiker, +45", font=F(42, False), fill=(204, 232, 226), anchor="lm")
im.save(T / "layar.png")

# stiker selamat pagi
im = Image.new("RGB", (900, 900), (255, 214, 226))
d = ImageDraw.Draw(im)
for cx, cy, s, c in ((450, 430, 1.5, (226, 60, 84)), (200, 560, .8, (250, 170, 60)), (700, 560, .8, (250, 170, 60))):
    d.line((cx, cy, cx + 10, cy + 260 * s * .8), fill=(70, 150, 80), width=int(26 * s))
    for k in range(8):
        a = k * .7854
        import math
        x, y = cx + 78 * s * math.cos(a), cy + 78 * s * math.sin(a)
        d.ellipse((x - 58 * s, y - 58 * s, x + 58 * s, y + 58 * s), fill=c)
    d.ellipse((cx - 52 * s, cy - 52 * s, cx + 52 * s, cy + 52 * s), fill=(255, 240, 160))
d.text((450, 110), "SELAMAT PAGI", font=F(118), fill=(120, 40, 120), anchor="mm", stroke_width=10, stroke_fill=(255, 255, 255))
d.text((450, 810), "JAM 3 SUBUH", font=F(104), fill=(120, 40, 120), anchor="mm", stroke_width=10, stroke_fill=(255, 255, 255))
im.save(T / "stiker.png")

shutil.copy(G.T / "chat_om.png", T / "chat_om.png")      # balon yang sama persis dengan di WC
G.T = T
G.chat("chat_tahu.png", (218, 247, 200), "Tante Stiker", (40, 130, 96), ["Udah pada", "tahu, Om"], "03.01", True)
G.chat("chat_tiba.png", (255, 255, 255), "Om Grup", (214, 92, 60), ["Ini dari", "Tiba Hula"], "03.02", False)
