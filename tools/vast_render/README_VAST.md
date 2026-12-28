# Render final Eevee di vast.ai (multi-proyek)

Tool ini merender scene shot `scenes/shot_<ID>.blend` atau `shots/shot_<ID>.blend` dari satu atau beberapa proyek sekaligus di satu instance GPU vast.ai. Hasilnya **satu MP4 per shot**. Shot tidak pernah digabung; perakitan, VO, subtitle, dan SFX dikerjakan di Editor Video.

## 0. Alur baku (WAJIB, sejak 20 Des 2026): 4 perintah dari PC, tanpa langkah manual di instance
```bash
# 1) cek & bundle
blender -b --factory-startup --python tools/vast_render/cek_siap.py -- <proyek>/scenes/*.blend
bash tools/vast_render/make_bundle.sh <proyek> [...]
# 2) bagi shot seimbang (jangan bagi dengan tangan)
python tools/vast_render/bagi_shot.py --instance 2 <proyek> [<proyek>:1.5 ...]
# 3) sewa: host macet loading > 12 menit / SSH gagal / GPU tak terlihat DIHAPUS & DIGANTI otomatis
bash tools/vast_render/sewa_vast.sh 2            # -> hasil/exports/instances_<stamp>.txt
# 4) per instance (Git Bash terpisah / background): upload, uji GPU, render SEMUA proyek dalam satu run, download otomatis
bash tools/vast_render/jalankan_vast.sh <ip> <port> "<SHOTS dari langkah 2>" hasil/exports/vast_bundle_X.tar -- <proyek> [...]
```
Kode keluar `jalankan_vast.sh` 3 = uji GPU gagal: destroy instance itu (`vastai destroy instance <id> -y`) lalu sewa satu lagi.

**Kesalahan 20 Des 2026 dan pencegahannya** (rugi $0,06 sewa disk + $0,01 GPU menganggur, jule mundur ±45 menit):
| Kesalahan | Pencegahan |
|---|---|
| 3 host macet "loading"/gagal tarik image (SSL), ditunggu sampai 45 menit | `sewa_vast.sh`: batas 12 menit lalu ganti otomatis; hanya host reliabilitas ≥0,99 + internet >800 Mbps; mesin gagal tidak dicoba lagi |
| Disk 90 GB ikut ditagih selama loading | disk default 60 GB (PNG dihapus `pull_vast.sh` begitu MP4 turun) |
| Antrean "tunggu run lain selesai" pakai `pgrep -f run_vast.sh` mencocokkan dirinya sendiri, GPU menganggur | semua proyek dalam SATU `run_vast.sh`; tidak ada rantai run |
| `pkill -f <pola>` lewat ssh ikut membunuh sesi ssh-nya (pola ada di perintah ssh) | skrip remote dikirim sebagai file; tidak pakai pkill -f di perintah ssh |
| Shot tidur-duluan dibagi tangan 9.223 vs 2.772 frame padahal instance ke-2 2x lebih cepat | `bagi_shot.py` (LPT, pakai `--kecepatan` dari hasil uji) |
| SHOTS="S01" juga cocok ke proyek lain yang punya ID sama | SHOTS sekarang boleh `proyek/ID` |
| Uji GPU harus dijalankan & dicek manual | `run_vast.sh` UJI=1 bawaan: 2 frame dulu, batal kalau renderer bukan NVIDIA |

## 1. Bikin bundle (di PC, Git Bash, dari `D:\Anim`)
```bash
bash tools/vast_render/make_bundle.sh ngaca-peuting <proyek-lain> ...
```
Hasilnya `hasil/exports/vast_bundle_<tanggal>.tar`. Isinya `vast_render/` plus scene tiap proyek. Setiap scene disimpan ulang lewat Blender dalam bentuk salinan dengan tekstur eksternal di-*pack* (file sumber tidak diubah). Laporannya ada di `pack_report.txt`, dan bundle berhenti kalau ada file yang hilang. Sample render mengikuti nilai yang tersimpan di tiap .blend: ngaca-peuting 24, anneliese-michel 64, hypnic-jerk 24, ketindihan-sosok 32, panggilan-nama 24, merinding 24.

Syarat supaya proyek lain bisa ikut: scene shot-nya ada di `scenes/` atau `shots/`, contact sheet-nya sudah lolos QC, dan render setting-nya sudah final (resolusi 100%, bukan setting preview).

## 2. Sewa instance
- Pilih GPU NVIDIA (RTX 3090/4090/A5000 sudah cukup; Eevee tidak butuh VRAM besar) dan disk yang cukup. PNG 1080×1920 sekitar 2–4 MB per frame. Bundle 3 Des (`vast_bundle_20261203_0003.tar` + `vast_bundle_20261203_0002.tar` untuk merinding): ngaca-peuting 5.158 frame, anneliese-michel 12.613 frame (64 sample, paling berat), hypnic-jerk 4.774, ketindihan-sosok 6.415, panggilan-nama 6.008, merinding 4.970. Totalnya ≈ 39.900 frame. Kalau `pull_vast.sh` (langkah 4) jalan di PC, PNG tiap shot dihapus begitu MP4-nya sudah turun, jadi disk 50–60 GB cukup. Tanpa itu: pakai `KEEP_PNG=0` atau disk ≥ 150 GB. `run_vast.sh` juga menghapus PNG shot yang sudah terverifikasi kalau sisa disk < 15 GB (`MIN_FREE_GB`).
- Image: `nvidia/cuda:12.4.1-runtime-ubuntu22.04` (atau template Ubuntu + CUDA biasa).
- **Wajib** tambahkan env `-e NVIDIA_DRIVER_CAPABILITIES=all` di Docker options. Eevee butuh library *graphics* NVIDIA (EGL). Tanpa itu, render gagal dengan error EGL / "Unable to open display".

## 3. Upload & jalankan
```bash
# di PC: scp -P <port> hasil/exports/vast_bundle_XXXX.tar root@<ip>:/workspace/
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
Tiap 2 menit (`INTERVAL`) skrip ini mengambil MP4 dari setiap shot yang sudah selesai ke `D:\Anim\video\<proyek>\renders\final\<ID>.mp4`. Setiap file dicek di PC: ukuran harus sama, jumlah frame sesuai, 60 fps, 1080×1920. Kalau lolos, **PNG shot itu langsung dihapus di cloud**; MP4 di cloud tetap disimpan sebagai cadangan. Kalau cek gagal, PNG tidak dihapus dan download dicoba lagi sampai 3 kali. Skrip berhenti sendiri setelah `run_vast.sh` selesai dan semua MP4 sudah turun. Log-nya di `hasil/exports/pull_vast_*.log`. Kalau koneksi putus, jalankan ulang; shot yang sudah turun tidak diulang.

Manual (cadangan):
```bash
# di PC
scp -P <port> "root@<ip>:/workspace/ngaca-peuting/renders/final/*.mp4" D:/Anim/video/ngaca-peuting/renders/final/
scp -P <port> root@<ip>:/workspace/ngaca-peuting/renders/final/{render_log.txt,mp4_check.txt} D:/Anim/video/ngaca-peuting/renders/final/
```
`mp4_check.txt` mencatat jumlah frame, fps, dan resolusi tiap MP4. Cocokkan dengan `shot_timing.json` proyek. Hentikan (destroy) instance setelah semua file turun.

## 5. Setelah render
Lakukan QC tiap MP4 di `renders/final/`, lalu masukkan semuanya ke Editor Video: `python tools/post/masuk_editor.py <proyek> --buka` (aturan: `.agents/skills/educational-3d-director/references/editor-video.md`).

## 6. Paket 17 Des 2026: mie ayam (one-shot) + begadang-subuh
Bundle: `hasil/exports/vast_bundle_20261217_0820.tar` (82 MB), 3.285 + 7.846 = 11.131 frame, 32 sample.
**Buat ulang bundle kalau ada scene yang direvisi:** `bash tools/vast_render/make_bundle.sh ketika-maneh-jadi-mie-ayam begadang-subuh`

Project one-shot memakai `<proyek>/segments.txt` (`<ID> <blend> <awal> <akhir>`): satu .blend dirender sebagai beberapa rentang frame (OS01–OS11), lalu digabung lagi di PC.

```bash
# di instance: uji dulu, lihat GPU_RENDERER dan lama per potongan
SHOTS="OS01" CRF=14 bash vast_render/run_vast.sh ketika-maneh-jadi-mie-ayam
# lalu semuanya (yang sudah selesai dilewati)
PARALLEL=2 CRF=14 bash vast_render/run_vast.sh ketika-maneh-jadi-mie-ayam begadang-subuh
# di PC, selama render
bash tools/vast_render/pull_vast.sh <ip> <port> ketika-maneh-jadi-mie-ayam begadang-subuh
# di PC, sebelum destroy instance
python video/ketika-maneh-jadi-mie-ayam/scripts/gabung_final.py   # renders/oneshot_final_vo.mp4
python video/begadang-subuh/scripts/verify_renders.py              # renders/preview_final_vo.mp4
```

Hasil 17 Des: 1x RTX 3090 (Ryzen 5600X, $0,211/jam), `PARALLEL=3`, 11.131 frame, kredit terpakai $0,27 termasuk tes. `render_shot.py` memakai shadow pool 1024 MB karena 512 MB meluap di babak risoles ("Shadow buffer full").

## 7. Paket 19 Des 2026: tidur-duluan
Bundle: `hasil/exports/vast_bundle_20261219_1921.tar` (34 MB), berisi 36 shot dan 11.995 frame dengan 32 sample. Preflight lolos (`video/tidur-duluan/scripts/preflight_td.py`); whip pan 8 frame di S21 memang disengaja. Render uji S26 di PC: ±16 dtk/frame dengan resolusi penuh. Font "GARUT" sudah di-pack.
**Buat ulang bundle kalau ada scene yang direvisi:** jalankan preflight lalu `bash tools/vast_render/make_bundle.sh tidur-duluan`.

```bash
# di PC
scp -P <port> hasil/exports/vast_bundle_20261219_1921.tar root@<ip>:/workspace/
# di instance
cd /workspace && tar -xf vast_bundle_20261219_1921.tar && tmux new -s render
SHOTS="S21" bash vast_render/run_vast.sh tidur-duluan          # uji: cek GPU_RENDERER + detik per frame
PARALLEL=3 CRF=14 bash vast_render/run_vast.sh tidur-duluan     # semuanya (yang sudah selesai dilewati)
# di PC, selama render (Git Bash kedua)
bash tools/vast_render/pull_vast.sh <ip> <port> tidur-duluan
# di PC, sebelum destroy instance
python video/tidur-duluan/scripts/verify_renders_td.py               # cek 36 MP4 -> renders/preview_final_vo.mp4
```
Perkiraan dari paket 17 Des (11.131 frame, 1x RTX 3090, `PARALLEL=3`, $0,27): ±1,5 jam, kredit ±$0,3–0,5.

## 8. Paket 20 Des 2026: ban stum + jule-ngecas-pusar + tidur-duluan (3 instance paralel)
Cek kesiapan (tanpa mengubah file): `blender -b --factory-startup --python tools/vast_render/cek_siap.py -- <proyek>/scenes/*.blend`. Ketiganya SIAP (1080×1920, 32 sample, tanpa file hilang).

| Proyek | Bundle | Isi | Frame |
|---|---|---|---|
| kalo-maneh-hamil-ban-stum | `hasil/exports/vast_bundle_20261220_0050.tar` (230 MB) | 17 segmen `segments.txt` (`scenes/anim/Sxx_anim.blend`), motion blur | 4.435 |
| jule-ngecas-pusar | `hasil/exports/vast_bundle_20261220_0001.tar` (45 MB) | 18 segmen | 6.924 |
| tidur-duluan | `hasil/exports/vast_bundle_20261219_1921.tar` (34 MB) | 36 shot, motion blur | 11.995 |
| (gabungan, cadangan 1 instance) | `hasil/exports/vast_bundle_20261220_0048.tar` (308 MB) | ketiganya | 23.354 |

Satu instance per proyek supaya yang selesai duluan langsung turun ke PC. Di tiap instance: uji 1 segmen dulu, lalu `PARALLEL=3 CRF=14 bash vast_render/run_vast.sh <proyek>`; di PC: `bash tools/vast_render/pull_vast.sh <ip> <port> <proyek>`. Setelah semua turun: `python video/kalo-maneh-hamil-ban-stum/scripts/gabung_final.py`, `python video/jule-ngecas-pusar/scripts/gabung_final.py`, `python video/tidur-duluan/scripts/verify_renders_td.py`, baru destroy.
Render uji PC ban stum (resolusi penuh): ±12–19 dtk/frame.

## Cara paling aman untuk 1 GPU (24 Des 2026)
`bash tools/vast_render/sewa_render.sh hasil/exports/<bundle>.tar <proyek> S06 S18 S20`
Satu perintah: sewa, unggah, render, unduh, cek jumlah frame/ukuran, lalu **GPU dihapus otomatis**, termasuk saat gagal
atau menganggur. Hasil di `<proyek>/renders/baru/`. Cek dulu gambarnya sebelum menggantikan `renders/final/`.

## 9. Paket 24 Des 2026: disket-btk (belum disewa)
Bundle: `hasil/exports/vast_bundle_20261224_1749.tar` (22 MB), 33 shot, 5.389 frame, 64 sample, tanpa motion blur. Sudah diuji di PC dari folder
terpisah: semua gambar ter-pack, jumlah frame cocok dengan `shot_timing.json`, frame berurutan S29 (160-167) dan S22 (80-85) tanpa kedipan.
Render uji PC: 23-52 dtk/frame.
**Buat ulang bundle kalau ada scene yang direvisi:** `bash tools/vast_render/make_bundle.sh disket-btk`, lalu ganti nama tar di perintah.

```bash
# Git Bash, dari D:\Anim. Menyewa GPU berbayar; GPU dihapus otomatis saat selesai/gagal. BATAS 90 menit.
BATAS=5400 bash tools/vast_render/sewa_render.sh hasil/exports/vast_bundle_20261224_1749.tar disket-btk $(seq -f 'S%02g' 1 33)
```
Hasil: `video/disket-btk/renders/baru/Sxx.mp4` (satu MP4 per shot, tidak digabung).
