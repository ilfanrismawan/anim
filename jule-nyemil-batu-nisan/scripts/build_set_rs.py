"""Ruang periksa RS -> assets/sets/SET_RumahSakit.blend (SET_RumahSakit, root RS_Root). Kamera dari -Y."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from set_lib import *  # noqa

start()
C = newcol("SET_RumahSakit")
root = empty("RS_Root", (0, 0, 0), C)
prop(root, "lampu", 1, "lampu ruangan")
prop(root, "hasil", 0, "layar: 0 memindai, 1 KIPAS ANGIN")
prop(root, "pindai", 0, "posisi cincin pemindai: 0 kepala .. 1 kaki")
prop(root, "sinar", 1, "sinar cincin pemindai")
prop(root, "alarm", 0, "lampu alarm merah")
W, D, H = 4.6, 4.2, 3.0
ruang("RS", root, C, W, D, H, (232, 240, 238), (134, 196, 190), ((226, 232, 232), (206, 220, 222)), (150, 170, 172), (70, 140, 140))
jendela("RS", root, C, -1.35, D / 2, 1.85, .95, 1.1, (150, 200, 236))
plane("RS_PapanIGD", (.62, D / 2 - .012, 2.62), 1.7, .437, img_mat("RS_IGD", "papan_igd.png", emit=.75), C, root)
box("RS_PapanTepi", (.62, D / 2 - .001, 2.62), (1.76, .02, .49), clay("RS_Abu", (70, 78, 86), .5), C, root, .006)
PUT, BIRU, LOG, HIT = clay("RS_Putih", (240, 243, 245), .35, coat=.3), clay("RS_Biru", (92, 158, 206), .8), clay("RS_Logam", (196, 202, 210), .25, metal=.85), clay("RS_Hitam", (28, 30, 36), .4)
plane("RS_PosterMata", (-.40, D / 2 - .012, 1.92), .42, .60, img_mat("RS_Poster", "poster_mata.png"), C, root)
# ranjang pindai: memanjang di X, kepala di -X; permukaan z=.78
bz, by = .78, .35
box("RS_RanjangRangka", (0, by, bz - .16), (2.06, .78, .08), LOG, C, root, .015)
box("RS_Kasur", (0, by, bz - .06), (2.0, .74, .12), PUT, C, root, .045)
box("RS_Seprai", (.22, by, bz - .055), (1.2, .77, .125), BIRU, C, root, .045)
sph("RS_Bantal", (-.80, by, bz + .035), (.19, .29, .065), PUT, C, root, 32)
for sx in (-1, 1):
    for sy in (-1, 1):
        cyl(f"RS_Kaki{sx}{sy}", (sx * .92, by + sy * .32, .36), .022, .56, LOG, C, par=root)
        cyl(f"RS_Roda{sx}{sy}", (sx * .92, by + sy * .32, .05), .05, .03, HIT, C, (R(90), 0, 0), root)
    box(f"RS_Sandaran{sx}", (sx * 1.04, by, bz + (.16 if sx < 0 else .06)), (.05, .76, .46 if sx < 0 else .28), PUT, C, root, .02)
# cincin pemindai bergerak sepanjang ranjang
piv = empty("RS_CincinPivot", (-.8, by, bz + .10), C, root)
drv(piv, "location", root, "-0.78+1.5*pindai", 0)
tor("RS_Cincin", (-.8, by, bz + .10), .62, .085, PUT, C, (0, R(90), 0), piv)
GL = clay("RS_CincinNyala", (60, 240, 220), .3, emit=1)
drv(bsdf(GL).inputs["Emission Strength"], "default_value", root, "4*sinar")
for dx in (-.075, .075):
    tor(f"RS_CincinLED{dx}", (-.8 + dx, by, bz + .10), .60, .012, GL, C, (0, R(90), 0), piv)
SN = trans("RS_Sinar", (60, 240, 220), .13, .5, .7)
drv(bsdf(SN).inputs["Alpha"], "default_value", root, "0.13*sinar")
o = cyl("RS_SinarBidang", (-.8, by, bz + .10), .545, .006, SN, C, (0, R(90), 0), piv, 48)
o.visible_shadow = False
for sy in (-1, 1):
    box(f"RS_CincinKaki{sy}", (-.8, by + sy * .60, .36), (.17, .11, .72), PUT, C, piv, .03)
    box(f"RS_CincinTapak{sy}", (-.8, by + sy * .60, .035), (.36, .15, .07), HIT, C, piv, .02)
# monitor besar "alat pendeteksi medis" di lengan
mx, my, mz = .62, 1.55, 1.78
box("RS_MonitorBodi", (mx, my, mz), (1.36, .10, 1.04), PUT, C, root, .04)
box("RS_MonitorBezel", (mx, my - .047, mz), (1.28, .012, .965), HIT, C, root, .01)
plane("RS_MonitorLayar", (mx, my - .055, mz), 1.20, .90, img_mix("RS_Layar", "monitor_pindai.png", "monitor_kipas.png", root, "hasil", emit=1.25), C, root)
cyl("RS_MonitorTiang", (mx, my + .10, .92), .04, 1.84, LOG, C, par=root)
box("RS_MonitorKaki", (mx, my + .06, .04), (.7, .46, .07), LOG, C, root, .02)
curve("RS_Kabel", [(mx - .5, my, 1.3), (mx - .75, my - .2, .7), (.0, my - .4, .1), (-.4, by + .5, .3)], .013, HIT, C, root)
AL = clay("RS_Alarm", (255, 40, 30), .3, emit=1)
drv(bsdf(AL).inputs["Emission Strength"], "default_value", root, "0.05+6*alarm")
sph("RS_AlarmKubah", (mx, my, mz + .56), (.07, .07, .075), AL, C, root, 24)
L = lamp("RS_AlarmLampu", "POINT", (mx, my - .25, mz + .62), None, 25, (1, .12, .08), .08, C, root)
drv(L.data, "energy", root, "25*alarm")
# tiang infus + tirai + troli
ix = -1.32
cyl("RS_InfusTiang", (ix, .85, 1.0), .014, 1.95, LOG, C, par=root)
curve("RS_InfusGantungan", [(ix - .14, .85, 1.93), (ix - .10, .85, 1.99), (ix + .10, .85, 1.99), (ix + .14, .85, 1.93)], .010, LOG, C, root)
sph("RS_InfusKantong", (ix + .12, .85, 1.72), (.075, .032, .13), trans("RS_InfusCair", (200, 232, 250), .6, .1), C, root, 24)
curve("RS_InfusSelang", [(ix + .12, .85, 1.6), (ix + .10, .80, 1.2), (ix + .22, .65, .95), (-.95, .5, .9)], .005, clay("RS_Selang", (225, 238, 246), .2), C, root)
for a in range(3):
    t = a * math.tau / 3
    curve(f"RS_InfusKaki{a}", [(ix, .85, .10), (ix + .12 * math.cos(t), .85 + .12 * math.sin(t), .07), (ix + .24 * math.cos(t), .85 + .24 * math.sin(t), .02)], .013, LOG, C, root)
TR = clay("RS_Tirai", (150, 206, 196), .85)
kain("RS", "Tirai", root, C, -1.82, -.9, 1.3, 2.35, .28, TR)
cyl("RS_TiraiRel", (-1.82, .2, 2.38), .014, 2.5, LOG, C, (R(90), 0, 0), root)
tx, ty = 1.72, -.15
for z in (.35, .84):
    box(f"RS_Troli{z}", (tx, ty, z), (.56, .42, .03), LOG, C, root, .01)
for sx in (-1, 1):
    for sy in (-1, 1):
        cyl(f"RS_TroliKaki{sx}{sy}", (tx + sx * .25, ty + sy * .18, .46), .012, .86, LOG, C, par=root)
cyl("RS_Stoples", (tx - .13, ty + .02, .945), .062, .18, trans("RS_Kaca", (214, 236, 244), .35, .05), C, par=root)
sph("RS_Kapas", (tx - .13, ty + .02, .92), (.05, .05, .055), PUT, C, root, 20)
cyl("RS_StoplesTutup", (tx - .13, ty + .02, 1.045), .064, .025, LOG, C, par=root)
box("RS_KotakP3K", (tx + .10, ty, .935), (.20, .14, .16), PUT, C, root, .015)
MR = clay("RS_Merah", (214, 40, 46), .4)
box("RS_P3KTandaA", (tx + .10, ty - .073, .935), (.09, .006, .028), MR, C, root, .002)
box("RS_P3KTandaB", (tx + .10, ty - .073, .935), (.028, .006, .09), MR, C, root, .002)
lampu_tl("RS", root, C, -.9, .2, 2.95, 55, "lampu", (.95, 1, .98))
lampu_tl("RS", root, C, .9, .2, 2.95, 55, "lampu", (.95, 1, .98))
F_ = lamp("RS_FillDepan", "AREA", (-1.2, -2.6, 2.2), (0, .3, 1), 45, (1, .95, .9), 1.6, C, root)
drv(F_.data, "energy", root, "45*lampu")
for n, p in (("RS_Slot_Jule", (.78, by, bz)), ("RS_Slot_Dokter", (1.28, -.55, 0)), ("RS_Slot_Keluarga", (-1.25, -.6, 0))):
    e = empty(n, p, C, root)
bpy.data.objects["RS_Slot_Jule"]["guna"] = "JULE_Root di sini, rotasi (-90,0,90) derajat = telentang, kepala ke -X"
save("sets/SET_RumahSakit.blend")
