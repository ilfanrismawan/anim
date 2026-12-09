# Naskah VO (v2, bahasa Indonesia): "Kenapa waktu ketindihan suka ada sosok?"

Status: **VO sudah direkam** (`vo_ketindihan.mp3`). Naskah ini ditulis dalam **bahasa Indonesia sebagai acuan isi**; rekaman VO-nya tetap berbahasa Sunda (gaya "bahasa dihijiin"). Kalimat Arab dan beat "INNAMAA SYUDUDUU!!" tidak diterjemahkan.
Riset: `research/claims.json` (14 klaim, lolos `validate_research.py --strict`).
Acuan aturan: skill `anim-repo-director` + `docs/learnings/` (baseline ketindihan, data akun 2 Des 2026).
Format: 9:16, 1080×1920, **60 fps**. Durasi bebas, perkiraan **±85 dtk** (dikunci ulang dari Whisper).
Dipasang sebagai **balasan komentar** di video ketindihan, tapi cerita **berdiri sendiri** (tidak perlu nonton video pertama). **Bukan Part 2, tanpa label/janji lanjutan.**

> **Subtitle tetap verbatim mengikuti ucapan VO Sunda** (hasil Whisper / `LISTEN_CHECK.md`), bukan teks Indonesia di bawah. Gaya "bahasa dihijiin" di VO disengaja, jangan dibakukan.

## Naskah

| # | Detik (perkiraan) | Kalimat VO (isi, bahasa Indonesia) | Teks layar (CapCut) | Klaim | Shot |
|---|---|---|---|---|---|
| 1 | 0,0–2,5 | **Kamu bangun tengah malam… badan nggak bisa gerak.** | **SIAPA YANG BERDIRI DI POJOK?** (hook, muncul frame 1) | k01 | S01 |
| 2 | 2,5–6,5 | Terus… di pojok kamar, ada yang berdiri. Memperhatikan kamu. | – | k04 | S02 |
| 3 | 6,5–11 | Mau teriak, suara nggak keluar. Dada terasa berat, kayak ada yang menekan. | – | k01, k04 | S03 |
| 4 | 11–16 | **Kenapa ya, waktu ketindihan suka ada "sosok"?** Nggak semua orang mengalami, tapi banyak sekali yang merasakannya. | KENAPA SUKA ADA SOSOK? | k05, k04 | S04 |
| 5 | 16–23 | Dan ini yang paling aneh: menurut satu penelitian, kebanyakan merasa itu **bukan manusia**. Kalaupun kelihatan seperti manusia… biasanya orang yang **tidak dikenal**. | KEBANYAKAN: BUKAN MANUSIA | k06 | S05 |
| 6 | 23–29 | **Ngaku aja: kamu pernah kan, belum lihat apa-apa, tapi sudah YAKIN ada yang memperhatikan dari pojok?** Rasa "ada yang hadir" datang duluan… sosoknya belakangan. | RASANYA DULUAN, SOSOKNYA BELAKANGAN | k07 | S06 |
| 7 | 29–37 | Di Turki, namanya **Karabasan**. Di Italia, **Pandafeche**. Di sini… **eureup-eureup**. Beda negara, ceritanya mirip sekali. Kok bisa sama? | Karabasan (Turki) · Pandafeche (Italia) · Eureup-eureup | k10 | S07A–S07B |
| 8 | 37–41 | *(nada santai, kayak ngobrol)* Sebelum kita masuk ke dalam otak… **اَلْقِطَّةُ نَائِمَةٌ تَحْتَ السَّرِيْرِ** | *Al-qiththatu naa-imatun tahtas-sariir* | – (jokes) | S08 |
| 9 | 41–46 | Karena yang membuatnya sama: **otakmu sendiri.** | – | k02 | S09 |
| 10 | 46–52 | Waktu ketindihan, otak sudah bangun setengah, tapi setengahnya lagi masih bermimpi. Otot masih dikunci lemas. | SETENGAH BANGUN, SETENGAH MIMPI | k02 | S10 |
| 11 | 52–58 | **Para peneliti menduga**, bagian otak yang tugasnya **menjaga dari bahaya** ikut menyala. Siaga penuh! Tapi badan nggak bisa kabur. | – | k08 | S11 |
| 12 | 58–64 | Otak yang sedang bermimpi mencari jawaban: "Bahayanya di mana?"… lalu menggambar sendiri: sosok di pojok. **INNAMAA SYUDUDUU!!** | – (biarkan beat bernapas, tanpa teks) | k07, k08 | S12 |
| 13 | 64–71 | Dada yang berat juga sama. Para peneliti menduga, karena otot sedang dikunci, napas **terasa** berat, padahal otot napas tetap bekerja. | – | k09, k03 | S13 |
| 14 | 71–79 | Kabar baiknya: sosok itu nggak bisa menyentuh kamu. Nggak berbahaya, biasanya hilang sendiri, beberapa detik sampai beberapa menit. Kalau sering sekali sampai takut tidur, cerita ke dokter. | TIDAK BERBAHAYA | k11, k12 | S14A–S14B |
| 15 | 79–85 | Jadi… bukan sosoknya yang datang ke kamu. **Kamu yang membuat sosoknya.** | **SOSOK YANG KAMU LIHAT SEPERTI APA?** (pemantik komentar, akhir video) | k07 | S15 → loop ke S01 |

### Catatan per baris
- **Baris 1 (hook + POV):** kalimat pertama POV orang kedua (di VO: "maneh"), pola puncak like 0:01–0:02 di ketindihan & kesurupan. Frame pertama sudah berisi kejadian: mata terbuka + sosok buram di pojok. Bukan establishing shot.
- **Baris 4 (re-hook pertanyaan):** pertanyaan penonton video ketindihan, dinyatakan ulang supaya penonton baru langsung paham konteksnya. "Nggak semua orang mengalami" = penyeimbang meta-analisis (k05). **Tanpa angka persen.**
- **Baris 5:** fakta mengejutkan dari Sharpless & Klikova 2019 (k06). Angka 57,84% / 21,62% sengaja tidak dibacakan.
- **Baris 6 = momen "ini gue banget / kirim ke teman".** Banyak orang kenal rasa "yakin ada yang ngeliatin padahal belum lihat apa-apa". Disusul inti sains (rasa hadir datang duluan, k07).
- **Baris 7 (re-hook lintas budaya):** Karabasan & Pandafeche terverifikasi dari abstrak Jalal dkk. Pandafeche sebenarnya spesifik wilayah Abruzzo; teks layar cukup "(Italia)". "Eureup-eureup" adalah istilah Sunda untuk ketindihan, jadi tetap ditulis apa adanya. Jangan ejek kepercayaan mana pun.
- **Baris 8 = kalimat Arab random (jokes dihijiin).** Arti: "Kucingnya tidur di bawah kasur." Tidak nyambung dengan isi (disengaja), tapi pas dengan set kamar. Jarak ke beat INNAMAA SYUDUDUU!! ±20 dtk. Teks Arab + cara baca ditampilkan di CapCut.
  - Teks Arab: **اَلْقِطَّةُ نَائِمَةٌ تَحْتَ السَّرِيْرِ**
  - Cara baca: **Al-qiththatu naa-imatun tahtas-sariir** (al-QITH-tha-tu / NAA-i-ma-tun / TAH-tas / sa-RIIR)
- **Baris 11–13 (mekanisme):** semua yang berstatus hipotesis dibuka dengan **"para peneliti menduga"** (k08, k09). Amigdala sengaja **tidak disebut** (tidak ada di abstrak yang dibaca).
- **Baris 12 = klimaks, tepat 1× "INNAMAA SYUDUDUU!!"** Momen: sosok di pojok ternyata tersusun dari partikel yang mengalir keluar dari kepala si anak. Konteks visual jelas walau penonton tidak paham memenya.
- **Baris 14:** penutup menenangkan + kalimat keamanan (bukan CTA).
- **Baris 15 (ending tuntas + loop):** membayar pertanyaan utama ("kenapa ada sosok?" → "kamu yang membuatnya"). Frame terakhir disamakan komposisinya dengan S01 sehingga loop mulus ke kalimat pertama. Pertanyaan pemantik komentar di layar, **tanpa** "follow ya" dan **tanpa** janji Part 2.

## Ritme re-hook (target ≤ 8–10 dtk)
0 hook sosok · 6,5 dada ditekan · 11 pertanyaan · 16 "paling aneh: bukan manusia" · 23 "ngaku aja" · 29 Karabasan/Pandafeche · 37 kalimat Arab + masuk otak · 46 setengah mimpi · 52 alarm bahaya · 58 klimaks INNAMAA SYUDUDUU!! · 64 dada berat · 71 kabar baik · 79 twist + loop. Jarak terpanjang ±8 dtk.

## Checklist `anim-repo-director`
- [x] Detik 0–2: kejadian (mata terbuka + sosok di pojok) + teks hook, tanpa establishing shot
- [x] Kalimat pertama POV orang kedua
- [x] Durasi bebas (±85 dtk), cerita tuntas, **tanpa Part 2 / label seri**
- [x] Re-hook tiap ≤ 8–10 dtk
- [x] Tepat 1× **INNAMAA SYUDUDUU!!** di klimaks (baris 12)
- [x] 1 kalimat Arab random berharakat + cara baca, berjarak ±20 dtk dari beat (baris 8)
- [x] Minimal 1 momen share "ini gue banget" (baris 6; pendukung: baris 7)
- [x] Ending membayar rasa penasaran + loop ke awal + pertanyaan pemantik komentar
- [x] Semua fakta dari klaim berstatus verified/qualified; hipotesis diberi "para peneliti menduga"; **tanpa angka persentase**
- [x] Visual seram lewat suasana, tanpa gore/jumpscare
- [x] VO direkam (bahasa Sunda)
- [ ] Transkrip Whisper + `LISTEN_CHECK.md`, lalu subtitle verbatim dari VO Sunda dan kunci timing shot

## Draf caption (TikTok)
Wajib deskriptif (aturan data 2 Des): sebut topik + istilah lokal + "menurut sains".

**Opsi A (disarankan):**
> kenapa waktu eureup-eureup a.k.a ketindihan suka ada sosok di pojok kamar? ini jawabannya menurut sains 👀 #ketindihan #eureupeureup #sleepparalysis #horor #menurutsains #gufron

**Opsi B:**
> kenapa pas ketindihan suka lihat sosok di pojok kamar? penjelasannya menurut sains #ketindihan #eureupeureup #sleepparalysis #horor #menurutsains

> Hindari kata "part"/"lanjutan" di caption supaya tidak terbaca sebagai seri/Part 2.

**Teks balasan komentar (sticker reply):** pilih komentar penonton yang bertanya soal sosok/suara saat ketindihan di video ketindihan.

## Glosarium tim (tidak dibacakan)
- "Rasa ada yang hadir" = *sensed / felt presence* (Cheyne: faktor Intruder).
- "Dada berat" = faktor Incubus (Cheyne 1999), dugaan terkait hiperpolarisasi saraf motorik saat atonia REM.
- "Bagian otak yang menjaga dari bahaya" = *threat-activated vigilance system* (Cheyne & Girard 2007, hipotesis). Di visual hanya skema "alarm", bukan lokasi anatomi pasti.
- Karabasan (Turki), Pandafeche (Abruzzo, Italia) = interpretasi budaya atas ketindihan (Jalal dkk.).
