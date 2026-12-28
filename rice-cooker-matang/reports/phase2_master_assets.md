# Phase 2 — Master assets

Status: **selesai + revisi desain v2 + polish v1, menunggu persetujuan.** Belum ada sensor/mekanisme (Phase 3), air/beras/uap/warna panas (Phase 4), kamera shot, render final, VO, atau CapCut.

## Aset baru (Blender 5.2.3, Eevee, satuan meter, Z ke atas, depan = -Y)
| File | Root | Kontrol | Isi |
|---|---|---|---|
| `assets/rice_cooker_body.blend` | `RC_Root` | `lid_open`, `lever_down`, `lamp_cook`, `lamp_warm`, `cutaway`, `shell_alpha` | Badan Ø27,6 cm × 23 cm, tutup berengsel + ventilasi uap, panel depan dengan tuas dan 2 lampu, pegangan, kabel. Generik, tanpa merek/teks. |
| `assets/inner_pot.blend` | `POT_Root` | `cutaway` | Panci aluminium Ø20,8 cm × 14,2 cm, dinding 3,5 mm, 3 garis takaran air timbul. |
| `assets/heater_plate.blend` | `HEAT_Root` | `glow`, `cutaway`, `hole_cut` | Pelat pemanas Ø17,6 cm, elemen melingkar di bawah, lubang tengah Ø3,8 cm untuk sensor (`ANCHOR_SensorSeat`). |
| `assets/kitchen_set.blend` | `KIT_Root` | — | Meja dapur (tinggi 88 cm), lemari, dinding keramik prosedural, piring, centong, toples beras. `ANCHOR_CookerSpot`. |

- Semua bagian badan, panci, dan pemanas punya **cutaway non-destruktif** (Boolean berbasis driver; bidang potong otomatis berwarna krem `MAT_CutFace`). Mesh sumber tidak diubah.
- `shell_alpha` untuk shot X-ray (SHOT_05/20). `hole_cut` membuka pelat secara radial untuk SHOT_11.
- Tata letak bersama: lantai rongga z=0,050 → atas pelat z=0,062 → dasar panci z=0,063.
- Generator: `scripts/build_master_assets.py` (helper `scripts/rc_common.py`, disalin dari proyek astronot lalu ditambah `lathe`, `cutaway`, `make_cutter`, `drive_socket`, `anchor`).

## Aset reuse
- `Assets/02_human_hand.blend`: sudah diinspeksi (`reports/inspect_human_hand.json`), rig IK/FK jari telunjuk. Ukuran sekitar 4,3 unit → perlu skala sekitar 0,045 saat integrasi. File sumber tidak diubah; hash dicatat di manifest.
- Ditolak: `low_poly_living_room`, `loft_13_living_room_interior` (ruang tamu, bukan dapur).

## Validasi yang dijalankan
- Reopen headless tiap file (`scripts/verify_assets.py` → `reports/verify_*.json`): root tunggal, anchor ada, 0 mesh tanpa material, scrub frame deterministik **True** untuk keempatnya. Driver: body 23, pot 8, heater 9.
- `validate_manifest.py --check-hashes`: 0 error, 0 warning (setelah hash tangan ditambahkan).
- Look-dev Eevee 540×960 (`previews/phase2/`, ringkasan `contact_phase2.png`): hero lampu cook, panel lampu warm, tutup terbuka dari atas, penampang samping, makro dasar, lubang sensor, pemanas, dapur wide.

## Temuan dan perbaikan selama QA
- Shot dapur awalnya tanpa rice cooker (posisi anchor dibaca sebelum scene di-update) → diperbaiki di script preview.
- Pelat pemanas punya artefak shading → pelat dibuat flat-shaded; lathe lain memakai sharp-edge per sudut.
- Penampang awalnya tidak terbaca → bidang potong diberi material krem lewat Boolean `material_mode=TRANSFER`.
- Elemen pemanas tadinya terkubur di dalam pelat → dipindah ke sisi bawah supaya terlihat di penampang.

## Masih terbuka (bukan blocker Phase 2) — *v1, sudah ditangani di bagian revisi v2 di bawah*
- `05_cutaway_bottom_macro` belum enak dibaca. Framing makro baru ditentukan setelah sensor ada (Phase 3) dan kamera shot (Phase 7).
- Lampu cook di wide shot agak redup. Kekuatan emisi dituning di Phase 6/7.
- Garis nat keramik dinding samar. Dapur hanya latar, jadi prioritasnya rendah.
- Glow pemanas hanya terlihat dari bawah/penampang, sesuai desain.

## Berikutnya: Phase 3 — Mechanism components
Sensor magnet (tutup, logam khusus, magnet tetap, per, batang penahan) + tuas dan kontak sakelar, terpasang di `ANCHOR_SensorSeat` dan `ANCHOR_LeverInner`, dengan kontrol `attached` (menempel/lepas), `explode` untuk SHOT_12, dan `contact_open` untuk SHOT_16.


---

# Revisi desain v2 + polish v1 (2026-11-20)

User tidak memilih bagian tertentu untuk direvisi, lalu meminta tiga temuan QA dibereskan, kemudian detail, polishing, dan shader/material/texturing.

## Revisi desain v2 (`build_master_assets.py`)
- **Pegangan angkat berengsel** dengan dudukan samping (ciri khas magic com di Indonesia). Kontrol baru `handle_fold` (0 = tegak, 1 = terlipat ke belakang; default 1). Pegangan cincin samping dihapus.
- **Panel depan** dua-warna terang (mint pucat), bagian depan melengkung mengikuti badan (Boolean intersect dengan silinder), jendela lampu gelap + bezel metal. Tuas dan tombol pembuka tutup berwarna teal.
- Bug ditemukan dan diperbaiki: pose diam pegangan terkunci saat build karena default `handle_fold` = 1. Sekarang geometri dibangun tegak, baru diset terlipat. Dicek numerik: fold 0 → grip z=0,338 (tegak); fold 1 → grip y=+0,147 (di belakang).

## Tiga temuan QA
| Temuan | Perbaikan | Hasil |
|---|---|---|
| Lampu cook redup di wide | Warna saat mati digelapkan, emisi lebih pekat, ×6. Sempat dicoba ×30, tapi warnanya pudar jadi putih di AgX, jadi diturunkan. | Lampu menyala merah/kuning jelas, lampu mati merah tua/zaitun gelap |
| Nat keramik samar | Dinding ada di bidang XZ, sedangkan Brick node membaca XY, jadi nat horizontal hilang. Ditambah Mapping rotasi 90°, bump nat, dan nat kasar vs keramik glossy. | Grid keramik terbaca di shot dapur |
| Makro dasar panci | Bidang potong diberi warna per aset (badan krem, panci biru muda, pemanas abu gelap) + arsiran diagonal. Kamera preview dipindah ke bidang potong. | Lapisan panci / pemanas / badan bisa dibedakan. Framing final tetap di Phase 7 setelah sensor ada. |

## Polish v1 (`polish_assets.py` + `rc_materials.py`)
Semua prosedural, tanpa tekstur gambar atau volumetrik (aman untuk Vega 8). Node Principled lama dipertahankan sehingga driver alpha/emisi tetap jalan.
- **Rice cooker:** plastik cetak dengan orange-peel bump halus + variasi roughness; plastik gelap soft-touch; logam spun (cincin konsentris mikro + anisotropi) untuk pelat tutup dalam dan dinding rongga; lensa lampu dengan coat. Detail baru: karet gasket tutup, rib di ventilasi, trim logam di bibir badan, sekrup engsel pegangan, bezel jendela lampu, cincin kaki karet.
- **Panci:** aluminium spun luar dan dalam (cincin bubut, smudge di roughness, anisotropi) + dua telinga di bibir panci.
- **Pemanas:** aluminium cor (butiran voronoi, belang warna), elemen teroksidasi, 3 sekrup dengan alur.
- **Dapur:** meja batu (belang + bintik), lemari serat kayu, keramik glossy dengan nat, lantai keramik besar, piring glasir, toples beras bertekstur butiran, list backsplash, **stopkontak + kabel rice cooker** (kurva dari colokan belakang rice cooker ke stopkontak).

## Validasi ulang (setelah build + polish terakhir)
- Reopen headless: body 43 objek / 34 driver, pot 13 / 12, heater 15 / 15, dapur 22 / 0. Semua scrub-deterministik True, 0 mesh tanpa material.
- `validate_manifest.py --check-hashes`: 0 error, 0 warning (hash baru dicatat).
- Preview: `previews/phase2/contact_phase2_polish.png` (contact sheet sebelum polish disimpan sebagai `contact_phase2.png`).

## Masih terbuka
- Ada sedikit gelombang shading di badan dekat panel pada close-up ekstrem. Tidak terlihat di wide/medium; dicek lagi saat framing Phase 7.
- Glow elemen pemanas hanya terlihat dari bawah/penampang, sesuai desain. Warna panas di dasar panci akan dibuat di Phase 4.
