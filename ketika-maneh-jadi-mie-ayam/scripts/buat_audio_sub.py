"""Subtitle, SFX, BGM, dan mix mie ayam: python scripts/buat_audio_sub.py [cek | teks | audio | video_masuk video_keluar]

Ukuran & posisi teks: postproduction/pengaturan_teks.json. `cek` = gambar contoh, `teks` = pasang ulang teks saja, `audio` = ganti audio saja (cepat).
Waktu kata dari audio/vo_words.json; waktu SFX dari gerak di scenes/ONESHOT.blend.
Keluaran: postproduction/capcut_handoff/"""
import sys
from pathlib import Path

A = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(A.parent / "tools/post"))
from horor import Horor, rek, ruang  # noqa: E402
from kit import Proyek, debam, gulir, notif, rangkai  # noqa: E402

P = Proyek(A, "voice over mie ayam.mp3", 54.75, "mie_ayam")
P.subtitle([
    ("@0.0 Kalau @0.22 kamu @0.7 kebangun @1.24 pas @1.4 lagi @1.64 tidur, @2.22 terus @2.36 jadi @2.58 mie ayam, @3.44 tenang, @4.7 jangan @5.02 galau, @6.08 jangan @6.24 risau,", 6.9),
    ("@7.26 minta @7.62 aja @8.0 tanda @8.24 tangan @8.6 ke tiang @8.94 listrik.", 9.5),
    ("@9.78 Di situ @10.24 ada @10.5 sundel @10.92 bawa @11.16 helm @11.44 bogo,", 12.1),
    ("@12.16 INNAMAA @12.58 SYUDUDUU!!", 13.55),
    ("@13.74 tapi @14.28 risoles @15.02 isi vario @15.72 160 @16.1 cc @17.1 itu @17.46 ternyata @18.08 bubur @18.44 lemu @18.84 milik @19.12 Pak @19.3 Wowo.", 19.95),
    ("@20.16 Nah, @20.78 Pak @20.92 Wowo @21.2 marah, @22.06 terus @22.26 berubah @22.92 jadi @23.12 speaker @23.38 masjid, @24.18 padahal @24.84 hari @25.22 ini, @25.78 hari @26.0 Pahlawan @26.52 Nasional.", 27.4),
    ("@29.08 Makanya, @30.26 jangan @30.48 sekali-kali @31.12 nyimpan @31.52 KTP @32.08 di @32.24 dalam @32.42 ramen @32.74 matcha @33.12 yang @33.32 lagi @33.52 hangat.", 34.2),
    ("@34.32 Nanti @34.8 kipas @35.14 anginnya @35.58 scroll @35.82 TikTok, @36.6 terus @36.84 daftar @37.28 PNS @37.7 jadi @38.06 streamer @38.5 jomok.", 39.2),
    ("@39.4 Padahal, @40.18 alumni @40.54 grup @40.8 WA @41.18 keluarga @41.72 udah @41.88 tahu @42.38 ini @42.58 dari @42.8 zaman dulu.", 43.5),
    ("@43.72 Makanya, @44.5 mereka @44.72 bersihin @45.18 WC @45.68 pakai @45.98 guling @46.24 ngambek.", 46.95),
    ("@47.2 Jadi @47.5 kesimpulannya, @48.58 kalau @48.76 kamu @49.26 lagi @49.46 ada @49.68 badai @49.98 cicilan, @50.74 kamu @51.14 harus @51.32 pakai @51.78 kipas @52.1 masuk @52.32 angin.", 52.85),
    ("@53.04 Sampai @53.34 ketemu @53.56 tahun @53.76 depan @54.06 kemarin.", 54.7),
], kartu=[(27.55, 29.0, "اَلْعِلْمُ قُوَّةٌ", "Al-'ilmu quwwatun!")],
    hook=[])

P.perintah("renders/oneshot_final_vo.mp4", "renders/mie_ayam_FINAL.mp4")

# SFX: (dtk, kata VO, nama, bunyi, dB terhadap VO). Rekaman asli CC0 lewat rek(); satu bunyi per kata yang jelas bendanya.
CUE = [
    (0.0, "tidur", "malam", rek("serangga", 0, 9.4, .3, 1.0, 1, 1500), -25), (0.70, "kebangun", "selimut", rek("jaket", 1.4, .6), -13), (2.40, "mie ayam", "kuah_mendidih", rek("air_mendidih", 2, 1.9, .15, .6), -10),
    (6.45, "minta", "kertas_terbang", rek("kertas", .15, .7), -12), (8.00, "tanda", "kertas_nempel", rek("kertas", 2.55, .5), -12), (8.24, "tangan", "pulpen", rek("pensil", 8.75, .6, hi=9000), -10), (8.70, "listrik", "dengung_listrik", rek("dengung_listrik", 0, 1.1, .08, .35), -9),
    (10.45, "sundel", "tawa_melengking", ruang(rek("tawa", .12, 1.0, .02, .2, .88), 1.0, .5)[:74000], -8), (11.16, "helm", "helm", rek("saklar", .2, .25, nada_=.55), -9),
    (14.55, "risoles", "gigitan_renyah", rek("keripik", 1.48, .36), -6), (14.98, "risoles", "kulit_pecah", rangkai(.6, (0, rek("keripik", 7.95, .34), .9), (.12, rek("keripik", 2.7, .34), .8), (0, debam(120, 48, .3, 14), .5)), -6),
    (15.22, "vario", "motor_digas", rek("motor", .35, 2.0, .03, .5, 1.15), -8), (16.62, "160 cc", "klakson", rangkai(.5, (0, rek("klakson", .05, .16, keluar=.03, nada_=1.25), .9), (.22, rek("klakson", .05, .2, keluar=.03, nada_=1.25), .9)), -9),
    (18.00, "bubur", "bubur_tumpah", rek("tuang", 1.4, 1.0, .03, .3, .72), -8), (19.10, "Pak Wowo", "langkah_1", debam(130, 55, .25, 16), -11), (19.45, "Pak Wowo", "langkah_2", debam(130, 55, .25, 16), -10), (19.80, "Pak Wowo", "langkah_3", debam(130, 55, .25, 16), -9),
    (21.10, "marah", "ketel_mendidih", rek("ketel", 38.6, 1.0, .2, .2), -12), (23.12, "speaker", "toa_berdenging", rek("toa", .35, .75, .02, .15), -10), (24.12, "masjid", "mendarat", debam(110, 42, .5, 7), -9),
    (25.82, "hari Pahlawan", "genderang_upacara", rangkai(1.75, *((t, rek("snare", .04, .35), g) for t, g in ((0, .9), (.36, .6), (.48, .6), (.60, .6), (.72, .9), (1.08, .6), (1.20, .6), (1.32, .6), (1.44, 1)))), -12),
    (29.30, "makanya", "tuang_kuah", rek("tuang", 1.0, 1.1, .1, .4), -13), (31.12, "nyimpan", "kartu_dicabut", rek("kertas", 4.58, .25), -10), (31.50, "KTP", "kartu_jatuh", rek("saklar", .78, .2, nada_=.8), -9), (32.42, "ramen", "kuah_mendidih", rek("air_mendidih", 6, 1.8, .2, .6), -10),
    (34.70, "kipas", "kipas_angin", rek("kipas", 1, 2.7, .25, .6), -11), (35.58, "scroll", "scroll_1", gulir(), -11), (35.92, "TikTok", "scroll_2", gulir(), -11),
    (37.28, "PNS", "cap_stempel", rangkai(.4, (0, debam(170, 70, .2, 20), 1), (0, rek("kertas", 8.25, .22), .5)), -7), (38.30, "streamer", "hadiah_live", rek("koin", 2.0, .8), -13),
    (40.32, "grup", "chat_1", notif((81, 88)), -11), (41.52, "keluarga", "chat_2", notif((81, 88)), -12), (42.62, "zaman dulu", "chat_3", notif((81, 88)), -12),
    (44.55, "bersihin", "sikat_wc", rek("sikat", 2.1, 1.1), -11), (45.24, "WC", "siram_wc", rek("siram_wc", 5.0, 1.7, .12, .6), -10), (46.28, "ngambek", "sikut", rek("pukul", .73, .22, .005, .06, .8), -11),
    (49.50, "badai", "angin_badai", rek("angin", 50.2, 3.2, .4, .9), -9), (49.70, "badai", "petir", rek("petir", 1.08, 2.0, .005, .9), -6), (50.02, "cicilan", "koin_jatuh", rek("koin", 7.4, .9), -11),
    (51.60, "kipas", "kipas_kencang", rek("kipas", 4, 1.0, .1, .3, 1.35), -11), (52.14, "masuk angin", "bersin", rek("bersin", .12, .6, .01, .15), -6),
]

# ---------------------------------------------------------------- BGM horor-misteri (resep foto-bertiga), mengikuti isi VO
M = Horor(54.75)
M.bed(0, 9.4)
for z in (9.75, 20.15, 34.3, 43.7, 47.4):
    M.riser(z - .1, .8)
M.dengung(9.7, 12.1, 46.25, .02, .09)                 # sundel: dengung + nada bergesekan, lalu INNAMAA kering
M.kilap(9.9, 12.1, .02)
M.sub(9.75, .10)
M.sub(13.75, .12)
M.bed(14.1, 19.9, .95, denyut=True)                   # risoles & bubur: penyelidikan
M.dengung(20.1, 23.1, 49, .02, .08)                   # Pak Wowo: makin panas
for k in range(9):
    M.sub(20.16 + k * (.40 - .012 * k), .06 + .006 * k)
M.kilap(21.0, 23.1, .012, (81, 82))
M.lapis(24.1, 27.5, (50, 57, 62, 65), .10, .3, .6)    # masjid: khidmat, bukan seram
M.piano(24.15, 38, .08, 3)
M.piano(25.8, 45, .07, 2.5)
M.waltz(29.1, 34.1, 1.1)                              # ramen: musik kotak fals
M.dengung(29.1, 34.1, 55, .01, .035)
M.bed(34.3, 39.2, .95, denyut=True, okt=1)
M.bed(39.4, 43.5, .9, mulai=2)
M.dengung(41.2, 43.5, 49, 0, .05)
for k, m in enumerate((38, 39, 38, 36, 38)):          # WC: piano rendah jarang, canggung
    M.piano(43.75 + k * .62, m + 12, .09, .6)
    M.tik(44.06 + k * .62, .03)
M.bed(47.4, 49.4, .9)
M.dengung(49.4, 51.6, 43.65, .03, .10)
M.kilap(49.6, 51.6, .016)
M.lapis(51.5, 53.1, (50, 57, 62), .08, .3, .6)
M.bed(53.0, 54.7, 1.0)                                # kembali ke motif awal -> loop
P.suara(CUE, M.hasil(2.6, .42), senyap=[(12.12, 13.55)])
if sys.argv[1:] == ["audio"]:
    P.ganti_audio(A / "renders/mie_ayam_FINAL.mp4")
elif len(sys.argv) > 2:
    P.video(sys.argv[1], sys.argv[2])
