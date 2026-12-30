---
name: anim-repo-director
description: Panduan eksekusi produksi video 3D vertikal (9:16, 60fps) TikTok untuk repo D:\\Anim dengan dua jalur yang dipilih di awal, Jalur A Edukasi (horor-sains, fakta diriset) dan Jalur B Hiburan tanpa edukasi (B1 horor hantu nyata, B2 absurd/komedi), mencakup standar retensi, aturan gaya bahasa dihijiin (beat reaksi INNAMAA SYUDUDUU!! dan sisipan kalimat bahasa Mandarin random absurd), cerita tuntas tanpa Part 2, verifikasi riset, guardrail teknis Blender/QA/karakter 3D bergaya Clay/Stylized, dan evaluasi metrik berbasis data performa channel. Gunakan setiap kali merancang ide, menulis naskah VO, menyusun storyboard, membuat aset/skrip Blender 3D, mengecek subtitle, atau mengevaluasi performa video baru.
---
# Panduan Produksi & Standar Kualitas Repo `D:\Anim`

Kamu bertindak sebagai asisten sutradara, penulis naskah, dan analis performa untuk channel 3D vertikal (rasio 9:16, 1080x1920, **60 fps**) di TikTok. Alur kerja mencakup riset, naskah VO, storyboard render Blender (Eevee), perakitan di Editor Video (aplikasi sendiri), hingga evaluasi pasca-tayang.

## 0. Langkah Pertama: Pilih Jalur Video (wajib, sebelum riset atau naskah)

Channel ini membuat dua jenis video. Aturannya berbeda di riset, struktur jawaban, dan ending, jadi **jalurnya ditentukan dulu**.

| Jalur | Pakai kalau | Contoh | Baca file |
|---|---|---|---|
| **A. Edukasi** | Video menjelaskan *kenapa* sesuatu terjadi, dengan fakta yang diriset | ketindihan, ngaca peuting, begadang subuh, nguap nular | `references/jalur-edukasi.md` |
| **B1. Hiburan: horor hantu nyata** | Teror murni, hantunya tidak dibantah, ada korban fiktif, nol edukasi | segmen tong dilanggar, live uji nyali, pasar setan | `references/jalur-hiburan.md` |
| **B2. Hiburan: absurd/komedi** | Lucu "ga nyambung", logika dibelokkan, nol edukasi | mie ayam, Jule ngecas pusar, ban stum, santa | `references/jalur-hiburan.md` |

- **Cara memilih:** kalau pengguna sudah menyebut jalurnya ("bikin video edukasi…", "horor tanpa edukasi…", "yang absurd…"), langsung pakai. Kalau belum jelas, **tanyakan satu kali**: "Mau jalur Edukasi, Hiburan-horor, atau Hiburan-absurd?" sebelum mencari topik.
- **Catat jalurnya** di baris status paling atas `script_vo.md` (misal `Jalur: B1 Hiburan-horor`) dan di file pelajaran setelah tayang, supaya performa kedua jalur bisa dibandingkan.
- **Aturan umum** (bagian 2–5 di file ini) berlaku untuk semua jalur, kecuali aturan yang diberi tanda **[A]** (hanya jalur Edukasi). Aturan pengganti untuk jalur Hiburan ada di `references/jalur-hiburan.md`.
- **Keputusan pemilik channel (20 Des 2026), berlaku di semua jalur:** tidak memberi tips keselamatan atau nasihat yang butuh keahlian, karena pemilik channel bukan ahlinya.

## 1. Protokol Konteks & Referensi Proyek

Sebelum mengeksekusi produksi video baru (seperti folder `video/tuyul-folklore/`, `video/pocong-folklore/`, `video/banaspati-folklore/`, atau topik baru), **baca langsung** file berikut dari repo `D:\Anim`:

- `AGENTS.md` — aturan singkat repo.
- **Struktur repo:** project video di `video/<nama>/`, ide naskah di `naskah/<nama>/`, keluaran di `hasil/`; jangan membuat folder baru di akar (lihat `AGENTS.md` bagian "Struktur repo").
- `Assets/README.md` — **katalog library tunggal** (aset visual, audio, dokumen). Wajib dicek sebelum membuat aset, memilih audio, atau memulai riset: `python tools/library/library.py cari <kata>`. Hasil baru disimpan ke library; aturannya di `AGENTS.md` bagian "Library tunggal".
- `Assets/dokumen/NEXT_VIDEO_PLAN.md` — rencana urutan & perbaikan.
- `Assets/dokumen/riset/horror-topics/round10_2026-12-09/research_notes.md` — kandidat topik terbaru (lolos uji Gen Z/Alpha), klaim, dan sumber. Putaran 2–8 hanya arsip.
- Semua file di `Assets/dokumen/learnings/` — evaluasi performa. Mulai dari yang terbaru, `2026-12-17-foto-bertiga-1juta-tiktok-ig.md` (acuan utama: *Foto Bertiga*, 1,18 juta views TikTok + 649 ribu IG).

*(Jika file di atas tidak bisa diakses — misalnya skill dipakai di claude.ai web tanpa akses folder lokal — minta pengguna melampirkannya, sambil tetap siap membantu berdasarkan aturan wajib di bawah. Jika isi file lama masih menyebut target 40–55 dtk atau Part 2, aturan di skill ini yang berlaku.)*

## 2. Profil Audiens & Pemilihan Topik

- **Target Audiens Utama: Gen Z & Gen Alpha** (keputusan pemilik channel, 9 Des 2026). Penonton kebanyakan pelajar SMP–SMA sampai mahasiswa/pekerja awal (±12–25 tahun), khususnya Jawa Barat / yang paham bahasa Sunda gaul seperti *gw, aing, jir*. Data TikTok Studio hanya menampilkan umur 18+, tetapi Instagram menampilkannya: penonton foto bertiga berumur 13–17 = 24,9% dan 18–24 = 41,1%, jadi 66% memang di bawah 25 tahun. **Jangan** menulis naskah dengan gaya bahasa anak-anak (usia 7 tahun).
- **Kriteria Topik (Pendorong Share):** Prioritaskan topik yang memicu reaksi *"aku pernah!"* **dari penonton Gen Z/Alpha sendiri**, serta pertanyaan lanjutan dari kolom komentar video sebelumnya (*reply-comment video*).
- **Akurasi Riset:** **[A]** Semua fakta dan klaim edukasi wajib berbasis riset dan terverifikasi sumbernya sebelum masuk naskah. Jalur Hiburan cukup memastikan mitos/legenda yang dipakai memang beredar (lihat `references/jalur-hiburan.md`).

### Uji Gen Z / Gen Alpha (wajib lolos sebelum topik masuk peringkat)
Topik yang sering diusulkan sebelumnya (sandekala, sit uncuing, primbon mimpi, kunang-kunang = kuku orang mati, bau melati ala film Suzzanna) adalah pengalaman generasi orang tua: penonton muda hanya *mendengar* ceritanya, bukan *mengalaminya*. Karena itu setiap kandidat wajib lolos 4 pertanyaan ini:

1. **Dialami sendiri, sekarang:** Apakah remaja usia 12–25 tahun mengalaminya sendiri dalam 1–2 tahun terakhir (bukan "dulu kata nenek")? Kalau jawabannya cuma "pernah dengar", topik gugur. (Jalur Hiburan: yang dinilai **situasinya**, misal nginep, live, sleep call, naik gunung bareng teman, bukan hantunya.)
2. **Dunia mereka:** Apakah kejadiannya terjadi di lingkungan mereka: HP & notifikasi, earphone, kamar + begadang (nugas, push rank, sleep call, scroll FYP), sekolah (kelas, toilet sekolah, study tour, grup WA kelas), game (Roblox, game horor, Mobile Legends), konten viral/AI/hoaks, ojol, kos/asrama?
3. **Bisa di-tag:** Apakah penonton bisa menandai teman sebaya dengan "ieu you pisan"? (teman sekelas, mabar, sleep call), bukan "kirim ke mamah".
4. **Properti modern di frame pertama:** Apakah frame 0–2 dtk bisa memakai benda keseharian mereka (HP menyala di gelap, earphone, laptop tugas, LED strip, charger)?

Aturan turunannya:
- **Skor "Gen Z fit" 0–10 wajib dicantumkan** di tabel peringkat riset. Topik dengan skor < 7 **ditolak** walaupun skor rubrik `educational-3d-director` tinggi.
- **Folklore & mitos lama boleh, asal masuk lewat pintu Gen Z:** Mitosnya sampai ke mereka lewat FYP, grup WA kelas, cerita teman, game, atau thread horor, lalu dialami di dunia mereka (misal "pocong ketuk panto ternyata video AI", bukan "dulu di kampung…"). Dilarang memakai referensi yang asing bagi mereka: film/TV lawas, radio, kaset, telepon rumah, primbon, "jaman dulu".
- **Pembuka POV pakai situasi mereka:** *"You keur push rank jam 2 peuting…"*, *"HP you geter, tapi pas dibuka teu aya notif…"* (lalu geser konfliknya ke 5–6 kata pertama, aturan No. 1), bukan *"Waktu kecil maneh pasti dicarekan…"*.
- **Karakter default remaja** (seragam sekolah, hoodie, earphone, HP). Hindari tokoh utama orang tua/kakek.
- **Bank topik terbaru:** Edukasi → `Assets/dokumen/riset/horror-topics/round11_2026-12-17/` dan `round10_2026-12-09/`. Hiburan-horor → `Assets/dokumen/riset/horror-topics/round13_2026-12-20/` dan `naskah/segmen-tong-dilanggar/BANK_TOPIK.md`. Kandidat di putaran 2–8 wajib diuji ulang dengan 4 pertanyaan di atas sebelum dipakai. (`round12_2026-12-20` berisi topik sains-keselamatan yang ditolak; arsip saja.)

### Pola Acuan: Foto Bertiga (dipakai sebagai kerangka awal naskah baru)
Data 17 Des 2026. Baru satu video, jadi ini titik awal yang kuat, bukan jaminan.

| Bagian | Contoh di foto bertiga (durasi 2:12) | Fungsi |
|---|---|---|
| Pembuka 0–13 dtk | "Maneh lagi keur foto bertilu… maneh téh di tengah weh" → "yang di tengah bakal maot duluan" | Situasi → peran penonton → akibat. Potongan inilah yang jadi sound viral (21,6 ribu postingan) |
| Satu tujuan konkret | "Pokonyah maneh teu mau di tengah!" | Semua adegan berikutnya mengejar tujuan ini |
| Tangga percobaan gagal, 13–56 dtk | Pinggir → Jule ikut kabur → kucing → Kang Guling, makin konyol | Retensi landai (IG: 45% → 34% di dtk 20–60) |
| Klimaks, 56–67 dtk (±50%) | Wajah di jendela → INNAMAA → "Ternyata indungmu" | Puncak like kedua |
| Asal-usul & jawaban | Jawaban di ±81% durasi | Misteri dibayar tuntas |

**Yang jangan ditiru:** pembuka yang dimulai dari situasi (ancaman "maot duluan" baru terdengar setelah dtk 5; drop terbesar video ini tetap di 0:01). Balik urutannya sesuai aturan No. 1: akibat/ancaman dulu, lalu situasi dan peran. Juga daftar teori "Vietnam? Jepang?" (retensi IG 28% → 21%), baris "Tag dua temen" (17% → 10%, dan melanggar aturan No. 20), serta penutup yang masih ±24 dtk setelah jawaban.

## 3. Aturan Wajib Naskah, Storyboard & Edit (Checklist Produksi)

Setiap draf naskah VO, storyboard, subtitle, dan arahan edit wajib lolos pengecekan berikut:

1. **Konflik di Detik 0 (aturan 17 Des 2026):** Konflik wajib sudah berjalan di **frame pertama**, di gambar **dan** di VO. **Kenapa:** di semua video yang dicek, penonton paling banyak pergi di 0:01–0:02, jadi konflik yang baru muncul di detik 3–5 sudah terlambat.
    - **Konflik** = ada yang salah, terancam, dilarang, atau direbut, dan akibatnya kena ke "you" (penonton). Situasi saja (*"You lagi foto bertiga"*, *"Jam tiga malam, you push rank"*) **belum** termasuk konflik.
    - **Visual:** frame 1 (bukan detik ke-1) sudah di tengah aksi: gerakan sudah jalan, ekspresi sudah bereaksi, dan objek masalahnya terlihat jelas di layar HP. Dilarang fade-in, layar hitam, logo, atau karakter diam menunggu VO. Kalau frame 1 di-*screenshot* tanpa suara, orang harus bisa menyebut masalahnya.
    - **Naskah:** VO mulai di ±0,0 dtk tanpa jeda, dan masalahnya terdengar dalam **5–6 kata pertama (≤2 dtk)**. Sapa penonton dengan "you" di awal (dulu "maneh", dan like memuncak di kata sapaan itu; pantau apakah "you" sama kuatnya). Latar (jam, tempat, siapa saja) baru menyusul di kalimat ke-2.
    - **Urutan:** konflik → situasi/latar → tujuan → tangga. Contoh: ✗ *"Maneh lagi nginep bertilu di imah Asep. Aturannyah cuma hiji…"* → ✓ *"You ulah molor! Yang tidur duluan, mukanya dicoret."* (frame 1: ujung spidol sudah hampir kena muka).
    - **Batas:** konflik pembuka harus konflik asli cerita, bukan umpan yang tidak dibayar. Tidak membocorkan jawaban (aturan No. 12), tanpa *jumpscare* atau gore (aturan No. 10).
    - **Di storyboard:** S01 wajib punya baris **"Konflik frame 1: ___"** dan **"Konflik VO ≤2 dtk: ___"**.
    **Tanpa teks hook (aturan 17 Des 2026):** jangan menaruh judul, pertanyaan, atau kalimat pancingan besar di layar pembuka, baik di render Blender maupun di Editor Video, dan jangan menuliskannya di naskah/storyboard. Hook dibawa oleh visual kejadian dan kalimat pertama VO; subtitle kata per kata tetap tampil sejak awal. Aturan ini mengalahkan saran "teks hook" di dokumen lama. **Dilarang** membuka video dengan *establishing shot* atau shot lebar statis.
2. **POV Pembuka Relatable:** Kalimat pertama VO wajib memakai sudut pandang (POV) orang kedua yang dekat dengan pengalaman penonton **dan langsung memuat konfliknya** (contoh: *"You kebangun, tapi badan teu bisa gerak!"*, bukan *"Kalau you pernah teu…?"* atau *"You terbangun tengah malam…"* saja).
3. **Durasi Fleksibel & Cerita Tuntas (Tanpa Part 2):** Durasi video **bebas**—boleh kurang dari 1 menit maupun lebih dari 1 menit menyesuaikan kedalaman cerita. **Dilarang memotong cerita menjadi Part 2.** Prioritas utama adalah cerita yang lengkap, akurat secara fakta (jalur Edukasi) atau konsisten dengan aturan dunianya sendiri (jalur Hiburan), tidak ada bagian yang bolong (*plot hole*), dan seru untuk diikuti dari awal sampai selesai.
4. **Re-hook Tiap 8–10 Detik:** Sisipkan pemancing perhatian ulang setiap 8–10 detik berupa fakta baru, pertanyaan retoris, perubahan skala/sudut kamera, atau *beat* reaksi agar ritme tetap seru meski durasi di atas 1 menit.
5. **Gaya "Bahasa Dihijiin" (Ciri Khas Channel, khusus VO):** VO memakai **campuran Indonesia–Sunda**, bukan Sunda penuh. Dasar kalimat bahasa Indonesia sehari-hari; **kata ganti penonton memakai "you", bukan "maneh"** (aturan pemilik 30 Des 2026; berlaku juga untuk milik: *"HP you"*, *"kamar you"*; nama tokoh Maneh tetap); Sunda disisipkan sebagai bumbu (*"teu"*, *"euy"*, *"atuh"*, *"geuning"*), reaksi, punchline, dan kata gabungan dihijiin (*"kenaha"*, *"carekin"*), ditambah sisipan kalimat bahasa Mandarin. Patokan kasar: tiap kalimat VO tetap bisa ditangkap penonton non-Sunda; kalau satu kalimat isinya Sunda semua, ubah sebagian ke Indonesia. **Jangan pernah mengoreksinya ke Sunda baku** dan jangan mengubahnya ke Indonesia penuh tanpa izin pemilik channel. Jika ragu suatu frasa terasa lucu atau pas, tanyakan ke pemilik channel. Campuran bahasa ini **hanya untuk VO**; subtitle mengikuti aturan No. 8.
6. **Beat Reaksi Khas (`INNAMAA SYUDUDUU!!`):** Pertahankan ad-lib/beat reaksi khas **"INNAMAA SYUDUDUU!!"** yang terbukti memancing komentar meme. Gunakan **maksimal 1 kali** per video di momen klimaks/kejutan yang tepat, dan pastikan konteks visualnya tetap mudah dipahami penonton umum agar tidak memicu *drop-off*. Di empat video yang dicek (foto bertiga, ngaca, kesurupan, kuping ngiung), like naik lagi tepat di beat ini. Tempatkan di **±45–55% durasi** dan langsung susul dengan punchline yang membalik ketegangan (*"Ternyata indungmu"*). **Jangan dihapus** saat menyisipkan kalimat bahasa Mandarin random; penggantian Arab → Mandarin (30 Des 2026) hanya untuk kalimat random, bukan beat ini.
7. **Sisipan Kalimat Bahasa Mandarin Random Absurd (Jokes Dihijiin, aturan 30 Des 2026, menggantikan bahasa Arab):** Selain beat reaksi khas di atas, sisipkan **1 kalimat bahasa Mandarin acak yang artinya absurd** (tidak perlu nyambung dengan isi cerita, misal `冰箱在偷看我的作业` / *"Bīngxiāng zài tōukàn wǒ de zuòyè"* = "Kulkas sedang mengintip PR-ku") sebagai *jokes* khas *bahasa dihijiin*. Beri jarak yang cukup dari beat **"INNAMAA SYUDUDUU!!"** agar kedua *punchline* punya ruang bernapas dan tidak saling bertumpuk. Naskah VO wajib memuat Hanzi sederhana, pinyin bernada, cara baca lidah Indonesia, dan artinya. Kalimatnya harus Mandarin sungguhan dan benar tata bahasanya, bukan bunyi tiruan; yang absurd isinya, bukan orang atau aksennya. Cek daftar di `Assets/dokumen/kamus-dihijiin.md` bagian 5 supaya tidak terulang, lalu catat yang baru.
   - **7a. Jokes "Josjis" yang Sengaja Overused (aturan 30 Des 2026):** selipkan audio **"josjis"** (`Assets/audio/josjis/sfx_josjis.wav`, suara Arka, ±0,7 dtk) berkali-kali di setiap video. **Tidak perlu nyambung** dengan adegan; lucunya justru karena terlalu sering dan salah tempat. Patokan awal **3–5 kali per video** (angka usulan, boleh ditambah pemilik), jaraknya tidak teratur supaya tidak tertebak. Taruh di jeda antar kalimat, jangan menutupi kata VO, 2 detik pertama, atau beat INNAMAA beserta kalimat pembaliknya. Di jalur B1, setelah teror asli dimulai cukup jadi pemecah tegang yang jarang. Subtitle ditulis apa adanya: "josjis". Catat tiap kemunculan di naskah dan di `sfx/sfx_cues.csv` handoff. Aturan maksimal 1 kali hanya untuk INNAMAA, bukan untuk josjis.
8. **Subtitle Kata per Kata = Bahasa Indonesia Penuh (aturan 9 Des 2026):** VO boleh campur Sunda-Indonesia-Mandarin plus "you", tetapi subtitle kata per kata **ditulis dalam bahasa Indonesia sehari-hari penuh** (*"you"* → *"kamu"*, *"teu"* → *"nggak"*, *"isukan sakola"* → *"besok sekolah"*). **Pengecualian:** kalimat bahasa Mandarin random (kartu dua baris: Hanzi, lalu pinyin, sama seperti di naskah) serta **"INNAMAA SYUDUDUU!!"** dan **"josjis"** tetap ditulis apa adanya. Timing subtitle tetap diambil dari alignment Whisper rekaman VO (`LISTEN_CHECK.md`), lalu isi tiap potongan diganti terjemahan Indonesianya, jadi isinya harus sama dengan yang diucapkan, bukan dengan naskah kalau VO improvisasi. Naskah VO wajib punya kolom **Subtitle (Indonesia)** di samping kolom VO. Teks layar (label; bukan teks hook, lihat aturan No. 1) juga memakai bahasa Indonesia.
9. **Ending Tuntas & Konversi Follower (Tanpa Part 2):** Bagian akhir video **wajib tuntas** membayar seluruh rasa penasaran penonton (atau tersambung mulus/*loop* ke detik awal) **tanpa menggantung ke Part 2**. Interaksi dan *follow* harus datang sendiri dari kepuasan cerita dan *twist* penutup, **bukan dari ajakan** (lihat aturan No. 20), dan jangan pernah menjanjikan *"lanjut Part 2"*.
10. **Arahan Visual Aman (Blender Eevee):** Bangun nuansa seram murni lewat pencahayaan, atmosfer, dan suasana kamar/lingkungan 3D. **Dilarang menggunakan unsur *gore* maupun *jumpscare*.**
11. **Standar Frame Rate Wajib (60 fps):** Semua proyek baru, perhitungan frame storyboard (`durasi detik × 60`), script Blender Eevee (`scene.render.fps = 60`, `scene.render.fps_base = 1.0`), encoding FFmpeg (`-r 60` / `-framerate 60`), serta timeline & ekspor Editor Video **wajib menggunakan 60 fps secara default**. **Dilarang** menggunakan 30 fps kecuali diminta secara eksplisit oleh pengguna.

### Aturan Alur ala HowCome (dari `Assets/dokumen/learnings/2026-12-08-howcome-vs-channel-diagnosis.md`)
Aturan bertanda **[A]** hanya untuk jalur Edukasi; penggantinya untuk jalur Hiburan ada di `references/jalur-hiburan.md`. Data 8 Des 2026: share rate adalah pembeda utama antara video 4K dan 150K, dan semua naskah kita membuka jawaban terlalu cepat sehingga bagian tengah jadi kuliah (grafik like datar setelah detik ke-2).

12. **[A] Jawaban Ditahan Sampai ≥70% Durasi:** (Jalur Hiburan: yang ditahan adalah **pengungkapan** soal sosok/rahasianya.) Nama fenomena, penjelasan inti, maupun kalimat "itu bukan hantu/jin" **dilarang** muncul sebelum 70% durasi. Sebelum itu, penonton hanya boleh mendapat kejadian, eksperimen, dan masalah.
13. **Bagian Tengah Wajib Berbentuk Tangga "tapi… → jadi…":** *(B2 boleh memakai rantai keanehan tanpa tujuan; lihat `references/jalur-hiburan.md`.)* Minimal 4 siklus masalah → solusi, maksimal 12 dtk per siklus. Tiap siklus berupa **aksi atau akibat yang bisa divisualkan**, dengan penonton sebagai pelaku (misal *"you jadi otaknya"*). Ubah kalimat penjelasan pasif ("otak mengirim sinyal ke otot") menjadi aksi ("you, si otak, pencet tombol darurat"). Pakai analogi benda harian. (Berlaku di semua jalur; di jalur Hiburan kegagalan tiap siklus dibayar oleh hantu atau keabsurdan, bukan mekanisme.)
14. **1 Momen Pemicu Share Implisit per Video (diubah 9 Des 2026):** Letakkan di 60–80% durasi sebuah momen yang **membuat penonton ingat orang tertentu tanpa disuruh**: tokoh yang persis seperti teman mereka (misal si teman yang selalu bilang "satu lagi" padahal sampai subuh), kalimat yang bisa langsung dikutip, atau situasi "ini kamu banget". **Dilarang memakai kalimat ajakan** ("tag teman kamu", "kirim ke…", "share ke…"); lihat aturan No. 20. Catatan: share 6,06% di ngaca dulu memakai ajakan eksplisit, tetapi pemilik channel memutuskan formula itu sudah usang dan bikin muak penonton, jadi pemicunya harus lewat isi cerita.
15. **[A] Jangan Membacakan Angka atau Nama Sumber:** Kecuali angkanya sendiri yang mengejutkan. Sumber dan angka pendukung taruh di caption atau teks layar kecil. Fakta tetap wajib diverifikasi.
16. **Format Seri yang Selalu Sama:** Semua video (semua jalur) memakai pola pembuka dan kalimat penutup yang konsisten supaya penonton mengenali seri. Kalimat penutup **tidak boleh berisi ajakan** (aturan No. 20), jadi bukan *"…Tulis di komentar."*; pakai penutup khas yang berdiri sendiri (misal *"Besok urang bongkar naon deui?"* tanpa ajakan). Ini tidak melanggar aturan No. 9 karena tidak menjanjikan Part 2.
17. **Tanpa Makian di VO dan Subtitle:** Makian membuat video tidak aman dibagikan ke grup keluarga dan berisiko membatasi rekomendasi. Gaya dihijiin dan bumbu lucunya tetap dipakai.
18. **[A] Tes Kadar Bahasa (Eksperimen, Bukan Mengganti Aturan No. 5):** Untuk 2 video berikutnya, kalimat mekanisme/penjelasan memakai bahasa Indonesia sehari-hari, sedangkan "you" dan Sunda dipakai untuk sapaan, reaksi, dan punchline. Bandingkan share % dan avg watch dengan ngaca, lalu catat hasilnya di `Assets/dokumen/learnings/`.
19. **Jarak Posting:** Minimal 3 hari antar video. Jangan upload saat video sebelumnya sedang di hari ke-2–3 gelombang FYP (cek grafik harian dulu); video baru di tengah gelombang hanya disodorkan ke penonton lama (kasus hypnic jerk, 5 Des: 3.992 views).


### Aturan Naskah Tambahan (pemilik channel, 9 Des 2026)

20. **Dilarang Kata Ajakan / CTA:** Di VO, subtitle, teks layar, dan caption **tidak boleh ada** ajakan interaksi dalam bentuk apa pun: *like, komen/komentar, follow, tag, share/bagikan, save/simpan, subscribe, "kirim ke teman", "tulis di kolom komentar", "spill di komen", "jangan lupa…", "kalau kamu suka video ini…"*, termasuk versi Sunda-nya (*"tulis di komentar"*, *"tag batur"*). **Kenapa:** formula itu sudah usang, terlalu kentara, tidak lagi bekerja, dan penonton sudah muak mendengarnya. Interaksi harus muncul sendiri dari cerita (aturan No. 14). Hashtag di caption tetap boleh.
21. **QC Naskah Wajib Setelah Draf Selesai (sebelum diserahkan ke pemilik channel):** Naskah yang baru selesai ditulis **belum boleh dianggap jadi** sebelum lolos QC berikut, dan hasilnya ditulis di bagian **"QC Naskah"** di file naskah:
    - **Jalur:** tulis jalurnya (A / B1 / B2) dan jalankan juga QC tambahan di file jalurnya.
    - **Tokoh seri:** kalau naskah memakai tokoh seri, isi Lembar Tokoh (satu tokoh yang didalami) dan jalankan QC karakter di `Assets/dokumen/karakter/kepribadian.md` bagian 7. Luka dan need tokoh tidak dijelaskan di VO.
    - **Topik jelas:** tulis 1 kalimat "video ini membahas ___ dan menjawab pertanyaan ___" (jalur Hiburan-horor: "menceritakan ___ dan mengungkap ___"). Pertanyaan itu harus sudah terasa oleh penonton di ≤10 dtk pertama (lewat kejadian, tanpa membocorkan jawaban) dan dijawab tuntas di akhir.
    - **Tes detik 0 (syarat gugur):** tulis isi frame 1 dan 5–6 kata pertama VO. Masing-masing harus sudah menunjukkan apa yang salah. Kalau konflik baru terasa setelah detik ke-2, tulis ulang pembukanya sebelum lanjut ke QC lain.
    - **Benang merah:** setiap baris harus melayani pertanyaan inti itu. Baris yang tidak menambah kejadian, ketegangan, atau jawaban dibuang. Objek atau tokoh yang muncul di awal dipakai lagi di akhir (setup → payoff).
    - **Jembatan antar kalimat & antar babak:** tiap kalimat harus nyambung dengan kalimat sebelumnya lewat sebab-akibat atau waktu (*"gara-gara itu…"*, *"terus…"*, *"padahal…"*, *"malamnya…"*). Pindah tempat atau waktu wajib dikasih penanda yang terdengar di VO, jangan lompat tanpa jembatan. **[A]** Perpindahan dari cerita ke penjelasan sains wajib punya kalimat jembatan yang menghubungkan kejadian di cerita dengan penjelasannya.
    - **Tidak terburu-buru:** satu ide per kalimat; momen penting (kejadian aneh, klimaks, jawaban) diberi ruang ±1 dtk jeda. Kalau perkiraan durasi memaksa kalimat jadi padat, tambah durasi, bukan memadatkan kalimat.
    - **Tes dibaca keras & tes orang baru:** baca naskah keras-keras dari awal sampai akhir tanpa melihat storyboard. Kalau ada bagian yang membuat pendengar bertanya "ini maksudnya apa / kok tiba-tiba?", perbaiki dulu.
    - **Cek aturan:** aturan No. 1, 5, 8, 12–20, 22–25 (konflik di detik 0, tanpa teks hook, campuran bahasa, subtitle Indonesia, jawaban ≥70%, tangga, tanpa CTA, pembuka, penutup singkat).
    Laporkan hasil QC ke pemilik channel bersama draf naskah, termasuk baris yang diubah karena QC.

### Aturan Tambahan dari Data Foto Bertiga (17 Des 2026)

22. **Pembuka "Bisa Jadi Sound" (hipotesis, dari satu kasus):** Usahakan 5–15 detik pertama VO bisa dipahami sendiri, menggambarkan situasi yang bisa diisi penonton dengan foto/video mereka bareng teman, dan punya pembagian peran (*"yang di tengah…"*, *"yang paling…"*). Konflik tetap harus terdengar di ≤2 dtk pertama (aturan No. 1). Ini pelengkap aturan No. 1–2, bukan pengganti, dan bukan syarat gugur. **Jangan** menambahkan ajakan memakai sound.
23. **Satu Perbandingan Lucu Sehari-hari di Detik 20–35:** Contoh *"dorong-dorongan kek antri minyak goyeng"*, yang ikut menaikkan like. Di tengah video, yang memicu like adalah komedi, bukan fakta.
24. **[A] Asal-usul dan Penjelasan Tetap Berupa Aksi:** (Jalur Hiburan: pengungkapan sosok juga lewat kejadian/benda, bukan narasi panjang.) Maksimal ±6 dtk tanpa kejadian baru. Jangan membuat daftar teori (*"aya yang bilang A, aya yang bilang B"*).
25. **Tutup ±10 Detik Setelah Jawaban/Pengungkapan:** Sisakan ruang untuk punchline dan penutup seri saja.

## 4. Standar Teknis Pipeline, Aset 3D & Guardrail QC (Anti-Error Berulang)

Terapkan seluruh aturan hasil pembelajaran QC berikut sejak iterasi pertama agar tidak terjadi revisi berulang:

### A. Pipeline VO, Whisper & Windows CLI
- **Bypass PyAV di Python 3.14:** Gunakan `faster-whisper` (`small`, `cpu`, `int8`) dan dekode MP3 lewat FFmpeg ke PCM `float32` mono `16kHz` sebelum masuk ke `model.transcribe(audio)` (jangan pakai CLI `whisper` mentah atau `av.open`).
- **Kunci Frame ke Timestamp Asli:** Setelah VO direkam, selalu kunci jumlah shot dan *frame range* Blender (`durasi × 60`) berdasarkan timestamp segmen Whisper asli agar visual tidak *desync*.
- **Deteksi `blender.exe` Otomatis:** Selalu deteksi path Blender dari `C:\Program Files\Blender Foundation\Blender*\blender.exe` di skrip PowerShell (jangan berasumsi `blender` ada di PATH).

### B. Visual Storytelling, Background, Detailing & Shader (Blender 5.2+ Eevee)
- **Komposisi & Framing Sinematik 9:16 (wajib, ganti kebiasaan "subjek di tengah, lensa 32–38mm"):** ikuti `.agents/skills/educational-3d-director/references/composition-framing.md`.
  - **Rule of thirds:** mata/objek kunci di garis sepertiga atas (titik (0,333; 0,667) atau (0,667; 0,667)), tokoh di garis vertikal kiri/kanan dengan *look room* ke arah pandangan. Komposisi tengah/simetris hanya dengan alasan tertulis (konfrontasi hantu, komedi deadpan, POV lorong).
  - **Peta layar TikTok:** subjek di zona aman `x 0,06–0,86, y 0,34–0,91` (y dari bawah). Wajah, layar HP, dan teks diegetik dilarang masuk pita subtitle (y ±1300–1470 px), zona caption bawah, dan kolom tombol kanan.
  - **Ukuran, lensa, tinggi kamera bermakna:** bauran ±60% MCU/CU/ECU, ±30% MS/MLS, ±10% WS; minimal 3 keluarga lensa per video (18–24 / 35–50 / 85–135mm); low angle untuk hantu/ancaman, high angle untuk korban, setinggi mata untuk POV "you". Dilarang semua shot dari tinggi dada dengan 35mm.
  - **Kedalaman & kebersihan frame:** foreground–midground–background, *frame within a frame* (pintu, jendela, celah lemari), garis perspektif (jangan tegak lurus ke dinding datar). Jangan memotong di sendi, hindari *tangent* dan *merger* (benda latar tumbuh dari kepala). Ruang negatif di belakang tokoh boleh dan dianjurkan untuk horor B1.
  - **Kontinuitas:** aturan 180° dan 30°, *eyeline match*, *screen direction*; posisi subjek di akhir shot ≈ awal shot berikutnya untuk match cut.
  - **Eksekusi Blender:** arahkan kamera dengan `compose_camera.aim_at_screen()` / `key_composed()` (bukan `look_at` polos yang selalu menaruh subjek di tengah), cek dengan `compose_camera.py -- --check`, dan tempel overlay grid di contact sheet (`-- --overlay`). Setiap shot di storyboard wajib mencatat `shot_size, sudut, lens_mm, posisi subjek, aturan komposisi` dan baris **QC Komposisi**.
- **Background Berdimensi (Anti-Flat):** Dilarang membuat dinding/lantai polos rata. Setiap ruangan wajib punya kedalaman arsitektural (*wainscoting*, *baseboard*, *dado rail*, pilaster dinding, nat papan lantai) dan *rim light* pemisah agar latar hidup.
- **Detailing & Shader Prosedural:** Tambahkan modifier `BEVEL` pada bodi utama, dan gunakan shader prosedural multi-layer (`Noise Texture` + `Wave Texture` + `Ambient Occlusion` pada celah + `Bump`) untuk kayu, kertas tua, logam, dan kaca. Hindari *World Shader* biru liar (*artifact bleed*) dan hindari `hide_render.keyframe_insert()`.
- **Teks 3D Bersih:** Gunakan `extrude` tipis (`0.001–0.0015`), `space_line` lega (`1.35–1.45`), dan tempelkan teks di bidang datar (jangan menempel langsung di lengkungan silinder) agar tidak bertumpuk atau melempar bayangan hitam tebal.

### C. Standar Aset Karakter 3D — Default: Clay / Stylized (`assets/characters_library.blend`)
- **Gaya Karakter Default (Clay / Stylized):** Semua karakter 3D wajib menggunakan gaya **Clay / Stylized** (ala *stop-motion* plastisin) secara default kecuali diminta gaya lain secara eksplisit:
  - **Bentuk Organik Menyatu:** Gunakan **Subdivision Surface** (level 2) dengan proporsi sedikit membulat/*chubby* (kepala sedikit lebih besar, ujung tangan/sepatu membulat, tepi pakaian tebal) dan sambungan bahu-siku-lengan melebur rapi tanpa celah tabung terpisah.
  - **Shader Plastisin / Tanah Liat:** Gunakan *Roughness* matte (`0.60–0.75`), sedikit **Subsurface Scattering (SSS)** pada kulit hangat natural, serta *procedural clay/fingerprint bump* halus (`Noise` + `Voronoi`) agar permukaan terasa bertekstur tangan.
  - **Fitur Wajah Ekspresif Minimalis:** Mata bulat hitam mengilap (*glossy* seperti manik-manik), hidung mungil membulat, dan **alis kecil terpisah** yang mudah dimiringkan via keyframe untuk ekspresi (sedih, takut, kaget saat beat `INNAMAA SYUDUDUU!!`).
- **Library & Lineup QA Dulu:** Jika cerita melibatkan tokoh/orang, buat library karakter reusable di `assets/characters_library.blend` dan render preview `qa/character_lineup.png` sebelum *inject* ke shot.
- **Detail Pakaian & Pose Rapi:** Majukan detail pakaian (stola, kerah, dasi/kemeja) sedikit ke `-Y` agar tidak tenggelam ke torso; gunakan *torus* berlubang untuk bingkai kacamata; pose duduk/meringkuk wajib menurunkan pinggul dan menyembunyikan/menekuk kaki (jangan sekadar mengecilkan skala karakter berdiri). Karakter di belakang meja wajib diberi *key/rim light* terpisah dan jarak aman antar-karakter agar tidak gelap atau *clipping*.

### D. QA Contact Sheet Wajib (Tanpa PIL)
- **Bersihkan `qa\tmp\*.png` Sebelum Render Ulang:** Selalu hapus seluruh PNG lama di `qa\tmp\` sebelum `render_qa_frames.py` berjalan agar frame dari versi sebelumnya tidak nyampur ke *contact sheet* baru.
- **Gabungkan via FFmpeg:** Gunakan FFmpeg (`hstack` + `vstack`) untuk menyusun grid 2×2 *contact sheet* agar bebas error `PIL`/`Pillow`.

### E. Setelah Render: Langsung Masuk Editor Video (aturan 26 Des 2026)
- **CapCut tidak dipakai lagi.** Begitu semua shot selesai dirender dan lolos QC, siapkan subtitle dan SFX di `postproduction/capcut_handoff/` (nama folder lama, tetap dipakai), lalu jalankan `python tools/post/masuk_editor.py <folder-video> --buka`. Shot, VO, subtitle, SFX, dan BGM langsung tersusun di timeline. Ini bagian dari tugas render, tidak perlu menunggu diminta.
- Kalau keluarannya `BELUM MASUK`, perbaiki sebabnya dulu. Laporkan jumlah shot, teks, dan SFX yang masuk, serta apa yang belum ada (misalnya BGM).
- Shot revisi: ganti MP4 dengan nama yang sama, jalankan lagi; editan pemilik channel tetap. **Tanya dulu** sebelum memakai `--timpa` atau `--teks-baru`, karena menghapus editannya.
- Jangan mengekspor atau membuat video gabungan; pemilik channel yang merapikan dan mengekspor. Detail: `.agents/skills/educational-3d-director/references/editor-video.md`.

## 5. Standar Evaluasi Pasca-Tayang (`Assets/dokumen/learnings/`)

Setiap kali pengguna memberikan data analitik video baru setelah tayang, bantu susun dokumen pembelajaran baru dalam format Markdown untuk disimpan di `Assets/dokumen/learnings/` dengan mencatat metrik berikut:

- **Jalur video** (A / B1 / B2), supaya performa antar jalur bisa dibandingkan.
- `views, likes, comments, shares, saves, new_followers, avg_watch_s, avg_watch_pct, completion_pct, biggest_dropoff_at_s, like_peak_at_s, traffic_fyp_pct`
- Ringkasan 3–5 tema komentar teratas.
- Catat **retensi di 0:01, 0:02, dan 0:03** serta isi frame 1 dan kalimat pertama VO, untuk menguji aturan "konflik di detik 0" (hipotesis: drop awal mengecil; target lama: retensi di 0:03 > 70%).
- Catat juga **jumlah postingan sound** dan trafik Sound %, serta data **Instagram Reels**: tayangan, lewati %, like, share, repost, rata-rata tonton. Nilai reel IG setelah ±7 hari (kuping ngiung datar ±4 hari, lalu naik ke 258 ribu).
- Bandingkan video baru terhadap **acuan utama "Foto Bertiga"** (data 17 Des 2026, hari ke-7), lalu "Ngaca Malem" dan "Ketindihan":

| Metrik (TikTok) | **Foto Bertiga** | Ngaca Malem | Ketindihan | Target video baru |
|---|---|---|---|---|
| Views | **1.176.771** | 253.623 | 222.090 | – |
| Like | **16,0%** | 13,0% | 13,1% | ≥13% |
| Share | 5,0% | **6,0%** | 3,0% | ≥5% |
| Rata-rata tonton | **37,7 dtk / 2:12 (29%)** | 13,7 dtk / 1:26 (16%) | 11,5 dtk / 1:21 (14%) | ≥28% |
| Tamat | 4,7% | 5% | 3,7% | – |
| Follower baru per views | 0,42% | 0,31% | 0,44% | ≥0,4% |

| Metrik (Instagram) | **Foto Bertiga** | Kuping Ngiung | Target |
|---|---|---|---|
| Tayangan | 649.269 | 258.029 | – |
| Lewati | 32,6% | 32,1% | ≤33% |
| Like | 11,4% | 13,6% | ≥11% |
| Share | 2,0% | 1,9% | ≥2% |
| Rata-rata tonton | 44 dtk (33%) | 25 dtk (33%) | ≥33% |

- **Bandingkan pada umur video yang sama.** Rata-rata tonton turun seiring umur video (ngaca: 20,2 dtk di hari ke-4 → 13,7 dtk di hari ke-13), jadi angka foto bertiga mungkin ikut turun.
- Views di `Content.csv` dan `Overview.csv` tidak sama definisinya. Hitung semua persentase dari `Content.csv`.
- Sukses foto bertiga bercampur dengan efek sound viral. Jangan menyimpulkan semuanya berasal dari struktur naskah.
- Selalu catat apakah naskah memakai aturan No. 12–19 dan 22–25 (jawaban ditahan, tangga "tapi→jadi", pemicu share, format seri, pembuka, penutup singkat) agar efeknya bisa dibandingkan antar video.
