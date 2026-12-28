"""Tekstur dukun-as (Pillow): python scripts/make_ui.py -> assets/tex/ui/*.png
Buatan sendiri, bahasa Indonesia, tanpa nama atau wajah korban, tanpa lambang resmi."""
import pathlib, random
from PIL import Image, ImageDraw, ImageFont
OUT = pathlib.Path(__file__).resolve().parents[1] / "assets/tex/ui"; OUT.mkdir(parents=True, exist_ok=True)
def F(s, n="arialbd.ttf"): return ImageFont.truetype(rf"C:\Windows\Fonts\{n}", s)
def K(w, h, c): im = Image.new("RGB", (w, h), c); return im, ImageDraw.Draw(im)
def S(im, n): im.save(OUT / f"{n}.png")
rnd = random.Random(8); TINTA = (52, 44, 40)
def siluet(d, cx, y, s, c):
    d.ellipse((cx - s * .5, y, cx + s * .5, y + s * 1.15), fill=c); d.pieslice((cx - s, y + s * 1.25, cx + s, y + s * 3.2), 180, 360, fill=c)
def baris(d, x, y, w, n, h=54, c=(150, 138, 118)):
    for i in range(n): d.rounded_rectangle((x, y + i * h, x + w * rnd.uniform(.62, 1), y + i * h + 12), 6, fill=c)
for i, dasar in enumerate(((224, 212, 184), (212, 196, 162), (230, 222, 200))):   # laporan lama makin kuning
    im, d = K(840, 1160, dasar); d.rectangle((0, 0, 840, 170), fill=(120, 40, 32)); d.text((420, 85), "ORANG HILANG", font=F(88), fill=(240, 230, 208), anchor="mm")
    d.rectangle((230, 230, 610, 720), fill=(188, 174, 146), outline=TINTA, width=6); d.pieslice((250, 560, 590, 880), 180, 360, fill=(96, 86, 76)); d.rectangle((250, 712, 590, 900), fill=dasar)
    d.ellipse((335, 300, 505, 510), fill=(96, 86, 76)); d.rectangle((224, 714, 616, 722), fill=TINTA)
    if i != 1: d.rounded_rectangle((318, 380, 522, 590), 60, fill=(96, 86, 76))
    baris(d, 110, 790, 620, 5, 62, (128, 114, 96)); S(im, f"laporan_{i}")
for t in range(1986, 1998):
    im, d = K(1080, 1350, (238, 232, 216)); d.rectangle((0, 0, 1080, 250), fill=(150, 34, 28)); d.text((540, 125), "TAHUN", font=F(150), fill=(248, 240, 224), anchor="mm")
    d.text((540, 800), str(t), font=F(430), fill=(40, 36, 36), anchor="mm"); S(im, f"tahun_{t}")
def chat(n, isi):
    im, d = K(1080, 2160, (14, 18, 27)); d.rectangle((0, 0, 1080, 300), fill=(26, 34, 50)); d.ellipse((60, 130, 190, 260), fill=(196, 120, 60))
    d.text((225, 150), "Teman", font=F(64), fill=(242, 245, 250)); d.text((225, 228), "sedang daring", font=F(38, "arial.ttf"), fill=(120, 200, 150)); y = 720
    for teks in isi:
        L = teks.split("|"); h = 80 + 96 * len(L); w = 100 + max(d.textlength(q, font=F(74)) for q in L)
        d.rounded_rectangle((60, y, 60 + w, y + h), 50, fill=(48, 62, 92))
        for k, q in enumerate(L): d.text((110, y + 36 + k * 96), q, font=F(74), fill=(244, 246, 252))
        y += h + 36
    S(im, n)
chat("hp_chat_0", []); chat("hp_chat_1", ["Eh, aku mau cerita"]);
for i in range(3):   # S35: titik mengetik
    a = Image.open(OUT / "hp_chat_1.png"); e = ImageDraw.Draw(a); e.rounded_rectangle((60, 932, 320, 1062), 60, fill=(48, 62, 92))
    for g in range(3): e.ellipse((122 + g * 52, 980, 154 + g * 52, 1012), fill=(230, 236, 250) if g == i else (120, 136, 172))
    S(a, f"hp_titik_{i}")
S(Image.new("RGB", (1080, 2160), (3, 4, 7)), "hp_mati")
chat("hp_chat_2", ["Eh, aku mau cerita", "Jangan bilang|siapa-siapa ya"])
# peta skematis: ladang, jalan, sungai, satu titik rumah (bukan peta asli)
im, d = K(1600, 1100, (214, 200, 162))
for x in range(5):
    for y in range(4):
        if (x + y) % 3: 
            a, b = 40 + x * 312, 40 + y * 262; d.rectangle((a, b, a + 280, b + 226), fill=(158, 164, 104))
            for k in range(9): d.line((a + 14 + k * 31, b + 12, a + 14 + k * 31, b + 214), fill=(130, 140, 84), width=7)
d.line([(0, 860), (400, 800), (820, 900), (1240, 790), (1600, 840)], fill=(112, 146, 158), width=46, joint="curve")
for w, c in ((34, (112, 96, 74)), (22, (238, 228, 200))): d.line([(330, 0), (345, 420), (980, 560), (1010, 1100)], fill=c, width=w, joint="curve"); d.line([(345, 420), (0, 520)], fill=c, width=w); d.line([(980, 560), (1600, 470)], fill=c, width=w)
S(im, "peta")
im, d = K(840, 1160, (236, 230, 212)); d.text((420, 110), "KETERANGAN SAKSI", font=F(66), fill=TINTA, anchor="mm"); d.line((90, 170, 750, 170), fill=TINTA, width=6); baris(d, 90, 230, 660, 9, 62, (92, 84, 76)); d.text((90, 830), "Terakhir turun di:", font=F(50, "cour.ttf"), fill=TINTA); d.text((90, 900), "RUMAH DUKUN", font=F(84, "courbd.ttf"), fill=(140, 28, 22)); S(im, "keterangan")
T1, T2 = "Terakhir turun di:", "RUMAH DUKUN"   # S20: teks muncul bertahap
for i in range(15):
    a = im.copy(); e = ImageDraw.Draw(a); e.rectangle((60, 790, 800, 1000), fill=(236, 230, 212)); n = round((len(T1) + len(T2)) * i / 14); e.text((90, 830), T1[:n], font=F(50, "courbd.ttf"), fill=TINTA); e.text((90, 900), T2[:max(0, n - len(T1))], font=F(84, "courbd.ttf"), fill=(140, 28, 22)); S(a, f"ketik_{i:02d}")
im, d = K(840, 1160, (224, 212, 184)); d.text((420, 560), "DIHENTIKAN", font=F(116), fill=(160, 30, 24), anchor="mm"); d.rectangle((40, 470, 800, 650), outline=(160, 30, 24), width=12); baris(d, 90, 120, 660, 5, 62); baris(d, 90, 740, 660, 5, 62); S(im, "dihentikan")
im, d = K(1024, 1024, (190, 88, 30))   # motif selendang penumpang
for i in range(-8, 9):
    for j in range(-8, 9):
        x, y = 512 + i * 128, 512 + j * 128
        d.polygon([(x, y - 46), (x + 46, y), (x, y + 46), (x - 46, y)], fill=(238, 196, 110)); d.polygon([(x, y - 20), (x + 20, y), (x, y + 20), (x - 20, y)], fill=(120, 34, 24))
S(im, "selendang")
im, d = K(1600, 160, (232, 184, 20))
for i in range(-1, 12): d.polygon([(i * 160, 160), (i * 160 + 80, 160), (i * 160 + 160, 0), (i * 160 + 80, 0)], fill=(24, 22, 20))
S(im, "garis_polisi")
print(len(list(OUT.glob("*.png"))), "tekstur")
