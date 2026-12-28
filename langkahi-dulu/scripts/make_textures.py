from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import math, random
O = Path(__file__).resolve().parents[1]/"assets/textures"; random.seed(3)
F = lambda s, f="ariblk": ImageFont.truetype(f"C:/Windows/Fonts/{f}.ttf", s)
def T(d, x, y, t, s, c, f="ariblk"):
    d.text((x, y), t, font=F(s, f), fill=c, anchor="mm")
def new(w, h, c, tepi=None, t=12):
    i = Image.new("RGB", (w, h), c); d = ImageDraw.Draw(i)
    if tepi: d.rectangle((t, t, w-t, h-t), outline=tepi, width=t)
    return i, d
def bintang(d, x, y, r, c): d.polygon([(x+(r if k % 2 == 0 else r*.42)*math.sin(k*math.pi/5), y-(r if k % 2 == 0 else r*.42)*math.cos(k*math.pi/5)) for k in range(10)], fill=c)
def orang(d, x, y, h, c, garis=None):
    """Siluet orang gaya kue jahe; (x, y) = tengah, h = tinggi."""
    q = h/10; r = .95*q
    d.ellipse((x-1.55*q, y-5*q, x+1.55*q, y-1.9*q), fill=c)
    for a, b in (((x-3.1*q, y-.6*q), (x+3.1*q, y-.6*q)), ((x-1.15*q, y+.5*q), (x-1.6*q, y+4*q)), ((x+1.15*q, y+.5*q), (x+1.6*q, y+4*q))):
        d.line((*a, *b), fill=c, width=int(2*r)); [d.ellipse((u-r, v-r, u+r, v+r), fill=c) for u, v in (a, b)]
    d.rounded_rectangle((x-1.95*q, y-1.7*q, x+1.95*q, y+2*q), int(q), fill=c)
    if garis:
        for p in (((x-2.05*q, y-1.8*q), (x-2.05*q, y+.6*q)), ((x+2.05*q, y-1.8*q), (x+2.05*q, y+.6*q)), ((x-2.6*q, y+1.9*q), (x+2.6*q, y+1.9*q)), ((x-2.8*q, y+3.2*q), (x+2.8*q, y+3.2*q))):
            for k in range(0, 10, 2): u = lambda t: (p[0][0]+(p[1][0]-p[0][0])*t, p[0][1]+(p[1][1]-p[0][1])*t); d.line((*u(k/9), *u((k+1)/9)), fill=garis, width=max(4, int(q*.18)))
def garpu(d, x, y, h, c):
    w = h*.045; d.rounded_rectangle((x-w, y-h*.1, x+w, y+h/2), int(w), fill=c); d.rounded_rectangle((x-h*.10, y-h*.24, x+h*.10, y-h*.08), int(h*.05), fill=c); [d.rounded_rectangle((x+k*h*.08-h*.02, y-h/2, x+k*h*.08+h*.02, y-h*.14), int(h*.018), fill=c) for k in (-1, 0, 1)]
def pisau(d, x, y, h, c):
    w = h*.045; d.rounded_rectangle((x-w, y+h*.05, x+w, y+h/2), int(w), fill=c); d.pieslice((x-h*.17, y-h/2, x+h*.09, y+h*.35), 180, 360, fill=c); d.rectangle((x-h*.17, y-h*.08, x+h*.09, y+h*.06), fill=c)
HT, MR, KG, KR = (40, 34, 34), (190, 36, 34), (236, 178, 40), (250, 244, 228)
i, d = new(800, 1000, KR, HT); T(d, 400, 110, "KREDIT MOTOR", 76, HT); d.rectangle((60, 190, 740, 200), fill=HT)
T(d, 400, 300, "DP LUNAS", 90, (30, 110, 70)); T(d, 400, 480, "SUMBER DANA:", 54, HT); d.rectangle((60, 540, 740, 780), fill=(255, 224, 120)); T(d, 400, 605, "WARISAN", 96, MR); T(d, 400, 715, "KAKEK", 96, MR); i.save(O/"kredit.png")
i, d = new(700, 420, KR, MR); T(d, 350, 125, "TAHLILAN", 92, HT); T(d, 350, 215, "AYAH", 92, HT); d.rectangle((60, 285, 640, 385), fill=MR); T(d, 350, 334, "BESOK", 78, "white"); i.save(O/"label_nasi.png")
for n, a, b, c in (("cerai", "DUDA", "CERAI", (96, 120, 160)), ("mati", "DUDA", "DITINGGAL MATI", (60, 60, 70))):
    i, d = new(1000, 620, KR, c, 18); T(d, 500, 90, "STATUS", 50, HT); T(d, 500, 240, a, 150, c); T(d, 500, 410, b, 84 if n == "mati" else 150, c); i.save(O/f"kartu_{n}.png")
i, d = new(700, 960, KR, HT, 8); T(d, 350, 110, "SURAT CERAI", 78, MR); [d.rectangle((90, 210+k*62, 610-(k % 3)*70, 222+k*62), fill=(170, 164, 156)) for k in range(8)]; d.line((110, 850, 330, 850), fill=HT, width=6); d.line((380, 850, 600, 850), fill=HT, width=6); i.save(O/"surat_cerai.png")
i, d = new(780, 1654, (238, 248, 242)); d.rectangle((0, 0, 780, 260), fill=(26, 138, 92)); T(d, 390, 160, "BANK SAYANG", 72, "white"); d.ellipse((235, 370, 545, 680), fill=(40, 180, 110)); d.line((310, 530, 375, 595, 480, 455), fill="white", width=34, joint="curve")
T(d, 390, 800, "TRANSFER", 110, HT); T(d, 390, 930, "BERHASIL", 110, HT); T(d, 390, 1120, "kepada: DOKTER", 60, (90, 90, 96), "arialbd"); d.rectangle((60, 1200, 720, 1400), fill=(255, 224, 120)); T(d, 390, 1300, "PELUNASAN", 94, MR); i.save(O/"hp_transfer.png")
for k in (1, 2):
    i = Image.new("RGBA", (512, 256), (0, 0, 0, 0)); d = ImageDraw.Draw(i); T(d, 256, 85, "MERTUA", 104, (28, 28, 34, 255)); T(d, 256, 190, f"({k})", 100, (28, 28, 34, 255)); i.save(O/f"nisan_mertua{k}.png")
for h, nama in (("PAHA", "ANGGUN"), ("LENGAN", "INDRI"), ("PIPI", "SISKA"), ("BETIS", "RATNA")):
    i, d = new(560, 280, KR, (90, 130, 190), 10); T(d, 340, 88, h, 84, HT); T(d, 350, 192, nama, 72, MR); orang(d, 88, 142, 200, (200, 120, 90)); i.save(O/f"kotak_{h.lower()}.png")
i, d = new(640, 800, (190, 214, 220)); d.ellipse((130, 130, 510, 620), fill=(48, 30, 24)); d.ellipse((180, 190, 460, 540), fill=(228, 180, 146)); d.pieslice((165, 165, 475, 470), 180, 360, fill=(48, 30, 24)); d.polygon([(200, 580), (440, 580), (560, 800), (80, 800)], fill=(120, 80, 160))
for x in (265, 375): d.ellipse((x-17, 345, x+17, 385), fill=(20, 16, 16))
d.arc((260, 380, 380, 470), 20, 160, fill=(150, 40, 50), width=10)
for k in range(5): d.ellipse((445+34*math.cos(k*1.257)-24, 235+34*math.sin(k*1.257)-24, 445+34*math.cos(k*1.257)+24, 235+34*math.sin(k*1.257)+24), fill=(250, 200, 40))
d.ellipse((428, 218, 462, 252), fill=(220, 100, 30)); i.save(O/"foto_mantan.png")
i, d = new(1400, 460, (120, 26, 28), KG, 16); T(d, 700, 135, "RESTORAN KANIBUL", 112, (255, 232, 190)); orang(d, 210, 320, 190, (255, 232, 190)); orang(d, 1190, 320, 190, (255, 232, 190)); [f(d, x, 320, 180, KG) for f, x in ((garpu, 95), (pisau, 325), (garpu, 1075), (pisau, 1305))]; [bintang(d, 480+k*110, 320, 52, KG) for k in range(5)]; i.save(O/"papan_resto.png")
for n, k_ in (("ulasan5a", 5), ("ulasan5b", 5), ("ulasan5c", 5), ("ulasan1", 1)):
    i, d = new(700, 460, KR, (200, 180, 140), 6); [bintang(d, 250+k*92, 90, 42, KG if k < k_ else (205, 200, 190)) for k in range(5)]
    d.ellipse((40, 40, 170, 170), fill=(228, 180, 146))
    if k_ == 1:
        for x in (77, 133): d.ellipse((x-27, 78, x+27, 132), outline=(220, 20, 30), width=11)
        T(d, 350, 270, "PELAYANAN", 84, MR); T(d, 350, 370, "LAMA!!", 84, MR)
    else:
        for x in (82, 128): d.ellipse((x-8, 92, x+8, 112), fill=HT)
        t = {"ulasan5a": ("DAGINGNYA", "EMPUK"), "ulasan5b": ("BUMBUNYA", "MERESAP"), "ulasan5c": ("TERASA", "AKRAB")}[n]; T(d, 350, 270, t[0], 80, HT); T(d, 350, 370, t[1], 80, HT)
    i.save(O/f"{n}.png")
i, d = new(600, 700, (246, 240, 226)); T(d, 300, 170, "MENU", 150, MR); T(d, 300, 320, "HARI", 130, HT); T(d, 300, 460, "INI", 130, HT); i.save(O/"celemek_menu.png")
i, d = new(1200, 800, (250, 242, 220)); d.rectangle((594, 0, 606, 800), fill=(190, 176, 150)); T(d, 300, 95, "RESEP", 84, MR); orang(d, 300, 450, 520, (214, 130, 96), MR)
for k, t in enumerate(("JANGAN", "BIARKAN", "DAGING", "STRES!")): T(d, 900, 170+k*150, t, 104, MR if k == 3 else HT)
i.save(O/"resep.png")
i, d = new(700, 860, KR, HT, 6); d.rectangle((0, 0, 700, 170), fill=MR); T(d, 350, 85, "DESEMBER", 84, "white")
for k in range(31): x, y = 80+(k % 7)*90, 250+(k//7)*115; T(d, x, y, str(k+1), 44, HT)
x, y = 80+(26 % 7)*90, 250+(26//7)*115; d.ellipse((x-50, y-50, x+50, y+50), outline=MR, width=12); i.save(O/"kalender.png")
i, d = new(512, 512, (112, 62, 34))
for a in range(8):
    for b in range(8): x, y = a*64+32*(b % 2), b*64; d.ellipse((x+8, y+8, x+56, y+56), fill=(60, 30, 20)); d.ellipse((x+18, y+18, x+46, y+46), fill=(226, 178, 104)); d.ellipse((x+27, y+27, x+37, y+37), fill=(60, 30, 20))
i.save(O/"batik.png")
i, d = new(800, 1060, KR, MR, 12); T(d, 400, 95, "BAGIAN TERENAK", 70, MR); orang(d, 400, 560, 660, (214, 130, 96), MR)
for x, y, t, u in ((400, 330, "PIPI", 48), (206, 520, "LENGAN", 32), (594, 520, "LENGAN", 32), (400, 575, "PERUT", 48), (400, 728, "PAHA", 48), (296, 815, "BETIS", 32), (504, 815, "BETIS", 32)): T(d, x, y, t, u, HT)
i.save(O/"poster_bagian.png")
i, d = new(700, 800, (158, 24, 26)); orang(d, 350, 400, 560, (255, 240, 214)); garpu(d, 85, 420, 480, KG); pisau(d, 630, 420, 480, KG); i.save(O/"celemek_kanibul.png")
print("ok", len(list(O.glob("*.png"))))
