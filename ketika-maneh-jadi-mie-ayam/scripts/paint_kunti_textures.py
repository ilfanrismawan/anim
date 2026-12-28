"""Melukis makeup wajah & softlens Kunti Baddie. python scripts/paint_kunti_textures.py"""
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
from kunti_face import eye

OUT = Path(__file__).resolve().parents[1] / "assets/kunti_baddie/textures"
OUT.mkdir(parents=True, exist_ok=True)
N = 2048
W = .44
BASE = (228, 214, 216)
P = lambda x, z: ((x / W + .5) * N, (.5 - z / W) * N)
px = lambda m: m / W * N
img = Image.new("RGB", (N, N), BASE)


def lay(color, draw, blur=0., alpha=1., mirror=True):
    global img
    m = Image.new("L", (N, N), 0)
    d = ImageDraw.Draw(m)
    for s in ((1, -1) if mirror else (1,)):
        draw(d, s)
    if blur:
        m = m.filter(ImageFilter.GaussianBlur(px(blur)))
    img = Image.composite(Image.new("RGB", (N, N), color), img, m.point(lambda v: int(v * alpha)))


def ell(x, z, rx, rz):
    def f(d, s):
        a = P(s * x - rx, z + rz)
        b = P(s * x + rx, z - rz)
        d.ellipse([*a, *b], fill=255)
    return f


def poly(pts):
    return lambda d, s: d.polygon([P(s * x, z) for x, z in pts], fill=255)


S = [i / 40 for i in range(41)]
up = [(eye(s)[0], eye(s)[1]) for s in S]
lo = [(eye(s)[0], eye(s)[2]) for s in S]

# --- makeup ala IG/Douyin: glass skin, blush pink tinggi, contour lembut, highlighter
lay((196, 168, 168), poly([(.150, -.030), (.066, -.084), (.076, -.100), (.150, -.072)]), .014, .55)      # contour bawah tulang pipi
lay((196, 168, 168), poly([(.16, .06), (.105, .13), (.16, .17), (.20, .08)]), .016, .5)                 # pelipis
lay((196, 168, 168), poly([(.13, -.11), (.04, -.185), (.05, -.21), (.15, -.16)]), .012, .45)            # rahang
lay((196, 170, 172), poly([(.009, .040), (.014, .040), (.015, -.048), (.010, -.048)]), .004, .55)       # sisi batang hidung
lay((240, 138, 152), ell(.098, -.036, .042, .024), .020, .72)                                           # blush tinggi di apel pipi
lay((240, 138, 152), ell(0, -.030, .034, .010), .012, .28, False)                                       # blush tipis lintas hidung
lay((238, 140, 150), ell(0, -.062, .010, .008), .006, .45, False)                                       # ujung hidung merona
lay((255, 248, 248), poly([(.072, -.018), (.132, .002), (.134, -.010), (.078, -.030)]), .007, .75)      # highlighter tulang pipi
lay((255, 250, 250), ell(0, -.006, .0035, .032), .003, .7, False)                                       # batang hidung
lay((255, 252, 252), ell(0, -.060, .0055, .0045), .002, .85, False)                                     # titik ujung hidung (glass skin)
lay((255, 250, 250), ell(0, -.074, .006, .0025), .002, .5, False)                                       # cupid's bow
lay((255, 250, 250), ell(0, -.166, .010, .007), .005, .4, False)                                        # dagu
lay((240, 230, 232), poly(lo + [(x + .004, z - .020) for x, z in lo[::-1]]), .010, .35)                 # bawah mata cerah

# eyeshadow coklat-taupe hangat: lipatan lembut, kelopak shimmer, V luar gelap
lay((168, 118, 112), poly([(.016, -.006)] + [(x + .004 * i / 40, z + .020 + .006 * i / 40) for i, (x, z) in enumerate(up)] + [(.150, .036), (.120, .006)]), .011, .75)
lay((196, 150, 142), poly([(.020, -.008)] + [(x, z + .008) for x, z in up] + [(.112, .010)]), .005, .7)
lay((92, 58, 56), poly([(.070, .030), (.112, .040), (.150, .034), (.118, .006), (.096, .020)]), .007, .8)
lay((236, 214, 206), ell(.060, .036, .016, .0035), .004, .5)                                            # shimmer tengah kelopak
lay((118, 78, 74), poly([(x, z) for x, z in lo if x > .060] + [(x + .002, z - .006) for x, z in lo[::-1] if x > .060]), .003, .75)   # smudge bawah luar
lay((255, 246, 242), ell(.022, -.008, .0045, .0045), .0025, .8)                                          # inner corner

# liner hitam: makin tebal ke luar, wing tajam naik (fox-eye)
lay((8, 6, 10), poly([(.010, -.012)] + [(x, z + .0015 + .0040 * (i / 40) ** 1.5) for i, (x, z) in enumerate(up)] + [(.152, .030), (.113, .0045)] + up[::-1]), .0005)
lay((40, 26, 26), poly([(x, z) for x, z in lo if x > .050] + [(x, z - .0018) for x, z in lo[::-1] if x > .050]), .0006, .85)    # tightline bawah luar


def lowlash(d, s):                  # bulu mata bawah tipis di 2/3 luar
    for i in range(14):
        t = .35 + .62 * i / 13
        x, _, z = eye(t)
        L = .0040 + .0030 * t * (1.3 if i % 2 else .8)
        d.line([P(s * x, z - .0012), P(s * (x + .0012 + .0018 * t), z - .0012 - L)], fill=255, width=max(1, int(px(.0006))))


lay((20, 14, 16), lowlash, .0002, .9)
img.save(OUT / "kunti_face.png")

# softlens merah: 1.0 UV = 0.10 m
M = 1024
e = Image.new("RGB", (M, M), (232, 224, 228))
d = ImageDraw.Draw(e)
c = M / 2


def ring(r, col):
    d.ellipse([c - r, c - r, c + r, c + r], fill=col)


r = random.Random(9)
for i in range(40):
    a = r.random() * 6.28
    p = [(c + math.cos(a + r.uniform(-.06, .06)) * q, c + math.sin(a + r.uniform(-.06, .06)) * q) for q in range(480, 185, -40)]
    d.line(p, fill=(206, 150, 156), width=3)
ring(180, (20, 6, 10))
ring(166, (150, 18, 32))
for i in range(300):
    a = r.random() * 6.28
    q0, q1 = r.uniform(48, 80), r.uniform(110, 162)
    v = r.randint(0, 90)
    d.line([(c + math.cos(a) * q0, c + math.sin(a) * q0), (c + math.cos(a) * q1, c + math.sin(a) * q1)], fill=(200 + v // 2, 30 + v // 3, 40 + v // 3), width=4)
ring(58, (90, 6, 14))
ring(30, (4, 2, 3))
e.filter(ImageFilter.GaussianBlur(1.6)).save(OUT / "kunti_softlens.png")
print("ok")
