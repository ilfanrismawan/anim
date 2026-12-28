# Wireless Charging TX — v001

Aset baru kedua sesuai urutan PAD → TX → RX. Tahap ini hanya **kumparan pemancar, backing ferrite, terminal, dan representasi driver konseptual**. Tidak membuat ulang pad atau iPhone; tidak membuat RX, rectifier penerima, magnet, efek medan, maupun animasi.

## File dan penggunaan

- `wireless_charging_tx_v001.blend`: append/link collection **`WC_TX`** untuk aset TX saja.
- Collection `PREVIEW_TX_Studio`: studio pemeriksaan dan instance pad lama; jangan ikut diappend jika hanya perlu TX.
- `previews/tx_hero.png`, `tx_top.png`, `tx_context.png`: preview akhir.
- `previews/tx_blocking.png`: uji bentuk awal; bukan hasil final.
- `validation.json`: hasil pemeriksaan setelah file hasil dibuka ulang.
- `sources_before.json`: hash sumber sebelum produksi untuk dibandingkan saat validasi.
- `asset_manifest.json`: manifest aset ini; tidak menimpa manifest lama.
- Skrip bpy: `D:/Anim/arsip/scripts/build_wireless_tx_v001.py`.

Root **`WC_TX_Root`** berada pada pusat backing, XY sebagai bidang kumparan, +Z sebagai arah permukaan pengisian. Root dan anchor merupakan kontrol transform biasa, belum ada rig/animasi perilaku. Collection anak: `WC_TX_Winding`, `WC_TX_Support`, `WC_TX_DriverConcept`, `WC_TX_Anchors`.

Anchor: `ANCHOR_TXCenter`, `ANCHOR_TXFace`, `ANCHOR_TXTerminalA`, `ANCHOR_TXTerminalB`, `ANCHOR_TXDriverInput`.

## Desain konseptual

Lilitan spiral kontinu dengan dua terminal; jalur inner return masuk melalui lubang tengah dan melintas di bawah backing, bukan menembus semua lilitan pada permukaan yang sama. Driver kecil hanya susunan blok edukasi, tidak menggambarkan skema PCB nyata atau chip Apple tertentu. Tampilan tembaga mewakili kawat berisolasi; tidak memodelkan strand litz satu per satu.

Pilihan desain untuk keterbacaan: 17 putaran, radius jalur 8–28 mm, radius kawat 0,42 mm, backing diameter 62 mm. Angka-angka tersebut adalah nilai model, **bukan hasil pengukuran Apple, nilai induktansi, daya, frekuensi, efisiensi, atau bukti kesesuaian Qi**. Tidak ada simulasi elektromagnetik atau pengujian hardware.

Material prosedural: enamel copper, graphite ferrite, PCB hijau, IC gelap, terminal emas, solder dan keramik. Tidak memerlukan tekstur eksternal untuk TX.

## Penggunaan ulang pad

Collection **`WC_Pad`** ditautkan langsung dari `D:/Anim/Assets/WirelessChargingPad/wireless_charging_pad_v001.blend`, melalui instance `PREVIEW_ExistingPad`. Geometri pad tetap milik library sumber, tidak dibuat ulang, disalin lokal, dipotong atau diubah materialnya.

Preview context adalah **exploded view**: pad pada Z=-32 mm dan TX pada Z=0. Pusat XY sejajar. Jarak vertikal diperbesar agar bagian baru terlihat, bukan posisi operasional charging.

Pad sebelumnya masih berisi housing padat tanpa rongga internal. Karena itu **belum dinyatakan TX muat tanpa interseksi di dalam pad tertutup**. Integrasi cutaway memerlukan adapter non-destruktif pada tahap assembly nanti; source pad tetap dipertahankan. Untuk memeriksa context di Blender, pilih `CAM_TX_context` dan aktifkan render/viewport `PREVIEW_ExistingPad`; preview hero tersimpan sebagai tampilan awal.

## Dasar sains dan batas bukti

- [Wireless Power Consortium — Principle of Inductive Power](https://www.wirelesspowerconsortium.com/knowledge-base/magnetic-induction/principle-of-inductive-power/): arus bolak-balik pada TX menghasilkan medan berubah untuk induksi pada RX. Halaman diperiksa 10 November 2026.
- [Texas Instruments — bq500414Q datasheet](https://www.ti.com/lit/ds/symlink/bq500414q.pdf): bagian Power Transfer menjelaskan backing/shielding untuk mengarahkan medan ke zona coupling. Cuplikan substantif hasil pencarian diperiksa 10 November 2026; bukan identifikasi komponen produk Apple.
- [Würth Elektronik — Wireless Power Transfer Transmitter Coil](https://www.we-online.com/en/components/products/WE-WPCC-TRANSMITTER): contoh kategori komponen TX; tidak menyalin nilai produknya ke model ini.

STOP setelah aset TX dan preview/validasinya. RX belum dimulai.
