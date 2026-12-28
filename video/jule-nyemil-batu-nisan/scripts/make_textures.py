"""Tekstur 2D (PIL) -> assets/textures/*.png. Teks ditanam sebagai gambar: aman di Linux (Vast.ai).
python scripts/make_textures.py"""
import math
import random
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "textures"
OUT.mkdir(parents=True, exist_ok=True)
FD = r"C:\Windows\Fonts"
BLK, BOLD, SERIF, COMIC = "ariblk.ttf", "arialbd.ttf", "georgiab.ttf", "comicbd.ttf"
FOTO = Path(r"D:\Anim\video\jule-nyemil-ban-stum\assets\textures\jule_foto.png")
KIPAS = Path(r"D:\Anim\video\ketika-maneh-jadi-mie-ayam\qa\kipas\04_depan.png")


def f(n, s):
    return ImageFont.truetype(f"{FD}\\{n}", s)


def ct(d, xy, s, n, size, fill, maxw=None, stroke=0, sf=(0, 0, 0)):
    while maxw and d.textlength(s, font=f(n, size)) > maxw:
        size -= 2
    d.text(xy, s, font=f(n, size), fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=sf)


def ukir(name, W, H, lines):
    """Teks pahatan RGBA: isi gelap, bibir kanan-bawah terang (cahaya dari kiri atas)."""
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    for y, s, n, size in lines:
        ct(d, (W / 2, y), s, n, size, 255, W * .95)
    hi = ImageChops.subtract(ImageChops.offset(m, 5, 5), m)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    im.paste((255, 255, 250, 255), mask=hi)
    im.paste((38, 36, 42, 255), mask=m)
    im.save(OUT / name)


def grad(W, H, a, b):
    im = Image.new("RGB", (1, H))
    for y in range(H):
        k = y / (H - 1)
        im.putpixel((0, y), tuple(int(a[j] * (1 - k) + b[j] * k) for j in range(3)))
    return im.resize((W, H))


def nasi(W, H):
    im = grad(W, H, (200, 40, 40), (150, 20, 25))
    d = ImageDraw.Draw(im)
    c = W / 2
    d.ellipse((W * .06, H * .66, W * .94, H * .94), fill=(245, 245, 240))
    d.ellipse((W * .12, H * .68, W * .88, H * .90), fill=(70, 140, 60))
    d.polygon([(c, H * .16), (W * .24, H * .78), (W * .76, H * .78)], fill=(250, 196, 30))
    d.ellipse((W * .24, H * .72, W * .76, H * .85), fill=(250, 196, 30))
    random.seed(2)
    for _ in range(500):
        y = random.uniform(.2, .82)
        w = min(.26, (y - .16) / .62 * .26)
        x = .5 + random.uniform(-w, w)
        d.ellipse((x * W, y * H, x * W + 7, y * H + 4), fill=random.choice([(255, 220, 80), (232, 170, 20)]))
    for x in (.42, .58):
        d.ellipse((x * W - 13, H * .55 - 16, x * W + 13, H * .55 + 16), fill=(20, 20, 24))
    d.arc((W * .43, H * .56, W * .57, H * .65), 10, 170, fill=(20, 20, 24), width=6)
    d.ellipse((W * .74, H * .72, W * .88, H * .82), fill=(255, 250, 240))
    d.ellipse((W * .78, H * .745, W * .84, H * .795), fill=(255, 170, 30))
    return im


def ktp(name, mode):
    W, H = 1600, 1000
    im = grad(W, H, (120, 185, 240), (175, 215, 235)) if mode == 0 else grad(W, H, (255, 214, 90), (250, 180, 40))
    d = ImageDraw.Draw(im)
    for k in range(14):
        d.arc((-400 + k * 90, 200, 900 + k * 90, 1500), 190, 340, fill=(190, 220, 245) if mode == 0 else (255, 226, 130), width=3)
    ct(d, (W / 2, 70), "PROVINSI ALAM KAMARI", BLK, 58, (20, 40, 90))
    ct(d, (W / 2, 145), "KARTU TANDA JULE", BLK, 58, (20, 40, 90))
    foto = ImageOps.fit(Image.open(FOTO).convert("RGB"), (420, 560)) if mode == 0 else nasi(420, 560)
    im.paste(foto, (1110, 250))
    d.rectangle((1110, 250, 1530, 810), outline=(255, 255, 255), width=8)
    rows = [("Nama", "JULE"), ("Camilan", "BATU NISAN"), ("Alamat", "BELAKANG RUMAH"),
            ("Pekerjaan", "SCROLL TIKTOK" if mode == 0 else "SARAPAN")]
    for i, (a, b) in enumerate(rows):
        y = 290 + i * 105
        d.text((70, y), a, font=f(BOLD, 48), fill=(25, 30, 50), anchor="lm")
        d.text((370, y), ": " + b, font=f(BOLD, 52), fill=(25, 30, 50), anchor="lm")
    col = (30, 120, 70) if mode == 0 else (200, 25, 25)
    d.rounded_rectangle((60, 720, 1060, 930), 30, fill=(255, 255, 255), outline=col, width=12)
    ct(d, (560, 770), "STATUS", BLK, 46, col)
    ct(d, (560, 860), "MANUSIA" if mode == 0 else "NASI KUNING", BLK, 104, col, 940)
    im.save(OUT / name)


def monitor(name, mode):
    W, H = 1280, 960
    im = grad(W, H, (6, 26, 34), (4, 12, 20))
    d = ImageDraw.Draw(im)
    g = (70, 255, 190)
    for x in range(0, W, 64):
        d.line([(x, 0), (x, H)], fill=(10, 44, 52))
    for y in range(0, H, 64):
        d.line([(0, y), (W, y)], fill=(10, 44, 52))
    d.rectangle((0, 0, W, 96), fill=(10, 90, 90))
    ct(d, (W / 2, 48), "ALAT PENDETEKSI MEDIS", BLK, 56, (255, 255, 255))
    if mode == 0:
        ct(d, (W / 2, 300), "MEMINDAI...", BLK, 130, g, 1100)
        d.rounded_rectangle((140, 430, 1140, 520), 30, outline=g, width=8)
        d.rounded_rectangle((156, 446, 760, 504), 20, fill=g)
        pts = []
        for x in range(60, W - 60, 6):
            k = (x % 260) / 260
            pts.append((x, 740 - 130 * math.exp(-((k - .5) / .035) ** 2) + 60 * math.exp(-((k - .58) / .03) ** 2)))
        d.line(pts, fill=g, width=8)
    else:
        k = Image.open(KIPAS).convert("L")
        w, h = k.size
        k = ImageOps.autocontrast(k.crop((int(w * .15), int(h * .18), int(w * .85), int(h * .87))), cutoff=(35, 0))
        k = ImageOps.fit(k, (500, 700))
        im.paste(ImageOps.colorize(k, (4, 26, 34), (150, 255, 220)), (50, 140))
        d.rectangle((50, 140, 550, 840), outline=g, width=6)
        ct(d, (915, 200), "HASIL:", BLK, 64, g)
        ct(d, (915, 310), "KIPAS", BLK, 150, (255, 230, 60), 660)
        ct(d, (915, 450), "ANGIN", BLK, 150, (255, 230, 60), 660)
        ct(d, (915, 580), "HOBI: SCROLL TIKTOK", BLK, 60, (255, 255, 255), 660)
        ct(d, (915, 680), "MANUSIA: 0%", BLK, 70, (255, 90, 90), 660)
        ct(d, (915, 780), "KECEPATAN: 3", BLK, 60, g, 660)
        d.rectangle((0, 870, W, H), fill=(200, 30, 30))
        ct(d, (W / 2, 914), "BUKAN PASIEN", BLK, 64, (255, 255, 255))
    im.save(OUT / name)


def papan(name, W, H, bg, lines, border=(255, 255, 255)):
    im = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((14, 14, W - 14, H - 14), 28, outline=border, width=8)
    for y, s, n, size, col in lines:
        ct(d, (W / 2, y), s, n, size, col, W * .9)
    im.save(OUT / name)


def bungkus():
    W, H = 900, 1200
    im = grad(W, H, (110, 82, 165), (52, 34, 92))
    d = ImageDraw.Draw(im)
    for a in range(0, 360, 20):
        d.pieslice((-300, 0, 1200, 1500), a, a + 9, fill=(128, 98, 186))
    ct(d, (W / 2, 190), "KERIPIK", BLK, 150, (255, 226, 70), 800, 10, (40, 20, 70))
    ct(d, (W / 2, 340), "NISAN", BLK, 200, (255, 255, 255), 800, 12, (40, 20, 70))
    d.rounded_rectangle((270, 470, 630, 960), 175, fill=(178, 180, 186), outline=(70, 70, 82), width=12)
    d.rectangle((276, 800, 624, 960), fill=(178, 180, 186))
    for dx in (0, 70, 140):
        d.ellipse((520 + dx * .6, 440 + dx, 660 + dx * .6, 580 + dx), fill=(100, 74, 154))
    ct(d, (420, 730), "KRIUK", BLK, 76, (70, 70, 82), 270)
    ct(d, (W / 2, 1040), "RASA TANAH BASAH", BLK, 70, (255, 226, 70), 800, 6, (40, 20, 70))
    ct(d, (W / 2, 1125), "bikin gigi rontok", COMIC, 52, (255, 255, 255))
    im.save(OUT / "bungkus_keripik.png")


ukir("ukiran_dahi.png", 1400, 620, [(150, "JULE", SERIF, 270), (380, "WILUJEUNG ENJING", SERIF, 140), (530, "KAMARI", SERIF, 140)])
ukir("ukiran_nisan.png", 1000, 900, [(130, "DI SINI TERTIDUR", SERIF, 80), (320, "SI ANU", SERIF, 210),
                                     (520, "LAHIR: ISUKAN", SERIF, 90), (640, "WAFAT: KAMARI", SERIF, 90), (800, "JANGAN DICEMIL", SERIF, 84)])
ktp("ktp_manusia.png", 0)
ktp("ktp_nasikuning.png", 1)
monitor("monitor_pindai.png", 0)
monitor("monitor_kipas.png", 1)
bungkus()
W_ = (255, 255, 255)
papan("papan_igd.png", 1400, 360, (190, 25, 35), [(130, "RUMAH SAKIT", BLK, 130, W_), (265, "KHUSUS MANUSIA", BLK, 90, (255, 230, 90))])
papan("papan_kelurahan.png", 1600, 420, (30, 92, 62), [(120, "KANTOR KELURAHAN", BLK, 130, W_), (240, "DESA KAMARI", BLK, 90, (255, 226, 90)), (340, "buka: kadang-kadang", BOLD, 56, W_)])
papan("papan_loket.png", 900, 300, (245, 243, 235), [(95, "LOKET 3", BLK, 100, (30, 92, 62)), (215, "GANTI STATUS KTP", BLK, 66, (190, 30, 30))], (30, 92, 62))
papan("papan_akuarium.png", 1200, 420, (236, 226, 196), [(120, "LUMUT JULID", BLK, 140, (34, 96, 44)), (250, "(dulunya Jule)", BOLD, 80, (60, 60, 60)), (350, "jangan diajak ngobrol", BOLD, 60, (60, 60, 60))], (34, 96, 44))
papan("papan_mimbar.png", 1000, 420, (140, 18, 28), [(140, "PIDATO", BLK, 170, (255, 222, 110)), (310, "PAK PRESIDEN", BLK, 100, W_)], (255, 222, 110))
papan("poster_mata.png", 700, 1000, W_, [(130, "K", BLK, 220, (20, 20, 20)), (330, "I P", BLK, 150, (20, 20, 20)), (490, "A S A", BLK, 110, (20, 20, 20)), (620, "N G I N", BLK, 80, (20, 20, 20)), (740, "S C R O L L", BLK, 56, (20, 20, 20)), (850, "T E R U S  Y A", BLK, 36, (20, 20, 20))], (30, 120, 140))
print(sorted(p.name for p in OUT.iterdir()))
