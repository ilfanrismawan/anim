# Jangan Pernah Maneh Scroll TikTok sambil Nyemilin Ban Stum (`jule-nyemil-ban-stum`)

Versi **3D** dari project 2D "julev2" (`tiktok-affiliate-remotion`, komposisi `JuleOneTake`). Jalur B2 absurd/komedi.
9:16, 60 fps, Blender 5.2 Eevee, karakter Clay/Stylized. VO: `voice over jule2.mp3` (88,1 dtk).

| File | Isi |
|---|---|
| `script_vo.md` | Naskah VO (ejaan pemilik) + subtitle Indonesia + QC |
| `storyboard.md` | 16 segmen: shot, isi, kamera, daftar aset |
| `scripts/timing.json` | Waktu per baris & per kata (Whisper medium) + peta segmen |
| `segments.txt` | Rentang frame per segmen untuk render (23 job, S03/S06/S09/S10/S12/S14/S15 dibagi A/B) |
| `scenes/S01–S16.blend` | Scene siap render (frame global) |
| `postproduction/capcut_handoff/` | `subtitle_banstum.ass`, `subtitle_id_words.srt`, `subtitle_id_chunks.srt` |
| `previews/` | Lembar kontak QA + `preview_banstum.mp4` (hanya untuk cek, resolusi 25%, 10 fps) |

## Perintah
```bash
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
python scripts/make_textures.py                                   # tekstur prop (KTP butuh jule_foto.png)
"$B" -b --factory-startup -P scripts/render_foto_jule.py          # pasfoto KTP
"$B" -b --factory-startup --python-exit-code 1 -P scripts/build_scenes.py -- S05 S06   # kosong = semua
"$B" -b --factory-startup -P scripts/cek_frame.py -- previews/cek 25 8 S05 17,21     # cek frame (detik global)
python scripts/gabung_cek.py previews/SHEET.png "previews/cek/S*.png"
python scripts/buat_sub.py                                         # subtitle
```

## Render penuh (Vast.ai, alur baku `tools/vast_render/README_VAST.md` bagian 0)
Bundel: `bash tools/vast_render/make_bundle.sh jule-nyemil-ban-stum` → `exports/vast_bundle_*.tar` (±38 MB, tekstur sudah di-pack).
Total 5.287 frame, 32 sample. Hasil per segmen → `renders/final/<ID>.mp4`. Tidak dibuat video gabungan (perakitan di CapCut).

## Status (22 Des 2026)
- [x] Transkrip VO + timing per kata, subtitle Indonesia per kata
- [x] 16 scene dibangun, lembar kontak dicek (`previews/SHEET_v1..v3.png`)
- [x] Bundel Vast.ai dibuat
- [ ] Cek pemilik: preview, tafsir subtitle ("enggeus", "abangku smongko")
- [ ] Render penuh Vast.ai
- [ ] BGM/SFX (belum dibuat; VO saja)
