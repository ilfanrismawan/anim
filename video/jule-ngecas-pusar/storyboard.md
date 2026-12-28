# Storyboard v2: `jule-ngecas-pusar` (3D, 9:16, 60 fps, Eevee, Clay/Stylized)

- Mengikuti `script_vo.md` v2 (v1 diarsipkan di `storyboard_v1.md`). Waktu masih **estimasi**. Setelah VO direkam dan di-align Whisper, kunci frame per segmen (frame = dtk × 60).
- **Gaya kamera: terasa one-shot** seperti video 2D Jule dan mie ayam. Tidak ada cut yang terlihat. Video dirender per segmen supaya bisa dicicil di Vast.ai, dan setiap sambungan disembunyikan lewat "portal": masuk/keluar layar HP, cahaya pusar memenuhi frame, whip pan, atau lewat jendela.
- **Jangkar kamera:** HP Jule dan angka baterainya. Kamera hampir selalu bisa melihat HP atau kabel dari pusar, sehingga penonton terus memantau tujuannya (100% sebelum jam 7).
- Tanpa teks hook. Tulisan di layar hanya bagian dari dunia cerita: layar HP, jam, nota servis, papan konter. Semua generik, tanpa logo merek.
- Visual tetap ringan: tidak ada gore atau jumpscare. Kabel **tidak pernah** dicolok dari tubuh ke stopkontak, tiang, atau gardu.


> **19 Des 2026: naskah berganti ke v3** (lihat `script_vo.md`). Storyboard di bawah ini masih v2 (arsip identik: `storyboard_v2.md`). Tabel berikut adalah segmen yang **sudah dibangun** di `scenes/` (19 Des 2026, timing estimasi).

## Peta v3 → segmen (dibangun)
| Seg | Baris v3 | Isi visual baru | Aset |
|---|---|---|---|
| S01 | 1 | Makro puser Jule tercolok, HP 1% (tetap, loop dihapus) | ada |
| S02 | 2 | X-ray tubuh; di "jadi power bank" tubuh mengecil dan berubah jadi power bank besar (logo petir, LED mengisi, kabel USB); label kapasitas "Kkajhe"; di "berkapasitas" petinju clay generik (celana merah-putih, sarung merah) muncul di samping tubuh x-ray, jab lalu tinju ke arah baterai tepat di kata "Kkajhe" (tanpa meniru wajah orang asli) | tekstur baru, `extra_props.petinju` |
| S03 | 3 | **Abel Gehu** menatap kamera, kibas rambut diganti pose cool | `video/tidur-duluan/assets/characters_tidur.blend` → `CHR_abel` |
| S04 | 4–6 | Kamar: Abel, Jule, dan Asep tidur di kasur lantai. HP 1%, jam "07.00 tapi gelap", laci kosong, foto Jule bawa charger "2004½". Abel menarik kabel ke puser Jule & Asep | `SET_tidur` (3 kasur lantai) + `CHR_asep`, `CHR_jule` |
| S05 | 7–8 | Puser menyala, silau full. Sisipan "spakbor mulus": potong ke studio gelap, motor matic generik merah (tanpa merek) dengan spakbor belakang putih mengilap, kilau menyapu; lalu close-up guling ngambek (kamera dari atas kiri agar tidak tertutup tangan), guling memalingkan badan | guling ngambek (`ketika-maneh-jadi-mie-ayam/prop_bolster_ngambek_wc.blend`), `extra_props.motor` |
| S06 | 9–10 | Di "hurung siga beungeut maneh": close-up wajah Abel tiba-tiba menyala terang (±1 dtk). Tetangga antre colok power bank. "Kekuatan Thor": awan badai muncul, palu godam generik (pita biru menyala) turun berputar, di kata "Thor" petir menyambar palu lalu bercabang ke semua power bank (tanpa kostum/desain film). Pak Wowo tiga kabel + tenda sunatan | `CHR_PakWowo` (mie ayam), tenda baru, `extra_props.palu_petir` |
| S07 | 11–15 | Perut Asep & Jule bergetar ajeb-ajeb, suara keluar dari puser, Kunti Baddie muncul di gelembung VN, INNAMAA, lalu helikopter mungil bawa gelembung VN melayang | `CHR_Kunti_Baddie` (mie ayam), helikopter baru |
| S08 | 16–17 | Semua menyerap energi Pak Wowo (Pak Wowo mengempis), mata jadi sein, dapur + kucing di kulkas (kalimat Arab) | ada |
| S09 | 18 | Asep & Jule terdampar di depan konter, papan "KONTER PULSA LISTRIK ⚡ KKAJHE" | `SET_Konter` + tekstur papan baru |
| S10 | 19 | Keluarga satu kampung geleng-geleng di depan toko material, banner "PROMO SEWA KONSOL GAME" | set toko material baru (dari konter) |
| S11 | 20 | HP Abel penuh, angka hitungan meledak di layar HP sampai "Rp2.000.000 −10%" | tekstur layar baru |
| S12 | 21 | Moral: di "jol weh" Jule/Abel/Asep kaget, berputar dan melar-mengkerut; di "jadi mie ayam" kepulan asap lalu masing-masing jadi semangkok mie ayam utuh seukuran tubuh (±1,1 m lebar, sumpit menancap), kamera menjauh | `extra_props.mangkok_mie` |

Yang dibuang dari v2: kelas/live (S10 v2), meja servis (S11 v2), wali kelas, Pak RT, dan ibu-ibu memotret (bisa dipakai lagi sebagai "keluarga satu kampung").

## Segmen

| Seg | Baris | Est. dtk | Kamera & aksi | Gag visual latar (tanpa menambah durasi) | Sambungan keluar | 🔋 |
|---|---|---|---|---|---|---|
| S01 | 1 | 0,0–2,9 | **Frame 1:** makro pusar menyala pink, kabel tertancap, HP di atas perut berkedip "1%", percikan kecil. Dolly mundur 15 cm | – | Dorong masuk ke pusar, cahaya pink memenuhi frame | 1% |
| S02 | 2 | 2,9–7,4 | Tampilan x-ray biru: tulang rusuk berubah satu per satu jadi sel baterai, globe mini berputar di tempat lambung | Satu sel baterai berlabel "ORI", satu lagi "KW" | Tarik keluar lewat pusar | 1% |
| S03 | 3 | 7,4–10,5 | Crane naik ke wajah Jule yang duduk bersila di kasur, menatap kamera datar | Saat kata "lelaki", Jule mengibaskan rambut pirangnya | Pan cepat ke HP | 1% |
| S04 | 4–6 | 10,5–23,0 | Layar HP: "1%" merah + notif "Ujian online 07.00". Mundur: jam 23.59. Jule membongkar laci, menatap pusar, "klik" kabel masuk | Dari laci keluar charger HP jadul colokan bulat, charger laptop, charger sikat gigi listrik (dilempar satu per satu, ritme 3 ketukan). Stiker di casing HP: "JANGAN DIPINJEM ABEL GEHU". Sekilas di luar jendela: Abel Gehu lewat sambil mengecas HP-nya pakai charger Jule | Close-up kabel tertancap | 1% → 2% |
| S05 | 7–8 | 23,0–31,7 | Jam 00.00. Cahaya pink kecoklatan menyembur dari bawah hoodie. Pada "kecerahan full", frame overexposed putih lalu turun | Kucing di kasur sudah memakai kacamata hitam; poster di dinding memudar | Whip pan ke jendela | 2% → 12% |
| S06 | 9–10 | 31,7–39,4 | Mundur menembus jendela ke gang malam: antrean tetangga clay membawa rice cooker, kabelnya masuk ke pusar Jule. Pak RT (peci, sarung) menancapkan tiga kabel sekaligus | Kucing ikut antre membawa rice cooker mini. Tenda hajatan kecil dan kursi plastik bertumpuk di belakang Pak RT. Salah satu tetangga membawa ban stum sambil melambai (cameo seri) | Dorong balik masuk jendela | 12% → 3% |
| S07 | 11–15 | 39,4–54,3 | Semua alat mati serempak, hening. Perut Jule bergetar "drrt drrt". Nada dering polifonik 1 dtk, lalu suara berat; pusar berkedip seirama suku kata. **INNAMAA:** zoom kencang ke wajah Jule, lanjut (masih satu gerak) ke kucing shock bulu berdiri. Gelembung voice note raksasa keluar dari pusar | Saat INNAMAA, angka baterai di HP berubah jadi "-3%" | Gelembung memenuhi frame lalu pecah | 3% → -3% → 3% |
| S08 | 16–18 | 54,3–62,7 | Jule menengadah, sinar bintang tersedot ke pusar, mata mulai berkedip oranye "tik-tok". Hanya mata kiri yang berkedip; Jule berjalan lalu belok kanan dan menabrak pintu pelan. Cahaya sein menyusuri lorong ke dapur: kucing tidur di atas kulkas | Layar HP: "SAVER MODE" + emoji nangis | Kedipan sein memenuhi frame, transisi ke cahaya pagi | 3% → 1% |
| S09 | 19 | 62,7–68,1 | Pagi. Kamera turun dari langit: Jule tergeletak berpendar di trotoar depan konter pulsa generik. Ibu-ibu clay memotret dengan flash | Papan konter "TERIMA SERVIS MANUSIA"; satu ibu memotret sambil berpose peace | Jule bangkit, kamera ikut berjalan ke gerbang sekolah | 1% → 47% |
| S10 | 20 | 68,1–75,0 | Kelas (aset `ENV_Kelas`): Jule di bangku belakang live sambil memegang HP, badan masih berpendar. Teman sekelas clay menoleh pelan dan datar | Kucing duduk di bangku sebelah Jule, ikut memakai seragam | Dolly lewat pintu kelas ke meja servis | 47% → 88% |
| S11 | 21 | 75,0–81,6 | Meja tukang servis: lutut Jule ditekuk dan berbunyi "kriet". Nota disodorkan; keluarga clay menggeleng | Nota: "BAYAR: 10 GB (kuota malam)" | Push ke HP di meja | 88% → 99% |
| S12 | 22–23 | 81,6–akhir | Jam 07.00, layar "100%" hijau, notif "Ujian online: **kemarin**". Jule membeku ±1 dtk. Baterai anjlok ke 1%, Jule menghela napas, mencolokkan kabel lagi; makro masuk sampai **sama dengan frame 1 (loop)** | – | – | 100% → 1% |

Kucing adalah **lelucon berjalan**: muncul di S05, S06, S07, S08, S10 dengan aksesori atau peran baru tiap kali.

## Aset

| Aset | Sumber | Status |
|---|---|---|
| Jule blonde (rig, pose, ekspresi) | `video/begadang-subuh/assets/characters_begadang.blend` | **Pakai ulang**. Tambah jepit rambut pink, lepas headset, tambah kontrol `glow` (pendar badan) dan `sein` (mata oranye berkedip) |
| Kamar remaja (kasur, laci, poster, jendela, jam dinding) | `video/begadang-subuh/assets/SET_kamar_gamer.blend` | Pakai ulang, tambah jam dinding dan laci yang bisa dibuka |
| HP + UI layar | `video/begadang-subuh/assets/props_begadang.blend` + `scripts/make_ui.py` | Pakai ulang. UI baru: baterai 1%/12%/47%/100%/-3%, "SAVER MODE" + emoji nangis, stiker "JANGAN DIPINJEM ABEL GEHU", notif "Ujian online 07.00", notif "kemarin", voice note grup kelas |
| Kucing clay | `video/ketindihan-sosok/assets/PROP_cat_clay.blend` atau `video/bulu-kuduk/assets/CHR_cat.blend` | Pakai ulang. Tambah kacamata hitam, pose shock (bulu berdiri), seragam sekolah mini |
| Tetangga clay (ibu, bapak) | `video/pocong-ketuk-panto/assets/CHR_ibu.blend`, `CHR_bapak.blend` | Pakai ulang, ganti warna baju |
| Rice cooker | `video/rice-cooker-matang/assets/rice_cooker_body.blend` | Pakai ulang (skala normal + versi mini untuk kucing, tambah kabel) |
| Pak RT (peci, sarung) + tenda hajatan kecil | turunan `CHR_bapak` | **Baru** (variasi kostum) |
| Charger HP jadul colokan bulat, charger laptop, charger sikat gigi | – | **Baru** (props sederhana, generik) |
| Abel Gehu (cameo, memegang charger Jule) | `video/kalo-maneh-hamil-ban-stum/assets/gehu_toge/SET_PohonToge_AbelGehu.blend` (`CHR_AbelGehu`) | Pakai ulang |
| Ban stum (cameo) | `video/kalo-maneh-hamil-ban-stum/assets/ban_stum/PROP_BanStum.blend` | Pakai ulang |
| Ibu-ibu clay pemotret | `video/pocong-ketuk-panto/assets/CHR_ibu.blend` | Pakai ulang, pose memotret |
| Kelas + teman sekelas | `video/kalo-maneh-hamil-ban-stum/assets/env_sekolah/ENV_Sekolah.blend` (`ENV_Kelas`) + `CHR_kid` | Pakai ulang |
| Kabel charger dari pusar (kurva + colokan, kontrol `plug`) | – | **Baru** |
| FX pusar menyala pink kecoklatan + percikan | – | **Baru** (emission + partikel) |
| Tampilan x-ray tulang rusuk → sel baterai + globe mini | – | **Baru** |
| Gelembung voice note 3D | – | **Baru** |
| Dapur + kulkas | – | **Baru** (sederhana) |
| Konter pulsa generik + trotoar pagi | – | **Baru** |
| Meja tukang servis + nota "BAYAR: 10 GB" | – | **Baru** |
| Dispenser, kipas angin | `ketika-maneh-jadi-mie-ayam` (kipas) atau baru | Cek dulu |

## Audio (setelah VO direkam)
- BGM **horor gelap** yang dimainkan serius (deadpan), bukan musik komedi. Lihat memory selera audio.
- SFX rekaman asli yang cocok dengan kata VO: colokan "klik", dengung listrik saat pusar menyala, notif HP, getar HP silent "drrt drrt", nada dering polifonik generik 1 dtk, flash kamera, "kriet" engsel, sein motor "tik-tok", dengkur kucing, suara VN WhatsApp-like generik (tanpa sound asli aplikasi).
- Suara berat di baris 13: VO pemilik channel diturunkan pitch-nya, sama seperti baris "Tolong, belikan saya speaker mesjid" di video 2D.
- Mix -14 LUFS. BGM ducking saat VO, dan sunyi total ±0,4 dtk sebelum INNAMAA.

## Render & handoff
- Bangun per segmen (`scenes/S01.blend` … `S12.blend`), contact sheet 5 frame/segmen untuk QC, lalu render full di Vast.ai (memory: render full di Vast.ai, revisi lokal).
- Subtitle kata per kata bahasa Indonesia dari Whisper. Kalimat Arab ditulis huruf Arab. Matikan auto captions CapCut.
