# Aset 3D: "Kalo Maneh Hamil Ban Stum"

Konvensi sama dengan proyek mie ayam: Blender 5.2, meter, Z atas, wajah/hero ke -Y, clay/stylized, 60 fps Eevee. Helper: `scripts/char_lib.py`, disalin dari `video/ketika-maneh-jadi-mie-ayam/scripts/` dengan tambahan `OUT.mkdir`. Semua aset fiktif dan tanpa logo merek. Tulisan hanya ada di layar HP, buku PR, dan spanduk.

## Sudah dibuat (18 Des 2026)

| Aset | File | Dipakai di baris | Kontrol (custom property root) | QA |
|---|---|---|---|---|
| Ban stum bayi (silinder setum kuning-baja, wajah bayi, dot) | `assets/ban_stum/PROP_BanStum.blend` | 1–13 (jangkar kamera) | `roll` (1 = satu putaran), `blink`, `cry` (mulut terbuka + air mata), `look_x`, `dot` (dot bayi), `squash` (− gepeng, + melar; pivot di tanah) | `qa/ban_stum/sheet.png` |
| Dajjal bocil (anak SD kartun bermata satu, tas ransel) | `assets/dajjal_bocil/CHR_Dajjal_Bocil.blend` | 4–6 | `blink`, `grin`, `look_x`, `look_y`. Pose: `POSE_Netral`, `POSE_Dorong` (mendorong ban stum), `POSE_Gandeng` (tangan diangkat untuk digandeng Kunti/Sundel) | `qa/dajjal_bocil/sheet_turnaround.png`, `sheet_face.png` |
| Abel Gehu (gehu hidup, rambut toge) | `assets/gehu_toge/SET_PohonToge_AbelGehu.blend`, collection `CHR_AbelGehu` | 3 | `wave` (melambai), `smile`, `blink` | `qa/gehu_toge/sheet_abel.png` |
| Pohon toge raksasa (±4,2 m) | collection `ENV_PohonToge` (file yang sama) | 3–5 | `sway` (−1..1, pucuk bergoyang) | `qa/gehu_toge/sheet_set.png` |
| Rumah Abel (rumah genteng, pagar, pot) | collection `ENV_RumahAbel` (file yang sama) | 3 | – | `qa/gehu_toge/03_rumah.png` |
| Maneh hamil ban stum (tokoh mie ayam ep.1) | `assets/maneh_hamil/CHR_MieAyam_Hamil.blend` (salinan; sumber ep.1 tidak diubah) | 1–2, 13 | semua kontrol `MIE_Root` lama + **`hamil`** (1 = perut silinder ban stum, 0 = kempes setelah ban stum gugur). Pakai `POSE_Panik` untuk kaget | `qa/maneh_hamil/sheet.png` |
| HP damkar 113, HP top global damkar, HP menfess sekolah | `assets/sekolah_props/SET_Props_BanStum.blend`, collection `PROP_HP_Damkar/TopGlobal/Menfess` | 2, 10, 11 | layar bertekstur + emisi (generik, tanpa logo) | `qa/sekolah_props/02_hp.png` |
| Buku PR matematika | collection `PROP_BukuPR` | 6 | `gepeng` (digilas ban stum) | `03_buku`, `04_buku_gepeng` |
| Bel sekolah = guru BK (kacamata, kumis, kartu ID) | collection `CHR_BelGuruBK` | 7 | `marah` (alis), `dentang` (palu berayun + gelombang suara, −1..1) | `05_bel`, `06_bel_dentang` |
| Seblak pel + genangan kuah | collection `PROP_SeblakPel` | 12 | – | `07_seblak` |
| Cilok berhelm damkar (pegang HP top global, selang kuah) | collection `CHR_Cilok` | 9–10 | `semprot`, `cilok_senyum` | `08_cilok`, `09_cilok_semprot` |
| Gerobak cilok | collection `PROP_GerobakCilok` | 9 | – | `10_gerobak` |
| Sapi minum teh di bangku kantin | collection `CHR_SapiTeh` | 8 | `seruput` (mata merem, cangkir naik) | `11_sapi`, `12_sapi_seruput` |
| Set sekolah: halaman, gedung 2 lantai, gerbang + spanduk class meeting, bendera merah putih, net voli | `assets/env_sekolah/ENV_Sekolah.blend`, collection `ENV_DepanSekolah` | 4–7 | `angin` (bendera & spanduk berkibar) | `qa/env_sekolah/sheet.png` |
| Kelas (papan tulis, 6 meja murid, meja guru) | collection `ENV_Kelas` (x +25) | 6, 12 | – | `03_kelas` |
| Kantin (konter, toples kerupuk, kompor, ceret) | collection `ENV_Kantin` (x −25) | 8 | – | `04_kantin` |
| Kunti Baddie | `../ketika-maneh-jadi-mie-ayam/assets/kunti_baddie/CHR_Kunti_Baddie.blend` | 4–5 | lihat `KUNTI_BADDIE_DESIGN.md` | – |
| Sundel Baddie | `../ketika-maneh-jadi-mie-ayam/assets/sundel_baddie/` | 4–5 | lihat `SUNDEL_BADDIE_DESIGN.md` | – |

Catatan desain Dajjal bocil: tidak ada tulisan atau simbol agama apa pun, termasuk di dahi. Wajahnya dibuat lucu (pipi merona, senyum anak), dan mata tunggalnya berwarna coklat biasa supaya tidak menjadi sosok seram.

## Build ulang

```powershell
python scripts/paint_props.py
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' -b --factory-startup --python-exit-code 1 -P scripts/build_ban_stum.py
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' -b --factory-startup --python-exit-code 1 -P scripts/build_dajjal_bocil.py
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' -b --factory-startup --python-exit-code 1 -P scripts/build_gehu_toge.py
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' -b --factory-startup --python-exit-code 1 -P scripts/build_maneh_hamil.py
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' -b --factory-startup --python-exit-code 1 -P scripts/build_props_sekolah.py
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' -b --factory-startup --python-exit-code 1 -P scripts/build_env_sekolah.py
```

Render QA: `blender -b <aset>.blend --python-exit-code 1 -P scripts/render_qa.py -- [nama view]`. Hasilnya di `qa/<folder aset>/`.

## Status
Semua aset untuk baris 1–14 sudah ada (18 Des 2026). Guru BK sebelum berubah bisa memakai ulang tokoh PNS dari `../ketika-maneh-jadi-mie-ayam/assets/pns_streamer/`. Perubahan guru menjadi bel dilakukan di scene: kumis dan kacamata bel sama dengan wajah guru, lalu ditutup "puff" atau dengan skala silang.

Batas saat ini:
- Semprotan cilok masih berupa butiran kuah, bukan simulasi cairan.
- Toples kantin berupa kaca semi-transparan.
- Papan nama sekolah dan papan menu sengaja polos.

## Polishing (18 Des 2026)
- `scripts/polish_lib.py` dipanggil otomatis oleh `finish()` di `char_lib.py` (matikan dengan `char_lib.POLISH = False`). Fungsinya memberi material prosedural sesuai nama material:
  - serat kayu, genteng bata, nat keramik
  - dinding dengan noda dan kotoran di bagian bawah, beton dengan sambungan
  - cat yang terkelupas sampai ke logam, logam dengan goresan
  - tenunan kain, pori-pori gorengan, serat batang toge, bulu sapi
  - plastik dengan lecet, daun, kulit batang pohon
  - AO (bayangan kotoran) di sudut-sudut

  Material mata, layar, kaca, kain bertekstur gambar, dan emisi tidak diubah.
- Detail geometri yang ditambahkan:
  - **Sekolah:** pilaster, ambang dan lintel jendela, 2 AC beserta pipanya, jam dinding, papan ruang, talang dan pipa turun, bubungan, bak tanaman berisi semak, 2 pohon, tong sampah 3 warna, bangku, selokan berjeruji, lampu pilar gerbang, petak rumput.
  - **Kelas:** gorden, papan gabus berisi kertas, poster, lemari buku, jam, baki spidol, laci meja, buku, botol, kotak pensil, tas di kursi, tong sampah, sapu ijuk, perlengkapan meja guru.
  - **Kantin:** renceng sachet, papan menu bergaris, tabung gas 3 kg dengan selang, rak botol, lampu bohlam, meja dan kursi plastik, kotak es, krat botol.
  - **Rumah Abel:** undakan, keset, sandal jepit, lampu teras, meteran listrik, teralis, talang, rumput. Pohon toge mendapat gundukan tanah, toge rontok, dan kepala toge yang lebih halus (subsurf).
  - **Prop:** sekrup dan pipa kabel di papan bel, motif bibir mangkok di pel seblak, remahan seblak di genangan, kantong plastik, botol saus/kecap, dan tusuk bambu di gerobak. Sapi mendapat ekor, piring gorengan, tisu, dan botol sambal.

## Latar belakang / environment (19 Des 2026)
Library baru `scripts/backdrop_lib.py` dipakai oleh `build_env_sekolah.py` dan `build_gehu_toge.py`. Benda yang jauh diberi kabut ke warna cakrawala supaya ada kedalaman.
- **Langit:** world `BG_Langit_Siang` dan `BG_Langit_Sore` berisi gradien dan awan prosedural. Set sekolah memakai siang, set rumah Abel memakai sore. Kalau mau ganti, pilih world lain di panel World. Saat collection di-append ke scene shot, **append juga world-nya**, karena world tidak ikut collection.
- **Sekolah (collection `ENV_Latar`):** tanah luas, jalan aspal 2 lajur dengan marka, trotoar paving, kanstin hitam-putih, tiang listrik dengan kabel melendut, tembok pembatas, rumah tetangga di kiri-kanan dan di seberang jalan, kelapa dan pohon yang menyembul di atas atap, tandon, 2 lapis kampung berkabut, menara BTS, gunung, awan 3D.
- **Kelas:** ruang diperpanjang ke arah kamera (lantai dan dinding sampai y -7,5). Ditambah plafon dengan 6 lampu TL dan kipas angin, jendela kaca tembus pandang di kiri (5 buah, dengan gorden), dinding kanan dengan pintu dan 3 jendela ke koridor beratap. Di luar ada semak, pohon, pisang, kelapa, tembok, dan rumah.
- **Kantin:** lantai diperpanjang, atap asbes dengan kasau kayu, sisi kanan terbuka dengan pilar dan tembok rendah, halaman samping berisi pohon, pisang, semak, dan tembok.
- **Lampu ruangan ikut di set:** `Kelas_CahayaTL` ×6, `Kelas_CahayaIsi`, `Kantin_CahayaIsi`, `Kantin_CahayaBohlam`. Interior jadi tidak biru oleh langit.
- **Rumah Abel (collection `ENV_LatarKampung`):** gang cor dengan selokan, tiang listrik dengan kabel, 6 rumah tetangga (sebagian 2 lantai), tembok pembatas, kebun belakang (pisang, kelapa, pohon bulat), tandon biru, kampung berlapis, menara BTS, gunung, awan.
- **QA:** `render_qa.py` memakai langit dan matahari bawaan set kalau ada, dengan opsi `--siang` dan `--sore`. View baru: `06_kelas_jendela`, `07_kelas_koridor`, `08_kantin_luar`, `09_depan_lebar`, `07_kampung_lebar`.
- **Ukuran:** set sekolah 454 objek, sekitar 105 ribu poligon. Set rumah Abel 145 objek, sekitar 76 ribu poligon.

## Catatan naskah v2 (19 Des 2026)
Nomor baris di tabel atas mengikuti naskah v1. Di v2 ada baris baru dan urutan yang bergeser: kalimat Arab sekarang baris 5, INNAMAA baris 8, juara balap karung baris 9. Pemetaan aset per beat yang berlaku ada di `storyboard.md` (bagian "Beat" dan "Aset yang belum ada"). Aset yang belum ada:
- maneh: `POSE_Lari` dan `POSE_Peluk`
- prop: karung balap, pita finis, piala
- efek: konfeti
- tekstur layar menfess v2

## Karakter v2: Abel Gehu baru & Sundel Baddie outfit baru (19 Des 2026)
- **Abel Gehu (baru)**: `scripts/build_abel.py` → `assets/abel/CHR_Abel.blend` (56 objek, ±36K poli). Cowok remaja Gen Z, gaya clay, tinggi ±1,62 m. Kaos kuning gehu dengan pita coklat "kulit gehu", bordir toge kecil, celana cargo selutut, kaus kaki putih, sandal jepit, kalung perak, dan gelang.
  - Gehu hidup yang lama (`ABEL_*` + `GEHU_Root`) di-*append* dari `SET_PohonToge_AbelGehu.blend` lalu ditempel ke tulang `hand.R`. Kontrol wave/smile/blink milik gehu tetap jalan. File set lama tidak diubah.
  - Kontrol `ABEL_Root`: blink, smile, mouth_open, brow_up, look_x, look_y.
  - Pose: POSE_Netral, POSE_Lambai, POSE_Pamer (menyodorkan gehu ke kamera), POSE_Pegang (default).
  - QA: `qa/abel/sheet_turnaround.png`, `sheet_pose.png`.
- **Sundel Baddie v2**: `scripts/build_sundel_v2.py` (+ salinan `sundel_face.py`, `sundel_poses.py`) → `assets/sundel_baddie_v2/CHR_Sundel_Baddie.blend` (86 objek, ±136K poli). Sundel versi ep. mie ayam **tidak diubah**.
  - Outfit dari referensi Pinterest (ref 3 + aksen ref 1/2): crop baby tee hitam bersablon pudar, cargo hitam super baggy, karet boxer putih kelihatan, sabuk bermata ayam, flanel kotak hitam-putih diikat di pinggang, sneaker putih chunky, topi hitam, headphone di leher, tas bahu studded, kalung berlapis.
  - Ciri sundel bolong dipertahankan: kulit pucat keunguan, rambut hitam sangat panjang yang menutupi lubang punggung, lubang dengan rusuk dan glow (sekarang di punggung bawah yang terbuka di antara crop tee dan celana), melati di telinga dan choker, mata hantu, senyum creepy, helm bogo.
  - Kontrol: `hair_reveal` membuka lubang, `skirt_sway` sekarang mengayunkan flanel.
  - QA: `qa/sundel_baddie_v2/sheet_turnaround.png` (panel 5 = lubang terbuka), `sheet_pose.png`.
- **Update 19 Des: lubang tembus.** Lubang sundel sekarang tembus dari punggung bawah sampai perut depan. Terowongannya `SUND_Hole_Cavity`, dengan tepi depan dan belakang `SUND_Hole_Rim`/`SUND_Hole_RimDepan`, dan sisa rusuk berupa potongan pendek di dinding terowongan. Pusar dihapus karena posisinya kini jadi lubang.
  - Saat rambut tertutup, dari depan lubang memperlihatkan helai rambut hitam di belakangnya. Saat `hair_reveal`=1, latar belakang terlihat tembus. `hole_glow` menyalakan bara merah di tengah terowongan.
  - QA: `qa/sundel_baddie_v2/sheet_bolong_tembus.png`.
- **Update 19 Des: celana Sundel v2.** Ujung celana dibuat miring: bagian depan berhenti di atas sneaker, sedangkan samping dan belakang menjuntai sampai tanah.

## Aset storyboard yang tadinya kurang (19 Des 2026)
- **Maneh:** `POSE_Lari` dan `POSE_Peluk` ditambahkan di `scripts/build_maneh_hamil.py` lewat helper pose `char_lib`. Pose default file tidak berubah. QA: `qa/maneh_hamil/sheet_pose_baru.png`.
- **Prop lomba:** `scripts/build_props_lomba.py` → `assets/lomba_props/SET_Props_Lomba.blend` (20 objek, ±10,7K poli). Isinya karung goni ×3 (`lompat_1/2/3`), pita finis + 2 tiang bambu (`putus`, `pita_kibar`), garis kapur, piala emas polos (`piala_kilau`), dan FX_Konfeti (`konfeti`). QA: `qa/lomba_props/sheet_a.png`, `sheet_b.png`.
- **Layar menfess v2:** `scripts/paint_props.py` sekarang menggambar 6 balasan "editan AI?". Props sekolah sudah dibangun ulang.
- **SET_bedroom:** dipakai ulang dari ketindihan, detail skalanya ada di `storyboard.md`.

## Aset naskah v3 (19 Des 2026)
- **Layar HP alarm DND:** `scripts/paint_props.py` → `hp_alarm_dnd.png`, ditambahkan sebagai HP ke-4 (`HP_AlarmDND`) di `SET_Props_BanStum.blend`.
- **Prop v3:** `scripts/build_props_v3.py` → `assets/props_v3/SET_Props_V3.blend` (96 objek, ±33K poli). Root `PROPSV3_Root`. Isinya:
  - Kalender sobek: `sobek`, dengan tekstur `kal_atas.png`/`kal_bawah.png` dari `paint_props.py`.
  - Panci seblak: `aduk`, `uap`.
  - 2 kostum cilok generik (topeng tutup panci + jubah terpal hijau): `jubah_kibar`.
  - Kaleng oli + sedotan.
  - Tank baja: `tank_roda`, ditambah sirene damkar opsional yang tersembunyi (`sirene`).
  - FX asap tipis: `asap`.
  - QA: `qa/props_v3/sheet_a.png`, `sheet_b.png`.
- **Maneh `POSE_DudukSantai`:** duduk selonjor bersandar, kaleng di tangan kanan. QA: `qa/maneh_hamil/10_duduk_santai.png`.
- **Update 19 Des, kkajhe & bulu.** Di `SET_Props_V3.blend` ditambahkan:
  - `KOSTUM_MuayThai_A`: sarung tinju, pra jiad, dan mongkhon untuk cilok A. Perlengkapan generik, bukan kemiripan Kkajhe sebagai orang nyata.
  - `PROP_RingTinjuMini`: ring 1,2 m.
  - `PROP_Bulu` ×3: bulu keriting dengan kontrol `melayang`.
  - QA: `qa/props_v3/sheet_c.png`.
- **Kkajhe & transformasi (19 Des):** `scripts/build_kkajhe.py` → `assets/kkajhe/CHR_Kkajhe_Doom.blend` (84 objek, ±50K poli). Root `KKJ_Root`. Isinya:
  - Kkajhe: rig `KKJ_Rig`, pose `KKJ_POSE_Kuda2`/`Netral`/`Menang`. Nama di sabuk celana. Kontrol `kkajhe_kostum` untuk memakai topeng tutup panci + tudung + jubah terpal.
  - Dr. Doom generik: rig `DOOM_Rig`.
  - Transformasi cilok: `berubah`, `puff`, `puff_hilang`, `kkajhe_muncul`.
  - QA: `qa/kkajhe/sheet_a.png`, `sheet_b.png`, `sheet_c_transformasi.png`.
  - `KOSTUM_MuayThai_A` di `SET_Props_V3.blend` tidak dipakai lagi (cilok sekarang berubah wujud, bukan memakai kostum).
  - Ring tinju ukuran penuh `RING_Pos` (x 8) ditambahkan di file yang sama: sisi dalam 4,8 m, panggung 0,55 m, tali setinggi pinggang–dada. QA: `qa/kkajhe/sheet_d_ring.png`.


## Revisi 19 Des (feedback pemilik: frame awal tidak terbaca hamil, guru BK tidak ada, stum terbaca barbel)
- **Ban stum v2 = mesin gilas jalan (setum) mini utuh** (`scripts/build_ban_stum.py` → `assets/ban_stum/PROP_BanStum.blend`, 72 objek). Terdiri dari drum baja depan dengan spatbor kuning dan strip hazard, badan mesin, panel wajah bayi di atas drum (mata, pipi, dot, air mata), kanopi dan atap, jok + setir, cerobong (`asap`), serta roda karet belakang. Root dan kontrolnya sama dengan v1 (`roll` memutar drum dan roda, `blink`, `cry`, `look_x`, `dot`, `squash`, plus `asap`), jadi blocking tidak perlu diubah. Depan menghadap -Y. Ukurannya ±0,66 × 0,46 × 0,80 m; di blocking dipakai skala 0,65 (0,38 saat keluar dari perut, 0,45 di meja dan saat mengikuti Dajjal). v1 (silinder) disimpan di `build_ban_stum_v1_silinder.py` / `PROP_BanStum_v1_silinder.blend`. QA: `qa/ban_stum/sheet_v2.png`.
- **Guru BK** (`scripts/build_guru_bk.py` → `assets/guru_bk/CHR_GuruBK.blend`, 45 objek, rig dari Abel). Pria paruh baya, botak tengah dengan uban, kacamata bulat hitam dan kumis tebal (sama dengan bel), seragam khaki generik tanpa logo, lanyard biru + kartu ID polos, celana panjang, pantofel. Kontrol `GBK_Root`: blink, smile, mouth_open, brow_up, look_x/y, `gembung`. Pose: `POSE_Marah` (default), `POSE_Tunjuk`, `POSE_Netral`. QA: `qa/guru_bk/sheet.png`.
- **Perut hamil maneh** diperbesar dan dibulatkan (`build_maneh_hamil.py`: ZC .69, RZ .175, D .235, sisi membulat).
- **Skala (revisi 19 Des, 3):** stum utuh dipakai ukuran asli, skala 3 (±2 × 1,4 × 2,4 m). Mulai S10 yang dipakai hanya ban: `PROP_BanStum_v1_silinder.blend` (drum berwajah, root `BANSTUM_Root` sama), skala 1,6 (Ø ±0,83 m). Di blocking: `ban(..., v=1)`.
