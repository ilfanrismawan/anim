"""Subtitle Indonesia Dukun AS dari rekaman VO: python scripts/buat_sub.py

Waktu kata: postproduction/vo_alignment/whisper_words_raw.json (faster-whisper), akhir baris dicek dengan jeda suara.
Keluaran di postproduction/capcut_handoff: subtitle_dukunas.ass, subtitle_id_words.srt, subtitle_id_chunks.srt"""
import sys
from pathlib import Path

A = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(A.parent / "tools/post"))
from kit import Proyek  # noqa: E402

P = Proyek(A, "voice over dukun orang hilang.mp3", 108.930, "dukunas")
BARIS = [
    ("@0.0 Orang @0.4 yang @0.56 kamu @0.72 antar @1.1 ini,", 1.55), ("@1.72 hilang.", 2.38),
    ("@2.64 Dan @2.94 sebelum @3.32 hilang,", 3.8), ("@4.0 dia @4.16 cuma @4.4 bilang:", 4.88),
    ("@5.26 \"Jangan @5.52 bilang @6.16 siapa-siapa.\"", 6.94),
    ("@7.4 INNAMAA @8.14 SYUDUDUU!!", 9.4),
    ("@9.74 Dan @9.92 dia @10.28 bukan @10.65 yang @11.02 pertama.", 11.5),
    ("@11.9 Sebelas @12.28 tahun @12.78 orang @13.06 hilang @13.38 satu @13.86 per @14.05 satu,", 14.4),
    ("@14.64 nggak @14.88 ada @15.2 yang @15.38 tahu @15.56 siapa @16.18 pelakunya.", 16.75),
    ("@17.2 Ini @17.44 kasus @17.7 nyata,", 18.2), ("@18.5 di @18.6 Deli @18.84 Serdang, @19.3 tahun @19.72 1997.", 21.9),
    ("@22.34 Waktu @22.64 itu,", 23.05), ("@23.36 kamu @23.6 lagi @23.98 narik @24.22 becak.", 24.6),
    ("@24.92 Penumpang @25.36 kamu @25.6 minta @26.04 diantar @26.58 ke @26.7 rumah @26.84 dukun.", 27.4),
    ("@27.55 Dukun @28.02 ini @28.2 dihormati.", 28.94),
    ("@29.3 Banyak @29.84 yang @29.98 datang @30.24 minta @30.42 tolong.", 30.9),
    ("@31.36 Tiga @31.72 hari @31.92 kemudian, @32.4 penumpang @33.08 kamu @33.3 ditemukan @33.82 di @34.0 ladang @34.22 tebu.", 34.6),
    ("@34.86 Sudah @35.08 meninggal.", 35.75),
    ("@40.24 Awalnya,", 40.75), ("@41.04 polisi @41.36 curiga @41.9 ke @42.04 orang @42.18 terdekatnya.", 42.75),
    ("@43.18 Tapi @43.46 buktinya @43.8 kurang.", 44.42),
    ("@44.74 Jadi @44.96 kamu @45.22 cerita @45.66 ke @45.82 polisi,", 46.25),
    ("@46.54 dia @46.94 terakhir @47.3 turun @47.58 di @47.7 mana.", 48.05),
    ("@48.4 Polisi @48.8 datang @49.34 ke @49.46 rumah @49.64 si @49.76 dukun.", 50.15),
    ("@50.28 Tapi @50.64 si @50.74 dukun @50.98 bilang,", 51.35), ("@51.7 \"Iya,", 52.1), ("@52.48 dia @52.78 tadi @52.96 ke @53.1 sini.", 53.36),
    ("@53.38 Begitu @53.88 lewat @54.06 magrib,", 54.55), ("@54.66 dia @54.98 langsung @55.46 pulang.\"", 55.85),
    ("@56.18 Nggak @56.46 ada @56.78 bukti.", 57.3), ("@57.62 Penyelidikannya @58.24 pun @58.54 dihentikan.", 59.1),
    ("@59.5 Jadi @59.72 polisi @60.16 buka @60.58 lagi @60.94 laporan @61.36 orang @61.48 hilang, @61.86 dari @62.26 tahun-tahun @63.02 sebelumnya.", 63.6),
    ("@63.8 Dicocokkan @64.6 satu-satu.", 65.15),
    ("@65.58 Ternyata,", 66.15), ("@66.56 kebanyakan @67.32 pernah @67.78 datang @68.24 ke @68.36 dukun @68.58 yang @68.7 sama.", 69.15),
    ("@69.52 Terus @69.84 rumahnya @70.22 digeledah.", 70.95),
    ("@71.16 Di @71.3 dalamnya,", 71.8), ("@72.02 ada @72.22 baju @72.7 dan @72.86 perhiasan @73.36 perempuan.", 73.9),
    ("@74.26 Salah @74.5 satunya, @74.88 punya @75.88 penumpang @76.3 kamu.", 76.75),
    ("@77.02 Si @77.2 dukun @77.44 ditangkap.", 78.26),
    ("@78.42 Terus @78.58 ladang @78.82 tebunya @79.22 digali.", 79.85),
    ("@80.26 Korbannya, @80.78 empat @81.15 puluh @81.45 dua @81.8 perempuan.", 82.62),
    ("@82.86 Kenapa @83.34 bisa @83.78 selama @84.12 itu @84.34 nggak @84.46 ketahuan?", 85.1),
    ("@85.42 Jawabannya, @86.1 kalimat @86.78 yang @87.0 sering @87.58 kamu @87.7 dengar @87.98 dari @88.12 teman:", 88.6),
    ("@89.0 jangan @89.32 bilang @89.88 siapa-siapa.", 90.7),
    ("@91.14 Si @91.28 dukun @91.56 menyuruh @91.82 pasiennya @92.3 merahasiakan @93.02 ritualnya.", 93.7),
    ("@94.02 Diduga, @94.62 banyak @95.12 juga @95.52 yang @95.72 malu @96.1 buat @96.24 cerita.", 96.8),
    ("@97.12 Jadi @97.32 waktu @97.52 mereka @97.74 hilang, @98.28 nggak @98.7 ada @99.12 yang @99.24 curiga @99.68 ke @99.82 dia.", 100.15),
    ("@100.54 Di @100.68 pengadilan, @101.12 dukun @101.78 itu @102.02 dihukum @102.68 mati.", 103.1),
    ("@103.44 Sebelas @103.82 tahun, @104.28 rahasia @105.04 itu @105.28 melindungi @106.02 dia.", 106.4),
    ("@106.64 Sampai @106.94 akhirnya, @107.5 kamu @107.8 yang @108.02 cerita.", 108.65),
]
KARTU = [(36.20, 37.05, "تَبًّا", "Tabban"), (37.12, 38.66, "أَنَا مُتَوَتِّرٌ جِدًّا", "ana mutawattir jiddan"), (38.76, 39.72, "اللَّعْنَة", "al-la'nah")]
if __name__ == "__main__":
    P.subtitle(BARIS, kartu=KARTU)
