# Storyboard v1: disket-btk (9:16, 60 fps, Eevee, Clay/Stylized)

Dibuat oleh `scripts/buat_storyboard.py`; ubah daftar shot di skrip itu, lalu jalankan ulang.

- **Mengikuti `naskah_final.md`** dan `voice over.mp3` (89,81 dtk). Potongan shot dikunci ke awal kata dari rekaman. Frame dihitung dari 1.
- @INFO@.
- **Status: 33 scene (`scenes/`) dan pratinjau 270×480 (`renders/pratinjau/`) selesai, paket Vast.ai siap (`tools/vast_render/README_VAST.md` bagian 9); render penuh berjalan bertahap di PC mulai 25 Des (`mulai_render.bat`, `berhenti_render.bat`; hasil `renders/final/`).** Posisi subjek sudah dicek terhadap zona aman tiap 6 frame saat scene disusun (`scripts/shot_dasar.py`) dan dilihat lewat `qa/gerak_1..3.png`. Kalau angka kamera di tabel berbeda dengan scene, yang berlaku adalah `scripts/build_shots.py`.
- **Konflik frame 1:** HP menyala dengan chat dari nomor tak dikenal, maneh sudah mundur ketakutan.
- **Konflik VO ≤2 dtk:** "You di-chat sama pembunuh."
- **Tanpa teks hook.** Teks di layar hanya milik benda di adegan: chat, iklan koran, isi file, dan catatan file. Semuanya bahasa Indonesia.

## Aturan visual khusus kasus nyata
- Pelaku hanya tangan bersarung, sosok buram, atau siluet dari belakang. Jangan meniru wajah atau pakaian orang aslinya.
- Korban hanya diwakili sepuluh map tertutup, tanpa foto, nama, atau adegan kejahatan.
- Tanpa nama kota, merek toko, stasiun TV, simbol agama, pelat nomor, atau lambang polisi asli.
- Maneh = `CHR_maneh` di kedua zaman. S01–S03 biru dingin dari cahaya HP; S04–S33 hangat redup tahun 2005; adegan pelaku hijau kebiruan gelap.

## Alur shot

| Shot | Dtk | Frame | VO | Visual |
|---|---|---|---|---|
@T1@

## Kamera

Posisi memakai koordinat Blender: x 0 = kiri, y 0 = bawah. Arahkan dengan `compose_camera.aim_at_screen()`.

| Shot | Ukuran | Sudut | Gerak | Lensa | Posisi subjek | Aturan & ruang | QC Komposisi (rencana) |
|---|---|---|---|---|---|---|---|
@T2@

## Benda yang muncul lagi

| Pertama | Dibayar | Isi |
|---|---|---|
| S01–S02 HP dan chat | S33 HP menyala lagi | Loop ke awal |
| S13 jip hitam di CCTV | S30 jip di halaman | Komposisi akhir disamakan |
| S25 kartu katalog dicabut | S28 buku masih di rak | File terhapus tapi masih terbaca (c09) |
| S07 siluet kosong di papan | S32 siluet ditangkap | Bentuk siluet yang sama |

## Aset (selesai 24 Des 2026, belum ada shot yang dirender)

| File di `assets/` | Isi | Shot |
|---|---|---|
| `CHR_disketbtk.blend` | `CHR_maneh` (jaket polisi = fx `jaket`; matikan di S01–S03), `CHR_Pegawai`, `CHR_Polisi1`, `CHR_Polisi2`, `CHR_Pelaku` (siluet tanpa wajah, pose `borgol`) | semua |
| `PROP_disketbtk.blend` | Disket ungu, surat, sereal, paket, komputer, monitor CCTV, printer, kopi, telepon, lampu, kalender, map, arsip, laci katalog, rak buku, koran + iklan dekat, tong, HP, file kertas dua sisi, DNA, tangan berjari maneh dan tangan bersarung | close-up |
| `VEH_disketbtk.blend` | Jip hitam, pikap, dasbor mobil | S09, S13, S30, S32 |
| `SET_kantor_polisi.blend` | Papan berisi siluet + 10 map, meja kerja, printer, jendela. Preset lampu: `siang` (S17), `gelap` (S12) | S04–S08, S12, S15–S17, S19–S24, S26, S27, S33 |
| `SET_toko_parkiran.blend` | Toko, parkiran, pikap, tong. Preset: `malam`, `siang` | S09–S11, S13 |
| `SET_percetakan.blend` | Mesin cetak; koran berjalan lewat node `GERAK` | S14 |
| `SET_stasiun_tv.blend` | Ban berjalan, enam monitor, rak paket | S18 |
| `SET_perpustakaan.blend` | Laci katalog dan rak buku | S25, S28 |
| `SET_ruang_serbaguna.blend` | Ruang kosong, komputer dan printer di ujung | S29 |
| `SET_rumah_jalan.blend` | Rumah, jip, jalan. Preset: `sirene` (S32) | S30, S32 |
| `tex/ui/*.png` | 25 gambar: chat, layar komputer, koran, catatan, kalender, lapisan CCTV | layar dan kertas |

- Kamar S01–S03 dan S33 memakai HP dari `PROP_hp`; kamarnya `begadang-subuh/assets/SET_kamar_gamer.blend` (belum diuji gabung).
- Set enfield tidak jadi dipakai: kantor dan rumah dibuat baru supaya gayanya sama dan tidak mirip lokasi asli.
- Ganti layar atau kertas lewat node gambar `IMAGE`. Titik penempatan memakai `ANCHOR_*`, bagian bergerak memakai `*_Pivot`.
- Skrip: `make_ui.py`, `build_props.py`, `build_characters.py`, `build_sets.py`. Cek: `render_qa.py`, `qa_gabung.py`, `qa_lembar.py`; hasilnya di `qa/*_contact.png`.

## Audio (untuk CapCut)
- BGM horor gelap dan rendah. Berhenti total di S23 ("ini tes") dan S27 sebelum "Dennis".
- SFX rekaman asli sesuai benda: notifikasi, kertas, tong sampah, mesin cetak, robekan kalender, klik disket, dengung monitor, tepuk tangan. Tanpa lonjakan volume.
- "GOBLOG" dibiarkan di audio (keputusan pemilik channel); subtitle tetap "TEPUK TANGAN DONG!!!".

## Kesesuaian fakta
- S09: kotak ditaruh di bak truk pegawai toko (c02). S13: orangnya memang tidak dikenali (c04). S18: disket dikirim ke stasiun TV (c05).
- S19: warna ungu berasal dari Wikipedia lewat ringkasan, jadi hanya detail visual.
- S25 dan S28: analogi katalog perpustakaan berasal dari pakar forensik di ABA Journal (c09).
- S29: tempatnya sengaja dibuat umum. S31: DNA keluarga berarti kecocokan sebagian (c11).
- S12–S17 menyederhanakan urutan; S33 dan S01–S03 fiktif.
