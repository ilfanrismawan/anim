# CapCut handoff — SHOT_06

| Item | Nilai |
|---|---|
| Klip | `renders/shots/SHOT_06.mp4` |
| Frame | 1–150 (150 frame, 2,500 dtk @ 60 fps), 1080×1920, H.264 CRF 16, yuv420p, tanpa audio |
| Render | Blender 5.2.3 Eevee, 32 sampel. Scene `scenes/shot_06.blend`, skrip `scripts/stage_shot_06.py` (Native 60 fps) |
| Narasi | "Dan ia bergerak sangat cepat." |
| Timing | **Sementara** (belum ada VO) |
| Klaim | sos-03 (satelit bergerak di orbit dengan kecepatan orbital tinggi) |

## Isi visual
- Tampilan medium simetris (*front-on-symmetry*) dengan kamera terkunci (*locked camera*).
- Latar belakang menampilkan kelengkungan planet Bumi biru dengan daratan prosedural dan lapisan atmosfer di ~65% bagian bawah frame, serta langit ruang angkasa berbintang di bagian atas.
- Satelit generik melesat cepat melintasi frame secara horizontal dari kanan ke kiri:
  - **Frame 1:** satelit berada tepat di luar batas kanan frame, mulai masuk.
  - **Frame 75:** satelit berada tepat di tengah frame pada ukuran medium (~75% lebar portrait frame termasuk sayap panel surya).
  - **Frame 150:** satelit telah keluar bersih melewati batas kiri frame.
- **Tidak sesuai skala:** ukuran Bumi, satelit, dan tinggi orbit merupakan visualisasi bergaya (*stylized explanatory metaphor*).
- Tidak ada teks, label, panah, atau overlay 2D yang dibakar ke dalam render 3D.

## Saran edit di CapCut
- **Masuk:** sambungan langsung (*hard cut*) dari SHOT_05 setelah tarikan mundur menampakkan Bumi dan satelit di orbit. Arah orientasi konsisten dengan kelengkungan Bumi di bagian bawah frame.
- **Ketukan narasi:**
  - *"Dan ia bergerak..."* diucapkan saat satelit masuk dari kanan frame (frame 1–25).
  - *"...sangat cepat"* diucapkan saat satelit melesat melewati tengah dan keluar ke sisi kiri frame (frame 35–65).
- **Keluar:** cut ke SHOT_07 (kembali ke interaksi layar iPhone di tanah).
- **Scene SFX:** whoosh / desingan satelit melintas cepat di ruang hampa (*stylized sci-fi orbital flyby sound*).
- **Transition SFX:** whoosh singkat penegas pergerakan cepat.

## Catatan teknis
- **Driver properti:** properti kontrol `orbit_deg` dianimasikan secara linier dari 122.0° ke 135.0° (rentang 13.0°) untuk menghasilkan kecepatan jelajah orbit yang konstan dan meyakinkan.
- **Optimasi memori GPU:** bayangan awan dan atmosfer dimatikan (`visible_shadow = False`), resolusi bayangan lampu dibatasi 0.02, dan shadow pool diset ke 256 MB sehingga seluruh 75 frame ter-render tanpa gangguan VRAM atau frame hitam.
- **Validasi QA:** 75 frame kontigu terverifikasi, ukuran 1080×1920 seragam, luma rata-rata 121.1–123.5, tanpa frame hitam (*zero blank frames*).

## Status
- [x] Klip dibuat dan dicek teknis (`ffprobe`: 1080×1920, 30 fps, 2,500 dtk, 75 frame, H.264)
- [x] QA visual frame terverifikasi (`SHOT_06_qa.json`)
- [ ] Diimpor ke CapCut — menunggu konfirmasi pengguna
- [ ] Diedit di CapCut — menunggu konfirmasi pengguna

Catatan gate: dirender atas permintaan pengguna ("Lanjut render shot_06") sesuai protokol stop-gate v4/v5 per-shot.
