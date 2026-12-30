# Aset 3D Murid Les Palsu
Blender 5.2, Eevee, 9:16, 60 fps, clay. Gambar sudah dikemas di dalam `.blend`; sumbernya `tex/ui/`. Memakai pembuat aset `Assets/kasus-gelap/scripts/`.

Bangun ulang dari `video/murid-les-palsu`: `python scripts/make_ui.py`, lalu `bash scripts/aset.sh bangun chr prop veh set:dalam_taksi set:jalan_malam set:jembatan_malam set:kamar_les set:ruang_makan`. Pratinjau: `bash scripts/aset.sh lihat <file>`; uji pasang: `bash scripts/gabung.sh <nama>`; pemeriksaan: `scripts/cek_aset.py`.

| File | Isi |
|---|---|
| `CHR_muridlespalsu.blend` | Sopir (you), Pelaku (siluet), Pelakuseragam (tanpa muka), Ibu |
| `PROP_muridlespalsu.blend` | 20 properti, muka ke -Y |
| `VEH_muridlespalsu.blend` | taksi; bagasi dan pintu sopir terbuka |
| `SET_dalam_taksi` | kabin, setir kiri, argo, kalender, spion |
| `SET_jalan_malam`, `SET_jembatan_malam` | pinggir jalan (S01, S45, S46), jembatan kota (S02) |
| `SET_kamar_les` | lampu `sore` / `malam`, pintu, kalender |
| `SET_ruang_makan` | lampu `hangat` (S32) / `dapur` (S15) |

## Cara pakai
Contoh jalan: `video/murid-les-palsu/scripts/qa_gabung.py`. Fungsi bantu (`fx`, `ganti_gambar`): `aset_alat.py`.
- **Preset lampu:** nyalakan `utama` dan satu preset lain. Taksi: `rem`, `bagasi`, `malam` (lampu depan). `SET_kamar_les` sore: sembunyikan `GRP_LangitMalam`.
- **Taksi:** `Taksi_Bagasi_Pivot` rotasi X 0-62; `Taksi_PintuSopir_Pivot` rotasi Z 0 sampai -62 dengan fx `pintu` menyala. Koper rebah: fungsi `rebah()` di `qa_gabung.py`; aliran di bumper: fx `aliran`.
- **Koper:** fx `tetes`, `genangan`, `basah`; tetes jatuh lewat Z `Koper_Tetes0-2_Pivot`; genangan lewat skala `Koper_Genangan_Pivot`.
- **Sopir:** fx `ngantuk`, `basah` lewat `BC.set_fx`; topi melorot lewat `SOPIR_Topi_Pivot`; ekspresi `neutral`, `kaget`, `ketawa`, `marah`.
- **HP:** `ganti_gambar("IMG_HPLes_Layar", "chat_4")`. Urutan S20-S24: `chat_1` sampai `chat_8`; S30 `chat_tinggal`; S31 `chat_rumah`; S33 `profil_bunga` lalu `profil_kosong`; S13 `hp_telepon`.
- **Dinding HP:** `["nyala"]` 0-1 tiap `LayarHP00-53`, urutan acak di `["urutan"]`. **Laptop:** node `GULIR`, Location Y dari `gulir_awal` ke 0.
- **Kalender:** mulai dengan `Kalender_25_Pivot` dan `Kalender_24_Pivot` terlipat (rotasi X -168), lalu turunkan ke 0.
- **Spion:** `tex/ui/spion.png` gambar diam. Untuk gerak, render `rekam_spion` jadi urutan gambar, balik kiri-kanan, pasang di `IMG_Spion`.
- **Bayangan dua (S36):** matikan `visible_shadow` tokoh Pelaku supaya bayangan aslinya tidak bertumpuk.

## Batas kasus nyata
- **Pink hanya untuk `PROP_gantungan`** (rekaan, bukan fakta kasus). Pelaku tanpa muka; koper tidak punya pivot untuk dibuka; cairan gelap netral, merah hanya dari lampu rem.
- Tanpa merek, lambang, nama sekolah, alamat, atau nama korban.
