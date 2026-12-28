# Desain karakter: Guling pembersih WC

**Satu kalimat:** grup chat keluarga menyikat WC dengan "sikat" bergaris, lalu sikatnya menoleh dan ternyata guling yang sedang ngambek.

- Polanya sama dengan risoles dan ramen: **tampak biasa dulu, baru twist.**
- Guling kain lurik kasur jadul, diikat pita merah di dua ujung, bertambal kuning.
- "Mereka" = dua balon chat bersarung tangan karet (Om Grup dan Tante Stiker). Tanpa logo aplikasi.
- WC-nya sabun dan air biru saja, tidak jorok.

## File dan kontrol
- Aset: `assets/guling/CHR_Guling.blend`, append collection `CHR_Guling` (kamar mandinya di sub-collection `PROP_KamarMandi`, bisa dimatikan).
- Pose di `GULING_Rig`: `POSE_Tegak` (default), `POSE_Menyikat`, `POSE_Melotot`, `POSE_Buang_Muka`.
- Bangun ulang: `bash scripts/run_char.sh guling`. Uji gerak: `scripts/render_char_motion_test.py -- guling`.

| Property di `GULING_Root` | Guna |
|---|---|
| `blink`, `mouth_open`, `smile`, `frown`, `marah`, `lesu`, `manyun`, `urat` 0..1 | Ekspresi |
| `look_x`, `look_y` -1..1 | Lirikan |
| `hadap` 0..1 | 0 membelakangi kamera (seperti sikat biasa), 1 menghadap kamera |
| `lipat_tangan` 0..1 | Tangan turun -> bersedekap |
| `gosok` 0..1 | Menyikat 6 putaran; berhenti rapi di 0 dan 1 |
| `angkat` 0..1 | Guling terangkat keluar dari WC |
| `chat` 0..1 | Balon chat di luar frame -> memegangi guling |
| `busa`, `basah`, `bersih`, `kinclong` 0..1 | Busa, kain basah, kerak hilang, bintang kilau |
| `siram`, `siram_fase` 0..1 | Air jadi corong terbuka; animasikan fasenya |

`siram` baru dinaikkan setelah `angkat` mulai, supaya guling tidak menembus pusaran.

## Dipakai di one-shot (43,7-48,0 dtk)
| VO | Kejadian |
|---|---|
| "Makanya, mereka bersihin WC" | Balon chat menyikat WC, kamera mundur |
| "pake guling" | "Sikat" menoleh, ternyata punya muka |
| "ngambek" | Balon chat kabur, guling melotot lalu buang muka |
| jeda ke "Jadi kesimpulannya" | Guling terangkat, WC kinclong, kamera menyelam ke pusaran |

Akhirnya layar gelap di lubang WC; dari situ kamera keluar di badai cicilan.
