# Phase 6 — Observable response

Status: **selesai, menunggu persetujuan.** Belum ada kamera shot final (Phase 7), render final, VO, atau CapCut.

## Yang ditambahkan
### Controller (`rc_behavior.py`)
- Input baru **`press`**: `attached = max(press, formula)`. Menekan tuas menempelkan magnet lagi **tanpa** memundurkan cerita masak; air tetap habis dan beras tetap matang. Ini untuk SHOT_19/20 (klaim C5).
- Input baru **`steam_boost`**: `steam = max(steam_boost, boil)` untuk semburan uap saat tutup dibuka di atas nasi panas (SHOT_04).

### Respons (`rc_response.py`, template scene `scene_phase6.py`)
- `place_cooker()` — semua root aset ruang rice cooker dipindah bersama ke `ANCHOR_CookerSpot` di meja dapur.
- `add_lamp_lights()` — dua point light kecil di lampu cook/warm, energinya mengikuti lampu, jadi panel benar-benar diterangi lampunya.
- `vent_steam_follows_lid()` — emitter uap ventilasi ikut engsel tutup (saat tutup terbuka, uap tidak melayang di posisi lama).
- `lid_open_steam()` — uap naik dari permukaan nasi saat tutup dibuka.
- `add_hand()` — **reuse** `Assets/02_human_hand.blend` lewat append (file sumber tidak diubah; hash SHA-256 sama dengan yang dicatat: `4cef51e6…`). Skala 0,045 (~19 cm), pergelangan diangkat 30°, jari tengah/manis/kelingking menekuk, telunjuk menekuk agar bantalannya menekan. Bantalan jari otomatis diparkir di `ANCHOR_LeverPress`.
  - `HAND_Mount["approach"]` (0 = jauh di depan, 1 = menyentuh tuas), `["press"]` (menekan, men-drive `CTRL.press`), `["show"]` (tangan hanya dirender di shot tangan).

## Uji (`scripts/test_response.py` → `reports/phase6_response_test.json`) — 0 error
| Keadaan | attached | lampu warm/cook | air / beras | bantalan ke tuas |
|---|---|---|---|---|
| Hangat, tangan jauh | 0 | 1 / 0 | 0 / 1 | 134 mm |
| Tangan menyentuh | 0 | 1 / 0 | 0 / 1 | **0,0 mm** |
| Tangan menekan | **1** | 0 / **1** | 0 / 1 (tidak mundur) | 1,3 mm |
- Celah magnet ke logam khusus kembali menempel saat ditekan (jarak pusat 13,9 → 4,9 mm = kondisi menempel).
- Lampu cook menerangi panel (0,06 W) saat memasak.
- Tutup terbuka: `steam` = 1 dan emitter ventilasi berpindah bersama tutup.
- Uji controller Phase 4/5 dijalankan ulang setelah perubahan: 0 error. Reopen aset efek: deterministik, 0 tanpa material. Manifest + hash: 0 error.

## Preview (`previews/phase6/contact_phase6.png`)
Tangan mendekat (mode hangat), tangan menekan (lampu cook menyala, tuas turun), close-up lampu hangat, tutup terbuka dari atas dengan uap dari nasi, dapur wide saat memasak dan saat hangat (tangan tersembunyi).

## Masalah yang ditemukan dan diperbaiki
- Tangan terlihat melayang di shot wide → kontrol `show` (driver `hide_render`).
- Telunjuk terlalu lurus dan mendatar → telunjuk ditekuk, pergelangan diangkat 18° → 30°.
- Uap tutup terbuka tidak ada → `lid_open_steam()`; uap umumnya dibuat lebih pekat (alpha 0,55 → 0,85, emisi 0,15 → 0,35).
- Bug di uji: posisi dibaca sebagai referensi `matrix_world.translation`, bukan salinan, sehingga nilainya ikut berubah → `.copy()`.

## Masih terbuka (Phase 7)
- Uap putih di depan keramik putih hampir tak terlihat di shot wide. Perlu latar/pencahayaan yang lebih gelap atau backlight di belakang uap.
- Di sudut OTS sekarang, tangan menutupi lampu. SHOT_19 perlu sudut sedikit lebih rendah/menyamping agar lampu cook yang menyala tetap terlihat.
- Nasi matang dari atas masih abu-abu datar; perlu pencahayaan dan warna yang lebih putih hangat.
- Butuh cek visual dari dekat bahwa telunjuk tidak menembus panel saat menekan (jarak numerik 1,3 mm).
