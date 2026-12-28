# CapCut handoff — SHOT_11

| Item | Nilai |
|---|---|
| Klip | `renders/shots/SHOT_11.mp4` |
| Frame | 1–180 (180 frame, 3,000 dtk @ 60 fps), 1080×1920, H.264 CRF 16, yuv420p, tanpa audio |
| Render | Blender 5.2.3 Eevee, 32 sampel. Scene `scenes/shot_11.blend`, skrip `scripts/stage_shot_11.py` (Native 60 fps) |
| Narasi | "Jalan ke satelit itu sempit. Hanya pesan kecil yang muat." |
| Timing | **Sementara** (belum ada VO) |
| Klaim | sos-03 (bandwidth satelit sangat rendah; throughput paket kecil) |

## Isi visual
- Tampilan simetris depan (*front-on symmetry*) memperlihatkan metafora visual saluran transmisi satelit: tabung sinyal sempit bercahaya biru transparan dengan cincin-cincin cyan yang membentang vertikal memenuhi bingkai 9:16.
- Di ujung paling atas tabung sinyal, satelit komunikasi terlihat jelas mengorbit dengan bodi emas dan antena piringan menghadap ke bawah menembus tabung.
- Di bagian depan/bawah, blok pesan teks yang belum terkompresi (terdiri dari 3 gelembung pesan berdampingan selebar 1,76 m) melayang naik menuju mulut tabung (diameter 0,64 m).
- Pada frame 45–55, balok pesan menabrak bibir bercahaya (*PIPE_Rim*) tabung, mengalami pantulan benturan halus (*subtle impact recoil & wobble*), dan tersangkut karena ukurannya yang terlalu lebar.
- Kamera bergerak maju secara perlahan (*dolly-in*) mendekati titik hambatan mulut tabung untuk menegaskan keterbatasan bandwidth.
- Tidak ada teks atau angka artifisial yang dibakar ke dalam render 3D (visual clean).

## Saran edit di CapCut
- **Masuk:** sambungan (*cut*) langsung dari SHOT_10 (setelah penampang gedung tinggi memperlihatkan sinyal terblokir).
- **Ketukan narasi:**
  - *"Jalan ke satelit itu sempit..."* sinkron dengan tampilan vertikal pipa sempit dari bawah ke satelit di atas (frame 1–55).
  - *"...Hanya pesan kecil yang muat."* sinkron dengan momen benturan balok pesan tersangkut di bibir pipa (frame 55–150).
- **Keluar:** cut ke SHOT_12 (tampilan kuesioner ringkas di layar iPhone).
- **Scene SFX:** efek audio denting benturan tumpul (*soft thud / hollow bump*) saat balok pesan menabrak bibir tabung sempit.

## Catatan teknis
- **Render 60 FPS:** 180 frame diproduksi dalam resolusi 1080×1920 pada 60 fps.
- **Pencahayaan & Material:** Tabung berorientasi emissive + Alpha blended glass dengan rim light kontras tinggi; satelit di atas mendapatkan pencahayaan terarah (*SHOT11_SatSun*) agar piringan dan bodi menangkap siluet tajam.
- **DoF:** Bukaan f/5.6 dengan fokus tepat pada mulut tabung dan balok pesan (`CAM_SHOT_11_Target`).

## Status
- [ ] Klip dibuat dan dicek teknis (sedang diantrekan)
- [ ] QA visual frame terverifikasi
- [ ] Diimpor ke CapCut — menunggu konfirmasi pengguna
- [ ] Diedit di CapCut — menunggu konfirmasi pengguna

Catatan gate: dirender atas permintaan beruntun pengguna ("lanjut render shot selanjutnya dengan 60fps").


## Revisi 2026-11-19 (render ulang)
- Metafora diperjelas: gelembung pesan besar (3 balon) naik, macet di mulut pipa, memantul, lalu bergeser keluar ke kiri bawah (f100–125). Gelembung kecil naik masuk ke dalam pipa (mulai f105). Uraian lama tentang isi visual digantikan oleh catatan ini bila berbeda.
- Klip baru: render ulang penuh, QA teknis lulus, 1080×1920, 60 fps, jumlah frame sesuai rencana. Gate: `WAITING_FOR_CAPCUT_IMPORT`.
- **Jika klip lama sudah ada di timeline CapCut, ganti dengan `renders/shots/SHOT_11.mp4` yang baru.** Frame dan MP4 lama disimpan di scratchpad sesi.
