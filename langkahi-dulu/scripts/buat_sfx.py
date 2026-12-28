"""SFX Langkahi Dulu tanpa BGM (BGM dipilih pemilik di Library editor): python scripts/buat_sfx.py
Rekaman asli CC0 dari tools/post/sfx_cc0; bunyi HP buatan. Waktu = detik VO, mengikuti gerak di shots.py."""
import sys
from pathlib import Path

A = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(A.parent / "tools/post"), str(A / "scripts")]
import numpy as np  # noqa: E402
from horor import rek, ruang  # noqa: E402
from kit import SR, Proyek, luruh, noise, notif, pita, rangkai  # noqa: E402
from sfx_saja import alas, buat  # noqa: E402
from waktu_vo import DUR  # noqa: E402

P = Proyek(A, "vo.mp3", DUR, "langkahidulu")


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


def gores(i, d=.26, k=1.):
    return rek("pensil", (10.1, 14.9, 18.9)[i % 3], d, .02, .08, k, 500, 9000)


def tepuk_asli(i):
    """Rekaman asli: satu tepukan jelas (Kamu) + dua tepukan lain yang sedikit telat."""
    a = (.75, 1.13, 1.51, 1.89, 2.28, 2.65, 3.03, 3.41, 3.79)
    q = lambda k, n: tebal(rek("tepuk_satu", a[k] - .012, .26, .003, .12, n), 2.5)
    return rangkai(.32, (0, q(3 * i, 1.), 1), (.022, q(3 * i + 1, .9), .5), (.043, q(3 * i + 2, 1.1), .4))


def malam(a, z, db, kata):
    return alas("jangkrik_malam", a, z, db, kata, "serangga", 9000, 0., 19., .33, 1500)


CUE = [
    # S01-S04 dilarang nikah, melangkahi ibu
    (.42, "ngelarang", "tangan_menghadang", kain(5.05, .4, .9), -14), (2.50, "mayat", "tunjuk_lantai", kain(2.55, .3, 1.), -15), (2.60, "mayat", "ketuk_lantai", pukul(.6, .2, 1800, 60), -13),
    (5.38, "melangkah", "kaki_melangkahi", kain(1.4, .5, .85), -12), (6.12, "jenjang", "langkah_kaki", langkah(0, True), -10), (7.02, "serius", "langkah_kaki", langkah(1, True), -11),
    # S05-S08 warisan kakek, motor, tabrak
    (7.55, "Kakek", "kopi_diseruput", rek("tuang", 1.12, .34, .06, .12, 1.7, 700, 9000), -13), (8.35, "belum mati", "cangkir_ditaruh", kaca(1., .2), -15),
    (10.24, "DP", "cap_lunas", tebal(rangkai(.3, (0, pukul(.8, .2, 2600, 60), 1), (.005, rek("kertas", 8.28, .2, .004, .1, 1.), .5)), 5.0), -9),
    (11.58, "motornya", "motor_menyala", rek("motor", .35, 1.84, .03, .1, 1.), -13), (12.72, "kakeknya", "motor_ngebut", rek("motor", 1.2, .74, .05, .02, 1.45), -8),
    (13.46, "tabrak", "tabrakan", tebal(rangkai(.55, (0, pukul(.5, .4, 3500, 40), 1), (.01, logam(.8, .5), .6), (.16, pukul(.8, .2, 5000), .4)), 6.0), -2),
    # S09-S12 umur ayah, katering
    *((14.2 + i, "seminggu lagi", "detik_jam", rek("jam", 2.23, .2, .004, .1, 1.), -17) for i in range(3)),
    (17.10, "ngamuk", "gebrak_tembok", tebal(pukul(.62, .22, 3000, 60), 5.0), -12), *((t, "ngamuk", "gebrak_tembok", tebal(pukul(.7, .16, 3000, 60), 5.0), -14) for t in (17.34, 17.58)),
    (18.20, "katering", "pintu_dibuka", tebal(rek("pintu", 2.22, .5, .01, .2, 1.05)), -11), (18.52, "katering", "kardus_ditumpuk", rangkai(.3, (0, pukul(.7, .14, 1800), 1), (.09, pukul(.8, .12, 1800), .6)), -12),
    (19.90, "besok", "kotak_dipegang", rek("kertas", 11.4, .3, .01, .12, 1.), -14),
    # S13-S15 cerai
    (20.98, "minta cerai", "surat_disodorkan", tebal(rek("kertas", 1.7, .4, .01, .12, 1.1), 4.0), -9), (23.38, "cerai", "papan_dicoret", gores(0, .24, 1.), -10),
    (25.66, "mati", "tanda_centang", rangkai(.24, (0, klik(1.), .7), (0, gores(1, .2, 1.2), 1)), -8), *((25.70 + t, "mati", "lampu_korslet", rek("dengung_listrik", .5, .09, .004, .04, 1.4, 200, 9000), -15) for t in (0., .2, .4)),
    # S16-S18 dokter
    *((26.6 + i, "dokter bilang", "detik_jam", rek("jam", 2.23, .2, .004, .1, 1.), -19) for i in range(3)),
    (29.62, "peluk", "pelukan", rangkai(.42, (0, kain(5.05, .4, .9), 1), (.05, pukul(.6, .14, 1200, 60), .8)), -9), (31.92, "sisanya", "hp_diangkat", kain(2.55, .25, 1.), -18), (32.40, "transfer", "transfer_berhasil", notif((79, 84)), -9),
    # S19-S22 arwah istri
    *malam(33.18, 38.3, -25, "tiap malam"), (33.55, "arwah", "angin_dingin", rek("angin", 41., 1.5, .4, .6, 1., 200, 4000), -17), (35.05, "malam", "pintu_berderit", rek("pintu", 6.3, .6, .1, .2, .7), -17),
    (37.66, "bunuh lagi", "bantal_diayun", kain(1.4, .22, 1.2), -13), (37.88, "bunuh lagi", "bantal_mendarat", tebal(rangkai(.4, (0, pukul(.45, .3, 1300, 45), 1), (.01, kain(5.05, .35, .8), .6)), 4.0), -4), (38.00, "bunuh lagi", "arwah_buyar", rek("angin", 48., .75, .02, .5, 1.6, 500, 7000), -13),
    # S23-S25 makam mertua
    (39.45, "pemakaman", "angin_makam", rek("angin", 30., 1.2, .3, .5, .9, 150, 3500), -19), *((40.82 + i * .31, "nangis paling kenceng", "sesenggukan", rek("tuang", 1.12, .2, .05, .08, 1.3, 500, 6000), -18) for i in range(4)),
    (43.46, "satu", "tanah_longsor", rangkai(.5, (0, tanah(.45, .4), 1), (.05, pukul(.45, .25, 1000, 40), .7)), -8),
    # S26-S29 mayat bangun, sekop
    *malam(44.2, 47.6, -26, "dikubur"), (45.54, "bangun", "mayat_bangun", rangkai(.45, (0, tanah(.4, .5), .7), (.06, kain(5.05, .35, .9), 1), (.14, pukul(.5, .2, 1400, 50), .8)), -5),
    (46.55, "masih hidup", "tangan_melambai", kain(7.2, .3, 1.), -18), (48.46, "sekop", "sekop_diayun", rek("angin", 48., .3, .12, .06, 2.2, 600, 9000), -11), (48.76, "sekop", "pukulan_sekop", tebal(rangkai(.45, (0, pukul(.6, .25, 4000, 50), .9), (0, logam(.6, .45), 1)), 6.0), -3),
    (50.20, "capek gali", "lap_keringat", kain(7.2, .35, .9), -17), (51.10, "gali", "sekop_ditancap", sekop(.9), -12),
    # S30-S32 kanibul dan kulkas
    *((52.0 + i * .9, "susah lupa", "bingkai_diusap", rek("sikat", 4.2, .28, .05, .1, .9, 500, 7000), -20) for i in range(3)), (53.95, "mantan", "air_mata_netes", rek("gelembung", 0.189, .14, .004, .06, 1.6, 500, 9000), -16),
    (55.20, "buka kulkas", "kulkas_dibuka", tebal(rangkai(.5, (0, pukul(.8, .14, 1600, 70), 1), (.05, rek("pintu", 2.22, .4, .02, .15, 1.2), .5)), 4.0), -8), (55.45, "kulkas", "dengung_kulkas", rek("kipas", 2., 1.3, .1, .3, .55, 60, 1800), -18),
    # S33-S35 restoran
    *alas("panci_mendidih", 56.9, 61.5, -21, "restoran", "air_mendidih", 7000, 1.), (57.95, "bintang lima", "sendok_diketuk", logam(1.2, .25), -15), (58.40, "bintang lima", "tutup_panci_bergetar", rangkai(.3, *((i * .08, logam(1.4, .1), .5 + .15 * i) for i in range(3))), -17),
    (60.05, "bintang satu", "kertas_diremas", rek("kertas", 13.6, .45, .02, .15, 1.), -11), (60.78, "dimasak", "tutup_panci_dibuka", tebal(logam(.75, .65), 4.), -5), (60.95, "dimasak", "kuah_mendidih", rek("air_mendidih", 3., .6, .03, .2, .7, 100, 7000), -12),
    # S36-S38 dikejar di hutan
    *malam(61.6, 66.7, -26, "kabur"), *((61.72 + i * .37, "kabur", "lari_injak_daun", rangkai(.18, (0, langkah(i), .7), (0, rek("keripik", (1.52, 2.15, 7.95)[i % 3], .16, .01, .08, .6, 200, 5000), .6)), -14 if i % 2 == 0 else -16) for i in range(10)),
    (63.30, "ngejar", "garpu_pisau_beradu", logam(1.05, .4), -9), (64.35, "marah", "garpu_pisau_beradu", logam(.95, .4), -11), (66.10, "alot", "buku_dibalik", rek("kertas", 1.7, .34, .02, .12, .9), -8),
    # S39-S42 disuruh milih, didorong
    *((66.95 + i * .85, "nyuruh milih", "detak_jantung", tebal(rek("jantung", .93, .6, .01, .2, 1.3, 90, 1500)), -16) for i in range(6)), (67.28, "milih", "lengan_menunjuk", kain(2.55, .25, 1.1), -16),
    (72.02, "dorong", "ayun_dorong", kain(1.4, .14, 1.4), -13), (72.14, "dorong", "didorong", tebal(rangkai(.35, (0, pukul(.55, .24, 2200, 50), 1), (.01, kain(5.05, .3, 1.), .6)), 5.0), -7), (72.34, "dorong", "nabrak_pembunuh", tebal(pukul(.7, .18, 1600, 60), 4.0), -8),
    # S43 tepuk tangan bareng
    *((72.94 + i * .417, "tepuk tangan dong", "tepuk_tangan", tepuk_asli(i), -7) for i in range(3)),
    (72.94, "tepuk tangan dong", "tepuk_rombongan", rek("tepuk_ramai", 2.10, 1.0, .004, .15), -12),
]
SENYAP = []

if __name__ == "__main__":
    buat(P, CUE, SENYAP)
