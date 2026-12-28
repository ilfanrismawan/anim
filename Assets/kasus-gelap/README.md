# Library aset 3D kasus gelap

Aset siap pakai untuk 13 kasus di [bank kasus](../dokumen/bank-kasus-gelap.md). Satu folder per kasus, namanya sama dengan berkas risetnya. Dibuat dan diperiksa 28 Des 2026 (Blender 5.2, Eevee, clay).

## Cara pakai

1. Buka `SET_<lokasi>.blend`, simpan sebagai file shot di folder videomu (jangan simpan di library).
2. File > Append, pilih `CHR_*.blend` / `PROP_*.blend`, ambil dari bagian Collection.
3. Taruh tokoh dan properti di titik `ANCHOR_*`.

- Satuan meter, semua muka menghadap -Y, titik nol di alas.
- `*_Pivot`: bagian yang bisa digerakkan (pintu, tutup, api, benang).
- Kamera `CAM_QA_*` hanya untuk pratinjau, bukan framing shot. Framing tetap ikut `composition-framing.md`.
- Lampu punya properti `preset`; yang bernilai `utama` selalu menyala, sisanya pilih satu.
- Gambar layar/surat diganti lewat node `IMAGE` di material `IMG_*`. Semua gambar sudah ada di dalam file.
- Daftar lengkap anchor, pivot, kamera, dan preset tiap file: [katalog.json](katalog.json).

## Pagar

Pelaku berupa siluet atau muka polos tanpa mata, alis, dan mulut. Tidak ada jenazah, gore, senjata, merek, lambang, atau nama korban. Koper dan ember selalu tertutup. Kamar kecil (Shiraishi) dan gerbang sekolah (Kobe) sengaja kosong: jangan ditambahi benda kejadian.

## Isi per kasus

### charles-cullen

[Riset](../dokumen/riset-kasus-gelap/charles-cullen.md) · [Lembar gambar](qa/lembar_charles-cullen.png)

- Tokoh: [CHR_charles_cullen.blend](charles-cullen/CHR_charles_cullen.blend): Detektif1, Detektif2, Perawat, Perawatsiluet, Teman
- Properti: [PROP_charles_cullen.blend](charles-cullen/PROP_charles_cullen.blend): alat rekam, infus, jadwal jaga, kartu id, lemari obat, monitor pasien
- Lokasi: [SET_bangsal_malam.blend](charles-cullen/SET_bangsal_malam.blend)
- Lokasi: [SET_restoran.blend](charles-cullen/SET_restoran.blend)

### erin-patterson

[Riset](../dokumen/riset-kasus-gelap/erin-patterson.md) · [Lembar gambar](qa/lembar_erin-patterson.png)

- Tokoh: [CHR_erin_patterson.blend](erin-patterson/CHR_erin_patterson.blend): Tamu1, Tamu2, Tamu3, Tamu4, Tuanrumah
- Properti: [PROP_erin_patterson.blend](erin-patterson/PROP_erin_patterson.blend): buku resep, jamur, lima piring, palu sidang, pengering makanan, wellington
- Lokasi: [SET_ruang_makan.blend](erin-patterson/SET_ruang_makan.blend)
- Lokasi: [SET_tempat_buang.blend](erin-patterson/SET_tempat_buang.blend)

### futoshi-matsunaga

[Riset](../dokumen/riset-kasus-gelap/futoshi-matsunaga.md) · [Lembar gambar](qa/lembar_futoshi-matsunaga.png)

- Tokoh: [CHR_futoshi_matsunaga.blend](futoshi-matsunaga/CHR_futoshi_matsunaga.blend): Keluarga1, Keluarga2, Penipu, Polisi, Rekan, Remaja
- Properti: [PROP_futoshi_matsunaga.blend](futoshi-matsunaga/PROP_futoshi_matsunaga.blend): catatan utang, futon, pintu gembok, ponsel lipat
- Lokasi: [SET_apartemen_terkunci.blend](futoshi-matsunaga/SET_apartemen_terkunci.blend)
- Lokasi: [SET_koridor_luar.blend](futoshi-matsunaga/SET_koridor_luar.blend)

### harold-shipman

[Riset](../dokumen/riset-kasus-gelap/harold-shipman.md) · [Lembar gambar](qa/lembar_harold-shipman.png)

- Tokoh: [CHR_harold_shipman.blend](harold-shipman/CHR_harold_shipman.blend): Anakpengacara, Dokter, Doktersiluet, Pasienlansia
- Properti: [PROP_harold_shipman.blend](harold-shipman/PROP_harold_shipman.blend): cangkir teh, komputer rekam, mesin tik, stetoskop, surat kematian, surat wasiat, tas dokter, telepon putar
- Lokasi: [SET_ruang_praktik.blend](harold-shipman/SET_ruang_praktik.blend)
- Lokasi: [SET_ruang_tamu.blend](harold-shipman/SET_ruang_tamu.blend)

### israel-keyes

[Riset](../dokumen/riset-kasus-gelap/israel-keyes.md) · [Lembar gambar](qa/lembar_israel-keyes.png)

- Tokoh: [CHR_israel_keyes.blend](israel-keyes/CHR_israel_keyes.blend): Barista, Polisi, Tukang
- Properti: [PROP_israel_keyes.blend](israel-keyes/PROP_israel_keyes.blend): atm, ember terkubur, peta titik, ransel, sekop, senter, struk
- Kendaraan: [VEH_israel_keyes.blend](israel-keyes/VEH_israel_keyes.blend): mobil sewa
- Lokasi: [SET_dermaga.blend](israel-keyes/SET_dermaga.blend)
- Lokasi: [SET_hutan_gali.blend](israel-keyes/SET_hutan_gali.blend)
- Lokasi: [SET_kedai_salju.blend](israel-keyes/SET_kedai_salju.blend)

### jolly-joseph

**Tahan**: sidang masih berjalan, sebut sebagai dugaan.

[Riset](../dokumen/riset-kasus-gelap/jolly-joseph.md) · [Lembar gambar](qa/lembar_jolly-joseph.png)

- Tokoh: [CHR_jolly_joseph.blend](jolly-joseph/CHR_jolly_joseph.blend): Ayahmertua, Ibumertua, Ipar, Polisi, Terdakwa
- Properti: [PROP_jolly_joseph.blend](jolly-joseph/PROP_jolly_joseph.blend): enam cangkir, foto keluarga, kartu dosen, lampu minyak, surat harta
- Lokasi: [SET_ruang_keluarga.blend](jolly-joseph/SET_ruang_keluarga.blend)
- Lokasi: [SET_rumah_kerala.blend](jolly-joseph/SET_rumah_kerala.blend)

### jung-yoo-jung

[Riset](../dokumen/riset-kasus-gelap/jung-yoo-jung.md) · [Lembar gambar](qa/lembar_jung-yoo-jung.png)

- Tokoh: [CHR_jung_yoo_jung.blend](jung-yoo-jung/CHR_jung_yoo_jung.blend): Gurules, Muridpalsu, Sopir
- Properti: [PROP_jung_yoo_jung.blend](jung-yoo-jung/PROP_jung_yoo_jung.blend): buku les, hp les, interkom, koper troli, monitor lift, seragam
- Kendaraan: [VEH_jung_yoo_jung.blend](jung-yoo-jung/VEH_jung_yoo_jung.blend): taksi
- Lokasi: [SET_kamar_les.blend](jung-yoo-jung/SET_kamar_les.blend)
- Lokasi: [SET_koridor_apartemen.blend](jung-yoo-jung/SET_koridor_apartemen.blend)
- Lokasi: [SET_tepi_sungai.blend](jung-yoo-jung/SET_tepi_sungai.blend)

### kasus-kobe-1997

**Tidak disarankan**: aset simbolis saja, pelaku di bawah umur.

[Riset](../dokumen/riset-kasus-gelap/kasus-kobe-1997.md) · [Lembar gambar](qa/lembar_kasus-kobe-1997.png)

- Tokoh: [CHR_kasus_kobe_1997.blend](kasus-kobe-1997/CHR_kasus_kobe_1997.blend): Bayangan, Detektif, Warga, Wartawan
- Properti: [PROP_kasus_kobe_1997.blend](kasus-kobe-1997/PROP_kasus_kobe_1997.blend): buku polos, koran, mesin tik, surat coretan
- Lokasi: [SET_gerbang_sekolah.blend](kasus-kobe-1997/SET_gerbang_sekolah.blend)
- Lokasi: [SET_ruang_redaksi.blend](kasus-kobe-1997/SET_ruang_redaksi.blend)

### lee-choon-jae

[Riset](../dokumen/riset-kasus-gelap/lee-choon-jae.md) · [Lembar gambar](qa/lembar_lee-choon-jae.png)

- Tokoh: [CHR_lee_choon_jae.blend](lee-choon-jae/CHR_lee_choon_jae.blend): Bayangan, Detektif, Yoon, Yoontua
- Properti: [PROP_lee_choon_jae.blend](lee-choon-jae/PROP_lee_choon_jae.blend): arsip, borgol, dna, kalender 7326, radio, sampel dna, sketsa
- Lokasi: [SET_jalan_sawah.blend](lee-choon-jae/SET_jalan_sawah.blend)
- Lokasi: [SET_ruang_periksa.blend](lee-choon-jae/SET_ruang_periksa.blend)
- Lokasi: [SET_sel.blend](lee-choon-jae/SET_sel.blend)

### luka-magnotta

[Riset](../dokumen/riset-kasus-gelap/luka-magnotta.md) · [Lembar gambar](qa/lembar_luka-magnotta.png)

- Tokoh: [CHR_luka_magnotta.blend](luka-magnotta/CHR_luka_magnotta.blend): Pelaku, Penjagawarnet, Polisi, Warganet1, Warganet2
- Properti: [PROP_luka_magnotta.blend](luka-magnotta/PROP_luka_magnotta.blend): kucing boneka, laptop forum, papan petunjuk, penyedot debu
- Lokasi: [SET_kamar_warganet.blend](luka-magnotta/SET_kamar_warganet.blend)
- Lokasi: [SET_warnet.blend](luka-magnotta/SET_warnet.blend)

### rodney-alcala

[Riset](../dokumen/riset-kasus-gelap/rodney-alcala.md) · [Lembar gambar](qa/lembar_rodney-alcala.png)

- Tokoh: [CHR_rodney_alcala.blend](rodney-alcala/CHR_rodney_alcala.blend): Pembawaacara, Penanya, Peserta1, Peserta2, Peserta3
- Properti: [PROP_rodney_alcala.blend](rodney-alcala/PROP_rodney_alcala.blend): kamera foto, kantong bukti, kotak foto, kuitansi, mikrofon, poster dicari, tv tabung
- Lokasi: [SET_gudang_sewa.blend](rodney-alcala/SET_gudang_sewa.blend)
- Lokasi: [SET_panggung_jodoh.blend](rodney-alcala/SET_panggung_jodoh.blend)

### takahiro-shiraishi

**Tidak disarankan**: aset simbolis saja.

[Riset](../dokumen/riset-kasus-gelap/takahiro-shiraishi.md) · [Lembar gambar](qa/lembar_takahiro-shiraishi.png)

- Tokoh: [CHR_takahiro_shiraishi.blend](takahiro-shiraishi/CHR_takahiro_shiraishi.blend): Bayangan, Kakak, Polisi
- Properti: [PROP_takahiro_shiraishi.blend](takahiro-shiraishi/PROP_takahiro_shiraishi.blend): hp kakak, hp pesan, sembilan lilin
- Lokasi: [SET_kamar_kecil.blend](takahiro-shiraishi/SET_kamar_kecil.blend)
- Lokasi: [SET_peron.blend](takahiro-shiraishi/SET_peron.blend)

### wowon-aki-banyu

[Riset](../dokumen/riset-kasus-gelap/wowon-aki-banyu.md) · [Lembar gambar](qa/lembar_wowon-aki-banyu.png)

- Tokoh: [CHR_wowon_aki_banyu.blend](wowon-aki-banyu/CHR_wowon_aki_banyu.blend): Dukun, Rekan1, Rekan2, Tetangga, Tkw
- Properti: [PROP_wowon_aki_banyu.blend](wowon-aki-banyu/PROP_wowon_aki_banyu.blend): amplop uang, cangkul, garis polisi, hp jadul, kopi tubruk, sekop, sesajen, tas paspor, wayang golek
- Lokasi: [SET_kontrakan.blend](wowon-aki-banyu/SET_kontrakan.blend)
- Lokasi: [SET_rumah_cianjur.blend](wowon-aki-banyu/SET_rumah_cianjur.blend)

## Aset lama yang juga cocok

- Kantor polisi: `dukun-as/assets/SET_kantor_polisi.blend`
- Ruang sidang: `dukun-as/assets/SET_pengadilan.blend`

## Membangun ulang atau mengubah

Modelnya dibuat dari skrip: `scripts/kasus_a.py`, `kasus_b.py`, `kasus_c.py`, alat bersama `scripts/kg.py`. File `.blend` akan tertimpa saat dibangun ulang.

- Bangun: `bash qa/bangun.sh "<kasus> chr prop veh set"` atau `"<kasus> set:<lokasi>"`
- Pratinjau: `bash qa/pratinjau.sh <kasus>/<file>.blend`
- Cek semua file dan perbarui katalog.json: `blender -b --factory-startup -P scripts/audit.py`
