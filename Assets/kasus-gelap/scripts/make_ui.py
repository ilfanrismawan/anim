"""Tekstur library kasus gelap: python scripts/make_ui.py -> tex/ui/*.png. Bahasa Indonesia; tanpa merek, lambang resmi, alamat, nama korban, atau wajah."""
import math, pathlib, random, shutil
from PIL import Image, ImageDraw, ImageFilter, ImageFont
A = pathlib.Path(__file__).resolve().parents[3]; OUT = pathlib.Path(__file__).resolve().parents[1] / "tex/ui"; OUT.mkdir(parents=True, exist_ok=True); rnd = random.Random(7)
def F(s, n="arialbd.ttf"): return ImageFont.truetype(rf"C:\Windows\Fonts\{n}", s)
def K(w, h, c): im = Image.new("RGB", (w, h), c); return im, ImageDraw.Draw(im)
def S(im, n): im.save(OUT / f"{n}.png")
def T(d, x, y, t, s, c, a="mm", f="arialbd.ttf"): d.text((x, y), t, font=F(s, f), fill=c, anchor=a)
def garis(d, x, y, w, n, j, c, t=14, lo=.5):
    for i in range(n): d.rounded_rectangle((x, y + i * j, x + w * rnd.uniform(lo, 1), y + i * j + t), t // 2, fill=c)
def orang(d, x, y, s, c, bahu=1.0): d.ellipse((x - .30 * s, y - .80 * s, x + .30 * s, y - .10 * s), fill=c); d.pieslice((x - .62 * s * bahu, y, x + .62 * s * bahu, y + 1.5 * s), 180, 360, fill=c)
KR, TN, AB, MR = (236, 228, 206), (40, 38, 42), (172, 164, 150), (156, 34, 28)
# salinan dari proyek lama yang dipakai properti lama
for p, ns in (("dukun-as", ("peta", "garis_polisi", "selendang", "keterangan", "dihentikan")), ("tukang-ledeng", ("label_bukti", "wallpaper")), ("disket-btk", ("pc_ikon", "hp_chat_1", "catatan_kosong", "surat", "koran_iklan", "iklan_dekat"))):
    for n in ns:
        s = A / p / "assets/tex/ui" / f"{n}.png"
        if s.exists(): shutil.copy(s, OUT / s.name)
        else: print("tidak ada", s)
# wowon
im, d = K(320, 240, (150, 176, 120)); T(d, 160, 62, "PANGGILAN MASUK", 28, (30, 40, 24)); T(d, 160, 128, "AKI BANYU", 50, (20, 28, 16)); [d.rectangle((90 + i * 30, 205 - i * 8, 108 + i * 30, 215), fill=(30, 40, 24)) for i in range(5)]; S(im, "hp_banyu")
im, d = K(700, 320, (176, 92, 78)); d.rectangle((16, 16, 684, 304), outline=(232, 206, 186), width=6); d.ellipse((60, 60, 260, 260), fill=(206, 136, 116)); [d.arc((400 + i * 26, 70, 600 + i * 26, 250), 0, 360, fill=(214, 150, 130), width=4) for i in range(3)]; S(im, "uang")
im, d = K(700, 500, (44, 62, 58)); T(d, 350, 110, "PASPOR", 90, (206, 172, 92)); d.ellipse((250, 190, 450, 390), outline=(206, 172, 92), width=10); d.line((250, 290, 450, 290), fill=(206, 172, 92), width=6); d.ellipse((310, 190, 390, 390), outline=(206, 172, 92), width=6); S(im, "paspor")
# jung
im, d = K(700, 1400, (244, 246, 250)); d.rectangle((0, 0, 700, 230), fill=(52, 92, 168)); T(d, 350, 130, "GURU LES", 92, (255, 255, 255))
for i in range(3): y = 280 + i * 290; d.rounded_rectangle((40, y, 660, y + 250), 34, fill=(255, 255, 255), outline=(206, 214, 230), width=5); d.ellipse((70, y + 50, 220, y + 200), fill=(214, 222, 238)); orang(d, 145, y + 135, 80, (150, 162, 190)); garis(d, 260, y + 60, 360, 3, 48, (196, 204, 222), 22)
d.rounded_rectangle((90, 1190, 610, 1330), 60, fill=(232, 120, 44)); T(d, 350, 1260, "KIRIM PESAN", 62, (255, 255, 255)); S(im, "hp_les")
im, d = K(900, 700, (92, 98, 96)); d.polygon([(0, 700), (240, 430), (660, 430), (900, 700)], fill=(62, 66, 66)); d.rectangle((240, 60, 660, 430), fill=(118, 124, 122)); d.line((450, 60, 450, 430), fill=(74, 78, 78), width=6); orang(d, 420, 330, 130, (22, 24, 26)); d.rounded_rectangle((330, 480, 520, 690), 40, fill=(22, 24, 26)); d.rounded_rectangle((590, 430, 740, 660), 16, fill=(14, 15, 17)); d.line((620, 430, 620, 330, 700, 330, 700, 430), fill=(14, 15, 17), width=10); T(d, 40, 44, "KAMERA LIFT", 38, (214, 220, 216), "lm"); [d.line((0, y, 900, y), fill=(84, 90, 88)) for y in range(0, 700, 8)]; S(im, "cctv_lift")
im, d = K(1400, 1000, (246, 244, 236)); d.line((700, 0, 700, 1000), fill=(196, 190, 178), width=10); [d.line((60, 120 + i * 62, 640, 120 + i * 62), fill=(206, 214, 226), width=3) for i in range(14)]; [T(d, 90, 110 + i * 124, t, 58, (52, 64, 110), "lm", "segoepr.ttf") for i, t in enumerate(("2x + 5 = 17", "2x = 12", "x = 6", "3y - 4 = 11", "y = 5"))]; T(d, 1050, 110, "SOAL LATIHAN", 60, TN); garis(d, 770, 200, 560, 11, 64, AB, 18); S(im, "buku_les")
# patterson
im, d = K(1400, 1000, (244, 238, 224)); T(d, 350, 110, "RESEP", 84, TN); garis(d, 80, 210, 540, 12, 60, AB, 16); d.rounded_rectangle((780, 90, 1320, 480), 20, fill=(206, 162, 104)); d.ellipse((900, 170, 1200, 410), fill=(164, 106, 54)); d.ellipse((960, 220, 1140, 360), fill=(120, 58, 52)); garis(d, 780, 540, 540, 7, 60, AB, 16); S(im, "resep")
# lee
im, d = K(1000, 1250, KR); d.rectangle((0, 0, 1000, 330), fill=(58, 66, 84)); T(d, 500, 170, "HARI KE", 130, (240, 236, 224)); T(d, 500, 650, "7.326", 330, MR); T(d, 500, 960, "SEKITAR 20 TAHUN", 84, TN); S(im, "kalender_7326")
im, d = K(900, 1150, (226, 220, 206)); T(d, 450, 95, "SKETSA PELAKU", 82, TN); orang(d, 450, 640, 430, (178, 172, 162)); [d.line((200 + rnd.randint(-30, 480), 300 + rnd.randint(0, 560), 260 + rnd.randint(0, 460), 330 + rnd.randint(0, 560)), fill=(140, 136, 128), width=3) for _ in range(90)]; d.ellipse((321, 296, 579, 597), fill=(206, 200, 190)); T(d, 450, 450, "?", 220, (110, 104, 98)); S(im, "sketsa")
im, d = K(600, 260, (236, 238, 240)); T(d, 300, 80, "SAMPEL", 96, TN); [d.rectangle((60 + i * 16, 150, 60 + i * 16 + rnd.choice((4, 8, 11)), 230), fill=TN) for i in range(30)]; S(im, "label_sampel")
# keyes
im, d = K(1400, 1000, (206, 214, 208)); ln = [(120, 260), (420, 170), (700, 210), (960, 150), (1240, 240), (1300, 460), (1160, 640), (1190, 820), (900, 780), (620, 860), (380, 740), (170, 640)]; d.polygon(ln, fill=(226, 214, 178), outline=(120, 112, 96)); [d.line((rnd.randint(150, 1250), 200, rnd.randint(150, 1250), 820), fill=(200, 188, 156), width=4) for _ in range(9)]
tt = [(240, 330), (560, 420), (840, 560), (1150, 330)]; [d.line((*a, *b), fill=(150, 60, 44), width=7) for a, b in zip(tt, tt[1:])]; [(d.ellipse((x - 26, y - 26, x + 26, y + 26), fill=MR), T(d, x, y, str(i + 1), 34, (255, 250, 240))) for i, (x, y) in enumerate(tt)]; S(im, "peta_titik")
im, d = K(420, 900, (240, 238, 230)); T(d, 210, 80, "TARIK TUNAI", 50, TN); garis(d, 50, 160, 320, 8, 54, AB, 16); T(d, 210, 680, "BERHASIL", 58, MR); d.line((40, 760, 380, 760), fill=AB, width=4); garis(d, 50, 790, 320, 2, 40, AB, 14); S(im, "struk")
im, d = K(900, 700, (28, 60, 96)); T(d, 450, 130, "MASUKKAN KARTU", 80, (236, 240, 246)); d.rounded_rectangle((250, 250, 650, 500), 26, fill=(222, 170, 74)); d.rectangle((250, 300, 650, 350), fill=(60, 52, 40)); T(d, 450, 600, "TARIK TUNAI", 64, (170, 200, 232)); S(im, "atm")
# alcala
for i in range(6): im, d = K(600, 760, [(196, 170, 128), (170, 182, 178), (206, 160, 132), (158, 168, 140), (190, 178, 158), (150, 158, 176)][i]); d.rectangle((0, 520, 600, 760), fill=[(120, 110, 80), (92, 108, 110), (140, 98, 76), (92, 106, 78), (118, 108, 96), (88, 94, 112)][i]); orang(d, 300 + rnd.randint(-60, 60), 480, 220, (44, 38, 38)); d.rectangle((0, 0, 599, 759), outline=(240, 234, 220), width=34); S(im, f"foto_{i}")
im, d = K(900, 1250, (232, 222, 194)); T(d, 450, 130, "DICARI", 200, MR); d.rectangle((170, 270, 730, 930), fill=(170, 162, 142)); orang(d, 450, 670, 320, (34, 32, 34)); T(d, 450, 1020, "HUBUNGI POLISI", 76, TN); garis(d, 150, 1090, 600, 2, 54, AB, 18, .8); S(im, "poster_dicari")
im, d = K(900, 560, (236, 226, 190)); T(d, 450, 80, "KUITANSI", 90, TN); T(d, 70, 210, "Sewa gudang", 62, (52, 64, 110), "lm", "segoepr.ttf"); [d.line((70, y, 830, y), fill=AB, width=4) for y in (260, 350, 440)]; d.rounded_rectangle((590, 380, 850, 510), 14, outline=MR, width=10); T(d, 720, 445, "LUNAS", 62, MR); S(im, "kuitansi")
im, d = K(900, 700, (226, 120, 60)); [d.pieslice((-300, -400, 1200, 1100), a, a + 15, fill=(240, 176, 74)) for a in range(0, 360, 30)]; T(d, 450, 170, "CARI JODOH", 120, (120, 32, 60)); [orang(d, 200 + i * 250, 480, 110, (52, 30, 44)) for i in range(3)]; [T(d, 200 + i * 250, 640, str(i + 1), 90, (255, 244, 220)) for i in range(3)]; S(im, "tv_jodoh")
# shipman
for n, t, c in (("wasiat", "SURAT WASIAT", TN), ("kematian", "SURAT KEMATIAN", TN)):
    im, d = K(1000, 1400, (238, 232, 214)); T(d, 500, 130, t, 100, c); d.line((90, 215, 910, 215), fill=c, width=7); garis(d, 90, 290, 820, 11, 66, AB, 20, .7); d.line((520, 1230, 900, 1230), fill=TN, width=5)
    if n == "wasiat": T(d, 500, 1090, "SEMUA UNTUK DOKTER", 72, MR)
    else: T(d, 90, 1080, "Sebab: usia tua", 72, TN, "lm")
    d.line([(540 + i * 11, 1195 + 34 * math.sin(i * 1.1) * math.sin(i * .3)) for i in range(30)], fill=(40, 50, 110), width=7); S(im, n)
im, d = K(1000, 750, (24, 44, 96)); T(d, 50, 60, "REKAM MEDIS", 62, (240, 240, 244), "lm")
for i in range(5): y = 135 + i * 92; d.rectangle((40, y, 960, y + 74), fill=(38, 62, 124) if i != 3 else (150, 36, 30)); T(d, 60, y + 37, ("12.10", "13.05", "14.20", "15.47", "16.00")[i], 48, (244, 240, 220), "lm"); garis(d, 260, y + 26, 640, 1, 1, (150, 166, 210), 22, .6)
T(d, 50, 660, "DIUBAH SETELAH PASIEN MENINGGAL", 46, (255, 170, 150), "lm"); S(im, "rekam_medis")
# cullen
im, d = K(640, 960, (240, 244, 246)); d.rectangle((0, 0, 640, 190), fill=(38, 112, 118)); T(d, 320, 100, "PERAWAT", 96, (255, 255, 255)); d.rectangle((150, 240, 490, 640), fill=(196, 208, 212)); orang(d, 320, 480, 190, (44, 52, 58)); garis(d, 100, 720, 440, 3, 62, AB, 24, .7); S(im, "kartu_id")
im, d = K(900, 620, (16, 40, 48)); T(d, 450, 90, "LEMARI OBAT", 76, (190, 232, 232))
for i, (t, c) in enumerate((("AMBIL", (44, 130, 110)), ("BATAL", (160, 48, 38)))): d.rounded_rectangle((70 + i * 400, 190, 430 + i * 400, 370), 30, fill=c); T(d, 250 + i * 400, 280, t, 84, (255, 255, 255))
T(d, 450, 470, "BANYAK DIBATALKAN", 58, (255, 180, 120)); garis(d, 80, 540, 740, 1, 1, (60, 96, 104), 20, .9); S(im, "lemari_obat")
im, d = K(900, 650, (10, 14, 18))
for i, (c, a) in enumerate((((70, 230, 120), 95), ((80, 190, 240), 45), ((240, 200, 80), 34))):
    y0 = 140 + i * 190; pt = []
    for x in range(30, 640, 4): f = (x % 150) / 150; y = (-a * math.exp(-((f - .4) / .025) ** 2) + a * .3 * math.exp(-((f - .47) / .03) ** 2) - a * .2 * math.exp(-((f - .7) / .07) ** 2)) if i == 0 else a * math.sin(x * .05) * (1 if i == 1 else .6); pt.append((x, y0 + y))
    d.line(pt, fill=c, width=6); T(d, 770, y0, ("72", "98", "16")[i], 120, c)
S(im, "monitor_pasien")
im, d = K(1300, 900, (240, 240, 234)); T(d, 650, 80, "JADWAL JAGA MALAM", 80, TN); [d.line((60, 160 + i * 100, 1240, 160 + i * 100), fill=AB, width=4) for i in range(8)]; [d.line((60 + i * 168, 160, 60 + i * 168, 860), fill=AB, width=4) for i in range(8)]; [d.ellipse((115 + c * 168, 185 + r * 100, 165 + c * 168, 235 + r * 100), fill=MR if r == 3 else (140, 156, 170)) for r in range(7) for c in range(1, 7) if r == 3 or rnd.random() < .35]; S(im, "jadwal_jaga")
# matsunaga
im, d = K(1400, 1000, (232, 224, 200)); d.line((700, 0, 700, 1000), fill=(180, 170, 146), width=10); T(d, 350, 90, "UTANG", 84, MR, "mm", "segoeprb.ttf")
for i in range(12): y = 170 + i * 66; [d.line((x0, y, x0 + 580, y), fill=(196, 188, 166), width=3) for x0 in (60, 760)]; garis(d, 80, y - 34, 300, 1, 1, (92, 88, 96), 16, .6); T(d, 620, y - 26, f"{rnd.randint(1, 9)}0.000", 38, (92, 88, 96), "rm", "segoepr.ttf"); garis(d, 780, y - 34, 520, 1, 1, (92, 88, 96), 16, .4)
S(im, "catatan_utang")
# magnotta
im, d = K(1280, 800, (234, 238, 244)); d.rectangle((0, 0, 1280, 120), fill=(46, 60, 88)); T(d, 40, 62, "SIAPA ORANG INI?", 66, (255, 255, 255), "lm")
for i in range(4): y = 150 + i * 160; d.rounded_rectangle((40, y, 800, y + 136), 18, fill=(255, 255, 255)); d.ellipse((64, y + 24, 152, y + 112), fill=[(222, 150, 90), (110, 160, 150), (150, 130, 190), (200, 110, 110)][i]); garis(d, 180, y + 30, 580, 3, 32, (188, 196, 210), 16)
d.rounded_rectangle((840, 150, 1240, 620), 18, fill=(200, 206, 216)); orang(d, 1040, 420, 190, (30, 32, 38)); T(d, 1040, 700, "LAPORKAN", 60, MR); S(im, "forum")
im, d = K(1280, 800, (18, 20, 26)); d.rounded_rectangle((60, 60, 1220, 640), 12, fill=(34, 38, 48)); orang(d, 640, 420, 230, (8, 9, 12)); T(d, 640, 720, "DIBLOKIR", 80, (220, 70, 56)); S(im, "video_blokir")
# jolly
im, d = K(1200, 800, (190, 172, 140)); [orang(d, x, y, s, (52, 42, 40)) for x, y, s in ((200, 420, 120), (440, 380, 130), (680, 390, 130), (940, 420, 120), (330, 560, 120), (790, 570, 90))]; d.rectangle((0, 0, 1199, 799), outline=(226, 214, 188), width=30); S(im, "foto_keluarga")
im, d = K(900, 560, (238, 240, 242)); d.rectangle((0, 0, 900, 140), fill=(110, 44, 48)); T(d, 450, 72, "KARTU DOSEN", 84, (250, 240, 224)); d.rectangle((50, 180, 290, 500), fill=(204, 200, 194)); orang(d, 170, 370, 140, (48, 40, 42)); garis(d, 340, 210, 500, 3, 60, AB, 24, .7); T(d, 600, 460, "PALSU?", 88, MR); S(im, "kartu_dosen")
# shiraishi
for n, bl in (("hp_pesan", (("l", "Kamu sendirian?", 0), ("r", "Iya...", 1), ("l", "Aku bisa bantu", 0), ("l", "Ketemu yuk", 0))), ("hp_kakak", (("r", "Kamu di mana?", 1), ("r", "Balas ya", 1), ("r", "Dek?", 1), ("r", "Aku cari kamu", 1)))):
    im, d = K(700, 1400, (20, 24, 34)); d.rectangle((0, 0, 700, 170), fill=(34, 42, 60)); d.ellipse((40, 40, 130, 130), fill=(90, 100, 126)); orang(d, 85, 92, 44, (24, 28, 38)); garis(d, 160, 72, 300, 1, 1, (150, 160, 184), 26, .8)
    for i, (sd, t, c) in enumerate(bl): w = 60 + 29 * len(t); x = 40 if sd == "l" else 660 - w; y = 260 + i * 210; d.rounded_rectangle((x, y, x + w, y + 130), 50, fill=(44, 112, 186) if c else (62, 70, 92)); T(d, x + w / 2, y + 63, t, 52, (246, 248, 252))
    S(im, n)
im, d = K(1400, 420, (238, 240, 238)); d.rectangle((0, 300, 1400, 420), fill=(48, 120, 92)); T(d, 700, 150, "STASIUN", 190, TN); S(im, "papan_stasiun")
# kobe
im, d = K(1000, 1400, (240, 234, 216))
for j in range(8):
    x = 130 + j * 105
    for i in range(14): y = 120 + i * 84; [d.line((x + rnd.randint(-30, 30), y + rnd.randint(-28, 28), x + rnd.randint(-30, 30), y + rnd.randint(-28, 28)), fill=(158, 28, 24), width=rnd.choice((5, 8, 10))) for _ in range(4)]
S(im, "surat_coretan")
im, d = K(1100, 1500, (226, 220, 204)); d.rectangle((60, 60, 1040, 260), fill=TN); T(d, 550, 160, "SURAT KEDUA", 130, KR); T(d, 550, 340, "PELAKU ORANG DEWASA?", 74, TN); d.rectangle((60, 420, 620, 900), fill=(150, 146, 136)); orang(d, 340, 720, 220, (46, 44, 46)); [garis(d, x, 430 if x > 600 else 950, w, 28 if x > 600 else 13, 36, AB, 14, .85) for x, w in ((660, 170), (870, 170), (60, 260), (350, 270))]; S(im, "koran_kobe")
# umum
im, d = K(700, 1000, (216, 210, 196)); garis(d, 80, 110, 540, 14, 58, AB, 18, .6); S(im, "kertas_garis")
print(len(list(OUT.glob("*.png"))), "tekstur")
