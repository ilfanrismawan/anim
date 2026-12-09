# Naskah VO v2: "Teror Pocong Ketuk Panto" (`pocong-ketuk-panto`)

- Status: **draf v2, belum direkam.** Sunda wajib dicek pemilik channel sebelum rekam. Subtitle nanti verbatim mengikuti VO (Whisper + `LISTEN_CHECK.md`).
- v1 (4 Des) disimpan di `script_vo_v1.md`. v2 ditulis ulang mengikuti aturan 12–19 skill `anim-repo-director` (diagnosis 8 Des): v1 membuka "bikinan AI" di 55% durasi, belum punya tangga "tapi → jadi", pemicu share-nya implisit, dan penutupnya belum format seri.
- Format: kisah nyata, less-education. 9:16, **60 fps**, karakter Clay/Stylized. Target ±74 dtk (durasi bebas, tuntas, **tanpa Part 2**).
- Klaim: `research/claims.json`. **pk-c04..c06 sekarang verified** (iNews + detikJabar 26 Mei 2026, liputan terpisah). pk-c03 (golok) tetap "cenah". pk-c07 (Jember) tidak dipakai.
- Struktur: penonton jadi **warga** (siklus 1–2), lalu **"ayeuna maneh jadi pulisina"** (siklus 3–5). Pelaku dan "bikinan AI" ditahan sampai 70%.

## Naskah

Kolom "Aturan" merujuk ke aturan 12–19 di skill `anim-repo-director`. Baris bertanda *dramatisasi* tidak menambah fakta baru; isinya visualisasi dari klaim yang disebut.

| # | Perk. waktu | Kalimat VO (dihijiin) | Teks layar | Klaim | Fungsi / Aturan |
|---|---|---|---|---|---|
| 1 | 0,0–3,0 | Maneh dikirim video ku mamah: pocong ngetok-ngetok panto imah. | **TEROR POCONG KETUK PANTO!** | pk-c01 | Hook POV. Frame 1 sudah layar HP + thumbnail sosok putih |
| 2 | 3,0–7,0 | Kejadiannya di Padalarang sama Ngamprah, Bandung Barat. Tiap malem, gantian rumah ke rumah. *Tok… tok… tok…* | PADALARANG · NGAMPRAH | pk-c01 | Kisah nyata: tempat jelas (tanpa tahun di VO, aturan 15) |
| 3 | 7,0–10,5 | Jadi maneh tutup gorden rapet-rapet. Lampu dipareuman. Aman. | – | – | **Jadi 1** (aksi warga) |
| 4 | 10,5–14,0 | Tapi HP maneh bunyi deui. Video anyar: ayeuna pocongnya di jandela tatangga. | – | pk-c01 | **Tapi 1** |
| 5 | 14,0–17,5 | Jadi bapak-bapak sakampung ronda. Maneh ikut, bawa senter. | – | – | **Jadi 2** (dramatisasi) |
| 6 | 17,5–21,0 | Tapi cenah mah… pocongnya bawa bedog sagala. Pos ronda langsung kosong. | *"cenah"* | pk-c03 | **Tapi 2**, eskalasi. Visual TANPA golok: cukup senter-senter kabur |
| 7 | 21,0–25,0 | Nyesa hiji bapak, keur nyari sendal sabeulah: *(Arab)* **هَلْ رَأَيْتَ حِذَائِي؟** | هَلْ رَأَيْتَ حِذَائِي؟ · "Hal ra-aita hidzaa-ii?" | – | Kalimat Arab random, ±31 dtk sebelum INNAMAA. Kamera diam, `PROP_posronda` |
| 8 | 25,0–29,0 | Paniknya nyebar sampai Cimahi. Jadi polisi turun. **Ayeuna maneh jadi pulisina.** | – | pk-c01, pk-c02 | **Jadi 3**. Pergantian peran (aturan 13: maneh pelaku) |
| 9 | 29,0–32,5 | Maneh patroli tiap peuting, nyenterin tiap gang. Tapi teu kapanggih nanaon. | – | pk-c02 | **Tapi 3** (dramatisasi patroli diperketat) |
| 10 | 32,5–37,0 | Jadi maneh nunggu laporan warga nu ningali langsung. Tapi laporan resmi… teu aya hiji-hiji acan. | LAPORAN RESMI: **0** | pk-c02 | **Jadi/Tapi 4**, kejanggalan utama |
| 11 | 37,0–41,0 | Semua cuma bilang, "Ceuk video di grup." Jadi maneh susud videonya: saha nu ngirim pertama? | – | pk-c02, pk-c04 | **Jadi 5** (polisi menelusuri medsos / penelusuran digital) |
| 12 | 41,0–44,5 | Tapi tiap HP ngaku, "Abdi mah ngan neruskeun." | *"ngan neruskeun"* | pk-c05 | **Tapi 5** (dramatisasi rantai forward) |
| 13 | 44,5–48,5 | Persis kayak grup keluarga maneh. Coba tag dulur nu sok neruskeun video kitu. | **TAG DULUR NU SOK NERUSKEUN 👀** | – | **Pemicu share (aturan 14), ±60% durasi** |
| 14 | 48,5–52,0 | Maneh susud terus, mundur… mundur… nepi ka video aslina. Di-zoom… di-zoom… | – | pk-c04 | Re-hook terakhir: push-in ke layar HP |
| 15 | 52,0–56,0 | Pocongnya… pecah jadi kotak-kotak. Bikinan AI. **INNAMAA SYUDUDUU!!** | **BIKINAN AI** | pk-c04 | **Jawaban dibuka di 70% (aturan 12). Satu-satunya beat reaksi** |
| 16 | 56,0–60,0 | Nu nyieun? Budak-budak ngora ti Ngamprah. Niatnya cuma nge-prank kolot sorangan. | 5 REMAJA · NGAMPRAH | pk-c04, pk-c05 | Twist pelaku, siluet clay tanpa wajah |
| 17 | 60,0–64,0 | Tapi kolotna panik beneran… langsung dikirim ka dulur-dulur. Ti dinya, sa-Bandung Barat ikut sieun. | – | pk-c05 | Rantai forward, `FX_map` spread 0→1 |
| 18 | 64,0–67,0 | Ahirna budak-budak eta dipanggil polisi bareng kolotna, terus dibina. | – | pk-c06 | Payoff tuntas, nada ringan (jangan "ditahan/ditangkap") |
| 19 | 67,0–71,0 | Jadi pocong paling serem taun ieu lain ti kuburan… tapi ti grup keluarga. | – | pk-c05 | Punchline |
| 20 | 71,0–74,0 | Isukan urang bongkar naon deui? Tulis di komentar. | **BONGKAR NAON DEUI?** | – | **Penutup seri (aturan 16).** Visual loop: HP mamah bunyi lagi, "video pocong anyar!" → S01 |

## Arti kalimat Arab random (tidak diterjemahkan di VO)
"Kamu lihat sepatuku?" (حِذَاء = alas kaki; di visual jadi sandal jepit sebelah). Cara baca: **hal ra-ai-ta hi-dzaa-ii?** Belum dipakai di video lain (ngaca: kunci motor, kesurupan: "min aina li an a'rif", foto-bertiga: pisang).

## Checklist aturan
- [x] Detik 0–2 langsung kejadian (layar HP + video pocong) + teks hook
- [x] Kalimat pertama POV "maneh", relatable (semua pernah dikirimi video hoaks oleh ortu)
- [x] **Aturan 12:** "bikinan AI" dan pelaku baru dibuka di dtk 52 (70%). Sebelumnya cuma kejadian dan masalah
- [x] **Aturan 13:** 5 siklus "tapi → jadi" (baris 3–12), maneh pelaku (warga → polisi), tiap siklus ≤ 8 dtk
- [x] **Aturan 14:** 1 pemicu share eksplisit (tag dulur yang suka forward) di ±60% durasi, nyambung ke tema grup keluarga
- [x] **Aturan 15:** tanpa tahun, tanggal, nama outlet, atau nama/pangkat polisi di VO. "0" dan "5" hanya teks layar kecil
- [x] **Aturan 16:** penutup seri sama dengan `foto-bertiga`: "Isukan urang bongkar naon deui? Tulis di komentar."
- [x] **Aturan 17:** tanpa makian
- [x] **Aturan 18:** kalimat penjelasan/kronologi dominan Indonesia; Sunda untuk "maneh", reaksi, punchline
- [x] INNAMAA SYUDUDUU!! tepat 1× di klimaks; kalimat Arab berjarak ±31 dtk
- [x] Kabar yang belum terbukti diberi label "cenah" (baris 6)
- [x] Tanpa gore/jumpscare; tanpa senjata tajam di layar
- [x] Ending tuntas, loop ke awal, **tanpa Part 2**
- [x] Sumber independen kedua untuk pk-c04..c06 (detikJabar, 26 Mei 2026)
- [ ] Sunda dicek pemilik channel
- [ ] VO direkam → Whisper + `LISTEN_CHECK.md` → subtitle verbatim → kunci timing shot (frame = detik × 60)
- [ ] **Aturan 19:** posting ≥3 hari setelah video terakhir dan tidak di tengah gelombang FYP

## Catatan etika & hukum
- Kelima remaja **tanpa nama, wajah, sekolah, atau usia**: siluet clay generik. Sumber hanya menyebut "didata dan dibina"; satu outlet (PRFM, belum terbaca) menyebut "ditangkap", jadi VO memakai kata netral "dipanggil polisi… dibina".
- Jangan sebut nama/pangkat pejabat polisi; cukup "polisi".
- Sumber detik menyebut ortu menyebarkan "ke sanak saudara"; "grup pesan singkat keluarga" hanya dari iNews. VO memakai "dikirim ka dulur-dulur"; "grup keluarga" dipakai sebagai punchline umum. Visual pakai **UI chat generik, tanpa logo WhatsApp**.
- Jangan menampilkan ulang video hoaks aslinya; pakai remake clay (`assets/tex/hoax_thumb.png`).

## Draf caption
**teror pocong ketuk pintu di padalarang & ngamprah bandung barat, ternyata video AI 😭 dulur kalian ada yang suka nerusin video beginian? #pocong #bandungbarat #padalarang #ngamprah #hoaks #horor #gufron**

Sumber (komentar tersemat): Metro TV News (25 Mei 2026), CNA Indonesia (26 Mei 2026), detikJabar (26 Mei 2026), iNews (28 Mei 2026).

## Storyboard (60 fps, pakai aset yang sudah ada)
| Shot | Baris | Visual | Aset |
|---|---|---|---|
| S01 | 1 | Close-up HP di tangan maneh di kasur, chat "KELUARGA BESAR", video diteruskan dari mamah, thumbnail pocong clay | `SET_bedroom`, `CHR_kid`, `PROP_phone`, `hoax_thumb.png` |
| S02 | 2 | Gang malam, lampu jalan kuning, kamera pelan menuju pintu A; label lokasi | `SET_gang` |
| S03 | 2–3 | Dari dalam ruang tamu: siluet putih di balik kaca buram, ketukan; maneh menarik gorden, lampu padam | `SET_ruangtamu`, `CHR_pocong` (siluet) |
| S04 | 4 | HP menyala di ruang gelap, video baru: pocong di jendela tetangga | `PROP_phone` |
| S05 | 5 | Pos ronda, bapak-bapak dengan senter, maneh ikut | `PROP_posronda`, `CHR_bapak` ×3, `CHR_kid` |
| S06 | 6 | Senter-senter berlarian, pos ronda kosong (tanpa golok di layar) | `PROP_posronda` |
| S07 | 7 | Satu bapak membungkuk mencari sandal jepit sebelah, kamera diam, teks Arab | `CHR_bapak`, sandal |
| S08 | 8 | Wipe: maneh memakai topi/rompi petugas generik (tanpa insignia) | `CHR_petugas` |
| S09 | 9 | Patroli gang, sinar senter menyapu jalan kosong | `SET_gang`, `CHR_petugas` |
| S10 | 10 | Meja di ruang bina, map laporan kosong, teks "LAPORAN RESMI: 0" | `SET_ruangbina` |
| S11–S12 | 11–12 | Rantai HP: tiap HP memunculkan gelembung "ngan neruskeun", kamera mundur menyusuri rantai | `PROP_phone` (instanced) |
| S13 | 13 | Grid foto profil kosong ala grup keluarga + teks tag | overlay CapCut |
| S14 | 14 | Push-in ke layar HP, video diperbesar | `PROP_phone` |
| S15 | 15 | Pocong clay pecah jadi voxel/grid piksel → reaksi kaget petugas | `CHR_pocong` + `FX_pocong_glitch` |
| S16 | 16 | 5 siluet remaja di kamar, tertawa sambil memegang HP | `CHR_kid` ×5 (siluet) |
| S17 | 17 | Peta Bandung Barat, rumah-rumah menyala satu per satu | `FX_map` (`spread` 0→1) |
| S18 | 18 | Ruang bina: 5 siluet remaja duduk bareng ortu, suasana tenang | `SET_ruangbina`, `CHR_ibu`, `CHR_bapak`, `CHR_petugas` |
| S19 | 19 | HP-HP grup keluarga menyala bersamaan di malam hari | `PROP_phone` |
| S20 | 20 | Kembali ke kamar: HP mamah bunyi lagi, "video pocong anyar!" → loop ke S01 | `SET_bedroom` |
