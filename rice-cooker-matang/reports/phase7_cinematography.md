# Phase 7 — Cinematography (kamera, cahaya, timing VO, motion test)

Status: **selesai, menunggu persetujuan untuk render final bertahap (60 fps).** Belum ada render final, MP4 final, atau editing CapCut.

## VO asli dan timing
- `audio/voice over.mp3` (68,75 s) ditranskrip per kata (faster-whisper medium int8) → `postproduction/vo_alignment/whisper_words_raw.json`.
- Rekaman jadi **otoritatif**: "gak/nggak", "beliau", "gimana", "teh", "si", seruan **"INNAMMA SYUDUDUU!"** dan **"KEPROK ATUH!"** (`research/naskah_vo_rekaman.md`). Fakta (C1–C5) tidak berubah.
- `scripts/match_vo.py`: 150 kata, subtitle per kata `postproduction/word_captions.srt` (+ .csv/.json), batas shot = kata pertama kalimat berikutnya − 0,12 s, ekor 0,45 s → **69,17 s = 2075 frame @30 fps**. Laporan: `postproduction/VO_TIMING_REPORT.md`. Plan lama disimpan sebagai `shot_plan.pre_vo.json`.
- Momen kunci mengikuti kata yang diucapkan (cue): lampu pindah di "hangat" (02), tutup terbuka sampai "matang" (04), air habis di "habis" (10), celah mulai di "berhenti" (14), magnet lepas di "lepas" (15), arus padam di "memutus" (16), tombol di "menekan" (19) dan "mendorong" (20).
- **SHOT_21 baru** (1,7 s): wide dapur callback ke SHOT_01 untuk "KEPROK ATUH!".
- Kata yang perlu dicek dengar: `gak` 8,80 s (0,17), `Inama` 19,46 s (0,43), `nggak` 57,08 s (0,46).

## File shot
- `scenes/shots/SHOT_01..21.blend` (dibuat oleh `scripts/build_shots.py`, satu proses Blender per shot lewat `run_build_shots.sh`). Tiap file: kamera sendiri (Track-To ke empty target, atau pivot orbit untuk 15), rig cahaya, visibilitas set, keyframe `cook_t`/`press`/`lid_open`/dll., handle 6 frame tiap sisi, marker IN/OUT, look AgX Punchy.
- **Rig dapur** (01–04, 17–19, 21): cahaya jendela hangat, fill dingin, dan rim di belakang supaya uap terlihat di depan keramik putih.
- **Rig studio** (05, 07, 09–16, 20): latar biru-gelap untuk penampang (bidang potong, warna panas, tracer lebih menonjol).
- Set khusus: mikro (06) dan butir beras (08).
- Warna panas dibuat lebih pekat (oranye → merah) karena AgX membuatnya pucat.

## Validasi
- `validate_shot_diversity.py` + `validate_virtual_cinematography.py` pada plan 21 shot hasil retime: **0 error, 0 warning**. Camera brief dibuat ulang (21).
- Contact sheet (IN / 60% / OUT, 35% res): `previews/phase7/contact_sheet_{in,mid,out}.png`.
- Motion test (25% res, tiap 3 frame, MP4 per shot, tidak digabung): `renders/motion_tests/SHOT_{05,06,11,12,15,16,18,19}_motion.mp4`.
- **Preset 60 fps** (`render_config.json`, `scripts/render_preset.py`, `scripts/final_render.py`): diuji di SHOT_05. Kamera dan gelembung (driver berbasis frame) di frame 60 fps ke-2k = frame 30 fps ke-k, **selisih 0,0**.

## Masalah yang ditemukan dan diperbaiki
- Blender crash (segfault) di SHOT_04: referensi `bpy.data.objects` lama dipakai setelah `read_factory_settings`. Referensi kini diambil ulang, dan build memakai satu proses per shot.
- Still pertama tersimpan di `C:\previews\...` karena path relatif diteruskan ke Blender. Skrip kini memakai path absolut; file sudah disalin ke proyek. **Folder `C:\previews` masih ada dan aman dihapus manual** (isinya hanya salinan still); penghapusannya diblokir pengecekan keamanan.
- 06: lantai mikro tampak kotak-kotak (Voronoi) → noise halus. 08: DOF terlalu dangkal → f/11. 12: air muncul lagi karena driver `hide_render` → driver dilepas di shot itu. 01/03 dibuat lebih dekat. 16: cangkang disembunyikan (gaya diagram X-ray). 18: jalur kamera nyaris menembus panel depan → jalur 3 key lewat sisi kiri.

## Risiko untuk render final (dicek per shot saat render bertahap)
- SHOT_19: tangan masih terlihat kaku dan gelap; perlu polish pose/material kulit sebelum shot 19 dirender.
- SHOT_18: butiran dither saat cangkang transparan. Cek di 32 sample; kalau masih mengganggu, ganti ke alpha BLENDED untuk shot itu.
- SHOT_16: kontak kecil di frame; tracer bisa terlihat seperti tali belang.
- SHOT_09 hanya 1,76 s untuk crane-up. Bisa terasa cepat; dicek di CapCut.
- Beban render: 2075 frame × 2 (60 fps) ≈ 4.150 frame + handle, Eevee di Vega 8. Itu sebabnya render dilakukan bertahap, satu shot per giliran.
