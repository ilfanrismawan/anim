"""Gambar 2D buatan sendiri: layar keranjang (transparan, 4 keadaan ditumpuk: 1, 10, 20, 40 mangkok), layar video, dan struk panjang."""
import shutil
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
T = Path(__file__).resolve().parent.parent / "assets/props/textures"
shutil.copyfile(r"D:\Anim\Assets\trio-nyemil-bel-sekolah\assets\props\textures\video_tiktok.png", T / "video_tiktok.png")
F = lambda u, t=True: ImageFont.truetype(rf"C:\Windows\Fonts\{'arialbd' if t else 'arial'}.ttf", u)  # noqa: E731
W, H = 1080, 1920
ME, HI, AB, KR = (238, 66, 50, 255), (34, 30, 32, 255), (120, 116, 118, 255), (255, 252, 246, 255)


def mangkok(d, x, y, s):
    d.pieslice((x - 150 * s, y - 60 * s, x + 150 * s, y + 90 * s), 180, 360, fill=(236, 190, 88))
    for i in range(7): d.arc((x - 120 * s + i * 30 * s, y - 50 * s, x - 60 * s + i * 30 * s, y + 20 * s), 180, 360, fill=(196, 140, 44), width=int(8 * s))
    d.ellipse((x - 50 * s, y - 62 * s, x + 20 * s, y - 14 * s), fill=(120, 62, 30)); d.ellipse((x + 20 * s, y - 56 * s, x + 90 * s, y - 16 * s), fill=(76, 150, 60))
    d.pieslice((x - 160 * s, y - 130 * s, x + 160 * s, y + 130 * s), 0, 180, fill=(248, 244, 232), outline=(50, 100, 170), width=int(8 * s)); d.rectangle((x - 60 * s, y + 118 * s, x + 60 * s, y + 140 * s), fill=(248, 244, 232))


im = Image.new("RGBA", (W, H * 4), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
for i, n in enumerate((1, 10, 20, 40)):
    o = i * H
    d.rectangle((0, o, W, o + H), fill=(0, 0, 0, 120)); d.rounded_rectangle((50, o + 330, W - 50, o + 1640), 60, fill=KR)
    d.text((W / 2, o + 430), "KERANJANG", font=F(74), fill=HI, anchor="mm"); mangkok(d, W / 2, o + 660, 1.15)
    d.text((W / 2, o + 890), "Mie Ayam", font=F(78), fill=HI, anchor="mm"); d.text((W / 2, o + 1110), f"x{n}", font=F(270), fill=ME, anchor="mm")
    d.text((W / 2, o + 1300), "Bayar di tempat", font=F(62, False), fill=AB, anchor="mm")
    d.rounded_rectangle((120, o + 1390, W - 120, o + 1560), 40, fill=ME); d.text((W / 2, o + 1475), "CHECKOUT", font=F(88), fill=KR, anchor="mm")
im.save(T / "keranjang.png")

# struk 0,16 x 1,65 m -> 640 x 6600
W, H = 640, 6600
im = Image.new("RGB", (W, H), (250, 249, 244)); d = ImageDraw.Draw(im); Y = 90
def baris(s, u=44, t=False, a="mm", dy=70, w=(30, 28, 32)):  # noqa: E302
    global Y; d.text((W / 2 if a == "mm" else 40 if a == "lm" else W - 40, Y), s, font=F(u, t), fill=w, anchor=a); Y += dy
def garis():  # noqa: E302
    global Y; [d.line((x, Y, x + 16, Y), fill=(60, 58, 62), width=5) for x in range(40, W - 40, 30)]; Y += 60
baris("MIE AYAM", 92, True, dy=95); baris("SILUMAN", 92, True, dy=100); baris("buka: malam", 40, dy=60); garis()
baris("Pelanggan: Deyan B.", 42, a="lm"); baris("Dipesan pakai: pantat", 42, a="lm"); garis()
for i in range(40): baris(f"{i + 1:02d}  Mie ayam", 50, i % 10 == 9, "lm", 0); baris("1", 50, False, "rm", 128)
garis(); baris("TOTAL", 80, True, dy=130); baris("40", 260, True, dy=230, w=(196, 34, 36)); baris("MANGKOK", 90, True, dy=140); garis()
baris("BAYAR DI TEMPAT", 62, True, dy=110); baris("BELUM DIBAYAR", 70, True, dy=100, w=(196, 34, 36)); print("struk terpakai", Y, "dari", H)
im.save(T / "struk.png")
