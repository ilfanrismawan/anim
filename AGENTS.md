# AGENTS.md — panduan untuk AI/agent di repo D:\Anim

Repo ini memproduksi video edukasi 3D vertikal (9:16) untuk TikTok. Prosesnya: riset fakta, naskah VO, storyboard, render Blender (Eevee), lalu edit di CapCut. Satu folder per video, misalnya `ketindihan/`, `tuyul-folklore/`, `pocong-folklore/`, `banaspati-folklore/`.

## Baca dulu sebelum mengerjakan video baru
1. `docs/learnings/2026-11-ketindihan-tiktok-performance.md`: data dan pelajaran dari video yang sudah sukses. Bagian 7 berisi **aturan yang wajib dicek** untuk naskah, storyboard, subtitle, dan edit. Lanjutkan dengan `docs/learnings/2026-12-channel-analytics-oct-nov.md` (data seluruh akun per 2 Des 2026: ketindihan vs pocong, aturan caption & jarak posting, baseline like/share terbaru).
2. `docs/NEXT_VIDEO_PLAN.md`: urutan video berikutnya dan perbaikan untuk video yang sedang diproduksi.
3. `horror-topics/research/round2_2026-11-27/research_notes.md`: kandidat topik terbaru beserta klaim dan sumbernya.
4. Skill produksi: `.agents/skills/anim-repo-director/` (standar channel: naskah, gaya bahasa, QC, evaluasi) dan `.agents/skills/educational-3d-director/` (pipeline riset & Blender). Kalau keduanya bertentangan soal aturan channel, ikuti `anim-repo-director`.

## Aturan singkat
- Detik 0–2 langsung kejadian plus teks hook. Kalimat pertama memakai POV orang kedua yang relatable.
- Durasi bebas (boleh di bawah atau di atas 1 menit) mengikuti kedalaman cerita, dengan re-hook tiap 8–10 dtk. Cerita wajib tuntas tanpa plot hole: **dilarang memecah jadi Part 2 atau menjanjikan Part 2**. Ending harus membayar rasa penasaran atau loop ke awal.
- Subtitle verbatim mengikuti ucapan VO (VO memakai campuran Sunda-Indonesia, misalnya "maneh"), bukan mengikuti naskah.
- Gaya "bahasa dihijiin" (campur Sunda-Indonesia plus sisipan Arab) adalah meme yang disengaja dan jadi ciri khas channel. Jangan dikoreksi ke Sunda baku.
- Beat reaksi "INNAMAA SYUDUDUU!!" maksimal 1 kali per video di momen klimaks, plus 1 kalimat bahasa Arab random (berharakat + cara baca) yang diberi jarak dari beat tersebut.
- Semua proyek baru default 60 fps (Blender, FFmpeg, CapCut). Karakter 3D default bergaya Clay/Stylized.
- Fakta wajib diriset dan diverifikasi sebelum masuk naskah. Visual seram hanya lewat suasana, tanpa gore atau jumpscare.
- Setelah video tayang, tambahkan file pelajaran baru di `docs/learnings/` dengan format yang sama.
