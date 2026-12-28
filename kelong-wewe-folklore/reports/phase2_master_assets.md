# Laporan Fase 2: Master assets (28 Nov 2026)

Status: **SELESAI, berhenti di gate Fase 2.** Belum ada aset mekanisme (mata/retina), FX, atau render shot.
Blender 5.2.3 LTS, Eevee. Semua aset dibangun oleh skrip di `scripts/` sehingga bisa dibangun ulang. Sumber dari proyek lain hanya dibaca atau disalin, tidak diubah (hash di `asset_manifest.json`).
Validasi: `validate_manifest.py --check-hashes` menghasilkan **0 error**. Ada 9 warning, tapi itu wajar: aset baru memang tidak punya hash sumber.
Preview: `previews/assets/phase2_overview.png` (ringkasan), ditambah gambar per aset di folder yang sama.

## Aset
| Aset | File | Dipakai di shot | Catatan |
|---|---|---|---|
| SET_gang_senja | assets/SET_gang_senja.blend | S01–S07, S14, S15, S19, S20 | 8 rumah genteng, gang 2,4 m, jemuran **merah**, pintu **biru** & **hijau**, lampu jalan (target portal match-cut), aren & pisang sebagai collection instance. `CTRL_Dusk["dusk"]` 0→1 mengatur langit, matahari, dan lampu. |
| SET_kebun_kuburan | assets/SET_kebun_kuburan.blend | S09, S10, S16–S18 | Basis disalin dari banaspati (kuburan, nisan, kabut, pohon). Air rawa disembunyikan, ditambah rumpun pisang yang diletakkan tepat di atas terrain (ray cast). `CTRL_TimeOfDay["time"]`: 0 = malam, 1 = pagi berkabut. |
| PROP_aren_palm | assets/PROP_aren_palm.blend | S06 | Kawung 10,5 m, ijuk, pelepah tegak. `ANCHOR_HideSpot` di pucuk. |
| PROP_banana_tree | assets/PROP_banana_tree.blend | S09, S16, S17 | `ANCHOR_SitSpot`. |
| PROP_bush | assets/PROP_bush.blend | S15, S19 | Bentuk gelap di ujung gang. |
| PROP_sandals | assets/PROP_sandals.blend | S07 | Sandal jepit anak. |
| PROP_panci_tampah | assets/PROP_panci_tampah.blend | S08, S16, S18 | Panci + pemukul, tampah anyaman, senter (spot light, `senter_power`). |
| CHR_kid_kelong | assets/CHR_kid_kelong.blend | hampir semua | Salinan CHR_kid ketindihan dengan **kaos merah** dan celana pendek, tanpa alas kaki (sandalnya tertinggal di S07). Rig & kontrol wajah tidak diubah. |
| CHR_villagers | assets/CHR_villagers.blend | S08, S16, S18 | 3 warga dari CHR_parent: bapak berpeci, ibu, pemuda. |
| CHR_parent | ketindihan/assets/CHR_parent.blend (read-only) | S02 | Ibu memanggil di pintu. |
| PROP_ball | astronaut-mikrogravitasi/assets/ball.blend (read-only) | S01, S04, S20 | |

**Keputusan:** `SET_house_exterior` dari ketindihan (rumah bergaya Barat dengan pagar kayu dan cerobong) **tidak dipakai**. Penggantinya rumah kampung di SET_gang_senja (`ANCHOR_ParentDoor`, `ANCHOR_HomeDoor`).

## Catatan untuk fase berikutnya
- **Fase 3 (mekanisme):** ASSET_eye_cutaway (S11, S14) dan ASSET_retina_cells (S12, S13).
- **Fase 4 (FX/perilaku):** FX_kelong_shadow, FX_light_particles, FX_flashlight_trails. Efek Purkinje dibuat lewat driver material: `MAT_Cloth_Red` dan `MAT_Kid_TeeRed` menggelap lebih dulu daripada `MAT_Door_Blue` dan `MAT_Plant_Green` (sudah ditandai `purkinje_role`).
- **Fase 7 (sinematografi), perlu dibenahi:**
  - Cahaya gang masih datar dan agak merah muda.
  - Pintu dan jendela hangat di S02 terlalu terang.
  - Kebun malam butuh senter warga sebagai cahaya utama.
  - Cakrawala terlihat di sudut atas shot udara S05.
- **Disk D: tinggal ~7,5 GB.** Render frame final Fase 9 butuh ruang. Kosongkan ruang sebelum render penuh.
