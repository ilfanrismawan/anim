# Desain karakter: Tokoh Mie Ayam ("maneh")

**Satu kalimat:** remaja yang begadang, bangun-bangun kepalanya sudah jadi mangkok mie ayam.

- **Kepala:** mangkok ayam jago (motif digambar sendiri, tanpa merek). Wajah di sisi depan, ayam jago terlihat dari samping.
- **Rambut:** mi. Poni pendek, juntaian di sisi wajah, panjang di belakang. Topping: ayam kecap, daun bawang, sawi, bakso, sambal, pangsit, sepasang sumpit.
- **Badan:** hoodie toska kebesaran, kolor kotak-kotak, kaus kaki bergaris. Tali hoodie, leher, tangan, dan kaki terbuat dari mi.
- **Gen Z:** kantong mata begadang dan baju tidur seadanya.
- **Guna di one-shot:** frame 1 close-up mi, kamera mundur, ternyata itu rambut. Posisi yang sama dipakai untuk loop di akhir.

## File dan kontrol
- Aset: `assets/mie_ayam_tokoh/CHR_MieAyam.blend`, append collection `CHR_MieAyam`. Tekstur sudah di-pack.
- Pose: `POSE_Bingung` (default), `POSE_Panik`, `POSE_Duduk_LihatTangan`, `POSE_Netral` pada `MIE_Rig`.
- Bangun ulang: `bash scripts/run_char.sh mie`. Uji gerak: `scripts/render_char_motion_test.py -- mie`.

| Property di `MIE_Root` | Guna |
|---|---|
| `blink`, `mouth_open`, `smile`, `frown`, `worry` 0..1 | Ekspresi dasar |
| `panic` 0..1 | Iris mengecil |
| `look_x`, `look_y` -1..1 | Lirikan |
| `noodle_sway` -1..1 | Rambut mi terayun |
| `noodle_shock` 0..1 | Rambut mi berdiri karena kaget |
| `sweat` 0..1 | Tetes keringat kuah |
| `steam` 0..1, `steam_phase` 0..1 | Banyaknya uap; animasikan `steam_phase` supaya uap naik |

Batas saat ini: di pose duduk, ujung kolor terbuka lebar sehingga bagian dalamnya terlihat dari depan. Tutupi dengan selimut di adegan kamar. Uap berupa lembaran transparan, jadi jangan dilihat tepat dari atas.
