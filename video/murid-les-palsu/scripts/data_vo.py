"""Naskah final pemilik (30 Des 2026) dan waktu kata. Semua waktu di sini = waktu REKAMAN ASLI; g() mengubahnya ke voice_over_final.wav."""
DUR0 = 104.124
# jeda asli (mulai, selesai) tempat [josjis] di naskah, dan kata sebelumnya
JEDA = [(4.528, 5.109, "tengah malem"), (13.105, 13.418, "bocor"), (14.633, 15.035, "basah"),
        (19.179, 19.480, "beureum"), (26.488, 26.808, "semak-semak"), (31.017, 31.410, "ketangkep")]
RUANG, AWAL, PANJANG = 0.74, 0.10, 0.52          # jeda baru, jarak josjis dari kata sebelumnya, panjang sfx_josjis.wav
SISIP = [((a + b) / 2, RUANG - (b - a)) for a, b, _ in JEDA]
g = lambda t: round(t + sum(d for m, d in SISIP if t > m), 3)
DUR = round(DUR0 + sum(d for _, d in SISIP), 3)
JOSJIS = [(round(g(a) + AWAL, 3), k) for a, _, k in JEDA]
MANDARIN = (31.41, 33.14, "冰箱在偷看我的作业", "Bīngxiāng zài tōukàn wǒ de zuòyè")
# subtitle: (kata dengan @waktu asli, selesai)
BARIS = [
("@0.0 Ini @0.22 kasus @0.60 nyata,", 1.17), ("@1.48 di @1.62 Busan, @1.98 Korea,", 2.75), ("@3.02 tahun @3.26 2023.", 4.52),
("@5.04 Kamu @5.54 sopir @5.80 taksi,", 6.3), ("@6.36 lagi @6.84 narik @7.22 tengah @7.50 malam.", 8.02),
("@8.40 Dia @9.12 minta @9.48 diantar @10.12 ke @10.26 pinggir @10.52 sungai.", 11.1),
("@11.50 Koper @11.74 penumpangmu @12.40 bocor.", 13.1), ("@13.36 Tanganmu @13.82 jadi @14.0 basah.", 14.63),
("@15.04 Kamu @15.22 kira @15.66 air.", 16.2), ("@16.50 Tapi @16.94 pas @17.18 kena @17.40 lampu, @18.18 warnanya @18.52 merah.", 19.17),
("@19.44 Padahal @20.06 yang @20.18 punya @20.40 koper @20.82 cuma @21.02 cewek, @21.88 sendirian.", 22.62),
("@22.88 Kelihatannya @23.52 sih @23.74 mau @23.92 liburan.", 24.66), ("@24.72 Tapi @25.20 turunnya @25.70 di @25.85 semak-semak.", 26.48),
("@26.81 Jadi @27.06 kamu @27.45 telepon @27.88 polisi.", 28.57), ("@28.91 Besok @29.38 harinya, @30.16 dia @30.40 tertangkap.", 31.01),
("@33.48 Tapi @33.78 dia @34.12 bilang:", 34.6), ("@34.76 \"Bukan @35.02 aku.", 35.6), ("@35.86 Aku @36.02 cuma @36.22 memindahkan.\"", 37.2),
("@37.48 Padahal @38.04 korbannya @38.52 guru @38.80 les.", 39.32),
("@39.71 Dan @39.88 dua @40.10 hari @40.30 sebelumnya,", 41.1), ("@41.26 guru @41.42 ini @41.68 dapat @41.94 chat @42.26 dari @42.52 seorang @42.80 ibu.", 43.33),
("@43.72 Anaknya @44.14 kelas @44.42 tiga @44.62 SMP,", 45.15), ("@45.22 butuh @45.70 les @45.84 Inggris.", 46.41),
("@46.72 Gurunya @47.08 menolak,", 47.7), ("@47.86 kejauhan.", 48.6),
("@48.88 Tapi @49.22 si @49.38 ibu @49.88 ini @50.28 memohon:", 51.0), ("@51.18 coba @51.46 sekali @51.64 lagi @52.08 aja @52.36 dulu.", 52.92),
("@53.21 Jadi @53.80 gurunya @54.08 mengiyakan.", 55.01),
("@55.31 Terus @55.54 muridnya @56.04 datang,", 56.7), ("@56.80 sendirian, @57.66 pakai @57.84 seragam.", 58.56),
("@58.83 Tapi @59.06 pas @59.28 diselidiki,", 60.15), ("@60.32 yang @60.44 dichat @60.82 bukan @61.06 cuma @61.32 guru @61.56 ini.", 62.06),
("@62.32 INNAMAA @62.82 SYUDUDUU!!", 63.56), ("@63.87 Ada @64.08 lima @64.25 puluh @64.42 empat @64.62 guru.", 65.44),
("@65.77 Terus @65.94 ditanyain:", 66.66), ("@66.92 \"Tinggal @67.16 sendirian?", 67.81), ("@68.16 Lesnya @68.42 bisa @68.60 di @68.78 rumah @68.96 kamu?\"", 69.35),
("@69.65 Padahal @70.14 chatnya @70.50 biasa @70.78 banget.", 71.35), ("@71.52 Kayak @71.70 ibu @72.04 kamu @72.20 lagi @72.38 nyari @72.58 guru @72.84 les.", 73.29),
("@73.60 Jadi, @74.0 siapa @74.60 ibu @74.90 ini?", 75.28), ("@75.60 Ibunya @76.08 nggak @76.24 pernah @76.52 ada.", 77.06), ("@77.33 Muridnya @77.74 juga @77.92 nggak @78.14 ada.", 78.61),
("@78.88 Dua-duanya @79.46 orang @79.86 yang @80.08 sama.", 80.63), ("@80.97 Umurnya @81.40 dua @81.62 puluh @81.84 tiga,", 82.4), ("@82.58 seragamnya @83.16 beli @83.40 bekas.", 83.71),
("@84.02 Dan @84.22 kamu @84.92 pernah @85.26 mengangkat @85.78 kopernya.", 86.34),
("@86.65 Namanya @87.16 Jung @87.64 Yoo-jung.", 88.29), ("@88.58 Sama @88.78 gurunya @89.20 nggak @89.42 kenal,", 90.0), ("@90.12 nggak @90.26 ada @90.44 masalah @90.80 apa-apa.", 91.52),
("@91.79 Pas @91.90 ditanya @92.26 kenapa,", 92.85), ("@92.98 dia @93.22 mengaku:", 93.92), ("@94.19 pengen @94.40 nyoba @94.78 aja, @95.10 penasaran.", 95.84),
("@96.10 Dia @96.36 dihukum @96.94 seumur @97.54 hidup.", 97.83), ("@98.09 Semuanya @98.64 sudah @98.90 direncanakan,", 99.95), ("@100.10 tapi @100.42 ketahuannya @101.14 gara-gara @101.64 koper @101.98 bocor.", 102.7),
("@102.88 TEPUK @103.10 TANGAN @103.34 JOSJIS!!", 103.85)]
# naskah final: (VO persis kiriman pemilik, subtitle)
B = [l.split("|") for l in """Ini kasus nyata, di Busan, Korea, tahun 2023. You teh sopir taksi, lagi narik tengah malem.|Ini kasus nyata, di Busan, Korea, tahun 2023. Kamu sopir taksi, lagi narik tengah malam.
si Dia minta dianterkin ke pingir sungai.|Dia minta diantar ke pinggir sungai.
Koper penumpang you bocor. Tangan you jadi basah.|Koper penumpangmu bocor. Tanganmu jadi basah.
You kira teh cai. Tapi pas kena lampu, warnanyah beureum.|Kamu kira air. Tapi pas kena lampu, warnanya merah.
Padahal yang punya koper cuma awewe, nyorangan. Kadeuleunyah sih mau liburan. Tapi turunnyah di semak-semak.|Padahal yang punya koper cuma cewek, sendirian. Kelihatannya sih mau liburan. Tapi turunnya di semak-semak.
Jadi you telepon pulici. Keisukkan harinyah, dia ketangkep.|Jadi kamu telepon polisi. Besok harinya, dia tertangkap.
Bīngxiāng zài tōukàn wǒ de zuòyè!|冰箱在偷看我的作业
Tapi si dia bilang: "Bukan aing. Aing cuma memindahkeun."|Tapi dia bilang: "Bukan aku. Aku cuma memindahkan."
Padahal korbannyah guru les. Jeung dua hari sebelumnyah, guru ini dapat chat dari seorang indung.|Padahal korbannya guru les. Dan dua hari sebelumnya, guru ini dapat chat dari seorang ibu.
Anaknya kelas tilu SMP, butuh les Inggris.|Anaknya kelas tiga SMP, butuh les Inggris.
Gurunyah menolak, kejauhan. Tapi si indung-indung ini tuh memohon: coba sekali again aja dulu.|Gurunya menolak, kejauhan. Tapi si ibu ini memohon: coba sekali lagi aja dulu.
Jadi weh gurunyah ngaheu'euhkeun. Terus muridnyah dateng, sorangan, pake saragam.|Jadi gurunya mengiyakan. Terus muridnya datang, sendirian, pakai seragam.
Tapi pas diselidiki, yang dichat bukan cuma guru ini.|Tapi pas diselidiki, yang dichat bukan cuma guru ini.
INNAMAA SYUDUDUU!!|INNAMAA SYUDUDUU!!
Ada lima puluh empat guru.|Ada lima puluh empat guru.
Terus ditanyaan: "Tinggal sorangan? Lesnya bisa di rumah you?"|Terus ditanyain: "Tinggal sendirian? Lesnya bisa di rumah kamu?"
Padahal chatnya biasa banget. Kayak indung you lagi nyari guru les.|Padahal chatnya biasa banget. Kayak ibu kamu lagi nyari guru les.
Jadi, siapa indung ini?|Jadi, siapa ibu ini?
Indungnyah nggak pernah aya. Muridnyah juga nggak aya.|Ibunya nggak pernah ada. Muridnya juga nggak ada.
Dua-duanyah orang yang sarua. Umurnyah dua puluh tiga, seragamnyah beli urut.|Dua-duanya orang yang sama. Umurnya dua puluh tiga, seragamnya beli bekas.
Dan you téh pernah mengangkat kopernyah.|Dan kamu pernah mengangkat kopernya.
Namanya Jung Yoo-jung. Sama gurunya nggak wauh, nggak aya masalah naon-naon.|Namanya Jung Yoo-jung. Sama gurunya nggak kenal, nggak ada masalah apa-apa.
Pas ditanya kenaha, dia mengaku: pengen nyoba weh penasaran.|Pas ditanya kenapa, dia mengaku: pengen nyoba aja, penasaran.
Dia dihukum seumur hirup. Semuanyah udah direncanain, tapi kenyahoannyah gara-gara koper bocor.|Dia dihukum seumur hidup. Semuanya sudah direncanakan, tapi ketahuannya gara-gara koper bocor.
KEPROK JOSJIS!!|TEPUK TANGAN JOSJIS!!""".splitlines()]
