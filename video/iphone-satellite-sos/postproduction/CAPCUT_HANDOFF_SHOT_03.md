# CapCut handoff — SHOT_03

| Item | Nilai |
|---|---|
| Klip | `renders/shots/SHOT_03.mp4` |
| Frame | 1–210 (210 frame, 3,500 dtk @ 60 fps), 1080×1920, H.264 CRF 16, yuv420p, tanpa audio |
| Render | Blender 5.2.3 Eevee, 32 sampel. Scene `scenes/shot_03.blend`, skrip `scripts/stage_shot_03.py` (Native 60 fps) |
| Narasi | "Ternyata, iPhone 14 dan yang lebih baru masih bisa mengirim pesan." |
| Timing | **Sementara** (belum ada VO) |
| Klaim | sos-01 (iPhone 14 atau lebih baru) |

## Isi visual
- Makro lensa kamera belakang. Kamera lalu mundur sambil bergeser (ease in/out) sampai iPhone berdiri tegak terlihat tiga perempat dari belakang: punggung, sisi, tonjolan kamera dan tangan yang memegang.
- Cahaya hangat menyapu badan HP dari atas ke bawah, dengan latar langit senja buram.
- Model HP generik: bukan replika persis iPhone 14 dan tanpa logo. Tidak ada teks atau overlay.
- Revisi render: resolusi bayangan dinaikkan ke 0,1 mm (`shot_common.macro_shadows`) karena tepi bayangan di telapak tangan sempat bergerigi. Semua 105 frame dirender ulang.

## Saran edit di CapCut
- **Masuk:** hard cut dari SHOT_02 (layar → punggung HP). Kalau ingin efek "balik badan", bisa match cut pada gerak tangan.
- **Ketukan:** kata "iPhone 14" sebaiknya jatuh saat seluruh HP mulai terlihat (sekitar frame 60–70). "Ternyata" ada di bagian makro.
- **Keluar:** potong ke SHOT_04 (sudut rendah ke langit) setelah "mengirim pesan".
- **Scene SFX:** whoosh kecil mengikuti gerak kamera, atau "shimmer" lembut saat cahaya menyapu.
- **Transition SFX:** tidak perlu.
- **Catatan teks:** kalau ingin menampilkan teks "iPhone 14+", tambahkan di CapCut, bukan di Blender. Area langit kiri atas kosong.

## Status
- [x] Klip dibuat dan dicek teknis (ffprobe)
- [x] QA visual frame oleh Claude
- [ ] Diimpor ke CapCut — menunggu konfirmasi pengguna
- [ ] Diedit di CapCut — menunggu konfirmasi pengguna

Catatan gate: dirender atas permintaan pengguna ("Lanjut SHOT_03") sebelum SHOT_01/02 dikonfirmasi diimpor.
