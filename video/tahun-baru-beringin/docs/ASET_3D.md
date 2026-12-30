# Aset 3D tahun-baru-beringin

Semua kontrol adalah custom property di `<ASET>_Root`. Untuk shot, pakai `scripts/tb_api.py` (contoh di awal file). Build: `sh scripts/run.sh build <nama>`; QA: `sh scripts/run.sh qa <file.blend> [view]`; uji gabungan: `sh scripts/gab.sh G1..G8`.

| File | Isi | Kontrol / pose |
|---|---|---|
| `assets/sets/SET_Beringin.blend` | Beringin tua, papan larangan, spanduk 2027, lampu hias, 4 obor, pagar, kampung 360 derajat | `BRG_Root`: `api`, `lampu`, `bulan` |
| `assets/chr_jurig/CHR_JurigBeringin.blend` | Jurig akar ±3,1 m, ber-rig | `JURIG_Root`: `kobar` (api di badan), `bangkit`, `melongo`, `mukbang`, `mata`, `alis`; pose Tegak, Popolongoan, Menerkam, Pegang, Pergi |
| `assets/chr_abel/CHR_Abel_TahunBaru.blend` | Turunan CHR_Abel kanonik | `ABEL_Root`: `nyala`, `semongko`, `takut` + kontrol lama; pose Panik, Lari, Kaku, Pingsan, GigitNisan |
| `assets/props/PROP_NisanTrio.blend` | 3 nisan asli, satu per anak | `NISAN_<JULE/ASEP/ABEL>_Root`: `gigit` 0..3; pasang dengan `T.gigit_nisan()` |
| `assets/props/PROP_AkarCengkeram.blend` | Tangan akar di pergelangan kaki, akar merayap | `AKAR_Root`: `muncul`, `cengkeram`; `RAYAP_Root`: `merayap` |
| `assets/props/PROP_TahunBaru.blend` | Korek kayu, korek gas, kembang api tetes, kotak 16 tembakan, roket, terompet, topi, api unggun, obor, jagung bakar, jagung pengantin, semongko, HP 23:59/00:00, batang duduk | `nyala`, `habis`, `sumbu`, `api`, `tepat`, dst. |
| `assets/fx/FX_KembangApi.blend` | 4 ledakan langit | `LEDAK1..4_Root`: `roket`, `fase` |

Jule (kerudung) dan Asep diambil dari `Assets/characters/CHR_Seri.blend`; pose barunya (`nantang`, `nyekes`, `lari`, `gorowok`, `gigit`) ada di `tb_api.py`.

Aset lama yang dicek: CHR_Seri, PROP_Nisan, SET_KuburanBelakang, ENV_Sekitar (dipakai untuk latar kampung), SET_kebun_kuburan. Beringin, kembang api, korek, dan jurig akar belum ada di library.
