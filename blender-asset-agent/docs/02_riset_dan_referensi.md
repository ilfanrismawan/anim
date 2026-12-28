# Riset dan Referensi yang Direkomendasikan

Daftar paper, model, alat, dan sumber aset yang disebut dalam diskusi, dikelompokkan menurut kegunaannya.

> **Penting, baca dulu.** Nama-nama di bawah disebut dari ingatan dan **belum diverifikasi ulang** di sesi ini
> (tidak ada pencarian web). Detail seperti tahun, penulis, lisensi, dan versi terbaru bisa berbeda.
> Sengaja tidak ditulis URL paper agar tidak ada tautan tebakan: cari judulnya di
> [arXiv](https://arxiv.org), Google Scholar, atau Papers with Code, lalu baca abstraknya sebelum mengandalkannya.
> Bidang ini bergerak sangat cepat; anggap daftar ini titik awal, bukan daftar final.

Kolom **Prioritas**: ★★★ baca/coba dulu, ★★ setelahnya, ★ referensi tambahan.

---

## 1. LLM yang menulis kode Blender / membuat scene 3D

| Nama | Apa yang dipelajari | Prioritas |
|---|---|---|
| **Infinigen** (Princeton) | Generator dunia alam dan interior yang sangat realistis, sepenuhnya prosedural lewat Python Blender, open source. Contoh terbaik bagaimana kode prosedural bisa realistis, dan sumber ide untuk generator data. | ★★★ |
| **BlenderGym** | Benchmark untuk sistem yang mengedit scene Blender lewat kode; berguna sebagai cara mengukur agen. | ★★★ |
| **BlenderAlchemy** | Loop perbaikan iteratif dengan VLM sebagai penilai untuk mengedit material/scene Blender; sangat mirip arsitektur agen kita. | ★★★ |
| **3D-GPT** | LLM sebagai perencana yang memanggil fungsi prosedural (berbasis Infinigen) untuk membuat scene. | ★★ |
| **SceneCraft** | Agen LLM yang menyusun scene Blender dari teks, dengan perbaikan berbasis render. | ★★ |
| **BlenderLLM** | Model yang di-fine-tune khusus untuk menulis script Blender (CAD/objek). Relevan untuk Fase 4. | ★★ |
| **LL3M** | Sistem multi-agen LLM yang menulis kode Blender untuk aset 3D. | ★★ |

Kata kunci pencarian tambahan: *"LLM procedural 3D modeling Blender"*, *"code as 3D representation"*,
*"text-to-CAD LLM"*, *"VLM feedback 3D scene editing"*.

## 2. Model dasar open-weight

| Peran | Keluarga model | Catatan |
|---|---|---|
| Coder | Qwen2.5-Coder (dan penerusnya), DeepSeek-Coder | `qwen2.5-coder:7b` sedang diunduh untuk uji lokal |
| Critic (vision) | Qwen2.5-VL (dan penerusnya), InternVL | `qwen2.5vl:7b` sedang diunduh untuk uji lokal |

Cek leaderboard kode dan vision terbaru, serta lisensi masing-masing (tidak semua bebas untuk komersial).

## 3. Teknik training

| Teknik | Kegunaan di roadmap | Kata kunci |
|---|---|---|
| **LoRA / QLoRA** | SFT murah di 1 GPU (Fase 4) | "LoRA low-rank adaptation", "QLoRA" |
| **SFT pada trajektori agen** | Mengajari model memperbaiki dari feedback | "agent trajectory fine-tuning" |
| **RLVR / GRPO** | RL dengan reward yang bisa diverifikasi (Fase 5) | "GRPO group relative policy optimization", "RL verifiable rewards" |
| **DPO** | Selera artistik dari preferensi manusia (Fase 6) | "direct preference optimization" |
| **VLM-as-judge** | Critic otomatis dengan rubrik | "LLM-as-a-judge", "VLM judge reliability" |
| **Reward hacking** | Risiko yang harus dicegah | "reward hacking", "specification gaming" |

## 4. Metrik untuk critic dan reward

| Metrik | Mengukur | Catatan |
|---|---|---|
| **CLIP / SigLIP** | Kecocokan teks ↔ gambar render | Murah; kasar untuk detail |
| **DreamSim** | Kemiripan perseptual dua gambar | Untuk mencocokkan dengan gambar referensi |
| **LPIPS** | Kemiripan perseptual | Lebih tua dari DreamSim, banyak dipakai |
| **Aesthetic predictor** (mis. LAION aesthetic) | Skor estetika umum | Bias ke gaya foto populer; pakai sebagai salah satu sinyal saja |
| **EBU R128 / LUFS** | Loudness audio | Sudah dipakai (ffmpeg `ebur128`) |

## 5. Model 3D generatif (untuk bentuk organik, Fase 7)

| Nama | Fungsi | Catatan |
|---|---|---|
| **TRELLIS** (Microsoft) | Teks/gambar → aset 3D | Cek lisensi |
| **Hunyuan3D** (Tencent) | Gambar → mesh bertekstur | Lisensi punya batasan wilayah/penggunaan; baca dulu |
| **TripoSR** | Gambar → mesh cepat | Ringan, cocok untuk eksperimen |

## 6. Alat training dan inferensi

| Alat | Fungsi |
|---|---|
| **Ollama** | Menjalankan model lokal, API OpenAI-compatible (sudah terpasang) |
| **LM Studio**, **llama.cpp** | Alternatif lokal |
| **vLLM** | Server inferensi cepat untuk banyak permintaan paralel (cloud) |
| **Unsloth**, **Axolotl** | Fine-tuning LoRA/QLoRA yang efisien |
| **TRL** (Hugging Face) | SFT, DPO, GRPO |
| **verl** | Framework RL skala besar untuk LLM |
| **Hugging Face Hub** | Menyimpan dataset dan model (bisa privat) |

## 7. Aset dan material CC0 (untuk realisme)

| Sumber | Isi | Lisensi |
|---|---|---|
| [Poly Haven](https://polyhaven.com) | HDRI, tekstur PBR, model | CC0 |
| [ambientCG](https://ambientcg.com) | Material PBR | CC0 |

## 8. Cloud GPU dan VM

| Kategori | Contoh |
|---|---|
| Gratis/murah untuk eksperimen | Kaggle Notebooks, Google Colab |
| Sewa GPU per jam | RunPod, Vast.ai, Lambda, Paperspace, TensorDock |
| Cloud besar | AWS, Google Cloud, Azure |
| API inferensi model open-weight | Together AI, Fireworks, OpenRouter |

Harga, ketersediaan GPU, dan kuota gratis sering berubah: bandingkan langsung di situs masing-masing sebelum menyewa.

## 9. Dokumentasi Blender yang wajib

- Blender Python API reference (sesuaikan dengan versi yang dipakai: 5.2) dan catatan rilis Python API tiap
  versi, karena nama properti sering berubah (contoh yang kita temui: `use_nodes` deprecated, nama input
  Principled BSDF).
- Manual Geometry Nodes dan Shader Nodes.
- Menjalankan Blender headless dari command line (`-b`, `--python`, `--factory-startup`).

## 10. Urutan membaca yang disarankan

1. Infinigen → pahami kekuatan generasi prosedural.
2. BlenderAlchemy dan BlenderGym → loop VLM dan cara mengukur.
3. 3D-GPT, SceneCraft, LL3M → variasi arsitektur agen.
4. BlenderLLM → contoh fine-tuning khusus Blender.
5. LoRA/QLoRA → GRPO → DPO → untuk fase training.
