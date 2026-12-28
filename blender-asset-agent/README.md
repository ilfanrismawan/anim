# Blender Asset Agent (prototipe)

Agen yang membuat aset 3D Blender lewat script Python, dengan loop:

```
prompt ──► Coder LLM ──► guard (cek statis) ──► Blender headless ──► cek geometri + 4 render kamera tetap
   ▲                                                                        │
   └──────────── feedback (error, cek otomatis, catatan critic VLM) ◄──── Critic (VLM / heuristik)
                                                                            │
                                         setiap iterasi ──► dataset/trajectories.jsonl (bahan training)
```

Ini langkah pertama dari roadmap "AI pembuat aset Blender": kualitas datang dari loop eksekusi, render, dan kritik,
bukan dari sekali tebak. Log trajektori-nya sekaligus menjadi data untuk fine-tuning model open-weight nanti
(SFT, lalu RL dengan reward yang bisa diverifikasi).

## UI chat (gaya WhatsApp)

```powershell
.\buka_ui.ps1
```

Perintah ini menyalakan Ollama bila perlu, membuka `http://127.0.0.1:8765` di browser, lalu menjalankan
`ui/server.py` (Python standar, hanya bisa diakses dari komputer ini). Di jendela chat:
- ketik nama benda (bahasa Inggris lebih baik), atau tekan chip cepat (Mug, Meja kopi, Lampu meja);
- agen membalas dengan status "mengetik…" (menulis kode → membangun di Blender → menilai), lalu satu gelembung
  per iterasi berisi render, ukuran, hasil cek, dan catatan critic, kemudian gelembung "Selesai" dengan file `.blend`;
- **↩ Balas untuk revisi** pada hasil akhir untuk meminta perubahan (mis. "make the legs thicker"); agen
  memulai dari kode aset itu (`--revise-from`);
- **Lihat kode**, klik gambar untuk memperbesar, **Unduh .blend**;
- menu ⋮: jumlah iterasi maksimum dan critic VLM (mati secara default karena menambah ±5 menit per iterasi di CPU);
- ketik `/demo` untuk contoh cepat tanpa model (±1 menit).

Satu pekerjaan berjalan pada satu waktu. Riwayat chat disimpan di `ui/history.jsonl` dan muncul lagi saat halaman
dibuka ulang. Tema mengikuti mode terang/gelap sistem.

## Dokumen

- [`ROADMAP.md`](ROADMAP.md): fase 0–8, gerbang lolos, dan panduan cloud GPU/VM
- [`docs/01_ringkasan_diskusi.md`](docs/01_ringkasan_diskusi.md): arsitektur, cara membuat model, lapisan kemampuan, deteksi kesalahan dan testing
- [`docs/02_riset_dan_referensi.md`](docs/02_riset_dan_referensi.md): paper, model, alat, dan sumber aset yang direkomendasikan
- [`docs/03_rekomendasi_dan_checklist.md`](docs/03_rekomendasi_dan_checklist.md): yang harus dilakukan dan ditambahkan, urut prioritas
- [`docs/04_panduan_mencoba_training_testing.md`](docs/04_panduan_mencoba_training_testing.md): cara mencoba (`coba_agen.ps1`), melatih (dataset + LoRA), dan menguji (benchmark)
- [`docs/05_sense_of_art_dan_skill.md`](docs/05_sense_of_art_dan_skill.md): art director, retrieval skill educational-3d-director, warna hex, model 8K, penilaian bintang untuk data selera

## Isi folder

| Path | Fungsi |
|---|---|
| `asset_lib/am3d.py` | **DSL helper** yang stabil di atas `bpy`: primitif (box, rod, lathe, …), modifier, material prosedural (kayu dengan arah serat, logam brushed, kain, keramik, beton, kaca, plastik), anchor. Daftar fungsinya otomatis dimasukkan ke prompt coder. |
| `blender_side/run_and_render.py` | Berjalan **di dalam Blender**: menjalankan script, cek geometri (menapak lantai, material, parenting, ukuran wajar, face rusak, jumlah poligon), render 4 sudut **kamera tetap** di studio netral, lalu simpan `asset.blend`. |
| `agent/agent.py` | Loop utama: coder → guard → runner → critic → skor → feedback → iterasi berikutnya. Menyimpan iterasi terbaik ke `runs/<nama>/best/`. |
| `agent/llm.py` | Klien OpenAI-compatible (cukup library standar Python), bisa untuk Ollama, LM Studio, llama.cpp, vLLM, atau penyedia hosting. |
| `agent/guard.py` | Penolakan statis: import os/subprocess/jaringan, open/eval/exec, simpan/buka file. **Bukan** sandbox keamanan. |
| `prompts/` | System prompt coder (aturan dan panduan craft) dan critic (rubrik JSON 5 skor). |
| `examples/stool_v1.py`, `stool_v2.py` | Dua iterasi tulisan tangan untuk menguji loop tanpa model. |
| `runs/` | Output per iterasi: `asset.py`, `asset.blend`, render, `review_sheet.png`, `record.json`. |
| `dataset/trajectories.jsonl` | Satu baris per iterasi: prompt, kode, error, cek, kritik, skor, feedback. |

## Uji tanpa model (sudah dijalankan, 20 Nov 2026)

```powershell
python agent/agent.py --prompt "a small wooden stool" --name stool_test --manual examples/stool_v1.py examples/stool_v2.py --res 384 --samples 16
```

Hasil: iterasi 1 berjalan, tetapi gagal di cek otomatis (kaki melayang 1,8 cm, FootRing tanpa material), skor 4,0.
Iterasi 2 lolos tanpa masalah, skor 9,0 (skor ini hanya heuristik, karena tanpa VLM kualitas visual **tidak** dinilai).
Lihat `runs/stool_test/iter_0*/review_sheet.png`.

## Uji dengan model sungguhan: qwen2.5-coder:7b lokal (21 Nov 2026)

Prompt: *"a simple wooden side table with four legs and a small drawer"*. Kecepatan di CPU ±1,6 token/detik,
±8–10 menit per iterasi. Critic masih heuristik (model vision belum selesai diunduh).

| Uji | Hasil |
|---|---|
| v1: prompt awal | Iterasi 1 berjalan, tapi keempat kaki bertemu di tengah (bentuk tenda), daun meja di ketinggian 15 cm, dan ada face rusak (bevel 1 cm pada papan 1 cm). Iterasi 2–3 gagal: model menulis `bmesh` mentah dengan API karangan (`bmesh.from_mesh`). Skor heuristik 4,0 tidak menangkap bentuk yang salah. |
| v2: setelah perbaikan | **Lolos di iterasi 1.** Meja 60×43×80 cm, kaki tegak di sudut, daun meja di atas kaki, laci dengan pegangan. |

Perbaikan di antara v1 dan v2:
- `am3d.box` membatasi bevel ≤ 45% sisi tertipis (sumber face rusak).
- Pesan cek dibuat bisa langsung ditindaklanjuti dan melarang edit `bmesh` mentah.
- Prompt coder diberi aturan penalaran koordinat dan **satu contoh meja yang benar**. Untuk model 7B, satu contoh
  ternyata lebih berpengaruh daripada aturan panjang.

Masih terlihat di render v2 (belum tertangkap cek otomatis): pegangan laci melayang ±2 cm di depan laci, dan
tidak ada rangka (apron) di bawah daun meja. Ini contoh nyata kenapa cek "bagian melayang" dan critic VLM
ada di daftar prioritas `docs/03_rekomendasi_dan_checklist.md`.

**Uji critic `qwen2.5vl:7b` pada render v2** (satu gambar grid 2×2, 293 detik di CPU): skor prompt 8, proporsi 7,
craft 6, material 8, estetika 7, sehingga skor akhir 7,2 (di bawah ambang lolos 7,5). Catatannya: "pegangan laci
tidak terlihat dari samping" (bukan cacat: pegangan ada di depan) dan "laci sedikit tidak sejajar dengan daun meja"
(samar). Dua cacat nyata, yaitu pegangan melayang dan tidak ada apron, **tidak** tertangkap. Kesimpulan: VLM 7B
berguna untuk kesan umum, tapi tidak bisa diandalkan untuk detail geometri, sehingga cek geometri otomatis
tetap wajib. Catatan teknis: 4 gambar terpisah melebihi konteks default 4.096 token Ollama, jadi critic sekarang
menerima satu gambar grid.

**Cek "bagian melayang" ditambahkan** (21 Nov 2026) di `run_and_render.py`. Setiap bagian harus tersambung ke lantai
lewat bagian lain: dua bagian dianggap tersambung kalau saling tembus (BVH overlap) atau jaraknya ≤ 3 mm. Hasil uji:
stool lolos; meja v2 → `DrawerHandle` melayang 10 mm dari `Drawer` (cacat yang dilewatkan VLM); meja "tenda" v1
lolos cek ini (bentuknya salah, tapi semua bagian memang bersentuhan). Pesan ke coder menyebut bagian terdekat
dan jaraknya, agar bisa langsung diperbaiki.

## Pakai dengan model open-weight

1. Pasang server lokal, misalnya [Ollama](https://ollama.com), lalu tarik model coder dan model vision. Contoh:
   `ollama pull qwen2.5-coder:14b` dan `ollama pull qwen2.5vl:7b`. Pilih model terbaru yang muat di RAM/VRAM-mu,
   dan cek lisensinya.
2. Jalankan:

```powershell
python agent/agent.py --prompt "a mid-century wooden armchair with fabric cushions" --name armchair --coder-url http://localhost:11434/v1 --coder-model qwen2.5-coder:14b --critic-url http://localhost:11434/v1 --critic-model qwen2.5vl:7b --iters 4
```

Catatan untuk PC ini (Ryzen 3200G / Vega 8, tanpa GPU NVIDIA): model 7–14B tetap jalan di CPU, tetapi lambat
(beberapa menit per iterasi). Untuk volume data besar, pakai server model di cloud yang OpenAI-compatible: cukup
ganti `--coder-url`/`--critic-url` dan set `AGENT_API_KEY`.

## Langkah berikutnya (roadmap)

1. **Kumpulkan data:** jalankan agen pada ratusan prompt yang beragam (perabot, properti, kendaraan, arsitektur).
   Yang terekam di `trajectories.jsonl` adalah pasangan (prompt → kode) dan (kode salah + feedback → kode benar).
2. **Filter:** ambil hanya iterasi yang `ok`, tanpa `issues`, dan skornya ≥ 7,5. Iterasi gagal tetap berguna
   sebagai pasangan perbaikan.
3. **SFT dengan LoRA** pada model coder open-weight 7–14B (GPU cloud), lalu ukur pada set prompt yang dipisahkan.
4. **RL dengan reward terverifikasi (GRPO):** reward = kode jalan + cek geometri + skor critic dari kamera tetap.
   Kamera dan lampu dikunci oleh runner supaya model tidak bisa "menyembunyikan" cacat.
5. **Preferensi manusia (DPO):** pilih render yang lebih bagus dari pasangan hasil, supaya selera "artsy" ikut terlatih.
6. **Realisme:** tambahkan retrieval material dan HDRI CC0 (Poly Haven, ambientCG), node Geometry Nodes, dan model
   image-to-3D open source untuk bentuk organik. Render final pakai Cycles.

## Keamanan

Kode buatan model dijalankan di Blender tanpa sandbox OS. `guard.py` hanya menahan pola yang jelas berbahaya.
Untuk model yang tidak tepercaya atau penggunaan publik, jalankan runner di container/VM tanpa jaringan dan dengan
filesystem read-only.
