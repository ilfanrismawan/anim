# Storyboard v1: Dukun AS (9:16, 60 fps, Eevee, Clay/Stylized)

Dibuat oleh `scripts/buat_storyboard.py`; ubah daftar shot di skrip itu, lalu jalankan ulang.

- **Mengikuti `naskah_final.md`** dan `voice over dukun orang hilang.mp3` (108,93 dtk). Potongan shot dikunci ke awal kata dari rekaman. Frame dihitung dari 1.
- 42 shot, 6536 frame; rata-rata 2,6 dtk, terpendek 1,34, terpanjang 4,30; dekat 45%, sedang 40%, lebar 14%.
- **Status: 42 shot sudah dirender penuh (25 Des 2026) di `renders/baru/`, 1080×1920, 60 fps, satu MP4 per shot.** Angka kamera yang berlaku ada di `scripts/build_shots.py`; tabel kamera di bawah adalah rencana awal.
- **Konflik frame 1:** selebaran "ORANG HILANG" di tangan maneh, jok penumpang di sampingnya kosong.
- **Konflik VO ≤2 dtk:** "Orang yang you anterin ini, hilang."
- **Tanpa teks hook.** Teks di layar hanya milik benda di adegan (selebaran, kalender, mesin tik, cap berkas, chat), semuanya bahasa Indonesia.

## Aturan visual kasus nyata
- Korban: tanpa wajah, nama, jenazah, atau adegan kejahatan. Penumpang selalu dari belakang; jumlah korban diwakili 42 lilin.
- Pelaku: siluet tanpa wajah, tidak pernah dari low angle, tidak ada tanda kesaktian. Isi ritual tidak diperlihatkan.
- Tanpa simbol agama, suku, lambang polisi, lambang negara, alamat, atau lokasi asli.
- Warna: jalan sore hangat, malam biru gelap, kantor hijau pucat. **Oranye hanya untuk selendang**, supaya langsung dikenali di S30. Merah hanya untuk selebaran, benang, dan cap.

## Alur shot

| Shot | Dtk | Frame | VO | Subtitle | Visual | Aset |
|---|---|---|---|---|---|---|
| S01 | 0,00–2,42 | 1–145 | Orang yang you anterin ini, hilang. | Orang yang kamu antar ini, hilang. | **Konflik frame 1:** maneh di sadel becak memegang selebaran "ORANG HILANG" (siluet, tanpa nama). Alisnya sudah naik, matanya ke jok penumpang yang kosong di sampingnya | SET_jalan_desa<br>VEH_becak<br>CHR_maneh<br>PROP_laporan |
| S02 | 2,42–5,26 | 146–316 | Dan sebelum hilang, dia cuman ngomong: | Dan sebelum hilang, dia cuma bilang: | **Match cut:** jok yang sama kini terisi. Penumpang berselendang oranye dari belakang, condong ke arah maneh | SET_jalan_desa<br>VEH_becak<br>CHR_maneh<br>CHR_Penumpang |
| S03 | 5,26–7,40 | 317–444 | "jangan bebeja ka siapa-siapa." | "jangan bilang siapa-siapa." | Telinga dan mata maneh sangat dekat. Tangan penumpang terangkat di tepi frame, gestur berbisik | SET_jalan_desa<br>CHR_maneh<br>CHR_Penumpang |
| S04 | 7,40–9,68 | 445–581 | INNAMMAA SYUDUDUU!!! | INNAMMAA SYUDUDUU!!! | Kembali ke jok kosong: maneh terlonjak di sadel, selebaran lepas dan terbang | SET_jalan_desa<br>VEH_becak<br>CHR_maneh<br>PROP_laporan |
| S05 | 9,68–11,90 | 582–714 | Dan dia lain nu pertama. | Dan dia bukan yang pertama. | Selebaran itu mendarat di atas selebaran lain yang lebih kuning | PROP_laporan |
| S06 | 11,90–14,64 | 715–878 | Sebelas tahun orang hilang hiji per satu, | Sebelas tahun orang hilang satu per satu, | Kalender sobek beruntun dari 1986 ke 1997. Tiap lembar jatuh, satu lampu rumah di belakang ikut padam | PROP_kalender_tahun |
| S07 | 14,64–17,20 | 879–1032 | nggak aya yang nyaho siapaha pelakunyah. | nggak ada yang tahu siapa pelakunya. | Lorong ladang tebu malam hari, kosong. Hanya daun bergoyang | SET_ladang_tebu |
| S08 | 17,20–19,30 | 1033–1158 | Ini kasus nyata, di Deli Serdang, | Ini kasus nyata, di Deli Serdang, | Peta kertas skematis di bawah lampu meja. Kamera menyusuri garis jalan | PROP_papan_benang |
| S09 | 19,30–22,34 | 1159–1340 | tahun 1997. | tahun 1997. | **Match cut:** garis jalan di peta jadi jalan desa sore hari. Becak datang dari kejauhan, lampunya menyala | SET_jalan_desa<br>VEH_becak<br>CHR_maneh |
| S10 | 22,34–24,92 | 1341–1495 | Waktu éta, you keur lagi narik becak. | Waktu itu, kamu lagi narik becak. | Kaki mengayuh, naik ke wajah maneh yang berkeringat dan tersenyum | SET_jalan_desa<br>VEH_becak<br>CHR_maneh |
| S11 | 24,92–27,26 | 1496–1636 | Penumpang you minta dianterin ke rumah dukun. | Penumpang kamu minta diantar ke rumah dukun. | Dari belakang becak: selendang oranye di gandengan, di depan tampak rumah berlampu teras | SET_jalan_desa<br>VEH_becak<br>CHR_maneh<br>CHR_Penumpang |
| S12 | 27,26–29,30 | 1637–1758 | Dukun ieu dihormati. | Dukun ini dihormati. | Pintu terbuka. Siluet dukun berdiri di ambang, warga di teras menundukkan kepala | SET_jalan_desa<br>CHR_Dukun<br>CHR_Warga1 |
| S13 | 29,30–31,36 | 1759–1882 | Loba yang dateng minta tolong. | Banyak yang datang minta tolong. | Antrean warga dari halaman sampai teras, kamera menyusuri punggung mereka | SET_jalan_desa<br>CHR_Warga1<br>CHR_Warga2<br>CHR_Warga3 |
| S14 | 31,36–34,86 | 1883–2092 | Tiga poé kemudian, penumpang you ditemuin di ladang tebu. | Tiga hari kemudian, penumpang kamu ditemukan di ladang tebu. | Pagi. Garis polisi melintang di mulut lorong tebu, dua polisi membelakangi kamera | SET_ladang_tebu<br>PROP_garis_polisi<br>CHR_Polisi1<br>CHR_Polisi2 |
| S15 | 34,86–36,20 | 2093–2172 | Udah modar. | Sudah meninggal. | Maneh di balik garis polisi melepas caping dan menunduk | SET_ladang_tebu<br>PROP_garis_polisi<br>CHR_maneh |
| S16 | 36,20–40,24 | 2173–2414 | تباً، أنا متوتر جداً، اللعنة. | تباً، أنا متوتر جداً، اللعنة. | Maneh duduk sendiri di becak yang diam, tangan gemetar di setang, menatap lurus ke depan | SET_jalan_desa<br>VEH_becak<br>CHR_maneh |
| S17 | 40,24–43,18 | 2415–2591 | Awalna, pulici curiga ke orang terdekatnyah. | Awalnya, polisi curiga ke orang terdekatnya. | Kantor polisi: seorang warga duduk di kursi pinggir, dua polisi berdiri di depannya | SET_kantor_polisi<br>CHR_Warga1<br>CHR_Polisi1<br>CHR_Polisi2 |
| S18 | 43,18–44,74 | 2592–2684 | Tapi buktinyah kureng. | Tapi buktinya kurang. | Map kasus dibuka: isinya hanya satu lembar | PROP_map<br>PROP_tangan_polisi |
| S19 | 44,74–46,54 | 2685–2792 | Jadi you nyarita ke pulici, | Jadi kamu cerita ke polisi, | Maneh duduk di seberang meja polisi, mencondongkan badan | SET_kantor_polisi<br>CHR_maneh<br>CHR_Polisi1 |
| S20 | 46,54–48,40 | 2793–2904 | si dia teh terakhir turun di mana. | dia terakhir turun di mana. | Mesin tik mengetik di kertas "KETERANGAN SAKSI": "Terakhir turun di: RUMAH DUKUN" | PROP_mesin_tik |
| S21 | 48,40–50,28 | 2905–3017 | pulici dateng ke imah si dukun. | Polisi datang ke rumah si dukun. | Dua polisi berjalan melewati halaman menuju teras malam hari | SET_jalan_desa<br>CHR_Polisi1<br>CHR_Polisi2 |
| S22 | 50,28–53,38 | 3018–3203 | Tapi si dukun bilang: "iya, si dia teh tadi ke sini. | Tapi si dukun bilang, "Iya, dia tadi ke sini. | Siluet dukun di ambang pintu, satu tangan terangkat tenang. Bahu polisi di depan | SET_jalan_desa<br>CHR_Dukun<br>CHR_Polisi1 |
| S23 | 53,38–56,18 | 3204–3371 | Pas udah magrib, si dia langsung uwih". | Begitu lewat magrib, dia langsung pulang." | Versi cerita dukun: selendang oranye menjauh di jalan senja, lalu memudar sebelum sampai ujung jalan | SET_jalan_desa<br>CHR_Penumpang |
| S24 | 56,18–59,50 | 3372–3570 | Enggak aya bukti. Penyelidikannyah pun diheupkeun. | Nggak ada bukti. Penyelidikannya pun dihentikan. | Berkas berisi cap "DIHENTIKAN" ditutup pelan, lampu meja dimatikan | PROP_berkas_henti<br>PROP_tangan_polisi |
| S25 | 59,50–63,80 | 3571–3828 | Jadi pulici buka lagi laporan orang hilang, dari tahun-tahun sebelumnya. | Jadi polisi buka lagi laporan orang hilang, dari tahun-tahun sebelumnya. | Laci arsip ditarik satu per satu. Tumpukan berkas naik, makin bawah makin kuning | SET_kantor_polisi<br>PROP_arsip |
| S26 | 63,80–65,58 | 3829–3935 | Dicocokin satu-satu. | Dicocokkan satu-satu. | Satu laporan ditancapkan ke papan, lalu satu lagi | PROP_papan_benang<br>PROP_tangan_polisi |
| S27 | 65,58–69,52 | 3936–4171 | Ternyatah, kelolobaan na mah pernah dateng ke dukun yang sarua. | Ternyata, kebanyakan pernah datang ke dukun yang sama. | **Penemuan:** benang merah menjalar dari tiap laporan dan bertemu di satu gambar rumah | SET_kantor_polisi<br>PROP_papan_benang |
| S28 | 69,52–71,16 | 4172–4270 | Terus rumahnyah digeledah. | Terus rumahnya digeledah. | Sorot senter masuk ke ruang tamu gelap dan berhenti di lemari | SET_rumah_dukun<br>PROP_senter<br>CHR_Polisi1 |
| S29 | 71,16–74,26 | 4271–4456 | Di dalamnyah, aya baju dan perhiasan perempuan. | Di dalamnya, ada baju dan perhiasan perempuan. | Pintu lemari terbuka, tutup peti diangkat. Baju terlipat dan gelang terkena cahaya | SET_rumah_dukun<br>PROP_kotak_bukti<br>PROP_tangan_polisi |
| S30 | 74,26–77,02 | 4457–4621 | Salah satunyah, yang punya penumpang maneh. | Salah satunya, punya penumpang kamu. | Kain teratas terkena cahaya: motif selendang oranye. Pada "penumpang", jadi kilas selendang yang sama di becak (S02) | PROP_kotak_bukti<br>CHR_Penumpang |
| S31 | 77,02–78,42 | 4622–4705 | Si dukun ditangkep. | Si dukun ditangkap. | Siluet dari belakang, tangan diborgol, diapit dua polisi keluar halaman | SET_jalan_desa<br>CHR_Dukun<br>CHR_Polisi1<br>CHR_Polisi2<br>PROP_borgol |
| S32 | 78,42–80,26 | 4706–4816 | Terus ladang tebunya digali. | Terus ladang tebunya digali. | Lampu sorot menyala di ladang malam. Beberapa lubang, sekop, dan garis polisi | SET_ladang_tebu<br>CHR_Polisi1<br>CHR_Polisi2 |
| S33 | 80,26–82,50 | 4817–4950 | Korbannyah, empat puluh dua perempuan. | Korbannya, empat puluh dua perempuan. | Lampu sorot padam. Di tanah yang sama, 42 lilin menyala serentak | SET_ladang_tebu |
| S34 | 82,50–85,42 | 4951–5125 | Kenaha bisa selama itu ngga kenyahoan? | Kenapa bisa selama itu nggak ketahuan? | Maneh berlutut di depan lilin, cahaya bergerak di wajahnya | SET_ladang_tebu<br>CHR_maneh |
| S35 | 85,42–89,00 | 5126–5340 | Jawabannyah, kalimat yang sering you denger dari teman: | Jawabannya, kalimat yang sering kamu dengar dari teman: | **Jawaban, lompat ke sekarang:** HP menyala di gelap. Chat dari "Teman": "Eh, aku mau cerita". Titik mengetik bergerak | PROP_hp<br>PROP_tangan_maneh |
| S36 | 89,00–91,14 | 5341–5468 | don't bebeja ke siapa-siapa. | jangan bilang siapa-siapa. | Gelembung kedua muncul: "Jangan bilang siapa-siapa ya" | PROP_hp |
| S37 | 91,14–94,02 | 5469–5641 | Si dukun nyuruh pasiennyah merahasiakan ritualnya. | Si dukun menyuruh pasiennya merahasiakan ritualnya. | Ruang tamu, petromaks di antara mereka. Siluet dukun mengangkat satu jari ke depan mulut. Penumpang dari belakang | SET_rumah_dukun<br>CHR_Dukun<br>CHR_Penumpang<br>PROP_petromaks |
| S38 | 94,02–97,12 | 5642–5827 | Dicurigai, banyak juga yang malu buat cerita. | Diduga, banyak juga yang malu buat cerita. | Warga yang tadi antre: satu per satu memalingkan muka saat kamera lewat | SET_jalan_desa<br>CHR_Warga2<br>CHR_Warga3 |
| S39 | 97,12–100,54 | 5828–6032 | Jadi waktu mereka hilang, engga aya yang curiga ke dia. | Jadi waktu mereka hilang, nggak ada yang curiga ke dia. | Balik ke papan: benang merah tertarik mundur. Laporan tinggal sendiri-sendiri, gambar rumah masuk ke gelap | SET_kantor_polisi<br>PROP_papan_benang |
| S40 | 100,54–103,44 | 6033–6206 | Di pengadilan, dukun itu dihukum mati. | Di pengadilan, dukun itu dihukum mati. | Ruang sidang: siluet dukun duduk membelakangi kamera. Palu hakim jatuh di 102,6 dtk | SET_pengadilan<br>CHR_Dukun<br>CHR_Hakim<br>CHR_Polisi1<br>PROP_palu_sidang |
| S41 | 103,44–106,64 | 6207–6398 | Sebelas tahun, rahasia itu melindungi dia. | Sebelas tahun, rahasia itu melindungi dia. | Rumah dukun malam hari dari luar. Pintunya menutup pelan, cahaya di celahnya menyempit | SET_jalan_desa |
| S42 | 106,64–108,93 | 6399–6536 | Sampai akhirnya, you ngecepuin. | Sampai akhirnya, kamu yang cerita. | Maneh di sadel becak, jok kosong di sampingnya. Ia mengangkat wajah dan menunjuk ke arah rumah itu (**loop ke S01**) | SET_jalan_desa<br>VEH_becak<br>CHR_maneh |

## Kamera

Koordinat Blender: x 0 = kiri, y 0 = bawah. Arahkan dengan `compose_camera.aim_at_screen()`.

| Shot | Ukuran | Sudut | Gerak | Lensa | Posisi subjek | Aturan & ruang | QC Komposisi (rencana) |
|---|---|---|---|---|---|---|---|
| S01 | MCU | eye level 3/4 | dolly-in pelan | 50mm | mata maneh (0,36; 0,68) | thirds; jok kosong terang di (0,66; 0,48) | selebaran dan jok kosong terbaca tanpa suara; **catat komposisi ini untuk S42** |
| S02 | MS | belakang 3/4 | terkunci | 65mm | selendang (0,62; 0,60) | OTS: rambut penumpang jadi foreground kanan | wajah penumpang tidak pernah menghadap kamera; motif selendang jelas (setup S30) |
| S03 | CU | eye level samping | dolly-in pelan | 85mm | mata maneh (0,38; 0,67) | phi; look room ke kanan, ke arah bisikan | hanya punggung tangan penumpang yang masuk frame |
| S04 | MLS | low angle | handheld kecil | 28mm | mata maneh (0,36; 0,70) | diagonal: maneh ke selebaran di kanan atas | ekspresi kaget saja, tanpa jumpscare; caping tidak menutupi mata |
| S05 | ECU | top-down | terkunci | 85mm | selebaran terbaru (0,44; 0,62) | phi; tepi kertas lain sebagai bingkai | hanya siluet, tanpa nama dan wajah |
| S06 | CU | low angle | terkunci | 65mm | angka tahun (0,45; 0,63) | center_symmetry: angka harus terbaca | berhenti tepat di 1997 pada 14,4 dtk; angka di atas pita subtitle |
| S07 | WS | low angle | dolly-in pelan | 24mm | ujung lorong (0,50; 0,60) | center_symmetry: lorong terasa menjebak | tidak ada sosok di ujung; dolly ke ruang kosong |
| S08 | ECU | high angle | truk lateral | 65mm | titik jalan (0,40; 0,62) | leading lines: jalan di peta | peta sengaja generik, tanpa alamat atau lokasi asli |
| S09 | WS | eye level | terkunci | 35mm | becak (0,40; 0,58) | leading lines: tiang listrik dan kebun tebu | diam ±2 dtk disengaja (jeda di rekaman); siluet becak jelas dari langit |
| S10 | MS | low angle | pedestal naik | 35mm | mata maneh (akhir) (0,36; 0,68) | thirds; roda berputar di foreground | jari-jari roda terlihat berputar; awal frame di pedal, bukan sendi |
| S11 | MLS | belakang | ikut objek | 50mm | penumpang (0,40; 0,60) | thirds; rumah di (0,70; 0,64) | atap becak dilipat supaya selendang terlihat |
| S12 | MS | eye level 3/4 | terkunci | 50mm | siluet (0,62; 0,66) | frame within a frame: kusen pintu | bukan low angle, supaya ia tidak terlihat agung; tanpa wajah |
| S13 | MLS | samping 30° | truk lateral | 35mm | warga terdekat (0,36; 0,63) | leading lines: deret orang menuju pintu | tanpa simbol agama atau suku; badan dipotong di tengah paha |
| S14 | WS | high angle | dolly-in pelan | 28mm | garis polisi (0,42; 0,58) | thirds; tebu mengapit kiri-kanan | **tidak ada jenazah, kain penutup, atau jejak darah**; selendang tidak terlihat |
| S15 | MCU | eye level frontal | terkunci | 85mm | mata maneh (0,36; 0,67) | negative_space: tebu kosong di kanan | tenang dan hormat, tanpa ekspresi komedi |
| S16 | MS | eye level frontal | terkunci | 50mm | mata maneh (0,50; 0,62) | center_symmetry: maneh membeku, gugupnya terasa | y 0,74–0,84 bersih untuk teks Arab; jok kosong tetap terlihat |
| S17 | MLS | high angle | dolly-in pelan | 35mm | warga (0,36; 0,58) | frame within a frame: celah di antara dua polisi | warga ini tidak bersalah: wajah sedih, bukan mencurigakan |
| S18 | ECU | top-down | terkunci | 85mm | lembar tunggal (0,44; 0,60) | phi; ruang kosong map sebagai isinya | tangan dipotong di tengah lengan |
| S19 | MCU | OTS bahu polisi | dolly-in pelan | 65mm | mata maneh (0,64; 0,67) | thirds; bahu polisi di foreground kiri | garis 180°: polisi kiri, maneh kanan di semua adegan meja |
| S20 | ECU | high angle | terkunci | 100mm | tulisan merah (0,45; 0,60) | center_symmetry: tulisan harus terbaca | dua kata selesai terketik di 47,8 dtk |
| S21 | FS | belakang low angle | ikut objek | 28mm | polisi terdekat (0,36; 0,58) | thirds; pintu berlampu di (0,68; 0,62) | badan utuh terlihat, kaki di atas zona caption |
| S22 | MCU | OTS bahu polisi | terkunci | 65mm | kepala siluet (0,62; 0,67) | thirds; cahaya teras di belakang | kepala terpisah dari kusen; tidak ada mata menyala |
| S23 | FS | eye level belakang | terkunci | 85mm | penumpang (0,40; 0,58) | negative_space: jalan kosong di depan | warna lebih pucat dari adegan nyata supaya terbaca sebagai ucapan dia |
| S24 | CU | high angle | terkunci | 65mm | cap merah (0,42; 0,60) | thirds; gelap menutup dari kanan | cap terbaca sebelum 58,5 dtk; tangan tidak menutupi tulisan |
| S25 | MS | low angle | pedestal naik | 35mm | puncak tumpukan (akhir) (0,62; 0,66) | diagonal: laci ke tumpukan | komposisi awal di laci dan akhir di tumpukan sama-sama bersih |
| S26 | ECU | samping 30° | terkunci | 85mm | paku merah (0,60; 0,66) | thirds; laporan lain blur di latar | jari dipotong di tengah ruas |
| S27 | MS | frontal | dolly-in pelan | 35mm | gambar rumah (0,50; 0,62) | center_symmetry: semua garis bertemu di satu titik | **9 dari 12** benang menyala (naskah: "kebanyakan"); selesai di kata "sarua" |
| S28 | WS | POV | pan ke kiri | 24mm | lemari (0,40; 0,62) | leading lines: sorot senter | rumah senter tidak menghalangi cahayanya sendiri |
| S29 | CU | high angle | dolly-in pelan | 50mm | isi peti (0,45; 0,61) | frame within a frame: pintu lemari | tutup peti maksimal -88°; barang rapi, tidak sensasional |
| S30 | ECU | top-down | terkunci | 100mm | motif selendang (0,42; 0,62) | phi; bayar setup S02 | motif mengisi 40% frame; posisi sama untuk potongan kilas |
| S31 | MLS | high angle | dolly-out | 50mm | siluet (0,40; 0,60) | thirds; high angle mengecilkan pelaku | tanpa kekerasan, tanpa wajah |
| S32 | WS | high angle | pedestal naik | 24mm | lubang terdekat (0,42; 0,56) | leading lines: bayangan sekop | **lubang terlihat kosong dan gelap**; tidak ada sisa jenazah |
| S33 | MS | low angle | dolly-out | 35mm | lilin terdepan (0,36; 0,58) | thirds; deret lilin ke latar | 42 lilin terlihat utuh di akhir gerak; penghormatan, bukan dekorasi |
| S34 | CU | eye level 3/4 | dolly-in pelan | 85mm | mata maneh (0,64; 0,67) | thirds; look room kiri ke lilin | wajah hangat, latar gelap; mata punya pantulan cahaya |
| S35 | MCU | POV | terkunci | 50mm | layar HP (0,45; 0,60) | center_symmetry: layar harus terbaca | latar gelap polos; layar di atas pita subtitle |
| S36 | ECU | frontal | push-in digital | 100mm | gelembung kedua (0,46; 0,62) | center_symmetry: kalimat ini adalah jawabannya | muncul tepat di kata pertama; jeda ±0,9 dtk setelahnya |
| S37 | MS | OTS bahu penumpang | terkunci | 35mm | tangan dukun (0,62; 0,62) | thirds; selendang di foreground kiri | **isi ritual tidak diperlihatkan**; meja hanya berisi teko dan gelas |
| S38 | MCU | eye level samping | truk lateral | 65mm | mata warga (0,36; 0,67) | thirds; look room berlawanan arah kamera | wajah malu, bukan bersalah |
| S39 | MLS | samping 30° | dolly-out | 35mm | gambar rumah (0,50; 0,60) | center_symmetry: kebalikan S27 | gerak benang persis kebalikan S27 supaya sebabnya terbaca |
| S40 | WS | high angle | dolly-in pelan | 28mm | hakim (0,50; 0,66) | center_symmetry: ruang sidang formal | tanpa lambang negara; eksekusi tidak digambarkan |
| S41 | MS | eye level frontal | dolly-in pelan | 65mm | celah cahaya (0,42; 0,62) | frame within a frame: kusen pintu | tidak ada sosok; tinggal garis cahaya di 106 dtk |
| S42 | MCU | eye level 3/4 | terkunci | 50mm | mata maneh (0,36; 0,68) | thirds; komposisi akhir = S01 | selebaran sudah tidak ada: yang disembunyikan sekarang diucapkan |

## Benda yang muncul lagi

| Pertama | Dibayar | Isi |
|---|---|---|
| S02 selendang oranye | S30 di peti | Bukti yang menghubungkan penumpang dengan dukun |
| S03 "jangan bilang siapa-siapa" | S36 chat dari teman | Kalimat pembuka ternyata jawabannya |
| S27 benang bertemu | S39 benang mundur | Penemuan, lalu alasan kenapa dulu tidak terlihat |
| S01 jok kosong | S42 jok kosong | Loop; bedanya sekarang maneh bicara |

## Beda dari rencana awal
- S05: kamera mundur setelah selebaran mendarat, supaya selebaran lama terlihat (rencananya terkunci).
- S10 dan S15: maneh memakai mulut senyum dan sedih buatan sendiri; S16 memakai wajah kaget dengan keringat.
- S12, S22, S31, S37, S40: dukun memakai baju longgar supaya sendi bonekanya tidak terlihat.
- S25: tanpa polisi, hanya laci dan tumpukan berkas.
- S41: pintu menutup dari kiri ke kanan, jadi celah cahaya ada di x 0,60.
- S42: kamera sedikit lebih lebar dari S01 supaya tangan yang menunjuk tidak terpotong.

## Audio (untuk CapCut)
- BGM horor gelap dan rendah. Berhenti total di S15 dan S33, dan sebelum gelembung kedua di S36.
- SFX rekaman asli sesuai benda: rantai becak, kertas, sobekan kalender, daun tebu, mesin tik, laci besi, engsel lemari, sekop, korek api, notifikasi HP, palu sidang. Tanpa lonjakan volume.

## Kesesuaian fakta (`research/claims.json`)
- S02–S03: permintaan merahasiakan hanya berasal dari satu dokumenter (c04). S17–S25: urutan penyelidikan mungkin satu sumber asal (c05–c07).
- S17: orang terdekat tidak bersalah, jadi digambarkan sedih. S27: naskah menulis "kebanyakan", jadi tidak semua benang tersambung.
- S30: barang milik korban terakhir memang ditemukan (c08); bentuk selendang adalah rekaan. S33: 42 korban (c01).
- S37–S38: rasa malu adalah dugaan (c09); subtitle memakai "Diduga".
- Rekaan: tampilan becak, rumah, dan ruang sidang; S01, S04, S16, S34–S36, S42.

## Pengecualian aturan channel
- INNAMAA di 7,4 dtk (7%), bukan 45–55%, dan tidak disusul pembalik karena kasusnya serius.
- Kalimat Arab berarti "Sial, saya sangat tegang, sialan", jadi termasuk makian (aturan 17). Ditulis apa adanya sesuai rekaman pemilik channel.
- "Udah modar" ditulis "Sudah meninggal" di subtitle karena korbannya nyata.
- Penutup seri tidak dipakai; video ditutup dengan loop ke S01.

## QC storyboard
- Lolos pemeriksaan otomatis: awal shot = awal kata, VO sama dengan naskah final, subjek di zona aman, tidak ada kamera kembar berurutan, semua aset ada, tidak ada kata Sunda umum di subtitle.
- Jawaban muncul di 85,4 dtk (78%). Setelah kalimat jawaban selesai (91,1 dtk) masih ada 17,8 dtk, lebih panjang dari ±10 dtk di aturan 25; mengikuti rekaman.
- Belum diuji: gerak bersama VO dan keterbacaan di layar HP.
