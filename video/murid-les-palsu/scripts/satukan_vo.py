"""Lebarkan 6 jeda VO supaya josjis tidak menimpa kata, lalu tulis daftar SFX. Rekaman asli tidak diubah."""
import csv, subprocess, wave
from pathlib import Path
import numpy as np
from data_vo import *
P = Path(__file__).resolve().parents[1]; R = P.parents[1]; H = P / "postproduction/capcut_handoff"; SR = 48000
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(R / "Assets/murid-les-palsu/vo/vo_murid_les_palsu.mp3"), "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
x = np.frombuffer(raw, np.int16); out, i = [], 0
for m, d in SISIP:
    j = int(m * SR); assert np.abs(x[j - 480:j + 480].astype(int)).max() < 100, f"tidak senyap di {m}"
    out += [x[i:j].copy(), np.zeros(int(round(d * SR)), np.int16)]; i = j
out.append(x[i:].copy()); n = 240                     # tepi 5 md supaya sambungan tidak berbunyi klik
for a, b in zip(out[0::2], out[2::2]):
    a[-n:] = a[-n:] * np.linspace(1, 0, n); b[:n] = b[:n] * np.linspace(0, 1, n)
y = np.concatenate(out)
with wave.open(str(H / "voice_over_final.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y.tobytes())
for (t, k) in JOSJIS:                                  # bukti: VO senyap selama josjis
    q = y[int(t * SR):int((t + PANJANG) * SR)].astype(float); r = 20 * np.log10(np.sqrt((q ** 2).mean()) / 32768 + 1e-9)
    print(f"josjis {t:.2f} setelah '{k}', VO di bawahnya {r:.0f} dB"); assert r < -50
(H / "sfx").mkdir(exist_ok=True)
with open(H / "sfx/sfx_cues.csv", "w", newline="", encoding="utf-8") as f:
    c = csv.writer(f); c.writerow("no,mulai_dtk,kata_vo,nama,file,dB_terhadap_vo,gain".split(","))
    for n, (t, k) in enumerate(JOSJIS, 1): c.writerow([n, f"{t:.3f}", k, "josjis", "../../../../../Assets/audio/josjis/sfx_josjis.wav", 2, 0.6])
assert (H / "sfx/../../../../../Assets/audio/josjis/sfx_josjis.wav").resolve().exists()
print("durasi", len(y) / SR, "rencana", DUR)
