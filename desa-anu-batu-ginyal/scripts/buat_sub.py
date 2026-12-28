"""Subtitle Indonesia dari rekaman VO (waktu kata: whisper_words_raw.json, 24 Des 2026): python scripts/buat_sub.py
Keluaran: postproduction/capcut_handoff/subtitle_*.{ass,srt}"""
import sys
from pathlib import Path
A = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(A.parent / "tools/post"))
from kit import Proyek  # noqa: E402

(A / "postproduction/capcut_handoff").mkdir(parents=True, exist_ok=True)
P = Proyek(A, "voice over.mp3", 137.718, "desaanu")
P.subtitle([
    ("@0.0 Di @0.2 desa @0.52 ini, @1.1 terdapat @1.5 satu @1.86 pantangan @2.26 mutlak @2.82 yang @3.06 tidak @3.56 boleh @3.92 dilanggar:", 4.42),
    ("@4.8 Jangan @5.32 pernah @5.7 menginjakkan @6.34 kaki @6.74 ke @6.9 kepala @7.16 desa.", 7.56),
    ("@8.04 Konon, @8.88 siapa @9.2 pun @9.54 yang @9.7 melanggar, @10.54 kamu @10.98 nggak @11.14 akan @11.36 pernah @11.66 diizinkan @12.12 pulang @12.54 sebagai @12.76 manusia,", 13.36),
    ("@13.7 tapi @14.08 sebagai @14.56 batu @15.24 ginjal.", 15.6),
    ("@15.98 INNAMAA @16.52 SYUDUDUU!!", 17.24),
    ("@17.86 Tragedi @18.38 ini @18.62 menimpa @19.1 Deyan @19.44 Bonteng,", 19.92),
    ("@20.28 mahasiswa @20.98 yang @21.16 pernah @21.42 KKN @21.88 di @22.22 Desa @22.5 Anu.", 22.8),
    ("@23.28 Akibat @23.72 nggak @23.88 sengaja @24.4 menginjakkan @24.98 kakinya @25.44 ke @25.58 kepala @25.88 desa,", 26.28),
    ("@26.3 Deyan @26.96 Bonteng @27.38 merasakan @27.84 hal @28.22 yang @28.4 nggak wajar, @29.2 seperti @29.5 susah, @30.56 repot, @31.24 miskin, @31.98 kelaparan, @32.9 homeless, @33.68 busung @33.9 lapar, @34.68 panuan, @35.48 penyakitan, @36.34 penyakit @36.68 orang @36.82 miskin, @37.66 gagal, @38.4 meninggal @38.7 besok, @39.46 dimusuhi @39.84 masyarakat, @40.74 dibenci @41.02 rezim, @41.74 dijauhi @42.02 teman-teman, @43.04 jomblo @43.4 seumur @43.76 hidup, @44.3 melarat, @45.06 asam @45.24 lambung, @45.92 diomongin @46.3 tetangga.", 46.9),
    ("@47.5 Kabar @47.8 tragis @48.18 itu @48.5 sampai @48.92 ke telinga @49.5 Jule, @50.26 Asep Stum, @50.92 dan @51.2 Abel @51.58 Gehu.", 51.94),
    ("@51.96 Tahu-tahu @53.38 Jule @53.8 beserta @54.18 teman-temannya, @54.86 Asep Stum @55.42 dan @55.56 Abel @55.84 Gehu, @56.36 mereka @56.78 nekat @57.4 berangkat @57.84 ke @57.98 Desa @58.22 Anu.", 58.5),
    ("@62.78 Sesampainya @63.64 di @63.76 Desa @64.04 Anu, @64.68 kabut @65.0 tebal @65.4 langsung @65.76 menyergap,", 66.26),
    ("@66.56 suasana @67.08 menjadi @67.34 gelap @67.94 total.", 68.26),
    ("@68.28 Saat @68.78 Jule @69.2 dan @69.38 teman-temannya @70.04 mau @70.26 menyalakan @70.82 flashlight @71.14 HP,", 71.62),
    ("@72.04 tiba-tiba @72.7 semua @73.18 baterai @73.64 HP-nya @74.08 lowbat, @74.58 seperti @75.08 ada @75.38 makhluk @75.9 yang @76.06 menyerap @76.58 energi @77.0 dari @77.18 perangkat @77.52 elektronik.", 78.08),
    ("@78.1 Untungnya, @79.46 tadi @79.94 pagi @80.6 Abel @80.84 Gehu @81.12 sarapan @81.5 power @81.8 bank @82.06 terlebih @82.38 dahulu.", 82.76),
    ("@83.12 Sehingga @83.6 Jule @84.1 dan @84.2 teman-temannya @84.9 sekarang @85.4 bisa @85.64 ikut @85.94 ngecas @86.32 di @86.54 pusar @86.8 Abel @87.04 Gehu.", 87.4),
    ("@87.92 Flashlight @88.38 HP @88.76 bisa @89.06 menyala.", 89.5),
    ("@90.04 Tapi... @90.5 wajah @91.5 perempuan @91.94 pucat @92.44 langsung @93.06 menempel @93.48 satu @93.74 jengkal @94.24 di @94.38 depan @94.58 muka @94.8 mereka.", 95.1),
    ("@95.6 Matanya @96.06 putih @96.7 polos, @97.52 lalu @97.72 tawa @98.14 serak @98.52 pecah @99.14 bersama @99.44 bau @99.84 amis @100.14 darah.", 100.54),
    ("@101.0 Sekedip @101.34 mata, @102.04 ia @102.12 sudah @102.3 menutup @102.9 jalan @103.12 keluar.", 103.4),
    ("@103.42 Punggungnya @104.4 bolong @104.96 hitam, @105.68 penuh @105.96 belatung.", 106.48),
    ("@106.8 Tangan @107.2 dingin @107.76 sekeras @108.14 batu @108.76 mencekik @109.38 leher @109.64 Abel @109.92 dari @110.1 belakang.", 110.54),
    ("@110.98 \"Jangan @111.44 pulang... @113.04 beliin @113.34 dulu @113.88 nasi @114.3 kuning.\"", 114.9),
    ("@115.66 Ketiga @116.16 anak @116.3 bandel @116.82 itu @117.08 seketika @117.62 lari @118.08 terbirit-birit.", 118.8),
    ("@119.12 Tanpa @119.52 memedulikan @120.06 sekitar, @120.92 ternyata... @121.38 kaki @121.94 mereka @122.22 tertinggal @123.04 di @123.18 Desa @123.44 Anu.", 123.74),
    ("@124.08 Mereka @124.42 pun @124.6 balik @124.98 lagi @125.28 ke @125.44 Desa @125.68 Anu, @125.96 dan @126.28 pulang @126.74 kembali @127.06 ke @127.2 rumah @127.36 mereka.", 127.72),
    ("@128.22 Hanya @128.5 saja... @129.46 kali @129.68 ini @129.94 terasa @130.28 berat @130.96 sekali,", 131.26),
    ("@131.28 karena @131.96 yang @132.16 dibawa @132.54 mereka @132.8 bukanlah @133.36 kaki @133.62 mereka,", 134.02),
    ("@134.32 melainkan @135.06 Desa @135.54 Anu-nya @135.98 terbawa @136.66 sampai @136.98 rumah.", 137.4),
], kartu=[(58.92, 62.4, "هُنَاكَ قِطَّةٌ صَغِيرَةٌ تَلْعَبُ فِي الْحَدِيقَةِ", "Hunaaka qiththatun shaghiiratun tal'abu fil-hadiiqah")])
