# Rancangan dan status akhir — 16 November 2026

## Hasil akhir

- 11 insert tambahan A–K dirender per shot dan ditempatkan pada timeline CapCut aktif.
- Edit final diekspor sebagai `D:/Anim/hasil/exports/11_final/iphone_touchscreen_narrated_final.mp4`.
- Pengaturan: 1080×1920, 30 fps, H.264 MP4, audio AAC stereo; durasi 61,48 detik.
- SHA-256: `7EE4BF24A1B6475616DA9977EA5D735C38227B65F14CBEAA9AA3D0C5E37270E9`.

## QA

- Seluruh file berhasil didekode oleh FFmpeg.
- Frame pada 0,5; 43,8; 47,0; 49,2; 55,2; 57,5; dan 60,3 detik dilihat. Subtitle dan konten shot tampak; blok judul permanen atas tidak muncul.
- Terdapat artefak tepi hitam/tembus kecil pada beberapa tampilan cutaway dan penutup. Perbaikan memerlukan perubahan aset/shot dan render ulang insert terkait; tidak dilakukan setelah ekspor final.
- Durasi 61,48 detik berasal dari timeline CapCut 01:01:12.
- CapCut API lama melaporkan `draft session not found`; versi cloud tidak terverifikasi melalui API. Editor aktif digunakan untuk penyuntingan dan ekspor.
- Sumber blend tetap tidak berubah. Tidak ada full-film render dari Blender.

## Pekerjaan selanjutnya

Tidak ada pekerjaan tersisa untuk deliverable yang diminta. Jika ingin menghilangkan artefak tepi ponsel, langkah lanjutan adalah mengoreksi shot cutaway/penutup terkait, mengganti klip tersebut di CapCut, lalu ekspor ulang dari editor—tanpa render ulang keseluruhan film di Blender.
