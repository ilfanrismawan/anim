---
doc_type: topic_research_round
round: iphone_round4_2026-11-29
phase: "0 Discover / Verify (skill educational-3d-director)"
files: [topic_candidates.json, ranked_topics.json, claims.json, sources.json]
validation: "validate_research.py: 12 klaim, 0 error, 3 warning (unverified)"
---

# Riset topik iPhone, putaran 4 (29 Nov 2026)

> **Untuk AI/agent:** daftar kandidat Fase 0. Kolom `inspected` di `sources.json` mencatat apakah full text benar-benar dibaca.
> Klaim `unverified` **tidak boleh** dinarasikan sebagai fakta. Jangan mengklaim detail internal Apple yang tidak dipublikasikan.

Topik yang sudah ada di project dilewati: T01–T30, iPhone round 1–3, touchscreen, dan wireless charging. Daftar lengkapnya ada di `topic_candidates.json`.

Topik dipilih memakai filter yang sama dengan horror: uji "aku pernah!", hook POV orang kedua, dan ending yang membayar (di sini berupa tips praktis).

## Peringkat

Skor memakai rubrik skill (`rank_topics.py`). Fam dan Rel adalah rating editorial 1–10.

| # | Skor /5 | Fam | Rel | Topik | Status |
|---|---|---|---|---|---|
| 1 | **4,90** | 10 | 10 | "Aksesori ini mungkin tidak didukung" | qualified (2 dokumen Apple dibaca) |
| 2 | 4,53 | 9 | 9 | "Cairan terdeteksi di konektor USB-C" | qualified |
| 3 | 4,47 | 9 | 10 | True Tone hilang / "Komponen tidak dikenal" setelah ganti LCD | qualified |
| 4 | 4,45 | 8 | 9 | Foto panorama "hantu" (crossover horror) | qualified |
| 5 | 4,35 | 9 | 9 | Titik hijau di foto malam (crossover horror) | research_required |
| 6 | 3,80 | 8 | 7 | Garis hijau di layar | research_required |
| 7 | 3,77 | 9 | 6 | Sinyal iPhone "jelek" | research_required |

## 1. Aksesori tidak didukung (rekomendasi utama)
- **i4-c01 (verified, Apple 101565):** penyebab resmi alert ini adalah aksesori rusak, aksesori tidak bersertifikat atau tidak didukung, atau **port kotor/rusak**.
- **i4-c02 (verified, Apple Platform Security):** aksesori MFi membawa IC dari Apple yang mengirim sertifikat dan menjawab *challenge* dengan respons bertanda tangan. Aksesori yang tidak terautentikasi hanya mendapat akses audio analog dan sebagian kecil kontrol UART.
- **i4-c03 (qualified):** hubungan "alert ini = autentikasi gagal" adalah inferensi. Di VO pakai "salah satu penyebabnya".
- Visual: "salaman" chip dan sertifikat di kepala kabel (konseptual), lalu twist "kadang cuma lubangnya kotor". Endingnya membayar dengan tips bersihkan port.
- Aset bisa dipakai ulang dari iPhone dan kabel di video wireless dan holder motor.

## 2. Cairan terdeteksi di USB-C
- **i4-c08 (verified, Apple 102643):** alert ini ada di iPhone XS ke atas. Alasannya **pin bisa berkarat dan rusak permanen**, dan ada opsi override darurat.
- **i4-c09 (unverified):** cara deteksinya (resistansi antar-pin) hanya dugaan iFixit. Naskah difokuskan ke *kenapa*, yaitu korosi.

## 3. Riwayat komponen layar
- **i4-c04–c06 (verified, Apple 103256):** pesan Unknown Part tidak menghalangi pemakaian. True Tone, Multi-Touch, sensor cahaya, dan kalibrasi warna bisa terganggu. Menunya ada di Umum → Info → Riwayat Komponen & Servis. Label "Used" muncul di iPhone 15+ dengan iOS 18.
- **i4-c07 (unverified):** penjelasan "data kalibrasi ada di chip display" hanya anekdot forum, jadi jangan dinarasikan.
- Sangat relevan untuk pembeli iPhone bekas. Endingnya tips cek sebelum beli.

## 4. Panorama "hantu"
- **i4-c11 (qualified, 9to5Mac dibaca):** foto viral 2023 itu kemungkinan panorama yang tidak sengaja. Subjek bergerak saat kamera menyapu, lalu pose-pose yang berbeda ikut dijahit. Ini satu kasus, bukan pernyataan Apple.

## Ditahan
- **Titik hijau di foto malam:** satu-satunya sumber (forum Apple Community) redirect atau hilang. Butuh referensi optik lens ghosting. Temanya juga beririsan dengan horror `orb-foto`.
- **Sinyal iPhone:** fakta modemnya ada (iPhone Air memakai C1X, 17 Pro Max memakai Qualcomm X80), tapi klaim inti "sinyal jelek" tidak bersumber, jadi risikonya tinggi.
- **Garis hijau di layar:** belum ada sumber teknis.
