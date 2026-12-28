# Sense of Art dan Integrasi Skill educational-3d-director

Ditambahkan 21 November 2026. Tujuannya membuat agen lebih "pintar" dan lebih berselera **tanpa training dulu**,
sambil mulai mengumpulkan data yang nanti dipakai untuk melatih selera itu ke dalam model.

## Alur baru

```
Permintaan
   │
   ▼
[Retrieval skill]  ── membaca ~/.claude/skills/educational-3d-director secara langsung (tidak disalin)
   │                   dan memilih bagian yang relevan (BM25, stdlib) di bawah batas karakter
   ▼
[Art director]     ── rancangan desain JSON: konsep, gaya, ukuran (cm), siluet, daftar bagian,
   │                   palet #RRGGBB dengan peran (dominan/sekunder/aksen), detail fokus,
   │                   ketidaksempurnaan, catatan edukasi, hal yang dihindari
   ▼
[Coder]            ── menulis kode am3d mengikuti rancangan (warna hex langsung ke material)
   ▼
[Runner + cek]     ── cek geometri (termasuk bagian melayang) + render kamera tetap
   ▼
[Critic]           ── menilai juga kesesuaian dengan palet, proporsi, dan gaya rancangan
   ▼
[Kamu, di UI]      ── memberi bintang 1–5 (+ catatan) → dataset/preferences.jsonl
```

## Yang ditambahkan

| Bagian | File | Fungsi |
|---|---|---|
| Retrieval skill | `agent/knowledge.py` | Memecah SKILL.md + `references/*.md` per judul bagian, memilih yang relevan. Selalu menyertakan aturan inti: koordinat (asset-contract), kejujuran ilmiah, proses mekanis. File tentang CapCut, narasi, dan riset fakta dilewati karena tidak relevan untuk membuat satu aset. |
| Art director | `prompts/art_director_system.md`, `agent.py --art-director` | Prinsip desain: siluet, proporsi, hierarki detail, kontras nilai, palet 60/30/10, cerita material, ketidaksempurnaan yang disengaja, kejelasan edukasi (bagian mekanisme terpisah, tanpa teks di model, eksagerasi skala dinyatakan). Hasilnya disimpan di `runs/<nama>/brief.json` dan di setiap record trajektori. |
| Warna hex | `am3d.color()` | Semua material am3d menerima `'#RRGGBB'`. Warna dikonversi dari sRGB ke linear dengan benar; tanpa konversi ini warna desainer akan tampak pucat/terlalu terang di Blender. |
| Critic berselera | `prompts/critic_system.md` | Skor estetika kini menilai siluet, kontras nilai, harmoni palet, detail fokus, ketidaksempurnaan, dan kesesuaian dengan rancangan. |
| Konteks 8K | `models/Modelfile.*`, model `am3d-coder-8k`, `am3d-critic-8k` | Varian Ollama dari model yang sama dengan `num_ctx 8192` (default 4096 terlalu kecil untuk handbook + DSL + rancangan). Tidak menambah ruang disk. |
| UI | `ui/index.html`, `ui/server.py` | Gelembung "🎨 Rancangan desain" dengan contoh warna palet dan sumber dari skill; sakelar "Art director" di menu ⋮; bintang ★1–5 pada hasil akhir. |
| Data selera | `dataset/preferences.jsonl` | Setiap penilaianmu: prompt, bintang, catatan, skor otomatis, rancangan, kode, dan path render. |

## Cara pakai

- UI: `.\buka_ui.ps1`. Art director aktif secara default (bisa dimatikan di menu ⋮). Revisi lewat "Balas"
  tidak membuat rancangan baru; ia merevisi kode yang ada.
- CLI: `.\coba_agen.ps1 -Prompt "..." -Name nama` (tambahkan `-NoArt` untuk melewati rancangan).
- Ganti folder skill: `python agent/agent.py ... --art-director --skill-dir D:\path\ke\skill-lain`.

## Bagaimana selera agen tumbuh dari sini

1. **Sekarang (tanpa training):** prinsip desain di prompt + pengetahuan skill + critic dengan rubrik estetika.
2. **Kumpulkan penilaianmu:** beri bintang pada setiap hasil di UI. Catatan untuk nilai ≤ 3 ("warnanya kusam",
   "pegangan terlalu kecil") sangat berharga.
3. **Dengan ~200+ penilaian:** buat pasangan preferensi (hasil dengan prompt mirip, bintang tinggi vs rendah)
   dan latih model coder dengan **DPO**; latih juga critic agar skornya mendekati penilaianmu.
4. **Ukur:** benchmark yang sama (`benchmark/run_benchmark.py`), ditambah penilaian buta oleh manusia.

Konsistensi adalah kuncinya: selera yang dipelajari model adalah selera dari penilaian yang kamu berikan.

## Keterbatasan

- Model 7B di CPU kadang menghasilkan JSON rancangan yang tidak lengkap; agen lalu lanjut tanpa rancangan.
- Rancangan menambah sekitar 4–6 menit per permintaan di CPU (model harus menulis ±400–600 token).
- Retrieval memakai pencocokan kata (BM25), bukan pemahaman makna; untuk skill yang besar, embedding akan lebih baik.

## Hasil uji: mug keramik (21 Nov 2026, `am3d-coder-8k` di CPU)

| Uji | Perubahan | Rancangan | Hasil |
|---|---|---|---|
| v2 | art director pertama | 10×10×**20 cm**, palet putih semua, pegangan "silinder 15 cm" | gagal: `root.children["Handle"]` |
| v3 | + contoh rancangan yang baik, aturan palet dan ukuran | **8×8×10 cm**, palet krem/tan + aksen terakota, pegangan "half torus" | badan berbentuk kotak, torus tergeletak, bibir melayang (tertangkap cek) |
| v4 | + DSL `vessel()` dan `arc()`, argumen toleran | 8×8×10 cm, body = vessel, handle = arc | "lolos" skor 9,0 **padahal jelek**: ketebalan pegangan diisi 8 cm sehingga jadi gumpalan |

Perbaikan setelah v4 (sudah diuji tanpa model):
- **Cek ukuran terhadap rancangan:** v4 sekarang gagal dengan pesan "width 16 cm, brief says 8 cm …".
- **Argumen bernama wajib** untuk `vessel(radius=, height=)` dan `arc(radius=, thickness=)`, plus peringatan
  bila `thickness` atau `wall` tidak masuk akal.
- **Argumen tak dikenal tidak lagi menggagalkan iterasi:** diabaikan dan dilaporkan sebagai peringatan ke coder.
- **UI jujur:** bila critic mati, hasil ditandai "lolos cek otomatis, critic visual tidak aktif".
- Contoh mug yang benar: `examples/mug_reference.py`. Prompt mug di benchmark diganti (teapot), karena mug
  sudah dipakai selama pengembangan.

Pelajaran utama:
1. Untuk model 7B, **satu contoh yang baik** memperbaiki rancangan lebih banyak daripada aturan panjang.
2. **Abstraksi DSL untuk bentuk sulit** (wadah berongga, lengkungan) lebih efektif daripada meminta model menyusunnya
   dari primitif.
3. **Lolos cek ≠ bagus.** Tanpa penilaian visual, model bisa lolos dengan hasil jelek. Setiap cek yang bisa
   diakali harus ditambah cek lain (di sini: ukuran vs rancangan), dan penilaian visual (critic atau kamu) tetap perlu.
