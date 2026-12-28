# Roadmap: AI Agent dan Model Pembuat Aset Blender

Tujuan akhir: model open-weight yang menulis script Python Blender untuk membuat aset 3D yang benar secara teknis,
realistis, dan berselera artistik, dan bisa memperbaiki dirinya lewat loop render → kritik → revisi.

Prinsip: **sistem dulu, model belakangan.** Loop, helper DSL, critic, dan data yang terverifikasi memberi lompatan
kualitas terbesar. Fine-tuning baru berguna setelah loop menghasilkan data yang bersih.

Perkiraan waktu mengasumsikan satu orang paruh waktu. Biaya GPU adalah kisaran kasar; harga sewa berubah-ubah,
jadi cek ulang sebelum menyewa.

---

## Fase 0: Fondasi (selesai, 20 Nov 2026)

- [x] DSL helper `am3d` di atas `bpy` (primitif, modifier, material prosedural, anchor)
- [x] Runner Blender headless: eksekusi, cek geometri, 4 render kamera tetap, simpan `.blend`
- [x] Loop agen coder → guard → runner → critic → feedback, dengan log trajektori JSONL
- [x] Uji end-to-end tanpa model (contoh stool: gagal di iterasi 1, lolos di iterasi 2)

## Fase 1: Agen dengan model lokal (minggu 1–2)

- [ ] Ollama, `qwen2.5-coder:7b` (coder), `qwen2.5vl:7b` (critic) di PC lokal
- [ ] Jalankan 10–20 prompt sederhana (perabot, peralatan dapur, properti). Catat tingkat kode yang berjalan, jumlah
      iterasi sampai lolos, dan jenis error yang paling sering muncul
- [ ] Perbaiki prompt dan DSL berdasarkan error tersering. Contoh: fungsi yang sering dipakai salah diberi nama
      atau parameter yang lebih jelas
- [ ] Buat **benchmark**: 100 prompt dari 10 kategori, disimpan terpisah dan **tidak pernah** dipakai untuk training

**Gerbang lolos:** ≥ 60% prompt benchmark menghasilkan aset yang berjalan dan lolos cek geometri dalam ≤ 4 iterasi.

## Fase 2: Kualitas sistem tanpa training (minggu 3–6)

- [ ] **DSL v2:** Geometry Nodes (scatter, array kurva), bevel per-edge, UV otomatis, boolean aman, teks/logo opsional
- [ ] **Pustaka material PBR/HDRI CC0** (Poly Haven, ambientCG) dengan fungsi `am3d.pbr("oak_veneer")`; model memilih,
      tidak menggambar tekstur
- [ ] **Planner:** langkah terpisah sebelum coder, berisi daftar bagian, dimensi (cm), material, dan foto referensi
      bila ada
- [ ] **Critic v2:** rubrik per kategori (perabot ≠ kendaraan ≠ karakter), ditambah perbandingan dengan gambar
      referensi (DreamSim/LPIPS)
- [ ] **Cek geometri v2:** deteksi part melayang dan saling tembus (BVH overlap), ketebalan minimum, normal terbalik
- [ ] Render final opsional dengan Cycles

**Gerbang lolos:** penilaian buta (blind) oleh 2–3 orang: ≥ 50% aset dinilai "layak pakai" tanpa perbaikan manual.

## Fase 3: Pabrik data (minggu 6–10, di cloud)

- [ ] Generator prompt: kombinasi kategori × gaya × material × ukuran (misalnya 5.000 prompt)
- [ ] Jalankan agen secara paralel di VM cloud (lihat bagian *Cloud* di bawah). Critic dan coder sebaiknya model
      yang lebih kuat agar data awal berkualitas
- [ ] Filter: simpan trajektori yang lolos (skor ≥ 7,5, tanpa issue), plus pasangan perbaikan
      (kode salah + feedback → kode benar)
- [ ] Deduplikasi (hash kode, kemiripan render) dan cek lisensi semua aset/teks yang ikut masuk dataset
- [ ] Target: 10.000–50.000 contoh terverifikasi

**Biaya kasar:** CPU-heavy (Blender) + inferensi LLM. Beberapa ratus jam VM CPU, atau GPU kecil untuk inferensi.

## Fase 4: Fine-tuning SFT (minggu 10–12)

- [ ] Model dasar: coder open-weight 7–14B (cek lisensi untuk penggunaan komersial)
- [ ] QLoRA/LoRA dengan Unsloth, Axolotl, atau TRL di **1× GPU 24–48 GB** (misalnya RTX 4090, L40S, A6000), 1–3 hari
- [ ] Format: system prompt + API DSL → kode; dan percakapan multi-giliran perbaikan
- [ ] Evaluasi di benchmark Fase 1 (tidak boleh ada di data training): bandingkan dengan model dasar

**Gerbang lolos:** model hasil fine-tuning mengalahkan model dasarnya di benchmark (lebih banyak yang lolos,
iterasi lebih sedikit).

## Fase 5: Reinforcement learning dengan reward terverifikasi (bulan 4–5)

- [ ] GRPO (TRL atau verl) dengan reward = kode jalan + cek geometri + skor critic dari kamera tetap + kemiripan
      dengan prompt
- [ ] Pekerja Blender paralel sebagai "environment" (puluhan proses headless)
- [ ] Anti reward-hacking: kamera dan lampu dikunci runner, cek geometri yang tidak bisa diakali, audit acak oleh
      manusia
- [ ] RL multi-giliran: model menerima render hasilnya sendiri dan memperbaiki, reward di hasil akhir

**Kebutuhan:** 2–8 GPU 80 GB selama beberapa hari untuk model 7–14B.

## Fase 6: Selera artistik (bulan 5–6)

- [ ] Kumpulkan 2.000–5.000 pasangan preferensi ("render mana yang lebih bagus?") dari seniman 3D
- [ ] DPO pada model coder; latih juga critic dengan preferensi yang sama
- [ ] Rubrik gaya: siluet, proporsi, palet warna, kepadatan detail, konsistensi gaya

## Fase 7: Realisme dan bentuk organik (berjalan paralel mulai bulan 4)

- [ ] Integrasi model image-to-3D open source (TRELLIS / Hunyuan3D / TripoSR; cek lisensi) untuk bentuk organik
- [ ] LLM bertugas: retopologi sederhana, material, rigging dasar, layout scene, kamera
- [ ] Pipeline set dressing: menyusun banyak aset jadi scene dengan aturan fisika sederhana (tidak melayang, tidak
      saling tembus)

## Fase 8: Produk (bulan 6+)

- [ ] Add-on Blender: panel prompt → aset langsung muncul di scene yang sedang dibuka
- [ ] Server inferensi (vLLM) dengan antrean dan sandbox container per job
- [ ] Integrasi kembali ke pipeline video edukasi (proyek astronaut dan berikutnya)

---

## Cloud: menjalankan dan training di GPU sewaan atau VM

### Pilihan layanan

| Kebutuhan | Pilihan | Catatan |
|---|---|---|
| Coba-coba murah, notebook | Kaggle (gratis, kuota mingguan), Google Colab | Sesi bisa putus; cocok untuk eksperimen LoRA kecil |
| Sewa GPU per jam | RunPod, Vast.ai, Lambda, Paperspace, TensorDock | Paling fleksibel untuk Fase 4–5; bayar selama mesin menyala |
| Cloud besar | AWS, GCP, Azure | Lebih mahal dan rumit, tapi stabil; ada kredit gratis untuk akun baru |
| Inferensi saja (tanpa mengelola GPU) | Penyedia API model open-weight (Together, Fireworks, OpenRouter, dll.) | Cukup ganti `--coder-url` dan set `AGENT_API_KEY` |

### Cara memindahkan proyek ke VM

Ya, **proyeknya dibawa ke VM**, tapi lewat Git, bukan disalin manual:

1. **Simpan proyek di Git** (GitHub/GitLab, repo privat). Yang masuk Git cukup kode, prompt, dan contoh.
   `runs/`, file `.blend` besar, dataset, dan bobot model **tidak** masuk Git.
2. **Di VM:** `git clone` repo, pasang dependensi (lihat setup di bawah), lalu jalankan.
3. **Data besar** (dataset, checkpoint): simpan di **network volume** milik penyedia (RunPod/Vast punya fitur ini),
   atau di object storage (S3, Cloudflare R2, Google Cloud Storage), atau di Hugging Face Hub (bisa privat).
   Volume tetap ada walaupun VM dimatikan, jadi tidak perlu mengunduh ulang.
4. **Hasil kembali ke PC:** `rsync`/`scp` lewat SSH, atau unduh dari storage tadi.

### Setup VM (Linux, contoh Ubuntu)

```bash
# 1) kode
git clone https://github.com/<akunmu>/blender-asset-agent.git && cd blender-asset-agent

# 2) Blender headless (tanpa GUI); versi sama dengan lokal agar API bpy sama
wget https://download.blender.org/release/Blender5.2/blender-5.2.3-linux-x64.tar.xz
tar xf blender-5.2.3-linux-x64.tar.xz
export BLENDER=$PWD/blender-5.2.3-linux-x64/blender

# 3) Python deps
pip install pillow

# 4) model: Ollama atau vLLM (lebih cepat untuk banyak permintaan paralel)
curl -fsSL https://ollama.com/install.sh | sh   # atau: pip install vllm

# 5) jalankan agen (pakai --blender $BLENDER)
python agent/agent.py --prompt "..." --name test --blender $BLENDER --coder-url http://localhost:11434/v1 --coder-model qwen2.5-coder:7b
```

Cek nama file rilis Blender yang tepat di download.blender.org sebelum mengunduh.

### Pembagian kerja lokal vs cloud

| Tahap | Di mana |
|---|---|
| Menulis kode, prompt, DSL, uji kecil | PC lokal |
| Generasi data massal (Fase 3) | VM cloud, CPU banyak + GPU kecil atau API inferensi |
| Fine-tuning LoRA (Fase 4) | 1 GPU sewaan 24–48 GB, per jam |
| RL (Fase 5) | Beberapa GPU 80 GB, per jam |
| Memakai model hasil training | Lokal (model 7B terkuantisasi via Ollama) atau server inferensi cloud |

### Tips agar tidak boros

- **Matikan VM** setelah selesai; biaya jalan terus selama mesin menyala, walaupun idle.
- Siapkan dan uji semuanya di lokal dulu; VM dipakai hanya untuk tahap berat.
- Pakai **spot/interruptible instance** untuk pekerjaan yang bisa dilanjutkan (render dan generasi data bisa
  di-resume; training simpan checkpoint berkala).
- Simpan checkpoint dan dataset di volume/storage, jangan di disk sementara VM.
- **Jangan pernah** menaruh API key atau token di dalam Git; pakai environment variable (`AGENT_API_KEY`) atau
  fitur secrets milik penyedia.
