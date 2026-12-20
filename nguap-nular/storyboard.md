# Storyboard v1: nguap-nular (9:16, 60 fps, Eevee, Clay/Stylized)

- Status: **estimasi dari naskah v1** (±108 dtk, ±6.500 frame). Setelah VO direkam, kunci ulang timing ke Whisper (`postproduction/shot_timing.json`) seperti video sebelumnya.
- **Tanpa teks hook.** Papan tulis berisi soal matematika biasa, tidak menuliskan aturan "yang nguap maju". Subtitle Indonesia per kata.
- Tanpa gore dan jumpscare. "Mulut gede" di S10 hanya siluet dan bayangan yang membesar pelan, lalu langsung terang di S11.
- Frame 1 lolos tes 1 detik: satu arah baca (gelombang nguap dari belakang ke depan), cukup terang (siang, lampu kelas), tidak ada objek besar menutupi bagian depan frame.

## Aset

| Aset | Sumber | Catatan |
|---|---|---|
| Set kelas | `Assets/kesurupan-massal-sekolah/assets/SET_classroom_smp.blend` + `PROP_classroom_props.blend` | Ganti suasana ke **siang jam terakhir**: cahaya jendela oranye miring, debu kapur melayang. Tambah papan tulis soal "No. 5" |
| Maneh | `Assets/characters/CHR_Seri.blend` → `CHR_maneh` | Toggle seragam sekolah, headset. Butuh shape key/pose **nguap** (mulut lebar) dan **nahan** (pipi kembung, hidung kembang kempis, mata berair) |
| Jule | `CHR_jule_kerudung` (prefix `JULEK`) | Versi kerudung untuk sekolah (usulan di character bible). Pegang HP |
| Asep Stum | `CHR_asep` | Seragam. Pose nguap ekstrem (mulut selebar galon) |
| Abel Gehu | `CHR_Abel` (v3) | Tidur di bangku pojok sejak S01, gehu hidup di meja |
| Bu Imas (baru) | Turunan `Assets/kesurupan-massal-sekolah/assets/CHR_teacher.blend` | Kacamata bulat besar, seragam batik/khaki, spidol. Tambahkan ke `CHR_Seri.blend` (grup SERI_Pendukung) + `docs/karakter/README.md` kalau disetujui |
| Murid figuran | `Assets/kesurupan-massal-sekolah/assets/CHR_students.blend` | 6–8 murid untuk gelombang nguap. Rig nguap sederhana (rahang + kepala mendongak) |
| Galon | Baru, prop sederhana | Galon air bening generik tanpa merek |
| UI grup kelas | Baru, 2D/plane | Gelembung chat "hoaaaa…aam" dengan 47 huruf A. Nama grup generik ("XI IPA 2"), tanpa logo aplikasi |
| Ayam jago berkacamata | Baru, kecil | Gelembung mimpi Abel di S13 |
| FX "tombol nyontek" | Baru | Interior kepala stylized: meja kecil dengan "maneh mini" menyalin buku PR, lampu "NGUAP" menyala. Bisa pakai ulang `ASSET_xray_head.blend` sebagai cangkang kepala |

## Shot

| Shot | Waktu (dtk) | Frame | VO (baris) | Visual & kamera |
|---|---|---|---|---|
| S01 | 0,0–3,7 | 1–222 | 1 | Low-angle dari bangku depan ke belakang. **Frame 1:** gelombang nguap sudah jalan, tiga murid di barisan belakang nguap berurutan, makin dekat ke kamera. Maneh di depan frame (bahu ke atas), mata melotot, menoleh ke belakang. Abel Gehu terlihat tidur di pojok. Dolly-in pelan ke Maneh |
| S02 | 3,7–7,8 | 223–468 | 2 | Medium Bu Imas di depan papan, menunjuk kelas dengan spidol, kacamata memantulkan cahaya. Papan: soal matematika, "No. 5" dilingkari |
| S03 | 7,8–12,0 | 469–720 | 3 | Close-up Asep Stum nguap. Mulut membuka terus sampai **galon bening** (insert kecil di sebelahnya) terlihat pas masuk. Tahan 0,5 dtk ★ |
| S04 | 12,0–16,9 | 721–1014 | 4 | Top-down kelas: murid nguap berurutan dari bangku Asep, kepala mendongak satu per satu seperti gelombang suporter (stagger 8 frame). Jejak cahaya oranye tipis mengalir antar bangku (suasana, bukan makhluk) ★ |
| S05 | 16,9–21,6 | 1015–1296 | 5 | Two-shot Jule kerudung berbisik ke Maneh, tangan menutup mulut. Di latar belakang Bu Imas mulai **berjalan keliling bangku** (setup S10). Lampu kelas berkedip sekali |
| S06 | 21,6–24,0 | 1297–1440 | 6 | Snap zoom ke Maneh: dua tangan membekap mulut, menggeleng cepat |
| S07 | 24,0–28,6 | 1441–1716 | 7 | Maneh merem rapat (close-up). Di belakangnya, Asep nguap; FX gelombang suara "haaaah" melingkar ke telinga Maneh, insert ban sepeda kempes ★ |
| S08A | 28,6–32,0 | 1717–1920 | 8a | Maneh memakai headset, kepala mengangguk. HP di laci bergetar |
| S08B | 32,0–39,1 | 1921–2346 | 8b, 9 | POV layar HP: grup "XI IPA 2", gelembung Jule "hoaaaa…aam" memanjang ke luar layar (47 huruf A) ★ → potong ke close-up rahang Maneh yang mulai tertarik, ditahan |
| S09 | 39,1–49,0 | 2347–2940 | 10, 11 | ECU muka Maneh menahan: pipi kembung, cuping hidung kembang kempis (insert knalpot motor batuk asap, stylized) ★ → mata berkaca-kaca, satu tetes air mata, cahaya biru layar seperti nonton drakor ★ |
| S10 | 49,0–55,4 | 2941–3324 | 12, 13 | Jule di sebelah nguap (tutup mulut). Kelas sunyi, semua murid sudah nguap/lemas, tinggal Maneh tegak. Kamera pelan memutar ke belakang Maneh: bayangan besar di dinding membesar, siluet mulut terbuka pelan. Cahaya meredup. Tanpa jumpscare |
| S11 | 55,4–59,8 | 3325–3588 | 14, 15 | INNAMAA: Maneh menoleh kaget (alis naik). **Langsung terang:** Bu Imas berdiri di belakang Maneh, nguap lebar sambil memegang spidol, kacamata miring ★ |
| S12 | 59,8–65,0 | 3589–3900 | 16, 17 | Maneh nguap lega (tangan menutup mulut), mulut dua kali lebih besar dari Asep, insert dua galon ★ → Bu Imas sadar, menunjuk Maneh, lalu menunjuk papan |
| S13 | 65,0–71,8 | 3901–4308 | 18, 19 | Maneh berjalan lesu ke papan. Lewat pojok: Abel Gehu tidur, nguap sambil mengigau kalimat Arab. Gelembung mimpi: ayam jago berkacamata bulat seperti Bu Imas |
| S14 | 71,8–79,6 | 4309–4776 | 20 | Rewind stylized dari atas kelas: jejak cahaya oranye dari S04 diputar ulang, tapi kali ini terlihat rutenya **melompati** anak-anak lain: Asep → Jule → Maneh. Tiga ikon hati kecil antara mereka. Tahan di Maneh & Jule duduk sebangku ("Bestie heula") ★ |
| S15 | 79,6–83,2 | 4777–4992 | 21 | Kamera masuk ke kepala Maneh (dolly ke telinga, transisi ke interior kepala) |
| S16 | 83,2–95,7 | 4993–5742 | 22–24 | Interior kepala: "maneh mini" berseragam di meja kecil, menyalin buku PR terburu-buru sebelum bel ★. Tiga pintu input di belakangnya: mata (Asep nguap), telinga ("haaah"), HP ("hoaaam") → tiap input membuat dia menyalin dan lampu "NGUAP" menyala. Saat Maneh menahan (callback S09), maneh mini menyalin makin cepat, kertas beterbangan |
| S17 | 95,7–100,6 | 5743–6036 | 25 | Kembali ke kelas, top-down: jejak cahaya paling tebal antara Maneh dan Jule, tipis ke anak yang jauh |
| S18 | 100,6–108,3 | 6037–6498 | 26, 27 | Maneh di depan papan berbalik menghadap kamera (penonton), nguap kecil lagi, menunjuk ke arah kamera. Tahan 1 dtk, lalu loop ke S01 (gelombang nguap) |

Total ±6.498 frame. Tambah tahan 1 dtk setelah VO saat timing dikunci.

## Catatan teknis
- 60 fps (`scene.render.fps = 60`, `fps_base = 1.0`), 1080×1920.
- Latar kelas wajib berdimensi: wainscoting, list lantai, jendela berkusen, papan berbingkai, rim light pemisah antar barisan bangku.
- Nguap stylized: rahang turun, kepala mendongak, mata menyipit, tanpa memperlihatkan bagian dalam mulut secara detail (cukup gradasi gelap).
- Render: full render di Vast.ai, revisi shot di PC lokal (lihat `tools/vast_render/README_VAST.md`).
- Serahkan MP4 per shot + subtitle; perakitan di CapCut.
