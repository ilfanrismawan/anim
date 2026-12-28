# Perbaikan integrasi & animasi (2026-11-16)

## Kenapa hasil sebelumnya terlihat aneh
Diperiksa dari `assets/iphone_duo_fold_master.blend`, `assets/render_animated_shots.py` dan frame tengah ke-20 klip di `previews/animated_clips/`:

1. **Tiga aset dengan skala berbeda digabung di titik pusat yang sama.** Ponsel `duo_exterior` berukuran nyata (lebar 0,16 m), sedangkan `hinge_concept` (lebar 2,8) dan `fold_layers_concept` (panjang 3,8) adalah set makro yang sengaja dibuat besar. Di master, ponsel tenggelam di dalam engsel dan lapisan raksasa.
2. **Kamera diatur untuk ukuran ponsel (0,1–0,3 m dari pusat)**, jadi kamera berada di dalam geometri engsel/lapisan. Akibatnya hampir semua klip hanya menampilkan bidang abu-abu.
3. **Format 1920x1080 (16:9) 60 fps**, padahal proyek ini 9:16 untuk Reels/TikTok.
4. **Semua shot memakai satu set yang sama**, sehingga shot tentang engsel dan lapisan tidak pernah memperlihatkan model engsel/lapisan.
5. **Klip digabung lewat VSE Blender** dan `captions.json` diisi waktu tebakan, bukan dari rekaman.
6. **File v2 tersimpan ulang** (15 Nov): material layar dalam, strip layar, roda gigi dan magnet diganti satu material polos; driver `inner_glow`, `adhesive_glow`, `magnet_glow` terputus; hash manifest tidak cocok lagi.

## Yang dilakukan
- File v2 yang tersimpan ulang **dicadangkan** ke `assets/_user_resave_2026-11-15/` (tidak dihapus), lalu v2 dibangun ulang dari file asal v1 dengan skrip polish. `polish_validate.py`: semua uji kontrol identik, struktur utuh. Manifest lolos `--check-hashes`.
- File kerja lama (master, polished, render script, klip 16:9, captions, shot_plan, postproduction lama) **tidak dihapus**. Salinan captions/shot_plan/postproduction lama ada di `postproduction/_user_2026-11-15/`.
- **Waktu dari rekaman**: `Voice O.mp3` disalin ke `audio/voice_over.mp3`, naskah Anda ke `script/voiceover_id_revisi.txt`. Diselaraskan dengan faster-whisper medium (`postproduction/vo_word_timings.json`, `word_captions_audio.srt`, `captions_audio.srt`). Kata yang ditandai `needs_check` hanya ada di seruan (INNAMMAA SYUDUDUU, Eskoli inaskalay, KEPROK ATUHH) dan beberapa kata pertama.
- **Rencana 21 shot** (`shot_plan.json`), satu baris naskah per shot kecuali SHOT_04 (seruan + "Rahasianyah...") dan SHOT_21 (penutup + "KEPROK ATUHH!!"). Ditambah SHOT_05 baru untuk "1. engsel, dan 2. lapisan layarnya". Potongan 0,12 s sebelum kata pertama tiap shot. Total 2.389 frame @30 fps = 79,6 s (sama dengan rekaman). Kedua validator kamera: 0 error, 0 warning.
- **Pembuat shot baru** `scripts/build_shots.py`: setiap shot punya scene sendiri (`scenes/shots/SHOT_XX.blend`) yang hanya memuat satu aset pada skalanya sendiri, dengan rig lampu bersama; kamera + target di-keyframe; kontrol aset di-keyframe dalam rentang manifest; cutaway khusus shot (SHOT_07). 1080x1920, Eevee. Setiap shot di-encode sendiri; tidak ada penggabungan.
- **60 fps** (permintaan pengguna), tetap Eevee. Rencana: 4.779 frame @60 fps = 79,65 s.
- **Aset dari `D:\Anim\Assets`** (di-append ke scene shot; file aslinya tidak diubah):
  - Dipakai: set meja kayu dari `08_cinematic_environment.blend` (`ENV_EverydayDesk`: meja, dinding, buku catatan, cangkir; `LIGHT_Everyday`; `WORLD08_Everyday`), skala 0,07 m/satuan, di SHOT_01–05, 10, 11, 20, 21. Driver energi lampu set ini menunjuk ke objek kontrol yang tidak ikut, jadi energinya dibakukan dari properti `power` x skala^2. Shot model engsel dan lapisan (06–09, 12–19) tetap di studio gelap supaya terbaca sebagai "bagian dalam yang dibesarkan". Tangan `02_human_hand.blend` tetap dipakai di SHOT_01 dan SHOT_21.
  - Tidak dipakai: `Woman_01` (pose-T tanpa rig, material hilang, sekitar 940 ribu segitiga); `indonesia_street` (papan bertulisan, dan tangan tanpa tubuh di jalan terlihat janggal); aset layar sentuh, pengisian nirkabel, baterai, iPhone 14 Max, jalan tol NY (topik lain; bisa memberi kesan klaim yang tidak ada di sumber).
- Ponsel di atas meja dibuka/ditutup seperti laptop: paruh kanan tetap di tempat, seluruh ponsel berputar di pivot kanan (transform `DUO_Root` dikunci per frame dari kurva `fold`). Tinggi meja dihitung otomatis dari titik terendah ponsel di sepanjang shot.
- SHOT_01: ponsel di tangan dibuka seperti buku. Agar paruh bawah tidak menembus tangan, seluruh ponsel diputar 90 x `fold` derajat bersama `fold`, sehingga paruh bawah tetap rata di telapak.
