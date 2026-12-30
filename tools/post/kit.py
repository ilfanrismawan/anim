"""Alat pascaproduksi bersama: sintesis SFX & BGM (numpy, tanpa sampel luar), subtitle, dan mix.

Dipakai oleh <proyek>/scripts/buat_audio_sub.py. Semua bunyi disintesis sendiri -> bebas lisensi.
Pakai: P = Proyek(folder, vo, durasi, nama); P.subtitle(...); M = Musik(durasi); P.suara(...); P.video(...)
"""
import copy
import csv
import json
import re
import shutil
import subprocess
import tempfile
import time
import sys
import wave
from pathlib import Path

import numpy as np

SR = 44100
RNG = np.random.default_rng(17)
TAU = 2 * np.pi


# ---------------------------------------------------------------- dasar
def T(d):
    return np.arange(int(d * SR)) / SR


def nada(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def noise(d):
    return RNG.standard_normal(int(d * SR))


def pita(x, lo, hi):
    """Band-pass FFT bertepi halus."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    g = 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4)
    return np.fft.irfft(X * g, len(x))


def N(x, p=.9):
    return x / max(1e-9, np.abs(x).max()) * p


def luruh(n, r, a=.002):
    t = np.arange(n) / SR
    return np.exp(-t * r) * np.minimum(1, t / a)


def sapu(f0, f1, d, k=1.0):
    t = T(d)
    return np.cumsum(f0 * (f1 / f0) ** ((t / d) ** k)) / SR * TAU


def taruh(dst, t0, x, g=1.0):
    i = int(round(t0 * SR))
    if i < 0:
        x, i = x[..., -i:], 0
    x = x[..., :max(0, dst.shape[-1] - i)]
    dst[..., i:i + x.shape[-1]] += x * g


def rangkai(d, *isi):
    x = np.zeros(int(d * SR))
    for t, s, g in isi:
        taruh(x, t, s, g)
    return N(x)


# ---------------------------------------------------------------- SFX
def desir(d=.4, f0=400, f1=2500, puncak=.5):
    n = int(d * SR)
    p = np.arange(n) / n
    x = noise(d)
    y = sum(pita(x, f / 1.5, f * 1.5) * np.exp(-((p - q) / .28) ** 2) for q, f in zip((0, .33, .67, 1), np.geomspace(f0, f1, 4)))
    e = np.where(p < puncak, (p / puncak) ** 2, ((1 - p) / (1 - puncak)) ** 1.5)
    return N(y * e)


def debam(f0=120, f1=42, d=.35, r=11):
    n = int(d * SR)
    return N(np.sin(sapu(f0, f1, d, .5)) * luruh(n, r, .003) + pita(noise(d), 60, 900) * luruh(n, 45) * .5)


def pop(f=800, d=.1):
    t = T(d)
    return N(np.sin(np.cumsum(f * (1 + .9 * np.exp(-t * 55))) / SR * TAU) * luruh(len(t), 42, .001))


def denting(m=84, d=1.0):
    t = T(d)
    f = nada(m)
    return N((np.sin(TAU * f * t) + .3 * np.sin(TAU * 2.76 * f * t) * np.exp(-t * 7) + .1 * np.sin(TAU * 5.4 * f * t) * np.exp(-t * 14)) * luruh(len(t), 4.5))


def kilau(ms=(88, 93, 97, 100), jeda=.055):
    return rangkai(1.1, *((i * jeda, denting(m, .9), .5) for i, m in enumerate(ms)))


def klik(f=2400, d=.03, r=180):
    t = T(d)
    return N((np.sin(TAU * f * t) + noise(d) * .5) * luruh(len(t), r, .0005))


def boing(f=190, d=.5):
    t = T(d)
    return N(np.sin(np.cumsum(f * (1 + .5 * np.sin(TAU * 17 * t) * np.exp(-t * 6))) / SR * TAU) * luruh(len(t), 6))


def kertas(d=.5, kali=7):
    x = pita(noise(d), 1800, 9000)
    p = np.arange(len(x)) / len(x)
    return N(x * np.abs(np.sin(np.pi * kali * p)) ** 2 * np.sin(np.pi * p) ** .7)


def coret(d=.75):
    """Pulpen menandatangani."""
    x = pita(noise(d), 2200, 6500)
    t = T(d)
    return N(x * (np.abs(np.sin(TAU * 4.3 * t)) ** .6) * (np.sin(np.pi * t / d) ** .4))


def retak(d=.5, n=26, r=3000):
    x = np.zeros(int(d * SR))
    for q in np.sort(RNG.uniform(0, d - .03, n)):
        taruh(x, q, klik(RNG.uniform(900, r), .02, 260), RNG.uniform(.2, 1))
    return N(x)


def jebol():
    return rangkai(.8, (0, debam(150, 45, .4), .9), (0, retak(.5, 45), .7), (.02, pita(noise(.4), 500, 5000) * luruh(int(.4 * SR), 12), .5))


def motor(d=1.6, gas=((0, 45), (.25, 120), (.6, 70), (.85, 135), (1.6, 55))):
    """Mesin skuter kecil: deret harmonik dengan putaran naik turun."""
    t = T(d)
    f = np.interp(t, *zip(*gas))
    ph = np.cumsum(f) / SR * TAU
    x = sum(np.sin(k * ph + .7 * k * k) / k ** .8 for k in range(1, 14)) * (1 + .35 * np.sin(ph / 2))
    return N(pita(np.tanh(x * .9) + pita(noise(d), 300, 2500) * .25, 70, 2600) * np.minimum(1, np.minimum(t / .04, (d - t) / .25)))


def klakson():
    t = T(.13)
    b = sum(np.sign(np.sin(TAU * f * t)) for f in (587, 740))
    b = pita(b, 400, 3500) * np.minimum(1, np.minimum(t / .006, (.13 - t) / .02))
    return rangkai(.36, (0, b, .8), (.18, b, .8))


def lendir(d=.8, n=9, f=240):
    x = np.zeros(int((d + .2) * SR))
    for i in range(n):
        g = RNG.uniform(.07, .16)
        s = np.sin(sapu(RNG.uniform(.7, 1.1) * f, RNG.uniform(1.6, 2.6) * f, g))
        taruh(x, i * d / n + RNG.uniform(0, .03), s * np.hanning(len(s)), RNG.uniform(.4, 1))
    return N(x)


def gelembung(d=1.2, n=16):
    return lendir(d, n, 520)


def uap(d=.9):
    t = T(d)
    return N(pita(noise(d), 2500, 11000) * np.minimum(1, t / .03) * np.exp(-t * 3.2))


def peluit(d=.9):
    """Ketel mendidih: nada naik bergetar."""
    t = T(d)
    f = np.interp(t, (0, d * .6, d), (900, 2100, 2350)) * (1 + .012 * np.sin(TAU * 22 * t))
    return N((np.sin(np.cumsum(f) / SR * TAU) + pita(noise(d), 1500, 6000) * .5) * np.minimum(1, t / .15) * np.minimum(1, (d - t) / .1))


def naik(d=.8, m0=55, m1=84):
    """Transformasi: tangga nada cepat naik."""
    k = 12
    return rangkai(d + .5, *((i * d / k, denting(int(m0 + (m1 - m0) * i / (k - 1)), .4), .5) for i in range(k)), (0, desir(d, 300, 3500, .85), .5))


def toa():
    """Mikrofon toa dinyalakan: klik + denging feedback pendek (bukan suara azan)."""
    t = T(.55)
    d = np.sin(TAU * 1280 * t + .6 * np.sin(TAU * 6 * t))
    return rangkai(.8, (0, klik(700, .05, 70), .9), (.09, pita(np.tanh(d * 2), 600, 3000) * np.sin(np.pi * t / .55) ** 1.5, .45))


def kibar(d=.9):
    t = T(d)
    return N(pita(noise(d), 120, 1500) * np.abs(np.sin(TAU * 4.5 * t)) ** 3 * np.minimum(1, (d - t) / .2))


def celup():
    s = np.sin(sapu(700, 180, .12))
    return rangkai(.7, (0, s * np.hanning(len(s)), .8), (.05, lendir(.4, 6, 420), .6), (0, pita(noise(.3), 800, 5000) * luruh(int(.3 * SR), 14), .35))


def angin(d=2.0, f=500, g=.35):
    t = T(d)
    x = noise(d)
    m = .5 + .5 * np.sin(TAU * g * t + 1)
    return N((pita(x, f * .4, f * 1.1) * (1 - m) + pita(x, f, f * 2.6) * m) * np.sin(np.pi * t / d) ** .6)


def kipas(d=2.0, f=13):
    t = T(d)
    return N(pita(noise(d), 90, 900) * (.55 + .45 * np.sin(TAU * f * t)) * np.minimum(1, np.minimum(t / .2, (d - t) / .3)))


def gulir():
    return rangkai(.3, (0, desir(.16, 900, 4200), .7), (.13, klik(3200, .015, 500), .6))


def ketik():
    return N(klik(3800, .02, 350))


def notif(m=(84, 91)):
    return rangkai(.8, (0, denting(m[0], .5), .8), (.09, denting(m[1], .7), .8))


def koin(n=6, d=.5):
    return rangkai(d + .6, *((i * d / n, denting(int(RNG.choice([95, 98, 100, 103])), .35), RNG.uniform(.4, .9)) for i in range(n)))


def gosok(n=5, jeda=.2):
    s = [pita(noise(.15), a, b) for a, b in ((1500, 6000), (1000, 4200))]
    return rangkai(n * jeda + .1, *((i * jeda, s[i % 2] * np.hanning(len(s[0])), 1) for i in range(n)))


def siram(d=1.3):
    t = T(d)
    return N(pita(noise(d), 250, 2800) * np.minimum(1, t / .12) * np.minimum(1, (d - t) / .3) * (1 + .4 * np.sin(np.cumsum(5 + 14 * t / d) / SR * TAU)))


def petir():
    d = 1.5
    t = T(d)
    return N(pita(noise(d), 35, 260) * np.exp(-t * 2.3) * (1 + .6 * np.sin(TAU * 5 * t)) + pita(noise(d), 1200, 8000) * np.exp(-t * 26) * .9)


def bersin():
    a = pita(noise(.28), 900, 4000)
    a *= np.linspace(0, 1, len(a)) ** 2
    b = pita(noise(.3), 700, 7000) * luruh(int(.3 * SR), 14)
    return rangkai(.75, (0, a, .35), (.33, b, 1), (.33, np.sin(sapu(420, 190, .2)) * luruh(int(.2 * SR), 14), .5))


def jantung():
    return rangkai(.55, (0, debam(72, 44, .2, 16), 1), (.2, debam(62, 40, .2, 18), .7))


def detak(tok=False):
    return N(klik(1450 if tok else 1900, .04, 150))


def alarm(n=3):
    s = np.sin(TAU * 1975 * T(.07))
    s = N(s * np.hanning(len(s)))
    return rangkai(n * .5, *((k * .5 + j * .1, s, .8) for k in range(n) for j in range(4)))


def getar(d=.35):
    t = T(d)
    return N(pita(np.sign(np.sin(TAU * 165 * t)), 100, 900) * np.minimum(1, np.minimum(t / .02, (d - t) / .04)))


def buka_pintu():
    s = np.sin(sapu(240, 420, .35)) * pita(noise(.35), 100, 2000)
    return rangkai(.6, (0, klik(1100, .05, 80), .7), (.07, s * np.hanning(len(s)), .5))


def pukul():
    """Gag tonjok: debam rendah buatan sendiri (bukan logo suara merek)."""
    return rangkai(1.1, (0, debam(95, 38, .7, 5), 1), (0, pita(noise(.1), 300, 2500) * luruh(int(.1 * SR), 40), .5), (.03, boing(110, .6), .18))


def kalah():
    return rangkai(1.3, *((i * .17, pita(np.sign(np.sin(TAU * nada(m) * T(.2))), 150, 2200) * luruh(int(.2 * SR), 9), .6) for i, m in enumerate((64, 61, 58, 52))))


def meong():
    d = .5
    t = T(d)
    p = t / d
    ph = np.cumsum(520 + 220 * np.sin(np.pi * p) - 120 * p) / SR * TAU
    x = sum(np.sin(k * ph) / k for k in range(1, 9))
    return N((pita(x, 900, 1700) + pita(x, 2200, 3000) * .4) * np.sin(np.pi * p) ** .8)


def dengkur(d=1.1):
    t = T(d)
    return N(pita(noise(d), 120, 700) * (.5 + .5 * np.sign(np.sin(TAU * 27 * t))) * np.sin(np.pi * t / d) ** 2)


def bisik_headset(d=1.2):
    """Suara samar dari headset: gumam tanpa kata, lewat pita telepon."""
    t = T(d)
    f = 210 * (1 + .1 * np.sin(TAU * 3.1 * t))
    x = sum(np.sin(k * np.cumsum(f) / SR * TAU) / k for k in range(1, 12)) * (np.abs(np.sin(TAU * 2.4 * t)) ** .7)
    return N(pita(x + noise(d) * .15, 600, 2400) * np.sin(np.pi * t / d) ** .5)


# ---------------------------------------------------------------- musik
class Musik:
    def __init__(s, dur):
        s.n = int((dur + .5) * SR)
        s.kering, s.basah = np.zeros((2, s.n)), np.zeros((2, s.n))
        s.dur = dur

    def bunyi(s, t, x, g, pan=0., basah=False):
        bus = s.basah if basah else s.kering
        i = int(t * SR)
        if i < 0 or i >= s.n:
            return
        x = x[:s.n - i]
        bus[0, i:i + len(x)] += x * g * np.sqrt(.5 * (1 - pan))
        bus[1, i:i + len(x)] += x * g * np.sqrt(.5 * (1 + pan))

    def petik(s, t, m, g=.1, d=.5, pan=0.):
        """Pizzicato."""
        u = T(d)
        x = sum(np.sin(TAU * nada(m) * k * u) * np.exp(-u * (5 + 3.2 * k)) / k for k in range(1, 7))
        s.bunyi(t, x * np.minimum(1, u / .002) * np.minimum(1, (d - u) / .03), g, pan, True)

    def marimba(s, t, m, g=.1, d=.7, pan=0.):
        u = T(d)
        f = nada(m)
        s.bunyi(t, (np.sin(TAU * f * u) * np.exp(-u * 6) + .35 * np.sin(TAU * 3.93 * f * u) * np.exp(-u * 18)) * np.minimum(1, u / .002) * np.minimum(1, (d - u) / .03), g, pan, True)

    def piano(s, t, m, g=.1, d=2.2, pan=0.):
        u = T(d)
        x = sum(a * np.sin(TAU * nada(m) * k * u) * np.exp(-u * r) for k, a, r in ((1, 1, 1.7), (2, .45, 3.2), (3, .18, 5), (5, .07, 9)))
        s.bunyi(t, x * np.minimum(1, u / .003) * np.minimum(1, (d - u) / .06), g, pan, True)

    def kotak(s, t, m, g=.08, d=.2, pan=0.):
        u = T(d)
        x = sum(np.sin(TAU * nada(m) * k * u) / k for k in (1, 3, 5, 7))
        s.bunyi(t, x * np.minimum(1, u / .004) * np.exp(-u * 7) * np.minimum(1, (d - u) / .02), g, pan, True)

    def bas(s, t, m, g=.16, d=.4):
        u = T(d)
        f = nada(m)
        s.bunyi(t, np.tanh(1.5 * (np.sin(TAU * f * u) + .35 * np.sin(TAU * 2 * f * u))) * np.minimum(1, u / .006) * np.exp(-u * 2.2) * np.minimum(1, (d - u) / .04), g)

    def lapis(s, a, b, ms, g=.05, masuk=.5, keluar=.5):
        """Pad."""
        d = b - a
        if d <= .1:
            return
        u = T(d)
        e = np.minimum(1, np.minimum(u / masuk, (d - u) / keluar)) * g / len(ms)
        i = int(a * SR)
        for ch, dt in ((0, .9975), (1, 1.0025)):
            x = sum(np.sin(TAU * nada(m) * dt * u) + .2 * np.sin(TAU * 2 * nada(m) * dt * u + 1) + .08 * np.sin(TAU * 3 * nada(m) * dt * u) for m in ms) * e
            x = x[:s.n - i]
            s.basah[ch, i:i + len(x)] += x

    def tendang(s, t, g=.22):
        s.bunyi(t, debam(130, 45, .28, 14), g)

    def rim(s, t, g=.06, pan=.1):
        s.bunyi(t, klik(1700, .05, 110), g, pan, True)

    def senar(s, t, g=.07):
        n = int(.18 * SR)
        s.bunyi(t, N(pita(noise(.18), 700, 7000) * luruh(n, 24) + np.sin(TAU * 190 * T(.18)) * luruh(n, 30) * .6), g, 0, True)

    def desis(s, t, g=.03, pan=-.2, r=70):
        s.bunyi(t, N(pita(noise(.09), 6500, 16000) * luruh(int(.09 * SR), r, .001)), g, pan)

    def hasil(s, gema=1.6, campur=.28):
        n2 = 1 << int(np.ceil(np.log2(s.n + int(gema * SR))))
        t = T(gema)
        out = np.zeros((2, s.n))
        for c in range(2):
            ir = pita(np.random.default_rng(40 + c).standard_normal(len(t)) * np.exp(-t * 6.9 / gema), 150, 5000)
            ir /= np.sqrt((ir ** 2).sum())
            out[c] = s.basah[c] * (1 - campur) + campur * np.fft.irfft(np.fft.rfft(s.basah[c], n2) * np.fft.rfft(ir, n2), n2)[:s.n] + s.kering[c]
        return out


# ---------------------------------------------------------------- subtitle
def kata_waktu(baris):
    """[('@t kata kata @t kata', akhir)] -> [[(a, b, kata), ...], ...]; kata tanpa @ dibagi menurut panjang huruf."""
    hasil = []
    for teks, akhir in baris:
        grup = [(float(a), b.split()) for a, b in re.findall(r"@([\d.]+)\s+([^@]+)", teks)]
        isi = []
        for i, (a, ks) in enumerate(grup):
            b = grup[i + 1][0] if i + 1 < len(grup) else akhir
            assert b > a, (teks, a, b)
            pjg = np.array([len(k.strip(".,!?\"'…")) + 1.5 for k in ks])
            c = a + np.concatenate([[0], np.cumsum(pjg) / pjg.sum()]) * (b - a)
            isi += [(float(c[j]), float(c[j + 1]), ks[j]) for j in range(len(ks))]
        hasil.append(isi)
    return hasil


def baca_srt(p):
    """.srt (per kata atau per frasa) -> [[a, z, teks]]."""
    b = Path(p).read_bytes()
    try:
        b = b.decode("utf-8-sig")
    except UnicodeDecodeError:
        b = b.decode("cp1252")
    isi = []
    for m in re.finditer(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)[^\n]*\n(.*?)(?=\n\s*\n|\Z)", b.replace("\r", "") + "\n", re.S):
        g = [int(x) for x in m.groups()[:8]]
        a, z = (g[i] * 3600 + g[i + 1] * 60 + g[i + 2] + g[i + 3] / 1000 for i in (0, 4))
        t = " ".join(re.sub(r"<[^>]+>|\{[^}]*\}|@", "", m[9]).split())
        if t and z > a:
            isi.append([a, z, t])
    return isi


def susun_baris(isi):
    """[[a, z, teks]] -> baris untuk Proyek.subtitle()."""
    isi, baris = sorted(isi), []
    for i, (a, z, t) in enumerate(isi):
        if i + 1 < len(isi):
            z = min(z, isi[i + 1][0])
        if z <= a:
            continue
        if baris and a - baris[-1][1] < .02:
            baris[-1] = [baris[-1][0] + f" @{a:.3f} {t}", z]
        else:
            baris.append([f"@{a:.3f} {t}", z])
    return baris


def potong(isi, maks=3, huruf=17):
    """Kelompok 1-3 kata, putus di tanda baca."""
    out, g = [], []
    for w in isi:
        if g and (len(g) >= maks or len(" ".join(x[2] for x in g)) + 1 + len(w[2]) > huruf):
            out.append(g)
            g = []
        g.append(w)
        if w[2].rstrip('"').endswith((",", ".", "!", "?", "…", ":")):
            out.append(g)
            g = []
    return out + ([g] if g else [])


def j_srt(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def j_ass(t):
    cs = int(round(t * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


ASS = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Kata,Arial Black,{kata},&H00FFFFFF,&H00FFFFFF,&H00141414,&H80000000,0,0,0,0,100,100,0,0,1,8,3,5,60,60,0,1
Style: Arab,Arial,{arab},&H00FFFFFF,&H00FFFFFF,&H00141414,&H80000000,-1,0,0,0,100,100,0,0,1,7,3,5,60,60,0,1
Style: Hook,Arial Black,{hook},&H00FFFFFF,&H00FFFFFF,&H00141414,&H80000000,0,0,0,0,100,100,0,0,1,9,4,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
KUNING = r"{\c&H33D6FF&}"
PUTIH = r"{\c&HFFFFFF&}"


# ---------------------------------------------------------------- template .ass
KOLOM = "Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding".split(", ")
TAG = re.compile(r"\\[1-4]?[a-zA-Z]+(?:\((?:[^()]|\([^()]*\))*\)|[^\\(]*)")


def baca_teks(f):
    b = Path(f).read_bytes()
    for k in ("utf-16",) if b[:2] in (b"\xff\xfe", b"\xfe\xff") else ("utf-8-sig", "cp1252"):
        try:
            return b.decode(k).replace("\r\n", "\n").replace("\r", "\n")
        except UnicodeDecodeError:
            pass
    raise ValueError(f"{Path(f).name} tidak terbaca sebagai teks.")


def angka(x, bawaan=0.):
    try:
        return float(x)
    except (TypeError, ValueError):
        return bawaan


def rapi(x):
    return f"{x:.2f}".rstrip("0").rstrip(".")


def baca_ass(f):
    """.ass/.ssa -> {"x", "y": kanvas, "info": baris [Script Info], "gaya": [dict], "acara": [dict], "lain": bagian lain apa adanya (mis. [Fonts])}."""
    out, bagian, kolom = {"info": [], "gaya": [], "acara": [], "lain": []}, "", {}
    for no, b in enumerate(baca_teks(f).split("\n")):
        q = b.strip()
        if re.fullmatch(r"\[[^\]]+\]", q):
            bagian = q[1:-1].lower()
            if bagian in ("fonts", "graphics"):
                out["lain"].append(q)
            continue
        if bagian in ("fonts", "graphics"):
            out["lain"].append(b)
            continue
        jenis, _, isi = q.partition(":")
        jenis, isi = jenis.strip().lower(), isi.strip()
        if bagian == "script info" and q and not q.startswith(";"):
            out["info"].append(q)
        elif jenis == "format":
            kolom[bagian] = [k.strip().lower() for k in isi.split(",")]
        elif jenis == "style" and "styles" in bagian:
            k = kolom.get(bagian, [k.lower() for k in KOLOM])
            d = dict(zip(k, (v.strip() for v in isi.split(",", len(k) - 1))))
            if "v4+" not in bagian:                              # .ssa lama: nomor posisi beda
                n = int(angka(d.get("alignment"), 2))
                d["alignment"] = str((n & 3) + (6 if n & 4 else 3 if n & 8 else 0))
                d["outlinecolour"] = d.get("tertiarycolour", d.get("backcolour", "&H0"))
            bawaan = dict(zip([x.lower() for x in KOLOM], "Default,Arial,48,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,2,2,2,10,10,10,1".split(",")))
            out["gaya"].append({**bawaan, **{a: v for a, v in d.items() if a in bawaan and v != ""}})
        elif jenis == "dialogue" and bagian == "events":
            k = kolom.get(bagian, "layer start end style name marginl marginr marginv effect text".split())
            d = dict(zip(k, isi.split(",", len(k) - 1)))
            try:
                a, z = (sum(float(x) * m for x, m in zip(d[w].strip().split(":"), (3600, 60, 1))) for w in ("start", "end"))
            except (KeyError, ValueError):
                continue
            if z > a and d.get("text", "").strip():
                out["acara"].append({**d, "no": no, "a": a, "z": z, "style": d.get("style", "").strip().lstrip("*")})
    kanvas = {k.strip().lower(): angka(v) for k, _, v in (q.partition(":") for q in out["info"])}
    x, y = kanvas.get("playresx", 0), kanvas.get("playresy", 0)      # aturan libass kalau tidak lengkap
    out["x"], out["y"] = x or (y * 4 / 3 if y else 384), y or (x * 3 / 4 if x else 288)
    if not out["gaya"]:
        raise ValueError(f"{Path(f).name} tidak berisi gaya ([V4+ Styles]).")
    return out


def polos(t):
    """Teks acara .ass tanpa kode gaya; gambar vektor (\\p1) dibuang."""
    if re.search(r"\\p[1-9]", t):
        return ""
    return " ".join(re.sub(r"\{[^}]*\}", "", t).replace("\\N", " ").replace("\\n", " ").replace("\\h", " ").split())


def gaya_acara(D, e):
    return next((g for g in D["gaya"] if g["name"].lstrip("*") == e["style"]), next((g for g in D["gaya"] if g["name"] == "Default"), D["gaya"][0]))


def titik_gaya(D, g, e=None):
    """Titik jangkar (x, y) menurut alignment + margin, di kanvas file itu."""
    e = e or {}
    kode = re.search(r"\\an([1-9])", e.get("text", ""))
    n = int(kode[1]) if kode else int(angka(g["alignment"], 2))
    kiri, kanan, tegak = (angka(e.get(k)) or angka(g[k]) for k in ("marginl", "marginr", "marginv"))
    return (kiri, (kiri + D["x"] - kanan) / 2, D["x"] - kanan)[(n - 1) % 3], (D["y"] - tegak, D["y"] / 2, tegak)[(n - 1) // 3]


def bgr(w):
    """Warna ASS (&HAABBGGRR atau desimal) -> 'BBGGRR'."""
    w = w.strip().rstrip("&")
    try:
        n = int(w[2:], 16) if w.upper().startswith("&H") else int(w)
    except ValueError:
        n = 0xFFFFFF
    return f"{n & 0xFFFFFF:06X}"


def gaya_dari_ass(f):
    """Ambil gaya subtitle dari .ass sebagai template -> (gaya, pengaturan TEKS). Yang diambil: gaya yang paling banyak
    dipakai, warna sorot kata, animasi masuk, huruf besar, dan posisinya. Isi teksnya tidak dipakai."""
    D = baca_ass(f)
    teks = [e for e in D["acara"] if polos(e["text"])]
    nama = [gaya_acara(D, e)["name"] for e in teks]
    g = next(q for q in D["gaya"] if q["name"] == max(nama, key=nama.count)) if nama else D["gaya"][0]
    teks = [e for e, n in zip(teks, nama) if n == g["name"]]
    kx, k = 1080 / D["x"], 1920 / D["y"]
    ukur = {"fontsize", "spacing", "outline", "shadow"}
    dasar = bgr(g["primarycolour"])
    sorot, warna, depan = None, [], []
    for e in teks:
        awal = re.match(r"(?:\{[^}]*\})*", e["text"])[0]
        depan.append(TAG.findall(re.sub(r"[{}]", "", awal)))
        warna += [bgr(w) for w in re.findall(r"\\1?c(&H[0-9A-Fa-f]+)", e["text"])]
    lain = [w for w in warna if w != dasar]
    if any(re.search(r"\\[kK][fo]?\d", e["text"]) for e in teks):    # karaoke: belum dinyanyikan = secondary, sudah = primary
        sorot, dasar = dasar, bgr(g["secondarycolour"])
    elif lain and len({len(set(re.findall(r"\\1?c(&H[0-9A-Fa-f]+)", e["text"]))) for e in teks} - {0, 1}):
        sorot = max(lain, key=lain.count)
    elif lain and len(lain) >= len(teks):                             # satu warna untuk seluruh teks
        dasar = max(lain, key=lain.count)

    def skala(t):
        return re.sub(r"(\\(?:fsp|[xy]?bord|[xy]?shad|blur))(-?[\d.]+)", lambda m: m[1] + rapi(float(m[2]) * k), t)
    buang_ = re.compile(r"\\(?:pos|move|org|i?clip|an?\d|1?c(?=&|$)|fs(?=\d)|[kK]|r|q|p\d|fn)")
    tetap = [t for t in dict.fromkeys(depan[0]) if all(t in q for q in depan)] if depan else []
    masuk = next((q for q in depan if any(t.startswith(("\\t(", "\\fad")) for t in q)), [])
    masuk = [t for t in masuk if t not in tetap or t.startswith(("\\t(", "\\fad"))]
    if masuk:                                                    # skala awal animasi ikut animasinya, bukan gaya tetap
        tetap = [t for t in tetap if not t.startswith(("\\t(", "\\fad", "\\fscx", "\\fscy"))]
        masuk = [t for t in depan[next(i for i, q in enumerate(depan) if any(x.startswith(("\\t(", "\\fad")) for x in q))] if t not in tetap]
    fs = next((float(m[1]) for t in tetap for m in [re.fullmatch(r"\\fs([\d.]+)", t)] if m), angka(g["fontsize"], 48))
    fn = next((t[3:].strip() for t in tetap if t.startswith("\\fn")), g["fontname"])
    pos = next((m for e in teks for m in [re.search(r"\\(?:pos|move)\(\s*(-?[\d.]+)\s*,\s*(-?[\d.]+)", e["text"])] if m), None)
    x, y = (float(pos[1]), float(pos[2])) if pos else titik_gaya(D, g, teks[0] if teks else None)
    an = next((m[1] for e in teks for m in [re.search(r"\\an([1-9])", e["text"])] if m), g["alignment"])
    st = {**{q: rapi(angka(v) * k) if q in ukur else v for q, v in g.items()}, "name": "Kata", "fontname": fn, "alignment": an, "primarycolour": g["primarycolour"][:4] + dasar if re.fullmatch(r"&H[0-9A-Fa-f]{8}&?", g["primarycolour"]) else "&H00" + dasar}
    huruf = "".join(polos(e["text"]) for e in teks)
    gaya = {"nama": Path(f).stem, "style": [st[q.lower()] for q in KOLOM], "dasar": dasar, "sorot": sorot, "kapital": sum(q.isupper() for q in huruf) > .8 * max(1, sum(q.isalpha() and q.upper() != q for q in huruf.lower())),
            "tetap": skala("".join(t for t in tetap if not buang_.match(t))), "masuk": skala("".join(t for t in masuk if not buang_.match(t)))}
    return gaya, {"subtitle_ukuran": round(fs * k), "subtitle_x": round(max(0, min(1080, x * kx))), "subtitle_y": round(max(0, min(1920, y * k)))}


def selaras(lama, baru):
    """Cocokkan kata baru ke slot kata lama: [(i0, i1, kata baru)]. Kata yang tidak berubah tetap di slotnya."""
    if len(lama) == len(baru):
        return [(i, i + 1, [w]) for i, w in enumerate(baru)]
    n, p, q = min(len(lama), len(baru)), 0, 0
    while p < n and lama[p].casefold() == baru[p].casefold():
        p += 1
    while q < n - p and lama[-1 - q].casefold() == baru[-1 - q].casefold():
        q += 1
    if p + q in (len(lama), len(baru)):                          # murni sisip / hapus: ikutkan satu kata tetangga
        p, q = (p - 1, q) if p else (p, q - 1)
    a, b = len(lama) - q, len(baru) - q
    return [(i, i + 1, [baru[i]]) for i in range(p)] + [(p, a, baru[p:b])] + [(a + i, a + i + 1, [baru[b + i]]) for i in range(q)]


def ganti_acara(t, baru):
    """Ganti kata-kata satu acara .ass; semua kode gaya dan ganti barisnya tetap di tempat."""
    P, slot, buka = re.split(r"(\{[^}]*\}|\\[Nnh]|\s+)", t), [], False
    for i, q in enumerate(P):
        if not q or q.startswith("{"):
            continue
        if q.isspace() or q in ("\\N", "\\n", "\\h"):
            buka = False
        elif buka:
            slot[-1].append(i)
        else:
            slot.append([i])
            buka = True
    lama = ["".join(P[i] for i in q) for q in slot]
    for a, z, kata in selaras(lama, baru):
        if lama[a:z] == kata:
            continue
        m = z - a                                                # dibagi rata ke slot, supaya sorot per kata tetap jalan
        for j in range(m):
            isi = kata[j:j + 1] if len(kata) <= m else kata[j * len(kata) // m:(j + 1) * len(kata) // m]
            for i in slot[a + j]:
                P[i] = ""
            P[slot[a + j][0]] = " ".join(isi)
            if not isi:                                          # slot kosong: satu spasi di sebelahnya ikut hilang
                dekat = [*range(slot[a + j][0] - 1, slot[a + j - 1][-1], -1), *range(slot[a + j][-1] + 1, slot[a + j + 1][0] if a + j + 1 < len(slot) else len(P))]
                i = next((i for i in dekat if P[i].isspace()), None)
                if i is not None:
                    P[i] = ""
    return "".join(P)


def geser_acara(D, e, dx, dy, k):
    """Geser dan besarkan satu acara .ass impor; dx, dy dalam piksel kanvas file itu."""
    t = e["text"]
    if k != 1:
        t = re.sub(r"(\\(?:fs|fsp|[xy]?bord|[xy]?shad))(-?\d[\d.]*)", lambda m: m[1] + rapi(float(m[2]) * k), t)
    if dx or dy:
        def pindah(m):
            n = [float(q) for q in m[2].split(",")]
            for i in range(0, 4 if m[1] == "move" else 2, 2):
                n[i], n[i + 1] = n[i] + dx, n[i + 1] + dy
            return f"\\{m[1]}({','.join(rapi(q) for q in n)})"
        ada = re.search(r"\\(?:pos|move)\(", t)
        t = re.sub(r"\\(pos|move|org)\(([-\d.,\s]+)\)", pindah, t)
        if not ada:
            x, y = titik_gaya(D, gaya_acara(D, e), e)
            t = rf"{{\pos({rapi(x + dx)},{rapi(y + dy)})}}" + t
    return t


# Ukuran & posisi teks (kanvas 1080x1920). Ditimpa oleh <proyek>/postproduction/pengaturan_teks.json
TEKS = {"subtitle_ukuran": 84, "subtitle_x": 500, "subtitle_y": 1290, "hook_ukuran": 72, "hook_x": 500, "hook_geser_y": 0,
        "arab_ukuran": 96, "arab_x": 500, "arab_geser_y": 0,
        "ass_ukuran": 100, "ass_geser_x": 0, "ass_geser_y": 0}      # ass_*: untuk file .ass yang dipakai utuh
# Tampilan teks dari aplikasi (<proyek>/postproduction/gaya_subtitle.json): gaya = template dari gaya_dari_ass(),
# ass = nama file .ass di postproduction/ yang dipakai utuh (teks + gaya), tampil = track teks terlihat
GAYA = {"gaya": None, "ass": None, "tampil": True}
# Perkiraan area yang tertutup tombol/caption aplikasi: (x0, y0, x1, y1)
AREA = {"TikTok": ((0, 0, 1080, 130), (940, 800, 1080, 1480), (0, 1500, 1080, 1920)), "Reels": ((0, 0, 1080, 220), (940, 1050, 1080, 1600), (0, 1500, 1080, 1920))}


# Tampilan gambar per klip dari aplikasi (<proyek>/postproduction/pengaturan_gambar.json): nama -> nilai terkecil (0 = asli, terbesar 100)
RUPA = {"eksposur": -100, "kecerahan": -100, "kontras": -100, "highlight": -100, "shadow": -100, "saturasi": -100, "suhu": -100, "tint": -100, "ketajaman": 0, "blur": 0, "vignette": 0}


def kurva_rupa(r):
    """Kurva warna merah, hijau, biru untuk pengaturan r: (titik masuk, tiga baris titik keluar), semuanya 0..1."""
    v = {k: r.get(k, 0) / 100 for k in RUPA}
    x = np.linspace(0, 1, 33)
    out = []
    for g in (1 + .22 * v["suhu"] + .06 * v["tint"], 1 - .16 * v["tint"], 1 - .22 * v["suhu"] + .06 * v["tint"]):
        y = np.clip(x * g * 2 ** v["eksposur"], 0, 1)
        y = y ** (2 ** -v["kecerahan"])                      # hitam dan putihnya tetap, yang di antaranya naik turun
        k = v["kontras"]
        y = y * (1 - k) + y ** 3 * (y * (6 * y - 15) + 10) * k if k > 0 else .5 + (y - .5) * (1 + .7 * k)
        y = y + .1 * v["shadow"] * y * (1 - y) ** 3 / .1055 + .1 * v["highlight"] * (1 - y) * y ** 3 / .1055
        out.append(np.maximum.accumulate(np.clip(y, 0, 1)))
    return x, out


def filter_rupa(r, skala=1.):
    """Pengaturan gambar -> rangkaian filter ffmpeg ("" = asli). skala: ukuran gambar dibanding 1080x1920, supaya blur di preview sama dengan ekspor."""
    r = {k: v for k, v in (r or {}).items() if v}
    L = []
    if r.get("blur"):
        L.append(f"gblur=sigma={max(.1, r['blur'] * .3 * skala):.3f}")
    if r.get("ketajaman"):
        n = 5 if skala > .75 else 3
        L.append(f"unsharp={n}:{n}:{r['ketajaman'] * .02:.3f}:{n}:{n}:0")
    if r.get("saturasi"):
        L.append(f"eq=saturation={1 + r['saturasi'] / 100:.3f}")
    if set(r) & {"eksposur", "kecerahan", "kontras", "highlight", "shadow", "suhu", "tint"}:
        x, K = kurva_rupa(r)
        titik = (" ".join(f"{a:.5f}/{b:.5f}" for a, b in zip(x, y)) for y in K)
        teliti = "scale=flags=bicubic+accurate_rnd+full_chroma_int"
        L.append(f"{teliti},format=gbrp,curves=interp=pchip:" + ":".join(f"{n}='{q}'" for n, q in zip("rgb", titik)) + f",{teliti},format=yuv420p")
    if r.get("vignette"):
        L.append(f"vignette=angle={r['vignette'] * .011:.4f}")
    return ",".join(L)


# Pengaturan suara dari aplikasi Editor Video. Ditimpa oleh <proyek>/postproduction/pengaturan_audio.json
AUDIO = {"musik": 100, "sfx": 100, "musik_file": "", "ubah": {}, "tambah": [], "bisu": [], "solo": []}


def hidup(a, jenis, lapis):
    """Satu bunyi terdengar? a["bisu"] / a["solo"] berisi nomor lapisan (project lama: nama jenisnya), a["mati"] = VO / musik yang dimatikan sendiri."""
    tanda, solo = {jenis, lapis}, a.get("solo", [])
    return jenis not in a.get("mati", ()) and not tanda & set(a.get("bisu", [])) and (not solo or bool(tanda & set(solo)))


def dikurangi(L, a, z):
    """Buang rentang a..z dari [(x, y)]."""
    return [q for x, y in L for q in ((x, min(y, a)), (max(x, z), y)) if q[1] - q[0] > 1e-4]


def potong_bunyi(x, r, d=None):
    """Bunyi x menurut isian r: "awal" dan "d" (ujung yang ditarik di timeline), "masuk" dan "keluar" (fade). d = panjang kalau "d" tidak ada."""
    n1, d = x.shape[1], r.get("d", d)
    i0 = min(n1, max(0, int(r.get("awal", 0) * SR)))
    i1 = n1 if d is None or i0 + d * SR >= n1 - .02 * SR else i0 + int(d * SR)
    if i0 or i1 < n1 or r.get("masuk") or r.get("keluar"):    # ujung yang dipotong diberi fade sangat pendek supaya tidak "klik"
        x = pudar(x[:, i0:i1].copy(), max(r.get("masuk", 0), .005 if i0 else 0), max(r.get("keluar", 0), .005 if i1 < n1 else 0))
    return x


def tanpa_ms(a):
    """Sidik pengaturan yang memengaruhi keras campuran lengkap; Mute, Solo, dan letak lapisan tidak."""
    b = {k: v for k, v in a.items() if k not in ("bisu", "solo", "mati", "lapis")}
    return json.dumps({**b, "tambah": [{k: v for k, v in r.items() if k != "lapis"} for r in a["tambah"]]}, sort_keys=True)


def pudar(x, masuk, keluar):
    """Fade in / fade out halus (detik), langsung di x. Kalau lebih panjang dari bunyinya, keduanya diperkecil."""
    n, masuk, keluar = x.shape[-1], max(0, masuk or 0) * SR, max(0, keluar or 0) * SR
    k = min(1, n / max(1, masuk + keluar))
    for m, awal in ((int(masuk * k), True), (int(keluar * k), False)):
        if m > 1:
            r = (np.sin(np.linspace(0, np.pi / 2, m)) ** 2).astype("f4")
            if awal:
                x[..., :m] *= r
            else:
                x[..., n - m:] *= r[::-1]
    return x


def muat(p):
    """Berkas audio apa pun -> stereo float32 44,1 kHz (jauh lebih teliti daripada hasil 16-bit, setengah memori float64)."""
    raw = subprocess.run(["ffmpeg", "-v", "quiet", "-i", str(p), "-vn", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True).stdout
    x = np.ascontiguousarray(np.frombuffer(raw[:len(raw) // 8 * 8], "<f4").reshape(-1, 2).T)
    if x.shape[1] < 100:
        raise ValueError(f"audio tidak terbaca: {p}")
    return x


def buang(f):
    """Hapus berkas sementara; Windows kadang masih menguncinya sesaat setelah ffmpeg dihentikan."""
    for _ in range(30):
        try:
            return Path(f).unlink(missing_ok=True)
        except PermissionError:
            time.sleep(.1)


def periksa(video):
    """(durasi pas kelipatan 1/60 dtk, ada suara?)"""
    q = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,duration", "-of", "json", str(video)], capture_output=True, text=True).stdout or "{}")
    v = [x for x in q.get("streams", []) if x["codec_type"] == "video"]
    if not v:
        raise ValueError(f"Video tidak terbaca: {Path(video).name}")
    return int(float(v[0].get("duration") or q["format"]["duration"]) * 60 + .01) / 60, any(x["codec_type"] == "audio" for x in q["streams"])


def ambil_suara(video, ada, dur, w):
    sumber = ["-i", str(video), "-vn"] if ada else ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"]
    subprocess.run(["ffmpeg", "-y", "-v", "error", *sumber, "-t", f"{dur:.5f}", "-ac", "2", "-ar", str(SR), str(w)], check=True)


def keras(x):
    """RMS terkuat 150 md di atas 200 Hz (pita yang keluar dari speaker HP)."""
    return float(np.sqrt(max(1e-9, rata(pita(x, 200, 20000) ** 2, 6615, 441).max())))


def rata(x, m, langkah):
    """np.convolve(x, kotak m, "same")[::langkah] lewat jumlah kumulatif: hasil sama, ribuan kali lebih sedikit hitungan."""
    if len(x) < m:
        return np.convolve(x, np.ones(m) / m, "same")[::langkah]
    c = np.concatenate([[0.], np.cumsum(x, dtype=float)])
    i = np.arange(0, len(x), langkah) + (m - 1) // 2 + 1
    return (c[np.minimum(i, len(x))] - c[np.maximum(i - m, 0)]) / m


def tulis_utuh(f, isi, coba=40):
    """Ganti isi berkas sekaligus: kalau listrik mati atau disk penuh, isi lamanya tetap utuh."""
    f = Path(f)
    tmp = f.with_name(f.name + ".tmp")
    tmp.write_bytes(isi.encode("utf-8") if isinstance(isi, str) else isi)
    for i in range(coba):
        try:
            return tmp.replace(f)
        except PermissionError:                                # Windows: masih dibuka pembaca lain sesaat
            if i == coba - 1:
                raise
            time.sleep(.025)


def pasang_hasil(tmp, keluar):
    """Jadikan tmp sebagai keluar -> path hasilnya. Kalau yang lama sedang dibuka program lain (pemutar video), disimpan sebagai "nama (2).mp4"."""
    for _ in range(12):
        try:
            tmp.replace(keluar)
            return keluar
        except PermissionError:
            time.sleep(.25)
    n = 2
    while (g := keluar.with_name(f"{keluar.stem} ({n}){keluar.suffix}")).exists():
        n += 1
    tmp.replace(g)
    return g


KERJA = "postproduction/capcut_handoff"                      # folder mix/subtitle/SFX; project dari masuk_editor.py memakai postproduction/editor


class Proyek:
    tulis = staticmethod(tulis_utuh)                         # aplikasi menggantinya dengan versi yang mencoba lagi kalau gagal
    simpanan = {}

    @classmethod
    def buka(cls, akar):
        """Untuk aplikasi: proyek yang sudah pernah dijalankan skripnya."""
        d = json.loads((Path(akar) / "postproduction/proyek.json").read_text(encoding="utf-8"))
        s = cls(akar, d["vo"], d["dur"], d["nama"], d.get("kerja", KERJA))
        if d.get("shot") and not s.tambahan:                 # project dari masuk_editor.py: potongan.json terhapus -> susunan shot asli
            s.tambahan = [dict(q) for q in d["shot"]]
            s.klip = s.klip_awal
        s.teks, s.masuk, s.keluar = d["teks"], s.akar / d["masuk"], s.akar / d["keluar"]
        return s

    @classmethod
    def impor(cls, video, akar):
        """Proyek baru dari video apa pun (untuk aplikasi): suara aslinya jadi VO, belum ada subtitle/SFX/musik."""
        video, akar = Path(video).resolve(), Path(akar)
        dur, ada = periksa(video)
        if cls.kosong(akar):                                 # project kosong yang sudah dibuka: diisi di tempat
            return cls._isi_impor(video, akar, dur, ada)
        akar.mkdir(parents=True)                             # gagal kalau foldernya sudah ada: tidak pernah menimpa project lain
        try:
            return cls._isi_impor(video, akar, dur, ada)
        except BaseException:                                # jangan tinggalkan folder setengah jadi
            shutil.rmtree(akar, ignore_errors=True)
            raise

    @staticmethod
    def kosong(akar):
        """Project yang belum punya video?"""
        try:
            return bool(json.loads((Path(akar) / "postproduction/proyek.json").read_text(encoding="utf-8")).get("kosong"))
        except (OSError, ValueError):
            return False

    @staticmethod
    def buat_kosong(akar):
        d = Path(akar) / "postproduction"
        d.mkdir(parents=True)
        tulis_utuh(d / "proyek.json", json.dumps({"nama": "impor", "kosong": True}))
        return Path(akar)

    @classmethod
    def _isi_impor(cls, video, akar, dur, ada):
        (akar / "postproduction").mkdir(exist_ok=True)
        ambil_suara(video, ada, dur, akar / "suara_asli.wav")
        s = cls(akar, "suara_asli.wav", dur, "impor")
        with open(s.ho / "sfx/sfx_cues.csv", "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(["no", "mulai_dtk", "kata_vo", "nama", "file", "dB_terhadap_vo", "gain"])
        (s.ho / "sfx/stem.json").write_text(json.dumps({"senyap": [], "bgm_db": -15}), encoding="utf-8")
        d = {"nama": "impor", "vo": "suara_asli.wav", "dur": dur, "masuk": str(video), "keluar": f"{akar.name}_FINAL.mp4", "teks": {"baris": [], "kartu": [], "hook": [], "y": None}}
        tulis_utuh(akar / "postproduction/proyek.json", json.dumps(d, ensure_ascii=False, indent=1))      # paling akhir: sebelum ini project masih kosong
        return akar

    def __init__(s, akar, vo, dur, nama, kerja=KERJA):
        s.akar, s.vo, s.dur, s.nama = Path(akar), Path(akar) / vo, dur, nama
        s.ho = s.akar / kerja
        (s.ho / "sfx").mkdir(parents=True, exist_ok=True)
        s.mix = s.ho / f"mix_final_{nama}.m4a"
        s.atur = s.akar / "postproduction/pengaturan_teks.json"
        if not s.atur.exists():
            s.atur.write_text(json.dumps(TEKS, indent=2) + "\n", encoding="utf-8")
        isi = json.loads(s.atur.read_text(encoding="utf-8-sig"))
        lain = set(isi) - set(TEKS) - {"khusus"}
        assert not lain, f"nama pengaturan tidak dikenal: {lain}"
        s.t = {**TEKS, **isi}
        s.f_gaya = s.akar / "postproduction/gaya_subtitle.json"
        s.G = {**GAYA, **(json.loads(s.f_gaya.read_text(encoding="utf-8")) if s.f_gaya.exists() else {})}
        s.frasa, s.frasa_asal = [], []                       # [(a, b, teks)] di waktu hasil untuk track teks di aplikasi, dan letaknya di data asal
        # Potongan klip dari aplikasi. Semua waktu (VO, SFX, subtitle) disimpan dalam "waktu sumber":
        # video utama di 0..dur, lalu tiap video tambahan disambung sesudahnya. klip = potongan [a, z) yang dipakai, berurutan.
        s.masuk, s.tambahan, s.klip = None, [], [[0., float(dur)]]
        s.f_potong = s.akar / "postproduction/potongan.json"
        if s.f_potong.exists():
            d = json.loads(s.f_potong.read_text(encoding="utf-8"))
            if abs(d["dur"] - s.dur) < .02:                  # video utama berganti panjang -> potongan lama tidak berlaku
                s.tambahan, s.klip = d["tambahan"], d["klip"]
        # Tampilan gambar: [{"a", "z" (waktu sumber), nama di RUPA: nilai}], tidak bertumpuk. Daftarnya selalu diganti, tidak diubah di tempat.
        s.rupa, s.f_rupa = [], s.akar / "postproduction/pengaturan_gambar.json"
        if s.f_rupa.exists():
            d = json.loads(s.f_rupa.read_text(encoding="utf-8"))
            if abs(d["dur"] - s.dur) < .02:
                s.rupa = d["klip"]

    # ------------------------------------------------------------ klip
    @property
    def total(s):
        """Durasi hasil setelah dipotong."""
        return sum(z - a for a, z in s.klip)

    @property
    def dur_v(s):
        return s.dur + sum(q["dur"] for q in s.tambahan)

    @property
    def dur_vo(s):
        """Panjang waktu sumber yang dipegang file VO: video utama + shot sesudahnya yang tidak punya suara sendiri."""
        d = s.dur
        for q in s.tambahan:
            if q.get("suara"):
                break
            d += q["dur"]
        return d

    @property
    def klip_awal(s):
        """Susunan sebelum dipotong: video utama, atau semua shot berurutan."""
        batas = [0., s.dur]
        for q in s.tambahan:
            if q.get("suara"):
                break
            batas.append(batas[-1] + q["dur"])
        return [[a, z] for a, z in zip(batas, batas[1:])]

    def suara_sumber(s):
        """Suara asli (VO, lalu suara tiap video tambahan) dalam waktu sumber."""
        return [s.isi(s.vo, int(round(s.dur_vo * SR))), *(s.isi(s.akar / q["suara"], int(round(q["dur"] * SR))) for q in s.tambahan if q.get("suara"))]

    def sumber(s):
        """[(file, awal dalam waktu sumber, durasi)]. Diingat: aplikasi memanggilnya ribuan kali tiap garis waktu dilukis."""
        L = s.tambahan
        k = s.__dict__.get("_sumber")
        if k and k[0] is L and k[1] == (s.masuk, s.dur, len(L)):
            return k[2]
        out, v = [(s.masuk, 0., s.dur)], s.dur
        for q in L:
            out.append((Path(q["file"]), v, q["dur"]))
            v += q["dur"]
        s._sumber = L, (s.masuk, s.dur, len(L)), out
        return out

    def nomor(s, v):
        return max(i for i, (_, a, _) in enumerate(s.sumber()) if a <= v + 1e-6)

    def rupa_klip(s, a, z):
        """Pengaturan gambar klip [a, z), dicari menurut waktu sumbernya: yang paling banyak menutupinya. Yang nilainya 0 tidak ikut."""
        q = max(s.rupa, key=lambda q: min(z, q["z"]) - max(a, q["a"]), default=None)
        return {k: q[k] for k in RUPA if q.get(k)} if q and min(z, q["z"]) - max(a, q["a"]) > 1e-4 else {}

    def atur_rupa(s, ubah):
        """Simpan pengaturan gambar untuk beberapa klip: [((a, z), {nama: nilai})]. Dikerjakan sekaligus; klip lain tetap."""
        # klip yang ada dicatat penuh lebih dulu, termasuk yang asli: tepi klip bisa sudah bergeser sejak pengaturannya disimpan
        baru = {tuple(k): s.rupa_klip(*k) for k in s.klip}
        baru.update({tuple(k): {n: v for n, v in r.items() if v} for k, r in ubah})
        sisa = []
        for q in s.rupa:                                     # bagian yang sedang tidak dipakai (klip terhapus) tetap diingat
            L = [(q["a"], q["z"])]
            for a, z in baru:
                L = [k for x, y in L for k in ((x, min(y, a)), (max(x, z), y)) if k[1] - k[0] > 1e-4]
            sisa += [{**q, "a": x, "z": y} for x, y in L]
        s.rupa = sorted(sisa + [{"a": a, "z": z, **r} for (a, z), r in baru.items()], key=lambda q: q["a"])
        s.simpan_rupa()

    def simpan_rupa(s):
        s.tulis(s.f_rupa, json.dumps({"dur": s.dur, "klip": s.rupa}, ensure_ascii=False, indent=1))

    def lari(s, suara=False, rupa=False):
        """Klip yang bersambung digabung: [(a, z, mulai di hasil)]. suara=True: shot yang berbagi satu VO juga disatukan (untuk suara dan teks).
        rupa=True: yang pengaturan gambarnya berbeda tetap dipisah."""
        out, T0, r0 = [], 0., None
        for a, z in s.klip:
            r = s.rupa_klip(a, z) if rupa else None
            if out and r == r0 and abs(out[-1][1] - a) < 1e-4 and (s.nomor(out[-1][0]) == s.nomor(a) or suara and z <= s.dur_vo + 1e-4):
                out[-1][1] = z
            else:
                out.append([a, z, T0])
            r0 = r
            T0 += z - a
        return out

    @property
    def utuh(s):
        L = s.lari()
        return len(L) == 1 and L[0][0] < 1e-4 and abs(L[0][1] - s.dur) < .02

    def simpan_gaya(s, **ubah):
        s.G = {**s.G, **ubah}
        s.tulis(s.f_gaya, json.dumps(s.G, ensure_ascii=False, indent=1))

    def simpan_potong(s):
        s.tulis(s.f_potong, json.dumps({"dur": s.dur, "tambahan": s.tambahan, "klip": s.klip}, ensure_ascii=False, indent=1))

    def ke_v(s, t):
        """Detik di hasil -> waktu sumber."""
        for a, z, T0 in s.lari():
            if t < T0 + z - a - 1e-6:
                return a + max(0., t - T0)
        return z - 1 / 60

    def ke_T(s, v):
        """Waktu sumber -> detik di hasil; None kalau bagian itu sudah dipotong."""
        return next((T0 + max(0., v - a) for a, z, T0 in s.lari() if a - 1e-6 <= v < z), None)

    def petakan(s, L):
        """[(a, b, ...)] waktu sumber -> waktu hasil; yang terpotong dibuang, yang kena batas dipendekkan."""
        out = []
        for a, z, T0 in s.lari(suara=True):
            for q in L:
                x, y = max(a, q[0]), min(z, q[1])
                if y - x > .04 or (y > x and y - x >= q[1] - q[0] - 1e-6):
                    out.append((T0 + x - a, T0 + y - a, *q[2:]))
        return sorted(out, key=lambda q: q[0])

    def iris(s, x):
        """Susun track audio waktu sumber menjadi track hasil, dengan tepi 6 md di sambungan."""
        n, L = int(round(s.total * SR)), s.lari(suara=True)
        if len(L) == 1 and L[0][0] < 1e-4 and L[0][1] >= s.dur_v - 1e-3 and x.shape[-1] >= n:
            return x[..., :n]                                  # belum dipotong: tidak perlu disalin
        out = np.zeros((*x.shape[:-1], n), x.dtype)
        f = int(.006 * SR)
        for a, z, T0 in L:
            i, j = int(round(T0 * SR)), int(round(a * SR))
            q = x[..., j:j + min(out.shape[-1], int(round((T0 + z - a) * SR))) - i].copy()
            if a > 1e-4:
                q[..., :f] *= np.linspace(0, 1, min(f, q.shape[-1]))
            if z < s.dur_v - 1e-3:
                q[..., -f:] *= np.linspace(1, 0, min(f, q.shape[-1]))
            out[..., i:i + q.shape[-1]] += q
        return out

    def bingkai(s, t0, fps, w, h, pix="rgb24", proksi=None, t1=None, teks=True):
        """Hasilkan gambar mentah dari detik t0, klip demi klip (satu ffmpeg per klip, klip berikutnya disiapkan lebih dulu)."""
        besar, src = int(w * h * (3 if pix == "rgb24" else 1.5)), s.sumber()
        t1, tugas, jalan = s.total if t1 is None else t1, [], []

        def rupa(a, z):
            q = filter_rupa(s.rupa_klip(a, z), .5 if proksi else 1.)      # preview: berkas 540x960
            return q and q + ","                             # sebelum teks: subtitle tidak ikut berubah warna
        # preview didahulukan dari render latar (Blender) yang memenuhi prosesor; ekspor tetap prioritas biasa
        dulu = getattr(subprocess, "CREATE_NO_WINDOW", 0) | (getattr(subprocess, "ABOVE_NORMAL_PRIORITY_CLASS", 0) if proksi else 0)
        for a, z, T0 in s.lari(rupa=True):
            x, y = max(T0, t0), min(T0 + z - a, t1)
            f0, f1 = round((x - t0) * fps), round((y - t0) * fps)
            if f1 > f0:
                i = s.nomor(a)
                tugas.append((proksi[i] if proksi else src[i][0], a + x - T0 - src[i][1], t0 + f0 / fps, f1 - f0, rupa(a, z)))

        def buka(q):
            f, lokal, T, n, gb = q
            vf = f"scale=1080:1920:force_original_aspect_ratio=decrease:flags=lanczos,pad=1080:1920:-1:-1," if not proksi else ""
            vf += f"setsar=1,{gb}fps={fps}:start_time=0,setpts=PTS+{T:.5f}/TB" + (f",ass={s.ass.name}" if teks else "") + (f",scale={w}:{h}" if proksi or (w, h) != (1080, 1920) else "")
            return subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{max(0, lokal):.5f}", "-i", str(Path(f).resolve()), "-an", "-vf", vf, "-fps_mode", "passthrough", "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", pix, "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, cwd=s.ho, bufsize=besar, creationflags=dulu)
        def terakhir(q):
            """Gambar terakhir berkas q, dengan teks di detik q[2]; None kalau memang tidak terbaca."""
            vf = f"scale=1080:1920:force_original_aspect_ratio=decrease:flags=lanczos,pad=1080:1920:-1:-1," if not proksi else ""
            vf += f"setsar=1,{q[4]}setpts={q[2]:.5f}/TB" + (f",ass={s.ass.name}" if teks else "") + (f",scale={w}:{h}" if proksi or (w, h) != (1080, 1920) else "")
            b = subprocess.run(["ffmpeg", "-v", "error", "-sseof", "-0.3", "-i", str(Path(q[0]).resolve()), "-an", "-vf", vf, "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", pix, "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, cwd=s.ho).stdout
            return b[-besar:] if len(b) >= besar and len(b) % besar == 0 else None
        try:
            akhir = None
            for i, q in enumerate(tugas):
                while len(jalan) < min(i + 2, len(tugas)):
                    jalan.append(buka(tugas[len(jalan)]))
                for _ in range(q[3]):
                    b = jalan[i].stdout.read(besar)
                    akhir = b if len(b) == besar else akhir      # sumber habis sedikit lebih awal: tahan gambar terakhir
                    if akhir is None:                            # mulai tepat sesudah gambar terakhir (gambar lebih pendek dari suara)
                        akhir = terakhir(q)
                    if akhir is None:
                        raise RuntimeError(f"Video tidak terbaca: {q[0]}")
                    yield akhir
                jalan[i].stdout.close()
                jalan[i].wait()
        finally:
            for q in jalan:
                if q.poll() is None:
                    q.kill()

    def khusus(s, jenis, a, b, no=()):
        """Ukuran/posisi khusus satu teks (kunci u, x, y), dicari menurut detik sumbernya; untuk file .ass menurut nomor barisnya.
        s.t["khusus"] = [{"jenis", "a", "b", "no", "u"/"x"/"y"}], diisi aplikasi saat "Terapkan ke semua" dimatikan."""
        out, m = {}, (a + b) / 2
        for q in s.t.get("khusus", ()):
            if q["jenis"] == jenis and (set(no) & set(q["no"]) if no else q["a"] - .002 <= m <= q["b"] + .002):
                out.update({k: q[k] for k in "uxy" if k in q})
        return out

    def rentang(s, asal):
        """(jenis, a, b, nomor baris .ass) sebuah teks di waktu sumber, dari isian s.frasa_asal."""
        jenis, *n = asal
        if jenis == "ass":
            L = [e for e in baca_ass(s.akar / "postproduction" / s.G["ass"])["acara"] if e["no"] in n]
            return jenis, min(e["a"] for e in L), max(e["z"] for e in L), n
        if jenis == "kata":
            W = kata_waktu([s.teks["baris"][n[0]]])[0]
            return jenis, W[n[1]][0], W[n[2] - 1][1], []
        return jenis, *s.teks[jenis][n[0]][:2], []

    def subtitle(s, baris, kartu=(), hook=(), y=None, tulis=True):
        """baris: subtitle kata; kartu: (a, b, arab, baca[, y]); hook: (a, b, 'TEKS *KUNING*', y).
        tulis=False: hanya hitung dan periksa (aplikasi: file bisa sedang dibaca ffmpeg)."""
        s.teks = {"baris": baris, "kartu": kartu, "hook": hook, "y": y}
        s.ass = s.ho / f"subtitle_{s.nama}.ass"
        if s.G["ass"]:
            return s._subtitle_impor(s.akar / "postproduction" / s.G["ass"], tulis)
        ev, kata, frasa, u = [], [], [], s.t
        G = s.G["gaya"] or {"dasar": "FFFFFF", "sorot": "33D6FF", "kapital": True, "tetap": "", "masuk": r"\fscx88\fscy88\t(0,90,\fscx100\fscy100)"}
        SOROT, DASAR = (rf"{{\c&H{w}&}}" if G["sorot"] else "" for w in (G["sorot"], G["dasar"]))
        besar = str.upper if G["kapital"] else str
        y = u["subtitle_y"] if y is None else y
        for nb, isi in enumerate(kata_waktu(baris)):
            n0 = 0
            for g in potong(isi):
                frasa.append((g[0][0], g[-1][1], " ".join(w[2] for w in g), ("kata", nb, n0, n0 + len(g))))
                n0 += len(g)
                o = s.khusus("kata", g[0][0], g[-1][1])
                letak = rf"\pos({o.get('x', u['subtitle_x'])},{o.get('y', y)})" + (rf"\fs{o['u']}" if "u" in o else "")
                for i, w in enumerate(g):
                    kata.append(w)
                    teks = " ".join((SOROT + besar(x[2]) + DASAR) if i == k else besar(x[2]) for k, x in enumerate(g))
                    muncul = G["tetap"] + (G["masuk"] if i == 0 else "")
                    ev.append((w[0], w[1], "Kata", f"{{{letak}{muncul}}}" + teks))
        for nk, (a, b, arab, baca, *yk) in enumerate(kartu):
            o = s.khusus("kartu", a, b)
            yk = (yk[0] if yk else y) + o.get("y", u["arab_geser_y"])
            k, xk = o.get("u", u["arab_ukuran"]) / 110, o.get("x", u["arab_x"])
            ev.append((a, b, "Arab", rf"{{\pos({xk},{yk - 70 * k:.0f})" + (rf"\fs{o['u']}" if "u" in o else "") + r"\fad(100,80)}" + arab))
            ev.append((a, b, "Kata", rf"{{\pos({xk},{yk + 70 * k:.0f})\an5\fs{62 * k:.0f}\fad(100,80)}}" + baca))
            kata.append((a, b, f"{arab}\n{baca}"))
            frasa.append((a, b, f"{arab}\n{baca}", ("kartu", nk)))
        for a, b, teks, yy in hook:
            o = s.khusus("hook", a, b)
            ev.append((a, b, "Hook", (rf"{{\fs{o['u']}}}" if "u" in o else "") + rf"{{\pos({o.get('x', u['hook_x'])},{yy + o.get('y', u['hook_geser_y'])})\fscx70\fscy70\t(0,140,\fscx104\fscy104)\t(140,220,\fscx100\fscy100)\fad(0,120)}}" + teks.replace("*", KUNING, 1).replace("*", PUTIH, 1)))
        ev, kata, frasa = s.petakan(ev), s.petakan(kata), s.petakan(frasa)
        hook, kartu = s.petakan(hook), s.petakan(kartu)
        s.frasa_asal, frasa = [q[3] for q in frasa], [q[:3] for q in frasa]
        for L in (kata, frasa):
            for p, q in zip(L, L[1:]):
                assert p[1] <= q[0] + 1e-3, (p, q)
            assert not L or L[-1][1] <= s.total + .02
        kepala = ASS.format(kata=u["subtitle_ukuran"], arab=u["arab_ukuran"], hook=u["hook_ukuran"])
        if s.G["gaya"]:
            st = list(G["style"])
            st[2] = str(u["subtitle_ukuran"])
            kepala = re.sub(r"(?m)^Style: Kata,.*$", lambda _: "Style: " + ",".join(st), kepala)
        s.frasa = frasa
        if not s.G["tampil"]:
            ev = []
        s.isi_ass = kepala, [(a, b, None, f"Dialogue: 0,{j_ass(a)},{j_ass(b)},{st},,0,0,0,,{t}\n") for a, b, st, t in ev]
        if tulis:
            s.ass.write_text(kepala + "".join(q[3] for q in s.isi_ass[1]), encoding="utf-8-sig")
        s._tulis_srt(kata, frasa, " ".join(h[2] for h in hook), tulis)
        print(f"subtitle: {len(kata)} kata, {len(frasa)} frasa, {len(hook)} teks layar")
        panjang = sorted((f for f in frasa if "\n" not in f[2]), key=lambda f: -len(f[2]))[:2]
        s.titik = sorted([(h[0] + min(h[1] - h[0], 1.2) * .9) for h in hook][:3] + [(a + b) / 2 for a, b, _ in panjang] + [(k[0] + k[1]) / 2 for k in kartu])

    def isi_asal(s, asal):
        """Teks yang bisa diketik ulang untuk satu asal (lihat frasa_asal)."""
        jenis, *n = asal
        if jenis == "kata":
            return " ".join(w[2] for w in kata_waktu([s.teks["baris"][n[0]]])[0][n[1]:n[2]])
        if jenis == "ass":
            D = baca_ass(s.akar / "postproduction" / s.G["ass"])
            return polos(next(e["text"] for e in D["acara"] if e["no"] == n[0]))
        q = s.teks[jenis][n[0]]
        return q[2] if jenis == "hook" else f"{q[2]}\n{q[3]}"

    def ganti_isi(s, asal, teks):
        """Ketik ulang satu teks; kosong = hapus. Kata yang tidak berubah tetap di detiknya.
        -> (teks proyek baru, isi file .ass baru atau None); belum disimpan, belum diperiksa."""
        jenis, *n = asal
        teks = re.sub(r"[{}\\@]", "", teks)
        T, kata = {**s.teks}, teks.split()
        if jenis == "ass":
            f = s.akar / "postproduction" / s.G["ass"]
            L, acara = baca_teks(f).split("\n"), {e["no"]: e["text"] for e in baca_ass(f)["acara"]}
            lama = polos(acara[n[0]])
            if lama == lama.upper() != lama.lower():             # file bergaya huruf besar semua
                kata = [w.upper() for w in kata]
            for no in n:
                q, t = L[no].strip(), acara[no]
                L[no] = q[:len(q) - len(t.rstrip())] + ganti_acara(t.rstrip(), kata) if kata else "Comment:" + q.partition(":")[2]
            return T, "\n".join(L)
        T[jenis if jenis != "kata" else "baris"] = L = [list(q) for q in s.teks[jenis if jenis != "kata" else "baris"]]
        if jenis == "hook":
            L[n[0]:n[0] + 1] = [[*L[n[0]][:2], " ".join(kata), *L[n[0]][3:]]] if kata else []
        elif jenis == "kartu":
            arab, _, baca = teks.strip().partition("\n")
            L[n[0]:n[0] + 1] = [[*L[n[0]][:2], " ".join(arab.split()), " ".join(baca.split()), *L[n[0]][4:]]] if kata else []
        else:
            nb, i0, i1 = n
            W = kata_waktu([L[nb]])[0]

            def baris(w):
                return [[" ".join(f"@{a:.3f} {k}" for a, _, k in w), w[-1][1]]] if w else []
            if kata:
                tengah = [(W[i0 + a][0], W[i0 + z - 1][1], " ".join(k)) for a, z, k in selaras([w[2] for w in W[i0:i1]], kata)]
            else:
                tengah = []
            L[nb:nb + 1] = baris(W[:i0]) + baris(tengah) + baris(W[i1:])      # dipecah supaya pengelompokan blok lain tidak berubah
        return T, None

    def batas_teks(s, asal):
        """(a, b, paling awal, paling akhir) satu teks di waktu sumber: ujungnya tidak boleh menimpa teks sebelah."""
        jenis, a, b, no = s.rentang(asal)
        if jenis == "ass":
            L = [(e["a"], e["z"]) for e in baca_ass(s.akar / "postproduction" / s.G["ass"])["acara"] if e["no"] not in no and polos(e["text"])]
        else:
            L = [w[:2] for i, isi in enumerate(kata_waktu(s.teks["baris"])) for k, w in enumerate(isi) if jenis != "kata" or i != asal[1] or not asal[2] <= k < asal[3]]
            L += [q[:2] for i, q in enumerate(s.teks["kartu"]) if (jenis, i) != tuple(asal[:2])]
        return a, b, max([0., *(z for x, z in L if x < a and z <= a + .02)]), min([s.dur_v, *(x for x, z in L if z > b and x >= b - .02)])

    def atur_waktu(s, asal, a1, b1):
        """Pindahkan ujung satu teks (waktu sumber) -> seperti ganti_isi. Kata di tengah tetap di detiknya selama masih muat; kalau tidak, semuanya dirapatkan."""
        jenis, a, b, _ = s.rentang(asal)
        n, T = asal[1:], {**s.teks}

        def peta(tengah):
            muat = all(a1 + .04 <= t <= b1 - .04 for t in tengah)

            def f(t):
                if muat:
                    return a1 if abs(t - a) < .002 else b1 if abs(t - b) < .002 else t
                return a1 + (t - a) * (b1 - a1) / (b - a)
            return f
        if jenis == "ass":
            p = s.akar / "postproduction" / s.G["ass"]
            L, acara = baca_teks(p).split("\n"), [e for e in baca_ass(p)["acara"] if e["no"] in n]
            f = peta([t for e in acara for t in (e["a"], e["z"]) if a + .002 < t < b - .002])
            for e in acara:
                k = [q for q in e if q not in ("no", "a", "z")]          # urutan kolom file ini
                kepala, _, isi = L[e["no"]].partition(":")
                isi = isi.split(",", len(k) - 1)
                isi[k.index("start")], isi[k.index("end")] = j_ass(f(e["a"])), j_ass(f(e["z"]))
                L[e["no"]] = f"{kepala}: {','.join(isi).lstrip()}"
            return T, "\n".join(L)
        j = "baris" if jenis == "kata" else jenis
        T[j] = L = [list(q) for q in s.teks[j]]
        if jenis != "kata":
            L[n[0]][:2] = [round(a1, 3), round(b1, 3)]
            return T, None
        nb, i0, i1 = n
        W = kata_waktu([L[nb]])[0]
        f = peta([w[0] for w in W[i0 + 1:i1]])

        def baris(w):
            return [[" ".join(f"@{x:.3f} {k}" for x, _, k in w), round(w[-1][1], 3)]] if w else []
        L[nb:nb + 1] = baris(W[:i0]) + baris([(f(x), f(y), k) for x, y, k in W[i0:i1]]) + baris(W[i1:])
        return T, None

    def _tulis_srt(s, kata, frasa, lain="", tulis=True):
        for nm, L in (("words", kata), ("chunks", frasa)) if tulis else ():
            (s.ho / f"subtitle_id_{nm}.srt").write_text("".join(f"{i}\n{j_srt(a)} --> {j_srt(b)}\n{t}\n\n" for i, (a, b, t) in enumerate(L, 1)), encoding="utf-8")
        semua = set(re.findall(r"[a-z]+", " ".join(k[2] for k in kata).lower() + " " + lain.lower()))
        larang = semua & {"like", "komen", "follow", "share", "bagikan", "simpan", "subscribe", "maneh", "teu", "geus", "nyaho", "sare", "aing"}
        if larang:
            raise ValueError("Subtitle memuat kata yang dilarang aturan channel: " + ", ".join(sorted(larang)))

    def _subtitle_impor(s, f, tulis=True):
        """Pakai .ass apa adanya (teks, gaya, animasi, font tersemat), hanya waktunya ikut potongan klip."""
        D, u = baca_ass(f), s.t
        k, dx, dy = u["ass_ukuran"] / 100, u["ass_geser_x"] * D["x"] / 1080, u["ass_geser_y"] * D["y"] / 1920
        L = s.petakan([(e["a"], e["z"], e) for e in D["acara"]])
        if not L:
            raise ValueError(f"{Path(f).name} tidak berisi subtitle yang cocok dengan video.")
        gaya = [{**g, **{q: rapi(angka(g[q]) * k) for q in ("fontsize", "outline", "shadow", "spacing")}} if k != 1 else g for g in D["gaya"]]
        info = [q for q in D["info"] if not q.lower().startswith(("playres", "scripttype"))]
        isi = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {round(D['x'])}", f"PlayResY: {round(D['y'])}", *info, "", "[V4+ Styles]", "Format: " + ", ".join(KOLOM)]
        isi += ["Style: " + ",".join(g[q.lower()] for q in KOLOM) for g in gaya]
        isi += ["", *D["lain"], "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
        acara = []
        if s.G["tampil"]:
            def letak(e):
                o = s.khusus("ass", e["a"], e["z"], [e["no"]])
                if not o:
                    return geser_acara(D, e, dx, dy, k)
                kk, g = o.get("u", u["ass_ukuran"]) / 100, gaya_acara(D, e)
                awal = "".join(rf"\{t}{rapi(angka(g[q]) * kk)}" for t, q in (("fs", "fontsize"), ("bord", "outline"), ("shad", "shadow"), ("fsp", "spacing")))
                return f"{{{awal}}}" + geser_acara(D, e, o.get("x", u["ass_geser_x"]) * D["x"] / 1080, o.get("y", u["ass_geser_y"]) * D["y"] / 1920, kk)
            acara = [(a, b, e["no"], f"Dialogue: {int(angka(e.get('layer')))},{j_ass(a)},{j_ass(b)},{e['style']},{e.get('name', '').strip()},{e.get('marginl', '0').strip() or 0},{e.get('marginr', '0').strip() or 0},{e.get('marginv', '0').strip() or 0},{e.get('effect', '').strip()},{letak(e)}\n") for a, b, e in L]
        s.isi_ass = "\n".join(isi) + "\n", acara
        if tulis:
            s.ass.write_text(s.isi_ass[0] + "".join(q[3] for q in acara), encoding="utf-8-sig")
        frasa = []
        for a, b, e in L:                                        # sorot per kata = teks sama berulang -> satu frasa
            t = polos(e["text"])
            i = next((i for i in range(len(frasa) - 1, max(-1, len(frasa) - 4), -1) if frasa[i][2].lower() == t.lower() and a - frasa[i][1] < .05), None)
            if i is not None:
                frasa[i][1] = max(b, frasa[i][1])
                frasa[i][3].append(e["no"])
            elif t:
                frasa.append([a, b, t, [e["no"]]])
        s.frasa, s.frasa_asal = [tuple(q[:3]) for q in frasa], [("ass", *q[3]) for q in frasa]
        s._tulis_srt(s.frasa, s.frasa, tulis=tulis)
        s.titik = [(a + b) / 2 for a, b, _ in sorted(s.frasa, key=lambda q: -len(q[2]))[:3]]
        print(f"subtitle: {len(L)} acara dari {Path(f).name}")

    def tengah_teks(s, t, asal):
        """Titik tengah (x, y) gambar sebuah teks di detik hasil t pada kanvas 1080x1920, diukur dari hasil lukisan ffmpeg; None kalau tidak tampak."""
        s.subtitle(**s.teks, tulis=False)
        kepala, L = s.isi_ass
        L = [q[3] for q in L if q[0] - .005 <= t < q[1] + .005 and (q[2] is None or q[2] in asal[1:]) and (asal[0] != "hook") == (",Hook,," not in q[3])]
        f = s.ho / "_ukur.ass"
        try:
            f.write_text(kepala + "".join(L), encoding="utf-8-sig")
            b = subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=0x808080:s=1080x1920:r=25:d=0.04", "-vf", f"format=rgb24,setpts=PTS+{t:.5f}/TB,ass={f.name}", "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, cwd=s.ho).stdout
        finally:
            buang(f)
        if len(b) != 1080 * 1920 * 3:
            return None
        m = (np.abs(np.frombuffer(b, np.uint8).reshape(1920, 1080, 3).astype(int) - 128) > 40).any(2)
        x, y = np.flatnonzero(m.any(0)), np.flatnonzero(m.any(1))
        return ((x[0] + x[-1] + 1) / 2, (y[0] + y[-1] + 1) / 2) if len(x) else None

    def hapus_isi(s, L):
        """Hapus beberapa teks sekaligus (isian s.frasa_asal) -> seperti ganti_isi."""
        if s.G["ass"]:
            return s.ganti_isi(("ass", *dict.fromkeys(n for q in L for n in q[1:])), "")
        lama = s.teks
        try:
            for q in sorted(set(L), reverse=True):               # dari belakang: letak yang di depan tidak bergeser
                s.teks = s.ganti_isi(q, "")[0]
            return s.teks, None
        finally:
            s.teks = lama

    def baris_dari_srt(s, f):
        """Subtitle baru untuk bagian yang tampil; bagian yang sedang terpotong tetap memakai subtitle lama."""
        baru = []
        for a, z, t in baca_srt(f):
            if a < s.total - .05:
                v = s.ke_v(a)
                batas = next(q[1] for q in s.lari() if q[0] - 1e-6 <= v < q[1])
                if not any(v < k[1] and v + z - a > k[0] for k in s.teks["kartu"]):
                    baru.append([v, min(batas, v + z - a), t])
        if not baru:
            raise ValueError("File .srt ini tidak berisi subtitle yang cocok dengan video.")
        lama = [list(w) for isi in kata_waktu(s.teks["baris"]) for w in isi if s.ke_T((w[0] + w[1]) / 2) is None]
        return susun_baris(baru + lama)

    def perintah(s, masuk, keluar):
        """`cek` = gambar contoh + area aplikasi; `teks` = pasang ulang teks saja (audio lama dipakai)."""
        vo = s.vo.relative_to(s.akar).as_posix()
        (s.akar / "postproduction/proyek.json").write_text(json.dumps({"nama": s.nama, "vo": vo, "dur": s.dur, "masuk": masuk, "keluar": keluar, "teks": s.teks}, ensure_ascii=False, indent=1), encoding="utf-8")
        if sys.argv[1:] == ["cek"]:
            s.cek(s.akar / masuk)
            sys.exit()
        if sys.argv[1:] == ["teks"]:
            assert s.mix.exists(), "mix belum ada: jalankan skrip ini tanpa argumen dulu"
            s.video(s.akar / masuk, s.akar / keluar)
            sys.exit()

    def cek(s, masuk):
        from PIL import Image, ImageDraw, ImageFont
        W, H, gbr, s.masuk = 432, 768, [], Path(masuk)
        for app, kotak in AREA.items():
            for t in s.titik:
                raw = next(s.bingkai(t, 60, W, H))
                im = Image.frombytes("RGB", (W, H), raw).convert("RGBA")
                lap = Image.new("RGBA", im.size)
                d = ImageDraw.Draw(lap)
                for x0, y0, x1, y1 in kotak:
                    d.rectangle([v * W / 1080 for v in (x0, y0, x1, y1)], fill=(255, 40, 60, 95), outline=(255, 90, 100, 255))
                d.text((8, 6), f"{app}  {t:.1f} dtk", fill="white", font=ImageFont.truetype("arialbd.ttf", 20))
                gbr.append(Image.alpha_composite(im, lap).convert("RGB"))
        n = len(s.titik)
        L = Image.new("RGB", (W * n, H * len(AREA)))
        for i, im in enumerate(gbr):
            L.paste(im, (i % n * W, i // n * H))
        out = s.akar / "postproduction/cek_teks.png"
        L.save(out)
        print("gambar cek:", out)

    def suara(s, cue, mus, senyap=(), bgm_db=-15, sfx_db=4):
        """cue: (dtk, kata VO, nama, bunyi, dB terhadap VO); senyap: (a, b) -> BGM & SFX mati total (INNAMAA kering)."""
        n = int(round(s.dur * SR))
        vo = s.isi(s.vo, n)
        rv = s.rms(vo)
        for f in (s.ho / "sfx").glob("sfx_*"):
            f.unlink()
        rows = []
        for k, (t, kata, nm, x, db_) in enumerate(sorted(cue, key=lambda c: c[0]), 1):
            assert t + len(x) / SR <= s.dur + 3, (t, nm)
            fn = f"sfx_{k:02d}_{nm}.mp3"
            s.simpan(np.stack([N(x)] * 2), s.ho / "sfx" / fn)
            rows.append([k, f"{t:.3f}", kata, nm, fn, db_, f"{s.takar(N(x), vo, rv, db_ + sfx_db):.5f}"])
        with open(s.ho / "sfx/sfx_cues.csv", "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows([["no", "mulai_dtk", "kata_vo", "nama", "file", "dB_terhadap_vo", "gain"], *rows])
        bgm = mus[:, :n] * s.gerbang(n, senyap) * np.clip((s.dur - np.arange(n) / SR) / .12, 0, 1)
        s.simpan(N(bgm, .85), s.ho / f"bgm_{s.nama}.mp3")
        (s.ho / "sfx/stem.json").write_text(json.dumps({"senyap": senyap, "bgm_db": bgm_db}), encoding="utf-8")
        s.campur()

    @staticmethod
    def rms(x):
        x = x[:, np.abs(x).max(0) > 1e-3]
        return float(np.sqrt(np.mean(x ** 2, dtype=float))) if x.size else .1      # hening total: pakai acuan -20 dB

    @staticmethod
    def takar(x, vo, rv, db):
        """Pengali supaya bunyi x terdengar `db` terhadap VO; puncaknya tidak melewati VO."""
        return min(rv * 10 ** (db / 20) / keras(x), .75 * (np.abs(vo).max() or .9) / max(1e-9, np.abs(x).max()))

    @classmethod
    def isi(cls, p, n=None):
        """muat() dengan simpanan, supaya aplikasi tidak membaca ulang berkas yang sama."""
        p = Path(p)
        st = p.stat()
        k = (str(p), st.st_mtime_ns, st.st_size)
        x = cls.simpanan.get(k)
        if x is None:
            x = cls.simpanan[k] = muat(p)
        if n is None or x.shape[1] >= n:                     # potongan tanpa menyalin; pemakainya tidak pernah mengubah isinya
            return x[:, :n]
        return np.pad(x, ((0, 0), (0, max(0, n - x.shape[1]))))[:, :n]

    @classmethod
    def isi_banyak(cls, files):
        """Isi simpanan dengan satu proses ffmpeg untuk banyak berkas (menyalakan ffmpeg satu per satu lambat di Windows)."""
        def kunci(p):
            return (str(p), p.stat().st_mtime_ns, p.stat().st_size)
        baru = [p for p in dict.fromkeys(map(Path, files)) if kunci(p) not in cls.simpanan]
        for i in range(0, len(baru), 25):
            L = baru[i:i + 25]
            with tempfile.TemporaryDirectory() as d:
                masuk = [x for p in L for x in ("-i", str(p.resolve()))]
                keluar = [x for j in range(len(L)) for x in ("-map", f"{j}:a:0", "-f", "f32le", "-ac", "2", "-ar", str(SR), f"{j}.raw")]
                subprocess.run(["ffmpeg", "-v", "quiet", *masuk, *keluar], cwd=d)
                for j, p in enumerate(L):
                    f = Path(d) / f"{j}.raw"
                    x = np.fromfile(f, "<f4") if f.exists() else np.zeros(0, "<f4")
                    if len(x) >= 200:                            # yang gagal dibaca dicoba lagi satu per satu oleh isi()
                        cls.simpanan[kunci(p)] = x[:len(x) // 2 * 2].reshape(-1, 2).T.copy("C")

    @staticmethod
    def gerbang(n, senyap):
        w, g = np.arange(n) / SR, np.ones(n, "f4")
        for a, b in senyap:                      # tepi 40 md supaya tidak 'klik'
            g = np.minimum(g, np.clip(np.maximum((a - w) / .04, (w - b) / .04), 0, 1)).astype("f4")
        return g

    def daftar_sfx(s):
        with open(s.ho / "sfx/sfx_cues.csv", encoding="utf-8", newline="") as f:
            return [{**r, "kunci": f"{r['mulai_dtk']}|{r['nama']}", "t": float(r["mulai_dtk"]), "gain": float(r["gain"])} for r in csv.DictReader(f)]

    def atur_audio(s):
        f = s.akar / "postproduction/pengaturan_audio.json"
        isi = json.loads(f.read_text(encoding="utf-8-sig")) if f.exists() else {}
        return {**json.loads(json.dumps(AUDIO)), **isi}

    def ingat(s, nama, kunci, buat):
        """Hasil terakhir satu bagian; dihitung ulang hanya kalau kuncinya berubah."""
        d = s.__dict__.setdefault("_ingat", {})
        if nama not in d or d[nama][0] != kunci:
            d.pop(nama, None)                                # yang lama dilepas dulu supaya tidak dobel di memori
            d[nama] = kunci, buat()
        return d[nama][1]

    def kunci_klip(s):
        return str(s.akar), json.dumps([s.klip, s.tambahan]), Path(s.vo).stat().st_mtime_ns

    def info_stem(s):
        return json.loads((s.ho / "sfx/stem.json").read_text(encoding="utf-8"))

    def acuan_vo(s):
        """(keras VO, puncak VO) dari rekaman utuh: patokan volume SFX dan musik."""
        def buat():
            x = s.isi(s.vo, int(round(s.dur_vo * SR)))
            return s.rms(x), float(np.abs(x).max())
        return s.ingat("acuan", s.kunci_klip()[::2] + (s.dur_vo,), buat)

    def track_vo(s):
        def buat():
            n, L = int(round(s.dur_v * SR)), s.suara_sumber()
            x = L[0] if len(L) == 1 else np.concatenate(L, 1)
            return s.iris(x[:, :n] if x.shape[1] >= n else np.pad(x, ((0, 0), (0, n - x.shape[1]))))
        return s.ingat("vo", s.kunci_klip(), buat)

    def lari_vo(s, a):
        """Bagian VO yang terdengar: [(a, z waktu sumber, mulai di hasil)]. a["rentang"]["vo"] = bagian sumber yang dibuang saat ujungnya ditarik."""
        out = []
        for x, y, T in s.lari(suara=True):
            L = [(x, y)]
            for q in a.get("rentang", {}).get("vo", ()):
                L = dikurangi(L, *q)
            out += [(p, q, T + p - x) for p, q in L if q - p > .04]
        return out

    def rentang_musik(s, a):
        """(mulai, akhir) musik latar di waktu hasil; akhir None di isiannya = sampai video selesai."""
        x, y = a.get("rentang", {}).get("musik") or (0., None)
        y = s.total if y is None else min(y, s.total)
        return (x, y) if y - x > .05 else (0., s.total)

    def vo_potong(s, a):
        """track_vo tanpa bagian yang dibuang."""
        if not a.get("rentang", {}).get("vo"):
            return s.track_vo()

        def buat():
            x = s.track_vo()
            y = np.zeros_like(x)
            for p, q, T in s.lari_vo(a):
                i, j = int(round(T * SR)), int(round((T + q - p) * SR))
                y[:, i:j] = pudar(x[:, i:j].copy(), .006, .006)
            return y
        return s.ingat("vo_potong", (s.kunci_klip(), json.dumps(a["rentang"]["vo"])), buat)

    def pasang_ujung(s, x, a, j):
        """Fade dan ujung yang ditarik untuk seluruh track VO / musik latar, langsung di x (waktu hasil)."""
        masuk, keluar = a.get("pudar", {}).get(j, (0, 0))
        if j == "vo":
            L = s.lari_vo(a)
            t0, t1 = (L[0][2], L[-1][2] + L[-1][1] - L[-1][0]) if L else (0, 0)
        else:
            t0, t1 = s.rentang_musik(a)
        i, k, n = int(round(t0 * SR)), int(round(t1 * SR)), x.shape[1]
        if i > 0:
            x[:, :i], masuk = 0, max(masuk, .006)
        if k < n - 2:
            x[:, k:], keluar = 0, max(keluar, .006)
        pudar(x[:, i:k], masuk, keluar)
        return x

    def senyap(s, a):
        """(VO terdengar 0/1, musik terdengar 0/1, kunci SFX yang diam) menurut Mute/Solo tiap lapisan."""
        L = a.get("lapis", {})
        S = [(r["kunci"], L.get(r["kunci"], 2)) for r in s.daftar_sfx()] + [(f"tambah{i}", r.get("lapis", 2)) for i, r in enumerate(a["tambah"])]
        return float(hidup(a, "vo", L.get("vo", 0))), float(hidup(a, "musik", L.get("musik", 1))), frozenset(k for k, n in S if not hidup(a, "sfx", n))

    def track_sfx(s, a, diam=frozenset()):
        """Semua SFX dan audio tambahan dalam waktu hasil, sebelum volume track. diam = kunci yang dilewati (Mute/Solo)."""
        def buat():
            n, (rv, pv), R = int(round(s.dur_v * SR)), s.acuan_vo(), s.daftar_sfx()
            sfx = np.zeros((2, n), "f4")
            s.isi_banyak([s.ho / "sfx" / r["file"] for r in R])
            for r in R:
                u = a["ubah"].get(r["kunci"], {})
                if u.get("aktif", True) and r["kunci"] not in diam:
                    x = potong_bunyi(s.isi(s.ho / "sfx" / r["file"]), u)
                    taruh(sfx, r["t"] + u.get("geser", 0), x, r["gain"] * 10 ** (u.get("db", 0) / 20))
            for i, r in enumerate(a["tambah"]):
                if r.get("aktif", True) and f"tambah{i}" not in diam:
                    x = s.isi(r["file"])
                    k, p, m = s.ukuran_sfx(r["file"], x)
                    if r.get("musik"):                       # musik tambahan: sekeras musik latar saat ada yang bicara
                        g = rv * 10 ** ((s.info_stem()["bgm_db"] + r.get("db", 0)) / 20) / m
                    else:
                        g = min(rv * 10 ** ((-6 + r.get("db", 0)) / 20) / k, .75 * (pv or .9) / p)
                    taruh(sfx, r["t"], potong_bunyi(x, r, 20), float(g))
            return s.iris(s.redam(sfx))
        f = s.ho / "sfx/sfx_cues.csv"
        T = [{k: v for k, v in r.items() if k != "lapis"} for r in a["tambah"]]
        return s.ingat("sfx_diam" if diam else "sfx", (s.kunci_klip(), json.dumps([a["ubah"], T, s.info_stem()], sort_keys=True), f.stat().st_mtime_ns, diam), buat)

    def ukuran_sfx(s, f, x):
        """(keras, puncak) 20 detik pertama dan rms seluruhnya, satu audio tambahan; diukur sekali per file."""
        d = s.__dict__.setdefault("_ukuran", {})
        k = str(f), Path(f).stat().st_mtime_ns
        if k not in d:
            m = x[:, :20 * SR].mean(0)
            d[k] = keras(m), max(1e-9, float(np.abs(m).max())), max(1e-9, s.rms(x))
        return d[k]

    def redam(s, x):
        """Matikan bagian yang harus kering (INNAMAA) dalam waktu sumber."""
        S = s.info_stem()["senyap"]
        return x * s.gerbang(x.shape[1], S) if S else x

    def track_musik(s, a):
        """(musik ter-ducking dalam waktu hasil sebelum volume track, puncaknya sebelum ducking); (None, 0) kalau tidak ada musik."""
        bawaan = s.ho / f"bgm_{s.nama}.mp3"
        f = Path(a["musik_file"]) if a["musik_file"] else bawaan
        if not a["musik_file"] and not bawaan.exists():
            return None, 0.

        def buat():
            vo, (rv, _), info = s.vo_potong(a), s.acuan_vo(), s.info_stem()
            n, nv = vo.shape[1], int(round(s.dur_v * SR))
            if a["musik_file"]:                              # musik sendiri terus mengalir di atas potongan
                m = s.isi(f)
                bgm = np.tile(m, (1, n // m.shape[1] + 1))[:, :n]
                if info["senyap"] or len(s.lari(suara=True)) > 1:
                    bgm = bgm * s.iris(s.gerbang(nv, info["senyap"]))
            else:                                            # musik bawaan ikut terpotong; di atas video tambahan diulang dari awal
                n0 = int(round(s.dur_vo * SR))
                m = s.isi(f, n0)
                bgm = s.iris(s.redam(m if n0 == nv else np.tile(m, (1, nv // n0 + 1))[:, :nv]))
            bgm = bgm.copy()
            q = min(n, int(.12 * SR) + 2)
            bgm[:, n - q:] *= np.clip((q - np.arange(q)) / SR / .12, 0, 1).astype("f4")
            bgm *= float(rv / s.rms(bgm) * 10 ** (info["bgm_db"] / 20))
            puncak = float(np.abs(bgm).max())
            # ducking: musik naik 6 dB di jeda, turun saat ada suara
            env = rata(np.abs(vo).max(0), 2205, 441)
            e, y = np.zeros(len(env)), 0.
            for i, v in enumerate(np.minimum(1, env / (rv * .5))):
                y += (v - y) * (.5 if v > y else .06)
                e[i] = y
            bgm *= np.interp(np.arange(n), np.arange(len(e)) * 441, 10 ** ((6 - 6 * e) / 20)).astype("f4")
            return bgm, puncak
        return s.ingat("musik", (s.kunci_klip(), str(f), f.stat().st_mtime_ns, json.dumps([s.info_stem(), a.get("rentang", {}).get("vo", [])])), buat)

    def susun(s, a, g=(1., 1., frozenset())):
        """VO + musik + SFX dalam waktu hasil; g = senyap(a) untuk Mute/Solo. Track yang tidak berubah tidak dihitung ulang."""
        x = s.pasang_ujung(s.vo_potong(a) * float(g[0] * a.get("vo", 100) / 100), a, "vo")
        y, k = s.track_musik(a)[0], g[1] * a["musik"] / 100
        if y is not None and k:
            x += s.pasang_ujung(y * float(k), a, "musik")
        y, k = s.track_sfx(a, g[2]), a["sfx"] / 100
        if k:
            x += y * float(k) if k != 1 else y
        return x

    @staticmethod
    def lufs(f):
        ukur = subprocess.run(["ffmpeg", "-nostats", "-i", str(f), "-af", "ebur128=framelog=quiet", "-f", "null", "-"], creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0) | getattr(subprocess, "ABOVE_NORMAL_PRIORITY_CLASS", 0), capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
        return max(-40., float(re.findall(r"I:\s+(-?[\d.]+) LUFS", ukur)[-1]))

    def mix_cepat(s, a, tmp):
        """Mix untuk didengar di aplikasi (tanpa encode); kerasnya diukur ulang hanya kalau pengaturan suara berubah."""
        kunci, g, x = tanpa_ms(a), s.senyap(a), None
        if getattr(s, "_keras", (None,))[0] != kunci:
            x = s.susun(a)                                     # keras diukur dari mix lengkap: Mute/Solo tidak mengubah volume track lain
            s.wav(x, tmp, .5)
            s._keras = (kunci, s.lufs(tmp))
        if x is None or g != (1, 1, frozenset()):
            x = s.susun(a, g)
        x *= float(10 ** ((-14 - s._keras[1]) / 20) / 2)
        m = np.abs(x) > .7                                     # hanya puncaknya yang dilunakkan
        q = x[m]
        x[m] = np.sign(q) * (.7 + .2 * np.tanh((np.abs(q) - .7) / .2))
        return x

    def campur(s, a=None):
        """VO + musik + SFX -> mix_final; a = pengaturan dari aplikasi (lihat AUDIO)."""
        a = a or s.atur_audio()
        vo, (bgm_d, p_bgm), sfx = s.vo_potong(a) * (a.get("vo", 100) / 100), s.track_musik(a), s.track_sfx(a) * (a["sfx"] / 100)
        bgm_d = np.zeros((2, 1), "f4") if bgm_d is None else s.pasang_ujung(bgm_d * (a["musik"] / 100), a, "musik")
        s.pasang_ujung(vo, a, "vo")
        p_bgm *= a["musik"] / 100
        pk = max(1, float(np.abs(sfx).max()) / .95)
        s.simpan(sfx / pk, s.ho / f"sfx_track_{s.nama}.mp3")
        tmp, jadi = s.ho / "_mix.wav", s.ho / "_mix.m4a"
        s.wav(vo + bgm_d + sfx, tmp, .5)
        keras_, (gv, gm, diam) = s.lufs(tmp), s.senyap(a)
        if gv * gm != 1 or diam:
            s.wav(vo * gv + bgm_d * gm + s.track_sfx(a, diam) * (a["sfx"] / 100), tmp, .5)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(tmp), "-af", f"volume={-14 - keras_:.2f}dB,alimiter=limit=0.84:attack=3:release=60:level=disabled,aresample=48000", "-c:a", "aac", "-b:a", "256k", str(jadi)], check=True)
        jadi.replace(s.mix)
        tmp.unlink()

        def db(x):
            return 20 * np.log10(max(1e-9, np.sqrt(np.mean(x ** 2))))
        print(f"volume relatif (VO 100%): bgm {p_bgm / .85 * 100:.0f}%, sfx_track {pk * 100:.0f}%")
        print(f"audio: VO {db(vo):.1f} dB, BGM {db(bgm_d):.1f} dB, SFX {db(sfx):.1f} dB, puncak SFX {20 * np.log10(max(1e-9, np.abs(sfx).max())):.1f} dB")

    @staticmethod
    def wav(x, p, g=1.):
        with wave.open(str(p), "wb") as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(SR)
            for i in range(0, x.shape[1], 1 << 19):          # sedikit demi sedikit: tanpa salinan besar di memori
                w.writeframes((np.clip(x[:, i:i + (1 << 19)].T * g, -1, 1) * 32767).astype("<i2").tobytes())

    def simpan(s, x, p):
        t = p.with_suffix(".tmp.wav")
        s.wav(x, t)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(t), "-c:a", "libmp3lame", "-b:a", "192k", str(p)], check=True)
        t.unlink()

    def ganti_audio(s, video):
        """Ganti audio video jadi tanpa render ulang gambar/subtitle."""
        v = Path(video)
        t = v.with_name(v.stem + "_tmp.mp4")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(v), "-i", str(s.mix), "-map", "0:v", "-map", "1:a", "-c", "copy", "-t", f"{s.dur:.3f}", "-movflags", "+faststart", str(t)], check=True)
        t.replace(v)
        print("audio diganti:", v)

    def video(s, masuk, keluar, crf=16, gpu=False, lapor=None, proses=None):
        """Pasang subtitle + mix ke video. File tujuan baru diganti setelah ekspor selesai utuh.
        lapor(0..1) = kemajuan; proses(p) menerima proses ffmpeg supaya aplikasi bisa membatalkan."""
        masuk, keluar = Path(masuk).resolve(), Path(keluar).resolve()
        s.masuk = masuk
        tmp = keluar.with_name(keluar.stem + "_tmp.mp4")
        enc = ["-c:v", "h264_amf", "-quality", "quality", "-rc", "cqp", "-qp_i", "20", "-qp_p", "22"] if gpu else ["-c:v", "libx264", "-preset", "medium", "-crf", str(crf)]
        gb = filter_rupa(s.rupa_klip(*s.klip[0]))
        if not s.utuh or len(s.lari(rupa=True)) > 1:
            return s._video_klip(keluar, tmp, enc, lapor, proses)
        p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-progress", "pipe:1", "-i", str(masuk), "-i", str(s.mix.resolve()), "-map", "0:v", "-map", "1:a", "-vf", f"scale=1080:1920:force_original_aspect_ratio=decrease:flags=lanczos,pad=1080:1920:-1:-1,{gb and gb + ','}fps=60,ass={s.ass.name}",
                              *enc, "-pix_fmt", "yuv420p", "-c:a", "copy", "-t", f"{s.dur:.3f}", "-movflags", "+faststart", str(tmp)], cwd=s.ho, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
        if proses:
            proses(p)
        pesan = []
        for b in p.stdout:
            if b.startswith("out_time_us=") and b[12:].strip().isdigit():
                if lapor:
                    lapor(min(1, int(b[12:]) / 1e6 / s.dur))
            elif "=" not in b:
                pesan.append(b.strip())
        if p.wait():
            tmp.unlink(missing_ok=True)
            raise RuntimeError("ekspor berhenti: " + " ".join(pesan[-3:]))
        keluar = pasang_hasil(tmp, keluar)
        print("video:", keluar)
        return keluar

    def _video_klip(s, keluar, tmp, enc, lapor, proses):
        """Ekspor video yang dipotong: tiap klip dibaca berurutan lalu dialirkan ke satu encoder (tepat per frame, 60 fps)."""
        catat = open(s.ho / "_ekspor.log", "w+", encoding="utf-8", errors="replace")
        p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", "1080x1920", "-r", "60", "-i", "-", "-i", str(s.mix.resolve()), "-map", "0:v", "-map", "1:a",
                              *enc, "-pix_fmt", "yuv420p", "-c:a", "copy", "-t", f"{s.total:.3f}", "-movflags", "+faststart", str(tmp)], stdin=subprocess.PIPE, stderr=catat)
        if proses:
            proses(p)
        q = copy.copy(s)                         # teks dikunci: boleh diubah di aplikasi selagi ekspor
        q.ass = s.ho / "_ekspor.ass"
        q.ass.write_bytes(s.ass.read_bytes())
        n, putus, g = round(s.total * 60), False, q.bingkai(0, 60, 1080, 1920, "yuv420p")
        try:
            for i, b in enumerate(g):
                p.stdin.write(b)
                if lapor and i % 30 == 0:
                    lapor(i / n)
            p.stdin.close()
        except OSError:                          # encoder berhenti atau dibatalkan
            putus = True
        except Exception:
            p.kill()
            p.wait()
            buang(tmp)
            raise
        finally:
            g.close()
            buang(q.ass)
        kode = p.wait()
        catat.seek(0)
        pesan = catat.read()[-300:]
        catat.close()
        buang(s.ho / "_ekspor.log")
        if kode or putus:
            buang(tmp)
            raise RuntimeError("ekspor berhenti: " + pesan)
        keluar = pasang_hasil(tmp, keluar)
        print("video:", keluar)
        return keluar

    def tambah_sumber(s, video):
        """Video lain sebagai bahan klip di proyek ini -> [a, z] dalam waktu sumber."""
        video = Path(video).resolve()
        for f, a, d in s.sumber():
            if Path(f).resolve() == video and not any(x < a + d and z > a for x, z in s.klip):
                return [a, a + d]
        dur, ada = periksa(video)
        d = s.akar / "postproduction/audio_tambahan"
        d.mkdir(exist_ok=True)
        w = d / f"suara_klip_{len(s.tambahan) + 1}.wav"
        ambil_suara(video, ada, dur, w)
        a = s.dur_v
        s.tambahan.append({"file": str(video), "dur": dur, "suara": w.relative_to(s.akar).as_posix()})
        return [a, a + dur]
