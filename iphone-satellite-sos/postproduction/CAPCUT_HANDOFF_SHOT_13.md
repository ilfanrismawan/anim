# CapCut handoff — SHOT_13

| Item | Nilai |
|---|---|
| Klip | `renders/shots/SHOT_13.mp4` |
| Frame | 1–240 (240 frame, 4,000 dtk @ 60 fps), 1080×1920, H.264 CRF 16, yuv420p, tanpa audio |
| Render | Blender 5.2.3 Eevee, 32 sampel. Scene `scenes/shot_13.blend`, skrip `scripts/stage_shot_13.py` (Native 60 fps) |
| Narasi | "Lalu pesanmu diperkecil. Rata-rata jadi tiga kali lebih kecil." |
| Timing | **Sementara** (belum ada VO) |
| Klaim | sos-08 (pesan darurat dikompresi rata-rata 3x lebih kecil agar muat di bandwidth sempit) |

## Isi visual
- Tampilan isometrik sudut 3/4 teknikal (*isometric medium angle*) memperlihatkan tiga balok gelembung pesan darurat mengambang di atas kisi grid referensi lantai studio.
- **Awal (Frame 1–50):** Tiga balok pesan tersusun sejajar horizontal, memperlihatkan volume data pesan utuh yang tebal.
- **Kompresi (Frame 51–110):** Sisi kiri dan kanan balok meluncur masuk ke arah tengah, memicu deformasi *squash & stretch* elastis dan menyatu sempurna menjadi satu balok pesan tunggal yang ringkas (berukuran sepertiga dari total lebar semula).
- **Verifikasi Energi (Frame 111–170):** Balok hasil kompresi memancarkan kilau emisi biru-cyan sebagai penanda data telah terpadatkan secara efisien.
- **Pengangkatan (Frame 171–240):** Balok pesan terangkat ke atas (*pedestal-up*) saat kamera naik secara halus, bersiap menyambut kemunculan ikon-ikon metadata penting di SHOT_14.
- Tidak ada teks generik tambahan atau angka yang dibakar ke luar objek balok.

## Saran edit di CapCut
- **Masuk:** sambungan (*cut*) langsung dari SHOT_12 (setelah kuesioner terisi lengkap).
- **Ketukan narasi:**
  - *"Lalu pesanmu diperkecil..."* sinkron dengan animasi balok samping meluncur masuk dan menyatu ke tengah (frame 50–110).
  - *"...Rata-rata jadi tiga kali lebih kecil."* sinkron dengan balok tunggal yang memadat stabil dan bercahaya terang (frame 110–180).
- **Keluar:** cut ke SHOT_14 (tampilan pop-up ikon lokasi, elevasi, dan baterai).
- **Scene SFX:** efek audio pemadatan / desisan magnetik (*data squeeze / compression snap*).

## Catatan teknis
- **Render 60 FPS:** 240 frame diproduksi dalam resolusi 1080×1920 pada 60 fps.
- **Kamera Isometrik 50mm:** Lensa 50mm dengan bukaan f/4.5 terfokus pada balok pesan (`CAM_SHOT_13_Target`) memberikan kedalaman ruang elegan dengan latar studio gelap.

## Status
- [ ] Klip dibuat dan dicek teknis (sedang diantrekan)
- [ ] QA visual frame terverifikasi
- [ ] Diimpor ke CapCut — menunggu konfirmasi pengguna
- [ ] Diedit di CapCut — menunggu konfirmasi pengguna

Catatan gate: dirender atas permintaan beruntun pengguna ("lanjut render shot selanjutnya dengan 60fps").


## Revisi 2026-11-19 (render ulang)
- Tepi bidang lantai tidak lagi terlihat (lantai diperbesar, warna langit gelap, lensa 38 mm).
- Klip baru: render ulang penuh, QA teknis lulus, 1080×1920, 60 fps, jumlah frame sesuai rencana. Gate: `WAITING_FOR_CAPCUT_IMPORT`.
- **Jika klip lama sudah ada di timeline CapCut, ganti dengan `renders/shots/SHOT_13.mp4` yang baru.** Frame dan MP4 lama disimpan di scratchpad sesi.
