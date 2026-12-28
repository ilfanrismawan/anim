"""Tekstur 2D untuk prop (PIL) -> assets/textures/*.png
python scripts/make_textures.py            (KTP memakai assets/textures/jule_foto.png kalau sudah ada; buat dulu lewat render_foto_jule.py)
Teks ditanam sebagai gambar, jadi aman dirender di Linux (Vast.ai) tanpa font Windows."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = Path(__file__).resolve().parents[1] / "assets" / "textures"
OUT.mkdir(parents=True, exist_ok=True)
FD = r"C:\Windows\Fonts"


def f(n, s):
    return ImageFont.truetype(f"{FD}\\{n}", s)


BLK, BOLD, COMIC, IMP = "ariblk.ttf", "arialbd.ttf", "comicbd.ttf", "impact.ttf"


def ctext(d, xy, s, font, fill, stroke=0, sf=(0, 0, 0)):
    d.text(xy, s, font=font, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=sf)


# ---------------------------------------------------------------- layar HP: feed video pendek (generik, tanpa logo aplikasi)
def hp_feed():
    for i, (top, bot, judul) in enumerate([((255, 120, 60), (120, 30, 90), "ASMR BAN STUM"), ((40, 200, 170), (20, 60, 120), "MUKBANG ROLLER")]):
        im = Image.new("RGB", (540, 960))
        d = ImageDraw.Draw(im)
        for y in range(960):
            k = y / 959
            d.line([(0, y), (540, y)], fill=tuple(int(top[j] * (1 - k) + bot[j] * k) for j in range(3)))
        # roda ban stum besar di tengah, ada bekas gigitan
        d.ellipse((120, 300, 420, 600), fill=(34, 34, 40))
        d.ellipse((200, 380, 340, 520), fill=(236, 180, 30))
        d.ellipse((250, 430, 290, 470), fill=(30, 30, 30))
        for k in range(4):
            d.ellipse((96 + k * 4, 380 + k * 40, 156 + k * 4, 440 + k * 40), fill=top)
        ctext(d, (270, 200), judul, f(BLK, 44), (255, 255, 255), 6)
        ctext(d, (270, 660), "kriuk kriuk", f(COMIC, 40), (255, 240, 120), 4)
        for k, y in enumerate((560, 660, 760)):        # tombol kanan
            d.ellipse((470, y, 520, y + 50), fill=(255, 70, 100) if k == 0 else (255, 255, 255))
        d.rounded_rectangle((24, 850, 380, 876), 13, fill=(255, 255, 255))
        d.rounded_rectangle((24, 892, 300, 912), 10, fill=(220, 220, 220))
        im.save(OUT / f"hp_feed_{i}.png")


# ---------------------------------------------------------------- KTP parodi
def ktp():
    W, H = 1600, 1000
    im = Image.new("RGB", (W, H), (120, 180, 235))
    d = ImageDraw.Draw(im)
    for y in range(H):
        k = y / H
        d.line([(0, y), (W, y)], fill=(int(110 + 60 * k), int(175 + 40 * k), int(235 - 10 * k)))
    for k in range(14):                                     # pola guilloche sederhana
        d.arc((-400 + k * 90, 200, 900 + k * 90, 1500), 190, 340, fill=(170, 210, 245), width=3)
    d.rectangle((0, 0, W, 150), fill=(40, 90, 170))
    ctext(d, (W / 2, 52), "PROVINSI ALAM GAIB", f(BLK, 50), (255, 255, 255))
    ctext(d, (W / 2, 112), "KABUPATEN BAN STUM", f(BLK, 42), (255, 230, 120))
    ctext(d, (W / 2, 205), "KARTU TANDA JULE", f(BLK, 62), (20, 40, 90))
    rows = [("NIK", ": 3201 0000 SAKALI AGAIN"), ("Nama", ": JULE"), ("Jenis Kelamin", ": "), ("Gol. Darah", ": PINK KECOKLATAN"),
            ("Pekerjaan", ": NYEMIL BAN STUM"), ("Berlaku", ": SAMPAI HUJAN")]
    for i, (a, b) in enumerate(rows):
        y = 300 + i * 92
        d.text((70, y), a, font=f(BOLD, 46), fill=(15, 25, 60))
        d.text((420, y), b, font=f(BOLD, 46), fill=(15, 25, 60))
    px, py, pw, ph = 1150, 280, 380, 500
    d.rectangle((px - 6, py - 6, px + pw + 6, py + ph + 6), fill=(255, 255, 255))
    foto = OUT / "jule_foto.png"
    if foto.exists():
        ph_im = Image.open(foto).convert("RGB")
        r = max(pw / ph_im.width, ph / ph_im.height)
        ph_im = ph_im.resize((int(ph_im.width * r) + 1, int(ph_im.height * r) + 1))
        ox, oy = (ph_im.width - pw) // 2, (ph_im.height - ph) // 2
        im.paste(ph_im.crop((ox, oy, ox + pw, oy + ph)), (px, py))
    else:
        d.rectangle((px, py, px + pw, py + ph), fill=(200, 60, 60))
    d.text((1180, 810), "ttd: J", font=f(COMIC, 44), fill=(20, 20, 80))
    d.line([(1180, 880), (1480, 860)], fill=(20, 20, 80), width=5)
    im.save(OUT / "ktp_jule.png")


def stamp(name, text, col, w=1100, h=320, rot=-8, size=150):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((12, 12, w - 12, h - 12), 30, outline=col, width=22)
    ctext(d, (w / 2, h / 2), text, f(BLK, size), col)
    im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    im.save(OUT / f"{name}.png")


# ---------------------------------------------------------------- sertifikat
def sertifikat():
    W, H = 1600, 1150
    im = Image.new("RGB", (W, H), (252, 244, 220))
    d = ImageDraw.Draw(im)
    d.rectangle((30, 30, W - 30, H - 30), outline=(170, 120, 30), width=22)
    d.rectangle((70, 70, W - 70, H - 70), outline=(200, 160, 60), width=6)
    ctext(d, (W / 2, 210), "SERTIFIKAT RESMI", f(BLK, 110), (120, 70, 10))
    ctext(d, (W / 2, 380), "OROWODOL", f(IMP, 190), (190, 40, 40), 4, (90, 20, 20))
    ctext(d, (W / 2, 540), "diberikan kepada", f(COMIC, 56), (60, 50, 40))
    ctext(d, (W / 2, 650), "JULE", f(BLK, 120), (30, 30, 30))
    ctext(d, (W / 2, 790), "atas prestasi ajeb-ajeb bawah tanah tingkat nasional", f(COMIC, 48), (60, 50, 40))
    d.text((180, 900), "ttd.", font=f(COMIC, 50), fill=(40, 40, 40))
    d.line([(180, 1010), (620, 990)], fill=(40, 40, 120), width=6)
    d.text((240, 1020), "Pak Wowo", font=f(BOLD, 44), fill=(40, 40, 40))
    im.save(OUT / "sertifikat.png")


def segel():
    im = Image.new("RGBA", (600, 600), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((10, 10, 590, 590), fill=(230, 180, 40), outline=(150, 100, 10), width=18)
    d.ellipse((90, 90, 510, 510), outline=(150, 100, 10), width=8)
    ctext(d, (300, 260), "ASLI", f(BLK, 120), (140, 70, 0))
    ctext(d, (300, 380), "100%", f(BLK, 80), (140, 70, 0))
    im.save(OUT / "segel.png")


# ---------------------------------------------------------------- papan nama
def papan(name, text, bg, fg, w=1600, h=420, sub=None, size=170):
    im = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(im)
    d.rectangle((14, 14, w - 14, h - 14), outline=fg, width=14)
    ctext(d, (w / 2, h / 2 - (40 if sub else 0)), text, f(BLK, size), fg)
    if sub:
        ctext(d, (w / 2, h - 90), sub, f(BOLD, 64), fg)
    im.save(OUT / f"{name}.png")


def tanda(name, ok):
    im = Image.new("RGBA", (500, 500), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    col = (40, 200, 90) if ok else (230, 40, 50)
    d.ellipse((10, 10, 490, 490), fill=col, outline=(255, 255, 255), width=20)
    if ok:
        d.line([(130, 260), (220, 360), (380, 150)], fill=(255, 255, 255), width=60, joint="curve")
    else:
        d.line([(150, 150), (350, 350)], fill=(255, 255, 255), width=60)
        d.line([(350, 150), (150, 350)], fill=(255, 255, 255), width=60)
    im.save(OUT / f"{name}.png")


def bubble_toa():
    im = Image.new("RGBA", (800, 600), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((20, 20, 780, 500), fill=(255, 255, 255), outline=(30, 30, 40), width=14)
    for k, (x, y, r) in enumerate([(160, 520, 40), (100, 570, 22)]):
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255), outline=(30, 30, 40), width=10)
    # toa sederhana
    d.polygon([(300, 260), (520, 150), (520, 370)], fill=(230, 230, 240), outline=(30, 30, 40))
    d.rectangle((230, 220, 300, 300), fill=(140, 150, 170), outline=(30, 30, 40), width=8)
    for k in range(3):
        d.arc((480 + k * 40, 160 - k * 10, 640 + k * 40, 360 + k * 10), -50, 50, fill=(255, 170, 40), width=14)
    ctext(d, (400, 430), "SPEAKER MESJID", f(BLK, 52), (30, 30, 40))
    im.save(OUT / "bubble_toa.png")


def langit_bintang():
    import random
    rnd = random.Random(4)
    W, H = 4096, 2048
    im = Image.new("RGB", (W, H), (6, 6, 22))
    blob = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(blob)
    for _ in range(40):
        x, y, r = rnd.randint(0, W), rnd.randint(300, H - 300), rnd.randint(150, 480)
        c = rnd.choice([(120, 40, 160), (40, 70, 170), (190, 60, 120), (30, 120, 150)])
        d.ellipse((x - r, y - r * .6, x + r, y + r * .6), fill=c)
    blob = blob.filter(ImageFilter.GaussianBlur(160))
    im = Image.blend(im, blob, .55)
    d = ImageDraw.Draw(im)
    for _ in range(2600):
        x, y = rnd.randint(0, W), rnd.randint(0, H)
        r = rnd.choice([1, 1, 1, 2, 2, 3])
        v = rnd.randint(170, 255)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(v, v, min(255, v + 20)))
    im.save(OUT / "langit_bintang.png")


if __name__ == "__main__":
    hp_feed()
    ktp()
    stamp("cap_lakilaki", "LAKI-LAKI", (220, 30, 40, 255))
    sertifikat()
    segel()
    papan("papan_markondah", "MARKONDAH", (30, 30, 40), (255, 210, 60), sub="GARDU INDUK PUSAT")
    papan("papan_rumahduka", "RUMAH DUKA", (245, 245, 240), (40, 40, 50), sub="TERIMA JULE? TIDAK")
    papan("papan_bpjs", "BPJS", (255, 255, 255), (20, 120, 70), w=1000, size=210)
    papan("papan_indihome", "INDIHOME", (255, 255, 255), (200, 30, 50), w=1300, size=180)
    tanda("tanda_x", False)
    tanda("tanda_ok", True)
    bubble_toa()
    langit_bintang()
    print("OK", sorted(p.name for p in OUT.glob("*.png")))
