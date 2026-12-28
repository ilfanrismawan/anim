"""Sumber tunggal storyboard -> storyboard.md + shot_plan.json, lalu cek aturan. python scripts/buat_storyboard.py"""
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
FPS, DUR = 60, 121.234
TOTAL = round(DUR * FPS)
# t0 | vo | ukuran | keluarga sudut | sudut & tinggi | lensa | gerak | (u,v) | subjek | aturan komposisi | foreground | ruang kosong | set | visual | kontrol | info baru | cahaya | sfx | transisi | QC
F = "t0 vo size fam angle lens move uv subj rule fg neg set vis ctl info light sfx trans qc".split()
D = [
(0.00, "Jangan pernah tidur sambil nyemil batu nisan,", "CU", "eye-3/4", "setinggi mata, 3/4 kanan", 65, "dolly-in", (.36, .66), "mata Jule", "thirds", "tepi selimut gelap di bawah", "kanan: nisan masuk mulut", "Kamar",
 "Frame 1: gigi Jule SUDAH menancap di nisan, serpihan terlempar. Kunyah 2 kali, mata melirik kamera.", "Jule `gigit_nisan`; `NISAN gigit` 1→2 di \"nyemil\" (1,56)", "Camilan sebelum tidurnya batu nisan ★", "lampu tidur hangat, rim biru", "gigitan batu pecah (0,0 dan 1,6)", "potong langsung", "teks nisan boleh terbaca sebagian, tidak menyentuh tepi"),
(3.00, "meskipun kamu lagi kelaparan parah dan nggak aya makanan lain di rumah.", "MS", "high-over", "dari atas 55°", 35, "statis", (.50, .62), "mulut Jule + nisan", "center_symmetry: deadpan, nisan bekas gigitan mengelilingi Jule", "nisan bekas gigitan", "kasur di sekelilingnya", "Kamar",
 "Jule di kasur menggigit nisan utuh dengan lahap seperti makan semangka. Di sekelilingnya berserakan nisan lain yang sudah habis digigit.", "Jule `gigit_nisan`; `NISAN gigit` 2→3; 3 nisan bekas", "Ternyata malam ini sudah nisan keempat ★", "hangat, sudut kamar gelap", "gigitan batu, kunyahan, perut keroncongan", "potong", "mulut dan bekas gigitan di atas pita subtitle"),
(7.84, "Sebab, batu nisan itu nggak cuma bikin gigi rontok,", "ECU", "low-front", "sedikit dari bawah mulut", 85, "statis", (.42, .64), "mulut Jule", "phi", "gigi jatuh lewat depan lensa", "bawah: jalur jatuh gigi", "Kamar",
 "Jule nyengir bangga. Tepat di \"rontok\" gigi depannya lepas satu-satu, cengirannya tetap.", "ekspresi `ketawa`; `ompong` 0→1 dan `PROP_GigiRontok` di 10,62", "Gigi rontok, tetap senyum ★", "key lembut depan", "tik-tik-tik gigi di lantai (10,6)", "potong", "mulut di titik phi, gigi jatuh keluar bawah"),
(11.48, "tapi juga bikin tubuhmu nggak bica bedain", "MCU", "eye-front", "setinggi mata, depan", 50, "pan", (.50, .67), "mata Jule", "center_symmetry: menimbang kiri dan kanan", "bahu bapak, blur kiri", "kiri dan kanan seimbang", "Kamar",
 "Kepala Jule menoleh kiri, kanan, kiri, seperti memilih teman. Alis naik sebelah.", "Jule `kaku` + kepala di-key; ompong 1", "Jule bingung membandingkan dua sosok", "hangat", "derit leher pelan", "eyeline match ke dua sosok", "ompong terlihat hanya saat mulut buka"),
(14.24, "mana orang yang masih hidup dan mana yang udah modar.", "MLS", "side-profile", "samping, setinggi dada", 35, "statis", (.33, .66), "wajah Jule (kiri)", "thirds: segitiga Jule, nisan, bapak", "ujung kasur", "kanan: bapak menunggu", "Kamar",
 "Nisan berselimut duduk di kasur, bapak berdiri dengan tangan terulur. Jule menyalami NISAN dengan hormat (15,4), lalu menutup muka bapak pakai selimut (17,0).", "Jule `gigit_nisan` dimodifikasi; `NISAN gigit` 0; `CHR_bapak`", "Nisan disalami, bapak dianggap sudah modar ★", "hangat, bapak sedikit lebih gelap", "kain selimut", "potong", "tiga sosok terpisah, tidak saling menempel"),
(18.10, "Kejadian ini dialami oleh seseorang yang berinisial, Jule.", "WS", "high-wide", "dari atas 25°, 3/4", 24, "crane-down", (.62, .60), "Jule kecil", "thirds; lantai naik ke atas", "nisan miring, blur kiri bawah", "kiri: deretan nisan", "Kuburan",
 "Malam. Jule celingukan di belakang rumah. Di kata \"Jule\" (21,2) lampu belakang rumah menyala dan ia tertangkap basah, membeku.", "`KUB lampu_rumah` 0→1 di 21,18; `bulan` 1", "Pelakunya ketahuan di kuburan sendiri", "bulan biru, lalu kuning rumah", "jangkrik; klik saklar (21,2)", "potong siang-malam", "tinggi Jule ≥1/5 frame, rim jelas"),
(21.70, "Karena terlalu pelit beli camilan,", "MCU", "low-hero", "dari bawah 20°", 50, "statis", (.34, .68), "mata Jule", "thirds", "tepi nisan di bawah", "kanan: rumah terang", "Kuburan",
 "Jule memeluk dompet khayalan ke dada, lalu menepuk nisan seperti mencoba semangka di pasar.", "Jule `gigit_nisan`→`kaku`; tangan di-key", "Memilih nisan seperti memilih semangka ★", "key hangat tambahan ke wajah", "tepukan batu 2 kali", "potong", "kepala lepas dari garis atap rumah"),
(24.60, "Jule memiliki kebiasaan aneh menggerogoti serpihan batu nisan", "CU", "side-profile", "profil kiri, setinggi mulut", 85, "statis", (.60, .64), "mulut + nisan", "thirds; look room kiri", "daun gelap", "kiri: arah nisan", "Kuburan",
 "Nisan utuh dipegang dua tangan dan digerogoti cepat seperti tupai makan jagung, remah beterbangan. Berhenti, melirik, lanjut lagi.", "`gigit_nisan`; `NISAN gigit` 2→3", "Cara makannya seperti tupai ★", "rim bulan, key hangat", "gerogotan cepat (26,5)", "potong di gerakan", "tangan tidak menutup mata"),
(28.36, "bekas dari kuburan belakang rumah setiap mau tidur.", "MLS", "rear-3/4", "belakang Jule, setinggi pinggul", 28, "dolly-back", (.36, .62), "punggung Jule", "thirds; leading line jalan ke rumah", "nisan-nisan bekas gigitan", "kanan atas: jendela rumah", "Kuburan",
 "Kamera mundur: Jule pulang sambil terus menggigit nisan di tangannya. Nisan yang dilewati semuanya sudah ada bekas gigitannya.", "`PROP_NisanCamilan` ×3 `gigit` 1, 2, 3", "Ternyata sudah satu baris habis ★", "bulan, jendela kuning", "langkah di tanah", "keluar frame kanan", "nisan depan tetap di atas pita subtitle"),
(32.16, "Awalnya nggak aya masalah. Jule cuma merasa beuteungnyah sedikit saeutik dingin", "MS", "eye-3/4", "3/4 kiri, setinggi perut", 50, "dolly-in", (.62, .64), "mata Jule", "thirds; perut di titik bawah", "gelas di meja kecil", "kiri: uap dingin", "Kamar",
 "Jule menepuk perut kenyang. Di \"dingin\" (36,7) perutnya membeku, es muncul, giginya gemeletuk.", "`dingin` 0→1 mulai 35,2", "Perut jadi kulkas ★", "hangat, lalu biru di perut", "es retak (36,7)", "match posisi berdiri", "es tetap di atas y .34"),
(37.22, "dan babangusnyah sering bau tanah basah.", "CU", "low-front", "dari bawah 15°", 65, "statis", (.36, .66), "hidung Jule", "thirds", "kepulan bau", "kanan: bau mengepul", "Kamar",
 "Jule mengendus bajunya sendiri. Kepulan bau cokelat keluar dari hidung. Ia mengangguk: enak.", "`bau` 0→1; `bau_fase` naik terus", "Bau tanah basah, dan ia suka ★", "hangat", "endusan 2 kali, hujan jauh", "potong", "kepulan tidak menutup mata"),
(40.12, "Tapi, lama-kelilaan, kulit Jule berubah jadi pucat dan keras siga marmer.", "MCU", "eye-front", "depan, setinggi mata", 50, "arc", (.50, .66), "wajah Jule", "center_symmetry: jadi patung pajangan", "tidak ada", "latar gelap merata", "Kamar",
 "Urat marmer merambat dari leher ke wajah. Di \"keras\" (44,5) jarinya mengetuk pipi: bunyi batu. Ia menahan pose patung.", "`marmer` 0→1 (42,4–45,0); `marmer_baju` 0→.5", "Kulitnya berubah jadi marmer ★", "key beralih netral, rim putih", "retakan halus; tok tok (44,5)", "potong ke gelap", "arc ≤25°, wajah tetap di tengah"),
(46.12, "Suatu malam, Jule terbangun dalam kondisi kaku nteu bisa gerak.", "MS", "overhead", "tegak lurus dari atas", 35, "statis", (.50, .68), "mata Jule", "center_symmetry: seperti nisan rebah", "tepi selimut", "kasur gelap kiri-kanan", "Kamar",
 "Jule telentang lurus, mata mendadak terbuka (47,5). Hanya bola mata yang bergerak panik. Nyamuk hinggap di pipinya, menyuntik, sengatnya bengkok, lalu pergi kecewa (48,7).", "telentang (-90°); `marmer` 1; `kaku`; ekspresi `kaget`", "Saking kerasnya, nyamuk gagal menggigit ★", "biru malam dari jendela", "detak jam, dengung nyamuk, ting kecil (48,7)", "potong", "kepala di atas frame, kamera di-roll"),
(50.10, "Waktu keluarga mencoba menghudangkinnyah, mereka kaget bukan main.", "MCU", "pov-up", "POV Jule, menengadah", 24, "handheld", (.35, .67), "wajah ibu", "thirds: ibu kiri, bapak kanan", "tepi selimut", "tengah: langit-langit gelap", "Kamar",
 "Ibu dan bapak membungkuk ke arah lensa, bapak mengetuk kening Jule pakai sendok: ting, seperti mengetes piring (51,7). Di \"kaget\" (52,8) keduanya mundur bersamaan.", "`CHR_ibu`, `CHR_bapak`; ekspresi kaget di 52,84", "Dibangunkan pakai sendok, bunyinya batu ★", "lampu kamar menyala di atas", "ting sendok ke batu (51,7); tarikan napas (52,8)", "eyeline match ke kening", "wajah bapak x ≤ .80"),
(54.88, "Di kening Jule, tiba-tiba muncul ukiran nama lengkap dan tanggal kematiannya sendiri,", "CU", "high-3/4", "dari atas 60°, sisi kanan", 65, "dolly-in", (.40, .68), "kening Jule", "thirds", "bahu ibu, blur kanan", "kanan: bahu ibu", "Kamar",
 "Poni tersibak sendiri, lempeng batu terdorong keluar dari kening, huruf \"JULE\" terpahat. Mata Jule melirik ke atas mencoba membaca.", "`ukiran` 0→1 mulai 56,2, penuh di 58,3", "Keningnya jadi nisan ★", "lampu kamar dari kiri atas", "pahat batu tiap huruf (56,5–58,3)", "potong lebih dekat", "teks tegak di layar; tanpa nama belakang dan tanpa tanggal"),
(60.16, "lengkap dengan tulisan \"Wilujeung Enjing Kamari\".", "ECU", "macro-front", "sejajar lempeng, tegak lurus", 100, "truck", (.47, .66), "teks kening", "center_symmetry: teks harus terbaca penuh", "debu batu melayang", "bawah: mata Jule melirik", "Kamar",
 "Cahaya menyapu huruf \"WILUJEUNG ENJING KAMARI\" mengikuti ucapan. Debu ditiup dari luar frame.", "`ukiran` 1; lampu sapu 61,3–63,3", "Ucapan selamat pagi yang sudah kemarin ★", "lampu menyapu dari samping", "tiupan debu (63,3)", "smash cut", "seluruh teks di x .08–.86, y .52–.82"),
(63.88, "Keluarga langsung panik dan membawa Jule ke rumah sakit.", "FS", "side-track", "samping, setinggi lutut", 28, "truck", (.40, .62), "Jule digotong", "thirds; lead room kanan", "tiang infus lewat", "kanan: ranjang", "Rumah sakit",
 "Ibu dan bapak berlari menggotong Jule yang lurus seperti papan tripleks, kepala di depan.", "Jule `kaku` rebah melintang; `CHR_ibu`, `CHR_bapak`", "Jule digotong seperti papan ★", "lampu RS putih kehijauan", "lari, roda ranjang", "gerak kiri ke kanan", "kaki tidak terpotong di pergelangan"),
(67.24, "Tapi, dokter menolak memeriksa karena menurut alat pendeteksi medis,", "MCU", "low-hero", "dari bawah 12°, 3/4", 50, "statis", (.64, .67), "mata dokter", "thirds; look room kiri ke Jule", "kaki marmer Jule, blur kiri", "kiri: ranjang", "Rumah sakit",
 "Dokter mengangkat dua telapak tangan dan menggeleng, lalu menunjuk alat dengan kepala.", "`CHR_dokter` `tolak`; `pindai` 1", "Dokter menolak pasiennya", "putih, kedip cincin", "dengung pemindai", "eyeline match ke monitor", "stetoskop tidak masuk pita subtitle"),
(71.86, "tubuh Jule sudah terbaca sebagai kipas angin", "ECU", "screen-front", "sejajar layar, sedikit miring 8°", 85, "crash-zoom", (.47, .64), "layar monitor", "center_symmetry: layar harus terbaca", "bingkai cincin pemindai", "tepi gelap", "Rumah sakit",
 "Layar \"MEMINDAI...\" berubah jadi \"KIPAS ANGIN\" tepat di kata \"kipas\" (73,6). Alarm menyala.", "`hasil` 0→1 di 73,58 (CONSTANT); `alarm` 1", "Diagnosis: kipas angin ★", "cahaya layar, merah alarm", "bip, lalu tet-tot (73,6)", "potong di zoom", "layar penuh x .06–.86, di atas y .34"),
(74.50, "yang suka scroll Tiktok.", "MLS", "eye-3/4", "3/4 kanan, setinggi ranjang", 35, "statis", (.35, .64), "kipas", "thirds: kipas kiri, Jule kanan", "tepi ranjang", "antara keduanya", "Rumah sakit",
 "Si Kipas ternyata duduk di samping ranjang, scroll HP sambil menggeleng. Bola mata Jule ikut naik-turun seirama.", "`CHR_Kipas` `scroll`, `swipe`, `layar_nyala`; Jule `kaku`", "Kipas aslinya hadir sebagai saudara ★", "cahaya HP di kipas", "swipe 3 kali", "potong", "HP di titik atas, bukan pita subtitle"),
(76.32, "Bahkan, waktu keluarga mau melapor ke kelurahan,", "MS", "ots", "lewat bahu ibu", 35, "dolly-in", (.62, .67), "petugas", "thirds; bingkai loket", "bahu ibu, blur kiri", "kiri: Jule bersandar di loket", "Kelurahan",
 "Jule disandarkan ke loket seperti triplek. Petugas mengecap berkas, melirik, berhenti mengecap.", "`CHR_petugas`; Jule `kaku`; `KEL kipas` putar", "Melaporkan Jule ke kelurahan", "neon hangat", "bel loket (78,4), cap", "potong", "papan nama di atas, tidak terpotong"),
(79.12, "status KTP Jule otomatis berubah jadi nasi kuning,", "CU", "top-down", "dari atas 65°", 65, "statis", (.44, .64), "KTP", "KTP lalu nasi kuning di titik yang sama", "tangan petugas", "meja loket", "Kelurahan",
 "KTP di meja: status \"MANUSIA\". Di \"berubah\" (81,5) KTP-nya melayang, berputar, mengecil, lalu menjelma jadi nasi kuning berwajah yang mendarat di \"nasi\" (82,1). Tidak ada KTP kuning.", "`KTP_Pivot` putar & skala 1→0; `PROP_NasiKuning` skala 0→1, mendarat di 82,08", "Status resmi: nasi kuning ★", "hangat ke meja", "kibasan kartu (81,5), piring mendarat (82,1)", "potong", "KTP besar, STATUS terbaca, x ≤ .86"),
(83.08, "padahal matanya masih berupa sein motor dan terus meneteskan air terjun.", "MCU", "eye-front", "depan, setinggi mata", 35, "pull-back", (.50, .67), "mata Jule", "center_symmetry: deadpan", "tidak ada", "bawah: air mengalir", "Kelurahan",
 "Mata Jule berkedip oranye kiri-kanan seperti Vario mau belok. Di \"air terjun\" (87,0) air tumpah deras dan membanjiri loket.", "`sein_L/R` bergantian 0,35 dtk; `air_terjun` 0→1 di 86,4; `aliran` naik", "Mata sein plus air terjun ★", "neon, pantulan oranye", "tek-tok sein; air terjun (86,4)", "air menutup lensa jadi transisi", "Jule berdiri, genangan di lantai"),
(88.12, "Sampai sekarang, Jule terpaksa diletakkan di aquarium", "FS", "low-hero", "dari bawah 10°, 3/4", 35, "pedestal-up", (.40, .64), "wajah Jule", "thirds", "gelembung depan", "kanan: cahaya air", "Kuburan",
 "Dari balik air: Jule turun pelan ke aquarium, rambut melayang, pasrah. Kaki mendarat di kerikil.", "`PROP_Akuarium` `air` 1, `gelembung_fase` naik; Jule `melayang`; root z +.5→.56", "Rumah barunya aquarium ★", "lampu aquarium, senja biru di antara nisan", "cemplung (89,3), gelembung", "dari air terjun S23", "kaki tidak menembus kerikil"),
(91.34, "karena sudah nggak dianggap manusia lagi, tapi Lumut Julid.", "MCU", "eye-3/4", "3/4 kiri, setinggi mata", 50, "tilt-down", (.62, .66), "mata Jule", "thirds; berakhir di papan nama", "lumut di kaca", "kiri: tanaman air", "Kuburan",
 "Lumut tumbuh di kepala dan bahu. Jule memutar bola mata (julid). Di \"Lumut Julid\" (94,2) kamera turun ke papan namanya.", "Jule `lumut` 0→1 (92,0–94,2), `marmer` .6, `ukiran` 0; ekspresi `jule_pout`", "Status barunya: Lumut Julid ★", "hijau kebiruan", "decit lumut, gelembung", "potong ke malam", "awal: mata di sepertiga atas; akhir: papan di y .60, tidak di pita subtitle"),
(95.76, "Setiap malam, warga sekitar sering", "MCU", "eye-front", "depan, setinggi mata", 50, "statis", (.35, .67), "mata Pak Wowo", "thirds; ruang kosong di belakangnya", "ranting gelap", "kanan: cahaya air samar", "Kuburan",
 "Pak Wowo meronda dengan senter, mendadak berhenti. Telinganya mendekat ke arah suara.", "`CHR_PakWowo`; senter `visible_shadow=False`", "Ada warga yang mendengar", "bulan, senter hangat", "jangkrik berhenti (97,6)", "eyeline match", "wajah diberi key tambahan"),
(98.04, "mendengar suara orang mengunyah pelan di dalam peristirahatannya.", "WS", "ots", "lewat bahu Pak Wowo", 35, "dolly-in", (.62, .62), "aquarium", "thirds", "bahu Pak Wowo, blur kiri", "kiri: nisan gelap", "Kuburan",
 "Aquarium berpendar sendirian di antara nisan. Di dalamnya Jule mengunyah nisan pelan, pelan sekali, sambil menatap balik.", "aquarium di (-.5,.5,0); Jule `gigit_nisan`; `NISAN gigit` 2→3", "Kebiasaannya tidak berubah ★ (setup terbayar)", "hanya aquarium dan bulan", "kunyahan batu teredam air (98,9)", "potong", "aquarium ≥1/3 tinggi frame"),
(101.58, "Jule masih terlihat normal, sadar sepenuhnya,", "CU", "eye-front", "depan, menempel kaca", 65, "statis", (.50, .67), "mata Jule", "center_symmetry: deadpan ke lensa", "pantulan kaca", "sekeliling: air", "Kuburan",
 "Jule berlumut dan setengah marmer tersenyum ramah, melambai kecil. \"Normal\" yang jelas tidak normal.", "`melayang`; `lumut` 1; ekspresi `ketawa`; `ompong` 1", "Narator bilang normal, gambarnya tidak ★", "lampu aquarium", "ketukan kaca (103,6)", "potong", "lumut tidak menutup mata"),
(104.54, "tapi nggak aya satu pun yang mau membantunya", "MS", "inside-pov", "dari dalam aquarium ke luar", 24, "statis", (.64, .66), "wajah ibu", "thirds; bingkai kaca", "rambut Jule dan gelembung", "kiri: nisan dan malam", "Kuburan",
 "Dari sudut pandang Jule: ibu, bapak, Pak Wowo menatap ke dalam, mengangguk hormat, lalu mundur dan duduk di antara nisan.", "tiga tokoh; `gelembung_fase`", "Mereka melihat, tetapi tidak menolong", "biru dari dalam", "suara luar teredam", "potong balik arah", "tiga wajah di atas y .55, x ≤ .84"),
(107.58, "karena semua orang mengira itu cuma pak presiden yang sedang berpidato.", "WS", "rear-wide", "dari belakang penonton, simetris", 28, "dolly-back", (.50, .63), "Jule di balik mimbar", "center_symmetry: panggung pidato", "tiga kepala penonton", "kiri-kanan gelap", "Kuburan",
 "Terbuka lebar: mimbar \"PIDATO\" di depan aquarium. Jule minta tolong dengan tangan terangkat, terlihat persis orang berpidato. Penonton bertepuk tangan (110,8).", "`PROP_MimbarPidato` `lampu_mic`; Jule `pidato`; tiga tokoh duduk", "Minta tolong dikira pidato ★", "sorot panggung hangat", "feedback mikrofon, tepuk tangan (110,8)", "potong", "tanpa wajah tokoh nyata; papan di atas y .34"),
(111.88, "Pelajaran dari kisah ini adalah, janganlah kamu berenang di dalam aquarium.", "MLS", "side-profile", "samping aquarium, setinggi air", 35, "truck", (.40, .65), "wajah Jule", "thirds; lead room kanan", "tepi rangka aquarium", "kanan: arah renang", "Kuburan",
 "Jule berenang gaya dada di aquarium selebar 1,6 meter: satu kayuhan, kepala membentur kaca (115,8). Ulangi arah balik.", "Jule rebah, tangan di-key; `gelembung_fase`; `ayun`", "Moralnya salah sasaran ★", "lampu aquarium", "dug di kaca (115,8)", "potong di benturan", "pantulan kaca tidak menutup wajah"),
(116.80, "Bisa saja keisukan harinyah kamu", "ECU", "macro-front", "setinggi mata, sangat dekat", 85, "statis", (.36, .66), "mata Jule", "thirds", "gelembung", "kanan: cahaya pagi masuk", "Kuburan",
 "Pagi: cahaya kuning menyapu wajah tidur Jule. Matanya terbuka, melirik ke bawah, membesar.", "`marmer` .6; ekspresi `kaget` di 118,3; `dugong` di luar frame", "Ada yang berubah di bawah", "sapuan pagi biru ke kuning", "burung pagi, ayam", "reveal", "mata saja, moncong belum terlihat"),
(118.76, "berubah menjadi duyung dugong.", "FS", "low-hero", "dari bawah 8°, depan", 35, "crash-zoom", (.50, .66), "wajah dugong", "center_symmetry: deadpan penutup", "tanaman air", "kiri-kanan: air", "Kuburan",
 "Jule berekor dan bermoncong dugong, sirip mengibas sekali (120,0). Setengah detik terakhir ia menggigit nisan, sama seperti frame pertama.", "`dugong` 1, `moncong` 1, `kibas` -1..1; `NISAN gigit` 0→1 di 120,7", "Duyung dugong, masih nyemil nisan ★ (loop)", "pagi hangat", "kibasan air; gigitan (120,7)", "loop ke S01", "ekor utuh di atas y .22, wajah di atas"),
]
S = [dict(zip(F, d)) for d in D]
for i, s in enumerate(S):
    assert len(D[i]) == len(F), i
    s["id"] = f"S{i + 1:02d}"
    s["a"] = round(s["t0"] * FPS) + 1
    s["t1"] = S[i + 1]["t0"] if i + 1 < len(S) else DUR
    s["b"] = round(s["t1"] * FPS) if i + 1 < len(S) else TOTAL

# ---------- cek
err = []
W = [w[1] for g in json.loads((ROOT / "audio/vo_words.json").read_text(encoding="utf8")) for w in g["words"]]
prev = 0
for i, s in enumerate(S):
    d = s["t1"] - s["t0"]
    if s["a"] != prev + 1: err.append(f"{s['id']} frame tidak bersambung")
    prev = s["b"]
    if min(abs(w - s["t0"]) for w in W) > .011: err.append(f"{s['id']} tidak mulai di awal kata")
    if not 1.5 <= d <= 7: err.append(f"{s['id']} durasi {d:.2f}")
    u, v = s["uv"]
    if not (.06 <= u <= .86 and .34 <= v <= .91): err.append(f"{s['id']} subjek di luar zona aman")
    if i and (s["size"], s["fam"]) == (S[i - 1]["size"], S[i - 1]["fam"]): err.append(f"{s['id']} ukuran+sudut sama dengan sebelumnya")
if prev != TOTAL: err.append("total frame")
import re  # noqa: E402
norm = lambda x: re.sub(r"[^a-z0-9]+", " ", x.lower()).split()  # noqa: E731
nas = [l.split("|")[2] for l in (ROOT / "script_vo.md").read_text(encoding="utf8").splitlines() if re.match(r"\| \d", l)]
if norm(" ".join(nas)) != norm(" ".join(s["vo"] for s in S)): err.append("teks VO tidak sama dengan naskah")
star = [s["t0"] for s in S if "★" in s["info"]]
gap = max((b - a, a) for a, b in zip(star, star[1:]))
dekat = sum(s["size"] in ("ECU", "CU", "MCU") for s in S) / len(S)
sed = sum(s["size"] in ("MS", "MLS") for s in S) / len(S)
stat = f"{len(S)} shot, rata-rata {DUR / len(S):.1f} dtk; dekat {dekat:.0%}, sedang {sed:.0%}, lebar {1 - dekat - sed:.0%}; lensa {sorted({s['lens'] for s in S})}; jeda terpanjang antar awal shot ber-★ {gap[0]:.1f} dtk (dtk {gap[1]:.1f})"

# ---------- tulis
k = lambda x: f"{x:.2f}".replace(".", ",")  # noqa: E731
o = [(ROOT / "scripts/storyboard_kepala.md").read_text(encoding="utf8").replace("{STAT}", stat).replace("{TOTAL}", str(TOTAL)).rstrip(), "", "## Ringkasan shot", "",
     "| Shot | Dtk | Frame | Lama | Set | Ukuran | VO |", "|---|---|---|---|---|---|---|"]
o += [f"| {s['id']} | {k(s['t0'])}–{k(s['t1'])} | {s['a']}–{s['b']} | {k(s['t1'] - s['t0'])} | {s['set']} | {s['size']} {s['lens']}mm | {s['vo']} |" for s in S]
o += ["", "## Detail per shot", ""]
for s in S:
    o += [f"### {s['id']} · {k(s['t0'])}–{k(s['t1'])} dtk · frame {s['a']}–{s['b']} · {s['set']}", f"> {s['vo']}", ""]
    if s["id"] == "S01":
        o += ["- **Konflik frame 1:** gigi Jule sudah menancap di batu nisan, di atas kasur.", "- **Konflik VO ≤2 dtk:** \"Jangan pernah tidur sambil nyemil…\" (kata \"nisan\" selesai di 2,50; sampai saat itu gambarnya yang menunjukkan nisan)."]
    o += [f"- **Kejadian:** {s['vis']}", f"- **Info baru:** {s['info']}", f"- **Aset & kontrol:** {s['ctl']}",
          f"- **Kamera:** {s['size']}, {s['angle']}, {s['lens']}mm, gerak {s['move']}. {s['subj']} di ({s['uv'][0]:.2f}; {s['uv'][1]:.2f}), {s['rule']}.",
          f"- **Kedalaman:** depan: {s['fg']}. Ruang kosong: {s['neg']}.", f"- **Cahaya:** {s['light']}. **SFX (CapCut):** {s['sfx']}. **Transisi:** {s['trans']}.", f"- **QC Komposisi:** {s['qc']}.", ""]
(ROOT / "storyboard.md").write_text("\n".join(o), encoding="utf8", newline="\n")
json.dump({"fps": FPS, "total_frames": TOTAL, "shots": [{
    "id": s["id"], "start_frame": s["a"], "end_frame": s["b"], "narration": s["vo"], "purpose": s["info"], "new_information": s["info"], "set": s["set"], "animation": s["vis"], "controls": s["ctl"],
    "shot_size": s["size"], "angle_family": s["fam"], "angle": s["angle"], "lens_mm": s["lens"], "camera_move": s["move"], "focal_target": s["subj"], "subject_screen_pos": s["uv"],
    "composition_rule": s["rule"], "foreground": s["fg"], "negative_space": s["neg"], "camera_angle_reason": s["rule"], "camera_movement_reason": s["vis"], "lighting": s["light"], "sfx": s["sfx"],
    "transition_intent": s["trans"], "reveal_technique": "none", "qc_komposisi": s["qc"]} for s in S]}, open(ROOT / "shot_plan.json", "w", encoding="utf8", newline="\n"), ensure_ascii=False, indent=1)
sys.stdout.reconfigure(encoding="utf-8")
print(stat)
print("GAGAL:" if err else "LOLOS", *err, sep="\n  ")
sys.exit(bool(err))
