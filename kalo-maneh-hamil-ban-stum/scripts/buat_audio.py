"""SFX + BGM horor ban stum untuk CapCut: python scripts/buat_audio.py

Aturan channel (memori selera-audio-horor): BGM horor-misteri gelap (tools/post/horor.py), SFX rekaman asli CC0
(tools/post/sfx_cc0, BigSoundBank) satu bunyi per benda/kejadian yang disebut VO, bukan hiasan. INNAMAA kering.
Waktu = detik VO utama postproduction/vo_fix/vo1_keul_rapat.wav (Whisper, sudah digeser -0,088 setelah 13,39 dtk).
Keluaran: postproduction/capcut_handoff/ -> sfx/ (per bunyi + sfx_cues.csv), sfx_track_banstum.mp3,
bgm_banstum.mp3, mix_final_banstum.m4a (VO + SFX + BGM, audio saja, tanpa video gabungan).
"""
import json
import sys
from pathlib import Path

A = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(A.parent / "tools/post"))
from horor import Horor, rek, DM, BB, GM, A7  # noqa: E402
from kit import Proyek, notif  # noqa: E402

DUR = json.loads((A / "postproduction/vo_alignment/beat_timing.json").read_text(encoding="utf-8"))["end_sec"]
P = Proyek(A, "postproduction/vo_fix/vo1_keul_rapat.wav", DUR, "banstum")


def suasana(nama, a, z, db, mulai=0., nada_=1., lo=70, hi=15000):
    return (a, nama, f"suasana_{nama}", rek(nama, mulai, z - a, .6, .9, nada_, lo, hi), db)


# (dtk, kata VO, nama, bunyi, dB terhadap VO)
CUE = [
    # S01 kamar: keguguran ban stum
    (0.80, "kegugurin", "plok_jatuh", rek("pukul", .73, .3, .004, .1, .7), -8),
    (1.82, "ban stum", "mesin_stum", rek("motor", .4, 1.1, .05, .3, .6, 60, 4000), -14),
    # S02 damkar
    (3.30, "manggil", "tombol_113", rek("saklar", .2, .15), -14),
    (3.76, "damkar", "klakson_damkar", rek("klakson", 0, .5, .005, .1, .85), -10),
    (3.95, "damkar", "semprot_air", rek("tuang", .5, 1.4, .05, .3, 1.15), -9),
    (5.30, "kalemin weh", "damkar_pergi", rek("motor", 6.8, 1.3, .1, .5, .9, 60, 6000), -15),
    # S03 pohon toge, Abel Gehu
    *[suasana("serangga", 5.94, 15.0, -26)],
    (6.98, "tangkal toge", "daun_toge", rek("jaket", .4, .9, .05, .3, 1.2, 300), -15),
    (7.75, "di camping", "ban_mantul", rek("pukul", .73, .22, .004, .08, .8), -12),
    (8.74, "Gehu", "kriuk_gehu", rek("keripik", .8, .45), -13),
    # S04 Kunti & Sundel
    (10.30, "Kunti Baddie", "angin_kunti", rek("angin", 40.6, 2.4, .5, .8), -15),
    (13.55, "bawa Dajjal", "langkah_kain", rek("jaket", 2.6, .7, .05, .25, .9), -17),
    # S05 kantin: sapi seruput teh (kalimat Arab: BGM kotak musik)
    (16.10, "tasyrabusy-syaaya", "seruput_teh", rek("tuang", 2.1, .8, .05, .3, 1.3), -16),
    # S06 PR digilas
    (20.71, "Dajjal", "mesin_stum", rek("motor", .4, 1.0, .1, .3, .6, 60, 4000), -15),
    (21.71, "ngagaleuy", "kertas_remuk", rek("kertas", 1.4, .9, .01, .2), -9),
    (25.41, "rata", "gepeng", rek("pukul", .73, .24, .004, .08, .65), -11),
    # S07 guru BK jadi bel
    (27.61, "ngambek", "gembung", rek("gelembung", 1.5, .8, .05, .2, .6), -14),
    (28.60, "berubah", "puff", rek("angin", 50.8, .5, .02, .25), -12),
    (29.23, "bel", "bel_sekolah", rek("alarm", .1, .9, .01, .2), -12),
    # S08 alarm subuh, DND, kalender
    (31.33, "alarm subuh", "alarm", rek("alarm", .1, 1.7, .01, .2), -9),
    (32.95, "di DND", "tombol_dnd", rek("saklar", .8, .2), -11),
    (34.30, "hari ini", "kalender_sobek", rek("kertas", 3.6, .5, .01, .12), -10),
    (35.30, "hari tahun depan", "kalender_sobek", rek("kertas", 4.7, .5, .01, .12), -11),
    # S09 INNAMAA kering (senyap di bawah)
    # S10 lomba balap karung
    (40.97, "juara", "sorak", rek("tawa", 4.0, 1.6, .05, .5), -16),
    *[(t, "balap karung", "karung_lompat", rek("jaket", 1.4, .3, .01, .1, .8), -12) for t in (41.70, 42.00, 42.25)],
    # S11 tukang cilok
    (45.61, "nitipin ban stum", "ban_mantul", rek("pukul", .73, .22, .004, .08, .8), -12),
    (46.30, "tukang cilok", "gerobak", rek("koin", 1.85, .5, .005, .2), -16),
    # S12 seblak -> Kkajhe vs Dr. Doom
    (48.05, "jualan seblak", "seblak_mendidih", rek("air_mendidih", 2, 1.4, .2, .4), -14),
    (49.20, "terus jadi", "puff", rek("angin", 50.8, .55, .02, .25), -12),
    (49.53, "Kkajhe", "tinju", rek("pukul", .73, .24, .004, .06), -7),          # Kkajhe = petinju
    (50.27, "kostum", "jubah_terpal", rek("jaket", 4.6, .6, .02, .2), -13),
    (51.67, "ngelawan", "tinju", rek("pukul", .73, .24, .004, .06, 1.1), -8),
    (52.05, "Dr. Doom", "tinju", rek("pukul", .73, .24, .004, .06, .9), -8),
    # S13 menfess
    (53.69, "admin menfess", "notif_menfess", notif((76, 83)), -12),
    # S14 ngepel pakai seblak
    (58.21, "ngepel", "pel_seblak", rek("sikat", 1.2, 1.3, .05, .3, .9), -12),
    (59.23, "seblak", "seblak_basah", rek("tuang", 4.0, .8, .05, .25), -14),
    (62.40, "kelilipan", "bulu_melayang", rek("angin", 58.0, 1.0, .3, .5, 1.2, 800), -18),
    # S15 gugur di pertempuran
    *[suasana("angin", 64.05, 68.2, -22, 63.0)],
    (66.79, "gugur", "dentum_jauh", rek("petir", 1.2, 1.8, .02, .9, .7, 40, 3000), -13),
    (67.29, "pertempuran", "tank_idle", rek("motor", 3.7, 1.0, .1, .5, .5, 40, 3000), -16),
    # S16 eueut oli
    (69.79, "eut eut", "sedot_oli", rek("gelembung", 4.3, .7, .02, .2, .8), -13),
    (70.71, "tank baja", "tank_idle", rek("motor", 3.7, .9, .1, .4, .5, 40, 3000), -17),
    # S17 loop ke S01
    (72.95, "kemarin", "mesin_stum", rek("motor", .4, .9, .05, .3, .6, 60, 4000), -15),
]

# ---------------------------------------------------------------- BGM horor gelap per babak
M = Horor(DUR)
M.bed(0, 5.8, .95)                                     # hook: keguguran ban stum, damkar
M.riser(5.9, .7)
M.bed(5.94, 9.3, .9, mulai=2)                          # pohon toge
M.dengung(9.4, 15.0, 46.25, .02, .09)                  # Kunti & Sundel
M.kilap(11.5, 15.0, .014)
M.kotak_musik(15.1, 74, .06, 0)                        # kalimat Arab
M.kotak_musik(16.4, 77, .05, .2, -20)
M.bed(18.29, 25.8, .9, denyut=True, prog=(DM, BB))     # PR digilas
M.riser(25.85, .8)
M.bed(25.85, 36.0, .9, okt=1)                          # guru BK -> bel, alarm, kalender
M.dengung(33.7, 36.4, 43.65, .02, .08)                 # "padahal" (naik ke INNAMAA)
M.bed(38.6, 47.0, .9, prog=(GM, A7))                   # lomba, cilok
M.sub(49.53, .10)                                      # Kkajhe
M.bed(47.11, 56.9, .9, denyut=True, mulai=2)           # seblak, ring, menfess
M.dengung(57.0, 63.9, 46.25, .01, .07)                 # pel seblak, menangis
M.lapis(60.5, 63.9, (50, 57, 62, 66), .06, .8, .8)
M.riser(64.0, .8)
M.bed(64.05, 71.4, .85, prog=(DM, BB))                 # gugur, santai minum oli
M.bed(71.55, DUR - .1, 1.0)                            # kembali ke motif awal -> loop
P.suara(CUE, M.hasil(2.6, .42), senyap=[(36.45, 38.50)])   # INNAMAA kering
