"""Lokasi tukang-ledeng -> assets/SET_*.blend. blender -b --factory-startup -P scripts/build_sets.py -- [halaman jalan_london koridor potongan_rumah potongan_pipa rumah_lama sel kantor_polisi]
Kamera umumnya menghadap +Y. ANCHOR_* = titik tokoh/prop; lampu punya obj["preset"] ("utama" selalu menyala); GRP_* dinyalakan/dimatikan per shot.
Rumah generik (bukan tiruan rumah asli), tanpa nomor, nama jalan, atau lambang. Tidak ada benda hijau."""
import math, pathlib, random, sys
import bpy
from mathutils import Vector
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import db_clay as C, bt_props as P, bt_sets as BS, build_props as PR  # noqa: E402,E401
R, V = math.radians, P.V; M, SF, G, E, IMG = P.M, P.SF, P.G, P.E, P.IMG
B, anchor, simpan, dinding, batang, bata = BS.B, BS.anchor, BS.simpan, BS.dinding, PR.batang, PR.bata
MALAM, PAGI = (.010, .014, .028), (.36, .40, .45)
def mulai(n, d): C.clear_scene(); C.world(d); return C.new_col(f"SET_{n}"), C.new_col(f"LGT_{n}")
def cam(n, loc, tgt, lens=28, preset="utama", dunia=None, sembunyi=""): BS.cam(n, loc, tgt, lens, preset, dunia); bpy.data.objects[f"CAM_QA_{n}"]["sembunyi"] = sembunyi
def pasang(c, n, nama, loc, rz=0, s=1): r = P.pasang(PR.PROPS[n], nama, c, loc, rz); r.scale = (s,) * 3; return r
def kusen(): return M("KusenKrem", (.60, .56, .47), .55)
def batu(): return SF("BatuMuka", (.40, .37, .32), "plaster", .9)
def genteng(): return bata("Sirap", (.075, .08, .095), (.03, .032, .038), "tembok", .26, .16, .82, .7)
def paving(): return bata("Paving", (.22, .215, .21), (.075, .072, .068), "lantai", .62, .46, .86, .55)


def boks(n, daftar, m, c, par=None, loc=(0, 0, 0)):
    """Banyak kotak (x0,x1,y0,y1,z0,z1) jadi satu mesh supaya pola bata menyambung."""
    vs, fs = [], []
    for x0, x1, y0, y1, z0, z1 in daftar:
        k = len(vs); vs += [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]; fs += [tuple(k + i for i in f) for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
    return C.mesh(n, vs, fs, m, c, par, loc)


def tembok(n, x0, x1, z0, z1, t, lubang, m, c, par=None, loc=(0, 0, 0)):
    """Tembok muka -Y (muka di y=0) berlubang [(x0,x1,z0,z1)]."""
    xs, zs = sorted({x0, x1, *[v for l in lubang for v in l[:2]]}), sorted({z0, z1, *[v for l in lubang for v in l[2:]]}); out = []
    for a, b in zip(zs, zs[1:]):
        jalan = None
        for u, v in zip(xs, xs[1:]):
            bolong = any(l[0] <= (u + v) / 2 <= l[1] and l[2] <= (a + b) / 2 <= l[3] for l in lubang)
            if not bolong: jalan = [jalan[0], v] if jalan else [u, v]
            if (bolong or v == xs[-1]) and jalan: out.append((*jalan, 0, t, a, b)); jalan = None
    return boks(n, out, m, c, par, loc)


def jendela(n, l, c, par, nyala, siluet=None, tirai=True):
    """Jendela geser di lubang l. Kaca <n>_Kaca punya bahan sendiri supaya bisa dinyalakan satu per satu."""
    x0, x1, z0, z1 = l; w, h, x, z = x1 - x0, z1 - z0, (x0 + x1) / 2, (z0 + z1) / 2; k = kusen(); b = lambda q, lo, s, m=k, bv=.006: C.box(f"{n}_{q}", lo, s, m, c, par, bv)
    m = C.make_emit_mat(f"TL_Kaca_{n}", (1, .62, .28) if nyala else (.045, .06, .09), 1.5 if nyala else .5); b("Kaca", (x, .20, z), (w, .01, h), m, 0)
    for s in (-1, 1): b(f"Sisi{s}", (x + s * (w / 2 - .03), .09, z), (.06, .10, h)); b(f"Datar{s}", (x, .09, z + s * (h / 2 - .03)), (w, .10, .06))
    b("Tengah", (x, .085, z), (w, .09, .05)); b("Tegak", (x, .10, z), (.028, .05, h)); b("Ambang", (x, -.05, z0 - .05), (w + .24, .22, .10), batu(), .012); b("Balok", (x, -.012, z1 + .10), (w + .26, .06, .20), batu(), .01)
    if tirai:
        for s in (-1, 1): vs = [(x + s * (w / 2 - .04 - .20 * w * i / 8), .150 + .012 * math.sin(i * 2.2), zz) for zz in (z0 + .06, z1 - .06) for i in range(9)]; C.mesh(f"{n}_Tirai{s}", vs, [(i, i + 1, i + 10, i + 9) for i in range(8)], M("Tirai", (.42, .24, .17), .9), c, par, smooth=True)
    if siluet:
        m = M("SiluetJendela", (.030, .020, .016), .95); e = C.empty(f"{n}_Siluet_Pivot", (x + siluet * w * .10, .178, z0), par, c, .05); q = min(1, h / 1.25); C.sphere(f"{n}_SiluetKepala", (0, 0, .62 * q), (.15 * q, .008, .17 * q), m, e, c, 1); C.sphere(f"{n}_SiluetBadan", (0, 0, .17 * q), (.26 * q, .008, .34 * q), m, e, c, 1)


def pintu(n, x0, x1, z0, z1, c, par, warna=(.17, .045, .035), buka=0, y=.10):
    w, h = x1 - x0, z1 - z0; k = kusen(); yk = y - (.045 if y > .05 else .02); p = C.empty(f"{n}_Pivot", (x0 + .05, y, z0), par, c, .08); p.rotation_euler.z = R(buka); m = M(f"Daun{n}", warna, .4); C.box(f"{n}_Daun", (w / 2 - .05, 0, h / 2 - .02), (w - .10, .05, h - .08), m, c, p, .008)
    for zz, hh in ((.42, .55), (1.38, .95)):
        for s in (-1, 1): C.rbox(f"{n}_Panel{zz}{s}", (w / 2 - .05 + s * (w - .1) * .22, -.028, zz), ((w - .1) * .34, .022, hh), m, c, p, .010)
    C.sphere(f"{n}_Kenop", (w - .18, -.055, .98), (.030,) * 3, PR.kuningan(), p, c, 1); C.box(f"{n}_Slot", (w / 2 - .05, -.030, .80), (.20, .008, .045), PR.kuningan(), c, p, .002)
    for s in (0, 1): C.box(f"{n}_Kusen{s}", (x0 + s * w, yk, z0 + h / 2), (.09, .16, h), k, c, par, .008)
    C.box(f"{n}_KusenAtas", ((x0 + x1) / 2, yk, z1), (w + .09, .16, .09), k, c, par, .008); return p


# ------------------------------------------------------------ 1. halaman samping (15 shot)
def halaman():
    c, l = mulai("Halaman", MALAM); r = C.empty("RUMAH_Root", (0, 3, 0), None, c, .3); mb = bata("BataRumah", (.27, .105, .065), (.20, .175, .15))
    J = {"J1Kiri": (-2.7, -1.5, 1.35, 2.75), "J2Kiri": (-2.7, -1.6, 4.0, 5.35), "J2Kanan": (1.15, 2.25, 4.0, 5.35), "J3Kiri": (-2.7, -1.6, 6.45, 7.65), "J3Kanan": (1.15, 2.25, 6.45, 7.65)}; dr = (1.2, 2.15, .54, 2.62)
    tembok("Rumah_Tembok", -3.6, 3.6, 0, 8.1, .25, [*J.values(), dr], mb, c, r)
    for i, (n, q) in enumerate(J.items()): jendela(n, q, c, r, True, (-1, 1, -1, 1, -1)[i])
    for z in (3.15, 5.72): B(f"Rumah_List{z}", (0, 2.985, z), (7.2, .07, .10), batu(), c)
    B("Rumah_Kornis", (0, 2.93, 8.12), (7.5, .34, .20), batu(), c, .02); C.mesh("Rumah_Atap", [(-3.75, 2.95, 8.2), (3.75, 2.95, 8.2), (3.75, 5.6, 10.6), (-3.75, 5.6, 10.6)], [(0, 1, 2, 3)], genteng(), c); C.mesh("Rumah_AtapBelakang", [(-3.75, 5.6, 10.6), (3.75, 5.6, 10.6), (3.75, 5.6, 0), (-3.75, 5.6, 0)], [(0, 1, 2, 3)], M("Gelap", (.02, .02, .024), .95), c)
    # loteng: dinding muka rata dengan tembok supaya pipa lurus turun
    lt = (-.95, -.05, 8.75, 9.85); tembok("Loteng_Muka", -1.25, .45, 8.1, 10.15, .12, [lt], mb, c, r); jendela("JLoteng", lt, c, r, True, None)
    boks("Loteng_Sisi", [(-1.25, -1.13, .12, 2.2, 8.1, 10.15), (.33, .45, .12, 2.2, 8.1, 10.15)], mb, c, r); C.mesh("Loteng_Gewel", [(-1.25, 0, 10.15), (.45, 0, 10.15), (-.4, 0, 10.78)], [(0, 1, 2)], mb, c, r)
    for s in (-1, 1): C.mesh(f"Loteng_Atap{s}", [(-.4, -.18, 10.86), (-.4, 2.7, 10.86), (-.4 + s * 1.02, 2.7, 10.08), (-.4 + s * 1.02, -.18, 10.08)], [(0, 1, 2, 3)], genteng(), c, r).modifiers.new("S", "SOLIDIFY").thickness = .06
    boks("Cerobong", [(2.3, 3.1, 1.6, 2.2, 8.6, 11.4)], mb, c, r); B("Cerobong_Bibir", (2.7, 4.9, 11.42), (.95, .75, .12), batu(), c); [C.lathe(f"Cerobong_Pot{i}", [(.11, 0), (.13, .08), (.095, .14), (.10, .42), (.12, .46)], M("PotCerobong", (.36, .15, .08), .8), None, c, 20, subsurf=1).__setattr__("location", (2.5 + i * .4, 4.9, 11.46)) for i in range(2)]
    # pipa dari loteng ke saluran
    pm = M("PipaUtama", (.115, .12, .135), .42); X, Y = .14, 2.90; pt = [(X, Y, 8.75), (X, Y, .42), (X, Y - .10, .20), (X * .5, 1.6, .14), (0, .50, .10), (0, .34, -.10)]; batang("Pipa_DariLoteng", (X, 3.05, 8.80), (X, Y, 8.72), .062, pm, c, None)
    for i in range(len(pt) - 1): batang(f"Pipa_Utama{i}", pt[i], pt[i + 1], .062, pm, c, None, 20)
    for q in pt[1:5]: C.sphere(f"Pipa_Siku{q[2]}", q, (.074,) * 3, pm, None, c, 1)
    for i in range(8): C.cylinder(f"Pipa_Sambung{i}", (X, Y, .95 + i * 1.08), (0, 0, 0), .078, .09, pm, None, c, .01); B(f"Pipa_Klem{i}", (X, 2.965, .95 + i * 1.08), (.22, .05, .045), PR.karat(), c, .006)
    batang("Pipa_Hujan", (3.25, 2.91, .1), (3.25, 2.91, 8.0), .045, M("PipaHujan", (.07, .07, .078), .5), c, None)
    # pintu, lorong, tangga luar
    pintu("PintuSamping", *dr, c, r, buka=82); wd = SF("TembokLorong", (.52, .36, .20), "plaster", .9); boks("Lorong", [(.75, .85, .25, 3.0, .5, 3.1), (2.55, 2.65, .25, 3.0, .5, 3.1), (.75, 2.65, 3.0, 3.1, .5, 3.1), (.75, 2.65, .25, 3.1, 3.05, 3.12)], wd, c, r); B("Lorong_Lantai", (1.7, 4.55, .51), (1.9, 3.0, .06), SF("LantaiLorong", (.20, .10, .06), "wood", .5), c); C.sphere("Lorong_Bohlam", (1.68, 4.5, 2.72), (.07,) * 3, E("BohlamLorong", (1, .68, .34), 12), None, c, 1)
    for i in range(3): B(f"Tangga{i}", (1.68, 2.70 - i * .15, .09 + (2 - i) * .18), (1.35, .60 + i * .30, .18), batu(), c, .014)
    for s in (1,): batang(f"Tangga_Tiang{s}", (1.68 + s * .63, 1.86, .10), (1.68 + s * .63, 1.86, 1.02), .017, P.hitam(), c, None); batang(f"Tangga_Rel{s}", (1.68 + s * .63, 1.86, 1.02), (1.68 + s * .63, 2.98, 1.46), .019, P.hitam(), c, None)
    B("LampuDinding_Lengan", (2.52, 2.90, 2.86), (.05, .22, .05), P.hitam(), c); C.lathe("LampuDinding_Tudung", [(.03, .12), (.06, .10), (.15, 0)], P.hitam(), None, c, 28, thickness=.008, subsurf=1).location = (2.52, 2.76, 2.80); C.sphere("LampuDinding_Bohlam", (2.52, 2.76, 2.81), (.05, .05, .06), E("BohlamDinding", (1, .72, .40), 14), None, c, 1)
    # lantai berlubang, tembok halaman, gerbang
    boks("Halaman_Lantai", [(-3.6, 3.6, .45, 3.0, -.12, 0), (-3.6, 3.6, -5.6, -.45, -.12, 0), (-3.6, -.45, -.45, .45, -.12, 0), (.45, 3.6, -.45, .45, -.12, 0)], paving(), c); pasang(c, "tutup_saluran", "SALURAN_Root", (0, 0, 0)); P_ = bata("BataHalaman", (.20, .10, .075), (.13, .12, .11), beda=.7)
    boks("Tembok_Halaman", [(-3.85, -3.6, -5.6, 3.0, 0, 2.05), (3.6, 3.85, -5.6, 3.0, 0, 2.05), (-3.85, -2.2, -5.85, -5.6, 0, 2.05), (2.2, 3.85, -5.85, -5.6, 0, 2.05)], P_, c); boks("Tembok_Tutup", [(-3.90, -3.55, -5.6, 3.0, 2.05, 2.13), (3.55, 3.90, -5.6, 3.0, 2.05, 2.13)], batu(), c); B("Jalan_Depan", (0, -10.6, -.08), (30, 10, .1), G("AspalBasah", (.035, .036, .04), .3), c, 0)
    boks("Tetangga", [(-10, -3.86, 3.4, 3.7, 0, 7.4), (3.86, 10, 3.4, 3.7, 0, 7.4), (-14, -9, -2, 3, 0, 6.5), (9, 14, -2, 3, 0, 6.5)], bata("BataTetangga", (.15, .075, .06), (.10, .09, .085)), c)
    for i, x in enumerate((-8.6, -5.6, 5.6, 8.6)): C.mesh(f"Tetangga_Atap{i}", [(x - 1.7, 3.3, 7.4), (x + 1.7, 3.3, 7.4), (x, 3.3, 9.2)], [(0, 1, 2)], genteng(), c); B(f"Tetangga_Jendela{i}", (x, 3.39, 4.9), (1.0, .02, 1.3), M("KacaGelap", (.03, .04, .06), .2), c, 0)
    # keran + benda halaman
    batang("Keran_Tiang", (-1.55, 1.75, 0), (-1.55, 1.75, .92), .022, P.logam(), c, None); batang("Keran_Leher", (-1.55, 1.75, .90), (-1.55, 1.56, .90), .018, P.logam(), c, None); batang("Keran_Mulut", (-1.55, 1.56, .90), (-1.55, 1.55, .80), .017, P.logam(), c, None); batang("Keran_Putar", (-1.61, 1.70, .97), (-1.49, 1.70, .97), .010, PR.kuningan(), c, None)
    pasang(c, "ember", "EMBER_Root", (-1.55, 1.52, 0)); t = C.empty("Tetes_Pivot", (-1.55, 1.545, .76), None, c, .02); C.sphere("Tetes_Air", (0, 0, 0), (.009, .009, .014), G("AirTetes", (.5, .62, .7), .03), t, c, 1)
    for i, (x, y) in enumerate(((-3.1, 2.45), (-3.05, 1.75))): q = P.M(f"Tong{i}", (.13, .135, .15), .5); C.lathe(f"TongSampah{i}", [(.001, 0), (.21, 0), (.25, .66), (.26, .68)], q, None, c, 32, subsurf=1).location = (x, y, 0); C.lathe(f"TongSampah_Tutup{i}", [(.275, .67), (.27, .71), (.12, .77), (.001, .78)], q, None, c, 32, subsurf=1).location = (x, y, 0)
    for i in range(3): C.rbox(f"Peti{i}", (3.15 - (i == 2) * .08, .9 + (i % 2) * .62 + (i == 2) * .3, .16 + (i == 2) * .32), (.52, .50, .31), P.kayu(), c, None, .012, (0, 0, R(i * 7)))
    rnd = random.Random(2)
    for i, (x, y, s) in enumerate(((-1.5, -1.6, .55), (1.5, -.9, .42), (2.4, -2.8, .65), (-.9, 1.55, .33), (.6, -3.6, .6))):
        vs = [(0, 0, .0025)] + [((s * (1 + .22 * math.sin(3 * a + i) + .12 * math.sin(5 * a + 2 * i))) * math.cos(a), s * .6 * (1 + .2 * math.sin(2 * a + i)) * math.sin(a), .002) for a in [k / 40 * math.tau for k in range(40)]]; C.mesh(f"Genangan{i}", vs, [(0, 1 + k, 1 + (k + 1) % 40) for k in range(40)], G("Genangan", (.03, .036, .045), .04), c, None, (x, y, 0))
    # bingkai jendela untuk S17 (tegak lurus arah kamera atas)
    g = C.new_col("GRP_BingkaiJendela"); mt, tg = Vector((.55, 2.55, 4.7)), Vector((-.55, .55, .25)); d = (tg - mt).normalized(); e = C.empty("BingkaiJendela_Root", mt + d * .80, None, g, .1); e.rotation_euler = d.to_track_quat("Y", "Z").to_euler(); k = M("KusenDalam", (.16, .13, .11), .6)
    for s in (-1, 1): C.box(f"BingkaiJendela_V{s}", (s * .285, 0, 0), (.09, .06, 1.1), k, g, e, .008); C.box(f"BingkaiJendela_H{s}", (0, 0, s * .46), (.66, .06, .09), k, g, e, .008)
    C.box("BingkaiJendela_Tengah", (0, 0, .20), (.56, .035, .022), k, g, e, .004)
    C.light("Bulan", "SUN", (-5, -7, 9), (0, 0, 0), .55, (.42, .56, 1), l, preset="malam"); bpy.data.objects["Bulan"].data.angle = R(5); C.light("LampuDinding_Cahaya", "SPOT", (2.52, 2.74, 2.76), (.7, .5, 0), 330, (1, .72, .42), l, spot=125, preset="malam"); C.light("Isi_Malam", "AREA", (-2.8, -3.2, 3.4), (0, 1, .6), 120, (.46, .60, 1), l, 3, preset="malam"); C.light("Lorong_Cahaya", "POINT", (1.68, 4.35, 2.45), (0, 0, 0), 75, (1, .70, .38), l); C.light("Lorong_Tumpah", "SPOT", (1.68, 3.9, 2.1), (1.2, .6, 0), 70, (1, .70, .38), l, spot=62, preset="malam")
    C.light("Pagi_Langit", "AREA", (0, -2.5, 7), (0, .8, 0), 420, (.80, .88, 1), l, 7, preset="pagi"); C.light("Pagi_Matahari", "SUN", (5, -7, 7), (0, 0, 0), 1.1, (1, .90, .76), l, preset="pagi"); bpy.data.objects["Pagi_Matahari"].data.angle = R(18)
    for n, p, z in (("Maneh_Saluran", (-.62, -.05, 0), 90), ("Maneh_Belakang", (0, .78, 0), 0), ("Atasan", (1.05, .75, 0), -35), ("Penghuni_Pintu", (1.68, 3.02, .54), -25), ("Pelaku_Tangga", (1.62, 2.25, .36), 0), ("Pelaku_Jongkok", (-.05, .82, 0), 0), ("Ember_Malam", (.62, .35, 0), 0), ("Kotak_Alat", (.70, -.42, 0), 20), ("Van", (-2.35, -3.1, 0), 180), ("Maneh_Datang", (-.2, -2.4, 0), 160), ("Maneh_Berhenti", (.3, .1, 0), 160), ("Surat_Jatuh", (.55, -.30, .004), 25)): anchor(c, n, p, z)
    cam("1_saluran_malam", (.35, -1.75, .34), (0, .55, .62), 28, "malam", MALAM, "GRP_BingkaiJendela"); cam("2_pintu", (-.1, -.9, 1.35), (1.7, 3, 1.45), 40, "malam", MALAM, "GRP_BingkaiJendela"); cam("3_muka_rumah", (-.6, -5.3, 1.3), (-.1, 3, 5.1), 21, "malam", MALAM, "GRP_BingkaiJendela"); cam("4_ember_sepatu", (-3.35, .72, .30), (-.65, 1.88, .50), 62, "malam", MALAM, "GRP_BingkaiJendela"); cam("5_pagi", (2.6, -2.9, 1.5), (-.1, .7, .8), 32, "pagi", PAGI, "GRP_BingkaiJendela"); cam("6_jendela_atas", tuple(mt), tuple(tg), 28, "malam", MALAM); cam("7_loteng", (-.4, -2.2, 11.2), (-.2, 3, 8.6), 35, "malam", MALAM, "GRP_BingkaiJendela"); simpan("halaman")


# ------------------------------------------------------------ 2. deret rumah London
def jalan_london():
    c, l = mulai("JalanLondon", MALAM); W = 5.2; mods = []
    for v, (wr, dw) in enumerate((((.27, .105, .065), (.05, .07, .14)), ((.36, .24, .13), (.17, .045, .035)))):
        n = f"Mod{v}"; r = C.empty(f"{n}_Root", (0, 0, 0), None, c, .3); mb = bata(f"BataLondon{v}", wr, (.20, .175, .15)); jj = {"A": (-2.0, -.5, .95, 2.75), "B": (-2.0, -.8, 3.9, 5.4), "C": (.8, 1.9, 3.9, 5.4), "D": (-2.0, -.8, 6.5, 7.8), "E": (.8, 1.9, 6.5, 7.8)}; dr = (.9, 1.85, .36, 2.5)
        tembok(f"{n}_Tembok", -W / 2, W / 2, 0, 8.3, .25, [*jj.values(), dr], mb, c, r); [jendela(f"{n}{k}", q, c, r, (k in "AD") if v else (k in "BE")) for k, q in jj.items()]; pintu(f"{n}_Pintu", *dr, c, r, dw)
        for z, h, d in ((3.2, .12, .10), (8.3, .24, .34)): C.box(f"{n}_List{z}", (0, -d / 2 + .03, z), (W, d, h), batu(), c, r, .012)
        C.box(f"{n}_PintuAtap", (1.37, -.28, 2.72), (1.35, .62, .12), batu(), c, r, .015); [C.box(f"{n}_PintuTiang{s}", (1.37 + s * .60, -.03, 1.45), (.14, .10, 2.4), batu(), c, r, .012) for s in (-1, 1)]; [C.box(f"{n}_Tangga{i}", (1.37, -.22 - i * .16, .27 - i * .12), (1.3, .44 + i * .0, .18), batu(), c, r, .012) for i in range(3)]
        for s, y0, y1 in ((0, -.10, 3.2), (1, 6.5, 3.2)): C.mesh(f"{n}_Atap{s}", [(-W / 2, y0, 8.4), (W / 2, y0, 8.4), (W / 2, y1, 10.7), (-W / 2, y1, 10.7)], [(0, 1, 2, 3)], genteng(), c, r)
        boks(f"{n}_Cerobong", [(W / 2 - .45, W / 2 + .45, 2.2, 3.9, 8.6, 12.0)], mb, c, r); C.box(f"{n}_CerobongBibir", (W / 2, 3.05, 12.02), (1.05, 1.85, .14), batu(), c, r, .015)
        [C.cylinder(f"{n}_Pot{i}", (W / 2, 2.5 + i * .37, 12.28), (0, 0, 0), .11, .44, M("PotCerobong", (.36, .15, .08), .8), r, c, .02, 18) for i in range(4)]
        boks(f"{n}_Pagar", [(-W / 2, .65, -1.75, -1.60, 0, .75)], mb, c, r); mods.append(r)
    def salin(r, x, y, rz=0):
        k = {}
        for o in [r, *r.children_recursive]: q = o.copy(); c.objects.link(q); k[o] = q
        for o, q in k.items():
            if o.parent: q.parent = k[o.parent]; q.matrix_parent_inverse = o.matrix_parent_inverse.copy()
        k[r].location = (x, y, 0); k[r].rotation_euler.z = R(rz)
    for i in range(6): salin(mods[i % 2], -13 + i * W, 5.6)
    for i in range(8): salin(mods[(i + 1) % 2], -18 + i * W, 19)
    for i in range(6): salin(mods[(i + 1) % 2], -13 + i * W, -9.6, 180)
    for r in mods: [bpy.data.objects.remove(o) for o in [*r.children_recursive, r]]
    wet = G("AspalBasah", (.030, .032, .037), .20); nt = wet.node_tree; bs = nt.nodes["Principled BSDF"]
    if not bs.inputs["Roughness"].is_linked: ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 1.1; ns.inputs["Detail"].default_value = 6; mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = .42, .60; mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = .05, .48; nt.links.new(ns.outputs[0], mr.inputs[0]); nt.links.new(mr.outputs[0], bs.inputs["Roughness"])
    B("Aspal", (0, -2, -.08), (60, 6.6, .1), wet, c, 0); tr = paving()
    for s, y in ((1, 3.45), (-1, -7.45)): boks(f"Trotoar{s}", [(-30, 30, -2.15, 2.15, 0, .10)], tr, c, None, (0, y, 0)); B(f"Kerb{s}", (0, 1.24 if s > 0 else -5.24, .035), (60, .16, .14), batu(), c, .015)
    for i in range(14): B(f"Marka{i}", (-19.5 + i * 3, -2, -.026), (1.5, .11, .006), M("Marka", (.52, .51, .46), .7), c, 0)
    B("TanahLatar", (0, 14, -.12), (80, 40, .1), M("TanahGelap", (.05, .045, .045), .95), c, 0)
    for i, x in enumerate((-10.4, 0, 10.4)):
        h = P.hitam(); C.cone(f"TiangLampu{i}", (x, 1.75, 2.1), (0, 0, 0), .075, .045, 4.1, h, None, c, 18); C.lathe(f"TiangLampu_Kaki{i}", [(.15, 0), (.15, .35), (.09, .50)], h, None, c, 24, subsurf=1).location = (x, 1.75, .08); C.lathe(f"TiangLampu_Rumah{i}", [(.07, 4.15), (.16, 4.55), (.17, 4.60), (.05, 4.78), (.001, 4.86)], h, None, c, 12, thickness=.01, subsurf=0).location = (x, 1.75, 0); C.sphere(f"TiangLampu_Nyala{i}", (x, 1.75, 4.40), (.13, .13, .18), E("LampuGas", (1, .66, .30), 13), None, c, 1); C.light(f"LampuJalan{i}", "POINT", (x, 1.45, 4.3), (0, 0, 0), 330, (1, .66, .34), l)
    C.light("Bulan", "SUN", (-6, -8, 9), (0, 0, 0), .55, (.42, .56, 1), l); C.light("Isi", "AREA", (0, -9, 13), (0, 5, 3), 500, (.44, .58, 1), l, 10); anchor(c, "Van_Mulai", (-9, -.4, -.03), 90); anchor(c, "Van_Akhir", (5, -.4, -.03), 90)
    cam("1_deret", (-3.2, -8.3, 8.2), (1.2, 5.6, 4.0), 27); cam("2_jalan", (-11, -3.6, 5.6), (3, 4.2, 3.2), 32); simpan("jalan_london")


# ------------------------------------------------------------ 3. koridor (GRP_Mandi di x=0, GRP_Loteng di x=9)
def koridor():
    c, l = mulai("Koridor", (.012, .012, .016)); W, T = SF("TembokKos", (.44, .34, .22), "plaster", .92), SF("TrimKos", (.20, .105, .06), "wood", .5); kb = SF("LantaiKos", (.23, .125, .07), "wood", .5); g = C.new_col("GRP_Mandi")
    B("Mandi_Lantai", (0, 1.0, -.03), (2.3, 6.6, .06), kb, g, 0); C.box("Mandi_Karpet", (-.05, .6, .008), (1.0, 5.0, .012), M("KarpetKos", (.30, .07, .06), .95), g, None, .004); B("Mandi_Plafon", (0, 1.0, 2.72), (2.3, 6.6, .04), SF("PlafonKos", (.40, .37, .31), "plaster", .95), g, 0)
    dinding(g, "Mandi_Belakang", (-1.1, 3.6), (1.1, 3.6), 2.7, W, T, [(.55, 1.45, 0, 2.1)]); dinding(g, "Mandi_Kiri", (-1.1, -2.2), (-1.1, 3.6), 2.7, W, T); dinding(g, "Mandi_Kanan", (1.1, 3.6), (1.1, -2.2), 2.7, W, T)
    e = C.empty("PintuMandi_Root", (-.10, 3.62, 0), None, g, .1); pintu("PintuMandi", -.45, .45, 0, 2.1, g, e, (.46, .44, .40), y=.02); C.rbox("PintuMandi_Terkunci", (.27, -.045, 1.12), (.075, .02, .045), M("KunciMerah", (.60, .05, .03), .4), g, e, .006); C.rbox("PintuMandi_Papan", (0, -.045, 1.62), (.30, .018, .10), kusen(), g, e, .006); C.text_obj("PintuMandi_Tulisan", "KAMAR MANDI", (0, -.056, 1.62), V, .040, M("TintaGelap", (.05, .04, .04), .8), g, e, .001)
    for i, y in enumerate((-.6, 1.5)): e = C.empty(f"Mandi_Pintu{i}_Root", (-1.09, y, 0), None, g, .1); e.rotation_euler.z = R(90); pintu(f"PintuKamar{i}", -.42, .42, 0, 2.05, g, e, (.20, .10, .06), y=.0)
    for y in (-.3, 2.3): C.sphere(f"Mandi_Lampu{y}", (0, y, 2.55), (.13, .13, .10), E("LampuKos", (1, .74, .42), 5), None, g, 2).visible_shadow = False; C.light(f"Mandi_Cahaya{y}", "POINT", (0, y, 2.35), (0, 0, 0), 32, (1, .74, .44), l, preset="mandi")
    C.light("Mandi_Isi", "AREA", (.7, -1.7, 2.2), (0, 2.2, 1), 14, (.72, .82, 1), l, 1.4, preset="mandi")
    for i, (x, y) in enumerate(((-.05, 2.75), (.08, 2.0), (-.08, 1.25))): anchor(g, f"Antre{i + 1}", (x, y, .01), 180)
    # tangga ke loteng: 9 anak tangga ke +Y, bordes, pintu loteng
    h = C.new_col("GRP_Loteng"); X, N, DZ, DY = 9, 9, .19, .25; zt, yb = N * DZ, .4 + N * DY; boks("Loteng_Tangga", [(-1.2, 1.2, .4 + i * DY, yb, i * DZ, (i + 1) * DZ) for i in range(N)], kb, h, None, (X, 0, 0))
    for i in range(N): C.box(f"Loteng_Karpet{i}", (X, .4 + i * DY + .115, (i + 1) * DZ + .006), (.72, .27, .012), M("KarpetKos", (.30, .07, .06), .95), h, None, .004); C.box(f"Loteng_KarpetV{i}", (X, .4 + i * DY - .006, i * DZ + .095), (.72, .012, .19), M("KarpetKos", (.30, .07, .06), .95), h, None, .003)
    B("Loteng_Bordes", (X, yb + .75, zt - .06), (2.4, 1.5, .12), kb, h, 0); B("Loteng_LantaiBawah", (X, -1.4, -.03), (2.4, 3.8, .06), kb, h, 0)
    H = zt + 2.5; dinding(h, "Loteng_Kiri", (X - 1.2, -3.2), (X - 1.2, yb + 1.5), H, W, T); dinding(h, "Loteng_Kanan", (X + 1.2, yb + 1.5), (X + 1.2, -3.2), H, W, T); boks("Loteng_Belakang", [(-1.2, -.52, 0, .1, zt, H), (.38, 1.2, 0, .1, zt, H), (-.52, .38, 0, .1, zt + 2.05, H)], W, h, None, (X, yb + 1.5, 0)); C.mesh("Loteng_PlafonMiring", [(X - 1.2, -3.2, H + .9), (X + 1.2, -3.2, H + .9), (X + 1.2, yb + 1.6, H - .05), (X - 1.2, yb + 1.6, H - .05)], [(0, 1, 2, 3)], SF("PlafonKos", (.40, .37, .31), "plaster", .95), h)
    e = C.empty("PintuLoteng_Root", (X - .07, yb + 1.51, zt), None, h, .1); pintu("PintuLoteng", -.45, .45, 0, 2.05, h, e, (.20, .10, .06), y=.02)
    q = C.empty("Gantungan_Root", (X - .87, yb + 1.485, zt + 1.62), None, h, .05); C.rbox("Gantungan_Papan", (0, 0, 0), (.44, .025, .09), T, h, q, .008); [batang(f"Gantungan_Kait{i}{k}", a, b, .009, PR.kuningan(), h, q, 10) for i in range(3) for k, (a, b) in enumerate((((-.15 + i * .15, -.01, 0), (-.15 + i * .15, -.075, -.02)), ((-.15 + i * .15, -.075, -.02), (-.15 + i * .15, -.085, .035))))]
    C.rbox("Rak_Atas", (X + .80, yb + 1.33, zt + .74), (.52, .30, .035), T, h, None, .008); [C.rbox(f"Rak_Kaki{a}{b}", (X + .80 + a * .22, yb + 1.33 + b * .11, zt + .37), (.035, .035, .72), T, h, None, .006) for a in (-1, 1) for b in (-1, 1)]; C.rbox("Rak_Bawah", (X + .80, yb + 1.33, zt + .22), (.46, .25, .025), T, h, None, .006); pasang(h, "cangkir_hijau", "CANGKIR_Root", (X + .76, yb + 1.29, zt + .758), -30, 1.25)
    for s in (-1,):   # pegangan tangga
        for i in range(0, N + 1, 2): batang(f"Loteng_Jeruji{i}", (X + s * .68, .45 + i * DY, max(0, (i - .5)) * DZ), (X + s * .68, .45 + i * DY, i * DZ + .92), .017, T, h, None)
        batang("Loteng_Rel", (X + s * .68, .35, .86), (X + s * .68, yb + .1, zt + .93), .030, T, h, None)
    C.sphere("Loteng_Lampu", (X, yb + .75, zt + 2.10), (.12, .12, .09), E("LampuKos", (1, .74, .42), 5), None, h, 2).__setattr__("visible_shadow", False); C.light("Loteng_Cahaya", "POINT", (X, yb + .6, zt + 1.95), (0, 0, 0), 26, (1, .72, .40), l, preset="loteng"); C.light("Loteng_Isi", "AREA", (X + .5, -2.6, 2.6), (X, yb, zt + .8), 60, (.55, .68, 1), l, 1.6, preset="loteng")
    C.light("Tunggu_Bawah", "SPOT", (X + .9, -2.9, .55), (X - .6, yb + 1.2, zt + 1.1), 420, (1, .70, .40), l, spot=60, preset="tunggu"); C.light("Tunggu_Isi", "AREA", (X + .9, yb + 1.0, zt + 2.3), (X, yb, zt + 1), 7, (.45, .60, 1), l, 1.0, preset="tunggu"); C.light("Tunggu_Isi2", "AREA", (X - .3, -2.8, 3.6), (X, yb + .9, zt + .9), 38, (.45, .58, 1), l, 1.8, preset="tunggu")
    for n, p, z in (("Penghuni_Tangga1", (X - .28, .4 + 1.5 * DY, 2 * DZ), 55), ("Penghuni_Tangga2", (X + .30, .4 + 2.5 * DY, 3 * DZ), -55), ("Polisi_Tunggu1", (X + .45, yb + .50, zt), -20), ("Polisi_Tunggu2", (X + .72, yb + 1.0, zt), -30), ("Bayangan_Naik", (X + .35, -.9, 0), 180), ("Cangkir_Rak", (X + .76, yb + 1.29, zt + .758), -30)): anchor(h, n, p, z)
    cam("1_antre", (.62, -.7, 1.45), (-.05, 3.0, 1.12), 30, "mandi", None, "GRP_Loteng"); cam("2_pintu_loteng", (X - .35, -1.5, 1.75), (X + .05, yb + 1.5, zt + .95), 32, "loteng", None, "GRP_Mandi"); cam("3_tangga", (X + .25, -2.2, 1.35), (X, .9, 1.35), 38, "loteng", None, "GRP_Mandi"); cam("4_tunggu", (X + .95, -.6, 4.25), (X - .25, yb + 1.0, zt + .75), 27, "tunggu", None, "GRP_Mandi"); cam("5_cangkir", (X + .35, yb + .55, zt + 1.15), (X + .72, yb + 1.3, zt + .8), 45, "loteng", None, "GRP_Mandi"); simpan("koridor")


# ------------------------------------------------------------ 4. rumah terpotong (S19-S20)
def potongan_rumah():
    c, l = mulai("PotonganRumah", (.022, .026, .040)); mb = bata("BataRumah", (.27, .105, .065), (.20, .175, .15)); kb = SF("LantaiPotong", (.30, .17, .10), "wood", .55); W, D, H = 4.6, 2.4, 2.1; Z = [i * H for i in range(4)]; wn = ((.44, .34, .24), (.28, .33, .42), (.46, .27, .22), (.42, .38, .33)); pt = M("PotonganTepi", (.55, .50, .43), .8)
    boks("Rumah_Sisi", [(-W / 2 - .22, -W / 2, 0, D, 0, 3 * H), (W / 2, W / 2 + .22, 0, D, 0, 3 * H), (-W / 2 - .22, W / 2 + .22, D, D + .2, 0, 3 * H)], mb, c)
    for i in range(4):
        B(f"Lantai{i}", (0, D / 2, Z[i] - .06), (W + .44, D, .14), kb, c, 0); B(f"Lantai_Tepi{i}", (0, -.012, Z[i] - .06), (W + .44, .03, .15), pt, c, .004)
        if i < 3: m = SF(f"Kamar{i}", wn[i], "plaster", .92); B(f"Kamar{i}_Belakang", (0, D - .02, Z[i] + H / 2), (W, .03, H), m, c, 0); [B(f"Kamar{i}_Sisi{s}", (s * (W / 2 - .015), D / 2, Z[i] + H / 2), (.03, D, H), m, c, 0) for s in (-1, 1)]
    for s in (-1, 1): B(f"Sisi_Tepi{s}", (s * (W / 2 + .11), -.012, 1.5 * H), (.23, .03, 3 * H), pt, c, .004)
    z3, ap = Z[3], 2.35; ml = SF("KamarLoteng", wn[3], "plaster", .92); C.mesh("Loteng_Belakang", [(-W / 2, D - .02, z3), (W / 2, D - .02, z3), (W / 2, D - .02, z3 + .35), (0, D - .02, z3 + ap), (-W / 2, D - .02, z3 + .35)], [(0, 1, 2, 3, 4)], ml, c)
    for s in (-1, 1):
        q = [(s * (W / 2 + .30), -.05, z3 + .22), (s * (W / 2 + .30), D + .25, z3 + .22), (0, D + .25, z3 + ap + .10), (0, -.05, z3 + ap + .10)]; o = C.mesh(f"Atap{s}", q, [(0, 1, 2, 3)], genteng(), c); o.modifiers.new("S", "SOLIDIFY").thickness = .14; a, b = Vector((s * (W / 2 + .30), -.07, z3 + .22)), Vector((0, -.07, z3 + ap + .10)); d = b - a; C.box(f"Atap_Tepi{s}", (a + b) / 2, (d.length, .04, .15), pt, c, None, .004, (0, -math.atan2(d.z, d.x), 0))
    def kasur(n, x, z, w=(.32, .36, .50)): C.rbox(f"{n}_Rangka", (x, 1.65, z + .20), (1.55, .85, .16), P.kayu(), c, None, .02); C.rbox(f"{n}_Kasur", (x, 1.65, z + .34), (1.5, .80, .16), M("Seprai", (.66, .62, .54), .9), c, None, .05); C.rbox(f"{n}_Selimut", (x + .28, 1.63, z + .39), (.98, .84, .14), M(f"Selimut{n}", w, .95), c, None, .05); C.rbox(f"{n}_Bantal", (x - .56, 1.65, z + .47), (.32, .55, .13), M("Bantal", (.72, .69, .62), .9), c, None, .06); C.rbox(f"{n}_Kepala", (x - .80, 1.65, z + .42), (.06, .88, .75), P.kayu(), c, None, .015)
    def jend(i, x, z): C.box(f"JendelaDalam{i}", (x, D - .045, z), (.80, .02, .95), E("KacaMalam", (.10, .16, .30), 1.0), c, None, 0); [C.box(f"JendelaDalam{i}V{k}", (x + k * .40, D - .06, z), (.05, .04, 1.0), kusen(), c, None, .004) for k in (-1, 0, 1)]; [C.box(f"JendelaDalam{i}H{k}", (x, D - .06, z + k * .475), (.85, .04, .05), kusen(), c, None, .004) for k in (-1, 0, 1)]
    def lampu(i, x, z, on=True, e=16): C.sphere(f"LampuKamar{i}", (x, 1.1, z), (.09, .09, .09), C.make_emit_mat(f"TL_LampuKamar{i}", (1, .72, .40), 7 if on else .05), None, c, 1); batang(f"LampuKamar{i}_Tali", (x, 1.1, z + .08), (x, 1.1, z + .30), .008, P.hitam(), c, None); C.light(f"CahayaKamar{i}", "POINT", (x, .75, z - .08), (0, 0, 0), e if on else 0, (1, .72, .42), l)
    # lantai dasar: lorong + tangga; 1: kamar; 2: kamar mandi; 3: loteng kosong
    e = C.empty("PintuDepan_Root", (-1.55, D - .05, .01), None, c, .1); pintu("PintuDalam", -.42, .42, 0, 1.75, c, e, y=0); [C.rbox(f"TanggaDalam{i}", (-.35 + i * .20, 1.75, .09 + i * .17), (.24, .80, .18 + 0), P.kayu(), c, None, .008) for i in range(6)]; C.rbox("Bangku", (1.75, 1.7, .25), (.7, .4, .08), P.kayu(), c, None, .02); [C.rbox(f"Bangku_Kaki{s}", (1.75 + s * .27, 1.7, .11), (.06, .34, .22), P.kayu(), c, None, .01) for s in (-1, 1)]; lampu(0, -.4, 1.72, e=13)
    kasur("KasurA", -1.35, Z[1]); jend(1, .15, Z[1] + 1.15); C.rbox("LemariA", (1.85, 1.95, Z[1] + .80), (.72, .55, 1.55), SF("KayuLemari", (.26, .13, .07), "wood", .5), c, None, .02); lampu(1, -.35, Z[1] + 1.72, e=13)
    w = PR.porselen(); C.rbox("BakMandi", (-1.35, 1.65, Z[2] + .30), (1.60, .78, .55), w, c, None, .14); C.rbox("BakMandi_Dalam", (-1.35, 1.65, Z[2] + .555), (1.38, .58, .05), M("AirBak", (.40, .52, .58), .15), c, None, .02); k = pasang(c, "kloset", "KlosetRumah", (.10, 1.80, Z[2] + .01)); C.rbox("Wastafel", (1.85, 2.05, Z[2] + .82), (.58, .42, .16), w, c, None, .06); C.cylinder("Wastafel_Kaki", (1.85, 2.12, Z[2] + .38), (0, 0, 0), .08, .78, w, None, c); C.rbox("Cermin", (1.85, D - .05, Z[2] + 1.42), (.50, .03, .62), G("KacaCermin", (.35, .42, .50), .1), c, None, .01); lampu(2, -.35, Z[2] + 1.72, e=13)
    kasur("KasurLoteng", -1.05, z3, (.30, .31, .34)); jend(3, .02, z3 + 1.10); C.rbox("MejaLoteng", (1.52, 1.85, z3 + .52), (.72, .45, .05), P.kayu(), c, None, .01); [C.rbox(f"MejaLoteng_Kaki{a}{b}", (1.52 + a * .31, 1.85 + b * .17, z3 + .25), (.05, .05, .50), P.kayu(), c, None, .006) for a in (-1, 1) for b in (-1, 1)]; lampu("Loteng", .02, z3 + 1.90, False)
    # pipa: kaca buram + inti cahaya (skala Z PipaCahaya_Pivot 0->1; posisi Z Cahaya_Titik_Pivot -0.55 -> atas)
    px, py, zb, za = 1.02, .30, -.55, z3 + .42; pm = M("PipaUtama", (.115, .12, .135), .42); pl = M("PipaLain", (.16, .16, .17), .6); batang("Pipa_Lain", (-2.0, .30, -.40), (-2.0, .30, Z[2] + .5), .045, pl, c, None)
    ca = C.make_emit_mat("TL_PipaCahaya", (1, .70, .30), 6); p = C.empty("PipaCahaya_Pivot", (px, py, zb), None, c, .1); C.cylinder("PipaCahaya", (0, 0, (za - zb) / 2), (0, 0, 0), .052, za - zb, ca, p, c, 0, 24); gl = G("KacaPipa", (.55, .60, .68), .15); q = gl.node_tree.nodes["Principled BSDF"]; q.inputs["Alpha"].default_value = .22; C.set_blended(gl); C.cylinder("Pipa_Kaca", (px, py, (za + zb) / 2), (0, 0, 0), .080, za - zb, gl, None, c, 0, 24).visible_shadow = False
    for i in range(5): C.cylinder(f"Pipa_Cincin{i}", (px, py, (-.42, *[z + .02 for z in Z])[i]), (0, 0, 0), .105, .13, pm, None, c, .015)
    batang("Pipa_Ujung", (px, py, za), (px + .30, 1.5, za), .06, pm, c, None); C.sphere("Pipa_Siku", (px, py, za), (.095,) * 3, pm, None, c, 1); C.rbox("WastafelLoteng", (px + .34, 1.62, za + .06), (.44, .36, .15), w, c, None, .05)
    t = C.empty("Cahaya_Titik_Pivot", (px, py, zb), None, c, .1); C.sphere("Cahaya_Titik", (0, 0, 0), (.13,) * 3, C.make_emit_mat("TL_Titik", (1, .82, .50), 16), t, c, 2); C.light("Cahaya_Titik_Lampu", "POINT", (0, -.35, 0), (0, 0, 0), 28, (1, .72, .36), l).parent = t
    B("Tanah", (0, .9, -.72), (9, 4.0, 1.18), M("TanahPotong", (.115, .075, .055), .95), c, .03); bpy.data.objects["Tanah"].location.y = 2.6; B("Tanah_Dasar", (0, 1, -.95), (9, 4, .6), M("TanahPotong2", (.075, .05, .04), .95), c, .02); batang("Pipa_Bawah", (px, py, -.55), (3.6, py, -.60), .075, pm, c, None)
    C.light("Kunci", "AREA", (-4.5, -8, 9), (0, 1, 4), 620, (.70, .80, 1), l, 5); C.light("Isi", "AREA", (5, -7, 3), (0, 1, 3), 160, (1, .82, .62), l, 4); cam("1_rumah", (.5, -15.5, 4.6), (.1, 1, 4.1), 50); cam("2_loteng", (.9, -7.2, 5.0), (.1, 1, 7.4), 62); simpan("potongan_rumah")


# ------------------------------------------------------------ 5. bagian dalam saluran (S02, S18)
def potongan_pipa():
    c, l = mulai("PotonganPipa", (.02, .024, .034)); a = C.new_col("GRP_SumurPenuh"); mb = bata("BataSaluran", (.15, .085, .062), (.07, .062, .055), "silinder", r=.42); bs = PR.besi(); rr = .40
    C.lathe("Sumur_Dinding", [(rr, 0), (rr, -2.2)], mb, None, a, 72, thickness=.0, subsurf=0); PR.bibir(a, None, "Sumur", rr - .015, 3.2); C.torus("Sumur_Cincin", (0, 0, -.01), (0, 0, 0), rr - .01, .022, bs, None, a, 72, 12); [C.torus(f"Sumur_Lumut{i}", (0, 0, -.55 - i * .7), (0, 0, 0), rr, .012, M("KerakSaluran", (.10, .075, .05), .5), None, a, 72, 8) for i in range(2)]
    for i in range(5): z = -.35 - i * .32; batang(f"Sumur_AnakTangga{i}", (-.13, rr - .10, z), (.13, rr - .10, z), .011, PR.karat(), a, None); [batang(f"Sumur_AnakTangga{i}{s}", (s * .13, rr - .10, z), (s * .13, rr + .02, z), .011, PR.karat(), a, None) for s in (-1, 1)]
    o = C.cylinder("Sumur_TutupGeser", (.30, .62, .05), (R(4), R(-5), 0), rr, .03, bs, None, a, .005, 64); C.sphere("Sumur_Tetes", (.05, -.1, -.9), (.007, .007, .012), G("AirTetes", (.5, .62, .7), .03), None, a, 1)
    C.light("Sumur_Langit", "AREA", (0, -.5, 2.6), (0, 0, -1), 60, (.62, .76, 1), l, 2.0, preset="penuh"); C.light("Sumur_Pantul", "AREA", (0, -.1, -1.2), (0, .3, 1), 9, (1, .84, .60), l, .3, preset="penuh"); anchor(a, "Maneh_Atas", (0, .86, 0), 0); anchor(a, "Kamera_Bawah", (0, -.02, -1.55))
    # ruang saluran terbuka ke kamera (-Y), pusat x=6
    b = C.new_col("GRP_SumurBelah"); X, q = 6, 1.05; n1, n2, ns = R(-28), R(208), 72; ang = [n1 + (n2 - n1) * i / ns for i in range(ns + 1)]; vs = [(q * math.cos(w), q * math.sin(w), z) for z in (0, 2.5) for w in ang] + [((q + .22) * math.cos(w), (q + .22) * math.sin(w), z) for z in (0, 2.5) for w in ang]; k = ns + 1
    C.mesh("Belah_Dinding", vs, [(i, i + 1, k + i + 1, k + i) for i in range(ns)] + [(2 * k + i, 3 * k + i, 3 * k + i + 1, 2 * k + i + 1) for i in range(ns)] + [(0, k, 3 * k, 2 * k), (ns, 2 * k + ns, 3 * k + ns, k + ns)], mb, b, None, (X, 0, 0), True)
    C.cylinder("Belah_Lantai", (X, 0, -.05), (0, 0, 0), q + .2, .1, PR.beton(), None, b, .01, 64); C.box("Belah_Alur", (X, 0, .004), (2.0, .26, .012), G("AirJernih", (.10, .17, .22), .02), b, None, 0); C.cylinder("Belah_Langit", (X - .2, .15, 2.56), (0, 0, 0), .36, .02, E("LangitLubang", (.62, .76, 1), 2.2), None, b, 0, 48)
    for i in range(6): z = .5 + i * .32; batang(f"Belah_AnakTangga{i}", (X - .55, .72, z), (X - .27, .84, z), .013, PR.karat(), b, None)
    def mulut(n, w, z, rad, kotor):
        d = Vector((math.cos(w), math.sin(w), 0)); e = C.empty(f"{n}_Root", Vector((X, 0, z)) + d * (q - .13), None, b, .05); e.rotation_euler = (-d).to_track_quat("Z", "Y").to_euler(); pm = M("PipaTanah", (.30, .125, .07), .5)
        C.lathe(f"{n}_Bibir", [(rad, -.30), (rad, 0), (rad * 1.05, .02), (rad * 1.24, .02), (rad * 1.28, 0), (rad * 1.28, -.08), (rad * 1.12, -.10), (rad * 1.12, -.30)], pm, e, b, 48, subsurf=1); C.cylinder(f"{n}_Gelap", (0, 0, -.16), (0, 0, 0), rad * 1.02, .01, M("DalamPipa", (.006, .006, .007), .95), e, b, 0, 48)
        if kotor: [C.sphere(f"{n}_Kerak{i}", (rad * .96 * math.cos(-1.1 - i * .25), rad * .96 * math.sin(-1.1 - i * .25), -.02), (.018, .018, .012), M("KerakSaluran", (.10, .075, .05), .5), e, b, 1) for i in range(5)]
    mulut("MulutPipa", R(58), 1.28, .125, True); mulut("MulutPipaLain", R(122), .62, .095, False); C.empty("ANCHOR_MulutPipa", (X + .49, .78, 1.28), None, b, .1)
    C.light("Belah_Langit_Cahaya", "SPOT", (X - .2, .1, 2.45), (X - .1, 0, 0), 85, (.62, .76, 1), l, spot=95, preset="belah"); C.light("Belah_Isi", "AREA", (X - .6, -2.4, 1.9), (X, .4, 1.1), 65, (.60, .72, 1), l, 1.6, preset="belah"); C.light("Belah_Senter", "SPOT", (X - .22, -.28, 1.15), (X + .49, .80, 1.28), 45, (1, .90, .70), l, spot=34, preset="belah"); anchor(b, "Maneh_Dalam", (X - .42, .05, 0), 68)
    cam("1_dari_dalam", (0, -.02, -1.55), (0, .02, 1), 30, "penuh", (.40, .50, .66), "GRP_SumurBelah"); cam("2_mulut_pipa", (X + .05, -2.55, 1.35), (X + .12, .3, 1.25), 38, "belah", None, "GRP_SumurPenuh"); simpan("potongan_pipa")


# ------------------------------------------------------------ 6. rumah lama: ruang kosong + halaman berkabut (tanpa api, asap, galian)
def rumah_lama():
    c, l = mulai("RumahLama", (.20, .22, .25)); wp = IMG("Wallpaper", "wallpaper"); T = SF("TrimLama", (.42, .37, .29), "wood", .7); kb = SF("PapanLama", (.21, .125, .08), "wood", .65); nt = wp.node_tree; img = next(n for n in nt.nodes if n.type == "TEX_IMAGE"); tc, mp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"); cb, ad = nt.nodes.new("ShaderNodeCombineXYZ"), nt.nodes.new("ShaderNodeMath"); nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], ad.inputs[0]); nt.links.new(mp.outputs[1], ad.inputs[1]); nt.links.new(ad.outputs[0], cb.inputs[0]); nt.links.new(mp.outputs[2], cb.inputs[1]); nt.links.new(cb.outputs[0], img.inputs["Vector"]); nt.nodes["Principled BSDF"].inputs["Roughness"].default_value = .92
    B("Lantai", (0, 0, -.03), (4.4, 5.0, .06), kb, c, 0); B("Plafon", (0, 0, 2.66), (4.4, 5, .04), SF("PlafonLama", (.40, .38, .34), "plaster", .95), c, 0); [B(f"Lantai_Celah{i}", (-2.0 + i * .22, 0, .001), (.012, 5, .003), M("Celah", (.05, .03, .02), .95), c, 0) for i in range(19)]
    e = C.empty("Belakang_Root", (0, 2.5, 0), None, c, .1); dr, jd = (-.75, .25, 0, 2.12), (.85, 1.75, .95, 2.05); tembok("Ruang_Belakang", -2.2, 2.2, 0, 2.65, .22, [dr, jd], wp, c, e); jendela("JLama", jd, c, e, False, None); pintu("PintuBelakang", *dr, c, e, (.40, .37, .32), buka=112, y=.05); boks("Ruang_Sisi", [(-2.3, -2.2, -2.5, 2.5, 0, 2.65), (2.2, 2.3, -2.5, 2.5, 0, 2.65)], wp, c)
    for x0, x1 in ((-2.2, -.80), (.30, 2.2)): B(f"Plint{x0}", ((x0 + x1) / 2, 2.485, .08), (x1 - x0, .03, .16), T, c, .004)
    [B(f"PlintSisi{s}", (s * 2.185, 0, .08), (.03, 5, .16), T, c, .004) for s in (-1, 1)]; C.rbox("Perapian", (-2.02, .6, .62), (.32, 1.25, 1.24), T, c, None, .02); B("Perapian_Lubang", (-1.855, .6, .42), (.012, .66, .72), M("DalamGelap", (.03, .026, .024), .95), c, 0); C.rbox("Perapian_Rak", (-1.98, .6, 1.27), (.46, 1.4, .06), T, c, None, .012); C.rbox("KursiLama_Duduk", (1.55, 1.35, .45), (.44, .42, .05), P.kayu(), c, None, .014); C.rbox("KursiLama_Sandar", (1.55, 1.55, .82), (.40, .04, .30), P.kayu(), c, None, .012); [C.rbox(f"KursiLama_Kaki{a}{b}", (1.55 + a * .18, 1.35 + b * .18, .22 + (b > 0) * .25), (.04, .04, .44 + (b > 0) * .5), P.kayu(), c, None, .006) for a in (-1, 1) for b in (-1, 1)]
    tn = SF("TanahHalaman", (.17, .135, .10), "plaster", .95, scale=.4); B("Halaman_Tanah", (0, 9.2, -.10), (12, 13.0, .1), tn, c, 0); B("Halaman_Tangga", (-.25, 2.95, -.04), (1.3, .5, .1), batu(), c, .01); rnd = random.Random(7); vs, fs = [], []
    for _ in range(2600): x, y, a, h = rnd.uniform(-5, 5), rnd.uniform(3.4, 14), rnd.uniform(0, 6.3), rnd.uniform(.03, .10); q = len(vs); vs += [(x - .01 * math.cos(a), y - .01 * math.sin(a), -.05), (x + .01 * math.cos(a), y + .01 * math.sin(a), -.05), (x + rnd.uniform(-.04, .04), y, -.05 + h)]; fs.append((q, q + 1, q + 2))
    C.mesh("RumputKering", vs, fs, M("RumputKering", (.27, .21, .12), .9), c); [B(f"PagarKayu{i}", (-5 + i * .26, 13.6, .75), (.235, .04, 1.65 + .06 * math.sin(i * 2.1)), SF("KayuPagar", (.20, .17, .15), "wood", .85), c, .006) for i in range(40)]
    pk = M("KulitPohon", (.075, .06, .055), .9); batang("Pohon_Batang", (1.3, 11.2, -.1), (1.1, 11.2, 2.6), .13, pk, c, None)
    for i in range(9): a = i * 2.4; z = 1.5 + i * .14; p0 = Vector((1.18 - (z - 1.5) * .06, 11.2, z)); p1 = p0 + Vector((math.cos(a) * .9, math.sin(a) * .5, .75)); batang(f"Pohon_Dahan{i}", p0, p1, .038, pk, c, None, 8); [batang(f"Pohon_Ranting{i}{s}", p0.lerp(p1, .6), p0.lerp(p1, .6) + Vector((math.cos(a + s) * .5, math.sin(a + s) * .3, .5)), .016, pk, c, None, 6) for s in (-.7, .8)]
    kb_ = C.new_col("GRP_Kabut")
    for i, (y, al) in enumerate(((4.6, .10), (6.6, .18), (8.8, .28), (11.8, .40), (14.2, .9))): o = C.plane(f"Kabut{i}", (0, y, 2.9), (26, 6), C.make_emit_mat(f"TL_Kabut{i}", (.36, .40, .45), 1, al), kb_, None, V); o.visible_shadow = False
    C.light("Halaman_Langit", "AREA", (-.2, 5.2, 3.8), (-.2, 6.5, 0), 260, (.76, .85, 1), l, 5); C.light("Pintu_Cahaya", "AREA", (-.25, 3.1, 1.5), (-.1, -1.5, .3), 70, (.78, .87, 1), l, 1.0); C.light("Ruang_Isi", "AREA", (1.2, -2.0, 2.3), (-.3, 1.5, .8), 16, (1, .82, .62), l, 1.6); cam("1_pintu_belakang", (.75, -2.35, 1.35), (-.25, 2.6, 1.15), 24); cam("2_halaman", (-.25, 1.9, 1.35), (0, 9, .9), 30); simpan("rumah_lama")


# ------------------------------------------------------------ 7. sel kosong
def sel():
    c, l = mulai("Sel", (.010, .012, .018)); m = bata("BataSel", (.34, .34, .35), (.24, .24, .25), "tembok", .40, .20, .94, .75); X, Y, H = 1.3, 1.75, 2.75; jd = (-.35, .35, 1.75, 2.35); dr = (-.45, .45, 0, 2.05); B("Lantai", (0, 0, -.03), (2 * X, 2 * Y, .06), SF("LantaiSel", (.22, .215, .21), "plaster", .7), c, 0)
    e = C.empty("Sel_Belakang_Root", (0, Y, 0), None, c, .1); tembok("Sel_Belakang", -X - .2, X + .2, 0, H, .28, [jd], m, c, e); e = C.empty("Sel_Kanan_Root", (X, .15, 0), None, c, .1); e.rotation_euler.z = R(-90); tembok("Sel_Kanan", -Y + .15 - .0, Y + .15, 0, H, .2, [dr], m, c, e)
    g = C.new_col("GRP_DindingKamera"); boks("Sel_Kiri", [(-X - .2, -X, -Y, Y, 0, H)], m, g); boks("Sel_Depan", [(-X - .2, X + .2, -Y - .2, -Y, 0, H)], m, g); B("Sel_Plafon", (0, 0, H + .02), (2 * X + .4, 2 * Y + .4, .04), SF("PlafonSel", (.36, .36, .36), "plaster", .95), g, 0)
    [batang(f"Jeruji{i}", (-.24 + i * .16, Y + .12, 1.72), (-.24 + i * .16, Y + .12, 2.38), .018, PR.karat(), c, None) for i in range(4)]; batang("Jeruji_Datar", (-.36, Y + .12, 2.05), (.36, Y + .12, 2.05), .014, PR.karat(), c, None); B("Jendela_Ambang", (0, Y + .06, 1.735), (.78, .36, .05), batu(), c)
    p = C.empty("PintuSel_Pivot", (X + .08, .15 + .45, 0), None, c, .1); bj = M("BajaPintu", (.16, .18, .22), .42); C.rbox("PintuSel_Daun", (0, -.45, 1.02), (.07, .89, 2.02), bj, c, p, .012); C.rbox("PintuSel_Lubang", (-.042, -.45, 1.50), (.02, .26, .12), P.hitam(), c, p, .004); C.rbox("PintuSel_Laci", (-.042, -.45, 1.02), (.02, .40, .14), M("BajaPintu2", (.11, .125, .155), .45), c, p, .006); C.rbox("PintuSel_Kunci", (-.05, -.80, 1.02), (.05, .12, .24), P.logam(), c, p, .01)
    for a in range(5): [C.sphere(f"PintuSel_Paku{a}{s}", (-.040, -.45 + s * .40, .16 + a * .43), (.010, .016, .016), P.logam(), p, c, 0, segs=12, rings=8) for s in (-1, 1)]
    p["tutup_deg"], p["buka_deg"] = 0, 78; B("Lorong_Lantai", (X + 1.2, .15, -.03), (2.0, 3, .06), SF("LantaiSel", (.22, .215, .21), "plaster", .7), c, 0); B("Lorong_Dinding", (X + 1.9, .15, H / 2), (.1, 3, H), m, c, 0)
    bs = M("RangkaRanjang", (.10, .11, .13), .45); C.rbox("Ranjang_Papan", (-.86, .55, .40), (.80, 2.0, .06), bs, c, None, .012); [batang(f"Ranjang_Kaki{a}{b}", (-.86 + a * .35, .55 + b * .92, 0), (-.86 + a * .35, .55 + b * .92, .66 if b > 0 else .5), .022, bs, c, None) for a in (-1, 1) for b in (-1, 1)]; C.rbox("Ranjang_Kasur", (-.86, .55, .49), (.76, 1.94, .13), M("KasurSel", (.42, .42, .44), .95), c, None, .045); C.rbox("Ranjang_Bantal", (-.86, 1.28, .60), (.52, .34, .11), M("Bantal", (.72, .69, .62), .9), c, None, .05); C.rbox("Ranjang_Selimut", (-.86, -.12, .575), (.70, .46, .07), M("SelimutSel", (.20, .21, .25), .95), c, None, .03)
    C.rbox("Bangku_Atas", (.72, 1.32, .44), (.36, .36, .05), P.kayu(), c, None, .012); [batang(f"Bangku_Kaki{a}{b}", (.72 + a * .13, 1.32 + b * .13, 0), (.72 + a * .13, 1.32 + b * .13, .43), .018, P.kayu(), c, None) for a in (-1, 1) for b in (-1, 1)]
    q = C.empty("CahayaJendela_Pivot", (0, Y + .12, 2.05), None, c, .1); o = C.light("CahayaJendela", "SPOT", (.35, 2.6, 2.05), (0, 0, 0), 2600, (1, .86, .64), l, spot=26); o.data.shadow_soft_size = .02; o.parent = q; o.location = (.35, 2.35, 1.95); o.rotation_euler = (-Vector(o.location)).to_track_quat("-Z", "Y").to_euler()
    C.light("Lorong_Cahaya", "AREA", (X + 1.1, .15, 2.5), (X - .3, .15, .6), 60, (1, .78, .50), l, .8); C.light("Isi_Sel", "AREA", (-.7, -1.5, 2.6), (.1, .5, .3), 60, (.52, .64, .92), l, 1.6); cam("1_sel", (-.95, -3.1, 3.2), (.12, .55, .62), 28, sembunyi="GRP_DindingKamera"); simpan("sel")


# ------------------------------------------------------------ 8. kantor polisi (ubahan disket-btk)
def kantor_polisi():
    bpy.ops.wm.open_mainfile(filepath=r"D:\Anim\video\disket-btk\assets\SET_kantor_polisi.blend"); D = bpy.data; c, l = D.collections["SET_KantorPolisi"], D.collections["LGT_KantorPolisi"]
    for r in ("KOMPUTER_Root", "PRINTER_Root", "TELEPON_Root", "KALENDER_Root", "KOPI_Root", "KursiManeh"):
        o = D.objects.get(r); [D.objects.remove(k) for k in ([*o.children_recursive, o] if o else [])]
    for o in [q for q in D.objects if q.type == "CAMERA" or q.name.startswith(("Papan_Siluet", "Papan_PakuSiluet", "ANCHOR_", "LGT_LayarCCTV"))]: D.objects.remove(o)
    for m, w in (("DB_LemariBaja", (.20, .205, .23)), ("DB_LemariBajaMuka", (.26, .265, .29)), ("DB_LampuHijauTua", (.24, .05, .035))):   # hijau hanya untuk cangkir
        for n in (D.materials[m].node_tree.nodes if m in D.materials else []):
            if n.type == "MIX" and n.data_type == "RGBA": n.inputs[6].default_value = (*[v * .6 for v in w], 1); n.inputs[7].default_value = (*w, 1)
            if n.type == "AMBIENT_OCCLUSION": n.inputs["Color"].default_value = (*w, 1)
    r = C.empty("MejaTanya", (-.25, .25, 0), None, c, .1); C.rbox("MejaTanya_Atas", (0, 0, .735), (1.05, .80, .045), P.kayu(), c, r, .012); [C.rbox(f"MejaTanya_Kaki{a}{b}", (a * .46, b * .34, .36), (.06, .06, .72), P.kayu(), c, r, .008) for a in (-1, 1) for b in (-1, 1)]
    for n, x, z in (("KursiPelaku", -1.12, 90), ("KursiPolisi", .62, -90)): BS.kursi(c, n, (x, .25, 0), z)
    q = D.objects["LAMPU_Root"]; q.location = (-.12, .53, .758); q.rotation_euler.z = R(20); pasang(c, "telepon", "TELEPON_Root", (1.45, .10, .757), -70); pasang(c, "kalender", "KALENDER_Root", (2.58, .2, 1.45), -90); pasang(c, "map", "MAP_Root", (1.40, .85, .757), -80)
    for n, p, z in (("Pelaku_Duduk", (-1.12, .25, 0), 90), ("Polisi_Duduk", (.62, .25, 0), -90), ("Maneh_Berdiri", (-1.0, -.9, 0), 20), ("Map_Meja", (-.28, .12, .758), 0), ("Formulir_Meja", (-.28, .12, .758), 0), ("KotakBukti_Meja", (.08, .30, .758), 0)): anchor(c, n, p, z)
    C.light("Tanya_Sorot", "SPOT", (-.2, .2, 2.65), (-.2, .25, .7), 95, (1, .80, .52), l, spot=78, preset="tanya"); C.light("Tanya_Belakang", "AREA", (-2.1, 1.6, 2.2), (-1.0, .2, 1.2), 20, (.48, .62, 1), l, .9, preset="tanya")
    cam("1_meja_tanya", (-.2, -2.2, 1.45), (-.25, .4, 1.0), 26, "tanya"); cam("2_map", (-.55, -.45, 1.35), (-.26, .16, .76), 50, "tanya"); D.orphans_purge(do_recursive=True); C.save_blend(C.ASSETS_DIR / "SET_kantor_polisi.blend"); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile(compress=True); print("@@ SET kantor_polisi", len(D.objects), [i.filepath for i in D.images if i.source == "FILE"])


SETS = {f.__name__: f for f in (halaman, jalan_london, koridor, potongan_rumah, potongan_pipa, rumah_lama, sel, kantor_polisi)}
if __name__ == "__main__":
    for n in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else SETS): SETS[n]()
