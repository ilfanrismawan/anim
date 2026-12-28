# Naskah VO (v2, bahasa Indonesia): "Jangan Bercermin Malam-Malam!"

- Status: **VO sudah direkam** (`vo_ngaca.mp3`, `vo_ngaca_part2.mp3`). Naskah ini ditulis dalam **bahasa Indonesia sebagai acuan isi**; rekaman VO-nya tetap berbahasa Sunda (gaya "bahasa dihijiin"). Kalimat Arab dan beat "INNAMAA SYUDUDUU!!" tidak diterjemahkan.
- **Subtitle tetap verbatim mengikuti ucapan VO Sunda** (hasil Whisper / `LISTEN_CHECK.md`), bukan teks Indonesia di bawah.
- Durasi perkiraan: ±68–72 dtk (durasi bebas, cerita tuntas, **tanpa Part 2**). Timing final dikunci dari Whisper, frame = detik × 60.
- Klaim: `research/claims.json` (validasi 0 error). np-c04 adalah **hipotesis**, jadi selalu dinarasikan sebagai dugaan.

| # | Perkiraan waktu | Kalimat VO (isi, bahasa Indonesia) | Teks layar | Klaim | Fungsi |
|---|---|---|---|---|---|
| 1 | 0,0–2,0 | Kamu pasti pernah dimarahi: "Jangan bercermin malam-malam!" | **JANGAN BERCERMIN MALAM-MALAM!** | np-c06 | Hook: frame 1 sudah close-up cermin, pantulan mata bergeser pelan |
| 2 | 2,0–7,0 | Katanya nanti jiwamu tersangkut di dalam cermin… atau ada yang menyerupai wajahmu. | – | np-c06 | Pamali, tanpa mengejek |
| 3 | 7,0–14,0 | Nah, tahun 2010 ada ilmuwan yang menguji ini. Lima puluh orang disuruh bercermin sepuluh menit, di kamar gelap, lampunya cuma dua puluh lima watt. | 2010 · 50 orang · 10 menit · 25 W | np-c01 | Re-hook 1: "ternyata pernah diuji" |
| 4 | 14,0–19,0 | Hasilnya? Kurang dari semenit, kebanyakan mulai melihat wajah yang LAIN. | **< 1 MENIT** | np-c01 | Re-hook 2: pantulan mulai berubah |
| 5 | 19,0–27,0 | Ada yang wajahnya berubah besar sekali, ada yang melihat wajah orang tuanya, nenek-nenek, anak kecil, kucing, babi, singa… | – | np-c02 | Rentetan cut 1 dtk per wajah |
| 6 | 27,0–30,0 | …sampai makhluk seperti monster. **INNAMAA SYUDUDUU!!** | INNAMAA SYUDUDUU!! | np-c02 | **Klimaks, satu-satunya beat reaksi.** Sosok monster stylized, tanpa jumpscare (muncul pelan, cahaya lilin) |
| 7 | 30,0–36,0 | Kelima puluh orang itu merasa wajahnya sendiri jadi seperti orang lain. Ada yang sampai takut sekali. | – | np-c03 | Re-hook 3: emosi |
| 8 | 36,0–44,0 | Kok bisa begitu? Kata para ahli, kemungkinan saraf matamu capek kalau menatap terlalu lama. Detail wajah pelan-pelan memudar… | – | np-c04 (hipotesis) | Re-hook 4: kamera masuk ke mata |
| 9 | 44,0–50,0 | …lalu otakmu mengisinya sendiri, pakai apa yang ada di ingatan dan ketakutanmu. | – | np-c04 (hipotesis) | Fitur wajah melayang lalu disusun ulang salah |
| 10 | 50,0–53,0 | *(kalimat Arab random)* **أَيْنَ الْمِفْتَاحُ يَا أَخِي؟** | أَيْنَ الْمِفْتَاحُ يَا أَخِي؟ · "Aina al-miftaahu yaa akhii?" | – | Jokes dihijiin, ±20 dtk setelah beat INNAMAA. Visual: kunci motor tergeletak di depan cermin, kamera diam sebentar |
| 11 | 53,0–60,0 | Dan ini bukan kekuatan cermin. Dua orang yang saling menatap mata di kamar gelap juga bisa mengalaminya. | – | np-c05 | Re-hook 5: twist "bukan cerminnya" |
| 12 | 60,0–64,0 | Coba tag temanmu yang berani saling tatap semenit sama kamu. | **TAG TEMANMU 👀** | np-c05 | **Momen pemicu share** |
| 13 | 64,0–68,0 | Jadi kalau wajahmu berubah waktu bercermin malam-malam, itu bukan hantu. Itu otakmu yang sedang mengisi bagian yang hilang. | – | np-c04 | Payoff: lampu dinyalakan, wajah normal |
| 14 | 68,0–71,0 | Tapi ibumu ada benarnya juga… sudah malam, cepat tidur! | Berani coba semenit? Tulis di komentar kamu lihat apa. | – | Ending hangat + loop ke kalimat 1, pemantik komentar |

## Arti kalimat Arab random (tidak diterjemahkan di VO)
"Kuncinya di mana, saudaraku?" Sengaja tidak nyambung, sesuai jokes "bahasa dihijiin". Cara baca: **ai-nal-mif-taa-hu yaa a-khii?** Sengaja berbeda dari kalimat Arab di `video/ketindihan-sosok/` (kucing di bawah kasur) agar tidak berulang antar video.

## Cek aturan channel (anim-repo-director)
- [x] Detik 0–2 langsung kejadian (close-up cermin + pantulan bergerak) + teks hook
- [x] Kalimat pertama POV orang kedua, relatable (semua pernah dilarang)
- [x] Re-hook ±7 dtk sekali (baris 3, 4, 5, 7, 8, 11, 12)
- [x] Tepat 1× "INNAMAA SYUDUDUU!!" di klimaks (baris 6)
- [x] 1 kalimat Arab random berharakat + cara baca, berjarak ±20 dtk dari beat (baris 10)
- [x] Momen pemicu share: tantangan saling tatap + tag teman (baris 12) dan pemantik komentar (baris 14)
- [x] Ending tuntas, membayar pamali tanpa mengejek, loop ke awal, **tanpa Part 2**
- [x] Mekanisme dinarasikan sebagai dugaan ("kata para ahli, kemungkinan")
- [x] Tanpa angka persentase yang tidak ada di sumber
- [x] VO direkam (bahasa Sunda)
- [ ] Transkrip Whisper + `LISTEN_CHECK.md`, lalu subtitle verbatim dari VO Sunda dan kunci timing shot

## Catatan keselamatan
Tantangan menatap cermin/teman 1 menit tidak berbahaya, tapi tetap tegaskan di visual/teks bahwa ini **ilusi yang dialami hampir semua orang** dan boleh berhenti kapan saja. Jangan memakai visual yang membuat penonton panik (no jumpscare, no gore).

## Draf caption
**jangan bercermin malam-malam?? kenapa wajah bisa berubah waktu bercermin di kamar gelap, menurut sains #ngacapeuting #pamali #horor #sains #gufron**
(Deskriptif, menyebut topik + "menurut sains", sesuai aturan caption di `docs/learnings/2026-12-channel-analytics-oct-nov.md`. Hashtag Sunda `#ngacapeuting` dipertahankan untuk pencarian lokal.)

## Draf storyboard singkat (60 fps, pakai ulang aset ketindihan)
| Shot | Baris | Visual | Aset |
|---|---|---|---|
| S01 | 1 | Close-up cermin di meja kamar malam, pantulan mata `CHR_kid` sedikit telat bergerak | `SET_bedroom` + cermin baru |
| S02 | 2 | Over-shoulder anak menatap cermin, cahaya bulan biru | `SET_bedroom`, `CHR_kid` |
| S03 | 3 | Infografik 3D: angka 2010, 50 kursi, jam 10 menit, bohlam 25 W | props baru sederhana |
| S04 | 4 | Push-in ke pantulan, wajah mulai bergeser (shape key) | `CHR_kid` + shape key |
| S05–S09 | 5 | Rentetan pantulan berganti: wajah membesar, ortu, nenek, anak, kucing, babi, singa (siluet clay stylized) | variasi kepala clay |
| S10 | 6 | Sosok "monster" stylized muncul pelan di cermin, ekspresi kaget + alis miring | kepala monster clay |
| S11 | 7 | 50 figur kecil di grid, satu per satu menoleh bingung | instancing `CHR_kid` |
| S12–S13 | 8 | Kamera masuk ke mata → retina → saraf meredup | `ASSET_brain_stylized` + FX baru |
| S14 | 9 | Fitur wajah (mata, hidung, mulut) melayang lalu disusun ulang salah | parts kepala clay |
| S15 | 10 | Kunci motor tergeletak di depan cermin, kamera diam, teks Arab | prop kunci sederhana |
| S16 | 11 | Dua anak saling tatap di kamar redup | `CHR_kid` ×2 |
| S17 | 12 | Teks tag teman, split-screen dua wajah | – |
| S18 | 13–14 | Lampu kamar dinyalakan, pantulan normal, anak naik kasur; loop ke S01 | `SET_bedroom` |
