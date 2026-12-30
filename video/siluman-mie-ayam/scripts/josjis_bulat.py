"""Josjis tanpa gema dan lebih bulat, dari file asli -> Assets/audio/josjis/sfx_josjis_bulat.wav (file lain tidak disentuh).
Gema = dengung rendah di antara suku kata dan sesudah kata; ditutup per pita (suara vokal dan bunyi "s" punya buka-tutup sendiri), lalu EQ."""
import subprocess
from pathlib import Path
import numpy as np
J = Path(r"D:\Anim\Assets\audio\josjis"); SR, N, H = 48000, 1024, 128
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(J / "josjis_arka_unduhan.mp3"), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, "<f4").astype(float)
x = np.pad(x / np.abs(x).max(), N); w = np.hanning(N + 1)[:-1]
idx = range(0, len(x) - N, H); S = np.array([np.fft.rfft(x[i:i + N] * w) for i in idx]); f = np.fft.rfftfreq(N, 1 / SR); t = (np.array(idx) + N / 2 - N) / SR
tab = lambda *p: np.interp(t, *zip(*p))  # noqa: E731  (detik, dB)
vokal = tab((.055, -45), (.085, 0), (.165, 0), (.20, -30), (.225, -45), (.255, -40), (.28, 0), (.355, 0), (.39, -35), (.42, -60))
desis = tab((.02, -40), (.04, 0), (.17, 0), (.21, -10), (.235, -14), (.255, 0), (.42, 0), (.50, -25), (.53, -60))
b = np.clip((np.log2(np.maximum(f, 1)) - np.log2(1100)) / (np.log2(2200) - np.log2(1100)), 0, 1)       # 0 = pita vokal, 1 = pita desis
S = S * 10 ** ((vokal[:, None] * (1 - b) + desis[:, None] * b) / 20)
P = np.abs(S) ** 2; k = int(.045 * SR / H); ekor = np.zeros_like(P); ekor[k:] = P[:-k] * 10 ** (-60 * .045 / .45 / 10)       # sisa gema di bawah vokal (RT60 ±0,45 dtk)
S *= np.sqrt(np.maximum(1 - ekor / np.maximum(P, 1e-12), .10))
eq = lambda c, lebar, db: db * np.exp(-.5 * (np.log2(np.maximum(f, 1) / c) / lebar) ** 2)  # noqa: E731
E = eq(150, .55, 5) + eq(330, .5, 1) + eq(1800, .8, -2) - 6 * np.clip(np.log2(np.maximum(f, 1) / 3500), 0, 1) - 24 * np.clip(np.log2(75 / np.maximum(f, 1)), 0, 2)
S *= 10 ** (E / 20)
y = np.zeros(len(x)); n = np.zeros(len(x))
for i, q in zip(idx, S): y[i:i + N] += np.fft.irfft(q, N) * w; n[i:i + N] += w * w
y = (y / np.maximum(n, 1e-3))[N + int(.02 * SR):N + int(.54 * SR)]; y /= np.abs(y).max()
y = np.tanh(1.3 * y); m = int(.02 * SR); y[-m:] *= np.linspace(1, 0, m); y[:96] *= np.linspace(0, 1, 96); y *= .84 / np.abs(y).max()
subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "f64le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_s16le", str(J / "sfx_josjis_bulat.wav")], input=y.astype("<f8").tobytes(), check=True)
