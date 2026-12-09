# CapCut handoff — SHOT_08

| Item | Nilai |
|---|---|
| Klip | `renders/shots/SHOT_08.mp4` |
| Frame | 1–210 (210 frame, 3,500 dtk @ 60 fps), 1080×1920, H.264 CRF 16, yuv420p, tanpa audio |
| Render | Blender 5.2.3 Eevee, 32 sampel. Scene `scenes/shot_08.blend`, skrip `scripts/stage_shot_08.py` (Native 60 fps) |
| Narasi | "Pegang saja seperti biasa. Tidak perlu diangkat tinggi." |
| Timing | **Sementara** (belum ada VO) |
| Klaim | sos-05 (pegang wajar di depan dada; tidak perlu diangkat tinggi) |

## Isi visual
- Tampilan medium profil samping (*side-on profile*) pendaki berdiri di jalan setapak pegunungan saat senja.
- Kamera terkunci (*locked*) memperlihatkan seluruh profil tubuh pendaki: ransel biru, matras gulung, topi, dan kedua tangan yang memegang iPhone secara santai di depan dada.
- Layar iPhone memperlihatkan status terkoneksi hijau stabil yang dipertahankan dari SHOT_07.
- Di latar belakang: jajaran pohon pinus, perbukitan senja, dan puncak gunung batu yang megah.
- Gerakan alami: ayunan napas tubuh mikro (*subtle breathing float*) pada postur pendaki.
- Tidak ada teks, label, atau overlay grafis yang dibakar ke dalam render 3D.

## Saran edit di CapCut
- **Masuk:** sambungan (*cut*) langsung dari SHOT_07. Dari tampilan close-up POV layar langsung melompat ke sudut pandang samping tubuh pendaki untuk memperlihatkan cara memegang yang sebenarnya.
- **Ketukan narasi:**
  - *"Pegang saja seperti biasa..."* saat pendaki terlihat memegang ponsel dengan rileks di depan dada (frame 1–100).
  - *"...Tidak perlu diangkat tinggi."* menegaskan postur lengan yang tidak perlu diangkat ke atas kepala (frame 100–200).
- **Keluar:** cut ke SHOT_09 (*high-angle crane-down* ke tanah lapang).
- **Scene SFX:** desau angin pegunungan pelan + gemersik langkah di kerikil halus.

## Catatan teknis
- **Render 60 FPS:** 210 frame diproduksi dalam resolusi 1080×1920 pada 60 fps.
- **Kedalaman Ruang (DoF):** bukaan f/4.0 dengan fokus pada torso/ponsel pendaki (`CAM_SHOT_08_Target`), menjaga ketajaman karakter utama sambil memberikan blur lembut pada pepohonan di latar belakang.

## Status
- [ ] Klip dibuat dan dicek teknis (sedang diantrekan)
- [ ] QA visual frame terverifikasi
- [ ] Diimpor ke CapCut — menunggu konfirmasi pengguna
- [ ] Diedit di CapCut — menunggu konfirmasi pengguna

Catatan gate: dirender atas permintaan beruntun pengguna ("lanjut render shot selanjutnya dengan 60fps").


## Revisi 2026-11-19 (render ulang)
- Pendaki kini mengangkat ponsel tinggi lalu menurunkannya ke depan dada (f1–135); sebelumnya diam total. Bayangan tangan lebih halus.
- Klip baru: render ulang penuh, QA teknis lulus, 1080×1920, 60 fps, jumlah frame sesuai rencana. Gate: `WAITING_FOR_CAPCUT_IMPORT`.
- **Jika klip lama sudah ada di timeline CapCut, ganti dengan `renders/shots/SHOT_08.mp4` yang baru.** Frame dan MP4 lama disimpan di scratchpad sesi.
