# Validasi integrasi dan preview v001

- [x] Tujuh kelompok aset utama digunakan kembali, ditambah iPhone, baterai dan lingkungan lama.
- [x] File produksi terpisah; hash seluruh file sumber tetap sama.
- [x] Animasi penempatan/angkat ponsel, alignment magnet, offset RX dan respons diagram daya.
- [x] Animasi medan berubah, pembalikan panah AC, jalur DC dan zona panas.
- [x] Kamera dan lighting, cut/reveal antarscene, sembilan marker narasi.
- [x] VO utuh 67,317551 detik; timeline 2020 frame / 30 fps; audio tidak dipercepat.
- [x] Batas scene berdasarkan alignment ujaran lokal. Naskah pengguna tidak diganti hasil ASR.
- [x] Blocking still dan tes gerak sebelum render preview lengkap.
- [x] Proyek dibuka ulang; driver valid, scrub deterministik, tanpa gap/overlap scene.
- [x] Preview lengkap 360×640 dengan overlay UI dan VO, 2020 frame encoded; seluruh video berhasil didekode.
- [x] Seluruh PNG sampel diperiksa ukuran dan variasi luminansinya; sembilan scene diperiksa visual melalui contact sheet.
- [ ] Review editorial pengguna dan penyempurnaan staging tangan pembuka.
- [ ] Render final 1080×1920 dengan sampel gerak penuh dan kualitas akhir.
- [ ] Editing akhir di CapCut Pro.

## Hasil dan batas validasi

Validasi teknis integrasi/preview lulus. Preview merupakan blocking bergerak dengan sampel visual 6 fps dalam container 30 fps, bukan bukti kehalusan akhir. Ketepatan ujaran berasal dari ASR; ejaan Sunda/ad-lib tetap mengikuti naskah asli. Shot pembuka memakai gerak ponsel tanpa tangan dan perlu ditinjau terhadap staging storyboard awal. Ini adalah catatan editorial terbuka, bukan kegagalan file atau izin render final.

Cutaway, loop medan, panah, gain transfer dan zona panas adalah ilustrasi. Tidak ada angka suhu, efisiensi atau frekuensi yang diklaim sebagai pengukuran. Cincin MagSafe dipakai untuk alignment; loop medan transfer disembunyikan pada shot magnet agar tidak menyiratkan magnet sebagai sumber energi.

Final belum dirender. Lihat `README.md`, `preview_validation.json`, `reopen_validation.json` dan `source_integrity.json` untuk bukti/limitasinya.
