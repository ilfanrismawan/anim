# Render penuh Dukun AS (25 Des 2026)

Paket: `exports/vast_bundle_20261225_0906.tar` (48 MB), 42 shot, 6.536 frame, 1080x1920, 60 fps, 64 sampel. Sudah dirender.

Kalau ada scene yang direvisi, buat ulang paketnya: `bash tools/vast_render/make_bundle.sh dukun-as`, lalu ganti nama tar di bawah.

Dari `D:\Anim` di Git Bash. Menyewa GPU berbayar; GPU dihapus otomatis saat selesai, gagal, atau lewat 90 menit:

```bash
HARGA=0.25 BATAS=5400 bash tools/vast_render/sewa_render.sh exports/vast_bundle_20261225_0906.tar dukun-as $(seq -f 'S%02g' 1 42)
```

Hasil: `dukun-as/renders/baru/Sxx.mp4`, satu MP4 per shot, tidak digabung.

## Hasil

RTX 4080, 09.15-09.53, biaya $0,163, GPU terbukti terhapus. 42 MP4 lolos cek ukuran, fps, dan jumlah frame.
S02 diperbaiki di PC setelahnya: kamera menembus tiang listrik dan daun tebu (31 frame dirender ulang, `clip_start` 0,8 m).
Scene S02 di paket tar masih versi lama; buat ulang paketnya sebelum merender lagi.
Cek kedipan: `python scripts/qc_kedip.py`.
