"""Samakan warna dan naik-turun volume render penuh dengan versi acuan. Pakai: samakan_crooked.py render.wav acuan.wav keluaran.wav"""
import subprocess, sys, wave
import numpy as np
SR = 48000
def baca(p): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, "<f4").reshape(-1, 2).astype(float)
X, R = baca(sys.argv[1]), baca(sys.argv[2]); n = 8192; f = np.fft.rfftfreq(n, 1 / SR); pus = 31.5 * 2 ** (np.arange(29) / 3)
def pita(x): s = sum((np.abs(np.fft.rfft(x[i:i + n].T * np.hanning(n))) ** 2).mean(0) for i in range(0, len(x) - n, n)); return np.array([10 * np.log10(s[(f >= c * 2 ** -.25) & (f < c * 2 ** .25)].mean() + 1e-20) for c in pus])
def fasemin(F, db):
    c = np.fft.irfft(np.interp(np.log(np.maximum(f, 1)), np.log(F), db) * np.log(10) / 20, n); c[1:n // 2] *= 2; c[n // 2 + 1:] = 0
    return np.fft.irfft(np.exp(np.fft.rfft(c, n)), n)[:n // 2] * np.linspace(1, 0, n // 2) ** .5
def konv(x, h): N = 1 << int(np.ceil(np.log2(len(x) + len(h)))); return np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(h, N), N)[:len(x)]
d = pita(R[:60 * SR]) - pita(X[:60 * SR]); d -= np.median(d[6:24]); d = np.clip(np.convolve(np.pad(d, 1, "edge"), [.25, .5, .25], "valid"), -6, np.where(pus > 5500, 8, 6)); h = fasemin(pus, d)
X = np.stack([konv(X[:, c], h) for c in (0, 1)], 1); print("EQ:", {int(c): round(float(v), 1) for c, v in zip(pus, d)})
H = 2400; w = np.hanning(39); w /= w.sum()                                 # jendela halus +-1 dtk
def lvl(x): e = (x[:len(x) // H * H] ** 2).mean(1).reshape(-1, H).mean(1); return 10 * np.log10(np.convolve(np.pad(e, 19, "edge"), w, "valid") + 1e-8)
a, r = lvl(X), lvl(R); k = min(len(a), len(r)); g = r[:k] - a[:k]; tengah = np.median(g); g = tengah + np.clip(g - tengah, -6, 6); g = np.convolve(np.pad(g, 10, "edge"), np.ones(21) / 21, "valid")
print("koreksi volume dB (p5, p50, p95):", np.percentile(g, [5, 50, 95]).round(1).tolist()); X *= 10 ** (np.interp(np.arange(len(X)), np.arange(k) * H + H / 2, g) / 20)[:, None]
B = 64; G = np.abs(X).max(1); G = np.pad(G, (0, -len(G) % B)).reshape(-1, B).max(1); G = np.minimum(1, .89 / np.maximum(np.lib.stride_tricks.sliding_window_view(np.pad(G, 12, "edge"), 25).max(1), 1e-9)); v = np.hanning(15)[1:-1]
G = np.convolve(np.pad(G, 6, "edge"), v / v.sum(), "valid"); X *= np.interp(np.arange(len(X)), np.arange(len(G)) * B + 32, G)[:, None]; print("limiter maks %.1f dB" % (20 * np.log10(G.min())), "panjang %.1f s" % (len(X) / SR))
with wave.open(sys.argv[3], "wb") as wv: wv.setnchannels(2); wv.setsampwidth(3); wv.setframerate(SR); wv.writeframes((X * 8388607).round().astype("<i4").reshape(-1, 1).view(np.uint8).reshape(-1, 4)[:, :3].tobytes())
