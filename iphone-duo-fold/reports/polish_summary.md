# iphone-duo-fold — polish (repair + asset), ringkasan

Blender 5.2.3 (file asal ditulis di 5.3.0; terbuka dengan peringatan versi, semua driver/shape key terbaca utuh). File asal tidak diubah; hasil: `assets/*_v2.blend`, `assets/preview_lighting.blend`.
Bukti: `reports/polish_baseline.json`, `reports/polish_validation.json`, `previews/polish_before/` (10), `previews/polish_after/` (53, 540x960 Eevee, maks ~5 s/gambar).

## Kekurangan yang dicatat dari gambar polish_before
- duo_exterior: layar dalam pucat/terbakar; celah kosong antar paruh layar (bilah engsel menonjol di atasnya); bodi polos; lensa hitam tanpa detail.
- fold_layers_concept: 8 lapisan sulit dibedakan (terutama perekat saat rata); tidak ada petunjuk lapisan bergeser; tumpukan kecil di bingkai.
- hinge_concept: gigi kotak, tidak jelas mengait; semua logam datar; pelat polos; bingkai miring.

## Per aset
### duo_exterior_v2 (25 objek, 6.104 segitiga; sebelumnya 17 / 2.648)
- Berubah: UI layar diegetik tanpa teks (gradien + petak ikon) dengan warna rendah sehingga `inner_glow` bawaan 1,2 tidak terbakar; pelapis kaca; `DUO_HingeStrip` (strip layar fleksibel, 5 shape key pose-tepat, digerakkan `fold`) menutup celah dan melengkung jadi U saat tertutup; penutup engsel diturunkan 1,6 mm agar tidak menonjol di atas layar + 3 ruas (knuckle); logam sikat/kaca belakang bertekstur; cincin dan kaca lensa.
- Sengaja tidak diubah: nama, anchor, kontrol (`fold`, `inner_glow`, `outer_glow`), driver, geometri paruh/layar, kamera.
- Tersisa: pada `fold` 0,5 paruh kiri masih memantulkan lampu kunci cukup terang (tidak lagi putih penuh); strip saat tertutup sebagian tersembunyi di antara dua layar; ikon layar luar belum diperiksa dari kamera dekat.

### fold_layers_concept_v2 (12 objek, 3.548 segitiga; tidak berubah)
- Berubah: hanya material. Warna tiap lapisan berbeda tegas (titanium sikat, perekat amber, kaca cyan, panel biru bergradien, polimer buram); garis penanda yang menempel pada tiap lapisan, sehingga pergeseran antar lapisan terlihat di ujung kanan. Emisi tetap dikendalikan `adhesive_glow`/`panel_glow`.
- Sengaja tidak diubah: geometri, shape key, driver, klem tersembunyi, kamera.
- Tersisa: tumpukan tetap kecil pada kamera asli (kamera tidak boleh diubah; bingkai lebih dekat ada di `extra_layers_*`); tepi potongan tanpa bevel (bevel akan mengubah batas uji); sisi kanan pelat titanium gelap karena tidak terkena lampu.

### hinge_concept_v2 (137 objek, 9.468 segitiga; sebelumnya 112 / 5.712)
- Berubah: gigi dipertirus di tempat (akar lebar, ujung sempit) + bevel; roda gigi kanan perak, kiri emas, sehingga saling kait terbaca di semua pose; 8 sekrup, 4 alur, 5 rusuk penopang; logam sikat; kutub magnet lebih pekat.
- Revisi (tahap rencana): roda gigi asli menonjol di atas bidang pelat, bertentangan dengan "bagian tengah layar tetap rata". Ketiga pasangan roda gigi digeser sepanjang sumbu pivotnya sendiri ke ujung engsel, di luar bentang layar (dua pasang di ujung -Y, satu di +Y; ruang hanya cukup untuk tiga slot). Roda gigi ditipiskan setengahnya; penutup, tutup ujung, dan sumbu diperpanjang; jari-jari sumbu diperkecil. Sekrup, alur, dan rusuk dibuat rata permukaan. Titik tertinggi di area bawah layar sekarang 0,0035 di atas permukaan pelat (celah sekrup). Semua uji kontrol tetap identik.
- Sengaja tidak diubah: pivot, sumbu, gerakan, jumlah komponen asli (106 mesh, uji lama tetap 106), kontrol `fold`/`magnet_glow`.
- Tersisa: kabel lentur dan bantalan tidak dibuat (butuh deformasi/ fakta tambahan); pembingkaian miring pada kamera asli dipertahankan (alternatif di `extra_hinge_*`); bagian dalam wadah penutup masih bertekstur sedikit ramai.

## Pencahayaan
`assets/preview_lighting.blend`: tiga lampu area (key hangat, fill dingin, rim) + dunia abu-abu gelap netral; satu rig untuk ketiga aset (diskalakan per aset, energi x skala^2). Layar tidak memakai emisi putih.
