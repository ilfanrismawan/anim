# Storyboard v1: Dukun AS (9:16, 60 fps, Eevee, Clay/Stylized)

Dibuat oleh `scripts/buat_storyboard.py`; ubah daftar shot di skrip itu, lalu jalankan ulang.

- **Mengikuti `naskah_final.md`** dan `voice over dukun orang hilang.mp3` (108,93 dtk). Potongan shot dikunci ke awal kata dari rekaman. Frame dihitung dari 1.
- {{INFO}}
- **Status: 42 shot sudah dirender penuh (25 Des 2026) di `renders/baru/`, 1080×1920, 60 fps, satu MP4 per shot.** Angka kamera yang berlaku ada di `scripts/build_shots.py`; tabel kamera di bawah adalah rencana awal.
- **Konflik frame 1:** selebaran "ORANG HILANG" di tangan maneh, jok penumpang di sampingnya kosong.
- **Konflik VO ≤2 dtk:** "Orang yang you anterin ini, hilang."
- **Tanpa teks hook.** Teks di layar hanya milik benda di adegan (selebaran, kalender, mesin tik, cap berkas, chat), semuanya bahasa Indonesia.

## Aturan visual kasus nyata
- Korban: tanpa wajah, nama, jenazah, atau adegan kejahatan. Penumpang selalu dari belakang; jumlah korban diwakili 42 lilin.
- Pelaku: siluet tanpa wajah, tidak pernah dari low angle, tidak ada tanda kesaktian. Isi ritual tidak diperlihatkan.
- Tanpa simbol agama, suku, lambang polisi, lambang negara, alamat, atau lokasi asli.
- Warna: jalan sore hangat, malam biru gelap, kantor hijau pucat. **Oranye hanya untuk selendang**, supaya langsung dikenali di S30. Merah hanya untuk selebaran, benang, dan cap.

## Alur shot

| Shot | Dtk | Frame | VO | Subtitle | Visual | Aset |
|---|---|---|---|---|---|---|
{{ALUR}}

## Kamera

Koordinat Blender: x 0 = kiri, y 0 = bawah. Arahkan dengan `compose_camera.aim_at_screen()`.

| Shot | Ukuran | Sudut | Gerak | Lensa | Posisi subjek | Aturan & ruang | QC Komposisi (rencana) |
|---|---|---|---|---|---|---|---|
{{KAMERA}}

## Benda yang muncul lagi

| Pertama | Dibayar | Isi |
|---|---|---|
| S02 selendang oranye | S30 di peti | Bukti yang menghubungkan penumpang dengan dukun |
| S03 "jangan bilang siapa-siapa" | S36 chat dari teman | Kalimat pembuka ternyata jawabannya |
| S27 benang bertemu | S39 benang mundur | Penemuan, lalu alasan kenapa dulu tidak terlihat |
| S01 jok kosong | S42 jok kosong | Loop; bedanya sekarang maneh bicara |

## Beda dari rencana awal
- S05: kamera mundur setelah selebaran mendarat, supaya selebaran lama terlihat (rencananya terkunci).
- S10 dan S15: maneh memakai mulut senyum dan sedih buatan sendiri; S16 memakai wajah kaget dengan keringat.
- S12, S22, S31, S37, S40: dukun memakai baju longgar supaya sendi bonekanya tidak terlihat.
- S25: tanpa polisi, hanya laci dan tumpukan berkas.
- S41: pintu menutup dari kiri ke kanan, jadi celah cahaya ada di x 0,60.
- S42: kamera sedikit lebih lebar dari S01 supaya tangan yang menunjuk tidak terpotong.

## Audio (untuk CapCut)
- BGM horor gelap dan rendah. Berhenti total di S15 dan S33, dan sebelum gelembung kedua di S36.
- SFX rekaman asli sesuai benda: rantai becak, kertas, sobekan kalender, daun tebu, mesin tik, laci besi, engsel lemari, sekop, korek api, notifikasi HP, palu sidang. Tanpa lonjakan volume.

## Kesesuaian fakta (`research/claims.json`)
- S02–S03: permintaan merahasiakan hanya berasal dari satu dokumenter (c04). S17–S25: urutan penyelidikan mungkin satu sumber asal (c05–c07).
- S17: orang terdekat tidak bersalah, jadi digambarkan sedih. S27: naskah menulis "kebanyakan", jadi tidak semua benang tersambung.
- S30: barang milik korban terakhir memang ditemukan (c08); bentuk selendang adalah rekaan. S33: 42 korban (c01).
- S37–S38: rasa malu adalah dugaan (c09); subtitle memakai "Diduga".
- Rekaan: tampilan becak, rumah, dan ruang sidang; S01, S04, S16, S34–S36, S42.

## Pengecualian aturan channel
- INNAMAA di 7,4 dtk (7%), bukan 45–55%, dan tidak disusul pembalik karena kasusnya serius.
- Kalimat Arab berarti "Sial, saya sangat tegang, sialan", jadi termasuk makian (aturan 17). Ditulis apa adanya sesuai rekaman pemilik channel.
- "Udah modar" ditulis "Sudah meninggal" di subtitle karena korbannya nyata.
- Penutup seri tidak dipakai; video ditutup dengan loop ke S01.

## QC storyboard
- Lolos pemeriksaan otomatis: awal shot = awal kata, VO sama dengan naskah final, subjek di zona aman, tidak ada kamera kembar berurutan, semua aset ada, tidak ada kata Sunda umum di subtitle.
- Jawaban muncul di 85,4 dtk (78%). Setelah kalimat jawaban selesai (91,1 dtk) masih ada 17,8 dtk, lebih panjang dari ±10 dtk di aturan 25; mengikuti rekaman.
- Belum diuji: gerak bersama VO dan keterbacaan di layar HP.
