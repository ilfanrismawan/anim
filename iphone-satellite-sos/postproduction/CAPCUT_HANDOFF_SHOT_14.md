# CapCut handoff — SHOT_14

| Item | Nilai |
|---|---|
| Klip | `renders/shots/SHOT_14.mp4` |
| Frame | 1–240 (240 frame, 4,000 dtk @ 60 fps), 1080×1920, H.264 CRF 16, yuv420p, tanpa audio |
| Render | Blender 5.2.3 Eevee, 32 sampel. Scene `scenes/shot_14.blend`, skrip `scripts/stage_shot_14.py` (Native 60 fps) |
| Narasi | "Pesan itu juga membawa lokasimu, ketinggian, dan sisa baterai." |
| Timing | **Sementara** (belum ada VO) |
| Klaim | sos-09 (muatan pesan darurat mencakup koordinat lokasi akurat, elevasi, dan persentase baterai) |

## Isi visual
- Tampilan hero sudut 3/4 teknikal (*hero 3/4 medium angle*) memperlihatkan balok pesan terkompresi hasil dari SHOT_13.
- Balok pesan mengapung anggun di tengah bingkai vertikal 9:16 dengan ayunan mikro alami.
- **Urutan Pop-in Ikon Metadata:**
  - **Ikon 1 (Frame 36–65):** Ikon Pin Lokasi (*MSG_Icon_Pin*) merah muda-koral melonjak keluar (*pop-in with bounce*) di atas sisi kiri balok pesan.
  - **Ikon 2 (Frame 75–105):** Ikon Ketinggian (*MSG_Icon_Altitude*) berupa siluet gunung dan panah elevasi cyan-putih memantul muncul di posisi tengah.
  - **Ikon 3 (Frame 115–145):** Ikon Baterai (*MSG_Icon_Battery*) hijau-putih dengan indikator level daya melonjak muncul di posisi kanan.
- Frame 146–240: Seluruh paket muatan darurat (*complete emergency payload*) melayang stabil dan bercahaya lembut saat kamera bergerak mendekat (*dolly-in*).
- Tidak ada teks generik tambahan atau angka yang dibakar ke luar elemen grafis 3D.

## Saran edit di CapCut
- **Masuk:** sambungan (*cut*) langsung dari SHOT_13 (melanjutkan fokus pada balok pesan yang sudah terkompresi).
- **Ketukan narasi:**
  - *"Pesan itu juga membawa..."* sinkron dengan balok pesan di tengah (frame 1–35).
  - *"...lokasimu..."* sinkron tepat saat Pin Lokasi memantul keluar (frame 36–65).
  - *"...ketinggian..."* sinkron saat panah elevasi memantul keluar (frame 75–105).
  - *"...dan sisa baterai."* sinkron saat ikon baterai melonjak keluar (frame 115–145).
- **Keluar:** cut ke SHOT_15 (ruang operator relai darurat).
- **Scene SFX:** efek audio "pop / plop" nada berjenjang (*rising UI pop*) untuk setiap kemunculan ikon (tiga nada berurutan).

## Catatan teknis
- **Render 60 FPS:** 240 frame diproduksi dalam resolusi 1080×1920 pada 60 fps.
- **Pencahayaan Studio:** Key light depan-atas dengan rim light dingin kiri-kanan untuk menonjolkan bevel 3D dari masing-masing ikon.
- **DoF:** Bukaan f/4.0 terfokus tepat pada pusat balok dan ikon (`CAM_SHOT_14_Target`).

## Status
- [ ] Klip dibuat dan dicek teknis (sedang diantrekan)
- [ ] QA visual frame terverifikasi
- [ ] Diimpor ke CapCut — menunggu konfirmasi pengguna
- [ ] Diedit di CapCut — menunggu konfirmasi pengguna

Catatan gate: dirender atas permintaan beruntun pengguna ("lanjut render shot selanjutnya dengan 60fps").


## Revisi 2026-11-19 (render ulang)
- Framing dilebarkan (lensa 35 mm); ikon baterai tidak lagi terpotong tepi kanan.
- Klip baru: render ulang penuh, QA teknis lulus, 1080×1920, 60 fps, jumlah frame sesuai rencana. Gate: `WAITING_FOR_CAPCUT_IMPORT`.
- **Jika klip lama sudah ada di timeline CapCut, ganti dengan `renders/shots/SHOT_14.mp4` yang baru.** Frame dan MP4 lama disimpan di scratchpad sesi.
