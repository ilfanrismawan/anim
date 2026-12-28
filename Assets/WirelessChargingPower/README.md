# Wireless Charging POWER — v001

Aset baru keempat dalam rencana **PAD → TX → RX → POWER**. Diagram fungsi 3D yang dapat dipakai ulang untuk scene penjelasan arus dari receiver menuju baterai. Dibuat menggunakan `bpy`; fungsi helper dipakai ulang tanpa menjalankan kode pembuat aset sebelumnya.

## Isi dan batas desain

Tiga blok terpisah: **PENYEARAH → FILTER → PENGATUR**, dengan masukan AC dan terminal keluaran pengisian BAT +/-. Glyph pertama menunjukkan sinyal hasil penyearahan berdenyut; glyph kedua menunjukkan ripple lebih kecil; glyph terakhir melambangkan pengaturan keluaran. Semua glyph adalah kurva statis ternormalisasi tanpa sumbu bernilai fisik.

Ini **alat visual edukasi**, bukan PCB produksi, skema netlist, susunan chip iPhone, atau simulasi elektronika. Blok dipisahkan agar mudah dijelaskan; pada hardware nyata beberapa fungsi dapat berada pada satu IC. Diagram tidak mengklaim efisiensi, frekuensi, tegangan, arus, atau kurva pengisian konstan. Garis akhir yang rata adalah simbol fungsi kendali, bukan jaminan arus/tegangan baterai selalu konstan.

Lebar panel 116 mm merupakan pilihan ukuran ilustrasi. Panel ini tidak dimaksudkan dipasang secara fisik ke dalam model iPhone. Material base teal, frame satin, blok graphite, terminal emas, dan lettering prosedural dibuat konsisten dengan aset sebelumnya.

## File dan hierarchy

- `wireless_charging_power_v001.blend`: append/link collection **`WC_POWER`** saja.
- Root `WC_POWER_Root`; anak `WC_POWER_Base`, `WC_POWER_FunctionBlocks`, `WC_POWER_StaticDiagram`, `WC_POWER_Anchors`.
- Root masing-masing blok: `POWER_RectifierRoot`, `POWER_FilterRoot`, `POWER_ChargeRoot`. Transform memindahkan blok beserta label dan glyph terkait; belum ada animasi.
- Tujuh anchor: AC A/B, keluaran penyearah, keluaran filter, BAT positif/negatif, dan pusat modul.
- `PREVIEW_POWER_Studio` dan `PREVIEW_POWER_FlowLabels` hanya untuk presentasi aset; tidak perlu ikut ke scene produksi.
- Skrip: `D:/Anim/arsip/scripts/build_wireless_power_v001.py`; helper yang digunakan: `D:/Anim/arsip/scripts/build_wireless_tx_v001.py`.

## Penggunaan ulang aset lama

`PREVIEW_LinkedRX` memakai collection `WC_RX` dari file RX yang sudah divalidasi. `PREVIEW_LinkedBattery` memakai **`BATTERY | editable components`** dari baterai lama; studio, kamera, lampu dan objek Cube ekstra tidak dibawa. Kedua aset adalah library link, bukan salinan mesh lokal. Source pad, TX, RX, baterai dan prepared iPhone di-hash sebelum/sesudah produksi.

Instance baterai dinormalisasi ke lebar ilustrasi 43 mm. Normalisasi hanya pada instance; ukuran sumber tidak diubah dan tidak dipresentasikan sebagai dimensi produk tertentu. Preview memakai panah **alur fungsi**, tidak memasang kabel ke pin baterai yang polaritasnya belum diverifikasi. Tulisan BAT +/- adalah polaritas keluaran diagram konseptual, bukan penetapan pin pada source battery.

## Preview dan pemeriksaan

- `previews/power_blocking.png`: preview awal, bukan hasil akhir.
- `previews/power_hero.png`, `power_top.png`, `power_context.png`: preview akhir.
- `validation.json`, `asset_manifest.json`, `sources_before.json`.
- `battery_instance_audit.json`: collection yang dipakai, daftar komponen, dan transform normalisasi.

File disimpan dengan camera hero dan source instances disembunyikan agar diagram mudah dipakai ulang. Untuk context, tampilkan `PREVIEW_LinkedRX`, `PREVIEW_LinkedBattery`, dan objek dalam `PREVIEW_POWER_FlowLabels`, kemudian pilih `CAM_POWER_context`.

## Dasar sains

[Texas Instruments — BQ51051B](https://www.ti.com/product/BQ51051B), halaman diperiksa 10 November 2026: penerima Qi melakukan konversi AC–DC, penyearahan, pengondisian daya, dan pengaturan pengisian baterai. Halaman ini mendukung pembagian fungsi umum; tidak membuktikan Apple memakai komponen TI tersebut atau blok terpisah dalam bentuk ini.

STOP setelah POWER. Magnet penyelaras, efek medan dinamis, dan animasi belum dibuat pada tahap ini.
