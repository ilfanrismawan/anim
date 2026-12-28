"""Cek BGM + SFX terhadap VO dengan pencampur Editor Video: python scripts/qc_audio.py -> qa/tmp/campuran.wav"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import buat_audio as B
from kit import SR
P = B.P; a = P.atur_audio(); vo = P.vo_potong(a).copy(); bg, _ = P.track_musik(a); sf = P.track_sfx(a)
n = min(vo.shape[1], bg.shape[1], sf.shape[1]); vo, bg, sf = (x[:, :n].mean(0).astype(float) for x in (vo, bg, sf))
db = lambda q: 20 * np.log10(max(1e-6, np.sqrt(np.mean(q ** 2)))); S = lambda p, q: slice(int(p * SR), int(q * SR))
print("rata2 dB: VO", round(db(vo[np.abs(vo) > 1e-3]), 1), "BGM", round(db(bg), 1), "SFX", round(db(sf[np.abs(sf) > 1e-4]), 1), "| puncak campuran", round(np.abs(vo + bg + sf).max(), 2))
print("hening BGM", [(p, q, round(db(bg[S(p + .06, q - .06)]))) for p, q in B.SENYAP_BGM]); print("hening SFX", [(p, q, round(db(sf[S(p + .06, q - .06)]))) for p, q in B.SENYAP])
W = .25; T = np.arange(0, n / SR - W, W)
print("menyaingi VO (<6 dB):", [(round(float(t), 2), round(float(db((bg + sf)[S(t, t + W)]) - db(vo[S(t, t + W)])), 1)) for t in T if db(vo[S(t, t + W)]) > -23 and db((bg + sf)[S(t, t + W)]) > db(vo[S(t, t + W)]) - 6])
print("BGM per 5 dtk:", [round(db(bg[S(t, t + 5)])) for t in range(0, 90, 5)])
alas = ("angin", "mesin"); tl, lemah, seen = [], [], set()
for t, k, nm, y, d in sorted(B.CUE, key=lambda c: c[0]):
    e = np.abs(y); i = np.argmax(e > .3 * e.max()) / SR; L = len(y) / SR
    if i > .12 and not nm.startswith(alas): tl.append((t, nm, round(float(i), 2)))
    z = S(t, min(t + min(L, .5), n / SR)); r = db(sf[z]) - db((bg + vo)[z])
    if nm not in seen: seen.add(nm); lemah.append((round(t, 1), nm, round(r)))
print("awal telat:", tl); print("SFX terhadap VO+BGM (dB):", lemah)
x = np.stack([vo + bg + sf] * 2); P.wav(x.astype("f4"), P.akar / "qa/tmp/campuran.wav", .7)
