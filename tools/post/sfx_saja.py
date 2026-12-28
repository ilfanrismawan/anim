"""SFX tanpa BGM (BGM milik pemilik channel): file per bunyi + satu trek penuh yang tinggal ditaruh di 0:00 CapCut.
buat(P, CUE, senyap): cue = (dtk, kata VO, nama, bunyi, dB terhadap VO); senyap = [(a, b)] tanpa SFX sama sekali (INNAMAA kering)."""
import csv
import subprocess
import wave
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from horor import rek
from kit import N, SR, luruh, noise, pita, rangkai


# ---------------------------------------------------------------- bunyi khas dua video ini, dari rekaman CC0
def gigit_batu(k=1.):
    """Batu digigit: renyah diturunkan + benturan pendek."""
    return rangkai(.55, (0, rek("keripik", 1.48, .45, .003, .12, .62 * k), 1), (0, rek("pukul", .73, .16, .003, .07, 1.5 * k), .55))


def kunyah_batu(n=3, jeda=.36, k=1.):
    return rangkai(n * jeda + .3, *((i * jeda, rek("keripik", (.8, 2.15, 7.95)[i % 3], .28, .01, .1, .66 * k, 90, 7000), .9 - .1 * (i % 2)) for i in range(n)))


def tok(k=1.):
    """Batu diketuk."""
    return rek("pukul", .73, .12, .002, .06, 1.9 * k, 250, 9000)


def tepuk(d=1.4, orang=3, per=.267):
    """Tepuk tangan kecil beberapa orang (buatan sendiri; tidak ada rekamannya di bank)."""
    r, isi = np.random.default_rng(8), []
    for o in range(orang):
        t = .1 * o
        while t < d - .12:
            n = int(.07 * SR)
            isi.append((t, pita(noise(.07)[:n], 700 + 180 * o, 3600 + 500 * o) * luruh(n, 60, .001), r.uniform(.6, 1)))
            t += per + r.normal(0, .012)
    return rangkai(d, *isi)


def alas(nama, a, z, db, kata, sumber="serangga", hi=15000, mulai=0., maks=19., nada_=1., lo=None):
    """Bunyi latar panjang, disambung tiap `maks` detik."""
    lo = lo or (1500 if sumber == "serangga" else 70)          # serangga: buang gemuruh angin di rekaman
    out, t = [], a
    while z - t > .8:
        d = min(maks, z - t)
        out.append((t, kata, nama, rek(sumber, mulai, d, .4, min(.8, d / 3), nada_, lo, hi), db))
        t += d - .8 if z - t > maks else d
    return out


def buat(P, cue, senyap=(), sfx_db=4):
    n = int(round(P.dur * SR))
    # VO mono apa adanya: P.isi menjadikannya stereo dengan -3 dB, padahal CapCut memutarnya penuh
    v = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(P.vo), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, "<f4")[:n].astype(float)
    vo = np.stack([np.pad(v, (0, n - len(v)))] * 2)
    rv, d = P.rms(vo), P.ho / "sfx"
    for f in d.glob("sfx_*"):
        f.unlink()
    trek, rows, simpanan = np.zeros((2, n)), [], []
    for k, (t, kata, nm, x, db) in enumerate(sorted(cue, key=lambda c: c[0]), 1):
        assert 0 <= t < P.dur, (t, nm)
        assert np.isfinite(x).all() and np.abs(x).max() > .1, ("bunyi kosong", nm, t)
        for a, b in senyap:
            assert t + len(x) / SR <= a + .02 or t >= b - .02, ("SFX masuk bagian senyap", nm, t)
        x = N(x)
        g = P.takar(x, vo, rv, db + sfx_db)
        i = int(round(t * SR))
        y = x[:n - i] * g
        trek[:, i:i + len(y)] += y
        fn = f"sfx_{k:02d}_{nm}.mp3"
        simpanan.append((np.stack([x] * 2), d / fn))
        rows.append([k, f"{t:.3f}", kata, nm, fn, db, f"{g:.5f}"])
    with ThreadPoolExecutor(3) as ex:
        list(ex.map(lambda a: P.simpan(*a), simpanan))
    with open(d / "sfx_cues.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([["no", "mulai_dtk", "kata_vo", "nama", "file", "dB_terhadap_vo", "gain"], *rows])
    B = 256                                      # VO + SFX tidak boleh lewat .97: SFX diturunkan sebentar di puncaknya
    m = lambda x: np.abs(np.pad(x, (0, -len(x) % B))).reshape(-1, B).max(1)
    g = np.clip((.97 - m(vo[0])) / np.maximum(m(trek[0]), 1e-6), .15, 1)
    for _ in range(3):                           # berlaku juga di blok tetangga supaya turunnya halus
        g = np.minimum(g, np.minimum(np.r_[g[1:], 1], np.r_[1, g[:-1]]) * 1.12)
    trek *= np.interp(np.arange(n), (np.arange(len(g)) + .5) * B, np.minimum(g, np.minimum(np.r_[g[1:], 1], np.r_[1, g[:-1]])))
    p = np.abs(trek).max()
    f = P.ho / f"sfx_semua_{P.nama}.wav"
    with wave.open(str(f), "wb") as h:
        h.setnchannels(2), h.setsampwidth(2), h.setframerate(SR)
        h.writeframes((np.clip(trek, -1, 1).T * 32767).astype("<i2").tobytes())
    print(f"SFX {P.nama}: {len(rows)} bunyi, trek {n / SR:.2f} dtk, puncak {p:.2f}, puncak VO {np.abs(vo).max():.2f}", flush=True)
