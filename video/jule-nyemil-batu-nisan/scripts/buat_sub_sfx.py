"""Subtitle Indonesia + SFX Jule nyemil batu nisan: python scripts/buat_sub_sfx.py [sub] [sfx]   (BGM dari pemilik channel)
Waktu kata: audio/vo_words.json. Waktu SFX: frame kejadian di scripts/shots_anim.py."""
import json
import sys
from pathlib import Path
A = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(A.parent / "tools/post"))
from horor import rek, ruang  # noqa: E402
from kit import Proyek, rangkai  # noqa: E402
from sfx_saja import alas, buat, gigit_batu, kunyah_batu, tepuk, tok  # noqa: E402

P = Proyek(A, "voice over.mp3", 7274 / 60, "julenisan")
apa = sys.argv[1:] or ["sub", "sfx"]
if "sub" in apa:
    P.subtitle([
        ("@0.0 Jangan @0.4 pernah @0.66 tidur @1.16 sambil @1.56 nyemil @1.94 batu @2.22 nisan,", 2.7),
        ("@3.0 meskipun @3.7 kamu @3.98 lagi @4.2 kelaparan @4.64 parah @5.36 dan @5.62 nggak @5.82 ada @6.3 makanan @6.6 lain @6.92 di @7.08 rumah.", 7.5),
        ("@7.84 Sebab, @8.34 batu @9.0 nisan @9.18 itu @9.58 nggak @9.82 cuma @10.04 bikin @10.38 gigi @10.62 rontok,", 11.3),
        ("@11.48 tapi @11.9 juga @12.14 bikin @12.44 tubuhmu @13.02 nggak @13.32 bisa @13.78 bedain", 14.22),
        ("@14.24 mana @14.6 orang @15.02 yang @15.2 masih @15.42 hidup @15.92 dan @16.22 mana @16.62 yang @16.86 udah @17.0 mati.", 17.7),
        ("@18.1 Kejadian @18.52 ini @18.9 dialami @19.5 oleh @19.7 seseorang @20.28 yang @20.54 berinisial @21.18 Jule.", 21.68),
        ("@21.7 Karena @22.58 terlalu @23.02 pelit @23.38 beli @23.62 camilan,", 24.4),
        ("@24.6 Jule @24.84 memiliki @25.36 kebiasaan @25.9 aneh @26.46 menggerogoti @27.5 serpihan @27.92 batu @28.16 nisan", 28.34),
        ("@28.36 bekas @28.92 dari @29.22 kuburan @29.64 belakang @30.0 rumah @30.3 setiap @31.1 mau @31.22 tidur.", 31.8),
        ("@32.16 Awalnya @32.72 nggak @33.12 ada @33.26 masalah.", 33.9),
        ("@34.28 Jule @34.58 cuma @34.9 merasa @35.24 perutnya @36.02 sedikit @36.74 dingin", 37.2),
        ("@37.22 dan @37.64 hidungnya @38.34 sering @38.8 bau tanah @39.28 basah.", 39.9),
        ("@40.12 Tapi, @40.68 lama-kelamaan, @42.4 kulit @42.62 Jule @42.9 berubah @43.54 jadi @43.74 pucat @44.22 dan @44.48 keras @45.02 kayak marmer.", 45.9),
        ("@46.12 Suatu @46.44 malam, @47.3 Jule @47.48 terbangun @48.12 dalam @48.32 kondisi @48.72 kaku @49.38 nggak bisa @49.72 gerak.", 50.08),
        ("@50.1 Waktu @50.8 keluarga @51.28 mencoba @51.7 membangunkannya, @52.84 mereka @53.12 kaget @53.88 bukan @54.06 main.", 54.6),
        ("@54.88 Di @55.06 kening @55.26 Jule, @56.02 tiba-tiba @56.46 muncul @56.96 ukiran @57.3 nama @57.58 lengkap @57.98 dan @58.3 tanggal @58.84 kematiannya @59.4 sendiri,", 59.95),
        ("@60.16 lengkap @60.68 dengan @60.9 tulisan @61.34 \"Selamat @62.12 Pagi @62.88 Kemarin.\"", 63.6),
        ("@63.88 Keluarga @64.42 langsung @64.7 panik @65.28 dan @65.48 membawa @65.78 Jule @66.26 ke @66.3 rumah @66.44 sakit.", 67.05),
        ("@67.24 Tapi, @68.08 dokter @68.36 menolak @68.86 memeriksa @69.44 karena @69.86 menurut @70.38 alat @70.6 pendeteksi @71.12 medis,", 71.7),
        ("@71.86 tubuh @72.1 Jule @72.54 sudah @72.68 terbaca @73.3 sebagai @73.58 kipas @74.18 angin", 74.48),
        ("@74.5 yang @74.72 suka @75.12 scroll @75.5 TikTok.", 76.1),
        ("@76.32 Bahkan, @77.18 waktu @77.38 keluarga @77.88 mau @78.0 melapor @78.42 ke kelurahan,", 79.05),
        ("@79.12 status @79.78 KTP @80.24 Jule @80.8 otomatis @81.46 berubah @81.88 jadi @82.08 nasi @82.36 kuning,", 82.9),
        ("@83.08 padahal @83.7 matanya @84.3 masih @84.72 berupa @85.06 sein @85.28 motor @85.58 dan @85.98 terus @86.44 meneteskan @87.02 air @87.16 terjun.", 87.8),
        ("@88.12 Sampai @88.48 sekarang, @89.34 Jule @89.58 terpaksa @90.12 diletakkan @90.64 di @90.74 akuarium", 91.32),
        ("@91.34 karena @91.78 sudah @92.0 nggak @92.22 dianggap @92.74 manusia @93.14 lagi, @93.78 tapi @94.2 Lumut @94.76 Julid.", 95.5),
        ("@95.76 Setiap @96.18 malam, @96.86 warga @97.14 sekitar @97.56 sering @98.04 mendengar @98.44 suara @98.68 orang @98.92 mengunyah @99.32 pelan @99.84 di @99.98 dalam @100.16 peristirahatannya.", 101.2),
        ("@101.58 Jule @102.12 masih @102.28 terlihat @102.68 normal, @103.56 sadar @103.94 sepenuhnya,", 104.5),
        ("@104.54 tapi @105.1 nggak ada @105.52 satu @105.9 pun @106.26 yang @106.44 mau @106.6 membantunya", 107.5),
        ("@107.58 karena @107.78 semua @108.2 orang @108.5 mengira @108.94 itu @109.36 cuma @109.6 Pak @109.78 Presiden @110.34 yang @110.52 sedang @110.78 berpidato.", 111.6),
        ("@111.88 Pelajaran @112.48 dari @112.66 kisah @113.02 ini @113.24 adalah, @114.2 janganlah @114.78 kamu @115.02 berenang @115.5 di @115.64 dalam @115.78 akuarium.", 116.6),
        ("@116.8 Bisa @117.06 saja @117.86 keesokan @118.3 harinya @118.76 kamu @119.16 berubah @119.78 menjadi @120.02 duyung @120.54 dugong.", 121.2),
    ])

if "sfx" in apa:
    PL = {s["shot_id"] if "shot_id" in s else s["id"]: s["start_frame"] for s in json.loads((A / "shot_plan.json").read_text(encoding="utf-8"))["shots"]}

    def F(s, f):
        """Detik video dari frame lokal shot (sama dengan shots_anim.py)."""
        return (PL[f"S{s:02d}"] - 1 + f - 1) / 60

    air = lambda x: ruang(x, .9, .45)
    kain = lambda a=5.83, d=.6: rek("jaket", a, d, .02, .2)
    CUE = [
        # kamar, peringatan
        (0.0, "jangan", "gigit_nisan", gigit_batu(), -6), (F(1, 24), "tidur", "kunyah_nisan", kunyah_batu(2, .37), -14), (F(1, 97), "nyemil", "gigit_nisan", gigit_batu(1.08), -7), (F(1, 122), "nisan", "kunyah_nisan", kunyah_batu(2, .33), -14),
        *((F(2, f), k, "gigit_nisan", gigit_batu(p), db) for f, k, p, db in ((30, "meskipun", 1., -10), (110, "parah", .94, -9), (217, "makanan lain", 1.05, -9))), (F(2, 74), "kelaparan", "perut_keroncongan", rek("ngorok", 8.65, 1.2, .1, .3, .7), -9), (F(2, 164), "nggak ada", "kunyah_nisan", kunyah_batu(2, .32), -14),
        (F(3, 168), "rontok", "gigi_jatuh", rangkai(.95, *((t, rek("saklar", a, .09, .002, .05, p), g) for t, a, p, g in ((.12, .24, 1.7, 1), (.3, .79, 1.9, .9), (.48, 1.24, 1.6, .9), (.60, .24, 2.1, .5), (.72, .79, 2.3, .35)))), -5),
        (F(4, 22), "tapi", "leher_menoleh", rek("sikat", 4.15, .4, .08, .2, .45), -16), (F(4, 84), "tubuhmu", "leher_menoleh", rek("sikat", 4.15, .4, .08, .2, .42), -16),
        (F(5, 24), "orang", "salaman_nisan", rangkai(1.3, *((t, tok(p), g) for t, p, g in ((0, 1, 1), (.4, .95, .8), (.8, 1, .8)))), -11), (F(5, 126), "udah mati", "selimut_menutup", kain(5.83, .75), -8),
        # kuburan malam
        *alas("jangkrik_malam", 18.1, 32.1, -23, "kejadian ini"), (F(6, 186), "Jule", "saklar_lampu", rek("saklar", .2, .2, nada_=.8), -5),
        *((F(7, f), "pelit", "nisan_ditepuk", tok(p), -7) for f, p in ((95, .85), (112, .9), (128, .82))),
        (F(8, 1), "Jule", "gerogot_cepat", kunyah_batu(8, .15, 1.15), -9), (F(8, 112), "menggerogoti", "gerogot_cepat", kunyah_batu(13, .135, 1.2), -8),
        *((F(9, 13 + 26 * i), "kuburan", "langkah_tanah", rek("jaket", 5.9, .22, .01, .1, .7, 60, 3500), -15) for i in range(8)), (F(9, 150), "setiap", "kunyah_nisan", kunyah_batu(2, .4), -14),
        # badan berubah
        (F(10, 22), "awalnya", "tepuk_perut", rangkai(1.4, *((.0 + .4 * i, rek("pukul", .73, .16, .004, .07, .75), 1) for i in range(3))), -13), (F(10, 214), "perutnya", "es_membeku", rangkai(1.0, *((t, rek("keripik", 2.15, .12, .002, .06, 1.7), g) for t, g in ((0, .6), (.16, .4), (.27, .8), (.42, .5), (.6, 1), (.78, .5)))), -8),
        (F(10, 236), "dingin", "gigi_gemeletuk", rangkai(1.0, *((.08 * i, rek("saklar", .24, .05, .002, .03, 1.8), .7 + .3 * (i % 2)) for i in range(11))), -14),
        *((F(11, f), "hidungnya", "mengendus", rek("ngorok", 8.9, .2, .05, .09, 1.7, 500, 9000), -14) for f in (6, 22, 38, 64)), (F(11, 90), "tanah basah", "hujan_jauh", rek("siram_wc", 8.4, 1.4, .3, .6, .8, 200, 5000), -18),
        (F(12, 130), "kulit", "retak_marmer", rangkai(2.6, *((t, rek("keripik", 7.95, .16, .003, .08, p, 150, 9000), g) for t, p, g in ((0, .9, .4), (.35, 1.1, .5), (.7, .8, .5), (1.0, 1.2, .6), (1.5, .85, .8), (1.9, 1.05, .7), (2.25, .75, 1)))), -12), *((F(12, f), "keras", "pipi_diketuk", tok(1.1), -5) for f in (262, 278, 294)),
        # bangun kaku
        (F(13, 1), "suatu malam", "jam_berdetak", rek("jam", 2.15, 3.9, .1, .4), -15), (F(13, 100), "kondisi", "nyamuk", rek("serangga", .5, .65, .2, .1, 3.2, 1200, 9000), -15), (F(13, 160), "kaku", "sengat_bengkok", rek("saklar", .24, .1, .002, .06, 2.4), -8), (F(13, 197), "gerak", "nyamuk_pergi", rek("serangga", 2.5, .6, .05, .35, 3.0, 1200, 9000), -16),
        *((F(14, f), "membangunkannya", "sendok_ke_batu", rangkai(.4, (0, rek("koin", 7.36, .35, .001, .2, 1.25), 1), (0, tok(1.3), .7)), -6) for f in (64, 92, 120)), (F(14, 180), "kaget", "mundur_kaget", kain(3.5, .5), -9),
        (F(15, 69), "muncul", "batu_bergeser", rek("sikat", 2.1, 1.4, .15, .4, .45), -10), *((F(15, f), k, "pahat_batu", rangkai(.25, (0, tok(1.25), 1), (.01, rek("keripik", 2.15, .12, .002, .07, 1.2), .5)), -8) for f, k in ((126, "ukiran"), (147, "nama"), (166, "lengkap"), (187, "dan"), (206, "tanggal"))),
        (F(16, 2), "lengkap", "tiup_debu", rek("angin", 50.8, .55, .02, .3, 1.3, 300), -11), (F(16, 71), "Selamat Pagi", "cahaya_menyapu", rek("angin", 58.0, 1.9, .6, .8, 1.2, 600), -19),
        # rumah sakit
        *((F(17, 1 + 15 * i), "panik", "langkah_lari", rek("pukul", .73, .14, .003, .07, .95 + .06 * (i % 2), 60, 4500), -12) for i in range(13)),
        (F(18, 20), "dokter", "alat_berdengung", rek("dengung_listrik", 0, 4.1, .3, .4, 1.1), -20), (F(18, 45), "menolak", "jas_dokter", kain(1.4, .4), -14),
        (F(19, 2), "tubuh Jule", "memindai", rangkai(1.6, *((.4 * i, rek("alarm", 1.08, .09, .004, .03, 1.2), .8) for i in range(4))), -15), (F(19, 104), "kipas", "alarm_bukan_pasien", rek("alarm", 1.08, .85, .01, .1, .85), -8),
        (F(20, 1), "yang suka", "kipas_berputar", rek("kipas", 1, 1.75, .1, .4), -16), *((F(20, 6 + 40 * i), "scroll", "swipe_layar", rek("jaket", 5.9, .14, .01, .08, 2.0, 700), -11) for i in range(3)),
        # kelurahan
        *((F(21, f), "melapor", "cap_stempel", rangkai(.3, (0, rek("pukul", .73, .18, .003, .08, .9), 1), (0, rek("kertas", 1.4, .12, .005, .06), .3)), -8) for f in (14, 36, 58, 80)), (F(21, 128), "kelurahan", "bel_loket", rek("koin", 10.28, .6, .001, .35, 1.0), -9),
        (F(22, 142), "berubah", "ktp_berubah", rangkai(.5, (0, rek("kertas", 1.4, .15, .005, .08), .8), (.10, rek("kertas", 1.4, .15, .005, .08, 1.2), .8), (.19, rek("kertas", 1.4, .15, .005, .08, 1.45), .9), (.25, rek("pukul", .73, .2, .003, .09, 1.5), .6)), -7), (F(22, 178), "nasi", "piring_mendarat", rangkai(.5, (0, rek("koin", 7.36, .35, .001, .2, .8), .8), (0, rek("pukul", .73, .14, .003, .07, 1.2), .8)), -7),
        *((F(23, 1 + 21 * i), "sein motor", "sein_klik", rek("saklar", .22 if i % 2 else .78, .12), -11) for i in range(1, 11)), (F(23, 232), "air terjun", "air_terjun", rek("siram_wc", 5.0, 1.9, .3, .6), -7),
        # akuarium
        (F(24, 2), "sampai", "air_beriak", rek("tuang", 1.2, 1.0, .1, .4, .8), -13), (F(24, 30), "sekarang", "tenggelam", rek("gelembung", 1.45, 1.4, .05, .4), -10), (F(24, 150), "akuarium", "mendarat_kerikil", rek("kertas", 1.4, .35, .01, .2, .5, 60, 4000), -13),
        *alas("akuarium_bergelembung", F(25, 1), 95.7, -20, "karena", "gelembung", 9000, 14.4), (F(25, 40), "dianggap", "lumut_tumbuh", rek("jaket", 1.4, 1.6, .2, .4, .55, 80, 3000), -14),
        *alas("jangkrik_malam", 95.76, 97.2, -20, "setiap malam"), *((F(26, 1 + 14 * i), "warga", "langkah_ronda", rek("jaket", 5.9, .2, .01, .1, .75, 60, 3500), -13) for i in range(4)),
        *((F(27, f), k, "kunyah_dalam_air", rek("keripik", a, .55, .03, .25, .5, 70, 1100), -8) for f, a, k in ((22, .8, "mendengar"), (53, 2.15, "mengunyah"), (84, 7.95, "pelan"), (146, .8, "di dalam"))), (F(27, 112), "pelan", "gigit_dalam_air", air(rek("keripik", 1.48, .5, .01, .2, .5, 70, 1400)), -7),
        (F(28, 4), "Jule", "gelembung_pelan", rek("gelembung", 18.0, 1.2, .1, .4, .9), -14), (F(28, 118), "sadar", "kaca_diketuk", rangkai(.5, (0, tok(1.5), 1), (.2, tok(1.45), .8)), -9),
        (F(29, 1), "nggak ada", "suara_di_balik_air", rek("gelembung", 5.65, 2.9, .3, .6, .7, 60, 1600), -14), *((F(29, 120 + 15 * i), "membantunya", "langkah_menjauh", rek("jaket", 5.9, .2, .01, .1, .65, 60, 1800), -14) for i in range(4)),
        (F(30, 3), "karena", "mikrofon_berdenging", rek("toa", .35, .75, .02, .2), -14), (F(30, 101), "Pak Presiden", "tepuk_tangan", tepuk(2.55), -12),
        # berenang, dugong
        (F(31, 34), "pelajaran", "berenang", rek("tuang", 1.0, .8, .1, .35, .75), -13), (F(31, 82), "ini", "kepala_kena_kaca", rangkai(.5, (0, rek("pukul", .73, .3, .003, .12, .7), 1), (0, tok(1.4), .45)), -5), (F(31, 150), "janganlah", "berenang", rek("tuang", 1.0, .75, .1, .3, .8), -13),
        (F(31, 194), "berenang", "kepala_kena_kaca", rangkai(.5, (0, rek("pukul", .73, .3, .003, .12, .65), 1), (0, tok(1.35), .45)), -4), (F(31, 210), "akuarium", "gelembung_kaget", rek("gelembung", 10.7, 1.2, .03, .4), -12),
        (F(32, 6), "bisa saja", "ayam_jago", rek("ayam_jago", 1.45, 1.0, .03, .3), -12), (F(33, 14), "kamu", "sirip_mengibas", rek("tuang", 1.0, .65, .05, .3, .7), -9), (F(33, 62), "menjadi", "sirip_mengibas", rek("tuang", 2.3, .55, .05, .25, .75), -10),
        (F(33, 110), "dugong", "gigit_nisan", gigit_batu(), -5),
    ]
    buat(P, CUE)
