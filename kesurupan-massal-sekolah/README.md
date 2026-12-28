# Kesurupan massal di sekolah: kenapa bisa "menular" satu kelas

**Status (28 Nov 2026):** Fase 0 riset **lolos** (10 klaim, 4 sumber full text). Fase 1 **TERKUNCI ke `voice over.mp3`** (69,96 dtk): `script_vo.md` verbatim rekaman, `shot_plan.json` 19 shot (timing dari Whisper tanpa prompt + koreksi manual INNAMMAA), `storyboard.md`, `camera_briefs/`, SRT per kata & per kalimat di `postproduction/capcut_handoff/`. Kedua validator kamera: 0 error, 0 warning.

**Fase 2 aset SELESAI (28 Nov 2026):** SET_classroom_smp, SET_school_campus_mini, SET_uks_room, CHR_students (9 siswa), CHR_teacher, PROP_classroom_props, PROP_phone_generic. Builder di `scripts/`, preview di `previews/assets/`, `asset_manifest.json` lolos validator (0/0).

**Fase 3–4 SELESAI (28 Nov 2026):** ASSET_xray_head (otak x-ray + glow takut), FX_fear_threads (cahaya di dada + benang mata-ke-mata), FX_sound_ripples (riak suara). Helper shot: `ks_xray.py`, `ks_fx.py`, `ks_pose.Poser.sit_chair()`. Uji mekanisme: `scripts/preview_mechanism.py` → `previews/mechanism/`.

**Fase 7 (28 Nov 2026):** 19 scene shot di `scenes/shot_SXX.blend` (60 fps, terkunci ke VO) dibangun oleh `scripts/build_shot_scenes.py`. Contact sheet sudah melewati 3 putaran review dan perbaikan (`previews/contact_v1/contact_sheet_1..4.png`); semua shot lolos review komposisi. Catatan per shot: `scenes/phase7_notes.json`.

**Gate berikutnya:**
1. Motion test: preview MP4 per shot resolusi rendah (`scripts/render_preview_mp4.py`, satu MP4 per shot, tidak digabung) untuk cek gerak & timing.
2. Listen-check VO + keputusan durasi oleh pemilik channel (sebelum edit CapCut).
3. Fase 9: render final Eevee 1080x1920 60 fps SATU shot per gate CapCut.

Topik **sensitif**: baca "Aturan sensitif" di `script_vo.md` sebelum mengubah naskah atau visual.

---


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
