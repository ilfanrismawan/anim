---
doc_type: topic_research_round
round: horror_round3_2026-11-29
phase: "0 Discover / Verify (skill educational-3d-director)"
based_on: [Assets/dokumen/learnings/2026-11-ketindihan-tiktok-performance.md, AGENTS.md]
files: [topic_candidates.json, ranked_topics.json, claims.json, sources.json]
validation: "validate_research.py: 11 klaim, 0 error, 2 warning (1 unverified, 1 disputed)"
---

# Riset topik horror, putaran 3 (29 Nov 2026)

> **Untuk AI/agent:** daftar kandidat Fase 0. Belum ada naskah, aset, atau render.
> Kolom `inspected` di `sources.json` mencatat apakah full text benar-benar dibaca. Sumber yang hanya dibaca dari ringkasan pencarian **belum boleh** jadi satu-satunya dasar narasi.

## Filter (dari AGENTS.md dan file pelajaran ketindihan)
1. Uji "aku pernah!"
2. Hook POV orang kedua di detik 0–2
3. Ikatan folklore, sebaiknya Sunda
4. Penutup yang menenangkan, tanpa mengejek kepercayaan
5. Durasi 40–55 dtk dan bisa memakai ulang aset

Topik yang sudah ada di project (24 topik, daftarnya ada di `topic_candidates.json` → `excluded_already_in_project`) tidak diulang.

## Peringkat

Skor memakai rubrik skill (`rank_topics.py`). Fam dan Rel adalah rating editorial 1–10.

| # | Skor /5 | Fam | Rel | Topik | Status |
|---|---|---|---|---|---|
| 1 | **4,68** | 10 | 10 | Mimpi gigi copot = ada yang mau meninggal? | **verified** (sains) |
| 2 | 4,67 | 8 | 10 | Sit uncuing: tanda ada yang meninggal? | qualified |
| 3 | 4,58 | 8 | 8 | Kunang-kunang = kuku orang mati? | qualified |
| 4 | 4,17 | 9 | 8 | Telinga berdenging: ada yang ngomongin? | qualified |
| 5 | 4,08 | 10 | 7 | Déjà vu | research_required |
| 6 | 3,29 | 9 | 6 | Anjing melolong tengah malam | research_required (sains disputed) |

## 1. Mimpi gigi copot (rekomendasi utama)
- **h3-c01 (verified, full text dibaca):** Rozen & Soffer-Dudek, *Frontiers in Psychology* 2018, n=210. Mimpi gigi copot berkaitan dengan **rasa tegang di gigi, gusi, atau rahang saat bangun**, dan tidak berkaitan dengan stres. Yang berkaitan dengan stres justru mimpi jatuh dan tercekik. Penulis menyebut hasilnya *preliminary*, dan desainnya potong-lintang.
- **h3-c02 (verified):** 39,0% responden studi Yu (2012) pernah mengalaminya. Ini lolos uji "aku pernah!".
- **h3-c03 (qualified):** di primbon Jawa, gigi atas dikaitkan dengan keluarga laki-laki dan gigi bawah dengan keluarga perempuan. **Varian Sundanya belum ditemukan**, jadi tanyakan ke pemilik channel.
- Diferensiasi 4/5 karena detikInet sudah menulis "menurut sains". Pembeda channel ini ada di visual 3D rahang yang tegang saat tidur, plus gaya dihijiin.
- Draf hook (Sunda wajib dicek): "Maneh pernah ngimpi huntu potong, terus dicarekan: bisi aya nu maot?"
- Ending: "mungkin cuma rahang maneh nu tegang pas sare". Part 2: "kenapa ngimpi ragrag?" (mimpi jatuh, yang di studi yang sama berkaitan dengan stres).
- Aset: `SET_bedroom` dan `CHR_kid` dari ketindihan. Yang perlu dibuat baru hanya rahang dan gigi stylized. **Feasibility paling tinggi.**

## 2. Sit uncuing
- **h3-c04 (verified, IPB):** *Cacomantis merulinus*. Siulannya tinggi empat nada dan **biasanya terdengar pagi dan sore**. Burung ini parasit sarang (anaknya menyingkirkan telur inang) dan membantu petani karena memakan ulat.
- ⚠ **Koreksi dari draf sebelumnya:** hook "tengah peuting" tidak sesuai sumber. Ganti dengan sore atau sareupna, yang juga nyambung dengan set kélong wewe.
- **h3-c05 (qualified):** mitos pertanda kematian hanya bersumber media populer. Jurnal Unpad gagal dibuka karena situs jurnalnya sedang di-suspend.

## 3. Kunang-kunang = kuku orang mati
- **h3-c08 (verified, RSC):** cahayanya berasal dari oksidasi luciferin yang dibantu luciferase, dan butuh oksigen, ATP, serta magnesium. Klaim "cahaya dingin" **tidak ada** di sumber, jadi jangan dipakai.
- **h3-c09 (qualified):** mitos Jawa dan Madura, asal-usulnya tidak diketahui. Sumbernya blog dan media. Visualnya paling kuat (bioluminesensi makro), tapi kunang-kunang makin jarang dilihat, jadi Fam 8.

## 4. Telinga berdenging
- **h3-c06 (verified, NIDCD/NIH):** 10–25% orang dewasa mengalami tinnitus. Pemicunya antara lain suara keras, kotoran telinga, atau infeksi.
- Mitos "ada yang ngomongin" hanya bersumber dari Halodoc (populer). Varian "ada makhluk lewat" belum ada sumbernya.

## Ditolak atau ditahan
- **Suara kuntilanak = burung serak jawa:** tidak ada sumber yang mengaitkan keduanya. Ditolak karena hanya hipotesis.
- **Déjà vu:** angka ~60% (Brown 2003) belum dibuka dari sumber primernya, dan ikatan folklorenya lemah.
- **Anjing melolong:** sumbernya sendiri bilang penyebabnya belum diketahui, dan butuh aset anjing baru.

## Sumber yang gagal dibuka (jangan dicoba ulang dengan URL yang sama)
PMC6168631 (diblokir captcha, tapi isinya sama dengan Frontiers yang sudah terbaca), PubMed (wajib cookie), Live Science (403), dan jurnal Unpad Lopian (situsnya di-suspend).
