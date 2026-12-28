# Wireless Charging RX — v001

Aset baru ketiga, sesuai urutan **PAD → TX → RX**. Dibuat dengan Blender Python API, menggunakan ulang helper produksi yang sudah ada tanpa menjalankan ulang kode pembuat pad/TX.

## Ruang lingkup

Kumparan penerima, backing ferrite, jalur balik, flex, dan dua terminal **AC**. Tidak ada penyearah/pengatur daya, magnet, baterai, efek medan atau animasi baru. Terminal ini menuju modul daya yang akan dibuat pada tahap berikutnya; bukan langsung ke sel baterai.

Nilai model untuk keterbacaan: 14 putaran, radius jalur 6,5–22,5 mm, diameter kawat 0,7 mm, backing diameter 51 mm. Nilai ini adalah pilihan desain konseptual, **bukan ukuran internal Apple, spesifikasi Qi, nilai induktansi, frekuensi, daya, efisiensi, atau hasil simulasi**. Tampilan kawat berisolasi disederhanakan tanpa strand litz terpisah. Flex dan penanda RX adalah desain generik.

## Struktur dan pemakaian

- File `wireless_charging_rx_v001.blend`.
- Append/link collection **`WC_RX`** saja untuk mengambil aset baru.
- Root `WC_RX_Root`; anak: `WC_RX_Winding`, `WC_RX_Support`, `WC_RX_Flex`, `WC_RX_Anchors`.
- +Z lokal adalah sisi aktif kumparan. Dalam preview context, root diputar 180° pada X sehingga sisi aktif menghadap TX di bawahnya. Ini bukan animasi.
- Anchor: `ANCHOR_RXCenter`, `ANCHOR_RXActiveFace`, `ANCHOR_RXPhoneSide`, `ANCHOR_RX_AC_A`, `ANCHOR_RX_AC_B`, `ANCHOR_RXPowerInput`.
- Sisi phone/backing adalah -Z lokal. Jalur inner return melewati lubang tengah lalu di bawah backing, bukan memotong lilitan pada bidang yang sama.
- Material prosedural: enamel copper, ferrite graphite, polyimide amber, terminal emas, trace dan label.

## Reuse sumber

Studio `PREVIEW_RX_Studio` memiliki tiga collection instance:

1. `PREVIEW_LinkedPad` → `WC_Pad` dari file pad selesai.
2. `PREVIEW_LinkedTX` → `WC_TX` dari file TX selesai.
3. `PREVIEW_LinkedPhone` → `iPhone 14 Max` dari file prepared iPhone existing.

Geometri dan material ketiga sumber ditautkan melalui library. Tidak dibuat ulang, di-append sebagai salinan lokal, dipotong, atau diubah. Library memakai path relatif setelah penyimpanan; folder aset lama tetap dibutuhkan. Perubahan skala hanya pada instance ponsel untuk ilustrasi lebar 78 mm, karena unit sumber tidak terkalibrasi. Angka tersebut bukan verifikasi SKU/dimensi iPhone.

Dalam context: pad Z=-60 mm, TX Z=-30 mm, RX Z=20 mm. Pusat XY pad/TX/RX sejajar. Ponsel di-offset ke kiri dan atas agar bagian baru terlihat. Jarak dan offset merupakan **exploded illustration**, bukan susunan operasi atau jarak transfer nyata. Backing RX berada di sisi menuju interior ponsel; sisi lilitan menghadap pemancar.

Ponsel lama merupakan model eksterior, dan pad lama belum memiliki rongga internal. Karena itu belum ada klaim fit internal, ruang bebas dalam housing, atau layout Apple asli. Adapter cutaway non-destruktif dikerjakan pada tahap integrasi kelak. Jangan mengubah source untuk memaksakan fit.

## Preview dan validasi

- `previews/rx_blocking.png`: uji bentuk awal.
- `previews/rx_hero.png`, `rx_top.png`, `rx_context.png`: preview akhir.
- `validation.json`: hasil otomatis setelah file dibuka ulang.
- `phone_instance_audit.json`: dasar normalisasi instance sumber ponsel.
- `sources_before.json`: hash sumber sebelum produksi.
- `asset_manifest.json`: manifest RX; manifest/aset lama tidak ditimpa.
- Skrip: `D:/Anim/arsip/scripts/build_wireless_rx_v001.py`; skrip helper: `D:/Anim/arsip/scripts/build_wireless_tx_v001.py`.

Untuk melihat context di Blender, aktifkan tiga instance preview, pilih kamera `CAM_RX_context`, dan gunakan transform presentasi RX yang dicatat di atas. File disimpan pada kondisi hero terisolasi agar mudah dipakai ulang. Parameter transform tersebut belum merupakan rig perilaku charging.

## Dasar sains

[Texas Instruments — BQ51051B](https://www.ti.com/product/BQ51051B), diperiksa 10 November 2026: kumparan penerima menangkap daya induktif; sinyal AC kemudian disearahkan dan dikondisikan. Sumber ini mendukung kelas mekanisme, bukan identitas chip iPhone. Modul penyearah belum dibuat pada tahap RX ini.

Berhenti setelah RX. Aset selanjutnya sesuai rencana adalah **POWER**, tetapi belum dimulai.
