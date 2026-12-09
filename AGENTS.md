# AGENTS.md — panduan untuk AI/agent di repo D:\Anim

Repo ini memproduksi video edukasi 3D vertikal (9:16) untuk TikTok. Prosesnya: riset fakta, naskah VO, storyboard, render Blender (Eevee), lalu edit di CapCut. Satu folder per video, misalnya `ketindihan/`, `tuyul-folklore/`, `pocong-folklore/`, `banaspati-folklore/`.

## Baca dulu sebelum mengerjakan video baru
1. `docs/learnings/2026-11-ketindihan-tiktok-performance.md`: data dan pelajaran dari video yang sudah sukses. Bagian 7 berisi **aturan yang wajib dicek** untuk naskah, storyboard, subtitle, dan edit. Lanjutkan dengan `docs/learnings/2026-12-channel-analytics-oct-nov.md` (data seluruh akun per 2 Des 2026: ketindihan vs pocong, aturan caption & jarak posting, baseline like/share terbaru), lalu `docs/learnings/2026-12-08-howcome-vs-channel-diagnosis.md` (kenapa mentok 100–150K dibanding @howcomeid, plus aturan alur baru).
2. `docs/NEXT_VIDEO_PLAN.md`: urutan video berikutnya dan perbaikan untuk video yang sedang diproduksi.
3. `horror-topics/research/round10_2026-12-09/research_notes.md`: kandidat topik terbaru (sudah lolos uji Gen Z/Alpha) beserta klaim dan sumbernya. Putaran 2–8 hanya arsip; kandidatnya harus diuji ulang dulu.
4. Skill produksi: `.agents/skills/anim-repo-director/` (standar channel: naskah, gaya bahasa, QC, evaluasi) dan `.agents/skills/educational-3d-director/` (pipeline riset & Blender). Kalau keduanya bertentangan soal aturan channel, ikuti `anim-repo-director`.

## Aturan singkat
- **Audiens inti Gen Z & Gen Alpha (±12–25 tahun).** Topik wajib berupa pengalaman yang mereka alami sendiri sekarang (HP/notif, earphone, begadang nugas/push rank, sekolah, game, konten FYP/AI), bukan cerita generasi orang tua (primbon, "dulu dilarang main sareupna", referensi film/TV lawas). Setiap kandidat wajib lolos uji Gen Z 4 pertanyaan dan skor "Gen Z fit" ≥ 7/10 (detail di skill `anim-repo-director` bagian 2).
- Detik 0–2 langsung kejadian plus teks hook. Kalimat pertama memakai POV orang kedua yang relatable.
- Durasi bebas (boleh di bawah atau di atas 1 menit) mengikuti kedalaman cerita, dengan re-hook tiap 8–10 dtk. Cerita wajib tuntas tanpa plot hole: **dilarang memecah jadi Part 2 atau menjanjikan Part 2**. Ending harus membayar rasa penasaran atau loop ke awal.
- VO memakai campuran **Indonesia–Sunda** (dasar Indonesia sehari-hari, Sunda untuk "maneh", reaksi, punchline), bukan Sunda penuh, plus sisipan Arab. Campuran ini **hanya untuk VO**: subtitle kata per kata ditulis **bahasa Indonesia penuh** mengikuti isi ucapan VO (timing dari Whisper), kecuali kalimat Arab dan "INNAMAA SYUDUDUU!!" yang ditulis apa adanya.
- **Dilarang kata ajakan/CTA** di VO, subtitle, teks layar, dan caption: like, komen, follow, tag, share, save, "kirim ke teman", "tulis di komentar", dll. (formula usang dan bikin muak). Interaksi harus muncul dari isi cerita.
- **QC naskah wajib** setelah draf selesai: topik & pertanyaan inti jelas, ada benang merah, ada jembatan antar kalimat dan antar babak, tidak terburu-buru, lolos tes dibaca keras. Hasilnya ditulis di bagian "QC Naskah" file naskah (skill `anim-repo-director` aturan 20–21).
- Gaya "bahasa dihijiin" (campur Sunda-Indonesia plus sisipan Arab) adalah meme yang disengaja dan jadi ciri khas channel. Jangan dikoreksi ke Sunda baku.
- Beat reaksi "INNAMAA SYUDUDUU!!" maksimal 1 kali per video di momen klimaks, plus 1 kalimat bahasa Arab random (berharakat + cara baca) yang diberi jarak dari beat tersebut.
- Semua proyek baru default 60 fps (Blender, FFmpeg, CapCut). Karakter 3D default bergaya Clay/Stylized.
- Alur ala HowCome (detail di skill `anim-repo-director` aturan 12–19):
  - Jawaban atau nama fenomena (termasuk "itu bukan hantu") baru dibuka setelah 70% durasi.
  - Bagian tengah berbentuk tangga "tapi… → jadi…", minimal 4 siklus, tiap siklus berupa aksi dengan penonton sebagai pelaku.
  - Wajib 1 momen pemicu share **implisit** di 60–80% durasi (tokoh/situasi yang bikin penonton ingat temannya), tanpa kalimat ajakan.
  - Angka dan nama sumber tidak dibacakan; taruh di caption.
  - Pembuka dan penutup seri selalu sama. Tanpa makian di VO/subtitle.
  - Jarak posting minimal 3 hari; jangan upload saat video sebelumnya di hari ke-2–3 gelombang FYP.
- Fakta wajib diriset dan diverifikasi sebelum masuk naskah. Visual seram hanya lewat suasana, tanpa gore atau jumpscare.
- Setelah video tayang, tambahkan file pelajaran baru di `docs/learnings/` dengan format yang sama.
