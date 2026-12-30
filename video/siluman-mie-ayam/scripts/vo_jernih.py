"""VO lebih bulat -> Assets/siluman-mie-ayam/vo/vo_bulat_jernih.wav (vo.mp3 dan vo_bulat.wav tidak disentuh). python scripts/vo_jernih.py
Badan suara (±210 Hz) ditebalkan, bagian jernih (3 kHz ke atas) dipertahankan, dinamika diratakan, keras -14 LUFS seperti VO video lain; waktunya sama dengan vo.mp3."""
import re, subprocess, sys
from pathlib import Path
import numpy as np
A = Path(__file__).resolve().parents[1]; V = Path(r"D:\Anim\Assets\siluman-mie-ayam\vo"); ASAL, HASIL, SR = V / "vo.mp3", V / "vo_bulat_jernih.wav", 48000
EQ = ("highpass=f=70,equalizer=f=210:t=o:w=1.1:g=2.5,equalizer=f=450:t=o:w=1:g=-1.5,equalizer=f=1500:t=o:w=1:g=1.5,equalizer=f=3200:t=o:w=1.2:g=4,highshelf=f=6500:g=2,"
      "acompressor=threshold=-26dB:ratio=3:attack=8:release=120:knee=6")
ff = lambda *a: subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-y", *map(str, a)], capture_output=True, check=True)  # noqa: E731
baca = lambda p, af="anull": np.frombuffer(ff("-v", "error", "-i", p, "-af", af, "-f", "f32le", "-ac", 1, "-ar", SR, "-").stdout, "<f4").astype(float)  # noqa: E731
def ukur(p, af="anull"):
    e = ff("-i", p, "-af", af + ",ebur128=peak=true", "-f", "null", "-").stderr.decode("utf8", "replace").split("Summary:")[1]
    return float(re.search(r"I:\s+(-?[\d.]+)", e)[1]), float(re.search(r"Peak:\s+(-?[\d.]+)", e)[1])
l0, p0 = ukur(ASAL); l1, _ = ukur(ASAL, EQ)
if "--timpa" not in sys.argv and HASIL.exists(): sys.exit(f"{HASIL} sudah ada")
ff("-v", "error", "-i", ASAL, "-af", f"{EQ},volume={-13.6 - l1:.2f}dB,aresample={SR * 4},alimiter=limit=0.89:attack=3:release=60:level=0:latency=1,aresample={SR}", "-ac", 1, "-c:a", "pcm_s24le", HASIL)
a, b = baca(ASAL), baca(HASIL); n = min(len(a), len(b)); m = 1 << 22
c = np.fft.irfft(np.fft.rfft(b[:n], m) * np.conj(np.fft.rfft(a[:n], m)), m); g = int(np.argmax(np.abs(c))); g -= m * (g > m // 2)
pita = lambda x: (lambda S, f: [round(10 * np.log10(S[(f >= p) & (f < q)].sum() / S.sum()), 1) for p, q in ((80, 300), (300, 800), (800, 2000), (2000, 5000), (5000, 12000))])(np.abs(np.fft.rfft(x)) ** 2, np.fft.rfftfreq(len(x), 1 / SR))  # noqa: E731
print("LUFS, puncak:", (l0, p0), "->", ukur(HASIL)); print("durasi:", len(a) / SR, "->", len(b) / SR, "| geser", round(g / SR * 1000, 2), "md"); print("pita 80-300/300-800/800-2k/2k-5k/5k-12k:", pita(a), "->", pita(b))
h = slice(int(4.97 * SR), int(5.42 * SR)); print("hening antar kalimat dB:", *(round(20 * np.log10(np.sqrt((x[h] ** 2).mean()) + 1e-9), 1) for x in (a, b)), "| terpotong:", int((np.abs(b) >= .999).sum()))
