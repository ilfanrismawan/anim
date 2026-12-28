# Aset 3D: "Jangan Pernah Maneh Ngecas HP di Pusar"

Konvensi: Blender 5.2, meter, Z atas, depan ke -Y (kecuali kucing: kepala ke +X), clay/stylized, Eevee 60 fps.
Semua tulisan generik, tanpa logo merek/aplikasi/operator. Helper `scripts/char_lib.py`, `polish_lib.py`, `backdrop_lib.py` disalin dari proyek ban stum.
Ringkasan visual: `qa/RINGKASAN_ASET.png`.

## Dibuat 19 Des 2026

| Aset | File | Storyboard | Kontrol | QA |
|---|---|---|---|---|
| Jule blonde versi pusar (tanpa headset, jepit pink, empty `JULE_Pusar`) | `assets/chr_jule/CHR_Jule_Pusar.blend` | S01–S12 | `JULE_Root`: `glow` (badan berpendar pink kecoklatan), `sein_L` / `sein_R` (mata oranye). Pose & ekspresi lewat `scripts/jule_api.py` | `qa/chr_jule/` |
| Kucing (dari bulu-kuduk) + kacamata hitam + seragam | `assets/chr_pendukung/CHR_Pendukung.blend`, `CHR_cat` | S05–S08, S10 | `CAT_Root`: `puff` (shock), `loaf` (tidur), `look_x`, `blink`. Sub-collection `CAT_Kacamata`, `CAT_Seragam` (default sembunyi) | `qa/chr_pendukung/` |
| Pak RT (peci + sarung) / tetangga | sama, `CHR_bapak` (dari pocong-ketuk-panto) | S06 | rig `BPK_Rig` + kontrol wajah `BPK_Root` | `06_pakrt_ibu` |
| Ibu-ibu / tetangga | sama, `CHR_ibu` | S06, S09 | rig `IBU_Rig` + `IBU_Root` | `06_pakrt_ibu` |
| HP + layar | `assets/props_jule/PROP_Jule.blend`, `PROP_HP` | semua | ganti gambar node `LayarHP` (material `Layar_HP`): `hp_001` `hp_002` `hp_003` `hp_006` `hp_012` `hp_047` `hp_088` `hp_099` `hp_min3` `hp_saver` `hp_live` `hp_100_kemarin` | `02`, `03` |
| Kabel pusar + cincin cahaya + percikan | sama, `PROP_KabelPusar` | S01, S04–S07, S12 | `PROPS_Root`: `glow`, `spark`, `colok` (0 lepas, 1 tertancap). Kurva `KabelPusar_Kurva` diedit per shot. Tempel ke Jule: `jule_api.attach_kabel()` | `04`, `05` |
| Tiga charger salah (jadul, laptop, sikat gigi listrik) | sama, `PROP_Charger3` | S04 | – | `06` |
| Nota servis "BAYAR: 10 GB (kuota malam)" | sama, `PROP_Nota` | S11 | – | `07` |
| Jam digital | sama, `PROP_JamDinding` | S04, S05, S12 | ganti gambar node `LayarJam`: `jam_2359` / `jam_0000` / `jam_0700` | `08` |
| Gelembung voice note | sama, `PROP_VoiceNote` | S07 | `wave` (tinggi gelombang), `gelembung` (0 kempis, 1 penuh) | `09` |
| X-ray rusuk → sel baterai + globe mini | sama, `FX_XrayBaterai` | S02 | `baterai` (0 tulang, 1 baterai), `globe_spin` | `10`, `11` |
| Dapur malam + kulkas | `assets/sets_jule/SET_Interior_Jule.blend`, `ENV_Dapur` | S08 | `INTERIOR_Root`: `lampu_dapur`, `pintu_kulkas` | `qa/sets_jule/01–03` |
| Meja tukang servis | sama, `ENV_MejaServis` (x 8) | S11 | `lampu_meja` | `04`, `05` |
| Konter pulsa pagi + trotoar + jalan | `assets/sets_jule/SET_Konter.blend` | S09 | `KONTER_Root`: `lampu_etalase` | `01_konter_*`, `04_papan` |

## Dipakai langsung dari proyek lain (belum disalin)

| Aset | Sumber | Storyboard |
|---|---|---|
| Kamar remaja (kasur, jendela, laci) | `video/begadang-subuh/assets/SET_kamar_gamer.blend` | S01–S07, S12 |
| Kelas + teman sekelas | `video/kalo-maneh-hamil-ban-stum/assets/env_sekolah/ENV_Sekolah.blend` (`ENV_Kelas`) + `CHR_kid` | S10 |
| Rice cooker (normal + versi mini untuk kucing) | `video/rice-cooker-matang/assets/rice_cooker_body.blend` | S06 |
| Abel Gehu (cameo membawa charger Jule) | `video/kalo-maneh-hamil-ban-stum/assets/gehu_toge/SET_PohonToge_AbelGehu.blend` | S04 |
| Ban stum (cameo antrean) | `video/kalo-maneh-hamil-ban-stum/assets/ban_stum/PROP_BanStum.blend` | S06 |

## Catatan & batasan yang diketahui
- Pose `duduk_bersila` membuat kaki menembus rok panjang Jule. Untuk S03, sembunyikan dengan sudut kamera atau selimut, atau pakai pose `sit` di tepi kasur.
- Pintu kulkas (`pintu_kulkas`) belum terlihat membuka di render QA; storyboard tidak membutuhkannya.
- Tenda hajatan kecil dan dispenser/kipas antrean tetangga belum dibuat; cukup props sederhana saat menyusun scene S06.
- Kabel di karakter diskalakan 2,2× (`jule_api.attach_kabel`) supaya terbaca pada proporsi chibi.

## Build ulang

```powershell
python scripts/paint_jule.py
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' -b --factory-startup --python-exit-code 1 -P scripts/build_props_jule.py
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' -b --factory-startup --python-exit-code 1 -P scripts/build_set_interior.py
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' -b --factory-startup --python-exit-code 1 -P scripts/build_set_konter.py
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' -b --factory-startup --python-exit-code 1 -P scripts/build_jule_chr.py
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' -b --factory-startup --python-exit-code 1 -P scripts/build_pendukung.py
```

QA: `scripts/render_qa.py` (props & set, `-b <file>.blend -P`), `scripts/render_qa_jule.py`, `scripts/render_qa_pendukung.py`, lalu `sh scripts/sheet.sh qa/<folder> qa/<sheet>.png`.
