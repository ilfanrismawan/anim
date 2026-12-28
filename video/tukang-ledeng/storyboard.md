# Storyboard v1: Tukang Ledeng (9:16, 60 fps, Eevee, Clay/Stylized)

Dibuat oleh `scripts/buat_storyboard.py`; ubah daftar shot di skrip itu, lalu jalankan ulang.

- **Mengikuti `naskah_final.md`** dan `postproduction/capcut_handoff/voice_over_final.wav` (91,64 dtk). Potongan shot dikunci ke awal kata dari rekaman. Frame dihitung dari 1.
- 37 shot, 5498 frame; rata-rata 2,5 dtk, terpendek 1,21, terpanjang 3,85; dekat 51%, sedang 38%, lebar 11%.
- **Status:** disetujui 28 Des 2026. Semua 33 aset sudah dibuat (`assets/README.md`). Render shot belum.
- **Konflik frame 1:** tutup saluran setengah terangkat, air keruh meluap, maneh menutup hidung.
- **Konflik VO ≤2 dtk:** "You buka saluran mampet."
- **Tanpa teks hook.** Teks di layar hanya milik benda di adegan (surat, kalender, formulir, label map), semuanya bahasa Indonesia.

## Ide visual utama: cangkir hijau
Penghuni yang bercanda soal ayam goreng memegang cangkir hijau. Cangkir itu muncul lagi di depan kamar loteng, lalu di samping surat protes. Penonton bisa menebak sendiri, dan jawabannya terbukti lewat benda, bukan lewat muka pelaku. **Hijau hanya untuk cangkir ini.** Cangkirnya rekaan, bukan fakta kasus.

## Aturan visual kasus nyata
- **Isi saluran tidak pernah diperlihatkan.** Pertama kali saluran terlihat isinya, saluran itu sudah kosong (S16).
- Korban: tanpa wajah, nama, jenazah, atau adegan kejahatan. Diwakili lilin (S29).
- Pelaku: siluet atau tangan saja, tidak meniru wajah aslinya, tidak direkam dari low angle. Satu-satunya pengecualian adalah sepatunya yang kabur di S13.
- Cara membunuh, perlakuan terhadap jasad, dan pembakaran di alamat lama tidak digambarkan. Halaman di S30 kosong.
- Tanpa lambang polisi, nomor rumah, nama jalan, merek, atau tiruan rumah aslinya.
- Setelah S23 ("Itu manusia") tidak ada lelucon visual lagi.
- Warna: malam biru dingin, pagi abu-abu, lorong kuning redup, kantor polisi pucat.

## Alur shot

| Shot | Dtk | Frame | VO | Subtitle | Visual | Aset |
|---|---|---|---|---|---|---|
| S01 | 0,00–1,80 | 1–108 | You buka saluran mampet, | Kamu buka saluran mampet, | **Konflik frame 1:** tutup saluran di halaman sudah setengah terangkat, air keruh meluap di tepinya. Maneh jongkok, satu lengan menutup hidung, senter di tangan lain | SET_halaman<br>CHR_maneh<br>PROP_tutup_saluran<br>PROP_senter |
| S02 | 1,80–3,10 | 109–186 | isinyah daging. | isinya daging. | Dari dalam saluran melihat ke atas: lubang bundar terang, muka maneh muncul di tepinya dan langsung mundur sedikit | SET_potongan_pipa<br>CHR_maneh<br>PROP_senter |
| S03 | 3,10–5,70 | 187–342 | Salah satu penghuninyah malah santai: | Salah satu penghuninya malah santai: | Penghuni berdiri di ambang pintu dengan **cangkir hijau** mengepul. Lampu lorong di belakangnya membuat mukanya gelap | SET_halaman<br>CHR_Pelaku<br>PROP_cangkir_hijau |
| S04 | 5,70–7,49 | 343–449 | "Paling ayam goyeng." | "Paling ayam goyeng." | Bayangan ucapannya: paha ayam goreng clay meluncur masuk kloset, air berputar | PROP_ayam_goreng<br>PROP_kloset |
| S05 | 7,49–10,15 | 450–609 | Tapi kata you mah, ini nteu mirip ayam. | Tapi menurut kamu, ini nggak mirip ayam. | Maneh menatap ke bawah ke lubang, lalu ke arah pintu, satu alis naik. Tidak yakin | SET_halaman<br>CHR_maneh<br>PROP_senter |
| S06 | 10,15–12,93 | 610–776 | Jadi, siapaha yang ngabuang ke saluran? | Jadi, siapa yang buang ke saluran? | Kamera naik dari lubang ke muka rumah. Jendela menyala satu per satu, tiap jendela punya siluet penghuni. Jendela loteng paling akhir | SET_halaman<br>CHR_Penghuni1<br>CHR_Penghuni2 |
| S07 | 12,93–14,57 | 777–874 | Ini kasus nyata, di London, | Ini kasus nyata, di London, | Deret rumah bata malam hari setelah hujan, cerobong dan lampu jalan. Mobil van tukang ledeng lewat | SET_jalan_london<br>VEH_van_ledeng |
| S08 | 14,57–17,61 | 875–1057 | tahun 1983. | tahun 1983. | Kalender sobek "FEBRUARI 1983" di samping telepon putar yang berdering | PROP_kalender<br>PROP_telepon |
| S09 | 17,61–20,52 | 1058–1231 | You teh tukang ledeng, dipanggil ke hiji kosan. | Kamu tukang ledeng, dipanggil ke satu kos-kosan. | Maneh turun dari van membawa kotak alat, berjalan ke pintu rumah yang lampunya menyala | SET_halaman<br>VEH_van_ledeng<br>CHR_maneh<br>PROP_kotak_alat |
| S10 | 20,52–22,42 | 1232–1345 | Penghuninyah pengen cepet beres. | Penghuninya pengen cepat beres. | Tiga penghuni antre di depan kamar mandi, handuk di pundak, menatap pintu yang terkunci | SET_koridor<br>CHR_Penghuni1<br>CHR_Penghuni2<br>CHR_Penghuni3 |
| S11 | 22,42–25,45 | 1346–1527 | Udah ribut, malah aya yang nulis surat protes. | Sudah ribut, malah ada yang menulis surat protes. | Tangan menulis surat: "SALURAN KAMI MAMPET. MOHON SEGERA DIPERBAIKI." Hanya tangan, pena, dan kertas | PROP_surat<br>PROP_tangan_pelaku |
| S12 | 25,45–28,83 | 1528–1730 | Tapi udah poék. Jadi diperiksainnyah keisukannyah. | Tapi sudah gelap. Jadi diperiksanya besoknya. | Langit jadi gelap, lampu halaman menyala. Maneh menutup saluran, mengangkat kotak alat, lalu pergi | SET_halaman<br>CHR_maneh<br>PROP_tutup_saluran<br>PROP_kotak_alat |
| S13 | 28,83–31,65 | 1731–1899 | Ad-dalwu yuhibbul-muusiiqaa. | اَلدَّلْوُ يُحِبُّ الْمُوسِيقَى | Malam. Ember di halaman bergoyang mengikuti tetesan air keran. Di latar yang kabur, sepasang sepatu turun tangga pelan-pelan | SET_halaman<br>PROP_ember<br>CHR_Pelaku |
| S14 | 31,65–34,53 | 1900–2072 | Keisukan harinyah, you buka lagih tutupnyah. | Besok harinya, kamu buka lagi tutupnya. | Pagi berkabut. Maneh kembali bersama atasannya dan menarik tutup saluran dengan kait | SET_halaman<br>CHR_maneh<br>CHR_Atasan<br>PROP_tutup_saluran |
| S15 | 34,53–36,13 | 2073–2168 | INNAMAA SYUDUDUU!! | INNAMAA SYUDUDUU!! | Muka maneh membeku, mata membesar, topinya melorot | SET_halaman<br>CHR_maneh |
| S16 | 36,13–39,91 | 2169–2395 | Dagingnyah ilang. Padahal you can ngabersihin naon-naon. | Dagingnya hilang. Padahal kamu belum membersihkan apa-apa. | Dari atas: saluran kosong, airnya jernih dan memantulkan langit. Kamera mundur, kotak alat di sampingnya masih terkunci | SET_halaman<br>PROP_tutup_saluran<br>PROP_kotak_alat<br>CHR_maneh |
| S17 | 39,91–43,63 | 2396–2618 | Berarti semalem, aya yang ngecicing-cicing ngenyokotin. | Berarti semalam, ada yang diam-diam mengambil. | **Waktu mundur di kamera yang sama:** pagi berubah jadi malam. Di samping ember tadi, siluet jongkok membuka tutup saluran dan mengisi ember | SET_halaman<br>CHR_Pelaku<br>PROP_ember<br>PROP_tutup_saluran |
| S18 | 43,63–46,09 | 2619–2765 | Tapi masih aya sisa, di hiji pipa. | Tapi masih ada sisa, di satu pipa. | Senter maneh menyusuri dinding saluran dan berhenti di satu mulut pipa. Alis maneh turun | SET_potongan_pipa<br>CHR_maneh<br>PROP_senter |
| S19 | 46,09–48,42 | 2766–2905 | Jadi you cek, nyambungnyah ke mana. | Jadi kamu cek, nyambungnya ke mana. | Rumah terpotong seperti rumah boneka. Titik cahaya senter masuk ke pipa dan mulai merambat naik | SET_potongan_rumah |
| S20 | 48,42–50,79 | 2906–3047 | Ternyata, ke kamar paling atas. | Ternyata, ke kamar paling atas. | Cahaya berhenti di loteng. Lampu kamar loteng menyala, kamarnya kosong | SET_potongan_rumah |
| S21 | 50,79–52,54 | 3048–3152 | Jadi you teh telepon pulici. | Jadi kamu telepon polisi. | Maneh di dalam bilik telepon, gagang di telinga, kaca berembun | PROP_bilik_telepon<br>CHR_maneh<br>PROP_telepon |
| S22 | 52,54–55,60 | 3153–3336 | Sisanyah diperiksa. Dan itu lain ayam. | Sisanya diperiksa. Dan itu bukan ayam. | Formulir pemeriksaan dengan satu kotak tersegel polos di sampingnya. Pena mencoret kata "AYAM" | PROP_formulir<br>PROP_kotak_bukti |
| S23 | 55,60–56,81 | 3337–3409 | Itu manusia. | Itu manusia. | **Semua diam.** Maneh melepas topi dan menunduk | SET_kantor_polisi<br>CHR_maneh |
| S24 | 56,81–58,83 | 3410–3530 | Yang tinggal di atas lagi kerja. | Yang tinggal di atas lagi kerja. | Pintu kamar loteng tertutup, gantungan mantel kosong. Di rak kecil samping pintu ada **cangkir hijau** | SET_koridor<br>PROP_cangkir_hijau |
| S25 | 58,83–60,64 | 3531–3638 | Tetangganyah nteu terlalu kenal. | Tetangganya nggak terlalu kenal. | Dua penghuni di tangga saling pandang, lalu sama-sama mengangkat bahu | SET_koridor<br>CHR_Penghuni1<br>CHR_Penghuni2 |
| S26 | 60,64–62,40 | 3639–3744 | Jadi pulici nungguin si dia pulang, | Jadi polisi menunggu dia pulang, | Dua polisi berdiri diam di lorong gelap. Bayangan orang naik tangga muncul di dinding | SET_koridor<br>CHR_Polisi1<br>CHR_Polisi2 |
| S27 | 62,40–65,44 | 3745–3926 | terus nanya: "Ini satu orang, atau dua?" | lalu tanya: "Ini satu orang, atau dua?" | Polisi bertanya, buku catatan terbuka. Bahu siluet di depan | SET_kantor_polisi<br>CHR_Polisi1<br>CHR_Pelaku |
| S28 | 65,44–67,29 | 3927–4037 | si Dia jawab: "Lima belas. | Dia jawab: "Lima belas. | Siluet dari samping, tidak bergerak. Pena polisi berhenti menulis | SET_kantor_polisi<br>CHR_Pelaku<br>CHR_Polisi1 |
| S29 | 67,29–68,64 | 4038–4118 | Meureun genep belas." | Mungkin enam belas." | Deret 15 lilin menyala di ruang gelap. Lilin ke-16 berkedip, belum pasti menyala | PROP_lilin |
| S30 | 68,64–71,21 | 4119–4273 | Di tempat lamanyah, si dia punya halaman. | Di tempat lamanya, dia punya halaman. | Rumah lain di lantai dasar. Pintu belakang terbuka ke halaman kosong yang berkabut | SET_rumah_lama |
| S31 | 71,21–74,58 | 4274–4475 | Di kamar atas enggak aya. Jadi, lewat saluran. | Di kamar atas nggak ada. Jadi, lewat saluran. | Jendela loteng dari luar: di bawahnya hanya dinding. Kamera turun mengikuti pipa sampai ke tutup saluran | SET_halaman<br>PROP_tutup_saluran |
| S32 | 74,58–76,41 | 4476–4585 | Dan you pernah ketemu orangnyah. | Dan kamu pernah ketemu orangnya. | Maneh berhenti melangkah di halaman. Matanya pelan-pelan naik ke arah pintu | SET_halaman<br>CHR_maneh |
| S33 | 76,41–79,32 | 4586–4759 | si Dia yang bilang: paling ayam goyeng. | Dia yang bilang: paling ayam goyeng. | **Jawaban:** pintu, siluet, dan kamera yang sama dengan S03. Kamera turun ke **cangkir hijau** di tangannya | SET_halaman<br>CHR_Pelaku<br>PROP_cangkir_hijau |
| S34 | 79,32–82,11 | 4760–4927 | Surat protes tea? Dia juga yang nulis. | Surat protes tadi? Dia juga yang menulis. | Surat dari S11 dengan tangan yang sama. Kamera mundur, dan **cangkir hijau** masuk frame di samping kertas | PROP_surat<br>PROP_tangan_pelaku<br>PROP_cangkir_hijau |
| S35 | 82,11–84,03 | 4928–5042 | Namanyah Dennis Nilsen. | Namanya Dennis Nilsen. | Map kasus di meja polisi, labelnya "DENNIS NILSEN, 1983" | PROP_map<br>SET_kantor_polisi |
| S36 | 84,03–87,88 | 5043–5273 | Si éta dihukum seumur hirup, teu pernah bebas sampé ka modar. | Dia dihukum seumur hidup, nggak pernah bebas sampai mati. | Pintu sel menutup. Cahaya jendela bergeser di dinding, musim berganti, lalu cahayanya padam | SET_sel |
| S37 | 87,88–91,64 | 5274–5498 | Dan kenyahoannyah, gara-gara saluran yang dia protes sendiri. | Dan ketahuannya, gara-gara saluran yang dia protes sendiri. | **Loop:** surat protes jatuh di tanah basah. Tangan maneh meraih tutup saluran, dan frame terakhir sama dengan S01 | SET_halaman<br>CHR_maneh<br>PROP_surat<br>PROP_tutup_saluran<br>PROP_senter |

## Kamera

Koordinat Blender: x 0 = kiri, y 0 = bawah. Arahkan dengan `compose_camera.aim_at_screen()`.

| Shot | Ukuran | Sudut | Gerak | Lensa | Posisi subjek | Aturan & ruang | QC Komposisi (rencana) |
|---|---|---|---|---|---|---|---|
| S01 | MS | low angle dari tanah | dolly-in pelan | 28mm | mata maneh (0,36; 0,70) | thirds; tutup saluran jadi foreground di (0,64; 0,42) | masalah terbaca tanpa suara; isi saluran tertutup bibir lubang; **catat komposisi ini untuk S37** |
| S02 | CU | POV dari dalam | terkunci | 35mm | mata maneh (0,50; 0,66) | center_symmetry: lubang bundar membingkai muka maneh | **isi saluran tidak pernah diperlihatkan**; yang bercerita hanya reaksi maneh |
| S03 | MLS | eye level 3/4 | dolly-in pelan | 50mm | cangkir hijau (0,62; 0,60) | frame within a frame: kusen pintu; look room kiri ke arah maneh | cangkir jadi titik paling jenuh; muka tidak terlihat, tapi jangan dibuat menyeramkan (setup S33) |
| S04 | CU | high angle | terkunci | 65mm | paha ayam (0,44; 0,62) | phi; bibir kloset sebagai bingkai | lucu dan bersih; tanpa merek atau kemasan ayam |
| S05 | MCU | eye level 3/4 | dolly-in pelan | 85mm | mata maneh (0,36; 0,67) | thirds; look room kanan ke pintu | dua arah lirikan terbaca; senter memberi cahaya dari bawah |
| S06 | WS | low angle | pedestal naik | 24mm | jendela loteng (akhir) (0,40; 0,70) | leading lines: pipa di dinding menuju atas | semua jendela sama terang, supaya loteng tidak jadi bocoran |
| S07 | WS | high angle | truk lateral | 35mm | van (0,38; 0,58) | leading lines: deret rumah | tanpa nama jalan, nomor rumah, atau ikon wisata; bukan tiruan rumah aslinya |
| S08 | CU | samping 30° | terkunci | 85mm | angka tahun (0,42; 0,64) | phi; telepon di foreground kanan | diam ±2 dtk disengaja (jeda rekaman); telepon bergetar supaya tetap hidup |
| S09 | FS | belakang 3/4 | ikut objek | 35mm | maneh (0,36; 0,60) | lead room kanan ke pintu | kaki di atas zona caption; kotak alat jelas (setup S16) |
| S10 | MCU | samping 30° | terkunci | 50mm | mata penghuni terdepan (0,36; 0,67) | leading lines: antrean ke pintu | kaki mengetuk lantai bergantian; pelaku tidak ada di antrean |
| S11 | ECU | top-down | terkunci | 85mm | judul surat (0,42; 0,63) | phi; tepi kiri meja sengaja gelap | tulisan selesai di 24,9 dtk; **cangkir hijau ada di luar frame** (dibayar S34) |
| S12 | MLS | high angle | dolly-out | 35mm | maneh (0,40; 0,60) | negative_space: halaman kosong di kanan | tutup saluran tertutup rapat sebelum 28,5 dtk |
| S13 | CU | low angle dari tanah | terkunci | 65mm | ember (0,40; 0,56) | thirds; sepatu blur di (0,72; 0,60) | y 0,74–0,84 bersih untuk teks Arab; sepatu hanya petunjuk, jangan difokus |
| S14 | MLS | samping 30° | dolly-in pelan | 50mm | mata maneh (0,36; 0,66) | diagonal: maneh, kait, tutup | tutup mulai terangkat di kata "buka"; atasan di latar kanan |
| S15 | CU | low angle | handheld kecil | 28mm | mata maneh (0,50; 0,68) | center_symmetry: beat reaksi menatap lensa | kaget saja, tanpa jumpscare; topi tidak menutupi mata |
| S16 | MS | top-down | dolly-out | 50mm | lubang saluran (0,42; 0,62) | phi; kotak alat masuk di (0,68; 0,46) | pertama kalinya isi saluran terlihat, dan isinya kosong; gembok kotak alat jelas di "belum" |
| S17 | WS | high angle | terkunci | 28mm | siluet (0,62; 0,58) | frame within a frame: dilihat dari jendela | siluet membelakangi kamera; isi ember tidak terlihat; high angle, bukan low |
| S18 | MCU | eye level samping | pan ke kanan | 50mm | mata maneh (0,34; 0,66) | thirds; mulut pipa di (0,68; 0,58) | dalam pipa gelap; sisa tidak diperlihatkan |
| S19 | FS | samping datar | pedestal naik | 50mm | titik cahaya (0,40; 0,60) | leading lines: pipa vertikal | satu pipa saja yang menyala; lantai yang dilewati mudah dihitung |
| S20 | CU | low angle | terkunci | 85mm | jendela loteng (0,62; 0,68) | thirds; atap miring sebagai garis arah | kamar rapi dan kosong; tidak ada benda mencurigakan |
| S21 | MCU | eye level 3/4 | terkunci | 65mm | mata maneh (0,64; 0,67) | frame within a frame: kusen bilik; look room kiri | bilik polos tanpa lambang atau tulisan |
| S22 | ECU | top-down | terkunci | 100mm | kata AYAM (0,44; 0,62) | phi; kotak bukti blur di foreground | coretan selesai di 55,0 dtk; isi kotak tidak terlihat; tidak ada tulisan "MANUSIA" |
| S23 | MCU | eye level frontal | terkunci | 85mm | mata maneh (0,36; 0,67) | negative_space: ruang gelap di kanan | hormat, tanpa ekspresi komedi; mulai dari sini tidak ada lelucon visual |
| S24 | MS | eye level 3/4 | dolly-in pelan | 35mm | pintu loteng (0,40; 0,64) | leading lines: anak tangga ke pintu | cangkir kecil di (0,70; 0,50), terlihat tapi tidak ditunjuk kamera |
| S25 | MCU | eye level samping | terkunci | 65mm | mata penghuni terdekat (0,34; 0,67) | thirds; dua muka di dua garis sepertiga | **pemicu share**: gestur "nggak kenal" terbaca dalam 1 dtk |
| S26 | MLS | high angle | dolly-in pelan | 28mm | polisi terdekat (0,36; 0,60) | diagonal: polisi ke bayangan di kanan atas | bayangan ukuran normal, bukan bayangan monster |
| S27 | MCU | OTS bahu pelaku | dolly-in pelan | 65mm | mata polisi (0,64; 0,67) | thirds; bahu siluet di foreground kiri | garis 180°: pelaku kiri, polisi kanan di semua adegan meja |
| S28 | CU | samping 30° | terkunci | 50mm | kepala siluet (0,36; 0,66) | thirds; pena polisi terang di (0,66; 0,48) | yang bereaksi hanya pena; siluet tanpa detail muka |
| S29 | MLS | low angle | dolly-out | 35mm | lilin ke-16 (0,62; 0,58) | thirds; deret lilin ke latar | penghormatan untuk korban; jumlah lilin tepat 16 dan terbaca di akhir gerak |
| S30 | WS | eye level | dolly-in pelan | 24mm | pintu ke halaman (0,42; 0,60) | frame within a frame: kusen pintu belakang | halaman kosong; **tidak ada api, asap, atau galian** |
| S31 | MS | high angle | pedestal turun | 35mm | pipa (0,40; 0,62) | leading lines: pipa dari loteng ke tanah, kebalikan S19 | awal di jendela dan akhir di tutup saluran sama-sama bersih |
| S32 | CU | eye level 3/4 | dolly-in pelan | 85mm | mata maneh (0,36; 0,68) | thirds; look room kanan ke pintu | sadar, bukan kaget; satu pantulan cahaya di mata |
| S33 | MLS | eye level 3/4 | dolly-in pelan | 50mm | cangkir hijau (0,62; 0,60) | frame within a frame: komposisi awal = S03 | penonton harus langsung mengenali adegan S03; cangkir memenuhi 25% frame di "goyeng" |
| S34 | CU | top-down | dolly-out | 65mm | judul surat (0,42; 0,63) | phi; cangkir muncul di (0,70; 0,52) | frame awal sama dengan S11; cangkir terlihat utuh di kata "nulis" |
| S35 | ECU | samping 30° | terkunci | 100mm | nama di label (0,44; 0,62) | phi; lampu meja dari kiri | nama terbaca di HP; tanpa foto atau tiruan mukanya |
| S36 | MS | high angle | dolly-out | 28mm | kotak cahaya jendela (0,40; 0,62) | negative_space: sel kosong | sel kosong, tanpa sosok; padam di 87,2 dtk; penjara tidak diberi nama |
| S37 | MS | low angle dari tanah | terkunci | 28mm | mata maneh (0,36; 0,70) | thirds; komposisi akhir = S01 | surat terbaca di 89,4 dtk; pose akhir cocok dengan frame 1 supaya loop mulus |

## Benda yang muncul lagi

| Pertama | Dibayar | Isi |
|---|---|---|
| S03 cangkir hijau | S24, S33, S34 | Petunjuk, lalu bukti siapa orangnya |
| S11 surat protes | S34, S37 | Penulisnya ternyata pelaku |
| S13 sepatu di latar | S17 | Yang turun malam itu |
| S09 kotak alat | S16 | Belum dibuka, jadi bukan maneh yang membersihkan |
| S19–S20 pipa naik ke loteng | S31 pipa turun | Penemuan, lalu alasannya |
| S01 tutup saluran | S37 | Loop |

## Kebutuhan aset
33 aset: 17 baru, 11 diubah dari aset lama, 5 dipakai ulang.

| Aset | Status | Sumber atau isi | Shot |
|---|---|---|---|
| `PROP_ayam_goreng` | baru | paha ayam clay, tanpa merek | S04 |
| `PROP_bilik_telepon` | baru | bilik kaca polos | S21 |
| `PROP_cangkir_hijau` | baru | **kunci cerita**; satu-satunya benda hijau di video | S03, S24, S33, S34 |
| `PROP_ember` | baru | ember seng, bisa bergoyang | S13, S17 |
| `PROP_formulir` | baru | daftar jenis, kata AYAM dicoret | S22 |
| `PROP_kloset` | baru | kloset putih, air berputar | S04 |
| `PROP_kotak_alat` | baru | kotak alat merah bergembok | S09, S12, S16 |
| `PROP_kotak_bukti` | baru | kotak tersegel buram | S22 |
| `PROP_tutup_saluran` | baru | tutup besi, kait, air di dalam (keruh / jernih) | S01, S12, S14, S16, S17, S31, S37 |
| `SET_halaman` | baru | halaman samping rumah, pintu, tangga luar, pipa dinding, tutup saluran; lampu `malam`, `pagi` | S01, S03, S05, S06, S09, S12, S13, S14, S15, S16, S17, S31, S32, S33, S37 |
| `SET_jalan_london` | baru | deret rumah bata generik; bisa memakai muka rumah dari `SET_halaman` | S07 |
| `SET_koridor` | baru | lorong, tangga, pintu kamar mandi, pintu loteng | S10, S24, S25, S26 |
| `SET_potongan_pipa` | baru | bagian dalam saluran dan mulut pipa | S02, S18 |
| `SET_potongan_rumah` | baru | rumah terpotong 4 lantai, satu pipa bisa menyala | S19, S20 |
| `SET_rumah_lama` | baru | ruang lantai dasar dan halaman kosong | S30 |
| `SET_sel` | baru | sel kosong, cahaya jendela bisa bergeser | S36 |
| `VEH_van_ledeng` | baru | van polos tanpa merek | S07, S09 |
| `CHR_Atasan` | ubah | varian maneh: badan lebih besar, kumis, baju kerja sama | S14 |
| `CHR_Pelaku` | ubah | `video/disket-btk/assets/CHR_disketbtk.blend`; siluet, kemeja polos, tidak meniru orang aslinya | S03, S13, S17, S27, S28, S33 |
| `CHR_Penghuni1` | ubah | `video/dukun-as/assets/CHR_dukunas.blend` (Warga1); baju tidur, handuk | S06, S10, S25 |
| `CHR_Penghuni2` | ubah | Warga2; jaket, handuk | S06, S10, S25 |
| `CHR_Penghuni3` | ubah | Warga3; piyama, handuk | S10 |
| `CHR_maneh` | ubah | `video/begadang-subuh/assets/characters_begadang.blend`; tambah baju kerja, topi, sarung tangan | S01, S02, S05, S09, S12, S14, S15, S16, S18, S21, S23, S32, S37 |
| `PROP_kalender` | ubah | `video/disket-btk/assets/PROP_disketbtk.blend`; teks Februari 1983 | S08 |
| `PROP_map` | ubah | `video/disket-btk/assets/PROP_disketbtk.blend`; label baru | S35 |
| `PROP_surat` | ubah | `video/disket-btk/assets/PROP_disketbtk.blend`; isi surat baru | S11, S34, S37 |
| `PROP_tangan_pelaku` | ubah | `dukun-as` PROP_tangan_polisi; manset kemeja polos | S11, S34 |
| `PROP_telepon` | ubah | `video/disket-btk/assets/PROP_disketbtk.blend`; cek bentuknya, harus telepon putar | S08, S21 |
| `CHR_Polisi1` | pakai ulang | `video/disket-btk/assets/CHR_disketbtk.blend`, tanpa lambang | S26, S27, S28 |
| `CHR_Polisi2` | pakai ulang | `video/disket-btk/assets/CHR_disketbtk.blend`, tanpa lambang | S26 |
| `PROP_lilin` | pakai ulang | `video/dukun-as/assets/PROP_dukunas.blend`, 16 salinan | S29 |
| `PROP_senter` | pakai ulang | `video/dukun-as/assets/PROP_dukunas.blend` | S01, S02, S05, S18, S37 |
| `SET_kantor_polisi` | pakai ulang | `video/disket-btk/assets/SET_kantor_polisi.blend`; hapus benda modern | S23, S27, S28, S35 |

## Audio (untuk Editor Video)
- BGM gelap dan rendah. Berhenti total di S23, S28–S29, dan sebelum "ayam goyeng" di S33.
- SFX rekaman asli sesuai benda: tutup besi, air menggenang, telepon putar, pena di kertas, tetesan ke ember seng (S13, ikut irama), langkah di tangga, pintu besi. Tanpa lonjakan volume.

## Kesesuaian fakta (`research/claims.json`)
- S03, S33: ucapan soal ayam goreng tercatat (c05). S11, S34: surat keluhan tercatat (c04); isi surat rekaan.
- S13, S17: ia turun malam itu dan mengambil isinya (c07). Ember dan cara turunnya rekaan.
- S18–S20: sisa di pipa menuju flat atas terutama dari satu sumber (c10). Potongan rumah adalah ilustrasi.
- S25: penghuni lain tidak terlalu mengenalnya, satu sumber (c16).
- S27–S28: pertanyaan "satu atau dua" aslinya diajukan di mobil polisi setelah ditangkap; di sini dipindah ke kantor polisi (c14).
- S29: 15–16 adalah pengakuannya. Yang diketahui minimal 12 korban (c17); diluruskan di komentar tersemat.
- S30–S31: tidak adanya halaman di flat atas dari satu sumber (c22).
- S36: ia meninggal di rumah sakit saat masih narapidana (c23), jadi yang digambar sel kosong, bukan kematiannya.
- Rekaan: penampilan semua tokoh, cangkir, rumah, van, dan bilik telepon.

## Pengecualian aturan channel
- INNAMAA di 34,5 dtk (38%), bukan 45–55%; langsung disusul pembalik "dagingnyah ilang".
- Kalimat Arab selesai ±3 dtk sebelum INNAMAA. S13 dan S14 memberi jeda lewat pergantian malam ke pagi.
- Pertanyaan inti mulai di 10,15 dtk, sedikit lewat batas 10 dtk.
- "Goyeng" tetap ditulis "goyeng" di subtitle, sesuai permintaan pemilik channel.
- Tidak ada benda modern di frame 1 karena kejadiannya tahun 1983. Penutup seri tidak dipakai.

## QC storyboard
- Lolos pemeriksaan otomatis: awal shot = awal kata, jumlah frame = panjang VO, VO dan subtitle sama dengan naskah final, subjek di zona aman, variasi tiap 5 shot, dan file sumber aset ulang ada.
- Jawaban muncul di 76,4 dtk (83%). Setelah kalimat jawaban selesai (79,1 dtk) masih ada 12,6 dtk, sedikit lebih panjang dari ±10 dtk di aturan 25; mengikuti rekaman.
- Shot dekat di bawah target 60% karena banyak adegan butuh rumah, pipa, dan halaman terlihat.
- Belum diuji: gerak bersama VO, keterbacaan di layar HP, dan kecocokan loop S37 ke S01.
