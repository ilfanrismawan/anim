"""SFX + BGM murid-les-palsu -> postproduction/capcut_handoff/ (sfx/*.mp3, sfx/sfx_cues.csv, sfx_semua_*.wav, bgm_muridlespalsu.mp3): python video/murid-les-palsu/scripts/buat_audio.py
SFX dari rekaman asli CC0 (tools/post/sfx_cc0) dan josjis milik channel; hanya bunyi HP dan bel interkom yang buatan. BGM horor gelap (tools/post/horor.py).
Waktu mengikuti gerak di shots_a/b/c.py: detik VO final; g() = waktu kata di rekaman asli."""
import json, subprocess, sys
from pathlib import Path
A = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(A.parents[1] / "tools/post"), str(A / "scripts")]
import numpy as np  # noqa: E402
from data_vo import DUR, JOSJIS, g  # noqa: E402
from horor import BB, DM, GM, A7, Horor, rek, ruang  # noqa: E402
from kit import SR, Proyek, denting, getar, nada, notif, rangkai  # noqa: E402
from sfx_saja import alas, buat  # noqa: E402
HO = "postproduction/capcut_handoff"; P = Proyek(A, f"{HO}/voice_over_final.wav", DUR, "muridlespalsu")
S = {q["shot"]: (q["start"], q["end"]) for q in json.loads((A / "shot_timing.json").read_text(encoding="utf8"))}
a = lambda n: S[f"S{n:02d}"][0]
z = lambda n: S[f"S{n:02d}"][1]


def tebal(x, k=3.): return np.tanh(k * x / np.abs(x).max())
def tetes(i=0, k=1.): return rek("gelembung", (.10, 1.45, 4.25, 6.95)[i % 4], .26, .004, .12, k, 120, 9000)
def pukul(k=1., d=.17, hi=5000): return rek("pukul", .73, d, .002, d * .5, k, 45, hi)
def klik(k=1.): return tebal(rek("saklar", .2, .14, .002, .06, k), 4)
def kain(d=.5, k=.85, m=1.4): return rek("jaket", m, d, .02, .2, k)
def geser(i=0, d=.4, k=.6, hi=3500): return rek("sikat", (.9, 3.2, 5.0)[i % 3], d, .04, .1, k, 120, hi)
def kertas(i=0, k=1., d=None): m, n = ((13.6, .32), (8.28, .26), (11.4, .3), (17.9, .26), (21.3, .24))[i % 5]; return rek("kertas", m, d or n, .008, .1, k)
def logam(k=1., d=.4): return rangkai(d, (0, pukul(1.7 * k, .1, 8000), .7), (0, rek("koin", 7.5, d, .002, d * .8, .8 * k, 900, 9000), .8))
def langkah(i=0): return pukul(.5 + .05 * (i % 2), .17, 1500)
def ketik(i=0): return klik(1.5 + .1 * (i % 3))
def malam(x, y, db, kata): return alas("jangkrik_malam", x, y, db, kata, "serangga", 9000, 0., 19., .33, 1500)
def mesin(x, y, db, kata): return alas("mesin_taksi", x, y, db, kata, "motor", 1100, 9., 3.3, .42, 45)
def dengung(x, y, db, kata, k=.8): return alas("dengung_lampu", x, y, db, kata, "dengung_listrik", 6000, 0., 4.2, k)
def sambung(): t = np.arange(int(.9 * SR)) / SR; return np.sin(2 * np.pi * 425 * t) * np.minimum(1, np.minimum(t / .02, (.9 - t) / .02))
def bel(): return rangkai(1.3, (0, denting(76, 1.), 1), (.38, denting(72, .9), .9))
CHAT = lambda: notif((81, 86))
JOS = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(A.parents[1] / "Assets/audio/josjis/sfx_josjis.wav"), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, "<f4").astype(float)
n0, n1 = a(29) + .03, z(29) - .42; q = lambda n, d=0.: a(n) + d

CUE = [
    *((t, k, "josjis", JOS, -2) for t, k in JOSJIS),
    # S01-S05 taksi malam
    *malam(0, 3.0, -25, "kasus nyata"), *((q(1, d), "kasus nyata", "tetes", ruang(tetes(i, .9), .6, .25), -8) for i, d in enumerate((.36, .81, 1.28))),
    (q(2, .05), "Busan", "taksi_lewat", rek("motor", 1.2, 1.4, .35, .6, .55, 50, 2200), -15), (q(3, .06), "tahun 2023", "kalender_goyang", rangkai(.5, (0, pukul(1.9, .07, 7000), 1), (.2, pukul(2., .06, 7000), .6), (.38, pukul(2., .05, 7000), .35)), -16),
    *mesin(3.02, 11.6, -21, "sopir taksi"), (q(5, .5), "minta dianterkin", "koper_diangkat", kain(.8, .7), -15), (q(5, 2.75), "pinggir sungai", "koper_masuk_bagasi", rangkai(.35, (0, pukul(.6, .25, 1800), 1), (0, logam(.5, .25), .2)), -10),
    # S06-S09 tepi sungai
    *malam(11.66, 24.2, -26, "koper"), (q(6, .05), "koper", "koper_diangkat", rangkai(.6, (0, kain(.55, .7), 1), (.05, geser(0, .4, .6), .5)), -11), *((q(6, d), "bocor", "tetes", tetes(i), -8) for i, d in enumerate((.98, 1.42, 1.80))),
    *((q(7, .65 + i * .36), "basah", "tetes_tangan", tetes(i, 1.2), -13) for i in range(4)), *((q(8, d), "cai", "kibas_tangan", rangkai(.2, (0, tetes(i, 1.4), .6), (0, kain(.2, 1.5), .7)), -14) for i, d in enumerate((.05, .27, .49))), (q(8, .72), "cai", "lap_celana", kain(.6, 1., 2.55), -11),
    *((q(9, d), "kena lampu", "langkah", langkah(i), -13) for i, d in enumerate((.12, .5, .88))), *((g(18.62) + i * .62, "beureum", "detak_jantung", rek("jantung", .5, .6, .01, .1, .9, 35, 900), -9) for i in range(2)),
    *alas("angin_sungai", a(10), z(10), -24, "sendirian", "angin", 5000, 2., 9., .7), *alas("angin_pantai", a(11), z(11), -21, "liburan", "angin", 9000, 6., 9., 1.3),
    *malam(26.08, 30.6, -25, "semak-semak"), (q(12, .1), "semak-semak", "ilalang", geser(1, .7, 1., 8000), -15), (q(12, 1.1), "semak-semak", "ilalang", geser(2, .6, 1.1, 8000), -17),
    (q(13, .05), "telepon", "nada_sambung", sambung(), -20), (q(13, 1.12), "telepon", "nada_sambung", sambung(), -20), *alas("angin_fajar", a(14), z(14), -22, "ketangkep", "angin", 6000, 4., 9., .9), *((q(14, .25 + i * .42), "ketangkep", "langkah", langkah(i), -15) for i in range(4)),
    # S15 kulkas
    (q(15, .25), "Bīngxiāng", "kulkas_dibuka", rangkai(.7, (0, pukul(.8, .12, 2500), .8), (.05, geser(0, .5, .7, 3000), .6)), -10), *dengung(33.8, 35.5, -22, "Bīngxiāng", .6),
    # S16-S20
    *dengung(35.61, 39.5, -26, "si dia bilang"), (g(35.86), "memindahkeun", "gelas_digeser", geser(1, 1.1, .8, 5000), -10), (g(36.98), "memindahkeun", "gelas_berhenti", rek("koin", 7.5, .3, .002, .2, .7, 700, 9000), -13),
    *((a(18) + .1 + i * .8, "guru les", "detik_jam", rek("jam", (1.2, 2.2)[i % 2], .4, .004, .1), -15) for i in range(3)), (q(19, .14), "dua hari", "kalender_dibalik", kertas(0, 1., .4), -8), (q(19, .64), "dua hari", "kalender_dibalik", kertas(2, 1.05, .4), -8),
    (g(41.94), "chat", "chat_masuk", rangkai(.9, (0, CHAT(), 1), (0, getar(.4), .35)), -7),
    (q(21, .2), "anaknya", "kertas_berdiri", kertas(1, .9), -11), (q(21, .44), "anaknya", "kertas_berdiri", kertas(3, 1.1), -13),
    *((q(22, .12 + i * .17), "menolak", "ketik_hp", ketik(i), -18) for i in range(5)), (g(47.86), "kejauhan", "chat_terkirim", notif((86, 81)), -14),
    *((g(t), "memohon", "hp_bergetar", rangkai(.75, (0, getar(d), 1), (0, CHAT(), c)), -9) for t, d, c in ((49.38, .35, .01), (50.28, .45, .8), (51.46, .55, .8), (52.08, .5, .01))),
    *((q(24, .55 + i * .2), "ngaheu'euhkeun", "ketik_hp", ketik(i), -18) for i in range(4)), (g(54.62), "ngaheu'euhkeun", "chat_terkirim", notif((86, 81)), -14),
    (q(25, .18), "muridnyah dateng", "bel_interkom", bel(), -9), *dengung(58.93, 60.9, -25, "sorangan", 1.), (q(26, 1.55), "saragam", "pintu_terbuka", rek("pintu", .2, .46, .02, .1, .75, 60, 5000), -9),
    *((q(27, .1 + i * .19 - .004 * i * i), "diselidiki", "gulir_laptop", ketik(i), -19) for i in range(17)),
    # S28 INNAMAA kering; S29 54 layar menyala
    *((n0 + (n1 - n0) * (i / 53) ** .72, "lima puluh empat", "layar_menyala", klik(1.2 + .012 * i), -19) for i in range(1, 54, 2)),
    (q(30, .04), "ditanyaan", "chat_masuk", CHAT(), -8), (q(31, .02), "di rumah you", "chat_masuk", CHAT(), -8),
    # S32-S36
    *((q(32, .1 + i * .45), "indung you", "ketik_hp", ketik(i), -19) for i in range(8)), *((q(32, .3 + i * .8), "biasa banget", "detik_jam", rek("jam", (1.2, 2.2)[i % 2], .4, .004, .1), -19) for i in range(4)),
    (g(74.90), "ini", "foto_hilang", klik(.7), -10), (g(76.08) + .46, "nggak pernah aya", "kertas_jatuh", tebal(rangkai(.4, (0, kertas(1, .75), .8), (.02, pukul(.7, .2, 1800), 1))), -8), (g(77.74) + .48, "nggak aya", "kertas_jatuh", tebal(rangkai(.4, (0, kertas(3, .9), .8), (.02, pukul(.85, .17, 2000), .9))), -9),
    (q(36, .27), "orang yang sarua", "lampu_sorot", tebal(rangkai(.5, (0, klik(.6), 1), (.01, pukul(.45, .3, 1200), .7))), -7),
    # S37-S42
    (q(37, .1), "umurnyah", "gantungan_baju", logam(1.3, .35), -17), (g(83.16), "beli urut", "label_berayun", kertas(2, 1.1), -11), (q(38, .15), "koper", "gantungan_berdenting", logam(1.8, .3), -20), (g(85.26), "mengangkat", "koper_diangkat", kain(.6, .7), -13),
    (q(39, .05), "namanya", "map_ditaruh", rangkai(.4, (0, kertas(0, .8), .7), (.03, pukul(.65, .2, 1800), 1)), -8), *((q(40, .2 + i * .8), "nggak wauh", "detik_jam", rek("jam", (1.2, 2.2)[i % 2], .4, .004, .1), -16) for i in range(3)), (g(90.80), "naon-naon", "lampu_mati", klik(.75), -8),
    *dengung(94.0, 96.2, -26, "ditanya kenaha"), *((q(42, .02 + i * .3), "nyoba", "pena_menulis", rek("pensil", (10.1, 14.9, 18.9)[i % 3], .26, .02, .08, 1., 500, 9000), -13) for i in range(int(max(1, (g(94.78) - .2 - a(42)) // .3)))),
    # S43-S46
    (g(97.0) - .02, "seumur hirup", "pintu_sel", ruang(tebal(rangkai(.9, (0, pukul(.42, .4, 2500), 1), (.01, rek("koin", 18.56, .85, .002, .6, .3, 200, 4500), .6), (.13, logam(.6, .3), .5))), 1.6, .35), -5),
    (q(44, .08), "direncanain", "koper_ditaruh", pukul(.6, .22, 2000), -12), (q(45, .57), "koper", "tetes", tetes(1), -11), (g(101.98) + .37, "bocor", "tetes_genangan", ruang(tetes(0, .75), 1.3, .4), -3), (z(45) - .33, "bocor", "tetes_genangan", ruang(tetes(2, .9), .28, .3), -8),
    (g(103.34) - .02, "JOSJIS", "tepuk_tangan", ruang(tebal(rek("tepuk_satu", .738, .28, .003, .12), 2.5), .6, .25), -4),
]
SENYAP = [(a(28) - .02, z(28)), (g(94.78) - .1, z(42))]                    # INNAMAA kering; hening total sesudah pena berhenti
SENYAP_BGM = [[a(28), z(28)], [a(30), z(31)], [a(42), z(42)]]


def bgm():
    M = Horor(DUR); lagu = lambda x, y, *b, **k: M.bed(x, y, *b, **k)
    lagu(0, a(6), .95); lagu(a(6), a(9), .95, denyut=True, mulai=2); M.dengung(a(9), z(10), 46.25, .03, .09); M.kilap(a(9), g(18.52), .012); M.waltz(a(11), z(11) - .1, .9); lagu(a(12), z(14), .95, mulai=4)
    lagu(a(16), a(19), .85, tik=False, prog=(GM, A7)); lagu(a(19), a(25), .9, prog=(DM, BB)); M.dengung(a(25), z(26), 43.65, .02, .10); M.riser(z(26), 1.0, .03); lagu(a(27), z(27), 1., denyut=True, mulai=2)
    M.dengung(a(29), z(29), 46.25, .03, .11); M.waltz(a(32), z(32) - .1, .8); M.dengung(a(33), a(36), 43.65, .02, .09); M.sub(q(36, .27), .16); lagu(q(36, .3), a(39), 1., denyut=True); M.sub(a(39), .14); lagu(a(39), a(42), .85, tik=False, prog=(GM, A7))
    M.sub(g(97.0), .16); lagu(a(43), z(43), .9, tik=False, mulai=6); lagu(a(44), DUR - .1, 1., denyut=True)
    y = M.hasil(); n = int(DUR * SR); y = np.pad(y, ((0, 0), (0, max(0, n - y.shape[1]))))[:, :n]; t = np.arange(n) / SR
    for x, w in SENYAP_BGM: y = y * np.clip(np.maximum((x - t) / .06 + 1, (t - w) / .15), 0, 1)
    P.simpan(y / np.abs(y).max() * .8, P.ho / "bgm_muridlespalsu.mp3"); return y


if __name__ == "__main__":
    buat(P, CUE, SENYAP); y = bgm(); (P.ho / "sfx/stem.json").write_text(json.dumps({"senyap": SENYAP_BGM, "bgm_db": -15}), encoding="utf-8")
    print("BGM", y.shape[1] / SR, "dtk")
