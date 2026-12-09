# CapCut handoff — SHOT_04

| Item | Nilai |
|---|---|
| Klip | `renders/shots/SHOT_04.mp4` |
| Frame | 1–210 (210 frame, 3,500 dtk @ 60 fps), 1080×1920, H.264 CRF 16, yuv420p, tanpa audio |
| Render | Blender 5.2.3 Eevee, 32 sampel. Scene `scenes/shot_04.blend`, skrip `scripts/stage_shot_04.py` (Native 60 fps) |
| Narasi | "Bukan ke menara HP. Tapi langsung ke satelit di luar angkasa!" |
| Timing | **Sementara** (belum ada VO) |
| Klaim | sos-02 (iPhone terhubung langsung ke satelit) |

## Isi visual
- Sudut rendah dari depan kaki pendaki: pendaki memegang HP dengan puncak gunung dan langit senja di belakangnya.
- Frame 1–12 diam, lalu kamera menengadah (tilt 30° → 62°, ease) ke langit kosong. Tidak ada menara di mana pun.
- Satu titik terang (satelit, ilustratif) melintas pelan dan makin terang mulai sekitar frame 30–55. Di akhir shot titik itu ada di langit sedikit di atas tengah bingkai.
- Langit makin gelap selama shot supaya titiknya kontras.
- Titik satelit diperbesar supaya terbaca di layar HP. Satelit asli jauh lebih jauh dan biasanya tidak terlihat seperti ini.
- Tidak ada teks atau overlay.

- **Revisi 2026-11-19:** klip 60 fps sebelumnya rusak (kamera menunduk ke tanah karena bug `math.sin(pitch)`). Sudah diperbaiki dan dirender ulang; ganti klip lama di CapCut kalau sempat diimpor.

## Saran edit di CapCut
- **Masuk:** hard cut dari SHOT_03.
- **Ketukan:** "Bukan ke menara HP" diucapkan saat kamera mulai menengadah (langit kosong). "satelit di luar angkasa!" diucapkan saat titik terang paling jelas (paruh akhir).
- **Keluar:** match cut atau zoom-in ke SHOT_05. Titik terang di akhir shot ini menjadi satelit di orbit; cocokkan posisi titik dengan satelit di frame pertama SHOT_05. Transisi zoom/scale-in singkat (6–8 frame) di CapCut cocok di sini.
- **Scene SFX:** nada naik/"riser" tipis selama tilt, ditambah "ping" kecil saat titik terang muncul.
- **Transition SFX:** whoosh lembut kalau memakai zoom-in ke SHOT_05.

## Status
- [x] Klip dibuat dan dicek teknis (ffprobe)
- [x] QA visual frame oleh Claude
- [ ] Diimpor ke CapCut — menunggu konfirmasi pengguna
- [ ] Diedit di CapCut — menunggu konfirmasi pengguna

Catatan gate: dirender atas permintaan pengguna ("Lanjut SHOT_04") sebelum SHOT_01–03 dikonfirmasi diimpor.
