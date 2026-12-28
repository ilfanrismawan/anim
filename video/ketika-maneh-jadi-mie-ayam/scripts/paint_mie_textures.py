"""Melukis motif mangkok ayam jago (gambar sendiri) + wajah dasar, dan tekstur mata tokoh mie ayam.
Koordinat: meter. x = jarak keliling dari depan (+ = kiri tokoh), z = tinggi dari dasar mangkok."""
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

OUT = Path(__file__).resolve().parents[1] / "assets/mie_ayam_tokoh/textures"
OUT.mkdir(parents=True, exist_ok=True)
CIRC, HGT = 1.60, .32                  # lebar & tinggi yang dicakup UV (samakan dengan builder)
W, HH = 6400, 1280
K = W / CIRC
img = Image.new("RGB", (W, HH), (240, 235, 224))


def P(x, z):
    return ((x / CIRC + .5) * W, (1 - z / HGT) * HH)


def layer(color, fn, blur=0., alpha=1.):
    global img
    m = Image.new("L", (W, HH), 0)
    fn(ImageDraw.Draw(m))
    if blur:
        m = m.filter(ImageFilter.GaussianBlur(blur * K))
    img = Image.composite(Image.new("RGB", (W, HH), color), img, m.point(lambda v: int(v * alpha)))


def blob(d, x, z, rx, rz):
    a, b = P(x - rx, z + rz), P(x + rx, z - rz)
    d.ellipse([*a, *b], fill=255)


def stroke(d, pts, w0, w1):
    """Sapuan kuas: deret lingkaran dengan lebar berubah sepanjang kurva Bezier kuadrat."""
    (x0, z0), (x1, z1), (x2, z2) = pts
    for i in range(90):
        t = i / 89
        x = (1 - t) ** 2 * x0 + 2 * t * (1 - t) * x1 + t * t * x2
        z = (1 - t) ** 2 * z0 + 2 * t * (1 - t) * z1 + t * t * z2
        r = w0 + (w1 - w0) * t
        blob(d, x, z, r, r)


def many(*items):
    return lambda d: [stroke(d, *i) if len(i) == 3 else blob(d, *i) for i in items]


# garis bibir mangkok
for z, w, c in ((.300, .0035, (40, 92, 150)), (.291, .0012, (40, 92, 150)), (.030, .0022, (40, 92, 150))):
    layer(c, lambda d: d.rectangle([0, P(0, z + w)[1], W, P(0, z - w)[1]], fill=255), .0004, .9)


def rooster(cx, f, cz=.150):
    """f = 1 menghadap +x, -1 menghadap -x."""
    q = lambda pts: [(cx + f * x, cz + z) for x, z in pts]
    s = lambda pts, a, b: (q(pts), a, b)
    e = lambda x, z, rx, rz: (cx + f * x, cz + z, rx, rz)
    g = random.Random(3)
    # rumput
    layer((70, 128, 72), many(*[s([(u, -.078), (u + g.uniform(-.004, .004), -.066), (u + g.uniform(-.010, .010), -.066 + g.uniform(.004, .020))], .0016, .0005) for u in [(-.07 + .0055 * i) for i in range(28)]]), .0003)
    # ekor
    layer((24, 34, 40), many(s([(-.030, .006), (-.085, .085), (-.105, .012)], .0075, .0015), s([(-.028, .010), (-.070, .100), (-.088, .040)], .0075, .0015), s([(-.030, .000), (-.092, .060), (-.112, -.016)], .0070, .0012), s([(-.030, -.006), (-.076, .030), (-.098, -.036)], .0060, .0012)), .0003)
    layer((40, 104, 96), many(s([(-.034, .012), (-.076, .078), (-.094, .020)], .0022, .0004), s([(-.034, .002), (-.082, .054), (-.102, -.006)], .0022, .0004)), .0003)
    # kaki
    layer((222, 160, 50), many(*[s([(u, -.038), (u + .002, -.056), (u, -.074)], .0026, .0020) for u in (-.006, .014)], *[s([(u, -.074), (u + .006, -.076), (u + .013, -.078)], .0018, .0008) for u in (-.006, .014)], *[s([(u, -.074), (u - .004, -.076), (u - .009, -.078)], .0016, .0008) for u in (-.006, .014)]), .0002)
    # badan
    layer((178, 52, 34), many(e(.000, -.012, .040, .029), e(.018, .000, .030, .029)), .0006)
    layer((226, 128, 44), many(s([(.026, -.010), (.040, .030), (.050, .056)], .024, .0105), e(.050, .058, .0125, .0125)), .0006)
    layer((246, 190, 84), many(*[s([(.044 + i * .003, .050), (.030 + i * .006, .026), (.014 + i * .010, .004 - abs(i - 2) * .002)], .0020, .0007) for i in range(5)]), .0003)
    # sayap
    layer((36, 58, 66), many(s([(.016, .002), (-.012, .002), (-.036, -.018)], .0135, .0030)), .0004)
    layer((214, 150, 60), many(*[s([(.012 - i * .009, .006 - i * .002), (.002 - i * .009, -.002 - i * .002), (-.006 - i * .009, -.012 - i * .003)], .0016, .0006) for i in range(4)]), .0003)
    # jengger, pial, paruh, mata
    layer((206, 28, 34), many(*[e(.040 + i * .0068, .074 + .003 * math.sin(i * 1.3), .0052, .0078) for i in range(4)], e(.058, .042, .0050, .0090)), .0003)
    layer((236, 176, 48), many(s([(.060, .060), (.068, .060), (.075, .055)], .0042, .0006)), .0002)
    layer((16, 14, 16), many(e(.053, .061, .0024, .0024)), .0002)


def flower(cx, cz, r, c=(222, 92, 118)):
    layer((64, 120, 74), many(*[([(cx, cz - r * .4), (cx + s * r * 1.2, cz - r * 1.1), (cx + s * r * 2.1, cz - r * .5)], r * .34, r * .06) for s in (1, -1)]), .0004)
    layer(c, many(*[(cx + r * .62 * math.cos(a), cz + r * .62 * math.sin(a), r * .50, r * .50) for a in [math.tau * i / 6 for i in range(6)]]), .0008)
    layer((244, 170, 182), many(*[(cx + r * .34 * math.cos(a), cz + r * .34 * math.sin(a), r * .30, r * .30) for a in [math.tau * (i + .5) / 6 for i in range(6)]]), .0010)
    layer((246, 204, 92), many((cx, cz, r * .22, r * .22)), .0005)


for k in (1, -1):
    rooster(k * .385, -k)
    flower(k * .555, .175, .028)
    flower(k * .615, .110, .019, (206, 70, 96))
flower(.745, .185, .022)
flower(-.745, .185, .022)

# wajah dasar: pipi merona, kantong mata begadang
for k in (1, -1):
    layer((238, 140, 120), lambda d: blob(d, k * .118, .095, .026, .015), .010, .75)
    layer((150, 118, 142), many(([(k * .040, .135), (k * .070, .112), (k * .102, .135)], .0042, .0042)), .0040, .60)
    layer((132, 100, 124), many(([(k * .046, .128), (k * .070, .110), (k * .096, .128)], .0011, .0006)), .0006, .75)
img.save(OUT / "mangkok_ayam_jago.png")

# mata: sclera putih + iris cokelat tua besar. UV 1.0 = 0.12 m, pusat di tengah
N = 1024
e = Image.new("RGB", (N, N), (246, 243, 236))
d = ImageDraw.Draw(e)
c = N / 2
disk = lambda r, col: d.ellipse([c - r, c - r, c + r, c + r], fill=col)
disk(205, (30, 18, 14))
disk(190, (78, 42, 24))
r = random.Random(2)
for i in range(200):
    a = r.random() * math.tau
    v = r.randint(0, 46)
    d.line([(c + math.cos(a) * 105, c + math.sin(a) * 105), (c + math.cos(a) * r.uniform(140, 184), c + math.sin(a) * r.uniform(140, 184))], fill=(88 + v, 48 + v // 2, 26 + v // 4), width=5)
disk(112, (8, 5, 5))
e.filter(ImageFilter.GaussianBlur(1.8)).save(OUT / "mata_mie.png")
print("ok")
