"""Properti tahun baru -> assets/props/PROP_TahunBaru.blend. Tiap prop: collection PROP_* + <NAMA>_Root sendiri, berjajar di X."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib_tb import *  # noqa
start(); random.seed(7)
KY = stone("TB_Kayu", (196, 150, 96), (160, 116, 70), .7, .25, 14)
BAMBU = stone("TB_Bambu", (186, 162, 96), (138, 114, 62), .65, .25, 9)
MERAH, KUNING, BIRU, PUTIH = clay("TB_Merah", (214, 44, 44), .5), clay("TB_Kuning", (250, 200, 62), .5), clay("TB_Biru", (52, 110, 206), .5), clay("TB_Putih", (244, 240, 230), .55)
HITAM, LOGAM, EMAS = clay("TB_Hitam", (26, 24, 26), .7), clay("TB_Logam", (190, 194, 202), .28, metal=1), clay("TB_Emas", (240, 190, 70), .3, metal=.85)
HIJAU = clay("TB_Hijau", (58, 138, 62), .55)


def aset(col, root, x, **pr):
    C = newcol(col); r = empty(root, (x, 0, 0), C)
    for k, (v, d) in pr.items(): prop(r, k, v, d)
    return C, r


# 1. korek kayu (skala asli x2.2 supaya terbaca di HP)
C, r = aset("PROP_KorekKayu", "KOREK_Root", 0, nyala=(1, "api di batang"), terbakar=(.25, "bagian batang yang hangus"))
box("Korek_Kotak", (-.05, 0, .045), (.13, .09, .05), PUTIH, C, r, .004)
plane("Korek_Label", (-.05, 0, .0712), .124, .080, img_mat("TB_LabelKorek", "label_korek.png"), C, r, (0, 0, 0))
for s in (-1, 1): box(f"Korek_Gesek{s}", (-.05, s * .0458, .045), (.124, .003, .036), stone("TB_Gesek", (82, 50, 42), (50, 30, 28), .95, .8, 60), C, r, 0)
box("Korek_Laci", (.012, 0, .044), (.05, .078, .036), KY, C, r, .003)
for i in range(5):
    cyl(f"Korek_Isi{i}", (.030, -.028 + i * .014, .060), .0035, .05, KY, C, (0, R(90), 0), r, 8)
    sph(f"Korek_IsiK{i}", (.052, -.028 + i * .014, .060), (.0065, .006, .006), MERAH, C, r, 12)
g = empty("KOREK_Batang", (.13, 0, .02), C, r)          # tempel ini ke tangan
cyl("Korek_Batang", (.13, 0, .065), .0042, .10, KY, C, par=g, seg=10)
o = cyl("Korek_Hangus", (.13, 0, .115), .0046, .10, HITAM, C, par=g, seg=10)
bpy.context.view_layer.update()
for v in o.data.vertices: v.co.z -= .05                # origin di ujung atas
drv(o, "scale", r, "max(.001,terbakar)", 2)
sph("Korek_Kepala", (.13, 0, .117), (.0085, .0085, .010), MERAH, C, g, 16)
api("Korek", (.13 - 0 * 1, 0, .112), .075, r, C, "nyala", .020, 2.2, None, 1)
for o in list(C.objects):
    if o.name.startswith("Korek_Api") or o.name.startswith("Korek_Cahaya"):
        o.location = V(o.location) ; o.parent = g; o.location = (0, o.location.y, .092 if "Cahaya" not in o.name else .15)
        o.matrix_parent_inverse.identity()

# 2. korek gas
C, r = aset("PROP_KorekGas", "KOREKGAS_Root", .5, nyala=(1, "api korek"))
box("Gas_Badan", (.5, 0, .055), (.040, .022, .10), trans("TB_GasPlastik", (40, 170, 220), .82, .15), C, r, .008)
box("Gas_Isi", (.5, 0, .040), (.030, .014, .062), clay("TB_GasCair", (120, 220, 250), .1), C, r, .006)
box("Gas_Kepala", (.5, 0, .115), (.040, .022, .022), LOGAM, C, r, .003)
cyl("Gas_Roda", (.491, 0, .130), .010, .012, stone("TB_Roda", (120, 122, 128), (60, 62, 68), .5, .9, 90), C, (R(90), 0, 0), r, 18)
box("Gas_Tuas", (.512, 0, .131), (.016, .016, .010), MERAH, C, r, .003)
api("Gas", (-.010, 0, .140), .070, r, C, "nyala", .017, 2.2, None, 4)

# 3. kembang api tetes (sparkler)
C, r = aset("PROP_KembangApiTetes", "TETES_Root", 1.0, nyala=(1, "percikan"), habis=(.2, "bagian yang sudah terbakar 0..1"))
cyl("Tetes_Kawat", (1.0, 0, .17), .0028, .34, LOGAM, C, par=r, seg=8)
cyl("Tetes_Hangus", (1.0, 0, .24), .0052, .20, HITAM, C, par=r, seg=10)
o = cyl("Tetes_Serbuk", (1.0, 0, .14), .0072, .20, stone("TB_Serbuk", (170, 172, 180), (120, 122, 130), .9, .6, 80), C, par=r, seg=12)
bpy.context.view_layer.update()
for v in o.data.vertices: v.co.z += .10
drv(o, "scale", r, "max(.001,1-habis)", 2)
e = empty("TETES_Titik", (1.0, 0, .34), C, r); drv(e, "location", r, ".34-.20*habis", 2)
e.matrix_parent_inverse.identity(); e.location = (0, 0, .34)
KR = nyala_mat("TB_Percik", (255, 214, 110), 3.0)
for b in range(3):
    vs, fs = [], []
    for i in range(46):
        d = V((random.gauss(0, 1), random.gauss(0, 1), random.gauss(0, 1))).normalized()
        a = d.orthogonal().normalized(); c = d.cross(a); l0, l1, w = random.uniform(.012, .04), random.uniform(.06, .17), .0016
        k = len(vs)
        for q in range(3): vs.append(d * l0 + (a * math.cos(q * 2.094) + c * math.sin(q * 2.094)) * w)
        vs.append(d * l1 + V((0, 0, -.25 * l1 * l1 / .17)))
        fs += [(k, k + 1, k + 3), (k + 1, k + 2, k + 3), (k + 2, k, k + 3)]
        if i % 3 == 0:                                  # bintang kecil di ujung
            p = vs[-1]; k = len(vs); u = .007
            vs += [p + V(x) * u for x in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
            fs += [(k, k + 2, k + 4), (k + 2, k + 1, k + 4), (k + 1, k + 3, k + 4), (k + 3, k, k + 4), (k + 2, k, k + 5), (k + 1, k + 2, k + 5), (k + 3, k + 1, k + 5), (k, k + 3, k + 5)]
    o = mesh(f"Tetes_Percik{b}", vs, fs, KR, C, e, smooth=False, local=True); o.visible_shadow = False
    for ax in range(3): drv(o, "scale", r, f"max(.0001,nyala*(.72+.38*sin(frame*{.9 + b * .23:.2f}+{b * 2.1:.1f})))", ax)
    drv(o, "rotation_euler", r, f"frame*{.7 + b * .31:.2f}", b)
o = sph("Tetes_Inti", (0, 0, 0), (.013, .013, .013), nyala_mat("TB_IntiPercik", (255, 244, 205), 4), C, None, 16); o.parent = e
for ax in range(3): drv(o, "scale", r, ".013*nyala+.0001", ax)
l = bpy.data.lights.new("Tetes_Cahaya", "POINT"); l.color, l.shadow_soft_size = (1, .78, .42), .03
o = bpy.data.objects.new("Tetes_Cahaya", l); C.objects.link(o); o.parent, o.location = e, (0, -.05, .02); drv(l, "energy", r, "4*nyala*(1+.3*sin(frame*1.3))")

# 4. kotak kembang api 16 tembakan + roket
C, r = aset("PROP_KotakKembangApi", "KOTAK_Root", 1.7, sumbu=(0, "sumbu terbakar 0..1"), nyala=(1, "api di ujung sumbu"))
box("Kotak_Badan", (1.7, 0, .12), (.32, .32, .24), clay("TB_KotakBiru", (40, 34, 104), .5), C, r, .008)
LB = img_mat("TB_LabelKembang", "label_kembangapi.png")
plane("Kotak_LabelDepan", (1.7, -.162, .12), .29, .21, LB, C, r); plane("Kotak_LabelKanan", (1.862, 0, .12), .29, .21, LB, C, r, (R(90), 0, R(90)))
for i in range(4):
    for j in range(4):
        x, y = 1.7 + (i - 1.5) * .073, (j - 1.5) * .073
        cyl(f"Kotak_Tabung{i}{j}", (x, y, .245), .032, .04, (MERAH, KUNING)[(i + j) % 2], C, par=r, seg=20); cyl(f"Kotak_Lubang{i}{j}", (x, y, .2655), .025, .002, HITAM, C, par=r, seg=20)
SP = [(1.855, -.06, .24), (1.90, -.09, .20), (1.94, -.12, .08), (1.99, -.16, .008), (2.06, -.20, .008)]
su = curve("Kotak_Sumbu", SP, .005, clay("TB_Sumbu", (120, 190, 110), .8), C, r); drv(su.data, "bevel_factor_end", r, "1-sumbu")
api("Sumbu", (.36, -.20, .006), .06, r, C, "nyala*(1-sumbu)", .018, 1.2, None, 2)
C, r = aset("PROP_Roket", "ROKET_Root", 2.5, nyala=(0, "semburan"))
cyl("Roket_Tongkat", (2.5, .02, .26), .006, .52, KY, C, par=r, seg=8); cyl("Roket_Badan", (2.5, 0, .50), .034, .20, MERAH, C, par=r, seg=28)
for z in (.44, .50, .56): cyl(f"Roket_Pita{z}", (2.5, 0, z), .0355, .018, KUNING, C, par=r, seg=28)
bpy.ops.mesh.primitive_cone_add(vertices=28, radius1=.044, radius2=.002, depth=.09, location=(2.5, 0, .645)); o = bpy.context.object; o.name = "Roket_Hidung"; o.data.materials.append(BIRU); bpy.ops.object.shade_smooth_by_angle(angle=.7); relink(o, C, r)
o = api("Roket", (0, 0, .40), .22, r, C, "nyala", .035, 6, None, 3)
for q in o[:3]: q.rotation_euler.x = math.pi

# 5. terompet & topi kerucut
C, r = aset("PROP_Terompet", "TEROMPET_Root", 3.1)
vs, fs, n, sg = [], [], 26, 32
for i in range(n + 1):
    t = i / n; rr = .010 + .018 * t + .085 * max(0, (t - .62) / .38) ** 2.0
    for j in range(sg): a = j * math.tau / sg; vs.append((3.1 + math.cos(a) * rr, math.sin(a) * rr, .02 + .42 * t))
for i in range(n):
    for j in range(sg): a, b = i * sg + j, i * sg + (j + 1) % sg; fs.append((a, b, b + sg, a + sg))
o = mesh("Terompet_Badan", vs, fs, EMAS, C, r); [o.data.materials.append(m) for m in (MERAH, BIRU)]
for p in o.data.polygons: q = p.index // sg; p.material_index = ((q // 3) + ((p.index % sg) // 8)) % 3
o.modifiers.new("Tebal", "SOLIDIFY").thickness = .004
cyl("Terompet_Mulut", (3.1, 0, .012), .015, .03, PUTIH, C, par=r)
vs, fs = [], []
for i in range(40):                                     # rumbai
    a = i * math.tau / 40; k = len(vs); c, s = math.cos(a), math.sin(a)
    for t, rr, z in ((0, .112, .44), (1, .150, .43), (2, .168, .385)):
        for w in (-.006, .006): vs.append((3.1 + c * rr - s * w, s * rr + c * w, z))
    fs += [(k, k + 1, k + 3, k + 2), (k + 2, k + 3, k + 5, k + 4)]
mesh("Terompet_Rumbai", vs, fs, KUNING, C, r, smooth=False)
C, r = aset("PROP_TopiKerucut", "TOPI_Root", 3.6)
bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=.125, radius2=.004, depth=.30, location=(3.6, 0, .15), end_fill_type="NOTHING"); o = bpy.context.object; o.name = "Topi_Kerucut"; o.data.materials.append(BIRU); bpy.ops.object.shade_smooth(); relink(o, C, r)
for i in range(26):
    t = .08 + .80 * i / 26; a = i * 2.4; rr = .125 * (1 - t) + .003
    sph(f"Topi_Bintik{i}", (3.6 + math.cos(a) * rr, math.sin(a) * rr, .30 * t), (.013,) * 3, (KUNING, MERAH, PUTIH)[i % 3], C, r, 14)
for i in range(16): a = i * math.tau / 16; sph(f"Topi_Tepi{i}", (3.6 + math.cos(a) * .126, math.sin(a) * .126, .008), (.026, .026, .018), PUTIH, C, r, 14)
for i in range(9):
    v_ = V((random.gauss(0, 1), random.gauss(0, 1), random.gauss(0, 1))).normalized(); sph(f"Topi_Pompom{i}", V((3.6, 0, .31)) + v_ * .018, (.022,) * 3, KUNING, C, r, 14)

# 6. api unggun
C, r = aset("PROP_ApiUnggun", "UNGGUN_Root", 4.5, api=(1, "besar api 0..1"))
KG = stone("TB_KayuGosong", (112, 74, 48), (38, 28, 26), .9, .7, 12); BT = stone("TB_BatuUnggun", (140, 140, 146), (88, 88, 98), .9, .5, 9)
for i in range(11):
    a = i * math.tau / 11; k = random.uniform(.85, 1.2); sph(f"Unggun_Batu{i}", (4.5 + math.cos(a) * .36, math.sin(a) * .36, .05), (.085 * k, .070 * k, .065 * k), BT, C, r, 18).rotation_euler.z = a
for i in range(7):
    a = i * math.tau / 7 + .2; p = V((4.5 + math.cos(a) * .15, math.sin(a) * .15, .15)); d = V((-math.cos(a) * .55, -math.sin(a) * .55, .9)).normalized()
    cyl(f"Unggun_Kayu{i}", p, .034, .40, KG, C, tuple(d.to_track_quat("Z", "Y").to_euler()), r, 12)
BR = nyala_mat("TB_Bara", (255, 70, 16), 1.4); drv(bsdf(BR).inputs["Emission Strength"], "default_value", r, ".10+1.5*api")
for i in range(16): a = i * 2.4; q = .03 + .20 * (i / 16) ** .5; sph(f"Unggun_Bara{i}", (4.5 + math.cos(a) * q, math.sin(a) * q, .022), (.035, .03, .02), (BR, KG)[i % 3 == 2], C, r, 10)
api("Unggun", (0, 0, .05), .72, r, C, ".12+.88*api", .19, 110, None, 0)
for i, (x, y, h) in enumerate(((-.13, .03, .42), (.14, .05, .48), (.03, .15, .5))): api(f"UnggunS{i}", (x, y, .05), h, r, C, ".10+.90*api", .10, 0, None, 2.3 * i + 1)

# 7. obor bambu
C, r = aset("PROP_Obor", "OBOR_Root", 5.5, api=(1, "besar api 0..1"))
cyl("Obor_Tiang", (5.5, 0, .75), .034, 1.5, BAMBU, C, par=r, seg=20)
for z in (.3, .62, .94, 1.26): tor(f"Obor_Ruas{z}", (5.5, 0, z), .034, .007, BAMBU, C, par=r)
cyl("Obor_Kain", (5.5, 0, 1.52), .042, .09, stone("TB_KainObor", (120, 96, 74), (44, 34, 30), .95, .9, 30), C, par=r, seg=20)
api("Obor", (0, 0, 1.54), .30, r, C, ".12+.88*api", .075, 40, None, 5)

# 8. jagung bakar yang menolak nikah (gag kalimat Arab Abel) + tusuk biasa
def jagung(P, x, C, r, gosong):
    vs, fs, nn, sg = [], [], 34, 40
    cols = [clay("TB_JagungKuning", (250, 200, 66), .4), clay("TB_JagungGosong", (112, 66, 30), .6)]
    for i in range(18):
        t = i / 17; rr = .036 * (1 - .75 * max(0, (t - .45) / .55) ** 2) * (1 - .25 * max(0, .15 - t) / .15); z = .11 + .19 * t; n = 14
        for j in range(n):
            a = (j + .5 * (i % 2)) * math.tau / n
            o = sph(f"{P}_Biji{i}_{j}", (x + math.cos(a) * rr, math.sin(a) * rr, z), (.0098 * (rr / .036) ** .4,) * 2 + (.0075,), cols[1 if random.random() < gosong else 0], C, None, 8); vs.append(o)
    o = join(vs, f"{P}_Biji"); relink(o, C, r); cyl(f"{P}_Bonggol", (x, 0, .185), .028, .15, cols[0], C, par=r, seg=20); cyl(f"{P}_Tusuk", (x, 0, .055), .006, .13, KY, C, par=r, seg=10)
C, r = aset("PROP_JagungBakar", "JAGUNG_Root", 6.2); jagung("Jagung", 6.2, C, r, .22)
C, r = aset("PROP_JagungPengantin", "PENGANTIN_Root", 6.7, geleng=(1, "menggeleng menolak nikah")); jagung("Pengantin", 6.7, C, r, .0)
for s in (-1, 1):
    sph(f"Pengantin_Mata{s}", (6.7 + s * .0165, -.037, .238), (.0085, .006, .011), clay("TB_MataManik", (8, 8, 10), .08), C, r, 16); sph(f"Pengantin_Kilau{s}", (6.7 + s * .0165 - .003, -.0425, .242), (.0026,) * 3, nyala_mat("TB_Kilau", (255, 255, 255), 1), C, r, 8)
    box(f"Pengantin_Alis{s}", (6.7 + s * .0165, -.040, .2555), (.020, .005, .0055), HITAM, C, r, .002, (0, R(s * 24), 0)); sph(f"Pengantin_Pipi{s}", (6.7 + s * .027, -.034, .220), (.007, .004, .005), clay("TB_Pipi", (240, 120, 120), .7), C, r, 12)
    curve(f"Pengantin_Lengan{s}", [(6.7 + s * .036, -.01, .185), (6.7 + s * .060, -.030, .168), (6.7 + s * .018, -.050, .176), (6.7 - s * .024, -.049, .182 + s * .006)], .0055, HIJAU, C, r)
curve("Pengantin_Mulut", [(6.690, -.0445, .211), (6.7, -.0455, .2165), (6.710, -.0445, .211)], .0022, HITAM, C, r)
VL = trans("TB_Kerudung", (250, 248, 255), .55, .6); vs, fs = [], []
for i in range(9):
    t = i / 8
    for j in range(25):
        a = R(-15) + R(210) * j / 24; rr = .034 + .050 * t ** 1.3 + .006 * t * math.sin(j * 1.9); vs.append((6.7 + math.cos(a) * rr, math.sin(a) * rr, .318 - .20 * t))
for i in range(8):
    for j in range(24): a = i * 25 + j; fs.append((a, a + 1, a + 26, a + 25))
mesh("Pengantin_Kerudung", vs, fs, VL, C, r)
for i in range(7): a = R(200 + 140 * i / 6); sph(f"Pengantin_Bunga{i}", (6.7 + math.cos(a) * .022, math.sin(a) * .022, .306), (.0085, .0085, .0075), (PUTIH, MERAH)[i % 2], C, r, 12)
drv(r, "rotation_euler", r, ".28*geleng*sin(frame*.16)", 2)

# 9. semangka (abangku semongko)
C, r = aset("PROP_Semongko", "SEMONGKO_Root", 7.3)
DG, KL, HT = stone("TB_Semangka", (232, 58, 58), (212, 40, 46), .45, .3, 20), clay("TB_KulitPutih", (226, 240, 190), .6), clay("TB_KulitHijau", (40, 120, 50), .45)
for n, R0, m, w in (("Kulit", .160, HT, .050), ("Putih", .150, KL, .051), ("Daging", .138, DG, .054)):
    vs = [(7.3, s * w / 2, .17) for s in (-1, 1)]; k = 36
    for i in range(k + 1): a = math.pi + math.pi * i / k; vs += [(7.3 + math.cos(a) * R0, s * w / 2, .17 + math.sin(a) * R0) for s in (-1, 1)]
    fs = []
    for i in range(k): a = 2 + i * 2; fs += [(0, a, a + 2), (1, a + 3, a + 1), (a, a + 1, a + 3, a + 2)]
    fs.append((0, 1, 3, 2)); fs.append((1, 0, 2 + 2 * k, 3 + 2 * k)); o = mesh(f"Semongko_{n}", vs, fs, m, C, r, smooth=False)
for i in range(13):
    a = R(200 + 140 * ((i * .618) % 1)); q = .05 + .065 * ((i * .37) % 1)
    for s in (-1, 1): sph(f"Semongko_Biji{i}{s}", (7.3 + math.cos(a) * q, s * .0275, .17 + math.sin(a) * q), (.0045, .002, .0075), HITAM, C, r, 10)

# 10. HP jam 23:59 -> 00:00
C, r = aset("PROP_HPTahunBaru", "HPTB_Root", 7.9, tepat=(0, "0 = 23:59, 1 = 00:00"))
box("HPTB_Badan", (7.9, 0, .085), (.076, .009, .154), clay("TB_HPBadan", (60, 62, 72), .35, metal=.6), C, r, .009)
plane("HPTB_Layar", (7.9, -.0052, .085), .066, .140, img_mix("TB_HPLayar", "hp_2359.png", "hp_0000.png", r, "1 if tepat>.5 else 0", 1.5), C, r)

# 11. batang kayu untuk duduk trio (tinggi duduk .40)
C, r = aset("PROP_BatangDuduk", "BATANG_Root", 9.6)
A = Akar(); A.add([(8.5, 0, .20, .185), (8.8, .02, .20, .205), (9.6, -.01, .20, .20), (10.4, .02, .20, .21), (10.7, 0, .20, .185)], 30, 22, .10, 3); A.jadi("Batang_Kulit", KG, C, r)
for s in (-1, 1): [cyl(f"Batang_Potong{s}{i}", (9.6 + s * (1.103 + i * .002), 0, .20), q, .01, (KY, stone("TB_Lingkar", (150, 106, 66), (120, 80, 48), .8, .2, 12))[i % 2], C, (0, R(90), 0), r) for i, q in enumerate((.165, .125, .085, .045))]
save("props/PROP_TahunBaru.blend")
