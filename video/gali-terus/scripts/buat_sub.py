"""Subtitle Indonesia gali-terus dari rekaman VO: python scripts/buat_sub.py

Waktu kata: postproduction/kata_whisper.json, awal kata sesudah jeda digeser ke ujung hening (ffmpeg silencedetect).
Isi mengikuti ucapan VO, bukan naskah: "anak panti" (tanpa "asuhan"), "tukang rongsok", "dokter menjawab".
"mah" -> "sih" dan "KEPROK ATUH!!" -> "TEPUK TANGAN DONG!!" karena subtitle berbahasa Indonesia.
Keluaran: postproduction/capcut_handoff/subtitle_galiterus.ass, subtitle_id_words.srt, subtitle_id_chunks.srt"""
import sys
from pathlib import Path

A = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(A.parent / "tools/post"))
from kit import Proyek  # noqa: E402

P = Proyek(A, "dark joke.mp3", 88.346, "galiterus")
P.subtitle([
    ("@0.0 Kalau @0.22 kamu @0.48 gali @0.72 lubang @1.10 di @1.24 belakang @1.48 rumah,", 1.95),
    ("@2.21 terus @2.30 anakmu @2.72 nanya,", 3.12),
    ("@3.52 \"Yah, @4.14 kenapa @4.50 Ibu @4.70 pucat @4.98 banget?\"", 5.50),
    ("@5.89 Bilang @6.16 aja,", 6.62),
    ("@6.86 \"Diam!", 7.30),
    ("@7.42 Gali @7.72 terus!\"", 8.20),
    ("@8.56 Selamat!", 9.07),
    ("@9.43 Kamu @9.70 mendapatkan @10.20 tempat @10.83 peristirahatan.", 11.61),
    ("@12.13 Tapi…", 12.81),
    ("@13.09 istri @13.30 kamu @13.54 hilang.", 14.16),
    ("@14.37 Polisi @14.74 bilang,", 15.10),
    ("@15.38 siap-siap @15.90 untuk @16.08 kemungkinan @16.58 terburuk.", 16.97),
    ("@17.30 Jadi @17.54 bajunya", 18.05),
    ("@18.36 kamu @18.52 ambil @18.84 lagi @19.22 dari @19.40 tukang @19.62 rongsok.", 20.12),
    ("@20.44 INNAMAA @21.08 SYUDUDUU!!", 22.18),
    ("@22.71 Sekarang @23.06 kamu @23.28 ngerasa @23.54 sepi,", 24.09),
    ("@24.29 jadi @24.58 pacaran @25.12 sama @25.34 anak @25.58 panti.", 26.03),
    ("@26.29 Nggak @26.50 perlu @26.78 minta @27.06 restu,", 27.63),
    ("@27.73 tinggal @27.94 bawa @28.16 bunga,", 28.68),
    ("@28.86 orang @29.02 tuanya @29.28 udah @29.63 kumpul @30.08 di @30.22 satu @30.36 tempat.", 30.75),
    ("@31.25 Masalahnya,", 31.98),
    ("@32.28 yatim @32.60 piatu @32.92 itu @33.20 kalau @33.42 main @33.62 petak @33.90 umpet", 34.25),
    ("@34.36 jago @34.80 banget.", 35.30),
    ("@35.51 Sampai @35.86 sekarang @36.10 aja", 36.50),
    ("@36.72 belum @36.96 ada @37.36 yang @37.56 nyariin.", 38.08),
    ("@38.53 Pas @38.66 punya @38.86 anak @39.04 lagi,", 39.53),
    ("@39.72 kamu @39.86 nanya,", 40.31),
    ("@40.68 \"Dok,", 40.92),
    ("@41.25 bayi @41.52 saya @41.66 mirip @41.94 siapa?\"", 42.47),
    ("@42.83 Dokter @43.10 menjawab,", 43.60),
    ("@43.92 \"Mirip @44.18 ibunya,", 44.89),
    ("@45.10 sama-sama @45.66 nggak @45.92 selamat.\"", 46.40),
    ("@52.79 Kakek @53.12 dulu @53.24 juga @53.48 minta", 53.74),
    ("@53.74 alat @53.96 bantu @54.22 napasnya @54.64 jangan @54.84 dicabut.", 55.42),
    ("@55.67 Kamu @55.98 nggak @56.12 tega,", 56.72),
    ("@57.02 tapi @57.18 baterai @57.50 HP @58.09 tinggal @58.50 2%.", 59.15),
    ("@59.45 Abu @59.80 Kakek @60.22 disimpan @60.62 di @60.76 toples @60.94 dapur.", 61.47),
    ("@61.59 Eh, @61.92 pas @62.20 Lebaran,", 62.80),
    ("@63.04 tamu @63.32 malah @63.56 muji @63.96 kopinya.", 64.56),
    ("@64.90 Sekarang @65.44 Kakek @66.00 benar-benar @66.70 ada", 67.04),
    ("@67.04 di @67.22 hati @67.42 semua @67.60 orang.", 68.03),
    ("@68.27 Sebagian @68.72 di @68.86 lambung.", 69.46),
    ("@69.88 Capek @70.40 ngurus @70.60 keluarga,", 71.12),
    ("@71.12 kamu @71.60 jadi @71.76 kanibul.", 72.49),
    ("@72.67 Tapi @72.94 pas @73.14 pulang @73.38 telat,", 73.76),
    ("@73.87 istrimu @74.32 ngambek.", 74.80),
    ("@74.95 Makan @75.28 malamnya @75.64 udah @75.78 dingin.", 76.34),
    ("@76.34 Padahal @76.90 tadi @77.06 sore,", 77.40),
    ("@77.60 istrimu @78.02 masih @78.20 teriak-teriak.", 78.97),
    ("@79.24 Akhirnya @79.82 kamu @80.38 kabur @80.70 ke @80.82 hutan", 81.08),
    ("@81.08 bareng @81.36 psikopat.", 81.80),
    ("@81.99 Pas @82.26 kamu @82.46 bilang @82.66 takut,", 83.14),
    ("@83.33 dia @83.48 jawab,", 83.90),
    ("@84.21 \"Kamu @84.48 sih @84.60 enak,", 85.14),
    ("@85.33 saya @85.64 nanti @85.94 pulangnya @86.24 sendirian.\"", 87.05),
    ("@87.17 TEPUK @87.48 TANGAN @87.74 DONG!!", 88.25),
], kartu=[(46.90, 49.55, "خَلْفَ كُلِّ ابْتِسَامَةٍ هَادِئَةٍ", "Khalfa kulli ibtisaamatin haadi'atin,"),
          (50.30, 52.50, "عَاصِفَةٌ تَنْتَظِرُ الْاِنْفِجَارَ", "'aashifatun tantazhirul-infijaar.")])
