# Handoff CapCut: S01 (shot 1 dari 20)

**Klip:** `clips/S01.mp4`
- 1080×1920, **60 fps**, 168 frame, 2,800 dtk, H.264 CRF 16.
- Dicek dengan ffprobe. Isinya bersih: tanpa teks, subtitle, atau overlay.

**Status gate:** `WAITING_FOR_CAPCUT_IMPORT` (lihat `shot_gate_status.json`). S02 baru dirender setelah kamu konfirmasi S01 sudah masuk CapCut.

> **Catatan fps:** `CAPCUT_HANDOFF.md` adalah templat skill dan menyebut "30 fps". Untuk proyek ini yang berlaku `render_config.json`: proyek CapCut **60 fps**, export 1080×1920 H.264 60 fps + AAC.

## Penempatan di timeline
| Item | Nilai |
|---|---|
| Posisi | 0:00.000 – 0:02.800 (awal video) |
| VO | `voice over.mp3` dari 0:00.000. Kalimat: "Geus sareupna, maneh masih ulin di luar." |
| Subtitle | `subtitles_kelong_wewe_per_kata.srt` (per kata, verbatim VO; teksnya dari naskah pemilik, timing dari Whisper) |
| Transisi masuk | Tidak ada (frame 1 langsung aksi) |
| Transisi keluar ke S02 | Hard cut |

## Saran finishing (semua dikerjakan di CapCut)
- **Hook teks sejak frame 1:** satu baris pertanyaan di area atas (bukan di area subtitle bawah), misalnya "Kenapa anak hilang selalu pas sareupna?". Ini mitigasi drop 0:02 (pelajaran ketindihan).
- **SFX adegan:**
  - bola menggelinding di jalan semen (mendekat ke lensa);
  - langkah kaki anak berlari;
  - ambience sore kampung (jangkrik mulai terdengar, sayup azan magrib jauh).

  Jangan pakai jumpscare.
- **BGM:** pelan, ducking di bawah VO.
- **Pengecekan:** di layar seukuran HP, pastikan subtitle tidak menutupi bola di bagian bawah frame (bola berhenti sekitar 1/3 bawah).

## Yang perlu kamu lakukan
1. Buat proyek CapCut 60 fps, impor `voice over.mp3`, lalu letakkan `clips/S01.mp4` di 0:00.
2. Kalau sudah, bilang ke saya, misalnya "S01 sudah di CapCut". Setelah itu saya catat di gate dan lanjut render S02.
