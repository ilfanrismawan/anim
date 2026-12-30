# Status QA: Beringin malam tahun baru (28 Des 2026)
- 51 shot, 7.606 frame, 60 fps, waktu dikunci dari `voice over.mp3`.
- Contact sheet 5 gambar per shot (`qa/shot/Sxx_0..4.png`) dilihat semua; shot yang diperbaiki dirender ulang.
- Diperbaiki: papan larangan S01, akar S05/S13, kembang api tetes S09/S10, tangan di tengkuk S16, mata terpejam Abel, posisi Asep S25, jurig tertutup S38, kembang api S41.
- Komposisi: `scripts/cek_komposisi.py` memeriksa posisi kepala di awal, tengah, akhir tiap shot. Sisa yang disengaja: Abel di tepi kanan sebagai latar (S01, S05), Abel bangkit dari bawah (S25), Abel menutup sudut kiri (S33), shot lebar S49.
- Setelan render: 16 sampel, bayangan lampu obor dan hias dimatikan (memori bayangan penuh, render 2x lebih lama). Terukur 6,7 dtk/frame di PC ini.
- Render selesai 29 Des 2026: 51 MP4 di `renders/final/`, lolos `scripts/cek_final.py` (frame, ukuran, fps, hitam, beku) dan dilihat 5 gambar per shot.
- Editor Video: 51 shot, 135 teks, 113 SFX sudah masuk.
- VO Jule, Asep, Abel sudah disamakan dengan narasi (`scripts/suara_tokoh.py`); sebelum diedit: `Assets/tahun-baru-beringin/vo/voice_over_sebelum_eq.mp3`.
- BGM belum ada.
