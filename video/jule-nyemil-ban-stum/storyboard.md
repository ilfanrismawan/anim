# Storyboard 3D `jule-nyemil-ban-stum` (16 segmen, 88,1 dtk, 60 fps, 1080×1920)

Builder: `scripts/build_scenes.py` (semua kamera lewat `compose_camera.key_composed`, mata/subjek di sepertiga atas).
Batas segmen = titik tengah jeda antar baris (`scripts/timing.json` → `segments`). Frame global; S01 mulai frame 1.

| Seg | Waktu | Baris | Shot | Isi | Kamera / lensa |
|---|---|---|---|---|---|
| S01 | 0,00–4,00 | 1 | MS → CU | Kamar malam. Jule duduk di kasur scroll HP (feed "ASMR BAN STUM"), menggigit roda Ban Stum. Ban Stum bayi di depannya menangis, miring karena roda belakang hilang. Di "ban stum" kamera pindah ke wajah Ban Stum. | Setinggi mata Jule, 30→40 mm, Jule di sepertiga kiri atas |
| S02 | 4,00–6,29 | 2 (Arab) | MCU | Ban Stum melepeh dot, "bicara" (melar-gepeng per suku kata); Jule kaget, roda diturunkan. | Dari sisi Ban Stum, 40→50 mm |
| S03 | 6,29–13,76 | 3 | Low-angle MS | Ruang pindai biru. Cincin pemindai naik-turun; di "perubahan" keping armor merah-emas terbang menempel; topeng turun di "Iron", api pendorong menyala di "Man", Jule terangkat. | 24→22 mm, rendah, dolly in |
| S04 | 13,76–16,67 | 4 | Insert | KTP parodi "KARTU TANDA JULE" (pasfoto render Jule). Di "lelaki" cap merah LAKI-LAKI menghantam kartu + getar. | 24 mm frontal |
| S05 | 16,67–21,49 | 5 | Wide → CU | Kamar malam, jam pink. Jule tidur telentang di kasur tengah; Ban Stum tidur (dot) di kasur sebelah; tangan Jule menempel di drum. Kilau kecil di "menempel". | High angle wide 28 mm → push ke tangan |
| S06 | 21,49–30,70 | 6–7 | Wide → jam → pusar | "Awalnya…": wide diam. Jarum jam berputar ke 12 di "tengah peuting", jam berdering bergetar. Pusar menyala pink (glow 0→1 + lampu titik). Kamera menukik ke pusar (masuk cahaya = sambungan ke perut). | 28→45→35 mm |
| S07 | 30,70–34,75 | 8 | Wide → MS | Di dalam perut: gua daging pink bergelombang, ban dalam jadi lantai. Pak Wowo berdiri, gelombang suara. | 18→30 mm turun dari atas |
| S08 | 34,75–38,00 | 9 | MCU | Pak Wowo memelas bicara; balon pikiran toa "SPEAKER MESJID" muncul di "speaker". | 45→40 mm |
| S09 | 38,00–46,59 | 10 | MS → wide | Luar angkasa. Jule melayang menyala, partikel kosmik masuk ke pusar. Otak keluar dari kepala di "otak", terbang ke bumi; 7 kadal raksasa hijau muncul satu per satu di 7 benua. | 30→35→30 mm |
| S10 | 46,59–55,69 | 11 | Top-down → CU | Jalan pagi. Jule terkapar menyala merah di antara semangka. Mata berkedip oranye seperti sein mulai "lampu sein". | Crane turun dari atas, 30→45 mm |
| S11 | 55,69–57,41 | 12 INNAMAA | ECU | Wajah Jule, sein berkedip cepat, crash zoom + dutch + getar. | 35 mm dari atas wajah |
| S12 | 57,41–65,39 | 13 | Wide | Kabel pink tebal dari pusar Jule ke tiang "MARKONDAH". Biksu angin generik (pihak "Avatar") berputar di kiri; bapak pemerintah dengan gunting raksasa di kanan; gunting gagal di "memutus" (percik). Akhir: tilt ke papan MARKONDAH. | 26–32 mm |
| S13 | 65,39–68,99 | 14 | Potongan tanah | Kamera turun ke bawah aspal: lapisan tanah, 5 aliran kabel berkedip bergantian mengikuti ketukan 0,3 dtk, lampu disko, badan Jule memantul. | 24→22 mm |
| S14 | 68,99–75,41 | 15 | MS | Pak Wowo tersenyum menyodorkan sertifikat bingkai "SERTIFIKAT RESMI OROWODOL" (berbalik di "sertifikat"), segel emas ASLI menghantam di "orowodol". | 30–32 mm |
| S15 | 75,41–84,51 | 16 | Wide → MS | Depan papan "RUMAH DUKA". Ibu & bapak menggeleng di "menolak". Engsel muncul di pinggang Jule, badan atas berayun seperti pintu. Papan BPJS + ✗ di "BPJS", papan INDIHOME + ✓ + router berkedip di "Indihome". | 26–32 mm |
| S16 | 84,51–88,11 | 17 | Wide | Sore. Jule memikul tiang listrik berjalan serong; awan gelap bergerak, hujan turun tepat di "hujan". | 28→26 mm |

## Aset
- Dipakai ulang: Jule versi pusar (`video/jule-ngecas-pusar/assets/chr_jule/CHR_Jule_Pusar.blend`, kontrol `glow`, `sein_L/R`), kamar 3 kasur (`video/tidur-duluan/assets/SET_tidur.blend`), Ban Stum bayi (`video/kalo-maneh-hamil-ban-stum/assets/ban_stum/PROP_BanStum.blend`), Pak Wowo (`video/ketika-maneh-jadi-mie-ayam/assets/pak_wowo`), ibu & bapak (`video/jule-ngecas-pusar/assets/chr_pendukung`), latar jalan (`video/jule-ngecas-pusar/scripts/backdrop_lib.py`).
- Baru, prosedural (`scripts/props_jns.py`): roda camilan bergigit, armor merah-emas generik, jam pink, gua perut, toa, partikel kosmik, bumi 7 benua, kadal raksasa generik, semangka, tiang + papan, kabel tebal, gunting raksasa, biksu angin generik, potongan tanah, router, engsel, awan, hujan.
- Tekstur (`scripts/make_textures.py`, teks sudah jadi gambar → aman di Linux/Vast.ai): feed HP, KTP parodi + pasfoto (`scripts/render_foto_jule.py`), cap LAKI-LAKI, sertifikat, segel, papan MARKONDAH/RUMAH DUKA/BPJS/INDIHOME, tanda ✓/✗, balon toa, langit bintang.
- Pagar: armor, kadal raksasa, dan biksu angin sengaja generik (bukan desain film/kartun). Merek (BPJS, IndiHome) hanya tulisan polos tanpa logo.
