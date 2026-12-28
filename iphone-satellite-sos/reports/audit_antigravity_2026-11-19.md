# Audit hasil sesi Antigravity (re-render 60 fps) — 2026-11-19

Diperiksa: 14 MP4 (`renders/shots/`), semua frame PNG, 15 scene `.blend`, skrip yang diubah/baru, handoff dan `capcut_status.json`. Lembar kontak ada di `previews/audit_60fps/sheet_1-4.jpg`.

## Ringkasan
| Kategori | Hasil |
|---|---|
| Teknis MP4 (SHOT_01–14) | Semua H.264 1080×1920 yuv420p, **60 fps**; jumlah frame dan durasi cocok dengan rencana (×2 frame) |
| Frame | Semua lengkap dan berurutan; tidak ada frame hitam; **tidak ada duplikat persis** (cek hash) |
| Scene | Semua Eevee, 60 fps, keyframe diregangkan ke rentang penuh, tanpa objek teks |
| Perbaikan lama SHOT_03/05 | Masih utuh (bayangan makro; orbit ZXY, awan tanpa bayangan, quaternion, update_tag) |

## Bug / error
1. **SHOT_04 rusak total.** Di `scripts/stage_shot_04.py` fungsi `rot()` memakai `math.sin(pitch)` (variabel global dalam derajat) alih-alih `math.sin(p)` (radian). Akibatnya kamera menunduk ke tanah: seluruh 210 frame hanya menampilkan bidang abu-abu, tanpa pendaki dan tanpa langit/satelit. Klip ini tetap ditandai "siap impor".
2. **Gate CapCut dilewati.** `shot_plan.json` masih 30 fps. `capcut_shot_gate.py --action clip-ready` menolak klip 60 fps ("clip fps mismatch"; diuji pada salinan file status), tetapi `capcut_status.json` menandai SHOT_01–14 `WAITING_FOR_CAPCUT_IMPORT` dengan `technical_media_verified: true`. Status itu tidak lolos gate.
3. **QA tidak bisa gagal.** `scripts/qa_shot.py` hanya mencatat; frame hitam atau shot rusak (seperti SHOT_04) tetap lolos dan dianggap selesai. Handoff SHOT_04 menyatakan QA visual lulus, padahal isinya salah.
4. **Inkonsistensi kecil:** `shot_common.new_scene()` masih memasang 30 fps (tiap skrip menimpa ke 60); handoff SHOT_15–18 dibuat sebelum ada klip (ditandai "diantrekan"); `shot_15.blend` ada tetapi belum dirender.

## Catatan visual (bukan error render)
- SHOT_08: pendaki diam total selama 3,5 dtk (beda piksel maks 4).
- SHOT_09: potongan jalur setapak terlihat terputus/melayang di bagian bawah.
- SHOT_11: metafora "pesan besar tidak muat" lemah; yang tampil tiga balon kecil di bawah pipa.
- SHOT_12: kartu pertanyaan putih menyatu dengan latar putih; tidak ada jempol yang mengetuk.
- SHOT_13: tepi bidang lantai terlihat di atas.
- SHOT_14: ikon baterai terpotong tepi kanan.
- SHOT_07: tangan buram besar menutupi sepertiga bawah.

## Yang aman
- MP4 30 fps lama SHOT_01–06 tersimpan di `renders/shots/New folder/`.

## Perbaikan (2026-11-19, Claude)
- **SHOT_04:** baris `math.sin(pitch)` → `math.sin(p)` di `stage_shot_04.py`. Scene distage ulang, 210 frame dirender ulang (60 fps, 32 sampel, pool bayangan 512 MB tanpa peringatan "shadow buffer full"), lalu MP4 di-encode ulang. Lembar kontak: `previews/shot_04/final60_sheet.jpg`. Frame dan MP4 rusak disimpan di scratchpad sesi, bukan di proyek.
- **60 fps dijadikan resmi:** `build_shot_plan.py` FPS = 60, lalu `shot_plan.json` dibuat ulang (3690 frame; jumlah frame per shot cocok dengan semua render). `shot_common.new_scene()` default 60 fps. Validator kamera: 0 error, 0 peringatan.
- **Gate CapCut dijalankan ulang dengan benar** untuk SHOT_01–14: semua `WAITING_FOR_CAPCUT_IMPORT` lewat `capcut_shot_gate.py` (ukuran dan fps diverifikasi ffprobe). Salinan status lama ada di scratchpad sesi.
- **`qa_shot.py`** sekarang keluar dengan kode 1 untuk jumlah/urutan frame salah, ukuran salah, frame hitam, atau frame kembar persis. Shot yang sebagian besar framenya datar/tanpa detail (seperti SHOT_04 yang rusak) diberi peringatan.
- Belum dikerjakan: catatan visual SHOT_07–14 di atas, dan render SHOT_15–18.

## Perapian SHOT_07–14 dan gerak SHOT_01 (2026-11-19, Claude)
Delapan shot dirender ulang lewat `scripts/batch_rerender.sh`: render Eevee 60 fps, lalu QA (gagal = berhenti), encode, ffprobe, dan gate CapCut. Semua lulus, berstatus `WAITING_FOR_CAPCUT_IMPORT`. Lembar kontak: `previews/rerender_0714/sheet_1.jpg`, `sheet_2.jpg`, `shot11_detail.jpg`.

| Shot | Perbaikan |
|---|---|
| SHOT_01 | Kamera *dolly-in* (sebelumnya terlalu statis); `shot_plan.json` diperbarui |
| SHOT_07 | Tangan tidak lagi menutupi sepertiga bawah |
| SHOT_08 | Pendaki mengangkat lalu menurunkan ponsel (tidak lagi diam) |
| SHOT_09 | Jalur setapak menempel di tanah |
| SHOT_11 | Pesan besar macet di mulut pipa lalu minggir; pesan kecil masuk pipa |
| SHOT_12 | Jempol mengetuk dua jawaban; kontras kartu lebih baik |
| SHOT_13 | Tepi lantai tidak terlihat |
| SHOT_14 | Ikon baterai tidak terpotong |

Masih terbuka: kartu pertanyaan SHOT_12 tetap terang di atas layar terang (terbaca, kontras rendah); render SHOT_15–18; perbaikan orbit `space_set` (v3).

## SHOT_15–18 dan jempol SHOT_12 (2026-11-19, Claude)
Lima shot dirender lewat `scripts/batch_rerender.sh`. Semua QA lulus. ffprobe: 1080×1920, 60 fps, jumlah frame 240/240/210/180/210. Gate: `WAITING_FOR_CAPCUT_IMPORT`. Lembar kontak: `previews/final_1518/`.

| Shot | Perbaikan |
|---|---|
| SHOT_12 | Jempol baru: meruncing, oval, sendi, ujung bulat, kuku tipis dengan sudut membulat (sebelumnya tabung lurus dengan kuku menonjol bergerigi) |
| SHOT_15 | Kamera semula hanya melihat lantai (posisi penanda dibaca sebelum `view_layer.update()`). Sekarang dari balik bahu operator; monitor dibersihkan saat balon pesan muncul |
| SHOT_16 | Tidak diubah |
| SHOT_17 | Kamera semula menempel di tepi Bumi. Sekarang menghadap Indonesia; orbit diatur ulang (inklinasi 16°) agar satelit melintas di sepertiga atas; bayangan satelit dimatikan |
| SHOT_18 | Frame awal tertutup badan; loop sembunyi-berdasar-nama ikut menyembunyikan ikon baterai dan kepala pendaki. Sekarang close-up layar lalu mundur ke pendaki dan satelit di langit malam; jalur setapak menempel di tanah |

Masih terbuka: kontras kartu SHOT_12; perbaikan orbit `space_set` (v3) di aset; `FXB_Root.block_flash` tanpa driver; jalur SHOT_18 lebih terang dari rumput.

## Kontras kartu SHOT_12, jalur SHOT_18, paket edit CapCut (2026-11-19, Claude)
- SHOT_12: garis pertanyaan kartu memakai material gelap khusus shot (`SHOT12_CardInk`); `Mat_Grey` bersama terbakar jadi putih. Dirender ulang, QA lulus.
- SHOT_18: warna dasar `ENV_Mat_Dirt` digelapkan di skrip shot (0,52/0,44/0,33 → 0,27/0,22/0,16). Dirender ulang, QA lulus.
- Paket edit: `scripts/build_capcut_timeline.py` → `postproduction/edit_decisions.csv`, `word_captions.srt/.csv`, `vo/vo_words.json`, `CAPCUT_EDIT_GUIDE.md`. Waktu kata dari VO final (faster-whisper medium, lokal). Bagian VO yang ditandai untuk dicek: seruan non-narasi 4,3–5,9 dan 8,6–9,9 dtk; "maneh" ×3; "iPhone" ×2.
- Kontrol CapCut lewat computer use dicoba tetapi jendela editor (proses versi 9.8.0.4213) tidak bisa diberi izin; tidak ada perubahan yang dibuat di CapCut. Semua shot tetap `WAITING_FOR_CAPCUT_IMPORT`.

Masih terbuka: perbaikan orbit `space_set` (v3) di aset; `FXB_Root.block_flash` tanpa driver.
