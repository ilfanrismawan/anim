# Storyboard: Kenapa kesurupan bisa NULAR satu kelas? (9:16, 30 fps, 69.97 dtk, 19 shot)

Status gate: **Fase 0 riset lolos** (`research/claims.json`, 10 klaim, full text dibuka 28 Nov 2026). **Fase 1 Story TERKUNCI ke `voice over.mp3`** (69,96 dtk; Whisper tanpa prompt + naskah verbatim; INNAMMAA dikoreksi manual dari energi audio). Menunggu listen-check (`postproduction/vo_alignment/LISTEN_CHECK.md`), lalu Fase 2 aset.

Dibuat oleh `scripts/build_shot_plan.py` (edit di sana, lalu jalankan ulang).

Re-hook (detik VO asli): tangan & pensil jatuh S01 (0), domino S03 (5), beat beku S04 (10), skala sekolah S05 (12), pertanyaan + ad-lib S06 (19), cahaya takut S08 (27), bangku menyala S09 (32), x-ray kepala S11 (37), penolong ikut kebawa S14 (47), POV pusing S15 (49), ponsel merekam S18 (61). Ending loop: S19 meniru komposisi S01 versi tenang.

Urutan script: `align_vo.py` → `build_shot_plan.py` → `apply_vo_timing.py` (SRT).

| Shot | Bagian | Dtk | VO | Ukuran / Sudut / Gerak | Info baru | Teknik | Klaim |
|---|---|---|---|---|---|---|---|
| S01 | 1 Hook | 1.667 | Maneh, pernah nggak ngalamin? | extreme close-up / low-angle desk level / quick dolly pull | Frame 1 langsung kejadian: tangan mencengkeram tepi meja, pensil menggelinding jatuh; kamera mundur memperlihatkan siswi tersentak tegak di bangkunya | none | - |
| S02 | 1 Hook | 3.267 | Lagi belajar, tiba-tiba ada yang ngejerit di kelas. | wide / high-angle rear corner / locked | Dari pojok belakang kelas: semua kepala menoleh serentak ke satu bangku; papan tulis & guru di depan | none | - |
| S03 | 1 Hook | 5.267 | Terus, hiji, dua, tilu… sakelas ikut nangis sama ngejerit. | medium / eye-level side profile row / lateral truck | Efek domino: siswa 1, 2, 3 di satu baris bereaksi berurutan (menutup wajah, menangis), ritme mengikuti hitungan | none | k04 |
| S04 | 1 Hook | 2.233 | INNAMMAA SYUDUDUU!! | medium wide / eye-level three-quarter / orbit | Beat reaksi: waktu membeku, kertas & pensil melayang, gorden tertahan di udara, siswa beku di tengah reaksi | bullet_time_orbit | - |
| S05 | 2 Fakta | 6.5 | Kesurupan massal kayak gini sering kejadian di sekolah. Di berita, paling sering pas lagi belajar di kelas. | wide / top-down aerial / crane up | Kamera naik menembus atap kelas (cutaway) ke maket sekolah utuh: banyak ruang kelas, lapangan upacara, tiang bendera | multiscale_pullback | k01, k02 |
| S06 | 3 Pertanyaan | 4.967 | Kenapah bisa nular sakelas, secepet itu? Min aina li an a'rif? | close-up / front-on symmetry / locked | Satu siswa yang belum terdampak menatap kamera, bingung dan cemas: pertanyaan inti video | none | - |
| S07 | 4 Hormat | 3.167 | Soal goib, itu urusan kepercayaan masing-masing. | medium wide / eye-level / slow dolly push | Kelas melambat dan warna meredup; sinar matahari lewat jendela nako, debu melayang, siswa diam. Nada hormat, tanpa simbol agama | none | - |
| S08 | 4 Hormat | 4.567 | Tapi ilmuwan nemu satu hal: rasa takut juga bisa nular. | close-up / high-angle three-quarter / crane down | Satu cahaya kecil kuning-jingga (metafora 'rasa takut') menyala di dada siswi pertama, lalu berdenyut keluar | none | k05 |
| S09 | 5 Mekanisme | 2.433 | Biasanya mulai dari satu murid dulu. | wide / top-down orthographic / locked | Denah kelas dari atas: semua bangku abu-abu, satu bangku menyala jingga (siswa pencetus) | none | k03 |
| S10 | 5 Mekanisme | 2.767 | Temen-temennya ngeliat, sama ngedenger jeritannya. | medium / eye-level following signal / signal follow | Kamera menumpang benang cahaya dari wajah siswi ke mata teman, bersamaan riak suara melingkar masuk ke telinga | signal_follow | k04 |
| S11 | 5 Mekanisme | 4.567 | Otak urang téh otomatis niru ekspresi orang di sekitar, tanpa sadar. | close-up / eye-level three-quarter / xray orbit | X-ray kepala teman: otak menyala dengan warna yang sama; wajahnya pelan-pelan menyamai ekspresi siswi pertama | xray_orbit | k05 |
| S12 | 5 Mekanisme | 3.467 | Jadi rasa takutnya pindah, dari satu orang ke orang lain, | close-up / profile two-shot / locked | Dua wajah profil berhadapan; cahaya takut berpindah dari satu dada ke dada lain lewat garis pandang | none | k04, k05 |
| S13 | 5 Mekanisme | 1.867 | lewat mata sama ceuli. | wide / high-angle diagonal / crane up | Dari atas miring: benang cahaya menjalar bangku ke bangku membentuk jaring di seluruh kelas | none | k04 |
| S14 | 5 Mekanisme | 2.733 | Malah yang lagi nolongin juga kadang ikut kebawa. | medium / over-the-shoulder from helper / slow dolly push | Siswa yang berlutut menenangkan teman: cahaya merambat dari teman ke tangan dan matanya | none | k06 |
| S15 | 5 Mekanisme | 5.2 | Dan rasanya beneran: pusing, sesek, sampai pingsan. Bukan pura-pura. | medium / POV low / handheld sway | POV siswa: pandangan bergoyang pelan, fokus kabur, lampu langit-langit miring, lalu duduk pelan di lantai dan ditopang teman | none | k07 |
| S16 | 6 Solusi | 3.5 | Kata dokter, yang paling ngebantu: pisahin dulu, | wide / eye-level doorway / lateral truck | Guru membimbing siswa yang bergejala keluar kelas; benang cahaya menipis dan putus saat jarak bertambah | none | k08 |
| S17 | 6 Solusi | 2.7 | bawa ke tempat yang tenang, terus tenangin. | medium / eye-level two-shot / locked | Ruang UKS terang: guru memberi air, tangan di bahu; cahaya jingga di dada memudar jadi biru tenang | none | k08 |
| S18 | 7 Penutup | 4.7 | Jadi, kalau ada temen maneh kesurupan, jangan direkam, jangan ditonton. | close-up / low-angle over phone / rack focus | Tangan siswa menurunkan ponsel yang sedang merekam (UI kamera diegetik); fokus pindah ke kelas yang mulai tenang | none | k09 |
| S19 | 7 Penutup | 4.4 | Tenangin, terus panggil guru. Mun bisa mah, béré duit saratus. | extreme close-up / low-angle desk level / slow dolly push | Loop ke S01: kelas terang & tenang, guru datang, teman menepuk tangan siswi pencetus; kamera mendorong masuk ke ECU tangan santai di tepi meja (= frame 1 S01) | none | k08 |

## Aset (status 28 Nov 2026; detail di `asset_manifest.json`, preview di `previews/assets/`)

| Aset | Status |
|---|---|
| SET_classroom_smp | **SELESAI (Fase 2)**: kelas 7,5x9 m, 40 kursi + anchor `SEAT_r*_c*_*`, atap bisa disembunyikan (S05), kontrol `CTRL_Class` (daylight, dim, neon_flicker, curtain_wind, fan_speed) |
| SET_school_campus_mini | **SELESAI (Fase 2)**: kampus skala 1:1 dengan kelas utama sebagai instance di origin, jadi crane-up S05 kontinu tanpa trik ganti skala |
| SET_uks_room | **SELESAI (Fase 2)**: ruang UKS terang, anchor ranjang & guru |
| CHR_students | **SELESAI (Fase 2)**: 9 siswa SMP (STU00 = siswi pencetus, jepit kuning; 3 siswi berkerudung), dari `video/ketindihan/assets/CHR_kid.blend` (sumber tidak diubah) |
| CHR_student_index | = `CHR_STU00` di `CHR_students.blend` |
| CHR_teacher | **SELESAI (Fase 2)**: dari `video/ketindihan/assets/CHR_parent.blend`, khaki + kerudung biru tua |
| PROP_classroom_props | **SELESAI (Fase 2)**: bangku, kursi, pensil, buku, tas, kertas, gelas air |
| PROP_phone_generic | **SELESAI (Fase 2)**: ponsel tanpa merek, titik REC diegetik berkedip |
| ASSET_xray_head | **SELESAI (Fase 3)**: otak dari ASSET_neuro + kulit MAT_KidXray, glow jingga->biru + denyut; helper `ks_xray.py` |
| FX_fear_threads | **SELESAI (Fase 4)**: cahaya di dada (instance, level per siswa) + benang mata-ke-mata (progress, calm, flow, snap); helper `ks_fx.py` |
| FX_sound_ripples | **SELESAI (Fase 4)**: 5 cincin riak mulut → telinga (active, speed, calm) |

## Catatan produksi (sensitif)
- Seram hanya lewat suasana: kelas siang yang mendadak sunyi, gorden bergerak, lampu neon berkedip pelan. **Tanpa** mata putih, wajah setan, makhluk, gore, atau jumpscare.
- Siswa yang bergejala digambarkan dengan empati (menangis, menutup wajah, lemas). Tidak lucu, tidak dieksploitasi.
- Tidak ada adegan ruqyah, ustaz, dukun, atau ritual. Video tidak menyangkal kepercayaan (VO baris 6).
- "Cahaya takut" dan benang cahaya adalah **metafora visual** (k05 conceptual), bukan sesuatu yang benar-benar terlihat. Dibuat sebagai objek 3D di scene, bukan overlay 2D.
- Goyangan & blur POV di S14 dibuat dengan kamera fisik + depth of field Eevee, bukan efek editorial.
