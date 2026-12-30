# Storyboard: Jangan Pernah Nyemilin Bel Sekolah

Jalur B2 Hiburan-absurd · 9:16 · 1080×1920 · 60 fps · Eevee · clay/stylized · 28 Des 2026.

- **Waktu terkunci ke `vo.mp3`** (4337 frame, 72,28 dtk, Whisper small).
- **Bel dan kepsek mini sudah dibangun**, aset lain dan scene belum. Daftarnya di `docs/ASET_3D.md`.
- **File ini dihasilkan** oleh `scripts/buat_storyboard.py` bersama `shot_plan.json`. Ubah di skrip, bukan di sini.
- 27 shot, 72.3 dtk, rata-rata 2.7 dtk per shot; dekat 56%, sedang 33%, lebar 11%; lensa [24, 28, 35, 50, 65, 85]; jeda terpanjang antar awal shot ber-★ 6.1 dtk (mulai dtk 4.5).
- ★ = keanehan baru / baris yang diharapkan memancing like.
- Tanpa teks hook dan ajakan. Subtitle Indonesia, SFX, dan musik ditambahkan di Editor Video.
- Posisi kamera ditulis sebagai (x; y) layar, y dari bawah. Arahkan dengan `compose_camera.aim_at_screen()`.

## Premis dan rantai
**Premis dalam satu kalimat:** tiga anak ngemil bel sekolah, terus di kepala mereka tumbuh kepala sekolah yang jadi belnya.

Pengen cepat pulang → makan bel, sisa satu baut → tumbuh kepala sekolah mini → Jule ngomong = masuk, Asep ketawa = istirahat, Abel kentut = pulang → **masalah:** Abel belum sarapan power bank, belnya macet, perutnya membesar → sekelas rebutan oksigen → Asep iba, menyuapi baut sisa → Jule mengomel → tiga bel bareng, satu sekolah kacau → mau dikeluarkan, ternyata juara adu ayam → kepala sekolah menyerah → pelajaran ngaco → siluman mie ayam membawa bel baru (loop).

## Kontinuitas
| Shot | Kepsek mini di kepala | Baut | Lain |
|---|---|---|---|
| S01–S04 | belum ada | di bel, lalu kantong Asep | bel di dinding tinggal dudukannya |
| S05–S26 | ada di ketiganya, masing-masing memegang bel mini | di kantong Asep sampai S14 | |
| S10–S17 | bel mini Abel membatu | S15: disuapkan ke Abel | perut Abel membesar S11–S17, kempis di S18 |
| S20–S23 | ada | habis | bulu ayam (S21) → ayam (S22, S23) |
| S27 | disembunyikan di potongan loop | | posisi akhir sama dengan S01 |

Jule memakai versi **kerudung** (`JULEK`). Abel selalu memegang gehu di tangan kanan, dan gehunya tidak pernah dimakan.

## Ringkasan shot

| Shot | Dtk (VO) | Frame | Lama | Set | Ukuran | VO |
|---|---|---|---|---|---|---|
| S01 | 0,00–2,34 | 1–140 | 2,34 | Kelas | CU 50mm | Jangan pernah you ngalebok bel cekoyah, |
| S02 | 2,34–4,55 | 141–273 | 2,21 | Kelas | MS 35mm | meskipun pengen cepet-cepet uwih. |
| S03 | 4,55–8,48 | 274–509 | 3,93 | Kelas | MLS 35mm | Jule, Asep Stum, cama Abel Gehu ngabisin bel cekoyah |
| S04 | 8,48–10,65 | 510–639 | 2,17 | Kelas | ECU 85mm | hingga tersisa bautnyah hungkul. |
| S05 | 10,65–14,40 | 640–864 | 3,75 | Gerbang sekolah | MS 50mm | Keisukannyah, di kepala mereka tumbuh kepala sekolah. |
| S06 | 14,40–18,15 | 865–1089 | 3,75 | Kelas | MS 50mm | Selain itu tiap Jule ngabangus, bunyinyah bel masuk. |
| S07 | 18,15–21,25 | 1090–1275 | 3,10 | Kelas | CU 65mm | Tiap Asep Stum keketawaan, bel istirahat. |
| S08 | 21,25–25,05 | 1276–1503 | 3,80 | Koridor | FS 28mm | Tapi tiap Abel Gehu hitut, bunyinyah bel pulang. |
| S09 | 25,05–28,65 | 1504–1719 | 3,60 | Kelas | MCU 50mm | Masalahnyah, Abel Gehu belum acan sarapan power bank, |
| S10 | 28,65–30,42 | 1720–1825 | 1,77 | Kelas | ECU 85mm | bekoknyah jadi ngabageul. |
| S11 | 30,42–32,25 | 1826–1935 | 1,83 | Kelas | CU 65mm | Beuteungnyah makin membesar, |
| S12 | 32,25–33,72 | 1936–2023 | 1,47 | Kelas | WS 24mm | sekelas berebut oxygen |
| S13 | 33,72–35,65 | 2024–2139 | 1,93 | Kelas | MS 35mm | untuk menghirup bekok Abel Gehu. |
| S14 | 35,65–37,95 | 2140–2277 | 2,30 | Kelas | ECU 24mm | INNAMAA SYUDUDUU!! |
| S15 | 37,95–40,60 | 2278–2436 | 2,65 | Kelas | MS 50mm | Asep Stum pun iba melihat babatemennyah. |
| S16 | 40,60–41,97 | 2437–2518 | 1,37 | Kelas | CU 65mm | Jule ngebangus, |
| S17 | 41,97–44,15 | 2519–2649 | 2,18 | Kelas | MLS 35mm | Heh, Ari maraneh naon-naonan. |
| S18 | 44,15–45,78 | 2650–2747 | 1,63 | Kelas | MCU 35mm | Tiga bel bunyi bareng. |
| S19 | 45,78–48,90 | 2748–2934 | 3,12 | Koridor | WS 24mm | Satu sekolah masuk, jajan, cama uwih. |
| S20 | 48,90–51,95 | 2935–3117 | 3,05 | Ruang kepala sekolah | MCU 50mm | Kepala cekoyah mau ngeluarin ketilu anak bantangor itu, |
| S21 | 51,95–53,50 | 3118–3210 | 1,55 | Ruang kepala sekolah | CU 65mm | tapi di data sekolah, |
| S22 | 53,50–56,92 | 3211–3415 | 3,42 | Halaman sekolah | MS 35mm | mereka anak yang paling berprestasi dalam hal ngadu hayam, |
| S23 | 56,92–60,45 | 3416–3627 | 3,53 | Ruang kepala sekolah | MCU 50mm | jadinyah kepala cekoyah cucah buat mengkeluarin mereka. |
| S24 | 60,45–63,95 | 3628–3837 | 3,50 | Kelas | CU 65mm | Al-mimhaatu laa tuhibbu yaumal-itsnain! |
| S25 | 63,95–66,05 | 3838–3963 | 2,10 | Kelas | MCU 35mm | Pelajaran yang bisa kita petik hari ini, |
| S26 | 66,05–68,86 | 3964–4132 | 2,81 | Kelas | MLS 35mm | janganlah kamu scroll tiktok menggunakan bo'ol |
| S27 | 68,86–72,28 | 4133–4337 | 3,42 | Kelas | CU 50mm | karena bisa jadi disitu ada siluman mie ayam. |

## Detail per shot

### S01 · 0,00–2,34 dtk · frame 1–140 · Kelas
> Jangan pernah you ngalebok bel cekoyah,

- **Konflik frame 1:** tiga anak sudah menggigit bel sekolah, dan yang satu melakukannya sambil menangis.
- **Konflik VO ≤2 dtk:** "Jangan pernah you ngalebok bel…"
- **Kejadian:** Frame 1: Jule dan Asep SUDAH menggigit bel merah dari dua sisi, serpihannya terlempar seperti kerupuk. Abel ikut menggigit dari atas sambil menangis.
- **Info baru:** Tiga anak makan bel sekolah ★
- **Aset & kontrol:** `BEL gigit` 1→2 di "ngalebok"; Abel `mouth_open`, gehu menutup mata
- **Kamera:** CU, setinggi mata, 3/4 kiri, 50mm, gerak dolly-in. bel di antara tiga mulut di (0.50; 0.64), segitiga: Jule kiri, Asep kanan, Abel di atas.
- **Kedalaman:** depan: tepi meja kelas gelap. Ruang kosong: tipis di atas kepala.
- **Cahaya:** siang hangat dari jendela. **SFX:** gigitan kaleng renyah, dengung bel terputus. **Transisi:** potong langsung.
- **QC Komposisi:** tiga pasang mata di atas y .60; bel tidak menutup wajah Jule.

### S02 · 2,34–4,55 dtk · frame 141–273 · Kelas
> meskipun pengen cepet-cepet uwih.

- **Kejadian:** Dari balik jam dinding: jarumnya baru 07.05. Di bawah, trio mengunyah sambil mendongak ke jam.
- **Info baru:** Baru lima menit masuk, sudah mau pulang ★
- **Aset & kontrol:** `PROP_JamDinding` (dua muka) `menit` 425 = 07.05; tiga kepala menoleh ke atas
- **Kamera:** MS, dari atas 50°, 35mm, gerak statis. jam dinding di (0.36; 0.66), diagonal: jam di kiri atas, trio di kanan tengah.
- **Kedalaman:** depan: jam dinding besar. Ruang kosong: lantai kelas.
- **Cahaya:** siang, jam lebih terang. **SFX:** detik jam, kunyahan. **Transisi:** eyeline ke atas.
- **QC Komposisi:** angka jam terbaca, x ≤ .86.

### S03 · 4,55–8,48 dtk · frame 274–509 · Kelas
> Jule, Asep Stum, cama Abel Gehu ngabisin bel cekoyah

- **Kejadian:** Trio duduk berjajar, perut buncit. Di tiap nama, yang disebut bereaksi: Jule menyeka mulut, Asep mengacungkan jempol, Abel cegukan "ting".
- **Info baru:** Satu bel habis bertiga ★
- **Aset & kontrol:** `BEL gigit` 3 (habis); reaksi di awal kata nama
- **Kamera:** MLS, depan, setinggi dada duduk, 35mm, gerak statis. wajah Asep (tengah) di (0.50; 0.66), center_symmetry: deadpan, tiga anak berjajar.
- **Kedalaman:** depan: ujung meja. Ruang kosong: kiri-kanan bangku kosong.
- **Cahaya:** siang. **SFX:** seka, jempol, cegukan ting. **Transisi:** potong.
- **QC Komposisi:** tiga wajah terpisah, x .12–.84.

### S04 · 8,48–10,65 dtk · frame 510–639 · Kelas
> hingga tersisa bautnyah hungkul.

- **Kejadian:** Satu baut berkilat di telapak Asep. Ia melirik kiri-kanan lalu mengantonginya.
- **Info baru:** Baut sisa (setup, dibayar di S15)
- **Aset & kontrol:** `PROP_BautBel`; tangan Asep ke kantong
- **Kamera:** ECU, dari atas 35°, 85mm, gerak dolly-in. baut di telapak Asep di (0.38; 0.62), phi.
- **Kedalaman:** depan: jari Asep. Ruang kosong: kanan: kantong Asep.
- **Cahaya:** kilat logam. **SFX:** ting, gemerincing kantong. **Transisi:** tutup oleh telapak.
- **QC Komposisi:** baut ≥1/6 lebar frame.

### S05 · 10,65–14,40 dtk · frame 640–864 · Gerbang sekolah
> Keisukannyah, di kepala mereka tumbuh kepala sekolah.

- **Kejadian:** Timelapse: trio berdiri diam di gerbang, matahari melintas pelan tiga kali. Di ubun-ubun masing-masing muncul bungkus cangkok (tanah, plastik, tali rafia), lalu kepala sekolahnya sendiri keluar dari situ bertahap: kopiah, kepala dengan mata terpejam, badan, tangan, bel, kaki. Bungkusnya lepas, ia melek, melotot, lalu melipat tangan. Bukan tanaman: tanpa batang, daun, atau akar. Abel pucat.
- **Info baru:** Yang tumbuh kepala sekolah, dicangkok ★
- **Aset & kontrol:** `kepsek_api.cangkok()` ×3 berselang 15 frame, selesai di "kepala sekolah"
- **Kamera:** MS, dari bawah 12°, 50mm, gerak pedestal-up. wajah Jule (tengah) di (0.50; 0.52), center_symmetry: pose foto kelas.
- **Kedalaman:** depan: pagar gerbang blur. Ruang kosong: atas: ruang untuk kepsek mini.
- **Cahaya:** matahari timelapse, berhenti di pagi kuning. **SFX:** plastik kresek, karet melar tersendat, pop kecil ×3, dehem galak ×3. **Transisi:** potong pagi.
- **QC Komposisi:** kepsek mini selesai tumbuh tetap di bawah y .91.

### S06 · 14,40–18,15 dtk · frame 865–1089 · Kelas
> Selain itu tiap Jule ngabangus, bunyinyah bel masuk.

- **Kejadian:** Jule nyerocos gosip. Kepsek mini di kepalanya membunyikan bel tiap mulutnya terbuka, dan sekelas berdiri-duduk-berdiri-duduk.
- **Info baru:** Omongan Jule = bel masuk ★
- **Aset & kontrol:** Jule `whisper`; `bunyi` 1 di "bel"; siswa duduk ×2
- **Kamera:** MS, 3/4 kanan, setinggi mata, 50mm, gerak statis. mata Jule di (0.36; 0.56), thirds; look room kanan.
- **Kedalaman:** depan: bahu teman sebangku. Ruang kosong: kanan: kelas panik.
- **Cahaya:** siang. **SFX:** bel masuk ×2, geser kursi. **Transisi:** potong.
- **QC Komposisi:** kepsek mini tidak keluar frame atas.

### S07 · 18,15–21,25 dtk · frame 1090–1275 · Kelas
> Tiap Asep Stum keketawaan, bel istirahat.

- **Kejadian:** Asep membaca komik, pipi menggembung, lalu meledak tertawa. Kepsek mininya terguncang sambil membunyikan bel; di kiri, sekelas kabur ke pintu membawa uang jajan.
- **Info baru:** Tawa Asep = bel istirahat ★
- **Aset & kontrol:** Asep `laugh`; `bunyi` 1; siswa lari
- **Kamera:** CU, dari bawah 15°, 65mm, gerak crash-zoom. mulut Asep di (0.62; 0.53), thirds; look room kiri.
- **Kedalaman:** depan: buku komik di tangan. Ruang kosong: kiri: pintu kelas.
- **Cahaya:** siang. **SFX:** ting-tung istirahat, lari. **Transisi:** whip ke pintu.
- **QC Komposisi:** kepsek mini utuh di bawah y .91.

### S08 · 21,25–25,05 dtk · frame 1276–1503 · Koridor
> Tapi tiap Abel Gehu hitut, bunyinyah bel pulang.

- **Kejadian:** Abel menegang, matanya melebar, bunyi kecil "prét". Kepsek mininya menutup hidung dengan satu tangan dan membunyikan bel dengan tangan lain. Seluruh siswa terbang keluar bersama tasnya.
- **Info baru:** Kentut Abel = semua pulang ★
- **Aset & kontrol:** Abel `brow_up`; `bunyi` 1 di "bel pulang"; siswa keluar dua arah
- **Kamera:** FS, depan, setinggi pinggang, 28mm, gerak crash-zoom. wajah Abel di (0.50; 0.62), center_symmetry: ledakan dari satu titik.
- **Kedalaman:** depan: tas beterbangan. Ruang kosong: kiri-kanan: siswa kabur.
- **Cahaya:** terang mendadak. **SFX:** prét kecil, bel pulang, sorak. **Transisi:** kosong mendadak.
- **QC Komposisi:** kaki tidak terpotong; kentut lewat bunyi dan debu tipis saja.

### S09 · 25,05–28,65 dtk · frame 1504–1719 · Kelas
> Masalahnyah, Abel Gehu belum acan sarapan power bank,

- **Kejadian:** Abel lemas di meja, di depannya piring berisi kabel charger tanpa power bank. Ikon baterai 1% berkedip di bel mini kepseknya. Gehunya mengusap piring kosong.
- **Info baru:** Sarapannya power bank ★
- **Aset & kontrol:** `PROP_PiringKabel`; `KEPSEKMINI_Abel baterai` 1% di "power bank"
- **Kamera:** MCU, 3/4 kiri, setinggi mata, 50mm, gerak dolly-in. mata Abel di (0.60; 0.56), thirds; look room kiri.
- **Kedalaman:** depan: piring kosong berisi kabel charger. Ruang kosong: kiri: siswa siap menggendong tas.
- **Cahaya:** siang. **SFX:** bunyi baterai habis. **Transisi:** potong.
- **QC Komposisi:** piring di atas y .36; gehu terlihat.

### S10 · 28,65–30,42 dtk · frame 1720–1825 · Kelas
> bekoknyah jadi ngabageul.

- **Kejadian:** Kepsek mini mengayun bel, tapi pemukulnya macet dan bel mengeras jadi batu. Ia mengetuknya dengan kopiah: "tok".
- **Info baru:** Masalah: belnya macet ★
- **Aset & kontrol:** `bunyi` 0; material bel → batu di "ngabageul"
- **Kamera:** ECU, samping, sejajar bel mini, 85mm, gerak statis. bel mini Abel di (0.36; 0.64), thirds; bel mini mengeras.
- **Kedalaman:** depan: rambut ikal Abel. Ruang kosong: kiri: tangan kepsek mini.
- **Cahaya:** siang. **SFX:** tok batu, perut berkeruyuk. **Transisi:** potong.
- **QC Komposisi:** bel ≥1/5 lebar frame.

### S11 · 30,42–32,25 dtk · frame 1826–1935 · Kelas
> Beuteungnyah makin membesar,

- **Kejadian:** Dari samping, perut Abel membulat seperti balon dan mendorong meja sedikit demi sedikit. Bordir toge di kaosnya ikut melar.
- **Info baru:** Perutnya seperti balon ★
- **Aset & kontrol:** `ABEL perut` 0→1; meja geser
- **Kamera:** CU, samping, setinggi perut, 65mm, gerak dolly-back. perut Abel di (0.47; 0.50), thirds; perut membesar ke arah kosong.
- **Kedalaman:** depan: tepi meja. Ruang kosong: kiri: meja yang terdorong.
- **Cahaya:** siang mulai redup. **SFX:** karet melar, meja berdecit. **Transisi:** potong.
- **QC Komposisi:** baju tetap tertutup rapat.

### S12 · 32,25–33,72 dtk · frame 1936–2023 · Kelas
> sekelas berebut oxygen

- **Kejadian:** Sekelas saling tarik satu tabung oksigen besar, seperti rebutan mikrofon karaoke. Abel di tengah makin bulat.
- **Info baru:** Rebutan tabung oksigen ★
- **Aset & kontrol:** `PROP_TabungOksigen goyang` 1, `isi` turun; siswa tarik-menarik
- **Kamera:** WS, depan kelas, setinggi lantai, 24mm, gerak dolly-in. Abel di tengah kelas di (0.50; 0.63), center_symmetry: semua garis ke Abel.
- **Kedalaman:** depan: tabung oksigen di lantai. Ruang kosong: lingkaran kosong di sekitar Abel.
- **Cahaya:** redup, sorot ke Abel. **SFX:** desis, geser kursi. **Transisi:** potong.
- **QC Komposisi:** Abel ≥1/4 tinggi frame.

### S13 · 33,72–35,65 dtk · frame 2024–2139 · Kelas
> untuk menghirup bekok Abel Gehu.

- **Kejadian:** Sekelas berjajar memakai masker selam, mengendus serempak seperti menikmati kopi, lalu mengangguk. Satu siswa mencatat nilai "8,5".
- **Info baru:** Baunya dinilai 8,5 ★
- **Aset & kontrol:** `PROP_MaskerSelam uap`/`kembang`; siswa mengangguk; `PROP_KartuNilai`
- **Kamera:** MS, dari atas 35°, 35mm, gerak dolly-in. siswa bermasker di (0.48; 0.47), leading lines: selang-selang menuju Abel.
- **Kedalaman:** depan: selang oksigen. Ruang kosong: tepi: lantai kelas.
- **Cahaya:** redup. **SFX:** tarikan napas serempak, lalu hening. **Transisi:** potong.
- **QC Komposisi:** tidak ada yang pingsan atau kesakitan.

### S14 · 35,65–37,95 dtk · frame 2140–2277 · Kelas
> INNAMAA SYUDUDUU!!

- **Kejadian:** Kepsek mini di kepala Abel melotot ke lensa, kopiahnya terlempar. Belnya mulai berayun.
- **Info baru:** Beat khas
- **Aset & kontrol:** `KEPSEKMINI mouth_open` 1; kopiah lepas
- **Kamera:** ECU, dari bawah 25°, 24mm, gerak crash-zoom. wajah kepsek mini Abel di (0.50; 0.60), center_symmetry: beat reaksi.
- **Kedalaman:** depan: rambut ikal Abel. Ruang kosong: langit-langit kelas.
- **Cahaya:** sorot dari bawah. **SFX:** teriakan, kopiah. **Transisi:** potong keras.
- **QC Komposisi:** mata dan mulut utuh dalam frame.

### S15 · 37,95–40,60 dtk · frame 2278–2436 · Kelas
> Asep Stum pun iba melihat babatemennyah.

- **Kejadian:** Musik sedih palsu. Asep berkaca-kaca, mengeluarkan baut sisa dari kantong, lalu menyuapkannya ke Abel seperti obat. Abel mengunyah, "ting".
- **Info baru:** Obatnya baut sisa (setup S04 terbayar) ★
- **Aset & kontrol:** Asep `sad`; `PROP_BautBel` ke tangan Abel
- **Kamera:** MS, 3/4 kanan, setinggi mata, 50mm, gerak dolly-in. mata Asep di (0.30; 0.56), thirds; perut Abel mengisi kanan.
- **Kedalaman:** depan: perut Abel. Ruang kosong: kanan: perut Abel.
- **Cahaya:** sorot hangat dramatis. **SFX:** biola sumbang, ting. **Transisi:** potong.
- **QC Komposisi:** perut tidak menutup wajah Asep; baut dikunyah seperti kerupuk.

### S16 · 40,60–41,97 dtk · frame 2437–2518 · Kelas
> Jule ngebangus,

- **Kejadian:** Jule menarik napas panjang, pipinya menggembung. Kepsek mininya buru-buru memakai penutup telinga.
- **Info baru:** Kepseknya sendiri takut Jule ★
- **Aset & kontrol:** Jule `whisper`→`angry`; kepsek mini tutup telinga
- **Kamera:** CU, dari bawah 10°, 65mm, gerak crash-zoom. mulut Jule di (0.40; 0.51), thirds; look room kanan.
- **Kedalaman:** depan: bahu Asep. Ruang kosong: kanan: Asep dan Abel.
- **Cahaya:** siang normal. **SFX:** tarikan napas. **Transisi:** potong di kata "Heh".
- **QC Komposisi:** kepsek mini di bawah y .91.

### S17 · 41,97–44,15 dtk · frame 2519–2649 · Kelas
> Heh, Ari maraneh naon-naonan.

- **Kejadian:** Jule berdiri di kursi menunjuk Asep dan Abel. Rambut mereka tertiup omelannya. Asep mulai cengengesan, Abel tersentak kaget.
- **Info baru:** Omelannya memicu dua bel lain
- **Aset & kontrol:** Jule `angry`; Asep `laugh` di "naon-naonan"; Abel kaget
- **Kamera:** MLS, dari bawah 12°, 35mm, gerak statis. wajah Jule di (0.68; 0.63), thirds; look room kiri ke Asep.
- **Kedalaman:** depan: punggung Asep. Ruang kosong: kiri: Asep dan Abel.
- **Cahaya:** siang. **SFX:** omelan bergema, angin. **Transisi:** potong.
- **QC Komposisi:** telunjuk Jule tidak menutup wajahnya.

### S18 · 44,15–45,78 dtk · frame 2650–2747 · Kelas
> Tiga bel bunyi bareng.

- **Kejadian:** Abel akhirnya kentut. Tiga kepsek mini berjajar membunyikan bel sekuat tenaga sambil saling melotot, berebut paling keras.
- **Info baru:** Masuk, istirahat, dan pulang sekaligus ★
- **Aset & kontrol:** tiga `bunyi` 1 bersamaan; `ABEL perut` 1→0
- **Kamera:** MCU, dari bawah 15°, 35mm, gerak statis. kepsek mini tengah di (0.50; 0.68), center_symmetry: tiga kepsek mini berjajar.
- **Kedalaman:** depan: tiga ubun-ubun di tepi bawah. Ruang kosong: atas: dinding kelas.
- **Cahaya:** siang. **SFX:** tiga bel bertumpuk. **Transisi:** potong.
- **QC Komposisi:** tiga wajah mini di atas y .55.

### S19 · 45,78–48,90 dtk · frame 2748–2934 · Koridor
> Satu sekolah masuk, jajan, cama uwih.

- **Kejadian:** Tiga arus siswa (buku, gorengan, tas) bertabrakan di satu pintu dan macet jadi satu bongkahan. Di ujung koridor, kepala sekolah asli ikut terjepit.
- **Info baru:** Masalah 2: satu sekolah macet di pintu ★
- **Aset & kontrol:** `CHR_students` instans, tiga arus; `CHR_KepsekAsli` terjepit; `PROP_Gorengan sebar`, `PROP_Tas_*`, buku kelas
- **Kamera:** WS, dari atas 30°, 24mm, gerak statis. pintu kelas di (0.48; 0.56), leading lines: tiga arus bertemu di satu pintu.
- **Kedalaman:** depan: kepala siswa blur. Ruang kosong: lantai koridor.
- **Cahaya:** siang. **SFX:** gemuruh lari, bruk, gorengan jatuh. **Transisi:** potong.
- **QC Komposisi:** tumpukan lucu, tidak ada yang terinjak.

### S20 · 48,90–51,95 dtk · frame 2935–3117 · Ruang kepala sekolah
> Kepala cekoyah mau ngeluarin ketilu anak bantangor itu,

- **Kejadian:** Kepala sekolah asli, bajunya kusut dan ada gorengan di bahunya, menunjuk pintu. Tiga kepsek mini di tepi bawah frame ikut menunjuk pintu, setuju.
- **Info baru:** Trio mau dikeluarkan, kepsek mini setuju ★
- **Aset & kontrol:** `CHR_KepsekAsli` tangan menunjuk; tiga `KEPSEKMINI` menunjuk
- **Kamera:** MCU, dari bawah 12°, 50mm, gerak statis. mata kepala sekolah di (0.40; 0.69), thirds; look room kanan.
- **Kedalaman:** depan: tiga kepsek mini berdiri di atas meja. Ruang kosong: kanan: pintu keluar.
- **Cahaya:** siang, tirai. **SFX:** meja digebrak. **Transisi:** eyeline ke pintu.
- **QC Komposisi:** wajah kepsek asli dan mini di luar pita subtitle.

### S21 · 51,95–53,50 dtk · frame 3118–3210 · Ruang kepala sekolah
> tapi di data sekolah,

- **Kejadian:** Map "DATA SISWA BERPRESTASI" dibuka. Halaman matematika kosong, halaman olahraga kosong, lalu selembar bulu ayam melayang keluar.
- **Info baru:** Ada bulu ayam di map
- **Aset & kontrol:** `PROP_MapData` buka; bulu ayam
- **Kamera:** CU, dari atas 65°, 65mm, gerak tilt-down. map data siswa di (0.48; 0.60), satu titik baca.
- **Kedalaman:** depan: jari kepala sekolah. Ruang kosong: meja.
- **Cahaya:** hangat ke meja. **SFX:** kertas, bulu. **Transisi:** match cut ke bulu.
- **QC Komposisi:** judul map di atas y .60, x ≤ .86.

### S22 · 53,50–56,92 dtk · frame 3211–3415 · Halaman sekolah
> mereka anak yang paling berprestasi dalam hal ngadu hayam,

- **Kejadian:** Foto juara yang hidup: trio berkalung medali memegang piala. Di depannya dua ayam jago bertanding panco di meja kecil, satu memakai seragam SMP. Kepala sekolah asli ikut difoto sambil jempol.
- **Info baru:** Prestasinya: adu ayam (panco) ★
- **Aset & kontrol:** `CHR_Ayam_SMP` dan `CHR_Ayam_KAMPUNG` `panco`; `PROP_PialaRaksasa`, `PROP_Medali`; `CHR_KepsekAsli jempol`; kilat kamera di "hayam"
- **Kamera:** MS, depan, setinggi mata, 35mm, gerak dolly-back. wajah Asep (tengah) di (0.45; 0.66), center_symmetry: foto juara.
- **Kedalaman:** depan: piala raksasa. Ruang kosong: lapangan sekolah.
- **Cahaya:** siang cerah, kilat kamera. **SFX:** kokok, sorak, jepret. **Transisi:** kilat putih kecil.
- **QC Komposisi:** ayam hanya panco: tanpa berkelahi, luka, atau uang taruhan.

### S23 · 56,92–60,45 dtk · frame 3416–3627 · Ruang kepala sekolah
> jadinyah kepala cekoyah cucah buat mengkeluarin mereka.

- **Kejadian:** Kepala sekolah menatap map, menatap lemari penuh piala ayam, lalu pelan-pelan merobek surat pengeluaran. Ayam jago di meja menepuk bahunya.
- **Info baru:** Kepala sekolah menyerah pada ayam ★
- **Aset & kontrol:** `CHR_KepsekAsli robek` 0→1; `CHR_Ayam_SMP tepuk`
- **Kamera:** MCU, depan, setinggi mata duduk, 50mm, gerak dolly-in. wajah kepala sekolah di (0.56; 0.57), center_symmetry: deadpan.
- **Kedalaman:** depan: ayam jago di meja. Ruang kosong: kiri-kanan: lemari piala.
- **Cahaya:** siang. **SFX:** kertas robek, kokok pelan. **Transisi:** potong.
- **QC Komposisi:** ayam tidak menutup wajah kepsek.

### S24 · 60,45–63,95 dtk · frame 3628–3837 · Kelas
> Al-mimhaatu laa tuhibbu yaumal-itsnain!

- **Kejadian:** Abel ketiduran di bangku, perutnya sudah kempis, dan mengigau. Penghapus papan tulis di meja pelan-pelan bergeser menjauh, tersinggung.
- **Info baru:** Igauan Arab, penghapus tersinggung ★
- **Aset & kontrol:** Abel `mouth_open` ikut suku kata; `PROP_Penghapus geser` 0→1, `ngambek`
- **Kamera:** CU, profil kiri, setinggi mulut, 65mm, gerak statis. mulut Abel di (0.55; 0.54), thirds; look room kiri.
- **Kedalaman:** depan: penghapus papan tulis. Ruang kosong: kiri: penghapus.
- **Cahaya:** siang. **SFX:** dengkur, penghapus berdecit. **Transisi:** potong.
- **QC Komposisi:** penghapus di atas y .36.

### S25 · 63,95–66,05 dtk · frame 3838–3963 · Kelas
> Pelajaran yang bisa kita petik hari ini,

- **Kejadian:** Kepala sekolah berdiri bijak di depan papan tulis bertuliskan "PELAJARAN HARI INI", mengangkat telunjuk. Trio duduk manis mencatat.
- **Info baru:** Moral serius, sebentar
- **Aset & kontrol:** `CHR_KepsekAsli` `nasihat` 1; `PROP_TulisanPapan`
- **Kamera:** MCU, dari bawah 10°, 3/4, 35mm, gerak dolly-in. wajah kepala sekolah di (0.62; 0.63), thirds; papan tulis di kiri.
- **Kedalaman:** depan: kepala siswa blur. Ruang kosong: kiri: papan tulis.
- **Cahaya:** siang hangat. **SFX:** ketukan spidol, hening kelas. **Transisi:** potong.
- **QC Komposisi:** tulisan papan x .08–.55, di atas y .60.

### S26 · 66,05–68,86 dtk · frame 3964–4132 · Kelas
> janganlah kamu scroll tiktok menggunakan bo'ol

- **Kejadian:** Kepala sekolah membelakangi HP raksasa bertampilan aplikasi video pendek. Pantatnya mengusap layar dari bawah ke atas, dan video berganti tiap usapan, tepat di kata scroll, TikTok, menggunakan, dan pantat. Di usapan terakhir ia melotot.
- **Info baru:** Video digulir pakai pantat ★
- **Aset & kontrol:** `CHR_KepsekAsli duduk` .95→.28; `PROP_HP` diperbesar 12,4×, gambar `video_tiktok.png`, `geser` 0→4; cincin sentuh
- **Kamera:** MLS, samping 3/4, setinggi pinggang, 35mm, gerak dolly-in. wajah kepala sekolah di (0.45; 0.60), thirds; HP raksasa jadi titik kedua.
- **Kedalaman:** depan: lantai kelas. Ruang kosong: kanan: layar HP.
- **Cahaya:** siang, cahaya layar HP. **SFX:** swipe tiap usapan. **Transisi:** arah usapan ke atas.
- **QC Komposisi:** tokoh berpakaian lengkap, komedi gerak, tanpa close-up badan.

### S27 · 68,86–72,28 dtk · frame 4133–4337 · Kelas
> karena bisa jadi disitu ada siluman mie ayam.

- **Kejadian:** HP di meja berubah hijau dan lampu kelas mati berkedip. Hantu siluman mie ayam merangkak keluar dari layar: cakar dulu, rambut mie, lalu wajah mangkok bermata merah menyala dengan mulut menganga. Ia membawa bel sekolah baru. Lampu menyala lagi, hantunya hilang, dan tiga mulut trio menggigit bel itu. Frame terakhir = frame 1.
- **Info baru:** Hantu siluman mie ayam membawa bel baru ★ (loop)
- **Aset & kontrol:** `CHR_HantuMie` skala .5, `menganga`, `nyala`, `goyang`; `HP portal` 1; `BEL gigit` 0→1; tiga `KEPSEKMINI` disembunyikan di potongan loop
- **Kamera:** CU, sama dengan S01, 50mm, gerak dolly-in. siluman mie ayam, lalu bel di (0.50; 0.64), segitiga, sama dengan S01.
- **Kedalaman:** depan: tepi meja kelas gelap. Ruang kosong: tipis di atas kepala.
- **Cahaya:** gelap, hijau HP, lalu siang hangat. **SFX:** dengung lampu, mie basah, napas hantu, gigitan kaleng. **Transisi:** loop ke S01.
- **QC Komposisi:** tanpa jumpscare: hantu naik bertahap; ia sudah keluar frame sebelum frame terakhir; posisi kepala sama dengan S01.
