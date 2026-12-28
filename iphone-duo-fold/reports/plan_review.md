# Tahap rencana (naskah + shot plan) — tinjauan

Dibuat oleh `scripts/build_plan.py` (rencana) dan `scripts/contact_sheet.py` (still blocking).

## Hasil
- `script/voiceover_id.md`: draf VO, 20 kalimat, 168 kata, bahasa setara anak 7 tahun. Semua klaim memakai `duo-01`..`duo-07` (terverifikasi); `duo-08` (jumlah lipatan) tidak dinarasikan.
- `shot_plan.json`: 20 shot, 2.252 frame @30 fps = sekitar 75 detik. **Waktu SEMENTARA** (perkiraan 2,4 kata/detik); harus disetel ulang dari rekaman VO sebelum render shot.
- `project_brief.json`, `research/claims.json` (kolom `shot_ids` diisi).
- `validate_shot_diversity.py` dan `validate_virtual_cinematography.py`: 0 error, 0 warning. 5 shot memakai teknik khusus: bullet_time_orbit, portal_matchcut, extreme_macro_track, micro_flythrough, reverse_causality.
- `previews/camera_briefs/` (20 brief), `previews/contact_sheet/` (20 still blocking 540x960 Eevee + `contact_sheet_1/2.png`, `blocking_cameras.json`).

## Temuan dari contact sheet
- **Aset engsel (sudah diperbaiki)**: puncak roda gigi menonjol di atas bidang pelat, bertentangan dengan narasi "bagian tengah layar tetap rata". Roda gigi dipindah ke ujung engsel di `hinge_concept_v2` (lihat `polish_summary.md`); uji kontrol tetap identik.
- SHOT_06: cutaway khusus shot (kedua tutup ujung dan semua roda gigi disembunyikan di scene shot saja) agar pelat–penopang–pelat terbaca rata; sudah diuji di still. Pelat tampak terang di sudut ini; perlu dicek saat pencahayaan shot.
- SHOT_07 diarahkan ke pasangan roda gigi di ujung -Y.
- SHOT_01 dan SHOT_20 (integrasi tangan, sudah ada): `scenes/duo_hand_integration.blend` (dibuat `scripts/integrate_hand.py`) meng-append rig tangan pengguna (`Assets/02_human_hand.blend`, file itu tidak diubah) dan skala 0,0425 (telapak sekitar 85 mm). Tangan telentang, ponsel tertutup (`fold` 1) telungkup di telapak dengan layar luar di atas, jari rata di bawah ponsel dengan ujung jari menekuk. Still: `previews/integration/hand_top|front|side.png`. **Belum**: gerak membuka ponsel untuk SHOT_01 (butuh animasi jari + `fold`), kamera final shot, dan pose pegangan yang lebih meyakinkan; `contact_sheet.py` SHOT_01/20 masih memakai ponsel berdiri sebagai pengganti.
- SHOT_02: strip layar di atas engsel memantulkan garis terang; masih terbaca, perlu dicek ulang saat pencahayaan shot.
- SHOT_10: tepi layar masih tipis di bingkai; perpindahan skala ke SHOT_11 perlu uji gerak.
- Belum ada kamera final, animasi, uji gerak, atau render shot.
