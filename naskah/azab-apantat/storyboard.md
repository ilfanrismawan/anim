# Storyboard v1: Azab Tukang Apantat

Status: **blocking plan, 16 shot, ±119 dtk @ 60 fps (±7.140 frame).** Timing ikut perkiraan di `script_vo.md`; kunci ulang ke segmen Whisper setelah VO direkam. Subtitle kata per kata dibuat di CapCut (Indonesia penuh), tanpa teks hook. Clay/Stylized.

## Set & aset (reuse dulu)
| Kebutuhan | Kandidat | Catatan |
|---|---|---|
| Kelas | `video/kesurupan-massal-sekolah/assets/SET_classroom_smp.blend` + `PROP_classroom_props.blend` | Cek skala & lampu neon; tambah saklar lampu yang bisa berkedip |
| Maneh, Jule, Asep Stum, Abel Gehu | `video/foto-bertiga/assets/characters_library.blend`, `video/begadang-subuh/assets/characters_begadang.blend` | Pakai seragam sekolah. Cek model Jule (perempuan) |
| Pak Guru | `video/kesurupan-massal-sekolah/assets/CHR_teacher.blend` | Konversi ke shader clay bila belum |
| Mang Ujang | **Baru**: penjaga sekolah, kemeja satpam polos tanpa logo, sapu ijuk, kunci gantung | Render lineup QA dulu |
| HP + UI grup WA | `video/kesurupan-massal-sekolah/assets/PROP_phone_generic.blend` | UI generik, tanpa logo WhatsApp asli, nama kontak fiktif |
| Tombol darurat "APA?" | **Baru**: tombol merah besar bergaya clay | Dipakai di S13–S14 |

## Shot
| Shot | Waktu (dtk) | Frame | Baris | Visual | Kamera |
|---|---:|---:|---|---|---|
| S01 | 0,0–6,5 | 0–390 | 1–2 | Frame 1: Jule mencondongkan badan, berbisik panik, mata melirik ke bawah Maneh. Maneh: "apa?". Jule langsung menarik diri | Medium close dua tokoh, push-in pelan ke wajah Jule |
| S02 | 6,5–10,0 | 390–600 | 3 | Jule memalingkan badan, melipat tangan | Over-shoulder Maneh |
| S03 | 10,0–16,4 | 600–984 | 4 | Kilas cepat 3 korban (Asep Stum, Abel Gehu, Pak Guru), tiap ±2 dtk, wajah lelah saat Maneh bilang "apantat" | Whip-pan antar korban, tone sedikit pudar |
| S04 | 16,4–20,5 | 984–1230 | 5 | Maneh berdiri dari kursi, tekad | Low angle, dolly-in |
| S05 | 20,5–31,2 | 1230–1872 | 6–7 | Maneh menjelaskan heboh dengan tangan (gestur presentasi, ada spidol), Asep Stum datar, lalu "apantat" | Medium, cut-in ke wajah Asep Stum di "apantat" |
| S06 | 31,2–40,2 | 1872–2412 | 8–9 | HP di tangan Maneh: grup "XI IPA 3 (fiktif)", balon "apa?" berjejer, lalu banjir "apantat"; HP bergetar | Insert HP, lalu pull-back ke kelas: semua murid menunduk ke HP |
| S07 | 40,2–45,8 | 2412–2748 | 10 | Abel Gehu kepala di meja, mengangkat kepala, menggumam Arab, jatuh lagi | Side profile, statis (beri ruang komedi) |
| S08 | 45,8–55,6 | 2748–3336 | 11–12 | Pak Guru di meja guru: "apa?", lalu bicara datar, mengambil buku, keluar. Pintu menutup, lampu berkedip | Medium wide, kamera tetap di Maneh saat Pak Guru lewat |
| S09 | 55,6–61,0 | 3336–3660 | 13 | Kelas gelap, cahaya biru dari jendela. Bayangan tangan menyentuh bahu Maneh dari belakang. Tanpa jumpscare | Close-up bahu, sangat lambat |
| S10 | 61,0–65,1 | 3660–3906 | 14–15 | Wajah Maneh kaku, lalu INNAMAA (alis naik, mata membesar) | Push-in lambat ke wajah, tahan saat INNAMAA |
| S11 | 65,1–70,5 | 3906–4230 | 16 | Lampu senter: Mang Ujang dengan sapu. Maneh menjelaskan; Mang Ujang: "apantat" | Reverse shot, two-shot |
| S12 | 70,5–84,8 | 4230–5088 | 17–18 | Lampu menyala lagi. Montase "tukang apantat" di tongkrongan (warung, kantin, mabar), lalu Maneh termenung | Lateral truck melewati 3 vinyet, lalu kembali ke kelas |
| S13 | 84,8–96,6 | 5088–5796 | 19–20 | Tombol merah "APA?" muncul di antara dua tokoh. Maneh menekannya di dekat kepala Asep Stum, mulut Asep Stum otomatis bergerak mengulang | Medium, tombol di tengah frame vertikal |
| S14 | 96,6–106,6 | 5796–6396 | 21–22 | Gelembung "hah?" dari banyak tokoh clay berbeda; lalu tombol retak saat Maneh mendekatinya | Pull-back lalu close-up retakan |
| S15 | 106,6–116,8 | 6396–7008 | 23–25 | Maneh menghadap Jule, menunduk minta maaf. Jule berbisik; mata Maneh turun ke bawah, "Apa?!" Jule senyum tipis: "…apantat" | Two-shot, cut ke wajah Jule di akhir |
| S16 | 116,8–119,0 | 7008–7140 | 26 | Maneh menutup resleting sambil bergumam penutup; komposisi sama dengan S01 (loop) | Sama dengan S01 |

## Re-hook (tiap ≤10 dtk)
S01 bisikan → S03 kilas korban → S05 perbandingan lucu → S06 banjir notif → S07 Arab → S08 lampu berkedip → S09 sentuhan → S10 INNAMAA → S11 apantat dari Mang Ujang → S12 montase → S13 tombol → S14 tombol retak → S15 isi bisikan.

## Audio (ikut `tools/post/horor.py`, lihat memori selera audio)
BGM horor gelap (bukan komedi). SFX rekaman asli, satu per benda yang disebut: bisikan, getar HP + notif berulang, pintu kelas, dengung neon berkedip, tepukan di bahu, jangkrik/hening, klik tombol, retakan plastik. INNAMAA kering tanpa musik.

## Gate
1. Pemilik channel cek rasa Sunda + rekam VO.
2. Whisper → kunci frame range per shot.
3. Lineup karakter (termasuk Mang Ujang baru) → `qa/character_lineup.png`.
4. Blocking → contact sheet QA → render (Vast.ai untuk full, revisi lokal).
