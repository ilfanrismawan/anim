# UI_CHARGE — v001

Kelompok aset ketujuh: ikon charging generik, status charging, dan sembilan label scene. Dibuat dengan Blender Python API dalam ruang koordinat **pixel**, bukan meter atau CAD ponsel. Palet navy, putih, mint dan muted blue dipakai agar cocok dengan aset teknis sebelumnya.

## File

- `wireless_charging_ui_v001.blend`: append/link collection **`UI_CHARGE`** saja.
- `overlays/SC01_label.png` sampai `SC09_label.png`: **1080×320 RGBA**, masing-masing label terpisah.
- `overlays/battery_idle.png` dan `battery_charging.png`: **512×512 RGBA**; outline/bolt generik, tanpa persentase atau level isi baterai.
- `overlays/charging_status.png`: **1440×360 RGBA**, status “MENGISI DAYA”.
- `previews/ui_asset_board.png`: preview elemen dalam satu board.
- `previews/ui_vertical_mockup.png`: contoh penempatan pada frame **1080×1920**, menggunakan kembali PNG FX yang sudah selesai sebagai background.
- `labels.json`: daftar teks, mapping scene, path PNG dan catatan penempatan; tidak berisi timing VO yang diklaim terverifikasi.
- `validation.json`, `asset_manifest.json`, `sources_before.json`.
- Skrip `D:/Anim/arsip/scripts/build_wireless_ui_v001.py`.

PNG merupakan overlay transparan, bukan background frame penuh dan bukan native project CapCut. Pilih komponen sesuai shot, bukan menumpuk semua label sekaligus.

## Kontrol Blender

Root **`UI_Master`**, dengan Custom Properties:

|Kontrol|Fungsi|
|---|---|
|`scene_index` 1–9|Memilih satu root label SC01–SC09.|
|`show_label` 0–1|Visibilitas/skala grup label aktif.|
|`show_icon` 0–1|Visibilitas/skala ikon baterai.|
|`show_status` 0–1|Visibilitas/skala pill status.|
|`charging_active` 0–1|Bolt dan pill “Mengisi daya” tampil hanya saat aktif; outline idle tetap tersedia.|

Tidak ada keyframe/timeline final. Saat mengubah properti lewat Python, lakukan `master.update_tag()` dan `bpy.context.view_layer.update()`. Pada assembly, `charging_active` perlu diikat ke kejadian charging/contact yang disepakati, bukan diasumsikan aktif sepanjang video. Ini belum dilakukan pada tahap aset UI.

Collection anak: `UI_CHARGE_Icon`, `UI_CHARGE_Status`, `UI_CHARGE_Labels`, `UI_CHARGE_Anchors`. Studio/preview tidak perlu ikut ke scene produksi.

## Ruang koordinat dan CapCut

Card diekspor pada canvas **1080×320**. Panel terlihat pada x=110…890, y=50…270, origin Blender kiri bawah. Untuk contoh vertikal, origin card diletakkan pada (0,320); panel terlihat pada x=110…890 dan y=1330…1550 dalam koordinat layar kiri atas. Ini panduan awal keterbacaan, bukan aturan permanen overlay TikTok/Reels.

Dalam CapCut, impor label PNG sebagai overlay pada proyek 1080×1920 dan pertahankan rasio. Pilih posisi sesuai framing objek dan overlay aplikasi. Periksa tampilan aktual pada ponsel. Preview vertikal menunjukkan contoh peletakan; tidak membuktikan semua shot sudah lolos layout.

Ikon PNG dapat dipakai sebagai overlay 2D atau tekstur/decal pada permukaan layar existing saat integrasi. Tidak ada model iPhone, layar atau UI lama yang dibuat ulang. Sumber `07_touch_response_ui.blend` diaudit sebelumnya dan tidak mengandung objek charging/battery/bolt bernama yang bisa langsung digunakan; ikon baru ini memang aset yang belum tersedia.

## Teks dan batas tahap

Label Indonesia mengikuti sembilan beat storyboard. Istilah teknis memakai penyearah, arus bolak-balik/searah, energi kimia, serta penyelarasan magnet. Label internal memiliki tag “Ilustrasi konsep” ketika relevan. Tidak membuat persentase baterai, angka efisiensi, pembacaan suhu, atau CTA promosi.

Gaya Indonesia–Sunda dan selingan humor VO sumber tetap dipertahankan sebagai audio; label edukasi tidak dianggap transkrip kata per kata. Tidak ada SRT, word alignment, atau durasi per scene yang direkayasa. Film tetap mengikuti VO utuh sekitar 67,3 detik, tetapi assembly dan sinkronisasi belum dimulai.

Font UI menggunakan Segoe UI regular/semibold dari instalasi lokal dan dipaketkan ke `.blend` melalui pack operation. PNG tidak memerlukan font terpasang saat diimpor ke CapCut. Preview background FX dipaketkan sebagai image; file sumber FX tidak diubah.

STOP setelah UI_CHARGE. Ketujuh kelompok aset dapat dinyatakan selesai setelah validasi, tetapi integrasi/cutaway, animasi final, sinkronisasi VO, dan render video final tetap merupakan tahap berikutnya.
