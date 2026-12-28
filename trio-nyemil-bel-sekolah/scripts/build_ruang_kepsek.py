"""Ruang kepala sekolah -> assets/sets/SET_RuangKepsek.blend (collection SET_RuangKepsek, root RUANG_Root).
Lantai z=0, kamera dari -Y. Meja di (0, .35) setinggi 0,76; kursi kepsek di (0, 1.05), dudukan 0,38. Pintu keluar di dinding kanan. RUANG_Root: bersorak 0..1 (piala bergetar)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib_rakit import *  # noqa
start()
random.seed(4)
C = newcol("SET_RuangKepsek")
r = empty("RUANG_Root", (0, 0, 0), C)
prop(r, "bersorak", 0, "piala di lemari bergetar")
CAT, KAYU, TUA = clayb("RK_Cat", (232, 222, 192), .9, .25, 18), clayb("RK_Panel", (140, 92, 56), .65, .4, 20), clayb("RK_KayuTua", (92, 56, 34), .5, .4, 22)
LT, NAT = clayb("RK_Ubin", (202, 178, 146), .45, .15), clay("RK_Nat", (142, 120, 96), .9)
EMAS, HITAM, PUTIH = clayb("RK_Emas", (244, 190, 58), .25, .08, metal=.85), clayb("RK_Hitam", (28, 26, 30), .6), clayb("RK_Putih", (246, 244, 236), .8, .15)
HIJAU, KAIN, KULIT = clayb("RK_Daun", (70, 142, 62), .7, .4), clayb("RK_Tirai", (166, 44, 48), .9, .5, 30), clayb("RK_KulitKursi", (64, 40, 34), .4, .3)
LANGIT = clay("RK_Langit", (196, 226, 248), .5, emit=1.6)
W, D0, D1, H = 4.6, -2.6, 1.9, 2.9
bx = lambda n, loc, s, m, bev=.008, rot=(0, 0, 0): box(n, loc, s, m, C, r, bev, rot)  # noqa: E731

bx("RK_Lantai", (0, (D0 + D1) / 2, -.03), (W, D1 - D0, .06), LT, 0)
for i in range(1, 9):
    bx(f"RK_NatX{i}", (-W / 2 + i * .511, (D0 + D1) / 2, .0008), (.008, D1 - D0, .002), NAT, 0)
    bx(f"RK_NatY{i}", (0, D0 + i * .5, .0008), (W, .008, .002), NAT, 0)
bx("RK_Plafon", (0, (D0 + D1) / 2, H + .03), (W, D1 - D0, .06), PUTIH, 0)
# dinding: cat, panel kayu bawah, list
for nm, loc, s, ax in (("Belakang", (0, D1 + .05, H / 2), (W, .1, H), 0), ("Kiri", (-W / 2 - .05, (D0 + D1) / 2, H / 2), (.1, D1 - D0, H), 1), ("Kanan", (W / 2 + .05, (D0 + D1) / 2, H / 2), (.1, D1 - D0, H), 1)):
    bx("RK_Dinding" + nm, loc, s, CAT, 0)
    sg = -1 if nm != "Kiri" else 1
    pj = W if ax == 0 else D1 - D0
    at = (lambda t, z, o: (t, D1 - o, z)) if ax == 0 else (lambda t, z, o, sg=sg: (sg * -(W / 2 - o), (D0 + D1) / 2 + t, z))
    uk = (lambda a, b, h: (a, b, h)) if ax == 0 else (lambda a, b, h: (b, a, h))
    bx("RK_Panel" + nm, at(0, .47, .012), uk(pj, .024, .94), KAYU, .004)
    bx("RK_ListAtas" + nm, at(0, .955, .025), uk(pj, .05, .045), TUA, .01)
    bx("RK_ListBawah" + nm, at(0, .06, .022), uk(pj, .044, .12), TUA, .01)
    bx("RK_ListPlafon" + nm, at(0, H - .05, .03), uk(pj, .06, .1), PUTIH, .015)
    for i in range(int(pj / .46)):
        bx(f"RK_Bilah{nm}{i}", at(-pj / 2 + .23 + i * .46, .50, .028), uk(.035, .012, .80), TUA, .004)
# jendela + tirai di kiri belakang
bx("RK_Langit", (-1.35, D1 - .012, 1.72), (1.02, .02, 1.10), LANGIT, 0)
for x in (-1.88, -1.35, -.82):
    bx("RK_KusenV", (x, D1 - .035, 1.72), (.05, .06, 1.18), PUTIH)
for z in (1.15, 1.72, 2.29):
    bx("RK_KusenH", (-1.35, D1 - .035, z), (1.10, .055, .05), PUTIH)
cyl("RK_RelTirai", (-1.35, D1 - .11, 2.42), .016, 1.55, EMAS, C, (0, R(90), 0), r)
for s in (-1, 1):
    for i in range(5):
        cyl("RK_Lipat", (-1.35 + s * (.50 + i * .058), D1 - .11 - .018 * (i % 2), 1.70), .038, 1.42, KAIN, C, (0, 0, 0), r, 20)
# lemari piala di kanan belakang
LX, LY = 1.28, D1 - .24
bx("RK_LemariBelakang", (LX, D1 - .035, 1.16), (1.36, .03, 2.20), TUA)
for x in (-.68, .68):
    bx("RK_LemariSisi", (LX + x, LY, 1.16), (.05, .42, 2.24), TUA, .012)
Z = (.10, .66, 1.18, 1.70, 2.26)
for z in Z:
    bx("RK_Rak", (LX, LY, z), (1.36, .42, .040), TUA, .01)
n = 0
for z, s, jml in ((.68, .72, 4), (1.20, .72, 4), (1.72, .80, 3)):
    for i in range(jml):
        px = LX - .50 + i * 1.0 / (jml - 1)
        p = empty(f"RK_PialaPoros{n}", (px, LY - .03, z), C, r)
        drv(p, "rotation_euler", r, f"0.07*bersorak*sin(frame*{1.3 + .17 * (n % 5):.2f}+{n})", 1)
        piala(f"RK_Piala{n}", (px, LY - .03, z), s * random.uniform(.88, 1.), EMAS, HITAM, C, p)
        n += 1
for i in range(9):
    bx(f"RK_Buku{i}", (LX - .56 + i * .068, LY - .03, .27), (.052, .24, .28 + .03 * (i % 3)), (KAIN, HIJAU, PUTIH, KAYU)[i % 4], .006)
bx("RK_PlakatLemari", (LX, LY - .215, 2.26), (.86, .012, .085), EMAS, .004)
teks("RK_TeksLemari", "PRESTASI ADU AYAM", (LX, LY - .2225, 2.26), .058, HITAM, C, r)
# potret ayam di tengah dinding
for i, x in enumerate((-.30, .20)):
    bx("RK_Pigura", (x, D1 - .02, 1.95), (.38, .03, .48), EMAS, .012)
    bx("RK_Kanvas", (x, D1 - .037, 1.95), (.31, .008, .41), (HIJAU, KAIN)[i], .002)
    o = ayam_piala(f"RK_Potret{i}", (0, 0, 0), 1.15, (PUTIH, HITAM)[i], C)
    o.scale = (.30, 1, 1)
    bpy.context.view_layer.update()
    o.rotation_euler, o.location = (0, 0, R(90 if i == 0 else -90)), (x, D1 - .050, 1.80)
    pas(o, r)
# meja kepala sekolah
bx("RK_MejaDaun", (0, .35, .735), (1.75, .78, .050), TUA, .014)
bx("RK_MejaMuka", (0, .02, .40), (1.62, .035, .62), KAYU, .01)
for x in (-.54, 0, .54):
    bx("RK_MejaBingkai", (x, -.002, .40), (.44, .014, .46), TUA, .008)
for x in (-.78, .78):
    bx("RK_MejaSisi", (x, .35, .355), (.06, .70, .71), KAYU, .012)
bx("RK_PapanNama", (0, .06, .805), (.62, .05, .09), HITAM, .008, (R(-14), 0, 0))
teks("RK_TeksNama", "KEPALA SEKOLAH", (0, .029, .803), .052, EMAS, C, r, (R(76), 0, 0))
for i in range(4):
    bx(f"RK_BukuMeja{i}", (-.66 + .012 * (i % 2), .42, .778 + i * .036), (.26, .20, .032), (KAIN, PUTIH, HIJAU, KAYU)[i], .006, (0, 0, R(5 * (-1) ** i)))
vas("RK_Gelas", (.66, .30, .762), [(0, 0), (.034, 0), (.040, .09), (.036, .09), (.031, .012), (0, .010)], PUTIH, C, r)
vas("RK_Pulpen", (.70, .52, .762), [(0, 0), (.036, 0), (.036, .10), (.030, .10), (.030, .01), (0, .01)], HITAM, C, r)
for i in range(3):
    cyl("RK_Pena", (.69 + .012 * i, .52, .87), .005, .17, (KAIN, EMAS, HIJAU)[i], C, (R(8 * (i - 1)), R(9 * (i - 1)), 0), r, 10)
# kursi kepsek
bx("RK_KursiDuduk", (0, 1.05, .335), (.62, .56, .09), KULIT, .035)
bx("RK_KursiSandar", (0, 1.36, .82), (.66, .11, .92), KULIT, .045, (R(-7), 0, 0))
for x in (-.34, .34):
    bx("RK_KursiLengan", (x, 1.08, .56), (.07, .46, .06), TUA, .02)
    bx("RK_KursiTiang", (x, .90, .44), (.05, .05, .22), TUA, .01)
cyl("RK_KursiKaki", (0, 1.05, .17), .04, .26, HITAM, C, (0, 0, 0), r)
cyl("RK_KursiAlas", (0, 1.05, .025), .27, .04, HITAM, C, (0, 0, 0), r, 40)
# pintu keluar di dinding kanan
PX = W / 2
bx("RK_PintuKusen", (PX - .03, .10, 1.08), (.08, 1.06, 2.18), PUTIH, .012)
bx("RK_PintuDaun", (PX - .065, .10, 1.05), (.05, .90, 2.08), KAYU, .01)
for z in (.58, 1.55):
    bx("RK_PintuPanel", (PX - .094, .10, z), (.014, .66, .74), TUA, .01)
sph("RK_Gagang", (PX - .13, -.26, 1.05), (.034, .034, .034), EMAS, C, r)
bx("RK_PelatKeluar", (PX - .07, .10, 2.32), (.03, .56, .17), HIJAU, .008)
teks("RK_TeksKeluar", "KELUAR", (PX - .087, .10, 2.32), .115, PUTIH, C, r, (R(90), 0, R(-90)))
# tanaman pojok kiri
vas("RK_Pot", (-1.95, 1.45, 0), [(0, 0), (.13, 0), (.18, .30), (.20, .32), (.19, .36), (.16, .35), (0, .32)], KAIN, C, r)
for i in range(13):
    a = i * 2.4
    bulu(f"RK_Daun{i}", (-1.95 + .03 * math.cos(a), 1.45 + .03 * math.sin(a), .32), random.uniform(.55, .85), .055, HIJAU, C, r, (R(-12 - 3.0 * i), 0, a), .55)
save("sets/SET_RuangKepsek.blend")
