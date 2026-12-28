# Semut Zombie: Jamurnya Teu Asup ka Otak?!

## Status (28 Nov 2026)
- **Fase 0 riset: selesai.** 18 klaim: 9 verified, 5 qualified, 1 disputed (mitos 'kuasai otak' = twist), 3 unverified ditahan. Lihat `research/research_notes.md`.
- **Fase 1 cerita: draf.** `script_vo.md` (r1, ±53 dtk) dan `shot_plan.json` (16 shot, lolos validator diversity & virtual-cinematography). Camera brief ada di `camera_briefs/`.
- **VO terekam (60,9 dtk) dan timing terkunci.** `shot_plan.json` sudah di-align ke VO. SRT per kata dan per kalimat ada di `postproduction/capcut_handoff/`.
- **Fase 2 aset master: selesai (28 Nov).** Ada 4 file di `assets/`: CHR_ant (rig 28 bone + kontrol rahang/infeksi), PROP_sapling (titik gigit 25,05 cm), PROP_ruler, dan SET_forest_floor (+ latar hutan). Skala 1 BU = 1 cm. Hasil inspeksi ada di `reports/phase2_inspect.json`, contact sheet di `previews/assets/PHASE2_contact_sheet.png`.
- **Fase 3 mekanisme: selesai (28 Nov).** `CHR_ant_cutaway.blend` (turunan non-destruktif: otot rahang + atrofi, otak, sel jamur; 0 sel di dalam otak, terverifikasi) dan `ASSET_muscle_fungus_network.blend` (set mikro 1 BU = 1 µm untuk S10). Hasil inspeksi ada di `reports/phase3_inspect.json`, preview di `previews/mechanism/`.
- **Fase 4 perilaku/FX: selesai (29 Nov).** `CHR_ant_actions` (6 aksi), `CHR_ant_dead_stalk` (gigitan di urat bawah daun + tumbuh jamur via `fungus_stage`), `FX_spores` (GN deterministik, spora mendarat di lantai), `CHR_ant_signal` (denyut dari dada, pecah di ujung = 'belum diketahui'), `FX_daynight`. Hasil inspeksi ada di `reports/phase4_inspect.json`, preview di `previews/motion/`.
- **Fase 5–6** (kontroler/data dan respons teramati) tidak relevan sebagai fase terpisah: tidak ada sistem kontrol atau UI, dan perilaku teramati sudah tercakup di Fase 4.
- **Berikutnya:** Fase 7 sinematografi: look-dev, cahaya, kamera per shot, contact sheet dan motion test sebelum render penuh. Listen-check VO masih pending.

---
# Jamur yang mengendalikan semut jadi zombie (Ophiocordyceps)

Generated cross-niche 3D explainer scaffold. **No assets or renders are created by this scaffold.**

1. Review `project_brief.json` and confirm mechanism facts.
2. Add existing asset file paths in `asset_manifest.json` and do not duplicate them.
3. Refine `shot_plan.json` and phase prompts; omit phases irrelevant to the niche.
4. Run the agent one phase at a time using prompts in `prompts/`.
5. Render blocking previews before a final frame sequence.
6. Render one Eevee shot at a time. Encode its own MP4; do not create a Blender or FFmpeg final edit.
7. Import AND edit each verified shot in the SAME CapCut Pro project before the next render (unless explicit batch permission).
8. Validate shot diversity AND virtual camera planning with scripts/validate_shot_diversity.py and scripts/validate_virtual_cinematography.py; generate camera briefs with scripts/build_camera_briefs.py. Generate editorial handoff with build_postproduction.py.

Target: 50s, 30 FPS, 1080x1920.
