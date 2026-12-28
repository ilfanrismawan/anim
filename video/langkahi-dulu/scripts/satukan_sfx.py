"""Lebur semua SFX jadi SATU klip untuk Editor Video, sama persis dengan setelan terakhir pemilik (geser, volume, potong per bunyi).

  python video/langkahi-dulu/scripts/satukan_sfx.py            lalu: python tools/post/masuk_editor.py langkahi-dulu --buka
  python video/langkahi-dulu/scripts/satukan_sfx.py --pisah    kembali ke satu klip per bunyi

Setelah buat_sfx.py dijalankan ulang, jalankan ini lagi. File per bunyi dan daftarnya (sfx_cues_satuan.csv) tidak dihapus.
"""
import csv
import shutil
import sys
import wave
from pathlib import Path

import numpy as np

A = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(A.parent / "tools/post"))
from kit import SR, Proyek, potong_bunyi, taruh

S = A / "postproduction/capcut_handoff/sfx"
csv_, satuan = S / "sfx_cues.csv", S / "sfx_cues_satuan.csv"
if "--pisah" in sys.argv:
    shutil.copy2(satuan, csv_)
    sys.exit("Kembali ke satu klip per bunyi; jalankan masuk_editor.py")
with open(csv_, encoding="utf-8", newline="") as f:
    R = list(csv.DictReader(f))
assert len(R) > 1, "sudah satu klip"
P = Proyek.buka(str(A))
a = P.atur_audio()
f = A / "postproduction/pengaturan_audio.json"
shutil.copy2(f, f.with_name("pengaturan_audio_sebelum_satu_sfx.json"))
n = int(round(P.dur_vo * SR))
x = np.zeros((2, n), "f4")
P.isi_banyak([S / r["file"] for r in R])
for r in R:
    u = a["ubah"].get(f"{r['mulai_dtk']}|{r['nama']}", {})
    if u.get("aktif", True):
        taruh(x, float(r["mulai_dtk"]) + u.get("geser", 0), potong_bunyi(P.isi(S / r["file"]), u), float(r["gain"]) * 10 ** (u.get("db", 0) / 20))
p = float(np.abs(x).max())
with wave.open(str(S / "semua_sfx.wav"), "wb") as h:
    h.setnchannels(2), h.setsampwidth(2), h.setframerate(SR)
    h.writeframes(np.round(x.T / p * .95 * 32767).astype("<i2").tobytes())
shutil.copy2(csv_, satuan)
with open(csv_, "w", newline="", encoding="utf-8") as h:
    csv.writer(h).writerows([list(R[0]), [1, "0.000", "semua", "semua_sfx", "semua_sfx.wav", "", f"{p / .95:.5f}"]])
print(f"{len(R)} bunyi -> semua_sfx.wav, {n / SR:.2f} dtk, puncak {p:.2f}")
