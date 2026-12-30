# Status pratinjau shot (28 Des 2026)
- 37 scene di `scenes/`, penyusun: `scripts/build_shots.py` (S01-S18) dan `build_shots_b.py` (S19-S37). Render ulang satu shot: `bash qa/klip.sh Sxx`, lalu `python scripts/jadikan_mp4.py Sxx`.
- Semua klip sudah dicek: gerak, kedipan (`scripts/qc_pratinjau.py`), waktu aksi terhadap kata VO, dan subtitle (`qa/tinjau_subtitle.png`). Sambungan S37 ke S01: selisih 0,56/255.
- S29 ditandai KEDIP karena lilin ke-16 memang berkedip.
- Batas: pratinjau 12 fps, tanpa blur tipis dan raytracing. Kedipan antarframe 60 fps harus dicek lagi setelah render penuh.
- Pratinjau disetujui pemilik 28 Des 2026.
- Audio: `scripts/buat_audio.py` (BGM + 85 SFX), cek dengan `scripts/qc_audio.py`. SFX dari rekaman CC0 di `tools/post/sfx_cc0`, termasuk dering telepon S08 (Socotel S63). BGM buatan sendiri. Hening total di INNAMAA, "Itu manusia", setelah "Lima belas", dan "ayam goyeng" kedua.
- Berikutnya: persetujuan audio, render penuh, rakit di Editor Video.
- Render penuh di PC: `LANJUT_RENDER.bat` (P = jeda, L = lanjut, Q = keluar) dan `PAUSE_RENDER.bat`; skrip `scripts/render_penuh.py`. Hasil per shot di `renders/final/`. Terukur 32-55 dtk/frame saat PC juga merender proyek lain.
