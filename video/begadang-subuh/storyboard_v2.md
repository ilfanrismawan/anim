# Storyboard draf v2 — begadang-subuh (9:16, 60 fps, Eevee, Clay/Stylized)

- Status: **draf berdasarkan perkiraan waktu naskah** (±90 dtk ≈ 5400 frame). v1 disimpan di `storyboard_v1.md`. v2: waktu mengikuti naskah v2, semua teks layar/bubble chat dalam bahasa Indonesia (aturan 8), S15 tanpa ajakan (aturan 20). Setelah VO direkam, kunci ulang waktu & frame dari timestamp Whisper (`durasi × 60`).
- Naskah: `script_vo.md` (nomor baris di kolom **VO**).
- Aturan kamera: tiap shot beda sudut/gerak dari shot sebelumnya; tidak ada dua shot berturut-turut dengan framing sama. Re-hook ≤ 10 dtk per shot.

## Aset (pakai ulang dulu)
| Aset | Sumber | Ubahan |
|---|---|---|
| Maneh, Jule | `video/foto-bertiga/assets/characters_library.blend` | Maneh pakai hoodie + headset; tambah kantung mata (shape key) yang makin gelap tiap babak |
| Kamar remaja | `video/ngaca-peuting/assets/SET_bedroom.blend` | Tambah meja + monitor/HP stand, **LED strip ungu**, kipas angin, jam dinding, kursi dengan **jaket tersampir** (aset kunci) |
| Kelas | `video/kesurupan-massal-sekolah/assets/SET_classroom_smp.blend` + `CHR_students.blend` | Papan tulis dengan tulisan kapur sederhana |
| HP | `video/kesurupan-massal-sekolah/assets/PROP_phone_generic.blend` | Layar: UI game fantasi generik (bukan game asli), layar chat |
| Otak | `video/ketindihan/assets/ASSET_neuro.blend` | Untuk babak jawaban: "alarm" (amigdala) berkedip merah, "rem" (prefrontal) kendor |
| Baru | – | Headset clay, simut/selimut, jaket di kursi (siluet ambigu saat gelap, jelas saat terang) |

Palet: kamar malam = biru gelap + glow HP putih kebiruan + LED ungu; sekolah = siang pucat (desaturasi sedikit karena "ngantuk"); babak jawaban = lebih hangat/terang.

## Shot list
| Shot | Perk. waktu | VO | Visual & kamera |
|---|---|---|---|
| S01 | 0–3 | 1 | **Hook.** Close-up wajah Maneh diterangi HP dari bawah, mata merah, jempol nge-tap cepat. Di latar belakang gelap: kursi dengan jaket (ditanam untuk babak 2, jangan disorot). Teks hook besar. Jam dinding 03.00 terlihat. |
| S02 | 3–6 | 2 | Insert layar HP: bubble voice chat Jule berdenyut "Satu lagi, bro." Jempol Maneh tap "GAS". Kamera snap-zoom kecil. |
| S03 | 6–10 | 3 | Time-lapse jendela: biru gelap → abu subuh. Alarm HP bergetar di meja (shake). Maneh menoleh pelan, wajah kosong. |
| S04 | 10–14 | 4 | Montage cepat 3 potong (±1,3 dtk): handuk di kepala → tas disambar → lari keluar pintu. Kamera ikut whip-pan. Kantung mata level 1. |
| S05 | 14–19 | 5 | Kelas siang. POV Maneh ke papan tulis; tulisan kapur **bergeser/bergelombang pelan** (shader wave halus, bukan seram). Teman-teman normal. Teks "PAPAN TULIS GERAK?". |
| S06 | 19–22 | 6 | Medium close Maneh mengucek mata (gerakan clay lebay), lalu POV kembali: papan normal. Maneh mengangkat bahu. |
| S07 | 22–27 | 7 | Top-down Maneh rebahan di kasur sore hari, HP di atas wajah, notif chat Jule muncul. Cut ke lampu kamar mati, LED ungu nyala. Teks "MALAM KEDUA". Kantung mata level 2. |
| S08 | 27–32 | 8 | Over-shoulder Maneh menoleh ke pojok. Kamera **dolly-in lambat** ke kursi: jaket dalam gelap terbaca seperti orang duduk (siluet bahu + "kepala" dari tudung). Ambience dengung rendah. Tanpa wajah, tanpa mata. |
| S09 | 32–35 | 9 | Senter HP menyorot: jelas cuma jaket. Kamera snap kembali ke wajah Maneh, buang napas lega. |
| S10 | 35–40 | 10 | Close-up mata Maneh **merem pelan** (6 frame hitam) → buka: kamar sedikit "salah" (jaket bergeser beberapa cm, sudut kamera miring 3°). Transisi tanpa kaget, cuma terasa janggal. |
| S11 | 40–46 | 11 | Extreme close-up bergantian: jaket di pojok (blur), jarum detik jam, jantung (lub-dub overlay). Lalu Maneh menarik simut sampai hidung, mata melirik kiri-kanan. Kamera handheld halus. |
| S12 | 46–50 | 12 | Kamera low-angle di permukaan kasur. Dari bawah simut terdengar bisikan nama. Gundukan simut **sedikit bergetar** (headset bergetar). Pelan, tanpa jumpscare. |
| S13 | 50–52 | 13 | **INNAMAA SYUDUDUU!!** Maneh loncat dari kasur, simut terlempar ke udara (slow-mo 10 frame lalu normal). Satu-satunya beat reaksi. |
| S14 | 52–57 | 14 | Insert: headset tergeletak di kasur, bubble voice Jule berkedip "WOI! KAMU TIDUR?!". Layar game di HP: tulisan "DEFEAT" generik. Maneh menatap datar. |
| S15 | 57–63 | 15 | Split screen 2 panel: Maneh (kanan) dan Jule di kamarnya (kiri), dua-duanya kantung mata level 3, jempol tetap nge-tap. Jule nyengir sambil mengangkat 1 jari ("satu lagi"). Teks "TIAP CIRCLE PASTI PUNYA SATU JULE". Tanpa teks ajakan apa pun. |
| S16 | 63–66 | 16 | Kilas balik cepat 2 potong (papan tulis bergoyang, jaket siluet orang), lalu jaket di kursi dengan lampu kamar menyala terang. Kamera orbit setengah lingkaran. Teks "BUKAN HANTU". |
| S17 | 66–70 | 17 | Masuk ke kepala Maneh (x-ray clay). Otak clay memakai topi tidur, mata setengah merem, mencoba menebak gambar dari kotak-kotak buram (puzzle) yang dikirim mata. |
| S18 | 70–76 | 18 | Dua panel kecil di dalam kepala: "1 MALAM" papan tulis bergoyang; "2 MALAM" jaket berubah siluet. Kamera geser dari panel 1 ke panel 2. |
| S19 | 76–80 | 19 | Otak: tombol **alarm merah** membesar & berkedip, sementara **rem** (tuas) kendor/patah lucu. Siluet jaket (yang mirip orang) masuk lewat "mata" dan alarm langsung meraung; sebelumnya gambar netral (bantal) masuk dan alarm diam. Ini sesuai paper: beda reaksi hanya untuk yang menyeramkan. |
| S20 | 80–82 | 20 | Selingan absurd: kursi dengan jaket, kamera diam; tiba-tiba subtitle Arab + cara baca. (Opsional: kucing clay muncul 0,5 dtk lalu hilang.) |
| S21 | 82–87 | 21 | Maneh rebahan, menutup HP. Notif "Jule: satu lagi?" → jempol tekan tombol power. Lampu pagi hangat; jaket jelas cuma jaket. |
| S22 | 87–90 | 22 | **Loop.** Kamar gelap lagi, HP di meja menyala sendiri dengan notif "satu lagi?" → teks penutup seri "BESOK BONGKAR APA LAGI?" → potong ke S01. |

## Catatan audio (CapCut)
- Babak 2: BGM tipis, ambience kamar (kipas, jam) makin keras tiap siklus.
- S12: BGM di-duck hampir hening; bisikan nama lewat EQ "headset" (tipis, mid-range) supaya twist-nya adil (penonton yang jeli bisa menebak).
- INNAMAA (S13) kering, tanpa stinger keras.
- Babak jawaban: musik lebih ringan/terang.

## Cek aturan
- Hook 0–2 dtk: wajah + HP + teks hook ✓
- Shot terpanjang S07/S08/S17/S18 ±5 dtk ✓ (re-hook ≤ 10 dtk)
- Tanpa gore/jumpscare: jaket tidak punya wajah/mata; suara nama = headset ✓
- Properti Gen Z di frame pertama (HP, headset, LED strip) ✓
- Semua teks layar & bubble chat bahasa Indonesia; tanpa teks ajakan (like/komen/follow/tag/share) ✓
