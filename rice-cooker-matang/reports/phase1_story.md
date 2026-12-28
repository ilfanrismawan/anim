# Phase 1 — Story (naskah, beat map, storyboard)

Status: **selesai, menunggu persetujuan.** Belum ada model Blender, render, VO, atau hasil CapCut.

## Deliverable
- Naskah VO: `research/naskah_vo.md` (20 baris, ~55–60 s, belum direkam)
- Storyboard: `shot_plan.json` (20 shot, 1800 frame @30 fps, 1080×1920). Backup scaffold: `shot_plan.scaffold.json`
- Generator storyboard: `scripts/build_shot_plan.py` (sumber kebenaran; edit di sini lalu jalankan ulang)
- Camera briefs: `previews/camera_briefs/SHOT_01..20.md`
- Laporan validator kamera: `reports/phase1_vcine_report.json`

## Beat map
| Beat | Shot | Yang dipelajari penonton |
|---|---|---|
| hook | 01–02 | Kejadian sehari-hari: lampu pindah ke "hangat" |
| question | 03–04 | Cooker tidak bisa melihat nasi → bagaimana ia tahu? |
| water_brake | 05–07 | Air mendidih menahan suhu dasar panci (C1) |
| water_gone | 08–10 | Air diserap beras + jadi uap → dasar panci makin panas (C2) |
| sensor | 11–13 | Ada sensor di bawah panci: magnet menempel ke logam khusus (C3) |
| trigger | 14–16 | Panas → logam berhenti tertarik → per menarik turun → listrik masak putus (C3–C4) |
| result | 17 | Callback ke lampu "hangat" (C4) |
| conclusion | 18 | Kesimpulan: ia menunggu airnya habis |
| callback | 19–20 | Menekan tombol = menempelkan magnet lagi (C5) |

## Variasi kamera
- 14 angle family berbeda, 4 skala shot (wide → extreme-macro), 13 jenis gerak termasuk 5 shot locked-off sebagai jangkar.
- 9 shot memakai teknik virtual (xray ×2, micro_flythrough, extreme_macro_track, interior_pov, exploded_flight, bullet_time_orbit, signal_follow, multiscale_pullback). Jumlahnya tinggi; tiap teknik punya `reveal_reason`. Kandidat untuk disederhanakan kalau produksi berat: SHOT_05 dan SHOT_20 (xray) bisa jadi cutaway statis biasa.
- Callback komposisi: SHOT_17 = SHOT_02, SHOT_20 = SHOT_13, SHOT_10 = SHOT_05.
- `validate_shot_diversity.py`: 0 error, 0 warning. `validate_virtual_cinematography.py`: 0 error, 0 warning. Validator hanya mengecek struktur, bukan kualitas visual. Contact sheet dan motion test baru bisa dibuat setelah aset ada (Phase 7).

## Audit aset (untuk Phase 2–3)
| Aset | Status | Catatan |
|---|---|---|
| rice_cooker_body (+panel lampu, tuas) | **baru** | Generik, tanpa merek/logo |
| inner_pot, heater_plate | **baru** | Harus bisa di-cutaway non-destruktif |
| thermo_sensor (tutup, logam khusus, magnet, per, batang) + lever_switch_contacts | **baru** | Rig explode + kontrol "tempel/lepas" |
| water_stylized, rice_grains, steam_fx | **baru** | Ringan untuk Vega 8 (hindari volumetrik berat) |
| heat_color_driver | **baru** | Satu parameter suhu bersama untuk semua shot |
| micro_water_set, rice_grain_macro_set | **baru** | Set skala terpisah untuk SHOT_06 dan SHOT_08 |
| human_hand | **reuse, perlu inspeksi** | `Assets/02_human_hand.blend` (dari proyek layar sentuh) |
| kitchen_set | **perlu inspeksi** | Kandidat: `Assets/low_poly_living_room`, `Assets/loft_13_living_room_interior`; kemungkinan perlu meja dapur sederhana baru |

## Risiko
- Durasi masih tebakan. Setelah VO direkam, durasi shot harus disesuaikan (edit `scripts/build_shot_plan.py`).
- 150-an kata dalam 60 s cukup padat. Kalau rekaman lebih dari 62 s, kandidat dipotong: baris 3 atau 7.
- Visual "logam berhenti tertarik magnet" harus jelas tanpa teks: pakai perubahan warna panas + celah fisik.
