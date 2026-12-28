"""Tekstur tambahan naskah v3. python scripts/paint_v3.py
Layar HP hitungan, label kapasitas Kkajhe, foto Jule 2004½, papan konter listrik, papan toko material, banner promo, spanduk sunatan.
Generik: tanpa logo/merek (PS 5 ditulis 'KONSOL GAME')."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paint_jule as PJ  # noqa: E402  (membuat ulang tekstur v2 juga; aman)

F, FB, FR, FH, ctext, batt = PJ.F, PJ.FB, PJ.FR, PJ.FH, PJ.ctext, PJ.batt
TP, TS, W, H = PJ.TP, PJ.TS, PJ.W, PJ.H

# HP Abel 1% (jam 07.00 tapi masih malam)
NOTIF = ("Alarm 07.00", "...tapi di luar masih malem")
batt(1, "07.00", NOTIF).save(TP / "v3_hp_001.png")
batt(2, "07.00", NOTIF).save(TP / "v3_hp_002.png")
batt(100, "17.00", ("Baterai penuh", "100 biji")).save(TP / "v3_hp_100.png")


def calc(lines, big, col=(255, 255, 255), sub=None):
    im = Image.new("RGB", (W, H), (16, 18, 30))
    d = ImageDraw.Draw(im)
    PJ.status(d, "17.00", 100)
    y = 260
    for t in lines:
        ctext(d, (W / 2, y), t, F(FB, 52), (170, 178, 200))
        y += 78
    ctext(d, (W / 2, 820), big, F(FB, 96 if len(big) < 9 else 66), col)
    if sub:
        d.rounded_rectangle([40, 950, 500, 1100], 30, fill=(240, 70, 70))
        ctext(d, (W / 2, 1025), sub, F(FB, 34), (255, 255, 255))
    return im


calc([], "100", (80, 225, 120)).save(TP / "v3_calc1.png")
calc(["100"], "× 10").save(TP / "v3_calc2.png")
calc(["100 × 10"], "+ 4").save(TP / "v3_calc3.png")
calc(["100 × 10 + 4"], "− 5").save(TP / "v3_calc4.png")
calc(["100 × 10 + 4 − 5", "="], "Rp2.000.000", (250, 210, 70)).save(TP / "v3_calc5.png")
calc(["Rp2.000.000"], "DISKON 10%", (250, 210, 70), "+ GARANSI SEADANYA").save(TP / "v3_calc6.png")

# label kapasitas di x-ray
im = Image.new("RGB", (1024, 256), (12, 20, 50))
d = ImageDraw.Draw(im)
d.rounded_rectangle([8, 8, 1016, 248], 40, outline=(120, 220, 255), width=10)
ctext(d, (512, 84), "KAPASITAS", F(FB, 70), (150, 210, 255))
ctext(d, (512, 180), "KKAJHE mAh", F(FB, 100), (255, 255, 255))
im.save(TP / "v3_label_kkajhe.png")

# foto polaroid: Jule membawa charger, 2004½
im = Image.new("RGB", (512, 600), (248, 246, 238))
d = ImageDraw.Draw(im)
d.rectangle([30, 30, 482, 470], fill=(150, 175, 210))
d.ellipse([170, 110, 330, 270], fill=(240, 205, 180))                      # muka
d.pieslice([150, 80, 350, 300], 180, 360, fill=(235, 180, 110))            # rambut
d.rectangle([150, 190, 185, 380], fill=(235, 180, 110))
d.rectangle([315, 190, 350, 380], fill=(235, 180, 110))
d.ellipse([205, 175, 225, 195], fill=(40, 30, 30))
d.ellipse([275, 175, 295, 195], fill=(40, 30, 30))
d.arc([220, 205, 280, 245], 20, 160, fill=(150, 50, 60), width=6)
d.rounded_rectangle([175, 280, 325, 470], 30, fill=(200, 175, 230))       # badan
d.rectangle([330, 300, 380, 345], fill=(250, 250, 250), outline=(60, 60, 60), width=4)   # charger
d.line([(355, 345), (360, 420), (300, 460)], fill=(250, 250, 250), width=8)
d.ellipse([408, 54, 458, 104], fill=(250, 220, 90))
ctext(d, (256, 535), "jule & charger, 2004½", F(FH, 40), (40, 40, 60))
im.save(TP / "v3_foto_jule.png")

# papan konter pulsa listrik
im = Image.new("RGB", (1600, 400), (30, 40, 90))
d = ImageDraw.Draw(im)
d.rectangle([0, 0, 1600, 400], outline=(250, 220, 60), width=16)
ctext(d, (800, 130), "KONTER PULSA LISTRIK", F(FB, 118), (250, 220, 60))
ctext(d, (800, 290), "⚡ MILIK KKAJHE ⚡", F("C:/Windows/Fonts/seguisym.ttf", 90), (255, 255, 255))
im.save(TS / "v3_papan_listrik.png")

# papan toko material
im = Image.new("RGB", (1600, 400), (200, 50, 40))
d = ImageDraw.Draw(im)
d.rectangle([0, 0, 1600, 400], outline=(255, 255, 255), width=16)
ctext(d, (800, 140), "TOKO MATERIAL", F(FB, 140), (255, 255, 255))
ctext(d, (800, 300), "SEMEN • PASIR • PIPA • BESI", F(FB, 70), (255, 230, 120))
im.save(TS / "v3_papan_material.png")

# banner promo
im = Image.new("RGB", (1400, 500), (255, 230, 40))
d = ImageDraw.Draw(im)
d.rectangle([0, 0, 1400, 500], outline=(220, 30, 40), width=24)
ctext(d, (700, 120), "PROMO!!", F(FB, 130), (220, 30, 40))
ctext(d, (700, 280), "SEWA KONSOL GAME", F(FB, 110), (30, 30, 60))
ctext(d, (700, 410), "DI TOKO MATERIAL", F(FB, 70), (30, 30, 60))
im.save(TS / "v3_banner_promo.png")

# spanduk sunatan (tenda)
im = Image.new("RGB", (1400, 350), (40, 120, 70))
d = ImageDraw.Draw(im)
d.rectangle([0, 0, 1400, 350], outline=(250, 220, 80), width=16)
ctext(d, (700, 120), "SYUKURAN SUNATAN", F(FB, 110), (255, 255, 255))
ctext(d, (700, 260), "warga RT sini", F(FH, 70), (250, 220, 80))
im.save(TS / "v3_spanduk_sunatan.png")
print("V3 OK")

# jam 17.00 ("jam 7 pas lebih 10 jam")
from PIL import ImageFilter  # noqa: E402
for jam in ("17.00",):
    im = Image.new("RGB", (512, 256), (12, 8, 8))
    d = ImageDraw.Draw(im)
    for ch, x in zip(jam, [40, 150, 0, 290, 400]):
        if ch == ".":
            d.ellipse([253, 85, 271, 103], fill=(255, 60, 50))
            d.ellipse([253, 150, 271, 168], fill=(255, 60, 50))
        else:
            PJ.digit(d, x, 43, ch)
    im.filter(ImageFilter.GaussianBlur(1.2)).save(TP / f"jam_{jam.replace('.', '')}.png")
print("JAM OK")
