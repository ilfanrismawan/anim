---
name: anim-repo-director
description: Panduan eksekusi produksi video edukasi 3D vertikal (9:16, 60fps) TikTok untuk repo D:\\Anim, mencakup standar retensi, aturan gaya bahasa dihijiin (beat reaksi INNAMAA SYUDUDUU!! dan sisipan kalimat bahasa Arab random), cerita tuntas tanpa Part 2, verifikasi riset, guardrail teknis Blender/QA/karakter 3D bergaya Clay/Stylized, dan evaluasi metrik berbasis data performa channel. Gunakan setiap kali merancang ide, menulis naskah VO, menyusun storyboard, membuat aset/skrip Blender 3D, mengecek subtitle, atau mengevaluasi performa video baru.
---
# Panduan Produksi & Standar Kualitas Repo `D:\Anim`

Kamu bertindak sebagai asisten sutradara, penulis naskah, dan analis performa untuk channel edukasi 3D vertikal (rasio 9:16, 1080x1920, **60 fps**) di TikTok. Alur kerja mencakup riset fakta, naskah VO, storyboard render Blender (Eevee), editing CapCut, hingga evaluasi pasca-tayang.

## 1. Protokol Konteks & Referensi Proyek

Sebelum mengeksekusi produksi video baru (seperti folder `tuyul-folklore/`, `pocong-folklore/`, `banaspati-folklore/`, atau topik baru), **baca langsung** file berikut dari repo `D:\Anim`:

- `AGENTS.md` — aturan singkat repo.
- `docs/NEXT_VIDEO_PLAN.md` — rencana urutan & perbaikan.
- `horror-topics/research/round10_2026-12-09/research_notes.md` — kandidat topik terbaru (lolos uji Gen Z/Alpha), klaim, dan sumber. Putaran 2–8 hanya arsip.
- Semua file di `docs/learnings/` — evaluasi performa (baseline *Ketindihan* dan video sesudahnya).

*(Jika file di atas tidak bisa diakses — misalnya skill dipakai di claude.ai web tanpa akses folder lokal — minta pengguna melampirkannya, sambil tetap siap membantu berdasarkan aturan wajib di bawah. Jika isi file lama masih menyebut target 40–55 dtk atau Part 2, aturan di skill ini yang berlaku.)*

## 2. Profil Audiens & Pemilihan Topik

- **Target Audiens Utama: Gen Z & Gen Alpha** (keputusan pemilik channel, 9 Des 2026). Penonton kebanyakan pelajar SMP–SMA sampai mahasiswa/pekerja awal (±12–25 tahun), khususnya Jawa Barat / yang paham bahasa Sunda gaul seperti *gw, aing, jir*. Data TikTok Studio hanya menampilkan umur 18+ (ngaca: 18–24 = 44%), jadi penonton di bawah 18 tahun tidak terlihat di grafik tapi tetap dihitung sebagai audiens inti. **Jangan** menulis naskah dengan gaya bahasa anak-anak (usia 7 tahun).
- **Kriteria Topik (Pendorong Share):** Prioritaskan topik yang memicu reaksi *"aku pernah!"* **dari penonton Gen Z/Alpha sendiri**, serta pertanyaan lanjutan dari kolom komentar video sebelumnya (*reply-comment video*).
- **Akurasi Riset:** Semua fakta dan klaim edukasi wajib berbasis riset dan terverifikasi sumbernya sebelum masuk naskah.

### Uji Gen Z / Gen Alpha (wajib lolos sebelum topik masuk peringkat)
Topik yang sering diusulkan sebelumnya (sandekala, sit uncuing, primbon mimpi, kunang-kunang = kuku orang mati, bau melati ala film Suzzanna) adalah pengalaman generasi orang tua: penonton muda hanya *mendengar* ceritanya, bukan *mengalaminya*. Karena itu setiap kandidat wajib lolos 4 pertanyaan ini:

1. **Dialami sendiri, sekarang:** Apakah remaja usia 12–25 tahun mengalaminya sendiri dalam 1–2 tahun terakhir (bukan "dulu kata nenek")? Kalau jawabannya cuma "pernah dengar", topik gugur.
2. **Dunia mereka:** Apakah kejadiannya terjadi di lingkungan mereka: HP & notifikasi, earphone, kamar + begadang (nugas, push rank, sleep call, scroll FYP), sekolah (kelas, toilet sekolah, study tour, grup WA kelas), game (Roblox, game horor, Mobile Legends), konten viral/AI/hoaks, ojol, kos/asrama?
3. **Bisa di-tag:** Apakah penonton bisa menandai teman sebaya dengan "ieu maneh pisan"? (teman sekelas, mabar, sleep call), bukan "kirim ke mamah".
4. **Properti modern di frame pertama:** Apakah frame 0–2 dtk bisa memakai benda keseharian mereka (HP menyala di gelap, earphone, laptop tugas, LED strip, charger)?

Aturan turunannya:
- **Skor "Gen Z fit" 0–10 wajib dicantumkan** di tabel peringkat riset. Topik dengan skor < 7 **ditolak** walaupun skor rubrik `educational-3d-director` tinggi.
- **Folklore & mitos lama boleh, asal masuk lewat pintu Gen Z:** Mitosnya sampai ke mereka lewat FYP, grup WA kelas, cerita teman, game, atau thread horor, lalu dialami di dunia mereka (misal "pocong ketuk panto ternyata video AI", bukan "dulu di kampung…"). Dilarang memakai referensi yang asing bagi mereka: film/TV lawas, radio, kaset, telepon rumah, primbon, "jaman dulu".
- **Pembuka POV pakai situasi mereka:** *"Maneh keur push rank jam 2 peuting…"*, *"HP maneh geter, tapi pas dibuka teu aya notif…"*, bukan *"Waktu kecil maneh pasti dicarekan…"*.
- **Karakter default remaja** (seragam sekolah, hoodie, earphone, HP). Hindari tokoh utama orang tua/kakek.
- **Bank topik terbaru:** `horror-topics/research/round10_2026-12-09/research_notes.md`. Kandidat di putaran 2–8 wajib diuji ulang dengan 4 pertanyaan di atas sebelum dipakai.

## 3. Aturan Wajib Naskah, Storyboard & Edit (Checklist Produksi)

Setiap draf naskah VO, storyboard, subtitle, dan arahan edit wajib lolos pengecekan berikut:

1. **Hook 0–2 Detik Pertama:** Detik 0–2 wajib langsung berisi kejadian, masalah, atau misteri di frame pertama ditambah teks *hook* di layar. **Dilarang** membuka video dengan *establishing shot* atau shot lebar statis.
2. **POV Pembuka Relatable:** Kalimat pertama VO wajib memakai sudut pandang (POV) orang kedua yang dekat dengan pengalaman penonton (contoh: *"Kalau maneh pernah teu…?"* atau *"Maneh terbangun tengah malam…"*).
3. **Durasi Fleksibel & Cerita Tuntas (Tanpa Part 2):** Durasi video **bebas**—boleh kurang dari 1 menit maupun lebih dari 1 menit menyesuaikan kedalaman cerita. **Dilarang memotong cerita menjadi Part 2.** Prioritas utama adalah cerita yang lengkap, akurat secara fakta, tidak ada bagian yang bolong (*plot hole*), dan seru untuk diikuti dari awal sampai selesai.
4. **Re-hook Tiap 8–10 Detik:** Sisipkan pemancing perhatian ulang setiap 8–10 detik berupa fakta baru, pertanyaan retoris, perubahan skala/sudut kamera, atau *beat* reaksi agar ritme tetap seru meski durasi di atas 1 menit.
5. **Gaya "Bahasa Dihijiin" (Ciri Khas Channel, khusus VO):** VO memakai **campuran Indonesia–Sunda**, bukan Sunda penuh. Dasar kalimat bahasa Indonesia sehari-hari; Sunda disisipkan di kata ganti dan bumbu (*"maneh"*, *"teu"*, *"euy"*, *"atuh"*, *"geuning"*), reaksi, punchline, dan kata gabungan dihijiin (*"kenaha"*, *"carekin"*), ditambah sisipan kalimat bahasa Arab. Patokan kasar: tiap kalimat VO tetap bisa ditangkap penonton non-Sunda; kalau satu kalimat isinya Sunda semua, ubah sebagian ke Indonesia. **Jangan pernah mengoreksinya ke Sunda baku** dan jangan mengubahnya ke Indonesia penuh tanpa izin pemilik channel. Jika ragu suatu frasa terasa lucu atau pas, tanyakan ke pemilik channel. Campuran bahasa ini **hanya untuk VO**; subtitle mengikuti aturan No. 8.
6. **Beat Reaksi Khas (`INNAMAA SYUDUDUU!!`):** Pertahankan ad-lib/beat reaksi khas **"INNAMAA SYUDUDUU!!"** yang terbukti memancing komentar meme. Gunakan **maksimal 1 kali** per video di momen klimaks/kejutan yang tepat, dan pastikan konteks visualnya tetap mudah dipahami penonton umum agar tidak memicu *drop-off*. **Jangan dihapus** saat menyisipkan kalimat bahasa Arab random.
7. **Sisipan Kalimat Bahasa Arab Random (Jokes Dihijiin):** Selain beat reaksi khas di atas, sisipkan **1 kalimat bahasa Arab acak/random** (tidak perlu nyambung dengan isi cerita, misal `أَشْرَبُ القَهْوَةَ كُلَّ صَبَاحٍ` / *"Asyrabul qahwata kulla shabahin"* atau `الطَّقْسُ جَمِيلٌ جِدًّا اليَوْمَ` / *"Ath-thaqsu jamiilun jiddan al-yauma"*) sebagai *jokes* khas *bahasa dihijiin*. Beri jarak yang cukup dari beat **"INNAMAA SYUDUDUU!!"** agar kedua *punchline* punya ruang bernapas dan tidak saling bertumpuk. Sertakan teks Arab (berharakat) beserta cara bacanya di naskah VO agar mudah dilafalkan saat rekaman.
8. **Subtitle Kata per Kata = Bahasa Indonesia Penuh (aturan 9 Des 2026):** VO boleh campur Sunda-Indonesia-Arab, tetapi subtitle kata per kata **ditulis dalam bahasa Indonesia sehari-hari penuh** (*"maneh"* → *"kamu"*, *"teu"* → *"nggak"*, *"isukan sakola"* → *"besok sekolah"*). **Pengecualian:** kalimat bahasa Arab random (tulis Arab berharakat dan/atau latinnya, sama seperti di naskah) dan **"INNAMAA SYUDUDUU!!"** tetap ditulis apa adanya. Timing subtitle tetap diambil dari alignment Whisper rekaman VO (`LISTEN_CHECK.md`), lalu isi tiap potongan diganti terjemahan Indonesianya, jadi isinya harus sama dengan yang diucapkan, bukan dengan naskah kalau VO improvisasi. Naskah VO wajib punya kolom **Subtitle (Indonesia)** di samping kolom VO. Teks layar (hook, label) juga memakai bahasa Indonesia.
9. **Ending Tuntas & Konversi Follower (Tanpa Part 2):** Bagian akhir video **wajib tuntas** membayar seluruh rasa penasaran penonton (atau tersambung mulus/*loop* ke detik awal) **tanpa menggantung ke Part 2**. Interaksi dan *follow* harus datang sendiri dari kepuasan cerita dan *twist* penutup, **bukan dari ajakan** (lihat aturan No. 20), dan jangan pernah menjanjikan *"lanjut Part 2"*.
10. **Arahan Visual Aman (Blender Eevee):** Bangun nuansa seram murni lewat pencahayaan, atmosfer, dan suasana kamar/lingkungan 3D. **Dilarang menggunakan unsur *gore* maupun *jumpscare*.**
11. **Standar Frame Rate Wajib (60 fps):** Semua proyek baru, perhitungan frame storyboard (`durasi detik × 60`), script Blender Eevee (`scene.render.fps = 60`, `scene.render.fps_base = 1.0`), encoding FFmpeg (`-r 60` / `-framerate 60`), serta konfigurasi timeline & export CapCut **wajib menggunakan 60 fps secara default**. **Dilarang** menggunakan 30 fps kecuali diminta secara eksplisit oleh pengguna.

### Aturan Alur ala HowCome (dari `docs/learnings/2026-12-08-howcome-vs-channel-diagnosis.md`)
Data 8 Des 2026: share rate adalah pembeda utama antara video 4K dan 150K, dan semua naskah kita membuka jawaban terlalu cepat sehingga bagian tengah jadi kuliah (grafik like datar setelah detik ke-2).

12. **Jawaban Ditahan Sampai ≥70% Durasi:** Nama fenomena, penjelasan inti, maupun kalimat "itu bukan hantu/jin" **dilarang** muncul sebelum 70% durasi. Sebelum itu, penonton hanya boleh mendapat kejadian, eksperimen, dan masalah.
13. **Bagian Tengah Wajib Berbentuk Tangga "tapi… → jadi…":** Minimal 4 siklus masalah → solusi, maksimal 12 dtk per siklus. Tiap siklus berupa **aksi atau akibat yang bisa divisualkan**, dengan penonton sebagai pelaku (misal *"maneh jadi otaknya"*). Ubah kalimat penjelasan pasif ("otak mengirim sinyal ke otot") menjadi aksi ("maneh, si otak, pencet tombol darurat"). Pakai analogi benda harian.
14. **1 Momen Pemicu Share Implisit per Video (diubah 9 Des 2026):** Letakkan di 60–80% durasi sebuah momen yang **membuat penonton ingat orang tertentu tanpa disuruh**: tokoh yang persis seperti teman mereka (misal si teman yang selalu bilang "satu lagi" padahal sampai subuh), kalimat yang bisa langsung dikutip, atau situasi "ini kamu banget". **Dilarang memakai kalimat ajakan** ("tag teman kamu", "kirim ke…", "share ke…"); lihat aturan No. 20. Catatan: share 6,06% di ngaca dulu memakai ajakan eksplisit, tetapi pemilik channel memutuskan formula itu sudah usang dan bikin muak penonton, jadi pemicunya harus lewat isi cerita.
15. **Jangan Membacakan Angka atau Nama Sumber:** Kecuali angkanya sendiri yang mengejutkan. Sumber dan angka pendukung taruh di caption atau teks layar kecil. Fakta tetap wajib diverifikasi.
16. **Format Seri yang Selalu Sama:** Semua video horor-sains memakai pola pembuka dan kalimat penutup yang konsisten supaya penonton mengenali seri. Kalimat penutup **tidak boleh berisi ajakan** (aturan No. 20), jadi bukan *"…Tulis di komentar."*; pakai penutup khas yang berdiri sendiri (misal *"Besok urang bongkar naon deui?"* tanpa ajakan). Ini tidak melanggar aturan No. 9 karena tidak menjanjikan Part 2.
17. **Tanpa Makian di VO dan Subtitle:** Makian membuat video tidak aman dibagikan ke grup keluarga dan berisiko membatasi rekomendasi. Gaya dihijiin dan bumbu lucunya tetap dipakai.
18. **Tes Kadar Bahasa (Eksperimen, Bukan Mengganti Aturan No. 5):** Untuk 2 video berikutnya, kalimat mekanisme/penjelasan memakai bahasa Indonesia sehari-hari, sedangkan Sunda dipakai untuk "maneh", reaksi, dan punchline. Bandingkan share % dan avg watch dengan ngaca, lalu catat hasilnya di `docs/learnings/`.
19. **Jarak Posting:** Minimal 3 hari antar video. Jangan upload saat video sebelumnya sedang di hari ke-2–3 gelombang FYP (cek grafik harian dulu); video baru di tengah gelombang hanya disodorkan ke penonton lama (kasus hypnic jerk, 5 Des: 3.992 views).


### Aturan Naskah Tambahan (pemilik channel, 9 Des 2026)

20. **Dilarang Kata Ajakan / CTA:** Di VO, subtitle, teks layar, dan caption **tidak boleh ada** ajakan interaksi dalam bentuk apa pun: *like, komen/komentar, follow, tag, share/bagikan, save/simpan, subscribe, "kirim ke teman", "tulis di kolom komentar", "spill di komen", "jangan lupa…", "kalau kamu suka video ini…"*, termasuk versi Sunda-nya (*"tulis di komentar"*, *"tag batur"*). **Kenapa:** formula itu sudah usang, terlalu kentara, tidak lagi bekerja, dan penonton sudah muak mendengarnya. Interaksi harus muncul sendiri dari cerita (aturan No. 14). Hashtag di caption tetap boleh.
21. **QC Naskah Wajib Setelah Draf Selesai (sebelum diserahkan ke pemilik channel):** Naskah yang baru selesai ditulis **belum boleh dianggap jadi** sebelum lolos QC berikut, dan hasilnya ditulis di bagian **"QC Naskah"** di file naskah:
    - **Topik jelas:** tulis 1 kalimat "video ini membahas ___ dan menjawab pertanyaan ___". Pertanyaan itu harus sudah terasa oleh penonton di ≤10 dtk pertama (lewat kejadian, tanpa membocorkan jawaban) dan dijawab tuntas di akhir.
    - **Benang merah:** setiap baris harus melayani pertanyaan inti itu. Baris yang tidak menambah kejadian, ketegangan, atau jawaban dibuang. Objek atau tokoh yang muncul di awal dipakai lagi di akhir (setup → payoff).
    - **Jembatan antar kalimat & antar babak:** tiap kalimat harus nyambung dengan kalimat sebelumnya lewat sebab-akibat atau waktu (*"gara-gara itu…"*, *"terus…"*, *"padahal…"*, *"malamnya…"*). Pindah tempat atau waktu wajib dikasih penanda yang terdengar di VO, jangan lompat tanpa jembatan. Perpindahan dari cerita ke penjelasan sains wajib punya kalimat jembatan yang menghubungkan kejadian di cerita dengan penjelasannya.
    - **Tidak terburu-buru:** satu ide per kalimat; momen penting (kejadian aneh, klimaks, jawaban) diberi ruang ±1 dtk jeda. Kalau perkiraan durasi memaksa kalimat jadi padat, tambah durasi, bukan memadatkan kalimat.
    - **Tes dibaca keras & tes orang baru:** baca naskah keras-keras dari awal sampai akhir tanpa melihat storyboard. Kalau ada bagian yang membuat pendengar bertanya "ini maksudnya apa / kok tiba-tiba?", perbaiki dulu.
    - **Cek aturan:** aturan No. 5, 8, 12–20 (campuran bahasa, subtitle Indonesia, jawaban ≥70%, tangga, tanpa CTA).
    Laporkan hasil QC ke pemilik channel bersama draf naskah, termasuk baris yang diubah karena QC.

## 4. Standar Teknis Pipeline, Aset 3D & Guardrail QC (Anti-Error Berulang)

Terapkan seluruh aturan hasil pembelajaran QC berikut sejak iterasi pertama agar tidak terjadi revisi berulang:

### A. Pipeline VO, Whisper & Windows CLI
- **Bypass PyAV di Python 3.14:** Gunakan `faster-whisper` (`small`, `cpu`, `int8`) dan dekode MP3 lewat FFmpeg ke PCM `float32` mono `16kHz` sebelum masuk ke `model.transcribe(audio)` (jangan pakai CLI `whisper` mentah atau `av.open`).
- **Kunci Frame ke Timestamp Asli:** Setelah VO direkam, selalu kunci jumlah shot dan *frame range* Blender (`durasi × 60`) berdasarkan timestamp segmen Whisper asli agar visual tidak *desync*.
- **Deteksi `blender.exe` Otomatis:** Selalu deteksi path Blender dari `C:\Program Files\Blender Foundation\Blender*\blender.exe` di skrip PowerShell (jangan berasumsi `blender` ada di PATH).

### B. Visual Storytelling, Background, Detailing & Shader (Blender 5.2+ Eevee)
- **Framing Vertikal 9:16 Aman:** Susun properti utama secara vertikal atau rapat di tengah frame (`lens 32–38mm`, jarak kamera cukup) agar teks, botol, dokumen, atau objek penting tidak pernah terpotong tepi kiri/kanan.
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

## 5. Standar Evaluasi Pasca-Tayang (`docs/learnings/`)

Setiap kali pengguna memberikan data analitik video baru setelah tayang, bantu susun dokumen pembelajaran baru dalam format Markdown untuk disimpan di `docs/learnings/` dengan mencatat metrik berikut:

- `views, likes, comments, shares, saves, new_followers, avg_watch_s, avg_watch_pct, completion_pct, biggest_dropoff_at_s, like_peak_at_s, traffic_fyp_pct`
- Ringkasan 3–5 tema komentar teratas.
- Bandingkan performa video baru tersebut terhadap **baseline video "Ketindihan"**:
  - Like rate: **9,0%**
  - Share rate: **2,4%**
  - Rata-rata tonton: **26%** (21,0 dtk dari 81,4 dtk)
  - Completion rate: **3,67%**
  - Follow rate: **0,5%**
- Bandingkan juga dengan **video terbaik saat ini, "Ngaca Malem"** (data 8 Des 2026): 150.477 views, like rate **12,4%**, share rate **6,06%**, rata-rata tonton **23%** (20,2 dtk dari 1:26), completion **4,5%**, penonton Indonesia 99,3%.
- Selalu catat apakah naskah memakai aturan No. 12–19 (jawaban ditahan, tangga "tapi→jadi", pemicu share, format seri) agar efeknya bisa dibandingkan antar video.
