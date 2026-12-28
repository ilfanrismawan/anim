"""Papan nama environment (semua fiktif, tanpa merek dan tanpa kata ajakan).

Jalankan dengan python biasa untuk membuat gambarnya; dari Blender, buat(nama) hanya mengembalikan nama filenya."""
from pathlib import Path

T = Path(__file__).resolve().parents[1] / "assets/env_oneshot/textures"


def buat(n):
    return f"tanda_{n}.png"


if __name__ == "__main__":
    from PIL import Image, ImageDraw, ImageFont
    T.mkdir(parents=True, exist_ok=True)

    def F(s):
        return ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", s)

    def papan(n, uk, bg, baris, bingkai=None):
        im = Image.new("RGB", uk, bg)
        d = ImageDraw.Draw(im)
        if bingkai:
            d.rounded_rectangle((14, 14, uk[0] - 14, uk[1] - 14), 34, outline=bingkai, width=10)
        for s, y, uk_, c in baris:
            f = F(uk_)
            while d.textlength(s, font=f) > uk[0] * .88:
                uk_ -= 4
                f = F(uk_)
            d.text((uk[0] / 2, y), s, font=f, fill=c, anchor="mm")
        im.save(T / buat(n))
        return im, d

    papan("bubur", (1200, 500), (40, 92, 168), [("BUBUR LEMU", 170, 170, (255, 226, 120)), ("PAK WOWO", 350, 170, (255, 255, 255))], (255, 226, 120))
    papan("bubur_atas", (1200, 240), (206, 48, 52), [("GALAK TAPI ENAK", 120, 130, (255, 240, 190))], (255, 240, 190))
    papan("ramen", (1400, 420), (34, 20, 30), [("RAMEN HANEUT", 160, 190, (255, 120, 90)), ("BUKA SAMPAI SUBUH", 320, 96, (255, 214, 120))], (255, 120, 90))
    papan("menu", (700, 920), (44, 60, 52), [("MENU", 100, 120, (255, 226, 140)), ("RAMEN MATCHA", 270, 78, (255, 255, 255)), ("RAMEN KTP", 400, 78, (255, 255, 255)), ("RAMEN FOTOKOPI KK", 530, 78, (255, 255, 255)), ("ES TEH", 660, 78, (255, 255, 255)), ("SEMUA HANEUT", 820, 66, (255, 160, 120))], (190, 140, 90))
    papan("dinas", (1400, 420), (28, 70, 120), [("DINAS KONTEN", 160, 190, (255, 255, 255)), ("SEKSI LIVE DAN LEMBUR", 320, 90, (255, 220, 110))], (255, 220, 110))
    papan("spanduk", (1400, 360), (250, 236, 200), [("PEGAWAI TELADAN", 120, 130, (196, 52, 60)), ("SELALU ONLINE", 260, 120, (40, 70, 120))], (196, 52, 60))
    papan("wc", (900, 260), (255, 226, 92), [("WC KELUARGA BESAR", 90, 86, (40, 70, 120)), ("JADWAL PIKET: GULING", 185, 72, (196, 52, 60))], (40, 70, 120))
    papan("warung", (1400, 360), (120, 32, 44), [("WARUNG BEGADANG", 130, 150, (255, 232, 170)), ("KOPI  MI  CURHAT", 270, 96, (255, 190, 110))], (255, 190, 110))
    papan("dicari", (600, 800), (236, 224, 196), [("DICARI", 110, 130, (190, 40, 44)), ("JAM TIDUR", 400, 110, (40, 40, 52)), ("TERAKHIR TERLIHAT", 600, 56, (40, 40, 52)), ("HARI SENIN", 690, 72, (190, 40, 44))], (40, 40, 52))
    papan("ronda", (800, 560), (40, 92, 80), [("JADWAL RONDA", 110, 100, (255, 232, 170)), ("SENIN: KOSONG", 260, 72, (255, 255, 255)), ("SELASA: KOSONG", 360, 72, (255, 255, 255)), ("RABU: SAMA AJA", 460, 72, (255, 255, 255))], (255, 232, 170))
    im, d = papan("grafik", (800, 640), (250, 248, 240), [("JAM TIDUR PEGAWAI", 70, 64, (40, 50, 80))], (120, 124, 140))
    for i, t in enumerate((360, 270, 190, 120, 50)):
        d.rectangle((110 + i * 124, 580 - t, 200 + i * 124, 580), fill=((70, 160, 220), (90, 190, 130), (250, 190, 70), (240, 130, 70), (214, 60, 60))[i])
    d.line([(130, 180), (640, 520)], fill=(196, 52, 60), width=12)
    im.save(T / buat("grafik"))
