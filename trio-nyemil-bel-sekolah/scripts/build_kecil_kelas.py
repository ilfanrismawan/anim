"""Properti kecil kelas -> assets/props/PROP_KecilKelas.blend. Semua root di (0,0,0) pada collection masing-masing; depan -Y.
JamDinding, Penghapus, Tas_{MERAH,BIRU,KUNING}, Komik, KartuNilai, TulisanPapan, Gorengan."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib_rakit import *  # noqa
start()
random.seed(7)
HITAM, PUTIH, MERAH = clayb("KC_Hitam", (30, 28, 34), .6), clayb("KC_Putih", (248, 246, 238), .8, .12), clayb("KC_Merah", (208, 40, 42), .6)
EMAS, KRAFT = clayb("KC_Emas", (244, 190, 58), .3, .08, metal=.8), clayb("KC_Kraft", (206, 164, 108), .85, .5, 35)

# jam dua muka: S02 diambil dari balik jam, angkanya tetap terbaca
C = newcol("PROP_JamDinding")
r = empty("JAM_Root", (0, 0, 0), C)
prop(r, "menit", 425, "menit sejak 00.00; 425 = 07.05", 0, 1440)
prop(r, "detik", 0, "jarum detik 0..60", 0, 60)
cyl("Jam_Badan", (0, 0, 0), .225, .070, MERAH, C, (R(90), 0, 0), r, 72)
for s in (-1, 1):
    m = empty(f"Jam_Muka{s}", (0, 0, 0), C, r)
    if s > 0:
        m.rotation_euler.z = math.pi
    tor(f"Jam_Bingkai{s}", (0, -.036, 0), .218, .020, MERAH, C, (R(90), 0, 0), m)
    cyl(f"Jam_Piring{s}", (0, -.036, 0), .205, .006, PUTIH, C, (R(90), 0, 0), m, 72)
    for i in range(60):
        a = math.tau * i / 60
        if i % 5:
            sph(f"Jam_Titik{s}{i}", (.192 * math.sin(a), -.040, .192 * math.cos(a)), (.003, .002, .003), HITAM, C, m, 8)
        else:
            teks(f"Jam_Angka{s}{i}", str(i // 5 or 12), (.160 * math.sin(a), -.041, .160 * math.cos(a)), .050, HITAM, C, m)
    for nm, pj, lb, y, e, mt in (("Jam", .100, .016, -.044, "menit/720", HITAM), ("Menit", .152, .011, -.048, "menit/60", HITAM), ("Detik", .165, .004, -.052, "detik/60", MERAH)):
        p = empty(f"Jam_Poros{nm}{s}", (0, y, 0), C, m)
        box(f"Jam_Jarum{nm}{s}", (0, y, pj / 2 - .012), (lb, .003, pj), mt, C, p, .0012)
        drv(p, "rotation_euler", r, f"6.283185*({e})", 1)
    sph(f"Jam_Pusat{s}", (0, -.053, 0), (.012, .006, .012), EMAS, C, m, 16)
cyl("Jam_Gantungan", (0, 0, .275), .010, .10, HITAM, C, (0, 0, 0), r)
box("Jam_Pelat", (0, 0, .325), (.12, .05, .012), HITAM, C, r, .004)

C = newcol("PROP_Penghapus")
r = empty("PENGHAPUS_Root", (0, 0, 0), C)
prop(r, "geser", 0, "menjauh ke -X, 1 = 0,25 m, tersendat-sendat")
prop(r, "ngambek", 0, "badan memutar membelakangi dan bergetar")
p = empty("Hapus_Badan", (0, 0, 0), C, r)
drv(p, "location", r, "-0.25*(geser+0.02*sin(geser*44))", 0)
drv(p, "rotation_euler", r, "0.9*ngambek+0.03*ngambek*sin(frame*1.7)", 2)
box("Hapus_Busa", (0, 0, .013), (.135, .055, .026), HITAM, C, p, .006)
box("Hapus_Pegangan", (0, 0, .038), (.140, .058, .026), clayb("KC_Biru", (44, 106, 190), .55), C, p, .010)
box("Hapus_Pelat", (0, -.0295, .038), (.075, .002, .015), PUTIH, C, p, .001)
teks("Hapus_Teks", "PENGHAPUS", (0, -.0310, .038), .0105, HITAM, C, p)

for n, (P, w1, w2) in enumerate((("MERAH", (206, 48, 50), (250, 196, 60)), ("BIRU", (44, 92, 176), (240, 120, 60)), ("KUNING", (240, 184, 52), (40, 130, 126)))):
    C = newcol(f"PROP_Tas_{P}")
    X = f"Tas{P}_"
    r = empty(f"TAS_{P}_Root", (0, 0, 0), C)                    # root di dasar; punggung pemakai di +Y
    prop(r, "ayun", 0, "tali dan gantungan berkibar saat tas terbang")
    A, B = clayb(X + "MA", w1, .75, .5, 40), clayb(X + "MB", w2, .75, .5, 40)
    bantal(X + "Badan", (0, 0, .185), (.30, .165, .37), A, C, r)
    bantal(X + "Saku", (0, -.080, .118), (.230, .075, .175), B, C, r)
    bantal(X + "Tutup", (0, -.008, .322), (.310, .172, .110), B, C, r)
    for z, lb in ((.186, .19), (.268, .25)):
        T.curve(X + "Sleting", [(-lb / 2, -.112 if z < .2 else -.079, z), (0, -.119 if z < .2 else -.085, z), (lb / 2, -.112 if z < .2 else -.079, z)], .0035, EMAS, C, r)
    tor(X + "Gagang", (0, .040, .368), .034, .009, A, C, (R(90), 0, 0), r)
    for s in (-1, 1):
        q = empty(X + f"PorosTali{s}", (s * .075, .070, .325), C, r)
        drv(q, "rotation_euler", r, f"ayun*(0.7+0.35*sin(frame*0.45+{s}))", 0)
        o = T.curve(X + f"Tali{s}", [(0, 0, 0), (s * .012, .065, -.02), (s * .016, .085, -.13), (s * .010, .030, -.25), (0, 0, -.27)], .013, A, C, None)
        o.parent = q
    q = empty(X + "PorosGantungan", (.085, -.110, .186), C, r)
    drv(q, "rotation_euler", r, "ayun*0.9*sin(frame*0.6)", 1)
    sph(X + "Gantungan", (.085, -.116, .150), (.017, .012, .022), PUTIH, C, q, 20)
    cyl(X + "TaliGantungan", (.085, -.113, .176), .0025, .024, HITAM, C, (0, 0, 0), q, 8)

C = newcol("PROP_Komik")
r = empty("KOMIK_Root", (0, 0, 0), C)                           # terbuka, sampul menghadap -Y, pembaca di +Y
prop(r, "buka", 1, "0 tertutup, 1 terbuka 140 derajat")
for s, m_ in ((-1, clayb("KC_KomikA", (250, 204, 60), .6, .1)), (1, clayb("KC_KomikB", (226, 74, 60), .6, .1))):
    q = empty(f"Komik_Engsel{s}", (0, 0, 0), C, r)
    drv(q, "rotation_euler", r, f"{s}*(1.5708-1.22*buka)", 2)
    box(f"Komik_Sampul{s}", (s * .075, 0, .11), (.150, .003, .220), m_, C, q, .001)
    box(f"Komik_Isi{s}", (s * .073, .006, .11), (.142, .008, .210), PUTIH, C, q, .002)
    if s > 0:
        teks("Komik_Judul", "KOMIK\nAYAM", (.075, -.0025, .180), .030, PUTIH, C, q)
        o = ayam_piala("Komik_Ayam", (.075, -.004, .035), .42, PUTIH, C)
        o.scale.x = .05
        o.rotation_euler.z = R(-90)
        pas(o, q)
    else:
        teks("Komik_Belakang", "HA HA HA", (-.075, -.0025, .11), .026, MERAH, C, q)

C = newcol("PROP_KartuNilai")
r = empty("NILAI_Root", (0, 0, 0), C)                           # root di gagang
cyl("Nilai_Gagang", (0, 0, .02), .010, .20, clayb("KC_Kayu", (176, 118, 66), .7), C, (0, 0, 0), r)
box("Nilai_Papan", (0, -.008, .205), (.25, .010, .19), PUTIH, C, r, .008)
box("Nilai_Tepi", (0, -.005, .205), (.27, .008, .21), MERAH, C, r, .012)
teks("Nilai_Angka", "8,5", (0, -.0140, .205), .125, HITAM, C, r)

C = newcol("PROP_TulisanPapan")
r = empty("TULISAN_Root", (0, 0, 0), C)                         # tempel 1 cm di depan whiteboard; root di tengah tulisan
TINTA = clay("KC_Spidol", (28, 52, 150), .6)
teks("Tulisan_1", "PELAJARAN\nHARI INI", (0, 0, .10), .155, TINTA, C, r)
T.curve("Tulisan_Garis", [(-.46, 0, -.115), (-.15, 0, -.100), (.15, 0, -.122), (.46, 0, -.105)], .006, clay("KC_SpidolM", (206, 40, 44), .6), C, r)

C = newcol("PROP_Gorengan")
r = empty("GORENGAN_Root", (0, 0, 0), C)
prop(r, "sebar", 0, "gorengan terlempar dari kantong")
CK, KC, TP = clayb("KC_Goreng", (208, 128, 42), .75, 1., 34), clayb("KC_Goreng2", (232, 164, 70), .75, .9, 30), clayb("KC_Tahu", (246, 226, 176), .7, .3)
HJ, OR = clayb("KC_Bawang", (84, 150, 62), .6), clayb("KC_Wortel", (236, 120, 40), .6)
kt = []
for i in range(4):                                              # kantong kertas kerucut persegi, mulut terbuka
    a = R(45 + 90 * i)
    b = R(45 + 90 * (i + 1))
    kt += [(.075 * math.cos(a), .075 * math.sin(a), 0), (.075 * math.cos(b), .075 * math.sin(b), 0), (.112 * math.cos(b), .112 * math.sin(b), .13), (.112 * math.cos(a), .112 * math.sin(a), .13)]
o = mesh("Gorengan_Kantong", kt + [(.075 * math.cos(R(45 + 90 * i)), .075 * math.sin(R(45 + 90 * i)), .001) for i in range(4)], [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(4)] + [(16, 17, 18, 19)], KRAFT, C, smooth=False)
o.modifiers.new("Tebal", "SOLIDIFY").thickness = .003
pas(o, r)
for i in range(8):
    a, q = i * 2.4, .018 + .030 * (i % 2)
    px, py, pz = q * math.cos(a), q * math.sin(a), .085 + .012 * i
    e = empty(f"Gorengan_{i}", (px, py, pz), C, r)
    e.rotation_euler = (random.uniform(-.7, .7), random.uniform(-.7, .7), a)
    if i % 4 == 0:                                              # bakwan
        for k in range(5):
            sph(f"Bakwan{i}{k}", (px + .020 * math.cos(k * 1.26), py + .020 * math.sin(k * 1.26), pz), (.021, .021, .012), CK, C, e, 14)
        sph(f"BakwanT{i}", (px, py, pz + .003), (.025, .025, .013), KC, C, e, 16)
        for k in range(5):
            sph(f"BakwanS{i}{k}", (px + .019 * math.cos(k * 1.7), py + .019 * math.sin(k * 1.7), pz + .012), (.007, .0025, .0025), (HJ, OR)[k % 2], C, e, 8, (0, 0, k))
    elif i % 4 == 1:                                            # tahu isi
        box(f"Tahu{i}", (px, py, pz), (.044, .044, .036), KC, C, e, .009)
        sph(f"TahuIsi{i}", (px, py, pz + .017), (.014, .014, .006), TP, C, e, 12)
        sph(f"TahuW{i}", (px, py, pz + .021), (.006, .003, .003), OR, C, e, 8)
    elif i % 4 == 2:                                            # tempe tepung
        box(f"Tempe{i}", (px, py, pz), (.070, .040, .011), CK, C, e, .005)
        for k in range(3):
            sph(f"TempeB{i}{k}", (px - .020 + .02 * k, py, pz + .006), (.006, .003, .002), HJ, C, e, 8)
    else:                                                       # pisang goreng
        sph(f"Pisang{i}", (px, py, pz), (.043, .018, .015), KC, C, e, 18)
        sph(f"PisangU{i}", (px + .040, py, pz + .004), (.010, .008, .008), CK, C, e, 12)
    dx, dy, h = .34 * math.cos(a), .34 * math.sin(a), .22 + .05 * (i % 3)
    drv(e, "location", r, f"{px:.4f}+{dx:.4f}*sebar", 0)
    drv(e, "location", r, f"{py:.4f}+{dy:.4f}*sebar", 1)
    drv(e, "location", r, f"max(0.014,{pz:.4f}+{4 * h:.3f}*sebar*(1-sebar)-{pz - .014:.4f}*sebar)", 2)
    drv(e, "rotation_euler", r, f"{e.rotation_euler.x:.3f}*(1-sebar)+6.2832*sebar", 0)
    drv(e, "rotation_euler", r, f"{e.rotation_euler.y:.3f}*(1-sebar)", 1)
save("props/PROP_KecilKelas.blend")
