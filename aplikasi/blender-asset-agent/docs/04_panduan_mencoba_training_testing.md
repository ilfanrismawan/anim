# Panduan: Mencoba, Melatih, dan Menguji Agen + Model

Tiga bagian: (A) cara mencoba agen dengan model sekarang, (B) cara membuatnya lebih pintar, (C) cara menguji
apakah benar-benar lebih pintar. Disusun 21 November 2026.

Peta file yang dipakai:

| File | Untuk |
|---|---|
| `coba_agen.ps1` | mencoba agen dengan satu perintah |
| `benchmark/prompts.jsonl` | 20 prompt uji tetap (10 kategori), **tidak boleh** dipakai untuk training |
| `benchmark/run_benchmark.py` | menjalankan semua prompt uji dan membuat ringkasan skor |
| `training/build_sft_dataset.py` | mengubah log trajektori menjadi data training |
| `training/sft_lora.py` | template fine-tuning QLoRA (perlu GPU NVIDIA; **belum dijalankan** di proyek ini) |

---

## A. Mencoba agen dan model

### Persiapan (sekali saja, sudah dilakukan di PC ini)
- Blender 5.2.3, Python 3.9, Pillow.
- Ollama (Scoop) dengan model `qwen2.5-coder:7b` dan `qwen2.5vl:7b` di `D:\ollama-models`.

### Cara paling mudah
Buka PowerShell di folder `D:\Anim\aplikasi\blender-asset-agent`, lalu:

```powershell
.\coba_agen.ps1 -Prompt "a ceramic coffee mug with a handle" -Name mug
```

Skrip ini menyalakan server Ollama bila belum jalan, menjalankan agen (maksimal 3 iterasi), lalu membuka gambar
review hasil terbaik. Hasil: `runs\mug\best\asset.blend` (buka di Blender) dan `runs\mug\best\asset.py`.

Opsi:
- `-NoCritic`: lewati critic VLM (sekitar 5 menit lebih cepat per iterasi di CPU; hanya cek geometri).
- `-Iters 5`: lebih banyak kesempatan memperbaiki.
- `-Coder qwen2.5-coder:14b`: model lain (harus di-`ollama pull` dulu; 14B terlalu berat untuk RAM 14 GB).

### Yang perlu diperhatikan
- Di PC ini model berjalan di CPU: sekitar 1,6 token/detik, jadi **8–10 menit per iterasi**, ditambah sekitar
  5 menit kalau critic VLM dipakai.
- Tulis prompt dalam bahasa Inggris, singkat, dan sebut bagian pentingnya ("with a handle", "four legs").
- Mulai dari benda sederhana (perabot, peralatan dapur). Benda organik (hewan, wajah) belum cocok untuk
  pendekatan primitif.

### Memakai model yang lebih kuat tanpa GPU sendiri
Agen memakai API OpenAI-compatible, jadi bisa diarahkan ke penyedia hosting model open-weight:

```powershell
$env:AGENT_API_KEY = "kunci-dari-penyedia"
python agent/agent.py --prompt "..." --name test --coder-url https://<endpoint-penyedia>/v1 --coder-model <nama-model>
```

---

## B. Membuat agen dan model lebih pintar

Ada dua jalur yang saling melengkapi. **Mulai dari jalur 1**: lebih murah, cepat terasa, dan hasilnya sekaligus
menjadi data untuk jalur 2.

### Jalur 1: memperbaiki sistem (tanpa training)

Ini yang sudah kita lakukan pada meja samping: dari gagal (bentuk tenda) menjadi lolos di iterasi pertama, tanpa
melatih model sama sekali.

1. **Jalankan benchmark**, lalu kelompokkan kegagalan menurut jenisnya (lihat bagian C).
2. **Perbaiki penyebab yang paling sering**, satu per satu:
   - Model mengarang fungsi → tambahkan fungsi itu ke DSL `am3d`, atau perjelas daftar API di prompt.
   - Salah tata letak → tambahkan aturan penalaran dan **contoh** di `prompts/coder_system.md` (untuk model 7B,
     satu contoh lebih berpengaruh daripada aturan panjang).
   - Feedback tidak membantu → ubah pesan cek agar menyebut bagian, jarak, dan tindakan.
   - Cacat lolos tanpa terdeteksi → tambahkan cek otomatis baru di `blender_side/run_and_render.py`
     (seperti cek "bagian melayang").
3. **Ukur ulang dengan benchmark yang sama.** Simpan perubahan hanya jika angkanya naik.

### Jalur 2: melatih model (fine-tuning)

**Langkah 1: kumpulkan data.** Setiap kali agen dijalankan, semua iterasi otomatis dicatat di
`dataset/trajectories.jsonl`. Untuk training yang berguna dibutuhkan **ribuan** contoh lolos, bukan puluhan.

- Buat daftar ratusan sampai ribuan prompt latihan yang berbeda dari benchmark (variasi kategori × gaya ×
  material × ukuran).
- Jalankan agen untuk semua prompt itu. Di PC ini terlalu lambat (±10 menit per iterasi); gunakan VM cloud atau
  model yang lebih kuat lewat API sebagai "guru", yang menghasilkan data bagus lebih cepat.

**Langkah 2: buat dataset.**

```powershell
python training/build_sft_dataset.py
```

Skrip ini mengambil iterasi pertama yang lolos dari setiap run sebagai contoh **direct** (prompt → kode benar),
dan pasangan **repair** (kode gagal + feedback → kode yang lolos) bila ada. Prompt benchmark, contoh tulisan
tangan, dan kode duplikat otomatis dibuang. Saat ini (21 Nov 2026) baru menghasilkan **1 contoh** dari 6 record:
masih jauh dari cukup.

**Langkah 3: fine-tuning LoRA di GPU sewaan** (lihat `ROADMAP.md`, bagian *Cloud*):

```bash
git clone <repo-mu> && cd blender-asset-agent
pip install torch transformers datasets peft trl bitsandbytes accelerate
python training/sft_lora.py --base Qwen/Qwen2.5-Coder-7B-Instruct --out training/out/qwen7b-am3d-lora
```

`sft_lora.py` adalah **template yang belum pernah dijalankan** di proyek ini. Nama argumen library Hugging Face
sering berubah antarversi, jadi sesuaikan dengan dokumentasi terbaru kalau muncul error.

**Langkah 4: pakai model hasil training di Ollama.** Gabungkan adapter LoRA ke model dasar, konversi ke GGUF
(skrip `convert_hf_to_gguf.py` dari llama.cpp), kuantisasi (misalnya Q4_K_M), buat `Modelfile`, lalu
`ollama create am3d-coder -f Modelfile`. Setelah itu model bisa dipakai di agen: `-Coder am3d-coder`.

**Langkah berikutnya** (lihat ROADMAP Fase 5–6):
- **RL dengan reward terverifikasi (GRPO):** reward = kode jalan + lolos cek geometri + skor critic. Model belajar
  dari mencoba sendiri, bukan hanya meniru contoh.
- **DPO dari preferensi manusia:** kamu memilih render mana yang lebih bagus dari dua pilihan; ini yang mengajarkan
  selera artistik.

### Melatih critic juga
Uji kita menunjukkan VLM 7B sering melewatkan detail geometri. Critic bisa ditingkatkan dengan:
- menambah cek otomatis untuk hal yang bisa diukur (melayang, saling tembus, terpotong kamera);
- memberi critic pertanyaan spesifik per kategori ("apakah setiap kaki menyentuh lantai?");
- nanti, fine-tuning VLM dengan contoh render yang diberi label masalahnya oleh manusia.

---

## C. Menguji: apakah benar-benar lebih pintar?

### Aturan emas
1. **Benchmark tetap dan terpisah.** `benchmark/prompts.jsonl` tidak boleh masuk data training
   (`build_sft_dataset.py` otomatis membuangnya). Kalau dilanggar, skor naik palsu karena model hanya menghafal.
2. **Ubah satu hal per percobaan** (prompt, DSL, model, atau cek), lalu jalankan benchmark yang sama.
3. **Catat setiap hasil** dengan tag yang jelas, supaya bisa dibandingkan.

### Menjalankan benchmark

```powershell
# semua 20 prompt (di CPU ini bisa 5–10 jam; jalankan semalaman, atau pilih beberapa id)
python benchmark/run_benchmark.py --tag qwen7b_base --coder-model qwen2.5-coder:7b
python benchmark/run_benchmark.py --tag qwen7b_base --coder-model qwen2.5-coder:7b --ids furn_01 kitch_01 tool_01

# setelah perubahan, jalankan lagi dengan tag lain lalu bandingkan
python benchmark/run_benchmark.py --tag qwen7b_prompt_v3 --coder-model qwen2.5-coder:7b
```

Ringkasan tersimpan di `benchmark/results/<tag>/summary.json`:

| Metrik | Arti | Target awal (ROADMAP Fase 1) |
|---|---|---|
| `ran_first_try_%` | kode jalan di percobaan pertama | naik terus |
| `any_ran_%` | kode jalan di salah satu iterasi | ≥ 90% |
| `passed_%` | lolos semua cek + skor ≥ 7,5 | **≥ 60%** |
| `mean_iterations_to_pass` | rata-rata iterasi sampai lolos | turun |
| `mean_best_score` | skor terbaik rata-rata | naik |

### Penilaian manusia (wajib untuk kualitas visual)
Angka otomatis tidak cukup untuk menilai keindahan. Secara berkala:
- Buka `review_sheet.png` dari semua prompt benchmark.
- Beri nilai 1–5 untuk "dikenali", "proporsi", dan "layak pakai", sebaiknya tanpa tahu versi mana yang dinilai
  (blind).
- Bandingkan dengan penilaian critic: kalau sering berbeda, critic perlu diperbaiki.

### Tes untuk alatnya sendiri
- Setiap cek baru diuji pada aset yang **seharusnya lolos** dan yang **seharusnya gagal** (seperti cek
  "bagian melayang": stool lolos, pegangan laci tertangkap).
- Simpan contoh-contoh itu sebagai regression test, lalu jalankan ulang setelah mengubah runner.

### Siklus kerja yang disarankan

```
jalankan benchmark ─► lihat kegagalan terbanyak ─► perbaiki SATU hal ─► jalankan benchmark lagi
        ▲                                                                        │
        └──────── simpan jika lebih baik, kembalikan jika lebih buruk ◄──────────┘
                    (setiap run juga menambah data untuk fine-tuning)
```
