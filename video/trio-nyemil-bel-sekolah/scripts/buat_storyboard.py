"""Sumber tunggal storyboard -> storyboard.md + shot_plan.json, lalu cek aturan. python scripts/buat_storyboard.py

Waktu terkunci ke vo.mp3 (T_ASLI = awal tiap shot, DUR_ASLI = panjang rekaman).
"""
import json
import re
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
FPS, TEMPO = 60, 2.2
T_ASLI = [0, 2.34, 4.55, 8.48, 10.65, 14.4, 18.15, 21.25, 25.05, 28.65, 30.42, 32.25, 33.72, 35.65, 37.95, 40.6, 41.97, 44.15, 45.78, 48.9, 51.95, 53.5, 56.92, 60.45, 63.95, 66.05, 68.86]  # Whisper small dari vo.mp3, 28 Des 2026
DUR_ASLI = 72.28
HENING = {}  # jeda sunyi SEBELUM shot ini, masuk ke ekor shot sebelumnya
# baris naskah | vo | ukuran | keluarga sudut | sudut & tinggi | lensa | gerak | (u,v) | subjek | aturan komposisi | foreground | ruang kosong | set | kejadian | kontrol | info baru | cahaya | sfx | transisi | QC
F = "line vo size fam angle lens move uv subj rule fg neg set vis ctl info light sfx trans qc".split()
D = [
(1, "Jangan pernah you ngalebok bel cekoyah,", "CU", "eye-3/4", "setinggi mata, 3/4 kiri", 50, "dolly-in", (.50, .64), "bel di antara tiga mulut", "segitiga: Jule kiri, Asep kanan, Abel di atas", "tepi meja kelas gelap", "tipis di atas kepala", "Kelas",
 "Frame 1: Jule dan Asep SUDAH menggigit bel merah dari dua sisi, serpihannya terlempar seperti kerupuk. Abel ikut menggigit dari atas sambil menangis.", "`BEL gigit` 1→2 di \"ngalebok\"; Abel `mouth_open`, gehu menutup mata", "Tiga anak makan bel sekolah ★", "siang hangat dari jendela", "gigitan kaleng renyah, dengung bel terputus", "potong langsung", "tiga pasang mata di atas y .60; bel tidak menutup wajah Jule"),
(1, "meskipun pengen cepet-cepet uwih.", "MS", "high-over", "dari atas 50°", 35, "statis", (.36, .66), "jam dinding", "diagonal: jam di kiri atas, trio di kanan tengah", "jam dinding besar", "lantai kelas", "Kelas",
 "Dari balik jam dinding: jarumnya baru 07.05. Di bawah, trio mengunyah sambil mendongak ke jam.", "`PROP_JamDinding` (dua muka) `menit` 425 = 07.05; tiga kepala menoleh ke atas", "Baru lima menit masuk, sudah mau pulang ★", "siang, jam lebih terang", "detik jam, kunyahan", "eyeline ke atas", "angka jam terbaca, x ≤ .86"),
(2, "Jule, Asep Stum, cama Abel Gehu ngabisin bel cekoyah", "MLS", "eye-front", "depan, setinggi dada duduk", 35, "statis", (.50, .66), "wajah Asep (tengah)", "center_symmetry: deadpan, tiga anak berjajar", "ujung meja", "kiri-kanan bangku kosong", "Kelas",
 "Trio duduk berjajar, perut buncit. Di tiap nama, yang disebut bereaksi: Jule menyeka mulut, Asep mengacungkan jempol, Abel cegukan \"ting\".", "`BEL gigit` 3 (habis); reaksi di awal kata nama", "Satu bel habis bertiga ★", "siang", "seka, jempol, cegukan ting", "potong", "tiga wajah terpisah, x .12–.84"),
(2, "hingga tersisa bautnyah hungkul.", "ECU", "macro-top", "dari atas 35°", 85, "dolly-in", (.38, .62), "baut di telapak Asep", "phi", "jari Asep", "kanan: kantong Asep", "Kelas",
 "Satu baut berkilat di telapak Asep. Ia melirik kiri-kanan lalu mengantonginya.", "`PROP_BautBel`; tangan Asep ke kantong", "Baut sisa (setup, dibayar di S15)", "kilat logam", "ting, gemerincing kantong", "tutup oleh telapak", "baut ≥1/6 lebar frame"),
(3, "Keisukannyah, di kepala mereka tumbuh kepala sekolah.", "MS", "low-hero", "dari bawah 12°", 50, "pedestal-up", (.50, .52), "wajah Jule (tengah)", "center_symmetry: pose foto kelas", "pagar gerbang blur", "atas: ruang untuk kepsek mini", "Gerbang sekolah",
 "Timelapse: trio berdiri diam di gerbang, matahari melintas pelan tiga kali. Di ubun-ubun masing-masing muncul bungkus cangkok (tanah, plastik, tali rafia), lalu kepala sekolahnya sendiri keluar dari situ bertahap: kopiah, kepala dengan mata terpejam, badan, tangan, bel, kaki. Bungkusnya lepas, ia melek, melotot, lalu melipat tangan. Bukan tanaman: tanpa batang, daun, atau akar. Abel pucat.", "`kepsek_api.cangkok()` ×3 berselang 15 frame, selesai di \"kepala sekolah\"", "Yang tumbuh kepala sekolah, dicangkok ★", "matahari timelapse, berhenti di pagi kuning", "plastik kresek, karet melar tersendat, pop kecil ×3, dehem galak ×3", "potong pagi", "kepsek mini selesai tumbuh tetap di bawah y .91"),
(4, "Selain itu tiap Jule ngabangus, bunyinyah bel masuk.", "MS", "eye-3/4", "3/4 kanan, setinggi mata", 50, "statis", (0.36, 0.56), "mata Jule", "thirds; look room kanan", "bahu teman sebangku", "kanan: kelas panik", "Kelas",
 "Jule nyerocos gosip. Kepsek mini di kepalanya membunyikan bel tiap mulutnya terbuka, dan sekelas berdiri-duduk-berdiri-duduk.", "Jule `whisper`; `bunyi` 1 di \"bel\"; siswa duduk ×2", "Omongan Jule = bel masuk ★", "siang", "bel masuk ×2, geser kursi", "potong", "kepsek mini tidak keluar frame atas"),
(5, "Tiap Asep Stum keketawaan, bel istirahat.", "CU", "low-front", "dari bawah 15°", 65, "crash-zoom", (0.62, 0.53), "mulut Asep", "thirds; look room kiri", "buku komik di tangan", "kiri: pintu kelas", "Kelas",
 "Asep membaca komik, pipi menggembung, lalu meledak tertawa. Kepsek mininya terguncang sambil membunyikan bel; di kiri, sekelas kabur ke pintu membawa uang jajan.", "Asep `laugh`; `bunyi` 1; siswa lari", "Tawa Asep = bel istirahat ★", "siang", "ting-tung istirahat, lari", "whip ke pintu", "kepsek mini utuh di bawah y .91"),
(6, "Tapi tiap Abel Gehu hitut, bunyinyah bel pulang.", "FS", "eye-front", "depan, setinggi pinggang", 28, "crash-zoom", (0.50, 0.62), "wajah Abel", "center_symmetry: ledakan dari satu titik", "tas beterbangan", "kiri-kanan: siswa kabur", "Koridor",
 "Abel menegang, matanya melebar, bunyi kecil \"prét\". Kepsek mininya menutup hidung dengan satu tangan dan membunyikan bel dengan tangan lain. Seluruh siswa terbang keluar bersama tasnya.", "Abel `brow_up`; `bunyi` 1 di \"bel pulang\"; siswa keluar dua arah", "Kentut Abel = semua pulang ★", "terang mendadak", "prét kecil, bel pulang, sorak", "kosong mendadak", "kaki tidak terpotong; kentut lewat bunyi dan debu tipis saja"),
(7, "Masalahnyah, Abel Gehu belum acan sarapan power bank,", "MCU", "eye-3/4", "3/4 kiri, setinggi mata", 50, "dolly-in", (0.60, 0.56), "mata Abel", "thirds; look room kiri", "piring kosong berisi kabel charger", "kiri: siswa siap menggendong tas", "Kelas",
 "Abel lemas di meja, di depannya piring berisi kabel charger tanpa power bank. Ikon baterai 1% berkedip di bel mini kepseknya. Gehunya mengusap piring kosong.", "`PROP_PiringKabel`; `KEPSEKMINI_Abel baterai` 1% di \"power bank\"", "Sarapannya power bank ★", "siang", "bunyi baterai habis", "potong", "piring di atas y .36; gehu terlihat"),
(7, "bekoknyah jadi ngabageul.", "ECU", "macro-side", "samping, sejajar bel mini", 85, "statis", (0.36, 0.64), "bel mini Abel", "thirds; bel mini mengeras", "rambut ikal Abel", "kiri: tangan kepsek mini", "Kelas",
 "Kepsek mini mengayun bel, tapi pemukulnya macet dan bel mengeras jadi batu. Ia mengetuknya dengan kopiah: \"tok\".", "`bunyi` 0; material bel → batu di \"ngabageul\"", "Masalah: belnya macet ★", "siang", "tok batu, perut berkeruyuk", "potong", "bel ≥1/5 lebar frame"),
(8, "Beuteungnyah makin membesar,", "CU", "side-profile", "samping, setinggi perut", 65, "dolly-back", (0.47, 0.50), "perut Abel", "thirds; perut membesar ke arah kosong", "tepi meja", "kiri: meja yang terdorong", "Kelas",
 "Dari samping, perut Abel membulat seperti balon dan mendorong meja sedikit demi sedikit. Bordir toge di kaosnya ikut melar.", "`ABEL perut` 0→1; meja geser", "Perutnya seperti balon ★", "siang mulai redup", "karet melar, meja berdecit", "potong", "baju tetap tertutup rapat"),
(8, "sekelas berebut oxygen", "WS", "low-wide", "depan kelas, setinggi lantai", 24, "dolly-in", (0.50, 0.63), "Abel di tengah kelas", "center_symmetry: semua garis ke Abel", "tabung oksigen di lantai", "lingkaran kosong di sekitar Abel", "Kelas",
 "Sekelas saling tarik satu tabung oksigen besar, seperti rebutan mikrofon karaoke. Abel di tengah makin bulat.", "`PROP_TabungOksigen goyang` 1, `isi` turun; siswa tarik-menarik", "Rebutan tabung oksigen ★", "redup, sorot ke Abel", "desis, geser kursi", "potong", "Abel ≥1/4 tinggi frame"),
(8, "untuk menghirup bekok Abel Gehu.", "MS", "high-over", "dari atas 35°", 35, "dolly-in", (0.48, 0.47), "siswa bermasker", "leading lines: selang-selang menuju Abel", "selang oksigen", "tepi: lantai kelas", "Kelas",
 "Sekelas berjajar memakai masker selam, mengendus serempak seperti menikmati kopi, lalu mengangguk. Satu siswa mencatat nilai \"8,5\".", "`PROP_MaskerSelam uap`/`kembang`; siswa mengangguk; `PROP_KartuNilai`", "Baunya dinilai 8,5 ★", "redup", "tarikan napas serempak, lalu hening", "potong", "tidak ada yang pingsan atau kesakitan"),
(9, "INNAMAA SYUDUDUU!!", "ECU", "low-front", "dari bawah 25°", 24, "crash-zoom", (0.50, 0.60), "wajah kepsek mini Abel", "center_symmetry: beat reaksi", "rambut ikal Abel", "langit-langit kelas", "Kelas",
 "Kepsek mini di kepala Abel melotot ke lensa, kopiahnya terlempar. Belnya mulai berayun.", "`KEPSEKMINI mouth_open` 1; kopiah lepas", "Beat khas", "sorot dari bawah", "teriakan, kopiah", "potong keras", "mata dan mulut utuh dalam frame"),
(10, "Asep Stum pun iba melihat babatemennyah.", "MS", "eye-3/4", "3/4 kanan, setinggi mata", 50, "dolly-in", (0.30, 0.56), "mata Asep", "thirds; perut Abel mengisi kanan", "perut Abel", "kanan: perut Abel", "Kelas",
 "Musik sedih palsu. Asep berkaca-kaca, mengeluarkan baut sisa dari kantong, lalu menyuapkannya ke Abel seperti obat. Abel mengunyah, \"ting\".", "Asep `sad`; `PROP_BautBel` ke tangan Abel", "Obatnya baut sisa (setup S04 terbayar) ★", "sorot hangat dramatis", "biola sumbang, ting", "potong", "perut tidak menutup wajah Asep; baut dikunyah seperti kerupuk"),
(11, "Jule ngebangus,", "CU", "low-front", "dari bawah 10°", 65, "crash-zoom", (0.40, 0.51), "mulut Jule", "thirds; look room kanan", "bahu Asep", "kanan: Asep dan Abel", "Kelas",
 "Jule menarik napas panjang, pipinya menggembung. Kepsek mininya buru-buru memakai penutup telinga.", "Jule `whisper`→`angry`; kepsek mini tutup telinga", "Kepseknya sendiri takut Jule ★", "siang normal", "tarikan napas", "potong di kata \"Heh\"", "kepsek mini di bawah y .91"),
(11, "Heh, Ari maraneh naon-naonan.", "MLS", "low-hero", "dari bawah 12°", 35, "statis", (0.68, 0.63), "wajah Jule", "thirds; look room kiri ke Asep", "punggung Asep", "kiri: Asep dan Abel", "Kelas",
 "Jule berdiri di kursi menunjuk Asep dan Abel. Rambut mereka tertiup omelannya. Asep mulai cengengesan, Abel tersentak kaget.", "Jule `angry`; Asep `laugh` di \"naon-naonan\"; Abel kaget", "Omelannya memicu dua bel lain", "siang", "omelan bergema, angin", "potong", "telunjuk Jule tidak menutup wajahnya"),
(12, "Tiga bel bunyi bareng.", "MCU", "low-front", "dari bawah 15°", 35, "statis", (0.50, 0.68), "kepsek mini tengah", "center_symmetry: tiga kepsek mini berjajar", "tiga ubun-ubun di tepi bawah", "atas: dinding kelas", "Kelas",
 "Abel akhirnya kentut. Tiga kepsek mini berjajar membunyikan bel sekuat tenaga sambil saling melotot, berebut paling keras.", "tiga `bunyi` 1 bersamaan; `ABEL perut` 1→0", "Masuk, istirahat, dan pulang sekaligus ★", "siang", "tiga bel bertumpuk", "potong", "tiga wajah mini di atas y .55"),
(12, "Satu sekolah masuk, jajan, cama uwih.", "WS", "high-wide", "dari atas 30°", 24, "statis", (0.48, 0.56), "pintu kelas", "leading lines: tiga arus bertemu di satu pintu", "kepala siswa blur", "lantai koridor", "Koridor",
 "Tiga arus siswa (buku, gorengan, tas) bertabrakan di satu pintu dan macet jadi satu bongkahan. Di ujung koridor, kepala sekolah asli ikut terjepit.", "`CHR_students` instans, tiga arus; `CHR_KepsekAsli` terjepit; `PROP_Gorengan sebar`, `PROP_Tas_*`, buku kelas", "Masalah 2: satu sekolah macet di pintu ★", "siang", "gemuruh lari, bruk, gorengan jatuh", "potong", "tumpukan lucu, tidak ada yang terinjak"),
(13, "Kepala cekoyah mau ngeluarin ketilu anak bantangor itu,", "MCU", "low-hero", "dari bawah 12°", 50, "statis", (0.40, 0.69), "mata kepala sekolah", "thirds; look room kanan", "tiga kepsek mini berdiri di atas meja", "kanan: pintu keluar", "Ruang kepala sekolah",
 "Kepala sekolah asli, bajunya kusut dan ada gorengan di bahunya, menunjuk pintu. Tiga kepsek mini di tepi bawah frame ikut menunjuk pintu, setuju.", "`CHR_KepsekAsli` tangan menunjuk; tiga `KEPSEKMINI` menunjuk", "Trio mau dikeluarkan, kepsek mini setuju ★", "siang, tirai", "meja digebrak", "eyeline ke pintu", "wajah kepsek asli dan mini di luar pita subtitle"),
(13, "tapi di data sekolah,", "CU", "top-down", "dari atas 65°", 65, "tilt-down", (0.48, 0.60), "map data siswa", "satu titik baca", "jari kepala sekolah", "meja", "Ruang kepala sekolah",
 "Map \"DATA SISWA BERPRESTASI\" dibuka. Halaman matematika kosong, halaman olahraga kosong, lalu selembar bulu ayam melayang keluar.", "`PROP_MapData` buka; bulu ayam", "Ada bulu ayam di map", "hangat ke meja", "kertas, bulu", "match cut ke bulu", "judul map di atas y .60, x ≤ .86"),
(13, "mereka anak yang paling berprestasi dalam hal ngadu hayam,", "MS", "eye-front", "depan, setinggi mata", 35, "dolly-back", (0.45, 0.66), "wajah Asep (tengah)", "center_symmetry: foto juara", "piala raksasa", "lapangan sekolah", "Halaman sekolah",
 "Foto juara yang hidup: trio berkalung medali memegang piala. Di depannya dua ayam jago bertanding panco di meja kecil, satu memakai seragam SMP. Kepala sekolah asli ikut difoto sambil jempol.", "`CHR_Ayam_SMP` dan `CHR_Ayam_KAMPUNG` `panco`; `PROP_PialaRaksasa`, `PROP_Medali`; `CHR_KepsekAsli jempol`; kilat kamera di \"hayam\"", "Prestasinya: adu ayam (panco) ★", "siang cerah, kilat kamera", "kokok, sorak, jepret", "kilat putih kecil", "ayam hanya panco: tanpa berkelahi, luka, atau uang taruhan"),
(13, "jadinyah kepala cekoyah cucah buat mengkeluarin mereka.", "MCU", "eye-front", "depan, setinggi mata duduk", 50, "dolly-in", (0.56, 0.57), "wajah kepala sekolah", "center_symmetry: deadpan", "ayam jago di meja", "kiri-kanan: lemari piala", "Ruang kepala sekolah",
 "Kepala sekolah menatap map, menatap lemari penuh piala ayam, lalu pelan-pelan merobek surat pengeluaran. Ayam jago di meja menepuk bahunya.", "`CHR_KepsekAsli robek` 0→1; `CHR_Ayam_SMP tepuk`", "Kepala sekolah menyerah pada ayam ★", "siang", "kertas robek, kokok pelan", "potong", "ayam tidak menutup wajah kepsek"),
(14, "Al-mimhaatu laa tuhibbu yaumal-itsnain!", "CU", "side-profile", "profil kiri, setinggi mulut", 65, "statis", (0.55, 0.54), "mulut Abel", "thirds; look room kiri", "penghapus papan tulis", "kiri: penghapus", "Kelas",
 "Abel ketiduran di bangku, perutnya sudah kempis, dan mengigau. Penghapus papan tulis di meja pelan-pelan bergeser menjauh, tersinggung.", "Abel `mouth_open` ikut suku kata; `PROP_Penghapus geser` 0→1, `ngambek`", "Igauan Arab, penghapus tersinggung ★", "siang", "dengkur, penghapus berdecit", "potong", "penghapus di atas y .36"),
(15, "Pelajaran yang bisa kita petik hari ini,", "MCU", "low-hero", "dari bawah 10°, 3/4", 35, "dolly-in", (0.62, 0.63), "wajah kepala sekolah", "thirds; papan tulis di kiri", "kepala siswa blur", "kiri: papan tulis", "Kelas",
 "Kepala sekolah berdiri bijak di depan papan tulis bertuliskan \"PELAJARAN HARI INI\", mengangkat telunjuk. Trio duduk manis mencatat.", "`CHR_KepsekAsli` `nasihat` 1; `PROP_TulisanPapan`", "Moral serius, sebentar", "siang hangat", "ketukan spidol, hening kelas", "potong", "tulisan papan x .08–.55, di atas y .60"),
(15, "janganlah kamu scroll tiktok menggunakan bo'ol", "MLS", "side-profile", "samping 3/4, setinggi pinggang", 35, "dolly-in", (0.45, 0.60), "wajah kepala sekolah", "thirds; HP raksasa jadi titik kedua", "lantai kelas", "kanan: layar HP", "Kelas",
 "Kepala sekolah membelakangi HP raksasa bertampilan aplikasi video pendek. Pantatnya mengusap layar dari bawah ke atas, dan video berganti tiap usapan, tepat di kata scroll, TikTok, menggunakan, dan pantat. Di usapan terakhir ia melotot.", "`CHR_KepsekAsli duduk` .95→.28; `PROP_HP` diperbesar 12,4×, gambar `video_tiktok.png`, `geser` 0→4; cincin sentuh", "Video digulir pakai pantat ★", "siang, cahaya layar HP", "swipe tiap usapan", "arah usapan ke atas", "tokoh berpakaian lengkap, komedi gerak, tanpa close-up badan"),
(15, "karena bisa jadi disitu ada siluman mie ayam.", "CU", "eye-3/4", "sama dengan S01", 50, "dolly-in", (.50, .64), "siluman mie ayam, lalu bel", "segitiga, sama dengan S01", "tepi meja kelas gelap", "tipis di atas kepala", "Kelas",
 "HP di meja berubah hijau dan lampu kelas mati berkedip. Hantu siluman mie ayam merangkak keluar dari layar: cakar dulu, rambut mie, lalu wajah mangkok bermata merah menyala dengan mulut menganga. Ia membawa bel sekolah baru. Lampu menyala lagi, hantunya hilang, dan tiga mulut trio menggigit bel itu. Frame terakhir = frame 1.", "`CHR_HantuMie` skala .5, `menganga`, `nyala`, `goyang`; `HP portal` 1; `BEL gigit` 0→1; tiga `KEPSEKMINI` disembunyikan di potongan loop", "Hantu siluman mie ayam membawa bel baru ★ (loop)", "gelap, hijau HP, lalu siang hangat", "dengung lampu, mie basah, napas hantu, gigitan kaleng", "loop ke S01", "tanpa jumpscare: hantu naik bertahap; ia sudah keluar frame sebelum frame terakhir; posisi kepala sama dengan S01"),
]
S = [dict(zip(F, d)) for d in D]
jml = lambda x: len(x.replace("-", " ").split()) if x.startswith("Al-") else len(x.split())  # noqa: E731
t = 0.0
for i, s in enumerate(S):
    assert len(D[i]) == len(F), i
    s["id"] = f"S{i + 1:02d}"
    s["t0"] = t
    nx = f"S{i + 2:02d}"
    t = round(t + max(1.6, jml(s["vo"]) / TEMPO) + HENING.get(nx, 0), 2)
DUR = DUR_ASLI or t
if T_ASLI:
    assert len(T_ASLI) == len(S)
    for s, a in zip(S, T_ASLI): s["t0"] = a
TOTAL = round(DUR * FPS)
for i, s in enumerate(S):
    s["a"] = round(s["t0"] * FPS) + 1
    s["t1"] = S[i + 1]["t0"] if i + 1 < len(S) else DUR
    s["b"] = round(s["t1"] * FPS)

# ---------- cek
err, prev = [], 0
for i, s in enumerate(S):
    d = s["t1"] - s["t0"]
    if s["a"] != prev + 1: err.append(f"{s['id']} frame tidak bersambung")
    prev = s["b"]
    if not 1.2 <= d <= 7: err.append(f"{s['id']} durasi {d:.2f}")
    u, v = s["uv"]
    if not (.06 <= u <= .86 and .34 <= v <= .91): err.append(f"{s['id']} subjek di luar zona aman")
    if i and (s["size"], s["fam"]) == (S[i - 1]["size"], S[i - 1]["fam"]): err.append(f"{s['id']} ukuran+sudut sama dengan sebelumnya")
if prev != TOTAL: err.append("total frame")
norm = lambda x: re.sub(r"[^a-z0-9]+", " ", x.lower()).split()  # noqa: E731
nas = [r.split("|")[3] for r in (ROOT / "script_vo.md").read_text(encoding="utf8").splitlines() if re.match(r"\| \d+ \|", r)]
for n, r in enumerate(nas, 1):
    if norm(r) != norm(" ".join(s["vo"] for s in S if s["line"] == n)): err.append(f"baris {n}: teks VO tidak sama dengan naskah")
if len(nas) != max(s["line"] for s in S): err.append("jumlah baris naskah")
star = [s["t0"] for s in S if "★" in s["info"]]
gap = max((b - a, a) for a, b in zip(star, star[1:]))
dekat = sum(s["size"] in ("ECU", "CU", "MCU") for s in S) / len(S)
sed = sum(s["size"] in ("MS", "MLS") for s in S) / len(S)
stat = (f"{len(S)} shot, {DUR:.1f} dtk, rata-rata {DUR / len(S):.1f} dtk per shot; dekat {dekat:.0%}, sedang {sed:.0%}, lebar {1 - dekat - sed:.0%}; "
        f"lensa {sorted({s['lens'] for s in S})}; jeda terpanjang antar awal shot ber-★ {gap[0]:.1f} dtk (mulai dtk {gap[1]:.1f})")

# ---------- tulis
k = lambda x: f"{x:.2f}".replace(".", ",")  # noqa: E731
o = [(ROOT / "scripts/storyboard_kepala.md").read_text(encoding="utf8").replace("{STAT}", stat).replace("{TOTAL}", str(TOTAL)).rstrip(), "", "## Ringkasan shot", "",
     "| Shot | Dtk (VO) | Frame | Lama | Set | Ukuran | VO |", "|---|---|---|---|---|---|---|"]
o += [f"| {s['id']} | {k(s['t0'])}–{k(s['t1'])} | {s['a']}–{s['b']} | {k(s['t1'] - s['t0'])} | {s['set']} | {s['size']} {s['lens']}mm | {s['vo']} |" for s in S]
o += ["", "## Detail per shot", ""]
for s in S:
    o += [f"### {s['id']} · {k(s['t0'])}–{k(s['t1'])} dtk · frame {s['a']}–{s['b']} · {s['set']}", f"> {s['vo']}", ""]
    if s["id"] == "S01":
        o += ["- **Konflik frame 1:** tiga anak sudah menggigit bel sekolah, dan yang satu melakukannya sambil menangis.",
              "- **Konflik VO ≤2 dtk:** \"Jangan pernah you ngalebok bel…\""]
    o += [f"- **Kejadian:** {s['vis']}", f"- **Info baru:** {s['info']}", f"- **Aset & kontrol:** {s['ctl']}",
          f"- **Kamera:** {s['size']}, {s['angle']}, {s['lens']}mm, gerak {s['move']}. {s['subj']} di ({s['uv'][0]:.2f}; {s['uv'][1]:.2f}), {s['rule']}.",
          f"- **Kedalaman:** depan: {s['fg']}. Ruang kosong: {s['neg']}.", f"- **Cahaya:** {s['light']}. **SFX:** {s['sfx']}. **Transisi:** {s['trans']}.", f"- **QC Komposisi:** {s['qc']}.", ""]
(ROOT / "storyboard.md").write_text("\n".join(o), encoding="utf8", newline="\n")
json.dump({"fps": FPS, "timing": "vo" if T_ASLI else "estimasi", "total_frames": TOTAL, "shots": [{
    "id": s["id"], "start_frame": s["a"], "end_frame": s["b"], "narration": s["vo"], "purpose": s["info"], "new_information": s["info"], "set": s["set"], "animation": s["vis"], "controls": s["ctl"],
    "shot_size": s["size"], "angle_family": s["fam"], "angle": s["angle"], "lens_mm": s["lens"], "camera_move": s["move"], "focal_target": s["subj"], "subject_screen_pos": s["uv"],
    "composition_rule": s["rule"], "foreground": s["fg"], "negative_space": s["neg"], "camera_angle_reason": s["rule"], "camera_movement_reason": s["vis"], "lighting": s["light"], "sfx": s["sfx"],
    "transition_intent": s["trans"], "reveal_technique": "none", "qc_komposisi": s["qc"]} for s in S]}, open(ROOT / "shot_plan.json", "w", encoding="utf8", newline="\n"), ensure_ascii=False, indent=1)
sys.stdout.reconfigure(encoding="utf-8")
print(stat)
for n in range(1, len(nas) + 1):
    g = [s for s in S if s["line"] == n]
    print(f"baris {n}: {k(g[0]['t0'])}–{k(g[-1]['t1'])} ({g[0]['t0'] / DUR:.0%})")
print("GAGAL:" if err else "LOLOS", *err, sep="\n  ")
sys.exit(bool(err))
