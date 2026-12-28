# Storyboard v1: Tukang Ledeng (9:16, 60 fps, Eevee, Clay/Stylized)

Dibuat oleh `scripts/buat_storyboard.py`; ubah daftar shot di skrip itu, lalu jalankan ulang.

- **Mengikuti `naskah_final.md`** dan `postproduction/capcut_handoff/voice_over_final.wav` (91,64 dtk). Potongan shot dikunci ke awal kata dari rekaman. Frame dihitung dari 1.
- {{INFO}}
- **Status:** disetujui 28 Des 2026. Semua 33 aset sudah dibuat (`assets/README.md`). Render shot belum.
- **Konflik frame 1:** tutup saluran setengah terangkat, air keruh meluap, maneh menutup hidung.
- **Konflik VO ≤2 dtk:** "You buka saluran mampet."
- **Tanpa teks hook.** Teks di layar hanya milik benda di adegan (surat, kalender, formulir, label map), semuanya bahasa Indonesia.

## Ide visual utama: cangkir hijau
Penghuni yang bercanda soal ayam goreng memegang cangkir hijau. Cangkir itu muncul lagi di depan kamar loteng, lalu di samping surat protes. Penonton bisa menebak sendiri, dan jawabannya terbukti lewat benda, bukan lewat muka pelaku. **Hijau hanya untuk cangkir ini.** Cangkirnya rekaan, bukan fakta kasus.

## Aturan visual kasus nyata
- **Isi saluran tidak pernah diperlihatkan.** Pertama kali saluran terlihat isinya, saluran itu sudah kosong (S16).
- Korban: tanpa wajah, nama, jenazah, atau adegan kejahatan. Diwakili lilin (S29).
- Pelaku: siluet atau tangan saja, tidak meniru wajah aslinya, tidak direkam dari low angle. Satu-satunya pengecualian adalah sepatunya yang kabur di S13.
- Cara membunuh, perlakuan terhadap jasad, dan pembakaran di alamat lama tidak digambarkan. Halaman di S30 kosong.
- Tanpa lambang polisi, nomor rumah, nama jalan, merek, atau tiruan rumah aslinya.
- Setelah S23 ("Itu manusia") tidak ada lelucon visual lagi.
- Warna: malam biru dingin, pagi abu-abu, lorong kuning redup, kantor polisi pucat.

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
| S03 cangkir hijau | S24, S33, S34 | Petunjuk, lalu bukti siapa orangnya |
| S11 surat protes | S34, S37 | Penulisnya ternyata pelaku |
| S13 sepatu di latar | S17 | Yang turun malam itu |
| S09 kotak alat | S16 | Belum dibuka, jadi bukan maneh yang membersihkan |
| S19–S20 pipa naik ke loteng | S31 pipa turun | Penemuan, lalu alasannya |
| S01 tutup saluran | S37 | Loop |

## Kebutuhan aset
{{HITUNG}}

| Aset | Status | Sumber atau isi | Shot |
|---|---|---|---|
{{ASET}}

## Audio (untuk Editor Video)
- BGM gelap dan rendah. Berhenti total di S23, S28–S29, dan sebelum "ayam goyeng" di S33.
- SFX rekaman asli sesuai benda: tutup besi, air menggenang, telepon putar, pena di kertas, tetesan ke ember seng (S13, ikut irama), langkah di tangga, pintu besi. Tanpa lonjakan volume.

## Kesesuaian fakta (`research/claims.json`)
- S03, S33: ucapan soal ayam goreng tercatat (c05). S11, S34: surat keluhan tercatat (c04); isi surat rekaan.
- S13, S17: ia turun malam itu dan mengambil isinya (c07). Ember dan cara turunnya rekaan.
- S18–S20: sisa di pipa menuju flat atas terutama dari satu sumber (c10). Potongan rumah adalah ilustrasi.
- S25: penghuni lain tidak terlalu mengenalnya, satu sumber (c16).
- S27–S28: pertanyaan "satu atau dua" aslinya diajukan di mobil polisi setelah ditangkap; di sini dipindah ke kantor polisi (c14).
- S29: 15–16 adalah pengakuannya. Yang diketahui minimal 12 korban (c17); diluruskan di komentar tersemat.
- S30–S31: tidak adanya halaman di flat atas dari satu sumber (c22).
- S36: ia meninggal di rumah sakit saat masih narapidana (c23), jadi yang digambar sel kosong, bukan kematiannya.
- Rekaan: penampilan semua tokoh, cangkir, rumah, van, dan bilik telepon.

## Pengecualian aturan channel
- INNAMAA di 34,5 dtk (38%), bukan 45–55%; langsung disusul pembalik "dagingnyah ilang".
- Kalimat Arab selesai ±3 dtk sebelum INNAMAA. S13 dan S14 memberi jeda lewat pergantian malam ke pagi.
- Pertanyaan inti mulai di 10,15 dtk, sedikit lewat batas 10 dtk.
- "Goyeng" tetap ditulis "goyeng" di subtitle, sesuai permintaan pemilik channel.
- Tidak ada benda modern di frame 1 karena kejadiannya tahun 1983. Penutup seri tidak dipakai.

## QC storyboard
- Lolos pemeriksaan otomatis: awal shot = awal kata, jumlah frame = panjang VO, VO dan subtitle sama dengan naskah final, subjek di zona aman, variasi tiap 5 shot, dan file sumber aset ulang ada.
- Jawaban muncul di 76,4 dtk (83%). Setelah kalimat jawaban selesai (79,1 dtk) masih ada 12,6 dtk, sedikit lebih panjang dari ±10 dtk di aturan 25; mengikuti rekaman.
- Shot dekat di bawah target 60% karena banyak adegan butuh rumah, pipa, dan halaman terlihat.
- Belum diuji: gerak bersama VO, keterbacaan di layar HP, dan kecocokan loop S37 ke S01.
