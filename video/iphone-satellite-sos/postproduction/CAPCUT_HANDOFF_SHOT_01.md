# CapCut handoff — SHOT_01

| Item | Nilai |
|---|---|
| Klip | `renders/shots/SHOT_01.mp4` |
| Frame | 1–150 (150 frame, 2,500 dtk @ 60 fps), 1080×1920, H.264 CRF 16, yuv420p, tanpa audio |
| Render | Blender 5.2.3 Eevee, 32 sampel. Scene `scenes/shot_01.blend`, skrip `scripts/stage_shot_01.py` (Native 60 fps) |
| Narasi | "Bayangkan kamu tersesat di gunung." |
| Timing | **Sementara** (belum ada VO). Trim/retime mengikuti VO asli di CapCut |
| Klaim | Tidak ada klaim fakta di shot ini |

## Isi visual
- Wide establishing dengan kamera diam: lembah sore berkabut, gunung berbatu besar, hutan pinus, jalur setapak menuju lapangan kecil.
- Pendaki kecil berjaket oranye di sepertiga bawah (kiri tengah), dekat batu besar.
- Gerak: frame 1–8 diam; frame 8–28 pendaki berputar menoleh ke kiri; frame 28–52 berputar ke kanan; frame 52–75 kembali menghadap kamera.
- Tidak ada teks, label, subtitle atau overlay yang dibakar di frame.

## Saran edit di CapCut
- **Masuk:** potongan pertama video. Fade-in dari hitam 6–8 frame boleh dipakai sebagai pembuka.
- **Keluar:** hard cut ke SHOT_02 (dari atas bahu ke layar HP) tepat di akhir kalimat. Perpindahan dari wide ke dekat membuat cut ini terasa wajar.
- **Retime:** kalau kalimat VO lebih panjang dari 2,5 dtk, perlambat klip (speed 80–90%) atau tahan frame terakhir. Jangan diulang (loop).
- **Scene SFX:** angin gunung pelan, mungkin ditambah kicau burung jauh, dengan volume rendah di bawah VO.
- **Transition SFX:** tidak perlu (hard cut).
- **Subtitle:** kata per kata dibuat di CapCut dari VO yang sudah direkam. Letakkan di area aman bawah-tengah; langit atas juga kosong kalau perlu.

## Status
- [x] Klip dibuat dan dicek teknis (ffprobe: ukuran, fps, jumlah frame)
- [x] QA visual frame oleh Claude (kontak sheet + cek kedip antar-frame)
- [ ] **Diimpor ke project CapCut** — menunggu konfirmasi pengguna
- [ ] **Diedit di CapCut** — menunggu konfirmasi pengguna

Claude tidak mengendalikan CapCut. Status impor/edit hanya diubah setelah pengguna mengonfirmasi.


## Revisi 2026-11-19 (render ulang)
- Kamera kini bergerak maju pelan (*dolly-in*) dari jauh ke arah pendaki; sebelumnya hampir statis. Pendaki tetap di sepertiga bawah.
- Klip baru: render ulang penuh, QA teknis lulus, 1080×1920, 60 fps, jumlah frame sesuai rencana. Gate: `WAITING_FOR_CAPCUT_IMPORT`.
- **Jika klip lama sudah ada di timeline CapCut, ganti dengan `renders/shots/SHOT_01.mp4` yang baru.** Frame dan MP4 lama disimpan di scratchpad sesi.
