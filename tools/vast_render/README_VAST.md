# Render final Eevee di vast.ai (multi-proyek)

Tool ini merender scene shot `scenes/shot_<ID>.blend` atau `shots/shot_<ID>.blend` dari satu atau beberapa proyek sekaligus di satu instance GPU vast.ai. Hasilnya **satu MP4 per shot**. Shot tidak pernah digabung; perakitan, VO, subtitle, dan SFX tetap dikerjakan di CapCut.

## 1. Bikin bundle (di PC, Git Bash, dari `D:\Anim`)
```bash
bash tools/vast_render/make_bundle.sh ngaca-peuting <proyek-lain> ...
```
Hasilnya `exports/vast_bundle_<tanggal>.tar`. Isinya `vast_render/` plus scene tiap proyek. Setiap scene disimpan ulang lewat Blender dalam bentuk salinan dengan tekstur eksternal di-*pack* (file sumber tidak diubah). Laporannya ada di `pack_report.txt`, dan bundle berhenti kalau ada file yang hilang. Sample render mengikuti nilai yang tersimpan di tiap .blend: ngaca-peuting 24, anneliese-michel 64, hypnic-jerk 24, ketindihan-sosok 32, panggilan-nama 24, merinding 24.

Syarat supaya proyek lain bisa ikut: scene shot-nya ada di `scenes/` atau `shots/`, contact sheet-nya sudah lolos QC, dan render setting-nya sudah final (resolusi 100%, bukan setting preview).

## 2. Sewa instance
- Pilih GPU NVIDIA (RTX 3090/4090/A5000 sudah cukup; Eevee tidak butuh VRAM besar) dan disk yang cukup. PNG 1080×1920 sekitar 2–4 MB per frame. Bundle 3 Des (`vast_bundle_20261203_0003.tar` + `vast_bundle_20261203_0002.tar` untuk merinding): ngaca-peuting 5.158 frame, anneliese-michel 12.613 frame (64 sample, paling berat), hypnic-jerk 4.774, ketindihan-sosok 6.415, panggilan-nama 6.008, merinding 4.970. Totalnya ≈ 39.900 frame. Kalau `pull_vast.sh` (langkah 4) jalan di PC, PNG tiap shot dihapus begitu MP4-nya sudah turun, jadi disk 50–60 GB cukup. Tanpa itu: pakai `KEEP_PNG=0` atau disk ≥ 150 GB. `run_vast.sh` juga menghapus PNG shot yang sudah terverifikasi kalau sisa disk < 15 GB (`MIN_FREE_GB`).
- Image: `nvidia/cuda:12.4.1-runtime-ubuntu22.04` (atau template Ubuntu + CUDA biasa).
- **Wajib** tambahkan env `-e NVIDIA_DRIVER_CAPABILITIES=all` di Docker options. Eevee butuh library *graphics* NVIDIA (EGL). Tanpa itu, render gagal dengan error EGL / "Unable to open display".

## 3. Upload & jalankan
```bash
# di PC: scp -P <port> exports/vast_bundle_XXXX.tar root@<ip>:/workspace/
cd /workspace && tar -xf vast_bundle_XXXX.tar
tmux new -s render          # supaya tetap jalan kalau SSH putus
bash vast_render/run_vast.sh ngaca-peuting hypnic-jerk ketindihan-sosok panggilan-nama merinding anneliese-michel
```
(anneliese-michel ditaruh terakhir karena paling berat; proyek lain sudah selesai duluan kalau instance perlu dihentikan.)
- Saat pertama jalan, skrip menginstal ffmpeg dan lib EGL, lalu mengunduh Blender `5.2.3` LTS, sama dengan versi di PC (bisa diubah lewat `BLENDER_VERSION`).
- Uji dulu 1 shot pendek: `SHOTS="SHOT_06" bash vast_render/run_vast.sh ngaca-peuting`. Lihat baris `GPU_RENDERER` dan waktu per shot. Kalau isinya `llvmpipe`/software, GPU tidak terpakai; perbaiki env di atas.
- **Resume:** frame yang sudah ada dilewati. Jalankan ulang perintah yang sama kalau instance mati atau ada `[FAIL]`.
- **Mode paralel:** `PARALLEL=2 bash vast_render/run_vast.sh ...` menjalankan 2 proses Blender di 1 GPU. Setiap proses mengambil shot berikutnya yang belum diklaim, jadi tidak ada shot yang dirender dua kali. Banding dulu waktu 1 vs 2 proses di render uji, lalu pakai yang lebih murah per frame.
- **Lebih cepat = bagi ke beberapa instance.** Biaya per frame hampir sama, jadi 4 GPU murah selama ±3 jam sama mahalnya dengan 1 GPU selama ±13 jam. Uji 3 Des di RTX 3060 (4 core): 1 proses ≈1,33 dtk/frame, `PARALLEL=2` ≈0,98 dtk/frame (24–32 sample). Bagi per proyek, atau per rentang shot dengan `SHOTS="S15 S16 ..."`. Jalankan satu `pull_vast.sh` per instance; beberapa instance boleh mengirim ke proyek yang sama asalkan shot-nya berbeda.
- Opsi: `SAMPLES=<n>` (menimpa sample semua proyek), `SCALE=100`, `ENCODE=1`, `KEEP_PNG=0` (KEEP_PNG=0 menghapus PNG setelah MP4 terverifikasi, supaya download lebih kecil).

## 4. Ambil hasil (otomatis per shot)
Begitu render jalan, buka Git Bash kedua di PC (`D:\Anim`) dan biarkan jalan:
```bash
bash tools/vast_render/pull_vast.sh <ip> <port> ngaca-peuting hypnic-jerk ketindihan-sosok panggilan-nama merinding anneliese-michel
```
Tiap 2 menit (`INTERVAL`) skrip ini mengambil MP4 dari setiap shot yang sudah selesai ke `D:\Anim\<proyek>\renders\final\<ID>.mp4`. Setiap file dicek di PC: ukuran harus sama, jumlah frame sesuai, 60 fps, 1080×1920. Kalau lolos, **PNG shot itu langsung dihapus di cloud**; MP4 di cloud tetap disimpan sebagai cadangan. Kalau cek gagal, PNG tidak dihapus dan download dicoba lagi sampai 3 kali. Skrip berhenti sendiri setelah `run_vast.sh` selesai dan semua MP4 sudah turun. Log-nya di `exports/pull_vast_*.log`. Kalau koneksi putus, jalankan ulang; shot yang sudah turun tidak diulang.

Manual (cadangan):
```bash
# di PC
scp -P <port> "root@<ip>:/workspace/ngaca-peuting/renders/final/*.mp4" D:/Anim/ngaca-peuting/renders/final/
scp -P <port> root@<ip>:/workspace/ngaca-peuting/renders/final/{render_log.txt,mp4_check.txt} D:/Anim/ngaca-peuting/renders/final/
```
`mp4_check.txt` mencatat jumlah frame, fps, dan resolusi tiap MP4. Cocokkan dengan `shot_timing.json` proyek. Hentikan (destroy) instance setelah semua file turun.

## 5. Setelah render
Lakukan QC tiap MP4, lalu import ke CapCut **satu per satu** sesuai gate CapCut di skill: konfirmasi tiap shot sebelum lanjut ke shot berikutnya. Proyek CapCut diset 60 fps.
