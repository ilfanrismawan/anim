# Rekomendasi: Yang Harus Dilakukan dan Ditambahkan

Checklist praktis, diurutkan menurut prioritas. Status per 20 November 2026.
Centang `[x]` saat selesai.

---

## A. Segera (hari ini – minggu ini)

### Proyek astronaut-mikrogravitasi
- [ ] **Simpan ke Git.** Belum ada satu pun commit. Buat repo, commit skrip, JSON, laporan, dan MP4 final;
      jangan masukkan `renders/final/` (PNG 6,7 GB) dan file `.blend` besar ke Git (pakai `.gitignore`).
- [ ] **Cadangkan** `exports/Astronot Mikrogravitasi(1).mp4` (versi final, −15 LUFS) di luar PC (Google Drive/MEGA).
- [ ] **Cek lisensi musik dan SFX** dari pustaka CapCut sebelum upload, terutama kalau akun dimonetisasi.
- [ ] **Hapus** `renders/final/` (6,7 GB PNG) setelah yakin dengan MP4-nya, atau pindahkan ke disk lain.
- [ ] Hapus folder kosong `C:\renders\asset_previews` (tertinggal dari path relatif di awal proyek).
- [ ] Opsional: uji tampilan video di HP, terutama posisi subtitle terhadap UI TikTok.

### Blender Asset Agent
- [ ] **Simpan ke Git** (repo privat). Tambahkan `.gitignore` untuk `runs/`, `dataset/`, `__pycache__/`.
- [ ] Jalankan agen dengan model lokal (Ollama sudah terpasang, model sedang diunduh) pada 5 prompt sederhana.
- [ ] Catat error yang paling sering muncul, lalu perbaiki prompt/DSL.

---

## B. Yang perlu ditambahkan ke agen (urut prioritas)

### 1. Cek otomatis baru di `blender_side/run_and_render.py`
- [ ] **Frame/render hitam atau kosong:** rata-rata kecerahan setiap render, gagal jika < 2.
- [ ] **Subjek terpotong:** proyeksi bounding box ke kamera (`world_to_camera_view`), semua sudut harus di dalam 0–1.
- [ ] **Saling tembus antarbagian:** BVH overlap antar-objek (izinkan sentuhan tipis di sambungan).
- [x] **Bagian melayang:** setiap bagian harus tersambung ke lantai lewat bagian lain (≤ 3 mm). Selesai 21 Nov 2026; menangkap pegangan laci yang melayang 10 mm.
- [ ] **Ketebalan minimum:** bidang datar tanpa ketebalan (plane tanpa solidify) ditandai.
- [ ] **Normal terbalik:** cek arah normal pada mesh tertutup.
- [ ] **Exposure:** persen piksel terpotong (0 atau 255) di render.

### 2. Kualitas agen
- [ ] **Planner** terpisah sebelum coder: JSON berisi bagian, ukuran (cm), material, gaya.
- [ ] **Gambar referensi** opsional sebagai input, dan perbandingan kemiripan (DreamSim/LPIPS) di critic.
- [ ] **Rubrik critic per kategori** (perabot, kendaraan, arsitektur, karakter).
- [ ] **Benchmark tetap** 100 prompt × 10 kategori; jangan pernah dipakai untuk training.
- [ ] **Skrip evaluasi** yang menjalankan benchmark dan mencetak: % kode jalan, % lolos cek, rata-rata iterasi, skor critic.
- [ ] **Benchmark scene rusak**: scene yang sengaja dibuat salah (kamera di dalam dinding, objek melayang, frame hitam)
      untuk mengukur kemampuan agen menemukan kesalahan.

### 3. DSL `am3d` v2
- [ ] `pbr(name)`: material dari pustaka CC0 lokal (Poly Haven/ambientCG) yang sudah diunduh.
- [ ] Geometry Nodes: `scatter(...)`, `curve_array(...)`, `displace_noise(...)`.
- [ ] UV otomatis (smart project) agar tekstur gambar tidak melar.
- [ ] Boolean aman (dengan pengecekan hasil).
- [ ] `profile_extrude(...)` untuk lis, rangka, dan pegangan.
- [ ] Tes unit kecil untuk setiap fungsi DSL (jalankan di Blender headless).

### 4. Keamanan dan infrastruktur
- [ ] Jalankan runner di **container** (Docker) tanpa jaringan sebelum memakai model yang tidak tepercaya atau
      membuka akses ke orang lain. `guard.py` saat ini bukan sandbox.
- [ ] Batas waktu dan memori per job (sudah ada timeout 600 s; tambahkan batas memori).
- [ ] Simpan API key hanya di environment variable (`AGENT_API_KEY`), tidak pernah di file yang masuk Git.

### 5. Data untuk training (persiapan Fase 3–4)
- [ ] Skema dataset yang tetap (sudah: `dataset/trajectories.jsonl`) dan skrip filter: ambil yang lolos, buat
      pasangan perbaikan, deduplikasi.
- [ ] Catat lisensi setiap sumber data dan aset.
- [ ] Simpan dataset di Hugging Face Hub (privat) atau object storage, bukan hanya di PC.

---

## C. Yang perlu dipelajari (urut)

1. Blender Python API + Geometry Nodes (sudah banyak dipraktikkan di proyek astronaut).
2. Dasar LLM: prompt, context, tokenisasi, quantization (mengapa model 7B "Q4" muat di RAM 14 GB).
3. Fine-tuning LoRA/QLoRA dengan Unsloth atau TRL (mulai di Kaggle/Colab dengan dataset kecil).
4. Evaluasi model: benchmark yang dipisahkan, overfitting, metrik.
5. RL untuk LLM (GRPO) dan DPO.
6. Docker dan dasar Linux untuk VM cloud.

Daftar paper dan alat ada di `02_riset_dan_referensi.md`.

---

## D. Perangkat keras dan anggaran (perkiraan kasar)

| Kebutuhan | Rekomendasi | Catatan |
|---|---|---|
| PC saat ini (Ryzen 3200G, Vega 8, RAM 13,9 GB) | Cukup untuk pengembangan, Blender, dan model 7B di CPU (lambat) | Model 14B terlalu mepet RAM |
| Upgrade termurah yang paling terasa | RAM 32 GB | Model 14B lokal, Blender + model bersamaan |
| Upgrade untuk training lokal | GPU NVIDIA 16–24 GB VRAM | Fine-tuning LoRA 7B lokal; sebelum beli, bandingkan dengan biaya sewa |
| Tanpa upgrade | Sewa GPU per jam untuk Fase 4–5 | Biasanya lebih hemat untuk eksperimen awal |

Harga GPU sewaan berubah-ubah; cek langsung di penyedia sebelum menganggarkan.

---

## E. Kebiasaan kerja yang direkomendasikan

- **Commit kecil dan sering**, dengan pesan yang menjelaskan *mengapa*.
- **Satu variabel per eksperimen**, catat hasilnya (seperti bisect SHOT_09).
- **Setiap bug menjadi cek otomatis baru**, supaya tidak terulang.
- **File versi baru, jangan timpa** hasil yang sudah bagus (seperti `shots_anim/` terpisah dari `shots/`).
- **Uji murah dulu**: still → motion test → render penuh.
- **Ukur sebelum dan sesudah** setiap perubahan prompt, DSL, atau model, dengan benchmark yang sama.
