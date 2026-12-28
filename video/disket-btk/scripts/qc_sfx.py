"""Cek SFX: bagian hening, kenyaringan terhadap VO, bunyi terlalu pelan/telat. python video/disket-btk/scripts/qc_sfx.py"""
import subprocess
import numpy as np
import buat_sfx as B
from kit import SR
m = lambda p: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(p), '-af', 'pan=mono|c0=c0', '-f', 'f32le', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, '<f4').astype(float)
v, x = m(B.P.vo), m(B.P.ho / 'sfx_semua_disketbtk.wav')
n = min(len(v), len(x)); v, x = v[:n], x[:n]
db = lambda q: 20 * np.log10(max(1e-6, np.sqrt(np.mean(q ** 2)))) if len(q) else -120
S = lambda a, b: slice(int(a * SR), int(b * SR))
print('hening', [(a, b, round(db(x[S(a + .02, b - .02)]), 1)) for a, b in B.SENYAP], '| puncak VO+SFX', round(np.abs(v + x).max(), 2), '| rms VO', round(db(v[np.abs(v) > 1e-3]), 1))
W = .25
print('SFX menyaingi VO (beda < 3 dB):', [(round(float(t), 2), round(db(x[S(t, t + W)]) - db(v[S(t, t + W)]), 1)) for t in np.arange(0, n / SR - W, W) if db(v[S(t, t + W)]) > -35 and db(x[S(t, t + W)]) > db(v[S(t, t + W)]) - 3])
print('dtk, nama, panjang, awal bunyi, pusat Hz, dB puncak-50ms di trek, dB VO di saat itu')
for t, k, nm, y, d in sorted(B.CUE, key=lambda c: c[0]):
    e = np.abs(y); f = np.fft.rfftfreq(len(y), 1 / SR); p = np.abs(np.fft.rfft(y)) ** 2
    q = x[S(t, min(t + len(y) / SR, n / SR))]; w = int(.05 * SR)
    r = [db(q[i:i + w]) for i in range(0, max(1, len(q) - w), w)]
    print(f"{t:6.2f} {nm:24s} {len(y)/SR:5.2f} {np.argmax(e > .3 * e.max())/SR:5.2f} {int((f*p).sum()/p.sum()):6d} {max(r):6.1f} {db(v[S(t, t+.4)]):6.1f}")
