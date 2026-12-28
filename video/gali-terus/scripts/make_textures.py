from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import random
O = Path(r"D:\Anim\video\gali-terus\assets\textures"); random.seed(3)
def F(s, f="ariblk"): return ImageFont.truetype(f"C:/Windows/Fonts/{f}.ttf", s)
def T(d, w, y, t, s, c, f="ariblk"): d.text((w/2, y), t, font=F(s, f), fill=c, anchor="mm")
def new(w, h, c): i = Image.new("RGB", (w, h), c); return i, ImageDraw.Draw(i)
i, d = new(1000, 360, (236, 196, 70)); d.rectangle((14, 14, 985, 345), outline=(120, 40, 30), width=12)
T(d, 1000, 125, "TUKANG LOAK", 100, (150, 34, 28)); T(d, 1000, 255, "TERIMA BAJU TANPA BANYAK TANYA", 41, (50, 30, 24)); i.save(O/"papan_loak.png")
i, d = new(700, 960, (240, 234, 216)); T(d, 700, 90, "ORANG HILANG", 76, (176, 30, 30)); d.rectangle((110, 160, 590, 720), fill=(196, 204, 208))
d.ellipse((265, 215, 435, 400), fill=(225, 178, 146)); d.pieslice((255, 200, 445, 400), 180, 360, fill=(30, 26, 26)); d.ellipse((310, 175, 390, 240), fill=(30, 26, 26))
d.polygon([(290, 400), (410, 400), (510, 718), (190, 718)], fill=(236, 108, 92))
for _ in range(16): x, y = random.randint(270, 430), random.randint(440, 700); d.ellipse((x-9, y-9, x+9, y+9), fill="white")
T(d, 700, 790, "TERAKHIR TERLIHAT:", 40, (40, 40, 40)); T(d, 700, 860, "PAKAI DASTER INI", 48, (40, 40, 40)); i.save(O/"poster_hilang.png")
i, d = new(400, 220, (250, 246, 232)); d.rectangle((6, 6, 393, 213), outline=(180, 40, 40), width=8); T(d, 400, 75, "BARU MASUK", 50, (180, 40, 40)); T(d, 400, 150, "Rp5.000", 60, (30, 30, 30)); i.save(O/"harga.png")
for n in ("AYAH", "IBU"):
    i = Image.new("RGBA", (512, 256), (0, 0, 0, 0)); T(ImageDraw.Draw(i), 512, 128, n, 150, (28, 28, 34, 255)); i.save(O/f"nisan_{n.lower()}.png")
for k in range(5):
    i = Image.new("RGBA", (900, 240), (0, 0, 0, 0)); d = ImageDraw.Draw(i)
    for g in range(6):
        x = 30 + g*145
        for q in range(4): d.line((x+q*24, 30+random.randint(-8, 8), x+q*24+random.randint(-6, 6), 205), fill=(40, 34, 34, 255), width=9)
        d.line((x-14, 180, x+92, 55), fill=(150, 34, 30, 255), width=9)
    i.save(O/f"turus{k}.png")
for n, flat in (("detak", 0), ("datar", 1)):
    i, d = new(960, 640, (8, 16, 20))
    for r, (nm, c) in enumerate((("BAYI", (90, 240, 150)), ("IBU", (110, 200, 255)))):
        y = 200 + r*280; d.text((40, y-130), nm, font=F(54), fill=c); p = [(40, y)]
        if not flat:
            for x in range(120, 720, 150): p += [(x, y), (x+20, y-90), (x+45, y+60), (x+65, y)]
        p.append((740, y)); d.line(p, fill=(230, 50, 50) if flat else c, width=9, joint="curve")
        d.text((780, y-60), "0" if flat else ("132" if r == 0 else "84"), font=F(84 if flat else 72), fill=(230, 50, 50) if flat else c)
    i.save(O/f"monitor_{n}.png")
for n in ("nyala", "mati"):
    i, d = new(640, 400, (6, 26, 34) if n == "nyala" else (8, 8, 10))
    if n == "nyala":
        T(d, 640, 70, "ALAT BANTU NAPAS", 44, (120, 230, 230)); p = [(40+k*8, 230-(60 if (k//9) % 2 else 0)) for k in range(70)]; d.line(p, fill=(90, 240, 150), width=8); T(d, 640, 330, "AKTIF", 64, (90, 240, 150))
    i.save(O/f"napas_{n}.png")
for n, t, c in (("hp_2", "2%", (235, 50, 45)), ("hp_cas", "3%", (80, 220, 110))):
    i, d = new(780, 1654, (12, 12, 18)); T(d, 780, 330, "03:12", 190, (240, 240, 240)); d.rounded_rectangle((150, 700, 600, 920), 40, outline=(230, 230, 230), width=16); d.rectangle((604, 770, 630, 850), fill=(230, 230, 230))
    d.rectangle((176, 726, 200 if n == "hp_2" else 230, 894), fill=c); T(d, 780, 1080, t, 210, c); T(d, 780, 1270, "Baterai lemah" if n == "hp_2" else "Mengisi daya", 72, (230, 230, 230), "arialbd"); i.save(O/f"{n}.png")
i, d = new(700, 420, (246, 236, 208)); d.rectangle((12, 12, 687, 407), outline=(110, 74, 40), width=8); T(d, 700, 210, "TOPLES DAPUR", 74, (90, 56, 30)); i.save(O/"label_depan.png")
i, d = new(700, 420, (246, 236, 208)); d.rectangle((12, 12, 687, 407), outline=(150, 30, 30), width=12); T(d, 700, 160, "ABU KAKEK", 100, (150, 30, 30)); T(d, 700, 300, "bukan kopi!!", 66, (60, 40, 30), "segoeprb"); i.save(O/"label_belakang.png")
i, d = new(600, 600, (246, 240, 224)); d.ellipse((12, 12, 588, 588), outline=(60, 40, 30), width=20)
import math
for h in range(12): a = math.radians(h*30-90); T(d, 2*(300+225*math.cos(a)), 300+225*math.sin(a), str(h or 12), 56, (50, 36, 30))
for a, l, w in ((-52, 130, 20), (-120, 195, 12)): a = math.radians(a); d.line((300, 300, 300+l*math.cos(a), 300+l*math.sin(a)), fill=(30, 24, 24), width=w)
i.save(O/"jam.png")
i, d = new(900, 420, (240, 214, 150)); d.rectangle((14, 14, 885, 405), outline=(70, 50, 30), width=10); d.line((640, 20, 640, 400), fill=(70, 50, 30), width=6)
d.text((50, 60), "TIKET PULANG", font=F(68), fill=(60, 36, 24)); d.text((50, 170), "dari: tengah hutan", font=F(44, "arialbd"), fill=(60, 36, 24)); d.text((50, 260), "untuk:", font=F(44, "arialbd"), fill=(60, 36, 24)); d.text((210, 236), "1 ORANG", font=F(76), fill=(176, 30, 30)); T(d, 1525, 210, "1x", 120, (176, 30, 30)); i.save(O/"tiket.png")
print("ok", len(list(O.glob("*.png"))))
