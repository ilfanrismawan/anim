"""Sumber tunggal storyboard -> storyboard.md + shot_plan.json, lalu cek aturan. python scripts/buat_storyboard.py

Sebelum VO direkam, waktunya ESTIMASI: 2,2 kata/dtk (tempo rekaman jule-nyemil-batu-nisan, sudah termasuk jeda).
Setelah VO direkam: isi T_ASLI dengan awal tiap shot dari Whisper (27 angka) dan DUR_ASLI, lalu jalankan lagi.
"""
import json
import re
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
FPS, TEMPO = 60, 2.2
T_ASLI, DUR_ASLI = [], 0.0
HENING = {"S13": .6}  # jeda sunyi SEBELUM shot ini, masuk ke ekor shot sebelumnya
# baris naskah | vo | ukuran | keluarga sudut | sudut & tinggi | lensa | gerak | (u,v) | subjek | aturan komposisi | foreground | ruang kosong | set | kejadian | kontrol | info baru | cahaya | sfx | transisi | QC
F = "line vo size fam angle lens move uv subj rule fg neg set vis ctl info light sfx trans qc".split()
D = [
(1, "Jangan pernah you ngalebok bel cekoyah,", "CU", "eye-3/4", "setinggi mata, 3/4 kiri", 50, "dolly-in", (.50, .64), "bel di antara tiga mulut", "segitiga: Jule kiri, Asep kanan, Abel di atas", "tepi meja kelas gelap", "tipis di atas kepala", "Kelas",
 "Frame 1: Jule dan Asep SUDAH menggigit bel merah dari dua sisi, serpihannya terlempar seperti kerupuk. Abel ikut menggigit dari atas sambil menangis.", "`BEL gigit` 1→2 di \"ngalebok\"; Abel `mouth_open`, gehu menutup mata", "Tiga anak makan bel sekolah ★", "siang hangat dari jendela", "gigitan kaleng renyah, dengung bel terputus", "potong langsung", "tiga pasang mata di atas y .60; bel tidak menutup wajah Jule"),
(1, "meskipun pengen cepet uwih.", "MS", "high-over", "dari atas 50°", 35, "statis", (.36, .66), "jam dinding", "diagonal: jam di kiri atas, trio di kanan tengah", "jam dinding besar", "lantai kelas", "Kelas",
 "Dari balik jam dinding: jarumnya baru 07.05. Di bawah, trio mengunyah sambil mendongak ke jam.", "jarum jam 07.05; tiga kepala menoleh ke atas", "Baru lima menit masuk, sudah mau pulang ★", "siang, jam lebih terang", "detik jam, kunyahan", "eyeline ke atas", "angka jam terbaca, x ≤ .86"),
(2, "Jule, Asep Stum, cama Abel Gehu ngabisin bel cekoyah", "MLS", "eye-front", "depan, setinggi dada duduk", 35, "statis", (.50, .66), "wajah Asep (tengah)", "center_symmetry: deadpan, tiga anak berjajar", "ujung meja", "kiri-kanan bangku kosong", "Kelas",
 "Trio duduk berjajar, perut buncit. Di tiap nama, yang disebut bereaksi: Jule menyeka mulut, Asep mengacungkan jempol, Abel cegukan \"ting\".", "`BEL gigit` 3 (habis); reaksi di awal kata nama", "Satu bel habis bertiga ★", "siang", "seka, jempol, cegukan ting", "potong", "tiga wajah terpisah, x .12–.84"),
(2, "hingga tersisa bautnyah hungkul.", "ECU", "macro-top", "dari atas 35°", 85, "dolly-in", (.38, .62), "baut di telapak Asep", "phi", "jari Asep", "kanan: kantong Asep", "Kelas",
 "Satu baut berkilat di telapak Asep. Ia melirik kiri-kanan lalu mengantonginya.", "`PROP_BautBel`; tangan Asep ke kantong", "Baut sisa (setup, dibayar di S22)", "kilat logam", "ting, gemerincing kantong", "tutup oleh telapak", "baut ≥1/6 lebar frame"),
(3, "Keisukannyah, di kepala mereka tumbuh kepala sekolah.", "MCU", "low-hero", "dari bawah 12°", 50, "pedestal-up", (.50, .64), "wajah Jule (tengah)", "center_symmetry: pose foto kelas", "pagar gerbang blur", "atas: ruang untuk kepsek mini", "Gerbang sekolah",
 "Pagi, trio berdiri di gerbang. \"Pop, pop, pop\": kepala sekolah mini tumbuh di atas kepala satu-satu, lengkap dengan kopiah dan bel tangan, langsung melipat tangan dan melotot. Jule dan Asep bangga, Abel pucat.", "`KEPSEKMINI tumbuh` 0→1 berurutan ×3, jatuh di \"kepala sekolah\"", "Yang tumbuh kepala sekolah ★", "pagi kuning", "pop ×3, dehem galak ×3", "potong pagi", "kepsek mini selesai tumbuh tetap di bawah y .91"),
(4, "Selain itu tiap Jule ngabangus, bunyinyah bel masuk.", "MS", "eye-3/4", "3/4 kanan, setinggi mata", 50, "statis", (.34, .67), "mata Jule", "thirds; look room kanan", "bahu teman sebangku", "kanan: kelas panik", "Kelas",
 "Jule nyerocos gosip. Kepsek mini di kepalanya membunyikan bel tiap mulutnya terbuka, dan sekelas berdiri-duduk-berdiri-duduk.", "Jule `whisper`; `bunyi` 1 di \"bel\"; siswa duduk ×2", "Omongan Jule = bel masuk ★", "siang", "bel masuk ×2, geser kursi", "potong", "kepsek mini tidak keluar frame atas"),
(5, "Tiap Asep Stum keketawaan, bel istirahat.", "CU", "low-front", "dari bawah 15°", 65, "crash-zoom", (.62, .64), "mulut Asep", "thirds; look room kiri", "buku komik di tangan", "kiri: pintu kelas", "Kelas",
 "Asep membaca komik, pipi menggembung, lalu meledak tertawa. Kepsek mininya terguncang sambil membunyikan bel; di kiri, sekelas kabur ke pintu membawa uang jajan.", "Asep `laugh`; `bunyi` 1; siswa lari", "Tawa Asep = bel istirahat ★", "siang", "ting-tung istirahat, lari", "whip ke pintu", "kepsek mini utuh di bawah y .91"),
(6, "Tapi Abel Gehu hitut, bunyi bel pulang.", "FS", "eye-front", "depan, setinggi pinggang", 28, "crash-zoom", (.50, .64), "wajah Abel", "center_symmetry: ledakan dari satu titik", "tas beterbangan", "kiri-kanan: siswa kabur", "Koridor",
 "Abel menegang, matanya melebar, bunyi kecil \"prét\". Kepsek mininya menutup hidung dengan satu tangan dan membunyikan bel dengan tangan lain. Seluruh siswa terbang keluar bersama tasnya.", "Abel `brow_up`; `bunyi` 1 di \"bel pulang\"; siswa keluar dua arah", "Kentut Abel = semua pulang ★", "terang mendadak", "prét kecil, bel pulang, sorak", "kosong mendadak", "kaki tidak terpotong; kentut lewat bunyi dan debu tipis saja"),
(7, "Jadi satu sekolah patungan hui keur Abel, aya piketnyah.", "MS", "ots", "lewat bahu Abel", 35, "tilt-down", (.62, .66), "papan piket", "thirds; antrean mengarah ke papan", "bahu Abel dan gehu", "kiri: antrean siswa membawa ubi", "Koridor",
 "Papan \"PIKET UBI ABEL\": Senin rebus, Selasa goreng, Rabu bakar. Siswa antre tertib membawa ubi. Gehu Abel menatap ubi-ubi itu, merasa tersaingi.", "`PROP_PapanPiket`; `PROP_Ubi`; gehu melotot", "Memberi makan Abel ada jadwal piketnya ★", "siang", "langkah antre, ubi ditumpuk", "potong", "judul papan terbaca, x .20–.86"),
(8, "Masalahnyah, Abel kakenyangan, hitutnyah nyangkut.", "MCU", "eye-3/4", "3/4 kiri, setinggi mata", 50, "dolly-in", (.62, .66), "mata Abel", "thirds; look room kiri", "gunung kulit ubi", "kiri: siswa siap menggendong tas", "Kelas",
 "Abel mengejan, pipinya merah. Tidak ada bunyi. Kepsek mininya mengetuk-ngetuk bel yang diam, menempelkan telinga, lalu menggeleng.", "Abel `brow_up`, pipi merah; kepsek mini geleng di \"nyangkut\"", "Masalah 1: belnya macet ★", "siang", "perut berkeruyuk, ketukan bel tumpul", "potong", "gehu di atas y .40"),
(9, "Perutnyah makin gede,", "CU", "side-profile", "samping, setinggi perut", 65, "dolly-back", (.56, .60), "perut Abel", "thirds; perut membesar ke arah kosong", "tepi meja", "kiri: meja yang terdorong", "Kelas",
 "Dari samping, perut Abel membulat seperti balon dan mendorong meja sedikit demi sedikit. Kancing seragamnya bergetar.", "`ABEL perut` 0→1; meja geser", "Perutnya seperti balon ★", "siang mulai redup", "karet melar, meja berdecit", "potong", "baju tetap tertutup rapat"),
(9, "sakelas nahan napas.", "WS", "low-wide", "depan kelas, setinggi lantai", 24, "dolly-in", (.50, .60), "Abel di tengah kelas", "center_symmetry: semua garis ke Abel", "tas-tas siap di lantai", "lingkaran kosong di sekitar Abel", "Kelas",
 "Sekelas jongkok di posisi start lari, tas sudah di punggung, pipi menggembung menahan napas. Hening total.", "`CHR_students` pose start; pipi", "Semua siap pulang", "redup, sorot ke Abel", "hening, detik jam, hening 0,6 dtk", "dolly berhenti di Abel", "Abel ≥1/4 tinggi frame"),
(10, "INNAMAA SYUDUDUU!!", "ECU", "low-front", "dari bawah 25°", 24, "crash-zoom", (.50, .66), "wajah kepsek mini Abel", "center_symmetry: beat reaksi", "rambut ikal Abel", "langit-langit kelas", "Kelas",
 "Kepsek mini di kepala Abel melotot ke lensa, kopiahnya terlempar. Belnya mulai berayun.", "`KEPSEKMINI mouth_open` 1; kopiah lepas", "Beat khas", "sorot dari bawah", "teriakan, kopiah", "potong keras", "mata dan mulut utuh dalam frame"),
(11, "Ternyata cuma Asep, keketawaan ngeliat perut Abel.", "MS", "eye-3/4", "3/4 kanan, setinggi mata", 35, "whip-pan", (.36, .66), "wajah Asep", "thirds; perut Abel mengisi kanan", "perut Abel", "kanan: perut Abel", "Kelas",
 "Bukan Abel. Asep terpingkal menunjuk perut Abel, dan bel istirahat yang berbunyi. Separuh kelas yang sudah lari berbelok ke kantin.", "Asep `laugh`; `bunyi` Asep 1; siswa berbelok", "Belnya salah: malah istirahat ★", "siang normal", "bel istirahat, rem sepatu", "potong", "perut tidak menutup wajah Asep"),
(12, "Jule ngabangus nyarekan Asep,", "MLS", "low-hero", "dari bawah 12°", 35, "dolly-in", (.60, .66), "wajah Jule", "thirds; look room kiri ke Asep", "punggung Asep", "kiri: siswa kebingungan", "Kelas",
 "Jule berdiri di kursi, mengomel sambil menunjuk Asep. Kepsek mininya membunyikan bel masuk mengikuti tiap kata. Yang sudah keluar berlari masuk lagi.", "Jule `angry`; `bunyi` Jule 1", "Dimarahi pun jadi bel masuk ★", "siang", "omelan, bel masuk beruntun", "eyeline ke Abel", "telunjuk Jule tidak menutup wajahnya"),
(12, "Abel kaget, terus hitut.", "CU", "eye-front", "depan, setinggi mata", 50, "crash-zoom", (.50, .66), "wajah Abel", "center_symmetry: deadpan", "gehu di bawah dagu", "kiri-kanan gelap tipis", "Kelas",
 "Abel tersentak, diam satu ketukan, lalu wajahnya lega sekali. Rambut ikalnya terangkat angin dari bawah.", "Abel `brow_up`→`smile`; `ABEL perut` 1→0; rambut tertiup", "Akhirnya keluar ★", "siang", "diam sekejap, kentut panjang, bel pulang", "potong", "gehu di atas y .36"),
(13, "Tiga bel bunyi bareng.", "MCU", "low-front", "dari bawah 15°", 35, "statis", (.50, .68), "kepsek mini tengah", "center_symmetry: tiga kepsek mini berjajar", "tiga ubun-ubun di tepi bawah", "atas: dinding kelas", "Kelas",
 "Tiga kepsek mini berjajar membunyikan bel sekuat tenaga sambil saling melotot, berebut paling keras.", "tiga `bunyi` 1 bersamaan", "Masuk, istirahat, dan pulang sekaligus ★", "siang", "tiga bel bertumpuk", "potong", "tiga wajah mini di atas y .55"),
(13, "Satu sekolah masuk, jajan, cama uwih, lewat panto nu sarua.", "WS", "high-wide", "dari atas 30°", 24, "statis", (.44, .62), "pintu kelas", "leading lines: tiga arus bertemu di satu pintu", "kepala siswa blur", "lantai koridor", "Koridor",
 "Tiga arus siswa (buku, gorengan, tas) bertabrakan di satu pintu dan macet jadi satu bongkahan. Di ujung koridor, kepala sekolah asli ikut terjepit.", "`CHR_students` instans, tiga arus; `CHR_teacher` terjepit", "Masalah 2: satu sekolah macet di pintu ★", "siang", "gemuruh lari, bruk, gorengan jatuh", "potong", "tumpukan lucu, tidak ada yang terinjak"),
(14, "Kepala sekolah mau ngeluarin mereka,", "MCU", "low-hero", "dari bawah 12°", 50, "statis", (.36, .67), "mata kepala sekolah", "thirds; look room kanan", "tiga kepsek mini di tepi bawah", "kanan: pintu keluar", "Ruang kepala sekolah",
 "Kepala sekolah asli, bajunya kusut dan ada gorengan di bahunya, menunjuk pintu. Tiga kepsek mini di tepi bawah frame ikut menunjuk pintu, setuju.", "`CHR_teacher` tangan menunjuk; tiga `KEPSEKMINI` menunjuk", "Trio mau dikeluarkan, kepsek mini setuju ★", "siang, tirai", "meja digebrak", "eyeline ke pintu", "wajah kepsek asli dan mini di luar pita subtitle"),
(14, "tapi di data sekolah, statusnyah udah inventaris, sesudah sapu.", "CU", "top-down", "dari atas 65°", 65, "tilt-down", (.46, .66), "baris daftar inventaris", "satu titik baca, baris bergeser ke titik yang sama", "jari kepala sekolah", "meja", "Ruang kepala sekolah",
 "Buku \"DAFTAR INVENTARIS\": 41 Proyektor, 42 Sapu, 43 Jule, 44 Asep, 45 Abel (kondisi: berisik). Di \"sapu\" jari berhenti, lalu cap \"MILIK SEKOLAH\" jatuh.", "`PROP_BukuInventaris`; `cap` 0→1 di \"sapu\"", "Urutan mereka di bawah sapu ★", "hangat ke meja", "kertas, cap (di \"sapu\")", "potong di cap", "angka 42–45 di atas y .36, x ≤ .86"),
(15, "Kata Asep, tenang, ku aing.", "MCU", "eye-3/4", "3/4 kanan, setinggi mata", 50, "dolly-in", (.34, .67), "mata Asep", "thirds; look room kanan ke Abel", "obeng di tepi bawah", "kanan: Abel dan Jule mundur", "Kelas",
 "Asep merapikan rambut, mengeluarkan obeng dari telinga dan baut dari kantong. Di \"ku aing\" semua orang di belakangnya mundur selangkah.", "Asep `idle`→tangan naik; `PROP_Obeng`, `PROP_BautBel`; siswa mundur", "Semua mundur kalau Asep turun tangan ★", "siang", "obeng berputar, langkah mundur serempak", "potong", "obeng tidak menutup mata"),
(15, "Baut sisa tadi dipasang ke Abel.", "ECU", "macro-side", "samping, sejajar bel mini", 85, "dolly-in", (.60, .66), "baut di bel mini", "thirds; putaran obeng dari kiri", "tangan Asep", "kiri: arah obeng", "Kelas",
 "Baut masuk ke BEL MINI yang dipegang kepsek mini Abel (bukan ke badan Abel). Putaran terakhir: klik. Kepsek mini mengayunkan belnya, tidak ada bunyi.", "`KEPSEKMINI_Abel baut` 0→1; obeng putar", "Baut sisa terpakai (setup S04 terbayar)", "kilat logam", "sekrup, klik (di \"Abel\")", "match cut lingkaran bel", "baut masuk ke logam, jelas bukan ke badan"),
(16, "Abel langsung tenang, terus molor.", "MCU", "eye-front", "depan, setinggi mata duduk", 35, "statis", (.50, .66), "wajah Abel", "center_symmetry: deadpan", "tumpukan ubi", "kiri-kanan: siswa penyuap ubi", "Kelas",
 "Ubi disodorkan dari dua sisi. Abel tersenyum damai, lalu tidur sambil duduk, gehunya tetap tegak. Kepsek mininya ikut terkantuk.", "Abel `smile` 1, `blink` 1; kepsek mini menunduk", "Ubi pun tidak mempan ★", "siang", "ubi jatuh, lalu dengkur", "potong", "gehu tegak di atas y .36"),
(17, "Al-mimhaatu laa tuhibbu yaumal-itsnain!", "CU", "side-profile", "profil kiri, setinggi mulut", 65, "statis", (.60, .65), "mulut Abel", "thirds; look room kiri", "penghapus papan tulis", "kiri: penghapus", "Kelas",
 "Abel mengigau dengan mata tertutup. Penghapus papan tulis di meja pelan-pelan bergeser menjauh, tersinggung.", "Abel `mouth_open` ikut suku kata; penghapus geser", "Igauan Arab, penghapus tersinggung ★", "siang", "dengkur, kapur berdecit", "potong", "penghapus di atas y .36"),
(18, "Sekarang Abel teu bisa hitut deui, jadi bel pulang nggak pernah bunyi.", "MLS", "rear-3/4", "dari belakang kelas, setinggi mata duduk", 28, "dolly-back", (.38, .64), "Abel tidur", "leading lines: deretan bangku ke Abel", "kepala siswa lesu", "kanan: jendela", "Kelas",
 "Selang waktu: cahaya jendela siang, malam, siang, malam. Siswa makin lesu, ubi menumpuk, jarum jam mentok dan bergetar di jam pulang.", "`CTRL_Class daylight` 1→0→1→0; jarum jam bergetar", "Satu sekolah terjebak ★", "siang-malam bergantian", "detik jam macet, jangkrik, ayam", "potong", "jam di atas y .70, x ≤ .84"),
(19, "Pelajaran dari kisah ini masih berlangsung,", "MCU", "low-hero", "dari bawah 10°, 3/4", 35, "dolly-in", (.64, .67), "wajah kepala sekolah", "thirds; papan tulis di kiri", "kepala siswa berjanggut kapur", "kiri: papan tulis", "Kelas",
 "Kepala sekolah masih mengajar sambil menguap. Papan tulis: \"JAM PELAJARAN KE-4.012\". Siswa sudah berjanggut kapur dan bersarang laba-laba.", "`CHR_teacher`; tulisan papan; janggut kapur di siswa", "Moralnya belum selesai karena belum bel ★", "neon malam", "kapur, menguap, jangkrik", "potong", "tulisan papan x .08–.55, di atas y .60"),
(19, "soalnyah belum aya yang boleh pulang.", "CU", "eye-3/4", "sama dengan S01", 50, "dolly-in", (.50, .64), "bel kedua di antara tiga mulut", "segitiga, sama dengan S01", "tepi meja kelas gelap", "tipis di atas kepala", "Kelas",
 "Jule mengangkat bel cadangan dari gudang, matanya berbinar. Asep membuka mulut, Abel disuapi sambil tidur. Frame terakhir = frame 1.", "`BEL gigit` 0→1; tiga `KEPSEKMINI` disembunyikan di potongan loop", "Solusinya: nyemil bel lagi ★ (loop)", "siang hangat", "gigitan kaleng", "loop ke S01", "posisi tiga kepala sama dengan S01"),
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
     "| Shot | Dtk (estimasi) | Frame | Lama | Set | Ukuran | VO |", "|---|---|---|---|---|---|---|"]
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
