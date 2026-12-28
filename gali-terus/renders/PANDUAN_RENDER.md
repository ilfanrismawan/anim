# Render penuh Gali Terus (26 Des 2026): SUDAH DIRENDER

Paket: `exports/vast_bundle_20261226_0617.tar` (358 MB), 42 shot, 5.301 frame, 1080x1920, 60 fps, 32 sampel.
SHA256: `b188c27b64ed338730c6381dcccca27b0b5512eaa2dc1f9391285255fc973040`

- Isinya salinan scene dengan modifier dibekukan (`scripts/bekukan.py`). Di 5 frame uji setengah ukuran, bedanya dengan scene asli tidak terlihat (piksel berbeda >8 tingkat: maks 0,002%). `scenes/` tidak diubah.
- Sudah diuji dari hasil ekstrak paket: 42 scene lolos `cek_scene.py` (env `SCENES=`) dan `cek_siap.py`; S01, S23, S30, S41 dirender 3 frame ukuran penuh (`qa/uji_render_penuh.png`).

## Perkiraan
Acuan: dukun-as, 6.536 frame 64 sampel, RTX 4080 $0,225/jam, 38 menit, $0,163. Untuk Gali Terus: 25-45 menit, sekitar $0,10-0,20.
Batas aman: harga maks $0,25/jam dan render maks 45 menit, jadi paling mahal sekitar $0,23-0,25. Kredit saat dicek: $0,264 (mepet; kalau host pertama macet, sisa kredit bisa kurang).
Shot yang sudah selesai langsung turun ke PC, jadi tidak hilang kalau batas waktu tercapai.

## Perintah (Git Bash, dari D:\Anim). MENYEWA GPU BERBAYAR
```bash
HARGA=0.25 BATAS=2700 bash tools/vast_render/sewa_render.sh exports/vast_bundle_20261226_0617.tar gali-terus $(seq -f 'S%02g' 1 42) > gali-terus/renders/log_sewa.txt 2>&1
bash gali-terus/renders/pantau.sh    # jalankan bersamaan, di proses terpisah
```
Hasil: `gali-terus/renders/baru/Sxx.mp4`, satu MP4 per shot, tidak digabung. Setelah selesai: buktikan `vastai show instances` kosong dan catat biaya sebenarnya di sini.

## Kalau ada scene yang direvisi
Bekukan ulang shot itu dengan `scripts/bekukan.py` ke folder paket, lalu bungkus lagi. `make_bundle.sh` juga bisa, tetapi memakai scene asli yang lebih berat.

## Hasil (26 Des 2026)
Disewa 06.26-07.04. RTX 4080 Super (Spanyol), $0,221/jam, 30 menit, render 5.301 frame sekitar 24 menit. MP4 di `renders/baru/`.
Biaya menurut tagihan Vast.ai: $0,112 + $0,003 untuk mesin pertama yang tidak pernah menyala (diganti otomatis setelah 6 menit) = **$0,115**. Kredit $0,264 -> $0,148. `vastai show instances` kosong setelahnya.
Cek MP4: `python scripts/cek_final.py`.
