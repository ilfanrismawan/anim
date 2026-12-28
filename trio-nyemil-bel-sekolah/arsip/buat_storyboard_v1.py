"""Sumber tunggal storyboard -> storyboard.md + shot_plan.json, lalu cek aturan. python scripts/buat_storyboard.py

Sebelum VO direkam, waktunya ESTIMASI: 2,2 kata/dtk (tempo rekaman jule-nyemil-batu-nisan, sudah termasuk jeda).
Setelah VO direkam: isi T_ASLI dengan awal tiap shot dari Whisper (26 angka) dan DUR_ASLI, lalu jalankan lagi.
"""
import json
import re
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
FPS, TEMPO = 60, 2.2
T_ASLI, DUR_ASLI = [], 0.0
HENING = {"S14": .6}  # jeda sunyi SEBELUM shot ini, masuk ke ekor shot sebelumnya
# baris naskah | vo | ukuran | keluarga sudut | sudut & tinggi | lensa | gerak | (u,v) | subjek | aturan komposisi | foreground | ruang kosong | set | kejadian | kontrol | info baru | cahaya | sfx | transisi | QC
F = "line vo size fam angle lens move uv subj rule fg neg set vis ctl info light sfx trans qc".split()
D = [
(1, "Jangan pernah maneh nyemilin bel sekolah,", "CU", "eye-3/4", "setinggi mata, 3/4 kiri", 50, "dolly-in", (.50, .64), "bel di antara tiga mulut", "segitiga: Jule kiri, Asep kanan, Abel di atas", "tepi meja kelas gelap", "tipis di atas kepala", "Kelas",
 "Frame 1: Jule dan Asep SUDAH menggigit bel merah dari dua sisi, serpihannya terlempar seperti kerupuk. Abel ikut menggigit dari atas sambil menangis.", "`BEL gigit` 1→2 di \"nyemilin\"; Abel `mouth_open`, gehu menutup mata", "Tiga anak makan bel sekolah ★", "siang hangat dari jendela", "gigitan kaleng renyah, dengung bel terputus", "potong langsung", "tiga pasang mata di atas y .60; bel tidak menutup wajah Jule"),
(1, "meskipun pengen cepet pulang.", "MS", "high-over", "dari atas 50°", 35, "statis", (.36, .66), "jam dinding", "diagonal: jam di kiri atas, trio di kanan tengah", "jam dinding besar", "lantai kelas", "Kelas",
 "Dari balik jam dinding: jarumnya baru 07.05. Di bawah, trio mengunyah sambil mendongak ke jam.", "jarum jam 07.05; tiga kepala menoleh ke atas", "Baru lima menit masuk, sudah mau pulang ★", "siang, jam lebih terang", "detik jam, kunyahan", "eyeline ke atas", "angka jam terbaca, x ≤ .86"),
(2, "Jule, Asep, sama Abel ngabisin satu,", "MLS", "eye-front", "depan, setinggi dada duduk", 35, "statis", (.50, .66), "wajah Asep (tengah)", "center_symmetry: deadpan, tiga anak berjajar", "ujung meja", "kiri-kanan bangku kosong", "Kelas",
 "Trio duduk berjajar, perut buncit. Di tiap nama, yang disebut bereaksi: Jule menyeka mulut, Asep mengacungkan jempol, Abel cegukan \"ting\".", "`BEL gigit` 3 (habis); reaksi di awal kata nama", "Satu bel habis bertiga ★", "siang", "seka, jempol, cegukan ting", "potong", "tiga wajah terpisah, x .12–.84"),
(2, "sisa bautnyah doang.", "ECU", "macro-top", "dari atas 35°", 85, "dolly-in", (.38, .62), "baut di telapak Asep", "phi", "jari Asep", "kanan: kantong Asep", "Kelas",
 "Satu baut berkilat di telapak Asep. Ia melirik kiri-kanan lalu mengantonginya.", "`PROP_BautBel`; tangan Asep ke kantong", "Baut sisa (setup, dibayar di S21)", "kilat logam", "ting, gemerincing kantong", "tutup oleh telapak", "baut ≥1/6 lebar frame"),
(3, "Keisukannyah, di kepala mereka tumbuh bel.", "MCU", "low-hero", "dari bawah 12°", 50, "pedestal-up", (.50, .66), "wajah Jule (tengah)", "center_symmetry: pose foto kelas", "pagar gerbang blur", "atas: ruang untuk bel tumbuh", "Gerbang sekolah",
 "Pagi, trio berdiri di gerbang. \"Pop, pop, pop\": kubah bel merah tumbuh di atas kepala satu-satu. Jule dan Asep menoleh bangga, Abel meraba kepalanya, mulai pucat.", "`BELKEPALA tumbuh` 0→1 berurutan ×3", "Kepala mereka jadi bel ★", "pagi kuning", "pop ×3, ting kecil", "potong pagi", "bel selesai tumbuh tetap di bawah y .91"),
(4, "Tiap Jule ngomong, bunyinyah bel masuk.", "MCU", "eye-3/4", "3/4 kanan, setinggi mata", 65, "statis", (.34, .67), "mata Jule", "thirds; look room kanan", "bahu teman sebangku", "kanan: kelas panik", "Kelas",
 "Jule membuka mulut mau gosip, kubahnya berdering. Di belakang, sekelas buru-buru duduk rapi. Ia coba lagi, sekelas berdiri-duduk lagi.", "Jule `whisper`; `bunyi` 1 di \"bel\"; siswa duduk ×2", "Omongan Jule = bel masuk ★", "siang", "bel masuk panjang ×2, geser kursi", "potong", "kubah tidak keluar frame atas"),
(4, "Jadi sakelas patungan kerupuk, ambeh Jule ngunyah terus.", "MS", "high-over", "dari atas 40°", 35, "dolly-back", (.52, .64), "wajah Jule", "leading lines: tangan-tangan menuju Jule", "tangan-tangan membawa kerupuk", "meja penuh kerupuk", "Kelas",
 "Tangan dari semua arah menyodorkan kerupuk kaleng. Jule mengunyah bahagia, meja sudah jadi gunung kerupuk.", "`PROP_Kerupuk` ×30; `CHR_students` tangan", "Sekelas iuran demi Jule diam ★", "siang", "kriuk beruntun", "potong", "wajah Jule bebas dari kerupuk"),
(5, "Tiap Asep ketawa, bel istirahat.", "CU", "low-front", "dari bawah 15°", 65, "crash-zoom", (.62, .66), "mulut Asep", "thirds; look room kiri", "buku komik di tangan", "kiri: pintu kelas", "Kelas",
 "Asep membaca komik, menahan tawa, pipi menggembung, lalu meledak. Kubahnya berdering riang.", "Asep `laugh`; `bunyi` 1", "Tawa Asep = bel istirahat ★", "siang", "ting-tung istirahat", "whip ke pintu", "kubah utuh di bawah y .91"),
(5, "Kantin langsung kek siga war tiket.", "WS", "high-wide", "dari atas 30°", 24, "truck", (.40, .60), "ibu kantin", "thirds; kerumunan jadi garis ke loket", "kepala siswa blur", "atas: papan antrean", "Kantin",
 "Dalam sekejap kantin penuh. Papan digital: \"ANTREAN ANDA: 48.213\". Ibu kantin mengangkat centong seperti petugas konser.", "`SET_Kantin`; papan antrean; siswa instans", "Antre gorengan nomor 48.213 ★", "terik, tenda berwarna", "gemuruh lari, teriakan", "gerak kiri ke kanan", "angka papan di atas y .72, x ≤ .84"),
(6, "Tapi yang paling dicari Abel.", "MCU", "eye-3/4", "3/4 kiri, setinggi mata", 50, "dolly-in", (.64, .67), "mata Abel", "thirds; look room kiri", "punggung-punggung siswa", "kiri: sosok-sosok menengok", "Koridor",
 "Kerumunan membelah. Abel berdiri sendirian memegang gehu, puluhan kepala menoleh kepadanya serempak sambil tersenyum.", "Abel `look_x` kiri-kanan, `brow_up`; gehu melotot", "Semua orang butuh Abel", "koridor lebih gelap, sorot ke Abel", "sepatu berhenti serempak", "potong", "gehu di atas y .40"),
(6, "Tiap ngajerit, bel pulang.", "FS", "eye-front", "depan, setinggi pinggang", 28, "crash-zoom", (.50, .66), "wajah Abel", "center_symmetry: ledakan dari satu titik", "tas beterbangan", "kiri-kanan: siswa kabur", "Koridor",
 "Balon kecil meletus. Abel menjerit, kubahnya meraung, seluruh siswa terbang keluar bersama tasnya. Koridor kosong, Abel masih menjerit.", "Abel `mouth_open` 1; `bunyi` 1; siswa keluar dua arah", "Jeritan Abel = semua pulang ★", "terang mendadak", "balon, jeritan jadi bel pulang", "kosong mendadak", "kaki tidak terpotong; wajah di atas y .55"),
(7, "Jadi satu sekolah gantian nyingsieunin Abel, aya piketnyah.", "MS", "ots", "lewat bahu Abel", 35, "tilt-down", (.62, .66), "papan piket", "thirds; antrean mengarah ke papan", "bahu Abel dan gehu", "kiri: antrean siswa", "Koridor",
 "Papan \"PIKET NYINGSIEUNIN ABEL\": Senin topeng, Selasa balon, Rabu ulangan dadakan. Di sebelahnya siswa antre tertib membawa kertas \"ULANGAN DADAKAN\". Abel melihat kertas itu dan menjerit lagi.", "`PROP_PapanPiket`; kertas ulangan; `bunyi` 1", "Menakuti Abel ada jadwal piketnya ★", "siang", "spidol, langkah antre, jerit", "gelap ke malam", "judul papan terbaca, x .20–.86"),
(8, "Jam dua malam, sekolah kosong, bel pulang bunyi sorangan.", "WS", "low-wide", "ujung koridor, setinggi lutut", 24, "dolly-in", (.50, .58), "pintu di ujung koridor", "center_symmetry: lorong tanpa jalan keluar", "kursi terbalik gelap", "gelap di kiri-kanan", "Koridor",
 "Koridor gelap, daun kering bergeser. Di \"bel\" bunyi bel pulang pecah dari ujung lorong. Pintu di ujung bergetar, cahaya tipis di bawahnya. Lalu hening.", "lampu koridor 0; `emisi` celah pintu; getar pintu", "Bel bunyi di sekolah kosong", "biru gelap, celah pintu hijau", "jangkrik berhenti, bel pulang menggema, hening 0,6 dtk", "dolly berhenti di pintu", "pintu ≥1/5 tinggi frame; tanpa jumpscare"),
(9, "INNAMAA SYUDUDUU!!", "ECU", "low-front", "dari bawah 25°", 24, "crash-zoom", (.50, .66), "wajah Pak Wowo", "center_symmetry: beat reaksi", "senter menyorot dagu", "gelap", "Koridor",
 "Pak Wowo yang sedang ronda melotot ke lensa, senter jatuh dari tangannya.", "`WOWO mouth_open` 1, `galak` 1; senter", "Beat khas", "senter dari bawah", "teriakan, senter jatuh", "potong keras", "kumis dan mata utuh dalam frame"),
(10, "Ternyata Abel ketiduran di WC, kaget ngeliat kaca.", "MS", "eye-3/4", "3/4 lewat cermin", 35, "statis", (.35, .67), "wajah Abel", "frame within a frame: cermin WC", "keran dan wastafel", "kanan: pantulan Abel", "WC sekolah",
 "Lampu menyala: Abel dengan bekas ubin di pipi menjerit ke pantulannya. Pantulannya menjerit balik. Gehunya menepuk jidat.", "Abel `mouth_open` 1; `bunyi` 1; gehu `wave`; cermin = Abel kedua", "Yang bikin takut Abel: Abel ★", "neon hijau, mendadak terang", "klik lampu, jeritan dobel, bel", "potong", "dua wajah tidak bertumpuk"),
(11, "Satu kampung kebangun, terus pulang.", "FS", "high-wide", "dari atas 25°, 3/4", 28, "truck", (.40, .64), "Indung", "thirds; lead room kanan", "pagar gelap", "kanan: gang", "Kampung malam",
 "Lampu rumah menyala beruntun. Indung, Bapak, dan tetangga berpiyama keluar menggendong guling dan tas, berbaris rapi di gang.", "`ENV_Luar lampu` beruntun; `CHR_indung`, `CHR_bapak`", "Satu kampung taat bel pulang ★", "bulan biru, jendela kuning", "saklar beruntun, sandal", "gerak kiri ke kanan", "Indung ≥1/4 tinggi frame"),
(11, "Padahal lagi di rumah.", "MLS", "eye-front", "depan rumah, setinggi dada", 50, "statis", (.50, .66), "Indung di pintu", "center_symmetry: deadpan", "keset", "kiri-kanan dinding", "Kampung malam",
 "Barisan memutar satu kali, lalu masuk lagi ke rumah yang sama. Indung berhenti di pintu, menatap kamera, menutup pintu.", "`CHR_indung` masuk; pintu tutup", "Pulang dari rumah ke rumah ★", "lampu teras", "pintu tertutup pelan", "pintu menutup gambar", "wajah Indung tidak tertutup kusen"),
(12, "Kepala sekolah mau ngeluarin mereka,", "MCU", "low-hero", "dari bawah 12°", 50, "statis", (.36, .67), "mata kepala sekolah", "thirds; look room kanan", "tiga kubah bel di tepi bawah", "kanan: pintu keluar", "Ruang kepala sekolah",
 "Kepala sekolah menunjuk pintu dengan tegas. Tiga kubah bel di tepi bawah frame ikut menoleh ke pintu.", "`CHR_teacher` tangan menunjuk; tiga `BELKEPALA` putar", "Trio mau dikeluarkan", "siang, tirai", "meja digebrak", "eyeline ke pintu", "kubah boleh masuk pita subtitle, wajah tidak"),
(12, "tapi di data sekolah, statusnyah udah inventaris, sesudah sapu.", "CU", "top-down", "dari atas 65°", 65, "tilt-down", (.46, .66), "baris daftar inventaris", "satu titik baca, baris bergeser ke titik yang sama", "jari kepala sekolah", "meja", "Ruang kepala sekolah",
 "Buku \"DAFTAR INVENTARIS\": 41 Proyektor, 42 Sapu, 43 Jule, 44 Asep, 45 Abel (kondisi: berisik). Di \"sapu\" jari berhenti, lalu cap \"MILIK SEKOLAH\" jatuh.", "`PROP_BukuInventaris`; `cap` 0→1 di \"sapu\"", "Urutan mereka di bawah sapu ★", "hangat ke meja", "kertas, cap (di \"sapu\")", "potong di cap", "angka 42–45 di atas y .36, x ≤ .86"),
(13, "Kata Asep, tenang, ku aing.", "MCU", "eye-3/4", "3/4 kanan, setinggi mata", 50, "dolly-in", (.34, .67), "mata Asep", "thirds; look room kanan ke Abel", "obeng di tepi bawah", "kanan: Abel dan Jule mundur", "Kelas",
 "Asep merapikan rambut, mengeluarkan obeng dari telinga dan baut dari kantong. Di \"ku aing\" semua orang di belakangnya mundur selangkah.", "Asep `idle`→tangan naik; `PROP_Obeng`, `PROP_BautBel`; siswa mundur", "Semua mundur kalau Asep turun tangan ★", "siang", "obeng berputar, langkah mundur serempak", "potong", "obeng tidak menutup mata"),
(13, "Baut sisa tadi dipasang ke Abel.", "ECU", "macro-side", "samping, sejajar kubah", 85, "dolly-in", (.60, .66), "baut di kubah bel", "thirds; putaran obeng dari kiri", "tangan Asep", "kiri: arah obeng", "Kelas",
 "Baut masuk ke lubang kosong di KUBAH BEL Abel (bukan di kulit). Putaran terakhir: klik. Mata Abel berhenti bergetar.", "`BELKEPALA_Abel baut` 0→1; obeng putar", "Baut sisa terpakai (setup S04 terbayar)", "kilat logam", "sekrup, klik (di \"Abel\")", "match cut lingkaran kubah", "baut masuk ke logam, jelas bukan ke kepala"),
(14, "Abel langsung tenang, terus molor.", "MCU", "eye-front", "depan, setinggi mata duduk", 35, "statis", (.50, .66), "wajah Abel", "center_symmetry: deadpan", "topeng dan balon di lantai", "kiri-kanan: penakut gagal", "Kelas",
 "Topeng, balon, dan kertas ulangan disodorkan sekaligus. Abel tersenyum damai, lalu tidur sambil duduk, gehunya tetap tegak.", "Abel `smile` 1, `blink` 1; balon meletus tanpa reaksi", "Abel tidak bisa takut lagi ★", "siang", "balon, terompet, lalu dengkur", "potong", "gehu tegak di atas y .36"),
(15, "Al-mimhaatu laa tuhibbu yaumal-itsnain!", "CU", "side-profile", "profil kiri, setinggi mulut", 65, "statis", (.60, .65), "mulut Abel", "thirds; look room kiri", "penghapus papan tulis", "kiri: penghapus", "Kelas",
 "Abel mengigau dengan mata tertutup. Penghapus papan tulis di meja pelan-pelan bergeser menjauh, tersinggung.", "Abel `mouth_open` ikut suku kata; penghapus geser", "Igauan Arab, penghapus tersinggung ★", "siang", "dengkur, kapur berdecit", "potong", "penghapus di atas y .36"),
(16, "Sekarang Abel teu bisa sieun deui, jadi bel pulang nggak pernah bunyi.", "MLS", "rear-3/4", "dari belakang kelas, setinggi mata duduk", 28, "dolly-back", (.38, .64), "Abel tidur", "leading lines: deretan bangku ke Abel", "kepala siswa lesu", "kanan: jendela", "Kelas",
 "Selang waktu: cahaya jendela siang, malam, siang, malam. Siswa makin lesu, kerupuk menumpuk, jarum jam mentok dan bergetar di jam pulang.", "`CTRL_Class daylight` 1→0→1→0; jarum jam bergetar", "Satu sekolah terjebak ★", "siang-malam bergantian", "detik jam macet, jangkrik, ayam", "potong", "jam di atas y .70, x ≤ .84"),
(17, "Pelajaran dari kisah ini masih berlangsung, soalnyah belum aya yang boleh pulang.", "MCU", "low-hero", "dari bawah 10°, 3/4", 35, "dolly-in", (.64, .67), "wajah kepala sekolah", "thirds; papan tulis di kiri", "kepala siswa berjanggut kapur", "kiri: papan tulis", "Kelas",
 "Kepala sekolah masih mengajar sambil menguap. Papan tulis: \"JAM PELAJARAN KE-4.012\". Siswa sudah berjanggut kapur dan bersarang laba-laba.", "`CHR_teacher`; tulisan papan; janggut kapur di siswa", "Moralnya belum selesai karena belum bel ★", "neon malam", "kapur, menguap, jangkrik", "potong", "tulisan papan x .08–.55, di atas y .60"),
(18, "Besok aing bahas naon lagih?", "CU", "eye-3/4", "sama dengan S01", 50, "dolly-in", (.50, .64), "bel kedua di antara tiga mulut", "segitiga, sama dengan S01", "tepi meja kelas gelap", "tipis di atas kepala", "Kelas",
 "Jule mengangkat bel cadangan dari gudang, matanya berbinar. Asep membuka mulut, Abel disuapi sambil tidur. Frame terakhir = frame 1.", "`BEL gigit` 0→1; tiga `BELKEPALA` disembunyikan di potongan loop", "Solusinya: nyemil bel lagi ★ (loop)", "siang hangat", "gigitan kaleng", "loop ke S01", "posisi tiga kepala sama dengan S01"),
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
              "- **Konflik VO ≤2 dtk:** \"Jangan pernah maneh nyemilin bel…\""]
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
