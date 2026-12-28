"""SFX + BGM horor tidur-duluan untuk CapCut: python scripts/buat_audio.py

Aturan channel (memori selera-audio-horor): BGM horor-misteri gelap (tools/post/horor.py), SFX rekaman asli CC0
(tools/post/sfx_cc0) satu bunyi per benda/kejadian yang disebut VO. INNAMAA kering. Waktu = detik "voice over.mp3"
(Whisper per kata, scripts/lock_timing.py), frame 1 = 0 dtk.
Keluaran: postproduction/capcut_handoff/ -> sfx/ (per bunyi + sfx_cues.csv), sfx_track_tidur_duluan.mp3,
bgm_tidur_duluan.mp3, mix_final_tidur_duluan.m4a (audio saja, tanpa video gabungan).
"""
import json
import sys
from pathlib import Path

A = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(A.parent / "tools/post"))
from horor import Horor, rek, ruang, DM, BB, GM, A7  # noqa: E402
from kit import Proyek, notif  # noqa: E402

DUR = json.loads((A / "postproduction/shot_timing.json").read_text(encoding="utf-8"))["total_frames"] / 60
P = Proyek(A, "voice over.mp3", DUR, "tidur_duluan")


def malam(a, z, db):
    """Jangkrik malam, disambung tiap 19,2 dtk (rekaman 22 dtk)."""
    return [(t, "malam", "jangkrik_malam", rek("serangga", 0, min(20, z - t), .5, .8, 1, 1500), db)
            for t in [a + 19.2 * k for k in range(int((z - a) // 19.2) + 1)] if z - t > 1]


def coret(t, kata, db=-12):
    return (t, kata, "spidol_coret", rek("pensil", 5.6, .7, .02, .15, 1.15), db)


def klik(t, kata, nama, db=-9, a=.2):
    return (t, kata, nama, rek("saklar", a, .2), db)


def ngorok(t, kata, db=-16, d=2.4):
    return (t, kata, "ngorok", rek("ngorok", 1.3, d, .2, .5), db)


# (dtk, kata VO, nama, bunyi, dB terhadap VO)
CUE = [
    *malam(0, 94.6, -27),
    ngorok(0.9, "molor"),
    coret(3.76, "dicoret"),
    (8.30, "jam salapan", "jam_berdetak", rek("jam", .2, 2.2, .02, .3), -14),
    klik(13.20, "spidol", "tutup_spidol", -11),
    (14.86, "video call", "nada_video_call", notif((76, 83)), -12),
    coret(22.20, "telat (kumisan)"),
    (26.98, "parno", "detak_jantung", rek("jantung", 0, 2.6, .02, .5, 1.1, 45, 900), -11),
    (32.62, "minum kopi dua galon", "glek_galon", rek("tuang", .5, 1.6, .05, .4, .75), -10),
    (35.48, "mules", "perut_bergemuruh", rek("ngorok", 8.65, 1.2, .1, .3, .7), -13),
    (38.10, "ke WC", "pintu_wc", rek("pintu", 2.2, .7, .01, .25), -11),
    (44.60, "ngambil helm", "helm_diangkat", rek("pukul", .73, .22, .004, .08, 1.3), -15),
    klik(46.52, "ditutup", "kaca_helm_klek", -7, .8),
    coret(48.00, "coret tuh kacanya", -11),
    klik(55.56, "buka kacanya", "kaca_helm_buka", -9, 1.2),
    (57.20, "anginnya", "angin_celah", rek("angin", 58.0, 1.3, .3, .5, 1.1, 600), -18),
    (60.56, "duduk", "kasur_berderit", rek("jaket", 5.9, .6, .03, .2, .85), -12),
    ngorok(74.20, "tidur lagi", -15),
    klik(84.45, "poek (gelap)", "lampu_mati", -8),
    (85.74, "kebangun", "selimut", rek("jaket", 2.6, .7, .03, .25), -14),
    (89.90, "ke WC", "pintu_wc", rek("pintu", 6.0, .8, .01, .3), -11),
    klik(90.80, "nyalain lampu", "lampu_nyala", -7),
    # INNAMAA kering (senyap di bawah)
    *malam(97.3, DUR, -28),
    (114.56, "rumah kardus", "kardus", rek("kertas", 1.4, .7, .01, .2, .8), -12),
    (118.90, "masih miskin", "koin_terakhir", rek("koin", .1, .6, .005, .3), -13),
    ngorok(124.90, "molor", -17),
    (151.00, "narik selimut", "selimut", rek("jaket", 1.4, .8, .03, .3), -12),
    (152.20, "lima menit dei", "jam_berdetak", rek("jam", 2.2, 1.4, .02, .3), -15),
    *[klik(t, "kumpul (puzzle)", "puzzle_menyatu", -14, 1.7) for t in (157.30, 157.65, 158.00)],
    ngorok(164.90, "molor", -16, 1.8),
    klik(170.55, "spidol", "tutup_spidol", -11),
    coret(172.84, "dicoret"),
    (190.40, "mejanya aku makan", "gigit_meja", rek("keripik", .8, .5), -9),
    (191.38, "teroret", "toa_hajatan", rek("toa", .6, .8, .02, .2), -14),
    coret(195.0, "dicoret kabeh", -14),
]

# ---------------------------------------------------------------- BGM horor gelap per babak
M = Horor(DUR)
M.bed(0, 14.0, .95)                                    # hook: spidol, nginep bertiga
M.bed(14.26, 24.4, .9, denyut=True, mulai=2)           # Jule: arwah nggak bisa balik
M.dengung(24.7, 31.6, 46.25, .02, .09)                 # nggak gerak, parno
M.kilap(26.9, 31.6, .014)
M.bed(31.96, 43.6, .9, okt=1)                          # kopi galon, WC, satpam
M.bed(43.9, 57.9, .9, prog=(DM, BB))                   # helm
M.dengung(58.2, 68.4, 43.65, .02, .09)                 # Abel Gehu duduk, "Ini di mana?"
M.kotak_musik(70.3, 74, .06)                           # kalimat Arab
M.kotak_musik(71.6, 77, .05, .2, -20)
M.bed(73.3, 82.3, .85, denyut=True)                    # arwah salah alamat, janjian
M.dengung(82.6, 94.6, 46.25, .01, .1)                  # gelap, kepala berat, cermin
M.kilap(90.6, 94.6, .016)
M.riser(94.8, .9)
M.bed(97.34, 115.6, .9, prog=(GM, A7))                 # muka sendiri, daftar meme
M.bed(115.84, 137.8, .85, denyut=True, mulai=2)        # ketawa -> sadar
M.bed(137.88, 160.3, .85, okt=1)                       # penjelasan: otak belum bangun
M.dengung(160.6, 169.2, 46.25, .02, .08)               # siapa yang nyoret kamu?
M.bed(169.44, 180.5, .9, denyut=True)                  # giliran Asep Stum
M.bed(180.7, 192.4, .85, prog=(DM, BB))                # jawab bareng, Ayu Ting Ting
M.bed(192.58, DUR - .1, 1.0)                           # kembali ke motif awal -> loop
P.suara(CUE, M.hasil(2.6, .42), senyap=[(94.70, 96.90)])   # INNAMAA kering
