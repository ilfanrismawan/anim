# paket-nyasar

Video 2D explainer (formula HowCome). Naskah: `script_vo.md`. Shot: `storyboard.md`.

## Kalau VO asli sudah direkam
1. Perbarui waktu `a`/`z` tiap potongan di `scripts/timing.json` dari alignment Whisper (jangan jalankan `buat_vo.py`, itu menimpa timing dengan TTS).
2. `node scripts/daftar_shot.mjs`, lalu `python scripts/buat_audio.py`
3. `node scripts/render.mjs final semua 3`

Cek frame: `node scripts/render.mjs still 1.5,20` (hasil di `qa/still`). Render satu shot: `node scripts/render.mjs final S15 1`.
