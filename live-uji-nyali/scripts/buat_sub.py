"""Subtitle Indonesia live-uji-nyali dari rekaman VO: python scripts/buat_sub.py

Waktu kata dari postproduction/vo_alignment/whisper_words_raw.json (faster-whisper small, 21 Des 2026).
Keluaran: postproduction/capcut_handoff/subtitle_liveujinyali.ass, subtitle_id_words.srt, subtitle_id_chunks.srt"""
import sys
from pathlib import Path

A = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(A.parent / "tools/post"))
from kit import Proyek  # noqa: E402
sys.path.insert(0, str(A / "scripts"))
import re  # noqa: E402
import timemap as T  # noqa: E402

# Semua waktu di bawah = timeline VO LAMA ("voice over.mp3"); M() memetakannya ke VO final (voice_over_final.wav,
# sesudah tambalan ElevenLabs). Baris 111 dtk: "akun Pak RT asli" -> "akun Pak Wowo asli" (tambalan).


def M(lines):
    return [(re.sub(r"@(\d+(?:\.\d+)?)", lambda m: "@%.3f" % T.remap(float(m.group(1))), txt), round(T.remap(end), 3))
            for txt, end in lines]


DUR = T.DUR_NEW
P = Proyek(A, "postproduction/capcut_handoff/voice_over_final.wav", DUR, "liveujinyali")
P.subtitle(M([
    ("@0.0 Kamu @0.4 lihat @0.64 itu? @1.12 Ada @1.64 yang @1.8 berdiri @2.34 di @2.5 belakang @2.84 kamu, @3.3 Asep!", 3.62),
    ("@3.86 Asep @4.4 Stum @4.66 lagi @4.94 live @5.3 uji @5.54 nyali @5.84 di @6.04 rumah @6.22 terbengkalai @6.88 ujung gang.", 7.4),
    ("@7.7 Semua @8.34 penonton @8.7 lihat, @9.4 kecuali @10.2 Asep @10.46 Stum.", 10.9),
    ("@11.3 Padahal @11.76 sorenya, @12.6 Pak @12.78 Wowo @13.14 sudah @13.36 kasih @13.64 tahu.", 14.0),
    ("@14.42 Sep, @15.14 di @15.36 rumah @15.58 itu @16.08 jangan @16.5 joget @16.92 dance @17.24 Brazil. @18.38 Angker!", 18.96),
    ("@19.26 Gara-gara @19.82 Jule. @20.76 Jule @21.34 malah @21.64 menantang:", 22.18),
    ("@22.46 Berani @22.78 nggak @23.0 live @23.28 di @23.44 rumah @23.64 kosong? @24.3 Supaya @24.82 agar @25.22 biar @25.48 masuk @25.86 FYP.", 26.46),
    ("@26.7 Baru @26.98 buka @27.22 live, @27.98 Asep @28.2 langsung:", 28.58),
    ("@28.6 Halo @29.18 guys, @30.12 aku @30.54 Asep @31.02 Stum!", 31.36),
    ("@31.7 Langsung @32.28 saja @32.5 Asep @32.8 Stum @33.06 joget @33.44 dance @33.74 Brazil.", 34.22),
    ("@34.76 Habis @35.0 itu, @35.38 sosok @36.08 di @36.18 ujung @36.4 lorong @36.7 itu @37.02 mulai @37.32 jalan, @38.14 terus @38.3 membangun @38.76 jalan @39.02 tol.", 39.64),
    ("@39.72 Jadi @40.16 tugas @40.7 kamu @41.02 cuma @41.16 satu:", 41.54),
    ("@42.0 Keluarkan @42.7 Asep @42.98 Stum @43.32 dari @43.54 rumah @43.72 itu, @44.4 sebelum @44.84 sosoknya @45.36 menelan @45.96 Asep @46.14 Stum @46.38 bulat-bulat.", 46.74),
    ("@47.08 Kamu @47.44 mengetik: @48.22 \"Keluar, @48.7 Sep!\"", 48.86),
    ("@49.36 Tapi @49.84 komentarnya @50.68 ketimbun @51.22 gift @51.62 karedok @52.12 dari @52.36 akun @52.72 Toko @53.16 Material @53.64 Haji Kawe.", 54.28),
    ("@54.7 Tahu-tahu @56.12 sosoknya @56.64 sudah @56.94 di @57.12 tengah @57.34 lorong.", 57.68),
    ("@57.68 Di @58.2 sebelah @58.5 kamu, @59.12 Abel @59.42 Gehu @59.82 yang @60.0 tidur @60.84 tiba-tiba @61.06 ngelantur, @61.56 mengigau:", 62.3),
    ("@65.64 Jadi @66.02 kamu @66.76 menelepon @67.38 Asep @67.62 Stum.", 67.98),
    ("@68.38 Tapi @68.8 Asep @69.24 Stum @69.52 menolak, @70.24 soalnya @70.72 HP-nya @71.52 lagi @71.78 ngambek, @72.42 minta @72.9 dibeliin @73.26 risoles @73.64 matcha @74.2 isi @74.44 Vario @74.86 160 @75.34 cc.", 76.14),
    ("@76.38 Asep @77.02 Stum @77.26 ngomong @77.66 ke @77.82 HP-nya:", 78.3),
    ("@78.58 \"Iya @78.9 dong, @79.8 ini @79.98 kerja @80.34 dulu, @81.2 live @81.38 dulu.", 81.74),
    ("@81.76 Nanti @82.78 kalau @83.18 sudah @83.46 ada @83.88 yang @84.14 kasih @84.44 gift, @85.22 aku @85.54 beyiin @86.0 kamu @86.3 ricoles @86.74 matcha @87.42 ici @87.82 valio @88.3 160 @89.08 cece.\"", 89.9),
    ("@90.28 Waktu @90.5 Asep @90.82 Stum @91.06 menunduk, @91.76 sosoknya @92.28 tiba-tiba @93.02 kayak @93.2 pak dalang @93.48 bawa @93.8 wayang, @94.08 Jekjeknong.", 95.0),
    ("@95.2 Sudah @95.56 di @95.8 belakang @96.06 punuknya.", 96.54),
    ("@96.92 Asep @97.48 akhirnya @97.9 menoleh @98.38 sedikit, @98.7 pelan…", 99.1),
    ("@99.44 INNAMAA @100.12 SYUDUDUU!!", 100.95),
    ("@101.4 Ternyata @102.06 Pak @102.48 Wowo.", 103.1),
    ("@103.28 Sep, @104.02 iuran @104.4 sampah. @105.42 Tiga @105.7 bulan.", 106.14),
    ("@106.64 Mau @106.76 dibayar @107.4 atau @107.76 mau @107.94 dibungakan?", 108.58),
    ("@109.04 Semua @109.46 lega.", 109.9),
    ("@109.92 Tapi @110.6 di @110.84 komentar @111.3 muncul @111.839 akun @112.334 Pak @112.648 Wowo @113.233 asli.", 113.8),
    ("@113.94 Sep, @114.74 aku @115.08 di @115.28 rumah.", 116.0),
    ("@116.22 Terus @116.58 yang @116.94 tadi… @117.4 siapa?", 118.28),
    ("@118.8 Jadi @119.2 kamu @119.92 kirim @120.22 gift @120.56 paling @120.98 mahal.", 121.48),
    ("@121.8 Asep @122.08 Stum @122.32 membaca @122.88 sekeras-kerasnya, @123.48 sekeras @124.24 burok:", 124.56),
    ("@124.9 \"Makasih, @125.92 kamu @126.38 @666!\"", 127.7),
    ("@128.16 Hantu @128.62 mana @128.82 hantu? @129.72 Aku @130.04 nggak @130.38 takut!", 131.02),
    ("@131.36 Asep @131.7 Stum @132.06 ganti @132.5 ke @132.62 kamera @132.94 depan.", 133.36),
    ("@133.62 Tapi @134.06 tangan @134.68 yang @134.8 memegang @135.14 HP… @135.6 bukan @136.2 tangan @136.58 Asep @136.86 Stum.", 137.18),
    ("@137.5 Pak @137.72 Wowo @138.12 mengirim @138.38 voice @138.72 note:", 138.96),
    ("@138.98 Yang @139.44 di @139.62 rumah @139.78 itu @140.28 nggak @140.5 punya @140.86 TikTok.", 141.3),
    ("@141.46 Dia @141.92 meminjam @142.62 akun @142.94 TikTok,", 143.46),
    ("@143.74 terus @144.08 kedengaran @144.74 Asep @145.2 lagi @145.42 joget @145.84 dance @146.12 Brazil.", 146.7),
    ("@147.06 Asep @147.4 Stum @147.66 nggak @147.88 dengar. @148.7 Batu @149.04 banget, @149.46 nggak @149.86 nurut.", 150.14),
    ("@150.48 Asep @150.9 Stum @151.18 telat.", 151.68),
    ("@151.94 Hantunya @152.44 keburu @152.88 membangun @153.3 masjid.", 153.72),
    ("@154.0 Menakut-nakuti @154.78 Asep @155.06 Stum @155.42 biar @155.86 dia @156.1 kepanasan.", 156.82),
    ("@157.06 INNAMAA @157.6 SYUDUDUU!!", 158.2),
    ("@158.56 Aku @159.12 jadi @159.54 ditakut-takuti @160.34 begini…", 160.56),
    ("@161.28 Panas… @162.48 panas… @163.6 badan @163.96 ini… @164.22 pusing… @165.92 pusing… @167.12 kepala @167.62 ini…", 168.0),
    ("@168.0 Langsung @168.94 saja @169.16 Asep @169.44 Stum @169.64 lari-larian, @170.6 kelabakan,", 171.24),
    ("@171.58 celana @171.82 baggy @172.18 melorot @172.78 kayak @173.08 Tenxi.", 173.6),
    ("@174.0 Asep @174.3 Stum @174.54 lari @174.7 ke @175.34 rumah @175.7 Abel @175.92 Gehu,", 176.28),
    ("@176.6 gedar-gedor @177.24 ke @177.36 pintunya. @178.22 Tok, @178.56 tok, @178.68 tok!", 178.78),
    ("@179.1 Siapa @179.5 yang @179.9 mengetuk @180.14 jam @180.34 segini?", 180.7),
    ("@181.06 Jule @181.46 mengkhawatirkan @182.68 teman-temannya.", 183.44),
    ("@183.9 Terus, @184.46 TikTok @184.72 Asep @185.0 Stum @185.38 tiba-tiba @185.8 live.", 186.22),
    ("@186.6 Tiba-tiba @187.2 sosok @188.06 itu @188.3 sedang @188.62 joget @189.02 pargoy.", 189.58),
    ("@190.08 Jule @190.54 yang @190.74 sedang @191.0 memantau @191.54 Asep @191.84 Stum @192.08 di @192.24 HP,", 192.6),
    ("@192.86 kemudian @193.2 berteriak:", 193.74),
    ("@193.98 \"!!!", 194.6),
    ("@194.86 SERAM @195.16 BANGET!!!\"", 195.94),
    ("@195.96 Habis @196.64 itu, @197.38 Asep @197.66 Stum @197.98 dan @198.12 Abel @198.4 Gehu @198.78 langsung @199.44 salat @199.76 zuhur @200.04 online,", 200.38),
    ("@200.4 bareng @201.0 teman-temannya @201.86 Jule @202.22 lewat @202.74 video @202.98 call.", 203.3),
], ), kartu=[(T.remap(62.9), T.remap(65.32), "اَلْجَارُ يَبِيْعُ الْبَطِّيْخَ", "Al-jaaru yabii'ul-baththiikh", 480)])

# ======================================================================= SFX & BGM (python scripts/buat_sub.py)
# Semua detik ditulis di timeline LAMA (sama dengan subtitle di atas); R() memetakannya ke VO final.
# Rekaman asli CC0 lewat rek() (tools/post/sfx_cc0), satu bunyi per benda/aksi yang disebut VO.
# Bunyi layar HP (notif, gift, telepon) memang digital, jadi pakai sintesis kit.
sys.path.insert(0, str(A.parent / "tools/post"))
from horor import DM, BB, GM, A7, Horor, rek, ruang  # noqa: E402
from kit import bisik_headset, ketik, koin, notif, pop, rangkai  # noqa: E402
import numpy as np  # noqa: E402

R = T.remap
P.perintah("renders/animatic.mp4", "renders/liveujinyali_FINAL.mp4")


def amb(nama, a, z, db, a0=0., per=19.0, **kw):
    """Suasana diulang per `per` detik (rekaman pendek disambung)."""
    out, t = [], a
    while z - t > 1:
        out.append((t, "suasana", nama.split("|")[-1], rek(nama.split("|")[0], a0, min(per + .6, z - t), .6, .8, **kw), db))
        t += per
    return out


def tok(nd=1.0):          # ketukan pintu kayu: pukulan pendek, nada tinggi, tanpa ekor
    return rek("pukul", .73, .16, .002, .07, nd, 90, 5000)


def langkah(a, z, jeda=.27):
    return [(t, "lari-larian", "langkah_lari", rek("pukul", .73, .14, .002, .08, .55 + .06 * (k % 2), 50, 2500), -16)
            for k, t in enumerate(np.arange(a, z, jeda))]


def nada_tunggu(n=2):     # nada sambung telepon "tuut… tuut"
    u = np.arange(int(.9 * 44100)) / 44100
    x = (np.sin(2 * np.pi * 425 * u)) * (u < .55)
    return np.concatenate([x] * n)




CUE = [
    # S01–S02: live di rumah kosong / kamar gelap
    *amb("angin|angin_rumah_kosong", 0, 11.3, -26, 2.0, nada_=.8, lo=60, hi=3000),
    (0.45, "lihat itu", "komentar_masuk", pop(900, .07), -16), (1.2, "berdiri", "komentar_masuk", pop(1000, .07), -17), (2.4, "belakang", "komentar_masuk", pop(950, .07), -16),
    (4.94, "live", "notif_live", notif((79, 86)), -13), *((t, "penonton", "komentar_masuk", pop(900 + 60 * k, .06), -18) for k, t in enumerate((8.4, 8.6, 8.75, 8.95))),
    # S03 kilas balik sore, S04 Jule
    (13.36, "kasih tahu", "pagar_berderit", rek("pintu", 2.22, .75, nada_=.85), -14),
    (20.76, "Jule", "video_call_masuk", notif((76, 83)), -12), (25.48, "masuk FYP", "notif_fyp", notif((84, 91)), -13),
    # S05–S07 live, joget, jalan tol
    (27.22, "buka live", "notif_live", notif((79, 86)), -12), (28.3, "ring light", "ring_light_klik", rek("saklar", .22, .12), -9),
    *amb("dengung_listrik|dengung_rumah", 31.7, 47.0, -28, 0, per=4.0, nada_=.7),
    (35.38, "sosok", "lantai_berderit", rek("pintu", 6.0, .8, .01, .3, .7), -15),
    *((t, "jalan tol", "aspal_ditaruh", rek("pukul", .73, .24, .004, .08, .5, 40, 2500), -10) for t in (38.3, 38.75, 39.15)),
    (39.35, "jalan tol", "cone_plastik", rek("snare", .04, .35, nada_=.6), -18),
    # S08–S09 tugas maneh, komentar tenggelam
    (46.0, "menelan", "telan", rek("tuang", 1.0, .75, .05, .25, .6), -16),
    *((t, "mengetik", "ketik_hp", ketik(), -16) for t in (47.5, 47.68, 47.86, 48.05, 48.24)), (48.75, "Sep", "kirim_komentar", pop(700, .08), -12),
    (51.22, "gift", "hujan_gift", koin(), -10), (51.5, "karedok", "gift_koin", rek("koin", .16, 1.3, .01, .4), -13), (52.8, "Toko Material", "gift_koin", rek("koin", 1.98, 1.0, .01, .4), -15),
    # S10–S11 sosok di tengah lorong, Abel mengigau
    (55.2, "tahu-tahu", "ketawa_hihihi", ruang(rek("tawa", 4.3, 1.4, .05, .5, 1.35, 400, 7000), 1.6, .55), -22),
    (59.3, "tidur", "ngorok", rek("ngorok", 8.65, 1.6, .1, .4), -14), (61.2, "ngelantur", "ngorok", rek("ngorok", 29.1, 1.2, .1, .3), -16),
    # S12–S13 telepon, HP ngambek, Vario
    (66.8, "menelepon", "nada_sambung", nada_tunggu(2), -18), (69.6, "menolak", "telepon_ditolak", rangkai(.5, (0, pop(480, .12), 1), (.18, pop(360, .14), 1)), -13),
    (74.5, "Vario", "motor_vario", rek("motor", .4, .95, .02, .35, 1.1), -11), (85.3, "gift", "gift_koin", rek("koin", 7.4, .9), -16), (88.4, "valio", "motor_vario", rek("motor", .35, .8, .03, .3, 1.15), -16),
    # S14–S15 dalang & wayang, menoleh
    (90.9, "menunduk", "hoodie_gesek", rek("jaket", 1.4, .6), -14),
    (93.25, "dalang", "kendang_dung", rek("pukul", .73, .3, .004, .1, .5, 40, 900), -10), (93.55, "wayang", "kendang_tak", rek("pukul", .73, .16, .002, .06, 1.4, 300, 6000), -13),
    (94.1, "Jekjeknong", "kendang_dung", rek("pukul", .73, .3, .004, .1, .45, 40, 900), -10),
    (97.9, "menoleh", "hoodie_gesek", rek("jaket", 2.5, .6, nada_=.8), -13), (98.6, "pelan", "detak_jantung", rek("jantung", 0, .85, .02, .3, 1.1, 45, 900), -10),
    # S16–S17 Pak Wowo, akun asli
    (101.35, "ternyata", "lampu_nyala", rek("saklar", .2, .2, nada_=.8), -6), (104.05, "iuran sampah", "buku_iuran", rek("kertas", 1.76, .7, .01, .2), -11),
    *((t, "dibungakan", "kalkulator", ketik(), -14) for t in (107.45, 107.6, 107.75)),
    (110.84, "komentar", "komentar_masuk", pop(900, .07), -12), (116.5, "yang tadi", "pintu_berderit", rek("pintu", 8.22, 1.0, .02, .4, .75), -14),
    # S18–S20 gift termahal, burok, kamera depan
    (120.25, "gift", "gift_mahal", koin(), -9), (120.5, "paling mahal", "gift_koin", rek("koin", 1.98, 1.2, .01, .4), -12),
    (123.5, "sekeras", "kendang_dung", rek("pukul", .73, .3, .004, .1, .5, 40, 900), -9), (123.72, "burok", "kendang_tak", rek("pukul", .73, .16, .002, .06, 1.4, 300, 6000), -12),
    (124.0, "burok", "terompet_toa", rek("toa", .35, .75, .02, .15), -12),
    (126.5, "@666", "bisikan_samar", ruang(bisik_headset(1.2), 1.2, .45), -19),
    (132.1, "kamera depan", "kamera_dibalik", rek("saklar", .78, .2), -9), (135.6, "bukan", "detak_jantung", rek("jantung", 0, 1.6, .02, .4, 1.0, 45, 900), -9),
    # S21–S22 voice note, batu
    (137.6, "voice note", "voice_note", notif((84, 91)), -13), (148.75, "batu", "batu_jatuh", rek("pukul", .73, .3, .004, .12, .42, 40, 1800), -8),
    # S23 masjid, S25 kepanasan
    *((t, "membangun", "bata_disusun", rek("pukul", .73, .14, .002, .06, 1.05 + .08 * k, 200, 6000), -14) for k, t in enumerate((152.4, 152.62, 152.84, 153.06))),
    (153.35, "masjid", "toa_masjid", rek("toa", .6, .8, .02, .2), -14), (156.0, "kepanasan", "uap_panas", rek("ketel", 30.0, 1.0, .2, .4), -18),
    (161.2, "panas", "mendesis", rek("air_mendidih", 2.0, 6.6, .4, 1.0), -22), (163.9, "badan", "asap", rek("ketel", 40.0, 1.6, .3, .6), -20),
    # S26–S27 lari ke rumah Abel, ketuk pintu
    *amb("serangga|serangga_malam", 168.0, 181.0, -24, 0, hi=8000, lo=1500), *langkah(168.95, 171.4), *langkah(174.5, 176.3),
    (172.2, "melorot", "celana_melorot", rek("jaket", 5.83, .55, nada_=.75), -11),
    *((t, "gedar-gedor", "gedor_pintu", tok(.85), -7) for t in (176.65, 176.9, 177.15, 177.4)),
    *((t, "tok", "ketuk_pintu", tok(1.0), -7) for t in (178.22, 178.56, 178.68)),
    # S28–S29 Jule, live pargoy, teriak
    (184.75, "live", "notif_live", notif((79, 86)), -11), (193.98, "berteriak", "hp_hampir_jatuh", rek("jaket", 4.5, .5), -14),
    # S30 siang, salat zuhur online
    *amb("kipas|kipas_angin_siang", 196.0, 203.5, -27, .5, per=8.0),
    (200.45, "video call", "video_call_masuk", notif((76, 83)), -14),
]
CUE = [(R(t), *c) for t, *c in CUE]

# ----------------------------------------------------------------- BGM horor-misteri, babak per babak (timeline lama)
M = Horor(DUR)
M.dengung(R(0), R(3.8), 46.25, .05, .08)                    # konflik frame 1: sosok sudah berdiri
M.kilap(R(1.0), R(3.8), .012)
M.bed(R(3.86), R(11.2), .9)
M.lapis(R(11.3), R(17.9), (50, 57, 62, 66), .06, .8, .5)    # kilas balik sore: hangat tapi tetap gelap
M.piano(R(11.4), 62, .05, 2.6)
M.sub(R(18.38), .10)                                        # "Angker!"
M.dengung(R(18.38), R(19.2), 43.65, .06, .02)
M.bed(R(19.26), R(26.6), .85, denyut=True)
M.bed(R(26.7), R(34.7), .9, okt=1, denyut=True)
M.dengung(R(34.76), R(39.7), 46.25, .02, .09)               # sosok mulai jalan, membangun jalan tol
M.kilap(R(37.0), R(39.7), .013)
M.bed(R(39.72), R(54.6), .9, denyut=True, prog=(DM, BB))
M.riser(R(54.7), .8)
M.dengung(R(54.7), R(57.6), 46.25, .03, .09)
M.bed(R(57.68), R(62.6), .7, tik=False, prog=(GM, A7))
M.kotak_musik(R(65.4), 81, .06, 0, -20)                     # sesudah kalimat Arab
M.bed(R(65.64), R(78.5), .85)
M.bed(R(78.58), R(90.2), .8, okt=1)
M.dengung(R(90.28), R(99.4), 46.25, .01, .10)               # wayang di belakang punuk -> INNAMAA
M.kilap(R(95.2), R(99.4), .016)
M.riser(R(99.44), 1.4, .04)
M.lapis(R(101.4), R(108.9), (50, 53, 57, 62), .07, .3, .6)  # ternyata Pak Wowo: lega palsu
M.piano(R(101.5), 62, .06, 2.6)
M.lapis(R(109.04), R(110.5), (50, 57, 62, 66), .07, .3, .4)
M.sub(R(113.2), .10)                                        # akun Pak Wowo asli
M.dengung(R(110.6), R(118.6), 46.25, .02, .10)
M.kilap(R(114.0), R(118.6), .016)
M.bed(R(118.8), R(131.3), .9, denyut=True)
M.bed(R(131.36), R(133.6), .8, tik=False)
M.dengung(R(133.62), R(137.4), 43.65, .015, .05)            # musik hilang: tangan bukan tangan Asep
M.bed(R(137.5), R(150.4), .85, prog=(DM, BB))
M.dengung(R(150.48), R(157.0), 46.25, .02, .10)             # masjid mini
M.kilap(R(154.0), R(157.0), .016)
M.riser(R(157.06), 1.0, .04)
M.bed(R(158.56), R(167.9), .85, denyut=True)
M.bed(R(168.0), R(173.9), .95, okt=1, denyut=True)          # lari-larian
M.bed(R(174.0), R(180.9), .8)
M.dengung(R(181.06), R(193.9), 46.25, .02, .09)             # live: sosok joget pargoy sendirian
M.kilap(R(186.6), R(193.9), .015)
M.riser(R(193.98), .9, .035)
M.lapis(R(195.96), DUR - .2, (50, 57, 62, 66), .07, .9, 1.2)  # siang, salat zuhur online: tenang
for k, m in enumerate((62, 66, 69, 66)):
    M.piano(R(196.2) + k * 1.1, m, .05, 2.6)
P.suara(CUE, M.hasil(2.6, .42), senyap=[(R(99.4), R(100.95)), (R(157.0), R(158.25))])
if sys.argv[1:] == ["audio"]:
    P.ganti_audio(A / "renders/liveujinyali_FINAL.mp4")
elif len(sys.argv) > 2:
    P.video(sys.argv[1], sys.argv[2])
