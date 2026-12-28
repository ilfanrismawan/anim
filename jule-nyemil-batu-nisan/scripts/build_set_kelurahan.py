"""Loket kelurahan -> assets/sets/SET_Kelurahan.blend (SET_Kelurahan, root KEL_Root). Kamera dari -Y (sisi warga)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from set_lib import *  # noqa

start()
random.seed(3)
C = newcol("SET_Kelurahan")
root = empty("KEL_Root", (0, 0, 0), C)
prop(root, "lampu", 1, "lampu ruangan")
prop(root, "kipas", 0, "putaran kipas plafon (1 = satu putaran)", 0, 1000)
W, D, H = 4.4, 4.4, 3.0
ruang("KEL", root, C, W, D, H, (244, 236, 208), (112, 164, 122), ((214, 196, 168), (200, 180, 152)), (150, 130, 106), (64, 108, 76))
KAYU, KAYU2, HIT = stone("KEL_Kayu", (150, 92, 54), (106, 60, 34), .4, .12, 5), clay("KEL_KayuMuda", (206, 156, 100), .5), clay("KEL_Hitam", (30, 32, 38), .45)
PUT = clay("KEL_Kertas", (246, 244, 236), .8)
plane("KEL_Papan", (0, D / 2 - .03, 2.64), 2.1, .551, img_mat("KEL_PapanMat", "papan_kelurahan.png"), C, root)
box("KEL_PapanTepi", (0, D / 2 - .01, 2.64), (2.18, .035, .62), KAYU2, C, root, .01)
jendela("KEL", root, C, -1.45, D / 2, 1.75, .85, 1.0, (170, 212, 236))
# loket: meja panjang z=1.02, kaca di atasnya dengan lubang bicara
box("KEL_MejaBadan", (0, .30, .49), (2.9, .52, .98), KAYU, C, root, .02)
for i in range(5):
    box(f"KEL_Panel{i}", (-1.16 + i * .58, .032, .50), (.48, .02, .70), KAYU2, C, root, .015)
box("KEL_MejaAtas", (0, .27, 1.005), (3.05, .70, .05), KAYU2, C, root, .015)
for x in (-1.45, -.52, .52, 1.45):
    box(f"KEL_Tiang{x}", (x, .30, 1.565), (.06, .06, 1.09), KAYU, C, root, .01)
box("KEL_Ambang", (0, .30, 2.11), (3.0, .09, .10), KAYU, C, root, .015)
kc = trans("KEL_Kaca", (206, 232, 236), .10, .04)
for x in (-.985, .985):
    plane(f"KEL_Kaca{x}", (x, .30, 1.545), .87, 1.03, kc, C, root)
plane("KEL_KacaTengah", (0, .30, 1.90), .98, .38, kc, C, root)
box("KEL_KacaBibir", (0, .30, 1.70), (.99, .03, .03), KAYU, C, root, .006)
box("KEL_LoketTepi", (0, .235, 2.06), (.86, .02, .30), KAYU2, C, root, .008)
plane("KEL_LoketPapan", (0, .223, 2.06), .82, .273, img_mat("KEL_LoketMat", "papan_loket.png"), C, root)
# isi meja
for i in range(9):
    o = box(f"KEL_Berkas{i}", (-.98 + random.uniform(-.015, .015), .30, 1.045 + i * .026), (.24, .32, .024), clay(f"KEL_Map{i % 4}", [(226, 78, 66), (76, 142, 206), (244, 196, 76), (92, 176, 112)][i % 4], .7), C, root, .003)
    o.rotation_euler.z = random.uniform(-.12, .12)
box("KEL_BantalStempel", (.50, .12, 1.043), (.13, .09, .025), clay("KEL_Tinta", (52, 52, 140), .7), C, root, .006)
cyl("KEL_StempelAlas", (.68, .12, 1.05), .034, .035, HIT, C, par=root)
cyl("KEL_StempelLeher", (.68, .12, 1.095), .012, .06, KAYU, C, par=root)
sph("KEL_StempelKepala", (.68, .12, 1.135), (.026, .026, .026), KAYU, C, root, 20)
cyl("KEL_Bel", (-.55, .08, 1.038), .045, .014, HIT, C, par=root)
sph("KEL_BelKubah", (-.55, .08, 1.045), (.04, .04, .032), clay("KEL_Emas", (236, 190, 80), .2, metal=.9), C, root, 24)
sph("KEL_BelTombol", (-.55, .08, 1.082), (.008, .008, .01), HIT, C, root, 12)
# monitor jadul petugas (menghadap petugas) + keyboard
box("KEL_Monitor", (1.0, .36, 1.27), (.44, .30, .36), clay("KEL_Krem", (226, 218, 194), .55), C, root, .03)
box("KEL_MonitorKaki", (1.0, .36, 1.055), (.24, .22, .05), clay("KEL_Krem", (226, 218, 194), .55), C, root, .01)
# lemari arsip + kalender + jam + kursi tunggu + pot
for i in range(2):
    x = .95 + i * .56
    box(f"KEL_Arsip{i}", (x, D / 2 - .32, .72), (.52, .52, 1.44), clay("KEL_ArsipMat", (128, 142, 152), .45, metal=.2), C, root, .012)
    for k in range(4):
        box(f"KEL_Laci{i}{k}", (x, D / 2 - .585, .22 + k * .34), (.46, .02, .30), clay("KEL_LaciMat", (152, 166, 176), .45, metal=.2), C, root, .008)
        box(f"KEL_LaciGagang{i}{k}", (x, D / 2 - .605, .25 + k * .34), (.14, .025, .02), HIT, C, root, .005)
for i in range(6):
    box(f"KEL_ArsipTumpuk{i}", (1.0 + .03 * (i % 2), D / 2 - .32, 1.46 + i * .035), (.32, .36, .033), PUT if i % 2 else KAYU2, C, root, .004)
cyl("KEL_Jam", (1.55, D / 2 - .02, 2.45), .17, .04, HIT, C, (R(90), 0, 0), root, 40)
cyl("KEL_JamMuka", (1.55, D / 2 - .042, 2.45), .15, .006, PUT, C, (R(90), 0, 0), root, 40)
for a, l in ((40, .08), (-110, .12)):
    box(f"KEL_JamJarum{a}", (1.55 + math.sin(R(a)) * l / 2, D / 2 - .049, 2.45 + math.cos(R(a)) * l / 2), (.012, .005, l), HIT, C, root, 0, (0, R(a), 0))
KR = clay("KEL_Kursi", (226, 104, 52), .4, coat=.3)
for i in range(3):
    y = -1.75 + i * .56
    x = -W / 2 + .36
    box(f"KEL_KursiDudukan{i}", (x, y, .45), (.44, .48, .045), KR, C, root, .03)
    box(f"KEL_KursiSandaran{i}", (x - .22, y, .74), (.045, .48, .46), KR, C, root, .03, (0, R(-8), 0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl(f"KEL_KursiKaki{i}{sx}{sy}", (x + sx * .17, y + sy * .19, .215), .012, .43, HIT, C, par=root)
pot("KEL", root, C, 1.80, -.35, 1.15)
# kipas plafon
pv = empty("KEL_KipasPivot", (0, -.7, 2.72), C, root)
cyl("KEL_KipasBatang", (0, -.7, 2.87), .016, .30, HIT, C, par=root)
cyl("KEL_KipasMotor", (0, -.7, 2.72), .085, .10, KAYU2, C, par=pv)
for i in range(4):
    a = i * math.pi / 2
    box(f"KEL_KipasDaun{i}", (.40 * math.cos(a), -.7 + .40 * math.sin(a), 2.70), (.62, .13, .012), KAYU, C, pv, .005, (R(8), 0, a))
drv(pv, "rotation_euler", root, "6.28318*kipas", 2)
lampu_tl("KEL", root, C, 0, 1.3, 2.95, 45, "lampu", (1, .95, .84))
lampu_tl("KEL", root, C, 0, -1.6, 2.95, 55, "lampu", (1, .95, .84))
F_ = lamp("KEL_FillDepan", "AREA", (1.4, -2.7, 2.0), (0, .3, 1.1), 40, (1, .93, .84), 1.6, C, root)
drv(F_.data, "energy", root, "40*lampu")
for n, p in (("KEL_Slot_Petugas", (0, .92, 0)), ("KEL_Slot_Warga", (-.35, -.65, 0)), ("KEL_Slot_KTP", (0, .10, 1.032)), ("KEL_Slot_NasiKuning", (.22, .12, 1.032))):
    empty(n, p, C, root)
save("sets/SET_Kelurahan.blend")
