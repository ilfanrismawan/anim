"""Subtitle Indonesia disket-btk dari rekaman VO: python video/disket-btk/scripts/buat_sub.py

Waktu kata: postproduction/vo_alignment/whisper_words_raw.json (faster-whisper small), batasnya dikoreksi dengan
jeda suara (silencedetect -35 dB). Kalimat Arab 18.23-20.69 dari jeda suara, karena Whisper salah mengenalinya."""
import sys
from pathlib import Path

A = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(A.parent / "tools/post"))
from kit import Proyek  # noqa: E402

P = Proyek(A, "voice over.mp3", 89.808, "disketbtk")
P.subtitle([
    ("@0.0 Kamu @0.4 di-chat @0.9 sama @1.1 pembunuh.", 1.77),
    ("@2.23 Isinya: @2.93 JUJUR, @3.98 kalau @4.16 aku @4.35 kirim @4.6 file, @4.98 bakal @5.52 ketahuan @6.04 nggak?", 6.38),
    ("@6.67 INNAMAA @7.58 SYUDUDUU!!", 8.55),
    ("@8.98 Ini @9.26 kasus @9.58 nyata.", 10.3),
    ("@10.52 Sepuluh @11.06 orang @11.32 jadi @11.52 korbannya.", 12.2),
    ("@12.32 Puluhan @12.78 tahun @13.28 dia @13.52 nggak @13.68 ketangkap.", 14.08),
    ("@14.1 Kamu @14.88 harus @15.28 tahu @15.72 siapa @15.96 dia, @16.56 sebelum @17.12 ada @17.3 korban @17.54 lagi.", 17.9),
    ("@20.88 Suratnya @21.52 hampir @22.02 hilang.", 22.42),
    ("@22.6 Dia @23.06 menaruhnya @23.54 di @23.62 kotak @23.86 sereal, @24.56 terus @24.74 dibuang @25.26 orang @25.64 karena @25.9 dikira @26.2 iseng.", 26.72),
    ("@26.91 Jadi @27.24 kamu @27.44 bongkar @28.04 tempat @28.32 sampah, @28.88 sampai @29.44 suratnya @29.78 ketemu.", 30.16),
    ("@30.45 Terus @30.84 kamu @31.16 cek @31.74 CCTV @32.1 toko.", 32.53),
    ("@32.73 Tapi @33.12 yang @33.26 kelihatan @33.72 cuma @34.04 jip @34.28 hitam. @35.08 Orangnya @35.46 nggak @35.6 dikenali.", 36.4),
    ("@36.66 Jadi @36.9 kamu @37.24 jawab @37.7 suratnya @38.2 lewat @38.54 iklan @38.84 koran, @39.54 pakai @39.7 kalimat @40.1 yang @40.32 dia @40.72 minta:", 41.16),
    ("@41.54 Rex, @42.26 aman.", 42.69),
    ("@42.94 Padahal, @43.9 kamu @44.04 bohong.", 44.84),
    ("@45.03 Terus @45.4 kamu @45.68 menunggu.", 46.56),
    ("@46.68 Satu @46.96 minggu. @47.7 Dua @47.88 minggu. @48.66 Nggak @48.82 ada @49.02 kabar.", 49.56),
    ("@49.96 Sampai @50.24 akhirnya, @50.7 ada @51.14 paket @51.66 datang @51.94 ke @52.04 stasiun @52.36 TV.", 52.74),
    ("@52.93 Di @53.16 dalamnya, @53.58 ada @53.96 disket.", 54.42),
    ("@54.67 Kamu @55.08 masukkan @55.84 ke @55.94 komputer.", 56.6),
    ("@56.74 Cuma @56.94 ada @57.12 satu @57.54 file @57.88 yang @58.04 terbaca.", 58.49),
    ("@58.74 Kamu @59.1 buka, @59.4 pelan-pelan.", 60.48),
    ("@60.67 Isinya @61.08 cuma: @61.79 ini @62.05 tes.", 62.6),
    ("@62.74 Nggak @62.92 ada @63.06 nama. @63.82 Nggak @63.92 ada @64.14 alamat.", 64.62),
    ("@64.98 Yang @65.18 bisa @65.48 jadi @65.72 petunjuk, @66.14 sudah @66.56 dia @66.74 hapus.", 67.35),
    ("@67.54 Tapi @67.9 ada @68.36 satu @68.58 hal @68.82 yang @68.94 dia @69.08 nggak @69.24 tahu.", 69.7),
    ("@69.94 File @70.34 bisa @70.54 menyimpan @71.02 catatan. @71.86 Di @71.98 disket @72.24 itu, @72.82 catatannya: @73.61 Dennis.", 74.4),
    ("@74.52 File @74.88 yang @75.02 dia @75.24 hapus @75.64 juga @75.84 masih @76.06 bisa @76.28 dibaca.", 76.66),
    ("@77.1 Dari @77.32 situ, @77.96 ketemu @78.68 tempat @78.94 dia @79.16 bikin @79.4 file.", 79.66),
    ("@79.94 Terus @80.18 ketemu @80.8 rumahnya. @81.56 Di @81.68 depannya, @82.02 ada @82.54 jip @82.9 hitam.", 83.2),
    ("@83.24 DNA @84.06 keluarganya @84.84 cocok, @85.64 dan @85.86 dia @86.34 berhasil @87.28 ditangkap.", 87.8),
    ("@87.96 TEPUK @88.2 TANGAN @88.74 DONG!!!", 89.52),
], kartu=[(18.23, 20.69, "اَلطَّابِعَةُ لَا تَشْرَبُ الْقَهْوَةَ", "Ath-thaabi'atu laa tasyrabul-qahwah", 480)])
