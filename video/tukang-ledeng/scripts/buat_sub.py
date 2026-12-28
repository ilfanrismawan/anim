"""Subtitle Indonesia Tukang Ledeng dari VO gabungan: python video/tukang-ledeng/scripts/buat_sub.py

Waktu kata: postproduction/vo_alignment/whisper_words_raw.json (faster-whisper small), akhir baris dicek dengan jeda suara.
Keluaran di postproduction/capcut_handoff: subtitle_*.ass, subtitle_id_words.srt, subtitle_id_chunks.srt"""
import sys
from pathlib import Path

A = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(A.parent / "tools/post"))
from kit import Proyek  # noqa: E402

P = Proyek(A, "postproduction/capcut_handoff/voice_over_final.wav", 91.637, "tukangledeng")
BARIS = [
    ("@0.0 Kamu @0.18 buka @0.46 saluran @0.86 mampet,", 1.66), ("@1.8 isinya @2.14 daging.", 2.82),
    ("@3.1 Salah @3.5 satu @3.7 penghuninya @4.32 malah @4.68 santai:", 5.32), ("@5.7 \"Paling @6.06 ayam @6.38 goyeng.\"", 7.08),
    ("@7.49 Tapi @7.66 menurut @7.94 kamu,", 8.45), ("@8.56 ini @8.78 nggak @9.02 mirip @9.28 ayam.", 9.95),
    ("@10.15 Jadi, @10.44 siapa @11.06 yang @11.4 buang @11.72 ke @11.85 saluran?", 12.41),
    ("@12.93 Ini @13.1 kasus @13.44 nyata,", 13.97), ("@14.09 di @14.27 London, @14.57 tahun @15.07 1983.", 17.2),
    ("@17.61 Kamu @17.95 tukang @18.15 ledeng, @18.57 dipanggil @19.25 ke @19.39 satu @19.6 kos-kosan.", 20.12),
    ("@20.52 Penghuninya @21.05 pengen @21.33 cepat @21.63 beres.", 22.19),
    ("@22.42 Sudah @22.65 ribut, @23.15 malah @23.65 ada @24.03 yang @24.17 menulis @24.43 surat @24.63 protes.", 25.2),
    ("@25.45 Tapi @25.65 sudah @25.81 gelap.", 26.43), ("@26.7 Jadi @26.93 diperiksanya @27.75 besoknya.", 28.53),
    ("@31.65 Besok @32.05 harinya,", 32.78), ("@32.9 kamu @33.05 buka @33.33 lagi @33.67 tutupnya.", 34.27),
    ("@34.53 INNAMAA @35.01 SYUDUDUU!!", 35.88),
    ("@36.13 Dagingnya @36.68 hilang.", 37.34), ("@37.63 Padahal @38.12 kamu @38.2 belum @38.34 membersihkan @38.9 apa-apa.", 39.64),
    ("@39.91 Berarti @40.34 semalam,", 41.0), ("@41.2 ada @41.64 yang @41.78 diam-diam @42.54 mengambil.", 43.31),
    ("@43.63 Tapi @43.83 masih @44.05 ada @44.37 sisa, @44.75 di @45.09 satu @45.41 pipa.", 45.81),
    ("@46.09 Jadi @46.29 kamu @46.49 cek, @46.87 nyambungnya @47.57 ke @47.7 mana.", 48.13),
    ("@48.42 Ternyata, @48.97 ke @49.27 kamar @49.73 paling @49.93 atas.", 50.55),
    ("@50.79 Jadi @51.01 kamu @51.35 telepon @51.75 polisi.", 52.3), ("@52.54 Sisanya @53.01 diperiksa.", 53.77),
    ("@54.01 Dan @54.17 itu @54.47 bukan @54.67 ayam.", 55.45), ("@55.6 Itu @55.77 manusia.", 56.45),
    ("@56.81 Yang @56.97 tinggal @57.33 di @57.45 atas @57.83 lagi @58.05 kerja.", 58.61),
    ("@58.83 Tetangganya @59.3 nggak @59.46 terlalu @59.94 kenal.", 60.45),
    ("@60.64 Jadi @60.8 polisi @61.22 menunggu @61.76 dia @61.92 pulang,", 62.3), ("@62.4 lalu @62.68 tanya:", 63.18),
    ("@63.5 \"Ini @63.66 satu @64.06 orang, @64.44 atau @64.82 dua?\"", 65.2),
    ("@65.44 Dia @65.78 jawab:", 66.14), ("@66.4 \"Lima @66.7 belas.", 67.1), ("@67.29 Mungkin @67.56 enam @67.8 belas.\"", 68.35),
    ("@68.64 Di @68.74 tempat @69.04 lamanya, @69.5 dia @70.12 punya @70.34 halaman.", 71.0),
    ("@71.21 Di @71.32 kamar @71.62 atas @72.02 nggak @72.2 ada.", 72.7), ("@72.9 Jadi, @73.26 lewat @73.76 saluran.", 74.38),
    ("@74.58 Dan @74.73 kamu @74.93 pernah @75.27 ketemu @75.69 orangnya.", 76.21),
    ("@76.41 Dia @76.87 yang @77.13 bilang:", 77.54), ("@77.71 paling @78.09 ayam @78.41 goyeng.", 79.08),
    ("@79.32 Surat @79.6 protes @79.94 tadi?", 80.32), ("@80.57 Dia @80.77 juga @81.17 yang @81.39 menulis.", 81.9),
    ("@82.11 Namanya @82.57 Dennis @83.03 Nilsen.", 83.76),
    ("@84.03 Dia @84.53 dihukum @85.09 seumur @85.43 hidup,", 85.9), ("@85.95 nggak @86.1 pernah @86.45 bebas @86.89 sampai @87.13 mati.", 87.65),
    ("@87.88 Dan @88.01 ketahuannya,", 88.7), ("@88.75 gara-gara @89.45 saluran @89.95 yang @90.17 dia @90.51 protes @90.95 sendiri.", 91.45),
]
KARTU = [(28.83, 31.42, "اَلدَّلْوُ يُحِبُّ الْمُوسِيقَى", "Ad-dalwu yuhibbul-muusiiqaa")]
if __name__ == "__main__":
    P.subtitle(BARIS, kartu=KARTU)
