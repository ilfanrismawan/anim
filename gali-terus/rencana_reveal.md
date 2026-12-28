# Rencana reveal: wajib dibaca sebelum membuat shot

**Aturan pemilik channel (26 Des 2026):** punchline tidak boleh terlihat dari awal shot. Tahan, beri petunjuk kecil, lalu buka tepat di kata punchline.

## Pola tiap adegan
1. **Tertutup.** `reveal=0`. Gambar hanya menunjukkan situasi. Benda punchline tidak ada di frame atau tertutup.
2. **Petunjuk.** Satu benda atau ekspresi yang terasa janggal, tanpa jawabannya.
3. **Reveal.** Dimulai di awal **kata kunci**, selesai dalam 0,3–0,6 dtk, lalu ditahan ±0,7 dtk (paling pendek 0,56 dtk di adegan bunga, karena VO langsung lanjut).

Waktunya sudah dikunci ke `dark joke.mp3` (88,35 dtk). Di skrip shot cukup panggil `gt_api.kunci_vo(adegan, awal_shot)`; `awal_shot` = detik VO di frame 1 shot itu. Data waktunya di `scripts/waktu_vo.py`.

| Adegan | Tertutup | Petunjuk | Kata kunci | Yang terbuka | Kontrol |
|---|---|---|---|---|---|
| Galian | Bapak menggali, anak bertanya; gundukan terpal biru di belakang | Terpal bergeser sedikit | "gali **terus**" | Kaki pucat bersandal dari karpet gulung | `KARPET_Root.reveal` |
| Loak | Bapak dari belakang, dua baju gelap di depan | Poster orang hilang | "tukang **rongsok**" | Daster koral, sama dengan di poster | `LOAK_SET_Root.reveal`, `poster` |
| Bunga | Close-up buket dan dua wajah senang | Bapak melirik ke bawah | "satu **tempat**" | Nisan AYAH dan IBU naik dari tanah, lilin menyala | `MAKAM_Root.reveal`, `lampu` |
| Petak umpet | Lemari tertutup | Coretan hari di dinding terus bertambah | "belum ada yang **nyariin**" | Pintu terbuka: pacar masih ngumpet, penuh sarang laba-laba | `LEMARI_Root.turus`, lalu `reveal` |
| Bayi | Ranjang tertutup selimut, monitor berdetak | Selimut bergeser, dokter diam | "nggak **selamat**" | Jasad ibu dan bayi (mata terpejam, tanpa darah), dua garis datar, lalu arwah keduanya melayang sambil melambai | `BOKS_Root.reveal`, `halo`, `DETAK_Root.datar` |
| Kakek | Alat napas menyala, Bapak kelihatan sedih | HP menunjukkan 2% | "**2%**" | Stopkontak dipakai charger, colokan alat tergeletak | `NAPAS_Root.reveal`, `HP_Root.cas` |
| Kopi | Label "TOPLES DAPUR" di depan, tamu minum | Foto kakek di belakang, isi toples menurun | "di **lambung**" | Toples berputar: "ABU KAKEK, bukan kopi!!" | `TOPLES_Root.isi`, lalu `reveal` |
| Makan malam | Tudung saji tertutup, kursi istri kosong | Celemek tergantung di kursi | "**teriak-teriak**" | Jepit bunga kuning dan cincin istri di piring | `MEJA_Root.reveal`, `dingin` |
| Hutan | Dua orang dan lentera; lubang tertutup daun | Psikopat senyum, tangan di belakang | "pulangnya **sendirian**" | Psikopat menunjuk, daun jatuh, lubang seukuran Bapak terlihat (sekop baru di S42) | `GAL_Root.samar` 1→0, `lampu` |

## Waktu terkunci (detik VO)
| Adegan | Potongan VO | Kata punchline | Reveal mulai | Ditahan sampai ganti adegan |
|---|---|---|---|---|
| galian | 0.00–12.10 | terus! | 7.72 | 3.88 dtk |
| loak | 12.10–22.68 | rongsok | 19.62 | 2.76 dtk |
| makam | 22.68–31.22 | tempat | 30.36 | 0.56 dtk |
| lemari | 31.22–38.53 | nyariin | 37.56 | 0.62 dtk |
| bayi | 38.53–52.76 | selamat | 45.92 | 6.44 dtk |
| napas | 52.76–59.42 | 2% | 58.50 | 0.77 dtk |
| kopi | 59.42–69.85 | lambung | 68.86 | 0.69 dtk |
| makan | 69.85–79.24 | teriak-teriak | 78.20 | 0.69 dtk |
| hutan | 79.24–88.35 | sendirian | 86.24 | 1.81 dtk |

- Di rekaman terucap "tukang **rongsok**", bukan "tukang loak" seperti di naskah. Subtitle ikut rekaman.
- **Potong kamera kakek tepat di 58,50.** HP pindah dari tangan ke rak; kalau dipotong lebih awal, rak dan stopkontak sudah kelihatan sebelum "2%".
- INNAMAA di 20,44 (masih di adegan loak). Kalimat Arab 46,96–52,24 (adegan bayi). "KEPROK ATUH" mulai 87,10.
- Tes kuncian: `scripts/cek_kunci.py`, hasil gambar `qa/lembar_kunci.png`.

## Jebakan
- **Kakek:** VO "Abu kakek" sudah menyebut isi toples lebih dulu. Jadi yang ditahan di gambar adalah label dan sisa isinya, bukan faktanya.
- **Halaman belakang:** pakai `halaman(bersih=True)`. Set aslinya penuh nisan dari video Jule.
- **Bunga:** nisan jangan dimunculkan sebelum kata "tempat". Shot "tinggal bawa bunga" cukup close-up buket.
- **Hutan:** `GAL_Root.samar` wajib 1 sejak frame pertama, dan sekop disembunyikan sampai reveal.
- **Petunjuk berantai:** daster koral (galian → poster → loak) serta jepit kuning dan cincin (pacar → piring) harus terlihat jelas di kemunculan pertama, supaya reveal-nya terbaca.
- Tanpa darah. Jasad hanya di S22–S23 (permintaan pemilik channel, 26 Des): tenang, mata terpejam, dan baru dirender mulai kata "selamat". Reveal lain tetap lewat benda.

## File
- `assets/CHR_galiterus.blend`: BAPAK, ANAKG, ISTRI, PACAR, KAKEK, TAMU, LOAK, POLISI, PSIKO. Ekspresi: neutral, kaget, ketawa, marah, senyum.
- `assets/PROP_*.blend`, `assets/SET_*.blend`: properti dan set per adegan.
- Dipakai ulang dari `jule-nyemil-batu-nisan`: halaman belakang, ruang RS, dokter.
- `scripts/gt_api.py`: muat, pose, muka, kontrol, reveal. Contoh pemakaian: `scripts/qa_adegan.py`.
- Bangun ulang: `scripts/jalan.sh [nama]`. Validasi: `scripts/validasi.py`. QA: `scripts/qa.sh [adegan]`.
