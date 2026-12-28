"""Subtitle kata per kata ban stum untuk CapCut: python scripts/buat_subtitle.py

Teks: kolom "Subtitle (Indonesia)" di script_vo.md (baris 1-17), bahasa Indonesia penuh.
Waktu: Whisper per kata (postproduction/vo_alignment/whisper_vo1.json), digeser ke VO utama vo1_keul_rapat.wav
(kata setelah 13,39 dtk maju 0,088 dtk), dibatasi rentang baris = beat S01..S17 di beat_timing.json.
Kata subtitle dicocokkan ke kata Whisper (difflib); yang tidak cocok dibagi rata di antara jangkar terdekat.
Baris 9 "INNAMAA SYUDUDUU!!" ditulis apa adanya (waktu dari energi suara: 36,80 / 37,55-38,50 dtk); baris 5 (Arab) jadi kartu Arab + cara baca.
Keluaran (TANPA video gabungan, sesuai permintaan pemilik 20 Des):
  postproduction/capcut_handoff/subtitle_banstum.ass, subtitle_id_words.srt, subtitle_id_chunks.srt
"""
import difflib
import json
import re
import sys
from pathlib import Path

A = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(A.parent / "tools/post"))
from kit import Proyek  # noqa: E402

T = json.loads((A / "postproduction/vo_alignment/beat_timing.json").read_text(encoding="utf-8"))
DUR = T["end_sec"]
GESER = [(13.39, -.088)]
W = [dict(word=w["word"], start=w["start"] + sum(d for t0, d in GESER if w["start"] > t0))
     for w in json.loads((A / "postproduction/vo_alignment/whisper_vo1.json").read_text(encoding="utf-8"))["words"]]
mulai = [v[0] for v in T["beats"].values()] + [DUR]
RENTANG = {n: (mulai[n - 1], mulai[n]) for n in range(1, 18)}

SUB = {}
for ln in (A / "script_vo.md").read_text(encoding="utf-8").splitlines():
    m = re.match(r"\|\s*(\d+)\s*\|[^|]*\|[^|]*\|\s*([^|]+?)\s*\|[^|]*\|\s*$", ln)
    if m and 1 <= int(m.group(1)) <= 17:
        SUB[int(m.group(1))] = m.group(2)
assert len(SUB) == 17, sorted(SUB)
ARAB = (SUB[5], "Al-baqaratu tasyrabusy-syaaya fil-mathbakh")
AKHIR = {8: 36.45, 17: DUR - .05}     # 8: "kemarin" terdengar sampai 36,45 (energi suara), INNAMAA baru 36,80
ANGKA = {"satu": "1", "hiji": "1", "lima": "5", "113": "113"}


def norm(x):
    x = re.sub(r"[^a-z0-9]", "", x.lower())
    return ANGKA.get(x, x)


def waktu_baris(n):
    a, b = RENTANG[n]
    ws = [w for w in W if a - .05 <= w["start"] < b - .02]
    kata = SUB[n].replace("Dr. Doom", "Dr.Doom").split()   # satu token: "Dr" tidak terpisah dari "Doom"
    sm = difflib.SequenceMatcher(None, [norm(k) for k in kata], [norm(w["word"]) for w in ws], autojunk=False)
    t = [None] * len(kata)
    for i, j, size in sm.get_matching_blocks():
        for k in range(size):
            t[i + k] = ws[j + k]["start"]
    if t[0] is None:
        t[0] = max(a, ws[0]["start"])
    akhir = AKHIR.get(n, b - .02)        # tampil sampai baris berikutnya mulai (kata terakhir tidak terjepit)
    jangkar = [i for i, x in enumerate(t) if x is not None] + [len(kata)]
    for p, q in zip(jangkar, jangkar[1:]):
        t1 = t[q] if q < len(kata) else akhir - .2
        for k in range(p + 1, q):
            t[k] = t[p] + (t1 - t[p]) * (k - p) / (q - p)
    for k in range(1, len(t)):
        t[k] = max(t[k], t[k - 1] + .06)
    assert t[-1] < akhir, (n, t[-1], akhir)
    cocok = sum(s for *_, s in sm.get_matching_blocks())
    print(f"baris {n:2d}: {cocok}/{len(kata)} kata cocok Whisper, {t[0]:.2f}-{akhir:.2f} dtk")
    return " ".join(f"@{x:.2f} {w}" for x, w in zip(t, kata)), round(akhir, 2)


baris = []
for n in range(1, 18):
    if n == 5:
        continue
    if n == 9:   # Whisper tidak menangkap INNAMAA: waktu dari energi suara vo1_keul_rapat.wav (20 Des)
        baris.append(("@36.80 INNAMAA @37.55 SYUDUDUU!!", 38.50))
        continue
    baris.append(waktu_baris(n))

a5, b5 = RENTANG[5]
P = Proyek(A, "postproduction/vo_fix/vo1_keul_rapat.wav", DUR, "banstum")
P.subtitle(baris, kartu=[(a5, b5 - .05, ARAB[0], ARAB[1])])
