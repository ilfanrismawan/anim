# Aset — Satelit SOS (fase 2, aset dasar)

> **Pakai versi `*_v2.blend` untuk shot.** Versi ini hasil polish/detailing: nama, kontrol dan anchor sama, dan uji kontrol identik dengan v1. Lihat `reports/polish_summary.md` dan `previews/polish_contact_sheet.jpg`. File v1 di bawah disimpan sebagai referensi.

Semua aset dibangun ulang secara deterministik dari `scripts/build_*.py` (Blender 5.2.3, Eevee). Pratinjau ada di `previews/assets/`, contact sheet di `previews/asset_contact_sheet.jpg`, dan hasil validasi buka-ulang di `reports/asset_validation.json` (7/7 PASS).

Path Blender: `C:\Users\user\AppData\Local\Programs\Blender\blender-5.2.3-windows-x64\blender.exe`. Path lama `Blender 5.3` di skrip proyek crash detection sudah tidak ada.

| File | Isi | Shot |
|---|---|---|
| `env_mountain.blend` | Gunung, lembah, ±800 pinus (instance), batu besar, langit sore→malam dengan bintang, titik satelit | 01–04, 07–09, 18 |
| `char_hiker.blend` | Pendaki low-poly dengan rig; pose: berdiri, pegang HP, duduk, menoleh (animasi 60 frame) | 01–04, 07–09, 18 |
| `char_operator.blend` | Petugas dengan headset; pose duduk di meja | 15 (lewat `relay_room`) |
| `relay_room.blend` | Ruang petugas: 3 meja, monitor, layar dinding, petugas duduk; balon pesan muncul di monitor | 15 |
| `space_set.blend` | Bumi bergaya (Indonesia, Asia Tenggara dan Australia digambar tangan), awan, atmosfer, satelit generik di orbit | 05, 06, 11, 17 |
| `fx_concepts.blend` | Penampang penghalang (langit terbuka/pohon/bukit/gedung + sinar), pipa sempit, 3 balon pesan → 1, ikon lokasi/ketinggian/baterai | 10, 11, 13, 14 |
| `phone_ui_sos.blend` | Layar HP ikon saja: tanpa sinyal, panduan arah, tersambung, kuesioner, mengirim, terkirim | 02–04, 07–09, 12, 16, 18 |

Model HP memakai ulang `video/iphone-crash-detection/assets/phone_exterior_v2.blend` (append, sumber tidak diubah; hash di manifest).

## Cara pakai di scene shot
- Append **collection** yang tercantum, bukan `PREVIEW_*`.
- HP di tangan: beri `PHONE_Root` constraint Copy Transforms ke `ANCHOR_PhoneGrip`, lalu parent `PHONEUI_SOS_Root` ke `PHONE_Root`.
- Bumi: lokasi pendaki baru kena siang kalau `earth_spin` ≈ 190.
- Semua kontrol berupa custom property di objek `*_Root` (lihat docstring tiap skrip dan `asset_manifest.json`).

## Batas kejujuran visual
- Satelit generik, bukan desain operator mana pun. Ukuran, jarak dan orbit tidak sesuai skala.
- Garis pantai disederhanakan supaya mudah dikenali, bukan peta akurat. Daratan di luar Asia Tenggara/Australia adalah noise prosedural.
- Sinar, pipa dan balon pesan adalah metafora (klaim sos-03, sos-06, sos-08, sos-09). Gelombang radio sebenarnya tidak terlihat.
- UI layar adalah ilustrasi ikon. Tidak meniru UI Apple dan tidak ada teks atau logo.
- Tidak ada objek teks di file mana pun. Overlay editorial dibuat di CapCut.

## Perbaikan di tingkat shot (aset tidak diubah) — 2026-11-19
Kolom "Shot" di atas diselaraskan dengan skrip `scripts/stage_shot_*.py`. Hash semua file `*_v2.blend` masih sama dengan manifest. Perbaikan berikut ada di skrip shot, bukan di file aset; detail dan masalah yang belum dibereskan ada di `asset_manifest.json` (`shot_overrides`, `known_issues`).
- `env_mountain`: jalur setapak dibangun ulang menempel tanah (SHOT_09, 18); warna tanah jalur digelapkan di SHOT_18.
- `space_set`: orbit satelit diatur per shot (ZXY, bayangan awan/satelit mati; SHOT_17 inklinasi 16° agar melintas di atas Indonesia, ilustrasi). Perlu v3 agar perbaikan ini masuk ke aset.
- `phone_ui_sos`: `Mat_Grey` terbakar putih di layar kuesioner; SHOT_12 memakai tinta gelap untuk garis pertanyaan dan jempol buatan shot.
- `relay_room`: SHOT_15 menyembunyikan isi monitor utama saat balon pesan muncul.
- `fx_concepts`: `FXB_Root.block_flash` belum punya driver (tidak berefek).

Media di luar Blender (VO final, musik dan SFX dari pustaka CapCut) tercatat di `asset_manifest.json` → `external_media`.
