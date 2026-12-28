# Polish — kekurangan yang terlihat sebelum perbaikan

Sumber: `previews/polish_before/` (dirender ulang 2026-11-14 dengan kamera, lensa, dan cahaya yang sama seperti pratinjau lama; Eevee 540x960; Blender 5.2.3).

## Catatan teknis yang ditemukan saat inspeksi

- Semua `.blend` asal disimpan dengan Blender 5.3 (file 503.31). Mesin ini hanya punya Blender 5.2.3.
- Driver material di file asal menunjuk soket Principled BSDF **berdasarkan indeks** (`inputs[31]` = Emission Strength, `inputs[4]` = Alpha di 5.3). Di 5.2.3 indeks 31 adalah "Thin Film IOR", jadi semua kontrol emisi (`screen_glow`, `glow_*`, `mass_glow`, `ring_glow`, `membrane_glow`, `gauge_glow`, `ui_glow`, `countdown`, `headlight_glow`, `strength`, warna lampu mobil mini) tidak berpengaruh bila dibuka di 5.2. Lihat `reports/polish_controls_before.json` (angka emisi salah di 5.2.3, angka gerak/alpha benar).
- Render "before" memetakan ulang jalur itu ke nama soket di memori saja (file asal tidak disentuh) supaya perilakunya sama dengan 5.3.

## Per aset

| Aset | Kekurangan yang terlihat |
|---|---|
| phone_exterior | Warna pucat (view transform Standard + latar studio terang); bingkai, kaca belakang, dan layar sama-sama datar tanpa variasi kekasaran; kaca layar tidak memantulkan apa pun. |
| car_stylized | Pucat; cat datar tanpa kilap lapisan; sisi bodi polos (tidak ada garis pintu/pegangan) sehingga arah depan-belakang hanya terbaca dari lampu; ban tanpa tekstur. |
| road_set | Aspal, rumput, beton berupa warna rata; tidak ada butiran. |
| phone_interior_concept | Papan dan baterai berwarna rata; tidak ada sambungan (kabel lentur/sekrup) sehingga modul kamera dan baterai terlihat melayang lepas dari papan. |
| sensor_accel_concept | Bantalan emas di sudut kemasan nyaris tak terlihat (kecil, tertutup dinding, logam memantulkan latar gelap jadi hitam); sisir tetap (copper) dan massa bergerak (emas) warnanya mirip, jadi bagian bergerak kurang kontras terhadap bagian diam. |
| sensor_gyro_concept | Pegas-jari-jari abu-abu gelap tenggelam di lantai gelap; bantalan emas sudut nyaris tak terlihat. |
| sensor_baro_concept | Dari sudut tinggi (`X09_*`) lendutan selaput hampir tak terbedakan antara tekanan -1, 0, 0.5, 1; hanya pantulan yang berubah. Bantalan emas sudut nyaris tak terlihat. |
| car_interior_dash | Dasbor polos: blok abu-abu tanpa jarum/cincin instrumen, ventilasi tanpa kisi, tanpa layar tengah, tanpa garis panel. |
| car_cutaway | Tepi potongan lantai dan atap berwarna sama dengan cat luar; potongan tidak terbaca sebagai bidang potong. |
| phone_ui_screens | Ikon gagang telepon (busur dengan dua kaki) terbaca seperti headphone. `alert_visible`/`call_visible` = 0.5 menyusutkan grup ke belakang kaca layar sehingga tidak terlihat (perilaku kontrol lama; tidak diubah). |
| fx_schematics | Titik merah "berhenti" jejak GPS berada tepat di bawah mobil yang berhenti sehingga tertutup mobil (`S08_gps_trail_progress_1.0`). Efek lain terbaca. |
| mini_cars | Terbaca; chip dasar berwarna rata. |
| schematic_effects (lama) | Aset lama yang hanya dipakai `stage_shot_10.py`; fungsinya sudah digantikan `fx_schematics`. Tidak dipoles. |

## Pencahayaan pratinjau lama

Tiap skrip pratinjau memakai dua matahari dan warna latar berbeda (studio terang, langit, biru gelap) dengan view transform Standard, sehingga warna pucat dan logam terlihat hitam di latar gelap.
