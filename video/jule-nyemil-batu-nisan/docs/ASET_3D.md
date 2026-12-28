# Aset 3D: "Jangan Pernah Tidur sambil Nyemil Batu Nisan"

Dibuat 24 Des 2026. Blender 5.2 Eevee, meter, Z atas, depan ke -Y, clay/stylized. Tekstur sudah di-pack, tanpa library luar.
Semua kontrol adalah custom property di `<ASET>_Root` (0..1 kecuali ditulis lain) dan bisa di-keyframe.
Ringkasan visual: `qa/SHEET_gabungan.png` (aset dipakai bersama), `qa/SHEET_*.png` (per aset).

## Per adegan
| Waktu VO | Isi | Aset & kontrol |
|---|---|---|
| 0–8 | Nyemil nisan sebelum tidur | Jule pose `gigit_nisan`; `PROP_NisanCamilan` `gigit` 0→3; kamar *(lama)* |
| 8–18 | Gigi rontok | `PROP_GigiRontok`; Jule ekspresi `ketawa` + `ompong` |
| 18–32 | Menggigit nisan langsung di kuburan belakang rumah | `SET_KuburanBelakang`; `PROP_NisanCamilan` `gigit` 1→3 |
| 32–40 | Perut dingin, bau tanah basah | Jule `dingin`; `bau` + `bau_fase` |
| 40–46 | Kulit jadi marmer | Jule `marmer` (kulit), `marmer_baju` (baju & rambut) |
| 46–64 | Kaku, ukiran di kening | Jule pose `kaku` + `ukiran`; ibu & bapak *(lama)* |
| 64–76 | Rumah sakit, terbaca kipas angin | `SET_RumahSakit` `pindai`, `hasil` 0→1, `alarm`; `CHR_dokter` pose `tolak`; `CHR_Kipas` *(lama)* |
| 76–83 | KTP jadi nasi kuning | `SET_Kelurahan`; `CHR_petugas`; `PROP_KTP` `nasi` 0→1; `PROP_NasiKuning` |
| 83–88 | Mata sein + air terjun | Jule `sein_L/R` (kedip ±0,35 dtk), `air_terjun` 0→1, `aliran` naik terus |
| 88–101 | Lumut Julid di aquarium | `PROP_Akuarium` + Jule pose `melayang`, `lumut`, `marmer` .6; malam: di `SET_KuburanBelakang` |
| 101–112 | Dikira pak presiden pidato | `PROP_MimbarPidato` di depan aquarium |
| 112–121 | Duyung dugong | Jule `dugong`, `moncong`, `kibas`/`ayun` (-1..1) |

## File baru
| File (`assets/`) | Collection |
|---|---|
| `chr_jule/CHR_Jule_Nisan.blend` | `CHR_jule` |
| `chr_pendukung/CHR_Pendukung_Nisan.blend` | `CHR_dokter`, `CHR_petugas` |
| `props/PROP_Nisan.blend` | `PROP_NisanCamilan`, `PROP_Serpihan`, `PROP_KeripikNisan` (tidak dipakai lagi), `PROP_GigiRontok`, `PROP_KTP`, `PROP_NasiKuning`, `PROP_MimbarPidato` |
| `props/PROP_Akuarium.blend` | `PROP_Akuarium` (`air`, `gelembung`, `gelembung_fase`, `lumut`, `lampu`, `ayun`) |
| `sets/SET_KuburanBelakang.blend` | `SET_KuburanBelakang` (`lampu_rumah`, `bulan`; world `KUB_Langit`) |
| `sets/SET_RumahSakit.blend` | `SET_RumahSakit` |
| `sets/SET_Kelurahan.blend` | `SET_Kelurahan` (`lampu`, `kipas`) |
| `props/PROP_Tambahan.blend` | `PROP_Nyamuk` (`bengkok`, `sayap`), `PROP_Sendok`, `PROP_Senter` (`nyala`), `PROP_SelimutNisan` |
| `sets/ENV_Sekitar.blend` | `ENV_Luar` (`lampu`), `ENV_Plafon`, `ENV_HiasKamar` (wallpaper, bingkai, lampu tumblr) |

## Dipakai ulang (tidak disalin; sudah diuji di `scripts/shots_diam.py`)
Kamar: `video/tidur-duluan/assets/SET_tidur.blend`. Ibu & bapak: `video/jule-ngecas-pusar/assets/chr_pendukung/CHR_Pendukung.blend`. Kipas scroll TikTok: `video/ketika-maneh-jadi-mie-ayam/assets/kipas/CHR_Kipas.blend`.

## Catatan pemakaian
- API: `scripts/nisan_api.py` (`load`, `pose`, `expr`, `set`). Contoh susunan scene: `scripts/qa_gabungan.py`.
- Telentang di ranjang RS: `JULE_Root` di (.78, .35, .92), rotasi (-90, 0, 90) derajat. Di aquarium: root z ±0,56.
- `ukiran` menyibak poni otomatis. `ompong` hanya terlihat di ekspresi `ketawa`.
- Genangan & buih air terjun menempel di lantai (`JULE_Root`), jadi hanya untuk Jule berdiri.
- Teks karangan (ukiran kening "JULE / WILUJEUNG ENJING KAMARI", isi KTP, papan) ada di `scripts/make_textures.py`.
- Presiden hanya lewat mimbar, tanpa sosok atau lambang negara asli.
- Set tidak berlangit-langit: pasang `ENV_Plafon`; wajah di kuburan perlu key light tambahan per shot.

## Bangun ulang
```bash
python scripts/make_textures.py
sh scripts/run.sh build build_props build_akuarium build_jule_nisan build_pendukung build_set_rs build_set_kelurahan build_set_kuburan
sh scripts/run.sh qa assets/props/PROP_Nisan.blend 0
```
Jangan render QA lebih dari 2 proses sekaligus di PC ini (RAM 14 GB, GPU terintegrasi).
