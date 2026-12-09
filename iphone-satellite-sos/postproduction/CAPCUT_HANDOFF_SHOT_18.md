# CapCut handoff — SHOT_18

| Item | Nilai |
|---|---|
| Klip | `renders/shots/SHOT_18.mp4` |
| Frame | 1–210 (210 frame, 3,500 dtk @ 60 fps), 1080×1920, H.264 CRF 16, yuv420p, tanpa audio |
| Render | Blender 5.2.3 Eevee, 32 sampel. Scene `scenes/shot_18.blend`, skrip `scripts/stage_shot_18.py` (Native 60 fps) |
| Narasi | "Tapi di negara yang sudah bisa, satelit sejauh itu bisa jadi penolongmu." |
| Timing | **Sementara** (belum ada VO) |
| Klaim | sos-01 (layanan Darurat SOS satelit berfungsi sebagai penyelamat nyawa berharga di negara-negara yang didukung) |

## Isi visual
- Shot penutup (*grand finale*):
  - **Awal (Frame 1–35):** Tampilan close-up ponsel di tangan pendaki di jalan setapak pegunungan saat malam hari; lingkaran titik-titik proses pengiriman mencapai putaran penuh.
  - **Centang Berhasil (Frame 36–70):** Tanda centang hijau menyala (*vibrant green check mark*) memantul keluar (*pop-in with bounce*) mengonfirmasi "Pesan Terkirim".
  - **Tilt-Up ke Langit (Frame 71–210):** Kamera mendongak perlahan (*smooth tilt-up*) dari layar ponsel ke arah cakrawala pegunungan malam dan langit berbintang yang megah dan luas, tempat satelit melintas sebagai penolong tak terlihat.
- Menghadirkan penutup yang emosional, heroik, dan melegakan.
- Tidak ada watermark atau teks tambahan yang dibakar ke luar layar ponsel.

## Saran edit di CapCut
- **Masuk:** sambungan (*cut*) langsung dari SHOT_17 (dari batasan di Indonesia melompat ke harapan dan potensi penyelamat nyawa).
- **Ketukan narasi:**
  - *"Tapi di negara yang sudah bisa..."* sinkron dengan tanda centang hijau yang meletup berhasil di layar ponsel (frame 36–70).
  - *"...satelit sejauh itu bisa jadi penolongmu."* sinkron dengan pergerakan kamera mendongak ke hamparan langit malam berbintang (frame 70–210).
- **Keluar:** *fade-to-black* lembut di ujung video.
- **Scene SFX:** bunyi konfirmasi berhasil yang jernih (*success chime / uplifting harmonic swell*) + desau angin malam pegunungan yang menenangkan.

## Catatan teknis
- **Render 60 FPS:** 210 frame diproduksi dalam resolusi 1080×1920 pada 60 fps.
- **Pencahayaan Malam & Langit:** World dusk 0.95 dengan sat_glow 1.0 menampilkan kubah bintang malam yang detail, dipadukan dengan cahaya rembulan lembut (MoonKey).
- **DoF:** Fokus kamera beralih secara sinematik dari layar ponsel ke kedalaman cakrawala malam.

## Status
- [x] Klip dibuat dan dicek teknis (ffprobe 1080×1920, 60 fps; gate `WAITING_FOR_CAPCUT_IMPORT`)
- [x] QA visual frame terverifikasi (lembar kontak `previews/final_1518/`)
- [ ] Diimpor ke CapCut — menunggu konfirmasi pengguna
- [ ] Diedit di CapCut — menunggu konfirmasi pengguna

Catatan gate: dirender atas permintaan beruntun pengguna ("lanjut render shot selanjutnya dengan 60fps").

## Revisi 2026-11-19 (render pertama, isi sebenarnya)
Skrip diperbaiki sebelum render (frame awal tertutup badan pendaki, ikon baterai tersembunyi). Isi klip yang benar, menggantikan bagian "Tilt-Up":
- Frame 1–70: close-up dari atas bahu pendaki ke layar ponsel; cincin titik penuh lalu tanda centang hijau muncul.
- Frame 70–140: kamera mundur dan naik melewati bahu pendaki.
- Frame 140–210: pendaki terlihat dari belakang di jalan setapak, pohon pinus dan langit malam; satelit berupa titik bersinar yang bergeser pelan di langit (muncul sekitar frame 120 dan terang penuh dari frame 160).
- Sinkron narasi: *"...satelit sejauh itu..."* saat titik satelit terlihat (frame 150 dst.). Keluar: fade-to-black di CapCut.
- Catatan: jalur setapak tampak lebih terang dari rumput (warna bahan), tidak melayang.

## Revisi 2026-11-19 (warna jalur)
- Warna tanah jalur setapak digelapkan khusus shot ini agar menyatu dengan rumput malam.
- QA teknis lulus, gate `WAITING_FOR_CAPCUT_IMPORT`. Lembar kontak: `previews/final_1518/SHOT_18_v2.jpg`.
- **Ganti klip SHOT_18 di CapCut dengan versi ini bila versi sebelumnya sudah diimpor.**
