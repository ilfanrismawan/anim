"""SFX Desa Anu tanpa BGM: python scripts/buat_sfx.py. Waktu dari timing.json (L sama dengan shot_lib.py) dan kejadian di build_shots.py."""
import json
import sys
from pathlib import Path
A = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(A.parent / "tools/post"))
from horor import rek, ruang  # noqa: E402
from kit import Proyek, rangkai  # noqa: E402
from sfx_saja import alas, buat, kunyah_batu, tok  # noqa: E402

P = Proyek(A, "voice over.mp3", 137.718, "desaanu")
TM = json.loads((A / "scripts/timing.json").read_text(encoding="utf-8"))["lines"]


def L(n, k=0.):
    w = TM[n - 1]["w"] + [TM[n - 1]["b"]]
    x = k * len(TM[n - 1]["w"])
    i = min(int(x), len(w) - 2)
    return w[i] + (w[i + 1] - w[i]) * (x - i)


def langkah(a, z, jeda, kata, db, nada_=.75, nama="langkah_tanah"):
    out, t, i = [], a, 0
    while t < z:
        out.append((t, kata, nama, rek("jaket", 5.9, .22, .01, .1, nada_ + .05 * (i % 2), 60, 3800), db))
        t, i = t + jeda, i + 1
    return out


def lari(a, z, jeda, db, kata):
    return [(a + jeda * i, kata, "langkah_lari", rek("pukul", .73, .14, .003, .07, .95 + .07 * (i % 2), 60, 4500), db) for i in range(int((z - a) / jeda))]


tapak = lambda k=1.: rek("pukul", .73, .24, .004, .1, .7 * k)
cap = lambda k: rangkai(.35, (0, rek("pukul", .73, .22, .003, .09, k), 1), (0, rek("kertas", 1.4, .14, .005, .07), .3))
berat = lambda k=1.: rek("pukul", .73, .3, .004, .14, .5 * k, 35, 2500)
ti6, ti18 = L(6, .55), L(18, .30)
tp, tb, tg = TM[2]["w"][13], TM[2]["w"][15], TM[2]["w"][16]
tn, tm = L(15, .22), L(15, .52)
CUE = [
    # S01-S03
    (0.0, "di desa ini", "angin_desa", rek("angin", 40.6, 7.6, .3, 1.2), -20), (L(2, .30), "menginjakkan", "sandal_turun", rek("jaket", 5.83, .5, .05, .2, .8), -12),
    *langkah(8.1, tp - .15, .46, "konon", -14), (tp, "tapi", "berhenti", rek("jaket", 3.55, .3, .01, .15, .7), -10),
    (tb, "batu", "membatu", rangkai(.62, *((t, rek("keripik", 2.15, .16, .003, .08, p, 90, 7000), g) for t, p, g in ((0, .7, .6), (.12, .8, .7), (.24, .65, .8), (.38, .6, 1))), (.4, tok(.8), .8)), -6),
    (tg - .18, "ginjal", "melebur_jadi_ginjal", rek("tuang", 4.0, .6, .03, .25, .7), -7),
    # S04-S06
    *langkah(17.95, 23.1, .62, "Deyan Bonteng", -14), (20.4, "mahasiswa", "gembok_dompet", rek("koin", 1.95, .5, .005, .25), -13),
    (ti6, "menginjakkan", "injak_kepala", rangkai(.4, (0, tapak(), 1), (.01, rek("kertas", 1.4, .25, .01, .15, .55, 60, 4000), .4)), -3),
    # S06: kejadian di s06_derita.py
    (29.30, "seperti susah", "petir_kecil", rek("petir", 1.08, 1.1, .005, .6, 1.3), -12), *alas("hujan", 29.4, 47.4, -25, "susah", "siram_wc", 9000, 8.2, 8, 1.1, lo=500),
    (30.50, "repot", "galon_mendarat", rangkai(.6, (0, rek("pukul", .73, .24, .004, .1, .6), 1), (.03, rek("gelembung", 1.5, .5, .03, .2, .8), .5)), -7), (30.68, "repot", "tabung_gas", rangkai(.5, (0, rek("koin", 7.36, .45, .001, .3, .42), 1), (0, tapak(1.1), .7)), -7), (30.86, "repot", "kardus_mendarat", rangkai(.35, (0, tapak(1.3), 1), (0, rek("kertas", 1.4, .3, .005, .15, .7), .5)), -9),
    (31.25, "miskin", "kepak_ngengat", rangkai(.9, *((.065 * i, rek("kertas", 4.72, .05, .008, .03, 1.3, 700), .5 + .3 * (i % 2)) for i in range(13))), -14), (31.98, "kelaparan", "perut_keroncongan", rek("ngorok", 8.65, .85, .08, .3, .7), -8), (32.02, "kelaparan", "piring", rek("koin", 7.36, .35, .001, .2, 1.1), -13),
    (33.0, "homeless", "rumah_kardus_jatuh", rangkai(.6, (0, rek("pukul", .73, .3, .004, .14, .6), 1), (0, rek("kertas", 1.4, .5, .005, .25, .6), .7)), -5),
    (33.68, "busung lapar", "perut_menggembung", rek("gelembung", 1.5, .6, .05, .2, .55), -7), *((34.66 + .14 * i, "panuan", "panu_muncul", rek("gelembung", 4.3, .12, .003, .07, 1.5 + .08 * i), -11) for i in range(5)),
    (35.50, "penyakitan", "bersin", rek("bersin", .12, .6, .01, .15), -9), (36.34, "penyakit", "kuman_mengitari", rek("gelembung", 10.7, 1.1, .1, .3, 1.7), -12),
    (37.74, "gagal", "kertas_ditempel", cap(.9), -5), (38.30, "meninggal", "nisan_muncul", rangkai(.65, (0, rek("sikat", 2.1, .28, .03, .08, .35), .5), (.22, tapak(.8), 1), (.22, tok(.7), .6)), -3),
    *((39.56 + .19 * i, "dimusuhi", "sandal_kena", rangkai(.2, (0, rek("pukul", .73, .14, .003, .07, 1.25 + .1 * (i % 3)), 1), (0, rek("jaket", 5.9, .15, .005, .08, 1.3), .4)), -7) for i in range(6)),
    (40.80, "dibenci", "tiang_cctv", rangkai(.4, (0, tapak(.9), 1), (0, rek("koin", 7.36, .35, .001, .25, .5), .5)), -7), (41.02, "rezim", "cctv_menoleh", rek("dengung_listrik", 0, .5, .03, .12, 1.6), -13), (41.10, "rezim", "lampu_cctv", rek("saklar", .22, .12), -9),
    *lari(42.12, 43.35, .18, -13, "dijauhi"), (43.05, "jomblo", "detak_jantung", rek("jantung", 0, .42, .01, .1, 1.1, 45, 900), -7), (43.42, "seumur hidup", "hati_patah", rangkai(.4, (0, rek("keripik", 2.15, .16, .002, .08, .9), 1), (.05, tok(1.1), .5)), -6),
    (44.30, "melarat", "tong_kayu", rangkai(.6, (0, tapak(.85), 1), (0, rek("pintu", 2.22, .5, .004, .25), .6)), -5), (45.08, "asam lambung", "asam_naik", rek("gelembung", 19.2, .95, .04, .25, 1.1), -8),
    *((t, "diomongin", "berbisik", rangkai(.34, (0, rek("sikat", 6.4, .09, .01, .05, 1.6, 2500), .8), (.12, rek("sikat", 6.4, .2, .03, .12, 1.6, 2500), .7)), -13) for t in (46.14, 46.46, 46.95)),
    # S07-S10
    (47.8, "kabar", "notifikasi_hp", rek("koin", 10.28, .45, .001, .25, 1.5), -10), (50.92, "Abel", "Abel_ngorok", rek("ngorok", 29.1, 1.0, .1, .25), -12),
    *langkah(52.0, 58.4, .5, "berangkat", -14), (56.4, "nekat", "gapura_berderit", rek("sikat", 2.1, 1.5, .2, .5, .4), -14),
    (58.95, "(Arab)", "Abel_ngorok", rek("ngorok", 8.65, .8, .1, .25), -18), (61.6, "kucing", "kucing", rek("kucing", .7, .95, .02, .3), -9),
    *alas("angin_kabut", 62.8, 68.2, -16, "Desa Anu", "angin", 6000, 50.2 - 9.6, 19), *langkah(62.9, L(11, .5), .55, "sesampainya", -15),
    *((L(11, k) - .10, w, "lampu_mati", rangkai(.32, (0, rek("dengung_listrik", 0, .12, .005, .03), .5), (.1, rek("saklar", .2, .2, nada_=.8), 1)), -5) for k, w in ((.52, "menyergap"), (.68, "menjadi"), (.86, "gelap"))),
    # S11-S14
    *alas("serangga_malam", 68.3, 78.0, -24, "saat"), (71.0, "flashlight", "ketuk_layar", rek("saklar", .78, .1, .002, .05, 1.6), -9), (72.75, "semua", "hp_mati", rek("saklar", .2, .2, nada_=.7), -6), (74.12, "lowbat", "peringatan_baterai", rangkai(.55, (0, rek("alarm", 1.08, .1, .004, .03, .8), 1), (.2, rek("alarm", 1.08, .16, .004, .05, .6), 1)), -9),
    (75.9, "makhluk", "energi_tersedot", rek("dengung_listrik", 0, 1.9, .5, .6, .65), -12),
    (79.0, "untungnya", "sendok_mangkuk", rek("koin", 7.36, .35, .001, .2, 1.2), -12), (81.5, "power bank", "gigit_power_bank", rek("keripik", 1.48, .4, .005, .12, .85), -6), (82.4, "dahulu", "kunyah", kunyah_batu(2, .3, 1.3), -13),
    (L(14, .22), "sekarang", "kabel_ditancap", rangkai(.5, *((.12 * i, rek("saklar", .78, .14, nada_=.8 + .08 * i), 1) for i in range(3))), -6), (L(14, .22) + .62, "bisa", "hp_mengisi", rangkai(.5, (0, rek("koin", 10.28, .3, .001, .18, 1.2), .8), (.14, rek("koin", 10.28, .34, .001, .2, 1.6), .8)), -10), (86.3, "ngecas", "dengung_ngecas", rek("dengung_listrik", 0, 1.4, .3, .5, .9), -18),
    *((tn + .12 * i, "flashlight", "senter_menyala", rek("saklar", .22, .12), -5) for i in range(3)), (90.1, "tapi", "detak_jantung", rek("jantung", 0, 5.3, .1, .6, 1.0, 45, 900), -9), (tm - .7, "wajah", "sosok_mendekat", rek("angin", 40.6, 2.0, .9, .8, .7, 60, 2500), -13),
    # S15-S17
    (L(16, .42), "tawa serak", "tawa_serak", ruang(rek("tawa", .12, 1.75, .05, .5, .62, 70, 4500), 1.6, .5), -10), (99.44, "bau amis", "tetesan", rangkai(1.0, *((t, rek("gelembung", 4.3, .14, .004, .08, 1.4), g) for t, g in ((0, 1), (.42, .8), (.75, .9)))), -14),
    (101.34, "sekedip", "angin_lewat", rek("angin", 51.0, .7, .1, .3, 1.4, 150), -9), (103.45, "punggungnya", "rambut_tersibak", rek("jaket", 1.4, 1.1, .15, .4, .7), -12), (105.7, "belatung", "belatung_merayap", rek("gelembung", 5.65, 1.0, .1, .3, .55, 100, 4000), -11),
    *alas("angin_dingin", 106.85, 115.5, -21, "tangan dingin", "angin", 5000, 40.6, 19), (ti18, "batu", "tangan_mencengkeram", rangkai(.5, (0, tok(.7), 1), (.02, kunyah_batu(1, .3, .8), .5)), -7), (111.0, "jangan pulang", "napas_dingin", rek("angin", 58.0, 1.9, .5, .8, .9, 400, 6000), -17),
    # S18-S22
    *lari(115.75, 121.25, .15, -13, "lari"), (120.80, "ternyata", "melayang", rek("angin", 58.0, .9, .2, .4, 1.3, 500), -11),
    *((121.4 + .17 * i, "kaki", "kaki_mengetuk", rek("pukul", .73, .12, .003, .06, 1.15 + .1 * (i % 3), 80, 6000), -13) for i in range(15)),
    (124.1, "mereka", "badan_melayang", rek("angin", 50.2, 1.8, .4, .6, 1.1), -14), *((125.3 + .17 * i, "Desa Anu", "kaki_melonjak", rek("pukul", .73, .14, .003, .07, 1.0, 80, 6000), -13) for i in range(4)),
    *((126.0 + .56 * i, "pulang", "seret_beban", rek("sikat", 2.1, .45, .06, .2, .5), -11) for i in range(4)),
    # S23-S25
    (130.28, "berat", "ambles", rangkai(.8, (0, berat(), 1), (.05, rek("sikat", 4.15, .6, .03, .3, .4), .4)), -3), (131.3, "karena", "kayu_berderit", rek("sikat", 2.1, 1.5, .2, .5, .38), -14),
    (134.32, "melainkan", "desa_terungkap", rangkai(1.4, (0, rek("angin", 51.0, 1.0, .25, .4, .8), .6), (.25, berat(.9), 1)), -5), (135.0, "Desa Anu-nya", "tanah_rontok", rek("kertas", 1.4, 1.3, .1, .5, .45, 60, 3500), -12), *alas("jangkrik_desa_mini", 135.6, 137.7, -18, "sampai rumah"),
]
buat(P, CUE, senyap=[(15.98, 17.24)])
