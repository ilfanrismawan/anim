# Desain karakter: Badai cicilan

**Satu kalimat:** awan imut berpapan "CICILAN 0%*" yang tiba-tiba membesar jadi badai, dan papannya berbalik: "*S&K BERLAKU".

- Polanya sama: **tampak manis dulu, baru twist.**
- Corong badainya pita struk raksasa: "CICILAN KE-7 DARI 99, Rp 99.000, JATUH TEMPO: HARI INI, LAGI".
- Yang ikut terputar: koin Rp, paket, HP, boba, headphone, kalender tanggal 25. Semua tanpa merek.

## File dan kontrol
- Aset: `assets/badai/CHR_Badai.blend`, append collection `CHR_Badai`.
- Pose di `BADAI_Rig`: `POSE_Tegak` (default), `POSE_Miring`, `POSE_Nengok_Bawah`, `POSE_Terdorong`.
- Bangun ulang: `bash scripts/run_char.sh badai`. Uji gerak (bersama mie ayam dan kipas): `scripts/render_char_motion_test.py -- badai`.

| Property di `BADAI_Root` | Guna |
|---|---|
| `mengamuk` 0..1 | Awan kecil putih -> badai besar gelap; turunkan lagi supaya menciut |
| `papan` 0..1 | Papan berbalik dari "CICILAN 0%*" ke "*S&K BERLAKU" |
| `putar` 0..1 | Putaran badai (6 putaran), sambung di 0 dan 1 |
| `tiup` -1..1 | Terdorong angin ke kiri atau kanan |
| `petir` 0..1 | Tiga petir muncul bergantian |
| `blink`, `mouth_open`, `smile`, `frown`, `marah`, `lesu` 0..1 | Ekspresi |
| `look_x`, `look_y` -1..1 | Lirikan |

Di uji gerak `BADAI_Root` diskala 1,2 supaya badainya lebih tinggi dari tokoh mie ayam.

## Dipakai di one-shot (47,2-53,0 dtk)
| VO | Kejadian |
|---|---|
| "Jadi kesimpulannya" | Awan imut menawarkan "CICILAN 0%*" |
| "kalau maneh lagi ada" | Kamera mundur, tokoh mie ayam tertarik melihatnya |
| "badai cicilan" | Awan mengamuk, papan berbalik, struk dan koin berputar |
| "maneh harus pake kipas" | Kipas meniup, badai panik dan terdorong keluar frame |
| "masuk angin" | Kipasnya sendiri yang masuk angin |
