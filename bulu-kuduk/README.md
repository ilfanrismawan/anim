# bulu-kuduk: "Merinding = aya jurig?"

Video edukasi 3D vertikal (9:16) tentang kenapa bulu kuduk berdiri. Topik "pernah ngalamin", diposting selang-seling dengan video folklore (hipotesis H5).

## Status
| Fase | Status |
|---|---|
| 0 Riset | Selesai (28 Nov 2026): `research/` berisi 13 klaim, 0 error |
| 1 Naskah & storyboard | **Draf** (28 Nov 2026): 17 shot (tanpa Part 2), kedua validator kamera bersih, camera brief dibuat |
| VO | Direkam (`voice over.mp3`, 54,13 dtk). Timing 17 shot terkunci ke rekaman (28 Nov 2026) |
| Subtitle | Listen-check dikonfirmasi pemilik channel. SRT per kata & per kalimat ada di `postproduction/capcut_handoff/` |
| 2 Aset | Selesai (28 Nov 2026): 5 aset baru (kulit, bulu kucing, bulu tengkuk/lengan, kucing, earphone) + 5 aset ketindihan dipakai ulang. Manifest valid, contact sheet di `previews/assets/PHASE2_contact.png` |
| 4 FX | Selesai (28 Nov 2026): FX_nerve_signal (alarm, gelombang, jalur, pulsa; S08–S10) dan FX_ancestor_shadow (bayangan berbulu; S15). Helper scene di `scripts/bk_fx.py`. Contact sheet `previews/assets/PHASE4_contact.png` |
| 7 Sinematografi | Selesai (28 Nov 2026): 17 scene `scenes/shot_SXX.blend` (60 fps), look malam + bloom studio, contact sheet v1–v4, motion test S04/S05/S17. Ringkasan `previews/PHASE7_overview.png`, catatan `scenes/phase7_notes.json` |
| Gate berikutnya | Polish kecil (lihat phase7_notes), lalu render final SATU shot (mulai S01) -> QA -> MP4 -> handoff CapCut -> STOP sampai dikonfirmasi |

## File
- `research/`: klaim, sumber, catatan riset
- `script_vo.md`: naskah VO draf, checklist aturan, glosarium
- `shot_plan.json`: terkunci ke VO, jadi edit langsung. `storyboard.md` dibuat ulang dari plan itu lewat `scripts/build_phase1.py`
- `scripts/align_vo.py` (Whisper) dan `scripts/apply_vo_timing.py` (kunci plan; `--srt` untuk subtitle)
- `postproduction/vo_alignment/`: transkrip, timing kata dan shot, LISTEN_CHECK
- `assets/` + `scripts/build_*.py`: aset Blender (builder bisa dijalankan ulang), `asset_manifest.json`
- `scenes/` + `scripts/build_shot_scenes.py`: scene per shot; `scripts/render_contact_frames.py`, `render_motion_test.py`, `make_contact_sheet.py`
- `camera_briefs/`: brief kamera per shot (`build_camera_briefs.py`)
- `project_brief.json`: ringkasan proyek dan daftar aset

## Aturan tetap
Render Eevee saja, tanpa teks di render. Satu shot satu MP4, lalu gate CapCut. Subtitle verbatim mengikuti VO. Gaya "bahasa dihijiin" tidak dikoreksi.
