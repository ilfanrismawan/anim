"""Subtitle Indonesia live-uji-nyali dari rekaman VO: python scripts/buat_sub.py

Waktu kata dari postproduction/vo_alignment/whisper_words_raw.json (faster-whisper small, 21 Des 2026).
Keluaran: postproduction/capcut_handoff/subtitle_liveujinyali.ass, subtitle_id_words.srt, subtitle_id_chunks.srt"""
import sys
from pathlib import Path

A = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(A.parent / "tools/post"))
from kit import Proyek  # noqa: E402

DUR = 203.55
P = Proyek(A, "voice over.mp3", DUR, "liveujinyali")
P.subtitle([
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
    ("@109.92 Tapi @110.6 di @110.84 komentar @111.3 muncul @112.0 akun @112.44 Pak @112.74 RT @113.18 asli.", 113.8),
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
], kartu=[(62.9, 65.32, "اَلْجَارُ يَبِيْعُ الْبَطِّيْخَ", "Al-jaaru yabii'ul-baththiikh", 480)])
