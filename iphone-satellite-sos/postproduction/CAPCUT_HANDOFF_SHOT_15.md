# CapCut handoff — SHOT_15

| Item | Nilai |
|---|---|
| Klip | `renders/shots/SHOT_15.mp4` |
| Frame | 1–240 (240 frame, 4,000 dtk @ 60 fps), 1080×1920, H.264 CRF 16, yuv420p, tanpa audio |
| Render | Blender 5.2.3 Eevee, 32 sampel. Scene `scenes/shot_15.blend`, skrip `scripts/stage_shot_15.py` (Native 60 fps) |
| Narasi | "Lewat satelit, pesanmu sampai ke petugas yang bisa memanggil bantuan." |
| Timing | **Sementara** (belum ada VO) |
| Klaim | sos-10 (pusat relai darurat menerima pesan teks satelit dan meneruskannya ke tim penyelamat darurat terdekat) |

## Isi visual
- Tampilan sinematik dari balik pundak (*over-the-shoulder push-in*) memperlihatkan petugas relai darurat duduk di depan meja kerja konsol multi-layar.
- Di latar belakang: layar monitor dinding besar (*wall display*) dengan grafik peta penugasan operasional yang bercahaya.
- **Awal (Frame 1–45):** Petugas memantau sistem secara tenang saat kamera perlahan bergerak maju (*slow push-in*).
- **Pesan Masuk (Frame 46–75):** Balok pesan darurat dari satelit mendarat dan muncul seketika (*msg_on_screen* = 1.0) pada layar monitor utama di hadapan petugas.
- **Respon Petugas (Frame 76–160):** Petugas condong sedikit ke depan ke arah layar, memverifikasi data lokasi GPS, ketinggian, dan daya baterai korban.
- Frame 161–240: Kamera mengunci monitor dengan status data darurat siap diteruskan ke otoritas SAR setempat.
- Tidak ada teks atau teks sintetis tambahan di luar tampilan diegetik layar monitor.

## Saran edit di CapCut
- **Masuk:** sambungan (*cut*) langsung dari SHOT_14 (setelah paket data lengkap melayang).
- **Ketukan narasi:**
  - *"Lewat satelit..."* sinkron dengan sudut pandang konsol ruang relai (frame 1–45).
  - *"...pesanmu sampai ke petugas..."* sinkron tepat saat jendela pesan darurat muncul di monitor utama (frame 46–120).
  - *"...yang bisa memanggil bantuan."* sinkron dengan fokus kamera mendekat pada konfirmasi status di layar (frame 120–220).
- **Keluar:** cut ke SHOT_16 (antarmuka waktu tunggu pengiriman).
- **Scene SFX:** efek audio dengung ruangan server (*low control room ambient hum*) + bunyi alert kedatangan data (*computer alert chime*).

## Catatan teknis
- **Render 60 FPS:** 240 frame diproduksi dalam resolusi 1080×1920 pada 60 fps.
- **Pencahayaan & Atmosfer:** Pencahayaan plafon lembut dipadukan dengan pendaran emisi layar monitor (*screen_glow* = 2.5) yang memantul pada lengan dan meja kerja.
- **DoF:** Bukaan f/3.5 terfokus tajam pada monitor utama (`CAM_SHOT_15_Target`) dengan blur lembut pada bahu petugas dan latar belakang ruangan.

## Status
- [x] Klip dibuat dan dicek teknis (ffprobe 1080×1920, 60 fps; gate `WAITING_FOR_CAPCUT_IMPORT`)
- [x] QA visual frame terverifikasi (lembar kontak `previews/final_1518/`)
- [ ] Diimpor ke CapCut — menunggu konfirmasi pengguna
- [ ] Diedit di CapCut — menunggu konfirmasi pengguna

Catatan gate: dirender atas permintaan beruntun pengguna ("lanjut render shot selanjutnya dengan 60fps").

## Revisi 2026-11-19 (render pertama, isi sebenarnya)
Skrip diperbaiki sebelum render (kamera semula hanya melihat lantai). Isi klip yang benar, menggantikan deskripsi di atas bila berbeda:
- Kamera dari balik bahu kanan petugas, bergeser pelan melengkung ke arah monitor utama (lensa 30 mm, DoF pada monitor).
- Frame 1–51: monitor utama menampilkan baris data dan ikon. Frame 52 dst.: monitor bersih, hanya balon pesan putih yang muncul (`msg_on_screen`).
- Layar dinding dengan peta hijau tetap terlihat di belakang. Cahaya: plafon 0,9, fill 0,35, `screen_glow` 1,6.
- Sinkron narasi: *"...pesanmu sampai ke petugas..."* tepat saat balon pesan muncul (sekitar frame 52).
