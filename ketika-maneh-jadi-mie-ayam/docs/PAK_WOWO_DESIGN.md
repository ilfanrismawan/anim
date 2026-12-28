# Desain karakter: Pak Wowo

**Satu kalimat:** penjual bubur galak yang marahnya sampai puncak, lalu seluruh badannya berubah jadi masjid lengkap dengan toa.

- Tokoh fiktif. Jangan diarahkan mirip orang nyata.
- **Bentuk orang:** perut buncit, singlet, sarung kotak-kotak, handuk leher, sandal jepit, kumis tebal, rambut tipis disisir ke samping, centong bubur.
- **Bentuk masjid:** badan mengembang jadi bangunan, kepala jadi kubah hijau, corong dari mulut jadi toa di atap depan, corong dari telinga jadi toa di dua menara. Sandal jepitnya tertinggal rapi di depan tangga, jadi punchline visual.
- **Guna di one-shot:** perubahan terjadi di depan kamera lewat satu kontrol, tanpa menukar model.

## File dan kontrol
- Aset: `assets/pak_wowo/CHR_PakWowo.blend`, append collection `CHR_PakWowo` (centong di sub-collection `PROP_Centong`).
- Pose di `WOWO_Rig`: `POSE_Galak` (default), `POSE_Marah`, `POSE_Tegak`.
- Bangun ulang: `bash scripts/run_char.sh wowo`. Uji gerak: `scripts/render_char_motion_test.py -- wowo`.

| Property di `WOWO_Root` | Guna |
|---|---|
| `blink`, `mouth_open`, `smile`, `frown`, `galak` 0..1 | Ekspresi dasar; `blink` 0 berarti melotot |
| `marah` 0..1 | Kulit memerah, urat keluar, rambut berdiri, iris mengecil |
| `look_x`, `look_y` -1..1 | Lirikan |
| `asap_kuping` 0..1, `asap_fase` 0..1 | Banyaknya asap; animasikan `asap_fase` supaya menyembur |
| `jadi_masjid` 0..1 | Orang menjadi masjid bertoa |
| `gelombang` 0..1 | Satu semburan cincin suara; ulangi dari 0 untuk semburan berikutnya |

**Aturan wajib:** masuk ke `POSE_Tegak` dulu sebelum `jadi_masjid` mulai naik. Di pose lain, lengannya bisa mencuat dari bangunan.

Ukuran masjid sekitar 1,3 x 0,9 m dengan tinggi 1,7 m, setinggi tokohnya. Kalau di adegan harus terlihat besar, naikkan skala `WOWO_Root` bersamaan dengan `jadi_masjid`. Bangunan tidak memakai tulisan Arab atau wajah, dan bentuk akhirnya masjid yang wajar.
