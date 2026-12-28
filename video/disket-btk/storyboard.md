# Storyboard v1: disket-btk (9:16, 60 fps, Eevee, Clay/Stylized)

Dibuat oleh `scripts/buat_storyboard.py`; ubah daftar shot di skrip itu, lalu jalankan ulang.

- **Mengikuti `naskah_final.md`** dan `voice over.mp3` (89,81 dtk). Potongan shot dikunci ke awal kata dari rekaman. Frame dihitung dari 1.
- 33 shot, 5389 frame; rata-rata 2,7 dtk, terpendek 1,50, terpanjang 4,85; dekat 55%, sedang 30%, lebar 15%.
- **Status: 33 scene (`scenes/`) dan pratinjau 270×480 (`renders/pratinjau/`) selesai, paket Vast.ai siap (`tools/vast_render/README_VAST.md` bagian 9); render penuh berjalan bertahap di PC mulai 25 Des (`mulai_render.bat`, `berhenti_render.bat`; hasil `renders/final/`).** Posisi subjek sudah dicek terhadap zona aman tiap 6 frame saat scene disusun (`scripts/shot_dasar.py`) dan dilihat lewat `qa/gerak_1..3.png`. Kalau angka kamera di tabel berbeda dengan scene, yang berlaku adalah `scripts/build_shots.py`.
- **Konflik frame 1:** HP menyala dengan chat dari nomor tak dikenal, maneh sudah mundur ketakutan.
- **Konflik VO ≤2 dtk:** "You di-chat sama pembunuh."
- **Tanpa teks hook.** Teks di layar hanya milik benda di adegan: chat, iklan koran, isi file, dan catatan file. Semuanya bahasa Indonesia.

## Aturan visual khusus kasus nyata
- Pelaku hanya tangan bersarung, sosok buram, atau siluet dari belakang. Jangan meniru wajah atau pakaian orang aslinya.
- Korban hanya diwakili sepuluh map tertutup, tanpa foto, nama, atau adegan kejahatan.
- Tanpa nama kota, merek toko, stasiun TV, simbol agama, pelat nomor, atau lambang polisi asli.
- Maneh = `CHR_maneh` di kedua zaman. S01–S03 biru dingin dari cahaya HP; S04–S33 hangat redup tahun 2005; adegan pelaku hijau kebiruan gelap.

## Alur shot

| Shot | Dtk | Frame | VO | Visual |
|---|---|---|---|---|
| S01 | 0,00–1,80 | 1–108 | You di-chat sama pembunuh. | **Konflik frame 1:** kamar gelap tahun sekarang. HP di tangan maneh sudah menyala, chat dari nomor tak dikenal dengan ikon file. Alis maneh sudah naik, badan mundur dari layar |
| S02 | 1,80–6,50 | 109–390 | Isinyah: JUJUR kalau aing kirim file, bakal ketahuan nteu? | Layar HP: gelembung "JUJUR." muncul di 2,9 dtk, lalu "Kalau aku kirim file, bakal ketahuan nggak?" di 4,0 dtk. Titik-titik mengetik berhenti |
| S03 | 6,50–8,80 | 391–528 | INNAMMAA SYUDUDUU!! | Maneh terlonjak, HP lepas dari tangan dan jatuh telungkup ke kasur. Cahaya layar padam dari wajahnya |
| S04 | 8,80–10,40 | 529–624 | Ini kasus nyata. | **Match cut:** HP telungkup di kasur berubah jadi surat terlipat di meja kantor polisi tahun 2005. Lampu meja hangat menyala |
| S05 | 10,40–12,25 | 625–735 | Sepuluh orang jadi korbannya. | Sepuluh map kasus tertutup di papan gabus, tanpa foto dan tanpa nama. Lampu menyapu pelan melewatinya |
| S06 | 12,25–14,10 | 736–846 | Puluhan tahun dia teu ketangkep. | Tumpukan arsip berdebu; makin ke bawah kertasnya makin kuning. Satu map baru dijatuhkan di puncak |
| S07 | 14,10–18,05 | 847–1083 | You diharusin nyaho siapaha dia, sebelum ada korban lagi. | Maneh, sekarang berjaket polisi generik, berdiri di depan papan. Di tengah papan ada siluet kosong. Maneh menempelkan surat di bawahnya |
| S08 | 18,05–20,80 | 1084–1248 | Ath-thaabi'atu laa tasyrabul-qahwah. | Printer tua bergetar sendiri di sudut kantor, di sebelah secangkir kopi yang masih penuh. Tidak ada orang |
| S09 | 20,80–24,50 | 1249–1470 | Suratnya hampir hilang. si Dia menaruhnya di kotak sereal, | Malam: tangan bersarung menyelipkan surat ke kotak sereal polos, lalu menaruhnya di bak truk pikap |
| S10 | 24,50–26,80 | 1471–1608 | terus dibuang orang karena dikira iseng. | Siang: pegawai toko melihat kotak itu, mengangkat bahu, dan melemparnya ke tong sampah |
| S11 | 26,80–30,30 | 1609–1818 | Jadi maneh bongkar tempat sampah, nepi ka suratnyah ketemu. | Dari dalam tong: tutup terbuka, wajah maneh muncul, tangan menyibak kertas. Di 29,4 dtk surat terangkat ke cahaya |
| S12 | 30,30–32,60 | 1819–1956 | Terus you teh ngecek weh CCTV toko. | Ruang gelap. Maneh duduk di depan monitor tabung, memutar kenop. Cahaya abu-abu di wajahnya |
| S13 | 32,60–36,50 | 1957–2190 | Tapi yang kedeuleuin cuman jip hitam. Orangnyah ngga kenyahoan. | Layar CCTV penuh: jip hitam masuk parkiran. Di 35,1 dtk gambar berhenti di sosok buram di sampingnya |
| S14 | 36,50–41,35 | 2191–2481 | Jadi you teh ngejawabin suratnyah via iklan koran, pake kalimat yang si dia minta: | Mesin cetak koran berputar, lembaran mengalir ke depan. Satu lembar ditarik ke meja, jari maneh menyusuri kolom iklan |
| S15 | 41,35–42,85 | 2482–2571 | Rex, aman. | Kolom iklan kecil dilingkari: "Rex, aman." |
| S16 | 42,85–44,95 | 2572–2697 | Padahal, you ngawadul. | Maneh meletakkan koran. Lampu meja hanya menerangi separuh wajahnya; matanya melirik ke samping |
| S17 | 44,95–49,80 | 2698–2988 | Terus you teh menunggu weh. Satu minggu. Dua minggu. Nggak aya kabar. | Satu sudut tetap: maneh di meja dekat jendela. Cahaya siang-malam berganti; kalender robek di "satu" dan "dua minggu". Telepon di meja diam |
| S18 | 49,80–52,85 | 2989–3171 | Sampai akhirnyah, ada paket dateng ke stasiun TV. | Ruang surat stasiun TV: paket cokelat meluncur di ban berjalan ke arah kamera, monitor siaran berpendar di latar |
| S19 | 52,85–54,55 | 3172–3273 | Di dalamnyah, ada disket. | Paket dibuka dari atas. Di dalamnya sebuah disket ungu |
| S20 | 54,55–56,68 | 3274–3401 | You teh ngeabusin weh ke komputer. | Profil makro: disket masuk ke slot, klik, lampu kecil menyala |
| S21 | 56,68–58,62 | 3402–3517 | Cuma ada satu file yang kabaca. | Layar komputer tua: jendela kosong dengan satu ikon file. Kursor berkedip |
| S22 | 58,62–60,58 | 3518–3635 | You buka, laun-pelan. | Maneh mendekat ke layar. Jari menekan mouse; cahaya di wajahnya berubah saat file terbuka |
| S23 | 60,58–62,68 | 3636–3761 | Isinya cuma: ini tes. | Layar putih. Dua kata muncul di 61,8 dtk: "ini tes". Kursor terus berkedip |
| S24 | 62,68–64,80 | 3762–3888 | Nggak aya nama. Nggak aya alamat. | Maneh membalik disket di bawah lampu. Labelnya kosong di kedua sisi |
| S25 | 64,80–67,45 | 3889–4047 | Yang bisa jadi petunjuk, geus dia hapus. | **Analogi:** laci katalog perpustakaan. Tangan bersarung mencabut satu kartu dan laci menutup |
| S26 | 67,45–69,82 | 4048–4189 | Tapi aya satu hal yang dia enggak nyaho. | Kembali ke kantor: maneh hampir mematikan monitor, lalu tangannya berhenti. Matanya menangkap sesuatu |
| S27 | 69,82–74,47 | 4190–4468 | File bisa nyimpen catatan, di disket eta, catatannya: Dennis. | **Jawaban:** ikon file terangkat dari layar jadi selembar kertas dan berputar. Di baliknya ada catatan kecil: "terakhir disimpan oleh: …". Nama "Dennis" baru muncul di 73,6 dtk |
| S28 | 74,46–76,90 | 4469–4614 | File yang si dia hapus ogé masih bisa dibaca. | **Bayar analogi S25:** kartunya memang hilang, tapi bukunya masih di rak. Buku itu ditarik dan terbuka |
| S29 | 76,90–79,80 | 4615–4788 | Dari dinya, kapangih lah tempat si dia bikin file. | Ruang serbaguna kosong di malam hari: satu komputer dan printer di ujung ruangan, layarnya masih menyala |
| S30 | 79,80–83,20 | 4789–4992 | Terus kapangih rumahnyah. Di depannyah, ada jip hitam. | Dari dalam mobil polisi: rumah pinggir kota saat senja. Kamera bergeser, dan di 82,5 dtk jip hitam terlihat di halaman |
| S31 | 83,20–85,63 | 4993–5138 | DNA keluarganyah cocok. | Dua pita DNA bergaya kaca bergerak mendekat. Sebagian garisnya menyala sama di "cocok" |
| S32 | 85,64–87,88 | 5139–5273 | dan si Dia berhasil ditangkap. | Siluet pelaku dari belakang di pinggir jalan, diapit dua polisi. Lampu biru-merah menyapu pelan. Tangan ke belakang di "ditangkap" |
| S33 | 87,88–89,82 | 5274–5389 | KEPROK ATUHH GOBLOG!!! | Maneh sendirian di kantor, menatap kamera, bertepuk tangan tiga kali. Di meja, sebuah HP menyala: chat baru dari nomor tak dikenal (**loop ke S01**) |

## Kamera

Posisi memakai koordinat Blender: x 0 = kiri, y 0 = bawah. Arahkan dengan `compose_camera.aim_at_screen()`.

| Shot | Ukuran | Sudut | Gerak | Lensa | Posisi subjek | Aturan & ruang | QC Komposisi (rencana) |
|---|---|---|---|---|---|---|---|
| S01 | MCU | eye level 3/4 | dolly-in pelan | 50mm | mata (0,333; 0,667) | thirds; HP di (0,62; 0,45), ruang gelap di kanan | isi chat tidak perlu terbaca, jadi tidak menjadi teks hook |
| S02 | ECU | POV | terkunci | 100mm | gelembung (0,45; 0,62) | center_symmetry: layar harus terbaca; tepi jempol di foreground | gelembung di y 0,45–0,75, bersih dari pita subtitle |
| S03 | CU | low angle | handheld kecil | 35mm | mata (0,667; 0,667) | thirds; ruang gelap di kiri | reaksi maneh saja, tanpa sosok atau jumpscare |
| S04 | ECU | top-down | terkunci | 85mm | surat (0,40; 0,60) | thirds; posisi surat = posisi HP di akhir S03 | tepi surat miring 10°, tidak sejajar tepi frame |
| S05 | MS | samping 30° | truk lateral | 35mm | map terdekat (0,333; 0,64) | leading lines: deret map menuju kanan atas | sepuluh map terhitung di akhir gerak; tidak ada wajah korban |
| S06 | CU | low angle | pedestal naik | 65mm | map teratas (0,62; 0,68) | diagonal; lampu bokeh di latar | puncak tumpukan berjarak dari tepi atas |
| S07 | MLS | OTS belakang | dolly-in pelan | 35mm | siluet (0,64; 0,68); bahu maneh kiri | thirds; bahu maneh jadi foreground | potongan di tengah paha; siluet tanpa ciri wajah pelaku asli |
| S08 | MS | frontal | terkunci | 50mm | printer (0,50; 0,50) | center_symmetry: deadpan; atas kosong untuk kartu Arab | y 0,70–0,80 bersih untuk kartu Arab |
| S09 | CU | high angle | ikut objek | 65mm | kotak (0,38; 0,62) | thirds; tepi bak truk di foreground | hanya tangan dan lengan; pergelangan tidak terpotong tepi |
| S10 | FS | eye level 3/4 | terkunci | 35mm | pegawai (0,333; 0,60); tong (0,70; 0,42) | diagonal: tangan → lintasan kotak → tong | toko tanpa merek; wajah tetap di atas pita subtitle |
| S11 | MCU | low angle | terkunci | 24mm | mata (0,42; 0,70) | frame within a frame: bibir tong | kertas foreground tidak menutupi mata; surat berhenti di (0,62; 0,55) |
| S12 | MS | samping 30° | truk lateral | 50mm | mata (0,333; 0,667); monitor kanan | thirds; look room ke monitor | garis 180°: maneh kiri, layar kanan di semua adegan kantor |
| S13 | WS | high angle | push-in digital | 28mm | jip (0,40; 0,58); sosok (0,64; 0,56) | thirds; garis parkir mengarah ke jip | **catat komposisi ini untuk S30**; jip tanpa logo; sosok ±1/5 tinggi frame |
| S14 | MS | low angle | ikut objek | 28mm | lembaran (0,62; 0,64) | leading lines: ban kertas menuju kamera | teks koran lain cukup garis abu-abu |
| S15 | ECU | top-down | terkunci | 100mm | iklan (0,45; 0,62) | phi; ujung pena di foreground kanan | dua kata terbaca penuh dalam 1,5 dtk |
| S16 | CU | eye level 3/4 | dolly-in pelan | 85mm | mata (0,382; 0,667) | phi; separuh kanan gelap | tanpa senyum; mata tetap punya pantulan cahaya |
| S17 | MLS | high angle | terkunci | 35mm | maneh (0,333; 0,60); telepon (0,68; 0,44) | negative_space: ruang kosong di atas dan kanan | jeda panjang disengaja; yang bergerak hanya cahaya dan kalender |
| S18 | MS | low angle | dolly-out | 28mm | paket (0,40; 0,55) | lead room ke kanan bawah; ban berjalan jadi garis pandu | stasiun tanpa nama atau logo; paket berhenti di atas pita subtitle |
| S19 | CU | top-down | terkunci | 65mm | disket (0,42; 0,60) | thirds; lidah kardus sebagai bingkai | disket paling terang di frame |
| S20 | ECU | samping 90° | ikut objek | 100mm | ujung disket (0,60; 0,64) | lead room ke slot di kanan | jari terpotong di tengah ruas, bukan di sendi |
| S21 | ECU | frontal | terkunci | 65mm | ikon (0,45; 0,64) | center_symmetry: layar harus terbaca | UI generik, bukan tiruan sistem operasi asli |
| S22 | MCU | eye level 3/4 | dolly-in pelan | 50mm | mata (0,333; 0,667) | thirds; tepi monitor foreground kanan | cahaya layar jadi key light |
| S23 | ECU | frontal | terkunci | 85mm | teks (0,42; 0,62) | negative_space: layar kosong adalah isinya | teks di atas pita subtitle; tahan sampai kursor berkedip dua kali |
| S24 | CU | low angle | orbit kecil | 85mm | disket (0,60; 0,66) | thirds; wajah maneh blur di kiri | label kosong menghadap kamera di "nama" dan "alamat" |
| S25 | ECU | high angle | terkunci | 65mm | kartu (0,45; 0,62) | leading lines: deret kartu | ruang gelap terpisah dari kantor supaya terbaca sebagai analogi |
| S26 | MS | samping 30° | terkunci | 50mm | mata (0,333; 0,667); tangan (0,66; 0,52) | thirds; look room ke monitor | tangan tidak menutupi layar |
| S27 | ECU | eye level 3/4 | orbit kecil | 65mm | catatan (0,45; 0,63) | phi; layar redup di latar | balik kertas selesai di 72,0 dtk; nama muncul tepat di kata VO; hanya nama depan |
| S28 | MS | low angle | truk lateral | 35mm | buku (0,64; 0,66) | leading lines: garis rak | buku satu-satunya yang kena cahaya |
| S29 | WS | eye level frontal | dolly-in pelan | 24mm | komputer (0,40; 0,60) | frame within a frame: kusen pintu | tanpa simbol agama, salib, atau nama tempat |
| S30 | WS | POV | pan ke kanan | 35mm | jip akhir (0,40; 0,58) | komposisi akhir = jip di S13; dasbor di foreground | rumah generik; tanpa nomor rumah atau pelat |
| S31 | ECU | samping 90° | orbit kecil | 100mm | titik temu (0,50; 0,62) | diagonal; latar gelap bersih | hanya **sebagian** garis yang sama, karena ini hubungan keluarga |
| S32 | FS | low angle | dolly-out | 50mm | siluet (0,382; 0,60) | phi; jip gelap di latar kanan | wajah tidak pernah terlihat; tanpa kekerasan |
| S33 | MLS | eye level frontal | terkunci | 35mm | mata (0,50; 0,68); HP (0,66; 0,42) | center_symmetry: menatap penonton | HP di atas pita subtitle dan di luar kolom tombol |

## Benda yang muncul lagi

| Pertama | Dibayar | Isi |
|---|---|---|
| S01–S02 HP dan chat | S33 HP menyala lagi | Loop ke awal |
| S13 jip hitam di CCTV | S30 jip di halaman | Komposisi akhir disamakan |
| S25 kartu katalog dicabut | S28 buku masih di rak | File terhapus tapi masih terbaca (c09) |
| S07 siluet kosong di papan | S32 siluet ditangkap | Bentuk siluet yang sama |

## Aset (selesai 24 Des 2026, belum ada shot yang dirender)

| File di `assets/` | Isi | Shot |
|---|---|---|
| `CHR_disketbtk.blend` | `CHR_maneh` (jaket polisi = fx `jaket`; matikan di S01–S03), `CHR_Pegawai`, `CHR_Polisi1`, `CHR_Polisi2`, `CHR_Pelaku` (siluet tanpa wajah, pose `borgol`) | semua |
| `PROP_disketbtk.blend` | Disket ungu, surat, sereal, paket, komputer, monitor CCTV, printer, kopi, telepon, lampu, kalender, map, arsip, laci katalog, rak buku, koran + iklan dekat, tong, HP, file kertas dua sisi, DNA, tangan berjari maneh dan tangan bersarung | close-up |
| `VEH_disketbtk.blend` | Jip hitam, pikap, dasbor mobil | S09, S13, S30, S32 |
| `SET_kantor_polisi.blend` | Papan berisi siluet + 10 map, meja kerja, printer, jendela. Preset lampu: `siang` (S17), `gelap` (S12) | S04–S08, S12, S15–S17, S19–S24, S26, S27, S33 |
| `SET_toko_parkiran.blend` | Toko, parkiran, pikap, tong. Preset: `malam`, `siang` | S09–S11, S13 |
| `SET_percetakan.blend` | Mesin cetak; koran berjalan lewat node `GERAK` | S14 |
| `SET_stasiun_tv.blend` | Ban berjalan, enam monitor, rak paket | S18 |
| `SET_perpustakaan.blend` | Laci katalog dan rak buku | S25, S28 |
| `SET_ruang_serbaguna.blend` | Ruang kosong, komputer dan printer di ujung | S29 |
| `SET_rumah_jalan.blend` | Rumah, jip, jalan. Preset: `sirene` (S32) | S30, S32 |
| `tex/ui/*.png` | 25 gambar: chat, layar komputer, koran, catatan, kalender, lapisan CCTV | layar dan kertas |

- Kamar S01–S03 dan S33 memakai HP dari `PROP_hp`; kamarnya `video/begadang-subuh/assets/SET_kamar_gamer.blend` (belum diuji gabung).
- Set enfield tidak jadi dipakai: kantor dan rumah dibuat baru supaya gayanya sama dan tidak mirip lokasi asli.
- Ganti layar atau kertas lewat node gambar `IMAGE`. Titik penempatan memakai `ANCHOR_*`, bagian bergerak memakai `*_Pivot`.
- Skrip: `make_ui.py`, `build_props.py`, `build_characters.py`, `build_sets.py`. Cek: `render_qa.py`, `qa_gabung.py`, `qa_lembar.py`; hasilnya di `qa/*_contact.png`.

## Audio (untuk CapCut)
- BGM horor gelap dan rendah. Berhenti total di S23 ("ini tes") dan S27 sebelum "Dennis".
- SFX rekaman asli sesuai benda: notifikasi, kertas, tong sampah, mesin cetak, robekan kalender, klik disket, dengung monitor, tepuk tangan. Tanpa lonjakan volume.
- "GOBLOG" dibiarkan di audio (keputusan pemilik channel); subtitle tetap "TEPUK TANGAN DONG!!!".

## Kesesuaian fakta
- S09: kotak ditaruh di bak truk pegawai toko (c02). S13: orangnya memang tidak dikenali (c04). S18: disket dikirim ke stasiun TV (c05).
- S19: warna ungu berasal dari Wikipedia lewat ringkasan, jadi hanya detail visual.
- S25 dan S28: analogi katalog perpustakaan berasal dari pakar forensik di ABA Journal (c09).
- S29: tempatnya sengaja dibuat umum. S31: DNA keluarga berarti kecocokan sebagian (c11).
- S12–S17 menyederhanakan urutan; S33 dan S01–S03 fiktif.
