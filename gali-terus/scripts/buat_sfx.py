"""SFX Gali Terus tanpa BGM (BGM milik pemilik channel): python scripts/buat_sfx.py

Rekaman asli CC0 dari tools/post/sfx_cc0. Yang buatan: bip monitor & notifikasi HP (aslinya memang digital) dan tepuk tangan.
Waktu = detik VO, mengikuti gerak di anim.py dan reveal di waktu_vo.py.
Keluaran: postproduction/capcut_handoff/sfx/*.mp3 dan sfx_semua_galiterus.wav (taruh di 0:00)."""
import sys
from pathlib import Path

A = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(A.parent / "tools/post"), str(A / "scripts")]
import numpy as np  # noqa: E402
from buat_sub import P  # noqa: E402
from horor import rek, ruang  # noqa: E402
from kit import SR, luruh, noise, notif, pita, rangkai  # noqa: E402
from sfx_saja import alas, buat, kunyah_batu  # noqa: E402,F401


# ---------------------------------------------------------------- bahan
def pukul(k=1., d=.17, hi=5000, lo=45):
    return rek("pukul", .73, d, .002, d * .5, k, lo, hi)


def sekop(k=1.):
    """Mata sekop masuk tanah: gesekan kasar + benturan rendah."""
    return rangkai(.5, (0, rek("kertas", 1.7, .4, .01, .15, .5 * k, 100, 4500), 1), (.02, pukul(.5 * k, .16, 1800), .7))


def tanah(d=.4, k=.4):
    return rek("keripik", 7.95, d, .02, d * .5, k, 60, 2400)


def langkah(k=0, kayu=False):
    return pukul((.62 if kayu else .5) + .05 * (k % 2), .17, 3000 if kayu else 1500)


def klik(k=1.):
    return rek("saklar", .2, .14, .002, .06, k)


def kain(a=1.4, d=.5, k=.85):
    return rek("jaket", a, d, .02, .2, k)


def kaca(k=1., d=.3):
    """Kaca/porselen diketuk: benturan tinggi pendek + dering logam tipis."""
    return rangkai(d, (0, pukul(2.2 * k, .08, 9000, 500), 1), (.004, rek("koin", 7.5, d - .02, .002, d * .7, 1.35 * k, 2200, 13000), .35))


def logam(k=1., d=.4):
    return rangkai(d, (0, pukul(1.7 * k, .1, 8000, 300), .7), (0, rek("koin", 7.5, d, .002, d * .8, .8 * k, 900, 9000), .8))


def tebal(x, k=3.):
    """Padatkan bunyi yang hanya punya satu puncak tajam, supaya ekornya terdengar di speaker HP."""
    return np.tanh(k * x / np.abs(x).max())


def bip(d=.09, f=990):
    u = np.arange(int(d * SR)) / SR
    return np.sin(2 * np.pi * f * u) * np.minimum(1, np.minimum(u / .004, (d - u) / .012).clip(0))


def tepuk(k=0):
    """Satu tepukan tangan satu orang."""
    x = pita(noise(.11), 620 + 60 * (k % 2), 3400) * luruh(int(.11 * SR), 42, .001)
    return rangkai(.13, (0, x, 1), (.006, pukul(.95 + .05 * (k % 2), .07, 2200, 150), .5))


def pompa(d=.62, buang=False):
    """Napas mesin: desis angin yang mengembang lalu mengempis."""
    x = rek("angin", 48., d, d * .45, d * .4, 1.3 if not buang else .9, 250, 3200)
    return rangkai(d + .05, (0, x, 1), (d - .06, rek("saklar", .78, .08, .002, .04, .7, 200, 5000), .25))


def jangkrik(a, z, db, kata):
    return alas("jangkrik_malam", a, z, db, kata, "serangga", 9000, 0., 19., .33, 1500)


def gores(i, d=.26, k=1.):
    return rek("pensil", (10.1, 14.9, 18.9)[i % 3], d, .02, .08, k, 500, 9000)


CUE = [
    # S01-S05 halaman belakang: gali malam-malam
    *jangkrik(0, 7.4, -26, "malam"), *((t, "gali lubang", "sekop_menggali", sekop(1 - .04 * i), -8 - 2 * i) for i, t in enumerate((.48, 1.64, 2.80))),
    *((t, "gali lubang", "tanah_dilempar", tanah(), -15) for t in (1.04, 2.20)),
    (6.62, "aja", "baju_menegang", kain(2.55, .3, 1.), -17),
    (7.72, "terus!", "terpal_tersingkap", rangkai(.62, (0, kain(5.05, .55, .7), 1), (.02, rek("kertas", 13.6, .4, .01, .2, .6, 150, 6000), .5)), -8),
    (8.10, "terus!", "karpet_berat", pukul(.6, .28, 2000, 80), -11),
    *((t, "mendapatkan", "tepuk_tangan_kotor", tepuk(i), -16) for i, t in enumerate((9.65, 10.04, 10.42))),
    *jangkrik(8.6, 12.05, -27, "malam"), (10.86, "peristirahatan", "tanah_berguguran", tanah(.45, .35), -16),
    # S06-S09 poster, polisi, lapak rongsok
    (13.68, "hilang", "poster_ditempel", rangkai(.3, (0, rek("kertas", 8.28, .26, .004, .1, 1.), .9), (.01, pukul(.8, .1, 3000), .6)), -7),
    (14.50, "Polisi", "seragam_bergerak", kain(7.2, .35, .9), -18),
    (18.36, "kamu ambil", "gantungan_bergeser", rek("sikat", 4.2, .3, .03, .1, 1.3, 1200, 11000), -18),
    (19.62, "rongsok", "gantungan_disibak", rangkai(.42, (0, rek("sikat", 2.2, .28, .01, .08, 1.5, 1500, 12000), .8), (0, kain(5.83, .4, 1.), .7)), -9), (19.98, "rongsok", "lampu_sorot", klik(.9), -9),
    # S11 sepi, S12-S15 kencan di makam
    *((t, "sepi", "detik_jam", rek("jam", 2.23, .2, .004, .1, 1.), -14) for t in (22.75, 23.75)), *jangkrik(24.38, 31.1, -26, "pacaran"),
    (27.96, "bawa bunga", "buket_dipegang", rek("kertas", 11.4, .35, .01, .12, 1.1), -12),
    (30.36, "tempat", "nisan_naik", rangkai(.55, (0, rek("sikat", .2, .4, .02, .1, .4, 80, 1800), .7), (.26, pukul(.42, .26, 1400, 35), 1)), -7),
    (30.52, "tempat", "lilin_menyala", rek("kertas", 21.3, .22, .01, .12, 1.6, 1500, 12000), -16),
    # S16-S18 petak umpet, coretan hari, lemari
    *((31.40 + i * .588, "yatim piatu", "jari_mengetuk", pukul(1.1, .08, 3500, 150), -23) for i in range(3)),
    *((33.46 + i * .172, "petak umpet", "kapur_dicoret", gores(i, .15, 1.1), -15) for i in range(11)), *((33.55 + i * .345, "petak umpet", "detik_jam", rek("jam", 2.23, .14, .003, .06, 1.15), -17) for i in range(6)),
    *((t, "belum ada", "lemari_bergerak", rangkai(.2, (0, pukul(.8, .1, 2500), 1), (.07, pukul(.85, .1, 2500), .7)), -13) for t in (36.45, 37.04)),
    (37.52, "nyariin", "pintu_lemari_berderit", tebal(rek("pintu", 2.22, .8, .01, .2, .85)), -8),
    # S19-S22 rumah sakit: monitor teratur, melambat, lalu datar
    *((38.75 + i * .33, "punya anak lagi", "langkah_kaki", langkah(i, True), -18) for i in range(3)),
    *((t, "bayi saya", "bip_monitor", bip(), -20) for t in (39.10, 40.00, 40.90, 41.80, 42.70)), *((t, "dokter menjawab", "bip_monitor", bip(), -19) for t in (43.80, 45.00)),
    (45.92, "selamat", "monitor_datar", ruang(bip(.70, 940), .22, .15), -17), (45.92, "selamat", "selimut_tersingkap", kain(5.05, .45, .9), -8),
    # S25-S28 alat napas Kakek
    *((52.80 + i * 1.35, "alat bantu napas", "mesin_napas", pompa(), -16) for i in range(4)), *((53.48 + i * 1.35, "alat bantu napas", "mesin_napas_buang", pompa(.5, True), -19) for i in range(4)),
    (57.52, "baterai HP", "baterai_lemah", notif((79, 72)), -14),
    (58.50, "2%", "steker_dicabut", tebal(rangkai(.3, (0, pukul(1.2, .09, 6000, 200), 1), (.10, klik(1.2), .7), (.17, pukul(.9, .1, 4000, 120), .5))), -6), (58.84, "2%", "mesin_napas_mati", rek("ketel", 30., .5, .01, .4, .5, 120, 2500), -15),
    # S29-S32 toples & kopi Lebaran
    (59.86, "toples dapur", "toples_ditaruh", rangkai(.3, (0, pukul(.75, .16, 2500), .9), (0, kaca(.8), .5)), -9),
    *((60.75 + i * .22, "toples dapur", "tutup_ditepuk", kaca(1.1, .16), -17) for i in range(3)),
    (62.26, "Lebaran", "kopi_diseruput", rek("tuang", 1.12, .38, .06, .12, 1.7, 700, 9000), -13), (63.10, "tamu malah muji", "cangkir_ditaruh", kaca(1.2, .22), -13),
    *((65.10 + i * .714, "di hati semua orang", "tepuk_dada", pukul(.85, .11, 2000, 140), -21) for i in range(4)),
    (68.86, "lambung", "toples_berputar", rangkai(.5, (0, rek("sikat", 6.4, .34, .02, .1, 1.1, 700, 9000), .7), (.30, kaca(.9, .2), 1)), -8),
    # S33-S37 makan malam
    *((t, "ngurus keluarga", "garpu_pisau_diketuk", logam(1.25, .24), -13) for t in (70.41, 71.04)),
    *((72.50 + i * .417, "pulang telat", "langkah_mengendap", langkah(i, True), -16) for i in range(4)), (73.30, "pulang telat", "lantai_berderit", rek("pintu", 6.3, .5, .03, .2, .7), -15),
    (75.22, "dingin", "sentuh_tudung", logam(.95, .3), -14), *alas("angin_dingin", 75.70, 77.55, -20, "dingin", "angin", 4000, 41.),
    (77.86, "masih", "meja_bergetar", rangkai(.32, *((i * .085, kaca(1.3, .1), .6 + .13 * i) for i in range(4))), -14),
    (78.20, "teriak-teriak", "tudung_terangkat", tebal(logam(.8, .75), 4.), -8), (78.50, "teriak-teriak", "cincin_berputar", rek("koin", .16, .6, .01, .3, 1.3, 1500, 13000), -13),
    # S38-S42 hutan
    *jangkrik(79.24, 83.85, -25, "hutan"), *((79.45 + i * .333, "kabur ke hutan", "injak_daun", rangkai(.24, (0, langkah(i), .7), (0, rek("keripik", (1.52, 2.15, 7.95)[i % 3], .2, .01, .1, .55, 200, 5000), .6)), -15) for i in range(8)),
    (80.95, "hutan", "ranting_patah", rek("keripik", 1.50, .16, .002, .08, .8, 400, 9000), -11), (82.70, "takut", "detak_jantung", tebal(rek("jantung", .93, .75, .01, .2, 1.3, 90, 1500)), -17),
    (86.24, "sendirian", "daun_runtuh", rangkai(.72, (0, rek("keripik", 7.9, .5, .02, .25, .55, 200, 7000), 1), (.05, rek("kertas", 17.9, .4, .02, .2, .7, 300, 8000), .6), (.34, pukul(.4, .3, 900, 35), .8)), -6),
    (86.88, "sendirian", "tanah_berguguran", tanah(.28, .4), -14),
    *((t, "tepuk tangan dong", "tepuk_tangan", tepuk(i), -8) for i, t in enumerate((87.37, 87.67, 87.97))),
]
SENYAP = [(20.40, 22.25), (46.90, 49.55), (50.30, 52.50)]        # INNAMAA dan kalimat Arab kering

if __name__ == "__main__":
    buat(P, CUE, SENYAP)
