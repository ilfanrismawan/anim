# Astronot tampak melayang

Video TikTok edukasi 9:16. Baca `project_brief.json`, `research/`, dan `shot_plan.json`.

## Status (19 Nov 2026)
- Fase 0–1 (riset, naskah, storyboard 18 shot): selesai. Fakta C1–C4 dari NASA sudah diverifikasi.
- VO `Voice over astronaut.mp3` (58,12 s) sudah diselaraskan per kata. Ke-127 kata cocok dengan naskah.
  - Data per kata: `postproduction/vo_alignment/word_captions.json` (data mentah Whisper: `whisper_words_raw.json`).
  - Subtitle per kata untuk CapCut: `postproduction/word_captions.srt`. Dengarkan dan cek dulu sebelum dipakai.
  - Durasi shot sudah mengikuti VO: total 1744 frame @30 fps. Rencana lama yang masih placeholder disimpan di `shot_plan.provisional_v1.json`.
  - Disarankan render dengan handle 6 frame di tiap ujung shot (`render_handle_frames_recommended`).
- Fase 2 (aset master): selesai 19 Nov 2026. Ada 7 file di `assets/`, dibuat oleh `scripts/build_*.py` (Blender 5.2.3). Setiap file sudah dibuka ulang dan diverifikasi (`reports/asset_verify/`), kontrolnya diuji, dan preview Eevee ada di `renders/asset_previews/`. Daftar lengkapnya di `asset_manifest.json`.
- Bumi untuk shot orbit: `earth_stylized` (diputuskan 19 Nov 2026). Bumi Indonesia di `space_set_v2.blend` tidak dipakai.
- Fase 7 (sinematografi): 18 file scene di `scenes/shots/SHOT_XX.blend`, dibuat oleh `scripts/build_shots.py`. Isinya lingkungan, cahaya, dan kamera 9:16, dengan handle 6 frame di tiap ujung (penanda IN/OUT). Ada empat set: kabin, lift, dekat orbit (skala meter, Bumi x1e6), dan skala orbit (1 BU = 1000 km, stasiun diperbesar x5000/x15000 sebagai penanda).
  - Contact sheet: `renders/contact_sheet_A.png`, `renders/contact_sheet_B.png`. Motion test: `renders/motion_tests/*_motiontest.mp4` (25%, 15 fps, tiap frame ke-2, hanya untuk review, bukan klip final).
  - Data kamera per shot: `reports/shot_cameras/`. Adapter Bumi lokal (append, tanpa bayangan) dipakai karena shadow acne di skala Bumi membuat permukaannya hitam. Aset sumber tidak berubah.
  - Animasi subjek belum dibuat: astronot dan benda masih diam dalam pose, kabin lift belum jatuh. Itu tahap berikutnya sebelum render final per shot.
Video akhir hanya dirakit di CapCut Pro.
- Render final: 60 fps (`render_config.json`, `scripts/render_preset.py`). Timeline authoring tetap 30 fps; saat render final, Blender memakai time remapping ×2 (kecepatan gerak sama, frame di antaranya diinterpolasi). Proyek dan export CapCut juga 60 fps. Still dan motion test boleh tetap 30 fps dengan resolusi rendah.
- Animasi subjek: selesai 19 Nov 2026. File ada di `scenes/shots_anim/` (scene fase 7 tidak diubah), detailnya di `reports/phase_animation.md`, motion test di `renders/motion_tests_anim/`. Berikutnya: render final per shot (Eevee, 60 fps), satu shot dulu, lalu QA, encode MP4, dan handoff ke CapCut.
- Render final: selesai 20 Nov 2026 (00:17–07:59). Ke-18 shot dirender Eevee 1080×1920 60 fps, lolos QA frame, dan di-encode menjadi MP4 per shot di `postproduction/capcut_handoff/` (catatan trim: `HANDOFF_SHOTS.md`). Status gate: WAITING_FOR_CAPCUT_IMPORT (`postproduction/capcut_gate_status.json`). Log: `renders/final/pipeline_log.txt`; contact sheet: `renders/final_contact_sheet.png`.
- CapCut (20 Nov 2026, dikerjakan lewat computer use): proyek "Astronot Mikrogravitasi" (9:16, 60 fps). Ke-18 klip versi edit (`postproduction/capcut_handoff/edit_length/`, handle sudah dipotong) dijajarkan 01→18 di track utama dengan total 58:08 (58,133 s). VO dipasang di 0 s, dan `word_captions.srt` diimpor sebagai track subtitle per kata (127 kata). Sinkronisasi dicek di detik 8,37 ("menarik").
  - Transisi: dissolve "Larut" 0,5 s hanya di dua potongan bermotif, yaitu SHOT_05→06 (masuk perumpamaan lift) dan SHOT_08→09 (keluar perumpamaan). Potongan lain hard cut di jeda VO. CapCut membuat frame duplikat, sehingga total durasi tetap 58:08 dan sinkronisasi tidak bergeser.
  - Belum dikerjakan: gaya subtitle (masih ukuran default, tebal, putih), SFX, BGM, dan export final. Kolom angka CapCut tidak menerima ketikan dengan andal lewat otomasi, jadi gaya subtitle sebaiknya diatur manual.
  - Status gate di `capcut_gate_status.json` masih WAITING_FOR_CAPCUT_IMPORT sampai user mengonfirmasi sendiri.
- Final (20 Nov 2026): subtitle diedit oleh user di CapCut. BGM "Space Ambient" (pustaka CapCut) dipasang di −17,2 dB, fade masuk 1,0 s dan keluar 1,6 s, dipotong pas 58:08. Dua SFX "Simple Whoosh" di −9,8 dB menjelang transisi 05→06 dan 08→09. Export dari CapCut ke `exports/Astronot Mikrogravitasi.mp4`: 1080×1920, H.264 60 fps, 3.488 frame, AAC stereo, 58,14 s, 28,8 MB, tanpa watermark (dicek dengan ffprobe dan frame sampel). Status gate ke-18 shot: EDITED_IN_CAPCUT (dikonfirmasi user).
  - Versi loudness (dipakai): `exports/Astronot Mikrogravitasi(1).mp4`. Semua track dinaikkan +4 dB dengan keseimbangan tetap (VO +4,0 dB, BGM −13,2 dB, whoosh −6,0 dB; whoosh pertama mendapat fade keluar 0,2 s). Hasilnya −15,0 LUFS terintegrasi, true peak −1,7 dBFS (diukur dengan ffmpeg ebur128), 1080×1920 60 fps, 3.488 frame, 58,14 s. Normalisasi bawaan CapCut (−23 LUFS) tidak dipakai karena malah membuat suara lebih pelan. Versi pertama (−18,9 LUFS) tetap disimpan.
  - Opsi export "Sinkronkan ke ruang" dibiarkan sesuai default CapCut user.
