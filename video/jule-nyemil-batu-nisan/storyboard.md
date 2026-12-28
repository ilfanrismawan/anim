# Storyboard: Jangan Pernah Tidur sambil Nyemil Batu Nisan

Jalur B2 Hiburan-absurd · 9:16 · 1080×1920 · 60 fps · Eevee · clay/stylized · 24 Des 2026.

- **Dikunci ke rekaman** `voice over.mp3` (121,23 dtk = **7274 frame**). Tiap potongan jatuh di awal kata (`audio/vo_words.json`); isi VO mengikuti `script_vo.md`.
- **Belum ada scene.** Ini rencana; aset dan kontrolnya ada di `docs/ASET_3D.md`.
- **File ini dihasilkan** oleh `scripts/buat_storyboard.py` bersama `shot_plan.json`. Ubah di skrip, bukan di sini.
- 33 shot, rata-rata 3.7 dtk; dekat 55%, sedang 27%, lebar 18%; lensa [24, 28, 35, 50, 65, 85, 100]; jeda terpanjang antar awal shot ber-★ 8.0 dtk (dtk 63.9).
- ★ = keanehan baru / baris yang diharapkan memancing like.
- Tanpa teks hook, tanpa ajakan. Subtitle Indonesia penuh, SFX, dan musik ditambahkan di CapCut. Serah terima: MP4 per shot.
- Posisi kamera ditulis sebagai (x; y) layar, y dari bawah. Arahkan dengan `compose_camera.aim_at_screen()`.

## Premis dan rantai
**Premis dalam satu kalimat:** Jule nyemil batu nisan sebelum tidur, lalu badannya pelan-pelan jadi nisan.

Nyemil nisan → gigi rontok → salah mengenali orang → perut dingin, bau tanah → kulit marmer → kaku → kening terukir → ditolak dokter (kipas angin) → ditolak kelurahan (nasi kuning) → masuk aquarium (lumut julid) → dikira pidato → jadi dugong → **nyemil nisan lagi** (loop).

## Kondisi Jule per shot (kontinuitas)
| Shot | Gigi | Kulit | Kening | Lain |
|---|---|---|---|---|
| S01–S02 | utuh | normal | poni | |
| S03–S05 | ompong mulai 10,62 | normal | poni | S01–S05 = peringatan umum |
| S06–S11 | utuh | normal | poni | kilas balik ke awal; perut es S10, bau S11 |
| S12–S14 | utuh | marmer | poni | kaku mulai S13 |
| S15–S23 | utuh | marmer | ukiran "JULE / WILUJEUNG ENJING KAMARI" | mata sein + air terjun hanya S23 |
| S24–S31 | ompong saat senyum (S28) | marmer .6 | tertutup lumut (`ukiran` 0) | lumut penuh mulai S25 |
| S32–S33 | tertutup moncong | marmer .6 | tertutup lumut | dugong terlihat di S33 |

## Lokasi
| Set | Shot | File |
|---|---|---|
| Kamar | S01–S05, S10–S16 | `video/tidur-duluan/assets/SET_tidur.blend` (`SET_kamar_gamer`), satu kasur, dua lainnya disembunyikan |
| Kuburan belakang rumah | S06–S09, S24–S33 | `SET_KuburanBelakang`; mulai S24 dengan `PROP_Akuarium` di (-.5, .5, 0). Jule disimpan di tempat nisannya berasal |
| Rumah sakit | S17–S20 | `SET_RumahSakit` |
| Kelurahan | S21–S23 | `SET_Kelurahan` |

Tokoh lama: ibu & bapak (`jule-ngecas-pusar/.../CHR_Pendukung.blend`), Si Kipas (`.../CHR_Kipas.blend`), Pak Wowo (`Assets/characters/CHR_Seri.blend`).

## Status gambar uji diam (24 Des 2026)
Ke-33 shot sudah punya pose, prop, cahaya, dan kamera di `scripts/shots_diam.py`; hasilnya `qa/shots/Sxx.png` dan `qa/SHEET_shots_1.png` / `_2.png`. Gambar itu dibuat sebelum animasi; posisi akhir ikut `scenes/`.

## Status animasi (24 Des 2026)
Ke-33 shot sudah dianimasikan di `scripts/shots_anim.py` (pustaka `scripts/anim_lib.py`) dan disimpan sebagai `scenes/shot_Sxx.blend`: 60 fps, 1080x1920, 32 sampel, gambar dan font sudah dikemas. Cek ulang satu shot: `sh scripts/gerak.sh S01`. Pengecekan baru lewat gambar kecil per beberapa frame (`qa/SHEET_gerak_1..4.png`), belum lewat video bergerak. Render penuh belum dijalankan.
Beda dari rencana: Jule di S31 diperkecil jadi 70% supaya muat berenang di akuarium 1,6 m; di shot akuarium lain Jule digeser ke belakang supaya tidak menembus kaca depan. Di S30 ibu dan bapak duduk di kursi plastik; di S33 kamera maju ke wajah untuk gigitan terakhir.
- **Latar:** kamar memakai `ENV_HiasKamar` + `ENV_Plafon`; kuburan memakai `ENV_Luar` (rumah tetangga, pohon, awan) dengan cahaya malam, senja (S24-S25), pagi (S32-S33).
- **Beda dari spesifikasi shot:** S29 subjek di (.74, .66); S26 di (.56, .70) supaya senter masuk gambar; S11 di (.42, .60); S21 di (.52, .69) dengan ibu & Jule di depan loket; S22 lensa 50 mm dari atas 74°, meja dimajukan supaya lantai tidak terlihat; S27 berakhir sebagai MCU di tulisan nisan (nisan skala .72, kaca depan disembunyikan).
- **Tanpa kemasan keripik** (permintaan pemilik channel): Jule selalu menggigit nisannya langsung (S01, S02, S06, S08, S09, S27, S33).
- **Sebelum Vast.ai:** dua gambar di `SET_tidur.blend` (`hp_videocall.png`, `peta_terbalik.png`) belum tertanam; pack dulu.

## QC terhadap aturan channel
| Aturan | Hasil |
|---|---|
| Konflik di frame 1 | Lolos (lihat S01) |
| Keanehan pertama setelah hook <6 dtk | Lolos: kasur penuh nisan bekas gigitan di S02 (3,0) |
| Tanpa CTA, teks hook, Part 2 | Lolos |
| Durasi 55–60 dtk | **Tidak lolos, disengaja:** pemilik channel memilih VO utuh |
| Tanpa narasi latar panjang | **Berisiko:** "Kejadian ini dialami oleh seseorang yang berinisial" (18–22) adalah pola yang menurunkan retensi di Jule ngecas pusar. Ditolong visual: lampu menyala, Jule tertangkap basah |
| INNAMAA 1× dan kalimat Arab | **Tidak ada di rekaman.** Tidak ditambahkan |
| Ukiran vs VO | VO 57–60 dtk menyebut nama lengkap dan tanggal; ukiran hanya "JULE" atas permintaan pemilik channel |
| Orang nyata | Presiden hanya lewat mimbar, tanpa sosok atau wajah |

## Ringkasan shot

| Shot | Dtk | Frame | Lama | Set | Ukuran | VO |
|---|---|---|---|---|---|---|
| S01 | 0,00–3,00 | 1–180 | 3,00 | Kamar | CU 65mm | Jangan pernah tidur sambil nyemil batu nisan, |
| S02 | 3,00–7,84 | 181–470 | 4,84 | Kamar | MS 35mm | meskipun kamu lagi kelaparan parah dan nggak aya makanan lain di rumah. |
| S03 | 7,84–11,48 | 471–689 | 3,64 | Kamar | ECU 85mm | Sebab, batu nisan itu nggak cuma bikin gigi rontok, |
| S04 | 11,48–14,24 | 690–854 | 2,76 | Kamar | MCU 50mm | tapi juga bikin tubuhmu nggak bica bedain |
| S05 | 14,24–18,10 | 855–1086 | 3,86 | Kamar | MLS 35mm | mana orang yang masih hidup dan mana yang udah modar. |
| S06 | 18,10–21,70 | 1087–1302 | 3,60 | Kuburan | WS 24mm | Kejadian ini dialami oleh seseorang yang berinisial, Jule. |
| S07 | 21,70–24,60 | 1303–1476 | 2,90 | Kuburan | MCU 50mm | Karena terlalu pelit beli camilan, |
| S08 | 24,60–28,36 | 1477–1702 | 3,76 | Kuburan | CU 85mm | Jule memiliki kebiasaan aneh menggerogoti serpihan batu nisan |
| S09 | 28,36–32,16 | 1703–1930 | 3,80 | Kuburan | MLS 28mm | bekas dari kuburan belakang rumah setiap mau tidur. |
| S10 | 32,16–37,22 | 1931–2233 | 5,06 | Kamar | MS 50mm | Awalnya nggak aya masalah. Jule cuma merasa beuteungnyah sedikit saeutik dingin |
| S11 | 37,22–40,12 | 2234–2407 | 2,90 | Kamar | CU 65mm | dan babangusnyah sering bau tanah basah. |
| S12 | 40,12–46,12 | 2408–2767 | 6,00 | Kamar | MCU 50mm | Tapi, lama-kelilaan, kulit Jule berubah jadi pucat dan keras siga marmer. |
| S13 | 46,12–50,10 | 2768–3006 | 3,98 | Kamar | MS 35mm | Suatu malam, Jule terbangun dalam kondisi kaku nteu bisa gerak. |
| S14 | 50,10–54,88 | 3007–3293 | 4,78 | Kamar | MCU 24mm | Waktu keluarga mencoba menghudangkinnyah, mereka kaget bukan main. |
| S15 | 54,88–60,16 | 3294–3610 | 5,28 | Kamar | CU 65mm | Di kening Jule, tiba-tiba muncul ukiran nama lengkap dan tanggal kematiannya sendiri, |
| S16 | 60,16–63,88 | 3611–3833 | 3,72 | Kamar | ECU 100mm | lengkap dengan tulisan "Wilujeung Enjing Kamari". |
| S17 | 63,88–67,24 | 3834–4034 | 3,36 | Rumah sakit | FS 28mm | Keluarga langsung panik dan membawa Jule ke rumah sakit. |
| S18 | 67,24–71,86 | 4035–4312 | 4,62 | Rumah sakit | MCU 50mm | Tapi, dokter menolak memeriksa karena menurut alat pendeteksi medis, |
| S19 | 71,86–74,50 | 4313–4470 | 2,64 | Rumah sakit | ECU 85mm | tubuh Jule sudah terbaca sebagai kipas angin |
| S20 | 74,50–76,32 | 4471–4579 | 1,82 | Rumah sakit | MLS 35mm | yang suka scroll Tiktok. |
| S21 | 76,32–79,12 | 4580–4747 | 2,80 | Kelurahan | MS 35mm | Bahkan, waktu keluarga mau melapor ke kelurahan, |
| S22 | 79,12–83,08 | 4748–4985 | 3,96 | Kelurahan | CU 65mm | status KTP Jule otomatis berubah jadi nasi kuning, |
| S23 | 83,08–88,12 | 4986–5287 | 5,04 | Kelurahan | MCU 35mm | padahal matanya masih berupa sein motor dan terus meneteskan air terjun. |
| S24 | 88,12–91,34 | 5288–5480 | 3,22 | Kuburan | FS 35mm | Sampai sekarang, Jule terpaksa diletakkan di aquarium |
| S25 | 91,34–95,76 | 5481–5746 | 4,42 | Kuburan | MCU 50mm | karena sudah nggak dianggap manusia lagi, tapi Lumut Julid. |
| S26 | 95,76–98,04 | 5747–5882 | 2,28 | Kuburan | MCU 50mm | Setiap malam, warga sekitar sering |
| S27 | 98,04–101,58 | 5883–6095 | 3,54 | Kuburan | WS 35mm | mendengar suara orang mengunyah pelan di dalam peristirahatannya. |
| S28 | 101,58–104,54 | 6096–6272 | 2,96 | Kuburan | CU 65mm | Jule masih terlihat normal, sadar sepenuhnya, |
| S29 | 104,54–107,58 | 6273–6455 | 3,04 | Kuburan | MS 24mm | tapi nggak aya satu pun yang mau membantunya |
| S30 | 107,58–111,88 | 6456–6713 | 4,30 | Kuburan | WS 28mm | karena semua orang mengira itu cuma pak presiden yang sedang berpidato. |
| S31 | 111,88–116,80 | 6714–7008 | 4,92 | Kuburan | MLS 35mm | Pelajaran dari kisah ini adalah, janganlah kamu berenang di dalam aquarium. |
| S32 | 116,80–118,76 | 7009–7126 | 1,96 | Kuburan | ECU 85mm | Bisa saja keisukan harinyah kamu |
| S33 | 118,76–121,23 | 7127–7274 | 2,47 | Kuburan | FS 35mm | berubah menjadi duyung dugong. |

## Detail per shot

### S01 · 0,00–3,00 dtk · frame 1–180 · Kamar
> Jangan pernah tidur sambil nyemil batu nisan,

- **Konflik frame 1:** gigi Jule sudah menancap di batu nisan, di atas kasur.
- **Konflik VO ≤2 dtk:** "Jangan pernah tidur sambil nyemil…" (kata "nisan" selesai di 2,50; sampai saat itu gambarnya yang menunjukkan nisan).
- **Kejadian:** Frame 1: gigi Jule SUDAH menancap di nisan, serpihan terlempar. Kunyah 2 kali, mata melirik kamera.
- **Info baru:** Camilan sebelum tidurnya batu nisan ★
- **Aset & kontrol:** Jule `gigit_nisan`; `NISAN gigit` 1→2 di "nyemil" (1,56)
- **Kamera:** CU, setinggi mata, 3/4 kanan, 65mm, gerak dolly-in. mata Jule di (0.36; 0.66), thirds.
- **Kedalaman:** depan: tepi selimut gelap di bawah. Ruang kosong: kanan: nisan masuk mulut.
- **Cahaya:** lampu tidur hangat, rim biru. **SFX (CapCut):** gigitan batu pecah (0,0 dan 1,6). **Transisi:** potong langsung.
- **QC Komposisi:** teks nisan boleh terbaca sebagian, tidak menyentuh tepi.

### S02 · 3,00–7,84 dtk · frame 181–470 · Kamar
> meskipun kamu lagi kelaparan parah dan nggak aya makanan lain di rumah.

- **Kejadian:** Jule di kasur menggigit nisan utuh dengan lahap seperti makan semangka. Di sekelilingnya berserakan nisan lain yang sudah habis digigit.
- **Info baru:** Ternyata malam ini sudah nisan keempat ★
- **Aset & kontrol:** Jule `gigit_nisan`; `NISAN gigit` 2→3; 3 nisan bekas
- **Kamera:** MS, dari atas 55°, 35mm, gerak statis. mulut Jule + nisan di (0.50; 0.62), center_symmetry: deadpan, nisan bekas gigitan mengelilingi Jule.
- **Kedalaman:** depan: nisan bekas gigitan. Ruang kosong: kasur di sekelilingnya.
- **Cahaya:** hangat, sudut kamar gelap. **SFX (CapCut):** gigitan batu, kunyahan, perut keroncongan. **Transisi:** potong.
- **QC Komposisi:** mulut dan bekas gigitan di atas pita subtitle.

### S03 · 7,84–11,48 dtk · frame 471–689 · Kamar
> Sebab, batu nisan itu nggak cuma bikin gigi rontok,

- **Kejadian:** Jule nyengir bangga. Tepat di "rontok" gigi depannya lepas satu-satu, cengirannya tetap.
- **Info baru:** Gigi rontok, tetap senyum ★
- **Aset & kontrol:** ekspresi `ketawa`; `ompong` 0→1 dan `PROP_GigiRontok` di 10,62
- **Kamera:** ECU, sedikit dari bawah mulut, 85mm, gerak statis. mulut Jule di (0.42; 0.64), phi.
- **Kedalaman:** depan: gigi jatuh lewat depan lensa. Ruang kosong: bawah: jalur jatuh gigi.
- **Cahaya:** key lembut depan. **SFX (CapCut):** tik-tik-tik gigi di lantai (10,6). **Transisi:** potong.
- **QC Komposisi:** mulut di titik phi, gigi jatuh keluar bawah.

### S04 · 11,48–14,24 dtk · frame 690–854 · Kamar
> tapi juga bikin tubuhmu nggak bica bedain

- **Kejadian:** Kepala Jule menoleh kiri, kanan, kiri, seperti memilih teman. Alis naik sebelah.
- **Info baru:** Jule bingung membandingkan dua sosok
- **Aset & kontrol:** Jule `kaku` + kepala di-key; ompong 1
- **Kamera:** MCU, setinggi mata, depan, 50mm, gerak pan. mata Jule di (0.50; 0.67), center_symmetry: menimbang kiri dan kanan.
- **Kedalaman:** depan: bahu bapak, blur kiri. Ruang kosong: kiri dan kanan seimbang.
- **Cahaya:** hangat. **SFX (CapCut):** derit leher pelan. **Transisi:** eyeline match ke dua sosok.
- **QC Komposisi:** ompong terlihat hanya saat mulut buka.

### S05 · 14,24–18,10 dtk · frame 855–1086 · Kamar
> mana orang yang masih hidup dan mana yang udah modar.

- **Kejadian:** Nisan berselimut duduk di kasur, bapak berdiri dengan tangan terulur. Jule menyalami NISAN dengan hormat (15,4), lalu menutup muka bapak pakai selimut (17,0).
- **Info baru:** Nisan disalami, bapak dianggap sudah modar ★
- **Aset & kontrol:** Jule `gigit_nisan` dimodifikasi; `NISAN gigit` 0; `CHR_bapak`
- **Kamera:** MLS, samping, setinggi dada, 35mm, gerak statis. wajah Jule (kiri) di (0.33; 0.66), thirds: segitiga Jule, nisan, bapak.
- **Kedalaman:** depan: ujung kasur. Ruang kosong: kanan: bapak menunggu.
- **Cahaya:** hangat, bapak sedikit lebih gelap. **SFX (CapCut):** kain selimut. **Transisi:** potong.
- **QC Komposisi:** tiga sosok terpisah, tidak saling menempel.

### S06 · 18,10–21,70 dtk · frame 1087–1302 · Kuburan
> Kejadian ini dialami oleh seseorang yang berinisial, Jule.

- **Kejadian:** Malam. Jule celingukan di belakang rumah. Di kata "Jule" (21,2) lampu belakang rumah menyala dan ia tertangkap basah, membeku.
- **Info baru:** Pelakunya ketahuan di kuburan sendiri
- **Aset & kontrol:** `KUB lampu_rumah` 0→1 di 21,18; `bulan` 1
- **Kamera:** WS, dari atas 25°, 3/4, 24mm, gerak crane-down. Jule kecil di (0.62; 0.60), thirds; lantai naik ke atas.
- **Kedalaman:** depan: nisan miring, blur kiri bawah. Ruang kosong: kiri: deretan nisan.
- **Cahaya:** bulan biru, lalu kuning rumah. **SFX (CapCut):** jangkrik; klik saklar (21,2). **Transisi:** potong siang-malam.
- **QC Komposisi:** tinggi Jule ≥1/5 frame, rim jelas.

### S07 · 21,70–24,60 dtk · frame 1303–1476 · Kuburan
> Karena terlalu pelit beli camilan,

- **Kejadian:** Jule memeluk dompet khayalan ke dada, lalu menepuk nisan seperti mencoba semangka di pasar.
- **Info baru:** Memilih nisan seperti memilih semangka ★
- **Aset & kontrol:** Jule `gigit_nisan`→`kaku`; tangan di-key
- **Kamera:** MCU, dari bawah 20°, 50mm, gerak statis. mata Jule di (0.34; 0.68), thirds.
- **Kedalaman:** depan: tepi nisan di bawah. Ruang kosong: kanan: rumah terang.
- **Cahaya:** key hangat tambahan ke wajah. **SFX (CapCut):** tepukan batu 2 kali. **Transisi:** potong.
- **QC Komposisi:** kepala lepas dari garis atap rumah.

### S08 · 24,60–28,36 dtk · frame 1477–1702 · Kuburan
> Jule memiliki kebiasaan aneh menggerogoti serpihan batu nisan

- **Kejadian:** Nisan utuh dipegang dua tangan dan digerogoti cepat seperti tupai makan jagung, remah beterbangan. Berhenti, melirik, lanjut lagi.
- **Info baru:** Cara makannya seperti tupai ★
- **Aset & kontrol:** `gigit_nisan`; `NISAN gigit` 2→3
- **Kamera:** CU, profil kiri, setinggi mulut, 85mm, gerak statis. mulut + nisan di (0.60; 0.64), thirds; look room kiri.
- **Kedalaman:** depan: daun gelap. Ruang kosong: kiri: arah nisan.
- **Cahaya:** rim bulan, key hangat. **SFX (CapCut):** gerogotan cepat (26,5). **Transisi:** potong di gerakan.
- **QC Komposisi:** tangan tidak menutup mata.

### S09 · 28,36–32,16 dtk · frame 1703–1930 · Kuburan
> bekas dari kuburan belakang rumah setiap mau tidur.

- **Kejadian:** Kamera mundur: Jule pulang sambil terus menggigit nisan di tangannya. Nisan yang dilewati semuanya sudah ada bekas gigitannya.
- **Info baru:** Ternyata sudah satu baris habis ★
- **Aset & kontrol:** `PROP_NisanCamilan` ×3 `gigit` 1, 2, 3
- **Kamera:** MLS, belakang Jule, setinggi pinggul, 28mm, gerak dolly-back. punggung Jule di (0.36; 0.62), thirds; leading line jalan ke rumah.
- **Kedalaman:** depan: nisan-nisan bekas gigitan. Ruang kosong: kanan atas: jendela rumah.
- **Cahaya:** bulan, jendela kuning. **SFX (CapCut):** langkah di tanah. **Transisi:** keluar frame kanan.
- **QC Komposisi:** nisan depan tetap di atas pita subtitle.

### S10 · 32,16–37,22 dtk · frame 1931–2233 · Kamar
> Awalnya nggak aya masalah. Jule cuma merasa beuteungnyah sedikit saeutik dingin

- **Kejadian:** Jule menepuk perut kenyang. Di "dingin" (36,7) perutnya membeku, es muncul, giginya gemeletuk.
- **Info baru:** Perut jadi kulkas ★
- **Aset & kontrol:** `dingin` 0→1 mulai 35,2
- **Kamera:** MS, 3/4 kiri, setinggi perut, 50mm, gerak dolly-in. mata Jule di (0.62; 0.64), thirds; perut di titik bawah.
- **Kedalaman:** depan: gelas di meja kecil. Ruang kosong: kiri: uap dingin.
- **Cahaya:** hangat, lalu biru di perut. **SFX (CapCut):** es retak (36,7). **Transisi:** match posisi berdiri.
- **QC Komposisi:** es tetap di atas y .34.

### S11 · 37,22–40,12 dtk · frame 2234–2407 · Kamar
> dan babangusnyah sering bau tanah basah.

- **Kejadian:** Jule mengendus bajunya sendiri. Kepulan bau cokelat keluar dari hidung. Ia mengangguk: enak.
- **Info baru:** Bau tanah basah, dan ia suka ★
- **Aset & kontrol:** `bau` 0→1; `bau_fase` naik terus
- **Kamera:** CU, dari bawah 15°, 65mm, gerak statis. hidung Jule di (0.36; 0.66), thirds.
- **Kedalaman:** depan: kepulan bau. Ruang kosong: kanan: bau mengepul.
- **Cahaya:** hangat. **SFX (CapCut):** endusan 2 kali, hujan jauh. **Transisi:** potong.
- **QC Komposisi:** kepulan tidak menutup mata.

### S12 · 40,12–46,12 dtk · frame 2408–2767 · Kamar
> Tapi, lama-kelilaan, kulit Jule berubah jadi pucat dan keras siga marmer.

- **Kejadian:** Urat marmer merambat dari leher ke wajah. Di "keras" (44,5) jarinya mengetuk pipi: bunyi batu. Ia menahan pose patung.
- **Info baru:** Kulitnya berubah jadi marmer ★
- **Aset & kontrol:** `marmer` 0→1 (42,4–45,0); `marmer_baju` 0→.5
- **Kamera:** MCU, depan, setinggi mata, 50mm, gerak arc. wajah Jule di (0.50; 0.66), center_symmetry: jadi patung pajangan.
- **Kedalaman:** depan: tidak ada. Ruang kosong: latar gelap merata.
- **Cahaya:** key beralih netral, rim putih. **SFX (CapCut):** retakan halus; tok tok (44,5). **Transisi:** potong ke gelap.
- **QC Komposisi:** arc ≤25°, wajah tetap di tengah.

### S13 · 46,12–50,10 dtk · frame 2768–3006 · Kamar
> Suatu malam, Jule terbangun dalam kondisi kaku nteu bisa gerak.

- **Kejadian:** Jule telentang lurus, mata mendadak terbuka (47,5). Hanya bola mata yang bergerak panik. Nyamuk hinggap di pipinya, menyuntik, sengatnya bengkok, lalu pergi kecewa (48,7).
- **Info baru:** Saking kerasnya, nyamuk gagal menggigit ★
- **Aset & kontrol:** telentang (-90°); `marmer` 1; `kaku`; ekspresi `kaget`
- **Kamera:** MS, tegak lurus dari atas, 35mm, gerak statis. mata Jule di (0.50; 0.68), center_symmetry: seperti nisan rebah.
- **Kedalaman:** depan: tepi selimut. Ruang kosong: kasur gelap kiri-kanan.
- **Cahaya:** biru malam dari jendela. **SFX (CapCut):** detak jam, dengung nyamuk, ting kecil (48,7). **Transisi:** potong.
- **QC Komposisi:** kepala di atas frame, kamera di-roll.

### S14 · 50,10–54,88 dtk · frame 3007–3293 · Kamar
> Waktu keluarga mencoba menghudangkinnyah, mereka kaget bukan main.

- **Kejadian:** Ibu dan bapak membungkuk ke arah lensa, bapak mengetuk kening Jule pakai sendok: ting, seperti mengetes piring (51,7). Di "kaget" (52,8) keduanya mundur bersamaan.
- **Info baru:** Dibangunkan pakai sendok, bunyinya batu ★
- **Aset & kontrol:** `CHR_ibu`, `CHR_bapak`; ekspresi kaget di 52,84
- **Kamera:** MCU, POV Jule, menengadah, 24mm, gerak handheld. wajah ibu di (0.35; 0.67), thirds: ibu kiri, bapak kanan.
- **Kedalaman:** depan: tepi selimut. Ruang kosong: tengah: langit-langit gelap.
- **Cahaya:** lampu kamar menyala di atas. **SFX (CapCut):** ting sendok ke batu (51,7); tarikan napas (52,8). **Transisi:** eyeline match ke kening.
- **QC Komposisi:** wajah bapak x ≤ .80.

### S15 · 54,88–60,16 dtk · frame 3294–3610 · Kamar
> Di kening Jule, tiba-tiba muncul ukiran nama lengkap dan tanggal kematiannya sendiri,

- **Kejadian:** Poni tersibak sendiri, lempeng batu terdorong keluar dari kening, huruf "JULE" terpahat. Mata Jule melirik ke atas mencoba membaca.
- **Info baru:** Keningnya jadi nisan ★
- **Aset & kontrol:** `ukiran` 0→1 mulai 56,2, penuh di 58,3
- **Kamera:** CU, dari atas 60°, sisi kanan, 65mm, gerak dolly-in. kening Jule di (0.40; 0.68), thirds.
- **Kedalaman:** depan: bahu ibu, blur kanan. Ruang kosong: kanan: bahu ibu.
- **Cahaya:** lampu kamar dari kiri atas. **SFX (CapCut):** pahat batu tiap huruf (56,5–58,3). **Transisi:** potong lebih dekat.
- **QC Komposisi:** teks tegak di layar; tanpa nama belakang dan tanpa tanggal.

### S16 · 60,16–63,88 dtk · frame 3611–3833 · Kamar
> lengkap dengan tulisan "Wilujeung Enjing Kamari".

- **Kejadian:** Cahaya menyapu huruf "WILUJEUNG ENJING KAMARI" mengikuti ucapan. Debu ditiup dari luar frame.
- **Info baru:** Ucapan selamat pagi yang sudah kemarin ★
- **Aset & kontrol:** `ukiran` 1; lampu sapu 61,3–63,3
- **Kamera:** ECU, sejajar lempeng, tegak lurus, 100mm, gerak truck. teks kening di (0.47; 0.66), center_symmetry: teks harus terbaca penuh.
- **Kedalaman:** depan: debu batu melayang. Ruang kosong: bawah: mata Jule melirik.
- **Cahaya:** lampu menyapu dari samping. **SFX (CapCut):** tiupan debu (63,3). **Transisi:** smash cut.
- **QC Komposisi:** seluruh teks di x .08–.86, y .52–.82.

### S17 · 63,88–67,24 dtk · frame 3834–4034 · Rumah sakit
> Keluarga langsung panik dan membawa Jule ke rumah sakit.

- **Kejadian:** Ibu dan bapak berlari menggotong Jule yang lurus seperti papan tripleks, kepala di depan.
- **Info baru:** Jule digotong seperti papan ★
- **Aset & kontrol:** Jule `kaku` rebah melintang; `CHR_ibu`, `CHR_bapak`
- **Kamera:** FS, samping, setinggi lutut, 28mm, gerak truck. Jule digotong di (0.40; 0.62), thirds; lead room kanan.
- **Kedalaman:** depan: tiang infus lewat. Ruang kosong: kanan: ranjang.
- **Cahaya:** lampu RS putih kehijauan. **SFX (CapCut):** lari, roda ranjang. **Transisi:** gerak kiri ke kanan.
- **QC Komposisi:** kaki tidak terpotong di pergelangan.

### S18 · 67,24–71,86 dtk · frame 4035–4312 · Rumah sakit
> Tapi, dokter menolak memeriksa karena menurut alat pendeteksi medis,

- **Kejadian:** Dokter mengangkat dua telapak tangan dan menggeleng, lalu menunjuk alat dengan kepala.
- **Info baru:** Dokter menolak pasiennya
- **Aset & kontrol:** `CHR_dokter` `tolak`; `pindai` 1
- **Kamera:** MCU, dari bawah 12°, 3/4, 50mm, gerak statis. mata dokter di (0.64; 0.67), thirds; look room kiri ke Jule.
- **Kedalaman:** depan: kaki marmer Jule, blur kiri. Ruang kosong: kiri: ranjang.
- **Cahaya:** putih, kedip cincin. **SFX (CapCut):** dengung pemindai. **Transisi:** eyeline match ke monitor.
- **QC Komposisi:** stetoskop tidak masuk pita subtitle.

### S19 · 71,86–74,50 dtk · frame 4313–4470 · Rumah sakit
> tubuh Jule sudah terbaca sebagai kipas angin

- **Kejadian:** Layar "MEMINDAI..." berubah jadi "KIPAS ANGIN" tepat di kata "kipas" (73,6). Alarm menyala.
- **Info baru:** Diagnosis: kipas angin ★
- **Aset & kontrol:** `hasil` 0→1 di 73,58 (CONSTANT); `alarm` 1
- **Kamera:** ECU, sejajar layar, sedikit miring 8°, 85mm, gerak crash-zoom. layar monitor di (0.47; 0.64), center_symmetry: layar harus terbaca.
- **Kedalaman:** depan: bingkai cincin pemindai. Ruang kosong: tepi gelap.
- **Cahaya:** cahaya layar, merah alarm. **SFX (CapCut):** bip, lalu tet-tot (73,6). **Transisi:** potong di zoom.
- **QC Komposisi:** layar penuh x .06–.86, di atas y .34.

### S20 · 74,50–76,32 dtk · frame 4471–4579 · Rumah sakit
> yang suka scroll Tiktok.

- **Kejadian:** Si Kipas ternyata duduk di samping ranjang, scroll HP sambil menggeleng. Bola mata Jule ikut naik-turun seirama.
- **Info baru:** Kipas aslinya hadir sebagai saudara ★
- **Aset & kontrol:** `CHR_Kipas` `scroll`, `swipe`, `layar_nyala`; Jule `kaku`
- **Kamera:** MLS, 3/4 kanan, setinggi ranjang, 35mm, gerak statis. kipas di (0.35; 0.64), thirds: kipas kiri, Jule kanan.
- **Kedalaman:** depan: tepi ranjang. Ruang kosong: antara keduanya.
- **Cahaya:** cahaya HP di kipas. **SFX (CapCut):** swipe 3 kali. **Transisi:** potong.
- **QC Komposisi:** HP di titik atas, bukan pita subtitle.

### S21 · 76,32–79,12 dtk · frame 4580–4747 · Kelurahan
> Bahkan, waktu keluarga mau melapor ke kelurahan,

- **Kejadian:** Jule disandarkan ke loket seperti triplek. Petugas mengecap berkas, melirik, berhenti mengecap.
- **Info baru:** Melaporkan Jule ke kelurahan
- **Aset & kontrol:** `CHR_petugas`; Jule `kaku`; `KEL kipas` putar
- **Kamera:** MS, lewat bahu ibu, 35mm, gerak dolly-in. petugas di (0.62; 0.67), thirds; bingkai loket.
- **Kedalaman:** depan: bahu ibu, blur kiri. Ruang kosong: kiri: Jule bersandar di loket.
- **Cahaya:** neon hangat. **SFX (CapCut):** bel loket (78,4), cap. **Transisi:** potong.
- **QC Komposisi:** papan nama di atas, tidak terpotong.

### S22 · 79,12–83,08 dtk · frame 4748–4985 · Kelurahan
> status KTP Jule otomatis berubah jadi nasi kuning,

- **Kejadian:** KTP di meja: status "MANUSIA". Di "berubah" (81,5) KTP-nya melayang, berputar, mengecil, lalu menjelma jadi nasi kuning berwajah yang mendarat di "nasi" (82,1). Tidak ada KTP kuning.
- **Info baru:** Status resmi: nasi kuning ★
- **Aset & kontrol:** `KTP_Pivot` putar & skala 1→0; `PROP_NasiKuning` skala 0→1, mendarat di 82,08
- **Kamera:** CU, dari atas 65°, 65mm, gerak statis. KTP di (0.44; 0.64), KTP lalu nasi kuning di titik yang sama.
- **Kedalaman:** depan: tangan petugas. Ruang kosong: meja loket.
- **Cahaya:** hangat ke meja. **SFX (CapCut):** kibasan kartu (81,5), piring mendarat (82,1). **Transisi:** potong.
- **QC Komposisi:** KTP besar, STATUS terbaca, x ≤ .86.

### S23 · 83,08–88,12 dtk · frame 4986–5287 · Kelurahan
> padahal matanya masih berupa sein motor dan terus meneteskan air terjun.

- **Kejadian:** Mata Jule berkedip oranye kiri-kanan seperti Vario mau belok. Di "air terjun" (87,0) air tumpah deras dan membanjiri loket.
- **Info baru:** Mata sein plus air terjun ★
- **Aset & kontrol:** `sein_L/R` bergantian 0,35 dtk; `air_terjun` 0→1 di 86,4; `aliran` naik
- **Kamera:** MCU, depan, setinggi mata, 35mm, gerak pull-back. mata Jule di (0.50; 0.67), center_symmetry: deadpan.
- **Kedalaman:** depan: tidak ada. Ruang kosong: bawah: air mengalir.
- **Cahaya:** neon, pantulan oranye. **SFX (CapCut):** tek-tok sein; air terjun (86,4). **Transisi:** air menutup lensa jadi transisi.
- **QC Komposisi:** Jule berdiri, genangan di lantai.

### S24 · 88,12–91,34 dtk · frame 5288–5480 · Kuburan
> Sampai sekarang, Jule terpaksa diletakkan di aquarium

- **Kejadian:** Dari balik air: Jule turun pelan ke aquarium, rambut melayang, pasrah. Kaki mendarat di kerikil.
- **Info baru:** Rumah barunya aquarium ★
- **Aset & kontrol:** `PROP_Akuarium` `air` 1, `gelembung_fase` naik; Jule `melayang`; root z +.5→.56
- **Kamera:** FS, dari bawah 10°, 3/4, 35mm, gerak pedestal-up. wajah Jule di (0.40; 0.64), thirds.
- **Kedalaman:** depan: gelembung depan. Ruang kosong: kanan: cahaya air.
- **Cahaya:** lampu aquarium, senja biru di antara nisan. **SFX (CapCut):** cemplung (89,3), gelembung. **Transisi:** dari air terjun S23.
- **QC Komposisi:** kaki tidak menembus kerikil.

### S25 · 91,34–95,76 dtk · frame 5481–5746 · Kuburan
> karena sudah nggak dianggap manusia lagi, tapi Lumut Julid.

- **Kejadian:** Lumut tumbuh di kepala dan bahu. Jule memutar bola mata (julid). Di "Lumut Julid" (94,2) kamera turun ke papan namanya.
- **Info baru:** Status barunya: Lumut Julid ★
- **Aset & kontrol:** Jule `lumut` 0→1 (92,0–94,2), `marmer` .6, `ukiran` 0; ekspresi `jule_pout`
- **Kamera:** MCU, 3/4 kiri, setinggi mata, 50mm, gerak tilt-down. mata Jule di (0.62; 0.66), thirds; berakhir di papan nama.
- **Kedalaman:** depan: lumut di kaca. Ruang kosong: kiri: tanaman air.
- **Cahaya:** hijau kebiruan. **SFX (CapCut):** decit lumut, gelembung. **Transisi:** potong ke malam.
- **QC Komposisi:** awal: mata di sepertiga atas; akhir: papan di y .60, tidak di pita subtitle.

### S26 · 95,76–98,04 dtk · frame 5747–5882 · Kuburan
> Setiap malam, warga sekitar sering

- **Kejadian:** Pak Wowo meronda dengan senter, mendadak berhenti. Telinganya mendekat ke arah suara.
- **Info baru:** Ada warga yang mendengar
- **Aset & kontrol:** `CHR_PakWowo`; senter `visible_shadow=False`
- **Kamera:** MCU, depan, setinggi mata, 50mm, gerak statis. mata Pak Wowo di (0.35; 0.67), thirds; ruang kosong di belakangnya.
- **Kedalaman:** depan: ranting gelap. Ruang kosong: kanan: cahaya air samar.
- **Cahaya:** bulan, senter hangat. **SFX (CapCut):** jangkrik berhenti (97,6). **Transisi:** eyeline match.
- **QC Komposisi:** wajah diberi key tambahan.

### S27 · 98,04–101,58 dtk · frame 5883–6095 · Kuburan
> mendengar suara orang mengunyah pelan di dalam peristirahatannya.

- **Kejadian:** Aquarium berpendar sendirian di antara nisan. Di dalamnya Jule mengunyah nisan pelan, pelan sekali, sambil menatap balik.
- **Info baru:** Kebiasaannya tidak berubah ★ (setup terbayar)
- **Aset & kontrol:** aquarium di (-.5,.5,0); Jule `gigit_nisan`; `NISAN gigit` 2→3
- **Kamera:** WS, lewat bahu Pak Wowo, 35mm, gerak dolly-in. aquarium di (0.62; 0.62), thirds.
- **Kedalaman:** depan: bahu Pak Wowo, blur kiri. Ruang kosong: kiri: nisan gelap.
- **Cahaya:** hanya aquarium dan bulan. **SFX (CapCut):** kunyahan batu teredam air (98,9). **Transisi:** potong.
- **QC Komposisi:** aquarium ≥1/3 tinggi frame.

### S28 · 101,58–104,54 dtk · frame 6096–6272 · Kuburan
> Jule masih terlihat normal, sadar sepenuhnya,

- **Kejadian:** Jule berlumut dan setengah marmer tersenyum ramah, melambai kecil. "Normal" yang jelas tidak normal.
- **Info baru:** Narator bilang normal, gambarnya tidak ★
- **Aset & kontrol:** `melayang`; `lumut` 1; ekspresi `ketawa`; `ompong` 1
- **Kamera:** CU, depan, menempel kaca, 65mm, gerak statis. mata Jule di (0.50; 0.67), center_symmetry: deadpan ke lensa.
- **Kedalaman:** depan: pantulan kaca. Ruang kosong: sekeliling: air.
- **Cahaya:** lampu aquarium. **SFX (CapCut):** ketukan kaca (103,6). **Transisi:** potong.
- **QC Komposisi:** lumut tidak menutup mata.

### S29 · 104,54–107,58 dtk · frame 6273–6455 · Kuburan
> tapi nggak aya satu pun yang mau membantunya

- **Kejadian:** Dari sudut pandang Jule: ibu, bapak, Pak Wowo menatap ke dalam, mengangguk hormat, lalu mundur dan duduk di antara nisan.
- **Info baru:** Mereka melihat, tetapi tidak menolong
- **Aset & kontrol:** tiga tokoh; `gelembung_fase`
- **Kamera:** MS, dari dalam aquarium ke luar, 24mm, gerak statis. wajah ibu di (0.64; 0.66), thirds; bingkai kaca.
- **Kedalaman:** depan: rambut Jule dan gelembung. Ruang kosong: kiri: nisan dan malam.
- **Cahaya:** biru dari dalam. **SFX (CapCut):** suara luar teredam. **Transisi:** potong balik arah.
- **QC Komposisi:** tiga wajah di atas y .55, x ≤ .84.

### S30 · 107,58–111,88 dtk · frame 6456–6713 · Kuburan
> karena semua orang mengira itu cuma pak presiden yang sedang berpidato.

- **Kejadian:** Terbuka lebar: mimbar "PIDATO" di depan aquarium. Jule minta tolong dengan tangan terangkat, terlihat persis orang berpidato. Penonton bertepuk tangan (110,8).
- **Info baru:** Minta tolong dikira pidato ★
- **Aset & kontrol:** `PROP_MimbarPidato` `lampu_mic`; Jule `pidato`; tiga tokoh duduk
- **Kamera:** WS, dari belakang penonton, simetris, 28mm, gerak dolly-back. Jule di balik mimbar di (0.50; 0.63), center_symmetry: panggung pidato.
- **Kedalaman:** depan: tiga kepala penonton. Ruang kosong: kiri-kanan gelap.
- **Cahaya:** sorot panggung hangat. **SFX (CapCut):** feedback mikrofon, tepuk tangan (110,8). **Transisi:** potong.
- **QC Komposisi:** tanpa wajah tokoh nyata; papan di atas y .34.

### S31 · 111,88–116,80 dtk · frame 6714–7008 · Kuburan
> Pelajaran dari kisah ini adalah, janganlah kamu berenang di dalam aquarium.

- **Kejadian:** Jule berenang gaya dada di aquarium selebar 1,6 meter: satu kayuhan, kepala membentur kaca (115,8). Ulangi arah balik.
- **Info baru:** Moralnya salah sasaran ★
- **Aset & kontrol:** Jule rebah, tangan di-key; `gelembung_fase`; `ayun`
- **Kamera:** MLS, samping aquarium, setinggi air, 35mm, gerak truck. wajah Jule di (0.40; 0.65), thirds; lead room kanan.
- **Kedalaman:** depan: tepi rangka aquarium. Ruang kosong: kanan: arah renang.
- **Cahaya:** lampu aquarium. **SFX (CapCut):** dug di kaca (115,8). **Transisi:** potong di benturan.
- **QC Komposisi:** pantulan kaca tidak menutup wajah.

### S32 · 116,80–118,76 dtk · frame 7009–7126 · Kuburan
> Bisa saja keisukan harinyah kamu

- **Kejadian:** Pagi: cahaya kuning menyapu wajah tidur Jule. Matanya terbuka, melirik ke bawah, membesar.
- **Info baru:** Ada yang berubah di bawah
- **Aset & kontrol:** `marmer` .6; ekspresi `kaget` di 118,3; `dugong` di luar frame
- **Kamera:** ECU, setinggi mata, sangat dekat, 85mm, gerak statis. mata Jule di (0.36; 0.66), thirds.
- **Kedalaman:** depan: gelembung. Ruang kosong: kanan: cahaya pagi masuk.
- **Cahaya:** sapuan pagi biru ke kuning. **SFX (CapCut):** burung pagi, ayam. **Transisi:** reveal.
- **QC Komposisi:** mata saja, moncong belum terlihat.

### S33 · 118,76–121,23 dtk · frame 7127–7274 · Kuburan
> berubah menjadi duyung dugong.

- **Kejadian:** Jule berekor dan bermoncong dugong, sirip mengibas sekali (120,0). Setengah detik terakhir ia menggigit nisan, sama seperti frame pertama.
- **Info baru:** Duyung dugong, masih nyemil nisan ★ (loop)
- **Aset & kontrol:** `dugong` 1, `moncong` 1, `kibas` -1..1; `NISAN gigit` 0→1 di 120,7
- **Kamera:** FS, dari bawah 8°, depan, 35mm, gerak crash-zoom. wajah dugong di (0.50; 0.66), center_symmetry: deadpan penutup.
- **Kedalaman:** depan: tanaman air. Ruang kosong: kiri-kanan: air.
- **Cahaya:** pagi hangat. **SFX (CapCut):** kibasan air; gigitan (120,7). **Transisi:** loop ke S01.
- **QC Komposisi:** ekor utuh di atas y .22, wajah di atas.
