# Storyboard: Langkahi Dulu

Jalur B2 Hiburan (dark comedy), fiksi · 9:16 · 1080×1920 · 60 fps · Eevee · clay/stylized · 26 Des 2026.

- **Dikunci ke rekaman** `vo.mp3` (73,95 dtk = 4437 frame). Aset dan animasi 43 shot sudah dibuat (`scripts/shots.py` -> `scenes/`); render final belum. Posisi kamera akhir ada di `shots.py` dan bisa berbeda sedikit dari rencana di sini.
- **Joke kamar mayat dibuang** (keputusan pemilik channel, 26 Des 2026).
- **43 shot, 73,95 dtk**, rata-rata 1,72 dtk; dekat 53%, sedang 40%, lebar 7%; lensa [24, 28, 30, 32, 35, 40, 45, 50, 60, 65, 70, 75, 80, 85].
- File ini dihasilkan `scripts/buat_storyboard.py`. Ubah di skrip, bukan di sini. Teks VO dicek otomatis sama dengan ucapan di rekaman. Data frame per shot: `shot_plan.json`.
- Posisi subjek (x; y), y dari bawah. Arahkan dengan `compose_camera.aim_at_screen()`.
- Tanpa teks hook dan ajakan. Tidak ada beat INNAMAA atau kalimat Arab karena tidak ada di naskah final.
- Label kecil "CERITA FIKSI" di awal. Tanpa darah; benturan dan pukulan dipotong ke hitam, hanya suara.
- Serah terima: MP4 per shot dan subtitle; perakitan di CapCut.

## Aturan reveal
Gambar punchline baru muncul tepat di kata bertanda REVEAL. Shot sebelumnya tidak boleh memuat bendanya. Gambar harus bisa dimengerti sendiri dalam sekali lihat.

## Benang visual
- "Kamu" selalu orang yang sama, dengan muka datar yang sama.
- Istri: daster dan jepit rambut sama di adegan 4 dan 6 supaya arwahnya langsung dikenali.
- Mayat di adegan 8 adalah ayah mertua dari adegan 7, jadi pemakamannya menyambung.
- Kanibul sama di adegan 9–11 dan harus langsung kebaca kanibal: topi koki, gigi runcing, celemek bergambar orang + garpu + pisau. Tanpa atribut suku dan tanpa darah.
- S43 mengumpulkan para korban.

## Kebutuhan aset
| Aset | File |
|---|---|
| Kamu, Kamu berjas nikah, Ibu, Ayah, mertua (2), pelayat, Kanibul, Teman, katering, arwah Istri | `assets/CHR_langkahidulu.blend` |
| Istri, Kakek, Pembunuh, rumah malam, hutan | `video/gali-terus/assets` (hanya dibaca, lewat `ld_api.tokoh_gt()` / `muat(GT/...)`) |
| Dokter, ruang RS | `jule-nyemil-batu-nisan`, lewat `rumah_sakit()` |
| Ambang pintu + pelaminan, teras, kamar, makam, dapur kanibul, restoran | `assets/SET_*.blend` |
| Gang malam | `Assets/merinding`, lewat `ld_api.gang()` (ditambah lampu) |
| Motor, katering, peti + sekop + jenazah, kertas + HP, barang kecil | `assets/PROP_*.blend` |

Bangun ulang: `bash scripts/bangun.sh set:teras prop:motor chr:tokoh`. Lembar cek: `bash scripts/cek.sh teras` -> `qa/lembar_aset_*.png`. Pose, reveal, dan pemasangan properti: `scripts/ld_api.py`.

## Subtitle
Bahasa Indonesia penuh. "Kamu bunbun again." ditulis "Kamu bunuh lagi.", "KEPROK ATUH!!!" ditulis "TEPUK TANGAN DONG!!!". File: `postproduction/capcut_handoff/`.

## Ringkasan
| Shot | Detik | Frame | Set | Ukuran | VO |
|---|---|---|---|---|---|
| S01 | 0,00–1,90 | 1–114 | Rumah | MLS 28mm | Ibu ngelarang kamu nikah, |
| S02 | 1,90–3,50 | 115–210 | Rumah | CU 75mm | "Langkahin dulu mayat Ibu!" |
| S03 | 3,50–5,38 | 211–323 | Rumah | MCU 50mm | Ya udah, sekarang kamu tinggal |
| S04 | 5,38–7,40 | 324–444 | Rumah | WS 28mm | melangkah ke jenjang lebih serius. |
| S05 | 7,40–8,78 | 445–527 | Teras | MCU 65mm | Kakek belum mati, |
| S06 | 8,78–11,22 | 528–673 | Teras | CU 70mm | tapi warisannya udah kamu pake DP motor. |
| S07 | 11,22–12,67 | 674–760 | Halaman | MS 35mm | Begitu motornya dateng, |
| S08 | 12,67–14,03 | 761–842 | Teras | MLS 24mm | kakeknya kamu tabrak. |
| S09 | 14,03–16,75 | 843–1005 | Kamar Ayah | MS 40mm | Kata dokter, umur Ayah tinggal seminggu lagi. |
| S10 | 16,75–17,83 | 1006–1070 | Kamar Ayah | CU 65mm | Kamu ngamuk, |
| S11 | 17,83–19,83 | 1071–1190 | Kamar Ayah | MLS 35mm | soalnya katering tahlilannya udah kamu pesen |
| S12 | 19,83–20,68 | 1191–1241 | Kamar Ayah | CU 80mm | buat besok. |
| S13 | 20,68–22,12 | 1242–1327 | Rumah malam | MCU 50mm | Istrimu minta cerai. |
| S14 | 22,12–24,13 | 1328–1448 | Rumah malam | CU 75mm | Kamu malu jadi duda cerai, |
| S15 | 24,13–26,33 | 1449–1580 | Rumah malam | MLS 32mm | jadi kamu pilih duda ditinggal mati. |
| S16 | 26,33–29,38 | 1581–1763 | Koridor RS | MCU 65mm | Dokter bilang, "Maaf, istri Bapak meninggal." |
| S17 | 29,38–30,87 | 1764–1852 | Koridor RS | MS 45mm | Kamu peluk dokternya, |
| S18 | 30,87–33,15 | 1853–1989 | Koridor RS | CU 85mm | "Makasih, Dok. Sisanya saya transfer." |
| S19 | 33,15–35,22 | 1990–2113 | Kamar malam | WS 24mm | Arwah istrimu datang tiap malem, |
| S20 | 35,22–37,00 | 2114–2220 | Kamar malam | CU 35mm | "Kenapa kamu bunuh aku?" |
| S21 | 37,00–38,40 | 2221–2304 | Kamar malam | MLS 40mm | Kamu bunbun again. |
| S22 | 38,40–39,30 | 2305–2358 | Kamar malam | CU 60mm | Berisik. |
| S23 | 39,30–40,67 | 2359–2440 | Makam siang | MLS 32mm | Di pemakaman mertua, |
| S24 | 40,67–42,23 | 2441–2534 | Makam siang | ECU 85mm | kamu nangis paling kenceng. |
| S25 | 42,23–44,12 | 2535–2647 | Makam siang | WS 30mm | Soalnya yang mati baru satu. |
| S26 | 44,12–46,32 | 2648–2779 | Makam malam | MS 35mm | Pas mau dikubur, mayatnya bangun, |
| S27 | 46,32–47,63 | 2780–2858 | Makam malam | CU 70mm | "Saya masih hidup!" |
| S28 | 47,63–49,27 | 2859–2956 | Makam malam | MLS 24mm | Kamu pukul pake sekop. |
| S29 | 49,27–51,60 | 2957–3096 | Makam malam | MCU 50mm | Enak aja, udah capek ngegali. |
| S30 | 51,60–54,77 | 3097–3286 | Dapur kanibul | CU 70mm | Seorang kanibul itu paling susah lupa sama mantan. |
| S31 | 54,77–55,83 | 3287–3350 | Dapur kanibul | MS 40mm | Tiap buka kulkas, |
| S32 | 55,83–56,80 | 3351–3408 | Dapur kanibul | MCU 28mm | ketemu lagi. |
| S33 | 56,80–59,60 | 3409–3576 | Restoran | MLS 35mm | Restoran kanibul ulasannya bintang lima semua. |
| S34 | 59,60–60,62 | 3577–3637 | Restoran | ECU 85mm | Yang ngasih bintang satu |
| S35 | 60,62–61,57 | 3638–3694 | Restoran | CU 50mm | udah dimasak. |
| S36 | 61,57–63,27 | 3695–3796 | Hutan | MLS 28mm | Kamu kabur dari kanibul. |
| S37 | 63,27–65,45 | 3797–3927 | Hutan | MCU 50mm | Dia ngejar sambil marah, "Jangan lari! |
| S38 | 65,45–66,85 | 3928–4011 | Hutan | CU 65mm | Nanti dagingnya alot!" |
| S39 | 66,85–68,23 | 4012–4094 | Gang malam | MCU 35mm | Pembunuh nyuruh milih, |
| S40 | 68,23–70,03 | 4095–4202 | Gang malam | MS 40mm | kamu atau temanmu yang mati. |
| S41 | 70,03–71,38 | 4203–4283 | Gang malam | CU 75mm | Dia belum selesai ngomong, |
| S42 | 71,38–72,92 | 4284–4375 | Gang malam | FS 35mm | temanmu udah kamu dorong. |
| S43 | 72,92–73,95 | 4376–4437 | Gang malam | MLS 28mm | KEPROK ATUH!!! |

## Detail shot

### 1. Langkahi mayat Ibu

**S01** · 0,00–1,90 · Rumah
- **VO:** Ibu ngelarang kamu nikah,
- **Gambar:** Frame 1: Ibu sudah merentangkan tangan menghadang pintu. Kamu pakai jas pengantin, bawa buket.
- **Ditahan / reveal:** Tidak ada petunjuk Ibu akan mati.
- **Kamera:** MLS, low 0,6 m, 28mm, statis. Subjek: mata Ibu (0,64; 0,68). Aturan: sepertiga kanan; Kamu di kiri menghadap Ibu. Foreground: buket di kiri bawah.
- **SFX:** pintu dibanting
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.

**S02** · 1,90–3,50 · Rumah
- **VO:** "Langkahin dulu mayat Ibu!"
- **Gambar:** Ibu menunjuk lantai di depan pintu sambil marah.
- **Ditahan / reveal:** Petunjuk: lantai yang ditunjuk.
- **Kamera:** CU, eye level, 75mm, dolly-in pelan. Subjek: mata Ibu (0,62; 0,67). Aturan: sepertiga kanan, melihat ke kiri. Foreground: bahu Kamu blur.
- **SFX:** gelas bergetar
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.

**S03** · 3,50–5,38 · Rumah
- **VO:** Ya udah, sekarang kamu tinggal
- **Gambar:** Kamu mengangkat bahu, merapikan dasi, lalu melirik ke bawah.
- **Ditahan / reveal:** Lantai di luar frame.
- **Kamera:** MCU, eye level, 50mm, statis. Subjek: mata Kamu (0,36; 0,67). Aturan: sepertiga kiri, melirik ke kanan bawah. Foreground: tidak ada.
- **SFX:** hening
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.

**S04** · 5,38–7,40 · Rumah
- **VO:** melangkah ke jenjang lebih serius.
- **Gambar:** Ibu terbujur tertutup kain batik di ambang pintu. Kamu melangkahinya; pelaminan terang di balik pintu.
- **Ditahan / reveal:** REVEAL "melangkah" di 5,38 dtk (frame lokal 1). Wajah Ibu tertutup kain.
- **Kamera:** WS, low 0,25 m, 28mm, statis. Subjek: sepatu Kamu (0,50; 0,55). Aturan: tengah: deadpan. Foreground: ujung kain batik.
- **SFX:** langkah, musik nikahan sayup
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.

### 2. DP motor

**S05** · 7,40–8,78 · Teras
- **VO:** Kakek belum mati,
- **Gambar:** Kakek sehat, menyeruput teh, tersenyum ke Kamu.
- **Ditahan / reveal:** Kakek kelihatan sangat segar.
- **Kamera:** MCU, eye level duduk, 65mm, statis. Subjek: mata Kakek (0,64; 0,67). Aturan: sepertiga kanan. Foreground: uap teh.
- **SFX:** seruput teh
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.

**S06** · 8,78–11,22 · Teras
- **VO:** tapi warisannya udah kamu pake DP motor.
- **Gambar:** Tangan Kamu menempelkan cap di kertas "DP MOTOR"; kolom sumber dana: "WARISAN KAKEK".
- **Ditahan / reveal:** Motor belum terlihat.
- **Kamera:** CU, high ringan, 70mm, geser pelan ke kolom sumber dana. Subjek: kertas kredit (0,40; 0,64). Aturan: sepertiga kiri. Foreground: jempol bertinta.
- **SFX:** cap: dug
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.

**S07** · 11,22–12,67 · Halaman
- **VO:** Begitu motornya dateng,
- **Gambar:** Kamu menyalakan motor baru berpita merah, senyum lebar.
- **Ditahan / reveal:** Arah motor belum diperlihatkan.
- **Kamera:** MS, low 0,5 m, 35mm, getar mesin. Subjek: lampu motor (0,36; 0,62). Aturan: sepertiga kiri, ruang jalan di kanan. Foreground: setang.
- **SFX:** mesin digas
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.

**S08** · 12,67–14,03 · Teras
- **VO:** kakeknya kamu tabrak.
- **Gambar:** Kakek melambai menyambut. Lampu motor menyapu mukanya, senyumnya hilang, potong ke hitam tepat sebelum kena.
- **Ditahan / reveal:** REVEAL "tabrak" di 13,26 dtk (frame lokal 37); benturan hanya suara.
- **Kamera:** MLS, eye level, POV motor, 24mm, maju cepat 0,5 dtk. Subjek: mata Kakek (0,50; 0,64). Aturan: tengah: menatap lensa. Foreground: setang berpita.
- **SFX:** klakson, BRUK, sendal jatuh
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.

### 3. Katering

**S09** · 14,03–16,75 · Kamar Ayah
- **VO:** Kata dokter, umur Ayah tinggal seminggu lagi.
- **Gambar:** Dokter bicara sambil menunduk. Ayah duduk pasrah di kasur.
- **Ditahan / reveal:** Pintu kamar tertutup.
- **Kamera:** MS, high 2,0 m, 40mm, statis. Subjek: mata Ayah (0,38; 0,66). Aturan: sepertiga kiri; dokter di kanan. Foreground: tiang infus blur.
- **SFX:** jam dinding
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.

**S10** · 16,75–17,83 · Kamar Ayah
- **VO:** Kamu ngamuk,
- **Gambar:** Kamu marah besar sambil menunjuk kalender. Kelihatannya marah karena sedih.
- **Ditahan / reveal:** Petunjuk: tanggal besok dilingkari.
- **Kamera:** CU, low, 65mm, crash zoom pendek. Subjek: mata Kamu (0,62; 0,67). Aturan: sepertiga kanan, melihat ke kiri. Foreground: tidak ada.
- **SFX:** kertas dipukul
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.

**S11** · 17,83–19,83 · Kamar Ayah
- **VO:** soalnya katering tahlilannya udah kamu pesen
- **Gambar:** Pintu terbuka: tukang katering berdiri di balik tumpukan nasi kotak setinggi dada.
- **Ditahan / reveal:** REVEAL "katering" di 18,20 dtk (frame lokal 23).
- **Kamera:** MLS, eye level, 35mm, statis. Subjek: nasi kotak (0,62; 0,60). Aturan: sepertiga kanan, pintu jadi bingkai. Foreground: kaki ranjang.
- **SFX:** pintu terbuka
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.

**S12** · 19,83–20,68 · Kamar Ayah
- **VO:** buat besok.
- **Gambar:** Ayah membaca label kotak "TAHLILAN AYAH, BESOK", lalu menatap Kamu.
- **Ditahan / reveal:** Label terbaca di (0,64; 0,56).
- **Kamera:** CU, eye level duduk, 80mm, statis. Subjek: mata Ayah (0,36; 0,67). Aturan: sepertiga kiri. Foreground: kotak nasi di kanan.
- **SFX:** kresek plastik
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.

### 4. Duda

**S13** · 20,68–22,12 · Rumah malam
- **VO:** Istrimu minta cerai.
- **Gambar:** Istri menyodorkan surat cerai di meja makan.
- **Kamera:** MCU, eye level, 50mm, statis. Subjek: mata Istri (0,64; 0,67). Aturan: sepertiga kanan; Kamu di luar kiri. Foreground: lampu gantung blur.
- **SFX:** kertas digeser
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.

**S14** · 22,12–24,13 · Rumah malam
- **VO:** Kamu malu jadi duda cerai,
- **Gambar:** Kamu membayangkan dua kartu status: "DUDA CERAI" dicoret.
- **Ditahan / reveal:** Kartu kedua masih tertutup.
- **Kamera:** CU, high ringan, 75mm, statis. Subjek: mata Kamu (0,36; 0,66). Aturan: sepertiga kiri, melihat ke kanan. Foreground: surat cerai.
- **SFX:** pulpen mencoret
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.

**S15** · 24,13–26,33 · Rumah malam
- **VO:** jadi kamu pilih duda ditinggal mati.
- **Gambar:** Kamu mencentang "DITINGGAL MATI". Istri di seberang meja berhenti mengunyah, lampu berkedip.
- **Ditahan / reveal:** REVEAL "mati" di 25,66 dtk (frame lokal 93). Tidak ada adegan pembunuhannya.
- **Kamera:** MLS, low 0,7 m, 32mm, statis. Subjek: Istri (0,64; 0,64). Aturan: dua titik sepertiga. Foreground: taplak meja.
- **SFX:** centang, lampu berdengung
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.

### 5. Dokter

**S16** · 26,33–29,38 · Koridor RS
- **VO:** Dokter bilang, "Maaf, istri Bapak meninggal."
- **Gambar:** Dokter melepas masker dan menunduk.
- **Ditahan / reveal:** Amplop di saku dokter sengaja samar.
- **Kamera:** MCU, sedikit low, 65mm, dolly-in pelan. Subjek: mata Dokter (0,64; 0,67). Aturan: OTS: bahu Kamu di kiri. Foreground: bahu Kamu.
- **SFX:** bip panjang di jauh
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.

**S17** · 29,38–30,87 · Koridor RS
- **VO:** Kamu peluk dokternya,
- **Gambar:** Kamu memeluk dokter, bahu berguncang seperti menangis.
- **Ditahan / reveal:** Wajah Kamu belum terlihat.
- **Kamera:** MS, eye level, 45mm, statis. Subjek: kepala Kamu (0,40; 0,67). Aturan: sepertiga kiri. Foreground: kursi tunggu.
- **SFX:** isak palsu
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.

**S18** · 30,87–33,15 · Koridor RS
- **VO:** "Makasih, Dok. Sisanya saya transfer."
- **Gambar:** Wajah Kamu di pundak dokter: tersenyum, tangan memegang HP "TRANSFER BERHASIL: PELUNASAN".
- **Ditahan / reveal:** REVEAL "transfer" di 32,38 dtk (frame lokal 92). Layar HP di (0,38; 0,50).
- **Kamera:** CU, eye level, sisi lain bahu, 85mm, statis. Subjek: mata Kamu (0,62; 0,67). Aturan: sepertiga kanan. Foreground: pundak dokter.
- **SFX:** notifikasi: ting
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.

### 6. Arwah istri

**S19** · 33,15–35,22 · Kamar malam
- **VO:** Arwah istrimu datang tiap malem,
- **Gambar:** Arwah Istri melayang di kaki kasur, daster dan jepitnya sama. Kamu tidur telentang.
- **Ditahan / reveal:** Wajah arwah tertutup rambut.
- **Kamera:** WS, high, sudut plafon, 24mm, turun pelan. Subjek: arwah (0,64; 0,64). Aturan: ruang negatif; Kamu kecil di kasur kiri. Foreground: kipas plafon.
- **SFX:** angin, pintu berderit
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.

**S20** · 35,22–37,00 · Kamar malam
- **VO:** "Kenapa kamu bunuh aku?"
- **Gambar:** Arwah mendekat dan menatap lensa, sedih dan seram.
- **Kamera:** CU, low, 35mm, dolly-in. Subjek: mata arwah (0,50; 0,67). Aturan: tengah: konfrontasi. Foreground: selimut.
- **SFX:** bisikan bergema
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.

**S21** · 37,00–38,40 · Kamar malam
- **VO:** Kamu bunbun again.
- **Gambar:** Kamu duduk setengah merem, mengayun bantal ke arwah. Arwah buyar jadi asap.
- **Ditahan / reveal:** REVEAL "again" di 37,88 dtk (frame lokal 54).
- **Kamera:** MLS, eye level kasur, 40mm, statis. Subjek: kepala Kamu (0,36; 0,62). Aturan: sepertiga kiri, arwah di kanan. Foreground: tepi kasur.
- **SFX:** bantal: buk, asap
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.

**S22** · 38,40–39,30 · Kamar malam
- **VO:** Berisik.
- **Gambar:** Kamu sudah tidur lagi, memeluk bantal yang masih berasap.
- **Kamera:** CU, overhead, 60mm, statis. Subjek: wajah Kamu (0,50; 0,62). Aturan: tengah: deadpan. Foreground: tidak ada.
- **SFX:** ngorok
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.

### 7. Mertua

**S23** · 39,30–40,67 · Makam siang
- **VO:** Di pemakaman mertua,
- **Gambar:** Pelayat berbaju hitam mengelilingi satu makam baru.
- **Ditahan / reveal:** Lubang kedua di luar frame.
- **Kamera:** MLS, low 0,4 m, 32mm, statis. Subjek: payung hitam (0,62; 0,64). Aturan: sepertiga kanan. Foreground: rumput.
- **SFX:** angin
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.

**S24** · 40,67–42,23 · Makam siang
- **VO:** kamu nangis paling kenceng.
- **Gambar:** Air mata Kamu muncrat seperti air mancur.
- **Ditahan / reveal:** Petunjuk: mata melirik ke samping.
- **Kamera:** ECU, eye level, 85mm, statis. Subjek: mata Kamu (0,40; 0,66). Aturan: sepertiga kiri. Foreground: saputangan.
- **SFX:** tangis lebay
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.

**S25** · 42,23–44,12 · Makam siang
- **VO:** Soalnya yang mati baru satu.
- **Gambar:** Di samping makam ayah mertua ada lubang kosong bernisan "MERTUA (2)". Ibu mertua berdiri sehat di depannya.
- **Ditahan / reveal:** REVEAL "satu" di 43,46 dtk (frame lokal 75).
- **Kamera:** WS, high 3 m, 30mm, naik tipis. Subjek: ibu mertua (0,64; 0,58). Aturan: dua makam kiri-kanan. Foreground: ranting.
- **SFX:** burung gagak
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.

### 8. Sekop

**S26** · 44,12–46,32 · Makam malam
- **VO:** Pas mau dikubur, mayatnya bangun,
- **Gambar:** Mayat berbaju rapi mendadak duduk di dalam peti terbuka.
- **Ditahan / reveal:** Sekop di luar frame.
- **Kamera:** MS, high, dari bibir lubang, 35mm, statis. Subjek: kepala mayat (0,38; 0,64). Aturan: sepertiga kiri. Foreground: bibir lubang.
- **SFX:** peti berderit
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.

**S27** · 46,32–47,63 · Makam malam
- **VO:** "Saya masih hidup!"
- **Gambar:** Mayat tersenyum lega dan melambaikan tangan.
- **Ditahan / reveal:** Bayangan sekop naik di wajahnya.
- **Kamera:** CU, eye level mayat, 70mm, statis. Subjek: mata mayat (0,36; 0,67). Aturan: sepertiga kiri, menengadah ke kanan. Foreground: tepi peti.
- **SFX:** napas lega
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.

**S28** · 47,63–49,27 · Makam malam
- **VO:** Kamu pukul pake sekop.
- **Gambar:** Sekop mengayun ke lensa, layar hitam tepat saat kena.
- **Ditahan / reveal:** REVEAL "sekop" di 48,66 dtk (frame lokal 63); pukulan hanya suara.
- **Kamera:** MLS, low, dari dalam lubang, 24mm, kamera tersentak. Subjek: mata Kamu (0,62; 0,68). Aturan: sepertiga kanan; lensa lebar mengancam. Foreground: tangan mayat.
- **SFX:** TENG!
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.

**S29** · 49,27–51,60 · Makam malam
- **VO:** Enak aja, udah capek ngegali.
- **Gambar:** Kamu bersandar di sekop yang penyok, mengelap keringat. Peti sudah tertutup.
- **Kamera:** MCU, eye level, 50mm, statis. Subjek: mata Kamu (0,36; 0,67). Aturan: sepertiga kiri. Foreground: gundukan tanah.
- **SFX:** napas ngos-ngosan
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.

### 9. Mantan di kulkas

**S30** · 51,60–54,77 · Dapur kanibul
- **VO:** Seorang kanibul itu paling susah lupa sama mantan.
- **Gambar:** Kanibul bertopi koki dan bergigi runcing memeluk bingkai foto mantan sambil galau. Poster "BAGIAN TERENAK" berbentuk badan orang di belakangnya.
- **Ditahan / reveal:** Kulkas samar di belakang.
- **Kamera:** CU, eye level, 70mm, statis. Subjek: mata Kanibul (0,36; 0,67). Aturan: sepertiga kiri. Foreground: bingkai foto.
- **SFX:** lagu galau dari radio
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.

**S31** · 54,77–55,83 · Dapur kanibul
- **VO:** Tiap buka kulkas,
- **Gambar:** Kanibul memegang gagang kulkas dan menarik napas.
- **Ditahan / reveal:** Pintu masih tertutup; magnet hati di pintu.
- **Kamera:** MS, eye level, dari belakang, 40mm, statis. Subjek: pintu kulkas (0,60; 0,62). Aturan: sepertiga kanan. Foreground: bahu Kanibul.
- **SFX:** gagang: klik
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.

**S32** · 55,83–56,80 · Dapur kanibul
- **VO:** ketemu lagi.
- **Gambar:** Kotak makan berlabel "PAHA ANGGUN", "LENGAN INDRI", "PIPI SISKA", "BETIS RATNA", dan jepit rambut di atasnya. Kanibul menatap terharu.
- **Ditahan / reveal:** REVEAL "ketemu" di 55,84 dtk (frame lokal 1). Isi kotak buram.
- **Kamera:** MCU, dari dalam kulkas, 28mm, statis. Subjek: mata Kanibul (0,50; 0,67). Aturan: tengah: kulkas jadi bingkai. Foreground: kotak makan.
- **SFX:** lampu kulkas
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.

### 10. Restoran

**S33** · 56,80–59,60 · Restoran
- **VO:** Restoran kanibul ulasannya bintang lima semua.
- **Gambar:** Dinding penuh kartu ulasan bintang lima. Kanibul jadi koki dan membungkuk bangga.
- **Ditahan / reveal:** Panci besar tertutup di belakang.
- **Kamera:** MLS, eye level, 35mm, geser lateral. Subjek: papan ulasan (0,62; 0,66). Aturan: sepertiga kanan. Foreground: piring kosong.
- **SFX:** denting piring
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.

**S34** · 59,60–60,62 · Restoran
- **VO:** Yang ngasih bintang satu
- **Gambar:** Kartu "bintang 1: pelayanannya lama" dipegang tangan Kanibul.
- **Ditahan / reveal:** Petunjuk: foto pengulas berkacamata merah.
- **Kamera:** ECU, high ringan, 85mm, statis. Subjek: kartu ulasan (0,40; 0,64). Aturan: sepertiga kiri. Foreground: jari Kanibul.
- **SFX:** musik berhenti
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.

**S35** · 60,62–61,57 · Restoran
- **VO:** udah dimasak.
- **Gambar:** Tutup panci terangkat; kacamata merah mengambang di kuah.
- **Ditahan / reveal:** REVEAL "dimasak" di 60,82 dtk (frame lokal 13). Kacamata dan tulang kartun bersih, tanpa darah.
- **Kamera:** CU, high, atas panci, 50mm, statis. Subjek: kacamata merah (0,50; 0,62). Aturan: tengah: objek tunggal. Foreground: uap.
- **SFX:** kuah: blup
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.

### 11. Dikejar kanibul

**S36** · 61,57–63,27 · Hutan
- **VO:** Kamu kabur dari kanibul.
- **Gambar:** Kamu lari ke arah kanan, celemek "MENU HARI INI" masih terikat di leher.
- **Kamera:** MLS, low 0,5 m, 28mm, tracking mundur. Subjek: mata Kamu (0,36; 0,66). Aturan: lead room ke kanan. Foreground: semak blur.
- **SFX:** kaki di daun
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.

**S37** · 63,27–65,45 · Hutan
- **VO:** Dia ngejar sambil marah, "Jangan lari!
- **Gambar:** Kanibul mengejar sambil membawa garpu dan pisau makan raksasa, wajahnya panik.
- **Ditahan / reveal:** Kelihatannya khawatir pada Kamu.
- **Kamera:** MCU, eye level, 50mm, tracking samping. Subjek: mata Kanibul (0,36; 0,67). Aturan: lead room ke kanan. Foreground: ranting lewat.
- **SFX:** napas, panci beradu
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.

**S38** · 65,45–66,85 · Hutan
- **VO:** Nanti dagingnya alot!"
- **Gambar:** Kanibul menunjuk buku resep bergambar potongan badan orang: "JANGAN BIARKAN DAGING STRES".
- **Ditahan / reveal:** REVEAL "alot" di 66,28 dtk (frame lokal 51).
- **Kamera:** CU, low, 65mm, statis. Subjek: buku resep (0,62; 0,63). Aturan: sepertiga kanan. Foreground: sutil.
- **SFX:** halaman dibalik
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.

### 12. Pembunuh

**S39** · 66,85–68,23 · Gang malam
- **VO:** Pembunuh nyuruh milih,
- **Gambar:** Pembunuh bertopeng polos menunjuk ke lensa.
- **Kamera:** MCU, low, 35mm, dolly-in. Subjek: topeng Pembunuh (0,50; 0,67). Aturan: tengah: konfrontasi. Foreground: tidak ada.
- **SFX:** tetes air
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.

**S40** · 68,23–70,03 · Gang malam
- **VO:** kamu atau temanmu yang mati.
- **Gambar:** Kamu dan Teman berpelukan ketakutan. Teman menggeleng, setia.
- **Ditahan / reveal:** Tangan Kamu sudah di punggung Teman.
- **Kamera:** MS, eye level, 40mm, statis. Subjek: mata Teman (0,64; 0,67). Aturan: Kamu kiri, Teman kanan. Foreground: bahu Pembunuh.
- **SFX:** gigi gemeletuk
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.

**S41** · 70,03–71,38 · Gang malam
- **VO:** Dia belum selesai ngomong,
- **Gambar:** Pembunuh masih mengangkat jari, mulut topengnya terbuka di tengah kalimat.
- **Kamera:** CU, eye level, 75mm, statis. Subjek: mata Pembunuh (0,62; 0,67). Aturan: sepertiga kanan. Foreground: tidak ada.
- **SFX:** ucapan terpotong
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.

**S42** · 71,38–72,92 · Gang malam
- **VO:** temanmu udah kamu dorong.
- **Gambar:** Teman meluncur ke pelukan Pembunuh. Kamu masih dalam pose mendorong. Pembunuh ikut kaget.
- **Ditahan / reveal:** REVEAL "dorong" di 72,14 dtk (frame lokal 46).
- **Kamera:** FS, lurus 1,0 m, 35mm, statis. Subjek: Kamu (0,36; 0,60). Aturan: sepertiga kiri; Pembunuh dan Teman di kanan. Foreground: tong sampah.
- **SFX:** dorong: wush
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.

### 13. Penutup

**S43** · 72,92–73,95 · Gang malam
- **VO:** KEPROK ATUH!!!
- **Gambar:** Kamu tepuk tangan ke kamera. Arwah Istri, Kakek berbekas ban, mayat dari peti, dan Teman berdiri di belakang, ikut tepuk tangan dengan muka datar.
- **Ditahan / reveal:** Bayaran: semua korban berkumpul.
- **Kamera:** MLS, eye level, 28mm, crash zoom lalu diam. Subjek: mata Kamu (0,50; 0,66). Aturan: tengah: deadpan ke lensa. Foreground: tidak ada.
- **SFX:** tepuk tangan satu-satu
- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.
