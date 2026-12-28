# Alignment Magnet Ring — v001

Aset baru kelima dalam urutan **PAD → TX → RX → POWER → MAGNET**. Cincin penyelaras konseptual dengan 16 segmen dan carrier terpisah. Dibuat melalui Blender Python API. Tidak ada benda lama yang dibuat ulang.

## File dan integrasi

- `wireless_charging_magnet_v001.blend`: append/link **collection `WC_MAGNET`** saja.
- Root `WC_MAGNET_Root`; anak `WC_MAGNET_Segments`, `WC_MAGNET_Carrier`, `WC_MAGNET_Anchors`.
- Lima anchor: pusat, muka, belakang, sumbu X dan sumbu Y. +Z lokal adalah normal ring.
- Tiap segmen merupakan mesh tertutup dengan bevel dan material prosedural metalik. Semua segmen berada di bawah root; transform dapat diatur nanti, belum ada animasi atau simulasi gaya.
- Skrip `D:/Anim/arsip/scripts/build_wireless_magnet_v001.py`, dengan helper fungsi yang digunakan ulang dari skrip TX tanpa mengeksekusi pembuat TX.
- Preview akhir: `previews/magnet_hero.png`, `magnet_top.png`, `magnet_context.png`.
- `validation.json`, `sources_before.json`, dan `asset_manifest.json` mencatat pemeriksaan serta dependensi.

## Batas ilmiah

Ring ini menjelaskan fungsi penyelarasan, bukan sumber daya pengisian. Kumparan TX tetap merupakan aset berbeda. Tidak ada warna atau label N/S, peta kutub, besar gaya tarik, medan terhitung, nilai daya, atau klaim sertifikasi.

**Jumlah 16 segmen, radius 32,7–38,5 mm, ketebalan 1,4 mm, celah sudut 2°, material visual, dan bentuk carrier adalah pilihan desain ilustratif.** Bukan hasil pengukuran MagSafe, CAD Apple, atau spesifikasi manufaktur. Tampilan metalik tidak menetapkan komposisi bahan magnet yang sebenarnya. Susunan magnet lawan dan kompatibilitas polaritas tidak divalidasi.

[Apple — How to use your MagSafe Charger](https://support.apple.com/en-ca/105047), halaman diperiksa 10 November 2026, mendukung fungsi penyelarasan magnetik. Sumber tersebut tidak digunakan untuk mengklaim bahwa bentuk segmen model ini sama dengan produk Apple.

## Reuse pad dan TX

`PREVIEW_MAGNET_Studio` menautkan collection `WC_Pad` dan `WC_TX` dari file yang sudah selesai melalui collection instance. Geometri dan material tetap berada di library sumber. Tidak di-append menjadi salinan lokal dan tidak dipotong.

Context menggunakan pusat XY yang sama untuk pad, TX dan ring. Posisi Z: pad -32 mm, TX 0, ring +24 mm. Ini **exploded illustration** agar semua bagian terlihat; bukan jarak pengisian atau pemasangan nyata.

Housing pad lama masih berupa volume padat. Fit ring, TX, driver dan housing tertutup belum dinyatakan valid. Adapter cutaway non-destruktif tetap diperlukan pada tahap integrasi. Ring bisa dipakai ulang sebagai collection instance lain nanti; model ini sendiri tidak menetapkan pasangan kutub yang saling menarik.

File disimpan pada tampilan hero terisolasi. Untuk context, aktifkan instance `PREVIEW_LinkedPad` dan `PREVIEW_LinkedTX`, pindahkan root ring ke Z=24 mm, pilih kamera `CAM_MAGNET_context`, dan atur lantai preview ke Z=-34 mm. Tidak perlu mengubah source pad/TX.

## Batas tahap

Tidak membuat FX, UI_CHARGE, animasi penyelarasan, atau simulasi medan. Checklist produksi diperbarui setelah preview dan validasi diterima. STOP pada MAGNET.
