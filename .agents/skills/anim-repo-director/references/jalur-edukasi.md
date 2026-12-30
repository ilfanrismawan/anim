# Jalur A: Edukasi (horor-sains, "aku pernah!")

Pakai jalur ini kalau video **menjelaskan kenapa sesuatu terjadi** dengan fakta yang diriset: ketindihan, ngaca peuting, begadang subuh, kuping ngiung, nguap nular, tidur duluan (sleep inertia).

Aturan umum di `SKILL.md` (bagian 3 dan 4) tetap berlaku. File ini menambahkan aturan yang **hanya** untuk jalur edukasi.

## 1. Pemilihan topik
- **Bank topik:** `Assets/dokumen/riset/horror-topics/round11_2026-12-17/` (terbaru) dan `round10_2026-12-09/`. Putaran 2–8 arsip; uji ulang dulu.
- **Uji Gen Z 4 pertanyaan** (SKILL.md bagian 2) + skor Gen Z fit ≥7.
- **Pola terbaik:** pengalaman yang dialami penonton sendiri ("aku pernah!"), dibuka lewat mitos atau rasa takut, lalu dijawab sains.
- Contoh topik yang ditolak untuk jalur ini: topik keselamatan yang menuntut nasihat ahli (keracunan gas, arus laut, hipotermia). Pemilik channel bukan ahli dan tidak mau memberi tips keselamatan (keputusan 20 Des 2026). Kalau topik butuh "cara selamat" supaya tuntas, jangan dipakai.

## 2. Riset (wajib, sebelum naskah)
- Tulis `research/claims.json` dan `research/sources.json` di folder video.
- Status klaim: `verified` (sumber dibuka), `qualified` (hanya ringkasan/sekunder; boleh dipakai dengan bahasa hati-hati), `lemah` (jangan masuk VO).
- Klaim mitos dibuktikan "beredar", bukan "benar". Pakai "cenah" / "katanya".
- Jangan memberi angka pasti di VO kalau studinya campur.
- Pipeline riset detail: skill `educational-3d-director` (Fase 0).

## 3. Aturan naskah khusus edukasi
Nomor merujuk ke SKILL.md.

- **No. 12 Jawaban ditahan ≥70% durasi.** Nama fenomena, penjelasan inti, dan kalimat "itu bukan hantu" tidak boleh muncul sebelum 70%.
- **No. 13 Tangga "tapi… → jadi…"** minimal 4 siklus. Mekanisme diubah jadi aksi dengan penonton sebagai pelaku ("you, si otak, pencet tombol darurat"). Pakai analogi benda harian.
- **No. 15 Angka dan nama sumber tidak dibacakan.** Taruh di caption / komentar tersemat.
- **No. 18 Kadar bahasa:** kalimat mekanisme memakai bahasa Indonesia sehari-hari; "you" untuk menyapa penonton, Sunda untuk reaksi dan punchline.
- **No. 24 Penjelasan berupa aksi**, maksimal ±6 dtk tanpa kejadian baru, tanpa daftar teori.
- **No. 25 Tutup ±10 dtk setelah jawaban.**
- **Gambar like tiap 6–10 dtk** (peta like 20 Des 2026): penjelasan sains dibungkus gambar absurd spesifik ("bagian gerak di otak hobinya nyontek, kek budak nyalin PR sebelum bel"). Video edukasi tanpa punchline absurd hanya dapat like di pembuka.
- **Setup → payoff ke sains:** setiap anak tangga di tengah sebaiknya dibayar satu per satu oleh jawaban (contoh nguap nular: suara → tulisan → menahan, lalu jawaban menjelaskan ketiganya).
- **Tanpa nasihat keselamatan atau "makanya jangan…"** (keputusan 20 Des 2026). Ending boleh loop atau punchline, bukan pelajaran.

## 4. QC tambahan (masuk ke bagian "QC Naskah")
- Tulis: "Video ini membahas ___ dan menjawab ___ (jawaban sains)."
- **Jembatan cerita → sains:** wajib ada kalimat yang menghubungkan kejadian di cerita dengan penjelasannya (contoh: "Tapi anehnya… Kenaha bisa kitu?").
- **Akurasi:** cek tiap kalimat penjelasan terhadap `claims.json`. Tandai klaim `qualified` yang perlu dibuka sebelum naskah dikunci.
- Tabel posisi beat: jawaban (%), INNAMAA (%), Mandarin, pemicu share, penutup.

## 5. Caption
- Satu kalimat situasi + hashtag. Sumber ditaruh di komentar tersemat ("Sumber: Penulis Tahun, Jurnal").
- Tanpa CTA.

## 6. Contoh di repo
- `naskah/nguap-nular/script_vo.md` (draf, ditunda): format lengkap tabel naskah + QC + posisi beat.
- `video/tidur-duluan/script_vo.md`, `video/begadang-subuh/script_vo.md`: versi yang sudah direkam, beserta pelajarannya di `Assets/dokumen/learnings/`.
