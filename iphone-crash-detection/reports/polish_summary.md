# Polish v2 — iphone-crash-detection

Mode: repair + asset. Tidak ada animasi shot, kamera final, naskah, atau render final. File `.blend` asal tidak ditimpa: hash-nya masih cocok di `asset_manifest.json` (`validate_manifest.py --check-hashes`: 0 error, 0 peringatan).

## Bukti

- `reports/polish_baseline.json` berisi inventaris file asal: objek, root, anchor, kontrol beserta rentangnya, driver, shape key, bbox, dan jumlah segitiga.
- `reports/polish_after_inventory.json` berisi inventaris yang sama untuk file v2.
- `reports/polish_validation.json` berisi perbandingan per file dan hasil ulang semua uji kontrol lama:
  - Struktur lolos untuk 12 file.
  - 31 uji lama identik dengan angka di laporan asli.
- `reports/polish_before_findings.md` berisi daftar kekurangan yang ditulis sebelum perbaikan dimulai.
- `previews/polish_before/` dan `previews/polish_after/` masing-masing berisi 65 gambar:
  - Kamera, target, dan lensa sama dengan skrip pratinjau lama.
  - Eevee, 540x960.
  - Setiap kontrol gerak dirender pada 0, 0.5, dan 1.
  - Render terlama 3.4 detik per gambar.
- Skrip yang dipakai:
  - `scripts/polish_inspect.py`
  - `scripts/polish_controls.py`
  - `scripts/polish_render.py`
  - `scripts/polish_assets_v2.py`
  - `scripts/build_preview_lighting.py`
  - `scripts/polish_validate.py`
  - `scripts/polish_contact_sheet.py` (hanya untuk lembar tinjauan)

## Temuan teknis penting

- File asal disimpan dengan Blender 5.3, sedangkan mesin ini hanya punya 5.2.3.
- Driver material asal menunjuk soket Principled lewat indeks (`inputs[31]`, `inputs[4]`). Di 5.2, indeks 31 jatuh ke soket "Thin Film IOR", sehingga semua kontrol emisi tidak berfungsi.
- File v2 menunjuk soket yang sama lewat **nama**. Properti kontrol, gain, offset, dan clamp tidak berubah, dan hasilnya kini benar di 5.2 maupun 5.3.
- Karena file v2 disimpan oleh 5.2.3, sebaiknya buka satu kali di 5.3 lalu cek sebelum dipakai di shot.

## Per aset: apa yang berubah / sengaja tidak diubah / sisa kekurangan

| Aset v2 | Berubah | Sengaja tidak diubah | Sisa |
|---|---|---|---|
| phone_exterior_v2 | Material berlapis: rangka sikat, kaca belakang ber-coat, layar spekular rendah supaya tidak putih terbakar | Geometri, driver alpha/emisi | Pada `shell_opacity` 0.5 alpha hashed tetap berbintik; lensa/flash tetap padat saat x-ray (perilaku lama) |
| car_stylized_v2 | Cat clear-coat, tekstur ban dan trim; celah pintu dan sill, pegangan pintu, gril depan | Siluet dan ukuran bodi; kabin tetap opak | Pohon low-poly bersegi (gaya lama) |
| road_set_v2 | Butiran aspal, variasi rumput/beton/kerb | Semua geometri | — |
| phone_interior_concept_v2 | Material papan/baterai; tint warna marker saat glow 0; pita flex konseptual dan 4 sekrup | Posisi marker; masih muat di dalam cangkang (uji lolos) | Modul kamera tetap cakram gelap |
| sensor_accel_concept_v2 | Bantalan emas 1.6x dan terlihat; massa emas hangat vs sisir tetap baja dingin | Pegas, rentang gerak 0.38 | Gerak 0→0.5 dari kamera lebar masih halus |
| sensor_gyro_concept_v2 | Bantalan emas 1.6x; jari-jari lebih terang; elektroda baja vs cincin cyan | Rotor/driver | — |
| sensor_baro_concept_v2 | Warna selaput mengikuti tingginya sendiri (cekung = sumur biru tua, menggembung = kubah pucat), jadi lendutan terbaca dari sudut tinggi; bantalan emas 1.6x | Shape key -0.32 (uji tetap -0.332) | Ini alat bantu gambar warna, bukan sifat fisik |
| car_interior_dash_v2 | Dua dial dan jarum tanpa angka, kisi ventilasi, layar tengah kosong, tombol hazard (ikon segitiga), garis panel dan laci dasbor | Mount ponsel, anchor | — |
| car_cutaway_v2 | Material arsir pada bidang potong y=0 (hanya material index, tanpa geometri baru) | Rentang y tetap [0, 0.92] | Kaca tidak diberi tutup potongan |
| phone_ui_screens_v2 | Gagang telepon dibangun ulang sebagai pictogram gagang miring (tidak lagi mirip headphone) | Layar alert; nama objek dipertahankan | `alert_visible`/`call_visible` = 0.5 menyusutkan grup ke belakang kaca (perilaku kontrol lama, dibiarkan) |
| fx_schematics_v2 | Penanda berhenti GPS: halo di tanah lebih lebar dari mobil + pin di atas atap, muncul dengan aturan yang sama dengan titik terakhir | Gelombang, riak, sinyal, panggilan | — |
| mini_cars_v2 | Butiran chip dan lajur | Mobil | — |
| schematic_effects | Tidak dipoles: aset lama yang hanya dipakai `stage_shot_10.py` dan fungsinya sudah digantikan fx_schematics | — | — |
| preview_lighting (baru) | Rig Key/Fill/Rim (matahari), world gelap netral dan world langit, Standard + Medium High Contrast | — | Hanya untuk pratinjau |

Tidak ada klaim fakta baru. Semua detail mekanisme tetap ilustrasi konseptual, dan tidak ada teks, label, panah, atau logo.

## Belum dikerjakan

- Shot `scenes/*.blend` masih memakai file asal. Pergantian ke v2 termasuk tahap integrasi dan belum dilakukan.
- Belum dibuka di Blender 5.3.
