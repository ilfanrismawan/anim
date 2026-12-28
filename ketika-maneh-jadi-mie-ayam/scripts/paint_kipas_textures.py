"""Feed 4 video untuk HP kipas (atlas tinggi). UI generik tanpa logo aplikasi; gambarnya dari render QA tokoh sendiri."""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

P = Path(__file__).resolve().parents[1]
T = P / "assets/kipas/textures"
T.mkdir(parents=True, exist_ok=True)
W, H = 540, 1080


def F(s):
    return ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", s)


def foto(f, cx=.5, cy=.5, z=1.):
    """Potong render 720x1280 ke rasio 1:2."""
    im = Image.open(P / "qa" / f).convert("RGB")
    h = im.height / z
    w = h * W / H
    if w > im.width:
        w, h = im.width, im.width * H / W
    x = min(max(cx * im.width - w / 2, 0), im.width - w)
    y = min(max(cy * im.height - h / 2, 0), im.height - h)
    return im.crop((int(x), int(y), int(x + w), int(y + h))).resize((W, H), Image.LANCZOS)


def ui(im, akun, baris, suka):
    d = ImageDraw.Draw(im, "RGBA")
    for y in range(330):
        d.line((0, H - y, W, H - y), fill=(0, 0, 0, int(170 * (1 - y / 330))))
    d.text((26, H - 232), akun, font=F(34), fill=(255, 255, 255))
    for i, s in enumerate(baris):
        d.text((26, H - 180 + 48 * i), s, font=F(38), fill=(255, 255, 255))
    d.rectangle((0, H - 10, W, H), fill=(255, 255, 255, 70))
    d.rectangle((0, H - 10, int(W * .4), H), fill=(255, 255, 255))
    x, y = W - 62, H - 520
    d.ellipse((x - 26, y - 22, x + 2, y + 6), fill=(255, 66, 96))
    d.ellipse((x - 2, y - 22, x + 26, y + 6), fill=(255, 66, 96))
    d.polygon([(x - 25, y - 4), (x + 25, y - 4), (x, y + 28)], fill=(255, 66, 96))
    d.text((x - d.textlength(suka, font=F(26)) / 2, y + 34), suka, font=F(26), fill=(255, 255, 255))
    y += 130
    d.rounded_rectangle((x - 28, y - 22, x + 28, y + 18), 18, fill=(255, 255, 255))
    d.polygon([(x - 14, y + 14), (x + 4, y + 14), (x - 16, y + 32)], fill=(255, 255, 255))
    for q in (-13, 0, 13):
        d.ellipse((x + q - 4, y - 6, x + q + 4, y + 2), fill=(60, 60, 70))
    return im


def kipas():
    im = Image.new("RGB", (W, H), (58, 150, 150))
    d = ImageDraw.Draw(im)
    for y in range(H):
        d.line((0, y, W, y), fill=(70 - y // 30, 170 - y // 14, 168 - y // 18))
    c = (W // 2, 430)
    d.rectangle((c[0] - 12, 600, c[0] + 12, 860), fill=(238, 228, 204))
    d.ellipse((c[0] - 200, c[1] - 200, c[0] + 200, c[1] + 200), fill=(30, 70, 76), outline=(238, 228, 204), width=14)
    for k in range(3):
        a = k * 2 * math.pi / 3
        pts = [(c[0] + r * math.cos(a + o), c[1] + r * math.sin(a + o)) for r, o in ((30, -.3), (120, -.55), (176, -.2), (180, .2), (120, .42), (30, .4))]
        d.polygon(pts, fill=(120, 214, 204))
    d.ellipse((c[0] - 44, c[1] - 44, c[0] + 44, c[1] + 44), fill=(238, 228, 204))
    return im


def lowongan():
    im = foto("pns_streamer/08_set_depan.png", .5, .40, 1.55)
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle((0, 0, W, 300), fill=(176, 36, 44, 255))
    for s, y, z, c in (("DIBUKA!", 26, 92, (255, 226, 96)), ("PENDAFTARAN PNS", 136, 52, (255, 255, 255)), ("formasi: STREAMER", 206, 48, (255, 226, 96))):
        d.text(((W - d.textlength(s, font=F(z))) / 2, y), s, font=F(z), fill=c)
    return im


KARTU = [ui(foto("mie_ayam_tokoh/05_panik.png", .5, .34, 1.7), "@kuah.gurih", ["POV: bangun tidur", "jadi mie ayam"], "1,1 jt"),
         ui(foto("sundel_baddie/06_face.png", .5, .5, 1.), "@sundel.slay", ["OOTD malam ini:", "putih lagi"], "666 rb"),
         ui(kipas(), "@sepupu.kipas", ["ASMR muter", "10 jam nonstop"], "3 rb"),
         ui(lowongan(), "@dinas.konten", ["syarat: KTP kering"], "21,6 rb")]
at = Image.new("RGB", (W, H * 4))
for i, k in enumerate(KARTU):
    at.paste(k, (0, H * i))
at.save(T / "feed.png")
