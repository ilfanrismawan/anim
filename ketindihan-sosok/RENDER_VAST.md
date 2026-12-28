# Render final: ketindihan-sosok (ditunda, ikut batch vast.ai)

Status 2 Des 2026: **siap masuk bundle**, belum dirender. Render final dijalankan bareng proyek lain yang belum dirender, memakai tool repo `tools/vast_render/` (baca `tools/vast_render/README_VAST.md`).

## Cek kesiapan (sudah lolos)
`blender -b --factory-startup --python scripts/check_render_ready.py` → `reports/render_ready.json`
- 21 scene `scenes/shot_SXX.blend`, **6.415 frame** (106,92 dtk @60 fps), sama persis dengan `shot_plan.json`.
- Eevee, 1080×1920 @100%, 60 fps, **32 sample** (tersimpan di tiap .blend, jadi bundle tidak perlu `SAMPLES=`).
- Self-contained: tanpa linked library dan tanpa gambar eksternal (dry-run `pack_scenes.py` → `COPIED`).

## Saat batch dibuat (dari `D:\Anim`, Git Bash)
```bash
bash tools/vast_render/make_bundle.sh ketindihan-sosok <proyek-lain> ...
# di instance:
SHOTS="S08" bash vast_render/run_vast.sh ketindihan-sosok      # uji 1 shot pendek (186 frame), cek GPU_RENDERER
bash vast_render/run_vast.sh ketindihan-sosok <proyek-lain> ...
```
- Perkiraan disk PNG: 6.415 frame × 2–4 MB ≈ 13–26 GB (pakai `KEEP_PNG=0` kalau disk sempit).
- Shot terberat: S07A/S07B (3 lantai kamar), S11 (otak + alarm), S13A/S13B (x-ray).
- Cocokkan `renders/final/mp4_check.txt` dengan `reports/render_ready.json` / `shot_plan.json` (21 shot). **Jangan** pakai `postproduction/vo_alignment/shot_timing.json`: file itu pengelompokan subtitle (15 kalimat), bukan daftar shot visual.

## Setelah MP4 turun
QC tiap MP4 → import ke CapCut satu per satu (gate CapCut per shot), proyek CapCut 60 fps. VO: `vo_ketindihan.mp3`; subtitle: `postproduction/capcut_handoff/subtitles_ketindihan-sosok_per_kata.srt` (setelah listen-check `postproduction/vo_alignment/LISTEN_CHECK.md`).
