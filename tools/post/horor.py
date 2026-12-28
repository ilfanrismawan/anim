"""Palet suara channel: BGM horor-misteri (resep foto-bertiga) + SFX rekaman asli CC0.

Jangan diganti jadi musik ceria/kartun: pemilik channel sudah menolaknya (foto-bertiga v1, mie ayam v1).
Rekaman: tools/post/sfx_cc0/ (BigSoundBank, CC0; daftar di SUMBER.md).
"""
import subprocess
from functools import lru_cache
from pathlib import Path

import numpy as np

from kit import N, SR, TAU, Musik, T, debam, detak, nada, noise, pita

BANK = Path(__file__).resolve().parent / "sfx_cc0"


@lru_cache(None)
def _muat(nama):
    raw = subprocess.run(["ffmpeg", "-v", "quiet", "-i", str(BANK / f"{nama}.mp3"), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    x = np.frombuffer(raw, "<f4").astype(float)
    assert len(x) > SR // 5, f"rekaman kosong: {nama}"
    return x


def rek(nama, a=0., d=1., masuk=.01, keluar=.12, nada_=1., lo=70, hi=15000):
    """Potongan rekaman asli: mulai detik a, hasil sepanjang d; nada_ < 1 = lebih rendah & lambat."""
    x = _muat(nama)
    i = np.arange(int(d * SR)) * nada_ + a * SR
    x = np.interp(i, np.arange(len(x)), x, right=0.)
    t = np.arange(len(x)) / SR
    return N(pita(x, lo, hi) * np.minimum(1, t / masuk) * np.clip((d - t) / keluar, 0, 1))


def ruang(x, gema=1.4, campur=.4):
    """Gema ruangan gelap untuk satu SFX."""
    n = int(gema * SR)
    ir = pita(np.random.default_rng(5).standard_normal(n) * np.exp(-np.arange(n) / SR * 6.9 / gema), 200, 5000)
    m = len(x) + n
    y = np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(ir / np.sqrt((ir ** 2).sum()), m), m)
    y[:len(x)] = campur * y[:len(x)] + (1 - campur) * x
    y[len(x):] *= campur
    return N(y)


DM, BB, GM, A7 = (38, (53, 57, 62)), (34, (53, 58, 62)), (31, (55, 58, 62)), (33, (52, 57, 61))
PROG = (DM, BB, GM, A7)
MOTIF = (62, 65, 64, 57)


class Horor(Musik):
    ketuk = 60 / 72

    def tik(s, t, g=.03, tok=False):
        s.bunyi(t, detak(tok), g, .15)

    def sub(s, t, g=.10):
        s.bunyi(t, debam(74, 44, .7, 5), g)

    def riser(s, z, d=.9, g=.03):
        """Desis naik halus menuju z (tanpa jumpscare)."""
        s.bunyi(z - d, N(pita(noise(d), 900, 9000)) * (T(d) / d) ** 2.5, g, 0, True)

    def dengung(s, a, z, f=55., g0=0., g1=.06):
        """Dengung gelap; harmonik atas supaya tetap terdengar di speaker HP."""
        t = T(z - a)
        x = sum(k * np.sin(TAU * f * r * t + r) for r, k in ((1, 1), (1.498, .5), (2.003, .6), (3.01, .4), (4.02, .22), (5.98, .1)))
        s.bunyi(a, x / 2 * np.linspace(g0, g1, len(t)) * np.minimum(1, np.minimum(t / .05, (z - a - t) / .08)), 1, 0, True)

    def kilap(s, a, z, g=.012, ms=(86, 87)):
        """Nada tinggi yang saling bergesekan, naik pelan."""
        t = T(z - a)
        s.bunyi(a, sum(np.sin(TAU * nada(m) * t) for m in ms) / 2 * (t / t[-1]) ** 1.4 * np.minimum(1, (z - a - t) / .08), g, 0, True)

    def kotak_musik(s, t, m, g=.05, pan=0., fals=0.):
        u = T(2.2)
        f = nada(m) * 2 ** (fals / 1200)
        s.bunyi(t, (np.sin(TAU * f * u) * np.exp(-u * 2) + .3 * np.sin(TAU * 2.76 * f * u) * np.exp(-u * 6) + .1 * np.sin(TAU * 5.4 * f * u) * np.exp(-u * 12)) * np.minimum(1, u / .002), g, pan, True)

    def bed(s, a, z, g=1., tik=True, denyut=False, okt=0, prog=PROG, mulai=0):
        """Bed misteri: pad gelap + piano motif 4 nada + detak jam (+ denyut rendah untuk penyelidikan)."""
        q, bar, t = s.ketuk, mulai, a
        while t < z - .1:
            bas, ak = prog[bar // 2 % len(prog)]
            if bar % 2 == 0 or t == a:
                s.lapis(t, min(z + .4, t + (8 if bar % 2 == 0 else 4) * q + .6), (*ak, bas + 12), .075 * g, min(.9, (z - t) / 3), .9)
                s.piano(t, bas + 12, .08 * g, 3.2)
                s.sub(t, .05 * g)
            for k, off in ((0, 0), (1, 1.5)):
                if t + off * q < z - .15:
                    s.piano(t + off * q, MOTIF[2 * (bar % 2) + k] + 12 * okt, .060 * g, 2.6, .15 * (-1) ** (k + 1))
            for i in range(4):
                tb = t + i * q
                if tb >= z - .08:
                    break
                if tik:
                    s.tik(tb, .03 * g, i % 2 == 1)
                if denyut:
                    s.piano(tb, bas + 12, .055 * g, .35)
                    s.piano(tb + q / 2, bas + 24, .04 * g, .3)
            t += 4 * q
            bar += 1

    def waltz(s, a, z, g=1., langkah=.6):
        """Musik kotak tua yang agak fals."""
        W = ((45, (69, 72, 76)), (40, (71, 74, 76)), (45, (72, 76, 81)), (44, (71, 74, 77)), (41, (69, 72, 77)), (38, (69, 74, 77)))
        k, t = 0, a
        while t < z - .2:
            bas, mel = W[k // 3 % 6]
            if k % 3 == 0:
                s.piano(t, bas, .06 * g, 2)
            s.kotak_musik(t, mel[k % 3] + 12, .045 * g, .15 * (-1) ** k, 18 * np.sin(k * .9))
            t += langkah
            k += 1
