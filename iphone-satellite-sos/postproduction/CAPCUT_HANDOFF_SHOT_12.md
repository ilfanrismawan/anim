# CapCut handoff — SHOT_12

| Item | Nilai |
|---|---|
| Klip | `renders/shots/SHOT_12.mp4` |
| Frame | 1–240 (240 frame, 4,000 dtk @ 60 fps), 1080×1920, H.264 CRF 16, yuv420p, tanpa audio |
| Render | Blender 5.2.3 Eevee, 32 sampel. Scene `scenes/shot_12.blend`, skrip `scripts/stage_shot_12.py` (Native 60 fps) |
| Narasi | "Jadi iPhone memberi pertanyaan singkat. Kamu cukup mengetuk jawabannya." |
| Timing | **Sementara** (belum ada VO) |
| Klaim | sos-07 (kuesioner terstruktur memungkinkan detail darurat dijawab cepat hanya dengan mengetuk layar tanpa mengetik teks panjang) |

## Isi visual
- Tampilan atas tegak lurus ortografis (*top-down ortho close-up*) mengisi bingkai vertikal 9:16 dengan bezel bodi iPhone 14 dan layar OLED yang jernih.
- Layar menampilkan antarmuka darurat diegetik (*PHONEUI_SOS_Questions*): kartu prompt darurat di bagian atas dan 3 tombol pil jawaban vertikal.
- **Ketukan 1 (Frame 46–70):** Opsi darurat pertama diketuk; tombol kedua menyala terang dengan warna cyan (`answer_2` = 1.0) disertai getaran mikro haptik pada bodi ponsel.
- **Ketukan 2 (Frame 120–140):** Opsi detail lanjutan dipilih; tombol pertama menyala cyan (`answer_1` = 1.0) dan bilah kemajuan (*progress bar*) maju ke 100%.
- Tidak ada teks generik tambahan atau label sintetis yang dibakar ke luar layar ponsel.

## Saran edit di CapCut
- **Masuk:** sambungan (*cut*) langsung dari SHOT_11 (dari masalah saluran sempit ke solusi pemilihan jawaban efisien).
- **Ketukan narasi:**
  - *"Jadi iPhone memberi pertanyaan singkat..."* sinkron saat antarmuka kuesioner terbaca jelas di layar (frame 1–70).
  - *"...Kamu cukup mengetuk jawabannya."* sinkron dengan animasi tombol jawaban yang menyala saat diketuk berturut-turut (frame 70–180).
- **Keluar:** cut ke SHOT_13 (tampilan isometrik pemadatan tiga blok pesan menjadi satu).
- **Scene SFX:** efek audio ketukan layar sentuh (*haptic screen tap / soft glass pop*) ganda pada frame 52 dan 132.

## Catatan teknis
- **Render 60 FPS:** 240 frame diproduksi dalam resolusi 1080×1920 pada 60 fps.
- **Kamera Ortografis:** Lensa ORTHO skala 0.165 meniadakan distorsi lensa, menyajikan tampilan diegetik layar iPhone yang presisi dan tajam.
- **Pencahayaan Studio:** Key light lembut dari depan-atas dengan rim light dingin pada bevel frame ponsel alumunium/kaca.

## Status
- [x] Klip dibuat dan dicek teknis (ffprobe 1080×1920, 60 fps; gate `WAITING_FOR_CAPCUT_IMPORT`)
- [x] QA visual frame terverifikasi (lembar kontak `previews/final_1518/`)
- [ ] Diimpor ke CapCut — menunggu konfirmasi pengguna
- [ ] Diedit di CapCut — menunggu konfirmasi pengguna

Catatan gate: dirender atas permintaan beruntun pengguna ("lanjut render shot selanjutnya dengan 60fps").


## Revisi 2026-11-19 (render ulang)
- Jempol kini mengetuk jawaban kedua (f48) dan pertama (f124). Cahaya layar dikurangi agar kartu tidak menyatu dengan latar.
- Klip baru: render ulang penuh, QA teknis lulus, 1080×1920, 60 fps, jumlah frame sesuai rencana. Gate: `WAITING_FOR_CAPCUT_IMPORT`.
- **Jika klip lama sudah ada di timeline CapCut, ganti dengan `renders/shots/SHOT_12.mp4` yang baru.** Frame dan MP4 lama disimpan di scratchpad sesi.

## Revisi 2026-11-19 (jempol)
- Bentuk jempol diganti: kini meruncing, penampang oval, ada sedikit tonjolan sendi, ujung membulat. Kuku tipis menempel di permukaan, sudutnya membulat (sebelumnya tabung lurus dengan kuku kapsul menonjol bergerigi).
- Waktu ketukan sama (f48 dan f124). QA teknis lulus, gate `WAITING_FOR_CAPCUT_IMPORT`. Lembar kontak: `previews/final_1518/SHOT_12.jpg`.
- **Jika klip lama sudah ada di timeline CapCut, ganti dengan `renders/shots/SHOT_12.mp4` yang baru.**

## Revisi 2026-11-19 (kontras kartu)
- Dua garis pertanyaan di kartu kini biru gelap (sebelumnya material abu bersama terbakar jadi putih sehingga kartu tampak kosong).
- QA teknis lulus, gate `WAITING_FOR_CAPCUT_IMPORT`. Lembar kontak: `previews/final_1518/SHOT_12_v2.jpg`.
- **Ganti klip SHOT_12 di CapCut dengan versi ini bila versi sebelumnya sudah diimpor.**
