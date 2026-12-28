# Animasi subjek (19 Nov 2026)

File baru `scenes/shots_anim/SHOT_XX.blend` dibuat oleh `scripts/animate_shots.py`. Scene fase 7 di `scenes/shots/` tidak diubah (hash di manifest cocok). Semua gerak berupa keyframe: deterministik, tanpa simulasi. Timeline tetap 30 fps; render final 60 fps memakai `render_config.json`.

## Per set
- **Kabin (01, 05, 10, 15, 16):** astronot dan pena, buku, serta air hanyut dan berputar pelan relatif terhadap kabin (sisa kecepatan saat sama-sama jatuh bebas). Lengan, kepala, dan kaki bergoyang kecil; gumpalan air bergoyang (`wobble`).
- **Lift (06, 07, 08):**
  - SHOT_06: anak berdiri memegang bola. Pada kata "jatuh" (frame 64, dari waktu VO) lift jatuh bebas. Kamera ikut kabin, dinding lorong mengalir ke atas sejauh 0,5·g·t², tubuh anak rileks melayang, dan bola tetap di samping tangan lalu menjauh pelan.
  - SHOT_07: jatuh berlanjut, bola melayang dan berputar di samping tangan. Kamera dibidik ulang supaya bola dan anak sama-sama di frame.
  - SHOT_08: momen dibekukan ("hanya perumpamaan"), hanya kamera yang mundur.
  - Lorong yang mengalir adalah geometri lokal shot: dinding terbuka dengan balok tiap 3,5 m. Lorong yang di-link punya lempeng dasar dan atap yang akan menembus kabin, jadi lorong itu disembunyikan khusus di SHOT_06/07.
- **Dekat orbit (02, 03, 13, 17):** Bumi berputar di bawah stasiun dengan laju orbit nyata (0,16–0,29° per shot). Geraknya halus dan jujur.
- **SHOT_11:** percepatan waktu ×60 (disetujui), dari fase 7.
- **Skala orbit (04, 09, 12, 14, 18):** penanda stasiun bergerak 13–19° di cincin orbit dengan **percepatan waktu ×60**, faktor yang sama dengan SHOT_11. Di 04, 09, dan 18 kamera ikut stasiun; di 12 dan 14 kamera diam dan stasiun melintas. Pada kecepatan nyata stasiun hanya bergeser ±0,07°, tidak terlihat.

## QA
- Motion test 18 shot (`renders/motion_tests_anim/`): 0 frame gelap, 0 frame duplikat; strip `renders/anim_strip_{A,B,C}.png` dan `renders/anim_strip_elev.png`.
- Preset 60 fps diuji pada SHOT_06/14/16: posisi kamera, lorong, dan bola di frame 60 fps ke-2k = frame 30 fps ke-k (selisih 0,0).
- Validator manifest (cek hash), shot diversity, dan virtual cinematography: 0 error.

## Catatan
- Percepatan ×60 pada shot skala orbit adalah perluasan dari persetujuan untuk SHOT_11. Konstanta `TIME_LAPSE_ORBIT` di `animate_shots.py` bisa diubah ke 1 bila ingin kecepatan nyata.
- Kabel lift tetap terlihat menempel di kabin saat jatuh (bagian dari koleksi lift yang di-link); di layar tidak mengganggu, tetapi bisa dicek saat render final.
- Penanda stasiun di shot orbit lebar tetap kecil di layar ponsel.
