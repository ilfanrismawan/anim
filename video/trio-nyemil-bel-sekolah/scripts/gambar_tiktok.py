"""Video HP dengan tampilan aplikasi video pendek (ikon kanan, nama akun, tab, bilah bawah), tanpa logo merek
-> assets/props/textures/video_tiktok.png (1080 x 7680, 4 video ditumpuk, urutan sama dengan video_hp.png)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
T = Path(__file__).resolve().parent.parent / "assets/props/textures"
W, H = 1080, 1920
im = Image.open(T / "video_hp.png").convert("RGB").resize((W, H * 4), Image.LANCZOS)
lap = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lap)
F = lambda u, tebal=True: ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf" if tebal else r"C:\Windows\Fonts\arial.ttf", u)  # noqa: E731
P = (255, 255, 255, 255)


def teks(x, y, s, u, a="mm", w=P, tebal=True): d.text((x, y), s, font=F(u, tebal), fill=w, anchor=a, stroke_width=3, stroke_fill=(0, 0, 0, 110))  # noqa: E704


DATA = [("@ayam.joget", "joget sambil nunggu bel", "2,1jt", "48rb"), ("@kucing.kaget", "pas liat harga seblak", "983rb", "12rb"), ("@mie.ayam.mistis", "jangan ditonton jam 12", "666rb", "13rb"), ("@bel.sekolah", "tetoreeet", "1,2jt", "77rb")]
for i, (akun, ket, suka, komen) in enumerate(DATA):
    o = i * H; X = 965
    d.rectangle((0, o + H - 150, W, o + H), fill=(8, 8, 10, 255))
    for x, s in ((108, "Beranda"), (324, "Teman"), (756, "Kotak"), (972, "Profil")): d.rounded_rectangle((x - 26, o + H - 122, x + 26, o + H - 76), 12, outline=P, width=7); teks(x, o + H - 40, s, 30)
    for dx, w in ((-14, (40, 230, 230, 255)), (14, (250, 40, 90, 255)), (0, P)): d.rounded_rectangle((540 - 62 + dx, o + H - 116, 540 + 62 + dx, o + H - 38), 22, fill=w)
    d.line((540, o + H - 98, 540, o + H - 56), fill=(0, 0, 0, 255), width=11); d.line((518, o + H - 77, 562, o + H - 77), fill=(0, 0, 0, 255), width=11)
    teks(385, o + 105, "Mengikuti", 46, w=(255, 255, 255, 170)); teks(700, o + 105, "Untuk Anda", 50); d.rounded_rectangle((640, o + 142, 760, o + 152), 5, fill=P)
    y = o + 780; d.ellipse((X - 68, y - 68, X + 68, y + 68), fill=(250, 200, 90, 255), outline=P, width=8); d.ellipse((X - 26, y + 44, X + 26, y + 96), fill=(250, 40, 90, 255)); teks(X, y + 69, "+", 46)
    y = o + 990; m = (250, 40, 90, 255); d.ellipse((X - 62, y - 50, X + 4, y + 16), fill=m); d.ellipse((X - 4, y - 50, X + 62, y + 16), fill=m); d.polygon([(X - 58, y), (X + 58, y), (X, y + 64)], fill=m); teks(X, y + 98, suka, 40)
    y = o + 1190; d.ellipse((X - 60, y - 50, X + 60, y + 46), fill=P); d.polygon([(X - 10, y + 36), (X + 44, y + 24), (X + 34, y + 72)], fill=P); [d.ellipse((X + k - 9, y - 11, X + k + 9, y + 7), fill=(60, 60, 60, 255)) for k in (-28, 0, 28)]; teks(X, y + 102, komen, 40)
    y = o + 1390; d.polygon([(X + 64, y - 4), (X + 4, y - 58), (X + 4, y - 26), (X - 60, y + 46), (X + 4, y + 20), (X + 4, y + 50)], fill=P); teks(X, y + 90, "Bagikan", 34)
    y = o + 1600; d.ellipse((X - 60, y - 60, X + 60, y + 60), fill=(20, 20, 24, 255), outline=(90, 90, 96, 255), width=14); d.ellipse((X - 22, y - 22, X + 22, y + 22), fill=(250, 200, 90, 255))
    teks(50, o + H - 330, akun, 54, "lm"); teks(50, o + H - 262, ket, 44, "lm", tebal=False); teks(50, o + H - 200, "suara asli - " + akun[1:], 38, "lm", tebal=False)
im.paste(lap, (0, 0), lap); im.save(T / "video_tiktok.png"); im.resize((270, 1920)).crop((0, 0, 270, 960)).save(T.parent.parent.parent / "qa/tiktok.png")
