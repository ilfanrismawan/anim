# Desain karakter: PNS Streamer

**Satu kalimat:** pegawai muda yang lesu di meja kantor, begitu live menyala langsung jadi streamer paling heboh.

- Tokoh dan instansi fiktif ("Dinas Konten"), tanpa lambang resmi.
- **Dari depan kamera:** seragam khaki rapi, peci, kacamata, kartu pegawai "JABATAN: STREAMER", headset telinga kucing RGB.
- **Yang tidak masuk kamera live:** kolor pink kotak-kotak, kaus kaki, sandal. Ini punchline saat kamera turun ke bawah meja.
- **Soal kata "jomok" di VO:** lucunya diambil dari gaya live yang lebay (finger heart, hujan gift), bukan mengejek orientasi siapa pun.
- **Guna di one-shot:** kamera menembus lubang ring light, jadi pindah set tanpa cut.

## File dan kontrol
- Aset: `assets/pns_streamer/CHR_PNS_Streamer.blend`, append collection `CHR_PNS_Streamer`. Set meja, kursi, ring light, HP, mikrofon, dan gift ada di sub-collection `PROP_SetStreaming`; sembunyikan kalau hanya butuh tokohnya.
- Pose di `PNS_Rig`: `POSE_Streaming` (default), `POSE_Duduk_Kerja`, `POSE_Duduk_Sapa`, `POSE_Berdiri_Lesu`.
- Bangun ulang: `bash scripts/run_char.sh pns`. Uji gerak: `scripts/render_char_motion_test.py -- pns`.

| Property di `PNS_Root` | Guna |
|---|---|
| `blink`, `mouth_open`, `smile`, `frown`, `semangat` 0..1 | Ekspresi dasar; `semangat` mengangkat alis |
| `lelah` 0..1 | Alis lesu dan kantong mata tebal |
| `look_x`, `look_y` -1..1 | Lirikan |
| `mode_streamer` 0..1 | Headset turun ke kepala dan lampu RGB menyala |
| `rgb_fase` 0..1 | Animasikan supaya warna RGB berjalan |
| `ring_nyala` 0..1 | Ring light, cahayanya ke wajah, dan pantulan di kacamata |
| `finger_heart` 0..1 | Hati di ujung jari; pakai hanya di `POSE_Streaming` |
| `hadiah` 0..1 | Satu gelombang gift naik lalu hilang; ulangi dari 0 |

Lubang ring light berpusat di (0, -1,06, 1,17) dengan jari-jari bersih sekitar 0,21 m. Saat duduk, kakinya menggantung karena tokohnya bertubuh pendek.
