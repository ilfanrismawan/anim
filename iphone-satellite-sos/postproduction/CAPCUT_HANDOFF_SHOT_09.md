# CapCut handoff — SHOT_09

| Item | Nilai |
|---|---|
| Klip | `renders/shots/SHOT_09.mp4` |
| Frame | 1–180 (180 frame, 3,000 dtk @ 60 fps), 1080×1920, H.264 CRF 16, yuv420p, tanpa audio |
| Render | Blender 5.2.3 Eevee, 32 sampel. Scene `scenes/shot_09.blend`, skrip `scripts/stage_shot_09.py` (Native 60 fps) |
| Narasi | "Tapi kamu harus di tempat terbuka, langit terlihat jelas." |
| Timing | **Sementara** (belum ada VO) |
| Klaim | sos-05 (syarat tempat terbuka dengan garis pandang jelas ke langit dan cakrawala) |

## Isi visual
- Sudut tinggi derek turun (*high-angle crane-down*) di atas tanah lapang pegunungan:
  - **Frame 1–60:** kamera berada di ketinggian (~12 m di atas tanah) memperlihatkan tanah lapang melingkar yang dikelilingi pepohonan dengan kubah langit senja terbuka luas di atasnya.
  - **Frame 61–180:** kamera bergerak turun perlahan (*crane-down* ke ketinggian ~3,6 m) mengarah ke pendaki yang berdiri di tengah lapangan, menegaskan kontras antara lapang terbukanya langit dengan jajaran pohon di kejauhan.
- Tidak ada teks, label, atau overlay grafis yang dibakar ke dalam render 3D.

## Saran edit di CapCut
- **Masuk:** sambungan (*cut*) dari SHOT_08. Lompatan skala dari medium profil ke sudut pandang tinggi derek memperkuat kesan bentang alam terbuka.
- **Ketukan narasi:**
  - *"Tapi kamu harus di tempat terbuka..."* saat kamera berada di atas memperlihatkan tanah lapang (frame 1–80).
  - *"...langit terlihat jelas."* saat kamera turun dan kubah langit luas mendominasi bagian atas frame (frame 80–170).
- **Keluar:** cut ke SHOT_10 (potongan samping bukit, pohon, dan gedung penghalang sinyal).
- **Scene SFX:** desau angin ruang terbuka (*open sky ambient breeze*).

## Status
- [ ] Klip dibuat dan dicek teknis (sedang diantrekan)
- [ ] QA visual frame terverifikasi
- [ ] Diimpor ke CapCut — menunggu konfirmasi pengguna
- [ ] Diedit di CapCut — menunggu konfirmasi pengguna

Catatan gate: dirender atas permintaan beruntun pengguna ("lanjut render shot selanjutnya dengan 60fps").


## Revisi 2026-11-19 (render ulang)
- Jalur setapak kini menempel pada permukaan tanah, tidak lagi terputus atau melayang.
- Klip baru: render ulang penuh, QA teknis lulus, 1080×1920, 60 fps, jumlah frame sesuai rencana. Gate: `WAITING_FOR_CAPCUT_IMPORT`.
- **Jika klip lama sudah ada di timeline CapCut, ganti dengan `renders/shots/SHOT_09.mp4` yang baru.** Frame dan MP4 lama disimpan di scratchpad sesi.
