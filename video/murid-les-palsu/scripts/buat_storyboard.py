"""Storyboard Murid Les Palsu -> storyboard.md, shot_timing.json, naskah_final.md (plus pemeriksaan). Waktu di T = rekaman asli, diubah g()."""
import json, re, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf8"); sys.dont_write_bytecode = True
from data_vo import B, g, DUR, JOSJIS, BARIS, MANDARIN
A = Path(__file__).resolve().parents[1]; R = A.parents[1]; FPS = 60
# mulai | VO | subtitle | visual | aset | ukuran | sudut | gerak | lensa | subjek | x,y | aturan & ruang | QC
T = """
0.00|Ini kasus nyata,|Ini kasus nyata,|**Konflik frame 1:** bagasi taksi setengah terbuka di pinggir jalan gelap, koper hitam di dalamnya menetes ke bemper. Genangan gelap di aspal memantulkan lampu belakang|VEH_taksi, PROP_koper, SET_jalan_malam|CU|low angle dari aspal|dolly-in pelan|35|sudut koper yang menetes|0.36,0.62|thirds; genangan sebagai garis arah dari kanan bawah|masalah terbaca tanpa suara; koper tertutup; darah merah tua, tidak terang
1.48|di Busan, Korea,|di Busan, Korea,|Jembatan kota pelabuhan malam hari, gedung apartemen menyala. Satu taksi putih melintas|SET_jembatan_malam, VEH_taksi|WS|high angle|truk lateral|28|taksi|0.38,0.56|leading lines: jembatan ke arah taksi|generik; tanpa nama tempat atau ikon wisata
3.02|tahun 2023.|tahun 2023.|Dasbor taksi: kalender kecil "MEI 2023" bergoyang di samping argo|SET_dalam_taksi|ECU|samping 30°|terkunci|85|tulisan 2023|0.42,0.64|phi; setir blur di depan|terbaca di HP; josjis pertama jatuh di sini
5.04|You teh sopir taksi, lagi narik tengah malem.|Kamu sopir taksi, lagi narik tengah malam.|You menyetir, mata setengah ngantuk, cahaya lampu jalan lewat bergantian di muka|SET_dalam_taksi, CHR_Sopir|MCU|eye level 3/4|handheld kecil|50|mata you|0.36,0.67|thirds; look room kanan ke jalan|peran penonton jelas: topi sopir dan setir terlihat
8.40|si Dia minta dianterkin ke pingir sungai.|Dia minta diantar ke pinggir sungai.|Kaca spion tengah: di belakang taksi, siluet penumpang mengangkat koper ke bagasi, muka gelap. Di gagang kopernya ada **gantungan pink**|SET_dalam_taksi, CHR_Pelaku, PROP_koper, PROP_gantungan_pink|CU|OTS sopir|dolly-in pelan|85|siluet di spion|0.62,0.66|frame within a frame: spion|muka tidak terlihat; gantungan pink menangkap cahaya
11.50|Koper penumpang you bocor.|Koper penumpangmu bocor.|Bagasi dibuka. You mengangkat koper dengan dua tangan, tetesan jatuh dari sudut bawahnya|VEH_taksi, CHR_Sopir, PROP_koper, PROP_gantungan_pink|MS|samping 30°|terkunci|50|mata you|0.36,0.68|diagonal: mata, tangan, tetesan|gerak angkat selesai sebelum josjis kedua
13.36|Tangan you jadi basah.|Tanganmu jadi basah.|POV: dua telapak tangan terangkat, basah mengilap dalam gelap|PROP_tangan_you, SET_tepi_sungai|CU|POV|handheld kecil|28|telapak tangan|0.40,0.60|diagonal: dua tangan|warna belum terbaca; tangan di atas pita subtitle
15.04|You kira teh cai.|Kamu kira air.|You mengibas tangan santai dan mengelapnya ke celana, bahu terangkat|CHR_Sopir, SET_tepi_sungai|MLS|eye level 3/4|terkunci|35|mata you|0.64,0.67|thirds; look room kiri|santai, supaya shot berikutnya membalik
16.50|Tapi pas kena lampu, warnanyah beureum.|Tapi pas kena lampu, warnanya merah.|You melangkah ke sorot lampu belakang taksi, menunduk ke tangannya, lalu mukanya kaku. Cahaya merah menyapu muka|CHR_Sopir, VEH_taksi, SET_tepi_sungai|MCU|low angle|dolly-in pelan|65|mata you|0.36,0.67|thirds; tangan di (0,60; 0,42)|merah datang dari cahaya dan reaksi; **tangan berjari dengan bercak darah harus terbaca, tanpa luka**
19.44|Padahal yang punya koper cuma awewe, nyorangan.|Padahal yang punya koper cuma cewek, sendirian.|Siluet perempuan berambut pendek berdiri membelakangi, satu tangan di gagang koper. Tidak ada siapa-siapa lagi|CHR_Pelaku, PROP_koper, PROP_gantungan_pink, SET_tepi_sungai|FS|eye level dari jauh|terkunci|100|siluet|0.62,0.60|negative_space: gelap di kiri|kecil dan biasa saja, tidak dibuat keren
22.88|Kadeuleunyah sih mau liburan.|Kelihatannya sih mau liburan.|Bayangan you: koper yang sama di dermaga cerah, topi pantai dan kacamata di atasnya|PROP_koper, PROP_gantungan_pink, PROP_topi_pantai|CU|high angle|terkunci|50|koper bertopi|0.40,0.62|phi; latar biru polos|satu-satunya gambar cerah; langsung dibayar shot berikutnya
24.72|Tapi turunnyah di semak-semak.|Tapi turunnya di semak-semak.|Sudut dan letak koper sama, tapi kini di semak ilalang tepi sungai yang gelap. Topinya tidak ada|PROP_koper, PROP_gantungan_pink, SET_tepi_sungai|MS|high angle|terkunci|35|koper|0.40,0.62|thirds; match cut dari shot sebelumnya|posisi koper sama persis; angin menggerakkan ilalang
26.81|Jadi you telepon pulici.|Jadi kamu telepon polisi.|You jongkok di balik pintu taksi, HP di telinga, menutup mulut dengan tangan|CHR_Sopir, VEH_taksi, PROP_hp_les|MCU|samping 30°|dolly-in pelan|65|mata you|0.46,0.67|frame within a frame: jendela pintu; look room kiri|layar HP polos; bisikan terbaca dari pose
28.91|Keisukkan harinyah, dia ketangkep.|Besok harinya, dia tertangkap.|Fajar abu-abu. Dua polisi mengapit siluet, koper tertinggal di depan dengan garis pembatas|CHR_Polisi1, CHR_Polisi2, CHR_Pelaku, PROP_koper, SET_tepi_sungai|MLS|high angle|dolly-out|35|siluet|0.40,0.70|diagonal: siluet ke koper|tanpa lambang polisi, tanpa borgol di fokus
31.41|Bīngxiāng zài tōukàn wǒ de zuòyè!|冰箱在偷看我的作业|Kulkas clay di dapur gelap membuka pintunya sedikit, dan dari celahnya sepasang mata mengintip buku PR di meja|PROP_kulkas, PROP_buku_les, SET_ruang_makan|MS|eye level frontal|terkunci|50|celah mata kulkas|0.50,0.60|center_symmetry: komedi deadpan|y 0,74–0,84 bersih untuk Hanzi; mata melirik ke buku
33.48|Tapi si dia bilang:|Tapi dia bilang:|Ruang periksa. Bahu polisi di depan, siluet duduk di seberang meja|SET_kantor_polisi, CHR_Polisi1, CHR_Pelaku|MS|OTS polisi|terkunci|65|kepala siluet|0.62,0.66|thirds; bahu polisi di kiri|garis 180°: polisi kiri, siluet kanan di semua adegan meja
34.76|"Bukan aing. Aing cuma memindahkeun."|"Bukan aku. Aku cuma memindahkan."|Tangan siluet di meja menggeser gelas dari kiri ke kanan, pelan, seolah mencontohkan|SET_kantor_polisi, PROP_tangan_pelaku, PROP_gelas|CU|high angle|terkunci|85|gelas|0.42,0.62|phi; lampu meja dari kiri|gelas berhenti di "memindahkan"; tidak ada muka
37.48|Padahal korbannyah guru les.|Padahal korbannya guru les.|Meja les: buku soal terbuka, kursi kosong, lampu meja masih menyala|SET_kamar_les, PROP_buku_les|MS|eye level 3/4|dolly-in pelan|35|kursi kosong|0.62,0.60|negative_space: kursi yang tidak ditempati|korban diwakili benda; tidak ada orang
39.71|Jeung dua hari sebelumnyah,|Dan dua hari sebelumnya,|Ruang yang sama. Cahaya jendela mundur dari malam ke sore, kalender dinding balik dua lembar|SET_kamar_les, PROP_kalender|WS|high angle|terkunci|24|kalender|0.40,0.64|frame within a frame: kusen pintu|mundur waktu harus terbaca: lembar kalender turun kembali dari 26 ke 24
41.26|guru ini dapat chat dari seorang indung.|guru ini dapat chat dari seorang ibu.|HP di meja menyala. Chat masuk dari "IBU MURID", foto profilnya gambar bunga|PROP_hp_les, SET_kamar_les|ECU|top-down|dolly-in pelan|100|nama pengirim|0.42,0.66|phi; tepi buku di foreground|teks besar dan pendek; aplikasi tanpa merek
43.72|Anaknya kelas tilu SMP, butuh les Inggris.|Anaknya kelas tiga SMP, butuh les Inggris.|Bayangan sang guru: siluet ibu dan anak berseragam berdiri bergandengan di depan rumah, seperti gambar buku anak|PROP_siluet_ibu_anak|FS|eye level frontal|terkunci|50|siluet ibu|0.38,0.62|thirds; anak di (0,60; 0,52)|potongan kertas polos, supaya bisa dibayar di S34–S36
46.72|Gurunyah menolak, kejauhan.|Gurunya menolak, kejauhan.|Jempol guru mengetik "MAAF, KEJAUHAN", balon chat terkirim|PROP_hp_les, PROP_tangan_guru|CU|POV|terkunci|65|balon chat|0.42,0.65|diagonal: jempol ke balon|teks selesai di kata "kejauhan"
48.88|Tapi si indung-indung ini tuh memohon: coba sekali again aja dulu.|Tapi si ibu ini memohon: coba sekali lagi aja dulu.|Chat masuk bertubi-tubi, HP bergetar maju sampai ke tepi meja: "TOLONG", "SEKALI AJA DULU"|PROP_hp_les, SET_kamar_les|CU|samping tinggi|truk lateral|50|layar HP|0.42,0.61|leading lines: tepi meja|HP bergerak tiap balon masuk; tidak jatuh
53.21|Jadi weh gurunyah ngaheu'euhkeun.|Jadi gurunya mengiyakan.|Tangan guru menaruh pensil dan mengetik "BOLEH". Dua kursi sudah disiapkan|PROP_hp_les, PROP_tangan_guru, SET_kamar_les|CU|high angle|terkunci|50|tangan guru|0.62,0.62|thirds; kursi kedua di latar kiri|hangat dan biasa; tanpa muka guru
55.31|Terus muridnyah dateng,|Terus muridnya datang,|Layar interkom menyala: siluet kecil menunggu di depan pintu|PROP_interkom, CHR_Pelaku|ECU|samping 30°|terkunci|85|siluet di layar|0.42,0.65|frame within a frame: layar interkom|siluet sendirian; bel berbunyi di awal shot
56.80|sorangan, pake saragam.|sendirian, pakai seragam.|Lorong apartemen. Sosok berseragam membelakangi kamera di depan pintu. **Gantungan pink** di tasnya. Pintu mulai terbuka, lalu potong|SET_koridor_apartemen, CHR_Pelaku, PROP_gantungan_pink|FS|eye level belakang|dolly-in pelan|28|sosok berseragam|0.40,0.60|leading lines: lorong ke sosok|**tidak ada adegan sesudah pintu terbuka**
58.83|Tapi pas diselidiki, yang dichat bukan cuma guru ini.|Tapi pas diselidiki, yang dichat bukan cuma guru ini.|Polisi menggulir daftar chat di laptop. Muka polisi kena cahaya layar, alisnya turun|SET_kantor_polisi, CHR_Polisi1, PROP_laptop|MCU|samping 30°|dolly-in pelan|65|mata polisi|0.36,0.67|thirds; tepi layar di kanan|jari terus menggulir; daftar makin cepat
62.32|INNAMAA SYUDUDUU!!|INNAMAA SYUDUDUU!!|You di kursi saksi, topi melorot, mata membesar menatap lensa|SET_kantor_polisi, CHR_Sopir|CU|low angle|handheld kecil|28|mata you|0.50,0.68|center_symmetry: beat reaksi|kaget, tanpa jumpscare; lelucon terakhir sebelum penutup
63.87|Ada lima puluh empat guru.|Ada lima puluh empat guru.|Dinding gelap penuh HP. Layarnya menyala berurutan sampai 54, semuanya chat yang sama|PROP_dinding_hp|WS|eye level frontal|dolly-out|35|HP di tengah|0.50,0.62|center_symmetry: pola 6 x 9|tepat 54 layar; semua menyala di akhir gerak
65.77|Terus ditanyaan: "Tinggal sorangan?|Terus ditanyain: "Tinggal sendirian?|Satu layar memenuhi frame: "TINGGAL SENDIRIAN?" Kursor berkedip menunggu jawaban|PROP_hp_les|ECU|samping 30°|terkunci|100|balon chat|0.42,0.65|phi; latar hitam|**semua musik berhenti**; teks terbaca 1,5 dtk
68.16|Lesnya bisa di rumah you?"|Lesnya bisa di rumah kamu?"|Balon kedua: "BISA DI RUMAH KAMU?" Di belakang HP, pintu kamar yang buram sedikit terbuka|PROP_hp_les, SET_kamar_les|CU|eye level|dolly-in pelan|50|balon chat|0.36,0.64|negative_space: pintu di (0,72; 0,66)|pintu diam dan kosong; tidak ada sosok
69.65|Padahal chatnya biasa banget. Kayak indung you lagi nyari guru les.|Padahal chatnya biasa banget. Kayak ibu kamu lagi nyari guru les.|Ruang makan rumah biasa. Ibu berkacamata mengetik di HP dengan satu telunjuk, lampu hangat|CHR_Ibu, PROP_hp_les, SET_ruang_makan|MCU|eye level 3/4|dolly-in pelan|50|mata ibu|0.36,0.67|thirds; look room kanan ke HP|**pemicu share**; hangat dan akrab, tidak mencurigakan
73.60|Jadi, siapa indung ini?|Jadi, siapa ibu ini?|Foto profil bunga dari S20 membesar, lalu gambarnya hilang jadi lingkaran kosong|PROP_hp_les|ECU|top-down|dolly-in pelan|100|foto profil|0.42,0.64|phi; latar hitam|lingkaran kosong muncul di kata "ini"
75.60|Indungnyah nggak pernah aya.|Ibunya nggak pernah ada.|Siluet kertas ibu dan anak dari S21. Potongan ibunya jatuh ke depan|PROP_siluet_ibu_anak|FS|eye level frontal|terkunci|50|siluet ibu|0.38,0.62|thirds; komposisi = S21|jatuh pelan di kata "nggak pernah"
77.33|Muridnyah juga nggak aya.|Muridnya juga nggak ada.|Potongan anaknya ikut jatuh. Panggungnya kosong|PROP_siluet_ibu_anak|MS|high angle|terkunci|65|siluet anak|0.60,0.58|negative_space: tempat ibu kosong|sunyi; jeda dibiarkan
78.88|Dua-duanyah orang yang sarua.|Dua-duanya orang yang sama.|**Jawaban:** lampu dari belakang. Siluet satu orang muncul, dan bayangannya di dinding ada dua: ibu dan anak|CHR_Pelaku, PROP_bayangan_dua|MLS|eye level 3/4|dolly-out|35|siluet|0.40,0.62|diagonal: siluet ke dua bayangan|bayangan ukuran manusia; siluet tidak dari low angle
80.97|Umurnyah dua puluh tiga, seragamnyah beli urut.|Umurnya dua puluh tiga, seragamnya beli bekas.|Seragam di gantungan baju, label kertas "BEKAS" berayun. **Gantungan pink** ada di sakunya|PROP_seragam, PROP_gantungan_pink|CU|samping 30°|pedestal turun|65|label BEKAS|0.42,0.63|phi; dasi merah sebagai garis arah|label terbaca di "beli"; tanpa nama sekolah
84.02|Dan you téh pernah mengangkat kopernyah.|Dan kamu pernah mengangkat kopernya.|**Bukti:** komposisi S06 diulang. Kamera turun dari muka you ke **gantungan pink** di gagang koper|VEH_taksi, CHR_Sopir, PROP_koper, PROP_gantungan_pink|MS|samping 30° rendah|pedestal turun|50|gantungan pink|0.40,0.62|diagonal: komposisi awal = S06|gantungan memenuhi 20% frame di akhir
86.65|Namanya Jung Yoo-jung.|Namanya Jung Yoo-jung.|Map kasus di meja, labelnya "JUNG YOO-JUNG, 2023"|PROP_map, SET_kantor_polisi|ECU|top-down|terkunci|100|nama di label|0.44,0.62|phi; lampu meja dari kiri|tanpa foto atau tiruan mukanya
88.58|Sama gurunya nggak wauh, nggak aya masalah naon-naon.|Sama gurunya nggak kenal, nggak ada masalah apa-apa.|Dua kursi di meja les, saling berhadapan dan sama-sama kosong. Lampu mejanya padam|SET_kamar_les|MLS|samping datar|dolly-out|35|lampu meja|0.42,0.62|negative_space: jarak dua kursi|padam di kata "apa-apa"
91.79|Pas ditanya kenaha, dia mengaku:|Pas ditanya kenapa, dia mengaku:|Ruang periksa, kamera yang sama dengan S16. Pena polisi menunggu di atas kertas|SET_kantor_polisi, CHR_Polisi1, CHR_Pelaku|MS|OTS polisi|dolly-in pelan|65|kepala siluet|0.62,0.66|thirds; komposisi = S16|siluet tidak bergerak
94.19|pengen nyoba weh penasaran.|pengen nyoba aja, penasaran.|Pena polisi berhenti di tengah kata. Setitik tinta melebar di kertas|PROP_buku_catatan, CHR_Polisi1|ECU|high angle|terkunci|100|ujung pena|0.42,0.62|phi; kertas terang di latar gelap|**hening total**; yang bereaksi hanya pena
96.10|Dia dihukum seumur hirup.|Dia dihukum seumur hidup.|Sel kosong. Pintunya menutup dan cahaya jendela menyempit|SET_sel|WS|high angle|dolly-out|28|kotak cahaya jendela|0.40,0.62|negative_space: sel kosong|tanpa sosok
98.09|Semuanyah udah direncanain,|Semuanya sudah direncanakan,|Meja dengan HP, seragam terlipat, dan koper berjajar rapi lurus|PROP_hp_les, PROP_seragam, PROP_koper, PROP_gantungan_pink|MS|top-down|terkunci|50|koper|0.42,0.60|leading lines: deret benda|hanya benda penyamaran; tidak ada alat atau cara kejahatan
100.10|tapi kenyahoannyah gara-gara koper bocor.|tapi ketahuannya gara-gara koper bocor.|Setetes jatuh dari sudut koper dan merusak barisan rapi itu. Kamera mengikuti tetesannya|PROP_koper, VEH_taksi, SET_jalan_malam|CU|low angle ke high angle|pedestal turun|85|tetesan|0.36,0.60|thirds; berakhir di riak genangan yang sama dengan S01|tetesan merah tua
102.88|KEPROK JOSJIS!!|TEPUK TANGAN JOSJIS!!|**Loop:** telapak you bertepuk sekali, bagasi taksi terbuka setengah di belakangnya. Frame akhir = S01|PROP_tangan_you, VEH_taksi, PROP_koper, SET_jalan_malam|CU|low angle dari aspal|dolly-in pelan|35|sudut koper|0.36,0.62|thirds; komposisi akhir = S01|tepuk tepat di "josjis"; tangan bersih; keluar frame sebelum akhir
"""
ML, KG, DB = "`murid-les-palsu/assets/", "`kasus-gelap/jung-yoo-jung/", "`disket-btk/assets/"
_c, _p, _s = ML + "CHR_muridlespalsu.blend`; ", ML + "PROP_muridlespalsu.blend`; ", lambda n: ML + f"SET_{n}.blend`; "
ASET = {
 "CHR_Sopir": ("ubah", _c + "topi bisa melorot, mata ngantuk, tangan basah"), "CHR_Pelaku": ("ubah", _c + "tanpa muka: `CHR_Pelaku` baju biasa, `CHR_Pelakuseragam` berseragam"), "CHR_Ibu": ("baru", _c + "kacamata, daster"),
 "CHR_Polisi1": ("pakai ulang", DB + "CHR_disketbtk.blend`, tanpa lambang"), "CHR_Polisi2": ("pakai ulang", DB + "CHR_disketbtk.blend`, tanpa lambang"),
 "VEH_taksi": ("ubah", ML + "VEH_muridlespalsu.blend`; bagasi dan pintu sopir bisa dibuka, aliran cairan di bumper"),
 "SET_dalam_taksi": ("baru", _s("dalam_taksi") + "setir, argo, kalender MEI 2023, spion"), "SET_jalan_malam": ("baru", _s("jalan_malam") + "pinggir jalan sepi"), "SET_jembatan_malam": ("baru", _s("jembatan_malam") + "jembatan dan kota pelabuhan"),
 "SET_ruang_makan": ("baru", _s("ruang_makan") + "lampu `hangat` (S32) dan `dapur` (S15)"), "SET_kamar_les": ("ubah", _s("kamar_les") + "tambah pintu, kalender, lampu `sore` dan `malam`"),
 "SET_tepi_sungai": ("pakai ulang", KG + "SET_tepi_sungai.blend`"), "SET_koridor_apartemen": ("pakai ulang", KG + "SET_koridor_apartemen.blend`"), "SET_kantor_polisi": ("pakai ulang", DB + "SET_kantor_polisi.blend`"), "SET_sel": ("pakai ulang", "`tukang-ledeng/assets/SET_sel.blend`"),
 "PROP_buku_les": ("pakai ulang", KG + "PROP_jung_yoo_jung.blend`; di dalam set sudah bergambar pelajaran Inggris"),
 "PROP_gantungan_pink": ("baru", _p + "`PROP_gantungan`, **kunci cerita**; sudah terpasang di koper, tas, dan seragam"), "PROP_kulkas": ("baru", _p + "pintu bisa membuka, sepasang mata"), "PROP_topi_pantai": ("baru", _p + "topi pantai dan kacamata"), "PROP_gelas": ("baru", _p + "gelas air polos"),
 "PROP_siluet_ibu_anak": ("baru", _p + "panggung kertas, dua potongan bisa jatuh"), "PROP_bayangan_dua": ("baru", _p + "bayangan ibu dan anak seukuran orang"), "PROP_laptop": ("baru", _p + "daftar 54 chat bergulir"), "PROP_dinding_hp": ("baru", _p + "54 HP, layar menyala satu per satu"), "PROP_buku_catatan": ("baru", _p + "kertas, pena, tinta melebar"), "PROP_tangan_you": ("baru", _p + "dua telapak, versi basah dan bersih"),
 "PROP_koper": ("ubah", _p + "tetesan, genangan, gantungan pink"), "PROP_hp_les": ("ubah", _p + "15 gambar layar; `PROP_hp_ibu` untuk S32"), "PROP_interkom": ("ubah", _p + "layar murid tanpa koper"), "PROP_seragam": ("ubah", _p + "label BEKAS; `PROP_seragam_lipat` untuk S44"), "PROP_map": ("ubah", _p + "label nama"), "PROP_kalender": ("ubah", _p + "26, 25, 24 Mei 2023; sudah ada di `SET_kamar_les`"),
 "PROP_tangan_pelaku": ("ubah", _p + "tangan siluet"), "PROP_tangan_guru": ("ubah", _p + "lengan krem"),
}
S = []
for b in T.strip().splitlines():
    q = b.split("|"); assert len(q) == 13, (len(q), b[:60]); q[0] = g(float(q[0])); S.append(q)
err = []; n = len(S); t = [q[0] for q in S] + [DUR]; fr = [round(x * FPS) for x in t]; km = lambda s: s.replace(".", ",")
kata = {g(float(x)) for q, _ in BARIS for x in re.findall(r"@([\d.]+)", q)} | {g(MANDARIN[0])}
for i, q in enumerate(S):
    k, d = f"S{i+1:02d}", t[i + 1] - t[i]; x, y = map(float, q[10].split(","))
    if t[i] not in kata: err.append(f"{k} tidak mulai di awal kata")
    if not 1.2 <= d <= 5: err.append(f"{k} durasi {d:.2f}")
    if not (.06 <= x <= .86 and .34 <= y <= .91): err.append(f"{k} di luar zona aman")
    if x == .5 and "center_symmetry" not in q[11]: err.append(f"{k} tengah tanpa alasan")
    if i and (q[5], q[6]) == (S[i-1][5], S[i-1][6]): err.append(f"{k} kembar dengan sebelumnya")
    if "CHR_Pelaku" in q[4] and q[6].startswith("low"): err.append(f"{k} pelaku dari low angle")
    w = S[i:i + 5]
    if len(w) == 5 and (len({v[6] for v in w}) < 3 or len({v[7] for v in w}) < 2 or len({v[5] for v in w}) < 3): err.append(f"{k}+4 kurang variasi")
pakai = {a.strip() for q in S for a in q[4].split(",")}
if pakai != set(ASET): err.append(f"aset beda: {sorted(pakai ^ set(ASET))}")
for a, (_, sb) in ASET.items():
    for f in re.findall(r"`([\w/-]+\.blend)`", sb):
        if not (R / "Assets" / f).exists(): err.append(f"{a}: tidak ada {f}")
norm = lambda s: re.sub(r"[^\w]", "", s.lower())
if norm("".join(q[1] for q in S)) != norm("".join(v for v, _ in B)): err.append("VO beda dengan naskah")
if norm("".join(q[2] for q in S)) != norm("".join(s for _, s in B)): err.append("subtitle beda dengan naskah")
sub = norm("".join(re.sub(r"@[\d.]+ ", "", q) for q, _ in BARIS))
if sub != norm("".join(s for _, s in B if s != MANDARIN[2])): err.append("subtitle berjangka waktu beda dengan naskah")
kel = {"dekat": ("ECU", "CU", "MCU"), "sedang": ("MS", "MLS", "FS"), "lebar": ("WS",)}; mix = {k: round(100 * sum(q[5] in v for q in S) / n) for k, v in kel.items()}
w = [t[i + 1] - t[i] for i in range(n)]
print(n, "shot", fr[-1], "frame", mix, f"rata {sum(w)/n:.2f} min {min(w):.2f} max {max(w):.2f}"); print("MASALAH:", err or "tidak ada")
if err: sys.exit(1)
(A / "shot_timing.json").write_text(json.dumps([dict(shot=f"S{i+1:02d}", start=t[i], end=t[i+1], frame_start=fr[i]+1, frame_end=fr[i+1], vo=q[1], subtitle=q[2]) for i, q in enumerate(S)], ensure_ascii=False, indent=1), encoding="utf8")
sj = lambda d: next(f"S{i+1:02d}" for i in range(n) if t[i] <= d < t[i+1])
pos = lambda a: f"{km(f'{g(a):.1f}')} dtk | {100*g(a)/DUR:.0f}%"
alur = "\n".join(f"| S{i+1:02d} | {km(f'{t[i]:.2f}')}–{km(f'{t[i+1]:.2f}')} | {fr[i]+1}–{fr[i+1]} | {q[1]}{' **[josjis]**' if any(t[i] <= j < t[i+1] for j, _ in JOSJIS) else ''} | {q[2]} | {q[3]} | {q[4].replace(', ', '<br>')} |" for i, q in enumerate(S))
kam = "\n".join(f"| S{i+1:02d} | {q[5]} | {q[6]} | {q[7]} | {q[8]}mm | {q[9]} ({q[10].split(',')[0].replace('.', ',')}; {q[10].split(',')[1].replace('.', ',')}) | {q[11]} | {q[12]} |" for i, q in enumerate(S))
ast = "\n".join(f"| `{a}` | {st} | {sb} | {', '.join(f'S{i+1:02d}' for i, q in enumerate(S) if a in [z.strip() for z in q[4].split(',')])} |" for a, (st, sb) in sorted(ASET.items(), key=lambda z: (["baru", "ubah", "pakai ulang"].index(z[1][0]), z[0])))
hit = {s: sum(v[0] == s for v in ASET.values()) for s in ("baru", "ubah", "pakai ulang")}
jj = "\n".join(f"| {km(f'{d:.2f}')} dtk | {sj(d)} | {k} |" for d, k in JOSJIS)
(A / "storyboard.md").write_text(f"""# Storyboard v1: Murid Les Palsu (9:16, 60 fps, Eevee, Clay/Stylized)

Dibuat oleh `scripts/buat_storyboard.py`; ubah daftar shot di skrip itu, lalu jalankan ulang.

- **Mengikuti `naskah_final.md`** dan `postproduction/capcut_handoff/voice_over_final.wav` ({km(f'{DUR:.2f}')} dtk). Potongan shot dikunci ke awal kata. Frame dihitung dari 1.
- {n} shot, {fr[-1]} frame; rata-rata {km(f'{sum(w)/n:.1f}')} dtk, terpendek {km(f'{min(w):.2f}')}, terpanjang {km(f'{max(w):.2f}')}; dekat {mix['dekat']}%, sedang {mix['sedang']}%, lebar {mix['lebar']}%.
- **Status:** disetujui pemilik 30 Des 2026. Aset, 46 scene shot, dan klip pratinjau (`qa/pratinjau/`, 360x640, 20 fps) sudah dibuat; belum ada render penuh. Catatan: `qa/STATUS.md`.
- **Konflik frame 1:** koper menetes dari bagasi taksi yang setengah terbuka.
- **Konflik VO ≤2 dtk:** tidak ada; naskah final dibuka dengan "Ini kasus nyata", dan koper bocor baru terdengar di {km(f'{g(12.4):.1f}')} dtk. Karena itu gambar di S01 yang membawa konfliknya.
- **Tanpa teks hook.** Teks di layar hanya milik benda (chat, kalender, label), semuanya bahasa Indonesia.

## Ide visual utama: gantungan pink
Koper penumpang punya gantungan kunci pink. Gantungan yang sama ada di tas murid yang datang les, lalu di saku seragamnya. Penonton yang jeli bisa menebak sebelum jawabannya disebut, dan S38 membuktikannya lewat benda. **Pink hanya untuk gantungan ini.** Gantungannya rekaan, bukan fakta kasus.

## Aturan visual kasus nyata
- Pelaku selalu siluet, tangan, atau membelakangi kamera; tidak pernah low angle dan tidak meniru muka aslinya.
- Korban tidak punya nama, umur, atau muka; diwakili tangan, kursi kosong, dan lampu meja.
- Koper selalu tertutup. Darah berwarna merah tua pekat (keputusan pemilik 30 Des; yang hitam terlihat seperti oli), hanya tetes, genangan, dan bercak di tangan; tanpa luka atau gore.
- Sesudah pintu terbuka di S26 tidak ada adegan apa pun. Alat, cara, dan belanjaan pelaku tidak ditampilkan.
- Tanpa lambang polisi, merek aplikasi, nama sekolah, atau tiruan tempat aslinya.
- Lelucon visual berhenti sesudah S28, sampai tepuk tangan di S46.

## Alur shot

| Shot | Dtk | Frame | VO | Subtitle | Visual | Aset |
|---|---|---|---|---|---|---|
{alur}

## Kamera

Koordinat Blender: x 0 = kiri, y 0 = bawah. Arahkan dengan `compose_camera.aim_at_screen()`.

| Shot | Ukuran | Sudut | Gerak | Lensa | Posisi subjek | Aturan & ruang | QC Komposisi (rencana) |
|---|---|---|---|---|---|---|---|
{kam}

## Benda yang muncul lagi

| Pertama | Dibayar | Isi |
|---|---|---|
| S01, S06 koper menetes | S38, S45, S46 | Masalah, bukti, lalu loop |
| S05 gantungan pink | S26, S37, S38 | Penumpang = murid = "ibu" |
| S11 koper liburan | S12 | Dugaan, lalu kenyataan |
| S20 foto profil bunga | S33 | Ibu yang tidak pernah ada |
| S21 siluet ibu dan anak | S34, S35, S36 | Dua orang, ternyata satu |

## Kebutuhan aset
{len(ASET)} aset: {hit['baru']} baru, {hit['ubah']} diubah dari aset lama, {hit['pakai ulang']} dipakai ulang. Path relatif terhadap `Assets/`.

| Aset | Status | Sumber atau isi | Shot |
|---|---|---|---|
{ast}

## Audio (untuk Editor Video)
- **Josjis** (`Assets/audio/josjis/sfx_josjis.wav`), sesuai tanda di naskah. Sudah tercatat di `sfx/sfx_cues.csv`:

| Waktu | Shot | Sesudah kata |
|---|---|---|
{jj}

- "KEPROK JOSJIS!!" di S46 diucapkan di VO, jadi tidak ditambah SFX.
- BGM gelap dan rendah; berhenti total di S30–S31 dan S42.
- SFX rekaman asli: mesin taksi, tetesan, ilalang, getar HP, bel interkom, pintu sel. Belum dibuat.
""", encoding="utf8", newline="\n")
beris = "\n".join(v for v, _ in B); subs = "\n".join(s for _, s in B)
(A / "naskah_final.md").write_text(f"""# Naskah final (dari pemilik channel): Murid Les Palsu

Jalur **A (Edukasi)**, kasus nyata Jung Yoo-jung. Diterima 30 Des 2026. **Menggantikan draf di `script_vo.md`.**

- Rekaman asli: `Assets/murid-les-palsu/vo/vo_murid_les_palsu.mp3` (104,12 dtk).
- Dipakai: `postproduction/capcut_handoff/voice_over_final.wav` ({km(f'{DUR:.2f}')} dtk). Enam jeda dilebarkan jadi 0,74 dtk supaya josjis tidak menimpa kata: `scripts/satukan_vo.py`.
- Subtitle: `scripts/buat_sub.py`. "Keprok" ditulis "tepuk tangan"; "beli urut" ditulis "beli bekas".

## Teks VO

{beris}

## Teks subtitle

{subs}

Mandarin: 冰箱在偷看我的作业 / Bīngxiāng zài tōukàn wǒ de zuòyè = "Kulkas sedang mengintip PR-ku".

## Posisi beat (dari rekaman)
| Beat | Waktu | % durasi |
|---|---|---|
| Koper bocor | {pos(12.4)} |
| Kalimat Mandarin | {pos(31.41)} |
| INNAMAA | {pos(62.32)} |
| "Lima puluh empat guru" | {pos(63.87)} |
| Pemicu share (ibu kamu) | {pos(71.52)} |
| Jawaban | {pos(75.6)} |
| Koper dibayar | {pos(84.02)} |
""", encoding="utf8", newline="\n")
