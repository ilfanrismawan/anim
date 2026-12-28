# Wireless Charging Pad — v001

Aset eksternal generik untuk seri edukasi wireless charging. Dibangun menggunakan Blender Python API (`bpy`). Bukan CAD Apple, replika model MagSafe tertentu, atau produk bersertifikasi.

## Isi

- `wireless_charging_pad_v001.blend`: aset dan studio preview terpisah.
- `previews/pad_hero.png`: tampak tiga perempat.
- `previews/pad_top.png`: tampak atas.
- `previews/pad_underside.png`: bagian bawah.
- `validation.json`: hasil pemeriksaan data setelah file dibuka ulang.
- `asset_manifest.json`: manifest khusus aset baru; manifest proyek lama tidak ditimpa.
- Skrip produksi: `D:/Anim/arsip/scripts/build_wireless_pad_v001.py`.

## Desain dan integrasi

Diameter desain 86 mm. Permukaan kontak nominal Z=9 mm, root di tengah pad pada lantai Z=0; kabel keluar ke +Y. Ukuran ini adalah pilihan desain generik, bukan pengukuran produk Apple.

Append/link **collection `WC_Pad` saja**. Collection `PREVIEW_Studio` berisi lantai, kamera, dan lighting untuk pemeriksaan aset; tidak perlu ikut ke scene produksi. Root assembly: `WC_Pad_Root`. Housing atas memakai `PAD_LidRoot` terpisah sebagai persiapan cutaway; belum dianimasikan. Kabel berupa curve statis dengan strain relief dan konektor bergaya USB-C sebagai bagian assembly PAD.

Anchor kosong: `ANCHOR_PadSurface`, `ANCHOR_TXCenter`, `ANCHOR_CableExit`, `ANCHOR_PadBottom`, `ANCHOR_ConnectorTip`. Anchor TX hanya referensi lokasi untuk tahap berikutnya, bukan kumparan yang sudah dibuat. Ukuran ponsel sumber belum terkalibrasi; cocokkan skala pada instance/root saat integrasi nanti, jangan mengubah sumber iPhone.

Material prosedural: aluminium satin, trim mengilap, silikon graphite, gasket, kabel, penanda kontak kosmetik, dan lensa indikator. Tidak ada tekstur eksternal yang diperlukan. Lingkaran di permukaan adalah penanda kosmetik; bukan bukti cincin magnet atau kumparan di lokasi itu. Indikator berpendar ringan adalah pilihan visual produk generik; belum terhubung ke kendali charging.

## Batas tahap

Hanya housing pad, permukaan, kaki antiselip, kabel dan konektor. Tidak membuat ulang iPhone. Tidak ada TX/RX coil, cincin magnet, rangkaian daya, efek medan, atau animasi. Tidak melanjutkan ke aset berikutnya.

## Validasi

Pemeriksaan meliputi membuka ulang `.blend`, hierarchy, anchor, topologi mesh dasar tertutup, face degenerat, dependency image, framing hero, output PNG, dan hash sumber iPhone. Hasil akhir harus dibaca dari `validation.json`; pemeriksaan render visual dicatat terpisah setelah preview dilihat. Tidak ada simulasi elektronik, uji efisiensi, atau pengujian perangkat nyata.
