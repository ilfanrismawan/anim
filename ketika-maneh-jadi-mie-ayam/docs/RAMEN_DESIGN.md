# Desain karakter: Ramen matcha isi KTP

**Satu kalimat:** ramen matcha yang kelihatan normal, lalu sumpit mengangkat KTP yang sedang keenakan berendam.

- Polanya sama dengan risoles: **tampak biasa dulu, baru twist.**
- KTP-nya parodi: "KARTU TANDA PANGSIT, KOTA MANGKOK". Tanpa lambang negara, tanpa nomor, tanpa data orang sungguhan.
- Fotonya hidup: tokoh mie ayam kita sendiri (mangkok, poni mi, hoodie toska). Datanya: Nama MANEH, Pekerjaan MIE AYAM, Status HANEUT, Berlaku SAMPAI KENYANG.
- Handuk putih di tepi kartu = berendam di onsen.

## File dan kontrol
- Aset: `assets/ramen/CHR_Ramen.blend`, append collection `CHR_Ramen`.
- Pose di `RAMEN_Rig`: `POSE_Gantung` (default), `POSE_Ayun_Kiri`, `POSE_Ayun_Kanan`, `POSE_Santai`, `POSE_Nengok_Bawah`.
- Bangun ulang: `bash scripts/run_char.sh ramen`. Uji gerak: `scripts/render_char_motion_test.py -- ramen` (tambah angka, mis. `ramen 16`, untuk pratinjau tiap 16 frame).

| Property di `RAMEN_Root` | Guna |
|---|---|
| `blink`, `mouth_open`, `smile`, `frown`, `kaget`, `lesu` 0..1 | Ekspresi foto |
| `look_x`, `look_y` -1..1 | Lirikan |
| `sumpit` 0..1 | Sumpit datang dari luar frame lalu menjepit |
| `angkat` 0..1 | KTP tenggelam tak terlihat -> terangkat; naikkan setelah `sumpit` = 1 |
| `lumer` 0..1 | Kartu lemas, tinta luntur dan menetes |
| `keringat` 0..1 | Tetes keringat di wajah |
| `aduk` 0..1 | Kuah berputar satu putaran |
| `uap`, `uap_fase` 0..1 | Uap; animasikan fasenya |
| `sedot` 0..1 | Uap tersedot ke +X |

## Dipakai di one-shot (29,08-34,3 dtk)
| VO | Kejadian |
|---|---|
| "Makanya, tong" | Dari uap pekat, ramen terlihat dari atas; kamera turun |
| "sekali-kali nyimpen" | Sumpit masuk dan mencari di kuah |
| "KTP" | KTP terangkat, fotonya merem keenakan |
| "di dalam ramen matcha" | Kamera mendekat, teks kartu terbaca |
| "yang lagi haneut" | Melek, berkeringat, sadar tintanya luntur |
| jeda ke "Nanti kipas" | `sedot`: uap tertarik ke samping, kamera ikut ke kipas |

Putar `RAMEN_Root` supaya +X mengarah ke kipas.
