# Aset 3D: Siluman Mie Ayam

28 Des 2026. Semua aset baru sudah dibangun dan dicek lewat lembar gambar `qa/lembar_*.png`. 29 Des 2026: 26 shot sudah disusun di `scenes/shot_S01.blend` sampai `shot_S26.blend` dari `scripts/shots.py`. **Nomor shot di tabel bawah masih penomoran storyboard v1**; pemakaian terbaru ada di `storyboard.md`. Ukuran dalam meter, depan −Y.
Bangun ulang: `sh scripts/run.sh build_deyan d` (juga `build_hantu`, `build_properti`; tekstur: `python scripts/gambar.py`). Cek: `sh scripts/run.sh qa_aset deyan|hantu|kecil|besar` dan `sh scripts/run.sh cek_aset deyan|hantu|props`.

## Tokoh (salinan; file sumber tidak diubah)
| Aset | File | Tambahan | Shot |
|---|---|---|---|
| `CHR_Deyan_Siluman` (`DEYAN_Root`, `DEYAN_Rig`) | `Assets/siluman-mie-ayam/assets/chr_deyan/CHR_Deyan_Siluman.blend` | `jempol` 0/1, `mata_merah`, `mie_rambut`, `mie_mulut` (pakai `mouth_open` 0,8+), `kuah`, semuanya 0–1. Aksi baru: `DEYAN_POSE_Geser`, `DEYAN_POSE_Jempol` | S01–S04, S07, S09, S11, S16, S18, S21 |
| `CHR_HantuMie_Siluman` (`MIE_Root`, `MIE_Rig`) | `Assets/siluman-mie-ayam/assets/chr_hantu/CHR_HantuMie_Siluman.blend` | `deyan` 0/1 (bando, bonteng, dompet di dada), `tas` 0/1. Aksi baru: `MIE_POSE_Geser`, `MIE_POSE_Nagih` | S04, S05, S15, S17, S19, S20 |

- Keempat aksi baru panjangnya 60 frame; frame 61 = frame 1. Pada `Geser`, video di HP berganti saat badan naik: jalankan `HP_Root geser` +1 di frame 27–38.
- Letak HP saat `Geser` (skala 12): `y` = 0,54 untuk Deyan, 0,62 untuk siluman (skala 11). Lebih dekat dari itu HP menembus badan.
- Di `DEYAN_POSE_Geser` dan `DEYAN_POSE_Jempol`, set `dompet` 0 dan `hp` 0, karena keduanya menempel di tangan. **S03 di storyboard memakai `dompet` 1 bersama jempol bergembok; pilih salah satu saat menyusun shot.**
- Siluman: naikkan `MIE_Root` 0,09 m supaya ujung daster tidak masuk lantai.

## Teman KKN: `Assets/siluman-mie-ayam/assets/chr_teman/CHR_TemanKKN.blend`
Pengganti `CHR_VIL1–3` di S08, S10, S12, dan S13. Model warga lama berbentuk boneka bersendi dan tidak senada dengan Deyan, jadi ketiganya diturunkan dari badan Deyan yang dirampingkan (`scripts/build_teman.py`) dengan jaket almamater biru yang sama.

| Koleksi | Ciri | Kontrol `TMNi_Root` |
|---|---|---|
| `CHR_Teman1` | rambut mangkok, kaus oranye | `blink`, `smile`, `mouth_open`, `brow_up`, `look_x`, `look_y` |
| `CHR_Teman2` | kerudung merah muda, kaus krem, paling pendek | sama |
| `CHR_Teman3` | rambut pendek, kacamata, kaus biru muda, paling tinggi | sama |

- Aksi `TMNi_POSE_Netral`, `_Panik` (lari di tempat, 60 frame, loop), `_Mangkok` (dua tangan di dada). Letak mangkok: `MANGKOK_Root` jadi anak `TMNi_Root` di (0; −0,335; 0,955).
- `TMNi_POSE_Telunjuk` (S08): telunjuk kanan terangkat, tangan kiri menyodorkan mangkok. Set `TMNi_Root` `telunjuk` 1 (jari hanya tampil saat itu); `MANGKOK_Root` jadi anak `TMNi_Root` di (0,085; −0,335; 0,975).
- `TMNi_POSE_Tabur` (S12): ambil garam di frame 9, ayun ke belakang sampai frame 23, lempar di frame 31, kembali di frame 61 (loop). `GARAM_Root` jadi anak `TMNi_Root` di (0,085; −0,325; 0,975). Butiran: `TABUR_Root` jadi anak `TMNi_Root` di (−0,19; −0,52; 1,36), lalu `tabur` 0→0,8 mulai frame 31 (satuan detik; untuk slow motion, bentangkan lebih lama).
- Kedua pose tersedia untuk ketiga teman. Menyingkirkan sawi dari kepala Deyan (S08) belum dibuat; gerakannya bergantung pada letak Deyan di shot.

## Properti: `Assets/siluman-mie-ayam/assets/props/PROP_Siluman.blend`
| Koleksi (root) | Kontrol | Shot |
|---|---|---|
| `PROP_HP` (`HP_Root`) | kontrol lama + `keranjang` 0–4 (0 video biasa; 1, 10, 20, 40 mangkok) | S01, S04, S16, S20, S21 |
| `PROP_SandalMini` (`SANDAL_Root`) | – (panjang 0,24; kecilkan ±0,08 bersama siluman mini) | S05 |
| `PROP_PenggarisGemetar` (`PENGGARIS_Root`) | `gemetar`, `kaget` | S06 |
| `PROP_KeretaMainan` (`KERETA_Root`) | `jalan` 0–1 = maju 1,2 m ke −X, roda ikut berputar | S06 |
| `PROP_Mangkok` (`MANGKOK_Root`) | `isi` 0/1; untuk ×40 pakai instance koleksi | S08, S13, S17 |
| `PROP_Garam` (`GARAM_Root`), `PROP_GaramTabur` (`TABUR_Root`) | `tabur` 0–0,8 | S12 |
| `PROP_BotolSambal` (`SAMBAL_Root`) | – | S11 |
| `PROP_NotaPesanan` (`NOTA_Root`, `NOTA_Pulpen`) | – | S11 |
| `PROP_StrukPanjang` (`STRUK_Root`) | `panjang` 0–1 (1,65 m); lantai harus 1,05 m di bawah root | S15 |
| `PROP_PapanPosko` (`PAPAN_Root`) | – | S01, S08 |

## Properti liburan: `Assets/siluman-mie-ayam/assets/props/PROP_Liburan.blend` (`scripts/build_garut.py`)
| Koleksi (root) | Isi | Shot |
|---|---|---|
| `PROP_LiburanGarut` (`GARUT_Root`, `JEMPOL1_Root`, `JEMPOL2_Root`) | dua jempol berkacamata di kolam air panas, papan GARUT, gunung | S05 |
| `PROP_LiburL`, `PROP_LiburR` | papan kecil LIBUR | S04 |
| `PROP_HelaiMie` (`HELAI_Root`) | helai mie yang menjulur dari layar | S01, S02 |
| `PROP_LampuPosko` (`LAMPU_Root`) | `nyala` 0–1 | S14, S23–S25 |

Tidak dipakai di naskah final (tetap di library): `PROP_PenggarisGemetar`, `PROP_KeretaMainan`, SFX `kereta_mainan`, dan kontrol jempol bergembok.

## Skrip shot
`scripts/adegan.py` (pustaka), `scripts/shots.py` (isi tiap shot), `scripts/cek.sh S01 …` (susun + 3 gambar uji), `scripts/pratinjau.sh 6 S01 …` (klip kecil + VO di `qa/pratinjau/`), `scripts/run.sh cek_komposisi S01 …` (letak mata terhadap zona subtitle dan tombol).

## Belum dicek
- Hasil render 60 fps dicek 30 Des lewat angka (ukuran, jumlah frame, layar hitam, gambar beku) dan 3 gambar per shot (`qa/f1.png`, `qa/f2.png`), belum ditonton sebagai video berjalan.
- Semua SFX baru dicek lewat angka (durasi, volume, frekuensi), belum didengarkan.

## Subtitle dan SFX di timeline
`scripts/buat_subtitle.py` (waktu kata dari `scripts/whisper.json`), lalu `scripts/tempel_sfx.py` (60 bunyi termasuk 5 josjis, hening di INNAMAA), lalu `python tools/post/masuk_editor.py video/siluman-mie-ayam --buka` dari akar repo.

## SFX: `Assets/siluman-mie-ayam/sfx/` (`scripts/buat_sfx.py`, daftar di `sfx/daftar.csv`)
- 11 suara dirakit dari rekaman CC0 di `Assets/audio/sfx_cc0`: `swipe_layar`, `mie_basah`, `rantai_gembok`, `sandal_ditaruh`, `tetes_kuah`, `langkah_ribut`, `napas_hantu`, `klik_pulpen`, `garam_jatuh`, `tombol_checkout`, `mie_layu`.
- Langsung dari bank: jantung, saklar, angin, dengung_listrik, ngorok, ayam_jago, ketel, serangga.
- 5 suara dari rekaman CC0 yang diunduh 28 Des 2026: `seruput_mie` (sedotan 1244), `printer_struk` (3264), `mangkok_denting` dan `mangkok_berantai` (tumpukan piring 1199), `kereta_mainan` (kereta Lego 1606).

## Render penuh
`RENDER.bat` (klik dua kali): P jeda/lanjut, Q keluar, jalankan lagi untuk melanjutkan. `RENDER.bat S05 S16` untuk shot tertentu, `RENDER.bat --status` untuk melihat kemajuan. Hasil di `renders/final/Sxx.mp4`.
