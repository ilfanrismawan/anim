"""Subtitle, SFX, BGM, dan mix begadang-subuh: python scripts/buat_audio_sub.py [cek | teks | audio | video_masuk video_keluar]

Ukuran & posisi teks: postproduction/pengaturan_teks.json. `cek` = gambar contoh, `teks` = pasang ulang teks saja, `audio` = ganti audio saja (cepat).
Waktu kata dari postproduction/vo_alignment/whisper_words_raw.json, waktu SFX dari scripts/build_shot_scenes.py.
Keluaran: postproduction/capcut_handoff/"""
import sys
from pathlib import Path

A = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(A.parent / "tools/post"))
from horor import A7, BB, DM, GM, Horor, rek, ruang  # noqa: E402
from kit import Proyek, bisik_headset, debam, kalah, ketik, notif, pop, pukul, rangkai  # noqa: E402

DUR = 130.75
P = Proyek(A, "voice over begadang.mp3", DUR, "begadang")
P.subtitle([
    ("@0.0 Jam @0.3 tiga @0.78 malam. @1.42 Kamu @1.96 masih @2.18 push rank, @3.04 padahal @3.48 besoknya @3.88 sekolah.", 4.5),
    ("@4.84 Jule @5.5 di @5.6 voice chat: @6.36 \"Satu @6.64 lagi @7.08 dong, @7.4 sirit. @8.28 Tanggung.\"", 8.95),
    ("@9.14 Kata @9.38 kamu: @10.32 \"Gas.\" @11.14 Eh, @11.26 tahu-tahu @12.24 sudah @12.42 azan @12.68 subuh. @13.46 Alarm @13.72 sekolah @14.1 bunyi. @14.96 \"Lho… @15.14 sudah @15.66 pagi?\"", 16.3),
    ("@16.58 Gara-gara @17.02 nggak @17.18 sempat @17.46 tidur, @18.06 kamu @18.4 langsung @18.68 mandi @19.08 aja, @19.36 cabut @19.7 ke sekolah. @20.52 Mata @20.76 berat @21.36 banget.", 21.85),
    ("@22.0 Tapi @22.24 pas @22.4 pelajaran, @23.3 kamu @23.56 lihat @23.8 papan @24.06 tulis… @24.86 tulisannya @25.5 kayak @25.95 geser @26.58 pelan-pelan.", 27.5),
    ("@27.66 Kamu @27.92 kucek @28.16 mata. @28.46 Normal @29.1 lagi. @30.0 \"Ah, @30.28 salah @30.7 lihat @31.16 kali.\"", 31.6),
    ("@31.7 Tapi @31.96 pulang @32.38 sekolah, @32.8 Jule @33.4 nge-chat: @33.98 \"Mabar @34.2 lagi @34.4 yuk, @34.74 tanggung rank.\" @35.84 Jadi @36.2 malam @36.52 itu @36.92 kamu @37.28 begadang @37.94 lagi.", 38.5),
    ("@38.62 Jam @38.88 dua @39.06 malam, @39.58 lagi @40.0 khusyuk @40.52 mabar, @40.92 kamu @41.46 melirik @41.9 ke @42.0 pojok @42.28 kamar… @42.64 jaket @43.48 di @43.62 kursi @44.14 kayak @44.36 ada @44.62 orang @44.96 lagi duduk.", 45.6),
    ("@45.64 Jadi @45.92 kamu @46.32 nyalain @46.62 senter @46.9 HP. @47.58 \"Cuma @47.8 jaket. @48.8 Lega.\"", 49.28),
    ("@49.3 Tapi @49.8 habis @50.02 itu @50.34 kamu @50.82 merem sebentar, @51.66 nggak @51.78 kerasa. @52.32 Pas @52.72 melek… @53.48 jaketnya @54.02 kayak @54.62 pindah @54.9 posisi.", 55.35),
    ("@55.4 Jantung @56.5 dag- @57.0 dig-dug. @58.06 Kamu @58.32 nggak @58.48 berani @58.82 lihat @59.2 lagi @59.38 ke @59.54 jaket @59.82 itu. @60.36 Makin @60.58 dipikirin, @61.38 makin @61.74 serem.", 62.5),
    ("@62.58 Terus, @63.04 di @63.3 tengah @63.86 sepi @64.22 begini… @65.18 tiba-tiba @65.46 ada @65.74 yang @65.94 manggil @66.28 nama @66.5 kamu. @67.3 Pelan. @67.74 Dari @68.22 bawah @68.52 selimut.", 69.1),
    ("@69.26 INNAMAA @69.78 SYUDUDUU!!", 70.9),
    ("@71.14 Ternyata… @71.74 headset @72.34 nyelip @72.88 di @73.04 bawah @73.26 selimut. @73.84 Jule @74.3 dari @74.52 tadi @74.74 teriak: @75.44 \"WOI! @75.98 Kamu @76.14 ketiduran?! @76.94 Kita @77.14 kalah, @77.54 sirit!\"", 78.1),
    ("@78.16 Tiap @78.4 circle @78.88 pasti @79.32 punya @79.6 satu @79.92 yang @80.12 kayak @80.56 Jule. @81.24 Bilangnya @81.98 \"sekali @82.4 lagi\"… @83.2 ternyata @83.64 sampai @84.1 subuh.", 84.62),
    ("@84.66 Terus, @85.5 tiba-tiba @86.04 papan @86.28 tulis @86.6 gerak, @87.26 jaket @87.6 tiba-tiba @87.9 kayak @88.06 orang… @88.78 \"Itu @89.06 hantu @89.5 bukan, @89.75 sirit?\"", 90.3),
    ("@90.46 Sebenarnya @90.96 itu @91.18 otak @91.5 kamu @91.88 yang @92.02 kurang @92.24 tidur. @93.02 Otak @93.36 yang @93.5 capek @93.82 mulai @94.34 salah @94.58 nebak @95.0 apa @95.26 yang @95.42 dilihat @95.74 mata.", 96.25),
    ("@96.32 Makanya @97.0 urutannya @97.38 pas @97.72 sama @97.96 cerita @98.24 tadi: @98.86 habis @99.1 semalam @99.4 nggak @99.6 tidur, @100.32 benda @100.78 mati @101.34 jadi @101.6 kayak @102.02 gerak. @102.76 Besoknya, @103.64 jaket @104.0 disangka @104.36 orang.", 104.95),
    ("@105.04 Terus @105.36 pas @105.52 sudah @105.85 takut, @106.4 alarm @106.64 takut @107.08 di @107.18 otak @107.44 kamu @107.74 jadi @107.92 lebih @108.18 sensitif, @109.0 tapi @109.26 remnya @109.62 kendor. @110.42 Jadi @111.08 yang @111.1 sudah @111.32 agak @111.76 serem, @112.54 kerasa @112.98 jauh @113.46 lebih @113.6 serem.", 114.45),
    ("@117.32 Obatnya @117.78 cuma @117.98 satu: @118.66 molor, @119.36 tot. @119.88 Habis @120.1 molor, @120.76 otak @121.08 balik @121.32 normal. @121.96 Jadi @122.52 pas @122.64 Jule @122.96 nge-chat @123.28 lagi @123.82 \"sekali @124.0 lagi?\", "
     "@124.82 kamu @125.14 matiin @125.5 HP-nya, @126.22 atau @126.56 kamu @126.76 tonjok @127.18 aja @127.4 dadanya @127.68 sampai @128.08 bunyi @128.42 Netflix.", 129.1),
    ("@129.16 Besok @129.62 aku @129.74 bahas @130.0 apa @130.16 lagi?", 130.7),
], kartu=[(114.58, 117.2, "اَلْقِطَّةُ تَنَامُ عَلَى الْكُرْسِيِّ", r"Al-qiththatu tanaamu\N'alal kursiyyi", 480)],
    hook=[(36.0, 38.4, "*MALAM KEDUA*", 380), (78.3, 81.1, r"TIAP CIRCLE PASTI PUNYA\N*SATU JULE*", 380),
          (90.6, 92.4, "*BUKAN HANTU*", 380), (98.9, 102.5, r"*1 MALAM*\NNGGAK TIDUR", 380), (102.8, 104.9, r"*2 MALAM*\NNGGAK TIDUR", 380)])

P.perintah("renders/preview_final_vo.mp4", "renders/begadang_FINAL.mp4")

# SFX: (dtk, kata VO, nama, bunyi, dB terhadap VO). Rekaman asli CC0 lewat rek(); satu bunyi per kata yang jelas bendanya.
def malam(a, z, db):
    return [(t, "malam", "serangga_malam", rek("serangga", 0, min(20, z - t), .5, .8, 1, 1500), db) for t in [a + 19.2 * k for k in range(int((z - a) // 19.2) + 1)] if z - t > 1]


CUE = [
    *malam(0, 12.3, -24), (0.25, "jam tiga", "jam_berdetak", rek("jam", 2.15, 3.2, .02, .3), -12), *((t, "push rank", "ketuk_layar", ketik(), -17) for t in (2.2, 2.42, 2.75, 3.0)),
    (5.02, "voice chat", "masuk_voice_chat", notif((76, 83)), -13), (10.34, "Gas", "gas_motor", rek("motor", .4, .95, .02, .35, 1.1), -9), (12.45, "azan subuh", "ayam_jago", rek("ayam_jago", 1.45, 1.0, .03, .3), -11),
    (13.46, "alarm", "alarm_hp", rek("alarm", 1.08, 1.6, .01, .1), -11), (18.62, "mandi", "guyuran_air", rek("tuang", 1.0, .75, .05, .25), -9), (19.30, "cabut", "ambil_tas", rek("jaket", 5.83, .35), -11), (19.78, "sekolah", "pintu", rek("pintu", 2.22, .75), -9),
    (23.85, "papan tulis", "spidol", rek("pensil", 8.75, .9, hi=9000), -14), (25.95, "geser", "papan_bergeser", rek("sikat", 2.1, 1.4, .2, .4, .45), -14), (27.92, "kucek", "kucek_mata", rek("jaket", 4.5, .6), -13),
    (33.35, "nge-chat", "chat_jule", notif((84, 91)), -10), (35.86, "malam", "lampu_mati", rek("saklar", .2, .2, nada_=.8), -7), *malam(35.95, 49.2, -24),
    (38.65, "jam dua", "jam_berdetak", rek("jam", 4.15, 2.2, .02, .3), -12), *((t, "mabar", "ketuk_layar", ketik(), -17) for t in (40.0, 40.25, 40.5, 40.7)), (43.40, "jaket", "jaket_bergesek", rek("jaket", 1.4, .65, nada_=.85), -11),
    (46.36, "senter", "senter_diklik", rangkai(.25, (0, rek("saklar", .22, .12), 1)), -5), (53.50, "jaketnya", "jaket_bergesek", rek("jaket", 2.5, .6, nada_=.8), -10), (54.60, "pindah", "kursi_bergeser", rek("sikat", 4.15, .7, .05, .25, .5), -11),
    (55.45, "jantung", "detak_jantung", rek("jantung", 0, 7.0, .02, .8, 1.04, 45, 900), -8), (59.20, "lihat", "tarik_selimut", rek("jaket", 5.83, .9), -14), (63.0, "sepi", "jam_berdetak", rek("jam", 2.15, 6.0, .02, .3, 1.0), -17),
    (65.90, "manggil", "panggilan_samar", ruang(bisik_headset(1.1), 1.0, .4)[:60000], -15), (67.60, "pelan", "panggilan_samar", bisik_headset(1.2), -13), (68.50, "selimut", "selimut_bergerak", rek("jaket", 6.3, .5), -13),
    (71.74, "headset", "headset_diambil", rek("saklar", 1.2, .2, nada_=.6), -8), (73.00, "selimut", "selimut_dibuka", rek("jaket", 1.4, .6), -12), (77.10, "kalah", "layar_kalah", kalah(), -13), (81.98, "sekali lagi", "satu_jari", notif((84, 91)), -13), (83.75, "subuh", "ayam_jago", rek("ayam_jago", 1.45, .95, .03, .3), -11),
    (86.04, "papan tulis", "papan_bergeser", rek("sikat", 2.1, .9, .1, .3, .45), -13), (87.26, "jaket", "jaket_bergesek", rek("jaket", 1.4, .6, nada_=.8), -10), (88.20, "orang", "lampu_nyala", rek("saklar", .2, .2, nada_=.8), -5),
    (92.95, "capek", "otak_ngorok", rek("ngorok", 8.65, 1.2, .1, .3), -12), (94.34, "salah", "salah_tebak", rangkai(.4, (0, pop(300, .14), .8), (.16, pop(240, .16), .8)), -11),
    (98.90, "semalam", "jam_berdetak", rek("jam", 4.15, 1.3, .02, .2), -13), (100.60, "benda mati", "papan_bergeser", rek("sikat", 2.1, 1.4, .2, .4, .45), -13), (102.74, "besoknya", "lampu_mati", rek("saklar", .2, .2, nada_=.8), -8), (103.60, "jaket", "jaket_bergesek", rek("jaket", 1.4, .6, nada_=.8), -10),
    (106.40, "alarm", "alarm_otak", rek("alarm", 1.08, .55, .01, .05, .9), -10), (108.0, "sensitif", "alarm_otak", rek("alarm", 2.08, .55, .01, .05, 1.15), -11), (109.26, "rem", "rem_selip", rek("sikat", 4.15, .6, .02, .25, 1.5), -12),
    (111.30, "serem", "detak_jantung", rek("jantung", 0, 3.1, .02, .5, 1.1, 45, 900), -10), (115.40, "kucing", "kucing", rek("kucing", .7, .95, .02, .3), -10),
    (118.60, "molor", "ngorok", rek("ngorok", 29.1, 1.2, .1, .25), -10), (122.80, "nge-chat", "notif_jule", notif((84, 91)), -10), (125.14, "matiin", "layar_mati", rek("saklar", .78, .2), -7),
    (126.76, "tonjok", "ayunan", rek("angin", 51.2, .5, .25, .1, 1.8), -15), (127.40, "dadanya", "tonjokan", rek("pukul", .73, .24, .004, .06), -5), (128.15, "Netflix", "dentuman_generik", pukul(), -6), *malam(129.0, DUR, -24), (129.40, "besok", "notif_lagi", notif((84, 91)), -12),
]

# ---------------------------------------------------------------- BGM horor-misteri (resep foto-bertiga), mengikuti isi VO
M = Horor(DUR)
M.bed(0, 11.0, .95)
M.riser(13.4, 2.0, .04)                               # "tahu-tahu sudah azan subuh": waktu melompat, lalu alarm sendirian
M.bed(16.55, 21.9, .9, denyut=True)
for z in (22.0, 31.7, 42.6, 71.1, 78.1, 96.3, 105.0):
    M.riser(z, .8)
M.bed(22.0, 27.5, .9, mulai=2)                        # papan tulis bergeser
M.dengung(24.8, 27.6, 55, 0, .05)
M.kilap(25.4, 27.6, .014)
M.lapis(28.4, 31.5, (50, 57, 62, 66), .07, .6, .8)    # "normal lagi": lega palsu
M.piano(28.45, 66, .06, 2.6)
M.bed(31.7, 41.2, .9)
M.dengung(41.4, 46.3, 46.25, 0, .085)                 # melirik ke pojok: musik hilang, dengung naik
M.kilap(43.2, 46.3, .014)
M.lapis(47.5, 49.4, (50, 57, 62, 66), .07, .3, .6)    # cuma jaket
M.bed(49.4, 53.3, .8, tik=False, prog=(GM, A7))
M.sub(53.45, .10)
M.dengung(53.4, 62.5, 46.25, .02, .09)                # jantung
M.kilap(58.0, 62.5, .014)
M.dengung(62.6, 69.1, 43.65, .015, .04)               # S12: hampir hening
M.bed(71.2, 78.0, .85, denyut=True)
M.bed(78.15, 84.5, .9, okt=1)
M.dengung(84.65, 88.15, 46.25, .01, .09)              # lampu nyala 88,2 -> semua berhenti, hening sebelum jawaban
M.kilap(86.2, 88.15, .016)
M.sub(90.5, .09)
M.lapis(90.5, 96.4, (50, 53, 57, 60), .07, .8, .8)    # jawaban: tenang, gelap
M.bed(92.4, 104.9, .85, okt=1, prog=(DM, BB))
M.bed(105.05, 111.0, .95, denyut=True)
M.dengung(110.4, 114.3, 46.25, .01, .10)
M.kilap(111.2, 114.3, .018)
M.kotak_musik(117.15, 81, .07, 0, -20)                # setelah kalimat Arab
M.lapis(117.6, 121.9, (50, 57, 62, 66), .08, .8, .8)  # pagi: lega sungguhan
for k, m in enumerate((62, 66, 69, 66, 62)):
    M.piano(117.9 + k * .8, m, .06, 2.4)
M.bed(121.95, 126.1, .9)
M.dengung(126.2, 128.1, 46.25, .01, .07)
M.bed(129.15, DUR - .1, 1.0)                          # kembali ke motif awal -> loop
P.suara(CUE, M.hasil(2.6, .42), senyap=[(69.12, 70.95)])
if sys.argv[1:] == ["audio"]:
    P.ganti_audio(A / "renders/begadang_FINAL.mp4")
elif len(sys.argv) > 2:
    P.video(sys.argv[1], sys.argv[2])
