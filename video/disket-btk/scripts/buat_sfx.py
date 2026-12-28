"""SFX Disket BTK tanpa BGM (BGM dipilih pemilik di Editor Video): python video/disket-btk/scripts/buat_sfx.py
Rekaman asli CC0 dari tools/post/sfx_cc0; hanya notifikasi HP yang buatan. Waktu = detik VO, mengikuti gerak di build_shots.py."""
import json
import sys
from pathlib import Path

A = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(A.parent / "tools/post")]
import numpy as np  # noqa: E402
from horor import rek, ruang  # noqa: E402
from kit import SR, Proyek, getar, notif, rangkai  # noqa: E402
from sfx_saja import alas, buat  # noqa: E402

P = Proyek(A, "voice over.mp3", 89.808, "disketbtk")


# ---------------------------------------------------------------- bahan
def tebal(x, k=3.):
    """Padatkan bunyi berpuncak tajam supaya ekornya terdengar di speaker HP."""
    return np.tanh(k * x / np.abs(x).max())


def pas(x, d):
    """Buang jeda di awal rekaman supaya puncaknya jatuh tepat di waktu cue, lalu sisakan d detik."""
    i = max(0, int(np.argmax(np.abs(x) > .3 * np.abs(x).max())) - 260)
    y = x[i:i + int(d * SR)].copy()
    n = len(y) // 2
    y[:60] *= np.linspace(0, 1, 60)
    y[-n:] *= np.linspace(1, 0, n)
    return y


def pukul(k=1., d=.17, hi=5000, lo=45):
    return pas(rek("pukul", .73, d + .14, .002, .02, k, lo, hi), d)


def klik(k=1., i=0):
    return tebal(pas(rek("saklar", (.2, .7, 1.2)[i % 3], .3, .002, .02, k), .1), 4.)


def kain(a=1.4, d=.5, k=.85):
    return rek("jaket", a, d, .02, .2, k)


KERTAS = ((13.6, .32), (8.28, .26), (11.4, .3), (17.9, .26), (21.3, .24), (9.3, .24))


def kertas(i=0, k=1., d=None):
    a, n = KERTAS[i % 6]
    return rek("kertas", a, d or n, .008, .1, k)


def logam(k=1., d=.4):
    return rangkai(d, (0, pukul(1.7 * k, .1, 8000, 300), .7), (0, rek("koin", 7.5, d, .002, d * .8, .8 * k, 900, 9000), .8))


def plastik(k=1.):
    """Plastik keras disentuh: klik pendek + benturan kecil."""
    return rangkai(.14, (0, klik(1.3 * k), .8), (.003, pukul(1.9 * k, .07, 7000, 300), .7))


def sereal(d=.3, k=.9):
    return rek("keripik", 7.95, d, .01, d * .5, k, 300, 9000)


def gores(i, d=.26, k=1.):
    return rek("pensil", (10.1, 14.9, 18.9)[i % 3], d, .02, .08, k, 500, 9000)


def geser(i=0, d=.4, k=.6, hi=3500):
    return rek("sikat", (.9, 3.2, 5.0)[i % 3], d, .04, .1, k, 120, hi)


def langkah(k=0):
    return pukul(.5 + .05 * (k % 2), .17, 1800)


def robek():
    """Lembar kalender disobek: gesekan cepat yang makin tajam, lalu kertasnya lepas."""
    return rangkai(.55, *((i * .028, kertas(i, 1.5, .05), .5 + .06 * i) for i in range(8)), (.24, kertas(3, .95), .6))


def tepuk(i):
    """Satu orang bertepuk (rekaman asli), dengan sedikit gema ruang kantor kosong."""
    return ruang(tebal(rek("tepuk_satu", (.75, 1.13, 1.51)[i] - .012, .28, .003, .12), 2.5), .7, .25)


def baca_disket():
    """Drive disket membaca: motor berputar pelan + kepala baca berpindah berkali-kali."""
    r, isi = np.random.default_rng(3), [(0, rek("kipas", 2., 1.75, .15, .3, 1.5, 150, 3000), .28)]
    for a, n in ((.12, 3), (.52, 5), (1.0, 2), (1.3, 4)):
        isi += [(a + i * .052, klik(.62 + .05 * (i % 2), i)[:3500], r.uniform(.55, .9)) for i in range(n)]
    return rangkai(1.8, *isi)


def printer():
    """Printer tua bergetar: badan plastik berderak cepat + gesekan kepala cetak bolak-balik."""
    r, isi = np.random.default_rng(8), []
    for t in np.arange(0, 2.3, .1):
        isi.append((float(t) + r.uniform(0, .015), pukul(1.15 + r.uniform(-.1, .1), .07, 3500, 120), r.uniform(.35, .6)))
    isi += [(i * .46, geser(i, .4, 1.1 if i % 2 else .95, 7000), .8) for i in range(5)]
    return rangkai(2.42, *isi)


def mesin_cetak(d):
    """Mesin cetak koran: ketukan rol berulang + kertas mengalir."""
    isi = [(0, rek("kipas", 1., d, .2, .5, .7, 60, 2500), .5)]
    for i, t in enumerate(np.arange(.02, d - .3, .21)):
        isi += [(float(t), pukul(.55 if i % 2 else .7, .13, 2200), .7 if i % 2 else 1), (float(t) + .1, geser(i, .1, 1.2, 7000), .3)]
    x = rangkai(d, *isi)
    n = np.arange(len(x)) / 44100
    return x * np.interp(n, (0, 2.0, 3.1, d - .5, d), (1, 1, .4, .3, 0))     # kamera pindah ke meja di 38,4-39,5


def malam(a, z, db, kata):
    return alas("jangkrik_malam", a, z, db, kata, "serangga", 9000, 0., 19., .33, 1500)


CUE = [
    # S01-S02 chat dari pembunuh; S03 INNAMAA kering
    (.02, "di-chat", "notif_chat", rangkai(.9, (0, notif((81, 86)), 1), (0, getar(.3), .3)), -8),
    (2.90, "JUJUR", "chat_masuk", notif((81, 86)), -13), (3.98, "file", "chat_masuk", notif((81, 86)), -14),
    # S04 surat, lampu meja; S05 map di papan; S06 arsip
    (9.22, "kasus nyata", "lampu_meja_nyala", klik(.9), -9), (9.42, "kasus nyata", "surat_mendarat", rangkai(.32, (0, kertas(1), 1), (.02, pukul(.8, .12, 1800), .4)), -11),
    *alas("dengung_lampu", 10.4, 12.25, -25, "Sepuluh orang", "dengung_listrik", 6000, 0., 4.2, .8),
    (12.99, "Puluhan tahun", "map_jatuh_di_arsip", tebal(rangkai(.4, (0, pukul(.6, .22, 2600), 1), (.004, kertas(1, .8), .7)), 5.), -4),
    # S07 surat ditempel di papan
    (16.48, "siapa dia", "surat_diangkat", kertas(2), -14), (17.04, "sebelum", "paku_papan", tebal(rangkai(.2, (0, pukul(1.6, .1, 7000, 200), 1), (0, kertas(4, 1., .16), .4))), -9),
    # S08 kalimat Arab: printer bergetar sendiri, cangkir ikut berdering
    (18.16, "Ath-thaabi'atu", "printer_bergetar", printer(), -17), *((t, "al-qahwah", "cangkir_bergetar", logam(1.5, .14), -24) for t in (18.9, 19.6, 20.2)),
    # S09 kotak sereal di bak pikap
    *malam(20.8, 24.5, -27, "malam"), (21.15, "Suratnya", "surat_diselipkan", kertas(3, .9, .5), -12), (22.88, "kotak sereal", "kotak_sereal_diangkat", sereal(.35), -12),
    (23.72, "kotak sereal", "kotak_ditaruh_di_bak", rangkai(.4, (0, pukul(.75, .18, 2500), 1), (.01, sereal(.3), .7), (0, logam(.6, .25), .25)), -8),
    # S10 dibuang pegawai toko
    (25.06, "dibuang", "kotak_diguncang", sereal(.22, 1.1), -14), (25.60, "dibuang", "kotak_dilempar", kain(1.4, .3, 1.3), -14),
    (26.16, "iseng", "masuk_tong_sampah", tebal(rangkai(.6, (0, logam(.5, .5), 1), (0, pukul(.55, .3, 3000), .9), (.03, sereal(.35), .6)), 4.), -9),
    # S11 bongkar tempat sampah
    (26.90, "bongkar", "tutup_tong_dibuka", rangkai(.75, (0, geser(0, .5, .8, 6000), .5), (0, logam(.8, .3), .5), (.60, logam(.55, .15), 1)), -9),
    *((27.72 + i * .29, "tempat sampah", "sampah_dibongkar", rangkai(.32, (0, kertas(i, .85), 1), (.03, rek("keripik", (1.52, 2.15, 7.95)[i % 3], .2, .01, .1, .7, 200, 6000), .6)), -13) for i in range(4)),
    (29.02, "ketemu", "surat_terangkat", rek("kertas", 1.7, .45, .02, .15, 1.05), -9),
    # S12-S13 CCTV
    *alas("dengung_monitor", 30.3, 36.5, -25, "CCTV", "dengung_listrik", 8000, 0., 4.2, 1.15), *((t, "CCTV", "kenop_diputar", klik(.8 + .06 * i, i), -12) for i, t in enumerate((30.9, 31.4, 31.9))),
    (32.62, "jip hitam", "jip_masuk", rek("motor", 1.2, 1.75, .25, .5, .55, 50, 2200), -12), *((34.32 + i * .24, "Orangnya", "langkah_kaki", langkah(i), -18) for i in range(3)), (35.08, "nggak dikenali", "rekaman_dijeda", klik(.7, 1), -9),
    # S14-S16 iklan koran
    (36.52, "iklan koran", "mesin_cetak_koran", mesin_cetak(4.8), -15), (39.62, "kalimat", "jari_di_koran", kertas(2, .8), -17), (39.95, "kalimat", "jari_di_koran", rek("kertas", 11.4, .45, .05, .2, .7), -18),
    (41.62, "Rex, aman", "iklan_dilingkari", rangkai(.76, (0, gores(0, .4), 1), (.36, gores(1, .38, 1.1), 1)), -10),
    (43.34, "bohong", "koran_ditaruh", rangkai(.4, (0, kertas(0, .9), .8), (.1, pukul(.7, .16, 1800), .7)), -9),
    # S17 menunggu: detik jam, kalender disobek
    *((45.10 + i * .8, "menunggu", "detik_jam", rek("jam", (1.2, 2.2)[i % 2], .4, .004, .1, 1.), -15) for i in range(6)), (46.66, "Satu minggu", "kalender_disobek", robek(), -8), (47.68, "Dua minggu", "kalender_disobek", robek(), -8),
    # S18-S20 paket, disket, komputer
    (49.82, "paket datang", "ban_berjalan", rangkai(2.15, (0, rek("kipas", 3., 2.1, .1, .15, .6, 60, 2500), 1), *((i * .17, pukul(.9, .06, 2500, 150), .22) for i in range(12))), -16),
    (51.88, "stasiun TV", "paket_berhenti", pukul(.55, .2, 2000), -9), (52.88, "Di dalamnya", "kardus_dibuka", rangkai(.75, (0, geser(1, .55, .75, 5000), 1), (.05, kertas(5, .6, .3), .7), (.5, pukul(.8, .12, 2000), .6)), -8),
    (55.14, "masukkan", "disket_menyentuh_slot", plastik(.9), -13), (55.24, "masukkan", "disket_meluncur", geser(2, .5, 1.1, 7000), -14), (55.84, "komputer", "disket_terkunci", tebal(rangkai(.22, (0, plastik(.75), 1), (.045, klik(.7, 1), .9))), -5),
    (55.98, "komputer", "disket_dibaca", baca_disket(), -13), *alas("kipas_komputer", 57.4, 61.68, -25, "komputer", "kipas", 4000, 0., 9., 1.),
    # S21-S23 buka file: kipas berhenti tepat sebelum "ini tes"
    (58.20, "terbaca", "klik_mouse", tebal(klik(1.4), 5.), -6), (59.66, "Kamu buka", "klik_mouse", rangkai(.3, (0, klik(1.4), 1), (.13, klik(1.45, 1), .9)), -9), (61.79, "ini tes", "tombol_ditekan", plastik(.8), -11),
    # S24 label kosong; S25 laci katalog
    (63.30, "Nggak ada alamat", "disket_dibalik", rangkai(.45, (0, kain(1.4, .3, 1.2), .3), (.02, plastik(1.1), .7), (.36, plastik(.95), 1)), -10),
    (65.32, "petunjuk", "kartu_dicabut", kertas(3, 1.05, .45), -10), (66.24, "hapus", "laci_ditutup", tebal(rangkai(.95, (0, geser(0, .62, .5, 3000), .2), (.62, pukul(.65, .25, 2600), 1))), -11),
    # S26 tangan berhenti; S27 file jadi kertas, hening, lalu "Dennis"
    (67.62, "satu hal", "lengan_menjulur", kain(2.55, .55, .9), -17), (69.92, "File", "kertas_terangkat", rek("kertas", 1.7, .5, .05, .2, .85), -13), (71.05, "catatan", "kertas_dibalik", kertas(1, .8, .4), -9),
    (73.61, "Dennis", "nama_muncul", tebal(rangkai(.4, (0, plastik(.7), .9), (0, pukul(.42, .35, 900), 1))), -13),
    # S28 buku masih di rak; S29 ruang kosong
    (74.72, "hapus", "buku_ditarik", geser(1, .5, .65, 4000), -11), (75.68, "masih bisa dibaca", "buku_dibuka", rangkai(.6, (0, pukul(.75, .1, 1800), .4), (.03, kertas(2, .8), .8), (.25, kertas(5, .85), .9)), -9),
    *alas("ruangan_kosong", 76.9, 79.8, -21, "tempat dia bikin file", "kipas", 1800, 2., 9., .5),
    # S30 dari dalam mobil; S31 DNA; S32 borgol
    (79.80, "rumahnya", "mesin_mobil_diam", rek("motor", 9., 3.35, .3, .5, .4, 45, 1200), -20), *malam(79.9, 83.2, -29, "rumahnya"),
    (84.84, "cocok", "dna_cocok", ruang(logam(1.6, .5), 1.2, .35), -13),
    *malam(85.7, 87.85, -28, "ditangkap"), *((t, "ditangkap", "borgol_terkunci", tebal(rangkai(.3, (0, logam(1.25 + .1 * i, .25), 1), *((.02 + j * .028, klik(1.5, j), .5) for j in range(4)))), -5 - 2 * i) for i, t in enumerate((86.78, 87.08))),
    # S33 tepuk tangan sendirian, chat baru (loop ke S01)
    *((t, "TEPUK TANGAN", "tepuk_tangan", tepuk(i), -6) for i, t in enumerate((88.10, 88.52, 88.94))), (88.76, "chat baru", "notif_chat", rangkai(.9, (0, notif((81, 86)), 1), (0, getar(.3), .3)), -7),
]
SENYAP = [(6.60, 8.62), (61.70, 61.78), (72.0, 73.60)]                     # INNAMAA, sebelum "ini tes", sebelum "Dennis"
SENYAP_BGM = [[6.6, 8.62], [61.7, 62.68], [72.9, 73.6]]

if __name__ == "__main__":
    buat(P, CUE, SENYAP)
    (P.ho / "sfx/stem.json").write_text(json.dumps({"senyap": SENYAP_BGM, "bgm_db": -15}), encoding="utf-8")
