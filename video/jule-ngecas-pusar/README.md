# Jangan Pernah Maneh Ngecas HP di Pusar (`jule-ngecas-pusar`)

Versi 3D dari template naskah absurd **Jule** (video 2D di `aplikasi/tiktok-affiliate-remotion/`). Seri "Jangan Pernah Maneh". 9:16, 60 fps, Blender Eevee, karakter Clay/Stylized.

| File | Isi |
|---|---|
| `script_vo.md` | Naskah VO v2 + subtitle Indonesia + uji Gen Z + QC Naskah + caption |
| `storyboard.md` | v2: 12 segmen + gag visual latar ala one-shot, daftar aset (pakai ulang vs baru), audio, render |
| `project_brief.json` | Ringkasan mesin-baca |

## Status (19 Des 2026)
- [x] Naskah v1 + QC (arsip `script_vo_v1.md`)
- [x] Naskah v2: punchline baru + gag visual, durasi tetap ±89 dtk
- [x] Storyboard v2 (arsip `storyboard_v1.md`)
- [x] **Naskah v3 dari pemilik channel (19 Des)**: tokoh utama Abel Gehu, ±112 dtk. Peta segmen v3 ada di `storyboard.md`. Scene di `scenes/` masih mengikuti v2
- [x] Pemicu share: dibiarkan tanpa (keputusan 19 Des)
- [x] Scene v3 dibangun ulang (19 Des): `scenes/S01–S12.blend` ±112 dtk, timing estimasi. Contact sheet `previews/BLOCKING_SHEET.png`
- [x] VO v3 direkam (`voice over.mp3`, 115,4 dtk). Timing dari Whisper (`scripts/transcribe_vo.py` → `postproduction/vo_alignment/`), scene dibangun ulang
- [x] Subtitle + SFX + BGM horor + mix: `python scripts/buat_audio_sub.py` → `postproduction/capcut_handoff/` (mix -14 LUFS)
- [x] Bundel Vast.ai: `exports/vast_bundle_20261220_0001.tar` (45 MB, 18 segmen di `segments.txt`, 6.924 frame, 32 sample)
- [x] Preview PC: `scripts/render_preview.py` + `scripts/gabung_preview.py` → `renders/jule_preview.mp4` (33%, 4 sample, 30 fps, Simplify subdiv 0)
- [ ] Render penuh di Vast.ai, lalu `python scripts/gabung_final.py` → `renders/jule_final_mix.mp4`

## Render Vast.ai
```bash
# di instance (lihat tools/vast_render/README_VAST.md untuk sewa & upload)
SHOTS="S01" CRF=14 bash vast_render/run_vast.sh jule-ngecas-pusar          # uji dulu
PARALLEL=3 CRF=14 bash vast_render/run_vast.sh jule-ngecas-pusar
# di PC selama render
bash tools/vast_render/pull_vast.sh <ip> <port> jule-ngecas-pusar
# di PC sebelum destroy instance
python video/jule-ngecas-pusar/scripts/gabung_final.py
```
Revisi 19–20 Des: power bank besar + petinju Kkajhe (S02), motor matic + guling ngambek tanpa halangan (S05), wajah Abel menyala (S06), palu petir Thor (S06), transformasi jadi mangkok mie ayam besar (S12); prop di `scripts/extra_props.py`. Cek frame cepat: `blender -b --factory-startup --python scripts/cek_frame.py -- OUTDIR 33 4 S06 2888`.

Kalau ada scene yang direvisi, buat ulang bundel: `bash tools/vast_render/make_bundle.sh jule-ngecas-pusar`.
- [ ] Cek rasa Sunda oleh pemilik channel
- [ ] Rekam VO, lalu simpan sebagai `voice over jule.mp3` di folder ini
- [ ] Whisper alignment, kunci frame per segmen
- [x] Aset 3D (19 Des): Jule versi pusar, kucing + aksesori, Pak RT/tetangga, props, dapur, meja servis, konter. Lihat `docs/ASET_3D.md` dan `qa/RINGKASAN_ASET.png`
- [x] 12 scene blocking (19 Des, timing **estimasi**): `scenes/S01–S12.blend`, contact sheet `previews/BLOCKING_SHEET.png`
- [ ] Setelah VO: isi `scripts/timing.json` dari Whisper, bangun ulang scene, cek ulang sheet
- [ ] Render full Vast.ai, mix audio, subtitle, edit CapCut

## Jadwal
Jarak posting minimal 3 hari dari video sebelumnya, dan jangan upload saat video sebelumnya di hari ke-2–3 gelombang FYP.

## Scene v3 (blocking)
- Builder: `scripts/build_scenes.py` + helper `scripts/v3_lib.py` (kamar 3 kasur lantai & Abel/Asep dari `tidur-duluan`, puser Asep hasil raycast, kabel ber-HOOK yang ikut puser & HP, lampu sein mata Asep).
- Aset baru: `assets/props_jule/PROP_V3.blend` (`scripts/build_props_v3.py`): helikopter mini, petir, power bank, spakbor, foto Jule 2004½, label Kkajhe, tenda sunatan, toko material + banner. Tekstur: `scripts/paint_v3.py`.
- Pinjaman: Pak Wowo, Kunti Baddie, guling ngambek, mie ayam (`video/ketika-maneh-jadi-mie-ayam/assets`); kucing & dapur (S08, kalimat Arab), konter (S09–S10, papan diganti saat build).
- Arsip v2: `build_scenes_v2.py` + `timing_v2.json` (tidak dipakai lagi).

## Scene (blocking, catatan umum)
- Timing semua scene dibaca dari `scripts/timing.json` (detik per baris naskah). Batas segmen dihitung otomatis di titik tengah jeda antar baris. Sekarang isinya estimasi 2,6 kata/dtk; ganti dengan hasil Whisper lalu bangun ulang.
- Bangun: `blender -b --factory-startup --python-exit-code 1 -P scripts/build_scenes.py -- S04 S07` (tanpa argumen = semua).
- Contact sheet: `bash scripts/sheet_scenes.sh NAMA S01 S02 ...` → `previews/NAMA.png` (5 frame per segmen, resolusi 25%).
- Frame global 60 fps (S01 mulai frame 1); output render `renders/Sxx/f_####.png`.
- Catatan blocking: S02→S01 dan S08→S09 memakai kilat penuh (pink / oranye) sebagai sambungan; frame akhir S12 sama dengan frame 1 S01 (loop).
- Belum: tenda hajatan & cameo ban stum (S06), close-up stiker Abel Gehu & sosok Abel Gehu di jendela (S04), teks layar/SFX di CapCut.
