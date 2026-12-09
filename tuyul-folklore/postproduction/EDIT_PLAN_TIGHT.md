# Tuyul: rencana edit rapat untuk CapCut (versi tight)

Dasar: `docs/NEXT_VIDEO_PLAN.md` bagian A dan aturan agent di `docs/learnings/2026-11-ketindihan-tiktok-performance.md` bagian 7.
Dihasilkan oleh `scripts/build_tight_edit.py` (jalankan ulang kalau timing VO berubah).

| | Sebelum | Sesudah |
|---|---|---|
| Durasi | 82,9 dtk | **73,9 dtk** bicara + 1,5 dtk tahan ending = **±75,4 dtk** |
| Jeda antar kalimat | 0,24–0,89 dtk | maks 0,25 dtk |
| Beat reaksi | 2 (INNAMMAA + Maqoli) | 1 (INNAMMAA saja) |

Masih di atas 60 dtk. Isi 1929 → krisis → fungsi sosial butuh semua kalimat, jadi tidak dipotong lagi tanpa keputusan pemilik channel.

## File di `postproduction/tight_edit/`
- `voice_over_tight.wav`: VO yang sudah dirapatkan. Impor ini sebagai track audio utama, tidak perlu split manual.
- `tight_cut_list.csv`: per shot berisi `clip_in`/`clip_out` (trim di dalam SHOT_xx.mp4) dan `timeline_in`/`timeline_out`. Klip dan VO dipotong di titik yang sama, jadi sinkron tetap terjaga.
- `word_captions_tight.srt`: subtitle per kata yang sudah dipindah ke timeline baru, tanpa baris "Maqoli…".
- `SHOT_06.mp4` tidak dipakai.

## Status (27 Nov 2026)
Proyek CapCut **"Tuyul Folklore - Tight"** (9:16, 60 fps) sudah disusun memakai klip hasil trim di `tight_edit/clips/` (dibuat oleh `scripts/trim_tight_shots.py`). Isinya:
- Track utama berisi 17 klip (tanpa SHOT_06).
- Track overlay berisi HOOK_flash di 0–1 dtk.
- Track audio berisi `voice_over_tight.wav` mulai 0.
- Subtitle SRT dengan skala 230% di Y −700.
- Teks hook di 0–3 dtk.
- Teks ending "Hantu vs Sains #2 / Next: Ketindihan Part 2" di 72,4–75,4 dtk.

Total durasi 1:15:22.

Re-hook (28 Nov):
- Teks "1929?!" (kuning, bayangan) di 13,95 dtk.
- Teks "Harga gula ANJLOK" (preset merah) di 23,40 dtk.
- Teks "Kok bisa?!" (kuning) di 35,48 dtk.
- Punch-in keyframe skala per klip: SHOT_10 dan SHOT_13 100→118%, SHOT_14 100→115%.

Yang belum: whoosh/SFX, BGM dengan ducking, styling teks hook dan subtitle (warna/outline), dan ekspor.

## Langkah di CapCut
1. Taruh `voice_over_tight.wav` di 0:00.
2. Susun SHOT_01…SHOT_18 (tanpa 06) berurutan. Trim tiap klip sesuai `clip_in`/`clip_out`, lalu cek tiap potongan pas di `timeline_in`.
3. **Pembuka (0–2 dtk):** SHOT_01 adalah establishing shot statis, jadi melanggar aturan #1. Solusinya *flash-forward*: taruh potongan SHOT_02 detik 2,0–3,0 (uang melayang) di 0,0–1,0 sebagai overlay, lalu masuk SHOT_01 dengan punch-in zoom 115→125% ke kotak uang. Teks hook besar di frame pertama: **"Uang ilang… padahal kamar dikonci?!"** (Sunda dihijiin, cek pemilik channel).
4. **Re-hook (tiap 8–10 dtk)**, teks pendek atau punch-in:
   - 7,9 dtk: INNAMMAA SYUDUDU (beat reaksi, satu-satunya)
   - 13,9 dtk: koin "1929", teks **"1929?!"**
   - 23,4 dtk: harga gula jatuh, panah merah turun
   - 31,0 dtk: kantong kosong, punch-in
   - 35,5 dtk: "mendadak kaya", teks **"kok bisa?"**
   - 43,4 dtk: "uang menghilang tanpa jejak", punch-in
   - 47,7 dtk: pencuri tak terlihat (tuyul transparan), whoosh
   - 58,2 / 62,9 dtk: ganti skala ke desa atau kamar
5. **Ending:** tahan frame terakhir SHOT_18 selama +1,5 dtk. Kamar SHOT_18 sama dengan SHOT_01, jadi sudah loop ke awal. Tambahkan overlay janji lanjutan, misalnya **"Hantu vs Sains #2 · Next: Ketindihan Part 2"** (sesuai urutan posting di NEXT_VIDEO_PLAN). VO tidak diubah.
6. **Subtitle:** impor `word_captions_tight.srt`, gaya word-by-word. Biarkan "maraneh", "teu", "nyaho" apa adanya. **Jangan dikoreksi ke Sunda baku.**
7. BGM pelan dengan ducking di bawah VO. Ekspor 1080×1920, H.264, 30 fps, AAC.

## Yang perlu dicek manual
- Shot 01–07 di-align lewat silencedetect + cek dengar per klausa. Waktu per kata di dalam klausa hasil interpolasi, jadi geser sedikit di CapCut kalau ada kata yang telat atau kecepetan.
- Pastikan potongan VO di sambungan tidak memotong napas atau ujung kata. Kalau ada, naikkan `MAX_GAP` di skrip ke 0,3 lalu jalankan ulang.
