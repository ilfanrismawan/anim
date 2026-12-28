"""BGM gelap + SFX Tukang Ledeng: python scripts/buat_audio.py

BGM dari resep channel (tools/post/horor.py), SFX dari rekaman CC0 di tools/post/sfx_cc0. Waktu dalam detik VO, mengikuti
gerak di build_shots.py / build_shots_b.py. Keluaran di postproduction/capcut_handoff: bgm_tukangledeng.mp3, sfx/*.mp3,
sfx/sfx_cues.csv, sfx/stem.json, sfx_semua_tukangledeng.wav. Tidak ada bunyi yang menggambarkan isi saluran atau korban."""
import json
import sys
from pathlib import Path

A = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(A.parent / "tools/post"), str(A / "scripts")]
import numpy as np  # noqa: E402
from buat_sub import P  # noqa: E402
from horor import Horor, _muat, rek, ruang  # noqa: E402
from kit import SR, N, rangkai  # noqa: E402
from sfx_saja import alas, buat  # noqa: E402

# INNAMAA; "Itu manusia"; setelah "Lima belas"; "ayam goyeng" kedua
SENYAP = [(34.50, 35.95), (55.50, 56.78), (66.62, 68.60), (77.62, 79.28)]
SENYAP_BGM = [(34.50, 35.95), (55.50, 56.78), (65.40, 68.60), (77.00, 79.28)]


# ---------------------------------------------------------------- bahan SFX
def tetes(i=0, k=1.):
    """Satu tetes air."""
    return rek("gelembung", (.10, 1.45, 4.25, 6.95)[i % 4], .26, .004, .12, k, 120, 9000)


def tetes_seng(i=0):
    """Tetes jatuh ke ember seng: tetes + denting logam tipis."""
    return rangkai(.42, (0, tetes(i, 1.1), .8), (.004, rek("koin", 18.56, .38, .002, .3, .62, 500, 6000), .5))


def besi(d=.7, k=.55):
    """Tutup besi mendarat di bibir saluran."""
    return ruang(rangkai(d, (0, rek("pukul", .73, .3, .002, .15, k, 60, 5000), 1), (.004, rek("koin", 18.56, d - .01, .002, .4, .33, 250, 4500), .45)), .7, .25)


def geser_besi(d=.9, k=.42):
    """Tutup besi berat digeser di batu."""
    return rek("sikat", 9.55, d, .08, .2, k, 90, 2600)


def langkah(k=0, kayu=False):
    return rek("pukul", .73, .17, .002, .08, (.62 if kayu else .5) + .05 * (k % 2), 45, 3000 if kayu else 1500)


def jalan(T_, db, kata, kayu=False, turun=0.):
    T_ = list(T_)
    return [(float(t), kata, "langkah_kaki", langkah(i, kayu), db - turun * i / max(1, len(T_) - 1)) for i, t in enumerate(T_)]


def kertas(i=0, k=1., d=None):
    a, n = ((13.6, .32), (8.28, .26), (11.4, .3), (17.65, .26), (21.3, .24), (9.25, .24))[i % 6]
    return rek("kertas", a, d or n, .006, .08, k)


def klik(k=1.):
    return rek("saklar", .27, .14, .002, .06, k)


DERING = ((.27, 1.60), (6.50, 7.79), (12.79, 14.17), (19.04, 20.40))       # awal pukulan, lonceng mulai meredup (telepon_putar.mp3)


def dering(i, d=.42, ekor=.5):
    """Satu dering Socotel S63 dipendekkan: pukulan asli sepanjang d, disambung redup asli lonceng yang sama."""
    a, z = DERING[i % 4]
    x = _muat("telepon_putar")
    p, q, n = (int(v * SR) for v in (d, ekor, .03))
    u = np.linspace(0, 1, n)
    y = np.r_[x[int(a * SR):int(a * SR) + p], x[int(z * SR) + n:int(z * SR) + q]].copy()
    y[p - n:p] = y[p - n:p] * np.cos(u * np.pi / 2) + x[int(z * SR):int(z * SR) + n] * np.sin(u * np.pi / 2)
    y[-int(.12 * SR):] *= np.linspace(1, 0, int(.12 * SR))
    return y / np.abs(x).max()


def dering_ganda(k=0):
    """Pola dering Inggris: dua kali pendek (0-0,42 dan 0,58-1,0), sama dengan getar gagang di S08."""
    return rangkai(1.46, (0, dering(2 * k), 1), (.58, dering(2 * k + 1, ekor=.46), 1))


pena = lambda a, d, k=1.: rek("pensil", a, d, .02, .06, k, 300, 9000)
air_pipa = lambda d, k=.7: ruang(rek("tuang", 2.4, d, .15, .3, k, 80, 2600), .6, .35)

CUE = [
    # S01-S02 saluran dibuka
    (.02, "buka", "tutup_besi_digeser", geser_besi(.85), -10), (.95, "mampet", "air_menggenang", rangkai(.9, (0, tetes(2, .5), 1), (.42, tetes(1, .42), .8)), -11),
    (2.10, "daging", "gema_sumur", ruang(tetes(3, .75), 1.2, .5), -13),
    # S03 pintu penghuni, S04 kloset
    (3.12, "Salah satu", "pintu_berderit", rek("pintu", 2.2, .75, .02, .2, .8), -14), (4.68, "santai", "kain_bahu", rek("jaket", 5.05, .4, nada_=.85), -18),
    (5.76, "Paling", "tuas_kloset", klik(.75), -12), (6.22, "ayam", "jatuh_ke_air", rangkai(.5, (0, tetes(1, .6), 1), (.01, rek("tuang", 1.5, .4, .004, .3, .9, 200, 6000), .5)), -9),
    # S05 menoleh, S06 enam jendela menyala
    (8.55, "ini", "kain_menoleh", rek("jaket", 2.55, .4, nada_=.85), -18), *((10.45 + i * .30, "siapa yang buang", "lampu_jendela", klik(.72 + .03 * i), -13) for i in range(6)),
    *alas("angin_malam", 10.2, 14.5, -24, "siapa", "angin", 3500, 48.0),
    # S07 van, S08 telepon berdering
    (12.95, "kasus nyata", "mesin_van", rek("motor", 1.0, 1.7, .25, .5, .5, 45, 1600), -17), *((14.60 + i * 1.55, "London, 1983", "telepon_berdering", dering_ganda(i), db) for i, db in ((0, -17), (1, -19))),
    # S09 datang membawa kotak alat, S10 mengetuk pintu kamar mandi
    *jalan([17.61 + (.5 + i) / 1.8 for i in range(5)], -15, "tukang ledeng"), *((17.61 + (.5 + i) / 1.8 + .03, "dipanggil", "kotak_alat_goyang", rek("koin", 12.1, .16, .003, .1, .6, 500, 6000), -21) for i in (0, 2, 4)),
    *((20.68 + i * .32, "pengen cepat", "ketuk_pintu", rek("pukul", .73, .13, .002, .06, 1.25, 120, 4500), -15) for i in (0, 1, 2, 4, 5)),
    # S11 menulis surat
    (22.42, "menulis surat", "pena_di_kertas", rangkai(2.48, (0, pena(.1, 1.3), 1), (1.36, pena(11.95, 1.1), 1)), -15), (24.98, "protes", "pena_diangkat", kertas(4, .9), -18),
    # S12 gelap, tutup dipasang, pulang
    (26.25, "gelap", "lampu_dinding", klik(.85), -11), (26.50, "Jadi", "tutup_besi_mendarat", besi(), -9), (26.95, "diperiksanya", "kotak_alat_diangkat", rek("koin", 7.35, .3, .004, .2, .55, 400, 6000), -17),
    *jalan([27.25 + (.5 + i) / 1.9 for i in range(3)], -15, "besoknya", turun=5),
    # S13 kalimat Arab: ember menari mengikuti tetes
    *((28.83 + i * .47 + .30, "الدلو (ember)", "tetes_ke_ember", tetes_seng(i), -12) for i in range(5)), *((t, "malam", "langkah_kaki", langkah(i), -19) for i, t in enumerate((29.83, 30.78))),
    # S14 pagi, tutup dibuka lagi
    (32.86, "buka lagi", "tutup_besi_digeser", geser_besi(1.0, .45), -9),
    # S16 bersih, S17 malam: ada yang mengambil
    (36.72, "hilang", "air_jernih", rangkai(.7, (0, tetes(0, .9), 1), (.36, tetes(3, 1.05), .7)), -11), (38.32, "membersihkan", "gembok_goyang", rek("koin", 5.55, .3, .003, .2, .75, 700, 8000), -7),
    *alas("angin_malam", 40.0, 43.5, -21, "semalam", "angin", 3500, 63.0), *((t, "diam-diam", "air_diaduk", rangkai(.5, (0, tetes(i, .55), 1), (.2, tetes(i + 1, .48), .6)), -15) for i, t in enumerate((41.30, 42.78))),
    # S18 senter ke pipa, S19 naik lewat pipa, S20 loteng
    (43.70, "masih ada", "senter_nyala", klik(1.15), -11), *((t, "satu pipa", "tetes_bergema", ruang(tetes(i, .85), 1.3, .5), -14) for i, t in enumerate((44.62, 45.40))),
    (46.35, "nyambungnya", "pipa_dirambat", air_pipa(1.95), -18), (49.93, "atas", "lampu_loteng", klik(.7), -7),
    # S21 telepon umum, S22 coret "ayam"
    (50.86, "telepon", "gagang_diangkat", rangkai(.3, (0, klik(.8), 1), (.09, rek("pukul", .73, .12, .002, .06, 1.5, 200, 6000), .5)), -10), (51.80, "polisi", "kabel_gagang", rek("jaket", 5.05, .35, nada_=1.1), -20),
    (52.62, "Sisanya", "kertas_formulir", kertas(0, .9), -13), (54.62, "bukan ayam", "pena_mencoret", pena(5.55, .40, .8), -6),
    # S24 pintu loteng, S25 tetangga
    (57.40, "di atas", "lantai_kayu", rek("pintu", 6.3, .55, .02, .25, .6), -17), (59.60, "nggak terlalu", "kain_bahu", rek("jaket", 5.85, .4, nada_=.9), -17),
    # S26 langkah di tangga, S27 polisi membungkuk
    *((60.64 + 1.76 * u, "menunggu dia pulang", "langkah_tangga", langkah(i, True), db) for i, (u, db) in enumerate(((.0, -17), (.33, -14), (.66, -11), (.97, -9)))),
    (63.12, "tanya", "kursi_kayu", rek("pintu", 11.25, .5, .02, .2, .7), -17),
    # S28 pena menulis lalu berhenti di "Lima"
    (65.46, "Dia jawab", "pena_di_kertas", pena(2.5, .94), -11),
    # S30 rumah lama, S31 turun lewat pipa
    *alas("angin_rumah_kosong", 68.7, 72.4, -20, "halaman", "angin", 3000, 41.0), (69.75, "punya", "pintu_kosong", ruang(rek("pintu", 2.2, .75, .02, .25, .62), 1.0, .4), -18),
    (72.60, "lewat saluran", "pipa_ke_bawah", air_pipa(1.45, .6), -15), (74.10, "saluran", "tetes_bergema", ruang(tetes(2, .7), 1.2, .5), -12),
    # S32 bertemu, S34 surat dan cangkir
    *jalan([74.58 + (.5 + i) / 1.6 for i in range(1)], -15, "ketemu"), (75.75, "orangnya", "kain_menoleh", rek("jaket", 2.55, .35, nada_=.85), -18),
    (79.42, "Surat protes", "kertas_surat", kertas(2, .85), -12), (81.36, "menulis", "pena_diletakkan", rangkai(.25, (0, klik(1.3), .6), (.05, rek("pukul", .73, .09, .002, .05, 2., 400, 8000), .6)), -9),
    # S35 map arsip, S36 sel
    (82.14, "Namanya", "map_arsip", rangkai(.6, (0, kertas(3, .8), .7), (.3, kertas(1, .75), 1)), -11), (84.18, "dihukum", "pintu_besi_berayun", rek("pintu", 8.2, .45, .03, .1, .5, 60, 4000), -13),
    (84.72, "seumur hidup", "pintu_sel_menutup", ruang(rangkai(.8, (0, rek("pintu", 11.97, .6, .003, .3, .55, 45, 5000), 1), (.0, rek("koin", 18.56, .7, .002, .5, .36, 250, 5000), .5)), 1.8, .4), -9),
    (87.18, "mati", "lampu_padam", klik(.6), -9),
    # S37 surat datang, terseret, tutup terbuka lagi (menyambung ke S01)
    (88.35, "ketahuannya", "surat_jatuh", kertas(2, .8), -13), (89.18, "gara-gara", "surat_mendarat", kertas(1, .9), -12), (90.32, "protes", "surat_terseret", kertas(0, .85), -17),
    (90.58, "sendiri", "tutup_besi_digeser", geser_besi(.95), -17),
]


def musik():
    m = Horor(P.dur)
    m.bed(0, 10.10, .9)                                                         # pembuka: motif + detak jam
    m.dengung(10.10, 12.85, 55, .02, .07)                                       # siapa yang buang?
    m.bed(12.93, 25.40, .8, tik=False, mulai=2)                                 # kasus nyata, siang
    m.lapis(25.40, 29.0, (38, 53, 57, 60), .09, 1.0, .8), m.sub(26.50, .10)     # malam turun
    m.dengung(28.83, 31.55, 36.7, .05, .05)                                     # kalimat Arab: ruang untuk tetes
    m.lapis(31.60, 34.48, (46, 53, 58, 62), .08, .6, .1), m.riser(34.46, 1.3, .03), m.kilap(33.2, 34.46, .010)
    m.sub(36.13, .12), m.bed(36.13, 43.55, .9, denyut=True, mulai=0)            # dagingnya hilang
    m.bed(43.63, 49.80, 1., denyut=True, mulai=4), m.riser(49.90, 1.6, .035), m.dengung(46.1, 49.90, 55, .01, .05)
    m.sub(49.93, .16), m.lapis(49.93, 51.6, (33, 52, 57, 61), .09, .05, .8)     # lampu loteng
    m.bed(50.79, 55.20, .85, mulai=6), m.kilap(54.0, 55.45, .012), m.dengung(53.0, 55.46, 55, .01, .05)
    m.sub(56.81, .10), m.bed(56.81, 60.60, .7, tik=False, mulai=2)              # tetangga
    m.dengung(60.64, 65.36, 49, .03, .07), m.bed(62.40, 65.30, .6, mulai=4)     # menunggu, bertanya
    m.lapis(68.64, 72.6, (34, 53, 58, 62), .09, .6, .8), m.piano(68.70, 46, .08, 3.2), m.piano(70.34, 57, .055, 2.6, .15), m.piano(71.60, 58, .055, 2.6, -.15)
    m.bed(72.60, 76.90, .85, denyut=True, mulai=4), m.dengung(74.6, 76.96, 55, .01, .06)
    m.sub(79.32, .12), m.bed(79.32, 84.65, .95, denyut=True, mulai=0)           # dia juga yang menulis
    m.sub(84.72, .16), m.lapis(84.72, 87.5, (31, 55, 58, 62), .10, .05, .5), m.piano(85.45, 57, .06, 2.4), m.piano(86.45, 55, .06, 2.4)
    m.lapis(87.60, P.dur + .3, (33, 52, 57, 61), .09, .4, .2), m.piano(87.88, 45, .08, 3.2)     # A7: menggantung, selesai di Dm detik 0
    for i, n in enumerate((61, 64, 57)):
        m.piano(88.6 + i * .95, n, .055, 2.2, .15 * (-1) ** i)
    for i in range(4):
        m.tik(88.30 + i * 60 / 72, .03, i % 2 == 1)
    y = m.hasil()[:, :int(round(P.dur * SR))]
    return y * P.gerbang(y.shape[1], SENYAP_BGM)


if __name__ == "__main__":
    (P.ho / "sfx").mkdir(parents=True, exist_ok=True)
    P.simpan(N(musik(), .85), P.ho / f"bgm_{P.nama}.mp3")
    buat(P, CUE, SENYAP)
    (P.ho / "sfx/stem.json").write_text(json.dumps({"senyap": SENYAP, "bgm_db": -15}), encoding="utf-8")
