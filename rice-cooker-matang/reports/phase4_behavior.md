# Phase 4 — Behaviour & effects

Status: **selesai, menunggu persetujuan.** Belum ada tracer listrik (Phase 5), kamera shot (Phase 7), render final, VO, atau CapCut.

## Controller masak (`scripts/rc_behavior.py`)
Satu input `CTRL_Cook["cook_t"]` (0–1, waktu cerita). Semua keadaan diturunkan dari situ, sehingga sebab-akibat sama di semua shot (C1–C4):

| Turunan | Rumus ringkas | Arti |
|---|---|---|
| water_level | 1 → 0 antara t=0,10 dan 0,75 | air diserap beras + jadi uap |
| rice_swell | 0 → 1 antara t=0,10 dan 0,70 | beras mengembang |
| boil / steam | naik di 0,05–0,15, padam saat air habis | gelembung dan uap |
| temp | 0,2 → **0,6 tertahan selama ada air** → 1,0 di t=0,85 | skala tampilan panas, bukan derajat |
| attached | 1 sampai t=0,855, lalu 0 | magnet lepas → tuas naik, pemanas mati, lampu hangat |

`RB.wire(ctrl)` menyambungkan otomatis semua root aset yang ada di file shot (FOOD, STEAM, SENS, RC tuas/lampu, HEAT glow, MICRO, GRAIN) dan menambahkan **overlay warna panas** non-destruktif ke material panci, bidang potong panci, pelat pemanas, tutup sensor, dan logam khusus. File aset sumber tidak diubah. Semua driver memakai ekspresi "simple" Blender (diuji), jadi render headless jalan tanpa Python auto-exec.

## Aset baru
| File | Root | Isi | Shot |
|---|---|---|---|
| `water_rice.blend` | `FOOD_Root` | kolom air transparan (permukaan beriak), bed beras (raw → matang: lebih putih, glossy, SSS), 1.100 butir di permukaan dengan shape key "Swollen", 36 gelembung didih berulang, warna bidang potong sendiri (air biru, beras krem) | 04, 05, 07, 09, 10, 18 |
| `steam_fx.blend` | `STEAM_Root` | 16 gumpalan uap dari ventilasi + 14 di dalam panci yang mengalir ke ventilasi; tepi lembut (fresnel^2,5), tanpa volumetrik | 01, 03, 04, 09 |
| `micro_water_set.blend` | `MICRO_Root` | set skala besar (bergaya, ~1 m = 1 mm): dasar panci berlubang mikro, 18 titik lahir gelembung (tumbuh → lepas → naik), partikel melayang untuk kedalaman, box air bergradasi | 06 |
| `rice_grain_macro_set.blend` | `GRAIN_Root` | 9 butir beras besar (~×10) yang mengembang, permukaan air yang turun | 08 |

## Uji (`scripts/test_behavior.py` → `reports/phase4_behavior_test.json`)
- 12 sampel t: nilai di root aset yang terhubung = rumus controller → **0 error**. Tuas, glow, dan lampu ikut `attached`.
- Urutan sebab: air habis di t=0,75 **sebelum** magnet lepas di t=0,855; temp tertahan maksimal 0,6 selama masih ada air dan mencapai 1,0 saat lepas.
- Magnet turun 54,5 → 45,5 mm (9 mm) saat lepas.
- Gelembung dan uap deterministik per frame (scrub 17 → 63 → 17 identik).
- Reopen headless 4 aset baru: scrub-deterministik True, 0 mesh tanpa material.
- `validate_manifest.py --check-hashes`: 0 error.

## Masalah yang ditemukan dan diperbaiki
- `bmesh.ops.create_uvsphere` mengembalikan semua vertex di bmesh → transformasi 1.100 butir jadi O(n²) dan build macet lebih dari 10 menit. Ketemu lewat `faulthandler`, diganti generator ellipsoid sendiri → build 4 detik.
- Boolean cutaway dihitung ulang setiap kali objek ditambah → modifier kini mulai nonaktif (driver yang menyalakan).
- Nama solver Boolean di 5.2: `FLOAT/EXACT/MANIFOLD` (bukan `FAST`).
- Set mikro: dasar box air berimpit dengan lantai (z-fighting) → box diturunkan; lantai diperlebar; gelembung tampak seperti donat → isi gelembung diberi opasitas minimum.
- Warna panas dasar panci tidak terlihat di penampang karena bidang potong memakai material pemotong → overlay juga dipasang di material bidang potong panci/pemanas.
- Kontras panas: dataran mendidih dibuat samar, setelah air habis kuat.
- Catatan proses: membaca nilai driver dari Python harus didahului `update_tag()` + `view_layer.update()`. Log STATE di preview pertama salah karena hal ini; render-nya tetap benar.

## Masih terbuka
- Warna panas di AgX terlihat salmon/merah muda, bukan oranye panas. Saturasi dituning bersama pencahayaan di Phase 7.
- Butir beras raw vs matang beda warnanya halus; bentuk mengembangnya yang paling terbaca.
- Bed beras di penampang terlihat sebagai massa putih rata. Bisa ditambah tekstur butir di bidang potong kalau SHOT_05/10 terasa datar.
- Tracer listrik skematis untuk SHOT_16 → Phase 5.
