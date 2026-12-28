"""Storyboard disket-btk: python video/disket-btk/scripts/buat_storyboard.py
Menulis storyboard.md dan shot_timing.json dari satu daftar shot, lalu memeriksa waktu dan variasi kamera."""
import json
from pathlib import Path
A = Path(__file__).resolve().parents[1]
FPS, DUR = 60, 89.808938
# mulai, VO, visual, ukuran, sudut, gerak, lensa, posisi subjek, aturan + ruang, QC komposisi
S = [
(0, "You di-chat sama pembunuh.", "**Konflik frame 1:** kamar gelap tahun sekarang. HP di tangan maneh sudah menyala, chat dari nomor tak dikenal dengan ikon file. Alis maneh sudah naik, badan mundur dari layar", "MCU", "eye level 3/4", "dolly-in pelan", 50, "mata (0,333; 0,667)", "thirds; HP di (0,62; 0,45), ruang gelap di kanan", "isi chat tidak perlu terbaca, jadi tidak menjadi teks hook"),
(1.80, "Isinyah: JUJUR kalau aing kirim file, bakal ketahuan nteu?", "Layar HP: gelembung \"JUJUR.\" muncul di 2,9 dtk, lalu \"Kalau aku kirim file, bakal ketahuan nggak?\" di 4,0 dtk. Titik-titik mengetik berhenti", "ECU", "POV", "terkunci", 100, "gelembung (0,45; 0,62)", "center_symmetry: layar harus terbaca; tepi jempol di foreground", "gelembung di y 0,45–0,75, bersih dari pita subtitle"),
(6.50, "INNAMMAA SYUDUDUU!!", "Maneh terlonjak, HP lepas dari tangan dan jatuh telungkup ke kasur. Cahaya layar padam dari wajahnya", "CU", "low angle", "handheld kecil", 35, "mata (0,667; 0,667)", "thirds; ruang gelap di kiri", "reaksi maneh saja, tanpa sosok atau jumpscare"),
(8.80, "Ini kasus nyata.", "**Match cut:** HP telungkup di kasur berubah jadi surat terlipat di meja kantor polisi tahun 2005. Lampu meja hangat menyala", "ECU", "top-down", "terkunci", 85, "surat (0,40; 0,60)", "thirds; posisi surat = posisi HP di akhir S03", "tepi surat miring 10°, tidak sejajar tepi frame"),
(10.40, "Sepuluh orang jadi korbannya.", "Sepuluh map kasus tertutup di papan gabus, tanpa foto dan tanpa nama. Lampu menyapu pelan melewatinya", "MS", "samping 30°", "truk lateral", 35, "map terdekat (0,333; 0,64)", "leading lines: deret map menuju kanan atas", "sepuluh map terhitung di akhir gerak; tidak ada wajah korban"),
(12.25, "Puluhan tahun dia teu ketangkep.", "Tumpukan arsip berdebu; makin ke bawah kertasnya makin kuning. Satu map baru dijatuhkan di puncak", "CU", "low angle", "pedestal naik", 65, "map teratas (0,62; 0,68)", "diagonal; lampu bokeh di latar", "puncak tumpukan berjarak dari tepi atas"),
(14.10, "You diharusin nyaho siapaha dia, sebelum ada korban lagi.", "Maneh, sekarang berjaket polisi generik, berdiri di depan papan. Di tengah papan ada siluet kosong. Maneh menempelkan surat di bawahnya", "MLS", "OTS belakang", "dolly-in pelan", 35, "siluet (0,64; 0,68); bahu maneh kiri", "thirds; bahu maneh jadi foreground", "potongan di tengah paha; siluet tanpa ciri wajah pelaku asli"),
(18.05, "Ath-thaabi'atu laa tasyrabul-qahwah.", "Printer tua bergetar sendiri di sudut kantor, di sebelah secangkir kopi yang masih penuh. Tidak ada orang", "MS", "frontal", "terkunci", 50, "printer (0,50; 0,50)", "center_symmetry: deadpan; atas kosong untuk kartu Arab", "y 0,70–0,80 bersih untuk kartu Arab"),
(20.80, "Suratnya hampir hilang. si Dia menaruhnya di kotak sereal,", "Malam: tangan bersarung menyelipkan surat ke kotak sereal polos, lalu menaruhnya di bak truk pikap", "CU", "high angle", "ikut objek", 65, "kotak (0,38; 0,62)", "thirds; tepi bak truk di foreground", "hanya tangan dan lengan; pergelangan tidak terpotong tepi"),
(24.50, "terus dibuang orang karena dikira iseng.", "Siang: pegawai toko melihat kotak itu, mengangkat bahu, dan melemparnya ke tong sampah", "FS", "eye level 3/4", "terkunci", 35, "pegawai (0,333; 0,60); tong (0,70; 0,42)", "diagonal: tangan → lintasan kotak → tong", "toko tanpa merek; wajah tetap di atas pita subtitle"),
(26.80, "Jadi maneh bongkar tempat sampah, nepi ka suratnyah ketemu.", "Dari dalam tong: tutup terbuka, wajah maneh muncul, tangan menyibak kertas. Di 29,4 dtk surat terangkat ke cahaya", "MCU", "low angle", "terkunci", 24, "mata (0,42; 0,70)", "frame within a frame: bibir tong", "kertas foreground tidak menutupi mata; surat berhenti di (0,62; 0,55)"),
(30.30, "Terus you teh ngecek weh CCTV toko.", "Ruang gelap. Maneh duduk di depan monitor tabung, memutar kenop. Cahaya abu-abu di wajahnya", "MS", "samping 30°", "truk lateral", 50, "mata (0,333; 0,667); monitor kanan", "thirds; look room ke monitor", "garis 180°: maneh kiri, layar kanan di semua adegan kantor"),
(32.60, "Tapi yang kedeuleuin cuman jip hitam. Orangnyah ngga kenyahoan.", "Layar CCTV penuh: jip hitam masuk parkiran. Di 35,1 dtk gambar berhenti di sosok buram di sampingnya", "WS", "high angle", "push-in digital", 28, "jip (0,40; 0,58); sosok (0,64; 0,56)", "thirds; garis parkir mengarah ke jip", "**catat komposisi ini untuk S30**; jip tanpa logo; sosok ±1/5 tinggi frame"),
(36.50, "Jadi you teh ngejawabin suratnyah via iklan koran, pake kalimat yang si dia minta:", "Mesin cetak koran berputar, lembaran mengalir ke depan. Satu lembar ditarik ke meja, jari maneh menyusuri kolom iklan", "MS", "low angle", "ikut objek", 28, "lembaran (0,62; 0,64)", "leading lines: ban kertas menuju kamera", "teks koran lain cukup garis abu-abu"),
(41.35, "Rex, aman.", "Kolom iklan kecil dilingkari: \"Rex, aman.\"", "ECU", "top-down", "terkunci", 100, "iklan (0,45; 0,62)", "phi; ujung pena di foreground kanan", "dua kata terbaca penuh dalam 1,5 dtk"),
(42.85, "Padahal, you ngawadul.", "Maneh meletakkan koran. Lampu meja hanya menerangi separuh wajahnya; matanya melirik ke samping", "CU", "eye level 3/4", "dolly-in pelan", 85, "mata (0,382; 0,667)", "phi; separuh kanan gelap", "tanpa senyum; mata tetap punya pantulan cahaya"),
(44.95, "Terus you teh menunggu weh. Satu minggu. Dua minggu. Nggak aya kabar.", "Satu sudut tetap: maneh di meja dekat jendela. Cahaya siang-malam berganti; kalender robek di \"satu\" dan \"dua minggu\". Telepon di meja diam", "MLS", "high angle", "terkunci", 35, "maneh (0,333; 0,60); telepon (0,68; 0,44)", "negative_space: ruang kosong di atas dan kanan", "jeda panjang disengaja; yang bergerak hanya cahaya dan kalender"),
(49.80, "Sampai akhirnyah, ada paket dateng ke stasiun TV.", "Ruang surat stasiun TV: paket cokelat meluncur di ban berjalan ke arah kamera, monitor siaran berpendar di latar", "MS", "low angle", "dolly-out", 28, "paket (0,40; 0,55)", "lead room ke kanan bawah; ban berjalan jadi garis pandu", "stasiun tanpa nama atau logo; paket berhenti di atas pita subtitle"),
(52.85, "Di dalamnyah, ada disket.", "Paket dibuka dari atas. Di dalamnya sebuah disket ungu", "CU", "top-down", "terkunci", 65, "disket (0,42; 0,60)", "thirds; lidah kardus sebagai bingkai", "disket paling terang di frame"),
(54.55, "You teh ngeabusin weh ke komputer.", "Profil makro: disket masuk ke slot, klik, lampu kecil menyala", "ECU", "samping 90°", "ikut objek", 100, "ujung disket (0,60; 0,64)", "lead room ke slot di kanan", "jari terpotong di tengah ruas, bukan di sendi"),
(56.68, "Cuma ada satu file yang kabaca.", "Layar komputer tua: jendela kosong dengan satu ikon file. Kursor berkedip", "ECU", "frontal", "terkunci", 65, "ikon (0,45; 0,64)", "center_symmetry: layar harus terbaca", "UI generik, bukan tiruan sistem operasi asli"),
(58.62, "You buka, laun-pelan.", "Maneh mendekat ke layar. Jari menekan mouse; cahaya di wajahnya berubah saat file terbuka", "MCU", "eye level 3/4", "dolly-in pelan", 50, "mata (0,333; 0,667)", "thirds; tepi monitor foreground kanan", "cahaya layar jadi key light"),
(60.58, "Isinya cuma: ini tes.", "Layar putih. Dua kata muncul di 61,8 dtk: \"ini tes\". Kursor terus berkedip", "ECU", "frontal", "terkunci", 85, "teks (0,42; 0,62)", "negative_space: layar kosong adalah isinya", "teks di atas pita subtitle; tahan sampai kursor berkedip dua kali"),
(62.68, "Nggak aya nama. Nggak aya alamat.", "Maneh membalik disket di bawah lampu. Labelnya kosong di kedua sisi", "CU", "low angle", "orbit kecil", 85, "disket (0,60; 0,66)", "thirds; wajah maneh blur di kiri", "label kosong menghadap kamera di \"nama\" dan \"alamat\""),
(64.80, "Yang bisa jadi petunjuk, geus dia hapus.", "**Analogi:** laci katalog perpustakaan. Tangan bersarung mencabut satu kartu dan laci menutup", "ECU", "high angle", "terkunci", 65, "kartu (0,45; 0,62)", "leading lines: deret kartu", "ruang gelap terpisah dari kantor supaya terbaca sebagai analogi"),
(67.45, "Tapi aya satu hal yang dia enggak nyaho.", "Kembali ke kantor: maneh hampir mematikan monitor, lalu tangannya berhenti. Matanya menangkap sesuatu", "MS", "samping 30°", "terkunci", 50, "mata (0,333; 0,667); tangan (0,66; 0,52)", "thirds; look room ke monitor", "tangan tidak menutupi layar"),
(69.82, "File bisa nyimpen catatan, di disket eta, catatannya: Dennis.", "**Jawaban:** ikon file terangkat dari layar jadi selembar kertas dan berputar. Di baliknya ada catatan kecil: \"terakhir disimpan oleh: …\". Nama \"Dennis\" baru muncul di 73,6 dtk", "ECU", "eye level 3/4", "orbit kecil", 65, "catatan (0,45; 0,63)", "phi; layar redup di latar", "balik kertas selesai di 72,0 dtk; nama muncul tepat di kata VO; hanya nama depan"),
(74.46, "File yang si dia hapus ogé masih bisa dibaca.", "**Bayar analogi S25:** kartunya memang hilang, tapi bukunya masih di rak. Buku itu ditarik dan terbuka", "MS", "low angle", "truk lateral", 35, "buku (0,64; 0,66)", "leading lines: garis rak", "buku satu-satunya yang kena cahaya"),
(76.90, "Dari dinya, kapangih lah tempat si dia bikin file.", "Ruang serbaguna kosong di malam hari: satu komputer dan printer di ujung ruangan, layarnya masih menyala", "WS", "eye level frontal", "dolly-in pelan", 24, "komputer (0,40; 0,60)", "frame within a frame: kusen pintu", "tanpa simbol agama, salib, atau nama tempat"),
(79.80, "Terus kapangih rumahnyah. Di depannyah, ada jip hitam.", "Dari dalam mobil polisi: rumah pinggir kota saat senja. Kamera bergeser, dan di 82,5 dtk jip hitam terlihat di halaman", "WS", "POV", "pan ke kanan", 35, "jip akhir (0,40; 0,58)", "komposisi akhir = jip di S13; dasbor di foreground", "rumah generik; tanpa nomor rumah atau pelat"),
(83.20, "DNA keluarganyah cocok.", "Dua pita DNA bergaya kaca bergerak mendekat. Sebagian garisnya menyala sama di \"cocok\"", "ECU", "samping 90°", "orbit kecil", 100, "titik temu (0,50; 0,62)", "diagonal; latar gelap bersih", "hanya **sebagian** garis yang sama, karena ini hubungan keluarga"),
(85.64, "dan si Dia berhasil ditangkap.", "Siluet pelaku dari belakang di pinggir jalan, diapit dua polisi. Lampu biru-merah menyapu pelan. Tangan ke belakang di \"ditangkap\"", "FS", "low angle", "dolly-out", 50, "siluet (0,382; 0,60)", "phi; jip gelap di latar kanan", "wajah tidak pernah terlihat; tanpa kekerasan"),
(87.88, "KEPROK ATUHH GOBLOG!!!", "Maneh sendirian di kantor, menatap kamera, bertepuk tangan tiga kali. Di meja, sebuah HP menyala: chat baru dari nomor tak dikenal (**loop ke S01**)", "MLS", "eye level frontal", "terkunci", 35, "mata (0,50; 0,68); HP (0,66; 0,42)", "center_symmetry: menatap penonton", "HP di atas pita subtitle dan di luar kolom tombol"),
]
c = lambda x: f"{x:.2f}".replace(".", ",")
N = round(DUR * FPS)
mulai = [round(s[0] * FPS) + 1 for s in S]
akhir = [m - 1 for m in mulai[1:]] + [N]
T = [(f"S{i:02}", s, a, z) for i, (s, a, z) in enumerate(zip(S, mulai, akhir), 1)]
# --- pemeriksaan
words = [w for g in json.loads((A / "postproduction/vo_alignment/whisper_words_raw.json").read_text(encoding="utf-8")) for w in g["words"]]
assert mulai[0] == 1 and all(z >= a for _, _, a, z in T) and sum(z - a + 1 for _, _, a, z in T) == N
dekat = {"ECU", "CU", "MCU"}
for i in range(1, len(S)):
    assert (S[i][3], S[i][4]) != (S[i-1][3], S[i-1][4]), ("ukuran+sudut sama", i + 1)
for i in range(len(S) - 4):
    w = S[i:i+5]
    assert len({x[4] for x in w}) >= 3 and len({x[5] for x in w}) >= 2, ("kurang variasi", i + 1)
pj = [(z - a + 1) / FPS for _, _, a, z in T]
rasio = {k: sum(s[3] in v for s in S) / len(S) for k, v in {"dekat": dekat, "sedang": {"MS", "MLS"}, "lebar": {"FS", "WS"}}.items()}
info = f"{len(S)} shot, {N} frame; rata-rata {sum(pj)/len(pj):.1f} dtk, terpendek {min(pj):.2f}, terpanjang {max(pj):.2f}; " + ", ".join(f"{k} {v:.0%}" for k, v in rasio.items())
print(info)
print("potongan kata oleh cut:", [(f"S{i+1:02}", w[2], w[0], w[1]) for i, s in enumerate(S) for w in words if w[0] + .12 < s[0] < w[1] - .12])
t1 = "\n".join(f"| {n} | {c(s[0])}–{c(z/FPS)} | {a}–{z} | {s[1]} | {s[2]} |" for n, s, a, z in T)
t2 = "\n".join(f"| {n} | {s[3]} | {s[4]} | {s[5]} | {s[6]}mm | {s[7]} | {s[8]} | {s[9]} |" for n, s, a, z in T)
md = (A / "scripts/storyboard_template.md").read_text(encoding="utf-8")
for k, v in {"@INFO@": info.replace(".", ","), "@T1@": t1, "@T2@": t2}.items():
    assert md.count(k) == 1, k
    md = md.replace(k, v)
(A / "storyboard.md").write_text(md, encoding="utf-8", newline="\n")
(A / "postproduction/capcut_handoff/shot_timing.json").write_text(json.dumps({"fps": FPS, "vo": "voice over.mp3", "total_frames": N, "shots": [dict(shot=n, start_s=round((a-1)/FPS, 3), end_s=round(z/FPS, 3), start_frame=a, end_frame=z) for n, s, a, z in T]}, indent=1), encoding="utf-8")
