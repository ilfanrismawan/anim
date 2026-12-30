# Perakitan di Editor Video (WAJIB sejak 26 Des 2026, menggantikan CapCut)

Video dirakit di aplikasi milik channel: `D:\Anim\Editor Video.exe` (`tools/editor/`). **CapCut tidak dipakai lagi.** Project editor adalah file biasa di folder video, jadi agent mengisinya langsung tanpa mengklik aplikasi. Folder serah terima tetap bernama `postproduction/capcut_handoff/` supaya skrip lama jalan; namanya saja yang lama.

## Pembagian tugas
- **Blender:** satu shot per file, Eevee, tanpa subtitle/label/teks tempelan. **FFmpeg:** encode satu shot jadi satu MP4. Keduanya tidak menggabungkan shot, membakar subtitle, atau memberi transisi.
- **Agent:** setelah render selesai dan lolos QC, siapkan handoff lalu masukkan semuanya ke editor (langkah di bawah). Ini bagian dari tugas render, jangan menunggu diminta.
- **Pemilik channel:** merapikan edit di aplikasi dan menekan Ekspor. Agent tidak mengekspor dan tidak membuat video gabungan kecuali diminta.

## Isi yang harus siap
| Bagian | Tempat | Catatan |
|---|---|---|
| Shot | `renders/final/<ID>.mp4` (atau `renders/baru/`) | 1080×1920, 60 fps, lolos QC. Nama = ID shot (`S01`, `S04A`, `SHOT_01`) |
| Waktu shot | `postproduction/capcut_handoff/shot_timing.json` (`shots`: `shot`, `start_frame`, `end_frame`) atau `shot_plan.json` | Bersambung tanpa celah, dikunci ke VO. Tanpa file ini shot diurutkan menurut nama dan jumlah panjangnya harus sama dengan VO |
| VO | `voice over.mp3` di folder video, atau `capcut_handoff/voice_over_final.wav` | Rekaman final |
| Subtitle | `capcut_handoff/subtitle_id_words.srt` + `subtitle_id_chunks.srt` | Satu kata per cue dari waktu Whisper, bahasa Indonesia penuh. Kartu Mandarin: baris 1 Hanzi, baris 2 pinyin (project lama: Arab lalu cara baca) |
| SFX | `capcut_handoff/sfx/sfx_cues.csv` + file bunyinya | Dibuat `tools/post/sfx_saja.py` atau `kit.py` |
| BGM | `capcut_handoff/bgm_*.mp3` (paling banyak satu) | Opsional; pemilik bisa memilih dari Library BGM di aplikasi |

Waktu kata tidak boleh dikarang; kalau belum ada rekaman VO, project belum bisa dimasukkan.

## Langkah
```powershell
python tools/post/masuk_editor.py <folder-video> --buka
```
1. Jalankan setelah **semua** shot selesai dan lolos QC. Shot, VO, subtitle, SFX, dan BGM langsung tersusun di timeline; `--buka` menampilkannya di aplikasi (juga kalau aplikasinya sedang terbuka).
2. Baca keluarannya. `BELUM MASUK: …` berarti belum ada yang ditulis: perbaiki sebabnya (shot kurang, panjang tidak cocok dengan VO, file SFX hilang). Jangan memaksakan.
3. Cocokkan jumlah shot, teks, dan SFX di keluaran dengan storyboard, lalu laporkan ke pemilik termasuk yang belum ada (misalnya BGM).

## Revisi
- **Shot direvisi:** ganti MP4 dengan nama yang sama, jalankan perintah yang sama. Potongan, teks, volume, dan musik yang sudah diatur pemilik di aplikasi tetap.
- **SFX handoff berubah:** ikut diperbarui. **Subtitle handoff berubah:** editor dibiarkan dan diberi tahu; pakai `--teks-baru` untuk menggantinya (ketikan ulang di aplikasi hilang).
- **Jumlah/panjang shot berubah:** perlu `--timpa`, yang menyusun dari nol. Yang lama dicadangkan di `postproduction/cadangan_editor/`, tetapi editan pemilik tidak ikut terbawa, jadi **tanya pemilik dulu**.
- Jangan menulis `proyek.json`, `potongan.json`, `pengaturan_*.json`, atau `gaya_subtitle.json` dengan tangan.

## Membaca project (kalau pemilik bertanya soal editannya)
Semua di `<folder>/postproduction/`: `proyek.json` (shot, VO, teks), `potongan.json` (klip yang dipakai dan urutannya), `pengaturan_audio.json` (musik, SFX tambahan, volume, Mute/Solo), `pengaturan_gambar.json` (kecerahan, kontras, warna, dll. per klip), `pengaturan_teks.json` dan `gaya_subtitle.json` (ukuran, posisi, gaya). Dari Python: `Proyek.buka(folder)` di `tools/post/kit.py`.

## Arahan editorial
- VO adalah patokan waktu. Cut tegas atau match cut sebagai bawaan. Editor belum punya transisi, efek, atau stiker: transisi yang penting harus dibangun di shot Blender-nya.
- SFX mengikuti kejadian yang terlihat dan tidak menutupi VO. BGM otomatis turun saat ada suara.
- Ekspor: 1080×1920, 60 fps, H.264 + AAC. Cek area aman dengan tombol Overlay (TikTok).
