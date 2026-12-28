# CapCut handoff — SHOT_17

| Item | Nilai |
|---|---|
| Klip | `renders/shots/SHOT_17.mp4` |
| Frame | 1–180 (180 frame, 3,000 dtk @ 60 fps), 1080×1920, H.264 CRF 16, yuv420p, tanpa audio |
| Render | Blender 5.2.3 Eevee, 32 sampel. Scene `scenes/shot_17.blend`, skrip `scripts/stage_shot_17.py` (Native 60 fps) |
| Narasi | "Sayangnya, fitur ini belum ada di Indonesia." |
| Timing | **Sementara** (belum ada VO) |
| Klaim | sos-12 (layanan Darurat SOS via satelit Apple belum didukung di wilayah Indonesia) |

## Isi visual
- Tampilan orbit Bumi sinematik (*orbital space view*) yang berpusat langsung pada gugusan kepulauan Indonesia (Sumatra, Jawa, Kalimantan, Sulawesi, Papua, dan Nusa Tenggara).
- Lautan biru, daratan hijau nusantara, lapisan awan putih halus, serta pendaran atmosfer lengkung Bumi (*atmospheric blue rim*) mengisi bingkai 9:16 secara megah.
- Sebuah satelit LEO meluncur melintasi busur orbit di atas kawasan khatulistiwa tanpa memancarkan sinyal aktif (*dormant / inactive state*), mengomunikasikan batasan ketersediaan regional secara visual dan elegan.
- Pergeseran rotasi Bumi dan pergerakan kamera halus (*gentle orbital camera drift*).
- Tidak ada batas politik atau teks peta sintetis yang dibakar ke permukaan render 3D.

## Saran edit di CapCut
- **Masuk:** sambungan (*cut*) langsung dari SHOT_16 (setelah layar waktu tunggu).
- **Ketukan narasi:**
  - *"Sayangnya, fitur ini belum ada di Indonesia."* sinkron dengan tampilan pulau-pulau Indonesia yang terlihat jelas di bawah orbit satelit (frame 1–140).
- **Keluar:** cut ke SHOT_18 (shot penutup: ponsel berhasil mengirim pesan di negara yang didukung, tilt-up ke langit berbintang).
- **Scene SFX:** nada musik melankolis pelan (*gentle subtle drop tone*) + desau ruang angkasa hening.

## Catatan teknis
- **Render 60 FPS:** 180 frame diproduksi dalam resolusi 1080×1920 pada 60 fps.
- **Optimasi GPU Antariksa:** Bayangan pada awan dan atmosfer dimatikan (`visible_shadow = False`), resolusi bayangan matahari 0.02, dan shadow pool 256 MB untuk menjaga stabilitas VRAM 2 GB iGPU.
- **DoF:** Fokus pada permukaan Bumi di kepulauan Indonesia (`CAM_SHOT_17_Target`).

## Status
- [x] Klip dibuat dan dicek teknis (ffprobe 1080×1920, 60 fps; gate `WAITING_FOR_CAPCUT_IMPORT`)
- [x] QA visual frame terverifikasi (lembar kontak `previews/final_1518/`)
- [ ] Diimpor ke CapCut — menunggu konfirmasi pengguna
- [ ] Diedit di CapCut — menunggu konfirmasi pengguna

Catatan gate: dirender atas permintaan beruntun pengguna ("lanjut render shot selanjutnya dengan 60fps").

## Revisi 2026-11-19 (render pertama, isi sebenarnya)
Skrip diperbaiki sebelum render (kamera semula hampir menempel di permukaan Bumi). Isi klip yang benar:
- Kamera menghadap Indonesia di sisi Bumi yang terang (lensa 38 mm), bergeser pelan menyamping. Indonesia di tengah bingkai, Australia di bawah.
- Satelit melintas dari kiri ke kanan di sepertiga atas. **Catatan:** lintasan orbit sengaja diatur agar melintas di atas Indonesia supaya terlihat; ini ilustrasi, bukan orbit sebenarnya.
- Bayangan satelit di laut dimatikan.
