"""Tekstur PNS streamer: kartu identitas, layar live, papan nama. Semua instansi fiktif, tanpa lambang resmi."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

T = Path(__file__).resolve().parents[1] / "assets/pns_streamer/textures"
T.mkdir(parents=True, exist_ok=True)


def F(s):
    return ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", s)


def teks(d, xy, s, f, c, w=None):
    if w:
        xy = (xy[0] + (w - d.textlength(s, font=f)) / 2, xy[1])
    d.text(xy, s, font=f, fill=c)


# kartu identitas
im = Image.new("RGB", (640, 900), (246, 242, 230))
d = ImageDraw.Draw(im)
d.rectangle((0, 0, 640, 190), fill=(164, 40, 44))
teks(d, (0, 38), "KARTU PEGAWAI", F(62), (255, 246, 226), 640)
teks(d, (0, 116), "DINAS KONTEN", F(44), (255, 214, 120), 640)
d.rounded_rectangle((180, 230, 460, 580), 24, fill=(92, 150, 196))
d.ellipse((250, 300, 390, 460), fill=(190, 134, 96))
d.rectangle((246, 282, 394, 342), fill=(26, 24, 28))
d.pieslice((205, 450, 435, 720), 180, 360, fill=(186, 156, 104))
d.rectangle((180, 580, 460, 640), fill=(246, 242, 230))
teks(d, (0, 604), "JABATAN:", F(40), (90, 84, 80), 640)
teks(d, (0, 650), "STREAMER", F(88), (164, 40, 44), 640)
for i in range(44):
    x = 110 + i * 9.6
    d.rectangle((x, 785, x + (6 if i * 7 % 3 else 3), 855), fill=(30, 28, 30))
im.save(T / "kartu.png")

# layar live
im = Image.new("RGB", (540, 1140), (40, 26, 66))
d = ImageDraw.Draw(im)
for y in range(1140):
    d.line((0, y, 540, y), fill=(40 + y // 14, 26 + y // 40, 80 + y // 18))
d.ellipse((150, 330, 390, 620), fill=(190, 134, 96))
d.rectangle((146, 300, 394, 400), fill=(24, 22, 28))
d.pieslice((70, 590, 470, 1100), 180, 360, fill=(186, 156, 104))
for x in (215, 325):
    d.ellipse((x - 34, 440, x + 34, 508), outline=(20, 20, 24), width=8)
d.chord((215, 520, 325, 590), 0, 180, fill=(120, 24, 34))
d.rounded_rectangle((28, 56, 168, 118), 18, fill=(232, 40, 70))
teks(d, (28, 60), "LIVE", F(42), (255, 255, 255), 140)
d.rounded_rectangle((186, 56, 350, 118), 18, fill=(20, 16, 34))
teks(d, (186, 62), "21,6 rb", F(38), (255, 255, 255), 164)
CHAT = (("wkwkwkwk", (255, 210, 120)), ("pak, rapat jam 9", (150, 230, 255)), ("itu bos saya??", (255, 170, 200)), ("seragamnya rapi amat", (180, 255, 190)))
for i, (s, c) in enumerate(CHAT):
    d.rounded_rectangle((24, 780 + i * 82, 60 + d.textlength(s, font=F(36)), 846 + i * 82), 22, fill=(20, 16, 34))
    d.text((42, 786 + i * 82), s, font=F(36), fill=c)
im.save(T / "live.png")

# papan nama meja
im = Image.new("RGB", (1200, 280), (40, 28, 24))
d = ImageDraw.Draw(im)
d.rectangle((14, 14, 1186, 266), outline=(222, 178, 92), width=8)
teks(d, (0, 34), "PEGAWAI TELADAN", F(116), (244, 206, 120), 1200)
teks(d, (0, 172), "jam kerja: kalau lagi offline", F(56), (236, 226, 206), 1200)
im.save(T / "papan.png")
