"""Tempel dua rekaman revisi ke VO asli, simpan ke file baru: python video/tukang-ledeng/scripts/satukan_vo.py
File asli dan file revisi tidak diubah. Panjang total sama dengan rekaman asli."""
import subprocess, wave
from pathlib import Path
import numpy as np
A = Path(__file__).resolve().parents[1]
SR = 44100
ASLI = A / "vo tukang ledeng.mp3"
R1 = A / "revisi Keisukkan harinyah, you buka lagih tutupnyah..mp3"
R2 = A / "revisi si Dia yang bilang paling ayam goyeng..mp3"
KELUAR = A / "postproduction/capcut_handoff/voice_over_final.wav"
# (file, potongan revisi, slot di VO asli yang dikosongkan, tempat bicara dimulai dan berakhir)
TAMBAL = [
    (R1, 0.03, 1.36, 31.56, 32.86, 31.62, 32.80),   # Keisukan harinyah
    (R2, 0.02, 1.24, 76.33, 77.61, 76.38, 77.56),   # si Dia yang bilang
    (R2, 1.60, 3.19, 77.61, 79.22, 77.66, 79.12),   # paling ayam goyeng
]

def baca(f, af=None, ss=None, to=None):
    c = ["ffmpeg", "-v", "error", "-i", str(f)]
    fl = ([f"atrim={ss}:{to},asetpts=PTS-STARTPTS"] if ss is not None else []) + ([af] if af else [])
    c += (["-af", ",".join(fl)] if fl else []) + ["-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.float32).copy()

def keras(x):
    b = x[: len(x) // 882 * 882].reshape(-1, 882); r = np.sqrt((b ** 2).mean(1))
    return np.sqrt((r[r > 0.03] ** 2).mean())

def main():
    y = baca(ASLI); awal = y.copy(); n = int(.008 * SR)
    for f, s, e, k0, k1, b0, b1 in TAMBAL:
        t = (e - s) / (b1 - b0)
        p = baca(f, f"rubberband=tempo={t:.5f}:formant=preserved:pitchq=quality", s, e)
        i, j, a = round(k0 * SR), round(k1 * SR), round(b0 * SR)
        p = p[: j - a]
        g = min(keras(awal[i:j]) / keras(p), .97 / abs(p).max()); p = p * g
        p[:n] *= np.linspace(0, 1, n); p[-n:] *= np.linspace(1, 0, n)
        y[i:i + n] *= np.linspace(1, 0, n); y[j - n:j] *= np.linspace(0, 1, n); y[i + n:j - n] = 0
        y[a:a + len(p)] += p
        print(f"{b0:.2f}-{b0 + len(p) / SR:.2f} tempo x{t:.2f}, gain {20 * np.log10(g):+.1f} dB, puncak {abs(p).max():.2f}")
    assert len(y) == len(awal) and abs(y).max() <= 1.0, abs(y).max()
    luar = np.ones(len(y), bool)
    for _, _, _, k0, k1, *_ in TAMBAL: luar[round(k0 * SR):round(k1 * SR)] = False
    assert (y[luar] == awal[luar]).all()
    KELUAR.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(KELUAR), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).round().astype("<i2").tobytes())
    print(f"{KELUAR.name}: {len(y) / SR:.3f} dtk; di luar tambalan sama persis dengan asli")

if __name__ == "__main__":
    main()
