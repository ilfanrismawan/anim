# Desain karakter: Risoles isi skuter 160cc

**Satu kalimat:** risoles raksasa yang tampak biasa, ternyata isinya skuter merah secerah cabe, lalu lumer dan ketahuan bubur lemu punya Pak Wowo.

- Skuternya yang jadi tokoh (punya wajah). Bentuknya generik: tanpa logo, pelat fiktif "R 160 LES".
- **Bendera lidi bercerita:** "RISOLES ISI: ???" (tidak membocorkan twist) berbalik jadi "BUBUR LEMU PUNYA PAK WOWO".
- Satu aset untuk dua benda: piring menjadi mangkok, kulit lumer memutih, bubur naik dengan siraman gula merah, skuter tercebur tinggal kepalanya.

## File dan kontrol
- Aset: `assets/risoles/CHR_Risoles.blend`, append collection `CHR_Risoles`.
- Pose skuter di `RISOL_Rig`: `POSE_Tegak` (default), `POSE_Ngegas`, `POSE_Ngerem`, `POSE_Belok`, `POSE_Pasrah` (untuk di dalam bubur).
- Bangun ulang: `bash scripts/run_char.sh risoles`. Uji gerak: `scripts/render_char_motion_test.py -- risoles`.

| Property di `RISOL_Root` | Guna |
|---|---|
| `blink`, `mouth_open`, `smile`, `frown`, `kaget`, `lesu` 0..1 | Ekspresi skuter |
| `look_x`, `look_y` -1..1 | Lirikan |
| `getar` -1..1 | Risoles bergoyang; bolak-balik cepat sebelum jebol |
| `jebol` 0..1 | 0 utuh (default), 0,13 retak dan bercahaya, 1 ujungnya pecah dan serpihan mendarat di piring |
| `vario_keluar` 0..1 | 0 sembunyi di dalam (default), 1 nongol separuh. Naikkan mulai `jebol` 0,15, bersama `roda` naik 0,22 |
| `roda` 0..1 | 5 putaran roda |
| `lampu` 0..1 | Lampu depan dan sorotnya |
| `asap`, `asap_fase`, `uap`, `uap_fase` 0..1 | Asap knalpot dan uap; animasikan fasenya |
| `jadi_bubur` 0..1 | Seluruh perubahan; `jebol` dan `vario_keluar` harus 1. Sekitar 1,7 detik terasa pas |

## Dipakai di one-shot (13,74-19,8 dtk)
Urutan ini permintaan pengguna: **risoles utuh dulu, baru twist isinya skuter.**

| VO | Kejadian |
|---|---|
| "tapi risoles" 13,7-15,0 | Dari gelap punggung Sundel, risoles utuh muncul di piring; kamera mendekat |
| "isi" 14,6-15,1 | Bergetar, retak, cahaya bocor dari dalam |
| "vario" 15,2-15,7 | Ujungnya jebol, skuter menerobos, kamera tersentak mundur |
| "160 cc itu" 15,7-17,5 | Diam di wajah skuter |
| "ternyata bubur lemu" 17,5-18,9 | `jadi_bubur` |
| "milik Pak Wowo" 18,9-19,8 | Bendera berbalik terbaca, siap menengadah ke Pak Wowo |

Risoles dilihat dari luar, jadi saat kamera masuk punggung Sundel, risolesnya sudah menunggu di ruang gelap di balik lubang itu dan lampunya menyala dalam 0,35 dtk.
