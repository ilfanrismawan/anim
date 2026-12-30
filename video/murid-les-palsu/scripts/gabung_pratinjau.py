"""Pratinjau gabungan (360x640, 20 fps): semua klip + VO + SFX + BGM -> qa/pratinjau/pratinjau_gabungan.mp4. Bukan hasil akhir.
Gambar diambil menurut waktu VO (bukan disambung per klip) supaya pembulatan 20 fps tidak menggeser suara."""
import json, subprocess, sys
from pathlib import Path
A = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(A.parents[1] / "tools/post"))
import numpy as np
from kit import SR, Proyek
HO, Q = A / "postproduction/capcut_handoff", A / "qa/pratinjau"
S = json.loads((A / "shot_timing.json").read_text(encoding="utf8")); N = S[-1]["frame_end"]
F = {q["shot"]: sorted((Q / "frame" / q["shot"]).glob("f_*.jpg")) for q in S}
for q in S:
    n = -(-(q["frame_end"] - q["frame_start"] + 1) // 3); assert abs(len(F[q["shot"]]) - n) <= 1, (q["shot"], len(F[q["shot"]]), n)
def baca(f):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(b, "<f4").reshape(-1, 2).T.astype(float); n = int(N / 60 * SR); return np.pad(x, ((0, 0), (0, max(0, n - x.shape[1]))))[:, :n]
vo, sfx, bgm = baca(HO / "voice_over_final.wav"), baca(HO / "sfx_semua_muridlespalsu.wav"), baca(HO / "bgm_muridlespalsu.mp3")
rv = Proyek.rms(vo); g = rv * 10 ** (-15 / 20) / Proyek.rms(bgm)
w = int(.05 * SR); e = np.sqrt(np.convolve(vo[0] ** 2, np.ones(w) / w, "same")); k = np.ones(int(.25 * SR)); duk = np.convolve((e > .15 * rv).astype(float), k / len(k), "same")
bgm = bgm * g * (1.6 - .6 * duk)                                  # sedikit naik di sela ucapan
y = vo + sfx + bgm; p = np.abs(y).max(); y *= min(1, .95 / p)
db = lambda x: 20 * np.log10(max(1e-9, Proyek.rms(x)))
print(f"VO {db(vo):.1f} dB, SFX {db(sfx):.1f}, BGM {db(bgm):.1f}, puncak campuran {p:.2f}")
t = Q / "campuran.wav"; Proyek.wav(y, t); out = Q / "pratinjau_gabungan.mp4"
ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "image2pipe", "-framerate", "20", "-c:v", "mjpeg", "-i", "-", "-i", str(t), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "44100", "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-t", f"{N / 60:.3f}", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
j = 0
for f in range(1, N + 1, 3):
    while f > S[j]["frame_end"]: j += 1
    L = F[S[j]["shot"]]; ff.stdin.write(L[min(len(L) - 1, round((f - S[j]["frame_start"]) / 3))].read_bytes())
ff.stdin.close(); assert ff.wait() == 0; t.unlink(); print(out)
