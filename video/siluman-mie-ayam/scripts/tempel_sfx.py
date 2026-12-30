"""Tempel efek suara ke waktu VO, tanpa BGM (musik dipilih pemilik di Editor Video): python scripts/tempel_sfx.py
Waktu = awal shot + frame kejadian di shots.py. Bunyi satuan dari buat_sfx.py (sfx/) dan bank CC0. Hening total di INNAMAA (S16)."""
import json
import subprocess
import sys
from pathlib import Path
A = Path(__file__).resolve().parents[1]; sys.path[:0] = [r"D:\Anim\tools\post", str(A / "scripts")]
import numpy as np  # noqa: E402
from buat_subtitle import JOSJIS  # noqa: E402
from horor import rek, ruang  # noqa: E402
from kit import SR, Proyek, debam, rangkai  # noqa: E402
from sfx_saja import alas, buat  # noqa: E402
P = Proyek(A, "vo.mp3", 68.676, "siluman"); SENYAP = [(37.10, 39.40)]
(P.ho / "sfx").mkdir(parents=True, exist_ok=True)
AWAL = {s["id"]: (s["start_frame"] - 1) / 60 for s in json.loads((A / "shot_plan.json").read_text(encoding="utf8"))["shots"]}
w = lambda s, f: AWAL[s] + (f - 1) / 60  # noqa: E731  shot + frame lokal -> detik VO


def muat(p, d=None, keluar=.12):
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, "<f4").astype(float)
    if d and len(x) > d * SR: x = x[:int(d * SR)] * np.clip((d - np.arange(int(d * SR)) / SR) / keluar, 0, 1)
    return x


def f(nama, d=None): return muat(A / f"sfx/{nama}.mp3", d)


geser = lambda s, laju, f0, k: [w(s, 1 + (26 + 60 * i - f0) / laju) for i in range(k)]  # noqa: E731  saat video di layar berganti
jos = muat(r"D:\Anim\Assets\audio\josjis\sfx_josjis_bulat.wav")      # dari josjis_bulat.py: tanpa gema, lebih bulat
C = [
    *[(t, "scroll TikTok", "swipe_layar", f("swipe_layar"), -11) for t in geser("S01", 1.25, 12, 3)],
    (w("S02", 58), "kesurupan", "mie_basah", f("mie_basah", .7), -13),
    (w("S03", 22), "dialami", "rantai_gembok", f("rantai_gembok"), -13),
    (w("S04", 104), "jempolnya", "papan_libur", f("klik_pulpen"), -11),
    (w("S05", 6), "Garut", "tetes_kuah", f("tetes_kuah"), -13),
    *[(t, "tiga kali geser", "swipe_layar", f("swipe_layar"), -10) for t in geser("S06", 2.1, 0, 3)],
    (w("S06", 86), "geser", "portal_dengung", rek("dengung_listrik", 1., 2.4, .3, .5, .7, 60, 3000), -17),
    (w("S07", 24), "ceker", "ceker_keluar", ruang(rangkai(.9, (0, f("mie_basah", .8), 1), (.05, debam(70, 32, .5, 7), .7)), .8, .25), -9),
    (w("S07", 66), "keluar dari HP", "jantung", rek("jantung", .3, .9, .02, .2, 1, 30, 400), -13),
    *[(w("S08", 6 + 27 * i), "masuk lewat telinga", "langkah_mie", f("mie_basah", .3), -17) for i in range(4)],
    (w("S08", 146), "sandalnya", "sandal_ditaruh", f("sandal_ditaruh"), -9),
    (w("S09", 92), "salam", "tersedot_masuk", f("seruput_mie", .75), -10),
    (w("S10", 64), "keluar mie", "mie_keluar", f("mie_basah"), -11),
    (w("S11", 34), "jadi kuah", "tetes_kuah", f("tetes_kuah"), -11),
    (w("S12", 2), "panik", "langkah_ribut", f("langkah_ribut"), -13),
    (w("S13", 24), "pesan satu", "mangkok_denting", f("mangkok_denting"), -11),
    *[(w("S14", k), "lampu", "saklar", rek("saklar", .78, .1, .002, .05, 1.3), -15) for k in (52, 61, 70, 100)],
    (w("S14", 116), "mati", "lampu_padam", rangkai(.5, (0, rek("saklar", .78, .18, .002, .08, .7), 1), (.01, debam(60, 30, .4, 8), .8)), -7),
    (w("S15", 14), "melayang", "angin", rek("angin", 6, 2.0, .5, .7, 1, 120, 3000), -13),
    (w("S15", 112), "matanya merah", "mata_menyala", ruang(debam(58, 30, .7, 5), .8, .3)[:int(1.2 * SR)], -16),
    (w("S17", 16), "Sambalnya", "napas_hantu", f("napas_hantu", 1.6), -15),
    (w("S17", 104), "dipisah", "klik_pulpen", f("klik_pulpen"), -10),
    (w("S18", 76), "garam", "garam_jatuh", f("garam_jatuh"), -10),
    (w("S19", 22), "kuahnya", "seruput_mie", f("seruput_mie", .8), -11),
    (w("S20", 80), "Pak Wowo", "asap_kuping", rek("ketel", 40.0, 1.6, .3, .6), -17),
    (w("S21", 14), "Silumannya", "tangan_keluar", f("mie_basah", .6), -13),
    (w("S21", 40), "struk", "printer_struk", f("printer_struk"), -12),
    *[(w("S22", k), "checkout", "tombol_checkout", f("tombol_checkout"), -11 + i) for i, k in enumerate((22, 67, 112, 157))],
    (w("S23", 3), "empat puluh mangkok", "mangkok_berantai", f("mangkok_berantai", 1.7), -12),
    (w("S24", 78), "Deyan Bonteng", "badan_jatuh", rangkai(.6, (0, rek("pukul", .73, .4, .002, .2, .42, 40, 1800), 1), (.02, rek("jaket", 1.4, .5, .02, .2, .8), .4)), -8),
    (w("S24", 106), "lebih susah", "ngorok", rek("ngorok", 29.1, 1.1, .1, .25), -14),
    *[(w("S25", k), "Kata Deyan", "tepuk_bahu", rek("pukul", .73, .13, .002, .07, .9, 60, 3000), -13) for k in (90, 104)],
    (w("S25", 113), "uang kamu", "mie_layu", f("mie_layu", .9), -10),
    (w("S26", 3), "Besoknya", "ayam_jago", rek("ayam_jago", 1.45, 1.0, .03, .3), -16),
    *[(t, "silumannya", "swipe_layar", f("swipe_layar"), -11) for t in geser("S26", 1.25, 12, 2)],
    (w("S26", 70), "kesurupan", "deyan_keluar", f("mie_basah", .8), -12),
    *[(w("S26", k), "Deyan Bonteng", "tepuk_bahu", rek("pukul", .73, .13, .002, .07, .9, 60, 3000), -14) for k in (134, 164)],
    *[(t, "(jeda)", "josjis", jos, -3) for t in JOSJIS],
    *alas("jangkrik", 33.4, 37.05, -27, "latar malam"), *alas("jangkrik", 39.45, 58.0, -27, "latar malam"),
]
KURANG = 6      # dB: semua efek selain josjis dikecilkan (permintaan pemilik 30 Des 2026)
# diturunkan sesudah takar(), karena batas puncak di takar() membuat bunyi yang tertahan tidak ikut turun penuh
P.takar = lambda x, vo, rv, db: Proyek.takar(x, vo, rv, db) * (1 if len(x) == len(jos) else 10 ** (-KURANG / 20))
assert sum(len(c[3]) == len(jos) for c in C) == len(JOSJIS)
buat(P, C, SENYAP)
(P.ho / "sfx/stem.json").write_text(json.dumps({"senyap": SENYAP, "bgm_db": -15}), encoding="utf-8")   # musik ikut hening di Editor Video
print("LOLOS", len(C), "efek,", len(JOSJIS), "josjis")
