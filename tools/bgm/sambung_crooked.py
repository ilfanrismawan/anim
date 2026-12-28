"""Sambungkan rekaman asli (utuh, sampel per sampel) dengan lanjutan orkestra. Pakai: sambung_crooked.py lanjutan.wav keluaran.wav"""
import subprocess, sys, wave
import numpy as np
SR = 48000; UJUNG = 60 * SR; DOWNBEAT = 59.75                             # rekaman asli berhenti tepat di 60,000 s; ketukan 1 terakhir di 59,75 s
def baca(p): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, "<f4").reshape(-1, 2).astype(float)
A = baca("D:/Anim/Assets/bgm/The Crooked Waltz.mp3")[:UJUNG]; L = baca(sys.argv[1])
# --- samakan warna: selisih spektrum rata-rata (1/3 oktaf, dibatasi) terhadap 40 detik terakhir lagu asli
def spek(x):
    n = 8192; w = np.hanning(n); return np.fft.rfftfreq(n, 1 / SR), sum((np.abs(np.fft.rfft(x[i:i + n].T * w)) ** 2).mean(0) for i in range(0, len(x) - n, n)) / (len(x) // n)
f, a = spek(A[20 * SR:]); _, l = spek(L[SR:75 * SR]); pus = 31.5 * 2 ** (np.arange(29) / 3)
pita = lambda s: np.array([10 * np.log10(s[(f >= c * 2 ** (-1 / 4)) & (f < c * 2 ** (1 / 4))].mean() + 1e-20) for c in pus])
d = pita(a) - pita(l); d -= np.median(d[6:24]); d = np.convolve(np.pad(d, 1, "edge"), [.25, .5, .25], "valid"); d = np.clip(d, -6, np.where(pus > 5500, 10, 6))
def fasemin(F, db, n=8192):
    c = np.fft.irfft(np.interp(np.log(np.maximum(np.fft.rfftfreq(n, 1 / SR), 1)), np.log(F), db) * np.log(10) / 20, n); c[1:n // 2] *= 2; c[n // 2 + 1:] = 0
    return np.fft.irfft(np.exp(np.fft.rfft(c, n)), n)[:n // 2] * np.linspace(1, 0, n // 2) ** .5
def konv(x, h): N = 1 << int(np.ceil(np.log2(len(x) + len(h)))); return np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(h, N), N)[:len(x)]
h = fasemin(pus, d); L = np.stack([konv(L[:, c], h) for c in (0, 1)], 1)
print("EQ penyama (dB):", {int(c): round(float(v), 1) for c, v in zip(pus, d)})
# --- samakan keras: tema lanjutan (18 dtk pertama) = 18 dtk terakhir asli
rms = lambda x: np.sqrt((x ** 2).mean()); L *= rms(A[-18 * SR:]) / rms(L[SR:19 * SR])
# --- ekor: teruskan gelombang asli lewat prediksi linear (Burg), lalu pudar
def ekor(x, n, p=1400):
    f_, b_ = x[1:].copy(), x[:-1].copy(); ar = np.array([1.0])
    for _ in range(p):
        k = -2 * (f_ @ b_) / (f_ @ f_ + b_ @ b_ + 1e-20); ar = np.r_[ar, 0] + k * np.r_[ar, 0][::-1]; f_, b_ = (f_ + k * b_)[1:], (b_ + k * f_)[:-1]
    y = np.r_[x[-p:], np.zeros(n)]; r = -ar[1:][::-1]
    for i in range(p, p + n): y[i] = r @ y[i - p:i]
    return y[p:]
n = int(1.1 * SR); RUSAK = 12                                         # 12 sampel terakhir cacat oleh pemotongan: jangan dipakai sebagai dasar prediksi
E = np.stack([ekor(A[-int(.45 * SR):-RUSAK, c], n + RUSAK) for c in (0, 1)], 1); selisih = A[-1] - E[RUSAK - 1]; E = E[RUSAK:]; E[:96] += selisih * np.cos(np.linspace(0, np.pi / 2, 96))[:, None] ** 2; t = np.arange(n) / SR
E *= (np.exp(-t / .38) * np.cos(np.clip(t / 1.1, 0, 1) * np.pi / 2))[:, None]
# prediksi linear kehilangan nada tinggi: isi dengan gema ruangan pendek dari 1 detik terakhir lagu asli, disamakan per pita
acak = np.random.default_rng(5); q = int(.9 * SR); src = np.r_[A[-SR:-RUSAK], np.zeros((n + RUSAK, 2))]; F_ = np.fft.rfftfreq(len(src), 1 / SR)
for c in (0, 1):
    basah = konv(src[:, c], acak.normal(0, 1, q) * np.exp(-np.arange(q) / SR / .16)); X, Z, S_ = np.fft.rfft(src[:, c]), np.fft.rfft(basah), np.fft.rfft(np.r_[np.zeros(SR), E[:, c]])
    for lo, hi in ((190, 380), (380, 700), (700, 1400), (1400, 2800), (2800, 5600), (5600, 16000)):
        W = np.exp(-.5 * (np.maximum(np.maximum(lo - F_, F_ - hi), 0) / (lo * .15)) ** 2); z = np.fft.irfft(Z * W, len(src)); y = np.fft.irfft(X * W, len(src)); w8 = int(.06 * SR); k = rms(y[SR - 600 - w8:SR - 600]) / rms(z[SR:SR + w8])
        E[:, c] += z[SR:SR + n] * k * .85 * np.minimum(1, np.arange(n) / 60) * np.cos(np.clip(t / 1.1, 0, 1) * np.pi / 2)
i0 = int((60.0 - DOWNBEAT + .15) * SR); B = L[i0:].copy(); m = int(.012 * SR); B[:m] *= np.linspace(0, 1, m)[:, None]; print("bunyi lanjutan yang terbuang sebelum sambungan: %.4f" % np.abs(L[:i0]).max())
B[:n] += E
c = .97; B64 = 64; g = np.abs(B).max(1); g = np.pad(g, (0, -len(g) % B64)).reshape(-1, B64).max(1); g = np.minimum(1, c / np.maximum(np.lib.stride_tricks.sliding_window_view(np.pad(g, 12, "edge"), 25).max(1), 1e-9))
w = np.hanning(15)[1:-1]; g = np.convolve(np.pad(g, 6, "edge"), w / w.sum(), "valid"); B *= np.interp(np.arange(len(B)), np.arange(len(g)) * B64 + 32, g)[:, None]; print("limiter lanjutan maks %.1f dB" % (20 * np.log10(g.min())))
Y = np.r_[A, B]
with wave.open(sys.argv[2], "wb") as wv:
    wv.setnchannels(2); wv.setsampwidth(3); wv.setframerate(SR); wv.writeframes((np.clip(Y, -1, 1 - 2 ** -23) * 2 ** 23).round().astype("<i4").reshape(-1, 1).view(np.uint8).reshape(-1, 4)[:, :3].tobytes())
# --- cek sambungan
x = Y.mean(1); print("panjang %.2f s; loncatan di sambungan %.4f vs loncatan khas %.4f" % (len(Y) / SR, np.abs(x[UJUNG] - x[UJUNG - 1]), np.percentile(np.abs(np.diff(x[UJUNG - SR:UJUNG])), 99)))
db = lambda a, b: round(float(20 * np.log10(rms(Y[int(a * SR):int(b * SR)]) + 1e-9)), 1)
print("RMS 59-62 per 0,1 s", [db(59 + k / 10, 59.1 + k / 10) for k in range(30)]); print("RMS per 4 s dari 40", [db(q, q + 4) for q in range(40, int(len(Y) / SR) - 3, 4)])
