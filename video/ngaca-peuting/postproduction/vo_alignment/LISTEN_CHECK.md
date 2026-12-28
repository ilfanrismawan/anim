# Listen-check VO Ngaca Peuting

Sumber: `vo_ngaca.mp3` (85.97 dtk, 60 fps = 5158 frame). Teks subtitle = `shot_text.json` (verbatim rekaman, direkonstruksi dari Whisper + naskah v1 Sunda). Whisper hanya dipakai untuk timing. Kata cocok persis: 153/191.
Dengarkan titik di bawah. Kalau ejaan salah, perbaiki di `postproduction/vo_alignment/shot_text.json` lalu jalankan ulang `python -I scripts/align_vo.py`.

## Kata kasar di VO (disensor di subtitle)

| Waktu | Kata di VO | Di subtitle | Shot |
|---|---|---|---|
| 0:32.84 | anjing, | anj*ng, | SHOT_09 |
| 0:33.28 | goblok, | g*blok, | SHOT_09 |
| 0:33.82 | bangsat, | b*ngsat, | SHOT_09 |
| 1:25.00 | kontol! | k*ntol! | SHOT_18C |

Keputusan pemilik channel (2 Des 2026): audio VO dibiarkan apa adanya, kata kasar disensor hanya di SRT. `shot_text.json` tetap verbatim; sensor diterapkan otomatis saat SRT ditulis.

## Kata yang perlu didengar ulang

| Waktu | Kata (subtitle) | Yang didengar Whisper | Status | OK? |
|---|---|---|---|---|
| 0:00.00 | Maneh | - | matched (p=0.409) | ☐ |
| 0:02.78 | peuting! | peting. | replaced (p=0.726) | ☐ |
| 0:06.02 | jero | jeruk | replaced (p=0.348) | ☐ |
| 0:07.74 | aya | ayah menyarupan benget | replaced (p=0.0) | ☐ |
| 0:08.11 | nu | ayah menyarupan benget | replaced (p=0.0) | ☐ |
| 0:08.47 | nyarupaan | ayah menyarupan benget | replaced (p=0.0) | ☐ |
| 0:08.84 | beungeut | ayah menyarupan benget | replaced (p=0.0) | ☐ |
| 0:11.56 | aya | ayah | replaced (p=0.75) | ☐ |
| 0:22.78 | mimiti | pertama | replaced (p=0.977) | ☐ |
| 0:25.04 | beungeutna | bengetnya | replaced (p=0.98) | ☐ |
| 0:28.50 | Nenek-nenek, | Nenek -nenek, | replaced (p=0.0) | ☐ |
| 0:36.96 | INNAMAA | Innamasibudu! KB | replaced (p=0.0) | ☐ |
| 0:37.45 | SYUDUDUU!! | Innamasibudu! KB | replaced (p=0.0) | ☐ |
| 0:37.95 | Kabeh | Innamasibudu! KB | replaced (p=0.0) | ☐ |
| 0:38.44 | 50 | - | matched (p=0.486) | ☐ |
| 0:39.96 | beungeut | benget | replaced (p=0.507) | ☐ |
| 0:43.04 | sieun | kasiun | replaced (p=0.764) | ☐ |
| 0:50.76 | teuing. | teing. | replaced (p=0.953) | ☐ |
| 0:52.48 | lalaunan | kelamaan | replaced (p=0.957) | ☐ |
| 0:56.90 | aya | ayah diingetan | replaced (p=0.0) | ☐ |
| 0:57.17 | di | ayah diingetan | replaced (p=0.0) | ☐ |
| 0:57.45 | ingetan | ayah diingetan | replaced (p=0.0) | ☐ |
| 0:58.54 | maneh. | - | matched (p=0.475) | ☐ |
| 0:59.62 | Aina | - | matched (p=0.331) | ☐ |
| 0:59.94 | al-miftaahu | almifta | replaced (p=0.55) | ☐ |
| 1:00.76 | yaa | huya | replaced (p=0.552) | ☐ |
| 1:01.22 | akhii? | akih. | replaced (p=0.513) | ☐ |
| 1:07.38 | oge | Gek, | replaced (p=0.705) | ☐ |
| 1:09.24 | tag | teg | replaced (p=0.651) | ☐ |
| 1:13.84 | beungeut | benget | replaced (p=0.571) | ☐ |
| 1:15.32 | malem-malem, | malem -malem, etak | replaced (p=0.0) | ☐ |
| 1:15.91 | eta | malem -malem, etak | replaced (p=0.0) | ☐ |
| 1:17.54 | Eta | Etak | replaced (p=0.943) | ☐ |
| 1:18.56 | nu | yang keringisian yang lengit. | replaced (p=0.0) | ☐ |
| 1:18.86 | keur | yang keringisian yang lengit. | replaced (p=0.0) | ☐ |
| 1:19.17 | ngeusian | yang keringisian yang lengit. | replaced (p=0.0) | ☐ |
| 1:19.47 | nu | yang keringisian yang lengit. | replaced (p=0.0) | ☐ |
| 1:19.78 | leungit. | yang keringisian yang lengit. | replaced (p=0.0) | ☐ |
| 1:21.42 | aya | ayah | replaced (p=0.913) | ☐ |
| 1:21.72 | benernya | benernyah | replaced (p=0.809) | ☐ |
| 1:22.18 | oge. | - | matched (p=0.457) | ☐ |
| 1:22.94 | Geus | Ngespeting | replaced (p=0.0) | ☐ |
| 1:23.24 | peuting | Ngespeting | replaced (p=0.0) | ☐ |

## Timing shot (60 fps)

| Shot | Cut in–out (dtk) | Frame | Durasi (dtk) |
|---|---|---|---|
| SHOT_01 | 0.00–3.83 | 1–230 | 3.83 |
| SHOT_02 | 3.83–9.88 | 231–593 | 6.05 |
| SHOT_03A | 9.88–13.44 | 594–806 | 3.55 |
| SHOT_03B | 13.44–19.76 | 807–1186 | 6.33 |
| SHOT_04 | 19.76–24.53 | 1187–1472 | 4.77 |
| SHOT_05 | 24.53–26.85 | 1473–1611 | 2.32 |
| SHOT_06 | 26.85–28.50 | 1612–1710 | 1.65 |
| SHOT_07 | 28.50–30.40 | 1711–1824 | 1.90 |
| SHOT_08 | 30.40–32.67 | 1825–1960 | 2.27 |
| SHOT_09 | 32.67–34.55 | 1961–2073 | 1.88 |
| SHOT_10 | 34.55–37.95 | 2074–2277 | 3.40 |
| SHOT_11 | 37.95–44.35 | 2278–2661 | 6.40 |
| SHOT_12 | 44.35–51.44 | 2662–3086 | 7.08 |
| SHOT_13 | 51.44–53.72 | 3087–3223 | 2.28 |
| SHOT_14 | 53.72–59.62 | 3224–3577 | 5.90 |
| SHOT_15 | 59.62–62.26 | 3578–3736 | 2.65 |
| SHOT_16 | 62.26–68.74 | 3737–4124 | 6.47 |
| SHOT_17 | 68.74–72.93 | 4125–4376 | 4.20 |
| SHOT_18A | 72.93–77.40 | 4377–4644 | 4.47 |
| SHOT_18B | 77.40–80.15 | 4645–4809 | 2.75 |
| SHOT_18C | 80.15–85.97 | 4810–5158 | 5.82 |
