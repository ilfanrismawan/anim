"""SFX Dukun AS tanpa BGM (BGM milik pemilik channel): python scripts/buat_sfx.py

Rekaman asli CC0 dari tools/post/sfx_cc0; hanya bunyi chat HP yang digital. Waktu dalam detik VO, mengikuti gerak di
build_shots.py. Keluaran: postproduction/capcut_handoff/sfx/*.mp3 dan sfx_semua_dukunas.wav (taruh di 0:00)."""
import sys
from pathlib import Path

A = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(A.parent / "tools/post"), str(A / "scripts")]
import numpy as np  # noqa: E402
from buat_sub import P  # noqa: E402
from horor import rek, ruang  # noqa: E402
from kit import denting, rangkai  # noqa: E402
from sfx_saja import alas, buat  # noqa: E402

# ---------------------------------------------------------------- bahan
KERTAS = ((13.6, .32), (8.28, .26), (11.4, .3), (17.9, .26), (21.3, .24), (9.3, .24))


def kertas(i=0, k=1., d=None):
    a, n = KERTAS[i % 6]
    return rek("kertas", a, d or n, .006, .08, k)


def langkah(k=0, kayu=False):
    return rek("pukul", .73, .17, .002, .08, (.62 if kayu else .5) + .05 * (k % 2), 45, 3000 if kayu else 1500)


def jalan(a, z, jeda, db, kata, kayu=False, turun=0.):
    T = np.arange(a, z, jeda)
    return [(float(t), kata, "langkah_kaki", langkah(i, kayu), db - turun * i / max(1, len(T) - 1)) for i, t in enumerate(T)]


def rantai(d, jeda=.115):
    """Rantai becak: klik logam kecil berulang."""
    r = np.random.default_rng(4)
    return rangkai(d, *((float(t) + r.uniform(0, .012), rek("saklar", .2, .05, .002, .03, 1.5 + r.uniform(-.1, .1), 900, 9000), r.uniform(.5, 1)) for t in np.arange(0, d - .08, jeda)))


def tik(k=0):
    """Satu ketukan mesin tik: klik tuts + pukulan besi pendek."""
    return rangkai(.13, (0, rek("saklar", (.2, .78, 1.2)[k % 3], .08, .002, .04, 1.25, 500, 12000), 1), (.012, rek("pukul", .73, .07, .002, .04, 2.1, 400, 8000), .6))


def laci(k=0):
    """Laci besi ditarik lalu mentok."""
    return rangkai(.5, (0, rek("sikat", (.2, 2.2, 4.2)[k % 3], .34, .04, .08, .55, 120, 3500), .55), (.31, rek("pukul", .73, .16, .002, .08, 1.15, 90, 5000), 1))


def klik(k=1.):
    return rek("saklar", .2, .14, .002, .06, k)


def jangkrik(a, z, db, nama="jangkrik_malam", kata="malam"):
    """Serangga malam; nada diturunkan karena rekaman aslinya melengking di 15 kHz."""
    return alas(nama, a, z, db, kata, "serangga", 9000, 0., 19., .33, 1500)


CUE = [
    # S01-S03 jalan desa sore, S02 becak
    *jangkrik(0, 7.2, -27, "jangkrik_sore", "suasana"), (0.10, "Orang yang", "selebaran_dipegang", kertas(0), -11),
    (2.45, "Dan sebelum", "rantai_becak", rantai(2.8), -19),
    # S05 selebaran jatuh & menempel, S06 kalender 1986-1997
    (9.76, "Dan dia", "kertas_melayang", kertas(2, .9), -13), (10.28, "bukan", "kertas_mendarat", rangkai(.3, (0, kertas(1), .8), (0, langkah(1), .5)), -9),
    *((12.12 + i * .1945, "sebelas tahun", "kalender_disobek", kertas(i, 1.1 - .02 * i, .2), -12) for i in range(11)),
    # S07 lorong tebu malam, S08-S11 peta & becak
    *alas("angin_tebu_malam", 14.6, 19.3, -19, "nggak ada yang tahu", "angin", 6000, 48.0),
    *jangkrik(19.4, 31.2, -28, "jangkrik_sore", "suasana"), (19.45, "tahun 1997", "rantai_becak", rantai(7.7), -20),
    # S12-S13 rumah dukun
    (28.0, "Dukun ini", "kain_membungkuk", rek("jaket", 2.55, .5, nada_=.85), -15), (28.35, "dihormati", "lantai_kayu", rek("pintu", 6.3, .55, .02, .25, .7), -19),
    *jalan(29.4, 31.1, .36, -20, "banyak yang datang"),
    # S14-S15 ladang pagi: hanya angin, lalu caping dilepas; kalimat Arab hening
    *alas("angin_ladang", 31.4, 35.9, -19, "ladang tebu", "angin", 5000, 41.0), (34.96, "Sudah", "caping_dilepas", rek("jaket", 1.4, .55, nada_=.9), -13),
    # S17-S20 kantor polisi: map dibuka, mesin tik
    *alas("dengung_lampu", 40.3, 48.3, -29, "kantor polisi", "dengung_listrik", 6000, 0., 4.2, .8), (43.38, "buktinya", "map_dibuka", rangkai(.75, (0, kertas(3, .8), .7), (.5, kertas(1, .75), 1)), -10),
    *((46.62 + (47.80 - 46.62) * i / 14, "terakhir turun", "mesin_tik", tik(i), -12) for i in range(1, 15)),
    # S21-S23 malam di rumah dukun, penumpang berjalan pergi
    *jangkrik(48.4, 56.0, -24, kata="malam"), *jalan(48.5, 50.1, .33, -14, "Polisi datang"), (50.32, "Tapi si dukun", "pintu_berderit", rek("pintu", 2.2, .75, .02, .2, .85), -15),
    *jalan(53.55, 55.6, .34, -21, "langsung pulang", turun=9),
    # S24 berkas ditutup, lampu mati
    (58.66, "dihentikan", "map_ditutup", rangkai(.62, (0, kertas(2, .8), .5), (.44, langkah(1, True), 1)), -8), (59.27, "dihentikan", "lampu_mati", klik(.8), -7),
    # S25 laci arsip & berkas menumpuk, S26 paku
    *alas("dengung_lampu", 59.6, 69.4, -30, "kantor polisi", "dengung_listrik", 6000, 0., 4.2, .8),
    *((59.72 + n * .30, "laporan orang hilang", "laci_besi", laci(n), -14) for n in range(6)),
    *((60.83 + 2.35 * i / 17, "tahun-tahun", "berkas_ditumpuk", rangkai(.22, (0, kertas(i, .85, .16), .8), (0, langkah(i, True), .35)), -16) for i in range(0, 18, 2)),
    *((t, "satu-satu", "paku_payung", rangkai(.2, (0, rek("pukul", .73, .09, .002, .05, 1.7, 250, 8000), 1), (0, kertas(4, 1., .16), .4)), -9) for t in (64.18, 64.98)),
    # S27 benang merah menuju satu rumah
    *((66.35 + 1.95 * i / 8, "kebanyakan", "benang_ditarik", rek("pensil", (10.1, 14.9, 18.9)[i % 3], .3, .03, .1, 1.2, 500, 9000), -21) for i in range(0, 9, 2)), (69.0, "yang sama", "lampu_sorot", klik(.9), -9),
    # S28-S30 geledah: senter, lemari, peti, selendang
    (69.56, "Terus", "senter_nyala", klik(1.15), -9), *jalan(69.95, 71.0, .34, -17, "digeledah", True),
    (71.18, "Di dalamnya", "pintu_lemari", rek("pintu", 8.2, .75, .02, .2, .8), -12), (72.05, "ada baju", "tutup_peti", rek("pintu", 12.0, .85, .02, .2, .72), -12),
    (74.40, "Salah satunya", "kain_selendang", rek("jaket", 5.05, .45, nada_=.85), -14), (75.88, "penumpang", "rantai_becak", rantai(.68), -14),
    # S31-S32 borgol, lampu sorot, sekop
    *jangkrik(77.0, 80.2, -26, kata="malam"), *jalan(77.1, 78.35, .35, -17, "Si dukun"),
    (77.46, "ditangkap", "borgol", rangkai(.42, (0, rek("saklar", .2, .08, .002, .04, 1.7, 1200, 14000), .8), (.10, rek("saklar", .78, .08, .002, .04, 1.55, 1200, 14000), 1), (.14, rek("koin", 7.5, .2, .01, .12, 1.1, 1500, 12000), .3)), -8),
    (78.52, "Terus ladang", "lampu_sorot", klik(.7), -11), (78.80, "ladang", "lampu_sorot", klik(.75), -12),
    (78.86, "tebunya", "sekop_menggali", rek("kertas", 1.7, .45, .01, .15, .5, 100, 4500), -9), (79.72, "digali", "tanah_jatuh", rek("keripik", 7.95, .35, .02, .18, .4, 60, 2200), -13),
    # S33 korban: hanya angin sangat pelan
    *alas("angin_pelan", 80.3, 85.3, -26, "korbannya", "angin", 2500, 66.0),
    # S35-S36 chat HP
    (85.56, "Jawabannya", "layar_hp", klik(1.4), -18), (86.10, "kalimat", "chat_masuk", denting(79, .5), -15), (89.10, "jangan bilang", "chat_masuk", denting(74, .6), -13),
    # S37-S38 ruang ritual, warga
    *jangkrik(91.1, 94.0, -28, kata="ritualnya"), *alas("angin_pelan", 94.0, 97.2, -24, "malu buat cerita", "angin", 4000, 63.0),
    # S39 benang lepas, lampu padam; S40 palu sidang
    *((98.15 + 1.6 * i / 8, "nggak ada yang curiga", "benang_lepas", rek("pensil", (10.1, 14.9, 18.9)[i % 3], .28, .02, .12, .95, 400, 7000), -22) for i in range(0, 9, 2)), (100.08, "ke dia", "lampu_mati", klik(.8), -11),
    (102.60, "mati", "palu_sidang", ruang(rek("pukul", .73, .22, .002, .1, .95, 80, 6000), .9, .3), -4),
    # S41 pintu menutup, S42 kembali ke jalan desa
    (103.80, "rahasia itu", "pintu_menutup", rek("pintu", 11.95, 1.05, .05, .3, .6), -14), (105.05, "melindungi", "pintu_menutup", rek("pintu", 6.0, 1.0, .05, .35, .6), -14),
    *jangkrik(106.6, 108.9, -26, "jangkrik_sore", "suasana"), (107.40, "kamu", "baju_bergerak", rek("jaket", 7.2, .35), -17),
]
SENYAP = [(7.25, 9.6), (36.0, 40.1)]        # INNAMAA dan kalimat Arab kering

if __name__ == "__main__":
    buat(P, CUE, SENYAP)
