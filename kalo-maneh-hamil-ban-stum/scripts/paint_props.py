"""Tekstur prop: layar HP (damkar, top global, menfess), buku PR, spanduk class meeting. python scripts/paint_props.py
Semua generik: tanpa logo aplikasi/game/merek."""
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = Path(__file__).resolve().parents[1] / "assets/sekolah_props/textures"
OUT.mkdir(parents=True, exist_ok=True)
FB = "C:/Windows/Fonts/arialbd.ttf"
FR = "C:/Windows/Fonts/arial.ttf"
FH = "C:/Windows/Fonts/comicbd.ttf"
f = lambda p, s: ImageFont.truetype(p, s)
W, H = 540, 1170


def ctext(d, xy, t, font, fill):
    b = d.textbbox((0, 0), t, font=font)
    d.text((xy[0] - (b[2] - b[0]) / 2, xy[1] - (b[3] - b[1]) / 2 - b[1]), t, font=font, fill=fill)


# ---------------------------------------------------------------- HP: panggil damkar 113
im = Image.new("RGB", (W, H), (18, 20, 28))
d = ImageDraw.Draw(im)
d.text((30, 26), "21.47", font=f(FB, 30), fill=(230, 230, 240))
d.rectangle([462, 32, 504, 52], outline=(230, 230, 240), width=3)
d.rectangle([466, 36, 480, 48], fill=(230, 230, 240))
ctext(d, (W / 2, 190), "113", f(FB, 150), (255, 255, 255))
ctext(d, (W / 2, 300), "Pemadam Kebakaran", f(FR, 34), (170, 176, 190))
keys = "123456789*0#"
for i, k in enumerate(keys):
    cx, cy = 120 + (i % 3) * 150, 430 + (i // 3) * 135
    d.ellipse([cx - 56, cy - 56, cx + 56, cy + 56], fill=(44, 48, 62))
    ctext(d, (cx, cy), k, f(FB, 48), (240, 240, 245))
d.ellipse([W / 2 - 66, 1000 - 66, W / 2 + 66, 1000 + 66], fill=(46, 200, 90))
d.polygon([(W / 2 - 30, 985), (W / 2 - 14, 970), (W / 2 + 4, 996), (W / 2 - 6, 1006), (W / 2 + 12, 1024), (W / 2 + 22, 1014), (W / 2 + 38, 1030), (W / 2 + 22, 1046),
           (W / 2 - 8, 1030), (W / 2 - 26, 1004)], fill=(255, 255, 255))
im.save(OUT / "hp_damkar.png")

# ---------------------------------------------------------------- HP: lencana top global (game generik)
im = Image.new("RGB", (W, H), (30, 14, 60))
d = ImageDraw.Draw(im)
for i in range(60):
    r = random.Random(i)
    x, y, s = r.randint(0, W), r.randint(0, H), r.randint(2, 5)
    d.ellipse([x, y, x + s, y + s], fill=(255, 230, 160))
for k, rr in enumerate(range(300, 0, -12)):
    c = (90 + k * 6, 40 + k * 5, 140 - k * 3)
    d.ellipse([W / 2 - rr, 470 - rr, W / 2 + rr, 470 + rr], fill=tuple(min(255, x) for x in c))
pts = [(W / 2 + math.cos(math.radians(90 + 72 * i)) * (190 if i % 2 == 0 else 190), 470 - math.sin(math.radians(90 + 72 * i)) * 190) for i in range(5)]
star = []
for i in range(10):
    a = math.radians(90 + 36 * i)
    r = 200 if i % 2 == 0 else 85
    star.append((W / 2 + math.cos(a) * r, 470 - math.sin(a) * r))
d.polygon(star, fill=(255, 196, 40), outline=(160, 90, 10))
d.polygon([(x * .55 + W / 2 * .45, y * .55 + 470 * .45) for x, y in star], fill=(255, 232, 120))
ctext(d, (W / 2, 760), "TOP GLOBAL", f(FB, 64), (255, 220, 90))
ctext(d, (W / 2, 840), "DAMKAR", f(FB, 80), (255, 90, 60))
ctext(d, (W / 2, 920), "#1  -  MVP", f(FB, 40), (230, 220, 255))
d.rounded_rectangle([120, 1010, 420, 1090], 30, fill=(255, 170, 30))
ctext(d, (W / 2, 1050), "MAIN LAGI", f(FB, 40), (60, 20, 10))
im.save(OUT / "hp_topglobal.png")

# ---------------------------------------------------------------- HP: menfess sekolah (base generik)
im = Image.new("RGB", (W, H), (250, 250, 252))
d = ImageDraw.Draw(im)
d.rectangle([0, 0, W, 120], fill=(255, 255, 255))
d.line([0, 120, W, 120], fill=(220, 222, 228), width=2)
ctext(d, (W / 2, 70), "menfess sekolah", f(FB, 36), (20, 20, 30))
d.ellipse([30, 160, 110, 240], fill=(120, 160, 230))
ctext(d, (70, 200), "MS", f(FB, 30), (255, 255, 255))
d.text((128, 168), "menfess sekolah", font=f(FB, 30), fill=(20, 20, 30))
d.text((128, 206), "@basesekolah  ·  3 thn", font=f(FR, 26), fill=(120, 124, 136))
txt = ["nder, tadi pagi ada cilok", "pake helm damkar nyemprot", "kuah di depan gerbang??", "ini beneran apa aku", "kurang tidur 😭"]
for i, t in enumerate(txt):
    d.text((40, 280 + i * 46), t.replace(" 😭", " (T_T)"), font=f(FR, 34), fill=(25, 25, 35))
# foto lama: cilok berhelm damkar (dipadatkan agar balasan muat)
d.rounded_rectangle([40, 520, 500, 790], 24, fill=(196, 214, 236))
d.rectangle([40, 700, 500, 790], fill=(150, 150, 156))
d.ellipse([190, 575, 350, 735], fill=(230, 218, 198), outline=(170, 150, 120), width=4)
d.pieslice([180, 540, 360, 700], 180, 360, fill=(214, 40, 32))
d.rectangle([172, 614, 368, 630], fill=(214, 40, 32))
d.rectangle([254, 560, 286, 602], fill=(255, 200, 40))
d.ellipse([232, 640, 252, 660], fill=(20, 20, 20))
d.ellipse([288, 640, 308, 660], fill=(20, 20, 20))
d.arc([244, 650, 296, 690], 20, 160, fill=(60, 20, 20), width=5)
for i in range(10):
    d.ellipse([360 + i * 8, 610 - i * 9, 374 + i * 8, 624 - i * 9], fill=(150, 90, 40))
for i, (lab, x) in enumerate((("12,4rb", 60), ("3.201", 200), ("98,7rb", 340))):
    d.text((x, 805), lab, font=f(FR, 28), fill=(110, 114, 126))
d.line([0, 852, W, 852], fill=(220, 222, 228), width=2)
# v2: balasan "editan AI?" bertumpuk
rep = [("anon", "editan AI?", (240, 150, 120)), ("anon", "editan AI ini mah", (130, 200, 160)), ("anon", "fix editan AI", (170, 150, 230)),
       ("anon", "editan AI? helmnya aneh", (240, 200, 90)), ("anon", "AI ya kak?", (120, 180, 230)), ("anon", "editan AI (T_T)", (230, 130, 180))]
for i, (nm, t, c) in enumerate(rep):
    y = 868 + i * 49
    d.ellipse([40, y + 4, 76, y + 40], fill=c)
    d.text((88, y + 2), nm, font=f(FB, 20), fill=(120, 124, 136))
    d.text((150, y + 4), t, font=f(FR, 27), fill=(30, 32, 44))
    d.text((W - 70, y + 6), "<3", font=f(FR, 20), fill=(190, 192, 200))
im.save(OUT / "hp_menfess.png")

# ---------------------------------------------------------------- buku PR matematika (dua halaman terbuka)
BW, BH = 2048, 1460
im = Image.new("RGB", (BW, BH), (250, 248, 240))
d = ImageDraw.Draw(im)
for y in range(170, BH, 58):
    d.line([0, y, BW, y], fill=(170, 200, 230), width=3)
for x in (150, BW // 2 + 150):
    d.line([x, 0, x, BH], fill=(236, 120, 120), width=4)
d.rectangle([BW // 2 - 6, 0, BW // 2 + 6, BH], fill=(220, 214, 200))
hw = f(FH, 54)
d.text((190, 60), "PR MATEMATIKA", font=f(FH, 70), fill=(30, 40, 120))
lines = ["1.  2x + 5 = 17", "     x = ...", "2.  3(x - 4) = 12", "3.  Luas lingkaran r = 7", "     L = 22/7 x 7 x 7", "4.  akar 144 = ...", "5.  (a+b)^2 = ?"]
for i, t in enumerate(lines):
    d.text((190, 200 + i * 116), t, font=hw, fill=(30, 40, 120))
d.text((BW // 2 + 190, 60), "jawaban:", font=f(FH, 60), fill=(30, 40, 120))
for i, t in enumerate(["1.  x = 6", "2.  x = 8", "3.  154", "4.  ...lupa", "5.  pusing"]):
    d.text((BW // 2 + 190, 200 + i * 116), t, font=hw, fill=(30, 40, 120))
d.ellipse([BW - 420, BH - 420, BW - 120, BH - 160], outline=(220, 30, 30), width=10)
d.text((BW - 360, BH - 360), "55", font=f(FH, 120), fill=(220, 30, 30))
im.save(OUT / "buku_pr.png")

# ---------------------------------------------------------------- spanduk class meeting
SW, SH = 2400, 600
im = Image.new("RGB", (SW, SH), (26, 70, 170))
d = ImageDraw.Draw(im)
for i in range(14):
    r = random.Random(40 + i)
    x, y, s = r.randint(0, SW), r.randint(0, SH), r.randint(40, 120)
    d.ellipse([x, y, x + s, y + s], fill=r.choice([(255, 200, 40), (255, 90, 70), (80, 200, 120), (255, 255, 255)]))
d.rectangle([0, 0, SW, 30], fill=(255, 200, 40))
d.rectangle([0, SH - 30, SW, SH], fill=(255, 200, 40))
ctext(d, (SW / 2, 230), "CLASS MEETING", f(FB, 190), (255, 255, 255))
ctext(d, (SW / 2, 430), "SEMESTER GANJIL  ·  2026", f(FB, 80), (255, 220, 90))
im.save(OUT / "spanduk.png")
# ---------------------------------------------------------------- HP: alarm subuh yang tetap bunyi walau "Jangan Ganggu" aktif (naskah v3)
im = Image.new("RGB", (W, H), (14, 16, 30))
d = ImageDraw.Draw(im)
for y in range(H):
    k = y / H
    d.line([0, y, W, y], fill=(int(14 + 40 * k), int(16 + 20 * k), int(30 + 50 * k)))
d.text((30, 26), "04.30", font=f(FB, 30), fill=(230, 230, 240))
d.rounded_rectangle([40, 90, 500, 190], 30, fill=(70, 60, 140))           # banner Jangan Ganggu AKTIF
d.ellipse([66, 112, 122, 168], fill=(250, 220, 120))
d.ellipse([84, 104, 140, 160], fill=(70, 60, 140))                        # bulan sabit
d.text((146, 108), "Jangan Ganggu", font=f(FB, 32), fill=(255, 255, 255))
d.text((146, 148), "AKTIF", font=f(FR, 26), fill=(200, 196, 240))
d.rounded_rectangle([406, 118, 486, 162], 22, fill=(120, 220, 130))      # toggle ON
d.ellipse([446, 120, 484, 160], fill=(255, 255, 255))
ctext(d, (W / 2, 330), "04.30", f(FB, 150), (255, 255, 255))
ctext(d, (W / 2, 440), "Alarm Subuh", f(FR, 40), (210, 214, 240))
cx, cy = W // 2, 640                                                       # ikon lonceng berdering
d.pieslice([cx - 90, cy - 100, cx + 90, cy + 80], 180, 360, fill=(255, 200, 60))
d.rectangle([cx - 90, cy - 10, cx + 90, cy + 50], fill=(255, 200, 60))
d.rounded_rectangle([cx - 110, cy + 40, cx + 110, cy + 70], 12, fill=(255, 200, 60))
d.ellipse([cx - 22, cy + 66, cx + 22, cy + 106], fill=(255, 200, 60))
for r in (130, 165, 200):
    d.arc([cx - r, cy - r + 10, cx + r, cy + r + 10], 200, 250, fill=(255, 120, 90), width=8)
    d.arc([cx - r, cy - r + 10, cx + r, cy + r + 10], 290, 340, fill=(255, 120, 90), width=8)
ctext(d, (W / 2, 830), "tetap berbunyi...", f(FR, 34), (255, 150, 130))
d.rounded_rectangle([60, 930, 250, 1030], 50, fill=(60, 64, 90))
ctext(d, (155, 980), "Tunda", f(FB, 36), (220, 222, 240))
d.rounded_rectangle([290, 930, 480, 1030], 50, fill=(230, 70, 70))
ctext(d, (385, 980), "Matikan", f(FB, 36), (255, 255, 255))
d.line([300, 945, 470, 1015], fill=(30, 30, 40), width=6)                 # tombol matikan dicoret: tidak bisa
im.save(OUT / "hp_alarm_dnd.png")

# ---------------------------------------------------------------- kalender sobek: lembar atas & lembar bawah (naskah v3)
KW, KH = 600, 720
for fn, top, big, bot, col_ in (("kal_atas.png", "TAHUN DEPAN", "32", "KEMARIN", (214, 40, 40)), ("kal_bawah.png", "MINGGU", "0", "KEMARIN", (40, 90, 200))):
    im = Image.new("RGB", (KW, KH), (250, 248, 242))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, KW, 150], fill=col_)
    ctext(d, (KW / 2, 78), top, f(FB, 64), (255, 255, 255))
    ctext(d, (KW / 2, 380), big, f(FB, 330), col_)
    ctext(d, (KW / 2, 620), bot, f(FB, 70), (40, 40, 50))
    for i in range(6):
        d.line([40 + i * 104, 680, 90 + i * 104, 680], fill=(200, 198, 190), width=4)
    im.save(OUT / fn)

print("ok")
