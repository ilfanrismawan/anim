"""Properti gali-terus, satu .blend per adegan: blender -b --factory-startup -P build_props.py -- <galian|loak|makam|lemari|bayi|napas|kopi|makan|tiket>
Semua kontrol 0..1 di <X>_Root; reveal=0 tertutup, reveal=1 punchline terlihat."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from gt_lib import *  # noqa
KY = lambda: stone("KayuCokelat", (128, 82, 50), (92, 56, 34), .6, .25, 5)
def bunga(n, p, s, m, C, par, t=None):
    for k in range(5): sph(f"{n}_K{k}", (p[0]+s*math.cos(k*1.257), p[1], p[2]+s*math.sin(k*1.257)), (s*.72, s*.4, s*.72), m, C, par, 12)
    sph(f"{n}_T", (p[0], p[1]-s*.35, p[2]), (s*.5, s*.35, s*.5), t or clay("BungaTengah", (232, 120, 30), .5), C, par, 12)
def sekop(P, C, par, s=1.):
    cyl(f"{P}_Gagang", (0, 0, .72*s), .020*s, .95*s, KY(), C, par=par); cyl(f"{P}_Pegangan", (0, 0, 1.2*s), .022*s, .16*s, clay("Merah", (176, 44, 36), .5), C, (0, R(90), 0), par)
    M = clay("Baja", (120, 128, 138), .35, metal=.7); pr = [(-.11, .30), (.11, .30), (.115, .12), (.06, .02), (0, -.02), (-.06, .02), (-.115, .12)]
    vs = [(x*s, y, z*s) for y in (-.010, .010) for x, z in pr]; k = 7
    mesh(f"{P}_Daun", vs, [tuple(range(k)), tuple(range(2*k-1, k-1, -1))]+[(i, i+k, (i+1) % k+k, (i+1) % k) for i in range(k)], M, C, par, smooth=False, local=True)
    cyl(f"{P}_Leher", (0, 0, .29*s), .028*s, .10*s, M, C, par=par)
def galian():
    C, r = aset("PROP_Galian", "GAL", lampu=(0, "cahaya dingin dari dalam lubang"), samar=(0, "1 = lubang tertutup daun kering, 0 = daun jatuh ke dalam"))
    T = stone("Tanah", (118, 82, 56), (72, 48, 34), .95, 1., 9); G = stone("TanahDalam", (70, 46, 32), (38, 25, 19), 1., 1., 7)
    p = box("GAL_Pemotong", (0, 0, -.45), (1.80, .92, 1.9), T, C, r, 0); p.hide_render = True; p.display_type = "WIRE"
    for n, l, s in (("K", (-.95, 0, -.62), (.1, 1.12, 1.3)), ("N", (.95, 0, -.62), (.1, 1.12, 1.3)), ("B", (0, .51, -.62), (2., .1, 1.3)), ("D", (0, -.51, -.62), (2., .1, 1.3)), ("Alas", (0, 0, -1.25), (2., 1.1, .1))): box(f"GAL_{n}", l, s, G, C, r, 0)
    random.seed(4)
    for i in range(46):
        a = i/46*math.tau; ca, sa = math.cos(a), math.sin(a); k = 1/max(abs(ca)/.99, abs(sa)/.55); s = random.uniform(.09, .14)
        sph(f"GAL_Bibir{i}", (ca*k, sa*k, .01), (s, s*.9, s*.62), T, C, r, 14)
    for i in range(26):
        a, q = random.random()*math.tau, random.random()**.5; s = random.uniform(.10, .20)
        sph(f"GAL_Tumpuk{i}", (1.62+q*.42*math.cos(a), .15+q*.42*math.sin(a), .02+.36*(1-q)), (s, s, s*.8), T, C, r, 14)
    L = lamp("GAL_Lampu", "POINT", (0, 0, -.7), None, 30, (.45, .65, 1), .2, C, r); drv(L.data, "energy", r, "30*lampu")
    cv = sub("GAL_Samaran", C, (0, 0, 0), r); DN = [clay(f"DaunKering{k}", c, .9) for k, c in enumerate(((112, 84, 44), (84, 74, 40), (62, 72, 42), (134, 92, 46)))]
    for i in range(230):
        x, yy = random.uniform(-1.18, 1.18), random.uniform(-.74, .74); o = sph(f"GAL_Daun{i}", (x, yy, .085+random.uniform(0, .05)), (random.uniform(.09, .14), random.uniform(.05, .08), .012), DN[i % 4], C, cv, 10); o.rotation_euler = (random.uniform(-.3, .3), random.uniform(-.3, .3), random.random()*6.28)
    gerak(cv, r, "location", 2, "-1.15*(1-samar)")
    for o in cv.children: show_if(o, r, "samar>.02")
    for P, s in (("SEKOP", 1.), ("SEKOPK", .68)):
        C2, r2 = aset(f"PROP_{P}", P); sekop(P, C2, r2, s)
    # karpet gulung; kaki mengintip di +X, tertutup terpal sampai reveal
    C, r = aset("PROP_Karpet", "KARPET", reveal=(0, "terpal tersingkap dari ujung kaki"))
    M, E, K = stone("Karpet", (150, 36, 40), (122, 26, 34), .95, .6, 20), clay("KarpetEmas", (222, 170, 72), .8), clay("KarpetTepi", (236, 222, 190), .9)
    cyl("KARPET_Gulung", (0, 0, .2), .20, 1.30, M, C, (0, R(90), 0), r, 40)
    for x in (-.5, -.42, .0, .42, .5): cyl(f"KARPET_Pita{x}", (x, 0, .2), .204, .035, E, C, (0, R(90), 0), r, 40)
    for x in (-.655, .655):
        for q in (.055, .10, .145, .185): tor(f"KARPET_Spiral{x}{q}", (x, 0, .2), q, .012, K, C, (0, R(90), 0), r)
    for x in (-.24, .24): tor(f"KARPET_Tali{x}", (x, 0, .2), .208, .016, clay("Tali", (196, 160, 104), .9), C, (0, R(90), 0), r)
    P_, S_, D = clay("KulitPucat", (206, 212, 214), .6), clay("SandalPink", (240, 120, 150), .5), clay("DasterKoral", (222, 92, 76), .75)
    tor("KARPET_UjungDaster", (.665, 0, .2), .098, .040, D, C, (0, R(90), 0), r)
    for q in (-1, 1):
        cyl(f"KARPET_Betis{q}", (.70, q*.062, .2), .042, .22, P_, C, (0, R(90), 0), r); sph(f"KARPET_Kaki{q}", (.825, q*.068, .245), (.050, .050, .115), P_, C, r)
        sph(f"KARPET_Sandal{q}", (.872, q*.068, .245), (.020, .058, .130), S_, C, r); tor(f"KARPET_Selop{q}", (.825, q*.068, .285), .054, .015, S_, C, par=r)
    pv = sub("KARPET_TerpalPivot", C, (-.75, 0, 0), r); nx, na = 24, 20; vs = []
    for i in range(nx+1):
        for j in range(na+1):
            a = math.pi*j/na; x = -.80+i/nx*1.92; w = .012*math.sin(i*1.7+j)+.010*math.sin(j*2.3); fl = .10*max(0, 1-math.sin(a)*3)
            vs.append((x, -(.30+w+fl)*math.cos(a), max(.012, (.44+w)*math.sin(a))))
    o = mesh("KARPET_Terpal", vs, [(i*(na+1)+j, (i+1)*(na+1)+j, (i+1)*(na+1)+j+1, i*(na+1)+j+1) for i in range(nx) for j in range(na)]+[tuple(nx*(na+1)+j for j in range(na+1))], clay("TerpalBiru", (38, 96, 176), .45), C, pv)
    gerak(pv, r, "scale", 0, "1-.72*reveal")
    lib_nisan.save("PROP_Galian.blend")
def baju(P, C, par, x, y, z, m, daster=False, bintik=None, s=1.):
    e = sub(P, C, (x, y, z), par); L = lambda a: (x+a[0]*s, y+a[1], z+a[2]*s)
    curve(f"{P}_Kait", [L(p) for p in ((0, 0, .05), (0, 0, .11), (.035, 0, .14), (.0, 0, .17), (-.03, 0, .15))], .005, clay("Kawat", (150, 150, 156), .3, metal=.8), C, e)
    cyl(f"{P}_Gantungan", L((0, 0, .03)), .010, .34*s, clay("GantunganKayu", (170, 120, 76), .6), C, (0, R(90), 0), e)
    h, b = (.86, .27) if daster else (.52, .185); rows = [(.0, .165), (-.10, .165), (-.25, .15), (-h*.6, .15+(b-.15)*.5), (-h, b)]
    vs = []; n = 24
    for q, (dz, w) in enumerate(rows):
        for i in range(n):
            a = i/n*math.tau; vs.append(L((w*math.cos(a), .045*math.sin(a)*(1+.35*math.sin(6*a)*(q/4)), dz)))
    o = mesh(f"{P}_Badan", vs, [(q*n+i, q*n+(i+1) % n, (q+1)*n+(i+1) % n, (q+1)*n+i) for q in range(4) for i in range(n)]+[tuple(range(n))], m, C, e); sm = o.modifiers.new("s", "SUBSURF"); sm.levels = sm.render_levels = 1
    for k in (-1, 1): cyl(f"{P}_Lengan{k}", L((k*.205, 0, -.10)), .055*s, .22*s, m, C, (0, R(-k*28), 0), e)
    if bintik:
        for k in range(18):
            dz = -.12-(k*.7549 % 1)*(h-.2); w = .15+(b-.15)*max(0, (-dz-.25)/(h-.25)); u = ((k*.5698) % 1-.5)*1.6
            sph(f"{P}_Bunga{k}", L((u*w, -.045*math.sqrt(max(.1, 1-u*u))-.004, dz)), (.017, .008, .017), bintik, C, e, 10)
    return e
def loak():
    C, r = aset("SET_Loak", "LOAK_SET", reveal=(0, "baju depan bergeser, daster koral terlihat"), poster=(1, "poster orang hilang di dinding"), lampu=(1, "lampu warung"))
    W = stone("TembokKampung", (206, 188, 150), (178, 158, 122), .95, .3, 3); K = KY()
    box("LK_Tembok", (0, 1.3, 1.5), (5, .15, 3), W, C, r, 0); box("LK_Plint", (0, 1.21, .2), (5, .06, .4), clay("PlintHijau", (66, 112, 96), .7), C, r)
    mesh("LK_Lantai", [(-3, -4, 0), (3, -4, 0), (3, 1.4, 0), (-3, 1.4, 0)], [(0, 1, 2, 3)], stone("Semen", (138, 134, 128), (108, 104, 100), .95, .4, 4), C, r, smooth=False)
    for x in (-1.25, 1.25): box(f"LK_Tiang{x}", (x, -.35, 1.2), (.07, .07, 2.4), K, C, r, .01)
    for i in range(12): box(f"LK_Atap{i}", (-1.375+i*.25, .4, 2.52), (.25, 1.9, .02), clay("AtapM" if i % 2 else "AtapP", (190, 52, 44) if i % 2 else (238, 230, 212), .7), C, r, 0, (R(12), 0, 0))
    plane("LK_Papan", (0, -.60, 2.18), 1.75, .63, img_mat("PapanLoak", "papan_loak.png"), C, r); box("LK_PapanBelakang", (0, -.57, 2.18), (1.82, .04, .70), K, C, r)
    cyl("LK_Rel", (0, .55, 1.75), .018, 2.3, clay("Besi", (110, 114, 122), .35, metal=.8), C, (0, R(90), 0), r)
    for x in (-1.12, 1.12): box(f"LK_RelTiang{x}", (x, .55, .88), (.045, .045, 1.76), K, C, r, .008)
    D = baju("LK_DasterKoral", C, r, 0, .58, 1.60, clay("DasterKoral", (222, 92, 76), .8), True, clay("BungaPutih", (245, 240, 228), .7))
    plane("LK_Harga", (.10, .50, 1.22), .20, .11, img_mat("Harga", "harga.png"), C, D)
    for i, (x, c) in enumerate(((-.88, (72, 94, 140)), (-.62, (190, 160, 70)), (.62, (110, 80, 130)), (.88, (70, 120, 84)))): baju(f"LK_Baju{i}", C, r, x, .56, 1.60, clay(f"BajuM{i}", c, .8))
    for q, c in ((-1, (56, 60, 72)), (1, (150, 104, 66))):
        e = baju(f"LK_Penutup{q}", C, r, q*.17, .40, 1.60, clay(f"Penutup{q}", c, .85), True, s=1.05); b = e.location.x; gerak(e, r, "location", 0, f"{b}+{q*.33}*reveal"); gerak(e, r, "rotation_euler", 2, f"{q*.9}*reveal")
    box("LK_Meja", (-.95, -.55, .62), (.75, .5, .05), K, C, r)
    for x in (-1.28, -.62):
        for y in (-.75, -.35): box(f"LK_MejaKaki{x}{y}", (x, y, .3), (.05, .05, .6), K, C, r, .006)
    for i in range(6): box(f"LK_Lipat{i}", (-1.10+.33*(i % 2), -.55, .675+.055*(i//2)), (.28, .32, .05), clay(f"Lipat{i}", ((180, 70, 70), (80, 120, 160), (220, 190, 110), (120, 150, 100), (150, 110, 160), (230, 220, 200))[i], .9), C, r, .02)
    pp = plane("LK_Poster", (1.55, 1.215, 1.55), .62, .85, img_mat("Poster", "poster_hilang.png", rough=.9), C, r); show_if(pp, r, "poster>.5")
    N = clay("Bohlam", (255, 214, 140), .4, emit=1); sph("LK_Bohlam", (0, -.05, 2.12), (.05, .05, .065), N, C, r); drv(bsdf(N).inputs["Emission Strength"], "default_value", r, "8*lampu")
    L = lamp("LK_Lampu", "POINT", (0, -.12, 1.98), None, 45, (1, .78, .48), .12, C, r); drv(L.data, "energy", r, "45*lampu")
    L = lamp("LK_Sorot", "SPOT", (0, -.9, 2.0), (0, .55, 1.2), 0, (1, .9, .75), .15, C, r); L.data.spot_size = R(38); drv(L.data, "energy", r, "70*reveal")
    lib_nisan.save("SET_Loak.blend")
def makam():
    C, r = aset("PROP_MakamBerdua", "MAKAM", reveal=(0, "dua nisan AYAH/IBU muncul dari tanah"), lampu=(0, "lilin dan sorot makam"))
    ST, T = stone("Nisan", (178, 180, 186), (122, 124, 132), .85, .4, 8), stone("Tanah", (118, 82, 56), (72, 48, 34), .95, 1., 9)
    p = sub("MAKAM_Muncul", C, (0, 0, 0), r);
    for q, n in ((-1, "ayah"), (1, "ibu")):
        x = q*.36; box(f"MKM_Badan{n}", (x, 0, .30), (.50, .12, .64), ST, C, p, .02); cyl(f"MKM_Kubah{n}", (x, 0, .62), .25, .12, ST, C, (R(90), 0, 0), p, 40); box(f"MKM_Alas{n}", (x, 0, .03), (.60, .24, .08), ST, C, p)
        plane(f"MKM_Teks{n}", (x, -.0625, .56), .40, .20, img_mat(f"Teks{n}", f"nisan_{n}.png", rough=.9, alpha=True), C, p)
        sph(f"MKM_Gundukan{n}", (x, -.62, .0), (.27, .52, .13), T, C, p)
        cyl(f"MKM_Lilin{n}", (x+q*.20, -.16, .10), .025, .16, clay("Lilin", (240, 232, 208), .5), C, par=p); F = clay("Api", (255, 170, 60), .4, emit=1); sph(f"MKM_Api{n}", (x+q*.20, -.16, .215), (.014, .014, .032), F, C, p, 12)
        if not F.node_tree.animation_data: drv(bsdf(F).inputs["Emission Strength"], "default_value", r, "12*lampu")
        L = lamp(f"MKM_Cahaya{n}", "POINT", (x+q*.20, -.24, .30), None, 5, (1, .62, .28), .04, C, p); drv(L.data, "energy", r, "5*lampu")
    gerak(p, r, "location", 2, "-1.0+1.0*reveal")
    C, r = aset("PROP_Buket", "BUKET"); mesh("BKT_Kertas", [(0, 0, -.16)]+[(.15*math.cos(a/20*math.tau)*(1+.10*(a % 2)), .15*math.sin(a/20*math.tau)*(1+.10*(a % 2)), .13) for a in range(20)], [(0, (i+1) % 20+1, i+1) for i in range(20)], clay("KertasBuket", (238, 214, 196), .8), C, r, smooth=False).modifiers.new("t", "SOLIDIFY").thickness = .004
    random.seed(8); PL = [clay("MawarM", (206, 40, 60), .6), clay("MawarP", (244, 170, 186), .6), clay("MawarW", (248, 242, 230), .6)]
    for i in range(17):
        q, a = .125*math.sqrt(i/17), i*2.4; z = .20-q*.45+random.uniform(-.01, .01); sph(f"BKT_Mawar{i}", (q*math.cos(a), q*math.sin(a), z), (.036, .036, .032), PL[i % 3], C, r, 14)
        for k in (0, 1): tor(f"BKT_Kelopak{i}{k}", (q*math.cos(a), q*math.sin(a), z+.012*k), .026-.010*k, .009, PL[i % 3], C, (R(12*k), R(10), 0), r)
    for i in range(12): a = i/12*math.tau; sph(f"BKT_Daun{i}", (.145*math.cos(a), .145*math.sin(a), .145), (.045, .02, .05), clay("DaunHijau", (62, 124, 66), .6), C, r, 12).rotation_euler = (0, R(30), a)
    tor("BKT_Pita", (0, 0, -.05), .058, .014, clay("Pita", (206, 40, 60), .4), C, par=r)
    lib_nisan.save("PROP_Makam.blend")
def lemari():
    C, r = aset("PROP_Lemari", "LEMARI", reveal=(0, "dua pintu terbuka"), turus=(0, "coretan hitungan hari di dinding bertambah, 5 tahap"), debu=(1, "sarang laba-laba dan debu"))
    K, G, S_ = KY(), clay("LemariDalam", (58, 38, 28), .9), trans("Sarang", (225, 228, 235), .55, .8)
    for n, l, s in (("Kiri", (-.60, 0, 1.05), (.05, .7, 2.1)), ("Kanan", (.60, 0, 1.05), (.05, .7, 2.1)), ("Atas", (0, 0, 2.1), (1.30, .76, .07)), ("Alas", (0, 0, .07), (1.25, .7, .10))): box(f"LMR_{n}", l, s, K, C, r)
    box("LMR_Punggung", (0, .33, 1.05), (1.2, .04, 2.0), G, C, r, 0); cyl("LMR_Gantungan", (0, 0, 1.88), .015, 1.18, clay("Besi", (110, 114, 122), .35, metal=.8), C, (0, R(90), 0), r)
    for q in (-1, 1):
        p = sub(f"LMR_Pintu{q}", C, (q*.61, -.36, 1.08), r); box(f"LMR_Daun{q}", (q*.305, -.37, 1.08), (.60, .04, 1.92), K, C, p)
        for z in (.62, 1.52): box(f"LMR_Panel{q}{z}", (q*.305, -.395, z), (.42, .02, .74), clay("PanelTua", (104, 64, 38), .6), C, p)
        sph(f"LMR_Kenop{q}", (q*.05, -.415, 1.08), (.025, .025, .025), clay("Kuningan", (214, 168, 74), .3, metal=.8), C, p); gerak(p, r, "rotation_euler", 2, f"{q*1.95}*reveal")
    for k, (cx, cz, a0) in enumerate(((-.57, 2.05, -90), (.57, 2.05, 180), (-.57, .13, 0))):   # sarang di sudut
        for y in (-.30, .05):
            rad = [R(a0+i*22.5) for i in range(5)]
            for i, a in enumerate(rad): o = curve(f"LMR_Jari{k}{y}{i}", [(cx, y, cz), (cx+.42*math.cos(a), y, cz+.42*math.sin(a))], .0022, S_, C, r); show_if(o, r, "debu>.5")
            for q in (.12, .21, .30, .39): o = curve(f"LMR_Busur{k}{y}{q}", [(cx+q*(1 if i % 2 == 0 else .93)*math.cos(R(a0+i*11.25)), y, cz+q*(1 if i % 2 == 0 else .93)*math.sin(R(a0+i*11.25))) for i in range(9)], .0018, S_, C, r); show_if(o, r, "debu>.5")
    random.seed(2)
    for i in range(16): o = sph(f"LMR_Debu{i}", (random.uniform(-.5, .5), random.uniform(-.28, .2), .13), (random.uniform(.03, .07), random.uniform(.03, .06), .012), clay("Debu", (150, 144, 136), 1.), C, r, 10); show_if(o, r, "debu>.5")
    for i in range(5): o = plane(f"LMR_Turus{i}", (1.22, .355, 1.95-i*.27), .90, .24, img_mat(f"TurusM{i}", f"turus{i}.png", rough=.95, alpha=True), C, r); show_if(o, r, f"turus>{i*.2+.01:.2f}")
    empty("LMR_Slot_Ngumpet", (0, .02, .12), C, r)
    L = lamp("LMR_Lampu", "SPOT", (0, -1.7, 1.5), (0, .1, .7), 0, (.75, .85, 1), .2, C, r); L.data.spot_size = R(45); drv(L.data, "energy", r, "60*reveal")
    lib_nisan.save("PROP_Lemari.blend")
def bayi():
    C, r = aset("PROP_BoksBayi", "BOKS", reveal=(0, "selimut tersingkap, boksnya kosong"), datar=(0, "monitor: dua garis jadi datar"), halo=(0, "dua lingkaran cahaya naik"))
    P_, L_, A_ = clay("PutihRS", (238, 240, 242), .5), clay("LogamRS", (170, 176, 184), .35, metal=.6), trans("Akrilik", (200, 226, 240), .22, .08)
    for x in (-.36, .36):
        for y in (-.20, .20): cyl(f"BKS_Kaki{x}{y}", (x, y, .42), .016, .72, L_, C, par=r); sph(f"BKS_Roda{x}{y}", (x, y, .04), (.03, .04, .04), clay("Karet", (30, 30, 34), .7), C, r, 16)
    box("BKS_Rak", (0, 0, .30), (.76, .44, .03), P_, C, r); box("BKS_Alas", (0, 0, .80), (.84, .50, .04), P_, C, r); box("BKS_Kasur", (0, 0, .85), (.74, .40, .06), clay("KasurBiru", (176, 206, 232), .8), C, r); box("BKS_Bantal", (-.25, 0, .895), (.18, .26, .045), P_, C, r)
    for n, l, s in (("D", (0, -.235, .94), (.82, .012, .26)), ("B", (0, .235, .94), (.82, .012, .26)), ("K", (-.405, 0, .94), (.012, .47, .26)), ("N", (.405, 0, .94), (.012, .47, .26))): box(f"BKS_Kaca{n}", l, s, A_, C, r, 0)
    pv = sub("BKS_SelimutPivot", C, (.43, 0, 1.0), r); vs = []; n = 30
    for j in range(n+1):
        for i in range(n+1):
            u, v = -.46+.92*i/n, -.29+.58*j/n; d = max(abs(u)-.42, abs(v)-.25, 0); vs.append((u, v, 1.085+.05*math.exp(-((u+.05)**2*9+v*v*26))+.006*math.sin(u*28+v*9)-d*5))
    mesh("BKS_Selimut", vs, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(n) for i in range(n)], clay("SelimutKuning", (246, 220, 140), .9), C, pv); gerak(pv, r, "scale", 0, "1-.80*reveal")
    H = clay("Halo", (255, 222, 120), .3, emit=1); drv(bsdf(H).inputs["Emission Strength"], "default_value", r, "5*halo")
    for n_, x, q in (("Bayi", -.18, .085), ("Ibu", .14, .14)):
        e = sub(f"BKS_Halo{n_}", C, (x, 0, .95), r); o = tor(f"BKS_Cincin{n_}", (x, 0, .95), q, .013, H, C, (R(14), 0, 0), e); gerak(e, r, "location", 2, f".95+{.62 if n_ == 'Bayi' else .78}*halo"); show_if(o, r, "halo>.01")
    C, r2 = aset("PROP_MonitorDetak", "DETAK", datar=(0, "0 = berdetak, 1 = dua garis datar"))
    box("DTK_Bodi", (0, .04, 1.42), (.80, .10, .58), P_, C, r2, .03); plane("DTK_Layar", (0, -.013, 1.43), .72, .48, img_mix("DetakM", "monitor_detak.png", "monitor_datar.png", r2, "datar", 1.5), C, r2); cyl("DTK_Tiang", (0, .05, .60), .025, 1.15, L_, C, par=r2)
    for k in range(5): a = k*math.tau/5; cyl(f"DTK_Kaki{k}", (.14*math.cos(a), .05+.14*math.sin(a), .05), .016, .28, L_, C, (0, R(90), a), r2)
    lib_nisan.save("PROP_Bayi.blend")
def napas():
    C, r = aset("PROP_AlatNapas", "NAPAS", reveal=(0, "0 = alat napas tercolok, 1 = colokannya dipakai charger HP"), pompa=(.5, "bellow naik turun, animasikan sebelum dicabut"))
    P_, L_, H, B_ = clay("PutihRS", (238, 240, 242), .5), clay("LogamRS", (170, 176, 184), .35, metal=.6), clay("Karet", (30, 30, 34), .7), clay("BiruRS", (70, 130, 190), .5)
    box("NPS_Bodi", (0, 0, .62), (.52, .42, .86), P_, C, r, .04); box("NPS_Lis", (0, -.005, .30), (.53, .425, .10), B_, C, r)
    for x in (-.2, .2):
        for y in (-.15, .15): sph(f"NPS_Roda{x}{y}", (x, y, .06), (.04, .06, .06), H, C, r, 16)
    box("NPS_LayarBodi", (0, -.02, 1.24), (.50, .10, .36), P_, C, r, .03); plane("NPS_Layar", (0, -.073, 1.24), .44, .275, img_mix("NapasM", "napas_nyala.png", "napas_mati.png", r, "1 if reveal>.5 else 0", 1.5), C, r)
    cyl("NPS_Tabung", (0, -.24, .70), .11, .34, trans("KacaTabung", (200, 230, 240), .2), C, par=r); cyl("NPS_TabungAlas", (0, -.24, .52), .12, .03, L_, C, par=r); cyl("NPS_TabungTutup", (0, -.24, .88), .12, .03, L_, C, par=r)
    p = sub("NPS_Pompa", C, (0, -.24, .535), r)
    for k in range(7): tor(f"NPS_Lipat{k}", (0, -.24, .555+k*.045), .065, .022, B_, C, par=p)
    gerak(p, r, "scale", 2, ".35+.65*pompa")
    curve("NPS_Selang", [(-.18, -.22, .92), (-.25, -.35, 1.25), (-.45, -.50, 1.55), (-.60, -.62, 1.45), (-.62, -.70, 1.20)], .020, trans("SelangM", (190, 220, 235), .75, .3), C, r)
    sph("NPS_Masker", (-.62, -.70, 1.15), (.085, .070, .055), trans("MaskerM", (160, 220, 210), .6, .2), C, r); empty("NPS_Slot_Mulut", (-.62, -.70, 1.13), C, r)
    # stopkontak dan dua steker (posisi relatif: kanan alat)
    s = (.72, .14, .80); box("NPS_Kontak", s, (.17, .03, .17), P_, C, r, .015); box("NPS_KontakDalam", (.72, .122, .80), (.10, .01, .10), clay("KontakAbu", (206, 208, 212), .6), C, r, .01)
    def steker(n, m, kabel, m2, cond):
        for o in (cyl(f"NPS_{n}Kepala", (.72, .085, .80), .036, .06, m, C, (R(90), 0, 0), r), curve(f"NPS_{n}Kabel", kabel, .009, m2, C, r)): show_if(o, r, cond)
    steker("Alat", H, [(.72, .06, .80), (.72, -.06, .70), (.66, -.05, .25), (.45, .0, .10), (.24, .05, .30)], H, "reveal<.5")
    for o in (cyl("NPS_JatuhKepala", (.60, -.30, .04), .036, .06, H, C, (R(90), 0, R(50)), r), curve("NPS_JatuhKabel", [(.58, -.28, .04), (.52, -.12, .02), (.62, .02, .02), (.42, .05, .04), (.24, .05, .30)], .009, H, C, r)): show_if(o, r, "reveal>=.5")
    box("NPS_RakHP", (.86, -.03, .97), (.22, .34, .022), KY(), C, r, .006); empty("NPS_Slot_HP", (.84, -.16, 1.139), C, r)
    W = clay("PutihCharger", (246, 246, 246), .35)
    for o in (box("NPS_ChargerKepala", (.72, .085, .80), (.062, .06, .062), W, C, r, .012), curve("NPS_ChargerKabel", [(.72, .06, .775), (.70, -.08, .60), (.64, -.27, .78), (.74, -.30, .99), (.84, -.19, .992)], .006, W, C, r)): show_if(o, r, "reveal>=.5")
    C, r2 = aset("PROP_HP", "HP", cas=(0, "0 = 2% merah, 1 = mengisi 3%"), layar=(1, "terang layar"))
    box("HP_Bodi", (0, .004, 0), (.150, .016, .310), clay("HPBodi", (60, 66, 84), .3, metal=.4), C, r2, .007); m = img_mix("HPLayar", "hp_2.png", "hp_cas.png", r2, "1 if cas>.5 else 0", 1.4); drv(bsdf(m).inputs["Emission Strength"], "default_value", r2, "1.4*layar"); plane("HP_Layar", (0, -.0045, 0), .138, .2926, m, C, r2)
    lib_nisan.save("PROP_AlatNapas.blend")
def kopi():
    C, r = aset("PROP_Toples", "TOPLES", reveal=(0, "toples berputar 180 derajat, label ABU KAKEK terlihat"), isi=(1, "sisa bubuk"), tutup=(1, "1 = tertutup"))
    p = sub("TPL_Putar", C, (0, 0, 0), r); gerak(p, r, "rotation_euler", 2, f"{math.pi}*reveal")
    q = sub("TPL_Isi", C, (0, 0, .015), p); cyl("TPL_Bubuk", (0, 0, .12), .098, .21, stone("Bubuk", (108, 98, 92), (70, 62, 58), 1., .8, 40), C, par=q, seg=40); gerak(q, r, "scale", 2, ".06+.94*isi")
    cyl("TPL_Kaca", (0, 0, .135), .112, .27, trans("KacaToples", (214, 232, 236), .20, .05), C, par=p, seg=48)
    label_lengkung("TPL_LabelDepan", .1145, .125, .135, -90, 108, img_mat("LabelD", "label_depan.png", rough=.85), C, p); label_lengkung("TPL_LabelBelakang", .1145, .125, .135, 90, 108, img_mat("LabelB", "label_belakang.png", rough=.85), C, p)
    t = sub("TPL_Tutup", C, (0, 0, 0), p); cyl("TPL_TutupBadan", (0, 0, .29), .118, .045, clay("TutupMerah", (188, 48, 44), .45), C, par=t, seg=40); sph("TPL_Kenop", (0, 0, .325), (.025, .025, .02), clay("Kuningan", (214, 168, 74), .3, metal=.8), C, t); gerak(t, r, "location", 0, ".26*(1-tutup)"); gerak(t, r, "location", 2, "-.265*(1-tutup)")
    C, r = aset("PROP_Suguhan", "SUGUHAN", isi=(1, "isi cangkir")); KP = stone("Kopi", (64, 40, 28), (48, 30, 22), .3, .1, 20); PC = clay("Porselen", (240, 236, 226), .3)
    for i, (x, y) in enumerate(((-.30, -.16), (.30, -.18), (.02, -.30))):
        cyl(f"SGH_Tatak{i}", (x, y, .008), .085, .012, PC, C, par=r, seg=40); c = cyl(f"SGH_Cangkir{i}", (x, y, .052), .052, .075, PC, C, par=r, seg=40); tor(f"SGH_Bibir{i}", (x, y, .090), .050, .005, clay("GarisBiru", (50, 90, 150), .4), C, par=r); tor(f"SGH_Kuping{i}", (x+.062, y, .052), .022, .007, PC, C, (R(90), 0, 0), r)
        o = cyl(f"SGH_Kopi{i}", (x, y, .0905), .046, .002, KP, C, par=r, seg=32); show_if(o, r, "isi>.05")
    KT = [clay("KetupatA", (150, 176, 74), .7), clay("KetupatB", (104, 138, 52), .7)]; cyl("SGH_Piring", (.42, .16, .010), .17, .018, PC, C, par=r, seg=40)
    for i, (x, y, z) in enumerate(((.36, .12, .07), (.49, .15, .07), (.42, .22, .07), (.42, .16, .165))):
        for a in range(4):
            for b in range(4): box(f"SGH_Ketupat{i}{a}{b}", (x+(a-1.5)*.026, y, z+(b-1.5)*.026), (.027, .075, .027), KT[(a+b) % 2], C, r, .005)
    cyl("SGH_Nastar", (-.42, .16, .075), .085, .15, trans("KacaToples2", (226, 236, 236), .22, .05), C, par=r, seg=40); cyl("SGH_NastarTutup", (-.42, .16, .16), .09, .03, clay("TutupHijau", (44, 132, 92), .5), C, par=r)
    for i in range(20): sph(f"SGH_Kue{i}", (-.42+.052*math.cos(i*2.4)*(i % 5/4), .16+.052*math.sin(i*2.4)*(i % 5/4), .022+.026*(i//5)), (.020, .020, .016), clay("Nastar", (232, 170, 60), .5), C, r, 12)
    C, r = aset("PROP_FotoKakek", "FOTO"); K = clay("BingkaiHitam", (34, 28, 26), .4); box("FTO_Bingkai", (0, .012, .17), (.28, .022, .34), K, C, r, .01)
    f = TEX_ / "foto_kakek.png"
    plane("FTO_Gambar", (0, -.001, .17), .235, .295, img_mat("FotoK", "foto_kakek.png", rough=.5) if f.exists() else clay("FotoKosong", (190, 180, 165), .8), C, r)
    lib_nisan.save("PROP_Kopi.blend")
def makan():
    C, r = aset("PROP_MejaMakan", "MEJA", reveal=(0, "tudung saji terangkat"), dingin=(0, "kristal es: makan malam sudah dingin"), lilin=(1, "nyala lilin"))
    K = KY(); TK = clay("Taplak", (150, 38, 44), .85); PC, L_ = clay("Porselen", (240, 236, 226), .3), clay("Perak", (196, 200, 208), .18, metal=.9)
    box("MJA_Atas", (0, 0, .73), (1.5, .85, .05), K, C, r); box("MJA_Taplak", (0, 0, .762), (1.0, .87, .012), TK, C, r, .004)
    for q in (-1, 1): box(f"MJA_TaplakTepi{q}", (0, q*.435, .67), (1.0, .008, .19), TK, C, r, .003)
    for x in (-.68, .68):
        for y in (-.36, .36): box(f"MJA_Kaki{x}{y}", (x, y, .35), (.06, .06, .70), K, C, r, .01)
    cyl("MJA_Piring", (0, 0, .778), .20, .018, PC, C, par=r, seg=48); tor("MJA_PiringTepi", (0, 0, .788), .185, .010, clay("GarisEmas", (210, 164, 70), .3, metal=.7), C, par=r)
    KN = clay("JepitKuning", (242, 206, 60), .5); e = sub("MJA_Jepit", C, (0, 0, .80), r); bunga("MJA_JepitBunga", (0, 0, .80), .050, KN, C, e, clay("JepitTengah", (232, 120, 30), .5)); e.rotation_euler = (R(-62), 0, 0); e.location = (-.045, .0, .826)
    tor("MJA_Cincin", (.085, -.05, .797), .026, .006, clay("EmasCincin", (244, 190, 70), .2, metal=.9), C, par=r); sph("MJA_Permata", (.085, -.076, .800), (.010, .008, .010), clay("Permata", (200, 236, 255), .05, emit=.4), C, r, 12)
    for i in range(3): sph(f"MJA_Selada{i}", (.02+.07*math.cos(i*2), .10+.03*math.sin(i*2), .795), (.055, .035, .016), clay("Selada", (112, 168, 70), .6), C, r, 14)
    t = sub("MJA_Tudung", C, (0, 0, .79), r); vs = []; n, k = 48, 12
    for j in range(k+1):
        for i in range(n): a, b = i/n*math.tau, j/k*math.pi/2; vs.append((.178*math.cos(b)*math.cos(a), .178*math.cos(b)*math.sin(a), .79+.165*math.sin(b)))
    mesh("MJA_TudungSaji", vs, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(k) for i in range(n)], L_, C, t); sph("MJA_TudungKenop", (0, 0, .975), (.022, .022, .022), L_, C, t); tor("MJA_TudungTepi", (0, 0, .792), .178, .007, L_, C, par=t)
    gerak(t, r, "location", 2, ".79+.50*reveal"); gerak(t, r, "location", 0, ".26*reveal"); gerak(t, r, "rotation_euler", 1, ".55*reveal")
    for i in range(12):
        a = i*.5236; o = mesh(f"MJA_Es{i}", [(.17*math.cos(a)+.012*math.cos(b), .17*math.sin(a)+.012*math.sin(b), .787) for b in (0, 2.1, 4.2)]+[(.165*math.cos(a), .165*math.sin(a), .800+.008*(i % 3))], [(0, 1, 3), (1, 2, 3), (2, 0, 3)], trans("Es", (190, 226, 250), .8, .1), C, r, smooth=False); show_if(o, r, f"dingin>{i/13:.2f}")
    for x, n_ in ((-.27, "Garpu"), (.27, "Pisau")):
        box(f"MJA_{n_}", (x, -.02, .774), (.016, .20, .006), L_, C, r, .002)
        if n_ == "Garpu":
            for q in range(4): box(f"MJA_Gigi{q}", (x-.018+q*.012, .11, .774), (.005, .07, .005), L_, C, r, .001)
        else: box("MJA_PisauDaun", (x, .10, .774), (.024, .12, .004), L_, C, r, .002)
    cyl("MJA_LilinTiang", (.45, .15, .86), .022, .18, clay("Lilin", (240, 232, 208), .5), C, par=r); cyl("MJA_LilinAlas", (.45, .15, .775), .06, .02, L_, C, par=r); F = clay("Api", (255, 170, 60), .4, emit=1); sph("MJA_Api", (.45, .15, .985), (.013, .013, .030), F, C, r, 12); drv(bsdf(F).inputs["Emission Strength"], "default_value", r, "14*lilin")
    L = lamp("MJA_CahayaLilin", "POINT", (.45, .15, 1.05), None, 12, (1, .60, .28), .04, C, r); drv(L.data, "energy", r, "12*lilin")
    for P in ("KURSI", "KURSIB"):
        C, r = aset(f"PROP_{P}", P); box(f"{P}_Dudukan", (0, 0, .45), (.42, .42, .05), K, C, r); box(f"{P}_Atas", (0, .20, .98), (.42, .035, .10), K, C, r)
        for x in (-.18, .18): box(f"{P}_B{x}", (x, .20, .52), (.045, .045, 1.0), K, C, r, .01); box(f"{P}_D{x}", (x, -.18, .22), (.045, .045, .44), K, C, r, .01)
        for x in (-.08, .0, .08): box(f"{P}_J{x}", (x, .20, .72), (.03, .02, .46), K, C, r, .006)
        if P == "KURSIB":   # kursi istri: celemek toska tergantung
            Q = clay("CelemekToska", (66, 160, 160), .85); box("KURSIB_Celemek", (0, .168, .76), (.32, .014, .44), Q, C, r, .006); box("KURSIB_Saku", (0, .157, .68), (.18, .012, .14), clay("CelemekSaku", (240, 224, 170), .85), C, r, .005)
    lib_nisan.save("PROP_MejaMakan.blend")
def tiket():
    C, r = aset("PROP_Tiket", "TIKET", reveal=(0, "tiket berbalik, tulisan 1 ORANG terlihat")); p = sub("TKT_Balik", C, (0, 0, 0), r);
    plane("TKT_Depan", (0, -.003, 0), .30, .14, img_mat("TiketM", "tiket.png", rough=.8), C, p); box("TKT_Kertas", (0, 0, 0), (.30, .004, .14), clay("TiketBelakang", (206, 176, 112), .85), C, p, 0)
    gerak(p, r, "rotation_euler", 2, f"{math.pi}*(1-reveal)")
    C, r = aset("PROP_Lentera", "LENTERA", nyala=(1, "nyala lentera")); B_ = clay("BesiTua", (52, 54, 60), .5, metal=.5)
    cyl("LTR_Alas", (0, 0, .03), .085, .05, B_, C, par=r); cyl("LTR_Kaca", (0, 0, .15), .065, .18, trans("KacaLentera", (255, 220, 150), .25, .1), C, par=r); cyl("LTR_Topi", (0, 0, .26), .075, .04, B_, C, par=r); tor("LTR_Gagang", (0, 0, .30), .075, .007, B_, C, (R(90), 0, 0), r)
    for k in range(4): cyl(f"LTR_Rusuk{k}", (.07*math.cos(k*1.571+.785), .07*math.sin(k*1.571+.785), .15), .005, .2, B_, C, par=r)
    F = clay("ApiLentera", (255, 170, 70), .4, emit=1); sph("LTR_Api", (0, 0, .13), (.02, .02, .042), F, C, r, 16); drv(bsdf(F).inputs["Emission Strength"], "default_value", r, "14*nyala"); L = lamp("LTR_Cahaya", "POINT", (0, 0, .16), None, 35, (1, .62, .28), .05, C, r); drv(L.data, "energy", r, "35*nyala")
    for o in C.objects:
        if o.type == "MESH": o.visible_shadow = False
    lib_nisan.save("PROP_Tiket.blend")
from gt_lib import ROOT as _R; TEX_ = _R / "assets" / "textures"
for a in sys.argv[sys.argv.index("--")+1:]: start(); globals()[a]()
