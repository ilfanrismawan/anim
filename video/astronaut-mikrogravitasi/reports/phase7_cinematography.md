# Fase 7: Sinematografi (19 Nov 2026)

Blender 5.2.3, `BLENDER_EEVEE`, target 1080×1920, 30 fps, 32 sampel (final). Pratinjau dirender 50% / 16 sampel; motion test 25% / 8 sampel, tiap frame ke-2.

## Hasil
- 18 scene: `scenes/shots/SHOT_01.blend` … `SHOT_18.blend`, dibuat oleh `scripts/build_shots.py`. Rentang render = durasi VO + handle 6 frame di tiap ujung (penanda timeline `IN`/`OUT`).
- Set:
  - **kabin**: interior di-link per koleksi dinding, astronot dan properti di-append.
  - **lift**: dinding depan tidak di-instance (cutaway); astronot diskalakan 0,8 sebagai "kamu".
  - **dekat orbit**: skala meter; adapter Bumi ×1e6, 420 km di bawah stasiun.
  - **skala orbit**: 1 BU = 1000 km; stasiun diperbesar ×5000 (×15000 di SHOT_12/14) sebagai penanda; cincin orbit 3D.
- Arah matahari dunia (1, −0,4, 0,3) dipakai di semua set orbit, cocok dengan node `SunDir` atmosfer.
- Contact sheet: `renders/contact_sheet_A.png`, `renders/contact_sheet_B.png`; still per shot di `renders/contact/`.
- Motion test (hanya review, bukan klip final, tidak digabung): `renders/motion_tests/SHOT_{02,04,06,08,09,11,12,14,16,18}_motiontest.mp4`; strip: `renders/motion_strip_A.png`, `renders/motion_strip_B.png`.
- Data kamera: `reports/shot_cameras/SHOT_XX.json`; desain konkret ada di `shot_plan.json` → `cinematography`, `movement_start`, `movement_end`. Salinan sebelum fase ini: `shot_plan.pre_phase7.json`.

## QA yang dijalankan
- Validator shot diversity dan virtual cinematography: 0 error, 0 peringatan.
- `validate_manifest.py --check-hashes`: 0 error. Aset sumber tetap sama hash-nya, jadi tidak berubah.
- 575 frame motion test: 0 frame gelap, 0 frame duplikat berurutan.
- Tidak ada objek teks/FONT di scene mana pun; tidak ada overlay.

## Masalah yang ditemukan dan diperbaiki
- Permukaan Bumi hitam di set orbit karena shadow acne Eevee pada skala Bumi. Sempat juga membuat seluruh frame SHOT_09 hitam. Perbaikannya: Bumi di-append sebagai adapter lokal dengan `visible_shadow = False` (file sumber tidak disentuh).
- Bumi tampak abu-abu dari dekat karena stasiun tepat di atas es kutub. Bumi diputar (−80°, 0, 200°) agar terlihat daratan, laut, dan awan.
- SHOT_16: kamera menembus dinding kabin. Desainnya diubah menjadi profil sepanjang sumbu lorong.
- SHOT_14: stasiun tenggelam di kilau matahari. Kamera dipindah ke depan stasiun.
- Path render relatif menulis ke `C:\renders`; sekarang semua path absolut. Folder kosong `C:\renders\asset_previews` masih ada dan bisa dihapus manual.

## Keterbatasan / keputusan untuk tahap berikutnya
- **Subjek belum dianimasikan.** Astronot dan properti masih diam dalam pose, kabin lift belum "jatuh", bola belum melayang relatif. Gerak kamera saja yang sudah ada.
- **SHOT_11:** memakai percepatan waktu ×60 (disetujui 19 Nov 2026). Stasiun dan kamera tetap di titik asal, Bumi berputar 13,7° di bawahnya (`ORBIT_EarthTurn`), jadi awan jelas bergeser. Ini eksagerasi visual, bukan kecepatan sebenarnya.
- Penanda stasiun di shot orbit lebar (SHOT_12/14/18) kecil di layar ponsel; cek ulang di render final.
- Gumpalan air (transmission dithered) masih berbintik di 16 sampel; cek di 32 sampel atau aktifkan raytracing khusus SHOT_16.
- Astronot dipakai ulang sebagai "kamu" di lift (skala 0,8). Karakter anak terpisah belum ada.
