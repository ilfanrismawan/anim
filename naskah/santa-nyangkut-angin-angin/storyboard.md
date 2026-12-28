# Storyboard v1: `santa-nyangkut-angin-angin` (3D, 9:16, 60 fps, Eevee, Clay/Stylized)

- Mengikuti `script_vo.md` v1. Waktu masih **estimasi**. Setelah VO direkam dan di-align Whisper, kunci frame per segmen (frame = dtk × 60).
- Terasa one-shot seperti mie ayam/Jule. Render per segmen, sambungan disembunyikan lewat whip pan, cahaya, atau benda yang memenuhi frame.
- **Jangkar kamera:** lubang angin-angin + jam dinding (tujuan: keluar sebelum 04.00).
- Tanpa teks hook. Tulisan hanya di jam, kalender, label kado, kartu kuota. Tanpa gore atau jumpscare. Santa dan rusa memakai desain clay orisinal (rusa tanpa hidung merah).

## Segmen

| Seg | Baris | Est. dtk | Kamera & aksi | Gag latar | Sambungan keluar | ⏰ |
|---|---|---|---|---|---|---|
| S01 | 1–2 | 0,0–5,8 | **Frame 1:** close-up sepatu bot Santa menendang dari angin-angin roster di atas pintu, debu + salju jatuh. Dolly mundur: kamar remaja malam; di jendela atap genteng tanpa cerobong | Cicak di tembok menonton | Pan ke jam | 03.12 |
| S02 | 3–5 | 6,0–14,6 | Jam 03.12 → lorong, pintu kamar mamah gelap → kulkas dengan foto mamah memegang sapu → maneh menyingsingkan lengan | Magnet kulkas "AWAS MALING" | Maneh melangkah ke bawah angin-angin | 03.12→03.14 |
| S03 | 6 | 15,0–19,6 | Tarik sepatu, "plop", maneh jatuh terduduk memegang kaus kaki Natal; kartu perdana "2 GB" keluar | Kaki Santa tanpa sepatu, kaus kaki bolong di jempol | Maneh naik kursi | 03.20 |
| S04 | 7–8 | 20,0–27,4 | Kuas roti mengoles mentega, Santa melorot, karung jatuh "buk". Perut tersumbat. Insert cepat tutup galon macet | Kucing menjilat mentega di lantai | Kembali dari insert ke perut | 03.27→03.31 |
| S05 | 9 | 27,8–32,8 | Maneh menyuapkan seblak ke atas lewat celah. Pipi Santa merah, perut menggembung, retakan menjalar | Uap pedas keluar dari celah | Whip pan ke jendela | 03.38 |
| S06 | 10 | 33,2–36,8 | Luar: rusa clay bertanduk lebar dan bersyal di genteng, kereta kecil di belakang. Menatap datar, tidak bergerak (jeda 1 dtk) | Kucing tetangga di genteng ikut menatap | Kembali masuk jendela | 03.45 |
| S07 | 11–14 | 37,0–48,7 | Garis cahaya di bawah pintu, "plak… plak…". Close-up gagang berputar, sunyi 0,6 dtk. **INNAMAA:** pintu terbuka, zoom ke wajah maneh lalu Santa terbalik. Mamah (mata terpejam) berjalan ke kulkas, membuka-menutup, kembali | Mamah memakai daster + rol rambut | Pintu menutup, gelap sesaat | 03.50→03.52 |
| S08 | 15–18 | 49,1–62,0 | Santa menunjuk karung dengan dagu; puluhan kado "XI IPS 2 / budget 20rb". Salju dari karung kena kipas ke muka maneh (Arab). Robek kado: koran + sabun batang, maneh menatap kamera datar | Satu kado lain berbentuk sandal jepit | Maneh mendongak ke jendela | 03.53→03.55 |
| S09 | 19–23 | 62,4–78,2 | Rusa memalingkan muka. Maneh melihat tanduk, lalu kalender "25 DES". Sisipan ilustrasi clay: rusa jantan, tanduk lepas "plop" ke salju, kalender "NOV". Kembali ke rusa bertanduk utuh, menoleh pelan, bulu mata lentik | – | Push ke wajah rusa | 03.56→03.58 |
| S10 | 24–27 | 78,6–95,0 | "Teh, punten, tarik": satu tarikan, "POP", Santa terpental ke kasur, kereta melesat. Rusa kini nyangkut tanduknya di angin-angin. Mamah bangun dengan HP + sapu. Akhir: kaki rusa menjuntai, **komposisi sama dengan frame 1 (loop)** | Santa sempat menaruh kado sabun di kasur maneh | – | 03.59→04.00 |

## Aset

| Aset | Sumber | Status |
|---|---|---|
| Kamar remaja + jendela | `video/begadang-subuh/assets/SET_kamar_gamer.blend` atau `video/pocong-ketuk-panto/assets/SET_bedroom.blend` | Pakai ulang; tambah angin-angin roster di atas pintu (bisa retak), jam dinding, kalender |
| Lorong + kulkas | `video/pocong-ketuk-panto/assets/SET_ruangtamu.blend` | Pakai ulang, tambah kulkas |
| Maneh (remaja hoodie) | `video/pocong-ketuk-panto/assets/CHR_kid.blend` | Pakai ulang |
| Mamah (daster, rol rambut, pose ngigau) | `video/pocong-ketuk-panto/assets/CHR_ibu.blend` | Pakai ulang, kostum baru |
| Santa clay (gemuk, bisa menggembung) | turunan `CHR_bapak.blend` | **Baru** (shape key `kembung`, pipi merah) |
| Rusa kutub clay "Teh Rudi" + kereta kecil | – | **Baru** (syal kotak-kotak, bulu mata, tanduk terpisah untuk adegan lepas) |
| Karung + kado kecil berlabel, kaus kaki Natal, kartu "2 GB", seblak, galon, kuas mentega, sabun + koran | – | **Baru** (props sederhana, generik) |
| Atap genteng malam | `video/pocong-ketuk-panto/assets/SET_gang.blend` | Pakai ulang |
| Kucing clay | `video/ketindihan-sosok/assets/PROP_cat_clay.blend` | Pakai ulang |

## Audio
- BGM horor gelap dimainkan deadpan (bukan musik komedi), sedikit lonceng Natal yang di-pitch turun.
- SFX rekaman asli: "plop", "buk" karung, retak tembok, sandal jepit, gagang pintu, kulkas, "POP", lonceng kereta, telepon.
- Mix -14 LUFS, sunyi total ±0,6 dtk sebelum INNAMAA.

## Render & handoff
- `scenes/S01.blend` … `S10.blend`, contact sheet 5 frame/segmen untuk QC, render full di Vast.ai, revisi lokal.
- Subtitle kata per kata bahasa Indonesia dari Whisper; kalimat Arab ditulis huruf Arab. Matikan auto captions CapCut.
