# Anim — 3D Vertical Educational Video Production

Repo produksi video edukasi 3D vertikal (9:16, 60 fps) untuk TikTok menggunakan Blender 5.2+ (EEVEE), FFmpeg, Editor Video, dan Vast.ai Cloud GPU.

Semua aturan channel, standar naskah, skill produksi, dan dokumentasi riset tersimpan di repo (`AGENTS.md`, `CLAUDE.md`, `.agents/skills/`, `Assets/dokumen/`), sehingga AI / Claude di PC mana pun langsung mengikuti standar yang sama.

## Struktur folder

| Folder | Isi | Di GitHub |
|---|---|---|
| [`Assets/`](Assets/README.md) | Library tunggal: model, tekstur, audio, riset, pelajaran, karakter | Ya, audio & sebagian gambar lewat `media_library.zip` |
| `video/<nama>/` | Project video yang sudah punya aset atau shot | Skrip, naskah, storyboard, subtitle |
| `naskah/<nama>/` | Ide yang baru berupa naskah atau catatan | Ya |
| `aplikasi/` | `blender-asset-agent`, `tiktok-affiliate-remotion`, `plugin-output` | Ya |
| `tools/` | Editor Video, library, render cloud, BGM, visualizer, stiker | Ya |
| `arsip/` | Produksi iPhone & holder motor lama (skrip, scene, laporan) | Sebagian |
| `hasil/` | Render, ekspor, visualizer, video impor, zip cadangan | Tidak |

Isi satu project di `video/`: `script_vo.md` / `naskah_final.md`, `storyboard.md`, `scripts/`, `scenes/`, `postproduction/`, `qa/`, `renders/`. Folder `assets/`, `research/`, dan `sfx/` di dalamnya adalah sambungan ke `Assets/`. `video/Assets` dan `video/tools` juga sambungan, supaya skrip dan file Blender lama tetap menemukan library dan alat.

## Library aset

Semua aset visual, audio, dan dokumen ada di [`Assets/`](Assets/README.md). Folder aset di dalam project hanya sambungan ke sana.

## Pindah PC / Plug & Play Setup

Di PC atau laptop baru, cukup lakukan langkah berikut:

1. **Install software utama:**
   - Git
   - Blender 5.2+ (pastikan `blender` ada di PATH)
   - FFmpeg (pastikan `ffmpeg` ada di PATH)
   - Python 3.10+

2. **Bawa media dari PC lama** (audio, file shot, dan sebagian gambar tidak disimpan di GitHub). Di PC lama jalankan:
   ```powershell
   python tools\library\library.py kemas
   ```
   Salin `hasil\exports\media_library.zip` lewat flashdisk atau Google Drive ke PC baru. Setelah `git clone` di langkah 3, taruh di dalam folder `anim`, baru jalankan `setup.ps1`.

3. **Clone repo & jalankan setup otomatis** (sekaligus memasang library):
   ```powershell
   git clone https://github.com/ilfanrismawan/anim.git
   cd anim
   .\setup.ps1
   ```

4. **Pasang secret pribadi (tidak disimpan di GitHub):**
   - Isi `GEMINI_API_KEY` di file `.env` (otomatis dibuat dari `.env.example` oleh `setup.ps1`).
   - Set `VAST_API_KEY` di Windows User environment variable:
     ```powershell
     setx VAST_API_KEY "YOUR_VAST_API_KEY"
     ```
   - Copy backup folder `C:\Users\<user>\.ssh\` dari PC lama (agar SSH key Vast.ai langsung dikenali tanpa daftar ulang).

5. **Render ke Cloud GPU (Vast.ai):**
   Tidak perlu konfigurasi manual tiap render. Cukup minta AI / Claude menjalankan render untuk folder proyek tertentu (menggunakan skill `.agents/skills/vastai-blender-render/SKILL.md` dan `tools/vast_render/`).
