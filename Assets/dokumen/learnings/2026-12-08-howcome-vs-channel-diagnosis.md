---
doc_type: diagnosis
scope: "Kenapa video @serviceiphonebandungvvip mentok ~100–150K sedangkan @howcomeid tembus jutaan"
data_captured: "2026-12-08 (Content/Overview/Viewers/Follower*.csv + 21 screenshot TikTok Studio)"
data_sources:
  - "data/2026-12-08/*.csv"
  - "data/2026-12-08/Screenshot 2026-12-08 *.png"
  - "transcript howcome/*.txt (6 naskah: mesin tik, palu diesel, pompa angguk, yakhchal, Matmata, menara tsunami)"
  - "naskah sendiri: video/ketindihan/, video/kesurupan-massal-sekolah/, video/ngaca-peuting/ (SRT verbatim), video/hypnic-jerk/vo_timestamps.txt"
supersedes_partially: "2026-12-howcome-benchmark-and-channel-audit.md (bagian 4 Diagnosis)"
---

# HowCome vs Channel Kita: Kenapa Mentok di 100–150K? (8 Des 2026)

> **Untuk AI/agent:** Lanjutan dari [audit 6 Des](2026-12-howcome-benchmark-and-channel-audit.md). Dokumen itu sudah membedah struktur "tangga masalah–solusi" HowCome. Dokumen ini menambahkan data 8 Des (ngaca meledak ke 150K, hypnic jerk gagal) dan membandingkan naskah **baris per baris** untuk mencari penyebab plafon. Bagian 6 berisi aturan baru.

---

## 1. Data terbaru (Content.csv, 8 Des)

| Video | Posting | Views | Like % | **Share %** | Komen % | Avg watch | Full % | Penonton ID |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| ngaca malem | 4 Des | **150.477** | 12,4 | **6,06** | 0,49 | 20,2 dtk / 1:26 (23%) | 4,5 | 99,3% |
| ketindihan | 25 Nov | 132.764 | 11,9 | 2,51 | 0,36 | 10,85 dtk / 1:21 (13%) | 3,4 | 57,4% |
| kesurupan massal | 30 Nov | 74.350 | 6,5 | 2,03 | 0,24 | 22,7 dtk / 1:10 (32%) | 12,7 | 99,3% |
| #serviceiphone | 26 Okt | 70.953 | 6,4 | 1,32 | 0,05 | 17,5 dtk / 0:59 (30%) | 13,6 | – |
| hypnic jerk (jatuh dari gedung) | 5 Des | 3.992 | 5,8 | 0,83 | 0,58 | 22,1 dtk / 1:19 (28%) | 4,7 | 99,4% |
| tuyul | 1 Des | 1.951 | 2,7 | 1,23 | 0,62 | **28,3 dtk / 1:15 (38%)** | **13,3** | – |
| pocong / enfield / chat hantu / sareupna | 28 Nov–3 Des | 386–1.448 | 1,4–4,7 | 0–0,4 | – | – | – | – |

Pergerakan akun: 6 Des = **148.517 views dalam sehari**, follower 754 (4 Des) → 797 (5 Des) → **1.024** (6 Des, +227 dalam sehari). Kesurupan ikut naik lagi **±40K pada 6 Des** (gelombang kedua, menumpang ledakan ngaca).

### Yang dibuktikan data ini
1. **Share rate adalah pembeda utama, bukan retensi.** Tuyul punya retensi terbaik (38% avg, 13% tamat) tapi cuma 2K views. Hypnic jerk retensinya setara ngaca (28% vs 23%) tapi 4K views. Yang membedakan ngaca: **share 6,06%** (9.120 share), 2,4× video lain. Ini terjadi tepat setelah baris *"Coba tag babaturan kamu yang wani saling tatap semenit"*.
2. **Kebocoran trafik luar negeri bukan penyebab plafon.** Ngaca 99,3% Indonesia tetap berhenti di ~150K. Jadi teori "40% bocor ke luar negeri" (audit 6 Des) hanya menjelaskan avg watch ketindihan yang rendah, bukan plafonnya.
3. **Semua video kehilangan penonton terbanyak di 0:01–0:02**, dan grafik like semua video memuncak di 0:00–0:02 lalu **datar sampai akhir**. Tidak ada satu pun momen di tengah video yang memicu like. Artinya isi tengah naskah tidak punya "puncak".
4. **Video yang diposting sehari setelah video yang sedang naik langsung mati.** Hypnic jerk (5 Des) muncul saat ngaca sedang meledak: 16% trafiknya dari profil, 49% penontonnya returning. FYP hanya menyodorkannya ke penonton lama dan tidak pernah membawanya ke orang baru.

---

## 2. Perbandingan naskah: HowCome vs kita

### 2a. Angka

| | HowCome (rata-rata 6 naskah) | Kita (ngaca, hypnic) |
|---|---|---|
| Durasi | 79–115 dtk | 79–86 dtk |
| Kecepatan bicara | ~2,5 kata/dtk | ~2,2 kata/dtk |
| Siklus masalah → solusi | 5–8 per video (tiap 10–14 dtk) | 0–1 |
| Kata "jadi" (solusi) | 6–9 per video | hampir tidak ada |
| Angka/sumber yang dibacakan | hampir nol (cuma "40 kali semenit", "−2 derajat") | "Cleveland Clinic 60–70 persen", "2010, 50 orang, 10 menit, 25 watt" |
| Kapan nama/jawaban dibuka | **10–15 dtk terakhir** | ketindihan dtk ~15 ("terjadi di kepalamu"), hypnic dtk 25 ("namanya hypnic jerk"), ngaca dtk 36 |
| Penutup | selalu sama: *"selamat kamu udah bikin X. habis ini mau kita bongkar apa"* | beda-beda tiap video |

Durasi bukan masalah: HowCome justru lebih panjang. Masalahnya ada di **bentuk alurnya**.

### 2b. Bentuk alur

**HowCome = penonton MEMBANGUN sesuatu.** Tiap baris adalah aksi atau akibat, bukan penjelasan:
> *"tapi tiangnya berton-ton → dipukul pakai palu → tiangnya nggak gerak sama sekali → **jadi** kamu angkat batu pakai crane → tiangnya masuk sedikit → **tapi** tiap habis mukul batunya harus diangkat lagi, lama banget → **jadi** di kepala tiangnya kamu pasang tabung…"*

Penonton tidak bisa swipe karena setiap solusi langsung melahirkan masalah baru, dan masalah itu **masuk akal bagi orang awam** ("lama banget", "capek", "kertasnya sampai bolong", "keluargamu gimana?"). Jawaban akhirnya (nama mesin, lokasi asli) ditahan sampai akhir.

**Kita = mitos → fakta → mekanisme → menenangkan.** Contoh hypnic jerk:
> dtk 0–11 kejadian (bagus) → dtk 11 "itu bukan jin" (**jawaban sudah dibuka**) → dtk 16 "menurut data Cleveland Clinic 60–70 persen" (data) → dtk 25 "namanya hypnic jerk" (**nama sudah dibuka**) → dtk 30–62 kuliah mekanisme linear → dtk 62 tips → komen.

Begitu penonton tahu "oh bukan jin, namanya hypnic jerk" di detik 25, rasa penasarannya selesai. Sisa 55 detik adalah kuliah tanpa konflik. Ketindihan lebih parah: "semua ini terjadi di dalam kepalamu sendiri" sudah keluar di baris 6.

Ngaca adalah satu-satunya naskah kita yang menunda jawaban (eksperimen dulu, rentetan wajah, klimaks INNAMAA, baru "kenapa bisa gitu?" di dtk 36) dan punya pemicu share. Itulah video terbaik kita.

### 2c. Apa yang BUKAN masalah
- **Hook 0–2 dtk.** Like 9–12% di detik pertama sudah selevel video viral. POV "maneh" bekerja.
- **Topik.** Ketindihan, ngaca, kesurupan, hypnic jerk semuanya relatable. Topik folklore murni (pocong, tuyul, sareupna) dan kisah luar negeri (enfield) memang lemah, tapi itu sudah dicatat di audit sebelumnya.
- **Kualitas visual.** Tuyul (visual sederhana) punya retensi tertinggi.

---

## 3. Penyebab plafon 100–150K (diurutkan dari yang paling besar pengaruhnya)

### P1. Tidak ada mesin share yang terencana
Distribusi TikTok di atas ~100K butuh share, karena share membawa video ke jaringan sosial baru di luar FYP. Ngaca membuktikan satu baris "tag teman" bisa menaikkan share rate 2,4×. Video lain tidak punya baris seperti itu.
HowCome punya mesin share yang lain: rasa **"anjir, gue baru tahu cara kerjanya"** yang ingin dibagikan, plus topik yang aman dibagikan ke grup keluarga/kantor.

### P2. Jawaban dibuka terlalu cepat, lalu bagian tengah jadi kuliah
Lihat 2b. Grafik like yang datar setelah detik ke-2 adalah buktinya: bagian tengah tidak punya satu pun momen "wah". Avg watch 11–22 dtk dari 70–86 dtk berarti ¾ penonton pergi sebelum payoff.

### P3. Tidak ada format seri yang dikenali
HowCome adalah satu format yang diulang persis sama: pembuka *"kalau kamu…, kamu udah punya X"*, penutup *"selamat kamu udah bikin X, habis ini mau kita bongkar apa"*. Penonton langsung mengenali format, tahu ada payoff di akhir, lalu follow untuk episode berikutnya dan ikut usul topik lewat komentar.
Kita: tiap video beda bentuk, dan akun ini masih mencampur service iPhone, sains rice cooker, folklore, dan horor. Nama akun `serviceiphonebandungvvip` juga tidak memberi sinyal "channel horor-sains". Konversi follower kita 0,27–0,53% per video.

### P4. Jarak posting merusak gelombang kedua
Video kita meledak di **hari ke-2–3** (ketindihan puncak 27 Nov, ngaca puncak 6 Des). Video baru yang diposting di tengah gelombang (hypnic jerk 5 Des) tidak mendapat penonton baru. Dari 25 Nov sampai 5 Des ada 10 video dalam 11 hari.

### P5. Kepadatan Sunda + kata kasar membatasi jangkauan (hipotesis, perlu dites)
- Kata yang paling sering muncul di komentar ketindihan dan ngaca: "bahasa sunda", "orang sunda", "sunda pisan". Penonton luar Sunda sadar ini konten Sunda. HowCome memakai bahasa Indonesia santai yang dipahami seluruh Indonesia.
- Gaya dihijiin adalah ciri khas channel dan **tidak boleh dihapus** (AGENTS.md). Yang perlu dites adalah **kadarnya**: kalimat inti mekanisme memakai Indonesia, sedangkan Sunda dipakai untuk bumbu ("maneh", reaksi, punchline).
- Subtitle ngaca memuat makian (`anj*ng, g*blok, b*ngsat`, `k*ntol` di penutup). Ngaca tetap tembus 150K, jadi dampaknya belum terbukti. Tapi makian berisiko membuat video tidak direkomendasikan ke semua umur dan membuatnya tidak aman dibagikan ke grup keluarga. Itu bertentangan dengan P1.

### P6. Angka dan nama institusi dibacakan
"Menurut data Cleveland Clinic, 60–70 persen" dan "tahun 2010, 50 orang, 10 menit, 25 watt" memutus alur cerita. HowCome hampir tidak pernah membacakan sumber. Faktanya tetap diverifikasi, tapi dicantumkan di caption atau teks layar kecil, bukan di VO.

---

## 4. Yang TIDAK bisa disimpulkan dari data ini
- Kita tidak punya data analitik HowCome (retensi, share). Perbandingan hanya dari struktur naskah. Jumlah pengikut dan umur akun HowCome yang jauh lebih besar juga memberi mereka kolam penonton awal yang lebih besar.
- Satu video meledak (ngaca) belum cukup untuk memastikan baris "tag teman" adalah penyebab tunggal. Perlu 2–3 video lagi dengan pemicu share serupa.

---

## 5. Contoh: hypnic jerk ditulis ulang dengan mesin HowCome

Draf ini hanya untuk menunjukkan bentuknya. Klaim mekanisme hypnic jerk masih **dugaan ilmiah** dan wajib dicek ulang dengan `claims.json` sebelum dipakai.

| Dtk | Baris | Fungsi |
|---|---|---|
| 0 | Maneh baru merem, terus… *jeduk!* kaki nyentak kayak jatuh dari gedung. | Hook POV |
| 3 | Coba sekarang maneh jadi otaknya. | Format "maneh membangun" |
| 5 | Tugas maneh: matiin badan biar bisa tidur. Jadi otot-ototnya maneh lemesin. | Solusi 1 |
| 9 | Tapi maneh lemesinnya kebut-kebutan. Ototnya ngedrop sekaligus. | Masalah 1 |
| 12 | Sensor keseimbangan di kuping kaget: "Eh, kok badan tiba-tiba ngejeblog?" | Masalah 2 (analogi) |
| 16 | Buat dia, rasanya persis kayak lagi jatuh. | Akibat |
| 18 | Jadi maneh, si otak, panik. Pencet tombol darurat: semua otot kaki tegang sekaligus! | Solusi panik |
| 22 | *Jeduk.* Badan maneh nyentak. INNAMAA SYUDUDUU!! | Klimaks (1×) |
| 25 | Tapi kenapa malem ini kejadian, kemarin nggak? | Masalah 3 |
| 28 | Soalnya tadi siang maneh ngopi tilu gelas. Otak maneh masih ngegas, badan udah ngerem. | Jawaban dalam bentuk aksi |
| 33 | Kayak motor digas sambil direm. Ngejedug. | Analogi |
| 36–55 | (2–3 siklus lagi: kurang tidur → stres → …, tiap siklus "tapi…/jadi…") + 1 kalimat Arab random berjarak dari INNAMAA | Tangga |
| 55 | Dokter nyebut ini *hypnic jerk*. Hampir semua orang pernah. Bukan jin. | **Nama baru dibuka di akhir** |
| 60 | Tag temen maneh yang kalau tidur suka nyentak-nyentak. | **Pemicu share** |
| 63 | Maneh baru aja jadi otak yang panik. Besok kita bongkar apa lagi? | Penutup format seri |

---

## 6. Aturan baru (tambahkan ke checklist naskah)

1. **Jawaban/nama fenomena dilarang keluar sebelum 70% durasi.** Kalimat "itu bukan hantu" juga termasuk jawaban.
2. **Bagian tengah wajib berbentuk tangga:** minimal 4 siklus "tapi… → jadi…" yang masing-masing berupa aksi atau akibat yang bisa dilihat. Satu siklus maksimal 12 dtk. Kalimat penjelasan pasif ("otak mengirim sinyal ke…") harus diubah menjadi aksi ("maneh, si otak, pencet tombol darurat").
3. **Satu pemicu share eksplisit per video** di 60–80% durasi: tag teman, tantangan, atau "kirim ke orang yang suka X". Ini satu-satunya pola yang terbukti dari data kita.
4. **Tidak membacakan angka atau nama sumber** kecuali angkanya sendiri yang mengejutkan. Sumber taruh di caption.
5. **Satu format pembuka dan penutup yang selalu sama** untuk semua video horor-sains, supaya penonton mengenali seri. Contoh penutup: *"…Besok urang bongkar naon deui? Tulis di komentar."*
6. **Jarak posting minimal 3 hari, dan jangan posting saat video sebelumnya sedang di hari ke-2–3 gelombang FYP.** Cek grafik harian dulu sebelum upload.
7. **Tes kadar bahasa (2 video berikutnya):** kalimat mekanisme memakai Indonesia, Sunda untuk "maneh", reaksi, dan punchline. Tanpa makian di VO/subtitle. Bandingkan share % dan avg watch dengan ngaca.
8. Pertimbangkan memisahkan identitas akun dari service iPhone (nama/bio yang jelas horor-sains). Ini keputusan bisnis pemilik channel.
