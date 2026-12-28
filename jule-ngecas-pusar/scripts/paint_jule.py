"""Tekstur proyek jule-ngecas-pusar. python scripts/paint_jule.py
Hasil: assets/props_jule/textures (layar HP, stiker, nota, jam, profil VN, globe)
       assets/sets_jule/textures (papan konter, rak voucher, label kulkas).
Semua generik: tanpa logo aplikasi, operator, atau merek."""
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

R = Path(__file__).resolve().parents[1] / "assets"
TP = R / "props_jule/textures"
TS = R / "sets_jule/textures"
TP.mkdir(parents=True, exist_ok=True)
TS.mkdir(parents=True, exist_ok=True)
FB, FR, FH = "C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/comicbd.ttf"
F = lambda p, s: ImageFont.truetype(p, s)
W, H = 540, 1170
rnd = random.Random(19)


def ctext(d, xy, t, font, fill):
    b = d.textbbox((0, 0), t, font=font)
    d.text((xy[0] - (b[2] - b[0]) / 2, xy[1] - (b[3] - b[1]) / 2 - b[1]), t, font=font, fill=fill)


def status(d, jam, pct):
    d.text((30, 24), jam, font=F(FB, 30), fill=(235, 235, 245))
    c = (235, 70, 70) if pct <= 5 else (90, 220, 120) if pct >= 100 else (235, 235, 245)
    d.rounded_rectangle([450, 30, 500, 54], 5, outline=(235, 235, 245), width=3)
    d.rectangle([501, 37, 505, 47], fill=(235, 235, 245))
    if pct > 0:
        d.rectangle([454, 34, 454 + max(2, int(42 * min(pct, 100) / 100)), 50], fill=c)


def batt(pct, jam="23.59", notif=None, bg=(14, 16, 26), extra=None):
    im = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(im)
    status(d, jam, pct)
    red, green = (240, 64, 64), (80, 225, 120)
    col = red if pct <= 5 else green if pct >= 100 else (250, 200, 70) if pct < 50 else (120, 210, 255)
    # ikon baterai besar
    x0, y0, x1, y1 = 150, 300, 390, 760
    d.rounded_rectangle([x0, y0, x1, y1], 34, outline=(230, 232, 240), width=12)
    d.rounded_rectangle([225, 262, 315, 300], 12, fill=(230, 232, 240))
    if pct > 0:
        top = y1 - 18 - int((y1 - y0 - 36) * min(pct, 100) / 100)
        d.rounded_rectangle([x0 + 18, max(y0 + 18, top), x1 - 18, y1 - 18], 20, fill=col)
    # petir cas
    d.polygon([(285, 380), (225, 540), (272, 540), (250, 680), (320, 500), (272, 500), (300, 380)], fill=(255, 255, 255))
    ctext(d, (W / 2, 860), f"{pct}%", F(FB, 130), col)
    if notif:
        d.rounded_rectangle([30, 960, 510, 1120], 30, fill=(38, 42, 58))
        d.ellipse([52, 990, 112, 1050], fill=(90, 130, 255))
        ctext(d, (82, 1020), "!", F(FB, 40), (255, 255, 255))
        d.text((130, 985), notif[0], font=F(FB, 30), fill=(240, 240, 250))
        d.text((130, 1030), notif[1], font=F(FR, 30), fill=(190, 196, 215))
    if extra:
        extra(d, im)
    return im


NOTIF = ("Ujian online", "besok, 07.00")
for p in (1, 2, 3, 6, 12, 47, 88, 99):
    batt(p, "23.59" if p <= 2 else "00.12" if p <= 12 else "06.31", NOTIF).save(TP / f"hp_{p:03d}.png")
batt(-3, "00.47", NOTIF).save(TP / "hp_min3.png")
batt(100, "07.00", ("Ujian online", "KEMARIN, 07.00  (selesai)")).save(TP / "hp_100_kemarin.png")


def saver(d, im):
    d.rectangle([0, 120, W, 230], fill=(250, 170, 40))
    ctext(d, (W / 2, 175), "SAVER MODE", F(FB, 54), (30, 20, 10))
    # emoji nangis digambar sendiri
    cx, cy, r = W / 2, 1040, 70
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 205, 60))
    d.arc([cx - 40, cy - 35, cx - 10, cy - 5], 200, 340, fill=(60, 40, 20), width=7)
    d.arc([cx + 10, cy - 35, cx + 40, cy - 5], 200, 340, fill=(60, 40, 20), width=7)
    d.arc([cx - 30, cy + 15, cx + 30, cy + 55], 200, 340, fill=(60, 40, 20), width=8)
    d.ellipse([cx - 52, cy - 8, cx - 30, cy + 40], fill=(90, 170, 255))
    d.ellipse([cx + 30, cy - 8, cx + 52, cy + 40], fill=(90, 170, 255))


batt(1, "00.53", extra=saver).save(TP / "hp_saver.png")

# layar live (generik)
im = Image.new("RGB", (W, H), (60, 45, 70))
d = ImageDraw.Draw(im)
for y in range(H):
    d.line([(0, y), (W, y)], fill=(int(70 + 60 * y / H), int(50 + 30 * y / H), int(90 - 30 * y / H)))
d.rounded_rectangle([140, 300, 400, 700], 120, fill=(250, 220, 120))   # rambut pirang terurai
d.ellipse([180, 340, 360, 540], fill=(250, 222, 196))               # wajah selfie
d.ellipse([225, 420, 245, 445], fill=(40, 30, 30)); d.ellipse([295, 420, 315, 445], fill=(40, 30, 30))
d.arc([240, 470, 300, 505], 20, 160, fill=(150, 60, 70), width=6)
d.rectangle([330, 360, 360, 376], fill=(255, 120, 170))              # jepit pink
d.rounded_rectangle([140, 520, 400, 900], 80, fill=(190, 160, 230))  # hoodie lilac
status(d, "07.31", 1)
d.rounded_rectangle([28, 90, 130, 140], 12, fill=(235, 50, 80))
ctext(d, (79, 115), "LIVE", F(FB, 32), (255, 255, 255))
d.rounded_rectangle([142, 90, 290, 140], 12, fill=(0, 0, 0))
ctext(d, (216, 115), "1,2rb", F(FB, 30), (255, 255, 255))
for i, t in enumerate(["batre 1% ttp live??", "JULE KUAT BGT", "kok nyala ka"]):
    d.rounded_rectangle([28, 880 + i * 72, 400, 940 + i * 72], 22, fill=(0, 0, 0, 120))
    d.text((48, 893 + i * 72), t, font=F(FB, 28), fill=(255, 255, 255))
for i in range(9):
    x, y = 470 + rnd.randint(-25, 25), 1080 - i * 70
    d.text((x, y), "\u2665", font=F("C:/Windows/Fonts/seguisym.ttf", 46), fill=(255, 80 + i * 15, 120))
im.save(TP / "hp_live.png")

# stiker belakang HP
im = Image.new("RGB", (600, 300), (255, 236, 90))
d = ImageDraw.Draw(im)
d.rounded_rectangle([8, 8, 592, 292], 40, outline=(30, 30, 30), width=10)
ctext(d, (300, 70), "JANGAN DIPINJEM", F(FH, 50), (20, 20, 20))
ctext(d, (300, 190), "ABEL GEHU", F(FH, 96), (210, 40, 40))
im.save(TP / "stiker_abel.png")

# nota servis
im = Image.new("RGB", (600, 900), (250, 248, 236))
d = ImageDraw.Draw(im)
ctext(d, (300, 70), "NOTA SERVIS", F(FB, 54), (30, 30, 40))
d.line([(40, 120), (560, 120)], fill=(30, 30, 40), width=3)
rows = [("Unit", "Jule (manusia)"), ("Keluhan", "nyala terus"), ("", "mata = sein"), ("Ganti", "engsel lutut")]
for i, (a, b) in enumerate(rows):
    d.text((50, 160 + i * 70), a, font=F(FR, 34), fill=(70, 70, 80))
    d.text((250, 160 + i * 70), b, font=F(FB, 34), fill=(30, 30, 40))
for y in range(450, 470, 6):
    d.line([(40, y), (560, y)], fill=(160, 160, 170), width=1)
ctext(d, (300, 560), "BAYAR:", F(FB, 60), (30, 30, 40))
ctext(d, (300, 670), "10 GB", F(FB, 130), (200, 40, 40))
ctext(d, (300, 790), "(kuota malam)", F(FR, 46), (70, 70, 80))
im = im.filter(ImageFilter.GaussianBlur(.6))
im.save(TP / "nota.png")

# jam digital 7-segmen
SEG = {"0": "abcfed", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcfgd"}


def digit(d, x, y, ch, on=(255, 60, 50), off=(45, 14, 14)):
    w, h, t = 90, 170, 16
    segs = {"a": [x + t, y, x + w - t, y + t], "g": [x + t, y + h / 2 - t / 2, x + w - t, y + h / 2 + t / 2], "d": [x + t, y + h - t, x + w - t, y + h],
            "f": [x, y + t, x + t, y + h / 2 - t / 2], "b": [x + w - t, y + t, x + w, y + h / 2 - t / 2],
            "e": [x, y + h / 2 + t / 2, x + t, y + h - t], "c": [x + w - t, y + h / 2 + t / 2, x + w, y + h - t]}
    for k, r in segs.items():
        d.rounded_rectangle(r, 6, fill=on if k in SEG[ch] else off)


for jam in ("23.59", "00.00", "07.00"):
    im = Image.new("RGB", (512, 256), (12, 8, 8))
    d = ImageDraw.Draw(im)
    xs = [40, 150, 0, 290, 400]
    for ch, x in zip(jam, xs):
        if ch == ".":
            d.ellipse([253, 85, 271, 103], fill=(255, 60, 50))
            d.ellipse([253, 150, 271, 168], fill=(255, 60, 50))
        else:
            digit(d, x, 43, ch)
    im.filter(ImageFilter.GaussianBlur(1.2)).save(TP / f"jam_{jam.replace('.', '')}.png")

# foto profil wali kelas (generik)
im = Image.new("RGB", (512, 512), (110, 190, 170))
d = ImageDraw.Draw(im)
d.ellipse([136, 110, 376, 370], fill=(214, 170, 130))
d.pieslice([126, 80, 386, 300], 180, 360, fill=(60, 45, 40))
d.ellipse([190, 210, 230, 250], fill=(40, 30, 30))
d.ellipse([282, 210, 322, 250], fill=(40, 30, 30))
d.rectangle([180, 222, 240, 238], outline=(30, 30, 30), width=6)
d.rectangle([272, 222, 332, 238], outline=(30, 30, 30), width=6)
d.line([(240, 230), (272, 230)], fill=(30, 30, 30), width=6)
d.arc([215, 270, 297, 320], 20, 160, fill=(80, 40, 40), width=8)
d.pieslice([96, 360, 416, 640], 180, 360, fill=(70, 90, 150))
im.save(TP / "vn_profil.png")

# globe: benua palsu dari noise (tujuh gumpalan)
GW, GH = 1024, 512
im = Image.new("RGB", (GW, GH), (40, 110, 200))
d = ImageDraw.Draw(im)
for k in range(7):
    cx, cy = 70 + k * 140 + rnd.randint(-30, 30), rnd.randint(130, GH - 130)
    for _ in range(26):
        r = rnd.randint(18, 60)
        x, y = cx + rnd.randint(-80, 80), cy + rnd.randint(-45, 45)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(90, 175, 80))
im = im.filter(ImageFilter.GaussianBlur(3))
d = ImageDraw.Draw(im)
d.rectangle([0, 0, GW, 26], fill=(240, 245, 250))
d.rectangle([0, GH - 26, GW, GH], fill=(240, 245, 250))
im.save(TP / "globe.png")

# ---------------------------------------------------------------- set: konter
im = Image.new("RGB", (1600, 400), (240, 200, 40))
d = ImageDraw.Draw(im)
d.rectangle([0, 0, 1600, 400], outline=(30, 30, 30), width=16)
ctext(d, (800, 140), "KONTER JAYA SINYAL", F(FB, 130), (30, 30, 50))
ctext(d, (800, 300), "PULSA  •  KUOTA  •  AKSESORIS", F(FB, 70), (180, 30, 40))
im.save(TS / "papan_konter.png")

im = Image.new("RGB", (1200, 300), (255, 255, 255))
d = ImageDraw.Draw(im)
d.rectangle([0, 0, 1200, 300], outline=(220, 40, 40), width=20)
ctext(d, (600, 110), "TERIMA SERVIS", F(FB, 100), (220, 40, 40))
ctext(d, (600, 220), "MANUSIA", F(FB, 100), (30, 30, 40))
im.save(TS / "papan_servis.png")

im = Image.new("RGB", (1024, 512), (235, 235, 240))
d = ImageDraw.Draw(im)
cols = [(230, 60, 60), (60, 120, 230), (250, 190, 40), (60, 180, 110), (170, 80, 200), (240, 120, 40)]
for r in range(3):
    for c in range(8):
        x, y = 20 + c * 125, 20 + r * 165
        cc = cols[(r * 8 + c) % len(cols)]
        d.rounded_rectangle([x, y, x + 105, y + 145], 10, fill=cc)
        ctext(d, (x + 52, y + 50), ["5GB", "10GB", "25GB", "1GB", "3GB", "50GB"][(r + c) % 6], F(FB, 30), (255, 255, 255))
        ctext(d, (x + 52, y + 105), "VOUCHER", F(FB, 18), (255, 255, 255))
im.save(TS / "rak_voucher.png")

im = Image.new("RGB", (400, 200), (250, 250, 250))
d = ImageDraw.Draw(im)
ctext(d, (200, 100), "ES BATU", F(FH, 70), (40, 110, 200))
im.save(TS / "label_kulkas.png")
print("OK", len(list(TP.glob("*.png"))), "+", len(list(TS.glob("*.png"))))
