# Character Bible: tokoh seri channel

Dibuat 20 Des 2026 dari aset dan naskah yang sudah ada. Sumber untuk desain, aset, peran, dan aturan tiap tokoh. **Kepribadian (sifat, kebiasaan, want/need, luka, cacat, pilihan, arc) ada di [kepribadian.md](kepribadian.md) sejak 24 Des 2026.** Baca keduanya sebelum menulis naskah yang memakai tokoh seri; kalau soal sifat keduanya berbeda, ikuti `kepribadian.md`. Kalau desain atau peran tokoh berubah, perbarui file ini di commit yang sama.

Tanda:
- ✅ sudah dipakai di video dan konsisten
- 📝 usulan, belum diputuskan pemilik channel
- ⚠️ keputusan terbuka atau ada inkonsistensi

---

## 0. Library tokoh: `Assets/characters/CHR_Seri.blend`

**Untuk video baru, ambil tokoh dari file ini**, bukan dari folder video lama. Append collection-nya:

| Grup | Collection | Sumber kanonik |
|---|---|---|
| SERI_Inti | `CHR_maneh` | `video/begadang-subuh/assets/characters_begadang.blend` (punya fx headset & kantung mata) |
| SERI_Inti | `CHR_jule` | `video/begadang-subuh/assets/characters_begadang.blend` (Jule blonde, prefix API `JULE`; **bukan default**, lihat profil Jule) |
| SERI_Inti | `CHR_jule_kerudung` | `video/foto-bertiga/assets/characters_library.blend` (✅ **Jule default untuk video baru**, versi kerudung; prefix di-rename ke **`JULEK`** supaya tidak bentrok, jadi panggil `apply_pose("JULEK", ...)`) |
| SERI_Inti | `CHR_asep` | `video/tidur-duluan/assets/characters_tidur.blend` |
| SERI_Inti | `CHR_Abel` | `video/kalo-maneh-hamil-ban-stum/assets/abel/CHR_Abel.blend` (versi 3, gehu hidup di `PROP_GehuDipegang`) |
| SERI_Inti | `CHR_indung` | `video/foto-bertiga/assets/characters_library.blend` |
| SERI_Inti | `CHR_Deyan_Bonteng` | `Assets/characters/deyan_bonteng/` (build `tools/karakter/build_deyan_bonteng.py`; keempat aksi `DEYAN_POSE_*` ikut dibawa lewat `EXTRA_ACTIONS`) |
| SERI_Pendukung | `CHR_PakWowo` | `video/ketika-maneh-jadi-mie-ayam/assets/pak_wowo/` |
| SERI_Pendukung | `CHR_Sundel_Baddie` | `video/kalo-maneh-hamil-ban-stum/assets/sundel_baddie_v2/` (v2) |
| SERI_Pendukung | `CHR_Kunti_Baddie` | `video/ketika-maneh-jadi-mie-ayam/assets/kunti_baddie/` |
| SERI_Pendukung | `CHR_Kuyang_Introvert` | `Assets/characters/kuyang_introvert/` (build `tools/karakter/build_kuyang_introvert.py`; ketiga aksi `KUYANG_POSE_*` ikut dibawa lewat `EXTRA_ACTIONS`) |
| SERI_EpisodeKhusus | `CHR_MieAyam` | `video/ketika-maneh-jadi-mie-ayam/assets/mie_ayam_tokoh/` (Maneh mie ayam) |

- Lineup QA: `img/lineup_chr_seri.png`.
- Nama objek tidak diubah, jadi API pose/ekspresi tokoh clay (`apply_pose`, `set_expression`, `set_fx` di `video/foto-bertiga/scripts/build_characters.py`) dan kontrol `*_Root` pada tokoh ber-rig tetap jalan.
- Gambar sudah di-pack; file ini berdiri sendiri (±34 MB).
- **Mengubah tokoh:** ubah di file sumbernya, lalu bangun ulang library dengan `blender -b --factory-startup --python tools/karakter/build_chr_seri.py` dan render QA `blender -b Assets/characters/CHR_Seri.blend --python tools/karakter/render_lineup.py`. Menambah tokoh: tambahkan baris di `SOURCES` skrip build. Skrip berhenti kalau ada nama objek yang bentrok.
- Ekspresi tambahan `tidur`/`kosong` dan coretan spidol Maneh hanya ada di versi tidur-duluan, belum di library. Kalau dibutuhkan, ambil dari `video/tidur-duluan/assets/characters_tidur.blend` atau port ke sumber begadang.

---

## 1. Prinsip pengembangan karakter

1. **Satu tokoh punya satu peran yang ada di tiap tongkrongan.** Penonton membagikan video karena tokohnya mirip temannya sendiri. Buktinya: kalimat paling kuat di begadang-subuh adalah *"Tiap circle pasti punya satu yang siga si Jule"* (`Assets/dokumen/learnings/2026-12-17-foto-bertiga-1juta-tiktok-ig.md`). Peran inilah yang jadi pemicu share implisit di 60–80% durasi.
2. **Rumus 1–1–1:** 1 ciri visual, 1 kebiasaan, 1 kalimat khas. Ketiganya konsisten di setiap kemunculan, tapi kalimat khas tidak wajib keluar di setiap video.
3. **Maneh dibiarkan "kosong".** Maneh adalah penonton (POV orang kedua). Dia hanya punya pola umum (ikut-ikutan, lalu kena batunya), tanpa masa lalu pribadi, supaya siapa pun bisa merasa jadi Maneh.
4. **Callback boleh, ketergantungan tidak.** Running gag (bubur Pak Wowo, konter Kkajhe, Asep yang selalu kena) adalah hadiah untuk penonton lama. Setiap video tetap harus bisa dipahami tanpa menonton video lain, karena aturannya tanpa Part 2.
5. **Arc kecil per video:** di ending, tokoh mendapat ganjaran atau kena batunya (contoh: azab-apantat). **Arc panjang lewat pembalikan pola:** sesekali Jule yang tumbang duluan atau Asep yang menang. Pembalikan ini lucu justru karena polanya sudah dikenal. Jenis arc, takaran, dan ide per tokoh ada di [kepribadian.md](kepribadian.md) bagian 1 dan 6.
6. **Satu desain kanonik per tokoh, disimpan di satu file.** Jangan bangun ulang tokoh di setiap folder video. Variasi (kostum, kantung mata, "hamil", seragam) dibuat sebagai toggle atau shape key di atas model kanonik.
7. **Pagar:** semua tokoh fiktif. Orang nyata cukup tampil sebagai nama atau tulisan, tanpa meniru wajah atau sosoknya. Hantu "baddie" tidak sensual. Tanpa gore, jumpscare, atau makian. Tokoh agama dan eskatologi tidak boleh membawa simbol agama dan harus dibuat lucu atau tidak seram (contoh: Dajjal bocil).

---

## 2. Tokoh seri inti

### Maneh ✅
| | |
|---|---|
| Fungsi | Wakil penonton (VO menyebut "you"; nama tokohnya tetap Maneh). Pelaku setiap aksi di tangga "tapi… → jadi…" |
| Visual | Remaja clay, hoodie, headset. Toggle: kantung mata begadang (`eyebag1/2/3`), seragam sekolah |
| Bentuk lain | **Kepala mangkok mie ayam** (rambut mi, hoodie toska, kolor kotak-kotak). Dipakai di mie-ayam dan ban-stum ("hamil") |
| Kepribadian | Si ikut-ikutan: parnoan tapi tetap ikut, solusinya makin absurd. Tanpa masa lalu pribadi. Lihat [kepribadian.md](kepribadian.md) |
| Aset | Manusia: `video/foto-bertiga/assets/characters_library.blend` (rig dan API pose/ekspresi), versi begadang di `video/begadang-subuh/assets/characters_begadang.blend`. Mie ayam: `video/ketika-maneh-jadi-mie-ayam/assets/mie_ayam_tokoh/CHR_MieAyam.blend`, versi hamil di `video/kalo-maneh-hamil-ban-stum/assets/maneh_hamil/CHR_MieAyam_Hamil.blend` |
| Video | foto-bertiga, begadang-subuh, tidur-duluan, mie-ayam, ban-stum, azab-apantat |

✅ **Diputuskan 20 Des 2026:** **Maneh manusia adalah default.** Maneh mie ayam hanya untuk episode khusus yang ceritanya memang butuh kepala mie ayam (misalnya moral "jadi mie ayam").

### Jule ✅
| | |
|---|---|
| Nama asli | ✅ **Junaedi Lembur** (27 Des 2026). "Jule" adalah singkatannya (Ju + Le). Orang-orang suka mengejeknya dengan kepanjangan plesetan: **"Jujur Lieur"** |
| Penulisan di naskah | ✅ Cukup tulis **"Jule"**. Nama asli dan ejekannya hanya latar tokoh di bible |
| Peran di circle | **Si pemicu.** Yang membisikkan mitos ("katanya yang di tengah mati duluan"), yang bilang "sakali again" padahal sampai subuh, yang minjem charger |
| Visual | Perempuan. ✅ **Default: kerudung** (27 Des 2026). Versi blonde masih ada, lihat baris "Dua versi". Versi pusar: blonde tanpa headset, jepit pink |
| Lelucon tetap | VO menyebut Jule "lelaki", padahal visualnya jelas perempuan. **Disengaja**, ikut keputusan video 2D. Komentar "salah gender" adalah bagian dari leluconnya |
| Kalimat khas | ✅ **"Sakali again."** (bukan "sakali deui"; ejaan pemilik channel, sudah dipakai di begadang). Subtitle: "Sekali lagi." Lihat alternatif di bagian 2a |
| Status | ✅ Anak SMA. Ngeyel, selalu penasaran, masalah mengikuti ke mana pun (sama dengan Asep dan Abel) |
| Jago, tapi… | ✅ Bisa meyakinkan siapa pun, tapi termakan hoax karangannya sendiri |
| Kepribadian | ✅ Sompral dan penantang, tidak bisa berhenti menantang (27 Des 2026). Lihat [kepribadian.md](kepribadian.md) |
| Batasan | Tidak ikut adegan menginap anak laki-laki. Kalau perlu, munculkan lewat video call (sudah dipakai di tidur-duluan) |
| Aset | Blonde: `CHR_jule` di library (sumber `video/begadang-subuh/assets/characters_begadang.blend`). Kerudung: `CHR_jule_kerudung` di library (sumber `video/foto-bertiga/assets/characters_library.blend`, prefix `JULEK`). Versi pusar: `video/jule-ngecas-pusar/assets/chr_jule/CHR_Jule_Pusar.blend` (`glow`, `sein_L/R`). Versi batu nisan (turunan versi pusar: marmer, ukiran kening, air terjun, lumut, ekor dugong): `video/jule-nyemil-batu-nisan/assets/chr_jule/CHR_Jule_Nisan.blend` |
| Dua versi | ✅ **Kerudung** (khimar krem, rok biru muda; `CHR_jule_kerudung`, prefix `JULEK`): **default semua video baru**, apa pun latarnya (27 Des 2026). **Blonde** (rambut pirang terurai, hoodie lilac, headset; `CHR_jule`, prefix `JULE`): versi video lama sejak begadang, dipakai lagi hanya kalau pemilik channel memintanya. Satu video memakai satu versi saja |
| Video | foto-bertiga, begadang-subuh, jule-ngecas-pusar, azab-apantat, tidur-duluan (video call) |

### Asep Stum ✅
| | |
|---|---|
| Peran di circle | **Si tukang beres yang bawa masalah** ✅ (27 Des 2026). Masalah kecil jadi jauh lebih besar begitu dia turun tangan, dan dia juga yang paling sering kena: dicoret spidol, puser dicolok kabel, matanya jadi lampu sein, jadi korban "apantat" |
| Visual | Remaja clay, kaus biru, rambut jabrik |
| Status | ✅ Anak SMA. Ngeyel, selalu penasaran, masalah mengikuti ke mana pun |
| Jago, tapi… | ✅ Bisa membetulkan barang apa pun, tapi selalu sisa satu baut yang jadi masalah berikutnya |
| Kepribadian | ✅ Gegabah, penantang, teledor, pembawa masalah; solusinya selalu memperparah (27 Des 2026). Bukan streamer. Tidak pendendam 📝. Sering jadi tuan rumah dan pemegang spidol. Lihat [kepribadian.md](kepribadian.md) |
| Kalimat khas | 📝 lihat alternatif di bagian 2a |
| Aset | `video/tidur-duluan/assets/characters_tidur.blend` (ekspresi `tidur`, `kosong`, toggle coretan spidol) |
| Video | tidur-duluan, jule-ngecas-pusar, azab-apantat |

### Abel Gehu ✅ / ⚠️
| | |
|---|---|
| Peran di circle | **Si tidur duluan.** Tumbang jam sembilan, bisa tidur di mana saja |
| Ciri khas | ✅ **Aturan tetap (20 Des 2026): kalau Abel ada di video, kalimat Mandarin random absurd (sebelum 30 Des 2026: Arab) keluar dari igauannya** (setengah tidur, lalu tidur lagi). Kalimat itu jadi punya alasan muncul tanpa terasa tempelan. Kalau Abel tidak tampil, kalimat Mandarin boleh diucapkan tokoh lain, tetap dengan jarak dari beat INNAMAA |
| Status | ✅ Anak SMA. Ngeyel, selalu penasaran, masalah mengikuti ke mana pun |
| Jago, tapi… | ✅ Bisa apa saja saat tidur, tapi begitu bangun tidak becus dan tidak ingat apa-apa |
| Kepribadian | ✅ Penakut heboh; selalu benar tapi tidak pernah didengar (27 Des 2026). Gehunya lebih berani daripada dia 📝. Lihat [kepribadian.md](kepribadian.md) |
| Video | tidur-duluan, ban-stum, jule-ngecas-pusar (tokoh utama v3), azab-apantat |

⚠️ **Ada 3 versi visual. Pilih satu kanonik:**
Perbandingan: `Assets/dokumen/karakter/img/abel_3_versi.png`.

1. Cowok clay berkaus peach polos, celana abu-abu (gaya yang sama dengan Maneh dan Asep di tidur-duluan), di `video/tidur-duluan/assets/characters_tidur.blend`
2. Gehu hidup berambut toge, di `video/kalo-maneh-hamil-ban-stum/assets/gehu_toge/SET_PohonToge_AbelGehu.blend`
3. **v2 (19 Des):** cowok remaja clay ±1,62 m, kaos kuning gehu dengan pita coklat, bordir toge, cargo selutut, sandal jepit, memegang gehu hidup (versi 2) di tangan kanan, di `video/kalo-maneh-hamil-ban-stum/assets/abel/CHR_Abel.blend`

✅ **Diputuskan 20 Des 2026: versi 3 adalah kanonik.** Abel Gehu = cowok berkaos kuning gehu yang selalu membawa gehu hidup (versi 2) di tangan kanan. Versi 1 dipensiunkan; versi 2 tetap dipakai sebagai gehu peliharaan Abel, bukan tokoh tersendiri. Catatan: gayanya lebih detail dari Maneh/Asep, jadi samakan pencahayaan dan skala saat tampil bersama.

### Deyan Bonteng 📝
Dibuat 22 Des 2026, belum dipakai di video. ✅ Dari pemilik channel: nama, **mahasiswa yang sedang KKN**, badan **gendut banget**, sifat **super kikir banget**. Sisanya usulan Claude.

| | |
|---|---|
| Peran di circle | ✅ **Si kikir**, mahasiswa KKN dan **streamer tidak laku** yang memaksa orang donate (24 Des 2026). Tiap posko/tongkrongan punya satu yang selalu punya alasan saat ditagih patungan |
| Visual | Cowok clay bertubuh paling besar di circle (±1,85 m sampai ujung sulur). Kaus motif kulit bonteng yang ketat di perut, jas almamater biru bertulisan "KKN" yang tidak bisa dikancing, kartu KKN, celana digulung, sandal jepit, rambut disibak bando, satu helai ikal seperti sulur |
| Ciri visual (1) | 📝 Dompet dirantai dan digembok, selalu dipegang. Tanda pengenal tambahan: dua irisan bonteng di dahi (`masker`), sisa lalap warung yang dia pakai ulang jadi masker |
| Kepribadian | 📝 Dulu paling royal, jadi kikir setelah nalangin patungan yang tidak pernah dibayar; pelit uang, royal tenaga. Lihat [kepribadian.md](kepribadian.md) |
| Kebiasaan (1) | 📝 Menghindari patungan dengan alasan yang makin absurd: "besok ya", dompet hilang, sampai pura-pura tidur dengan bonteng di mata |
| Kalimat khas (1) | 📝 **"Pake duit you heula."** Subtitle: "Pakai uang kamu dulu." |
| Batasan | Leluconnya soal kikirnya, bukan menghina badannya. Kikirnya tidak dikaitkan dengan suku atau daerah. Almamater tanpa nama atau logo kampus asli. Bonteng tidak jadi lelucon jorok |
| Aset | `Assets/characters/deyan_bonteng/CHR_Deyan_Bonteng.blend`, QA `tools/karakter/render_deyan_qa.py`, gambar `Assets/characters/deyan_bonteng/contact.png` |
| Kontrol `DEYAN_Root` | `blink` (default .25), `smile`, `mouth_open`, `brow_up`, `look_x/y`, `masker` (0 di dahi, 1 di mata), `hp` dan `dompet` (1 tampil, 0 sembunyi; sembunyikan dompet di pose selain Dompet) |
| Pose | `DEYAN_POSE_Dompet` (default, dompet digembok + HP), `DEYAN_POSE_Pamer` (layar chat "iuran mana?" / "besok ya" / "dompet hilang" ke kamera), `DEYAN_POSE_Rebahan` (telentang di lantai; tambah `masker` = pura-pura tidur saat ditagih), `DEYAN_POSE_Netral` |

### Indung (ibu Maneh) ✅
| | |
|---|---|
| Peran | Sumber twist "ternyata ibumu" dan yang ngomel. Tangan di pinggang, muncul di jendela atau pintu |
| Kepribadian | Omelannya adalah cara dia bilang khawatir 📝. Lihat [kepribadian.md](kepribadian.md) |
| Aset | `video/foto-bertiga/assets/characters_library.blend` |
| Video | foto-bertiga |

---

## 2a. Kalimat khas: alternatif dari `Assets/dokumen/kamus-dihijiin.md`

Kalimat khas = kalimat pendek (2–4 kata) yang selalu keluar dari mulut tokoh itu, sampai penonton bisa menebaknya. Ditulis di VO dengan gaya dihijiin; subtitle tetap bahasa Indonesia. Jangan dipakai di setiap video; cukup saat perannya muncul.

### Jule (si pemicu)
| VO | Subtitle | Kapan dipakai | Asal di kamus | Status |
|---|---|---|---|---|
| **Sakali again.** | Sekali lagi. | Mabar, begadang, scroll: tanda kekacauan dimulai | "again (sakali again)" 🟡 begadang | ✅ dipilih |
| Sakali again, tangung. | Sekali lagi, tanggung. | Versi panjang saat dia menahan orang pulang/tidur | "tangung" 🟡 begadang | 🟡 |
| Hiji deui, atuh. | Satu lagi, dong. | Variasi supaya tidak monoton | "Hiji deui, atuh. Tanggung." (bagian 3) | 🟡 |
| Kacenah… | Katanya… | Pembuka mitos/bisikan (peran Jule di foto bertiga) | kata gabungan pola A: kata**nya** + ce**nah** | 🧪 usulan baru |

Saran: "Sakali again." sebagai kalimat tetap, "Kacenah…" untuk saat Jule membawa mitos. Dua kalimat ini menutup dua sisi perannya (memancing begadang dan memancing parno).

### Asep Stum (si tukang beres)
| VO | Subtitle | Kapan dipakai | Asal di kamus | Status |
|---|---|---|---|---|
| **Tenang, ku aing.** | Tenang, biar aku. | Tepat sebelum dia memperparah keadaan | "aing" + "ku" | 🧪 usulan baru |
| **Kenaha aing deui?** | Kenapa aku lagi? | Saat dia kena akibatnya sendiri (dicoret, dicolok, kena prank) | "kenaha" ✅ viral di komentar + "aing" + "deui" | 🧪 usulan utama |
| Apa? | Apa? | Jawaban datar, telat sadar | sudah dipakai di azab-apantat | 🟡 |
| Teu apa-apa… | Nggak apa-apa… | Bilang gapapa padahal jelas kenapa-kenapa (ironi) | "teu apa-apa" 🟡 | 🧪 |
| Pusieur. | Pusing. | Reaksi satu kata setelah kejadian absurd | "pusieur" 🧪 | 🧪 |

Saran: **"Kenaha aing deui?"**. Kalimat ini memakai kata yang sudah terbukti viral (kenaha), lucu karena jawabannya selalu gara-gara dia sendiri, dan cocok sebagai punchline penutup tiap kali Asep kena. "Apa?" tetap dipakai sebagai jawaban datar sehari-hari.

Kalau kalimat dipakai di video, ubah statusnya di tabel ini dan di kamus (kalimat baru masuk ke `Assets/dokumen/kamus-dihijiin.md` dengan status 🧪).

---

## 3. Tokoh pendukung berulang

Want, need, dan cacat Pak Wowo, Sundel, Kunti, dan Kuyang ada di [kepribadian.md](kepribadian.md) bagian 3.

| Tokoh | Peran / gag | Aset | Catatan |
|---|---|---|---|
| **Pak Wowo** | Penjual bubur galak. Marah memuncak lalu badannya berubah jadi masjid bertoa. Gag: "bubur lemu punya Pak Wowo", Pak Wowo sunatan | `video/ketika-maneh-jadi-mie-ayam/assets/pak_wowo/CHR_PakWowo.blend` (`docs/PAK_WOWO_DESIGN.md`) | Fiktif, jangan diarahkan mirip orang nyata. Masuk `POSE_Tegak` sebelum `jadi_masjid` |
| **Kkajhe** | Nama petinju Indonesia, dipakai sebagai lelucon nama ("kapasitas Kkajhe", "konter pulsa listrik Thor milik Kkajhe") | `video/kalo-maneh-hamil-ban-stum/assets/kkajhe/CHR_Kkajhe_Doom.blend` | Ejaan **Kkajhe**. Orang nyata, jadi cukup tampil sebagai nama atau tulisan dan kostum generik, tanpa meniru wajah atau sosoknya |
| **Sundel Baddie** | Hantu bergaya baddie tapi tetap seram (melati, helm bogo, senyum creepy) | ✅ **Default: v2** (streetwear, lubang tembus), `video/kalo-maneh-hamil-ban-stum/assets/sundel_baddie_v2/CHR_Sundel_Baddie.blend`. v1 (`video/ketika-maneh-jadi-mie-ayam/assets/sundel_baddie/`) hanya arsip episode mie ayam | Tidak sensual |
| **Kunti Baddie** | Kuntilanak dengan outfit paling niat se-tongkrongan arwah. Palet monokrom mutiara, ketawa "hihihi" | `video/ketika-maneh-jadi-mie-ayam/assets/kunti_baddie/CHR_Kunti_Baddie.blend` | Palet sengaja dibedakan dari Sundel |
| **Kuyang Introvert** 📝 | Kuyang (kepala terbang) yang tetap pakai tudung hoodie walau tanpa badan, headset, poni nutup mata kanan, mata sayu. Ususnya megang HP. Gag: hantu yang malas keluar, mending scroll. **Sifat baru 30 Des 2026** ✅: tenang, gelap, jujur, tidak pernah mengaku peduli ([kepribadian.md](kepribadian.md) bagian 3) | `Assets/characters/kuyang_introvert/CHR_Kuyang_Introvert.blend` (dibuat 21 Des 2026; build `tools/karakter/build_kuyang_introvert.py`, QA `tools/karakter/render_kuyang_qa.py`) | Kontrol `KUYANG_Root`: `blink` (default .4 sayu), `look_x/y`, `awkward`, `sweat`, `glow` (organ menyala). Pose `KUYANG_POSE_MainHP` (default), `KUYANG_POSE_Netral`, `KUYANG_POSE_Sembunyi`. Organ clay pastel tanpa darah. Sudah di `CHR_Seri.blend` (21 Des 2026), belum dipakai di video. Kepalanya lebih kecil dari kepala tokoh chibi lain; skala saat tampil bersama. Naskah lama dihapus 26 Des 2026, menunggu dibuat ulang; jangan ditampilkan lucu sebelum titik balik (fase 3 dari empat fase, 26 Des 2026). Badannya hanya gundukan selimut + hoodie. Hubungan dengan trio 📝: [`cerita_dan_universe.md`](../../../naskah/kuyang-introvert/cerita_dan_universe.md) |
| **Jurig Beringin** 📝 | Sosok akar beringin ±3,1 m bermata kosong; melongo ke korban, mau ngemukbang trio, lalu pergi sambil tersinggung ("Aduan…") | `video/tahun-baru-beringin/assets/chr_jurig/CHR_JurigBeringin.blend` (dibuat 28 Des 2026) | Kontrol `JURIG_Root`: `kobar` (api di badan), `bangkit`, `melongo`, `mukbang`, `mata`, `alis`. Belum di `CHR_Seri.blend` |
| **Pak Guru / Guru BK** | Korban kilas, otoritas sekolah | `video/kalo-maneh-hamil-ban-stum/assets/guru_bk/CHR_GuruBK.blend` (bisa juga turunan PNS Streamer) | |
| **Mang Ujang** | Penjaga sekolah | belum ada aset (dicatat di azab-apantat) | |
| **Dajjal bocil** | Anak SD kartun bermata satu yang mendorong ban stum | `video/kalo-maneh-hamil-ban-stum/assets/dajjal_bocil/CHR_Dajjal_Bocil.blend` | Tanpa tulisan atau simbol agama. Wajah lucu, mata coklat biasa |

### Tokoh satu episode (bisa dipakai cameo)
Dari mie ayam (`video/ketika-maneh-jadi-mie-ayam/docs/*_DESIGN.md`): Kipas Scroll TikTok, PNS Streamer, Badai Cicilan, Guling Pembersih WC, Ramen KTP, Risoles Skuter. Lainnya: Ujang, Dadan, dan penjaga vila (cerita vila), Teman3 (foto-bertiga).

Ide cameo 📝: Kipas yang masuk angin atau PNS Streamer muncul sekilas di latar video lain. Ini hadiah untuk penonton lama tanpa mengganggu cerita.

---

## 4. Aturan casting per cerita

| Situasi cerita | Tokoh yang cocok | Hindari |
|---|---|---|
| Menginap / kamar anak cowok | Maneh, Asep Stum, Abel Gehu | Jule fisik (pakai video call) |
| Mabar / begadang / HP | Maneh, Jule | |
| KKN, posko, patungan, nagih utang 📝 | Deyan Bonteng (si kikir) | |
| Streaming, donate, live sepi | Deyan Bonteng (satu-satunya streamer) | Deyan meminta donate ke penonton TikTok (melanggar aturan tanpa CTA) |
| Sekolah | Semua tokoh inti + Pak Guru / Mang Ujang | |
| Foto, mitos, bisikan | Jule sebagai pemicu, Maneh sebagai yang parno | |
| Twist "ternyata…" di akhir | Indung, Pak Wowo | |
| Hantu "baddie" | Sundel atau Kunti, maksimal satu per video 📝 | Dua-duanya bersamaan, kecuali di cerita tongkrongan arwah |

Pemicu share implisit (60–80% durasi): pakai tokoh yang perannya paling dikenali untuk topik itu. Contoh: "tiap circle pasti punya satu yang siga si Jule".

---

## 5. Keputusan

Sudah diputuskan (20 Des 2026):
- Maneh manusia sebagai default, Maneh mie ayam untuk episode khusus.
- Sundel Baddie default: v2.
- Kalimat random selalu dari igauan Abel kalau Abel tampil (bahasa Mandarin sejak 30 Des 2026, sebelumnya Arab).
- Jule punya dua versi di library: blonde (`CHR_jule`) dan kerudung (`CHR_jule_kerudung`, prefix `JULEK`).
- Abel Gehu kanonik: versi 3 (kaos gehu + gehu hidup di tangan).
- Semua tokoh kanonik disatukan ke satu library `Assets/characters/CHR_Seri.blend`, dan video baru mengambil tokoh dari sana, bukan dari folder video lama.

Sudah diputuskan (24 Des 2026):
- Jule, Asep Stum, dan Abel Gehu adalah anak SMA: sangat ngeyel, selalu penasaran, dan masalah mengikuti mereka ke mana pun.
- Keahlian dan cacat unik trio ("jago, tapi…"): Jule termakan hoax sendiri, Asep selalu sisa satu baut, Abel becus hanya saat tidur.
- Deyan Bonteng adalah mahasiswa sekaligus streamer tidak laku: selalu kikir, juga saat ada yang donate, dan memaksa orang donate.

Sudah diputuskan (27 Des 2026):
- Asep Stum bukan streamer; itu peran Deyan. Asep gegabah, penantang, teledor, dan pembawa masalah yang membuat masalah jauh lebih besar.
- Jule dan Asep Stum **tanpa gigi** (29 Des 2026): objek `*_Teeth_Ketawa` dihapus dari library dan file sumbernya, karena giginya melayang di atas bibir saat ekspresi `ketawa`. Jangan ditambahkan lagi. Pengecualian: versi batu nisan, yang gigi rontoknya bagian dari cerita.
- Nama asli Jule: Junaedi Lembur, sering diejek "Jujur Lieur". Di naskah tetap ditulis "Jule" saja.
- Aset Jule untuk video baru: versi **kerudung** (`CHR_jule_kerudung`, prefix `JULEK`), bukan blonde.

Masih terbuka:
1. Kalimat khas Jule sudah dipilih: **"Sakali again."** Masih terbuka: kalimat kedua Jule untuk mitos ("Kacenah…"?) dan kalimat khas Asep Stum ("Kenaha aing deui?"?). Lihat bagian 2a.
2. Kalimat khas Deyan Bonteng ("Pake duit you heula."): usulan, menunggu persetujuan. Perannya sebagai mahasiswa KKN yang super kikir sudah diputuskan 22 Des 2026.
3. Kepribadian baru semua tokoh (24 Des 2026) di [kepribadian.md](kepribadian.md): want/need, luka, keyakinan keliru, garis batas, dan rahasia bertanda 📝, menunggu persetujuan.

## 6. Cara mengukur
Setelah video tayang, catat di file `Assets/dokumen/learnings/` yang baru:
- Komentar yang menyebut nama tokoh ("Asep lagi wkwk", "Jule itu gue banget")
- Share dan save per video, dibandingkan dengan tokoh yang tampil
- Potongan sound yang dipakai orang (kalimat tokoh mana)

Tokoh yang sering disebut di komentar layak diberi peran lebih besar. Tokoh yang tidak pernah disebut cukup jadi cameo.
