# Panduan edit CapCut — Satelit SOS

Dibuat dari VO final `voice over iphone satellite sos.mp3` (72,8 dtk) dengan waktu kata hasil faster-whisper (medium). Durasi akhir sekitar **73.7 dtk**. Detail mesin: `edit_decisions.csv`, `word_captions.srt`, `word_captions.csv`, `vo/vo_words.json`.

## 1. Proyek
1. CapCut → **Proyek baru**. Rasio **9:16**. Frame rate proyek **30 fps** (klip 60 fps; pelambatan sampai 0,5× tetap halus).
2. Impor: `renders/shots/SHOT_01.mp4` … `SHOT_18.mp4` dan `voice over iphone satellite sos.mp3`.
3. Taruh VO di track audio mulai **00:00**. Kunci track VO; semua posisi di bawah mengikuti VO ini.

## 2. Susun klip (track video utama, berurutan, tanpa celah)
Kolom "Penyesuaian": klik klip → **Kecepatan → Normal** → isi angka. "Freeze frame": posisikan playhead di frame terakhir → **Bekukan** → panjangkan sesuai angka. "Potong akhir": seret ujung kanan klip.

| # | Shot | Posisi di timeline (dtk) | Durasi klip → slot | Penyesuaian | Kalimat VO di slot ini |
|---|---|---|---|---|---|
| 1 | SHOT_01 | 0.00 – 2.75 | 2.50 → 2.75 | speed 0.91x | Bayangin, kamu tersesat di gunung, |
| 2 | SHOT_02 | 2.75 – 10.33 | 3.50 → 7.58 | speed 0.5x + freeze frame terakhir 0.58 dtk | kamu mau minta tolong, Tapi tidak ada sinyal sama sekali. |
| 3 | SHOT_03 | 10.33 – 14.91 | 3.50 → 4.58 | speed 0.76x | Ternyata, iPhone 14 dan yang lebih baru masih bisa mengirim pesan. |
| 4 | SHOT_04 | 14.91 – 19.05 | 3.50 → 4.14 | speed 0.85x | Bukan ke menara HP, tapi langsung ke satelit di luar angkasa. |
| 5 | SHOT_05 | 19.05 – 21.93 | 3.00 → 2.88 | speed 1.04x | Satelit itu sangat jauh di atas bumi. |
| 6 | SHOT_06 | 21.93 – 23.99 | 2.50 → 2.06 | speed 1.15x + potong akhir 0.11 dtk | Dan ia bergerak sangat cepat. |
| 7 | SHOT_07 | 23.99 – 28.81 | 4.00 → 4.82 | speed 0.83x | Jadi iPhone menunjukkan arah. Geser ke kiri sedikit. Ya, disitu. |
| 8 | SHOT_08 | 28.81 – 32.07 | 3.50 → 3.26 | speed 1.07x | Pegang aja kayak biasa. Gak perlu diangkat tinggi, |
| 9 | SHOT_09 | 32.07 – 35.85 | 3.00 → 3.78 | speed 0.79x | tapi maneh harus di tempat terbuka. Langit terlihat jelas. |
| 10 | SHOT_10 | 35.85 – 39.75 | 3.50 → 3.90 | speed 0.9x | Pohon lebat, bukit, dan gedung tinggi bisa menghalangi. |
| 11 | SHOT_11 | 39.75 – 43.41 | 3.00 → 3.66 | speed 0.82x | Jalan ke satelit itu sempit. Hanya pesan kecil yang muat. |
| 12 | SHOT_12 | 43.41 – 47.81 | 4.00 → 4.40 | speed 0.91x | Jadi iPhone memberi pertanyaan singkat. Kamu cukup mengetuk jawabannya. |
| 13 | SHOT_13 | 47.81 – 52.15 | 4.00 → 4.34 | speed 0.92x | Lalu pesan maneh diperkecil. Rata -rata jadi 3 kali lebih kecil. |
| 14 | SHOT_14 | 52.15 – 56.29 | 4.00 → 4.14 | speed 0.97x | Pesan itu juga membawa lokasi maneh, ketinggian, dan sisa baterai. |
| 15 | SHOT_15 | 56.29 – 60.85 | 4.00 → 4.56 | speed 0.88x | Lewat satelit, pesanmu sampai ke petugas yang bisa memanggil bantuan. |
| 16 | SHOT_16 | 60.85 – 65.03 | 3.50 → 4.18 | speed 0.84x | Ini butuh waktu. Bisa setengah menit, bisa juga beberapa menit. |
| 17 | SHOT_17 | 65.03 – 67.99 | 3.00 → 2.96 | pakai apa adanya (1.0x) | Sayangnya fitur ini belum ada di Indonesia. |
| 18 | SHOT_18 | 67.99 – 73.74 | 3.50 → 5.75 | speed 0.61x | Tapi di negara yang sudah bisa, satelit sejauh itu bisa jadi penolongmu. |

Cara cepat: setelah kecepatan diatur, ujung kanan tiap klip harus jatuh tepat di "posisi akhir" kolom ketiga (awal kalimat berikutnya, 0,15 dtk sebelum kata pertama).

## 3. Subtitle kata per kata
1. **Teks → Impor subtitle** (atau seret file) → `postproduction/word_captions.srt` (163 kata, satu kata per tampilan).
2. Gaya: satu gaya untuk semua; tebal, putih dengan outline/bayangan gelap; posisi sekitar 65–70% tinggi layar (di atas area tombol TikTok/Reels, tidak menutupi ponsel di SHOT_12/16).
3. Kalau CapCut menolak impor SRT: pakai **Teks otomatis** (Indonesia) lalu sesuaikan dengan `word_captions.csv`.

### Wajib cek di subtitle
- **4,3–5,9 dtk dan 8,6–9,9 dtk:** ada suara di VO yang bukan narasi (terdengar seperti seruan; Whisper tidak yakin isinya). Tidak dimasukkan ke subtitle. Dengarkan; tambahkan manual kalau perlu.
- **"maneh"** (32,6 / 48,6 / 53,9 dtk): Whisper mendengar "maneh" (bahasa Sunda = kamu); naskah menulis "kamu"/"-mu". Dua di antaranya sangat yakin (0,99). Subtitle mengikuti ucapan; ganti kalau ternyata "kamu".
- **"iPhone"** (24,6 dan 43,9 dtk): kepercayaan rendah, cek ejaan.
- Ucapan santai dibiarkan seperti diucapkan: "Bayangin", "aja", "kayak", "Gak".

## 4. Transisi (sedikit saja)
- Default: **cut biasa**.
- SHOT_04 → SHOT_05 (dari langit ke luar angkasa): **zoom in** pendek 0,3 dtk + whoosh pelan.
- SHOT_14 → SHOT_15 (paket data ke ruang relai): **dissolve** 0,25 dtk.
- SHOT_16 → SHOT_17 (layar menunggu ke Bumi): **zoom out** 0,3 dtk.
- Akhir SHOT_18: **fade to black** 0,8 dtk (mulai sekitar 72,9 dtk).

## 5. SFX dan musik
- SFX per shot ada di kolom `scene_sfx` di `edit_decisions.csv` dan di tiap `CAPCUT_HANDOFF_SHOT_XX.md`. Yang paling penting: ketukan layar SHOT_12 (dua tap), "ding" saat pesan muncul SHOT_15, centang berhasil SHOT_18.
- BGM tenang di bawah VO; aktifkan **pengurangan volume otomatis (ducking)** atau turunkan BGM sekitar −18 sampai −22 dB di bawah VO. VO harus jelas di speaker HP.
- Tanpa CTA.

## 6. Ekspor
1080×1920, **30 fps**, H.264, AAC. Tonton sekali penuh dengan suara dan subtitle sebelum unggah.

## Sebelum unggah
- Cek ulang support.apple.com/101573: kalau Indonesia sudah didukung, SHOT_17 dan SHOT_18 harus ditulis ulang.
