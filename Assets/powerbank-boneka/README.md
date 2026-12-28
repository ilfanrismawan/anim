# Power bank boneka 20000 mAh (4 kabel)

Sumber: foto dan video di `produk affiliate/power bank/`. Bentuk mengikuti unit di video. Ukuran 68 × 82 × 26 mm adalah **estimasi proporsi**, bukan data pabrik.

- `powerbank_boneka.blend`: master, collection `PB_PowerBank`. Satuan meter, depan = −Y, origin di tengah-bawah.
- `powerbank_boneka_{pink,putih,hitam,ungu}.glb`: versi statis (kabel tersimpan, 3 LED menyala).
- `build_powerbank.py`: membangun ulang `.blend`. `render_preview.py -- semua`: preview dan GLB.

## Kontrol (custom properties di `PB_Root`, semua bisa di-keyframe)
| Properti | Nilai | Fungsi |
|---|---|---|
| `warna` | 0–3 | pink, putih, hitam, ungu |
| `led` | 0–4 | jumlah LED indikator menyala |
| `senter` | 0–1 | dua senter di sudut atas |
| `kabel_1` … `kabel_4` | 0–1 | Lightning, Type-C, Micro, USB: 0 tersimpan, 1 ditarik ke atas |

Pakai lewat **Append** collection `PB_PowerBank`. Untuk **Link**, buat Library Override agar kontrol bisa diubah.
