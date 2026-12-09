# CapCut handoff — SHOT_16

| Item | Nilai |
|---|---|
| Klip | `renders/shots/SHOT_16.mp4` |
| Frame | 1–210 (210 frame, 3,500 dtk @ 60 fps), 1080×1920, H.264 CRF 16, yuv420p, tanpa audio |
| Render | Blender 5.2.3 Eevee, 32 sampel. Scene `scenes/shot_16.blend`, skrip `scripts/stage_shot_16.py` (Native 60 fps) |
| Narasi | "Ini butuh waktu. Bisa setengah menit, bisa juga beberapa menit." |
| Timing | **Sementara** (belum ada VO) |
| Klaim | sos-11 (transmisi sinyal darurat ke satelit membutuhkan waktu, berkisar dari belasan detik hingga beberapa menit tergantung kondisi orbit) |

## Isi visual
- Tampilan close-up ortografis (*top-down ortho*) memperlihatkan antarmuka proses pengiriman pesan darurat pada layar iPhone 14.
- Ikon balon pesan darurat berada di tengah dengan lingkaran 12 titik progress pengiriman (*12-dot circular progress ring*) yang menyala berurutan searah jarum jam (`progress` melaju dari 0.05 ke 0.80).
- Status belum terkirim (*sent* = 0.0), secara diegetik memperlihatkan latensi dan proses transfer data jarak jauh ke satelit antariksa.
- Gerakan mikro getaran pernapasan halus (*subtle breathing float*) pada fisik ponsel.
- Tidak ada teks tambahan atau overlay sintetis di luar layar diegetik.

## Saran edit di CapCut
- **Masuk:** sambungan (*cut*) langsung dari SHOT_15 (dari ruang relai kembali ke layar pengguna yang sedang menunggu).
- **Ketukan narasi:**
  - *"Ini butuh waktu..."* sinkron dengan animasi putaran titik-titik progress pertama (frame 1–60).
  - *"...Bisa setengah menit, bisa juga beberapa menit."* sinkron dengan perputaran stabil lingkaran progress yang terus menyala berulang (frame 60–180).
- **Keluar:** cut ke SHOT_17 (tampilan satelit melewati wilayah kepulauan Indonesia).
- **Scene SFX:** efek audio detak digital berulang ritmis (*soft digital pulse / radar sweep tick*).

## Catatan teknis
- **Render 60 FPS:** 210 frame diproduksi dalam resolusi 1080×1920 pada 60 fps.
- **Kamera Ortografis:** Skala ortho 0.165 menjamin keterbacaan antarmuka yang bersih dan bebas distorsi tepi.
- **DoF:** Terkunci pada permukaan kaca layar iPhone OLED.

## Status
- [x] Klip dibuat dan dicek teknis (ffprobe 1080×1920, 60 fps; gate `WAITING_FOR_CAPCUT_IMPORT`)
- [x] QA visual frame terverifikasi (lembar kontak `previews/final_1518/`)
- [ ] Diimpor ke CapCut — menunggu konfirmasi pengguna
- [ ] Diedit di CapCut — menunggu konfirmasi pengguna

Catatan gate: dirender atas permintaan beruntun pengguna ("lanjut render shot selanjutnya dengan 60fps").

## Revisi 2026-11-19 (render pertama)
- Skrip tidak diubah; isi sesuai deskripsi di atas (cincin 12 titik, progress 0,05 → 0,80, belum terkirim). Lembar kontak: `previews/final_1518/SHOT_16.jpg`.
