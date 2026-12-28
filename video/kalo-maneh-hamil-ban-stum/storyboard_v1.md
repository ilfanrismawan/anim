# Storyboard v1: "Kalo Maneh Hamil Ban Stum"

Status: **blocking plan (19 Des 2026), 15 beat, ±64,2 dtk @ 60 fps (±3.852 frame).** Mengikuti `script_vo.md` v2. Timing masih estimasi; kunci ulang ke rekaman VO lewat Whisper sebelum scene build.

- **Bentuk produksi belum diputuskan.** Pilihannya True One-Shot seperti mie ayam, atau per shot. Beat di bawah ditulis sebagai satu kamera yang terus mengikuti ban stum, jadi bisa dipakai untuk keduanya. Untuk one-shot, transisi antar lokasi memakai whip-pan atau ban stum yang lewat menutupi lensa.
- Semua subtitle dibuat di CapCut. **Tanpa teks hook.** Teks di dalam frame hanya layar HP, buku PR, spanduk, dan lencana TOP GLOBAL (generik).
- Tanpa gore atau jumpscare. Keguguran divisualkan murni sebagai benda: silinder besi lepas lalu menggelinding.

## S01: gerbang detik 0 (wajib, aturan 1)
- **Konflik frame 1:** ban stum **sudah setengah lepas** dari perut maneh (shape key `hamil` ±0,5, ban stum terlihat jelas keluar dari perut). Maneh dalam `POSE_Panik` dengan mata melotot dan tangan menggapai. Gerakan sudah berjalan: ban stum miring dan mulai jatuh. Tanpa fade-in.
- **Konflik VO ≤2 dtk:** "Kalo maneh **keguguran**…" (kata ke-3, ±1 dtk).
- **Tes screenshot:** tanpa suara terbaca "perut mie ayamnya copot ban besi".

## Beat
| Beat | Waktu (dtk) | Frame | VO (ringkas) | Visual | Maneh (aksi mengejar) | Kamera | Aset |
|---|---|---|---|---|---|---|---|
| S01 | 0,0–3,4 | 1–204 | Kalo maneh keguguran… ban stum | Frame 1 = ban stum setengah lepas. "Plok" jatuh, memantul sekali (`squash`), lalu menggelinding keluar pintu kamar | Panik, menggapai, perut kempes (`hamil` 0,5→0) | Medium close-up rendah three-quarter, push-in cepat lalu ikut ban turun ke lantai | maneh_hamil, ban_stum (`roll`, `squash`, `cry` 0), SET_bedroom (reuse `video/ketindihan/assets/SET_bedroom.blend`) |
| S02 | 3,4–5,6 | 205–336 | jangan langsung manggil damkar, kalemin weh | Insert HP: jempol di tombol "113", HP diturunkan pelan | Sudah mulai lari ke pintu sambil menurunkan HP | Close-up HP → tilt ke maneh yang lari | PROP_HP_Damkar |
| S03 | 5,6–8,8 | 337–528 | datengin pohon toge… Abel Gehu | Gang kampung (latar sore). Pohon toge raksasa bergoyang (`sway`), Abel Gehu (CHR_Abel, `POSE_Lambai`) melambai dari pagar sambil memegang gehu hidup (`wave`, `smile`) | Nyaris menangkap; ban stum memantul di akar toge dan lolos | Tracking rendah di belakang ban stum, tinggi ±0,3 m | SET_PohonToge_AbelGehu (+ `ENV_LatarKampung`, world `BG_Langit_Sore`) |
| S04 | 8,8–12,8 | 529–768 | Kunti Baddie… Sundel Baddie… Dajjal ke sekolah | Ban stum berhenti di kaki Dajjal. Dajjal memungut, lalu berjalan pergi digandeng Kunti dan Sundel (`POSE_Gandeng`) | Sampai sedetik terlambat, tangannya menangkap angin | Low angle dari belakang ban stum → pull-back memperlihatkan bertiga | dajjal_bocil, Kunti Baddie (aset mie ayam), Sundel Baddie v2 |
| S05 | 13,0–15,8 | 780–948 | Al-baqaratu tasyrabusy-syaaya fil-mathbakh! | Tiba di sekolah, lewat kantin: sapi menyeruput teh (`seruput`), matanya mengikuti maneh | Lewat terengah-engah di belakang rombongan | Lateral truck sejajar konter kantin | ENV_Kantin, CHR_SapiTeh |
| S06 | 16,0–22,0 | 960–1320 | Tapi … ngegilas PR matematika, biar nilai rata-ratanya beneran rata | Di kelas, Dajjal mendorong ban stum (`POSE_Dorong`, `grin`) di atas buku PR, yang jadi gepeng (`gepeng` 0→1) | Merebut ban stum, tapi ban lepas dan menggelinding ke lantai | Top-down ke buku → turun ke level meja | ENV_Kelas, PROP_BukuPR, dajjal_bocil |
| S07a | 22,2–25,8 | 1332–1548 | Tah, guru BK-nya marah, terus berubah jadi bel sekolah | Guru BK menggembung, "puff", lalu jadi bel (`marah` 1) | Terpaku memegang ujung ban stum | Medium, tilt-up ke bel di dinding | CHR_BelGuruBK, tokoh PNS ep.1 untuk wujud guru sebelum berubah |
| S07b | 25,8–28,8 | 1548–1728 | Sorana kek alarm subuh nu teu bisa di-snooze | Bel berdering tanpa henti (`dentang` −1..1 bolak-balik), gelombang suara, semua menutup telinga | Menutup telinga, ban stum terlepas lagi | Shake kecil tiap dentang | CHR_BelGuruBK |
| S07c | 29,0–31,3 | 1740–1878 | Padahal hari ieu teh class meeting | Keluar ke lapangan depan: spanduk class meeting berkibar (`angin`), bola voli | Mengejar ke lapangan | Wide-to-medium, kamera melaju bersama ban stum | ENV_Sekolah (`ENV_DepanSekolah`, `ENV_Latar`, world `BG_Langit_Siang`) |
| S08 | 31,6–33,0 | 1896–1980 | INNAMAA SYUDUDUU!! | Dentang terakhir melempar ban stum melambung tinggi; **hening sesaat** di puncak lemparan, berlatar langit siang | Melongo ke atas | Worm's-eye, ban stum di tengah frame atas | ban_stum (`look_x`, `cry` 0) |
| S09 | 33,2–37,0 | 1992–2220 | Ternyata ban stum maneh malah juara hiji lomba balap karung | Ban stum mendarat, menggelinding melewati pita finis, mendahului 3 karung kosong yang melompat-lompat. Konfeti, piala kecil jatuh di atas ban | Mau mengambil, tapi tersandung karung; ban stum dan piala terdorong keluar pagar | Low tracking di garis finis → crane-up kecil | **BARU:** PROP_KarungBalap ×3 (lompat), PROP_PitaFinis (putus), PROP_Piala, FX_Konfeti |
| S10 | 37,2–41,2 | 2232–2472 | Makanya tong sekali-kali nitip ban stum ke tukang cilok depan sekolah | Ban stum mendarat di gerobak cilok depan gerbang | Sampai di gerbang dan tertahan pagar | Medium, ban stum masuk frame dari atas | PROP_GerobakCilok, ENV_DepanSekolah (jalan + tiang listrik di latar) |
| S11 | 41,2–45,4 | 2472–2724 | Nanti ciloknya push rank, terus jadi top global damkar server Asia | Cilok main HP → lencana TOP GLOBAL → helm damkar, menyemprot pakai selang kuah (`semprot`, `cilok_senyum`) | Kena semprot, basah kuyup | Close-up HP → medium cilok → reaksi maneh | CHR_Cilok, PROP_HP_TopGlobal |
| S12 | 45,6–50,4 | 2736–3024 | Padahal admin menfess sekolah udah nyaho… dikira editan AI | Layar HP: base sekolah generik, kiriman lama berisi foto cilok berhelm, balasan "editan AI?" bertumpuk | (di luar layar; tangan maneh memegang HP) | Phone POV, scroll pelan | PROP_HP_Menfess (**tekstur layar baru** dengan balasan "editan AI?") |
| S13 | 50,6–55,6 | 3036–3336 | Makanya mereka ngepel kelas pake seblak level lima, sampe ban stum maneh ceurik kapedesan | Pel seblak menyeret ban stum di genangan merah, ban stum menangis kepedasan (`cry` 1) | Berlutut lalu memeluk ban stum | Floor-level side view → push-in ke wajah ban stum | PROP_SeblakPel, ENV_Kelas, ban_stum |
| S14 | 55,8–62,2 | 3348–3732 | Jadi kesimpulannya… balik sendiri pas maneh hamil deui | Ban stum lepas dari pelukan, menggelinding pulang sendiri (whip melewati gang toge), masuk kamar, "plok" kembali ke perut (`hamil` 0→1) | Mengejar santai, lalu lega | Follow cam → match ke komposisi S01 | maneh_hamil (**pose baru `POSE_Peluk`**), SET_bedroom |
| S15 | 62,4–64,2 | 3744–3852 | Sampai ketemu tahun depan kamari! | Komposisi persis frame 1; di frame terakhir ban stum mulai bergeser lepas lagi (`hamil` 1→0,5) supaya loop mulus | Wajah mulai panik lagi | Locked, sama dengan S01 | sama dengan S01 |

## Ritme dan aturan
- **Re-hook:** lokasi atau kejadian berganti tiap 3–6 dtk; blok terpanjang ±6 dtk (S06).
- **Tangga gagal-menangkap:** S03 akar toge, S04 diambil Dajjal, S06 lepas dari meja, S07b bel, S09 karung, S10 pagar. Berhasil di S13, lepas lagi di S14.
- **INNAMAA 1×** di S08 (±49%), langsung disusul pembalik S09. **Kalimat Arab** di S05, berjarak ±18 dtk.
- **Perbandingan sehari-hari** di S07b (dtk ±26).
- **Pemicu share implisit** di S11–S12 (dtk 41–50, 64–78%).
- **Loop:** S15 = S01.

## Aset storyboard (status 19 Des 2026: semua sudah ada)
| Aset | Untuk | Status / file |
|---|---|---|
| `POSE_Lari` maneh | S02–S10 | ✅ `assets/maneh_hamil/CHR_MieAyam_Hamil.blend` (pakai `hamil` 0). QA `qa/maneh_hamil/sheet_pose_baru.png` |
| `POSE_Peluk` maneh | S13–S14 | ✅ file yang sama. Berlutut, lengan memeluk di depan dada. Ban stum dipasang di scene dengan skala ±0,5, posisi ±(0, −0,2, 0,40) |
| PROP_KarungBalap ×3 | S09 | ✅ `assets/lomba_props/SET_Props_Lomba.blend`, kontrol `LOMBA_Root.lompat_1/2/3`: 1 melenting, −1 mendarat gepeng |
| PROP_PitaFinis + 2 tiang | S09 | ✅ file yang sama, kontrol `putus` (dua separuh menjuntai di tiang) dan `pita_kibar`. Tiang bambu berlilit merah-putih, garis kapur di y = 0 |
| PROP_Piala kecil | S09 | ✅ file yang sama, emas polos tanpa tulisan, kontrol `piala_kilau` |
| FX_Konfeti | S09 | ✅ file yang sama, 420 kertas, kontrol `konfeti` (0 gumpalan di atas finis, 1 menyebar lalu jatuh dan rebah di tanah) |
| Tekstur layar menfess v2 | S12 | ✅ `assets/sekolah_props/textures/hp_menfess.png` dengan 6 balasan "editan AI?" bertumpuk. Sudah di-pack ulang ke `SET_Props_BanStum.blend` |
| SET_bedroom | S01, S14–S15 | ✅ dicek: `video/ketindihan/assets/SET_bedroom.blend` berskala meter, lantai z 0, kamar 3,5 × 3,2 m, plafon 3 m. Pintu 2 m di dinding kiri (x −1,75, y 0,47–1,33), cocok dengan maneh (±1,4 m). Lampu default mode malam (Moon); lampu Morning ada tapi energinya 0. File itu bernilai 30 fps, jadi saat di-append atur scene ke 60 fps |
| Abel Gehu baru | S03 | ✅ `assets/abel/CHR_Abel.blend` memegang gehu lama. Set pohon toge tetap memakai gehu lama sebagai "rumah" |
| Sundel Baddie v2 | S04 | ✅ `assets/sundel_baddie_v2/` (outfit baru, lubang tembus perut). Pakai ini, bukan aset mie ayam |

## Gate berikutnya
1. Pemilik channel menyetujui naskah v2 dan memutuskan one-shot atau per shot.
2. Rekam VO, align dengan Whisper, kunci frame range.
3. Blocking scene 9:16 dan QA contact frames (semua aset sudah ada).
