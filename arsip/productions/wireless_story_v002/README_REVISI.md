# Wireless charging â€” revisi v002

24 shot, 2020 frame, 30 FPS; durasi 67,333 detik mengikuti VO asli 67,318 detik. Model iPhone dan seluruh aset utama dipakai ulang. File sumber dan draft CapCut sebelumnya dipertahankan.

## Pemisahan fokus

Background memakai blur selektif melalui Cryptomatte; ponsel, pad, koil dan komponen penjelasan tetap tajam. Ini tampilan depth of field terkontrol, bukan simulasi optik f/1.4 persis. DOF kamera fisik dinonaktifkan agar sisi objek dan pasangan TXâ€“RX tidak ikut kabur. Radius blur final 24 piksel pada 1080Ã—1920, preview 8 piksel pada 360Ã—640.

Environment meja/dinding yang tersedia digunakan pada shot penggunaan nyata. Shot mekanisme memakai background studio agar aliran energi mudah dibaca. Adapter USB dan diagram kimia merupakan skema generik; tidak mengklaim konstruksi atau pinout internal Apple.

## Pengaturan

- File Blender: Eevee, 1080Ã—1920, 30 FPS, 32 samples, ray tracing Off, PNG.
- 64 samples hanya bila tes gerak resolusi final menunjukkan shimmer/noise yang belum teratasi.
- Preview: 360Ã—640, 8 samples, sampling visual 10 FPS dalam container 30 FPS; VO tidak diubah kecepatannya.
- Final dirender per shot ke PNG resumable, kemudian FFmpeg dan pengeditan CapCut Pro.
- Render final v002 sudah selesai dan draft CapCut lama sudah diganti; lihat D:\Anim\arsip\productions\wireless_final_v002.

## Batas uji performa

Uji satu frame pada 1080Ã—1920/32 samples: median dua pengulangan hangat sekitar 8,0 detik untuk studio dan meja/dinding sederhana. Setup DOF fisik f/1.4 sekitar 10,7 detik, tetapi juga mengubah proyeksi kamera sehingga bukan pengukuran biaya DOF yang terisolasi. Blur selektif sudah diuji satu render sekitar 13,1 detik termasuk overhead awal; belum ada benchmark hangat yang sebanding untuk pendekatan tersebut. Jangan menyimpulkan blur tanpa biaya atau memastikan waktu seluruh film dari satu frame.

Render lama memakai 8 samples. Pengaturan baru 32 samples tidak otomatis lebih cepat dibanding render lama. Penambahan jumlah shot tidak menambah jumlah frame total selama durasi film tetap.

## Validasi dan gate

Blocking setiap shot dan sampel pose gerak sudah diperiksa; kamera yang terhalang dinding telah diperbaiki. File Blender dibuka ulang, timeline diperiksa tanpa gap, pengaturan output diverifikasi dan hash aset sumber dibandingkan. Preview lengkap memerlukan peninjauan editorial sebelum render final. Tes gerak 30 FPS pada resolusi final tetap diperlukan untuk memastikan detail koil dan kualitas tepi saat bergerak.
