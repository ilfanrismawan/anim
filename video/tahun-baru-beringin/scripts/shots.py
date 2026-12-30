"""Semua shot tahun-baru-beringin. blender -b -P scripts/shots.py -- <bangun|qa|cek> S01 S02 ...
bangun = simpan scenes/shot_Sxx.blend; qa = bangun + 5 gambar kecil ke qa/shot/. Waktu = detik VO final."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from anim import *  # noqa
import anim
# id: (mulai, kalimat VO, info baru, ukuran, sudut, gerak kamera, posisi subjek, SFX)
D = {
 "S01": (0.00, "Di kampung ini, dilarang menyalakan api dekat pohon beringin tua", "Korek SUDAH menyala di depan papan larangan", "MS", "setinggi mata 3/4", "dolly-in ke papan", (.36, .62), "korek menyala, jangkrik"),
 "S02": (3.42, "pada saat malam tahun baru.", "Beringin raksasa, tiga anak kecil di bawahnya", "WS", "rendah", "crane naik", (.50, .66), "angin daun"),
 "S03": (5.72, "Jangan dihurungkin! Aing masih belum mau mati!", "Abel satu-satunya yang takut", "MCU", "sedikit tinggi", "genggam gemetar", (.50, .64), "-"),
 "S04": (8.70, "Jule selalu paling sompral.", "Jule menantang pohon", "MS", "rendah (sok jago)", "dolly-in", (.56, .68), "-"),
 "S05": (10.95, "Tapi malam itu, kesompralannya membawa petaka kepada dua babatemennya.", "Akar bergerak di belakang mereka, tidak ada yang sadar", "MLS", "setinggi mata", "dolly mundur", (.36, .66), "akar merayap"),
 "S06": (15.76, "Halah, mitos.", "Jule meremehkan", "CU", "setinggi mata", "diam", (.40, .64), "-"),
 "S07": (17.72, "Sep, wani gak?", "Asep ditantang", "MS dua orang", "setinggi mata", "pan ke Asep", (.62, .64), "-"),
 "S08": (19.25, "Cekés!", "Korek dinyalakan", "ECU", "makro", "diam", (.50, .62), "korek digesek"),
 "S09": (20.35, "Udah.", "Asep datar, kembang api menyala", "MCU", "setinggi mata", "diam (deadpan)", (.50, .66), "kembang api tetes"),
 "S10": (21.58, "Tuh, nggak aya naon-naon, Bél.", "Jule pamer: tidak terjadi apa-apa", "MCU", "3/4", "dolly-in tipis", (.40, .64), "kembang api tetes"),
 "S11": (24.02, "Kamu mah orangnya téh pondok bo'ol banget.", "Abel diledek", "MS dua orang", "setinggi mata", "diam", (.36, .64), "-"),
 "S12": (26.68, "Eh, kedéngé nggak, aya suara léngkah kaki.", "Abel mendengar langkah", "CU", "setinggi mata", "dolly-in pelan", (.42, .63), "langkah berat"),
 "S13": (30.25, "Tapi itu bukan dari suara kembang api.", "Akar merayap ke kaki Abel", "ECU kaki", "setinggi tanah", "dolly mengikuti akar", (.42, .56), "akar merayap"),
 "S14": (32.72, "Mereka pun lari,", "Bertiga kabur ke arah kamera", "MLS", "rendah", "kamera mundur", (.50, .62), "lari di tanah"),
 "S15": (34.10, "tapi Abel Gehu tiba-tiba berhenti.", "Abel mendadak terpaku", "MS", "setinggi mata", "dolly-in", (.50, .64), "berhenti mendadak"),
 "S16": (36.35, "Cenahnya, aya yang megang punuknya.", "Ada tangan di tengkuk Abel", "CU", "samping", "dolly-in", (.44, .64), "detak jantung"),
 "S17": (38.90, "Aing nggak nénjo sih, tapi aing denger,", "Asep mengaku dengar sesuatu", "MCU", "3/4", "diam", (.60, .65), "-"),
 "S18": (42.55, "si dia sebut-sebut nama aing.", "Yang didengar: namanya sendiri", "CU", "rendah tipis", "dolly-in pelan", (.40, .64), "bisikan angin"),
 "S19": (45.32, "Mereka lari segancang mungkin,", "Lari melintasi kampung", "WS samping", "setinggi dada", "tracking samping", (.56, .58), "lari di tanah"),
 "S20": (47.40, "tapi suara langkah kaki semakin mendekat.", "Akar mengejar tepat di belakang kaki", "CU kaki", "setinggi tanah", "tracking mundur", (.50, .56), "langkah berat mendekat"),
 "S21": (50.20, "Abel pingsan,", "Abel tumbang", "MLS", "samping rendah", "diam, guncang saat jatuh", (.50, .52), "badan jatuh"),
 "S22": (51.50, "sedang kokodnya berada di babangusnya.", "Jarinya masih di hidung", "CU", "tinggi", "dolly-in", (.46, .62), "-"),
 "S23": (54.35, "Adz-dzuratu laa turiiduz-zawaaj…", "Abel mengigau, jagung pengantin menggeleng", "MCU", "rendah tanah", "diam", (.36, .58), "gemerisik kecil"),
 "S24": (57.50, "Apa cenah? / Nggak nyaho.", "Asep dan Jule bengong", "MS dua orang", "POV Abel dari tanah", "diam", (.36, .66), "-"),
 "S25": (60.05, "Aya yang megang punuk aing!", "Abel bangkit panik", "MCU", "setinggi mata", "guncang", (.50, .64), "-"),
 "S26": (61.95, "INNAMAA SYUDUDUU!!", "Klimaks: ketiganya melotot", "MS ke CU", "rendah", "crash zoom", (.50, .64), "HENING"),
 "S27": (64.15, "Itu aing!", "Tangan di tengkuk ternyata Asep", "MCU dua orang", "3/4", "diam", (.62, .66), "-"),
 "S28": (65.90, "Terus tadi yang megang kaki aing siapa, ha?", "Kakinya dicengkeram akar", "MCU ke ECU kaki", "setinggi mata lalu tanah", "crane turun", (.50, .62), "akar mencengkeram"),
 "S29": (68.12, "Semua api mengecil.", "Semua obor meredup", "WS", "belakang mereka", "diam", (.50, .62), "api meredup"),
 "S30": (69.85, "Akar beringin bangkit,", "Akar menyembul dari tanah", "LS", "setinggi tanah", "crane naik", (.50, .58), "tanah retak"),
 "S31": (71.33, "membentuk sosok tinggi bermata kosong.", "Wajah jurig pertama kali terlihat", "MS ke CU", "sangat rendah", "tilt naik ke wajah", (.50, .66), "kayu berderit"),
 "S32": (74.38, "Modarin apinya! Modarin!", "Asep panik memadamkan api", "MS", "setinggi mata", "genggam", (.54, .66), "api membesar"),
 "S33": (77.55, "Sosok itu popolongoan ke Abel Gehu.", "Jurig malah melongo", "OTS CU", "dari balik Abel", "dolly-in", (.60, .66), "kayu berderit"),
 "S34": (80.48, "Kokod Abel Gehu pun nggak bica belgelak,", "Tangannya kaku", "CU tangan", "sedikit tinggi", "diam", (.50, .60), "-"),
 "S35": (83.20, "ujungnya menyala abangku semongko.", "Ujung tangan menyala, telapak jadi semangka", "MS", "setinggi mata", "dolly mundur", (.44, .62), "api menyala"),
 "S36": (85.86, "Jule, lari! Jule! Jul—", "Abel menyuruh Jule lari", "CU", "3/4", "dolly-in", (.42, .64), "-"),
 "S37": (89.00, "Babangusnya Abel Gehu tetep ngajerit, tapi soranya hilang.", "Mulut menjerit tanpa suara", "CU ke ECU", "setinggi mulut", "dolly-in terus", (.50, .60), "HENING lalu dengung"),
 "S38": (92.75, "Jurignya mencoba ngemukbang babatemen si Jule.", "Jurig berkobar dan menerkam", "WS", "rendah", "dolly-in", (.50, .68), "api berkobar"),
 "S39": (95.93, "Balikin temen aing!", "Jule melawan", "MS", "rendah (pahlawan)", "dolly-in", (.42, .67), "-"),
 "S40": (97.62, "Tepat pukul 00:00,", "23:59 berubah jadi 00:00", "ECU HP", "3/4 tinggi", "dolly-in", (.50, .62), "detik jam"),
 "S41": (99.82, "kembang api meledak", "Langit penuh kembang api", "WS", "sangat rendah", "crane naik", (.50, .62), "kembang api"),
 "S42": (101.48, "dan Asep Stum pun bergorowok:", "Asep mengambil napas", "MS", "rendah", "dolly-in", (.46, .66), "kembang api jauh"),
 "S43": (103.85, "Sok…! Sama aing diaduin sama bapak aing!", "Ancaman Asep: mengadu ke bapak", "MCU", "dari arah jurig", "guncang", (.54, .66), "kembang api jauh"),
 "S44": (107.70, "Bapak aing tentara!", "Jurignya ciut", "CU jurig", "rendah", "dolly mundur", (.50, .66), "api meredup"),
 "S45": (109.50, "Tapikan maneh yatim.", "Jule membocorkan kebohongan", "MCU dua orang", "setinggi mata", "diam (deadpan)", (.36, .65), "jangkrik"),
 "S46": (111.45, "Untungnya si jurig mantep itu nggak ngedangu,", "Jurig tidak dengar, sudah tersinggung", "MS jurig", "rendah", "diam", (.52, .68), "-"),
 "S47": (114.48, "dia pergi sambil bilang:", "Jurig ngeloyor pulang", "LS", "belakang anak-anak", "diam", (.56, .62), "langkah berat"),
 "S48": (116.05, "Aduan…!", "Jurig menoleh dan meledek", "CU jurig", "rendah", "diam", (.44, .66), "-"),
 "S49": (117.80, "Malam tahun baru selesai, dan malam itu pun kembali normal.", "Obor menyala lagi, kampung tenang", "WS", "tinggi", "crane turun", (.50, .60), "kembang api jauh, jangkrik"),
 "S50": (121.92, "Trio bantangor pun menikmati sisa malamnya", "Bertiga ngemil batu nisan", "MS bertiga", "setinggi mata", "dolly-in", (.50, .62), "gigit batu, api unggun"),
 "S51": (124.98, "dengan ngemukbang batu nisan.", "Gigitan terakhir di nisan asli", "CU", "setinggi mulut", "dolly-in", (.50, .62), "gigit batu"),
}
AKHIR = 7606 / 60; ID = list(D); T0 = {k: D[k][0] for k in ID}; T1 = {k: (D[ID[i + 1]][0] if i + 1 < len(ID) else AKHIR) for i, k in enumerate(ID)}
A = Aktor
SEMUA_API = .06


def alat(nama): return ("prop", *["PROP_" + n for n in nama])
def buang(*r):
    for x in r: T.taruh(x, (0, 0, -20))
def pegang(root, loc=(0, -.03, -.235), rot=(0, 0, 0), sc=1., sendi="ASEP_Elbow_R"): return T.tempel(root, sendi, loc, rot, sc)
def sembunyi(P):
    for o in O:
        if o.get("chr") == T.PX.get(P): o.hide_render = True
def lambai(s, f=9, g=16): return lambda t: {"bahuL": (g * math.sin(t * f), 0, 0), "bahuR": (g * math.sin(t * f + 1.4), 0, 0), "sikuL": (.7 * g * math.sin(t * f + .8), 0, 0), "sikuR": (.7 * g * math.sin(t * f + 2.1), 0, 0)}
def takut(a, t, **k): a.kunci([(t, {"takut": 1, "smile": 0, "brow_up": .5, **k})]); return a
def mc(P, t, u, jarak, sudut, dz, L, off=(0, 0, 0)):
    """Kunci kamera di depan wajah P."""
    return (t, depan(P, t, jarak, sudut, dz), mata(P, t) + V(off), u, L)
def lampu_depan(p, e=45, c=HG, s=-1, **k):
    p = V(p); cahaya(p + V((.95 * s, -1.9, .75)), p, e * 1.3, c, 1.1, **k); return cahaya(p + V((-1.6 * s, .9, 1.4)), p, e * .8, DG, .8)
def kobar(t0, t1, a, b): nilai("JURIG_Root", "kobar", [(t0, a), (t1, b)])


def S01(a, b):
    mulai(a, b, "trio", alat(["KorekKayu", "KotakKembangApi"])); buang("JULEK_Root", "KOREK_Root")
    A("ASEP").main([(a, "nyekes")]).jalur([(a, (-.72, .45, 0), -6)]).muka([(a, "ketawa")]).tambah(lambda t: {"bahuR": (-9 * hal((t - a) / 1.2), 0, 0), "kepala": (6, 0, 8)}); anim.S["aktor"]["ASEP"].diam = .8
    takut(A("ABEL"), a).main([(a, "Panik")]).jalur([(a, (.10, 1.5, 0), -14), (a + 1.3, (-.16, 1.05, 0), -22)]).tambah(lambai(1, 12, 20)).gemetar(a, b, 1.5); anim.S["aktor"]["ABEL"].kunci([(a, {"mouth_open": .9})]); T.taruh("KOTAK_Root", (-1.35, .35, .02), 14, 1.2); bakar(); O["KOREK_Batang"].rotation_mode = "QUATERNION"; genggam("KOREK_Batang", "ASEP", (-.55, -.25, .8), 1.9)
    lampu_depan((-.8, .5, 1.3), 40); cahaya((-1.6, -.6, 2.3), (-1.75, 2, 1.2), 26, HG, .8); g = V((-1.1, 1.0, 1.42)); kamera([(a, (-1.10, -2.35, 1.38), g, (.46, .63), 32), (b, (-1.16, -1.85, 1.36), g, (.46, .62), 32)])
def S02(a, b):
    mulai(a, b, "trio", alat(["KotakKembangApi"])); T.taruh("KOTAK_Root", (.55, -.2, .02), 10, 1.2)
    A("ASEP").main([(a, "nyekes")]).jalur([(a, (.35, .3, 0), 170)]); A("JULE").main([(a, "nantang")]).jalur([(a, (-.35, .35, 0), 190)]).muka([(a, "ketawa")]); takut(A("ABEL"), a).main([(a, "Panik")]).jalur([(a, (1.15, .0, 0), 160)]); bakar()
    cahaya((-3, -3.5, 4), (0, 1, 1), 160, DG, 2).data.use_shadow = False; kamera([(a, (.9, -7.6, .55), (0, 3, 3.7), (.5, .62), 22), (b, (.6, -6.7, 1.0), (0, 3, 3.7), (.5, .62), 22)])
def S03(a, b):
    mulai(a, b, "trio"); buang("ASEP_Root", "JULEK_Root"); takut(A("ABEL"), a).main([(a, "Panik")]).jalur([(a, (.1, -.3, 0), 0)]).bicara((5.8, 6.75), (7.24, 8.46)).tambah(lambai(1, 11, 14)).gemetar(a, b, 1.); bakar(); lampu_depan(mata("ABEL", a), 42)
    kamera([mc("ABEL", a, (.5, .66), 1.75, -14, .12, 50, (0, 0, 0)), mc("ABEL", b, (.5, .64), 1.45, -10, .10, 50)], .010)
def S04(a, b):
    mulai(a, b, "trio"); buang("ASEP_Root", "ABEL_Root"); A("JULE").main([(a, "idle"), (a + .25, "nantang", .4)]).jalur([(a, (0, -.2, 0), 8)]).muka([(a, "neutral"), (a + .5, "ketawa")]).tambah(lambda t: {"bahuR": (9 * math.sin(t * 7) * di(t, 9.3, 10.7), 0, 0)}); bakar(); lampu_depan(mata("JULE", a), 48)
    kamera([mc("JULE", a, (.56, .68), 2.7, 22, -.75, 40), mc("JULE", b, (.56, .68), 2.2, 16, -.7, 40)])
def S05(a, b):
    mulai(a, b, "trio", "akar"); A("JULE").main([(a, "nantang"), (13.0, "laugh", .5)]).jalur([(a, (-.5, -.55, 0), 10)]).muka([(a, "ketawa")]); A("ASEP").main([(a, "idle")]).jalur([(a, (.22, .15, 0), -4)]).tambah(lambda t: {"kepala": (0, 0, 24 * di(t, 12.2, 15, .4))}); takut(A("ABEL"), a, look_x=-.5).main([(a, "Panik")]).jalur([(a, (.85, .55, 0), -12)]).gemetar(a, b, 1); bakar()
    T.taruh("RAYAP_Root", (-.35, 1.7, .02), 0, 1.35); nilai("RAYAP_Root", "merayap", [(a + .4, 0), (b, 1)]); T.taruh("AKAR_Root", (-.22, 1.15, 0), 0, 3.2); nilai("AKAR_Root", "muncul", [(12.4, 0), (14.8, 1)]); nilai("AKAR_Root", "cengkeram", [(a, 0), (14.4, 0), (b, .8)])
    lampu_depan((0, 0, 1.3), 60); cahaya((-2.0, .3, 2.2), (-.2, 1.2, .4), 75, DG, .6); kamera([(a, (-.35, -2.7, 1.45), (-.5, -.5, 1.45), (.40, .64), 34), (b, (.1, -3.7, 1.55), (0, 0, 1.4), (.46, .66), 34)])
def S06(a, b):
    mulai(a, b, "trio"); buang("ASEP_Root", "ABEL_Root"); A("JULE").main([(a, "nantang"), (16.7, "scold", .3)]).jalur([(a, (0, -.2, 0), 0)]).muka([(a, "ketawa")]).bicara((15.88, 16.62), (16.8, 17.45)).tambah(lambda t: {"kepala": (-5, 7 * di(t, 16.7, 17.6), -16 * di(t, 16.75, 17.7))}); bakar(); lampu_depan(mata("JULE", a), 34); kamera([mc("JULE", a, (.42, .64), 1.35, 18, .0, 60), mc("JULE", b, (.42, .64), 1.25, 18, 0, 60)])
def S07(a, b):
    mulai(a, b, "trio"); buang("ABEL_Root"); A("JULE").main([(a, "nantang")]).jalur([(a, (-.48, -.2, 0), 20), (a + .3, (-.48, -.2, 0), 48)]).muka([(a, "ketawa")]).bicara((17.92, 18.32), (18.54, 18.95)); A("ASEP").main([(a, "idle"), (18.75, "shock", .25)]).jalur([(a, (.78, -.1, 0), 0), (18.1, (.78, -.1, 0), 0), (18.45, (.78, -.1, 0), -36)]).muka([(a, "neutral"), (18.75, "kaget")]); bakar(); lampu_depan((0, -.2, 1.4), 48)
    kamera([(a, (-.1, -2.75, 1.5), (-.48, -.3, 1.45), (.36, .65), 44), (18.3, (-.1, -2.7, 1.5), (-.48, -.3, 1.45), (.36, .65), 44), (18.85, (.3, -2.6, 1.5), (.62, -.2, 1.45), (.56, .65), 44)])
def S08(a, b):
    mulai(a, b, "trio", alat(["KorekKayu"])); buang("JULEK_Root", "ABEL_Root", "KOREK_Root"); A("ASEP").main([(a, "nyekes")]).jalur([(a, (0, -.2, 0), 0)]).muka([(a, "neutral")]).tambah(lambda t: {"sikuR": (0, 0, 16 * hal((t - 19.42) / .12) - 16 * hal((t - 19.62) / .3))})
    T.tempel("KOREK_Batang", "ASEP_Elbow_R", (0, -.045, -.235), (92, 0, 0), 1.9); nilai("KOREK_Root", "nyala", [(19.48, 0), (19.56, 1)]); bakar(); bpy.context.scene.frame_set(20); T.segar(); g = O["ASEP_Elbow_R"].matrix_world @ V((0, -.05, -.24)) + V((0, 0, .09)); cahaya(g + V((-.7, -.8, .5)), g, 9, DG, .5); cahaya(g + V((.4, -.5, -.1)), g, 14, API, .25, .5, [(19.48, 0), (19.56, 1.6), (19.8, 1), (b, 1)]); kamera([(a, g + V((.12, -.72, .10)), g, (.5, .60), 55), (b, g + V((.08, -.64, .08)), g, (.5, .60), 55)], .002, fokus=g, f=5)
def tetes(P="ASEP", sc=1.25, rot=(70, 0, 0)):
    pegang("TETES_Root", (0, -.03, -.23), rot, sc, f"{T.PX[P]}_Elbow_R")
def S09(a, b):
    mulai(a, b, "trio", alat(["KembangApiTetes"])); buang("JULEK_Root", "ABEL_Root"); A("ASEP").main([(a, "nyekes")]).jalur([(a, (0, -.2, 0), 0)]).muka([(a, "kosong"), (20.46, "marah"), (21.14, "kosong")]).bicara((20.48, 21.12)); nilai("TETES_Root", "habis", [(a, .05), (b, .2)]); bakar(); genggam("TETES_Root", "ASEP", (-.75, -.45, .75), 1.25); lampu_depan(mata("ASEP", a), 36); kamera([mc("ASEP", a, (.5, .68), 1.75, 0, -.05, 50), mc("ASEP", b, (.5, .68), 1.75, 0, -.05, 50)], .0015)
def S10(a, b):
    mulai(a, b, "trio", alat(["KembangApiTetes"])); buang("ASEP_Root", "ABEL_Root"); A("JULE").main([(a, "nantang")]).jalur([(a, (0, -.2, 0), 12)]).muka([(a, "ketawa")]).bicara((21.64, 22.06), (22.4, 23.46), (23.56, 23.75)).tambah(lambda t: {"bahuR": (0, 0, 15 * math.sin(t * 6.5)), "sikuR": (-18, 0, 12 * math.sin(t * 6.5 + .7))}); nilai("TETES_Root", "habis", [(a, .2), (b, .4)]); bakar(); genggam("TETES_Root", "JULE", (-.55, -.35, .85), 1.25); lampu_depan(mata("JULE", a), 38); kamera([mc("JULE", a, (.40, .66), 2.0, 16, -.05, 48), mc("JULE", b, (.42, .66), 1.75, 12, -.05, 48)])
def S11(a, b):
    mulai(a, b, "trio"); buang("ASEP_Root"); A("JULE").main([(a, "nantang")]).jalur([(a, (-.40, -.15, 0), 40)]).muka([(a, "ketawa")]).bicara((24.18, 25.42), (25.42, 26.64)).tambah(lambda t: {"bahuR": (-14 * abs(math.sin(t * 5.2)), 0, 10)}); ab = takut(A("ABEL"), a, blink=.25).main([(a, "Kaku")]).jalur([(a, (.40, -.05, 0), -18)]); ab.bl = .25; ab.tambah(lambda t: {"kepala": (12 * hal((t - 25.4) / .5), 0, 0)}); bakar(); lampu_depan((0, -.2, 1.4), 50)
    kamera([(a, (-.1, -3.65, 1.5), (0, -.2, 1.47), (.50, .65), 40), (b, (.0, -3.35, 1.5), (0, -.2, 1.47), (.50, .65), 40)])
def S12(a, b):
    mulai(a, b, "trio"); buang("ASEP_Root", "JULEK_Root"); ab = takut(A("ABEL"), a, look_x=0).main([(a, "Kaku"), (26.75, "Panik", .3)]).jalur([(a, (0, -.3, 0), 0)]).bicara((26.72, 28.2), (28.86, 30.1)).gemetar(a, b, .8); ab.kunci([(27.9, {"look_x": 0}), (28.15, {"look_x": .9}), (29.2, {"look_x": .9}), (29.45, {"look_x": -.9})]); ab.tambah(lambda t: {"kepala": (0, 0, 20 * di(t, 28.2, 29.3, .25) - 18 * hal((t - 29.35) / .3))}); bakar(); lampu_depan(mata("ABEL", a), 30, DG, 1); kamera([mc("ABEL", a, (.42, .64), 1.55, 12, .02, 58), mc("ABEL", b, (.42, .63), 1.15, 8, .0, 58)])
def S13(a, b):
    mulai(a, b, "trio", "akar", api=.8); buang("ASEP_Root", "JULEK_Root", "AKAR_Root"); takut(A("ABEL"), a).main([(a, "Kaku")]).jalur([(a, (0, 0, 0), 0)]).gemetar(a, b, 1.2).tambah(lambda t: {"pahaL": (-12 * hal((t - 31.9) / .3), 0, 0), "lututL": (20 * hal((t - 31.9) / .3), 0, 0)}); T.taruh("RAYAP_Root", (.12, 1.05, .02), 0, 2.0); nilai("RAYAP_Root", "merayap", [(a, .3), (b, 1)]); bakar(); cahaya((-.9, -1.1, .9), (0, .1, .1), 14, HG, .5); cahaya((1.2, 1.4, .9), (.1, .5, .05), 22, DG, .5)
    kamera([(a, (.62, -.85, .20), (.1, .7, .08), (.52, .52), 32), (b, (.50, -.95, .24), (.05, .1, .14), (.46, .54), 38)])
def lari3(a, b, y0, y1, muka="kaget", dx=0):
    A("JULE").main([(a, "idle")]).jalur([(a, (-.62 + dx, y0 - .35, 0), 0), (b, (-.62 + dx, y1 - .35, 0), 0, 1)]).muka([(a, muka)]).lari(a - 1, b + 1); A("ASEP").main([(a, "idle")]).jalur([(a, (.58 + dx, y0 - .15, 0), 0), (b, (.58 + dx, y1 - .15, 0), 0, 1)]).muka([(a, muka)]).lari(a - 1, b + 1)
    for k in ("JULE", "ASEP"): anim.S["aktor"][k].diam = .9
def S14(a, b):
    mulai(a, b, "trio"); lari3(a, b, 1.0, -2.1); ab = takut(A("ABEL"), a, mouth_open=.9).main([(a, "Lari")]).jalur([(a, (0, 1.25, 0), 0), (b, (0, -1.85, 0), 0, 1)]).lari(a - 1, b + 1); bakar(); cahaya((-2, -5, 2.6), (0, -.8, 1.1), 130, HG, 1.4); cahaya((2, 1.5, 3), (0, -1, 1), 110, DG)
    kamera([(a, (.1, -3.1, .75), (0, .9, 1.35), (.5, .62), 30), (b, (.0, -4.6, .85), (0, -2.0, 1.35), (.5, .64), 30)], .02)
def S15(a, b):
    mulai(a, b, "trio"); s = 35.05; A("JULE").main([(a, "idle")]).jalur([(a, (-.72, -1.0, 0), 0), (a + 1.6, (-1.0, -5.6, 0), 0, 1)]).muka([(a, "kaget")]).lari(a - 1, b + 1); A("ASEP").main([(a, "idle")]).jalur([(a, (.68, -.8, 0), 0), (a + 1.7, (1.0, -5.6, 0), 0, 1)]).muka([(a, "kaget")]).lari(a - 1, b + 1)
    takut(A("ABEL"), a, mouth_open=.3).main([(a, "Lari"), (s, "Kaku", .22)]).jalur([(a, (0, -.3, 0), 0), (s, (0, -1.6, 0), 0, 1), (s + .3, (0, -1.72, 0), 0)]).lari(a - 1, s + .1).gemetar(s + .3, b + 1, 1.6); bakar(); lampu_depan((0, -1.7, 1.4), 45); kamera([(a, (.35, -4.6, 1.25), (0, -.6, 1.42), (.5, .62), 38), (s, (.3, -4.3, 1.35), (0, -1.75, 1.45), (.5, .64), 42), (b, (.15, -3.7, 1.42), (0, -1.75, 1.48), (.5, .65), 46)], .01)
def tangan_asep(x, y, rz=0, a=0., penuh=False, e="ketawa"):
    """Asep berdiri di belakang Abel (0, y), telapak kanan di tengkuk Abel."""
    return A("ASEP").main([(a, "idle")]).jalur([(a, (x, y + .50, 0), rz)]).muka([(a, e)]).tambah(lambda t: {"bahuR": (-103, 0, 6), "sikuR": (-4, 0, 0)})
def S16(a, b):
    mulai(a, b, "trio", api=.7); buang("JULEK_Root"); ab = takut(A("ABEL"), a, mouth_open=.15, look_x=0).main([(a, "Kaku")]).jalur([(a, (0, -1.7, 0), 0)]).gemetar(a, b, 1.); ab.kunci([(37.3, {"look_x": 0}), (37.6, {"look_x": -.9})]); tangan_asep(.16, -1.7, 0, a).tambah(lambda t: {"sikuR": (5 * math.sin(t * 7), 0, 0)}); bakar()
    turunan = {O["ASEP_Shoulder_R"], *O["ASEP_Shoulder_R"].children_recursive}
    for o in O:
        if o.get("chr") == "ASEP" and o not in turunan: o.hide_render = True; o.animation_data_clear() if "expr" in o else None
    m = mata("ABEL", a); cahaya(m + V((-1.3, -1.2, .7)), m, 22, DG, .8); cahaya(m + V((1.4, 1.0, .5)), m, 30, HG, .6); g = m + V((.05, .24, -.12)); kamera([(a, g + V((1.15, -.62, .16)), g, (.58, .58), 50), (b, g + V((1.06, -.57, .15)), g, (.58, .58), 50)])
def S17(a, b):
    mulai(a, b, "trio", api=.8); buang("JULEK_Root", "ABEL_Root"); s = A("ASEP").main([(a, "idle"), (41.0, "whisper", .35)]).jalur([(a, (0, -1.4, 0), -8)]).muka([(a, "marah"), (40.45, "neutral"), (40.95, "ketawa")]).bicara((39.04, 40.42), (40.98, 42.26)); s.tambah(lambda t: {"kepala": (0, 0, 13 * math.sin((t - 39) * 7) * di(t, 39.4, 40.4))}); bakar(); lampu_depan(mata("ASEP", a), 36); kamera([mc("ASEP", a, (.60, .66), 1.7, -20, .02, 50), mc("ASEP", b, (.60, .66), 1.55, -20, .02, 50)])
def S18(a, b):
    mulai(a, b, "trio", api=.5); buang("JULEK_Root", "ABEL_Root"); A("ASEP").main([(a, "idle")]).jalur([(a, (0, -1.4, 0), 6)]).muka([(a, "kaget")]).bicara((42.84, 44.3), (44.3, 45.14)).gemetar(44.2, b, .8).tambah(lambda t: {"kepala": (0, 0, 9 * der(t * .7)), "sikuR": (-70 * hal((t - 44.2) / .4), 0, 0)}); bakar(); m = mata("ASEP", a); cahaya(m + V((-1.2, -1.3, -.6)), m, 26, HG, .6); cahaya(m + V((1.3, 1., 1.2)), m, 34, DG, .6); kamera([mc("ASEP", a, (.42, .65), 1.45, 24, -.12, 58), mc("ASEP", b, (.42, .64), 1.05, 20, -.08, 58)])
def S19(a, b):
    mulai(a, b, "trio"); v = 3.0; L = b - a
    for k, x, y in (("JULE", .85, -2.1), ("ASEP", .1, -1.8), ("ABEL", -.75, -2.25)): A(k).main([(a, "Lari" if k == "ABEL" else "idle")]).jalur([(a, (-3.2 + x, y, 0), 90), (b, (-3.2 + x + v * L, y, 0), 90, 1)]).lari(a - 1, b + 1); anim.S["aktor"][k].diam = .9
    anim.S["aktor"]["JULE"].muka([(a, "kaget")]); anim.S["aktor"]["ASEP"].muka([(a, "kaget")]); takut(anim.S["aktor"]["ABEL"], a, mouth_open=.9); bakar(); cahaya((-1, -6, 3.2), (0, -2, 1), 230, HG, 2.5); cahaya((2, 1, 3.4), (0, -2, 1), 130, DG, 1.5)
    kamera([(a, (-2.4, -6.6, 1.15), (-3.0, -2, 1.2), (.52, .60), 32), (b, (-2.4 + v * L, -6.4, 1.1), (-3.0 + v * L, -2, 1.2), (.52, .60), 32)], .015)
def S20(a, b):
    mulai(a, b, "trio", "akar", api=.8); buang("JULEK_Root", "ASEP_Root"); v = 1.5; L = b - a; takut(A("ABEL"), a).main([(a, "Lari")]).jalur([(a, (0, .6, 0), 0), (b, (0, .6 - v * L, 0), 0, 1)]).lari(a - 1, b + 1, 2.5); bakar()
    for r, dx, d0, d1, s in (("RAYAP_Root", .1, 1.9, .55, 1.3), ("AKAR_Root", -.32, 1.5, .42, 1.5)):
        o = T.taruh(r, (0, 0, 0), 0, s)
        for f in bingkai(): t = wkt(f); u = (t - a) / L; o.location = (dx + .06 * math.sin(t * 9), .6 - v * (t - a) + d0 + (d1 - d0) * u, .02); o.keyframe_insert("location", frame=f)
    nilai("RAYAP_Root", "merayap", [(a, .6), (b, 1)]); nilai("AKAR_Root", "cengkeram", [(a, 0), (48.4, .5), (49.1, 0), (b, .7)])
    k = cahaya((-.8, -1.4, 1.2), (0, .6, .2), 26, HG, .6); k2 = cahaya((1.2, 2.2, 1.4), (0, 1.2, .1), 45, DG, .6)
    for q in (k, k2):
        y = q.location.y
        for f in bingkai(): q.location.y = y - v * (wkt(f) - a); q.keyframe_insert("location", frame=f)
    kamera([(a, (.42, -.95, .26), (0, .6, .34), (.5, .56), 32), (b, (.36, -.95 - v * L, .24), (0, .6 - v * L, .32), (.5, .56), 32)], .012)
    for c in (O["CAM"],):       # laju kamera harus tetap supaya sama dengan laju lari
        for f in bingkai(): t = wkt(f); c.location = (.42 - .06 * (t - a) / L + .01 * der(t, 1), -.95 - v * (t - a), .26 + .008 * der(t, 2)); cc.aim_at_screen(c, V((0, .6 - v * (t - a), .33)), .5, .56); c.keyframe_insert("location", frame=f); c.keyframe_insert("rotation_quaternion", frame=f)
def S21(a, b):
    mulai(a, b, "trio"); buang("JULEK_Root", "ASEP_Root"); ab = takut(A("ABEL"), a, blink=0).main([(a, "Kaku"), (50.45, "Pingsan", .5)]).jalur([(a, (0, -1.2, 0), 62)]); ab.kunci([(50.35, {"blink": 0}), (50.5, {"blink": 1})]); ab.melek = 1; bakar(); lampu_depan((-.3, -1.2, .7), 55); kamera([(a, (-.35, -4.6, .75), (-.25, -1.2, .75), (.5, .52), 34), (b, (-.35, -4.4, .7), (-.35, -1.2, .6), (.5, .52), 34)], .003, [(50.88, .05)])
def baring(a, b, **k):
    ab = takut(A("ABEL"), a, blink=1, takut=.3).main([(a, "Pingsan")]).jalur([(a, (0, -1.2, 0), 62)]); ab.bl = 1; return ab
def S22(a, b):
    mulai(a, b, "trio"); buang("JULEK_Root", "ASEP_Root"); baring(a, b).tambah(lambda t: {"sikuL": (3.5 * math.sin(t * 8) * di(t, 52.2, 54, .2), 0, 0)}); bakar(); T.segar(); m = T.mulut("ABEL").translation.copy(); print("KEPALA", m); cahaya(m + V((-.9, -1.1, 1.3)), m, 26, HG, .8); cahaya(m + V((1.0, .6, 1.1)), m, 24, DG, .6)
    kamera([(a, m + V((.35, -1.15, 1.15)), m + V((0, 0, .02)), (.48, .58), 50), (b, m + V((.22, -.72, .80)), m + V((0, 0, .02)), (.48, .58), 54)])
def S23(a, b):
    mulai(a, b, "trio", alat(["JagungPengantin"])); buang("JULEK_Root", "ASEP_Root"); ab = baring(a, b).bicara((55.92, 57.42)); bakar(); T.segar(); m = T.mulut("ABEL").translation.copy(); T.taruh("PENGANTIN_Root", (m.x + .42, m.y - .12, .01), 12, 1.7); O["PENGANTIN_Root"].scale = (.01,) * 3
    for t, s in ((55.55, .01), (55.75, 1.95), (55.88, 1.7), (56.95, 1.7)): O["PENGANTIN_Root"].scale = (s,) * 3; O["PENGANTIN_Root"].keyframe_insert("scale", frame=fr(t))
    cahaya(m + V((-.8, -1.4, 1.1)), m, 26, HG, .8); cahaya(m + V((1.1, .7, 1.0)), m, 26, DG, .6); g = m + V((.18, 0, .08)); kamera([(a, g + V((.05, -1.75, .62)), g, (.46, .56), 46), (b, g + V((.08, -1.5, .50)), g, (.46, .56), 46)])
def S24(a, b):
    mulai(a, b, "trio"); buang("ABEL_Root"); bungkuk = lambda t: {"dada": (24, 0, 0), "kepala": (12, 0, 0)}
    A("ASEP").main([(a, "idle"), (57.6, "whisper", .3)]).jalur([(a, (-.42, .2, 0), 8)]).muka([(a, "marah"), (58.75, "neutral")]).bicara((57.6, 58.7)).tambah(bungkuk).tambah(lambda t: {"kepala": (0, 0, 26 * hal((t - 58.75) / .2))}); A("JULE").main([(a, "idle"), (58.95, "nantang", .3)]).jalur([(a, (.42, .2, 0), -8)]).muka([(a, "neutral"), (58.98, "ketawa"), (59.94, "jule_pout")]).bicara((59.0, 59.92)).tambah(bungkuk).tambah(lambda t: {"kepala": (0, 0, 14 * math.sin((t - 59) * 8) * di(t, 59, 59.9))}); bakar(); cahaya((-1.2, -1.8, .5), (0, 0, 1.4), 45, HG, 1); cahaya((1.8, 1.4, 2.8), (0, 0, 1.4), 60, DG)
    kamera([(a, (.0, -1.75, .40), (0, .0, 1.38), (.5, .64), 32), (b, (.0, -1.70, .42), (0, .0, 1.38), (.5, .64), 32)], .004)
def S25(a, b):
    mulai(a, b, "trio", api=.8); buang("JULEK_Root"); ab = takut(A("ABEL"), a, blink=0).main([(a, "Kaku"), (a + .02, "Panik", .3)]).jalur([(a, (0, -1.35, 0), 0), (a + .22, (0, -1.2, 0), 0)]).bicara((60.22, 61.78)).gemetar(a, b, 1.6).tambah(lambda t: {"z": -.55 * (1 - hal((t - a) / .22)), "kepala": (0, 0, 14 * math.sin(t * 5))}); tangan_asep(.17, -1.2, 0, a, e="neutral"); bakar(); lampu_depan(mata("ABEL", b), 40)
    m = mata("ABEL", b); kamera([(a, m + V((1.05, -1.75, .0)), m, (.36, .64), 38), (b, m + V((.92, -1.42, .02)), m, (.34, .64), 40)], .012, [(60.25, .03)])
def S26(a, b):
    mulai(a, b, "trio", api=.8); s = 62.04
    for k, x, y, r in (("JULE", -.62, -.95, 14), ("ASEP", .62, -.95, -14)): A(k).main([(a, "idle"), (s, "shock", .16)]).jalur([(a, (x, y, 0), r)]).muka([(a, "neutral"), (s, "kaget")]).gemetar(s, b, 1.8); anim.S["aktor"][k].diam = 1.15
    ab = takut(A("ABEL"), a).main([(a, "Kaku"), (s, "Panik", .16)]).jalur([(a, (0, -1.2, 0), 0)]).gemetar(s, b, 1.8); ab.kunci([(s, {"mouth_open": .1}), (s + .1, {"mouth_open": 1})]); bakar(); cahaya((-1.4, -3, .5), (0, -1, 1.4), 70, HG, 1); cahaya((1.8, .6, 3), (0, -1, 1.4), 90, DG); g = V((0, -1.2, 1.5))
    kamera([(a, (.0, -4.3, 1.05), g, (.5, .62), 34), (s, (.0, -4.3, 1.05), g, (.5, .62), 34), (s + .22, (0, -3.4, 1.15), g, (.5, .64), 44), (62.70, (0, -3.35, 1.15), g, (.5, .64), 44), (62.92, (0, -2.75, 1.25), g, (.5, .64), 58), (b, (0, -2.65, 1.25), g, (.5, .64), 58)], .004, [(s, .035), (62.75, .045)])
def S27(a, b):
    mulai(a, b, "trio"); buang("JULEK_Root"); ab = takut(A("ABEL"), a, mouth_open=.0, blink=.2).main([(a, "Kaku")]).jalur([(a, (-.12, -1.2, 0), 0)]); ab.bl = .2; ab.kunci([(64.3, {"look_x": 0, "takut": 1}), (65.0, {"look_x": .9, "takut": .2}), (65.6, {"blink": .4})]); ab.tambah(lambda t: {"kepala": (0, 0, 24 * hal((t - 64.75) / .4))}); tangan_asep(.26, -1.2, -6, a).bicara((64.28, 65.05)).tambah(lambda t: {"sikuR": (9 * math.sin(t * 11) * di(t, 64.4, 65.7), 0, 0)}); bakar(); lampu_depan((.1, -1.1, 1.45), 46); m = V((.14, -1.0, 1.5)); kamera([(a, (.45, -3.15, 1.52), m, (.5, .65), 46), (b, (.40, -2.95, 1.52), m, (.5, .65), 46)], .003)
def S28(a, b):
    mulai(a, b, "trio", "akar", api=.8); buang("JULEK_Root", "ASEP_Root", "RAYAP_Root"); T.taruh("AKAR_Root", (.09, -1.0, 0), 0); takut(A("ABEL"), a, look_y=0).main([(a, "Kaku")]).jalur([(a, (0, -1.0, 0), 0)]).bicara((65.94, 67.95)).gemetar(a, b, 1).tambah(lambda t: {"kepala": (16 * hal((t - 66.5) / .3), 0, 0)}); nilai("AKAR_Root", "cengkeram", [(a, .7), (67.3, .75), (67.55, 1)]); bakar(); m = mata("ABEL", a); cahaya((-1.2, -2.5, 1.7), (0, -1, 1.3), 34, HG, .8); cahaya((-.8, -2.1, .8), (.08, -1, .1), 15, HG, .4); cahaya((1.3, .3, 1.2), (.05, -1, .4), 34, DG, .7)
    kamera([(a, m + V((.25, -1.75, .0)), m, (.5, .65), 48), (66.55, m + V((.22, -1.7, 0)), m, (.5, .65), 48), (67.25, (.50, -1.98, .36), (.09, -1.0, .15), (.5, .57), 42), (b, (.46, -1.88, .34), (.09, -1.0, .15), (.5, .57), 44)], .005)
def S29(a, b):
    mulai(a, b, "trio", alat(["ApiUnggun"])); T.taruh("UNGGUN_Root", (0, -1.3, .02), 0, .6); red = [(68.45, 1), (69.35, SEMUA_API)]; nilai("BRG_Root", "api", red); nilai("BRG_Root", "lampu", [(68.45, 1), (69.35, .1)]); nilai("UNGGUN_Root", "api", [(68.45, 1), (69.35, .22)])
    A("JULE").main([(a, "idle"), (69.1, "shock", .3)]).jalur([(a, (-.75, -.55, 0), 178)]); A("ASEP").main([(a, "idle"), (69.0, "shock", .3)]).jalur([(a, (.75, -.55, 0), 184)]); takut(A("ABEL"), a).main([(a, "Panik")]).jalur([(a, (0, -.35, 0), 180)]).gemetar(a, b, 1); bakar(); cahaya((-2.5, -3, 3.4), (0, 0, 1), 130, HG, 1.5, 0, [(68.45, 1), (69.35, .06)]); cahaya((-2.8, -1.2, 4), (0, 1, 1.4), 120, DG, 1.2)
    kamera([(a, (.25, -5.2, 1.5), (0, .5, 1.75), (.5, .60), 28), (b, (.15, -4.8, 1.5), (0, .5, 1.75), (.5, .60), 28)])
JR = (0, 1.5, 0)
def gelap(a, b, *muat, api=SEMUA_API): mulai(a, b, *muat, api=api, lampu=.1)
def S30(a, b):
    gelap(a, b, "trio", "jurig", "akar"); buang("JULEK_Root", "ASEP_Root", "ABEL_Root"); A("JURIG").main([(a, "Tegak")]).jalur([(a, JR, 0)]); nilai("JURIG_Root", "bangkit", [(a - .1, .0), (b, .52)]); T.taruh("RAYAP_Root", (-.7, .7, .02), 160, 1.3); nilai("RAYAP_Root", "merayap", [(a, .3), (b, 1)]); T.taruh("AKAR_Root", (.75, .35, 0), 0, 1.8); nilai("AKAR_Root", "muncul", [(a, 0), (70.6, 1)]); nilai("AKAR_Root", "cengkeram", [(a, 0), (b, .9)]); bakar(); cahaya((-2.4, -.6, 2.6), (0, 1.3, .6), 120, DG, .8); cahaya((1.6, -.8, .4), (0, 1.3, .7), 34, API, .5, .3)
    kamera([(a, (.35, -1.9, .22), (0, 1.4, .30), (.5, .52), 28), (b, (.30, -2.1, .42), (0, 1.4, 1.0), (.5, .58), 28)], .006, [(70.1, .02), (70.65, .03)])
def S31(a, b):
    gelap(a, b, "jurig"); A("JURIG").main([(a, "Tegak"), (73.0, "Popolongoan", .9)]).jalur([(a, JR, 0)]).tambah(lambda t: {"kepala": (0, 8 * di(t, 73.6, 74.6, .3), 0)}); nilai("JURIG_Root", "bangkit", [(a, .52), (72.9, 1)]); bakar(); cahaya((-1.9, -.7, 3.4), (0, 1.2, 2.4), 95, DG, .7); cahaya((1.5, -.6, .8), (0, 1.3, 2.0), 40, API, .5, .3)
    m = mata("JURIG", b); kamera([(a, (.45, -1.9, .40), (0, 1.4, 1.0), (.5, .60), 28), (72.7, (.35, -1.6, .75), (0, 1.35, 2.5), (.5, .64), 30), (b, (.25, -1.35, 1.5), m, (.5, .64), 42)], .006, [(72.0, .02)])
def S32(a, b):
    gelap(a, b, "trio", alat(["ApiUnggun"])); buang("ABEL_Root"); T.taruh("UNGGUN_Root", (.05, -1.7, .02), 0, .7); nilai("UNGGUN_Root", "api", [(a, .25), (75.2, .2), (75.75, .5), (76.2, .22), (76.75, 1.25), (b, 1.1)]); injak = lambda t: {"pahaR": (-62 * abs(math.sin(t * 7.5)), 0, 0), "lututR": (70 * abs(math.sin(t * 7.5)), 0, 0), "bahuL": (20 * math.sin(t * 13), -40, 0), "bahuR": (20 * math.sin(t * 13 + 2), 40, 0)}
    A("ASEP").main([(a, "nyekes")]).jalur([(a, (.12, -1.08, 0), 0), (76.6, (.12, -1.08, 0), 0), (76.85, (.16, -.72, 0), 0)]).muka([(a, "marah"), (76.75, "kaget")]).bicara((74.48, 75.7), (76.26, 77.04)).tambah(lambda t: {k: tuple(x * (1 - hal((t - 76.7) / .15)) for x in v) for k, v in injak(t).items()}); A("JULE").main([(a, "shock")]).jalur([(a, (-.75, -.35, 0), 20)]).muka([(a, "kaget")]).gemetar(a, b); bakar(); cahaya((-1.8, -3.2, 2.2), (0, -1, 1.2), 48, DG, 1); cahaya((.1, -2.1, .5), (.1, -1.0, 1.3), 24, API, .4, .4, [(a, .5), (76.2, .5), (76.75, 2.2), (b, 2)])
    kamera([(a, (.35, -4.1, 1.15), (.05, -1.0, 1.28), (.52, .62), 38), (b, (.25, -3.8, 1.1), (.05, -1.0, 1.28), (.52, .62), 38)], .018, [(76.72, .03)])
def S33(a, b):
    gelap(a, b, "trio", "jurig"); buang("JULEK_Root", "ASEP_Root"); A("JURIG").main([(a, "Tegak"), (a + .1, "Popolongoan", .7)]).jalur([(a, (.15, 1.2, 0), 0)]).tambah(lambda t: {"kepala": (0, 10 * math.sin((t - 78) * 2.2) * hal((t - 78.4) / .4), 0)}); nilai("JURIG_Root", "melongo", [(78.25, 0), (78.7, 1)]); takut(A("ABEL"), a).main([(a, "Kaku")]).jalur([(a, (-.42, -.85, 0), 172)]).gemetar(a, b, 1.6); bakar(); m = mata("JURIG", b); cahaya(m + V((-1.7, -1.3, .8)), m, 70, DG, .7); cahaya(m + V((1.4, -1.0, -1.2)), m, 26, API, .5, .3); cahaya((-1.6, -2.4, 2.4), (-.4, -.9, 1.4), 22, DG, .8)
    kamera([(a, (.05, -2.75, 1.45), m, (.58, .72), 32), (b, (.0, -2.25, 1.55), m, (.58, .70), 34)])
def S34(a, b):
    gelap(a, b, "trio"); buang("JULEK_Root", "ASEP_Root"); takut(A("ABEL"), a, look_y=-.6).main([(a, "Kaku")]).jalur([(a, (0, -.6, 0), 0)]).gemetar(81.3, 82.9, 4.).tambah(lambda t: {"kepala": (18, 0, 16 * math.sin((t - 80.5) * 2.6))}); bakar(); g = V((0, -.92, 1.25)); cahaya(g + V((-1., -1.1, .8)), g, 24, DG, .7); cahaya(g + V((1., -.6, -.2)), g, 14, HG, .5); kamera([(a, g + V((.12, -1.45, .28)), g, (.5, .56), 48), (b, g + V((.05, -1.20, .22)), g, (.5, .56), 48)], .003)
def S35(a, b):
    gelap(a, b, "trio", "jurig"); buang("JULEK_Root", "ASEP_Root"); A("JURIG").main([(a, "Popolongoan"), (83.8, "Pegang", .9)]).jalur([(a, (.28, 1.35, 0), 0)]); nilai("JURIG_Root", "melongo", [(a, 1)]); ab = takut(A("ABEL"), a, nyala=0, semongko=0, mouth_open=.3).main([(a, "Kaku")]).jalur([(a, (-.1, -.35, 0), 4)]).gemetar(a, b, 1); ab.kunci([(83.9, {"nyala": 0}), (84.25, {"nyala": 1}), (85.12, {"semongko": 0, "mouth_open": .3}), (85.32, {"semongko": 1, "mouth_open": 1})]); ab.tambah(lambda t: {"kepala": (9 * di(t, 84.2, 85.5, .2), 0, 18 * math.sin((t - 84) * 4) * di(t, 84.3, 85.6, .2))}); bakar(); cahaya((-1.6, -2.2, 2.), (0, -.3, 1.2), 26, DG); cahaya((1.8, -.6, 3.2), (.2, 1, 2.4), 60, DG); cahaya((-.1, -1.3, 1.0), (-.1, -.4, 1.5), 10, API, .3, .4, [(83.9, 0), (84.25, 1), (b, 1)])
    kamera([(a, (-.1, -2.1, 1.25), (-.1, -.4, 1.42), (.46, .60), 40), (b, (-.05, -2.75, 1.2), (-.1, -.4, 1.50), (.42, .58), 35)])
def S36(a, b):
    gelap(a, b, "trio"); buang("ASEP_Root", "JULEK_Root"); ab = takut(A("ABEL"), a, nyala=1, semongko=1, look_x=.6).main([(a, "Kaku")]).jalur([(a, (0, -.6, 0), 0)]).bicara((85.98, 87.24), (87.54, 88.12), (88.38, 88.7)).gemetar(a, b, 1.6).tambah(lambda t: {"kepala": (-4, 0, 22)}); bakar(); m = mata("ABEL", a); cahaya(m + V((-1.2, -1.2, .7)), m, 26, DG, .8); cahaya(m + V((.2, -.7, -.7)), m, 4, API, .3, .4); kamera([mc("ABEL", a, (.44, .65), 1.6, 26, .02, 52), mc("ABEL", b, (.44, .64), 1.2, 22, .0, 52)], .008)
def S37(a, b):
    gelap(a, b, "trio"); buang("ASEP_Root", "JULEK_Root"); ab = takut(A("ABEL"), a, mouth_open=1, nyala=1, semongko=1, brow_up=.8).main([(a, "Kaku")]).jalur([(a, (0, -.6, 0), 0)]).gemetar(a, 91.5, 2.4).gemetar(91.5, b, .8).tambah(lambda t: {"kepala": (-9 - 3 * math.sin(t * 3), 0, 5 * math.sin(t * 2.3))}); bakar(); m = mata("ABEL", a); cahaya(m + V((-1.1, -1.2, .6)), m, 24, DG, .7, 0, [(a, 1), (91.4, 1), (92., .55)]); cahaya(m + V((.2, -.7, -.7)), m, 4, API, .3, .4)
    kamera([mc("ABEL", a, (.5, .64), 1.45, -8, -.06, 54), mc("ABEL", 91.5, (.5, .62), .92, -4, -.09, 58, (0, 0, -.05)), mc("ABEL", b, (.5, .60), .62, 0, -.10, 60, (0, 0, -.10))], .004)
def bertiga(a, b, y=-.8, pose="shock"):
    for k, x, r in (("JULE", -1.04, 194), ("ASEP", -.46, 184)): A(k).main([(a, pose)]).jalur([(a, (x, y, 0), r)]).muka([(a, "kaget")]).gemetar(a, b, 1.2)
    return takut(A("ABEL"), a).main([(a, "Panik")]).jalur([(a, (.64, y + .1, 0), 170)]).gemetar(a, b, 1.2)
def S38(a, b):
    gelap(a, b, "trio", "jurig"); A("JURIG").main([(a, "Popolongoan"), (93.3, "Menerkam", .6)]).jalur([(a, (0, 1.75, 0), 0), (94.0, (0, 1.75, 0), 0), (b, (0, 1.25, 0), 0)]).tambah(lambda t: {"bahuL": (6 * math.sin(t * 5), 0, 0), "bahuR": (6 * math.sin(t * 5 + 1), 0, 0), "dada": (8 * di(t, 94.7, 96, .3), 0, 0)}); nilai("JURIG_Root", "mata", [(92.9, 0), (93.4, 1)]); nilai("JURIG_Root", "alis", [(92.9, 0), (93.4, 1)]); nilai("JURIG_Root", "mukbang", [(94.0, 0), (94.6, 1)]); nilai("JURIG_Root", "melongo", [(a, 1), (93.6, .3)]); kobar(93.0, 94.0, 0, 1); bertiga(a, b); bakar(); cahaya((-2.4, -1.2, 3.4), (0, 1.2, 2.2), 70, DG); cahaya((-1.8, -3.4, 2.4), (0, -.8, 1.2), 40, DG, 1)
    kamera([(a, (.15, -4.9, .85), (0, 1.4, 2.5), (.5, .66), 28), (b, (.05, -4.1, .8), (0, 1.1, 2.6), (.5, .68), 28)], .008, [(93.35, .03), (94.75, .035)])
def S39(a, b):
    gelap(a, b, "trio"); buang("ASEP_Root", "ABEL_Root"); A("JULE").main([(a, "idle"), (a + .05, "nantang", .22)]).jalur([(a, (0, -.3, 0), -4), (96.35, (0, -.6, 0), -4)]).muka([(a, "marah")]).bicara((96.04, 97.38)); bakar(); m = mata("JULE", b); cahaya(m + V((1.1, -1.3, .1)), m, 48, API, .8, .5); cahaya(m + V((-1.4, .9, 1.1)), m, 60, DG, .7); kamera([(a, (.55, -2.9, .85), m, (.44, .67), 38), (b, (.42, -2.35, .85), m, (.44, .67), 40)], .01, [(96.1, .02)])
def S40(a, b):
    gelap(a, b, alat(["HPTahunBaru", "BatangDuduk"])); T.taruh("BATANG_Root", (0, -.8, 0)); T.segar(); z = max((o.matrix_world @ V(c)).z for o in O["BATANG_Root"].children_recursive if o.type == "MESH" for c in o.bound_box); h = O["HPTB_Root"]; T.taruh("HPTB_Root", (0, -.86, z - .005), 0, 1.0); h.rotation_euler.x = R(-14); nilai("HPTB_Root", "tepat", [(98.62, 0), (98.64, 1)]); T.segar(); bb = [o.matrix_world @ V(c) for o in h.children_recursive if o.type == "MESH" for c in o.bound_box]; g = sum(bb, V()) / len(bb); H = max(v.z for v in bb) - min(v.z for v in bb); print("HP", g, H, z); bakar()
    n = V((0, -1, .24)).normalized(); cahaya(g + V((-.6, -.7, .6)), g, 5, DG, .5); cahaya(g + V((.7, .3, .4)), g, 9, HG, .4); L = 60; d = H * L / 36 / .50; kamera([(a, g + n * d * 1.35 + V((.10, 0, .03)), g, (.5, .62), L), (98.6, g + n * d * 1.05 + V((.05, 0, .02)), g, (.5, .62), L), (b, g + n * d * .95, g, (.5, .62), L)], .0008, [(98.64, .004)])
def langit(a, l=((1, 0., (-4.6, 7, 10.5)), (2, .35, (3.6, 8, 11.5)), (3, .7, (-1.0, 10, 15.5)), (4, 1.0, (6.2, 9, 8.2)))):
    for i, d, p in l: ledak(i, a + d, p)
def S41(a, b):
    gelap(a, b, "trio", "jurig", "fx"); langit(a - .05, ((1, 0, (-3.2, 5, 14.5)), (2, .22, (3.0, 5, 17.0)), (3, .5, (-1.6, 6, 21.0)), (4, .8, (4.4, 7, 12.0)))); A("JURIG").main([(a, "Menerkam"), (a + .25, "Tegak", .5)]).jalur([(a, (0, 1.5, 0), 0)]).tambah(lambda t: {"kepala": (-28 * hal((t - a - .3) / .5), 0, 0)}); kobar(a, b, 1, .7); bertiga(a, b, -.7); bakar(); cahaya((2, -3.5, 3), (0, .4, 1.5), 120, HG, 1.5); kamera([(a, (.9, -8.6, .55), (0, 1, 4.0), (.5, .50), 24), (b, (.8, -8.0, .9), (0, 1, 4.2), (.5, .50), 24)], .006, [(a, .05), (a + .5, .03)])
def sisi_jurig(a, b, ledakan=True):
    """Kamera melihat ke kampung (arah -y): tokoh menghadap jurig di +y."""
    if ledakan: langit(a - .6, ((1, 0, (-3.6, -15, 9.5)), (2, .9, (3.4, -16, 11)), (3, 1.7, (-.6, -18, 13.5)), (4, 2.4, (4.6, -15, 7.5))))
def S42(a, b):
    gelap(a, b, "trio", "fx"); buang("JULEK_Root", "ABEL_Root"); sisi_jurig(a, b); A("ASEP").main([(a, "idle"), (101.9, "gorowok", .5)]).jalur([(a, (0, -1.1, 0), 180)]).muka([(a, "marah")]).tambah(lambda t: {"dada": (-12 * hal((t - 102.6) / .8), 0, 0), "kepala": (-10 * hal((t - 102.6) / .8), 0, 0), "z": .03 * hal((t - 102.6) / .8)}); anim.S["aktor"]["ASEP"].diam = .3; bakar(); cahaya((1.3, .9, 1.0), (0, -1.1, 1.3), 50, API, .8, .4); cahaya((-1.6, -2.4, 2.6), (0, -1.1, 1.4), 70, DG, .8)
    kamera([(a, (.55, 1.75, .55), (0, -1.0, 1.4), (.52, .58), 30), (b, (.42, 1.25, .6), (0, -1.0, 1.45), (.52, .60), 30)], .006)
def S43(a, b):
    gelap(a, b, "trio", "fx"); buang("JULEK_Root", "ABEL_Root"); sisi_jurig(a, b); A("ASEP").main([(a, "gorowok"), (105.1, "scold", .3), (106.5, "gorowok", .3)]).jalur([(a, (0, -1.1, 0), 180), (106.0, (0, -1.1, 0), 180), (106.4, (0, -.85, 0), 180)]).muka([(a, "marah")]).bicara((103.96, 104.76), (105.12, 106.06), (106.06, 107.62)).tambah(lambda t: {"bahuR": (-10 * abs(math.sin(t * 6)), 0, 0)}); bakar(); m = mata("ASEP", b); cahaya(m + V((-1.2, 1.4, -.1)), m, 44, API, .8, .4); cahaya(m + V((1.4, -1.1, 1.)), m, 60, DG, .7); kamera([(a, (-.35, 1.25, 1.35), m + V((0, -.2, 0)), (.54, .66), 40), (b, (-.25, .85, 1.42), m, (.54, .66), 42)], .014, [(104.0, .03), (105.15, .02)])
def S44(a, b):
    gelap(a, b, "jurig"); A("JURIG").main([(a, "Menerkam"), (107.95, "Tegak", .5)]).jalur([(a, (0, 1.3, 0), 0), (108.2, (0, 1.3, 0), 0), (108.9, (0, 1.65, 0), 0)]).tambah(lambda t: {"kepala": (-8 * hal((t - 108) / .3), 12 * hal((t - 108.5) / .4), 0)}).gemetar(108.3, b, .8); nilai("JURIG_Root", "alis", [(107.9, 1), (108.2, -1)]); nilai("JURIG_Root", "mukbang", [(107.9, 1), (108.2, 0)]); nilai("JURIG_Root", "mata", [(107.9, 1), (108.5, 0)]); nilai("JURIG_Root", "melongo", [(108.2, 0), (108.5, .7)]); kobar(108.0, 109.1, 1, .12); bakar(); m = mata("JURIG", b); cahaya(m + V((-1.6, -1.6, .6)), m, 75, DG, .8); cahaya(m + V((1.4, -1.3, -.8)), m, 24, HG, .6); kamera([(a, (.25, -1.75, 2.1), m, (.5, .66), 36), (b, (.15, -1.45, 2.2), m, (.5, .65), 36)], .006)
def S45(a, b):
    gelap(a, b, "trio"); buang("ABEL_Root"); j = A("JULE").main([(a, "idle")]).jalur([(a, (.42, -.75, 0), 180), (a + .3, (.42, -.75, 0), 150)]).muka([(a, "jule_pout"), (109.56, "marah"), (111.27, "jule_pout")]).bicara((109.58, 110.44), (110.44, 111.26)); j.tambah(lambda t: {"kepala": (4, 0, -12)}); A("ASEP").main([(a, "gorowok"), (110.6, "idle", .7)]).jalur([(a, (-.42, -1.0, 0), 180)]).muka([(a, "marah"), (110.55, "kosong")]).tambah(lambda t: {"kepala": (16 * hal((t - 110.7) / .4), 0, 0)}); anim.S["aktor"]["ASEP"].diam = .5; bakar(); cahaya((1.4, .9, 1.9), (0, -.9, 1.4), 38, HG, .9); cahaya((-1.7, -2.2, 2.6), (0, -.9, 1.4), 60, DG, .8); kamera([(a, (.1, 1.6, 1.5), (0, -.85, 1.45), (.5, .64), 40), (b, (.1, 1.5, 1.5), (0, -.85, 1.45), (.5, .64), 40)], .0015)
def S46(a, b):
    gelap(a, b, "jurig"); A("JURIG").main([(a, "Tegak"), (113.2, "Pergi", .8)]).jalur([(a, (0, 1.6, 0), 0), (113.3, (0, 1.6, 0), 0), (b, (.0, 1.6, 0), 38)]).tambah(lambda t: {"kepala": (-7 * hal((t - 112.4) / .5), 14 * math.sin((t - 111.5) * 2.4) * di(t, 111.5, 113.2, .3), 0)}); nilai("JURIG_Root", "alis", [(a, -.6), (113.0, -.6), (113.4, .8)]); kobar(a, b, .12, .3); bakar(); m = mata("JURIG", a); cahaya(m + V((-1.8, -1.6, .7)), m, 85, DG, .8); cahaya(m + V((1.5, -1.5, -1.)), m, 30, HG, .6); kamera([(a, (.35, -2.6, 1.35), m + V((0, 0, -.1)), (.52, .70), 34), (b, (.30, -2.45, 1.4), m + V((0, 0, -.1)), (.52, .70), 34)], .003)
def S47(a, b):
    gelap(a, b, "trio", "jurig"); A("JURIG").main([(a, "Pergi")]).jalur([(a, (0, 1.4, 0), 150), (b, (.75, 2.5, 0), 168, 1)]).tambah(lambda t: {"dada": (0, 5 * math.sin(t * 6), 0), "z": .06 * abs(math.sin(t * 6)), "bahuL": (12 * math.sin(t * 6), 0, 0)}); kobar(a, b, .3, .2)
    for k, x, r in (("JULE", -.8, 184), ("ASEP", -.05, 178)): A(k).main([(a, "idle")]).jalur([(a, (x, -.9, 0), r)])
    A("ABEL").main([(a, "Kaku")]).jalur([(a, (.7, -.85, 0), 172)]); bakar(); cahaya((-2.4, -.8, 3.4), (.2, 1.8, 2.), 110, DG); cahaya((-1.8, -3.4, 2.4), (0, -.9, 1.2), 55, HG, 1); kamera([(a, (.1, -4.7, 1.55), (.2, 1.6, 2.2), (.54, .64), 30), (b, (.1, -4.7, 1.55), (.4, 2.0, 2.2), (.54, .64), 30)], .003)
def S48(a, b):
    gelap(a, b, "jurig"); A("JURIG").main([(a, "Pergi")]).jalur([(a, (.3, 1.7, 0), 118), (a + .25, (.3, 1.7, 0), 70)]).tambah(lambda t: {"kepala": (-3 - 6 * amp(t), 0, -34 * hal((t - a) / .25))}); nilai("JURIG_Root", "alis", [(a, 1)]); nilai("JURIG_Root", "mata", [(a, .5)]); nilai("JURIG_Root", "melongo", [(wkt(f), di(wkt(f), 116.2, 117.45, .05) * (.1 + .8 * amp(wkt(f)))) for f in bingkai()]); kobar(a, b, .35, .5); bakar(); m = mata("JURIG", b); cahaya(m + V((-1.5, -1.6, .6)), m, 75, DG, .8); cahaya(m + V((1.4, -1.4, -.9)), m, 32, HG, .6); kamera([(a, m + V((-.35, -2.5, -.75)), m, (.46, .66), 38), (b, m + V((-.32, -2.35, -.7)), m, (.46, .66), 38)], .003)
def S49(a, b):
    mulai(a, b, "trio", "nisan", "fx", alat(["BatangDuduk", "ApiUnggun"])); nilai("BRG_Root", "api", [(118.0, .06), (119.4, 1)]); nilai("BRG_Root", "lampu", [(118.0, .1), (119.4, 1)]); nilai("UNGGUN_Root", "api", [(118.0, .2), (119.4, 1)]); langit(118.6, ((1, 0, (-5.0, 9, 11)), (2, 1.1, (4.4, 10, 12)), (3, 2.2, (-.8, 11, 15.5)), (4, .5, (6.4, 9, 8.6)))); duduk(a); bakar(); pasang_nisan(); cahaya((-2.5, -4.5, 3), (0, 0, 1), 90, HG, 1.5, 0, [(118., .3), (119.4, 1)]); cahaya((3, -2, 4.5), (0, .5, 1), 110, DG, 1.5)
    kamera([(a, (.8, -8.8, 5.4), (0, 1.5, 4.2), (.5, .56), 24), (b, (.3, -6.9, 1.9), (0, 1.0, 2.6), (.5, .56), 25)], .004)
KUNYAH = {"JULE": 0., "ASEP": 1.1, "ABEL": 2.2}
def duduk(a):
    T.taruh("BATANG_Root", (0, 0, 0)); T.taruh("UNGGUN_Root", (0, -1.45, .02), 0, .62); kun = lambda s: lambda t: {"kepala": (2.6 * math.sin(t * 9 + s) + 6 * max(0, math.sin(t * 1.9 + s)) ** 6, 0, 0)}
    A("JULE").main([(a, "gigit")]).jalur([(a, (-.74, -.08, 0), 10)]).muka([(a, "ketawa")]).tambah(kun(0)); A("ASEP").main([(a, "gigit")]).jalur([(a, (0, -.08, 0), 0)]).muka([(a, "kaget")]).tambah(kun(1.1)); ab = A("ABEL").main([(a, "GigitNisan")]).jalur([(a, (.72, -.08, 0), -10)]).kunci([(a, {"takut": 0, "smile": .4, "brow_up": .3, "mouth_open": .9})]).tambah(kun(2.2))
    for k in ("JULE", "ASEP"): anim.S["aktor"][k].diam = 1.
def pasang_nisan():
    bpy.context.scene.frame_set(1); T.segar()
    for P in ("JULE", "ASEP", "ABEL"): T.gigit_nisan(P)
def S50(a, b):
    mulai(a, b, "trio", "nisan", alat(["BatangDuduk", "ApiUnggun"])); duduk(a); bakar(); pasang_nisan(); cahaya((-1.2, -2.8, 2.2), (0, 0, .9), 55, HG, 1.2, .1); cahaya((2.2, 1.2, 3), (0, 0, 1), 60, DG); kamera([(a, (.35, -4.3, 1.45), (0, -.1, 1.08), (.5, .60), 34), (b, (.05, -3.45, 1.3), (0, -.1, 1.12), (.5, .60), 36)])
def S51(a, b):
    mulai(a, b, "trio", "nisan", alat(["BatangDuduk", "ApiUnggun"])); duduk(a); anim.S["aktor"]["ASEP"].muka([(a, "ketawa"), (125.92, "kaget"), (126.3, "ketawa")]).tambah(lambda t: {"kepala": (-7 * di(t, 125.6, 125.95, .15) + 9 * di(t, 125.93, 126.3, .07), 0, 0)}); bakar(); pasang_nisan(); T.set("NISAN_ASEP_Root", "gigit", 2, 1); T.set("NISAN_ASEP_Root", "gigit", 2, fr(125.96)); T.set("NISAN_ASEP_Root", "gigit", 3, fr(125.96) + 1); cahaya((-1.2, -2.8, 2.2), (0, 0, .9), 50, HG, 1.2, .1); cahaya((2.2, 1.2, 3), (0, 0, 1), 60, DG); g = V((0, -.2, 1.12)); kamera([(a, (.12, -2.35, 1.22), g, (.5, .60), 40), (b, (.0, -1.85, 1.2), g, (.5, .60), 42)], .003, [(125.97, .012)])


def bangun(k, simpan=True):
    globals()[k](T0[k], T1[k]); hemat(); s = bpy.context.scene; s.frame_set(1); assert s.camera and s.frame_end == round(T1[k] * 60) - round(T0[k] * 60), k
    if simpan: bpy.ops.file.make_paths_absolute(); bpy.ops.wm.save_as_mainfile(filepath=str(P0 / f"scenes/shot_{k}.blend"), compress=True)
def qa(k):
    s = bpy.context.scene; r = s.render; n = s.frame_end; r.resolution_percentage = 34; s.eevee.taa_render_samples = 8; s.frame_step = (n - 1) // 4; s.frame_end = 1 + 4 * s.frame_step; r.use_persistent_data = True; r.filepath = str(P0 / f"qa/shot/{k}_a")
    bpy.ops.render.render(animation=True)      # mode animasi: beban muat scene hanya sekali
    for i in range(5): (P0 / f"qa/shot/{k}_a{1 + i * s.frame_step:04d}.png").replace(P0 / f"qa/shot/{k}_{i}.png")


if __name__ == "__main__":
    import time, traceback
    mode, *L = sys.argv[sys.argv.index("--") + 1:]
    for k in L:
        try: t = time.time(); bangun(k); u = time.time(); mode == "qa" and qa(k); print("SHOT", k, "ok", anim.S["n"], round(u - t, 1), round(time.time() - u, 1), flush=True)
        except Exception: traceback.print_exc(); print("SHOT", k, "GAGAL", flush=True)
