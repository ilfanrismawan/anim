"""Layar dan kertas disket-btk (Pillow): python scripts/make_ui.py -> assets/tex/ui/*.png
Semua tampilan generik buatan sendiri; teks bahasa Indonesia; tanpa merek dan tanpa nama korban."""
import pathlib, random
from PIL import Image, ImageDraw, ImageFont
OUT = pathlib.Path(__file__).resolve().parents[1] / "assets/tex/ui"
OUT.mkdir(parents=True, exist_ok=True)
def F(s, n="segoeuib.ttf"): return ImageFont.truetype(rf"C:\Windows\Fonts\{n}", s)
def K(w, h, c): im = Image.new("RGB", (w, h), c); return im, ImageDraw.Draw(im)
def S(im, n): im.save(OUT / f"{n}.png")
rnd = random.Random(5)

# --- HP: chat dari nomor tak dikenal
def ikon_file(d, x, y, s, c=(235, 240, 250), g=(110, 120, 140)):
    d.polygon([(x, y), (x + s * .55, y), (x + s * .8, y + s * .25), (x + s * .8, y + s), (x, y + s)], fill=c)
    d.polygon([(x + s * .55, y), (x + s * .8, y + s * .25), (x + s * .55, y + s * .25)], fill=g)
    for k in range(3): d.rounded_rectangle((x + s * .14, y + s * (.42 + k * .16), x + s * .64, y + s * (.48 + k * .16)), 4, fill=g)
def chat(n, isi, ketik=False):
    im, d = K(1080, 2160, (13, 17, 26))
    d.rectangle((0, 0, 1080, 300), fill=(24, 31, 45))
    d.ellipse((60, 130, 190, 260), fill=(74, 82, 100)); d.ellipse((103, 158, 147, 202), fill=(160, 168, 185)); d.pieslice((85, 208, 165, 290), 180, 360, fill=(160, 168, 185))
    d.text((225, 135), "Nomor tak dikenal", font=F(58), fill=(240, 243, 250)); d.text((225, 205), "sedang daring", font=F(38, "segoeui.ttf"), fill=(120, 200, 150))
    y = 420
    for b in isi:
        if b == "FILE":
            d.rounded_rectangle((60, y, 720, y + 300), 48, fill=(38, 47, 66)); ikon_file(d, 110, y + 55, 190)
            d.text((310, y + 85), "file baru", font=F(56), fill=(240, 243, 250)); d.text((310, y + 160), "belum dibuka", font=F(42, "segoeui.ttf"), fill=(150, 160, 180)); y += 350
        else:
            f = F(76); w = max(d.textlength(t, font=f) for t in b); h = 100 * len(b) + 60
            d.rounded_rectangle((60, y, 60 + w + 100, y + h), 48, fill=(38, 47, 66))
            for i, t in enumerate(b): d.text((110, y + 24 + i * 100), t, font=f, fill=(245, 247, 252))
            y += h + 50
    if ketik:
        d.rounded_rectangle((60, y, 270, y + 110), 48, fill=(38, 47, 66))
        for i in range(3): d.ellipse((105 + i * 45, y + 42, 131 + i * 45, y + 68), fill=(150, 160, 180))
    S(im, n)
T2 = ["JUJUR."]; T3 = ["Kalau aku kirim", "file, bakal", "ketahuan nggak?"]
chat("hp_chat_1", ["FILE"], True); chat("hp_chat_2", ["FILE", T2], True); chat("hp_chat_3", ["FILE", T2, T3])
im, d = K(1080, 2160, (9, 12, 20)); d.text((540, 480), "02:14", font=F(230, "segoeuil.ttf"), fill=(225, 232, 245), anchor="mm")
d.rounded_rectangle((60, 760, 1020, 1040), 54, fill=(38, 47, 66)); ikon_file(d, 110, 810, 180)
d.text((310, 820), "Nomor tak dikenal", font=F(58), fill=(245, 247, 252)); d.text((310, 910), "1 pesan baru", font=F(50, "segoeui.ttf"), fill=(170, 180, 200)); S(im, "hp_notif_baru")

# --- komputer tua
def pc(n, mode):
    im, d = K(1280, 960, (38, 66, 74)); d.rectangle((0, 900, 1280, 960), fill=(150, 152, 146))
    d.rectangle((90, 70, 1190, 850), fill=(176, 178, 170)); d.rectangle((102, 82, 1178, 150), fill=(46, 62, 104))
    d.text((124, 92), "Isi disket" if mode in ("ikon", "pilih") else "file", font=F(42), fill=(240, 240, 235))
    for i in range(3): d.rectangle((1012 + i * 54, 94, 1056 + i * 54, 138), fill=(176, 178, 170), outline=(90, 92, 88), width=3)
    d.rectangle((112, 162, 1168, 838), fill=(244, 244, 238))
    if mode in ("ikon", "pilih"):
        if mode == "pilih": d.rectangle((440, 250, 700, 600), fill=(150, 175, 220))
        ikon_file(d, 485, 290, 210, (255, 255, 255), (96, 110, 140)); d.line([(485, 290), (600, 290), (653, 342), (653, 500), (485, 500), (485, 290)], fill=(70, 80, 105), width=5)
        d.text((570, 555), "1 file", font=F(48), fill=(30, 34, 44), anchor="mm")
    if mode == "tes": d.text((330, 400), "ini tes", font=F(170, "courbd.ttf"), fill=(20, 22, 28))
    if mode in ("tes", "kosong"): x = 1050 if mode == "tes" else 330; d.rectangle((x, 420, x + 12, 570), fill=(20, 22, 28))
    S(im, f"pc_{n}")
for m in ("ikon", "pilih", "kosong", "tes"): pc(m, m)
pc("tes_b", "tes"); im = Image.open(OUT / "pc_tes_b.png"); ImageDraw.Draw(im).rectangle((1046, 416, 1066, 574), fill=(244, 244, 238)); S(im, "pc_tes_b")  # kursor padam

# --- lapisan CCTV (transparan, untuk CapCut)
im = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
for y in range(0, 1920, 6): d.line((0, y, 1080, y), fill=(0, 0, 0, 46), width=2)
d.text((80, 200), "KAMERA 2", font=F(52, "consolab.ttf"), fill=(230, 235, 230, 230)); d.ellipse((800, 212, 836, 248), fill=(210, 60, 50, 230)); d.text((852, 200), "REC", font=F(52, "consolab.ttf"), fill=(230, 235, 230, 230)); S(im, "cctv_lapisan")

# --- kertas
def garis(d, x0, y0, x1, y1, step=26, c=(120, 116, 108), t=9):
    y = y0
    while y < y1: d.rectangle((x0, y, x1 if rnd.random() > .2 else x0 + (x1 - x0) * rnd.uniform(.4, .85), y + t), fill=c); y += step
im, d = K(1000, 1400, (226, 218, 198)); garis(d, 120, 160, 880, 1220, 62, (92, 88, 84), 16); S(im, "surat")
def koran(iklan):
    im, d = K(1400, 1900, (214, 208, 192)); d.rectangle((70, 70, 1330, 190), fill=(70, 68, 64)); d.text((700, 130), "IKLAN BARIS", font=F(86, "georgiab.ttf"), fill=(225, 219, 204), anchor="mm")
    for c in range(4):
        x = 70 + c * 320; y = 240
        while y < 1780:
            h = rnd.choice((130, 170, 210)); d.rectangle((x, y, x + 290, y + h), outline=(120, 116, 108), width=3); garis(d, x + 20, y + 22, x + 270, y + h - 18, 24); y += h + 16
    if iklan: d.rectangle((390, 640, 680, 830), fill=(224, 218, 202), outline=(50, 48, 46), width=5); d.text((535, 735), "Rex, aman.", font=F(42, "georgiab.ttf"), fill=(24, 22, 22), anchor="mm")
    S(im, "koran_iklan" if iklan else "koran_polos")
koran(False); koran(True)
def dekat(n, lingkar):
    im, d = K(1400, 1400, (218, 211, 194))
    for x, y, a, b in ((-200, 60, 420, 470), (470, 60, 1050, 400), (1100, 60, 1700, 560), (-200, 530, 200, 1340), (300, 1010, 1040, 1340), (1200, 620, 1700, 1340)):
        d.rectangle((x, y, a, b), outline=(120, 116, 108), width=5); garis(d, x + 36, y + 40, a - 36, b - 30, 56, t=18)
    d.rectangle((280, 480, 1120, 930), fill=(226, 220, 204), outline=(50, 48, 46), width=9); d.text((700, 700), "Rex, aman.", font=F(118, "georgiab.ttf"), fill=(22, 20, 20), anchor="mm")
    if lingkar:
        for k in range(7): d.ellipse((235 + k, 520 + k, 1165 - k, 890 - k), outline=(176, 36, 30), width=5)
    S(im, n)
dekat("iklan_dekat", False); dekat("iklan_dekat_lingkar", True)
def catatan(n, nama):
    im, d = K(1000, 1300, (240, 236, 222)); d.rectangle((90, 110, 910, 126), fill=(120, 118, 110)); d.text((90, 160), "CATATAN FILE", font=F(64), fill=(110, 108, 102)); garis(d, 90, 300, 760, 440, 60, (196, 191, 178), 18)
    d.text((90, 520), "terakhir disimpan oleh:", font=F(70), fill=(60, 60, 62)); d.rectangle((90, 650, 910, 880), fill=(252, 249, 238), outline=(60, 60, 62), width=6)
    if nama: d.text((500, 762), "Dennis", font=F(170), fill=(24, 24, 28), anchor="mm")
    garis(d, 90, 960, 860, 1160, 60, (196, 191, 178), 18); S(im, n)
catatan("catatan_kosong", 0); catatan("catatan_dennis", 1)
im, d = K(1000, 1300, (244, 241, 230)); ikon_file(d, 280, 330, 560, (255, 255, 255), (96, 110, 140)); d.line([(280, 330), (588, 330), (728, 470), (728, 890), (280, 890), (280, 330)], fill=(70, 80, 105), width=12); S(im, "file_depan")
im, d = K(800, 1100, (224, 150, 58)); d.ellipse((-200, 640, 1000, 1500), fill=(240, 226, 190)); d.pieslice((170, 500, 630, 940), 0, 180, fill=(70, 104, 140)); d.ellipse((170, 660, 630, 780), fill=(250, 246, 232))
for _ in range(26): x, y = rnd.uniform(230, 550), rnd.uniform(685, 745); d.ellipse((x, y, x + 34, y + 24), fill=(214, 150, 66), outline=(160, 100, 40), width=3)
d.text((400, 210), "SEREAL", font=F(150), fill=(250, 244, 226), anchor="mm"); S(im, "sereal")
for n, a, b in (("kalender_0", "MINGGU", "0"), ("kalender_1", "MINGGU", "1"), ("kalender_2", "MINGGU", "2")):
    im, d = K(800, 1000, (238, 234, 222)); d.rectangle((0, 0, 800, 210), fill=(140, 44, 38)); d.text((400, 105), a, font=F(120), fill=(245, 240, 228), anchor="mm"); d.text((400, 590), b, font=F(520), fill=(40, 40, 44), anchor="mm"); S(im, n)
im, d = K(800, 1000, (206, 200, 184)); d.ellipse((270, 190, 530, 520), fill=(30, 30, 34)); d.pieslice((120, 540, 680, 1240), 180, 360, fill=(30, 30, 34)); S(im, "siluet_kosong")
# siaran TV generik
for i, c in enumerate(((60, 110, 150), (150, 90, 60), (80, 130, 90))):
    im, d = K(640, 480, c); d.rectangle((0, 330, 640, 480), fill=tuple(v // 2 for v in c)); d.ellipse((250, 90, 390, 250), fill=(25, 27, 32)); d.pieslice((180, 250, 460, 560), 180, 360, fill=(25, 27, 32)); d.rectangle((40, 380, 420, 410), fill=(225, 225, 220)); d.rectangle((40, 425, 300, 445), fill=(170, 170, 168)); S(im, f"siaran_{i}")
fs = sorted(OUT.glob("*.png")); W = 260; sh = Image.new("RGB", (W * 8, 420 * -(-len(fs) // 8)), (50, 50, 55))
for i, f in enumerate(fs):
    a = Image.open(f).convert("RGBA"); a.thumbnail((W - 12, 400)); sh.paste(a, (i % 8 * W + 6, i // 8 * 420 + 8), a)
sh.save(OUT.parents[2] / "qa/ui_contact.png"); print(len(fs), "gambar")

# S15: lingkaran merah tergambar bertahap mengikuti pena (mulai 20 derajat, searah jarum jam)
import math as _m
from PIL import ImageChops as _I
_a, _b = (Image.open(OUT / f"{n}.png").convert("RGB") for n in ("iklan_dekat", "iklan_dekat_lingkar")); _x0, _y0, _x1, _y1 = _I.difference(_a, _b).getbbox(); _c = ((_x0 + _x1) / 2, (_y0 + _y1) / 2); _r = (_x1 - _x0) / 2, (_y1 - _y0) / 2
for i in range(1, 12):
    m = Image.new("L", _a.size, 0); q = [_c] + [(_c[0] + 3 * _r[0] * _m.cos(_m.radians(20 - w)), _c[1] - 3 * _r[1] * _m.sin(_m.radians(20 - w))) for w in range(0, i * 30 + 1, 5)]; ImageDraw.Draw(m).polygon(q, fill=255); Image.composite(_b, _a, m).save(OUT / f"iklan_lingkar_{i:02d}.png")
