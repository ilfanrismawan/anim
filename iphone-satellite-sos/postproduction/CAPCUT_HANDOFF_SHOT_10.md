# CapCut handoff — SHOT_10

| Item | Nilai |
|---|---|
| Klip | `renders/shots/SHOT_10.mp4` |
| Frame | 1–210 (210 frame, 3,500 dtk @ 60 fps), 1080×1920, H.264 CRF 16, yuv420p, tanpa audio |
| Render | Blender 5.2.3 Eevee, 32 sampel. Scene `scenes/shot_10.blend`, skrip `scripts/stage_shot_10.py` (Native 60 fps) |
| Narasi | "Pohon lebat, bukit, dan gedung tinggi bisa menghalangi." |
| Timing | **Sementara** (belum ada VO) |
| Klaim | sos-06 (pohon lebat, bukit, dan gedung tinggi bisa menghalangi sinyal satelit) |

## Isi visual
- Tampilan penampang samping (*side-on cross-section strip*) bergaya infografis 3D yang memperlihatkan empat skenario transmisi sinyal dari iPhone ke satelit.
- **Titik 1 (Terbuka):** iPhone di tanah lapang memancarkan berkas sinyal cyan (*ray_open*) mulus dan tanpa hambatan menembus angkasa bebas.
- **Gerakan kamera:** *Lateral-truck* menyapu secara mulus dari kiri ke kanan (X = -11.0 ke +9.0) dengan kurva Bezier ritmis.
- **Titik 2 (Pohon):** Berkas sinyal kedua (*ray_tree*) meluncur ke atas-kiri dan menabrak kerimbunan pohon pinus tebal, memicu kilatan peringatan jingga-merah (*block flash*).
- **Titik 3 (Bukit):** Kamera bergeser memperlihatkan bukit batu cadas (*FXB_Hill*); berkas sinyal (*ray_hill*) terhantam lereng bukit dan terputus dengan kilatan hambatan.
- **Titik 4 (Gedung Tinggi):** Kamera mengunci gedung apartemen bertingkat tinggi (*FXB_Building*); berkas sinyal (*ray_building*) membentur dinding gedung beton dan terblokir total.
- Tidak ada teks atau label sintetis yang dibakar ke dalam render 3D (sesuai kontrak QA visual).

## Saran edit di CapCut
- **Masuk:** sambungan (*cut*) langsung dari SHOT_09. Dari pemandangan tempat terbuka, langsung melompat ke diagram perbandingan potongan samping.
- **Ketukan narasi:**
  - *"Pohon lebat..."* sinkron dengan pancaran sinyal membentur pohon pinus dan meledak menjadi kilatan jingga (frame 20–60).
  - *"...bukit..."* sinkron saat kamera menyapu melewati lereng bukit dan sinyal terputus di batuan (frame 60–120).
  - *"...dan gedung tinggi bisa menghalangi."* sinkron saat kamera mengunci gedung bertingkat dan sinyal terhenti pada dinding beton (frame 120–180).
- **Keluar:** cut ke SHOT_11 (tampilan simetris pipa sempit sinyal satelit).
- **Scene SFX:** efek audio desis sinyal radio terputus (*signal break / glitch buzz*) setiap kali berkas membentur penghalang.

## Catatan teknis
- **Render 60 FPS:** 210 frame diproduksi dalam resolusi 1080×1920 pada 60 fps.
- **Pencahayaan & Bayangan:** Key light matahari terarah untuk bayangan kontak tegas pada pangkal pohon, gedung, dan dudukan ponsel, dipadukan dengan langit malam/senja bergradasi emissive.
- **DoF:** Bukaan f/5.6 dengan fokus terkunci pada bidang potongan objek penghalang (`CAM_SHOT_10_Target`).

## Status
- [ ] Klip dibuat dan dicek teknis (sedang diantrekan)
- [ ] QA visual frame terverifikasi
- [ ] Diimpor ke CapCut — menunggu konfirmasi pengguna
- [ ] Diedit di CapCut — menunggu konfirmasi pengguna

Catatan gate: dirender atas permintaan beruntun pengguna ("lanjut render shot selanjutnya dengan 60fps").
