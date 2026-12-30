# Library aset

Satu tempat untuk semua aset visual, audio, dan dokumen. **Cek di sini dulu sebelum membuat atau mencari aset, dan simpan hasil baru di sini.** Daftar ini ditulis otomatis oleh `tools/library/library.py katalog`.

Cari cepat: `python tools/library/library.py cari <kata>`

## Mulai dari mana

| Butuh | Buka |
|---|---|
| Tokoh seri (Maneh, Jule, Asep, Abel, Deyan, dll.) | [characters/CHR_Seri.blend](characters/CHR_Seri.blend), desain di [dokumen/karakter/README.md](dokumen/karakter/README.md) |
| Aset 13 kasus kriminal | [kasus-gelap/README.md](kasus-gelap/README.md) |
| Musik | [bgm/](bgm/) |
| Efek suara bebas pakai | [audio/sfx_cc0/](audio/sfx_cc0/SUMBER.md) |
| Pelajaran video dan data | [dokumen/learnings/](dokumen/learnings/) |
| Riset per topik | [dokumen/riset/](dokumen/riset/) |
| Kamus gaya bahasa | [dokumen/kamus-dihijiin.md](dokumen/kamus-dihijiin.md) |
| Rencana video berikutnya | [dokumen/NEXT_VIDEO_PLAN.md](dokumen/NEXT_VIDEO_PLAN.md) |
| Foto dan video referensi | [referensi/](referensi/) |

## Susunan

- `Assets/<project>/`: `assets/` model dan tekstur, `vo/` rekaman suara, `audio/`, `sfx/` efek suara.
- `Assets/dokumen/`: riset, pelajaran, karakter, kamus, transkrip.
- `Assets/audio/`, `Assets/bgm/`: suara dan musik umum.
- `Assets/referensi/`: foto dan video acuan.
- Nama awalan: `CHR_` tokoh, `PROP_` properti, `SET_` lokasi, `VEH_` kendaraan, `LGT_` cahaya.

Path lama seperti `video/<nama>/assets` masih jalan sebagai sambungan ke sini. Jangan dihapus dengan `rm -rf`, karena isi library ikut terhapus.

Hasil render, pratinjau, dan file shot tetap di folder project masing-masing karena bukan aset pakai ulang.

## Isi per folder

| Folder | model 3D | gambar | audio | video | dokumen |
|---|---:|---:|---:|---:|---:|
| (langsung di Assets) | 11 |  |  |  | 1 |
| [al-kahfi-109](al-kahfi-109/) |  | 4 |  |  |  |
| [anneliese-michel](anneliese-michel/) | 1 |  | 1 |  |  |
| [astronaut-mikrogravitasi](astronaut-mikrogravitasi/) | 7 |  | 1 |  |  |
| [audio](audio/) |  |  | 51 |  | 2 |
| [banaspati-folklore](banaspati-folklore/) | 4 |  | 1 |  |  |
| [begadang-subuh](begadang-subuh/) | 3 | 12 | 62 |  | 1 |
| [bgm](bgm/) |  |  | 79 |  |  |
| [blender-asset-agent](blender-asset-agent/) | 64 |  |  |  |  |
| [bulu-kuduk](bulu-kuduk/) | 7 |  | 1 |  |  |
| [characters](characters/) | 3 | 2 |  |  |  |
| [chat-arwah](chat-arwah/) | 11 | 10 | 1 |  |  |
| [chat-arwah-part2](chat-arwah-part2/) |  | 11 | 1 |  |  |
| [desa-anu-batu-ginyal](desa-anu-batu-ginyal/) | 6 |  | 196 |  | 1 |
| [disket-btk](disket-btk/) | 10 | 38 | 81 |  | 2 |
| [dokumen](dokumen/) |  | 159 |  |  | 111 |
| [dukun-as](dukun-as/) | 8 | 42 | 127 |  | 2 |
| [enfield-poltergeist](enfield-poltergeist/) | 19 |  | 1 |  |  |
| [fixed-new-york-highway-interstate-95s](fixed-new-york-highway-interstate-95s/) |  | 69 |  |  |  |
| [fixed_new_york_highway_interstate_95](fixed_new_york_highway_interstate_95/) | 1 | 64 |  |  | 1 |
| [foto-bertiga](foto-bertiga/) | 3 | 9 | 44 |  | 1 |
| [foto-continuity-set-horor](foto-continuity-set-horor/) | 6 |  | 1 |  | 1 |
| [gali-terus](gali-terus/) | 12 | 21 | 111 |  | 1 |
| [holder-motor](holder-motor/) |  | 1 | 25 |  | 1 |
| [hypnic-jerk](hypnic-jerk/) | 3 | 2 | 1 |  |  |
| [indonesia_street](indonesia_street/) | 5 | 2 |  |  | 1 |
| [indonesian_girl_v1](indonesian_girl_v1/) | 1 | 1 |  |  | 1 |
| [indonesian_money_100k_rupiah_stacked](indonesian_money_100k_rupiah_stacked/) | 1 | 1 |  |  | 1 |
| [iphone-14-max-blend](iphone-14-max-blend/) | 1 | 2 |  |  |  |
| [iphone-camera-control](iphone-camera-control/) | 2 |  |  |  |  |
| [iphone-crash-detection](iphone-crash-detection/) | 28 |  | 1 |  |  |
| [iphone-duo-fold](iphone-duo-fold/) | 13 |  | 28 |  | 1 |
| [iphone-facts](iphone-facts/) | 1 |  |  |  |  |
| [iphone-printed-port](iphone-printed-port/) | 2 |  |  |  |  |
| [iphone-quad-pixel](iphone-quad-pixel/) | 1 |  |  |  |  |
| [iphone-satellite-sos](iphone-satellite-sos/) | 14 |  | 1 |  | 1 |
| [iphone-vapor-chamber](iphone-vapor-chamber/) | 3 |  |  |  |  |
| [iphone14-battery](iphone14-battery/) | 1 | 1 |  |  |  |
| [jule-ngecas-pusar](jule-ngecas-pusar/) | 6 | 39 | 60 |  | 1 |
| [jule-nyemil-ban-stum](jule-nyemil-ban-stum/) |  | 15 | 2 |  |  |
| [jule-nyemil-batu-nisan](jule-nyemil-batu-nisan/) | 9 | 13 | 131 |  | 1 |
| [kalo-maneh-hamil-ban-stum](kalo-maneh-hamil-ban-stum/) | 14 | 13 | 51 |  | 1 |
| [kasus-gelap](kasus-gelap/) | 57 | 53 |  |  | 1 |
| [kelong-wewe-folklore](kelong-wewe-folklore/) | 15 |  | 1 |  |  |
| [kesurupan-massal-sekolah](kesurupan-massal-sekolah/) | 10 |  | 1 |  |  |
| [ketika-maneh-jadi-mie-ayam](ketika-maneh-jadi-mie-ayam/) | 34 | 42 | 42 |  | 1 |
| [ketindihan](ketindihan/) | 7 |  | 4 |  |  |
| [ketindihan-sosok](ketindihan-sosok/) | 3 |  | 1 |  |  |
| [kuping-ngiung](kuping-ngiung/) | 3 | 1 | 20 |  |  |
| [langkahi-dulu](langkahi-dulu/) | 12 | 24 | 94 |  | 3 |
| [live-uji-nyali](live-uji-nyali/) | 2 | 21 | 108 |  | 1 |
| [loft_13_living_room_interior](loft_13_living_room_interior/) | 1 | 17 |  |  | 1 |
| [low_poly_living_room](low_poly_living_room/) | 1 | 1 |  |  | 1 |
| [merinding](merinding/) | 4 |  | 1 |  |  |
| [mie-ayam](mie-ayam/) |  |  | 1 |  |  |
| [murid-les-palsu](murid-les-palsu/) | 8 | 29 | 1 |  | 1 |
| [ngaca-peuting](ngaca-peuting/) | 6 |  | 2 |  |  |
| [overlay](overlay/) |  | 1 |  |  |  |
| [paket-nyasar](paket-nyasar/) |  |  | 29 |  |  |
| [panggilan-nama](panggilan-nama/) | 3 |  | 1 |  |  |
| [pasukan-gajah](pasukan-gajah/) |  |  | 54 |  | 3 |
| [pocong-folklore](pocong-folklore/) | 5 |  | 1 |  |  |
| [pocong-ketuk-panto](pocong-ketuk-panto/) | 10 | 1 |  |  |  |
| [powerbank-boneka](powerbank-boneka/) | 5 |  |  |  | 1 |
| [productions](productions/) | 10 |  |  |  |  |
| [referensi](referensi/) |  | 20 |  | 5 |  |
| [rice-cooker-matang](rice-cooker-matang/) | 10 |  | 28 |  | 1 |
| [scenes](scenes/) | 7 |  |  |  |  |
| [semut-zombie](semut-zombie/) | 11 |  | 1 |  |  |
| [siluman-mie-ayam](siluman-mie-ayam/) | 5 | 3 | 19 |  | 1 |
| [sticker-langganan](sticker-langganan/) |  | 100 |  |  |  |
| [tahun-baru-beringin](tahun-baru-beringin/) | 7 | 6 | 4 |  |  |
| [tidur-duluan](tidur-duluan/) | 3 | 2 | 47 |  | 1 |
| [trio-nyemil-bel-sekolah](trio-nyemil-bel-sekolah/) | 10 | 2 | 6 |  | 1 |
| [tukang-ledeng](tukang-ledeng/) | 11 | 30 | 88 |  | 2 |
| [tuyul-folklore](tuyul-folklore/) | 5 |  | 1 |  |  |
| [vario_psx_style_-_han66st](vario_psx_style_-_han66st/) | 1 | 2 |  |  | 1 |
| [WirelessChargingFX](WirelessChargingFX/) | 1 |  |  |  | 2 |
| [WirelessChargingMagnet](WirelessChargingMagnet/) | 1 |  |  |  | 2 |
| [WirelessChargingPad](WirelessChargingPad/) | 1 |  |  |  | 2 |
| [WirelessChargingPower](WirelessChargingPower/) | 1 |  |  |  | 2 |
| [WirelessChargingRX](WirelessChargingRX/) | 1 |  |  |  | 2 |
| [WirelessChargingTX](WirelessChargingTX/) | 1 |  |  |  | 2 |
| [WirelessChargingUI](WirelessChargingUI/) | 1 | 12 |  |  | 2 |

## Dokumen

- [NEXT_VIDEO_PLAN.md](dokumen/NEXT_VIDEO_PLAN.md): Rencana video berikutnya (setelah sukses "Ketindihan")
- [bank-kasus-gelap.md](dokumen/bank-kasus-gelap.md): Bank kasus gelap
- [formula-jangan-pernah.md](dokumen/formula-jangan-pernah.md): Formula "Jangan Pernah…"
- [formula-naskah-edukasi-praktis.md](dokumen/formula-naskah-edukasi-praktis.md): Formula & Template Penulisan Naskah Edukasi Praktis (±80 Detik)
- [kamus-dihijiin.md](dokumen/kamus-dihijiin.md): Kamus Dihijiin
- [riset-dopamin-dan-rasa-penasaran.md](dokumen/riset-dopamin-dan-rasa-penasaran.md): Riset: dopamin, rasa penasaran, dan kenapa orang terus menonton
- [topic-research-2026-11-29.md](dokumen/topic-research-2026-11-29.md): Topik baru iPhone & horror (29 Nov 2026): ringkasan
- [belajar-komedi/materi-lengkap-komedi.md](dokumen/belajar-komedi/materi-lengkap-komedi.md): Materi Lengkap Komedi
- [data analytics tiktok & ig 17 desember 2026/Content.csv](dokumen/data%20analytics%20tiktok%20%26%20ig%2017%20desember%202026/Content.csv)
- [data analytics tiktok & ig 17 desember 2026/FollowerActivity.csv](dokumen/data%20analytics%20tiktok%20%26%20ig%2017%20desember%202026/FollowerActivity.csv)
- [data analytics tiktok & ig 17 desember 2026/FollowerGender.csv](dokumen/data%20analytics%20tiktok%20%26%20ig%2017%20desember%202026/FollowerGender.csv)
- [data analytics tiktok & ig 17 desember 2026/FollowerHistory.csv](dokumen/data%20analytics%20tiktok%20%26%20ig%2017%20desember%202026/FollowerHistory.csv)
- [data analytics tiktok & ig 17 desember 2026/FollowerTopTerritories.csv](dokumen/data%20analytics%20tiktok%20%26%20ig%2017%20desember%202026/FollowerTopTerritories.csv)
- [data analytics tiktok & ig 17 desember 2026/Overview.csv](dokumen/data%20analytics%20tiktok%20%26%20ig%2017%20desember%202026/Overview.csv)
- [data analytics tiktok & ig 17 desember 2026/Viewers.csv](dokumen/data%20analytics%20tiktok%20%26%20ig%2017%20desember%202026/Viewers.csv)
- [karakter/README.md](dokumen/karakter/README.md): Character Bible: tokoh seri channel
- [karakter/kepribadian.md](dokumen/karakter/kepribadian.md): Kepribadian tokoh seri
- [karakter/arsip/README_2026-12-22.md](dokumen/karakter/arsip/README_2026-12-22.md): Character Bible: tokoh seri channel
- [karakter/arsip/README_2026-12-27.md](dokumen/karakter/arsip/README_2026-12-27.md): Character Bible: tokoh seri channel
- [karakter/arsip/kepribadian_2026-12-26.md](dokumen/karakter/arsip/kepribadian_2026-12-26.md): Kepribadian tokoh seri
- [karakter/arsip/kepribadian_2026-12-27.md](dokumen/karakter/arsip/kepribadian_2026-12-27.md): Kepribadian tokoh seri
- [karakter/arsip/kepribadian_2026-12-30.md](dokumen/karakter/arsip/kepribadian_2026-12-30.md): Kepribadian tokoh seri
- [learnings/2026-11-ketindihan-tiktok-performance.md](dokumen/learnings/2026-11-ketindihan-tiktok-performance.md): Pelajaran dari video TikTok "Ketindihan" (Nov 2026)
- [learnings/2026-12-08-howcome-vs-channel-diagnosis.md](dokumen/learnings/2026-12-08-howcome-vs-channel-diagnosis.md): HowCome vs Channel Kita: Kenapa Mentok di 100–150K? (8 Des 2026)
- [learnings/2026-12-17-foto-bertiga-1juta-tiktok-ig.md](dokumen/learnings/2026-12-17-foto-bertiga-1juta-tiktok-ig.md): Foto bertiga tembus 1 juta: apa yang berubah? (17 Des 2026)
- [learnings/2026-12-18-mie-ayam-data-awal.md](dokumen/learnings/2026-12-18-mie-ayam-data-awal.md): Mie ayam vs foto bertiga: data 9,5 jam pertama
- [learnings/2026-12-20-begadang-subuh-retensi.md](dokumen/learnings/2026-12-20-begadang-subuh-retensi.md): Begadang subuh: data ±31 jam pertama
- [learnings/2026-12-20-peta-like-per-detik.md](dokumen/learnings/2026-12-20-peta-like-per-detik.md): Peta like per detik: 6 video (20 Des 2026)
- [learnings/2026-12-20-tidur-duluan-data-awal.md](dokumen/learnings/2026-12-20-tidur-duluan-data-awal.md): Tidur duluan: data ±2 jam pertama
- [learnings/2026-12-24-lima-video-mie-ayam-sampai-jule.md](dokumen/learnings/2026-12-24-lima-video-mie-ayam-sampai-jule.md): Lima video terakhir: dua meledak, dua jatuh (24 Des 2026)
- [learnings/2026-12-channel-analytics-oct-nov.md](dokumen/learnings/2026-12-channel-analytics-oct-nov.md): Data channel Okt–Nov 2026: ketindihan meledak, pocong tenggelam
- [learnings/2026-12-howcome-benchmark-and-channel-audit.md](dokumen/learnings/2026-12-howcome-benchmark-and-channel-audit.md): Audit Channel & Benchmark Naskah `@howcomeid` (6 Des 2026)
- [learnings/data/2026-12-06/Content.csv](dokumen/learnings/data/2026-12-06/Content.csv)
- [learnings/data/2026-12-06/FollowerActivity.csv](dokumen/learnings/data/2026-12-06/FollowerActivity.csv)
- [learnings/data/2026-12-06/FollowerGender.csv](dokumen/learnings/data/2026-12-06/FollowerGender.csv)
- [learnings/data/2026-12-06/FollowerHistory.csv](dokumen/learnings/data/2026-12-06/FollowerHistory.csv)
- [learnings/data/2026-12-06/FollowerTopTerritories.csv](dokumen/learnings/data/2026-12-06/FollowerTopTerritories.csv)
- [learnings/data/2026-12-06/Overview.csv](dokumen/learnings/data/2026-12-06/Overview.csv)
- [learnings/data/2026-12-06/Viewers.csv](dokumen/learnings/data/2026-12-06/Viewers.csv)
- [learnings/data/2026-12-08/Content.csv](dokumen/learnings/data/2026-12-08/Content.csv)
- [learnings/data/2026-12-08/FollowerActivity.csv](dokumen/learnings/data/2026-12-08/FollowerActivity.csv)
- [learnings/data/2026-12-08/FollowerGender.csv](dokumen/learnings/data/2026-12-08/FollowerGender.csv)
- [learnings/data/2026-12-08/FollowerHistory.csv](dokumen/learnings/data/2026-12-08/FollowerHistory.csv)
- [learnings/data/2026-12-08/FollowerTopTerritories.csv](dokumen/learnings/data/2026-12-08/FollowerTopTerritories.csv)
- [learnings/data/2026-12-08/Overview.csv](dokumen/learnings/data/2026-12-08/Overview.csv)
- [learnings/data/2026-12-08/Viewers.csv](dokumen/learnings/data/2026-12-08/Viewers.csv)
- [learnings/data/2026-12-24/tiktok analytics csv/Content.csv](dokumen/learnings/data/2026-12-24/tiktok%20analytics%20csv/Content.csv)
- [learnings/data/2026-12-24/tiktok analytics csv/FollowerActivity.csv](dokumen/learnings/data/2026-12-24/tiktok%20analytics%20csv/FollowerActivity.csv)
- [learnings/data/2026-12-24/tiktok analytics csv/FollowerGender.csv](dokumen/learnings/data/2026-12-24/tiktok%20analytics%20csv/FollowerGender.csv)
- [learnings/data/2026-12-24/tiktok analytics csv/FollowerHistory.csv](dokumen/learnings/data/2026-12-24/tiktok%20analytics%20csv/FollowerHistory.csv)
- [learnings/data/2026-12-24/tiktok analytics csv/FollowerTopTerritories.csv](dokumen/learnings/data/2026-12-24/tiktok%20analytics%20csv/FollowerTopTerritories.csv)
- [learnings/data/2026-12-24/tiktok analytics csv/Overview.csv](dokumen/learnings/data/2026-12-24/tiktok%20analytics%20csv/Overview.csv)
- [learnings/data/2026-12-24/tiktok analytics csv/Viewers.csv](dokumen/learnings/data/2026-12-24/tiktok%20analytics%20csv/Viewers.csv)
- [learnings/transcript howcome/transcript (1).txt](dokumen/learnings/transcript%20howcome/transcript%20%281%29.txt)
- [learnings/transcript howcome/transcript (2).txt](dokumen/learnings/transcript%20howcome/transcript%20%282%29.txt)
- [learnings/transcript howcome/transcript (3).txt](dokumen/learnings/transcript%20howcome/transcript%20%283%29.txt)
- [learnings/transcript howcome/transcript (4).txt](dokumen/learnings/transcript%20howcome/transcript%20%284%29.txt)
- [learnings/transcript howcome/transcript (5).txt](dokumen/learnings/transcript%20howcome/transcript%20%285%29.txt)
- [learnings/transcript howcome/transcript.txt](dokumen/learnings/transcript%20howcome/transcript.txt)
- [riset/astronaut-mikrogravitasi/naskah_vo.md](dokumen/riset/astronaut-mikrogravitasi/naskah_vo.md): Naskah VO — draf
- [riset/astronaut-mikrogravitasi/research_notes.md](dokumen/riset/astronaut-mikrogravitasi/research_notes.md): Catatan riset dan keputusan
- [riset/azab-apantat/apantat_meme.md](dokumen/riset/azab-apantat/apantat_meme.md): Riset meme "apantat" (18 Des 2026)
- [riset/banaspati-folklore/research_notes.md](dokumen/riset/banaspati-folklore/research_notes.md): Research Notes — Topik Hantu Lokal / Horror Folklore
- [riset/begadang-subuh/research_notes.md](dokumen/riset/begadang-subuh/research_notes.md): Fase 0: Begadang sampai subuh, mulai salah liat & salah denger
- [riset/bulu-kuduk/research_notes.md](dokumen/riset/bulu-kuduk/research_notes.md): Catatan riset: Bulu kuduk berdiri (verifikasi 28 Nov 2026)
- [riset/horror-topics/round10_2026-12-09/research_notes.md](dokumen/riset/horror-topics/round10_2026-12-09/research_notes.md): Riset topik putaran 10 (9 Des 2026): pengalaman Gen Z & Gen Alpha
- [riset/horror-topics/round11_2026-12-17/research_notes.md](dokumen/riset/horror-topics/round11_2026-12-17/research_notes.md): Riset topik putaran 11 (17 Des 2026): dialami bareng teman
- [riset/horror-topics/round12_2026-12-20/research_notes.md](dokumen/riset/horror-topics/round12_2026-12-20/research_notes.md): Riset topik putaran 12 (20 Des 2026): horor yang memakan korban
- [riset/horror-topics/round13_2026-12-20/research_notes.md](dokumen/riset/horror-topics/round13_2026-12-20/research_notes.md): Riset topik putaran 13: hantunya nyata, ada korban
- [riset/horror-topics/round2_2026-11-27/research_notes.md](dokumen/riset/horror-topics/round2_2026-11-27/research_notes.md): Riset topik baru, putaran 2 (27 Nov 2026)
- [riset/horror-topics/round3_2026-11-29/research_notes.md](dokumen/riset/horror-topics/round3_2026-11-29/research_notes.md): Riset topik horror, putaran 3 (29 Nov 2026)
- [riset/horror-topics/round5_2026-12-02/research_notes.md](dokumen/riset/horror-topics/round5_2026-12-02/research_notes.md): Riset topik putaran 5 (2 Des 2026): topik yang memancing share
- [riset/horror-topics/round6_2026-12-04/research_notes.md](dokumen/riset/horror-topics/round6_2026-12-04/research_notes.md): Riset topik putaran 6 (4 Des 2026): cerita dulu, edukasi belakangan
- [riset/horror-topics/round7_2026-12-04/research_notes.md](dokumen/riset/horror-topics/round7_2026-12-04/research_notes.md): Riset topik putaran 7 (4 Des 2026): kisah nyata yang diberitakan
- [riset/horror-topics/round8_2026-12-04/research_notes.md](dokumen/riset/horror-topics/round8_2026-12-04/research_notes.md): Riset topik putaran 8 (4 Des 2026): misteri nyata, cerita dulu
- [riset/iphone-facts/round4_2026-11-29/research_notes.md](dokumen/riset/iphone-facts/round4_2026-11-29/research_notes.md): Riset topik iPhone, putaran 4 (29 Nov 2026)
- [riset/iphone-satellite-sos/research_notes.md](dokumen/riset/iphone-satellite-sos/research_notes.md): Catatan riset — Satelit SOS iPhone
- [riset/kelong-wewe-folklore/research_notes.md](dokumen/riset/kelong-wewe-folklore/research_notes.md): Catatan riset: Kélong Wewe & sareupna (verifikasi 27 Nov 2026)
- [riset/ketindihan/research_notes.md](dokumen/riset/ketindihan/research_notes.md): Catatan riset — Ketindihan (sleep paralysis)
- [riset/kuping-ngiung/research_notes.md](dokumen/riset/kuping-ngiung/research_notes.md): Riset Fakta — "Kenapa Kuping Tiba-Tiba Bunyi Ngiung Tengah Malam?" (`kuping-ngiung`)
- [riset/naskah-dan-kisah/absurd.txt](dokumen/riset/naskah-dan-kisah/absurd.txt)
- [riset/naskah-dan-kisah/kisah_mistis_dan_riset_cimahi_bandung.md](dokumen/riset/naskah-dan-kisah/kisah_mistis_dan_riset_cimahi_bandung.md): Arsip Kisah Mistis & Riset Fakta Sejarah: Cimahi dan Bandung
- [riset/naskah-dan-kisah/naskah 1.txt](dokumen/riset/naskah-dan-kisah/naskah%201.txt)
- [riset/naskah-dan-kisah/naskah 2.txt](dokumen/riset/naskah-dan-kisah/naskah%202.txt)
- [riset/pocong-folklore/research_notes.md](dokumen/riset/pocong-folklore/research_notes.md): Research Notes — Episode Pocong: Asal-Usul Wedon, Tali Kafan, & Kostum Film
- [riset/rice-cooker-matang/naskah_vo.md](dokumen/riset/rice-cooker-matang/naskah_vo.md): Naskah VO — draf v1
- [riset/rice-cooker-matang/naskah_vo_rekaman.md](dokumen/riset/rice-cooker-matang/naskah_vo_rekaman.md): Naskah VO — versi rekaman (otoritatif untuk subtitle & timing)
- [riset/rice-cooker-matang/research_notes.md](dokumen/riset/rice-cooker-matang/research_notes.md): Catatan riset — Bagaimana rice cooker tahu nasinya sudah matang?
- [riset/semut-zombie/research_notes.md](dokumen/riset/semut-zombie/research_notes.md): Catatan riset: semut-zombie (Fase 0, 28 Nov 2026)
- [riset/tukang-ledeng/perbandingan_hook.md](dokumen/riset/tukang-ledeng/perbandingan_hook.md): Hook kreator lain untuk kasus nyata
- [riset/tukang-ledeng/perbandingan_nilsen.md](dokumen/riset/tukang-ledeng/perbandingan_nilsen.md): Perbandingan: naskah v1 vs video Dennis Nilsen buatan kreator lain
- [riset/tukang-ledeng/research_notes.md](dokumen/riset/tukang-ledeng/research_notes.md): Riset: Tukang Ledeng (kasus Dennis Nilsen, London 1983)
- [riset/tuyul-folklore/research_notes.md](dokumen/riset/tuyul-folklore/research_notes.md): Research Notes — Topik Tuyul & Krisis Ekonomi 1929
- [riset-kasus-gelap/charles-cullen.md](dokumen/riset-kasus-gelap/charles-cullen.md): Riset: Charles Cullen, perawat (AS, 1988–2003)
- [riset-kasus-gelap/erin-patterson.md](dokumen/riset-kasus-gelap/erin-patterson.md): Riset: Erin Patterson, makan siang jamur (Australia, 2023)
- [riset-kasus-gelap/futoshi-matsunaga.md](dokumen/riset-kasus-gelap/futoshi-matsunaga.md): Riset: Futoshi Matsunaga (Jepang, 1996–1998)
- [riset-kasus-gelap/harold-shipman.md](dokumen/riset-kasus-gelap/harold-shipman.md): Riset: Harold Shipman (Inggris, 1975–1998)
- [riset-kasus-gelap/israel-keyes.md](dokumen/riset-kasus-gelap/israel-keyes.md): Riset: Israel Keyes (AS, 2012)
- [riset-kasus-gelap/jolly-joseph.md](dokumen/riset-kasus-gelap/jolly-joseph.md): Riset: Jolly Joseph (India, 2002–2016)
- [riset-kasus-gelap/jung-yoo-jung.md](dokumen/riset-kasus-gelap/jung-yoo-jung.md): Riset: Jung Yoo-jung, murid les palsu (Korea Selatan, 2023)
- [riset-kasus-gelap/kasus-kobe-1997.md](dokumen/riset-kasus-gelap/kasus-kobe-1997.md): Riset: Pembunuhan anak di Kobe (Jepang, 1997)
- [riset-kasus-gelap/lee-choon-jae.md](dokumen/riset-kasus-gelap/lee-choon-jae.md): Riset: Lee Choon-jae, kasus Hwaseong (Korea Selatan, 1986–1994)
- [riset-kasus-gelap/luka-magnotta.md](dokumen/riset-kasus-gelap/luka-magnotta.md): Riset: Luka Magnotta (Kanada, 2010–2012)
- [riset-kasus-gelap/rodney-alcala.md](dokumen/riset-kasus-gelap/rodney-alcala.md): Riset: Rodney Alcala, Dating Game Killer (AS, 1968–1979)
- [riset-kasus-gelap/takahiro-shiraishi.md](dokumen/riset-kasus-gelap/takahiro-shiraishi.md): Riset: Takahiro Shiraishi, Twitter Killer (Jepang, 2017)
- [riset-kasus-gelap/wowon-aki-banyu.md](dokumen/riset-kasus-gelap/wowon-aki-banyu.md): Riset: Wowon dan Aki Banyu (Indonesia, 2023)
- [transkrip/01_tidur_menggigit_knalpot_racing_supriadi.txt](dokumen/transkrip/01_tidur_menggigit_knalpot_racing_supriadi.txt)
- [transkrip/02_tidur_posisi_kayang_ardi.txt](dokumen/transkrip/02_tidur_posisi_kayang_ardi.txt)
- [transkrip/03_tidur_pusar_stop_kontak_farid.txt](dokumen/transkrip/03_tidur_pusar_stop_kontak_farid.txt)
- [transkrip/04_menelan_pulau_jawa_sutarmin.txt](dokumen/transkrip/04_menelan_pulau_jawa_sutarmin.txt)
- [transkrip/05_menikah_tiang_listrik_rohayati.txt](dokumen/transkrip/05_menikah_tiang_listrik_rohayati.txt)

## Tokoh, properti, dan lokasi

- **(langsung di Assets)**: [01_existing_iphone_prepared](01_existing_iphone_prepared.blend), [02_hand_phone_alignment](02_hand_phone_alignment.blend), [02_human_hand](02_human_hand.blend), [03_touchscreen_layers](03_touchscreen_layers.blend), [04_capacitive_electrodes](04_capacitive_electrodes.blend), [05_electric_field_fx](05_electric_field_fx.blend), [06_touch_controller](06_touch_controller.blend), [07_touch_response_ui](07_touch_response_ui.blend), [08_cinematic_environment](08_cinematic_environment.blend), [Woman_01](Woman_01.blend), [Woman_01](Woman_01.obj)
- **anneliese-michel**: [characters_library](anneliese-michel/assets/characters_library.blend)
- **astronaut-mikrogravitasi**: [astronaut_generic](astronaut-mikrogravitasi/assets/astronaut_generic.blend), [ball](astronaut-mikrogravitasi/assets/ball.blend), [earth_stylized](astronaut-mikrogravitasi/assets/earth_stylized.blend), [elevator_analogy_set](astronaut-mikrogravitasi/assets/elevator_analogy_set.blend), [floating_objects](astronaut-mikrogravitasi/assets/floating_objects.blend), [orbital_station_generic](astronaut-mikrogravitasi/assets/orbital_station_generic.blend), [station_cabin_interior](astronaut-mikrogravitasi/assets/station_cabin_interior.blend)
- **banaspati-folklore**: [FX_banaspati_behavior](banaspati-folklore/assets/FX_banaspati_behavior.blend), [SET_microbubble_lab_set](banaspati-folklore/assets/SET_microbubble_lab_set.blend), [SET_swamp_cutaway_macro](banaspati-folklore/assets/SET_swamp_cutaway_macro.blend), [SET_village_swamp_graveyard](banaspati-folklore/assets/SET_village_swamp_graveyard.blend)
- **begadang-subuh**: [SET_kamar_gamer](begadang-subuh/assets/SET_kamar_gamer.blend), [characters_begadang](begadang-subuh/assets/characters_begadang.blend), [props_begadang](begadang-subuh/assets/props_begadang.blend)
- **bulu-kuduk**: [ASSET_fur_section](bulu-kuduk/assets/ASSET_fur_section.blend), [ASSET_skin_section](bulu-kuduk/assets/ASSET_skin_section.blend), [CHR_cat](bulu-kuduk/assets/CHR_cat.blend), [FX_ancestor_shadow](bulu-kuduk/assets/FX_ancestor_shadow.blend), [FX_hair_strands](bulu-kuduk/assets/FX_hair_strands.blend), [FX_nerve_signal](bulu-kuduk/assets/FX_nerve_signal.blend), [PROP_earphone](bulu-kuduk/assets/PROP_earphone.blend)
- **characters**: [CHR_Seri](characters/CHR_Seri.blend), [CHR_Deyan_Bonteng](characters/deyan_bonteng/CHR_Deyan_Bonteng.blend), [CHR_Kuyang_Introvert](characters/kuyang_introvert/CHR_Kuyang_Introvert.blend)
- **chat-arwah**: [bed_set](chat-arwah/assets_chat_arwah/bed_set.blend), [bedroom_shell](chat-arwah/assets_chat_arwah/bedroom_shell.blend), [character_body](chat-arwah/assets_chat_arwah/character_body.blend), [character_silhouette](chat-arwah/assets_chat_arwah/character_silhouette.blend), [gripping_hands](chat-arwah/assets_chat_arwah/gripping_hands.blend), [light_switch](chat-arwah/assets_chat_arwah/light_switch.blend), [master_room_scene](chat-arwah/assets_chat_arwah/master_room_scene.blend), [nightstand_clock](chat-arwah/assets_chat_arwah/nightstand_clock.blend), [room_dressing](chat-arwah/assets_chat_arwah/room_dressing.blend), [smartphone](chat-arwah/assets_chat_arwah/smartphone.blend), [wardrobe](chat-arwah/assets_chat_arwah/wardrobe.blend)
- **desa-anu-batu-ginyal**: [CHR_KepalaDesa](desa-anu-batu-ginyal/assets/CHR_KepalaDesa.blend), [PROP_DesaAnu](desa-anu-batu-ginyal/assets/PROP_DesaAnu.blend), [PROP_Kaki](desa-anu-batu-ginyal/assets/PROP_Kaki.blend), [PROP_Posko](desa-anu-batu-ginyal/assets/PROP_Posko.blend), [SET_DesaAnu](desa-anu-batu-ginyal/assets/SET_DesaAnu.blend), [SET_DesaMini](desa-anu-batu-ginyal/assets/SET_DesaMini.blend)
- **disket-btk**: [CHR_disketbtk](disket-btk/assets/CHR_disketbtk.blend), [PROP_disketbtk](disket-btk/assets/PROP_disketbtk.blend), [SET_kantor_polisi](disket-btk/assets/SET_kantor_polisi.blend), [SET_percetakan](disket-btk/assets/SET_percetakan.blend), [SET_perpustakaan](disket-btk/assets/SET_perpustakaan.blend), [SET_ruang_serbaguna](disket-btk/assets/SET_ruang_serbaguna.blend), [SET_rumah_jalan](disket-btk/assets/SET_rumah_jalan.blend), [SET_stasiun_tv](disket-btk/assets/SET_stasiun_tv.blend), [SET_toko_parkiran](disket-btk/assets/SET_toko_parkiran.blend), [VEH_disketbtk](disket-btk/assets/VEH_disketbtk.blend)
- **dukun-as**: [CHR_dukunas](dukun-as/assets/CHR_dukunas.blend), [PROP_dukunas](dukun-as/assets/PROP_dukunas.blend), [SET_jalan_desa](dukun-as/assets/SET_jalan_desa.blend), [SET_kantor_polisi](dukun-as/assets/SET_kantor_polisi.blend), [SET_ladang_tebu](dukun-as/assets/SET_ladang_tebu.blend), [SET_pengadilan](dukun-as/assets/SET_pengadilan.blend), [SET_rumah_dukun](dukun-as/assets/SET_rumah_dukun.blend), [VEH_becak](dukun-as/assets/VEH_becak.blend)
- **enfield-poltergeist**: [archive_stack](enfield-poltergeist/assets/archive_stack.blend), [bedside_lamp](enfield-poltergeist/assets/bedside_lamp.blend), [bent_spoon](enfield-poltergeist/assets/bent_spoon.blend), [chest_of_drawers](enfield-poltergeist/assets/chest_of_drawers.blend), [enfield_asset_library](enfield-poltergeist/assets/enfield_asset_library.blend), [enfield_house_exterior](enfield-poltergeist/assets/enfield_house_exterior.blend), [police_clipboard](enfield-poltergeist/assets/police_clipboard.blend), [police_flashlight](enfield-poltergeist/assets/police_flashlight.blend), [reel_to_reel_recorder](enfield-poltergeist/assets/reel_to_reel_recorder.blend), [retro_camera](enfield-poltergeist/assets/retro_camera.blend), [room_bedroom_70s](enfield-poltergeist/assets/room_bedroom_70s.blend), [room_living_70s](enfield-poltergeist/assets/room_living_70s.blend), [room_shell_70s](enfield-poltergeist/assets/room_shell_70s.blend), [silhouette_girl_levitating](enfield-poltergeist/assets/silhouette_girl_levitating.blend), [silhouette_girl_sitting](enfield-poltergeist/assets/silhouette_girl_sitting.blend), [surveillance_camera](enfield-poltergeist/assets/surveillance_camera.blend), [vintage_bed](enfield-poltergeist/assets/vintage_bed.blend), [wooden_chair](enfield-poltergeist/assets/wooden_chair.blend), [writing_desk_70s](enfield-poltergeist/assets/writing_desk_70s.blend)
- **fixed_new_york_highway_interstate_95**: [scene](fixed_new_york_highway_interstate_95/scene.gltf)
- **foto-bertiga**: [characters_library](foto-bertiga/assets/characters_library.blend), [props_foto](foto-bertiga/assets/props_foto.blend), [set_foto](foto-bertiga/assets/set_foto.blend)
- **foto-continuity-set-horor**: [character_pose_variants](foto-continuity-set-horor/assets/character_pose_variants.blend), [characters_library](foto-continuity-set-horor/assets/characters_library.blend), [film_set_cemetery_continuity](foto-continuity-set-horor/assets/film_set_cemetery_continuity.blend), [film_set_morning_whisper](foto-continuity-set-horor/assets/film_set_morning_whisper.blend), [film_set_phone_reveal_insert](foto-continuity-set-horor/assets/film_set_phone_reveal_insert.blend), [phone_photo_reveal](foto-continuity-set-horor/assets/phone_photo_reveal.blend)
- **gali-terus**: [CHR_galiterus](gali-terus/assets/CHR_galiterus.blend), [PROP_AlatNapas](gali-terus/assets/PROP_AlatNapas.blend), [PROP_Bayi](gali-terus/assets/PROP_Bayi.blend), [PROP_Galian](gali-terus/assets/PROP_Galian.blend), [PROP_Kopi](gali-terus/assets/PROP_Kopi.blend), [PROP_Lemari](gali-terus/assets/PROP_Lemari.blend), [PROP_Makam](gali-terus/assets/PROP_Makam.blend), [PROP_MejaMakan](gali-terus/assets/PROP_MejaMakan.blend), [PROP_Tiket](gali-terus/assets/PROP_Tiket.blend), [SET_Hutan](gali-terus/assets/SET_Hutan.blend), [SET_Loak](gali-terus/assets/SET_Loak.blend), [SET_Rumah](gali-terus/assets/SET_Rumah.blend)
- **hypnic-jerk**: [bedroom_set](hypnic-jerk/assets/bedroom_set.blend), [characters_library](hypnic-jerk/assets/characters_library.blend), [mechanism_library](hypnic-jerk/assets/mechanism_library.blend)
- **indonesia_street**: [01_jalan](indonesia_street/01_jalan.blend), [02_bangunan](indonesia_street/02_bangunan.blend), [03_identitas_indonesia](indonesia_street/03_identitas_indonesia.blend), [04_indonesia_street_final](indonesia_street/04_indonesia_street_final.blend), [05_indonesia_street](indonesia_street/05_indonesia_street.blend)
- **indonesian_girl_v1**: [scene](indonesian_girl_v1/scene.gltf)
- **indonesian_money_100k_rupiah_stacked**: [scene](indonesian_money_100k_rupiah_stacked/scene.gltf)
- **iphone-14-max-blend**: [iPhone 14 Max](iphone-14-max-blend/source/iPhone%2014%20Max.blend)
- **iphone-camera-control**: [camera_control_concept](iphone-camera-control/assets/camera_control_concept.blend), [phone_with_camera_control](iphone-camera-control/assets/phone_with_camera_control.blend)
- **iphone-crash-detection**: [car_cutaway](iphone-crash-detection/assets/car_cutaway.blend), [car_cutaway_v2](iphone-crash-detection/assets/car_cutaway_v2.blend), [car_interior_dash](iphone-crash-detection/assets/car_interior_dash.blend), [car_interior_dash_v2](iphone-crash-detection/assets/car_interior_dash_v2.blend), [car_stylized](iphone-crash-detection/assets/car_stylized.blend), [car_stylized_v2](iphone-crash-detection/assets/car_stylized_v2.blend), [fx_schematics](iphone-crash-detection/assets/fx_schematics.blend), [fx_schematics_v2](iphone-crash-detection/assets/fx_schematics_v2.blend), [mini_cars](iphone-crash-detection/assets/mini_cars.blend), [mini_cars_v2](iphone-crash-detection/assets/mini_cars_v2.blend), [phone_exterior](iphone-crash-detection/assets/phone_exterior.blend), [phone_exterior_v2](iphone-crash-detection/assets/phone_exterior_v2.blend), [phone_interior_concept](iphone-crash-detection/assets/phone_interior_concept.blend), [phone_interior_concept_v2](iphone-crash-detection/assets/phone_interior_concept_v2.blend), [phone_ui_alert](iphone-crash-detection/assets/phone_ui_alert.blend), [phone_ui_call](iphone-crash-detection/assets/phone_ui_call.blend), [phone_ui_screens](iphone-crash-detection/assets/phone_ui_screens.blend), [phone_ui_screens_v2](iphone-crash-detection/assets/phone_ui_screens_v2.blend), [preview_lighting](iphone-crash-detection/assets/preview_lighting.blend), [road_set](iphone-crash-detection/assets/road_set.blend), [road_set_v2](iphone-crash-detection/assets/road_set_v2.blend), [schematic_effects](iphone-crash-detection/assets/schematic_effects.blend), [sensor_accel_concept](iphone-crash-detection/assets/sensor_accel_concept.blend), [sensor_accel_concept_v2](iphone-crash-detection/assets/sensor_accel_concept_v2.blend), [sensor_baro_concept](iphone-crash-detection/assets/sensor_baro_concept.blend), [sensor_baro_concept_v2](iphone-crash-detection/assets/sensor_baro_concept_v2.blend), [sensor_gyro_concept](iphone-crash-detection/assets/sensor_gyro_concept.blend), [sensor_gyro_concept_v2](iphone-crash-detection/assets/sensor_gyro_concept_v2.blend)
- **iphone-duo-fold**: [duo_exterior](iphone-duo-fold/assets/duo_exterior.blend), [duo_exterior_v2](iphone-duo-fold/assets/duo_exterior_v2.blend), [fold_layers_concept](iphone-duo-fold/assets/fold_layers_concept.blend), [fold_layers_concept_v2](iphone-duo-fold/assets/fold_layers_concept_v2.blend), [hinge_concept](iphone-duo-fold/assets/hinge_concept.blend), [hinge_concept_v2](iphone-duo-fold/assets/hinge_concept_v2.blend), [iphone_duo_fold_master](iphone-duo-fold/assets/iphone_duo_fold_master.blend), [iphone_duo_fold_polished](iphone-duo-fold/assets/iphone_duo_fold_polished.blend), [preview_lighting](iphone-duo-fold/assets/preview_lighting.blend), [duo_exterior_v2](iphone-duo-fold/assets/_user_resave_2026-11-15/duo_exterior_v2.blend), [fold_layers_concept_v2](iphone-duo-fold/assets/_user_resave_2026-11-15/fold_layers_concept_v2.blend), [hinge_concept_v2](iphone-duo-fold/assets/_user_resave_2026-11-15/hinge_concept_v2.blend), [duo_hand_integration](iphone-duo-fold/scenes/duo_hand_integration.blend)
- **iphone-facts**: [preview_lighting](iphone-facts/assets/preview_lighting.blend)
- **iphone-printed-port**: [phone_air_bottom](iphone-printed-port/assets/phone_air_bottom.blend), [printed_port_concept](iphone-printed-port/assets/printed_port_concept.blend)
- **iphone-quad-pixel**: [sensor_quadpixel_concept](iphone-quad-pixel/assets/sensor_quadpixel_concept.blend)
- **iphone-satellite-sos**: [char_hiker](iphone-satellite-sos/assets/char_hiker.blend), [char_hiker_v2](iphone-satellite-sos/assets/char_hiker_v2.blend), [char_operator](iphone-satellite-sos/assets/char_operator.blend), [char_operator_v2](iphone-satellite-sos/assets/char_operator_v2.blend), [env_mountain](iphone-satellite-sos/assets/env_mountain.blend), [env_mountain_v2](iphone-satellite-sos/assets/env_mountain_v2.blend), [fx_concepts](iphone-satellite-sos/assets/fx_concepts.blend), [fx_concepts_v2](iphone-satellite-sos/assets/fx_concepts_v2.blend), [phone_ui_sos](iphone-satellite-sos/assets/phone_ui_sos.blend), [phone_ui_sos_v2](iphone-satellite-sos/assets/phone_ui_sos_v2.blend), [relay_room](iphone-satellite-sos/assets/relay_room.blend), [relay_room_v2](iphone-satellite-sos/assets/relay_room_v2.blend), [space_set](iphone-satellite-sos/assets/space_set.blend), [space_set_v2](iphone-satellite-sos/assets/space_set_v2.blend)
- **iphone-vapor-chamber**: [heat_flow_schematic](iphone-vapor-chamber/assets/heat_flow_schematic.blend), [phone_17pro_body_adapter](iphone-vapor-chamber/assets/phone_17pro_body_adapter.blend), [vapor_chamber_concept](iphone-vapor-chamber/assets/vapor_chamber_concept.blend)
- **iphone14-battery**: [iphone14-battery](iphone14-battery/iphone14-battery.blend)
- **jule-ngecas-pusar**: [CHR_Jule_Pusar](jule-ngecas-pusar/assets/chr_jule/CHR_Jule_Pusar.blend), [CHR_Pendukung](jule-ngecas-pusar/assets/chr_pendukung/CHR_Pendukung.blend), [PROP_Jule](jule-ngecas-pusar/assets/props_jule/PROP_Jule.blend), [PROP_V3](jule-ngecas-pusar/assets/props_jule/PROP_V3.blend), [SET_Interior_Jule](jule-ngecas-pusar/assets/sets_jule/SET_Interior_Jule.blend), [SET_Konter](jule-ngecas-pusar/assets/sets_jule/SET_Konter.blend)
- **jule-nyemil-batu-nisan**: [CHR_Jule_Nisan](jule-nyemil-batu-nisan/assets/chr_jule/CHR_Jule_Nisan.blend), [CHR_Pendukung_Nisan](jule-nyemil-batu-nisan/assets/chr_pendukung/CHR_Pendukung_Nisan.blend), [PROP_Akuarium](jule-nyemil-batu-nisan/assets/props/PROP_Akuarium.blend), [PROP_Nisan](jule-nyemil-batu-nisan/assets/props/PROP_Nisan.blend), [PROP_Tambahan](jule-nyemil-batu-nisan/assets/props/PROP_Tambahan.blend), [ENV_Sekitar](jule-nyemil-batu-nisan/assets/sets/ENV_Sekitar.blend), [SET_Kelurahan](jule-nyemil-batu-nisan/assets/sets/SET_Kelurahan.blend), [SET_KuburanBelakang](jule-nyemil-batu-nisan/assets/sets/SET_KuburanBelakang.blend), [SET_RumahSakit](jule-nyemil-batu-nisan/assets/sets/SET_RumahSakit.blend)
- **kalo-maneh-hamil-ban-stum**: [CHR_Abel](kalo-maneh-hamil-ban-stum/assets/abel/CHR_Abel.blend), [PROP_BanStum](kalo-maneh-hamil-ban-stum/assets/ban_stum/PROP_BanStum.blend), [PROP_BanStum_v1_silinder](kalo-maneh-hamil-ban-stum/assets/ban_stum/PROP_BanStum_v1_silinder.blend), [CHR_Dajjal_Bocil](kalo-maneh-hamil-ban-stum/assets/dajjal_bocil/CHR_Dajjal_Bocil.blend), [PROP_Damkar](kalo-maneh-hamil-ban-stum/assets/damkar/PROP_Damkar.blend), [ENV_Sekolah](kalo-maneh-hamil-ban-stum/assets/env_sekolah/ENV_Sekolah.blend), [SET_PohonToge_AbelGehu](kalo-maneh-hamil-ban-stum/assets/gehu_toge/SET_PohonToge_AbelGehu.blend), [CHR_GuruBK](kalo-maneh-hamil-ban-stum/assets/guru_bk/CHR_GuruBK.blend), [CHR_Kkajhe_Doom](kalo-maneh-hamil-ban-stum/assets/kkajhe/CHR_Kkajhe_Doom.blend), [SET_Props_Lomba](kalo-maneh-hamil-ban-stum/assets/lomba_props/SET_Props_Lomba.blend), [CHR_MieAyam_Hamil](kalo-maneh-hamil-ban-stum/assets/maneh_hamil/CHR_MieAyam_Hamil.blend), [SET_Props_V3](kalo-maneh-hamil-ban-stum/assets/props_v3/SET_Props_V3.blend), [SET_Props_BanStum](kalo-maneh-hamil-ban-stum/assets/sekolah_props/SET_Props_BanStum.blend), [CHR_Sundel_Baddie](kalo-maneh-hamil-ban-stum/assets/sundel_baddie_v2/CHR_Sundel_Baddie.blend)
- **kelong-wewe-folklore**: [ASSET_eye_cutaway](kelong-wewe-folklore/assets/ASSET_eye_cutaway.blend), [ASSET_retina_cells](kelong-wewe-folklore/assets/ASSET_retina_cells.blend), [CHR_kid_kelong](kelong-wewe-folklore/assets/CHR_kid_kelong.blend), [CHR_villagers](kelong-wewe-folklore/assets/CHR_villagers.blend), [FX_flashlight_trails](kelong-wewe-folklore/assets/FX_flashlight_trails.blend), [FX_kelong_shadow](kelong-wewe-folklore/assets/FX_kelong_shadow.blend), [FX_light_particles](kelong-wewe-folklore/assets/FX_light_particles.blend), [FX_purkinje_vision](kelong-wewe-folklore/assets/FX_purkinje_vision.blend), [PROP_aren_palm](kelong-wewe-folklore/assets/PROP_aren_palm.blend), [PROP_banana_tree](kelong-wewe-folklore/assets/PROP_banana_tree.blend), [PROP_bush](kelong-wewe-folklore/assets/PROP_bush.blend), [PROP_panci_tampah](kelong-wewe-folklore/assets/PROP_panci_tampah.blend), [PROP_sandals](kelong-wewe-folklore/assets/PROP_sandals.blend), [SET_gang_senja](kelong-wewe-folklore/assets/SET_gang_senja.blend), [SET_kebun_kuburan](kelong-wewe-folklore/assets/SET_kebun_kuburan.blend)
- **kesurupan-massal-sekolah**: [ASSET_xray_head](kesurupan-massal-sekolah/assets/ASSET_xray_head.blend), [CHR_students](kesurupan-massal-sekolah/assets/CHR_students.blend), [CHR_teacher](kesurupan-massal-sekolah/assets/CHR_teacher.blend), [FX_fear_threads](kesurupan-massal-sekolah/assets/FX_fear_threads.blend), [FX_sound_ripples](kesurupan-massal-sekolah/assets/FX_sound_ripples.blend), [PROP_classroom_props](kesurupan-massal-sekolah/assets/PROP_classroom_props.blend), [PROP_phone_generic](kesurupan-massal-sekolah/assets/PROP_phone_generic.blend), [SET_classroom_smp](kesurupan-massal-sekolah/assets/SET_classroom_smp.blend), [SET_school_campus_mini](kesurupan-massal-sekolah/assets/SET_school_campus_mini.blend), [SET_uks_room](kesurupan-massal-sekolah/assets/SET_uks_room.blend)
- **ketika-maneh-jadi-mie-ayam**: [absurd_assets](ketika-maneh-jadi-mie-ayam/assets/absurd_assets.blend), [chr_mieayam_transformed](ketika-maneh-jadi-mie-ayam/assets/chr_mieayam_transformed.blend), [chr_pakwowo_to_speakermasjid](ketika-maneh-jadi-mie-ayam/assets/chr_pakwowo_to_speakermasjid.blend), [chr_pns_streamcreator](ketika-maneh-jadi-mie-ayam/assets/chr_pns_streamcreator.blend), [chr_sundel_bogo_helmet](ketika-maneh-jadi-mie-ayam/assets/chr_sundel_bogo_helmet.blend), [prop_bolster_ngambek_wc](ketika-maneh-jadi-mie-ayam/assets/prop_bolster_ngambek_wc.blend), [prop_cicilan_storm_fan](ketika-maneh-jadi-mie-ayam/assets/prop_cicilan_storm_fan.blend), [prop_kipas_scroll_phone](ketika-maneh-jadi-mie-ayam/assets/prop_kipas_scroll_phone.blend), [prop_ramen_matcha_ktp](ketika-maneh-jadi-mie-ayam/assets/prop_ramen_matcha_ktp.blend), [prop_risoles_vario_160_hybrid](ketika-maneh-jadi-mie-ayam/assets/prop_risoles_vario_160_hybrid.blend), [prop_tiang_ttd_buburlemu](ketika-maneh-jadi-mie-ayam/assets/prop_tiang_ttd_buburlemu.blend), [CHR_Badai](ketika-maneh-jadi-mie-ayam/assets/badai/CHR_Badai.blend), [ENV_OneShot](ketika-maneh-jadi-mie-ayam/assets/env_oneshot/ENV_OneShot.blend), [CHR_Guling](ketika-maneh-jadi-mie-ayam/assets/guling/CHR_Guling.blend), [CHR_Kipas](ketika-maneh-jadi-mie-ayam/assets/kipas/CHR_Kipas.blend), [CHR_Kunti_Baddie](ketika-maneh-jadi-mie-ayam/assets/kunti_baddie/CHR_Kunti_Baddie.blend), [CHR_MieAyam](ketika-maneh-jadi-mie-ayam/assets/mie_ayam_tokoh/CHR_MieAyam.blend), [CHR_PakWowo](ketika-maneh-jadi-mie-ayam/assets/pak_wowo/CHR_PakWowo.blend), [CHR_PNS_Streamer](ketika-maneh-jadi-mie-ayam/assets/pns_streamer/CHR_PNS_Streamer.blend), [absurd_assets_polished](ketika-maneh-jadi-mie-ayam/assets/polished/absurd_assets_polished.blend), [chr_mieayam_transformed_polished](ketika-maneh-jadi-mie-ayam/assets/polished/chr_mieayam_transformed_polished.blend), [chr_pakwowo_to_speakermasjid_polished](ketika-maneh-jadi-mie-ayam/assets/polished/chr_pakwowo_to_speakermasjid_polished.blend), [chr_pns_streamcreator_polished](ketika-maneh-jadi-mie-ayam/assets/polished/chr_pns_streamcreator_polished.blend), [chr_sundel_bogo_helmet_polished](ketika-maneh-jadi-mie-ayam/assets/polished/chr_sundel_bogo_helmet_polished.blend), [prop_bolster_ngambek_wc_polished](ketika-maneh-jadi-mie-ayam/assets/polished/prop_bolster_ngambek_wc_polished.blend), [prop_cicilan_storm_fan_polished](ketika-maneh-jadi-mie-ayam/assets/polished/prop_cicilan_storm_fan_polished.blend), [prop_kipas_scroll_phone_polished](ketika-maneh-jadi-mie-ayam/assets/polished/prop_kipas_scroll_phone_polished.blend), [prop_ramen_matcha_ktp_polished](ketika-maneh-jadi-mie-ayam/assets/polished/prop_ramen_matcha_ktp_polished.blend), [prop_risoles_vario_160_hybrid_polished](ketika-maneh-jadi-mie-ayam/assets/polished/prop_risoles_vario_160_hybrid_polished.blend), [prop_tiang_ttd_buburlemu_polished](ketika-maneh-jadi-mie-ayam/assets/polished/prop_tiang_ttd_buburlemu_polished.blend), [CHR_Ramen](ketika-maneh-jadi-mie-ayam/assets/ramen/CHR_Ramen.blend), [CHR_Risoles](ketika-maneh-jadi-mie-ayam/assets/risoles/CHR_Risoles.blend), [SET_OneShot](ketika-maneh-jadi-mie-ayam/assets/set_oneshot/SET_OneShot.blend), [CHR_Sundel_Baddie](ketika-maneh-jadi-mie-ayam/assets/sundel_baddie/CHR_Sundel_Baddie.blend)
- **ketindihan**: [ASSET_neuro](ketindihan/assets/ASSET_neuro.blend), [ASSET_xray](ketindihan/assets/ASSET_xray.blend), [CHR_kid](ketindihan/assets/CHR_kid.blend), [CHR_parent](ketindihan/assets/CHR_parent.blend), [FX_dream](ketindihan/assets/FX_dream.blend), [SET_bedroom](ketindihan/assets/SET_bedroom.blend), [SET_house_exterior](ketindihan/assets/SET_house_exterior.blend)
- **ketindihan-sosok**: [FX_alarm_glow](ketindihan-sosok/assets/FX_alarm_glow.blend), [FX_culture_silhouettes](ketindihan-sosok/assets/FX_culture_silhouettes.blend), [PROP_cat_clay](ketindihan-sosok/assets/PROP_cat_clay.blend)
- **kuping-ngiung**: [bedroom_set](kuping-ngiung/assets/bedroom_set.blend), [characters_library](kuping-ngiung/assets/characters_library.blend), [props_and_ear](kuping-ngiung/assets/props_and_ear.blend)
- **langkahi-dulu**: [CHR_langkahidulu](langkahi-dulu/assets/CHR_langkahidulu.blend), [PROP_Katering](langkahi-dulu/assets/PROP_Katering.blend), [PROP_Kecil](langkahi-dulu/assets/PROP_Kecil.blend), [PROP_Kertas](langkahi-dulu/assets/PROP_Kertas.blend), [PROP_Kubur](langkahi-dulu/assets/PROP_Kubur.blend), [PROP_Motor](langkahi-dulu/assets/PROP_Motor.blend), [SET_Ambang](langkahi-dulu/assets/SET_Ambang.blend), [SET_DapurKanibul](langkahi-dulu/assets/SET_DapurKanibul.blend), [SET_Kamar](langkahi-dulu/assets/SET_Kamar.blend), [SET_Makam](langkahi-dulu/assets/SET_Makam.blend), [SET_Restoran](langkahi-dulu/assets/SET_Restoran.blend), [SET_Teras](langkahi-dulu/assets/SET_Teras.blend)
- **live-uji-nyali**: [PROP_liveujinyali](live-uji-nyali/assets/PROP_liveujinyali.blend), [SET_rumah_terbengkalai](live-uji-nyali/assets/SET_rumah_terbengkalai.blend)
- **loft_13_living_room_interior**: [scene](loft_13_living_room_interior/scene.gltf)
- **low_poly_living_room**: [scene](low_poly_living_room/scene.gltf)
- **merinding**: [anatomi_kulit_piloerection](merinding/assets/anatomi_kulit_piloerection.blend), [gang_malam_set](merinding/assets/gang_malam_set.blend), [kamar_mandi_indo](merinding/assets/kamar_mandi_indo.blend), [otak_amigdala_kucing](merinding/assets/otak_amigdala_kucing.blend)
- **murid-les-palsu**: [CHR_muridlespalsu](murid-les-palsu/assets/CHR_muridlespalsu.blend), [PROP_muridlespalsu](murid-les-palsu/assets/PROP_muridlespalsu.blend), [SET_dalam_taksi](murid-les-palsu/assets/SET_dalam_taksi.blend), [SET_jalan_malam](murid-les-palsu/assets/SET_jalan_malam.blend), [SET_jembatan_malam](murid-les-palsu/assets/SET_jembatan_malam.blend), [SET_kamar_les](murid-les-palsu/assets/SET_kamar_les.blend), [SET_ruang_makan](murid-les-palsu/assets/SET_ruang_makan.blend), [VEH_muridlespalsu](murid-les-palsu/assets/VEH_muridlespalsu.blend)
- **ngaca-peuting**: [ASSET_neuro](ngaca-peuting/assets/ASSET_neuro.blend), [CHR_kid](ngaca-peuting/assets/CHR_kid.blend), [CHR_kid_v1](ngaca-peuting/assets/CHR_kid_v1.blend), [CHR_parent](ngaca-peuting/assets/CHR_parent.blend), [PROP_ngaca](ngaca-peuting/assets/PROP_ngaca.blend), [SET_bedroom](ngaca-peuting/assets/SET_bedroom.blend)
- **panggilan-nama**: [characters_library](panggilan-nama/assets/characters_library.blend), [ear_brain_mechanism](panggilan-nama/assets/ear_brain_mechanism.blend), [kamar_kipas_set](panggilan-nama/assets/kamar_kipas_set.blend)
- **pocong-folklore**: [ASSET_mannequin_cloth_rig](pocong-folklore/assets/ASSET_mannequin_cloth_rig.blend), [ASSET_pocong_figures](pocong-folklore/assets/ASSET_pocong_figures.blend), [SET_film_studio_cinema](pocong-folklore/assets/SET_film_studio_cinema.blend), [SET_folklore_wedon_stage](pocong-folklore/assets/SET_folklore_wedon_stage.blend), [SET_indonesia_village_night](pocong-folklore/assets/SET_indonesia_village_night.blend)
- **pocong-ketuk-panto**: [CHR_bapak](pocong-ketuk-panto/assets/CHR_bapak.blend), [CHR_ibu](pocong-ketuk-panto/assets/CHR_ibu.blend), [CHR_kid](pocong-ketuk-panto/assets/CHR_kid.blend), [CHR_petugas](pocong-ketuk-panto/assets/CHR_petugas.blend), [CHR_pocong](pocong-ketuk-panto/assets/CHR_pocong.blend), [PROP_pk](pocong-ketuk-panto/assets/PROP_pk.blend), [SET_bedroom](pocong-ketuk-panto/assets/SET_bedroom.blend), [SET_gang](pocong-ketuk-panto/assets/SET_gang.blend), [SET_ruangbina](pocong-ketuk-panto/assets/SET_ruangbina.blend), [SET_ruangtamu](pocong-ketuk-panto/assets/SET_ruangtamu.blend)
- **powerbank-boneka**: [powerbank_boneka](powerbank-boneka/powerbank_boneka.blend), [powerbank_boneka_hitam](powerbank-boneka/powerbank_boneka_hitam.glb), [powerbank_boneka_pink](powerbank-boneka/powerbank_boneka_pink.glb), [powerbank_boneka_putih](powerbank-boneka/powerbank_boneka_putih.glb), [powerbank_boneka_ungu](powerbank-boneka/powerbank_boneka_ungu.glb)
- **productions**: [holder_motor_mount_concept_v008](productions/holder_motor_production_v001/holder_motor_mount_concept_v008.blend), [hand-posable](productions/holder_motor_production_v001/assets/hand_reference/hand-posable.glb), [01_jalan](productions/indonesia_street/01_jalan.blend), [02_bangunan](productions/indonesia_street/02_bangunan.blend), [03_identitas_indonesia](productions/indonesia_street/03_identitas_indonesia.blend), [04_indonesia_street_final](productions/indonesia_street/04_indonesia_street_final.blend), [05_indonesia_street](productions/indonesia_street/05_indonesia_street.blend), [wireless_final_render](productions/wireless_final_v001/wireless_final_render.blend), [wireless_story_v001](productions/wireless_story_v001/wireless_story_v001.blend), [wireless_story_v002](productions/wireless_story_v002/wireless_story_v002.blend)
- **rice-cooker-matang**: [circuit_tracer](rice-cooker-matang/assets/circuit_tracer.blend), [heater_plate](rice-cooker-matang/assets/heater_plate.blend), [inner_pot](rice-cooker-matang/assets/inner_pot.blend), [kitchen_set](rice-cooker-matang/assets/kitchen_set.blend), [micro_water_set](rice-cooker-matang/assets/micro_water_set.blend), [rice_cooker_body](rice-cooker-matang/assets/rice_cooker_body.blend), [rice_grain_macro_set](rice-cooker-matang/assets/rice_grain_macro_set.blend), [steam_fx](rice-cooker-matang/assets/steam_fx.blend), [thermo_sensor](rice-cooker-matang/assets/thermo_sensor.blend), [water_rice](rice-cooker-matang/assets/water_rice.blend)
- **scenes**: [05_proximity_test](scenes/05_proximity_test.blend), [06_signal_processing_test](scenes/06_signal_processing_test.blend), [07_touch_response_test](scenes/07_touch_response_test.blend), [09_final_animation](scenes/09_final_animation.blend), [09_final_animation_clean](scenes/09_final_animation_clean.blend), [09_final_animation_optimized](scenes/09_final_animation_optimized.blend), [10_final_animation_temporal_qa](scenes/10_final_animation_temporal_qa.blend)
- **semut-zombie**: [ASSET_muscle_fungus_network](semut-zombie/assets/ASSET_muscle_fungus_network.blend), [CHR_ant](semut-zombie/assets/CHR_ant.blend), [CHR_ant_actions](semut-zombie/assets/CHR_ant_actions.blend), [CHR_ant_cutaway](semut-zombie/assets/CHR_ant_cutaway.blend), [CHR_ant_dead_stalk](semut-zombie/assets/CHR_ant_dead_stalk.blend), [CHR_ant_signal](semut-zombie/assets/CHR_ant_signal.blend), [FX_daynight](semut-zombie/assets/FX_daynight.blend), [FX_spores](semut-zombie/assets/FX_spores.blend), [PROP_ruler](semut-zombie/assets/PROP_ruler.blend), [PROP_sapling](semut-zombie/assets/PROP_sapling.blend), [SET_forest_floor](semut-zombie/assets/SET_forest_floor.blend)
- **siluman-mie-ayam**: [CHR_Deyan_Siluman](siluman-mie-ayam/assets/chr_deyan/CHR_Deyan_Siluman.blend), [CHR_HantuMie_Siluman](siluman-mie-ayam/assets/chr_hantu/CHR_HantuMie_Siluman.blend), [CHR_TemanKKN](siluman-mie-ayam/assets/chr_teman/CHR_TemanKKN.blend), [PROP_Liburan](siluman-mie-ayam/assets/props/PROP_Liburan.blend), [PROP_Siluman](siluman-mie-ayam/assets/props/PROP_Siluman.blend)
- **tahun-baru-beringin**: [CHR_Abel_TahunBaru](tahun-baru-beringin/assets/chr_abel/CHR_Abel_TahunBaru.blend), [CHR_JurigBeringin](tahun-baru-beringin/assets/chr_jurig/CHR_JurigBeringin.blend), [FX_KembangApi](tahun-baru-beringin/assets/fx/FX_KembangApi.blend), [PROP_AkarCengkeram](tahun-baru-beringin/assets/props/PROP_AkarCengkeram.blend), [PROP_NisanTrio](tahun-baru-beringin/assets/props/PROP_NisanTrio.blend), [PROP_TahunBaru](tahun-baru-beringin/assets/props/PROP_TahunBaru.blend), [SET_Beringin](tahun-baru-beringin/assets/sets/SET_Beringin.blend)
- **tidur-duluan**: [SET_tidur](tidur-duluan/assets/SET_tidur.blend), [characters_tidur](tidur-duluan/assets/characters_tidur.blend), [props_tidur](tidur-duluan/assets/props_tidur.blend)
- **trio-nyemil-bel-sekolah**: [CHR_Abel_Perut](trio-nyemil-bel-sekolah/assets/chr_abel/CHR_Abel_Perut.blend), [CHR_AyamJago](trio-nyemil-bel-sekolah/assets/chr_ayam/CHR_AyamJago.blend), [CHR_HantuMie](trio-nyemil-bel-sekolah/assets/chr_hantu_mie/CHR_HantuMie.blend), [CHR_KepsekAsli](trio-nyemil-bel-sekolah/assets/chr_kepsek_asli/CHR_KepsekAsli.blend), [CHR_KepsekMini](trio-nyemil-bel-sekolah/assets/chr_kepsek_mini/CHR_KepsekMini.blend), [PROP_BelSekolah](trio-nyemil-bel-sekolah/assets/props/PROP_BelSekolah.blend), [PROP_KecilAlat](trio-nyemil-bel-sekolah/assets/props/PROP_KecilAlat.blend), [PROP_KecilKelas](trio-nyemil-bel-sekolah/assets/props/PROP_KecilKelas.blend), [PROP_Prestasi](trio-nyemil-bel-sekolah/assets/props/PROP_Prestasi.blend), [SET_RuangKepsek](trio-nyemil-bel-sekolah/assets/sets/SET_RuangKepsek.blend)
- **tukang-ledeng**: [CHR_tukangledeng](tukang-ledeng/assets/CHR_tukangledeng.blend), [PROP_tukangledeng](tukang-ledeng/assets/PROP_tukangledeng.blend), [SET_halaman](tukang-ledeng/assets/SET_halaman.blend), [SET_jalan_london](tukang-ledeng/assets/SET_jalan_london.blend), [SET_kantor_polisi](tukang-ledeng/assets/SET_kantor_polisi.blend), [SET_koridor](tukang-ledeng/assets/SET_koridor.blend), [SET_potongan_pipa](tukang-ledeng/assets/SET_potongan_pipa.blend), [SET_potongan_rumah](tukang-ledeng/assets/SET_potongan_rumah.blend), [SET_rumah_lama](tukang-ledeng/assets/SET_rumah_lama.blend), [SET_sel](tukang-ledeng/assets/SET_sel.blend), [VEH_van_ledeng](tukang-ledeng/assets/VEH_van_ledeng.blend)
- **tuyul-folklore**: [ASSET_coins_and_cashbox](tuyul-folklore/assets/ASSET_coins_and_cashbox.blend), [ASSET_trade_exploded_set](tuyul-folklore/assets/ASSET_trade_exploded_set.blend), [CHR_tuyul_silhouette](tuyul-folklore/assets/CHR_tuyul_silhouette.blend), [SET_java_1929_diorama](tuyul-folklore/assets/SET_java_1929_diorama.blend), [SET_room_and_money_adapter](tuyul-folklore/assets/SET_room_and_money_adapter.blend)
- **vario_psx_style_-_han66st**: [scene](vario_psx_style_-_han66st/scene.gltf)
- **WirelessChargingFX**: [wireless_charging_fx_v001](WirelessChargingFX/wireless_charging_fx_v001.blend)
- **WirelessChargingMagnet**: [wireless_charging_magnet_v001](WirelessChargingMagnet/wireless_charging_magnet_v001.blend)
- **WirelessChargingPad**: [wireless_charging_pad_v001](WirelessChargingPad/wireless_charging_pad_v001.blend)
- **WirelessChargingPower**: [wireless_charging_power_v001](WirelessChargingPower/wireless_charging_power_v001.blend)
- **WirelessChargingRX**: [wireless_charging_rx_v001](WirelessChargingRX/wireless_charging_rx_v001.blend)
- **WirelessChargingTX**: [wireless_charging_tx_v001](WirelessChargingTX/wireless_charging_tx_v001.blend)
- **WirelessChargingUI**: [wireless_charging_ui_v001](WirelessChargingUI/wireless_charging_ui_v001.blend)
