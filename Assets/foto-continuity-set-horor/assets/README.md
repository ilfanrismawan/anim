# Aset Master — Foto Continuity

## File aset

- `characters_library.blend`: karakter clay generik **CHR_Actor_Anonymous** dan **CHR_Wardrobe_Crew**, termasuk titik attachment tangan bernama. Tidak memakai rupa orang nyata.
- `film_set_cemetery_continuity.blend`: set studio pemakaman yang terbaca sebagai lokasi syuting, dengan clapperboard ber-stand, softbox, kamera tripod berorientasi ke subjek, ponsel di tangan kru, pagar, dan batu nisan foam tanpa nama/tanggal.
- `phone_photo_reveal.blend`: ponsel hero bertekstur anodized halus dengan tombol samping, port USB-C, speaker, UI galeri diegetik, serta gambar continuity fiktif berlabel `REKONSTRUKSI`. Komponen hardware, UI, dan foto dikelompokkan di dalam collection root `ASSET_Phone_Photo_Reveal`.
- `build_assets.py`: generator aset Blender 5.2.3 yang dapat dijalankan ulang. Output disimpan ke folder proyek ini.
- `build_phone_photo.py`: generator prop ponsel/foto reveal.

## Preview QA aset

- `../previews/character_lineup.png`: lineup kedua karakter.
- `../previews/film_set_cemetery_continuity.png`: blocking vertikal set dan properti utama.
- `../previews/phone_photo_reveal.png`: prop ponsel dan foto rekonstruksi fiktif.

Preview dirender di Eevee dengan resolusi rendah untuk QA visual. File `.blend` disimpan di 60 fps; animasi shot belum dibuat. Torso memakai bentuk organik yang melebar di dada dan mengecil di pinggang, bukan balok atau bola. Lengan/celana berbentuk mesh meruncing yang menyambung tanpa bola sendi terpisah; warna atasan dan celana dibuat berbeda. Tahap berikutnya dapat menambahkan rig/keyframe sesuai gerak VO. Preview set memakai angle portrait untuk memastikan konteks dan properti utama terbaca di layar vertikal.

`Woman_01.blend` di folder `D:\Anim\assets` diperiksa, tetapi tidak dipakai karena proyek ini menggunakan karakter anonim khusus dan tidak perlu mengubah aset umum.

## Variasi pose dan set pagi

- `character_pose_variants.blend`: tiga variasi karakter berpasangan yang memakai duplikat mesh independen, sehingga library master tidak berubah. Isinya pose continuity, kru memberi gestur saat aktris bergeser, dan kru berbisik dengan tangan dekat wajah.
- `film_set_morning_whisper.blend`: turunan set pemakaman dengan framing percakapan lebih rapat, gestur kru berbisik, pencahayaan pagi hangat dan fill lembut. Set malam/master tetap tersimpan terpisah.
- Preview pose ada di `../previews/pose_01_continuity.png`, `pose_02_geser.png`, dan `pose_03_bisik_reaksi.png`; preview set pagi di `../previews/film_set_morning_whisper.png`.
- Variasi pose saat ini berupa mesh statis yang bisa dipakai sebagai referensi/shot setup; ini belum merupakan armature rig atau animasi shot.
- `film_set_phone_reveal_insert.blend`: turunan insert set pagi yang menautkan collection ponsel hero ke tangan kiri kru. Kamera close-up difokuskan ke layar `REKONSTRUKSI`; file ponsel dan set dasar tetap utuh.
- Preview insert: `../previews/film_set_phone_reveal_insert.png`.
