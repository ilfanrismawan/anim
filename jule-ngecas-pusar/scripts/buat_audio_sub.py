"""Subtitle kata per kata + SFX + BGM horor + mix: python scripts/buat_audio_sub.py

Subtitle bahasa Indonesia penuh dari VO rekaman.

Teks: kolom subtitle di script_vo.md (baris 1-21). Waktu: Whisper per kata (postproduction/vo_alignment/whisper_words_raw.json)
dalam rentang tiap baris di scripts/timing.json. Kata subtitle dicocokkan ke kata Whisper (difflib); yang tidak cocok
dibagi rata di antara jangkar terdekat. Baris 14 (INNAMAA) ditulis apa adanya, baris 17 (Arab) jadi kartu Arab + cara baca.
SFX: rekaman asli CC0 (tools/post/sfx_cc0) lewat rek(), satu bunyi per kata VO yang jelas bendanya. BGM: Horor (tools/post/horor.py).
Keluaran: postproduction/capcut_handoff/ (subtitle_jule.ass, subtitle_id_*.srt, sfx/, bgm_jule.mp3, mix_final_jule.m4a)
"""
import difflib
import json
import re
import sys
from pathlib import Path

A = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(A.parent / "tools/post"))
from horor import Horor, rek, ruang, DM, BB, GM, A7  # noqa: E402
from kit import Proyek, bisik_headset, boing, desir, getar, kertas, ketik, kilau, naik, notif, pop, rangkai  # noqa: E402

VO = "voice over.mp3"
TM = json.loads((A / "scripts/timing.json").read_text(encoding="utf-8"))
W = json.loads((A / "postproduction/vo_alignment/whisper_words_raw.json").read_text(encoding="utf-8"))
DUR = W["duration"]

# kolom subtitle tabel naskah
SUB = {}
for ln in (A / "script_vo.md").read_text(encoding="utf-8").splitlines():
    m = re.match(r"\|\s*(\d+)\s*\|[^|]*\|[^|]*\|\s*(.+?)\s*\|\s*$", ln)
    if m and 1 <= int(m.group(1)) <= 21:
        SUB[int(m.group(1))] = m.group(2)
assert len(SUB) == 21, sorted(SUB)
ARAB = (SUB[17], "Al-qiththu yanaamu fauqats-tsallaajah")


def norm(x):
    x = x.lower().replace("-", "")
    return {"satu": "1", "tiga": "3"}.get(re.sub(r"[^a-z0-9]", "", x), re.sub(r"[^a-z0-9]", "", x))


def waktu_baris(n):
    a, b = TM["lines"][str(n)]
    ws = [w for w in W["words"] if a - .15 <= (w["start"] + w["end"]) / 2 <= b + .15]
    kata = SUB[n].split()
    sm = difflib.SequenceMatcher(None, [norm(k) for k in kata], [norm(w["word"]) for w in ws], autojunk=False)
    t = [None] * len(kata)
    for i, j, size in sm.get_matching_blocks():
        for k in range(size):
            t[i + k] = ws[j + k]["start"]
    t[0] = max(a, ws[0]["start"]) if t[0] is None else t[0]
    # isi yang kosong: rata di antara jangkar
    jangkar = [i for i, x in enumerate(t) if x is not None] + [len(kata)]
    akhir = b
    for p, q in zip(jangkar, jangkar[1:]):
        t1 = t[q] if q < len(kata) else akhir - .25
        for k in range(p + 1, q):
            t[k] = t[p] + (t1 - t[p]) * (k - p) / (q - p)
    for k in range(1, len(t)):               # jaga urutan naik
        t[k] = max(t[k], t[k - 1] + .06)
    return " ".join(f"@{x:.2f} {w}" for x, w in zip(t, kata)), round(akhir, 2)


baris = []
for n in range(1, 22):
    if n == 17:
        continue
    if n == 14:
        a, b = TM["lines"]["14"]
        ws = [w for w in W["words"] if a - .1 <= w["start"] <= b]
        baris.append((f"@{ws[0]['start']:.2f} INNAMAA @{ws[-1]['start']:.2f} SYUDUDUU!!", b))
        continue
    baris.append(waktu_baris(n))

a17, b17 = TM["lines"]["17"]
P = Proyek(A, VO, DUR, "jule")
P.subtitle(baris, kartu=[(a17, b17 + .3, ARAB[0], ARAB[1])])
P.perintah("renders/jule_preview.mp4", "renders/jule_FINAL.mp4")

# ---------------------------------------------------------------- SFX: (dtk, kata VO, nama, bunyi, dB terhadap VO)
def malam(a, z, db):
    return [(t, "malam", "serangga_malam", rek("serangga", 0, min(20, z - t), .5, .8, 1, 1500), db)
            for t in [a + 19.2 * k for k in range(int((z - a) // 19.2) + 1)] if z - t > 1]


def colok(t, kata, db=-7):
    return (t, kata, "colokan", rek("saklar", .78, .2, nada_=.8), db)


CUE = [
    *malam(0, 52.0, -24),
    colok(1.20, "ngecas"),
    (4.25, "tubuh", "xray_wus", desir(.5, 300, 2600), -15),
    (6.70, "power bank", "dengung_listrik", rek("dengung_listrik", 0, 1.1, .08, .35), -13),
    (7.06, "berkapasitas", "petinju_muncul", pop(520, .12), -14),
    (7.48, "berkapasitas", "jab", rek("pukul", .73, .24, .004, .06, 1.15), -13),
    (7.72, "Kkajhe", "tinju", rek("pukul", .73, .24, .004, .06), -6),      # Kkajhe = boxer: bunyi tinju
    (14.84, "1 persen", "hp_lowbat", getar(), -13),
    (16.26, "jam 7", "jam_berdetak", rek("jam", 4.15, 1.3, .02, .2), -13),
    (18.78, "ilang", "laci_kosong", rek("jaket", 2.5, .6, nada_=.8), -12),
    (22.24, "2004", "foto_lama", kertas(.5, 5), -15),
    colok(24.90, "mengcolokin"),
    (25.50, "kabel", "dengung_listrik", rek("dengung_listrik", 0, 1.1, .08, .35), -15),
    (30.12, "menyala", "puser_nyala", rek("dengung_listrik", 0, 2.2, .3, .6, .8), -13),
    (30.20, "menyala", "kilau", kilau(), -14),
    (34.58, "jam 3 subuh", "jam_berdetak", rek("jam", 2.15, 1.6, .02, .3), -14),
    (36.40, "kecerahan full", "silau", naik(.5, 72, 96), -16),
    (37.66, "spakbor mulus", "kilau", kilau(), -10),
    (40.24, "guling", "guling_ngambek", rek("jaket", 1.4, .65, nada_=.85), -10),
    colok(43.38, "hurung", -10),
    colok(46.26, "menyolokin", -9),
    (47.20, "pake", "palu_turun", desir(.8, 180, 1600), -12),
    (47.98, "Thor", "petir", rek("petir", 1.08, 2.0, .005, .9), -5),
    colok(49.82, "tiga", -9), colok(50.00, "tiga", -9), colok(50.18, "tiga", -9),
    (51.10, "sunatan", "toa_hajatan", rek("toa", .35, .75, .02, .15), -14),
    (56.70, "ban jero", "perut_bergemuruh", rek("ngorok", 8.65, 1.2, .1, .3, .7), -14),
    (59.20, "Asep... Jule...", "bisikan", ruang(bisik_headset(1.2), 1.0, .4)[:72000], -16),
    (63.48, "Kunti Baddie", "angin_jendela", rek("angin", 50.2, 1.4, .4, .6), -16),
    (67.58, "voice note", "notif_vn", notif((76, 83)), -11),
    (68.08, "helikopter", "baling_heli", rek("kipas", 1, 1.8, .25, .5, .55), -10),
    (72.82, "parno", "detak_jantung", rek("jantung", 0, 3.1, .02, .5, 1.1, 45, 900), -10),
    (73.54, "menyerap energi", "serap_energi", naik(1.2, 48, 84), -14),
    (74.42, "Pak Wowo", "dengung_listrik", rek("dengung_listrik", 0, 1.6, .1, .5, .7), -14),
    *((t, "lampu sein", "sein_klik", rek("saklar", .22, .12), -12) for t in (76.58, 76.98, 77.38)),
    (79.95, "kucing", "kucing", rek("kucing", .7, .95, .02, .3), -11),
    (80.78, "keesokan harinya", "ayam_jago", rek("ayam_jago", 1.45, 1.0, .03, .3), -11),
    (84.80, "konter pulsa listrik", "petir_kecil", rek("petir", 1.08, 1.2, .005, .7, 1.3), -13),
    (88.22, "menolak", "nolak", pop(240, .16), -12),
    (92.50, "promo", "toa_promo", rek("toa", .35, .75, .02, .15, 1.1), -13),
    (95.52, "jam 7", "jam_berdetak", rek("jam", 4.15, 1.3, .02, .2), -13),
    (99.06, "full", "hp_full", notif((84, 91)), -10),
    *((t, "hitungan", "tombol_kalkulator", rangkai(.15, (0, ketik(), 1)), -15) for t in (99.74, 100.84, 101.74, 102.54, 103.42)),
    (103.98, "rupiah", "koin", rek("koin", 7.4, .9), -10),
    (106.38, "seadanya", "boing", boing(), -13),
    *malam(107.0, DUR, -24),
    (113.66, "jol weh", "putar_transformasi", desir(.7, 300, 2200), -14),
    (114.38, "jadi", "poof", desir(.3, 1200, 300), -11),
    (114.38, "jadi mie ayam", "kuah_dituang", rek("tuang", 1.0, 1.1, .1, .4), -10),
    (114.56, "mie ayam", "pop_mie", pop(700, .1), -12),
]

# ---------------------------------------------------------------- BGM horor gelap, mengikuti VO
M = Horor(DUR)
M.bed(0, 11.9, .95)                                   # hook: ngecas di puser
M.riser(12.3, .8)
M.bed(12.3, 23.5, .9, denyut=True)                    # HP 1%, charger ilang
M.riser(23.7, .8)
M.dengung(23.7, 27.0, 55, 0, .06)                     # nyolok kabel
M.kilap(25.5, 27.0, .014)
M.bed(27.05, 41.6, .9, mulai=2)                       # puser nyala
M.lapis(36.4, 38.6, (62, 66, 69, 74), .06, .3, .6)    # silau full / spakbor mulus
M.riser(41.8, .8)
M.bed(41.8, 51.7, .9, okt=1)                          # tetangga & Pak Wowo
M.sub(47.62, .10)                                     # Thor
for k in range(8):                                    # ajeb-ajeb
    M.tendang(55.58 + k * .24, .2)
M.dengung(56.6, 64.6, 46.25, .02, .09)                # suara dari perut, Kunti Baddie
M.kilap(61.0, 64.6, .016)
M.sub(66.42, .09)
M.bed(66.42, 77.6, .85, denyut=True, prog=(DM, BB))   # heli VN, parno, menyerap energi
M.dengung(72.8, 77.6, 43.65, .01, .06)
M.kotak_musik(77.9, 81, .07, 0, -20)                  # kalimat Arab
M.lapis(80.8, 86.5, (50, 57, 62, 66), .07, .8, .8)    # pagi, terdampar
M.bed(86.6, 93.9, .9, okt=1)
M.riser(94.0, .8)
M.bed(94.0, 106.9, .9, prog=(GM, A7))                 # jam 17, hitungan
M.dengung(107.1, 110.4, 46.25, .01, .08)              # "maka dari itu"
M.bed(110.5, DUR - .1, 1.0)                           # kembali ke motif awal -> loop
P.suara(CUE, M.hasil(2.6, .42), senyap=[(64.72, 66.10)])   # INNAMAA kering
for isi, akhir in baris:
    print(f"{akhir:7.2f} | {isi[:110]}")
