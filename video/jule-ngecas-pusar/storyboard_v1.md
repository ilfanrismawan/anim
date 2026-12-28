# Storyboard v1: `jule-ngecas-pusar` (3D, 9:16, 60 fps, Eevee, Clay/Stylized)

- Mengikuti `script_vo.md` v1. Waktu masih **estimasi**. Setelah VO direkam dan di-align Whisper, kunci frame per segmen (frame = dtk × 60).
- **Gaya kamera: terasa one-shot** seperti video 2D Jule dan mie ayam. Tidak ada cut yang terlihat. Video dirender per segmen supaya bisa dicicil di Vast.ai, dan setiap sambungan disembunyikan lewat "portal": masuk/keluar layar HP, cahaya pusar memenuhi frame, whip pan, atau lewat jendela.
- **Jangkar kamera:** HP Jule dan angka baterainya. Kamera hampir selalu bisa melihat HP atau kabel dari pusar, sehingga penonton terus memantau tujuannya (100% sebelum jam 7).
- Tanpa teks hook. Tulisan di layar hanya bagian dari dunia cerita: layar HP, jam, nota servis, papan konter. Semua generik, tanpa logo merek.
- Visual tetap ringan: tidak ada gore atau jumpscare. Kabel **tidak pernah** dicolok dari tubuh ke stopkontak, tiang, atau gardu.

## Segmen

| Seg | Baris | Est. dtk | Kamera & aksi | Sambungan keluar | 🔋 |
|---|---|---|---|---|---|
| S01 | 1 | 0,0–2,9 | **Frame 1:** makro pusar menyala pink, kabel tertancap, HP di atas perut berkedip "1%", percikan kecil. Dolly mundur 15 cm | Dorong masuk ke pusar, cahaya pink memenuhi frame | 1% |
| S02 | 2 | 2,9–8,6 | Di dalam: tampilan x-ray biru. Tulang rusuk berubah satu per satu jadi sel baterai (ikut ritme kata). Globe mini berputar di tempat lambung | Tarik keluar lewat pusar, cahaya pink lagi | 1% |
| S03 | 3 | 8,6–12,1 | Keluar dari pusar, kamera crane naik ke wajah Jule yang duduk bersila di kasur dan menatap kamera datar. Rambut pirang, hoodie lilac, jepit rambut pink | Pan cepat ke HP di tangan Jule | 1% |
| S04 | 4–5 | 12,1–21,6 | Layar HP memenuhi frame: "1%" merah dan notif "Ujian online 07.00". Mundur: jam dinding 23.59. Jule membongkar laci (barang beterbangan: kaus kaki, mi instan generik, remote), lalu menatap pusarnya. "Klik", kabel masuk pusar | Close-up kabel tertancap | 1% → 2% |
| S05 | 6–7 | 21,6–32,3 | Jam berganti 00.00. Cahaya pink kecoklatan menyembur dari bawah hoodie. Pada "kecerahan full", seluruh frame overexposed putih, lalu turun: kucing di kasur sudah berkacamata hitam, poster di dinding memudar | Whip pan ke jendela | 2% → 12% |
| S06 | 8 | 32,3–38,1 | Kamera mundur menembus jendela ke gang malam: antrean tetangga clay membawa rice cooker, dispenser, dan kipas. Kabel mereka masuk lewat jendela ke pusar Jule. Angka baterai di layar HP turun cepat | Dorong balik masuk jendela | 12% → 3% |
| S07 | 9–12 | 38,1–51,2 | Semua alat mati serempak, hening, perut Jule bergetar. Suara berat: pusar berkedip seirama suku kata. **INNAMAA:** zoom kencang ke wajah Jule, potong cepat (masih dalam satu gerak) ke kucing shock dengan bulu berdiri. Lalu gelembung voice note raksasa keluar dari pusar: gelombang suara + foto profil wali kelas clay generik | Gelembung memenuhi frame lalu pecah | 3% |
| S08 | 13–14 | 51,2–59,0 | Jule menengadah ke jendela, sinar bintang tersedot ke pusar. Kedua matanya mulai berkedip oranye "tik-tok". Kamera ikut cahaya sein menyusuri lorong ke dapur: kucing tidur di atas kulkas (kalimat Arab) | Cahaya sein berkedip memenuhi frame, transisi ke cahaya pagi | 3% → 1% |
| S09 | 15 | 59,0–64,4 | Pagi. Kamera turun dari langit: Jule tergeletak di trotoar depan konter pulsa generik (papan "KONTER", rak voucher tanpa merek). Badannya berpendar, mata masih berkedip sein. Penjaga konter clay mengintip | Jule bangkit, kamera ikut berjalan ke gerbang sekolah | 1% → 47% |
| S10 | 16 | 64,4–70,9 | Kelas (aset `ENV_Kelas`): Jule di bangku belakang sedang live sambil memegang HP, badan masih berpendar. Teman sekelas clay menoleh pelan dan datar. Pose ini dibuat supaya mudah dikenali sebagai "tipe teman" | Dolly melewati pintu kelas, masuk ke meja servis | 47% → 88% |
| S11 | 17 | 70,9–77,8 | Meja tukang servis (lampu meja, obeng, multimeter generik). Lutut Jule ditekuk dan berbunyi "kriet" seperti engsel. Nota tagihan disodorkan: "BAYAR: 10 GB". Keluarga clay menggeleng | Push ke HP di meja | 88% → 99% |
| S12 | 18–19 | 77,8–akhir | Jam 07.00. Layar HP hijau "100%". Notif muncul: "Ujian online: **kemarin**". Jule membeku, jeda ±1 dtk. Baterai langsung anjlok ke 1%. Jule menghela napas, mencolokkan kabel ke pusar lagi, dan kamera masuk makro sampai **komposisinya sama dengan frame 1 (loop)** | – | 100% → 1% |

## Aset

| Aset | Sumber | Status |
|---|---|---|
| Jule blonde (rig, pose, ekspresi) | `video/begadang-subuh/assets/characters_begadang.blend` | **Pakai ulang**. Tambah jepit rambut pink, lepas headset, tambah kontrol `glow` (pendar badan) dan `sein` (mata oranye berkedip) |
| Kamar remaja (kasur, laci, poster, jendela, jam dinding) | `video/begadang-subuh/assets/SET_kamar_gamer.blend` | Pakai ulang, tambah jam dinding dan laci yang bisa dibuka |
| HP + UI layar | `video/begadang-subuh/assets/props_begadang.blend` + `scripts/make_ui.py` | Pakai ulang. UI baru: baterai 1%/12%/47%/100%, notif "Ujian online 07.00", notif "kemarin", voice note grup kelas |
| Kucing clay | `video/ketindihan-sosok/assets/PROP_cat_clay.blend` atau `video/bulu-kuduk/assets/CHR_cat.blend` | Pakai ulang. Tambah kacamata hitam dan pose shock (bulu berdiri) |
| Tetangga clay (ibu, bapak) | `video/pocong-ketuk-panto/assets/CHR_ibu.blend`, `CHR_bapak.blend` | Pakai ulang, ganti warna baju |
| Rice cooker | `video/rice-cooker-matang/assets/rice_cooker_body.blend` | Pakai ulang (skala kecil, tambah kabel) |
| Kelas + teman sekelas | `video/kalo-maneh-hamil-ban-stum/assets/env_sekolah/ENV_Sekolah.blend` (`ENV_Kelas`) + `CHR_kid` | Pakai ulang |
| Kabel charger dari pusar (kurva + colokan, kontrol `plug`) | – | **Baru** |
| FX pusar menyala pink kecoklatan + percikan | – | **Baru** (emission + partikel) |
| Tampilan x-ray tulang rusuk → sel baterai + globe mini | – | **Baru** |
| Gelembung voice note 3D | – | **Baru** |
| Dapur + kulkas | – | **Baru** (sederhana) |
| Konter pulsa generik + trotoar pagi | – | **Baru** |
| Meja tukang servis + nota "BAYAR: 10 GB" | – | **Baru** |
| Dispenser, kipas angin | `ketika-maneh-jadi-mie-ayam` (kipas) atau baru | Cek dulu |

## Audio (setelah VO direkam)
- BGM **horor gelap** yang dimainkan serius (deadpan), bukan musik komedi. Lihat memory selera audio.
- SFX rekaman asli yang cocok dengan kata VO: colokan "klik", dengung listrik saat pusar menyala, notif HP, getar HP silent, "kriet" engsel, sein motor "tik-tok", dengkur kucing, suara VN WhatsApp-like generik (tanpa sound asli aplikasi).
- Suara berat di baris 10: VO pemilik channel diturunkan pitch-nya, sama seperti baris "Tolong, belikan saya speaker mesjid" di video 2D.
- Mix -14 LUFS. BGM ducking saat VO, dan sunyi total ±0,4 dtk sebelum INNAMAA.

## Render & handoff
- Bangun per segmen (`scenes/S01.blend` … `S12.blend`), contact sheet 5 frame/segmen untuk QC, lalu render full di Vast.ai (memory: render full di Vast.ai, revisi lokal).
- Subtitle kata per kata bahasa Indonesia dari Whisper. Kalimat Arab ditulis huruf Arab. Matikan auto captions CapCut.
