"""Subtitle kata per kata tidur-duluan untuk CapCut: python scripts/buat_subtitle.py

Teks: SUB di scripts/lock_timing.py (82 kalimat Indonesia penuh, satu per segmen Whisper, kata kasar sudah disensor).
Waktu: Whisper per kata (postproduction/vo_alignment/whisper_words_raw.json) dari "voice over.mp3", frame 1 = 0 dtk.
Kata subtitle dicocokkan ke kata Whisper segmennya (difflib); yang tidak cocok dibagi rata di antara jangkar.
Segmen Arab jadi kartu Arab + cara baca; "INNAMAA SYUDUDUU!!" ditulis apa adanya.
Keluaran (tanpa video gabungan): postproduction/capcut_handoff/subtitle_tidur_duluan.ass, subtitle_id_words.srt,
subtitle_id_chunks.srt (menimpa versi per kalimat dari lock_timing.py).
"""
import difflib
import json
import re
import sys
from pathlib import Path

A = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(A / "scripts"))
sys.path.insert(0, str(A.parent / "tools/post"))
from kit import Proyek  # noqa: E402
from lock_timing import SUB, W  # noqa: E402

DUR = json.loads((A / "postproduction/shot_timing.json").read_text(encoding="utf-8"))["total_frames"] / 60
ANGKA = {"sembilan": "9", "sepuluh": "10", "dua": "2", "lima": "5", "satu": "1", "tiga": "3"}


def norm(x):
    x = re.sub(r"[^a-z0-9]", "", x.lower())
    return ANGKA.get(x, x)


baris, kartu = [], []
for i, (seg, teks) in enumerate(zip(W, SUB)):
    ws = seg["words"]
    a = ws[0]["s"] if ws else seg["start"]
    nxt = W[i + 1]["start"] if i + 1 < len(W) else DUR
    akhir = round(min(nxt - .02, max(seg["end"], a + .3) + .5), 2)      # tahan ±0,5 dtk, tidak menabrak kalimat berikutnya
    if re.search(r"[\u0600-\u06FF]", teks):
        arab = re.search(r"\"(.+?)\"", teks).group(1)
        baca = re.search(r"\((.+?)\)", teks).group(1)
        kartu.append((seg["start"], akhir, arab, baca))
        continue
    kata = teks.split()
    if teks.startswith("INNAMAA"):
        t = [a, ws[-1]["s"] if len(ws) > 1 else a + (akhir - a) * .45]
    else:
        sm = difflib.SequenceMatcher(None, [norm(k) for k in kata], [norm(w["w"]) for w in ws], autojunk=False)
        t = [None] * len(kata)
        for p, q, n in sm.get_matching_blocks():
            for k in range(n):
                t[p + k] = ws[q + k]["s"]
        t[0] = a if t[0] is None else t[0]
        jk = [k for k, x in enumerate(t) if x is not None] + [len(kata)]
        for p, q in zip(jk, jk[1:]):
            t1 = t[q] if q < len(kata) else max(akhir - .2, t[p] + .1 * (q - p))
            for k in range(p + 1, q):
                t[k] = t[p] + (t1 - t[p]) * (k - p) / (q - p)
    for k in range(1, len(t)):
        t[k] = max(t[k], t[k - 1] + .06)
    assert t[-1] < akhir, (i + 1, teks, t, akhir)
    baris.append((" ".join(f"@{x:.2f} {w}" for x, w in zip(t, kata)), akhir))

P = Proyek(A, "voice over.mp3", DUR, "tidur_duluan")
P.subtitle(baris, kartu=kartu)
