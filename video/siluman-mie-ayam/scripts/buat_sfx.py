"""Efek suara satuan (belum ditempel ke waktu; menunggu VO) -> sfx/<nama>.mp3 + sfx/daftar.csv. python scripts/buat_sfx.py
Bahan: rekaman CC0 di Assets/audio/sfx_cc0. Kalau rekaman pengganti (BARU) sudah ada di sana, versi sementara otomatis diganti."""
import csv, subprocess, sys
from pathlib import Path
import numpy as np
A = Path(__file__).resolve().parents[1]; sys.path.insert(0, r"D:\Anim\tools\post")
import horor  # noqa: E402
from horor import rek  # noqa: E402
from kit import SR, rangkai  # noqa: E402
OUT = A / "sfx"; OUT.mkdir(exist_ok=True); ada = lambda n: (horor.BANK / f"{n}.mp3").exists()  # noqa: E731
ketuk = lambda k=1., d=.12, lo=70, hi=9000: rek("pukul", .73, d, .002, d * .6, k, lo, hi)  # noqa: E731
kaca = lambda k=1., d=.45: rangkai(d, (0, ketuk(2.2 * k, .08, 500, 9000), 1), (.004, rek("koin", 7.5, d - .02, .002, d * .7, 1.35 * k, 2200, 13000), .4))  # noqa: E731
basah = lambda k=1., d=.35, a=5.65: rek("gelembung", a, d, .02, d * .5, k, 120, 6000)  # noqa: E731
klik = lambda k=1., d=.1: rek("saklar", .78, d, .002, d * .5, k)  # noqa: E731
rng = np.random.default_rng(8)
S = {
    "swipe_layar": ("S01 S04 S20 S21", rek("kertas", 8.28, .24, .03, .16, 1.7, 900, 12000)),
    "mie_basah": ("S02 S07", rangkai(1.1, *((t, basah(k, .4, a), g) for t, k, a, g in ((0, .6, 5.65, 1), (.28, .75, 4.3, .8), (.55, .55, 5.9, .9))))),
    "rantai_gembok": ("S03", rangkai(.8, *((t, rek("koin", 7.36, .3, .001, .2, k, 900, 12000), g) for t, k, g in ((0, 1.1, .6), (.09, 1.3, .7), (.2, .95, 1), (.34, 1.2, .5))), (.2, ketuk(1.6, .1), .6))),
    "sandal_ditaruh": ("S05", rangkai(.5, (0, ketuk(1.5, .1, 120, 5000), 1), (.17, ketuk(1.7, .1, 120, 5000), .8))),
    "tetes_kuah": ("S07", rangkai(1., *((t, rek("gelembung", 4.3, .14, .004, .08, k), g) for t, k, g in ((0, 1.4, 1), (.4, 1.6, .8), (.74, 1.3, .9))))),
    "langkah_ribut": ("S08", rangkai(1.8, *((i * .115 + rng.uniform(-.02, .02), ketuk(rng.uniform(.75, 1.15), .14, 60, 4500), rng.uniform(.6, 1)) for i in range(15)))),
    "napas_hantu": ("S11", rek("angin", 58., 1.9, .5, .9, .8, 300, 5000)),
    "klik_pulpen": ("S11", rangkai(.3, (0, klik(1.7, .07), 1), (.13, klik(1.5, .07), .8))),
    "garam_jatuh": ("S12", rangkai(.9, (0, rek("keripik", 7.95, .85, .03, .5, 1.9, 2500, 15000), 1), (.05, rek("kertas", 1.4, .7, .05, .4, 1.5, 3000, 14000), .4))),
    "tombol_checkout": ("S16", rangkai(.22, (0, klik(1.6, .08), .7), (.03, rek("koin", 10.28, .18, .001, .12, 1.6), .8))),
    "mie_layu": ("S19", rek("gelembung", 5.65, 1., .1, .6, .45, 80, 3000)),
}
SUMBER = {n: "bank CC0" for n in S}
BARU = {  # nama: (shot, rekaman yang dibutuhkan, versi rekaman asli, versi sementara)
    "seruput_mie": ("S05 S13", ["sedotan"], lambda: rek("sedotan", 1.2, 1.3, .08, .25, .9, 150, 12000), lambda: rek("tuang", 1.12, .9, .08, .3, 1.7, 700, 9000)),
    "printer_struk": ("S15", ["printer_struk"], lambda: rek("printer_struk", .08, 1.25, .01, .06), lambda: rangkai(1.4, *((i * .045, klik(1.2 + .1 * (i % 2), .04), .7) for i in range(24)), (1.15, rek("kertas", 1.4, .22, .01, .1, 1.3), 1))),
    "mangkok_denting": ("S08 S17", ["piring_goyang"], lambda: rek("piring_goyang", 5.87, .3, .005, .12), lambda: kaca(1.)),
    "mangkok_berantai": ("S17", ["piring_goyang"], lambda: rangkai(2.3, (0, rek("piring_goyang", 2.95, 2.2, .02, .25), 1), (.1, rek("piring_goyang", .55, 2., .02, .4, 1.2), .5)), lambda: rangkai(2.6, *((.05 + 2.1 * (i / 24) ** .8, kaca(rng.uniform(.8, 1.3), .4), rng.uniform(.5, 1)) for i in range(24)))),
    "kereta_mainan": ("S06", ["kereta_lego"], lambda: rek("kereta_lego", 6.2, 2.6, .25, .5), lambda: rangkai(2.4, *((i * .3 + j * .09, ketuk(1.9 - .2 * j, .06, 300, 7000), .8) for i in range(8) for j in range(2)))),
}
for n, (sh, b, asli, tmp) in BARU.items(): j = all(ada(x) for x in b); S[n] = (sh, asli() if j else tmp()); SUMBER[n] = "bank CC0" if j else "SEMENTARA"
baris = []
for n, (sh, x) in S.items():
    x = np.asarray(x, float); assert np.isfinite(x).all() and np.abs(x).max() > .05, n; x = x / np.abs(x).max() * .89
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "libmp3lame", "-b:a", "192k", str(OUT / f"{n}.mp3")], input=x.astype("<f4").tobytes(), check=True)
    w = np.abs(np.fft.rfft(x)) ** 2; pusat = (w * np.fft.rfftfreq(len(x), 1 / SR)).sum() / w.sum(); baris.append((n, sh, f"{len(x) / SR:.2f}", f"{20 * np.log10(np.sqrt((x ** 2).mean())):.1f}", f"{pusat:.0f}", SUMBER[n]))
with open(OUT / "daftar.csv", "w", newline="", encoding="utf8") as f: c = csv.writer(f); c.writerow(("nama", "shot", "detik", "rms_db", "frekuensi_pusat_hz", "sumber")); c.writerows(baris)
[print(*b, sep=" | ") for b in baris]
