"""SET_Rumah (ruang tengah/makan) dan SET_Hutan: blender -b --factory-startup -P build_sets.py -- <rumah|hutan>"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from gt_lib import *  # noqa
def rumah():
    C, r = aset("SET_Rumah", "RUMAH", lampu=(1, "lampu gantung"), malam=(0, "0 = siang Lebaran, 1 = malam"))
    ruang("RMH", r, C, 4.6, 3.8, 2.9, (236, 214, 176), (96, 136, 116), ((214, 196, 168), (206, 186, 156)), (150, 132, 110), (240, 232, 214))
    jendela("RMH", r, C, -1.25, 1.88, 1.75, 1.0, 1.0, (150, 205, 240)); box("RMH_Plafon", (0, 0, 2.95), (4.8, 4.0, .08), clay("PlafonPutih", (232, 226, 212), .8), C, r, 0); m = bsdf(bpy.data.materials["RMH_Langit"]); m.inputs["Base Color"].default_value = (.004, .007, .016, 1); drv(m.inputs["Emission Strength"], "default_value", r, "1.2-1.12*malam")
    G = clay("Gorden", (196, 92, 70), .9)
    for q in (-1, 1): kain("RMH", f"Gorden{q}", r, C, 1.80, -1.25+q*.62-.16, -1.25+q*.62+.16, 2.38, 1.0, G, 4, .03, "x")
    cyl("RMH_GordenRel", (-1.25, 1.80, 2.40), .015, 1.75, clay("Kuningan", (214, 168, 74), .3, metal=.8), C, (0, R(90), 0), r)
    K = stone("KayuRumah", (134, 88, 54), (98, 60, 36), .6, .25, 5); P_ = clay("KabinetKrem", (232, 222, 198), .6)
    box("RMH_Kabinet", (1.45, 1.58, .43), (1.6, .56, .86), P_, C, r); box("RMH_Meja", (1.45, 1.55, .885), (1.68, .64, .05), K, C, r)
    for i in range(3): box(f"RMH_Laci{i}", (.95+i*.5, 1.29, .45), (.44, .02, .70), clay("KabinetPintu", (208, 194, 164), .6), C, r); sph(f"RMH_LaciKenop{i}", (1.10+i*.5, 1.27, .62), (.018, .018, .018), bpy.data.materials["Kuningan"], C, r, 12)
    H = clay("Kompor", (44, 46, 52), .4); box("RMH_Kompor", (1.85, 1.52, .94), (.62, .42, .07), H, C, r); 
    for x in (1.70, 2.0): tor(f"RMH_Tungku{x}", (x, 1.52, .985), .075, .010, H, C, par=r)
    A = clay("PanciAlum", (188, 192, 200), .3, metal=.8); cyl("RMH_Panci", (1.70, 1.52, 1.07), .11, .15, A, C, par=r); cyl("RMH_PanciTutup", (1.70, 1.52, 1.15), .115, .015, A, C, par=r)
    box("RMH_Rak", (1.35, 1.80, 1.72), (1.3, .22, .035), K, C, r)
    for i in range(6): cyl(f"RMH_Stoples{i}", (.82+i*.21, 1.80, 1.82), .065, .16, clay(f"Stoples{i}", ((200, 90, 70), (230, 190, 90), (110, 150, 120), (90, 120, 160), (220, 210, 190), (160, 90, 110))[i], .5), C, par=r); cyl(f"RMH_StoplesT{i}", (.82+i*.21, 1.80, 1.91), .068, .025, K, C, par=r)
    plane("RMH_Jam", (.10, 1.875, 2.20), .42, .42, img_mat("JamM", "jam.png"), C, r); tor("RMH_JamTepi", (.10, 1.87, 2.20), .225, .022, K, C, (R(90), 0, 0), r)
    box("RMH_Karpet", (0, -.25, .008), (2.5, 1.7, .012), stone("KarpetRumah", (166, 74, 62), (140, 56, 50), 1., .5, 24), C, r, .004); pot("RMH", r, C, -2.0, 1.55, 1.1)
    cyl("RMH_Kabel", (0, 0, 2.55), .006, .7, H, C, par=r); mesh("RMH_Kap", [(.10*math.cos(a/32*math.tau), .10*math.sin(a/32*math.tau), 2.28) for a in range(32)]+[(.24*math.cos(a/32*math.tau), .24*math.sin(a/32*math.tau), 2.08) for a in range(32)], [(i, (i+1) % 32, (i+1) % 32+32, i+32) for i in range(32)], clay("KapLampu", (214, 130, 60), .6), C, r)
    N = clay("BohlamRumah", (255, 224, 170), .4, emit=1); sph("RMH_Bohlam", (0, 0, 2.12), (.055, .055, .065), N, C, r); drv(bsdf(N).inputs["Emission Strength"], "default_value", r, "8*lampu")
    L = lamp("RMH_Lampu", "POINT", (0, 0, 2.02), None, 90, (1, .82, .58), .12, C, r); drv(L.data, "energy", r, "90*lampu*(1-.45*malam)")
    L = lamp("RMH_Siang", "AREA", (-.6, -2.4, 2.7), (0, .8, .8), 130, (1, .95, .86), 2.2, C, r); drv(L.data, "energy", r, "130-118*malam")
    L = lamp("RMH_Bulan", "AREA", (-1.25, 1.6, 1.9), (.2, -.8, .5), 0, (.45, .62, 1), .9, C, r); drv(L.data, "energy", r, "22*malam")
    lib_nisan.save("SET_Rumah.blend")
def hutan():
    C, r = aset("SET_Hutan", "HUTAN", bulan=(1, "cahaya bulan"), kabut=(1, "lapisan kabut tipis")); random.seed(11)
    t = lambda x, y: .10*noise.noise(V((x*.5, y*.5, 3)))+.03*noise.noise(V((x*1.8, y*1.8, 7))) if abs(x) > .0 else 0
    n, L_ = 80, 14; vs = [((i/n-.5)*L_, (j/n-.5)*L_+2, t((i/n-.5)*L_, (j/n-.5)*L_+2)) for j in range(n+1) for i in range(n+1)]
    mesh("HTN_Lahan", vs, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(n) for i in range(n)], stone("LantaiHutan", (66, 78, 48), (44, 38, 28), 1., .8, 2.2), C, r)
    K, D = [stone(f"Batang{k}", a, b, .95, 1., 8) for k, (a, b) in enumerate((((74, 58, 48), (42, 32, 28)), ((58, 52, 52), (32, 28, 32))))], [clay(f"DaunGelap{k}", c, .85) for k, c in enumerate(((32, 62, 46), (42, 76, 52), (26, 50, 44)))]
    pos = [(-1.7, .9), (1.8, 1.3), (-2.6, 2.4), (2.7, 2.7), (-1.3, 3.5), (1.2, 3.9), (-3.4, 4.2), (3.5, 4.6), (-.2, 5.2), (-2.1, 5.6), (2.2, 5.9), (.9, 6.9), (-3.0, .1), (3.2, .4), (-1.0, 7.6), (-4.2, 6.6), (4.4, 6.8)]
    for i, (x, y) in enumerate(pos):
        h, q = random.uniform(4.2, 5.6), random.uniform(.13, .22); g = random.uniform(-.25, .25); curve(f"HTN_Batang{i}", [(x, y, -.2), (x+g*.3, y, h*.35), (x-g*.4, y, h*.7), (x+g, y, h)], q, K[i % 2], C, r)
        for k in range(5): a = k*1.257+i; sph(f"HTN_Akar{i}{k}", (x+q*1.25*math.cos(a), y+q*1.25*math.sin(a), .04), (q*.75, q*.75, .15), K[i % 2], C, r, 12)
        for s, z in ((1, .55), (-1, .70)): curve(f"HTN_Dahan{i}{s}", [(x, y, h*z), (x+s*.35, y-.05, h*z+.18), (x+s*.75, y-.1, h*z+.50)], q*.32, K[i % 2], C, r)
        for k in range(6): a = k*1.05+i; sph(f"HTN_Tajuk{i}{k}", (x+g+.62*math.cos(a), y+.5*math.sin(a), h+.12*(k % 3)), (.72, .62, .50), D[(i+k) % 3], C, r, 14)
    for i in range(24): x = random.choice((-1, 1))*random.uniform(1.0, 3.6); y = random.uniform(-.6, 6); [sph(f"HTN_Semak{i}{k}", (x+random.uniform(-.2, .2), y+random.uniform(-.12, .12), .12+.06*k), (.20, .18, .17), D[(i+k) % 3], C, r, 12) for k in range(3)]
    for i in range(9): x, y = random.uniform(-2.2, 2.2), random.uniform(-1.4, 3.5); cyl(f"HTN_JamurB{i}", (x, y, t(x, y)+.03), .014, .08, clay("JamurB", (230, 222, 200), .8), C, par=r); sph(f"HTN_JamurT{i}", (x, y, t(x, y)+.075), (.045, .045, .026), clay("JamurT", (168, 58, 46), .6), C, r, 14)
    for i, y in enumerate((2.0, 4.0, 6.2)): F = trans(f"Kabut{i}", (112, 136, 170), .10, 1., .10); drv(bsdf(F).inputs["Alpha"], "default_value", r, f"{.07+.04*i}*kabut"); o = plane(f"HTN_Kabut{i}", (0, y+.35, 1.1), 14, 2.6, F, C, r); o.visible_shadow = False
    sph("HTN_BulanBola", (-1.6, 15, 8.6), (.9, .9, .9), clay("BulanNyala", (240, 240, 220), .5, emit=2.5), C, r).visible_shadow = False
    s = lamp("HTN_Bulan", "SUN", (0, 0, 6), (.8, -2.2, 0), 2.6, (.55, .70, 1), .05, C, r); drv(s.data, "energy", r, "2.6*bulan")
    a = lamp("HTN_RimBelakang", "AREA", (-1.2, 3.2, 3.2), (0, 0, .9), 300, (.50, .68, 1), 1.6, C, r); drv(a.data, "energy", r, "300*bulan")
    a = lamp("HTN_Isi", "AREA", (1.4, -3.4, 2.4), (0, 0, .9), 85, (.60, .70, 1), 2.4, C, r); drv(a.data, "energy", r, "85*bulan")
    lib_nisan.save("SET_Hutan.blend")
for a in sys.argv[sys.argv.index("--")+1:]: start(); globals()[a]()
