# CapCut handoff — SHOT_07

| Item | Nilai |
|---|---|
| Klip | `renders/shots/SHOT_07.mp4` |
| Frame | 1–240 (240 frame, 4,000 dtk @ 60 fps), 1080×1920, H.264 CRF 16, yuv420p, tanpa audio |
| Render | Blender 5.2.3 Eevee, 32 sampel. Scene `scenes/shot_07.blend`, skrip `scripts/stage_shot_07.py` |
| Narasi | "Jadi iPhone menunjukkan arah. Geser ke kiri sedikit... ya, di situ!" |
| Timing | **Sementara** (belum ada VO) |
| Klaim | sos-04 (iPhone memandu orientasi arah pengguna menuju satelit) |

## Isi visual
- Tampilan close-up sudut pandang orang pertama (*POV / first-person perspective*) setinggi mata/dada menghadap ke layar iPhone di tangan.
- Layar menampilkan antarmuka penuntun satelit diegetik (ring sian, titik posisi satelit, dan panah petunjuk arah):
  - **Frame 1–50 (0,0–0,8 dtk):** Layar menunjukkan satelit berada di kiri arah pengguna (`-50°`). Latar belakang menampilkan pemandangan pegunungan dan pepohonan senja yang lembut (*depth of field* bokeh halus).
  - **Frame 51–160 (0,8–2,7 dtk):** Karakter memutar badan ke kiri sebesar 20° (*yaw*). Latar belakang pegunungan bergeser dinamis ke kanan di balik genggaman iPhone, sementara jarum panah dan titik satelit bergerak selaras menuju puncak ring (`0°`).
  - **Frame 161–200 (2,7–3,3 dtk):** Kondisi tersambung tercapai (`connected: 1.0`). Ring berubah dari sian menjadi hijau terang, jarum panah mengecil, dan ikon centang hijau muncul membesar dengan pantulan pop (*overshoot bounce*).
  - **Frame 201–240 (3,3–4,0 dtk):** Posisi terkunci stabil dengan gerak mikroskopis genggaman tangan alami (*handheld micro-sway*).
- Tidak ada teks, label, panah 2D, atau overlay grafis yang dibakar ke dalam frame 3D.

## Saran edit di CapCut
- **Framerate Pro**: Klip ini di-render pada **60 fps** sesuai permintaan untuk kehalusan animasi transisi UI dan putaran kamera. Timeline CapCut dapat dijalankan pada 60 fps atau disesuaikan dengan shot 30 fps lainnya.
- **Masuk:** sambungan (*cut*) dari SHOT_06 (satelit melesat keluar ke kiri), langsung kembali ke POV pengguna di bumi.
- **Ketukan narasi:**
  - *"Jadi iPhone menunjukkan arah."* saat layar pertama kali muncul (frame 1–50).
  - *"Geser ke kiri sedikit..."* saat badan berputar dan cakrawala bergeser (frame 51–150).
  - *"...ya, di situ!"* tepat saat ring berubah hijau dan centang hijau muncul (frame 160–200).
- **Keluar:** cut ke SHOT_08 (tampilan samping pendaki memegang iPhone di depan dada).
- **Scene SFX:** nada tik kompas UI lembut saat berputar + denting "ding" sukses bernada cerah saat centang hijau muncul.

## Catatan teknis
- **Render 60 FPS:** total 240 frame diproduksi secara konsisten dalam resolusi 1080×1920 tanpa frame hitam (*zero blank frames*), luma rata-rata 109.6–115.0.
- **Fokus Kamera:** kamera POV menggunakan lensa 65 mm dengan Depth of Field terkunci pada layar (`ANCHOR_ScreenCenter`), bukaan f/3.5 untuk menjaga ketajaman grafis layar sekaligus mempertahankan konteks alam bebas di latar belakang.

## Status
- [x] Klip dibuat dan dicek teknis (`ffprobe`: 1080×1920, 60 fps, 4,000 dtk, 240 frame, H.264)
- [x] QA visual frame terverifikasi (`SHOT_07_qa.json`)
- [ ] Diimpor ke CapCut — menunggu konfirmasi pengguna
- [ ] Diedit di CapCut — menunggu konfirmasi pengguna

Catatan gate: dirender atas permintaan pengguna ("lanjut render shot 7 60 fps") sesuai protokol stop-gate v4/v5 per-shot.


## Revisi 2026-11-19 (render ulang)
- Kamera POV digeser agar tangan tidak lagi menutupi sepertiga bawah layar; ponsel tetap di tengah.
- Klip baru: render ulang penuh, QA teknis lulus, 1080×1920, 60 fps, jumlah frame sesuai rencana. Gate: `WAITING_FOR_CAPCUT_IMPORT`.
- **Jika klip lama sudah ada di timeline CapCut, ganti dengan `renders/shots/SHOT_07.mp4` yang baru.** Frame dan MP4 lama disimpan di scratchpad sesi.
