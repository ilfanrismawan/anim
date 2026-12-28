# Naskah VO — "Kenapa Pocong Digambarkan Melompat?"

Bahasa: Indonesia, sederhana setara anak sekitar 7 tahun (dengan sisipan beat reaksi `INNAMMAA SYUDUDU!!!` setelah nomor 2 dan `Maqoli inna... Inna koli inna skalayy` setelah pertanyaan tali kafan, sopan, tanpa gore, dan tanpa CTA).  
Audio sumber: [voice over.mp3](file:///d:/Anim/video/pocong-folklore/voice%20over.mp3) (**80.20 detik**, diselaraskan ke **80.70 detik = 4842 frame @ 60 fps** melalui `scripts/align_vo.py`; lihat [render_config.json](file:///d:/Anim/video/pocong-folklore/render_config.json)).

| # | Kalimat VO | Klaim | Shot | Waktu Potong (Cut In–Out) | Durasi (Frame @ 60fps) |
|---|---|---|---|---|---|
| 1 | Di cerita seram, hantu pocong selalu bergerak dengan cara melompat. | c01 | SHOT_01 | 0.00–4.62 dtk | 4.62s (`1–277`) |
| 2 | Katanya, itu karena tali kain putihnya lupa dilepas saat dikubur. | c01 | SHOT_02 | 4.62–9.03 dtk | 4.42s (`278–542`) |
| 3 | INNAMMAA SYUDUDU!!! | hook (reaksi 1) | SHOT_03 | 9.03–10.57 dtk | 1.53s (`543–634`) |
| 4 | Tapi, benarkah tali itu yang membuat hantu bisa melompat? | c01 | SHOT_04 | 10.57–14.45 dtk | 3.88s (`635–867`) |
| 5 | Maqoli inna... Inna koli inna skalayy | hook (reaksi 2) | SHOT_05 | 14.45–18.10 dtk | 3.65s (`868–1086`) |
| 6 | Sebenarnya, kain putih itu diikat untuk menjaga kain tetap rapi. | c02 | SHOT_06 | 18.10–22.97 dtk | 4.87s (`1087–1378`) |
| 7 | Tali di kepala, badan, dan kaki menahan kain saat diangkat. | c02 | SHOT_07 | 22.97–27.12 dtk | 4.15s (`1379–1627`) |
| 8 | Jadi, kain tidak terbuka ketika dibawa menuju tempat peristirahatan. | c02 | SHOT_08 | 27.12–31.53 dtk | 4.42s (`1628–1892`) |
| 9 | Lalu tali dilepas sebagai tanda hormat, bukan supaya tidak jadi hantu. | c03 | SHOT_09 | 31.53–35.68 dtk | 4.15s (`1893–2141`) |
| 10 | Uniknya, di cerita Jawa lama, pocong justru tidak melompat. | c04 | SHOT_10 | 35.68–40.52 dtk | 4.83s (`2142–2431`) |
| 11 | Dulu orang menyebutnya wedon, bayangan putih yang melayang pelan. | c04 | SHOT_11 | 40.52–44.68 dtk | 4.17s (`2432–2681`) |
| 12 | Lalu, sejak kapan pocong berubah menjadi hantu yang melompat-lompat? | c04 | SHOT_12 | 44.68–48.67 dtk | 3.98s (`2682–2920`) |
| 13 | Jawabannya ternyata berasal dari lokasi syuting film horor Indonesia. | c05 | SHOT_13 | 48.67–53.03 dtk | 4.37s (`2921–3182`) |
| 14 | Di dalam kain yang sempit, kedua kaki pemain film ikut terikat rapat. | c05 | SHOT_14 | 53.03–57.53 dtk | 4.50s (`3183–3452`) |
| 15 | Karena kakinya tidak bisa melangkah, cara termudah bergerak adalah melompat. | c05 | SHOT_15 | 57.53–62.52 dtk | 4.98s (`3453–3751`) |
| 16 | Gerakan melompat itu terlihat mengejutkan saat muncul di layar bioskop. | c05 | SHOT_16 | 62.52–66.48 dtk | 3.97s (`3752–3989`) |
| 17 | Sejak tahun dua ribuan, banyak film menirunya sampai semua orang hafal. | c05 | SHOT_17 | 66.48–70.93 dtk | 4.45s (`3990–4256`) |
| 18 | Padahal, cerita hantu hanyalah cara orang lama menggambarkan rasa takut. | c06 | SHOT_18 | 70.93–75.47 dtk | 4.53s (`4257–4528`) |
| 19 | Jadi, pocong melompat itu lahir dari kostum film, bukan kisah nyata. | c06 | SHOT_19 | 75.47–80.70 dtk | 5.23s (`4529–4842`) |

## Catatan Listen-Check Hasil Penyelarasan Audio (`161/177` kata cocok langsung)
Saat mengecek subtitle kata-per-kata di `postproduction/word_captions.srt`, periksa 7 titik yang ditandai `align_vo.py`:
- `SHOT_01` (`0.00–1.28s`): Whisper membaca `"menjelaskan,"` untuk `"Di cerita seram,"`.
- `SHOT_02` (`4.68s`): Whisper membaca `"Itu"` untuk `"Katanya,"` (`prob 0.083`).
- `SHOT_08` (`28.14–28.82s`): Whisper membaca `"tetap buka"` untuk `"tidak terbuka"`.
- `SHOT_09` (`34.62–34.92s`): Whisper menggabungkan `"tidak jadi"` menjadi `"terjadi"`.
- `SHOT_10` (`35.88–36.86s`): Audio terdengar mengucapkan `"Unikna teh,"` (jika memang diucapkan demikian, subtitle di CapCut dapat disesuaikan dari `"Uniknya,"` ke `"Unikna teh,"`).
- `SHOT_12` (`44.78–46.14s`): Audio terdengar mengucapkan `"Terus, sejak iraha"` (jika memang diucapkan demikian, subtitle di CapCut dapat disesuaikan dari `"Lalu, sejak kapan"` ke `"Terus, sejak iraha"`).
- `SHOT_17` (`67.16–67.94s`): Whisper menuliskan angka `"2000 -an,"` untuk `"dua ribuan,"`.

## Glosarium Tim Produksi (TIDAK dibacakan, TIDAK dijadikan teks overlay di Blender)
- **Tali kafan & hukum sunnah**: Dalam fikih Islam (berdasar atsar Abdullah bin Mas'ud serta kitab seperti *Al-Mughni* dan *Nihayatul Muhtaj*), tali kafan diikat untuk menjaga kain tetap rapi saat jenazah dipindahkan ke liang kubur. Setelah berada di liang lahat, tali **sunnah** dilepas sebagai adab dan bentuk harapan baik (*tafa'ul*). Jika lupa dilepas, penguburan tetap sah dan kuburan tidak perlu dibongkar; mitos hantu karena tali lupa dilepas adalah *khurafat*.
- **Wedon**: Istilah dalam tradisi lisan Jawa kuno untuk sosok roh berkain putih yang diceritakan melayang atau berdiri diam (dibahas Suwardi Endraswara dan *Historia.id*).
- **Peragaan sopan (Manekin Peraga)**: Pada `SHOT_06`–`SHOT_09`, tim 3D menggunakan boneka peraga/manekin putih netral yang bersih dan skematis untuk menjelaskan fungsi mekanis kain dan tali tanpa menampilkan jenazah atau unsur mengerikan.
- **Gelombang horor pasca-1998 & era 2000-an**: Sebelum Reformasi 1998, tokoh utama film horor Indonesia lebih banyak dipegang figur mistis penguasa gaib; pada era 2000-an (pasca-*Jelangkung* 2001 hingga *Pocong* / *Pocong 2* 2006), visual pocong melompat akibat kostum sempit menjadi ikon utama budaya pop.
- **Simbol budaya**: Dalam kajian antropologi tafsir (seperti Clifford Geertz), kisah makhluk halus bekerja sebagai simbol rasa takut terhadap kematian dan aturan sosial masyarakat.
- **Beat reaksi (`SHOT_03` & `SHOT_05`)**: Sisipan gaya penyampaian khas kreator; teks `INNAMMAA SYUDUDU!!!` dan `Maqoli inna... Inna koli inna skalayy` hanya dibuat sebagai subtitle kata-per-kata di CapCut Pro, **bukan** teks overlay di Blender.

## Cek Kualitas Bahasa Anak ±7 Tahun
- [x] Bisa diikuti anak usia sekitar 7 tahun saat menonton animasinya
- [x] Satu ide per kalimat, kalimat pendek (9–12 kata untuk seluruh kalimat penjelasan)
- [x] Bebas jargon rumit (*sunnah*, *tafa'ul*, *khurafat*, *atsar*, *antropologi* tidak dibacakan; kata *wedon* langsung dijelaskan artinya *"bayangan putih yang melayang pelan"*)
- [x] Setiap langkah sebab-akibat didukung register klaim (`research/claims.json`)
- [x] Sopan terhadap tata cara pemakaman Islam & bebas gore
- [x] Penutup berupa konklusi tenang dan jelas, tanpa CTA
- [x] Direkam & diselaraskan ke `voice over.mp3` (80.20s → 4842 frame @ 60fps); tinggal cek dengar (*listen-check*) pada 7 titik bertanda di CapCut
