# Polish — kekurangan sebelum perbaikan

Sumber gambar: `previews/polish_before/` (pratinjau fase aset, Eevee 540×960, Blender 5.2.3). Inventaris dan uji kontrol baseline ada di `reports/polish_baseline.json`.

## Temuan teknis
- Driver emisi/alpha/warna memakai indeks soket Principled BSDF (`inputs[27]` dan seterusnya, lewat `asset_lib.bsdf_path`). Di 5.2.3 indeksnya benar, tapi bisa bergeser di versi lain (proyek crash detection mengalami ini 5.3 → 5.2). File v2 akan memakai **nama soket**.
- Semua file disimpan oleh Blender 5.2.3.

## Per aset
| Aset | Kekurangan yang terlihat |
|---|---|
| env_mountain | Lereng gunung satu warna coklat rata sehingga terbaca seperti gundukan tanah. Tidak ada batu/singkapan di lereng, tidak ada rumput di dekat pendaki, lingkaran tanah di lapangan bulat sempurna bertepi keras. Tidak ada kabut jarak, sehingga gunung jauh dan dekat sama tajamnya. Pinus semua identik. Malam hari medan hitam total. |
| char_hiker | Tangan berupa gumpalan. Wajah hanya mata dan hidung (tanpa alis, telinga, mulut). Jaket polos tanpa kerah, ritsleting, saku atau manset. Sepatu kotak polos. Ransel balok polos. Kain tanpa tekstur. |
| char_operator | Sama: tangan gumpalan, wajah minim, kemeja tanpa kerah, tanpa detail kecil (kartu nama tanpa tulisan, jam tangan). |
| relay_room | Tidak ada plafon (atas gelap kosong). Dinding dan lantai polos. Meja kosong (tanpa gelas, kertas, sekat). Hanya satu petugas sehingga ruangan terasa sepi. Layar dinding hanya lingkaran kabur. |
| space_set | Daratan buatan tangan satu warna hijau rata bertepi keras, tanpa pantai/perairan dangkal. Daratan prosedural berupa gumpalan. Tidak ada es kutub. Satelit: foil emas rata, sel surya hanya garis, tanpa radiator atau sensor. |
| fx_concepts | Penampang penghalang: tanah polos, latar kosong, bukit terbaca sebagai batu, ujung sinar terbuka berhenti mendadak tanpa tujuan. Pipa terbaca sebagai sinar padat, bukan lorong. Balon pesan sudah baik. |
| phone_ui_sos | Ikon Wi-Fi mati terbaca seperti kubah bergaris. Bilah status hanya ada di layar tanpa sinyal. Cincin penunjuk arah tanpa skala sehingga sulit membaca "belok". |

## Batas
- Tidak boleh mengganti nama/rentang kontrol dan anchor. Hasil uji kontrol harus identik dengan baseline.
- Tidak menambah klaim fakta. Detail satelit tetap generik (bukan desain operator nyata). UI tetap ikon tanpa teks.
