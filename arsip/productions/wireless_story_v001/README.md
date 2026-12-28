# Wireless charging — integrasi storytelling v001

Produksi mengikuti VO pengguna utuh 67,317551 detik. Timeline Blender 30 fps, frame 1–2020 (67,333333 detik). Selisih akhir 15,78 ms berupa hold gambar; audio tidak dipercepat.

## File utama

- `wireless_story_v001.blend`: animasi objek, cutaway ilustratif, FX medan/arus/panas, kamera, lighting, marker sembilan scene, dan VO.
- `wireless_story_preview_360x640.mp4`: preview rendah 9:16 dengan VO asli dan overlay yang sudah dibuat sebelumnya. Sampel gambar 6 fps, container 30 fps. Bukan render final.
- `preview_storyboard.jpg`: sembilan frame representatif dari preview lengkap.
- `timeline.json`, `edit_decisions.csv`: waktu scene dan narasi asli untuk editing CapCut Pro.
- `voice_alignment_asr.json`: bukti estimasi waktu ujaran. Salah pengenalan Sunda/ad-lib tidak mengganti naskah pengguna.
- `source_integrity.json`, `reopen_validation.json`, `preview_validation.json`: pemeriksaan sumber, proyek dan video.

## Animasi dan interpretasi

1. iPhone turun ke pad; status charging muncul sesudah penempatan dan mengikuti kalimat baterai terisi.
2. Kamera mendekati pad dan kabel; kabel diarahkan keluar frame pada salinan produksi. Ujung USB yang tidak terpasang tidak ditampilkan sebagai sumber listrik.
3. Housing ditutup melalui visibility cutaway; kumparan TX, panah AC dan loop medan berubah ditampilkan.
4. Exploded view mengangkat eksterior iPhone dan memperlihatkan kumparan penerima terpisah dari TX.
5. Arus AC menuju diagram penyearah/filter/pengatur pengisian, kemudian jalur DC.
6. Kamera menyorot aset baterai yang sudah ada, dengan label penyimpanan energi kimia.
7. Kumparan, cincin magnet dan ponsel bergerak dari offset menuju sejajar. Loop FX disembunyikan di shot magnet agar magnet tidak terbaca sebagai sumber energi.
8. Offset penerima bertambah, indikator visual transfer berkurang dan zona panas muncul.
9. Kembali ke hero tertutup, dengan VO penutup asli tanpa CTA tambahan.

Transisi memakai cut dan perubahan framing sesuai reveal mekanisme, disertai push-in kamera. Render 3D mentah berada di `frames/`; overlay UI dikompositkan oleh skrip pascaproduksi, bukan dibakar ke geometri.

Semua internals, jarak exploded view, warna, kecepatan panah dan gain adalah ilustrasi konsep. Tidak menyatakan CAD internal Apple, frekuensi nyata, efisiensi, suhu atau peta kutub MagSafe. Bagian tangan dari storyboard awal belum digunakan: blocking penempatan dilakukan oleh gerakan ponsel. Ini dicatat sebagai penyederhanaan staging untuk ditinjau sebelum final.

## Reproduksi

Jalankan Blender 5.2.3 dengan `D:/Anim/arsip/scripts/build_wireless_story_v001.py` untuk membangun ulang file produksi dari sumber yang tetap berada di `D:/Anim/Assets`. Tambahkan argumen setelah `--`: `--render blocking`, `--render motion`, atau `--render full`. Perintah render melewati PNG yang sudah ada untuk melanjutkan proses; gunakan folder versi baru jika animasi berubah.

Jalankan `D:/Anim/arsip/scripts/validate_wireless_story_v001.py` melalui Blender background untuk validasi reopen. Jalankan `D:/Anim/arsip/scripts/finish_wireless_story_preview.py` dengan Python yang memiliki Pillow untuk komposit UI, encode dan pemeriksaan decode.

## CapCut Pro

Impor preview untuk review timing; gunakan `edit_decisions.csv` sebagai referensi batas scene. Untuk final nanti, gunakan sequence gambar beresolusi penuh yang belum dirender, VO asli dan PNG transparan di `D:/Anim/Assets/WirelessChargingUI/overlays`. Preview 6 fps tidak ditujukan sebagai media final. Paket ini tidak mengklaim pembuatan proyek native CapCut atau subtitle kata-per-kata.

**Render final 1080×1920 belum dilakukan.** Tinjau staging, kehalusan kamera/gerak dan hasil preview sebelum tahap final.
