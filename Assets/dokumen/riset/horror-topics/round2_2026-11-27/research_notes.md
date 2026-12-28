---
doc_type: topic_research_round
round: round2_2026-11-27
phase: "0 Discover / Verify (skill educational-3d-director)"
based_on: Assets/dokumen/learnings/2026-11-ketindihan-tiktok-performance.md
files: [topic_candidates.json, ranked_topics.json, claims.json, sources.json]
validation: "validate_research.py → 17 klaim, 0 error, 3 warning (klaim unverified)"
---

# Riset topik baru, putaran 2 (27 Nov 2026)

> **Untuk AI/agent:** ini daftar kandidat topik **Fase 0**. Belum ada naskah, aset, atau render.
> Status `qualified` di sini berarti sumbernya sudah ditemukan, tetapi yang dibaca **baru ringkasan hasil pencarian. Full text belum dibuka.**
> Sebelum naskah dikunci, buka sumber primer untuk setiap klaim yang dipakai, lalu perbarui `claims.json`.
> Klaim berstatus `unverified` **tidak boleh** dinarasikan sebagai fakta.

## Cara topik dipilih (pelajaran dari video ketindihan)

Setiap kandidat harus lolos 5 filter berikut:
1. **Uji "aku pernah!"**: penonton bisa bilang "aku pernah ngalamin". Ini pendorong share 2,4% di video ketindihan.
2. **Pembuka yang bisa langsung kejadian** di detik 0–2, dengan POV orang kedua ("Maneh pernah…?").
3. **Ikatan folklore atau kepercayaan lokal**, sebaiknya Sunda. Ini pemicu komentar terbesar di video ketindihan.
4. **Penutup yang menenangkan**: "bukan hantu, tapi…", **tanpa mengejek kepercayaan**.
5. **Bisa dibuat 40–55 dtk**, dan sebisa mungkin memakai ulang aset kamar atau rumah malam.

Topik yang sudah ada di daftar lama (`../ranked_topics.json`) atau sedang diproduksi (tuyul, pocong, banaspati) tidak diulang.

## Peringkat

| # | Skor | Topik | Status riset | Uji "aku pernah!" |
|---|---|---|---|---|
| 1 | **4,72** | **Sandekala: kenapa dilarang main pas sareupna?** | qualified (1 klaim hipotesis) | Hampir semua anak Sunda pernah dilarang |
| 2 | 4,55 | Bau melati tengah malam: tanda kuntilanak? | qualified | Banyak yang pernah mencium wangi bunga kuat di malam hari |
| 3 | 4,54 | Kucing natap pojok kosong: lihat hantu? | qualified | Pemilik kucing pasti pernah melihatnya |
| 4 | 4,52 | Kesurupan di sekolah bisa "menular" satu kelas | qualified, **sensitif** | Banyak remaja pernah melihat atau mendengarnya |
| 5 | 4,18 | Dengar nama dipanggil padahal sendirian | research_required | "Kirain dipanggil mamah" |
| 6 | 4,15 | Kaget kayak jatuh pas mau tidur (hypnic jerk) | qualified | Diperkirakan 60–70% orang mengalaminya |
| 7 | 3,98 | Sering kebangun jam 3 pagi: jam hantu? | research_required | Cukup umum |
| 8 | 3,87 | Merasa ada yang ngeliatin | qualified (studinya sempit) | Universal, tapi sainsnya lemah |

Skor memakai rubrik skill: curiosity 0,23, familiarity 0,17, visualizability 0,22, learning 0,20, differentiation 0,10, feasibility 0,08. **Skor tinggi tidak sama dengan fakta terverifikasi.**

---

## 1. Sandekala & sareupna (rekomendasi utama)

**Kenapa paling cocok:** ini folklore **khas Sunda**, jadi paling dekat dengan audiens yang terbukti menonton dan berkomentar. Pengalamannya universal di Jawa Barat. Sudut sainsnya juga visual: warna dunia benar-benar berubah saat senja.

**Klaim:**
- r2-c01 (qualified): sandekala adalah makhluk halus senja dalam kepercayaan Sunda. Larangannya "ulah kaluar/ulin sareupna, bisi dirawu sandekala". Sumber: Ensiklopedi Sunda lewat MerahPutih, jurnal Muharrik 2021, jurnal AKSIS 2019.
- r2-c02 (qualified): efek Purkinje. Saat senja, sel batang ikut bekerja, warna memucat, merah menggelap lebih dulu, biru-hijau tampak lebih terang, dan bentuk jadi lebih sulit dikenali.
- r2-c03 (**unverified, hipotesis**): larangan ini mungkin berfungsi sebagai aturan keselamatan anak. **Jangan klaim mata saat senja adalah asal-usul mitos.** Pakai kalimat "mungkin salah satu alasannya".

**Draf alur (±45 dtk, belum dikunci):**
- 0–2 dtk: gang kampung saat senja, anak masih main bola, bayangan panjang. Teks: "Ulah ulin sareupna!"
- 2–8 dtk: "Maneh pasti pernah dicarekan: ulah ulin sareupna, bisi dirawu sandekala." (**Sunda wajib dicek penutur asli.**)
- 8–20 dtk: perubahan visual ke dalam mata (micro fly-through ke retina). Sel kerucut mulai "lelah", sel batang mulai "bangun".
- 20–32 dtk: dunia di layar perlahan kehilangan warna merah, semak terlihat seperti sosok. Ini momen "sandekala"-nya.
- 32–42 dtk: "Jadi yang bikin seram itu mata kita yang sedang ganti sif, dari sel kerucut ke sel batang."
- 42–45 dtk: loop ke awal. Ibu memanggil, anak pulang. Teks penutup berupa janji Part 2 (opsional).

**Aset:** butuh set baru (gang kampung atau halaman saat senja). Karakter anak bisa memakai ulang `CHR_kid` dari ketindihan.

## 2. Bau melati tengah malam

- r2-c04 (qualified, sumber jurnalistik): asosiasi melati dengan hal mistis berakar dari tradisi spiritual Jawa dan diperkuat film Suzzanna. Sumber: budayawan UI lewat CNN Indonesia.
- r2-c05 (qualified): bunga **sedap malam** (*Polianthes tuberosa*) paling wangi di malam hari. Sumber: Maiti & Mitra, *Plant Cell Physiology*.
- r2-c06 (qualified, bukti tidak langsung): wangi melati (*J. sambac*) didominasi senyawa malam hari.
- Celah: alasan "untuk menarik ngengat penyerbuk" **belum ada sumber**. Cari dulu sebelum dipakai.
- Hook: "Tengah malam, tiba-tiba kacium bau melati…"
- Visual: partikel wangi keluar dari kelopak yang terbuka, close-up stomata, lalu mengikuti partikel melayang ke jendela kamar.

## 3. Kucing natap pojok kosong

- r2-c10 (qualified): pendengaran kucing jauh melampaui manusia, sampai sekitar 85 kHz menurut Heffner & Heffner 1985. Di VO cukup bilang "jauh lebih tinggi", karena angkanya berbeda antar studi.
- r2-c11 (qualified, ganti sumbernya): tapetum lucidum membantu melihat di cahaya redup. Angka "6× lebih peka" **tidak terverifikasi**.
- Butuh aset kucing baru, jadi feasibility lebih rendah. Visualnya sangat kuat: kuping berputar, lalu kamera masuk ke telinga dan mengikuti gelombang suara ke serangga atau tikus di balik dinding.

## 4. Kesurupan massal di sekolah (sensitif)

- r2-c07 sampai r2-c09 (qualified): istilahnya mass psychogenic illness. Sekolah sering tercatat sebagai lokasi, dan remaja, perempuan, serta kelompok yang stres lebih rentan. Studi Psympathic 2021 menafsirkan kasus SMA Jakarta-Tangerang sebagai penularan emosi.
- **Aturan wajib:** jangan menyatakan semua kesurupan pasti histeria, jangan mengejek agama, dan jangan memakai angka "99% perempuan". Akhiri dengan pesan empati.
- Dampaknya bisa paling besar karena relatable bagi remaja, tapi risiko kontroversinya juga tinggi. Butuh keputusan pemilik channel.

## 5–8. Cadangan

- **Dipanggil nama:** sainsnya ada (halusinasi hipnagogik pada orang sehat, Jones dkk. 2010; Bless dkk. 2021). Folklore "jangan nyahut" belum ada sumbernya. Visual suara lebih sulit dibuat.
- **Hypnic jerk:** cocok jadi **Seri Tidur Seram #3** setelah ketindihan Part 2. Asetnya sama, jadi paling murah.
- **Jam 3 pagi:** fakta "REM makin panjang menjelang pagi" aman. Klaim "kebangun jam 3 itu normal" dan mitos "jam setan" belum ada sumbernya.
- **Merasa diawasi:** studi Mareschal 2013 hanya tentang tatapan wajah yang ambigu, bukan perasaan diliatin dari belakang. Lemah, jadi turunkan prioritasnya.

## Klaim yang ditolak atau jangan dipakai
- "Kucing 6× lebih peka cahaya". Tidak ditemukan sumber primernya.
- "60–70% orang pernah dengar dipanggil nama". Tidak ada sumber primernya.
- "99% korban kesurupan massal perempuan". Ini kutipan media, bukan data.
- "Mata saat senja adalah asal-usul mitos sandekala". Ini hipotesis, bukan fakta.

## Langkah berikutnya (gate Fase 0 ke Fase 1)
1. Pemilik channel memilih 1 topik.
2. Buka full text sumber untuk klaim topik itu, lalu ubah status di `claims.json` menjadi `verified` atau `qualified` dengan catatan halaman.
3. Buat folder proyek dengan `plan_project.py`, lalu tulis naskah VO sesuai aturan di `Assets/dokumen/learnings/2026-11-ketindihan-tiktok-performance.md` bagian 7.
