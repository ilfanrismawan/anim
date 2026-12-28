"""Storyboard Tukang Ledeng: python video/tukang-ledeng/scripts/buat_storyboard.py -> storyboard.md + shot_timing.json (plus pemeriksaan)."""
import json, re, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf8"); sys.dont_write_bytecode = True
A = Path(__file__).resolve().parents[1]; FPS, DUR = 60, 91.6375
sys.path.insert(0, str(A / "scripts"))
from baris_final import B  # noqa: E402
# mulai | VO | subtitle | visual | aset | ukuran | sudut | gerak | lensa | subjek | (x,y) | aturan & ruang | QC
T = """
0.00|You buka saluran mampet,|Kamu buka saluran mampet,|**Konflik frame 1:** tutup saluran di halaman sudah setengah terangkat, air keruh meluap di tepinya. Maneh jongkok, satu lengan menutup hidung, senter di tangan lain|SET_halaman, CHR_maneh, PROP_tutup_saluran, PROP_senter|MS|low angle dari tanah|dolly-in pelan|28|mata maneh|0.36,0.70|thirds; tutup saluran jadi foreground di (0,64; 0,42)|masalah terbaca tanpa suara; isi saluran tertutup bibir lubang; **catat komposisi ini untuk S37**
1.80|isinyah daging.|isinya daging.|Dari dalam saluran melihat ke atas: lubang bundar terang, muka maneh muncul di tepinya dan langsung mundur sedikit|SET_potongan_pipa, CHR_maneh, PROP_senter|CU|POV dari dalam|terkunci|35|mata maneh|0.50,0.66|center_symmetry: lubang bundar membingkai muka maneh|**isi saluran tidak pernah diperlihatkan**; yang bercerita hanya reaksi maneh
3.10|Salah satu penghuninyah malah santai:|Salah satu penghuninya malah santai:|Penghuni berdiri di ambang pintu dengan **cangkir hijau** mengepul. Lampu lorong di belakangnya membuat mukanya gelap|SET_halaman, CHR_Pelaku, PROP_cangkir_hijau|MLS|eye level 3/4|dolly-in pelan|50|cangkir hijau|0.62,0.60|frame within a frame: kusen pintu; look room kiri ke arah maneh|cangkir jadi titik paling jenuh; muka tidak terlihat, tapi jangan dibuat menyeramkan (setup S33)
5.70|"Paling ayam goyeng."|"Paling ayam goyeng."|Bayangan ucapannya: paha ayam goreng clay meluncur masuk kloset, air berputar|PROP_ayam_goreng, PROP_kloset|CU|high angle|terkunci|65|paha ayam|0.44,0.62|phi; bibir kloset sebagai bingkai|lucu dan bersih; tanpa merek atau kemasan ayam
7.49|Tapi kata you mah, ini nteu mirip ayam.|Tapi menurut kamu, ini nggak mirip ayam.|Maneh menatap ke bawah ke lubang, lalu ke arah pintu, satu alis naik. Tidak yakin|SET_halaman, CHR_maneh, PROP_senter|MCU|eye level 3/4|dolly-in pelan|85|mata maneh|0.36,0.67|thirds; look room kanan ke pintu|dua arah lirikan terbaca; senter memberi cahaya dari bawah
10.15|Jadi, siapaha yang ngabuang ke saluran?|Jadi, siapa yang buang ke saluran?|Kamera naik dari lubang ke muka rumah. Jendela menyala satu per satu, tiap jendela punya siluet penghuni. Jendela loteng paling akhir|SET_halaman, CHR_Penghuni1, CHR_Penghuni2|WS|low angle|pedestal naik|24|jendela loteng (akhir)|0.40,0.70|leading lines: pipa di dinding menuju atas|semua jendela sama terang, supaya loteng tidak jadi bocoran
12.93|Ini kasus nyata, di London,|Ini kasus nyata, di London,|Deret rumah bata malam hari setelah hujan, cerobong dan lampu jalan. Mobil van tukang ledeng lewat|SET_jalan_london, VEH_van_ledeng|WS|high angle|truk lateral|35|van|0.38,0.58|leading lines: deret rumah|tanpa nama jalan, nomor rumah, atau ikon wisata; bukan tiruan rumah aslinya
14.57|tahun 1983.|tahun 1983.|Kalender sobek "FEBRUARI 1983" di samping telepon putar yang berdering|PROP_kalender, PROP_telepon|CU|samping 30°|terkunci|85|angka tahun|0.42,0.64|phi; telepon di foreground kanan|diam ±2 dtk disengaja (jeda rekaman); telepon bergetar supaya tetap hidup
17.61|You teh tukang ledeng, dipanggil ke hiji kosan.|Kamu tukang ledeng, dipanggil ke satu kos-kosan.|Maneh turun dari van membawa kotak alat, berjalan ke pintu rumah yang lampunya menyala|SET_halaman, VEH_van_ledeng, CHR_maneh, PROP_kotak_alat|FS|belakang 3/4|ikut objek|35|maneh|0.36,0.60|lead room kanan ke pintu|kaki di atas zona caption; kotak alat jelas (setup S16)
20.52|Penghuninyah pengen cepet beres.|Penghuninya pengen cepat beres.|Tiga penghuni antre di depan kamar mandi, handuk di pundak, menatap pintu yang terkunci|SET_koridor, CHR_Penghuni1, CHR_Penghuni2, CHR_Penghuni3|MCU|samping 30°|terkunci|50|mata penghuni terdepan|0.36,0.67|leading lines: antrean ke pintu|kaki mengetuk lantai bergantian; pelaku tidak ada di antrean
22.42|Udah ribut, malah aya yang nulis surat protes.|Sudah ribut, malah ada yang menulis surat protes.|Tangan menulis surat: "SALURAN KAMI MAMPET. MOHON SEGERA DIPERBAIKI." Hanya tangan, pena, dan kertas|PROP_surat, PROP_tangan_pelaku|ECU|top-down|terkunci|85|judul surat|0.42,0.63|phi; tepi kiri meja sengaja gelap|tulisan selesai di 24,9 dtk; **cangkir hijau ada di luar frame** (dibayar S34)
25.45|Tapi udah poék. Jadi diperiksainnyah keisukannyah.|Tapi sudah gelap. Jadi diperiksanya besoknya.|Langit jadi gelap, lampu halaman menyala. Maneh menutup saluran, mengangkat kotak alat, lalu pergi|SET_halaman, CHR_maneh, PROP_tutup_saluran, PROP_kotak_alat|MLS|high angle|dolly-out|35|maneh|0.40,0.60|negative_space: halaman kosong di kanan|tutup saluran tertutup rapat sebelum 28,5 dtk
28.83|Ad-dalwu yuhibbul-muusiiqaa.|اَلدَّلْوُ يُحِبُّ الْمُوسِيقَى|Malam. Ember di halaman bergoyang mengikuti tetesan air keran. Di latar yang kabur, sepasang sepatu turun tangga pelan-pelan|SET_halaman, PROP_ember, CHR_Pelaku|CU|low angle dari tanah|terkunci|65|ember|0.40,0.56|thirds; sepatu blur di (0,72; 0,60)|y 0,74–0,84 bersih untuk teks Arab; sepatu hanya petunjuk, jangan difokus
31.65|Keisukan harinyah, you buka lagih tutupnyah.|Besok harinya, kamu buka lagi tutupnya.|Pagi berkabut. Maneh kembali bersama atasannya dan menarik tutup saluran dengan kait|SET_halaman, CHR_maneh, CHR_Atasan, PROP_tutup_saluran|MLS|samping 30°|dolly-in pelan|50|mata maneh|0.36,0.66|diagonal: maneh, kait, tutup|tutup mulai terangkat di kata "buka"; atasan di latar kanan
34.53|INNAMAA SYUDUDUU!!|INNAMAA SYUDUDUU!!|Muka maneh membeku, mata membesar, topinya melorot|SET_halaman, CHR_maneh|CU|low angle|handheld kecil|28|mata maneh|0.50,0.68|center_symmetry: beat reaksi menatap lensa|kaget saja, tanpa jumpscare; topi tidak menutupi mata
36.13|Dagingnyah ilang. Padahal you can ngabersihin naon-naon.|Dagingnya hilang. Padahal kamu belum membersihkan apa-apa.|Dari atas: saluran kosong, airnya jernih dan memantulkan langit. Kamera mundur, kotak alat di sampingnya masih terkunci|SET_halaman, PROP_tutup_saluran, PROP_kotak_alat, CHR_maneh|MS|top-down|dolly-out|50|lubang saluran|0.42,0.62|phi; kotak alat masuk di (0,68; 0,46)|pertama kalinya isi saluran terlihat, dan isinya kosong; gembok kotak alat jelas di "belum"
39.91|Berarti semalem, aya yang ngecicing-cicing ngenyokotin.|Berarti semalam, ada yang diam-diam mengambil.|**Waktu mundur di kamera yang sama:** pagi berubah jadi malam. Di samping ember tadi, siluet jongkok membuka tutup saluran dan mengisi ember|SET_halaman, CHR_Pelaku, PROP_ember, PROP_tutup_saluran|WS|high angle|terkunci|28|siluet|0.62,0.58|frame within a frame: dilihat dari jendela|siluet membelakangi kamera; isi ember tidak terlihat; high angle, bukan low
43.63|Tapi masih aya sisa, di hiji pipa.|Tapi masih ada sisa, di satu pipa.|Senter maneh menyusuri dinding saluran dan berhenti di satu mulut pipa. Alis maneh turun|SET_potongan_pipa, CHR_maneh, PROP_senter|MCU|eye level samping|pan ke kanan|50|mata maneh|0.34,0.66|thirds; mulut pipa di (0,68; 0,58)|dalam pipa gelap; sisa tidak diperlihatkan
46.09|Jadi you cek, nyambungnyah ke mana.|Jadi kamu cek, nyambungnya ke mana.|Rumah terpotong seperti rumah boneka. Titik cahaya senter masuk ke pipa dan mulai merambat naik|SET_potongan_rumah|FS|samping datar|pedestal naik|50|titik cahaya|0.40,0.60|leading lines: pipa vertikal|satu pipa saja yang menyala; lantai yang dilewati mudah dihitung
48.42|Ternyata, ke kamar paling atas.|Ternyata, ke kamar paling atas.|Cahaya berhenti di loteng. Lampu kamar loteng menyala, kamarnya kosong|SET_potongan_rumah|CU|low angle|terkunci|85|jendela loteng|0.62,0.68|thirds; atap miring sebagai garis arah|kamar rapi dan kosong; tidak ada benda mencurigakan
50.79|Jadi you teh telepon pulici.|Jadi kamu telepon polisi.|Maneh di dalam bilik telepon, gagang di telinga, kaca berembun|PROP_bilik_telepon, CHR_maneh, PROP_telepon|MCU|eye level 3/4|terkunci|65|mata maneh|0.64,0.67|frame within a frame: kusen bilik; look room kiri|bilik polos tanpa lambang atau tulisan
52.54|Sisanyah diperiksa. Dan itu lain ayam.|Sisanya diperiksa. Dan itu bukan ayam.|Formulir pemeriksaan dengan satu kotak tersegel polos di sampingnya. Pena mencoret kata "AYAM"|PROP_formulir, PROP_kotak_bukti|ECU|top-down|terkunci|100|kata AYAM|0.44,0.62|phi; kotak bukti blur di foreground|coretan selesai di 55,0 dtk; isi kotak tidak terlihat; tidak ada tulisan "MANUSIA"
55.60|Itu manusia.|Itu manusia.|**Semua diam.** Maneh melepas topi dan menunduk|SET_kantor_polisi, CHR_maneh|MCU|eye level frontal|terkunci|85|mata maneh|0.36,0.67|negative_space: ruang gelap di kanan|hormat, tanpa ekspresi komedi; mulai dari sini tidak ada lelucon visual
56.81|Yang tinggal di atas lagi kerja.|Yang tinggal di atas lagi kerja.|Pintu kamar loteng tertutup, gantungan mantel kosong. Di rak kecil samping pintu ada **cangkir hijau**|SET_koridor, PROP_cangkir_hijau|MS|eye level 3/4|dolly-in pelan|35|pintu loteng|0.40,0.64|leading lines: anak tangga ke pintu|cangkir kecil di (0,70; 0,50), terlihat tapi tidak ditunjuk kamera
58.83|Tetangganyah nteu terlalu kenal.|Tetangganya nggak terlalu kenal.|Dua penghuni di tangga saling pandang, lalu sama-sama mengangkat bahu|SET_koridor, CHR_Penghuni1, CHR_Penghuni2|MCU|eye level samping|terkunci|65|mata penghuni terdekat|0.34,0.67|thirds; dua muka di dua garis sepertiga|**pemicu share**: gestur "nggak kenal" terbaca dalam 1 dtk
60.64|Jadi pulici nungguin si dia pulang,|Jadi polisi menunggu dia pulang,|Dua polisi berdiri diam di lorong gelap. Bayangan orang naik tangga muncul di dinding|SET_koridor, CHR_Polisi1, CHR_Polisi2|MLS|high angle|dolly-in pelan|28|polisi terdekat|0.36,0.60|diagonal: polisi ke bayangan di kanan atas|bayangan ukuran normal, bukan bayangan monster
62.40|terus nanya: "Ini satu orang, atau dua?"|lalu tanya: "Ini satu orang, atau dua?"|Polisi bertanya, buku catatan terbuka. Bahu siluet di depan|SET_kantor_polisi, CHR_Polisi1, CHR_Pelaku|MCU|OTS bahu pelaku|dolly-in pelan|65|mata polisi|0.64,0.67|thirds; bahu siluet di foreground kiri|garis 180°: pelaku kiri, polisi kanan di semua adegan meja
65.44|si Dia jawab: "Lima belas.|Dia jawab: "Lima belas.|Siluet dari samping, tidak bergerak. Pena polisi berhenti menulis|SET_kantor_polisi, CHR_Pelaku, CHR_Polisi1|CU|samping 30°|terkunci|50|kepala siluet|0.36,0.66|thirds; pena polisi terang di (0,66; 0,48)|yang bereaksi hanya pena; siluet tanpa detail muka
67.29|Meureun genep belas."|Mungkin enam belas."|Deret 15 lilin menyala di ruang gelap. Lilin ke-16 berkedip, belum pasti menyala|PROP_lilin|MLS|low angle|dolly-out|35|lilin ke-16|0.62,0.58|thirds; deret lilin ke latar|penghormatan untuk korban; jumlah lilin tepat 16 dan terbaca di akhir gerak
68.64|Di tempat lamanyah, si dia punya halaman.|Di tempat lamanya, dia punya halaman.|Rumah lain di lantai dasar. Pintu belakang terbuka ke halaman kosong yang berkabut|SET_rumah_lama|WS|eye level|dolly-in pelan|24|pintu ke halaman|0.42,0.60|frame within a frame: kusen pintu belakang|halaman kosong; **tidak ada api, asap, atau galian**
71.21|Di kamar atas enggak aya. Jadi, lewat saluran.|Di kamar atas nggak ada. Jadi, lewat saluran.|Jendela loteng dari luar: di bawahnya hanya dinding. Kamera turun mengikuti pipa sampai ke tutup saluran|SET_halaman, PROP_tutup_saluran|MS|high angle|pedestal turun|35|pipa|0.40,0.62|leading lines: pipa dari loteng ke tanah, kebalikan S19|awal di jendela dan akhir di tutup saluran sama-sama bersih
74.58|Dan you pernah ketemu orangnyah.|Dan kamu pernah ketemu orangnya.|Maneh berhenti melangkah di halaman. Matanya pelan-pelan naik ke arah pintu|SET_halaman, CHR_maneh|CU|eye level 3/4|dolly-in pelan|85|mata maneh|0.36,0.68|thirds; look room kanan ke pintu|sadar, bukan kaget; satu pantulan cahaya di mata
76.41|si Dia yang bilang: paling ayam goyeng.|Dia yang bilang: paling ayam goyeng.|**Jawaban:** pintu, siluet, dan kamera yang sama dengan S03. Kamera turun ke **cangkir hijau** di tangannya|SET_halaman, CHR_Pelaku, PROP_cangkir_hijau|MLS|eye level 3/4|dolly-in pelan|50|cangkir hijau|0.62,0.60|frame within a frame: komposisi awal = S03|penonton harus langsung mengenali adegan S03; cangkir memenuhi 25% frame di "goyeng"
79.32|Surat protes tea? Dia juga yang nulis.|Surat protes tadi? Dia juga yang menulis.|Surat dari S11 dengan tangan yang sama. Kamera mundur, dan **cangkir hijau** masuk frame di samping kertas|PROP_surat, PROP_tangan_pelaku, PROP_cangkir_hijau|CU|top-down|dolly-out|65|judul surat|0.42,0.63|phi; cangkir muncul di (0,70; 0,52)|frame awal sama dengan S11; cangkir terlihat utuh di kata "nulis"
82.11|Namanyah Dennis Nilsen.|Namanya Dennis Nilsen.|Map kasus di meja polisi, labelnya "DENNIS NILSEN, 1983"|PROP_map, SET_kantor_polisi|ECU|samping 30°|terkunci|100|nama di label|0.44,0.62|phi; lampu meja dari kiri|nama terbaca di HP; tanpa foto atau tiruan mukanya
84.03|Si éta dihukum seumur hirup, teu pernah bebas sampé ka modar.|Dia dihukum seumur hidup, nggak pernah bebas sampai mati.|Pintu sel menutup. Cahaya jendela bergeser di dinding, musim berganti, lalu cahayanya padam|SET_sel|MS|high angle|dolly-out|28|kotak cahaya jendela|0.40,0.62|negative_space: sel kosong|sel kosong, tanpa sosok; padam di 87,2 dtk; penjara tidak diberi nama
87.88|Dan kenyahoannyah, gara-gara saluran yang dia protes sendiri.|Dan ketahuannya, gara-gara saluran yang dia protes sendiri.|**Loop:** surat protes jatuh di tanah basah. Tangan maneh meraih tutup saluran, dan frame terakhir sama dengan S01|SET_halaman, CHR_maneh, PROP_surat, PROP_tutup_saluran, PROP_senter|MS|low angle dari tanah|terkunci|28|mata maneh|0.36,0.70|thirds; komposisi akhir = S01|surat terbaca di 89,4 dtk; pose akhir cocok dengan frame 1 supaya loop mulus
"""
# aset -> (status, sumber atau isi)
ASET = {
 "CHR_maneh": ("ubah", "`begadang-subuh/assets/characters_begadang.blend`; tambah baju kerja, topi, sarung tangan"),
 "CHR_Polisi1": ("pakai ulang", "`disket-btk/assets/CHR_disketbtk.blend`, tanpa lambang"), "CHR_Polisi2": ("pakai ulang", "`disket-btk/assets/CHR_disketbtk.blend`, tanpa lambang"),
 "CHR_Pelaku": ("ubah", "`disket-btk/assets/CHR_disketbtk.blend`; siluet, kemeja polos, tidak meniru orang aslinya"),
 "CHR_Atasan": ("ubah", "varian maneh: badan lebih besar, kumis, baju kerja sama"),
 "CHR_Penghuni1": ("ubah", "`dukun-as/assets/CHR_dukunas.blend` (Warga1); baju tidur, handuk"), "CHR_Penghuni2": ("ubah", "Warga2; jaket, handuk"), "CHR_Penghuni3": ("ubah", "Warga3; piyama, handuk"),
 "SET_halaman": ("baru", "halaman samping rumah, pintu, tangga luar, pipa dinding, tutup saluran; lampu `malam`, `pagi`"),
 "SET_jalan_london": ("baru", "deret rumah bata generik; bisa memakai muka rumah dari `SET_halaman`"),
 "SET_koridor": ("baru", "lorong, tangga, pintu kamar mandi, pintu loteng"), "SET_potongan_rumah": ("baru", "rumah terpotong 4 lantai, satu pipa bisa menyala"),
 "SET_potongan_pipa": ("baru", "bagian dalam saluran dan mulut pipa"), "SET_rumah_lama": ("baru", "ruang lantai dasar dan halaman kosong"), "SET_sel": ("baru", "sel kosong, cahaya jendela bisa bergeser"),
 "SET_kantor_polisi": ("pakai ulang", "`disket-btk/assets/SET_kantor_polisi.blend`; hapus benda modern"), "VEH_van_ledeng": ("baru", "van polos tanpa merek"),
 "PROP_senter": ("pakai ulang", "`dukun-as/assets/PROP_dukunas.blend`"), "PROP_lilin": ("pakai ulang", "`dukun-as/assets/PROP_dukunas.blend`, 16 salinan"), "PROP_map": ("ubah", "`disket-btk/assets/PROP_disketbtk.blend`; label baru"),
 "PROP_surat": ("ubah", "`disket-btk/assets/PROP_disketbtk.blend`; isi surat baru"), "PROP_telepon": ("ubah", "`disket-btk/assets/PROP_disketbtk.blend`; cek bentuknya, harus telepon putar"),
 "PROP_kalender": ("ubah", "`disket-btk/assets/PROP_disketbtk.blend`; teks Februari 1983"), "PROP_tangan_pelaku": ("ubah", "`dukun-as` PROP_tangan_polisi; manset kemeja polos"),
 "PROP_tutup_saluran": ("baru", "tutup besi, kait, air di dalam (keruh / jernih)"), "PROP_cangkir_hijau": ("baru", "**kunci cerita**; satu-satunya benda hijau di video"),
 "PROP_ayam_goreng": ("baru", "paha ayam clay, tanpa merek"), "PROP_kloset": ("baru", "kloset putih, air berputar"), "PROP_ember": ("baru", "ember seng, bisa bergoyang"),
 "PROP_kotak_alat": ("baru", "kotak alat merah bergembok"), "PROP_bilik_telepon": ("baru", "bilik kaca polos"), "PROP_formulir": ("baru", "daftar jenis, kata AYAM dicoret"), "PROP_kotak_bukti": ("baru", "kotak tersegel buram"),
}
S = []
for b in T.strip().splitlines():
    q = b.split("|"); assert len(q) == 13, (len(q), b[:60]); S.append(q)
srt = (A / "postproduction/capcut_handoff/subtitle_id_words.srt").read_text(encoding="utf8")
kata = {round(int(m) * 60 + float(s.replace(",", ".")), 2) for m, s in re.findall(r"00:(\d\d):([\d,]+) -->", srt)} | {28.83}
n = len(S); t = [float(q[0]) for q in S] + [DUR]; fr = [round(x * FPS) for x in t]; err = []
gerak = lambda q: "diam" if q[7] == "terkunci" else "gerak"
for i, q in enumerate(S):
    k, d = f"S{i+1:02d}", t[i + 1] - t[i]; x, y = map(float, q[10].split(","))
    if t[i] not in kata: err.append(f"{k} tidak mulai di awal kata")
    if not 1.2 <= d <= 5: err.append(f"{k} durasi {d:.2f}")
    if not (.06 <= x <= .86 and .34 <= y <= .91): err.append(f"{k} subjek di luar zona aman")
    if x == .5 and "center_symmetry" not in q[11]: err.append(f"{k} tengah tanpa alasan")
    if i and q[5] == S[i - 1][5] and q[6] == S[i - 1][6]: err.append(f"{k} ukuran dan sudut kembar dengan sebelumnya")
    if "CHR_Pelaku" in q[4] and q[6].startswith("low") and "PROP_ember" not in q[4]: err.append(f"{k} pelaku dari low angle")
    w = S[i:i + 5]
    if len(w) == 5 and (len({v[6] for v in w}) < 3 or len({v[7] for v in w}) < 2 or len({v[5] for v in w}) < 3): err.append(f"{k}+4 kurang variasi")
pakai = {a.strip() for q in S for a in q[4].split(",")}
if pakai != set(ASET): err.append(f"daftar aset beda: {sorted(pakai ^ set(ASET))}")
for a, (st, sb) in ASET.items():
    for f in re.findall(r"`([\w-]+/assets/[\w.]+)`", sb):
        if not (A.parent / f).exists(): err.append(f"{a}: sumber tidak ada {f}")
norm = lambda s: re.sub(r"[^\w]", "", s.lower())
if norm("".join(q[1] for q in S)) != norm("".join(v for v, _ in B)): err.append("VO tidak sama dengan naskah final")
if norm("".join(q[2] for q in S)) != norm("".join(s for _, s in B)): err.append("subtitle tidak sama dengan naskah final")
kel = {"dekat": ("ECU", "CU", "MCU"), "sedang": ("MS", "MLS", "FS"), "lebar": ("WS",)}; mix = {k: sum(q[5] in v for q in S) for k, v in kel.items()}
wkt = [t[i + 1] - t[i] for i in range(n)]; km = lambda s: s.replace(".", ",")
if fr[-1] != round(DUR * FPS) or sum(b - a for a, b in zip(fr, fr[1:])) != fr[-1]: err.append("jumlah frame")
print(n, "shot", fr[-1], "frame", mix, f"rata {sum(wkt)/n:.2f} min {min(wkt):.2f} max {max(wkt):.2f}", "lensa", sorted({int(q[8]) for q in S})); print("MASALAH:", err or "tidak ada")
if err: sys.exit(1)
(A / "shot_timing.json").write_text(json.dumps([dict(shot=f"S{i+1:02d}", start=t[i], end=t[i + 1], frame_start=fr[i] + 1, frame_end=fr[i + 1], vo=q[1], subtitle=q[2]) for i, q in enumerate(S)], ensure_ascii=False, indent=1), encoding="utf8")
alur = "\n".join(f"| S{i+1:02d} | {km(f'{t[i]:.2f}')}–{km(f'{t[i+1]:.2f}')} | {fr[i]+1}–{fr[i+1]} | {q[1]} | {q[2]} | {q[3]} | {q[4].replace(', ', '<br>')} |" for i, q in enumerate(S))
kam = "\n".join(f"| S{i+1:02d} | {q[5]} | {q[6]} | {q[7]} | {q[8]}mm | {q[9]} ({km(q[10].split(',')[0])}; {km(q[10].split(',')[1])}) | {q[11]} | {q[12]} |" for i, q in enumerate(S))
ast = "\n".join(f"| `{a}` | {st} | {sb} | {', '.join(f'S{i+1:02d}' for i, q in enumerate(S) if a in [z.strip() for z in q[4].split(',')])} |" for a, (st, sb) in sorted(ASET.items(), key=lambda z: (["baru", "ubah", "pakai ulang"].index(z[1][0]), z[0])))
hit = {s: sum(v[0] == s for v in ASET.values()) for s in ("baru", "ubah", "pakai ulang")}
info = f"{n} shot, {fr[-1]} frame; rata-rata {km(f'{sum(wkt)/n:.1f}')} dtk, terpendek {km(f'{min(wkt):.2f}')}, terpanjang {km(f'{max(wkt):.2f}')}; dekat {round(100*mix['dekat']/n)}%, sedang {round(100*mix['sedang']/n)}%, lebar {round(100*mix['lebar']/n)}%."
md = (A / "scripts/storyboard_template.md").read_text(encoding="utf8")
for a, b in {"INFO": info, "ALUR": alur, "KAMERA": kam, "ASET": ast, "HITUNG": f"{len(ASET)} aset: {hit['baru']} baru, {hit['ubah']} diubah dari aset lama, {hit['pakai ulang']} dipakai ulang."}.items(): md = md.replace("{{" + a + "}}", b)
assert "{{" not in md
(A / "storyboard.md").write_text(md, encoding="utf8")
