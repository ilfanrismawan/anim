# Desain karakter: Sundel Bolong Baddie

**Satu kalimat:** arwah yang datang paling siap difoto di tongkrongan, sampai dia membelakangi maneh.

Depan = baddie. Belakang = sundel bolong. Pembagian ini cocok untuk one-shot, karena seramnya baru terbuka saat kamera memutar.

| Bagian | Baddie | Tetap sundel |
|---|---|---|
| Kulit | Contour, blush mauve, highlighter | Pucat keunguan seperti tidak ada darah |
| Mata | Siren liner, smokey oxblood, bulu mata tebal, softlens abu | Pupil setitik, maskara luntur; `ghost_eyes` membuatnya hitam penuh |
| Alis dan bibir | Alis tajam ber-slit, bibir overlined glossy | Retak tipis di ujung bibir; senyum bisa melebar tidak wajar |
| Rambut | Sleek belah tengah, money piece oxblood | Hitam sangat panjang, menutupi lubang di punggung |
| Baju | Jaket kulit crop cherry, corset belt, rantai, choker | Gaun putih panjang, ujungnya robek dan kotor |
| Punggung | Lubangnya dibingkai mata ayam perak seperti cutout fashion | Lubang gelap sungguhan (tanpa darah/gore) |
| Aksesori | Hoop, kuku stiletto, platform boots | Melati di telinga |
| Properti | Helm bogo biru, **dibawa** sesuai VO, tidak dipakai | |

Batas: baju tertutup, tidak sensual, tanpa gore, tanpa jumpscare.
Acuan folklor (perempuan, rambut hitam panjang, gaun putih, lubang di punggung yang ditutupi rambut): https://en.wikipedia.org/wiki/Sundel_bolong

## File dan kontrol

- Aset: `assets/sundel_baddie/CHR_Sundel_Baddie.blend`, append collection `CHR_Sundel_Baddie`. Tekstur sudah di-pack.
- Pose: action `POSE_Baddie` (default) dan `POSE_Netral` pada armature `SUNDEL_Rig`.
- Helm: `HELM_Root`, menempel di tulang `forearm.L`.
- Bangun ulang: `bash scripts/run_char.sh sundel`. Uji gerak: `scripts/render_char_motion_test.py -- sundel`.

Semua ekspresi adalah custom property di `SUNDEL_Root`, bisa langsung di-keyframe:

| Property | Guna |
|---|---|
| `blink` 0..1 | 0 melotot, 0.3 tatapan default, 1 tertutup |
| `ghost_eyes`, `creepy_smile`, `brow_angry` 0..1 | Perubahan wajah saat INNAMAA SYUDUDUU |
| `mouth_open` 0..1 | Bicara |
| `look_x`, `look_y` -1..1 | Lirikan |
| `hair_reveal` 0..1 | Rambut tersibak, lubang terlihat |
| `hair_sway`, `skirt_sway` -1..1 dan `hair_float` 0..1 | Gerak rambut dan rok |
| `hole_glow` 0..1 | Bara redup di dasar lubang |

Batas saat ini: dasar lubang (`SUND_Hole_Cavity`) masih tertutup. Untuk kamera tembus, dasarnya perlu dibuka di tahap scene. Rambut belum punya simulasi, jadi pose badan ekstrem bisa membuatnya menembus jaket.
