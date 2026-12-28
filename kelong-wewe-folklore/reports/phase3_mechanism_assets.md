# Laporan Fase 3: Aset mekanisme mata & retina (28 Nov 2026)

Status: **SELESAI, berhenti di gate Fase 3.** Belum ada FX (Fase 4), kamera shot final (Fase 7), atau render shot.
Blender 5.2.3 LTS, Eevee. Kedua aset dibangun lewat skrip sehingga bisa dibangun ulang.
Validasi: `validate_manifest.py --check-hashes` menghasilkan **0 error**. Ada 11 warning, semuanya wajar karena aset baru memang tidak punya hash sumber.
Preview:
- `previews/assets/phase3_overview.png` (ringkasan).
- `eye_0*.png` dan `retina_0*.png` (per view), dirender oleh `scripts/preview_mechanism.py`.

## ASSET_eye_cutaway (S11, plus frame pupil-dari-dalam untuk S13→S14)
- **Ukuran dan arah.** Bola mata berskala radius 1 m (sekitar 38x mata CHR_kid). Bagian depan menghadap -Y, sama dengan `KID_Eye.L`.
- **Bagian yang dibuat:**
  - sklera (bagian luarnya putih, dalamnya gelap);
  - kornea bening dengan pantulan cahaya bulat;
  - iris coklat tua berserat radial;
  - pupil berupa **lubang nyata**;
  - lensa;
  - cincin siliaris;
  - retina oranye-merah dengan makula, diskus optikus, dan 25 pembuluh bercabang.
- **Kamera tidak menembus mesh buram.** Jalurnya lewat pupil yang memang berlubang. Kornea dan lensa bisa disembunyikan (`cornea_on`, `lens_on`) tepat di frame saat kamera melewatinya.
- **Match-cut S11** dari wajah anak (scene CHR_kid) ke set ini:
  - Proporsi pupil/iris (~0,5) dan warna iris disamakan dengan CHR_kid.
  - Dengan `inner_glow = 0`, pupil tampak **hitam pekat** (preview eye_01). Potong di frame saat pupil memenuhi layar.
  - Setelah itu naikkan `inner_glow` ke 1 supaya retina "menyala" saat kamera masuk (eye_02 → eye_03).
- **Frame pupil dari dalam (eye_04).** Dengan `outside = 1`, pupil terlihat sebagai lingkaran terang hangat. Bentuk ini cocok untuk match-cut ke bohlam lampu jalan di awal S14.
- **Kontrol `CTRL_Eye`:**

  | Properti | Rentang | Fungsi |
  |---|---|---|
  | `pupil` | 0–1 | Ukuran pupil (shape key "Dilate"). Nilai senja = 0,6. |
  | `inner_glow` | 0–1 | Retina menyala, ditambah berkas cahaya dari pupil. |
  | `outside` | 0–1 | Cakram terang di depan mata. |
  | `cornea_on` | 0/1 | Menampilkan atau menyembunyikan kornea. |
  | `lens_on` | 0/1 | Menampilkan atau menyembunyikan lensa. |

- **Anchor:** PupilCenter, CorneaApex, Fovea, OpticDisc, CamApproach, CamPupilFill, CamInside, CamLookOut.

## ASSET_retina_cells (S12, S13)
- **Komposisi.** Ladang 18 × 28 m berisi **5548 sel batang dan 925 sel kerucut**, disusun dalam kisi heksagonal.
  - Kerucut terbagi merah, hijau, dan biru (sekitar 60/30/10%).
  - Setiap kerucut dikelilingi 6 batang, jadi batang memang lebih banyak.
- **Bentuk sel:**
  - Batang: segmen luar panjang dan ramping.
  - Kerucut: segmen luar meruncing di atas segmen dalam yang menggembung.
- **Kontrol `CTRL_Shift`**, dengan logika tunggal di node group `NG_ShiftLevel`:

  | `light_level` | Kerucut | Batang | Klaim |
  |---|---|---|---|
  | 1 (siang) | Menyala berwarna | Gelap | — |
  | 0,5 (senja / mesopik) | Menyala | Menyala | c05 |
  | 0 (malam) | Gelap ("tidur") | Menyala abu-abu pucat, tanpa warna | c06 |

  - Untuk S13, set `sweep_mix = 1` lalu animasikan `sweep_pos` (sumbu X). Hasilnya garis siang/malam bergerak, dengan pita senja tempat kedua jenis sel menyala bersama (retina_06). Inilah visual "ganti sif".
  - Kontrol lain: `sweep_width` mengatur lebar pita senja, `glow` mengatur pengali emisi.
- **Preview:**
  - retina_01: top-down tinggi, awal crane-down S12.
  - retina_02: top-down rendah, akhir S12. Kerucut berwarna dan batang terlihat jelas berbeda.
  - retina_03–05: eye-level siang, mesopik, dan malam.
  - retina_06: pullback dengan ladang terbagi.

## Kejujuran sains (dicatat juga di docstring skrip & manifest)
- **Metafora visual.** Di retina asli, cahaya melewati lapisan sel lain dulu, dan segmen luar fotoreseptor menghadap *menjauhi* cahaya. Di sini sel dibuat berdiri "seperti pekerja" di bawah cahaya supaya anak 7 tahun bisa melihat dua tim berganti sif.
- **Penyederhanaan ukuran.**
  - Kerucut dibuat lebih tinggi dari aslinya supaya terlihat di sudut eye-level.
  - Rasio batang:kerucut 6:1. Rasio aslinya jauh lebih tinggi (~20:1 secara keseluruhan).
  - Skalanya raksasa (fotoreseptor asli hanya beberapa mikrometer).
- **Arti nyala.** Sel yang menyala berarti "jenis sel ini sedang bekerja". Sel tidak benar-benar memancarkan cahaya.
- Tidak ada klaim baru yang dinarasikan. Shot tetap memakai klaim c05–c08 yang sudah berstatus *qualified*.

## Catatan untuk fase berikutnya
- **Fase 4:**
  - FX_light_particles: partikel cahaya yang turun ke ladang sel (S12).
  - FX_kelong_shadow.
  - FX_flashlight_trails.
  - Driver Purkinje di gang (`purkinje_role`: merah gelap duluan, hijau/biru bertahan) untuk S14.
- **Fase 7:**
  - Kamera S11: potong tak terlihat di frame pupil hitam; kamera melesat masuk dalam 1,6 dtk; kornea dan lensa dimatikan saat dilewati.
  - Komposisi S13: mulai dekat satu kerucut di latar depan, lalu mundur ke pandangan terbagi.
  - Cahaya malam batang agak "putih terbakar". Kalau perlu, turunkan `glow` di frame malam.
  - Sisi belakang iris pada frame pupil-dari-dalam sedikit belang kiri/kanan. Akan ditutup dengan gelap atau blur di Fase 7.
- **Ruang disk.** Disk D: sekarang ~14 GB kosong.
