"""Properti langkahi-dulu: blender -b --factory-startup -P build_props.py -- <motor|katering|kubur|kertas|kecil>"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from ld_lib import *  # noqa
def motor():
    C, r = aset("PROP_Motor", "MOTOR", lampu=(1, "lampu depan"), pita=(1, "pita kado"), jalan=(0, "putaran roda")); r.id_properties_ui("jalan").update(max=1000., soft_max=1000.)
    A, H, K, B_ = clay("BodiMotor", (24, 128, 148), .25, coat=.6), clay("PlastikHitam", (34, 34, 38), .5), clay("BanKaret", (24, 24, 26), .85), clay("KromMotor", (200, 204, 210), .2, metal=.9)
    for n, y in (("D", -.66), ("B", .62)):
        s = sub(f"MTR_Roda{n}", C, (0, y, .27), r); tor(f"MTR_Ban{n}", (0, y, .27), .205, .068, K, C, (0, R(90), 0), s); cyl(f"MTR_Velg{n}", (0, y, .27), .085, .10, B_, C, (0, R(90), 0), s)
        for k in range(5): a = k*1.257; cyl(f"MTR_Jari{n}{k}", (0, y+.09*math.cos(a), .27+.09*math.sin(a)), .018, .15, B_, C, (R(90)-a, 0, 0), s, 12)
        gerak(s, r, "rotation_euler", 0, "jalan")
    sph("MTR_Spakbor", (0, -.66, .46), (.095, .27, .10), A, C, r); [curve(f"MTR_Garpu{q}", [(q*.085, -.66, .27), (q*.09, -.60, .55), (q*.06, -.50, .82)], .024, B_, C, r) for q in (-1, 1)]
    sph("MTR_Tameng", (0, -.50, .72), (.235, .11, .36), A, C, r, 40); sph("MTR_TamengD", (0, -.42, .66), (.20, .10, .31), H, C, r, 32); box("MTR_Pijakan", (0, -.12, .335), (.34, .56, .09), H, C, r, .035); sph("MTR_Belakang", (0, .42, .60), (.185, .50, .19), A, C, r, 40); sph("MTR_Jok", (0, .34, .785), (.155, .46, .075), H, C, r, 32); sph("MTR_Stop", (0, .915, .66), (.10, .035, .045), clay("LampuStop", (226, 30, 30), .3), C, r)
    cyl("MTR_Leher", (0, -.44, .98), .035, .20, H, C, (R(18), 0, 0), r); sph("MTR_Batok", (0, -.475, 1.055), (.165, .11, .095), A, C, r, 32); cyl("MTR_Setang", (0, -.40, 1.09), .018, .66, B_, C, (0, R(90), 0), r)
    for q in (-1, 1): cyl(f"MTR_Grip{q}", (q*.30, -.40, 1.09), .027, .13, H, C, (0, R(90), 0), r); curve(f"MTR_SpionT{q}", [(q*.20, -.40, 1.10), (q*.25, -.41, 1.24), (q*.29, -.41, 1.32)], .008, H, C, r); sph(f"MTR_Spion{q}", (q*.30, -.41, 1.37), (.065, .018, .048), H, C, r)
    N = clay("LampuMotor", (255, 244, 214), .3, emit=1); sph("MTR_Lampu", (0, -.572, 1.05), (.080, .028, .058), N, C, r); drv(bsdf(N).inputs["Emission Strength"], "default_value", r, ".3+14*lampu"); L = lamp("MTR_Sorot", "SPOT", (0, -.62, 1.05), (0, -4, .9), 0, (1, .94, .80), .06, C, r); L.data.spot_size = R(48); drv(L.data, "energy", r, "320*lampu")
    P_ = clay("PitaKado", (214, 26, 44), .4); g = [tor(f"MTR_PitaL{q}", (q*.105, -.625, .83), .078, .026, P_, C, (R(90), R(q*24), 0), r) for q in (-1, 1)]+[sph("MTR_PitaT", (0, -.635, .83), (.045, .035, .045), P_, C, r)]+[box(f"MTR_PitaE{q}", (q*.065, -.612, .69), (.055, .016, .24), P_, C, r, .006, (0, R(q*-16), 0)) for q in (-1, 1)]
    for o in g: show_if(o, r, "pita>.5")
    lib_nisan.save("PROP_Motor.blend")
def katering():
    C, r = aset("PROP_Katering", "KTR"); B_, G, L = clay("KotakNasi", (246, 240, 224), .85), clay("GarisKotak", (226, 100, 34), .8), img_mat("LabelNasi", "label_nasi.png", rough=.9)
    for x in range(3):
        for z in range(5-(x == 2)): X, Z = (x-1)*.40, .10+z*.17; o = box(f"KTR_Kotak{x}{z}", (X, 0, Z), (.37, .34, .155), B_, C, r, .015); o.rotation_euler[2] = R((x*7+z*11) % 7-3); box(f"KTR_Garis{x}{z}", (X, 0, Z+.06), (.374, .344, .018), G, C, r, 0).rotation_euler[2] = o.rotation_euler[2]
    for x in range(3): plane(f"KTR_Label{x}", ((x-1)*.40, -.182, .78 if x < 2 else .61), .235, .141, L, C, r)
    C, r = aset("PROP_KotakSatu", "KTS"); box("KTS_Kotak", (0, 0, .08), (.37, .34, .155), B_, C, r, .015); box("KTS_Garis", (0, 0, .15), (.374, .344, .018), G, C, r, 0); plane("KTS_Label", (0, -.176, .08), .235, .141, L, C, r); plane("KTS_LabelAtas", (0, 0, .163), .34, .204, L, C, r, (0, 0, 0)); lib_nisan.save("PROP_Katering.blend")
def kubur():
    C, r = aset("PROP_Peti", "PETI", tutup=(1, "1 = tutup peti rapat, 0 = tutup di samping")); K, D = KY(), clay("SatinPeti", (240, 230, 214), .8)
    for n, l, s in (("K", (-.36, 0, .22), (.05, 2.0, .44)), ("N", (.36, 0, .22), (.05, 2.0, .44)), ("B", (0, .98, .22), (.72, .05, .44)), ("D", (0, -.98, .22), (.72, .05, .44)), ("A", (0, 0, .03), (.72, 1.96, .06))): box(f"PETI_{n}", l, s, K, C, r, .012)
    box("PETI_Kasur", (0, 0, .10), (.64, 1.88, .10), D, C, r, .04); box("PETI_Bantal", (0, .74, .19), (.48, .30, .11), D, C, r, .05); [cyl(f"PETI_Gagang{q}{y}", (q*.405, y, .26), .016, .24, clay("Kuningan", (214, 168, 74), .3, metal=.8), C, (R(90), 0, 0), r) for q in (-1, 1) for y in (-.5, .5)]
    p = sub("PETI_TutupSub", C, (0, 0, 0), r); box("PETI_Tutup", (0, 0, .475), (.80, 2.06, .07), K, C, p, .02); box("PETI_TutupAtas", (0, 0, .52), (.52, 1.74, .05), K, C, p, .02); gerak(p, r, "location", 0, "1.02*(1-tutup)"); gerak(p, r, "location", 2, "-.30*(1-tutup)"); gerak(p, r, "rotation_euler", 1, ".22*(1-tutup)")
    for P, y in (("SKP", False), ("SKPR", True)): C, r = aset(f"PROP_Sekop{'Penyok' if y else ''}", P); sekop(P, C, r, y)
    C, r = aset("PROP_Jenazah", "JNZ"); n, m = 40, 14; prof = [(0, .02), (.05, .10), (.13, .135), (.20, .12), (.25, .095), (.33, .17), (.48, .185), (.60, .165), (.75, .13), (.90, .10), (.955, .15), (1., .03)]
    def h(u):
        for (a, x), (b, y) in zip(prof, prof[1:]):
            if u <= b: t = (u-a)/(b-a); t = t*t*(3-2*t); return x+(y-x)*t
        return .02
    vs, uv = [], []
    for i in range(n+1):
        for j in range(m+1): u, w = i/n, j/m*2-1; vs.append(((u-.5)*1.72, w*.36, .015+2*h(u)*max(0, 1-(abs(w)/.72)**2.6) if abs(w) < .72 else .015+.006*math.sin(i*1.3))); uv.append((u*4, j/m*1.7))
    B_ = img_mat("KainBatik", "batik.png", rough=.95)
    for q in B_.node_tree.nodes:
        if q.type == "TEX_IMAGE": q.extension = "REPEAT"
    o = mesh("JNZ_Kain", vs, [(i*(m+1)+j, (i+1)*(m+1)+j, (i+1)*(m+1)+j+1, i*(m+1)+j+1) for i in range(n) for j in range(m)], B_, C, r, uvs=uv); s = o.modifiers.new("s", "SUBSURF"); s.levels = s.render_levels = 1; o.modifiers.new("t", "SOLIDIFY").thickness = .01; lib_nisan.save("PROP_Kubur.blend")
def lembar(nama, P, file, w, h, tebal=.004): C, r = aset(nama, P); box(f"{P}_Badan", (0, tebal/2+.001, 0), (w, tebal, h), clay("KertasPolos", (246, 240, 226), .9), C, r, 0); plane(f"{P}_Muka", (0, 0, 0), w, h, img_mat(f"M_{P}", file, rough=.85), C, r); return C, r
def kertas():
    lembar("PROP_Kredit", "KRD", "kredit.png", .24, .30); lembar("PROP_SuratCerai", "SRT", "surat_cerai.png", .21, .29); lembar("PROP_Ulasan1", "ULS", "ulasan1.png", .28, .184); lembar("PROP_Resep", "RSP", "resep.png", .42, .28, .03)
    for n in ("cerai", "mati"):
        P = "KRT"+n[0].upper(); C, r = aset(f"PROP_Kartu_{n}", P, tanda=(0, "cerai: dicoret merah; mati: dicentang hijau")); box(f"{P}_Badan", (0, .006, 0), (.36, .01, .223), clay("KertasPolos", (246, 240, 226), .9), C, r, .004); plane(f"{P}_Muka", (0, 0, 0), .36, .223, img_mat(f"M_{P}", f"kartu_{n}.png", rough=.85), C, r)
        G = clay("CoretMerah", (214, 30, 34), .5) if n == "cerai" else clay("CentangHijau", (34, 160, 84), .5); L = ([[(-.16, -.012, -.09), (.16, -.012, .09)], [(-.16, -.012, .09), (.16, -.012, -.09)]] if n == "cerai" else [[(.06, -.012, .055), (.095, -.012, .02), (.095, -.012, .02), (.165, -.012, .105)]])
        for i, p in enumerate(L): show_if(curve(f"{P}_Tanda{i}", p, .009, G, C, r), r, "tanda>.5")
    C, r = lembar("PROP_FotoMantan", "FTM", "foto_mantan.png", .26, .325); K = clay("Kuningan", (214, 168, 74), .3, metal=.8); [box(f"FTM_V{x}", (x, 0, 0), (.025, .03, .36), K, C, r, .006) for x in (-.14, .14)]; [box(f"FTM_H{z}", (0, 0, z), (.30, .03, .025), K, C, r, .006) for z in (-.172, .172)]
    C, r = aset("PROP_HPTransfer", "HPT", nyala=(1, "layar menyala")); box("HPT_Badan", (0, .008, 0), (.082, .012, .172), clay("BodiHP", (30, 30, 36), .3), C, r, .006); m = img_mat("M_HPT", "hp_transfer.png", emit=1.); plane("HPT_Layar", (0, .0008, 0), .074, .157, m, C, r); drv(bsdf(m).inputs["Emission Strength"], "default_value", r, "nyala"); lib_nisan.save("PROP_Kertas.blend")
def kecil():
    C, r = aset("PROP_Bantal", "BTL"); o = sph("BTL_Badan", (0, 0, 0), (.30, .10, .21), clay("BantalPutih", (246, 244, 238), .9), C, r, 32)
    for v in o.data.vertices: a = math.atan2(v.co.z, v.co.x); k = 1+.22*abs(math.sin(2*a))*(v.co.x**2+v.co.z**2); v.co.x *= k; v.co.z *= k
    for z in (-.10, 0, .10): box(f"BTL_Garis{z}", (0, 0, z), (.40, .207, .012), clay("GarisBantal", (110, 150, 196), .9), C, r, .004)
    C, r = aset("PROP_Sutil", "STL"); cyl("STL_Gagang", (0, 0, .24), .013, .42, KY(), C, par=r); box("STL_Daun", (0, 0, .52), (.12, .010, .15), besi(), C, r, .004)
    for P, n in (("GRP", "PROP_GarpuBesar"), ("PSU", "PROP_PisauBesar")):     # alat makan raksasa: penonton langsung tahu dia mau makan orang
        C, r = aset(n, P); cyl(f"{P}_Gagang", (0, 0, .28), .026, .56, KY(), C, par=r); cyl(f"{P}_Leher", (0, 0, .60), .016, .12, besi(), C, par=r)
        if P == "GRP":
            box("GRP_Bahu", (0, 0, .69), (.21, .022, .07), besi(), C, r, .01)
            for x in (-.09, -.03, .03, .09): box(f"GRP_Gigi{x}", (x, 0, .82), (.026, .018, .24), besi(), C, r, .008)
        else: mesh("PSU_Bilah", [(-.03, y, .64) for y in (-.006, .006)]+[(.09, y, .66) for y in (-.006, .006)]+[(.10, y, .98) for y in (-.006, .006)]+[(-.03, y, 1.10) for y in (-.006, .006)], [(0, 2, 4, 6), (1, 7, 5, 3), (0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 7, 6), (6, 7, 1, 0)], besi(), C, r, smooth=False)
    C, r = aset("PROP_Cap", "CAP"); cyl("CAP_Alas", (0, 0, .015), .045, .03, clay("CapMerah", (190, 36, 34), .5), C, par=r); cyl("CAP_Gagang", (0, 0, .07), .016, .09, KY(), C, par=r); sph("CAP_Kepala", (0, 0, .125), (.030, .030, .026), KY(), C, r)
    C, r = aset("PROP_Payung", "PYG"); H = clay("PayungHitam", (30, 28, 34), .7); n = 8; vs = [(0, 0, 1.98)]+[(q*.72*math.cos(i/n*math.tau), q*.72*math.sin(i/n*math.tau), 1.98-.34*q**2) for q in (.35, .7, 1.) for i in range(n)]; mesh("PYG_Kain", vs, [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+j*n+i, 1+(j+1)*n+i, 1+(j+1)*n+(i+1) % n, 1+j*n+(i+1) % n) for j in range(2) for i in range(n)], H, C, r).modifiers.new("t", "SOLIDIFY").thickness = .008; cyl("PYG_Tongkat", (0, 0, 1.42), .012, 1.12, besi(), C, par=r); tor("PYG_Pegang", (.045, 0, .86), .045, .013, KY(), C, (R(90), 0, 0), r); lib_nisan.save("PROP_Kecil.blend")
for a in sys.argv[sys.argv.index("--")+1:]: start(); globals()[a]()
