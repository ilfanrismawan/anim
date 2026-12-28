# Storyboard: Gali Terus

Jalur B2 Hiburan (absurd / dark comedy), fiksi · 9:16 · 1080×1920 · 60 fps · Eevee · clay/stylized · 26 Des 2026.

- **Dikunci ke rekaman** `dark joke.mp3` (88,35 dtk = **5301 frame**). VO tidak diubah.
- **Scene sudah disusun** di `scenes/shot_Sxx.blend` lewat `scripts/shots.py` (1080×1920, 60 fps, 32 sampel, gambar tertanam). **Semua 42 shot sudah dianimasikan** (`scripts/anim.py`); lembar gerak: `qa/lembar_gerak_*.png`. **Belum ada render penuh.**
- **File ini dihasilkan** oleh `scripts/buat_storyboard.py` bersama `shot_plan.json`. Ubah di skrip, bukan di sini.
- 42 shot, rata-rata 2,10 dtk; dekat 57%, sedang 30%, lebar 11%; lensa [24, 28, 30, 32, 35, 40, 45, 50, 60, 65, 70, 75, 85].
- Tanpa teks hook dan tanpa ajakan. Subtitle, SFX, dan musik di CapCut. Serah terima: MP4 per shot.
- Posisi subjek ditulis (x; y) layar, y dari bawah; arahkan dengan `compose_camera.aim_at_screen()`.

## Aturan reveal
Punchline tertutup sampai katanya terucap. Shot bertanda 🔒 memuat benda rahasia, jadi **wajib** memanggil `gt_api.kunci_vo(adegan, awal_shot)`. Shot tanpa 🔒 tidak boleh memuat benda itu di frame. `awal_shot` ada di `shot_plan.json`.

| Adegan | Shot | Kata | Reveal | Terlihat tertutup dulu | Ditahan di shot |
|---|---|---|---|---|---|
| galian | S04 | terus! | 7,72 | 0,16 dtk | 1,24 dtk |
| loak | S09 | rongsok | 19,62 | 0,40 dtk | 0,52 dtk |
| makam | S15 | tempat | 30,36 | 0,34 dtk | 0,56 dtk |
| lemari | S18 | nyariin | 37,56 | 2,08 dtk | 0,62 dtk |
| bayi | S22 | selamat | 45,92 | 0,86 dtk | 0,58 dtk |
| napas | S28 | 2% | 58,50 | 0,00 dtk (reveal lewat potongan) | 0,77 dtk |
| kopi | S32 | lambung | 68,86 | 0,61 dtk | 0,69 dtk |
| makan | S37 | teriak-teriak | 78,20 | 0,60 dtk | 0,69 dtk |
| hutan | S41 | sendirian | 86,24 | 0,92 dtk | 0,51 dtk |

## Ringkasan
| Shot | Detik | Frame | Lama | Set | Ukuran | VO |
|---|---|---|---|---|---|---|
| S01 🔒 | 0,00–3,46 | 1–208 | 3,47 | Halaman | MLS 28mm | Kalau kamu gali lubang di belakang rumah, terus anakmu nanya, |
| S02 | 3,46–5,84 | 209–350 | 2,37 | Halaman | CU 75mm | Yah, kenapa ibu pucat banget? |
| S03 | 5,84–7,56 | 351–454 | 1,73 | Halaman | MCU 50mm | Bilang aja, diam! |
| S04 🔒 | 7,56–9,46 | 455–568 | 1,90 | Halaman | CU 50mm | Gali terus! Selamat! |
| S05 🔒 | 9,46–12,10 | 569–726 | 2,63 | Halaman | WS 28mm | Kamu mendapatkan tempat peristirahatan. |
| S06 🔒 | 12,10–14,46 | 727–868 | 2,37 | Loak | MS 40mm | Tapi istri kamu hilang. |
| S07 🔒 | 14,46–17,30 | 869–1038 | 2,83 | Loak | MCU 65mm | Polisi bilang, siap-siap untuk kemungkinan terburuk. |
| S08 🔒 | 17,30–19,22 | 1039–1153 | 1,92 | Loak | MLS 35mm | Jadi bajunya, kamu ambil lagi |
| S09 🔒 | 19,22–20,44 | 1154–1226 | 1,22 | Loak | CU 60mm | dari tukang rongsok. |
| S10 🔒 | 20,44–22,68 | 1227–1361 | 2,25 | Loak | ECU 35mm | INNAMAA SYUDUDUU!! |
| S11 | 22,68–24,38 | 1362–1463 | 1,70 | Rumah malam | WS 24mm | Sekarang kamu ngerasa sepi, |
| S12 | 24,38–26,29 | 1464–1577 | 1,90 | Halaman | MCU 60mm | jadi pacaran sama anak panti. |
| S13 | 26,29–28,80 | 1578–1728 | 2,52 | Halaman | CU 85mm | Nggak perlu minta restu, tinggal bawa bunga, |
| S14 | 28,80–30,02 | 1729–1801 | 1,22 | Halaman | ECU 85mm | orang tuanya udah |
| S15 🔒 | 30,02–31,22 | 1802–1873 | 1,20 | Halaman | WS 35mm | kumpul di satu tempat. |
| S16 🔒 | 31,22–33,42 | 1874–2005 | 2,20 | Rumah malam | MS 50mm | Masalahnya, yatim piatu itu kalau |
| S17 🔒 | 33,42–35,48 | 2006–2129 | 2,07 | Rumah malam | CU 85mm | main petak umpet, jago banget. |
| S18 🔒 | 35,48–38,53 | 2130–2312 | 3,05 | Rumah malam | MLS 35mm | Sampai sekarang aja belum ada yang nyariin. |
| S19 🔒 | 38,53–40,68 | 2313–2441 | 2,15 | Rumah sakit | MS 40mm | Pas punya anak lagi, kamu nanya, |
| S20 🔒 | 40,68–42,83 | 2442–2570 | 2,15 | Rumah sakit | CU 75mm | Dok, bayi saya mirip siapa? |
| S21 🔒 | 42,83–45,06 | 2571–2704 | 2,23 | Rumah sakit | MCU 65mm | Dokter menjawab, mirip ibunya, |
| S22 🔒 | 45,06–46,90 | 2705–2814 | 1,83 | Rumah sakit | MLS 32mm | sama-sama nggak selamat. |
| S23 🔒 | 46,90–50,30 | 2815–3018 | 3,40 | Rumah sakit | MS 30mm | خَلْفَ كُلِّ ابْتِسَامَةٍ هَادِئَةٍ، |
| S24 🔒 | 50,30–52,76 | 3019–3166 | 2,47 | Rumah sakit | CU 50mm | عَاصِفَةٌ تَنْتَظِرُ الْاِنْفِجَارَ. |
| S25 🔒 | 52,76–55,62 | 3167–3337 | 2,85 | Rumah sakit | MLS 32mm | Kakek dulu juga minta alat bantu napasnya jangan dicabut. |
| S26 🔒 | 55,62–56,88 | 3338–3413 | 1,27 | Rumah sakit | CU 75mm | Kamu gak tega, |
| S27 🔒 | 56,88–58,50 | 3414–3510 | 1,62 | Rumah sakit | ECU 85mm | tapi baterai HP tinggal |
| S28 🔒 | 58,50–59,42 | 3511–3565 | 0,92 | Rumah sakit | MCU 45mm | 2 persen. |
| S29 🔒 | 59,42–61,44 | 3566–3686 | 2,02 | Rumah siang | CU 85mm | Abu kakek disimpen di toples dapur |
| S30 🔒 | 61,44–64,88 | 3687–3893 | 3,45 | Rumah siang | MCU 50mm | Eh pas lebaran, tamu malah muji kopinya |
| S31 🔒 | 64,88–68,25 | 3894–4095 | 3,37 | Rumah siang | MLS 35mm | Sekarang kakek benar-benar ada di hati semua orang |
| S32 🔒 | 68,25–69,85 | 4096–4191 | 1,60 | Rumah siang | CU 70mm | Sebagian di lambung. |
| S33 🔒 | 69,85–72,44 | 4192–4346 | 2,58 | Rumah malam | MS 50mm | Capek ngurus keluarga, kamu jadi kanibul |
| S34 🔒 | 72,44–74,82 | 4347–4489 | 2,38 | Rumah malam | MLS 28mm | Tapi pas pulang telat, istrimu ngambek |
| S35 🔒 | 74,82–76,34 | 4490–4580 | 1,52 | Rumah malam | CU 65mm | Makan malemnya udah dingin |
| S36 | 76,34–77,60 | 4581–4656 | 1,27 | Rumah malam | ECU 85mm | Padahal tadi sore, |
| S37 🔒 | 77,60–79,24 | 4657–4754 | 1,63 | Rumah malam | CU 50mm | istrimu masih teriak-teriak |
| S38 🔒 | 79,24–81,95 | 4755–4917 | 2,72 | Hutan | WS 24mm | Akhirnya kamu kabur ke hutan bareng psikopat |
| S39 | 81,95–83,32 | 4918–4999 | 1,37 | Hutan | CU 75mm | Pas kamu bilang takut, |
| S40 🔒 | 83,32–85,32 | 5000–5119 | 2,00 | Hutan | MCU 35mm | dia jawab, kamu mah enak, |
| S41 🔒 | 85,32–87,10 | 5120–5226 | 1,78 | Hutan | WS 30mm | saya nanti pulangnya sendirian, |
| S42 🔒 | 87,10–88,35 | 5227–5301 | 1,25 | Hutan | MLS 28mm | KEPROK ATUH!! |

## Detail shot

### 1. Gali lubang

**S01 🔒** · 0,00–3,46 · Halaman
- **Gambar:** Malam. Frame 1: sekop Bapak sudah di tengah ayunan, tanah beterbangan. Anak berdiri di kanan dengan sekop kecil, menatap ke belakang Bapak.
- **Ditahan / petunjuk:** Terpal biru gelap dan blur di latar, tertutup rapat.
- **Kamera:** MLS, low, dari bibir lubang (0,35 m), 28mm, statis, getar kecil tiap sekop kena tanah. Mata Bapak di (0,36; 0,67); sepertiga kiri atas, look room ke anak di kanan. Foreground: gundukan tanah gelap di bawah kiri.
- **SFX:** sekop ke tanah, jangkrik.
- **Konflik frame 1:** Bapak menggali lubang seukuran orang di malam hari bersama anaknya.
- **Konflik VO ≤2 dtk:** "Kalau kamu gali lubang di belakang rumah".

**S02** · 3,46–5,84 · Halaman
- **Gambar:** Anak berhenti menggali, kepala miring, menunjuk ke luar frame. Wajah polos.
- **Ditahan / petunjuk:** Yang ditunjuk tidak diperlihatkan.
- **Kamera:** CU, eye level anak (0,95 m), 75mm, dolly-in pelan. Mata Anak di (0,62; 0,66); sepertiga kanan, melihat ke kiri (terpal di luar frame). Foreground: sekop kecil, blur.
- **SFX:** sekop berhenti.

**S03** · 5,84–7,56 · Halaman
- **Gambar:** Bapak membeku, melirik terpal, lalu menatap anak: muka marah tepat di "diam!" (6,90).
- **Ditahan / petunjuk:** Lirikannya mengarah ke luar frame.
- **Kamera:** MCU, low, dari dalam lubang, 50mm, statis. Mata Bapak di (0,37; 0,68); sepertiga kiri, melihat ke anak di kanan. Foreground: bibir lubang di bawah.
- **SFX:** tarikan napas.

**S04 🔒** · 7,56–9,46 · Halaman
- **Gambar:** Terpal masih tertutup 10 frame, lalu tersingkap di "terus!": karpet gulung dengan dua kaki pucat bersandal pink dan ujung daster koral.
- **Ditahan / petunjuk:** REVEAL 7,72.
- **Kamera:** CU, rendah, setinggi karpet (0,45 m), 50mm, statis. Ujung terpal / kaki di (0,60; 0,60); sepertiga kanan, terpal jadi leading line. Foreground: gundukan tanah blur.
- **SFX:** terpal terseret, satu nada rendah.

**S05 🔒** · 9,46–12,10 · Halaman
- **Gambar:** Dari atas: lubang persis seukuran karpet. Bapak menepuk tangan puas.
- **Ditahan / petunjuk:** Daster koral terlihat jelas (setup untuk loak).
- **Kamera:** WS, overhead 75 derajat, 28mm, naik pelan. Bapak di dalam lubang di (0,50; 0,60); tengah/simetris: lubang jadi bingkai, deadpan. Foreground: daun dan rumput di tepi.
- **SFX:** sekop lanjut, angin.

### 2. Loak

**S06 🔒** · 12,10–14,46 · Loak
- **Gambar:** Bapak menatap dinding kosong. Tepat di "hilang" poster ORANG HILANG menempel sekali pop.
- **Ditahan / petunjuk:** Poster memperlihatkan daster koral. Rel baju di luar frame.
- **Kamera:** MS, eye level, 30 derajat ke dinding, 40mm, statis. Poster di (0,62; 0,66); sepertiga kanan; Bapak di kiri menghadap poster. Foreground: punggung Bapak di kiri.
- **SFX:** kertas ditempel.

**S07 🔒** · 14,46–17,30 · Loak
- **Gambar:** Polisi menunduk sambil menjelaskan. Bahu Bapak diam saja, tidak ikut sedih.
- **Ditahan / petunjuk:** Bapak tidak bereaksi.
- **Kamera:** MCU, sedikit low, 65mm, dolly-in sangat pelan. Mata Polisi di (0,64; 0,67); OTS: bahu Bapak kiri, Polisi kanan. Foreground: bahu Bapak.
- **SFX:** HT polisi kresek.

**S08 🔒** · 17,30–19,22 · Loak
- **Gambar:** POV Bapak di lapak: tukang loak tersenyum ke arah kita, tangannya menunjuk baju di sebelahnya.
- **Ditahan / petunjuk:** Dua baju gelap menutup daster.
- **Kamera:** MLS, eye level, agak kanan, 35mm, geser lateral ke arah baju. Mata tukang loak di (0,36; 0,66); tukang loak kiri, dua baju gelap kanan. Foreground: tumpukan baju di meja.
- **SFX:** gantungan baju bergeser.

**S09 🔒** · 19,22–20,44 · Loak
- **Gambar:** Dua baju bergeser ke samping di "rongsok": daster koral bintik putih, label harga, sorot lampu menyala.
- **Ditahan / petunjuk:** REVEAL 19,62.
- **Kamera:** CU, lurus, setinggi dada (1,3 m), 60mm, statis. Daster koral di (0,50; 0,62); tengah: objek tunggal harus terbaca. Foreground: lengan tukang loak di tepi kiri.
- **SFX:** sret, lampu klik.

**S10 🔒** · 20,44–22,68 · Loak
- **Gambar:** INNAMAA: wajah Bapak kaget memenuhi frame, alis naik, cahaya sorot memantul.
- **Ditahan / petunjuk:** Reaksi, tanpa benda baru.
- **Kamera:** ECU, eye level, lensa dekat, 35mm, crash zoom 0,25 dtk, lalu diam. Mata Bapak di (0,50; 0,66); tengah: konfrontasi, menatap lensa. Foreground: tidak ada.
- **SFX:** dentum rendah.

### 3. Bawa bunga

**S11** · 22,68–24,38 · Rumah malam
- **Gambar:** Bapak duduk sendirian di meja makan, dua kursi, satu kosong dengan celemek tergantung.
- **Ditahan / petunjuk:** Kursi bercelemek dikenalkan (setup makan malam).
- **Kamera:** WS, high, dari sudut plafon, 24mm, statis. Bapak duduk sendiri di (0,36; 0,52); ruang negatif kanan: kursi kosong. Foreground: kap lampu gantung blur di atas.
- **SFX:** jam dinding.

**S12** · 24,38–26,29 · Halaman
- **Gambar:** Pacar (perempuan dewasa) tersenyum ke Bapak. Jepit bunga kuning dan cincin di tangan terlihat jelas.
- **Ditahan / petunjuk:** Latar hanya pagar, tanah di luar frame. Setup jepit dan cincin.
- **Kamera:** MCU, eye level, 60mm, statis. Mata Pacar di (0,64; 0,67); sepertiga kanan, melihat Bapak di kiri. Foreground: bahu Bapak.
- **SFX:** burung malam.

**S13** · 26,29–28,80 · Halaman
- **Gambar:** Bapak menyodorkan buket. Pacar mengulurkan tangan, tapi buketnya tidak dilepas.
- **Ditahan / petunjuk:** Buket ternyata bukan untuk Pacar.
- **Kamera:** CU, high ringan, 85mm, rack focus dari buket ke wajah Bapak. Buket di (0,40; 0,64); sepertiga kiri; tangan Pacar masuk dari kanan. Foreground: kelopak mawar dekat lensa.
- **SFX:** kertas buket.

**S14** · 28,80–30,02 · Halaman
- **Gambar:** Mata Bapak pelan-pelan melirik ke tanah.
- **Ditahan / petunjuk:** Petunjuk: arah lirikan. Tanah belum ditunjukkan.
- **Kamera:** ECU, eye level, 85mm, statis. Mata Bapak di (0,38; 0,66); sepertiga kiri, melirik ke kanan bawah. Foreground: tepi buket blur.
- **SFX:** hening sebentar.

**S15 🔒** · 30,02–31,22 · Halaman
- **Gambar:** Dua tokoh di kiri-kanan, rumput kosong di tengah sekejap (20 frame). Di "tempat" dua nisan AYAH dan IBU naik, lilin menyala.
- **Ditahan / petunjuk:** REVEAL 30,36.
- **Kamera:** WS, low (0,5 m), 35mm, statis. Celah di antara dua tokoh / nisan di (0,50; 0,50); tengah/simetris: foto keluarga deadpan. Foreground: rumput dekat lensa.
- **SFX:** batu bergeser, korek.

### 4. Petak umpet

**S16 🔒** · 31,22–33,42 · Rumah malam
- **Gambar:** Bapak menutup mata menghadap dinding, menghitung. Turus pertama ada di dinding.
- **Ditahan / petunjuk:** Lemari hanya kelihatan tepinya, tertutup.
- **Kamera:** MS, eye level, 50mm, statis. Kepala Bapak di (0,36; 0,67); sepertiga kiri; dinding turus di kanan. Foreground: kusen gorden blur.
- **SFX:** hitungan bergumam.

**S17 🔒** · 33,42–35,48 · Rumah malam
- **Gambar:** Coretan hari bertambah baris demi baris, cahaya jendela berganti siang-malam.
- **Ditahan / petunjuk:** Petunjuk: hitungannya sudah kebanyakan.
- **Kamera:** CU, 3/4 ke dinding, 85mm, geser turun mengikuti baris. Coretan turus di (0,60; 0,64); sepertiga kanan, baris coretan jadi diagonal. Foreground: tangan Bapak.
- **SFX:** kapur, detik jam dipercepat.

**S18 🔒** · 35,48–38,53 · Rumah malam
- **Gambar:** Lemari tertutup diam 2 detik. Di "nyariin" kedua pintu terbuka: Pacar masih jongkok tersenyum, penuh sarang laba-laba.
- **Ditahan / petunjuk:** REVEAL 37,56.
- **Kamera:** MLS, lurus (1,0 m), 35mm, dolly-in pelan, berhenti di 37,56. Celah pintu / wajah Pacar di (0,50; 0,52); tengah/simetris: pintu jadi bingkai dalam bingkai. Foreground: karpet.
- **SFX:** engsel berderit.

### 5. Dokter

**S19 🔒** · 38,53–40,68 · Rumah sakit
- **Gambar:** Bapak menghampiri ranjang yang tertutup selimut kuning. Monitor berdetak.
- **Ditahan / petunjuk:** Selimut rapat, isi tidak kelihatan.
- **Kamera:** MS, high ringan (2,0 m), dari sisi Bapak, 40mm, maju tipis. Mata Bapak di (0,36; 0,67); Bapak kiri, ranjang kuning kanan tengah. Foreground: tidak ada.
- **SFX:** bip monitor teratur.

**S20 🔒** · 40,68–42,83 · Rumah sakit
- **Gambar:** Bapak tersenyum penuh harap.
- **Ditahan / petunjuk:** Senyum dibuat sebesar mungkin.
- **Kamera:** CU, eye level, 75mm, statis. Mata Bapak di (0,38; 0,67); sepertiga kiri, melihat ke dokter di kanan. Foreground: tidak ada.
- **SFX:** bip.

**S21 🔒** · 42,83–45,06 · Rumah sakit
- **Gambar:** Dokter menatap berkas, jeda, lalu menjawab datar. Tangan memegang ujung selimut.
- **Ditahan / petunjuk:** Petunjuk: dokter tidak ikut tersenyum.
- **Kamera:** MCU, sedikit low, 65mm, statis. Mata Dokter di (0,64; 0,67); sepertiga kanan, membalas ke kiri. Foreground: bahu Bapak.
- **SFX:** bip melambat.

**S22 🔒** · 45,06–46,90 · Rumah sakit
- **Gambar:** Di "selamat" selimut tersingkap: jasad ibu dan bayi yang dibedong terbaring tenang, mata terpejam. Dua garis monitor jadi datar. 0,5 dtk kemudian arwah keduanya mulai keluar dari badan.
- **Ditahan / petunjuk:** REVEAL 45,92. Jasad tidak dirender sebelum katanya. Tanpa darah.
- **Kamera:** MLS, high (2,75 m), dari kaki ranjang, 32mm, ikut naik tipis di akhir. Ranjang di (0,50; 0,50); tengah: ranjang memanjang ke kamera, dua tokoh mengapit. Foreground: selimut di kaki ranjang.
- **SFX:** bip panjang.

**S23 🔒** · 46,90–50,30 · Rumah sakit
- **Gambar:** Kalimat Arab bagian 1. Arwah ibu dan bayi melayang di atas jasadnya, masing-masing dengan lingkaran cahaya. Ibu tersenyum dan melambai, seperti di makam dan lemari.
- **Ditahan / petunjuk:** Jasad dan arwah satu frame, tanpa darah.
- **Kamera:** MS, high (2,55 m), dari kaki ranjang, 30mm, tilt up mengikuti arwah. Wajah arwah ibu di (0,60; 0,73); sepertiga kanan atas; arwah bayi di kiri, jasad di bawah. Foreground: selimut di kaki ranjang.
- **SFX:** paduan suara jauh.

**S24 🔒** · 50,30–52,76 · Rumah sakit
- **Gambar:** Kalimat Arab bagian 2. Bapak kaget, lalu wajahnya berubah jadi senyum tenang yang tidak pas.
- **Ditahan / petunjuk:** Senyum dipasang manual setelah kunci_vo.
- **Kamera:** CU, lurus, 50mm, dolly-in pelan. Mata Bapak di (0,50; 0,67); tengah: menatap lensa, komedi deadpan. Foreground: tidak ada.
- **SFX:** lampu berkedip.

### 6. Kakek

**S25 🔒** · 52,76–55,62 · Rumah sakit
- **Gambar:** Kakek berbaring bermasker, pompa naik turun. Bapak memegang tangannya.
- **Ditahan / petunjuk:** Stopkontak dan rak tertutup badan Bapak.
- **Kamera:** MLS, eye level, dari kaki ranjang, 32mm, statis. Masker/wajah Kakek di (0,27; 0,60); diagonal: Kakek kiri, alat napas kanan atas. Foreground: pagar ranjang.
- **SFX:** pompa napas.

**S26 🔒** · 55,62–56,88 · Rumah sakit
- **Gambar:** Bapak tampak tidak tega. Cahaya merah kecil dari bawah mulai mengenai dagunya.
- **Ditahan / petunjuk:** Petunjuk: matanya melihat HP, bukan Kakek.
- **Kamera:** CU, high ringan, 75mm, statis. Mata Bapak di (0,62; 0,66); sepertiga kanan, menunduk ke kiri. Foreground: tidak ada.
- **SFX:** pompa napas.

**S27 🔒** · 56,88–58,50 · Rumah sakit
- **Gambar:** Layar HP merah: baterai 2%.
- **Ditahan / petunjuk:** Rak dan stopkontak di luar frame.
- **Kamera:** ECU, POV menunduk, 85mm, statis. Layar HP di (0,50; 0,62); tengah: layar tunggal harus terbaca. Foreground: jempol Bapak.
- **SFX:** notifikasi baterai.

**S28 🔒** · 58,50–59,42 · Rumah sakit
- **Gambar:** Potong tepat di "2%": HP di rak mengisi 3%, charger di stopkontak, steker alat napas tergeletak. Pompa berhenti.
- **Ditahan / petunjuk:** REVEAL 58,50, lewat potongan. HP digeser supaya stopkontak terlihat utuh.
- **Kamera:** MCU, high (1,7 m), 45mm, statis. HP mengisi + stopkontak di (0,42; 0,62); sepertiga kiri, kabel putih jadi leading line. Foreground: sepatu Kakek blur.
- **SFX:** colokan masuk, pompa mati.

### 7. Kopi

**S29 🔒** · 59,42–61,44 · Rumah siang
- **Gambar:** Bapak menaruh toples penuh di meja. Label depan: TOPLES DAPUR.
- **Ditahan / petunjuk:** Label belakang tidak kelihatan.
- **Kamera:** CU, setinggi meja, 85mm, statis. Label toples di (0,42; 0,62); sepertiga kiri. Foreground: tangan Bapak menutup tutup merah.
- **SFX:** kaca di kayu.

**S30 🔒** · 61,44–64,88 · Rumah siang
- **Gambar:** Lebaran. Tamu menyeruput, lalu tertawa memuji. Foto Kakek di belakang tepat menghadap Tamu.
- **Ditahan / petunjuk:** Petunjuk: foto Kakek.
- **Kamera:** MCU, eye level, 50mm, statis. Mata Tamu di (0,63; 0,67); Tamu kanan, foto Kakek kiri di latar. Foreground: ketupat blur.
- **SFX:** seruput, takbir jauh.

**S31 🔒** · 64,88–68,25 · Rumah siang
- **Gambar:** Tamu, anak, dan Bapak sama-sama memegang dada dengan haru. Isi toples di depan mereka terus turun.
- **Ditahan / petunjuk:** Petunjuk: isi toples menyusut. Label masih yang depan.
- **Kamera:** MLS, eye level, 20 derajat, 35mm, statis. Mata Tamu di (0,22; 0,68); tiga tokoh berjajar membentuk segitiga, toples di titik bawah tengah. Foreground: cangkir di tepi meja.
- **SFX:** sendok mengaduk.

**S32 🔒** · 68,25–69,85 · Rumah siang
- **Gambar:** Toples berputar sendiri di "lambung": ABU KAKEK. Di latar blur, senyum Tamu hilang.
- **Ditahan / petunjuk:** REVEAL 68,86.
- **Kamera:** CU, setinggi meja, 70mm, statis. Label toples di (0,50; 0,47); tengah: teks harus terbaca. Foreground: cangkir kosong.
- **SFX:** kaca berputar, cangkir jatuh.

### 8. Makan malam

**S33 🔒** · 69,85–72,44 · Rumah malam
- **Gambar:** Bapak duduk rapi, garpu dan pisau tegak di tangan, lilin menyala.
- **Ditahan / petunjuk:** Tudung saji tertutup.
- **Kamera:** MS, lurus, 50mm, statis. Mata Bapak di (0,50; 0,67); tengah: deadpan menatap lensa. Foreground: tudung saji mengilap di bawah tengah.
- **SFX:** garpu berdenting.

**S34 🔒** · 72,44–74,82 · Rumah malam
- **Gambar:** Bapak masuk mengendap dengan muka bersalah. Dari belakang, kursi bercelemek terkesan ada orangnya.
- **Ditahan / petunjuk:** Geser kamera pelan-pelan memperlihatkan kursinya kosong.
- **Kamera:** MLS, OTS dari belakang kursi istri, 28mm, geser lateral pelan. Mata Bapak di (0,63; 0,67); kursi bercelemek kiri depan, Bapak kanan jauh. Foreground: sandaran kursi dan celemek.
- **SFX:** langkah pelan, lantai berderit.

**S35 🔒** · 74,82–76,34 · Rumah malam
- **Gambar:** Tangan Bapak menyentuh tudung saji lalu ditarik karena dingin. Lilin tinggal pendek.
- **Ditahan / petunjuk:** Es baru terlihat setelah tudung dibuka.
- **Kamera:** CU, high ringan, 65mm, statis. Tangan di tudung saji di (0,40; 0,60); sepertiga kiri. Foreground: api lilin blur.
- **SFX:** logam dingin, angin.

**S36** · 76,34–77,60 · Rumah malam
- **Gambar:** Bapak melirik ke arah kursi kosong, sudut bibir sedikit naik.
- **Ditahan / petunjuk:** Petunjuk: tidak ada rasa kehilangan.
- **Kamera:** ECU, eye level, 85mm, statis. Mata Bapak di (0,62; 0,66); sepertiga kanan, melirik kursi di kiri. Foreground: tidak ada.
- **SFX:** jam berhenti.

**S37 🔒** · 77,60–79,24 · Rumah malam
- **Gambar:** Di "teriak-teriak" tudung terangkat: jepit bunga kuning dan cincin di piring berhias kristal es.
- **Ditahan / petunjuk:** REVEAL 78,20. Hanya benda, tanpa darah.
- **Kamera:** CU, overhead 65 derajat, 50mm, statis. Isi piring di (0,45; 0,60); piring sedikit kiri, tudung keluar ke kanan atas. Foreground: tudung saji.
- **SFX:** tudung berdenting.

### 9. Hutan

**S38 🔒** · 79,24–81,95 · Hutan
- **Gambar:** Bapak dan psikopat berjalan ke kanan di antara pohon, hanya diterangi lentera.
- **Ditahan / petunjuk:** Lubang di luar frame, sekop belum ada.
- **Kamera:** WS, low (0,4 m), 24mm, mengikuti jalan mereka. Dua siluet berlentera di (0,40; 0,52); sepertiga kiri, lead room ke kanan. Foreground: semak dan jamur.
- **SFX:** ranting patah, burung hantu.

**S39** · 81,95–83,32 · Hutan
- **Gambar:** Bapak menoleh takut, cahaya lentera bergoyang di wajahnya.
- **Ditahan / petunjuk:** Ruang gelap di kanan.
- **Kamera:** CU, high ringan, 75mm, statis. Mata Bapak di (0,36; 0,67); sepertiga kiri, melihat ke kanan. Foreground: lentera blur di bawah.
- **SFX:** napas gemetar.

**S40 🔒** · 83,32–85,32 · Hutan
- **Gambar:** Psikopat tersenyum ramah, kedua tangan di belakang punggung.
- **Ditahan / petunjuk:** Petunjuk: tangan tersembunyi.
- **Kamera:** MCU, low, 35mm, dolly-in pelan. Mata Psikopat di (0,64; 0,68); sepertiga kanan, melihat ke Bapak di kiri. Foreground: bahu Bapak.
- **SFX:** hutan mendadak sunyi.

**S41 🔒** · 85,32–87,10 · Hutan
- **Gambar:** Psikopat dan Bapak berdiri di belakang hamparan daun; tangan psikopat masih di punggung. Di "sendirian" ia mengayunkan lengan dan menunjuk ke bawah dengan telunjuk, daun jatuh, dan terlihat lubang seukuran Bapak. Bapak kaget.
- **Ditahan / petunjuk:** REVEAL 86,24: daun jatuh bersamaan dengan telunjuk. Sekop disimpan untuk S42.
- **Kamera:** WS, high (2,35 m), menunduk ke lubang, 30mm, maju tipis lalu mundur saat lubang terbuka. Mata Psikopat di (0,70; 0,73); sepertiga kanan atas; Bapak di kiri, lubang memenuhi bawah frame. Foreground: hamparan daun, lalu mulut lubang.
- **SFX:** daun runtuh, tanah berguguran.

**S42 🔒** · 87,10–88,35 · Hutan
- **Gambar:** Bapak sudah berdiri di dalam lubang sambil memegang sekop. Psikopat bertepuk tangan di kanan. Frame terakhir: Bapak mulai mengayun sekop.
- **Ditahan / petunjuk:** Payoff: posisi istri di S01 kini jadi posisi Bapak.
- **Kamera:** MLS, low, dari bibir lubang (0,35 m), 28mm, statis. Mata Bapak di (0,36; 0,67); posisi sama dengan S01 supaya loop mulus. Foreground: gundukan tanah gelap di bawah kiri.
- **SFX:** tepuk tangan satu orang.

## Benda yang harus nyambung
| Benda | Pertama terlihat | Dibayar |
|---|---|---|
| Daster koral bintik putih | S04–S05 (ujung karpet), S06 (poster) | S09 |
| Jepit bunga kuning dan cincin | S12 | S37 |
| Kursi bercelemek | S11 | S34 |
| Lubang dan sekop | S01 | S41–S42, lalu loop ke S01 |

## Catatan scene
- **Pose baru** ada di `scripts/shots.py`: ayun, hitung, garpu, jalan, dada, ulur, sentuh, ngendap.
- **S29–S31:** label belakang toples disembunyikan, karena tulisannya tembus lewat kaca saat isinya turun.
- **S06–S07 memakai SET_Loak**, di sisi dinding poster. Tidak perlu set kantor polisi.
- **S28:** HP sudah digeser; stopkontak terlihat utuh.
- **S17:** pergantian siang-malam memakai kontrol `RUMAH_Root.malam`.
- **Model ISTRI tidak dipakai.** Dia hanya hadir lewat daster dan celemek, supaya lebih misterius dan aman.

## Subtitle
Ikut rekaman, bukan naskah: "tukang rongsok" (naskah: loak), "Dokter menjawab" (naskah: Jawab dokter). Whisper mendengar "anak panti" tanpa "asuhan"; perlu didengar ulang sebelum subtitle dikunci. Kalimat Arab dan INNAMAA ditulis apa adanya.

## QC terhadap aturan channel
| Aturan | Hasil |
|---|---|
| Konflik di frame 1 dan VO ≤2 dtk | Lolos |
| Punchline tidak bocor | Lolos di rencana dan uji kunci 9 adegan; dan di 42 file scene (`scripts/cek_scene.py`) |
| Tanpa teks hook, CTA, Part 2 | Lolos |
| Tanpa gore | Lolos dengan catatan: S04 memperlihatkan dua kaki pucat dari karpet; S22–S23 memperlihatkan jasad ibu dan bayi yang tenang tanpa darah, atas permintaan pemilik channel |
| Durasi B2 55–60 dtk | **Tidak lolos:** 88 dtk, mengikuti VO yang tidak diubah |
| INNAMAA di 45–55% durasi | **Tidak lolos:** ada di 23% (20,44), mengikuti VO |
| Safe zone dan komposisi | Titik subjek dihitung `compose_camera` di Blender dan dilihat di gambar uji |
