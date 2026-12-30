"""Gambar layar dan kertas: python scripts/make_ui.py -> Assets/murid-les-palsu/assets/tex/ui/*.png
Bahasa Indonesia, tanpa merek, lambang, nama sekolah, alamat, atau nama korban."""
import math, pathlib, random
from PIL import Image, ImageDraw, ImageFont
AK = pathlib.Path(__file__).resolve().parents[3]; OUT = AK / "Assets/murid-les-palsu/assets/tex/ui"; OUT.mkdir(parents=True, exist_ok=True); rnd = random.Random(23)
def F(s, n="arialbd.ttf"): return ImageFont.truetype(rf"C:\Windows\Fonts\{n}", s)
def K(w, h, c): im = Image.new("RGB", (w, h), c); return im, ImageDraw.Draw(im)
def S(im, n): im.save(OUT / f"{n}.png")
def T(d, x, y, t, s, c, a="mm", f="arialbd.ttf"): d.text((x, y), t, font=F(s, f), fill=c, anchor=a)
def garis(d, x, y, w, n, j, c, t=14, lo=.5):
    for i in range(n): d.rounded_rectangle((x, y + i * j, x + w * rnd.uniform(lo, 1), y + i * j + t), t // 2, fill=c)
def orang(d, x, y, s, c): d.ellipse((x - .30 * s, y - .80 * s, x + .30 * s, y - .10 * s), fill=c); d.pieslice((x - .62 * s, y, x + .62 * s, y + 1.5 * s), 180, 360, fill=c)
def bunga(d, x, y, r):  # foto profil "ibu": kuning, karena pink hanya untuk gantungan
    d.ellipse((x - r, y - r, x + r, y + r), fill=(126, 170, 190))
    for i in range(8): a = i * math.tau / 8; q = r * .30; px, py = x + math.cos(a) * r * .42, y + math.sin(a) * r * .42; d.ellipse((px - q, py - q, px + q, py + q), fill=(250, 214, 92))
    d.ellipse((x - r * .27, y - r * .27, x + r * .27, y + r * .27), fill=(150, 88, 40))
BG, KEPALA, MASUK, KELUAR, TN = (226, 232, 240), (44, 76, 120), (255, 255, 255), (176, 222, 170), (30, 34, 44)


def chat(n, balon, ketik=False, tik_input=""):
    """balon = [(sisi, [baris])]; 700x1400, teks besar supaya terbaca di HP penonton."""
    im, d = K(700, 1400, BG); d.rectangle((0, 0, 700, 210), fill=KEPALA); bunga(d, 100, 112, 68); T(d, 196, 112, "IBU MURID", 74, (255, 255, 255), "lm"); y = 250
    for sisi, br in balon:
        s = 60; w = max(F(60).getlength(b) for b in br) + 76; h = len(br) * 78 + 52; x = 30 if sisi == "l" else 670 - w; assert w <= 640, (n, br, w)
        d.rounded_rectangle((x, y, x + w, y + h), 40, fill=MASUK if sisi == "l" else KELUAR); [T(d, x + 38, y + 65 + i * 78, b, s, TN, "lm") for i, b in enumerate(br)]; y += h + 28
    assert y <= 1235, (n, y)
    d.rounded_rectangle((30, 1260, 560, 1370), 55, fill=(255, 255, 255)); d.ellipse((580, 1260, 690, 1370), fill=(60, 140, 96)); d.polygon([(618, 1288), (618, 1342), (664, 1315)], fill=(255, 255, 255))
    if tik_input: T(d, 66, 1315, tik_input, 50, TN, "lm")
    if ketik: x = 66 + (F(50).getlength(tik_input) + 8 if tik_input else 0); d.rectangle((x, 1284, x + 7, 1346), fill=TN)
    S(im, n)


a1, a2, b1 = ("l", ["HALO, GURU LES?"]), ("l", ["ANAK SAYA", "KELAS 3 SMP"]), ("r", ["MAAF,", "KEJAUHAN"])
c1, c2, c3 = ("l", ["TOLONG"]), ("l", ["SEKALI AJA DULU"]), ("r", ["BOLEH"])
chat("chat_1", [a1]); chat("chat_2", [a1, a2]); chat("chat_3_ketik", [a1, a2], True, "MAAF, KEJAUHAN"); chat("chat_4", [a1, a2, b1])
chat("chat_5", [a1, a2, b1, c1]); chat("chat_6", [a2, b1, c1, c2]); chat("chat_7_ketik", [b1, c1, c2], True, "BOLEH"); chat("chat_8", [b1, c1, c2, c3])
t1, t2 = ("l", ["TINGGAL", "SENDIRIAN?"]), ("l", ["BISA DI", "RUMAH KAMU?"]); chat("chat_tinggal", [t1], True); chat("chat_rumah", [t1, t2], True); chat("chat_massal", [a1, a2, t1, t2]); chat("chat_ibu", [("r", ["HALO, GURU LES?"]), ("r", ["ANAK SAYA", "KELAS 3 SMP"])], True)
for n in ("profil_bunga", "profil_kosong"):
    im, d = K(700, 1400, (18, 22, 32)); bunga(d, 350, 620, 250) if n.endswith("bunga") else (d.ellipse((100, 370, 600, 870), fill=(46, 54, 70), outline=(96, 108, 130), width=10)); T(d, 350, 1010, "IBU MURID", 92, (236, 240, 248)); S(im, n)
im, d = K(700, 1400, (16, 24, 30)); T(d, 350, 330, "POLISI", 130, (240, 244, 248)); T(d, 350, 470, "MEMANGGIL...", 62, (150, 170, 184)); d.ellipse((255, 1080, 445, 1270), fill=(190, 48, 40)); d.arc((295, 1150, 405, 1250), 200, 340, fill=(255, 255, 255), width=24); S(im, "hp_telepon")
im, d = K(700, 1400, (4, 5, 7)); S(im, "hp_mati")
im, d = K(700, 900, (226, 232, 240)); d.rectangle((0, 0, 700, 170), fill=KEPALA); T(d, 350, 88, "PESAN TERKIRIM", 66, (255, 255, 255)); S(im, "daftar_kepala")
# laptop: daftar chat panjang (geser UV) + versi diam
im, d = K(1000, 5760, (236, 240, 246))
for i in range(54):
    y = i * 106 + 10; d.rounded_rectangle((26, y, 974, y + 92), 16, fill=(255, 255, 255)); d.ellipse((46, y + 11, 116, y + 81), fill=[(196, 206, 222), (206, 196, 180), (180, 204, 196)][i % 3]); T(d, 150, y + 47, f"GURU {i + 1}", 54, TN, "lm"); T(d, 940, y + 47, "TINGGAL SENDIRIAN?", 38, (150, 44, 36), "rm")
S(im, "daftar_chat")
# interkom: satu anak berseragam, tanpa koper dan tanpa muka
im, d = K(900, 700, (98, 104, 102)); d.polygon([(0, 700), (250, 440), (650, 440), (900, 700)], fill=(66, 70, 70)); d.rectangle((250, 40, 650, 440), fill=(122, 128, 126)); d.ellipse((365, 190, 535, 400), fill=(24, 26, 30)); d.rounded_rectangle((352, 270, 548, 420), 50, fill=(24, 26, 30)); d.rounded_rectangle((320, 400, 580, 720), 70, fill=(30, 33, 42)); d.polygon([(425, 420), (475, 420), (464, 560), (450, 590), (436, 560)], fill=(80, 34, 36)); [d.line((x, 420, x + (8 if x < 450 else -8), 690), fill=(14, 15, 18), width=18) for x in (366, 534)]; T(d, 40, 48, "DEPAN PINTU", 48, (226, 232, 228), "lm"); [d.line((0, y, 900, y), fill=(88, 94, 92)) for y in range(0, 700, 8)]; S(im, "interkom_murid")
# kalender harian (S19 mundur 26 -> 24) dan kalender dasbor (S03)
for t in (24, 25, 26): im, d = K(1000, 1250, (240, 234, 218)); d.rectangle((0, 0, 1000, 290), fill=(58, 80, 108)); T(d, 500, 150, "MEI 2023", 150, (246, 242, 230)); T(d, 500, 740, str(t), 640, (40, 38, 42)); S(im, f"kalender_{t}")
im, d = K(900, 900, (242, 236, 220)); d.rectangle((0, 0, 900, 450), fill=(58, 80, 108)); T(d, 450, 235, "MEI", 300, (248, 244, 232)); T(d, 450, 680, "2023", 340, (40, 38, 42)); S(im, "kalender_dasbor")
im, d = K(900, 360, (10, 12, 12)); T(d, 60, 52, "ARGO", 64, (150, 160, 150), "lm"); T(d, 850, 215, "12.400", 250, (255, 92, 40), "rm", "consolab.ttf"); S(im, "argo")
im, d = K(500, 300, (214, 184, 132)); d.ellipse((36, 122, 92, 178), fill=(120, 92, 56)); T(d, 288, 152, "BEKAS", 110, (52, 40, 30)); S(im, "label_bekas")
im, d = K(900, 420, (240, 234, 216)); d.rectangle((14, 14, 886, 406), outline=(70, 64, 60), width=8); T(d, 450, 150, "JUNG YOO-JUNG", 90, (34, 32, 36)); T(d, 450, 305, "2023", 130, (34, 32, 36)); S(im, "label_map")
im, d = K(1000, 1300, (238, 232, 214)); [d.line((60, 170 + i * 92, 940, 170 + i * 92), fill=(176, 190, 206), width=4) for i in range(12)]; T(d, 80, 215, "Kenapa?", 92, (38, 44, 92), "lm", "segoepr.ttf"); T(d, 80, 400, "Penasa", 92, (38, 44, 92), "lm", "segoepr.ttf"); S(im, "catatan_periksa")
im, d = K(1400, 1000, (246, 244, 236)); d.line((700, 0, 700, 1000), fill=(196, 190, 178), width=10); [d.line((60, 170 + i * 92, 640, 170 + i * 92), fill=(206, 214, 226), width=3) for i in range(9)]; [T(d, 80, 135 + i * 184, t, 66, (52, 64, 110), "lm", "segoepr.ttf") for i, t in enumerate(("I am a student.", "I like books.", "Who is she?", "She is my friend."))]; T(d, 1050, 110, "BAHASA INGGRIS", 66, TN); garis(d, 770, 210, 560, 11, 64, (172, 164, 150), 18); S(im, "buku_inggris")
print(len(list(OUT.glob("*.png"))), "gambar")
