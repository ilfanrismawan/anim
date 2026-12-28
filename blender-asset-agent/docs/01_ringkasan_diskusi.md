# Ringkasan Diskusi: Membangun AI Agent dan Model Pembuat Aset 3D Blender

Disusun 20 November 2026 dari diskusi setelah proyek video *astronaut-mikrogravitasi*. Dokumen ini merangkum
cara berpikir, arsitektur, dan cara kerja agen; daftar riset ada di `02_riset_dan_referensi.md`, langkah
konkret ada di `03_rekomendasi_dan_checklist.md`, jadwal fase ada di `../ROADMAP.md`.

---

## 1. Pelajaran dari proyek astronaut

Hampir tidak ada hasil yang benar di percobaan pertama:

| Masalah | Cara ditemukan | Penyebab | Perbaikan |
|---|---|---|---|
| Permukaan Bumi dan seluruh frame SHOT_09 hitam | rata-rata kecerahan frame ≈ 0 | shadow acne Eevee di skala Bumi | Bumi lokal tanpa bayangan |
| Bumi abu-abu dari dekat | contact sheet | stasiun tepat di atas es kutub | Bumi diputar |
| Kamera menembus dinding kabin (SHOT_16) | contact sheet | posisi kamera di luar lorong | kamera sepanjang sumbu lorong |
| Stasiun "hilang" (SHOT_14) | proyeksi posisi ke layar | tenggelam di kilau matahari | kamera dipindah |
| Lempeng lorong lift menembus kabin | motion strip | koleksi lorong punya lantai/atap | lorong lokal tanpa lempeng |
| File render ke `C:\renders` | file tidak ditemukan | path relatif | path absolut |

**Kesimpulan utama:** kualitas datang dari **loop** *tulis → jalankan → render → lihat → diagnosis → perbaiki*,
bukan dari tebakan sekali jadi. Jadi model terbaik adalah model yang unggul **di dalam loop itu**.

---

## 2. Arsitektur sistem

```
Prompt / gambar referensi
      │
 [Planner]  → daftar bagian, ukuran (cm), material, gaya
      │
 [Coder LLM] → script bpy di atas helper DSL (am3d)
      │
 [Guard]    → tolak kode berbahaya / melanggar kontrak
      │
 [Runner Blender headless] → .blend + cek geometri + render kamera TETAP
      │
 [Critic]   → cek angka + VLM dengan rubrik → skor + masalah + perbaikan
      │
 ulang ke Coder sampai lolos ──► simpan aset + log trajektori (bahan training)
```

Komponen yang sering diremehkan:
- **Helper DSL:** model lebih andal menulis di atas API kecil dan stabil daripada `bpy` mentah, yang namanya
  berubah antarversi Blender.
- **Kamera dan lampu dikunci runner:** model tidak bisa menyembunyikan cacat dari critic.
- **Log trajektori:** setiap iterasi (benar maupun salah) menjadi data training.

Prototipe semua komponen ini ada di folder ini (`asset_lib/`, `blender_side/`, `agent/`, `prompts/`).

---

## 3. Cara membuat modelnya

### 3.1 Memilih model dasar
- **Coder:** model kode open-weight 7–14B (keluarga Qwen-Coder, DeepSeek-Coder, atau penerusnya).
- **Critic:** model vision-language open-weight (keluarga Qwen-VL, InternVL, atau penerusnya).
- Cek leaderboard terbaru dan **lisensi** sebelum memilih.

### 3.2 Data (bagian tersulit)
1. Korpus dasar: dokumentasi `bpy`, add-on open source (cek lisensi, banyak yang GPL), tanya-jawab Blender.
2. **Data sintetis terverifikasi eksekusi:** generator prosedural berparameter → jalankan di Blender → buang yang
   gagal → render → beri caption dengan VLM. Hasilnya pasangan *(teks/gambar → kode)* yang pasti bisa jalan.
3. **Trajektori perbaikan:** *kode salah + feedback → kode benar*. Ini mengajari model memperbaiki, bukan
   hanya menulis.

### 3.3 Tahap training
| Tahap | Metode | Tujuan |
|---|---|---|
| A | SFT dengan LoRA/QLoRA | menguasai DSL dan pola kode yang benar |
| B | RL dengan reward terverifikasi (GRPO) | kode jalan, geometri sehat, cocok dengan prompt |
| C | RL multi-giliran | memperbaiki diri dari render miliknya sendiri |
| D | DPO dari preferensi seniman | selera artistik |

Komponen reward otomatis: kode jalan (exit code), geometri sehat (manifold, normal, tidak saling tembus),
kesesuaian dengan prompt (CLIP/SigLIP, pertanyaan ke VLM), kemiripan dengan referensi (DreamSim/LPIPS),
estetika (aesthetic predictor, VLM juri dengan rubrik).

**Bahaya reward hacking:** model bisa "menipu" juri. Penangkalnya kamera tetap, cek geometri yang tidak bisa
diakali, dan audit acak oleh manusia.

### 3.4 Realisme dan bentuk organik
- Primitif + subdivision mentok di gaya stylized.
- Sekitar 70% kesan realistis datang dari **material dan cahaya**: pakai pustaka PBR/HDRI CC0, render final Cycles.
- Detail organik lewat **Geometry Nodes** (scatter, erosi, retakan).
- Wajah, hewan, kain: model **image-to-3D** open source, lalu LLM merapikan, memberi material, rig, dan layout.

---

## 4. Lapisan kemampuan yang dibutuhkan

1. **Teknis:** kode `bpy` benar, logika spasial 3D, skala nyata, geometri bersih.
2. **Pemahaman objek:** struktur dan fungsi benda, perilaku material, gaya dan era desain.
3. **Persepsi visual:** bisa membaca render dan menemukan masalah (critic VLM).
4. **Sense of art:** siluet dan proporsi, hierarki detail, harmoni warna dan material, ketidaksempurnaan yang
   disengaja, konsistensi gaya, sinematografi.
5. **Kemampuan agen:** merencanakan, memperbaiki penyebab (bukan gejala), memakai alat, disiplin versi file.
6. **Kapabilitas produksi:** aset siap animasi (anchor, rig, kontrol), performa, konsistensi antar-aset.

### Tingkat kualitas

| Tingkat | Ciri | Didorong oleh |
|---|---|---|
| 1 Bisa jalan | tanpa error | DSL, prompt jelas |
| 2 Benar | proporsi dan geometri benar | cek otomatis, loop perbaikan |
| 3 Meyakinkan | material dan detail realistis | pustaka PBR, critic visual, SFT |
| 4 Indah | siluet, palet, komposisi enak | preferensi seniman (DPO), rubrik estetika |
| 5 Berkarakter | gaya khas, bisa diarahkan | data gaya terkurasi, RL multi-giliran |

Model yang hanya dilatih menulis kode berhenti di tingkat 2. Untuk tingkat 4–5, model harus dilatih **melihat**
dan **menilai**, dan penilaian itu berakar pada selera manusia.

---

## 5. Bagaimana agen menemukan kesalahan dan melakukan testing

### Lapis 1: angka pada gambar dan file
- Frame hitam/kosong: rata-rata kecerahan < 2.
- Frame macet: hash frame sama dengan sebelumnya.
- Resolusi, fps, jumlah frame: ffprobe.
- Over/under exposure: histogram (persen piksel di 0 atau 255).
- Audio: loudness (LUFS) dan true peak.

### Lapis 2: tanya langsung ke scene 3D
- Subjek di dalam frame? Proyeksikan posisi ke layar (`world_to_camera_view`).
- Kamera menembus dinding? `scene.ray_cast` dari kamera ke subjek.
- Objek melayang/saling tembus? Titik terendah, BVH overlap.
- Animasi deterministik? Lompat ke frame lain lalu kembali; transformasi harus identik.
- Kontrol berfungsi? Ubah nilai, ukur hasilnya.

### Lapis 3: mata (VLM critic)
- Render dari kamera tetap yang dipilih sistem.
- Pertanyaan spesifik dan rubrik, jawaban JSON.
- VLM bisa berhalusinasi, jadi selalu dikombinasikan dengan lapis 1–2.

### Lapis 4: diagnosis (metode ilmiah)
Hipotesis → eksperimen terisolasi (ubah satu variabel per render, render kecil) → kesimpulan → perbaikan yang
menyasar penyebab → uji ulang. Contoh nyata: SHOT_09 hitam dibisect dengan mematikan stasiun, ring, clip, lalu
bayangan; hanya mematikan bayangan yang membuat frame terang.

### Lapis 5: piramida testing
```
       render final + review manusia        (mahal, sekali)
      motion test resolusi rendah            (gerak, timing)
     still per shot / contact sheet          (framing)
    cek scene: proyeksi, ray cast, determinisme
   cek statis: kode valid, guard, file, hash   (murah, setiap perubahan)
```
Gagal secepat dan semurah mungkin. Setelah memperbaiki, jalankan ulang semua cek (regression).

### Agen belajar dari bug
- Setiap bug baru menjadi cek otomatis baru.
- Trajektori diagnosis menjadi data training.
- Benchmark berisi scene yang sengaja dirusak untuk mengukur kemampuan menemukan kesalahan.

---

## 6. Cloud GPU dan VM

- Proyek dibawa ke VM **lewat Git** (repo privat), bukan disalin manual. Yang masuk Git hanya kode, prompt, contoh.
- Data besar (dataset, checkpoint, `.blend`) di **network volume** penyedia, object storage (S3/R2), atau
  Hugging Face Hub privat.
- Di VM: `git clone`, Blender Linux versi sama (headless), Ollama atau vLLM, lalu jalankan agen.
- Lokal untuk pengembangan dan uji kecil; VM hanya untuk generasi data massal, fine-tuning, dan RL.
- Matikan VM setelah selesai, simpan checkpoint berkala, jangan taruh API key di Git.

Detail perintah setup ada di `../ROADMAP.md`, bagian *Cloud*.
