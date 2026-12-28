"""Set langkahi-dulu: blender -b --factory-startup -P build_sets.py -- <teras|makam|kamar|ambang|dapur|restoran>. Kamera di sisi -Y."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from ld_lib import *  # noqa
def cahaya(P, r, C, kunci=(1.4, -2.4, 2.7), e=110, c=(1, .93, .82), isi=35, key=None):
    a = lamp(f"{P}_Kunci", "AREA", kunci, (0, .6, .9), e, c, 1.8, C, r); b = lamp(f"{P}_Isi", "AREA", (-1.8, -2.2, 2.2), (0, .6, .9), isi, (.75, .84, 1), 2.4, C, r)
    if key: drv(a.data, "energy", r, f"{e}*({key})"); drv(b.data, "energy", r, f"{isi}*({key})")
def langit(P, r, C, y=16, siang=(150, 200, 235)):
    m = clay(f"{P}_Langit", siang, .9, emit=.75); o = plane(f"{P}_LangitBidang", (0, y, 6), 60, 30, m, C, r); o.visible_shadow = False; return m
def teras():
    C, r = aset("SET_Teras", "TERAS", siang=(1, "0 = sore gelap, 1 = siang"))
    T = stone("TembokTeras", (238, 222, 186), (226, 206, 168), .9, .2, 3); L = stone("LantaiTeras", (178, 92, 66), (158, 76, 56), .5, .15, 6)
    box("TRS_Lantai", (0, .4, .06), (5.2, 2.4, .12), L, C, r); box("TRS_Tembok", (0, 1.65, 1.5), (5.4, .12, 3), T, C, r, 0); box("TRS_Plint", (0, 1.57, .32), (5.4, .05, .40), clay("PlintHijau", (66, 112, 96), .7), C, r)
    mesh("TRS_Jalan", [(-14, -14, -.01), (14, -14, -.01), (14, 3, -.01), (-14, 3, -.01)], [(0, 1, 2, 3)], stone("TanahHalaman", (156, 142, 112), (126, 112, 88), .95, .6, 3), C, r, smooth=False)
    K = clay("KusenTeras", (240, 236, 222), .5); box("TRS_Kusen", (-.9, 1.585, 1.17), (1.02, .06, 2.14), K, C, r); box("TRS_Pintu", (-.9, 1.55, 1.13), (.86, .05, 2.0), clay("PintuTeras", (54, 118, 108), .5), C, r)
    for z in (.68, 1.55): box(f"TRS_Panel{z}", (-.9, 1.52, z), (.56, .02, .70), clay("PanelTeras", (44, 98, 90), .6), C, r)
    sph("TRS_Kenop", (-.57, 1.50, 1.08), (.035,)*3, clay("Kuningan", (214, 168, 74), .3, metal=.8), C, r); jendela("TRS", r, C, 1.05, 1.585, 1.60, 1.3, 1.0, (120, 170, 190))
    for x in (-2.35, 2.35): box(f"TRS_Tiang{x}", (x, -.62, 1.45), (.16, .16, 2.7), K, C, r, .02)
    for i in range(18): box(f"TRS_Genteng{i}", (-2.72+i*.32, .35, 2.98), (.30, 2.7, .07), clay("Genteng" + "AB"[i % 2], ((178, 78, 52), (160, 66, 46))[i % 2], .8), C, r, .02, (R(9), 0, 0))
    W = clay("Rotan", (196, 142, 82), .75)
    for x in (.35, 1.75):
        cyl(f"TRS_Kursi{x}", (x, .85, .50), .29, .10, W, C, par=r); box(f"TRS_Bantal{x}", (x, .84, .57), (.44, .44, .07), clay("BantalKursi", (214, 88, 66), .9), C, r, .03)
        for z in (.72, .90, 1.06): curve(f"TRS_Sandar{x}{z}", [(x-.31, .80, z), (x-.24, 1.14, z+.03), (x+.24, 1.14, z+.03), (x+.31, .80, z)], .028, W, C, r)
        for a in range(4): cyl(f"TRS_Kaki{x}{a}", (x+.21*(-1)**a, .85+.20*(-1)**(a//2), .30), .025, .38, W, C, par=r)
    cyl("TRS_Meja", (1.05, .75, .60), .26, .04, KY(), C, par=r); cyl("TRS_MejaKaki", (1.05, .75, .35), .04, .48, KY(), C, par=r)
    P_ = clay("Porselen", (240, 240, 236), .3); cyl("TRS_Tatakan", (1.05, .72, .63), .085, .012, P_, C, par=r); cyl("TRS_Cangkir", (1.05, .72, .675), .048, .08, P_, C, par=r); tor("TRS_Kuping", (1.105, .72, .675), .024, .007, P_, C, (R(90), 0, 0), r); cyl("TRS_Teh", (1.05, .72, .712), .042, .006, clay("Teh", (150, 72, 26), .2), C, par=r)
    pot("TRS", r, C, -2.0, .95, 1.1); pot("TRSb", r, C, 2.35, 1.15, .9)
    for i in range(26): x = random.uniform(2.9, 7)*random.choice((-1, 1)); y = random.uniform(-3, 4); s = random.uniform(.2, .45); sph(f"TRS_Semak{i}", (x, y, s*.6), (s, s, s*.8), clay(f"SemakT{i % 3}", ((74, 128, 70), (92, 146, 76), (60, 110, 66))[i % 3], .85), C, r, 14)
    o = box("TRS_PapanAtap", (0, .35, 2.90), (5.6, 2.7, .05), clay("PapanAtap", (150, 104, 70), .8), C, r, 0, (R(9), 0, 0)); d = plane("TRS_LangitDepan", (0, -16, 6), 70, 34, langit("TRS", r, C), C, r); d.visible_shadow = False
    for i in range(14): x = -13+i*2; sph(f"TRS_BukitDepan{i}", (x, -12.5, .4), (1.7, 1.2, 1.3+.5*(i % 3)), clay("BukitT", (104, 150, 92), .9), C, r, 16)
    s = lamp("TRS_Matahari", "SUN", (0, 0, 5), (-1.4, 2.4, 0), 3.2, (1, .93, .80), .06, C, r); drv(s.data, "energy", r, ".4+2.8*siang"); cahaya("TRS", r, C, (1.6, -2.8, 2.2), 70, isi=45)
    lib_nisan.save("SET_Teras.blend")
def makam():
    C, r = aset("SET_Makam", "MKMS", malam=(0, "0 = siang, 1 = malam"), timbun1=(1, "1 = makam MERTUA (1) sudah ditutup gundukan"), nisan1=(1, "nisan MERTUA (1)"), lubang2=(1, "1 = lubang kosong MERTUA (2) terlihat"))
    random.seed(6); q = .15; X = range(-60, 61); Y = range(-40, 90); lub = lambda x, y: (-9 <= x < -3 or 3 <= x < 9) and -7 <= y < 7
    z = lambda x, y: 0 if abs(x) < 14 and abs(y) < 12 else .07*noise.noise(V((x*.09, y*.09, 2)))
    id_ = {(x, y): i for i, (x, y) in enumerate((x, y) for y in Y for x in X)}
    RP = stone("RumputMakam", (104, 142, 74), (74, 108, 54), .95, .9, 3); T = stone("Tanah", (118, 82, 56), (72, 48, 34), .95, 1., 9); D = stone("TanahDalam", (74, 50, 35), (42, 28, 21), 1., 1., 7)
    mesh("MKM_Lahan", [(x*q, y*q, z(x, y)) for y in Y for x in X], [(id_[x, y], id_[x+1, y], id_[x+1, y+1], id_[x, y+1]) for y in Y[:-1] for x in X[:-1] if not lub(x, y)], RP, C, r)
    for k, cx in ((1, -.9), (2, .9)):
        for n, l, s in (("K", (cx-.5, 0, -.62), (.1, 2.3, 1.25)), ("N", (cx+.5, 0, -.62), (.1, 2.3, 1.25)), ("B", (cx, 1.1, -.62), (1.1, .1, 1.25)), ("D", (cx, -1.1, -.62), (1.1, .1, 1.25)), ("A", (cx, 0, -1.25), (1.1, 2.3, .1))): box(f"MKM_L{k}{n}", l, s, D, C, r, 0)
        for i in range(44):
            a = i/44*math.tau; ca, sa = math.cos(a), math.sin(a); f = 1/max(abs(ca)/.52, abs(sa)/1.13); s = random.uniform(.07, .12); sph(f"MKM_Bibir{k}_{i}", (cx+ca*f, sa*f, .0), (s, s, s*.6), T, C, r, 12)
        N = stone(f"NisanM{k}", (190, 192, 198), (138, 140, 148), .85, .4, 8); h = sub(f"MKM_NisanSub{k}", C, (0, 0, 0), r)
        box(f"MKM_Nisan{k}", (cx, 1.36, .42), (.66, .13, .84), N, C, h, .03); cyl(f"MKM_Kubah{k}", (cx, 1.36, .84), .33, .13, N, C, (R(90), 0, 0), h, 40); box(f"MKM_AlasN{k}", (cx, 1.36, .04), (.80, .28, .10), N, C, h); plane(f"MKM_Teks{k}", (cx, 1.29, .68), .56, .28, img_mat(f"TeksM{k}", f"nisan_mertua{k}.png", rough=.9, alpha=True), C, h)
        if k == 1:
            for o in h.children: show_if(o, r, "nisan1>.5")
    g = [sph(f"MKM_Gunduk{i}", (-.9+random.uniform(-.22, .22), -.85+i*.17, .02), (.42, .26, .24), T, C, r, 16) for i in range(11)]
    P_ = [clay("KelopakM", (206, 40, 60), .7), clay("KelopakW", (246, 240, 230), .7), clay("KelopakK", (240, 190, 60), .7)]
    for i in range(70): x, y = random.uniform(-.30, .30), random.uniform(-.95, .95); g.append(sph(f"MKM_Kelopak{i}", (-.9+x, y, .262-.9*x*x), (.030, .022, .008), P_[i % 3], C, r, 8))
    for o in g: show_if(o, r, "timbun1>.5")
    s = mesh("MKM_Sumbat2", [(.3, -1.2, .012), (1.5, -1.2, .012), (1.5, 1.2, .012), (.3, 1.2, .012)], [(0, 1, 2, 3)], RP, C, r, smooth=False); show_if(s, r, "lubang2<.5")
    for o in list(C.objects):
        if o.name.startswith("MKM_Bibir2"): show_if(o, r, "lubang2>.5")
        if o.parent and o.parent.name == "MKM_NisanSub2": show_if(o, r, "lubang2>.5")
    for i in range(9): a = random.random()*6.28; b = random.random()**.5*.45; sph(f"MKM_Tumpuk{i}", (2.15+b*math.cos(a), .1+b*math.sin(a)*1.4, .02+.3*(1-b*2)), (.24, .26, .18), T, C, r, 14)
    for i in range(20):
        x, y = -5.4+(i % 5)*2.7+random.uniform(-.2, .2), 3.6+(i//5)*2.3; N = bpy.data.materials["NisanM1"]; h = random.uniform(.5, .75); box(f"MKM_Jauh{i}", (x, y, h/2), (.46, .12, h), N, C, r, .03); cyl(f"MKM_JauhK{i}", (x, y, h), .23, .12, N, C, (R(90), 0, 0), r); sph(f"MKM_JauhG{i}", (x, y-.75, 0), (.34, .70, .15), T, C, r, 14)
    K = stone("BatangKamboja", (150, 134, 116), (116, 100, 86), .9, .8, 8); F, B_ = clay("DaunKamboja", (72, 122, 62), .7), clay("BungaKamboja", (250, 244, 220), .6)
    for t, (x, y) in enumerate(((-3.3, 2.6), (3.5, 3.0))):
        curve(f"MKM_Pohon{t}", [(x, y, -.1), (x+.1, y, .8), (x-.05, y, 1.5)], .13, K, C, r)
        for k in range(6):
            a = k*1.05+t; e = (x+1.05*math.cos(a), y+.8*math.sin(a), 2.5+.2*(k % 2)); curve(f"MKM_Dahan{t}{k}", [(x-.05, y, 1.45), (x+.5*math.cos(a), y+.4*math.sin(a), 2.0), e], .055, K, C, r)
            for j in range(7): b = j*.9; o = sph(f"MKM_Daun{t}{k}{j}", (e[0]+.24*math.cos(b), e[1]+.24*math.sin(b), e[2]+.05), (.26, .085, .018), F, C, r, 12); o.rotation_euler = (0, R(-18), b)
            for j in range(4): sph(f"MKM_BungaK{t}{k}{j}", (e[0]+.09*math.cos(j*1.6), e[1]+.09*math.sin(j*1.6), e[2]+.13), (.05, .05, .03), B_, C, r, 10)
    m = langit("MKM", r, C, 13.6, (166, 190, 208)); drv(bsdf(m).inputs["Emission Strength"], "default_value", r, ".62-.60*malam")
    s = lamp("MKM_Matahari", "SUN", (0, 0, 5), (1.6, 2.2, 0), 2.6, (1, .95, .88), .12, C, r); drv(s.data, "energy", r, "2.4-2.1*malam")
    a = lamp("MKM_Bulan", "AREA", (-2.6, 3.4, 4.2), (0, 0, .5), 0, (.50, .66, 1), 2., C, r); drv(a.data, "energy", r, "420*malam"); a = lamp("MKM_Lentera", "POINT", (.05, -.9, 1.1), None, 0, (1, .70, .38), .12, C, r); drv(a.data, "energy", r, "42*malam")
    a = lamp("MKM_Isi", "AREA", (1.8, -3.6, 2.6), (0, 0, .7), 80, (.75, .84, 1), 2.6, C, r); drv(a.data, "energy", r, "80-25*malam"); lib_nisan.save("SET_Makam.blend")
def kamar():
    C, r = aset("SET_Kamar", "KMR", malam=(0, "0 = kamar Ayah siang, 1 = kamar tidur malam"), pintu=(0, "pintu belakang terbuka (tukang katering)"), infus=(1, "tiang infus dan kalender (hanya adegan Ayah)"))
    ruang("KMR", r, C, 4.6, 4.0, 2.9, (196, 212, 214), (112, 142, 158), ((206, 186, 156), (196, 176, 146)), (150, 132, 110), (240, 236, 222)); dinding_pintu("KMR", r, C, 4.6, 4.0, 2.9, 1.15)
    box("KMR_Lorong", (1.15, 3.6, 1.3), (3, .1, 2.6), clay("LorongKrem", (244, 214, 160), .8), C, r, 0); box("KMR_LorongLantai", (1.15, 2.85, -.05), (3, 1.6, .1), clay("LorongLantai", (170, 130, 92), .7), C, r, 0)
    L = lamp("KMR_LampuLorong", "AREA", (1.15, 2.6, 2.6), (1.15, 2.7, 0), 60, (1, .82, .58), .7, C, r); drv(L.data, "energy", r, "60*pintu")
    K = KY(); S_, B_ = clay("Seprai", (238, 232, 218), .9), clay("Selimut", (92, 126, 168), .9)
    box("KMR_Ranjang", (-.95, .75, .24), (1.5, 2.2, .24), K, C, r); box("KMR_Kasur", (-.95, .72, .45), (1.42, 2.1, .24), S_, C, r, .07); box("KMR_Kepala", (-.95, 1.86, .72), (1.56, .09, 1.05), K, C, r, .04); box("KMR_BantalR", (-.95, 1.48, .64), (.86, .44, .17), clay("BantalPutih", (246, 244, 238), .9), C, r, .07)
    nx, ny = 26, 22; mesh("KMR_Selimut", [(-.95+(i/nx-.5)*1.60, -.38+j/ny*1.35, (.625+.018*math.sin(i*.9+j*.5)+.02*math.sin(j*.8)) if .06 < i/nx < .94 and j > 1 else .30) for j in range(ny+1) for i in range(nx+1)], [(j*(nx+1)+i, j*(nx+1)+i+1, (j+1)*(nx+1)+i+1, (j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)], B_, C, r)
    box("KMR_Nakas", (.12, 1.62, .28), (.46, .42, .56), K, C, r); cyl("KMR_LampuKaki", (.12, 1.64, .68), .022, .24, besi(), C, par=r); H = clay("KapNakas", (255, 214, 150), .6, emit=1); cyl("KMR_Kap", (.12, 1.64, .86), .12, .18, H, C, par=r); drv(bsdf(H).inputs["Emission Strength"], "default_value", r, ".35+1.4*malam")
    L = lamp("KMR_LampuNakas", "POINT", (.12, 1.42, .92), None, 8, (1, .72, .42), .1, C, r); drv(L.data, "energy", r, "4+10*malam")
    k = plane("KMR_Kalender", (.12, 1.985, 1.72), .56, .69, img_mat("Kalender", "kalender.png", rough=.9), C, r)
    I = [cyl("KMR_InfusTiang", (-1.98, 1.25, .95), .014, 1.9, besi(), C, par=r), cyl("KMR_InfusLengan", (-1.90, 1.25, 1.88), .010, .22, besi(), C, (0, R(90), 0), r), box("KMR_InfusKantong", (-1.80, 1.25, 1.70), (.13, .05, .22), trans("Infus", (190, 226, 240), .65), C, r, .02), curve("KMR_InfusSelang", [(-1.80, 1.25, 1.58), (-1.78, 1.2, 1.1), (-1.5, 1.0, .85), (-1.25, .9, .75)], .006, clay("Selang", (226, 236, 240), .3), C, r), cyl("KMR_InfusAlas", (-1.98, 1.25, .02), .17, .03, besi(), C, par=r)]
    for o in (k, *I): show_if(o, r, "infus>.5")
    plafon("KMR", r, C, 4.6, 4.0, 2.9); cahaya("KMR", r, C, e=175, isi=60, key="1-.88*malam"); a = lamp("KMR_Bulan", "AREA", (-2.0, -1.0, 2.6), (-.6, .9, .6), 0, (.42, .58, 1), 1.2, C, r); drv(a.data, "energy", r, "55*malam"); lib_nisan.save("SET_Kamar.blend")
def ambang():
    C, r = aset("SET_Ambang", "AMB", pintu=(0, "0 = pintu tertutup, 1 = pelaminan terlihat")); ruang("AMB", r, C, 4.4, 3.4, 2.9, (236, 206, 150), (150, 74, 62), ((214, 196, 168), (206, 186, 156)), (150, 132, 110), (244, 232, 206)); dinding_pintu("AMB", r, C, 4.4, 3.4, 2.9, 0, 1.25, 2.25, (120, 74, 48))
    G, M, W = clay("EmasPelaminan", (232, 182, 78), .35, metal=.6), clay("KainPelaminan", (176, 34, 52), .85), clay("KainPutihP", (250, 240, 224), .85)
    box("AMB_LantaiLuar", (0, 4.2, -.05), (6, 5, .1), clay("KarpetMerah", (172, 40, 46), .95), C, r, 0); box("AMB_Panggung", (0, 5.0, .16), (4.6, 1.8, .32), W, C, r); kain("AMB", "Tirai", r, C, 5.9, -2.6, 2.6, 3.6, .3, W, 14, .06, "x"); kain("AMB", "TiraiMerah", r, C, 5.78, -1.1, 1.1, 3.5, .3, M, 7, .05, "x")
    for x in (-.32, .32): box(f"AMB_Kursi{x}", (x, 5.1, .62), (.58, .56, .42), M, C, r, .05); box(f"AMB_Sandar{x}", (x, 5.38, 1.12), (.58, .12, .85), M, C, r, .06); sph(f"AMB_Mahkota{x}", (x, 5.36, 1.62), (.13, .05, .12), G, C, r)
    for x in (-1.45, 1.45): cyl(f"AMB_Tiang{x}", (x, 5.0, 1.45), .07, 2.3, G, C, par=r); [sph(f"AMB_Bunga{x}{i}", (x+.17*math.cos(i*2.4), 4.98+.14*math.sin(i*2.4), 2.55+.03*(i % 5)), (.09, .09, .08), (M, W, clay("MawarP", (244, 170, 186), .6))[i % 3], C, r, 12) for i in range(18)]
    curve("AMB_Lengkung", [(-1.45, 5.0, 2.6), (-.8, 5.0, 3.25), (.8, 5.0, 3.25), (1.45, 5.0, 2.6)], .06, G, C, r)
    N = clay("LampuPesta", (255, 210, 120), .4, emit=5)
    for i in range(19): u = i/18; sph(f"AMB_LampuP{i}", (-1.6+3.2*u, 4.6, 2.75-.45*math.sin(math.pi*u)), (.035,)*3, N, C, r, 10)
    L = lamp("AMB_CahayaPesta", "AREA", (0, 3.2, 3.0), (0, 5.0, 1.0), 170, (1, .82, .55), 1.6, C, r); drv(L.data, "energy", r, "20+150*pintu"); L = lamp("AMB_Tembus", "AREA", (0, 3.0, 1.9), (0, .6, .2), 0, (1, .80, .52), 1.1, C, r); drv(L.data, "energy", r, "70*pintu"); plafon("AMB", r, C, 4.4, 3.4, 2.9); cahaya("AMB", r, C, e=150, isi=55); lib_nisan.save("SET_Ambang.blend")
def dapur():
    C, r = aset("SET_DapurKanibul", "DPR", buka=(0, "pintu kulkas terbuka, lampu dalam menyala"), dalam=(0, "1 = kamera dari dalam kulkas (punggung kulkas dan dinding belakang hilang)"))
    ruang("DPR", r, C, 4.6, 3.8, 2.9, (232, 206, 170), (142, 62, 56), ((226, 220, 208), (92, 84, 82)), (120, 108, 100), (240, 228, 206)); K, P_ = KY(), clay("KabinetMerah", (158, 56, 48), .6)
    box("DPR_Kabinet", (-1.25, 1.55, .43), (1.9, .60, .86), P_, C, r); box("DPR_MejaAtas", (-1.25, 1.52, .885), (1.98, .68, .05), K, C, r)
    for i in range(3): box(f"DPR_Laci{i}", (-1.86+i*.61, 1.24, .45), (.54, .02, .70), clay("PintuMerah", (138, 44, 40), .6), C, r); sph(f"DPR_Knp{i}", (-1.66+i*.61, 1.22, .64), (.02,)*3, besi(), C, r, 12)
    cyl("DPR_RelAlat", (-1.25, 1.80, 1.78), .012, 1.7, besi(), C, (0, R(90), 0), r)
    for i in range(6): x = -1.95+i*.28; cyl(f"DPR_Alat{i}", (x, 1.78, 1.56), .010, .36, besi(), C, par=r); sph(f"DPR_AlatU{i}", (x, 1.77, 1.35), ((.07, .02, .07), (.05, .02, .09), (.08, .03, .05))[i % 3], besi(), C, r, 16)
    A = clay("PanciAlum", (188, 192, 200), .3, metal=.8); cyl("DPR_Panci", (-1.75, 1.5, 1.04), .17, .26, A, C, par=r); cyl("DPR_PanciT", (-1.75, 1.5, 1.18), .175, .02, A, C, par=r); box("DPR_Radio", (-.72, 1.55, 1.02), (.40, .16, .22), clay("Radio", (206, 150, 70), .5), C, r, .03); cyl("DPR_RadioS", (-.80, 1.465, 1.02), .07, .012, clay("SpeakerR", (50, 42, 40), .8), C, (R(90), 0, 0), r)
    plane("DPR_Poster", (.12, 1.885, 1.78), .72, .954, img_mat("PosterBagian", "poster_bagian.png", rough=.9), C, r); show_if(bpy.data.objects["DPR_Poster"], r, "dalam<.5")
    W, I = clay("KulkasMint", (138, 190, 178), .35), clay("KulkasDalam", (236, 242, 244), .5); x, y = 1.25, 1.42
    for n, l, s in (("K", (x-.43, y, 1.0), (.06, .68, 1.94)), ("N", (x+.43, y, 1.0), (.06, .68, 1.94)), ("A", (x, y, 1.95), (.92, .68, .06)), ("B", (x, y, .06), (.92, .68, .10))): box(f"DPR_Kulkas{n}", l, s, W, C, r, .015)
    b = box("DPR_KulkasPunggung", (x, y+.32, 1.0), (.84, .04, 1.86), I, C, r, 0); show_if(b, r, "dalam<.5")
    for o in list(C.objects):
        if o.name.startswith("DPR_Belakang") or o.name.startswith("DPR_Pilar"): show_if(o, r, "dalam<.5")
    for z in (.40, .80): box(f"DPR_RakK{z}", (x, y, z), (.82, .56, .015), trans(f"KacaRak{z}", (200, 230, 236), .45), C, r, 0)
    p = sub("DPR_KulkasPintu", C, (x+.45, y-.36, 0), r); box("DPR_KulkasDaun", (x, y-.39, 1.0), (.92, .08, 1.96), W, C, p, .03); box("DPR_KulkasGagang", (x-.36, y-.46, 1.15), (.035, .05, .46), besi(), C, p, .012)
    for q in (-1, 1): o = sph(f"DPR_Hati{q}", (x+.05+q*.035, y-.435, 1.50), (.055, .014, .055), clay("MagnetHati", (214, 36, 60), .5), C, p, 16)
    o = box("DPR_HatiB", (x+.05, y-.435, 1.462), (.078, .024, .078), clay("MagnetHati", (214, 36, 60), .5), C, p, .01, (0, R(45), 0)); gerak(p, r, "rotation_euler", 2, "1.9*buka")
    Kt = clay("KotakPlastik", (96, 160, 204), .35); Tp = clay("TutupKotak", (232, 92, 72), .4)
    for i, h in enumerate(("paha", "lengan", "pipi", "betis")):
        cx, cz = x-.20+(i % 2)*.40, (.415, .815)[1-i//2]; box(f"DPR_Kotak{h}", (cx, y-.05, cz+.10), (.36, .40, .18), Kt, C, r, .03); box(f"DPR_KotakT{h}", (cx, y-.05, cz+.205), (.38, .42, .035), Tp, C, r, .012)
        plane(f"DPR_Label{h}", (cx, y-.257, cz+.10), .31, .155, img_mat(f"Label{h}", f"kotak_{h}.png", rough=.9), C, r); plane(f"DPR_LabelB{h}", (cx, y+.157, cz+.10), .31, .155, bpy.data.materials[f"Label{h}"], C, r, (R(90), 0, R(180)))
    J, JT = clay("JepitKuning", (250, 200, 40), .5), clay("JepitTengah", (220, 100, 30), .5)
    for k in range(5): sph(f"DPR_Jepit{k}", (x-.20+.032*math.cos(k*1.257), y-.17+.032*math.sin(k*1.257), 1.055), (.030, .030, .016), J, C, r, 14)
    sph("DPR_JepitT", (x-.20, y-.17, 1.066), (.017, .017, .012), JT, C, r, 12); L = lamp("DPR_LampuKulkas", "AREA", (x, y-.05, 1.90), (x, y-.1, 0), 0, (.80, .92, 1), .5, C, r); drv(L.data, "energy", r, "16*buka"); L = lamp("DPR_PantulKulkas", "AREA", (x, y+.28, 1.75), (x, -.4, 1.0), 0, (.86, .94, 1), .5, C, r); drv(L.data, "energy", r, "34*buka"); plafon("DPR", r, C, 4.6, 3.8, 2.9); w = box("DPR_DindingDepan", (0, -2.1, 1.45), (4.8, .1, 2.9), bpy.data.objects["DPR_KiriAtas"].data.materials[0], C, r, 0); w.visible_shadow = False; show_if(w, r, "dalam>.5"); cahaya("DPR", r, C, e=165, c=(1, .86, .68), isi=50)
    lib_nisan.save("SET_DapurKanibul.blend")
def restoran():
    C, r = aset("SET_Restoran", "RST", buka=(0, "tutup panci terangkat, kacamata merah terlihat"), didih=(0, "gelembung kuah 0..1"))
    ruang("RST", r, C, 5.0, 4.0, 3.0, (150, 48, 44), (84, 40, 34), ((206, 176, 136), (196, 166, 126)), (120, 92, 70), (232, 184, 84)); K = KY(); plane("RST_Papan", (0, 1.92, 2.52), 2.5, .82, img_mat("PapanResto", "papan_resto.png"), C, r); box("RST_PapanB", (0, 1.96, 2.52), (2.6, .05, .90), K, C, r)
    U = [img_mat(f"Ulasan{a}", f"ulasan5{a}.png", rough=.9) for a in "abc"]
    for i in range(10): x, z = -1.72+(i % 5)*.86, 1.80-(i//5)*.60; box(f"RST_Kartu{i}", (x, 1.965, z), (.80, .02, .54), clay("BingkaiKartu", (224, 176, 84), .5), C, r, .01); plane(f"RST_KartuG{i}", (x, 1.945, z), .74, .486, U[i % 3], C, r, (R(90), R((-3, 2, -1, 3)[i % 4]), 0))
    P_ = clay("Porselen", (240, 240, 236), .3)
    for q, (x, y) in enumerate(((-1.55, .35), (1.6, .2))):
        cyl(f"RST_Meja{q}", (x, y, .74), .48, .05, clay("TaplakM", (222, 206, 172), .9), C, par=r, seg=40); cyl(f"RST_MejaK{q}", (x, y, .37), .06, .72, K, C, par=r); cyl(f"RST_Piring{q}", (x, y-.12, .775), .17, .015, P_, C, par=r); tor(f"RST_PiringT{q}", (x, y-.12, .785), .16, .014, P_, C, par=r); cyl(f"RST_Gelas{q}", (x+.25, y+.05, .84), .045, .15, trans(f"Gelas{q}", (210, 232, 240), .45), C, par=r)
    cyl("RST_Tungku", (0, .55, .30), .44, .60, stone("BataTungku", (150, 84, 64), (116, 60, 48), .9, .8, 7), C, par=r, seg=40); A = clay("PanciBesar", (92, 98, 110), .35, metal=.7); n = 48; prof = [(.02, .62), (.40, .62), (.46, .70), (.47, 1.02), (.50, 1.05), (.47, 1.055), (.44, 1.02), (.42, .72), (.02, .68)]
    mesh("RST_Panci", [(a*math.cos(i/n*math.tau), .55+a*math.sin(i/n*math.tau), z) for a, z in prof for i in range(n)], [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(len(prof)-1) for i in range(n)], A, C, r)
    for q in (-1, 1): tor(f"RST_Kuping{q}", (q*.53, .55, .92), .07, .018, A, C, (R(90), 0, 0), r)
    KU = stone("Kuah", (206, 122, 44), (178, 92, 30), .18, .3, 5); cyl("RST_Kuah", (0, .55, .96), .435, .02, KU, C, par=r, seg=48)
    random.seed(9)
    for i in range(22): a, q = i*2.4, .40*math.sqrt(random.uniform(.25, 1)); w = ((236, 122, 40), (116, 168, 74), (240, 224, 180))[i % 3]; cyl(f"RST_Sayur{i}", (q*math.cos(a), .55+q*math.sin(a), .975), .032, .016, clay(f"Sayur{i % 3}", w, .5), C, (random.uniform(-.3, .3), random.uniform(-.3, .3), 0), r, 16)
    for i in range(9): a, q = i*2.1+.4, .34*((i*.37) % 1)**.5; o = sph(f"RST_Gelembung{i}", (q*math.cos(a), .55+q*math.sin(a), .968), (.03+.012*(i % 3),)*3, KU, C, r, 14); [drv(o, "scale", r, f"(.030+{.012*(i % 3):.3f})*max(.01,didih)*(.6+.4*sin(frame*.21+{i}))", k) for k in range(3)]
    TL = clay("Tulang", (246, 238, 216), .55)
    for k, (tx, ty, a) in enumerate(((-.17, .75, 25), (.20, .33, -35))):
        e = sub(f"RST_Tulang{k}", C, (tx, ty, .995), r); cyl(f"RST_TulangB{k}", (tx, ty, .995), .024, .20, TL, C, (0, R(90), 0), e)
        for u in (-1, 1):
            for w in (-1, 1): sph(f"RST_TulangU{k}{u}{w}", (tx+u*.105, ty+w*.024, .995), (.032,)*3, TL, C, e, 14)
        e.rotation_euler = (0, R(-10), R(a))
    M = clay("KacamataMerah", (226, 20, 30), .3)
    for q in (-1, 1): tor(f"RST_Kacamata{q}", (q*.105, .50, .995), .078, .015, M, C, (R(12), 0, 0), r); curve(f"RST_Gagang{q}", [(q*.182, .50, .998), (q*.20, .60, 1.0), (q*.18, .72, .985)], .010, M, C, r)
    curve("RST_Jembatan", [(-.030, .50, 1.0), (0, .49, 1.012), (.030, .50, 1.0)], .012, M, C, r); p = sub("RST_TutupSub", C, (0, .55, 1.05), r); sph("RST_Tutup", (0, .55, 1.05), (.475, .475, .12), A, C, p, 40); sph("RST_TutupKnp", (0, .55, 1.19), (.05, .05, .045), clay("KnpHitam", (36, 32, 34), .4), C, p)
    gerak(p, r, "location", 2, "1.05+.55*buka"); gerak(p, r, "location", 0, ".62*buka"); gerak(p, r, "rotation_euler", 1, "-.9*buka")
    for x in (-1.4, 1.4): cyl(f"RST_KabelL{x}", (x, .5, 2.75), .006, .5, besi(), C, par=r); N = clay("LampionR", (255, 170, 80), .6, emit=2.2); sph(f"RST_Lampion{x}", (x, .5, 2.40), (.17, .17, .20), N, C, r)
    L = lamp("RST_CahayaPanci", "SPOT", (0, -.1, 2.7), (0, .55, .9), 90, (1, .80, .52), .2, C, r); L.data.spot_size = R(55); plafon("RST", r, C, 5.0, 4.0, 3.0, (120, 60, 50)); cahaya("RST", r, C, e=170, c=(1, .84, .62), isi=60); lib_nisan.save("SET_Restoran.blend")
for a in sys.argv[sys.argv.index("--")+1:]: start(); globals()[a]()
