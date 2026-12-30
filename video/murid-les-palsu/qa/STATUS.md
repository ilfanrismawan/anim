# Status shot murid-les-palsu (30 Des 2026)

- 46 scene di `scenes/shot_Sxx.blend` (tidak masuk GitHub; dibuat ulang dari `scripts/shots_a.py`, `shots_b.py`, `shots_c.py`).
- Klip pratinjau per shot: `qa/pratinjau/Sxx.mp4`, 360x640, 20 fps, sampel rendah. Bukan hasil akhir.
- Belum ada render penuh 1080x1920 60 fps, belum masuk Editor Video.
- SFX, josjis, dan BGM horor: `scripts/buat_audio.py` -> `postproduction/capcut_handoff/` (siap dibaca Editor Video).
- Pratinjau gabungan (klip + VO + SFX + BGM, tanpa subtitle, atas permintaan pemilik 30 Des): `scripts/gabung_pratinjau.py` -> `qa/pratinjau/pratinjau_gabungan.mp4`. Jalankan lagi setelah klip atau audio berubah.

## Menjalankan ulang
- `bash scripts/pratinjau.sh S01 S02` : susun scene lalu render klipnya. `-s` = lanjutkan yang terhenti tanpa menyusun ulang.
- `bash scripts/shot.sh S01` : tiga gambar diam saja. `scripts/cek_scene.py` : cek frame, fps, ukuran, lensa, gambar terkemas.
- `scripts/lembar_klip.py tmp/x S01 S02` : cek jumlah gambar dan lembar gerak.

## Yang harus diingat saat render penuh
- Bercak tangan S06-S08 sengaja samar (you baru "kira cai"); merahnya baru jelas di S09.
- Darah merah tua diatur `darah()` di `scripts/shot_dasar.py` (dipanggil `build_shots.py`), bukan di aset library. S08 dan S09 memakai tangan berjari lewat `tangan_rinci()`.
- S05 memakai rangkaian gambar `scenes/spion/s_0001.png` s.d. `s_0186.png` (dari `scripts/spion.py`). Folder ini harus ikut kalau render di PC lain atau Vast.ai.
- Akhir S46 harus sama dengan awal S01; ubah kamera atau lampunya lewat `adegan_bagasi()` supaya keduanya ikut.
