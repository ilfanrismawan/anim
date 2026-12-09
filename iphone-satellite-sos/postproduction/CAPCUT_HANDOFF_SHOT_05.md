# CapCut handoff — SHOT_05

| Item | Nilai |
|---|---|
| Klip | `renders/shots/SHOT_05.mp4` |
| Frame | 1–180 (180 frame, 3,000 dtk @ 60 fps), 1080×1920, H.264 CRF 16, yuv420p, tanpa audio |
| Render | Blender 5.2.3 Eevee, 32 sampel. Scene `scenes/shot_05.blend`, skrip `scripts/stage_shot_05.py` (Native 60 fps) |
| Narasi | "Satelit itu sangat jauh di atas Bumi." |
| Timing | **Sementara** (belum ada VO) |
| Klaim | sos-03 (satelit jauh dari Bumi) |

## Isi visual
- Tarikan mundur multi-skala. Dibuka sangat dekat permukaan Bumi dengan titik suar oranye yang menandai lokasi pendaki (penanda konseptual).
- Kamera mundur dan naik (ease) sampai lengkung Bumi berada di seperempat bawah dan satelit generik melayang di sepertiga atas, tepat di atas titik suar. Posisi orbit dihitung supaya satelit ada di atas lokasi tersebut (selisih 0,08°).
- **Tidak sesuai skala:** jari-jari Bumi 10 unit, orbit 14,5 unit, dan satelit diperbesar. Daratan di sekitar suar adalah daratan prosedural generik, bukan lokasi nyata.
- Tidak ada teks atau overlay.

## Saran edit di CapCut
- **Masuk:** dari akhir SHOT_04 (titik terang di langit). Zoom/scale transition singkat ke frame awal ini, atau hard cut; titik suar di tengah frame 1 menjadi jangkar mata.
- **Ketukan:** "sangat jauh" diucapkan saat satelit muncul di atas (frame ±55–90).
- **Keluar:** hard cut ke SHOT_06 (satelit melintas cepat). Arah pandang tetap sama.
- **Scene SFX:** dengung ruang angkasa rendah yang makin keras saat kamera menjauh, ditambah whoosh tarik-mundur.
- **Transition SFX:** whoosh lembut kalau memakai zoom dari SHOT_04.

## Catatan teknis (penting untuk shot luar angkasa berikutnya)
- **Driver properti:** mengubah properti kontrol lewat Python butuh `update_tag()`, kalau tidak driver tidak dievaluasi. Sudah diperbaiki di skrip.
- **Bug aset `space_set`:** kemiringan orbit tidak berpengaruh karena urutan euler. Diperbaiki di level shot dengan `rotation_mode = "ZXY"`.
- **Frame hitam dan render lambat:** penyebabnya bola awan transparan yang ikut menghasilkan bayangan, ditambah texel bayangan matahari 1 mm pada skala Bumi. Di GPU 2 GB (Vega 8) ini membuat render 56–116 dtk/frame dan frame hitam yang menular ke frame berikutnya. Perbaikan: awan/atmosfer tanpa bayangan, texel bayangan 2 cm, pool bayangan 256 MB. Hasilnya ±1 dtk/frame dan tidak ada frame hitam.

## Status
- [x] Klip dibuat dan dicek teknis (ffprobe)
- [x] QA visual frame oleh Claude
- [ ] Diimpor ke CapCut — menunggu konfirmasi pengguna
- [ ] Diedit di CapCut — menunggu konfirmasi pengguna

Catatan gate: dirender atas permintaan pengguna ("Lanjut SHOT_05") sebelum SHOT_01–04 dikonfirmasi diimpor.
