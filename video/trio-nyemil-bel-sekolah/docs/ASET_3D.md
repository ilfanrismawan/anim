# Aset 3D: "Jangan Pernah Ngalebok Bel Cekoyah" (naskah final)

28 Des 2026. **Sudah dibangun:** bel sekolah, baut, serpihan, dudukan, kepala sekolah mini ×3, kepala sekolah asli, perut Abel, dua ayam jago, ruang kepala sekolah, properti prestasi, dan semua properti kecil. **Semua aset lengkap; adegan belum disusun.** Path dihitung dari `D:\Anim`.

## Dipakai ulang
| Aset | File | Shot | Catatan |
|---|---|---|---|
| Jule kerudung, Asep, Abel | `Assets/characters/CHR_Seri.blend` (`CHR_jule_kerudung`, `CHR_asep`, `CHR_Abel`) | hampir semua | **Abel diambil dari `CHR_Abel_Perut.blend`** (lihat bawah), bukan dari file ini. Abel memakai kontrol `ABEL_Root`; Jule dan Asep memakai `apply_pose` / `set_expression`. Dua rig berbeda, samakan skala dan cahaya |
| Kelas | `Assets/kesurupan-massal-sekolah/assets/SET_classroom_smp.blend` | S01–S04, S06–S07, S09–S18, S24–S27 | `CTRL_Class` mengatur cahaya |
| Halaman dan koridor | `Assets/kesurupan-massal-sekolah/assets/SET_school_campus_mini.blend` | S05, S08, S19, S22 | Cek dulu apakah koridornya cukup untuk kamera dekat |
| Siswa | `.../CHR_students.blend` (9 siswa) | S06–S09, S12–S13, S19, S25 | Kerumunan = instance |
| Siluman mie ayam | `video/ketika-maneh-jadi-mie-ayam/assets/mie_ayam_tokoh/CHR_MieAyam.blend` (`CHR_MieAyam`, `MIE_Root`, `MIE_Rig`) | tidak dipakai lagi (diganti hantu) | **Sudah diperiksa 28 Des 2026, layak pakai:** 77 objek, tinggi 1,80 m, tekstur tertanam, driver sehat. Kontrol wajah `blink`, `mouth_open`, `smile`, `frown`, `worry`, `panic`, `look_x/y`, `noodle_sway`, `noodle_shock`, `sweat`, `steam`; pose Netral, Panik, Bingung, Duduk. Belum ada pose menyodorkan sumpit, dan ukurannya harus diperkecil supaya keluar dari HP |
| Hantu siluman mie ayam | `assets/chr_hantu_mie/CHR_HantuMie.blend` (`CHR_HantuMie`, `MIE_Root`, `MIE_Rig`; dibuat `scripts/build_hantu_mie.py` dari CHR_MieAyam) | S27 | daster sobek, rambut mie sepanjang lutut, mata merah, cakar. Kontrol tambahan `menganga`, `nyala`, `goyang` |

## Sudah dibangun untuk video ini
| Aset | File | Kontrol | Shot |
|---|---|---|---|
| `PROP_BelSekolah` (`BEL_Root`) | `assets/props/PROP_BelSekolah.blend` | `gigit` 0–3, `getar` | S01–S03, S27 |
| `PROP_BautBel` (`BAUT_Root`) | sama | – | S04, S15 |
| `PROP_BelSerpihan` (`SERPIHAN_Root`) | sama | `sebar` 0–1 | S01, S03, S27 |
| `PROP_BelDudukan` (`DUDUKAN_Root`) | sama | – | S01–S04 |
| `CHR_KepsekMini_JULE` / `_ASEP` / `_ABEL` (`KEPSEK_<X>_Root`) | `assets/chr_kepsek_mini/CHR_KepsekMini.blend` | `cangkok`, `tumbuh`, `bunyi`, `lipat`, `tunjuk`, `hidung`, `telinga`, `mouth_open`, `lotot`, `kedip`, `geleng`, `angguk`, `kopiah`, `batu`, `baterai` | S05–S26 |
| `CHR_KepsekAsli` (`KEPSEK_ASLI_Root`) | `assets/chr_kepsek_asli/CHR_KepsekAsli.blend` | kontrol wajah dan tangan versi mini, plus `duduk`, `nasihat`, `jempol`, `gebrak`, `pegang`, `robek`, `gorengan`, `bel` (0) | S19–S20, S22–S23, S25–S26 |
| Abel + perut (`ABEL_Root`) | `assets/chr_abel/CHR_Abel_Perut.blend` | `perut` 0–1, `perut_goyang` 0–1 | semua shot Abel; membesar S11–S18 |
| `CHR_Ayam_SMP`, `CHR_Ayam_KAMPUNG` (`AYAM_<X>_Root`) | `assets/chr_ayam/CHR_AyamJago.blend` | `siap`, `panco` −1..1, `ngotot`, `kokok`, `sorak`, `tepuk`, `menoleh`, `marah`, `kedip` | S22–S23 |
| `PROP_MejaPanco`, `PROP_PialaRaksasa`, `PROP_Medali`, `PROP_BuluAyam`, `PROP_MapData` (`MAP_Root`) | `assets/props/PROP_Prestasi.blend` | `balik` 0–3 | S21–S23 |
| `SET_RuangKepsek` (`RUANG_Root`) | `assets/sets/SET_RuangKepsek.blend` | `bersorak` 0–1 | S20–S23 |
| `PROP_JamDinding` (`JAM_Root`), dua muka | `assets/props/PROP_KecilKelas.blend` | `menit` (425 = 07.05), `detik` | S02 |
| `PROP_Komik` (`KOMIK_Root`) | sama | `buka` | S07 |
| `PROP_KartuNilai` "8,5" (`NILAI_Root`) | sama | – | S13 |
| `PROP_Tas_MERAH` / `_BIRU` / `_KUNING` (`TAS_<X>_Root`) | sama | `ayun` | S08, S19 |
| `PROP_Gorengan` (`GORENGAN_Root`) | sama | `sebar` 0–1 | S19 |
| `PROP_Penghapus` (`PENGHAPUS_Root`) | sama | `geser`, `ngambek` | S24 |
| `PROP_TulisanPapan` (`TULISAN_Root`) | sama | – | S25 |
| `PROP_PiringKabel` (`PIRING_Root`) | `assets/props/PROP_KecilAlat.blend` | – | S09 |
| `PROP_TabungOksigen` (`OKSIGEN_Root`; sungkup = `OKSIGEN_Ujung`) | sama | `isi`, `goyang` | S12–S13 |
| `PROP_MaskerSelam` (`MASKER_Root`) | sama | `uap`, `kembang` | S13 |
| `PROP_HP` (`HP_Root`) | sama | `geser` 0–3, `nyala`, `portal`, `getar` | S26–S27 |
| `PROP_Proyektor`, `PROP_LayarProyektor` (`LAYAR_Root`) | sama | `nyala`, `geser` | S26 |
| `PROP_Sumpit` (`SUMPIT_Root`, `SUMPIT_Ujung`) | sama | `jepit` | S27 |

- Memasang ke kepala tokoh: `kepsek_api.pasang("ABEL")` di `scripts/kepsek_api.py`. Pose tangan (`lipat`, `telinga`, `bunyi`, `tunjuk`, `hidung`) saling dijumlahkan: untuk satu tangan, turunkan pose lama saat menaikkan yang baru.
- Adegan tumbuh S05 (permintaan pemilik channel, 28 Des 2026): `kepsek_api.cangkok("ABEL", f0, f1)`. Kepala sekolahnya sendiri yang keluar dari bungkus cangkok di ubun-ubun, bertahap seperti timelapse; **bukan** pohon. Contoh pakainya di `scripts/pratinjau_s05.py`.
- Bangun ulang: `sh scripts/run.sh build_bel` dan `sh scripts/run.sh build_kepsek_mini`. Pratinjau: `sh scripts/run.sh qa_aset bel|mini|trio a|trio b`, hasilnya di `qa/`.
- Kepala sekolah asli dibuat dari skrip yang sama dengan versi mini (keputusan pemilik channel, 28 Des 2026), jadi wajahnya sama. Bangun: `sh scripts/run.sh build_kepsek_mini asli`. `CHR_teacher` tidak dipakai lagi.
- Panco: dua ayam berhadapan berjarak 0,60 m (root di x ±0,30, `rotation_z` ±90°), `siap` 1, dan nilai `panco` lawan selalu kebalikannya. Di S23 ayam SMP berdiri di meja, (−.55, .70, .76) diputar 55°, supaya `tepuk` sampai ke bahu.
- Kepsek duduk: root di (0, 1.05, 0), `duduk` 1. Surat dirobek: naikkan `robek` sambil menurunkan `pegang`.
- Library `CHR_Seri.blend` tidak diubah; Abel di video ini adalah salinan.
- Skrip aset baru: `build_abel_perut`, `build_ayam`, `build_prestasi`, `build_ruang_kepsek`; pratinjau `qa_aset perut|asli|ayam|prestasi|ruang`.
- Masker selam: `kepsek_api.pasang_masker("STU01")`, dicek pada satu siswa dan satu siswi berambut panjang.
- Selang oksigen mengikuti `OKSIGEN_Ujung`; gerakkan empty itu, bukan selangnya.
- HP dan layar proyektor memakai gambar yang sama (`scripts/gambar_layar.py`, gambar sendiri); beri keyframe `geser` yang sama di keduanya.
- Menjepit bel dengan sumpit: bel diputar 90° terhadap arah sumpit, `jepit` ±0,55 (contoh di `qa_aset alat`).
- Papan di set kelas adalah whiteboard, jadi tulisan dan penghapusnya versi spidol, bukan kapur.
- Bangun: `build_kecil_kelas`, `build_kecil_alat`; pratinjau `qa_aset kelas|alat|masker`; periksa mie ayam `cek_mie_ayam`, `cek_mie_gambar`.

## Harus dibuat
Tidak ada lagi. Langkah berikutnya menyusun adegan.
