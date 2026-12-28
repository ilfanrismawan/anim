# Aset 3D Tukang Ledeng
Blender 5.2, Eevee, 1080x1920, 60 fps. Tekstur di `tex/ui/` (path relatif). Bangun ulang dari folder `tukang-ledeng`: `python scripts/make_ui.py`, lalu `bash qa/bangun.sh tokoh prop halaman jalan_london koridor potongan_rumah potongan_pipa rumah_lama sel kantor_polisi`. Kantor polisi butuh `video/disket-btk/assets/`; maneh butuh `Assets/characters/CHR_Seri.blend`.

| File | Isi | Shot |
|---|---|---|
| `CHR_tukangledeng.blend` | maneh, Atasan, Penghuni1-3, Polisi1-2, Pelaku | semua |
| `PROP_tukangledeng.blend` | 16 properti, muka ke -Y | semua |
| `VEH_van_ledeng.blend` | van polos; roda dan pintu belakang punya `*_Pivot` | S07, S09 |
| `SET_halaman.blend` | muka rumah, pintu, saluran, keran, ember; lampu `malam`, `pagi`; `GRP_BingkaiJendela` khusus S17 | 15 shot |
| `SET_jalan_london.blend` | deret rumah malam, aspal basah | S07 |
| `SET_koridor.blend` | `GRP_Mandi` (lampu `mandi`), `GRP_Loteng` (lampu `loteng`, `tunggu`); nyalakan satu | S10, S24-S26 |
| `SET_potongan_rumah.blend` | rumah terpotong dan pipa menyala | S19, S20 |
| `SET_potongan_pipa.blend` | `GRP_SumurPenuh` (lampu `penuh`), `GRP_SumurBelah` (lampu `belah`); nyalakan satu | S02, S18 |
| `SET_rumah_lama.blend` | ruang kosong, halaman berkabut | S30 |
| `SET_sel.blend` | sel kosong; sembunyikan `GRP_DindingKamera` | S36 |
| `SET_kantor_polisi.blend` | ubahan disket-btk; lampu tambahan `tanya` | S23, S27, S28, S35 |

## Cara pakai
- Lampu tanpa `preset` yang dipilih harus dimatikan (`utama` selalu menyala). Titik tokoh dan benda: `ANCHOR_*`. Contoh lengkap: `scripts/qa_gabung.py`.
- Pose: `BC.apply_pose` lewat `scripts/build_characters.py`. Tambahan: `cangkir`, `jongkok`, `bahu`, `antre`, `catat`, `topi_dada`. Tangan menyentuh titik tertentu: `raih(P, "L"/"R", titik_dunia)`.
- Topi: `topi(True)` dipakai, `topi(False, True)` dipegang; melorot (S15) lewat `MANEH_Topi_Pivot`.
- Saluran: `Saluran_Tutup_Pivot` (rotasi X), `build_props.set_air("keruh"/"jernih"/"kosong")`. S16 memakai `jernih`.
- Jendela S06: bahan `TL_Kaca_J*` terpisah per jendela. Pagi: matikan cahaya dan `*_Siluet_Pivot`.
- S11, S34: ganti gambar node `IMAGE` ke `surat_00` sampai `surat_24`. S22: skala X `Formulir_Coret_Pivot` 0 ke 1.
- S19: skala Z `PipaCahaya_Pivot` 0 ke 1, `Cahaya_Titik_Pivot` ikut naik. S20: nyalakan bahan `TL_LampuKamarLoteng` dan `CahayaKamarLoteng`.
- S36: `PintuSel_Pivot` 78 ke 0 derajat; `CahayaJendela_Pivot` diputar lalu diredupkan.

## Batas kasus nyata
- **Hijau hanya untuk `PROP_cangkir_hijau`.** `qa/cek.py` memeriksanya.
- Pelaku tanpa fitur muka dan bukan tiruan orang aslinya. Tidak ada isi saluran, jenazah, api, lambang, merek, atau alamat.
