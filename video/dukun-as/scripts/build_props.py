"""Properti + becak dukun-as -> assets/PROP_dukunas.blend, VEH_becak.blend. blender -b --factory-startup -P scripts/build_props.py
Satu koleksi = satu prop di bawah empty bernama sama (origin di alas, muka ke -Y). *_Pivot untuk animasi; node gambar berlabel IMAGE."""
import math, pathlib, random, sys
import bpy
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import db_clay as C, bt_props as P  # noqa: E402,E401
from mathutils import Vector
R, V = math.radians, P.V; M, SF, G, E, IMG = P.M, P.SF, P.G, P.E, P.IMG
kayu, logam, hitam, kertas, abu = P.kayu, P.logam, P.hitam, P.kertas, P.abu
def kuningan(): return M("KuninganTua", (.55, .36, .11), .32)
def karat(): return M("BesiTua", (.16, .13, .11), .55)


def batang(n, a, b, rad, m, c, r, v=14):
    a, b = Vector(a), Vector(b); d = b - a
    return C.capsule(n, (a + b) / 2, d.to_track_quat("Z", "Y").to_euler(), rad, d.length + rad * .6, m, r, c, 0, v)


# ------------------------------------------------------------ becak (sepeda + gandengan di sisi kiri pengayuh, +X)
def v_becak(c, r):
    cat, m2, kr, jok = M("CatBecak", (.035, .16, .20), .4), M("CatBecakAksen", (.62, .36, .06), .45), M("Karet", (.03, .03, .032), .85), M("JokBecak", (.30, .045, .035), .6)
    def roda(n, x, y, rad=.33):
        p = C.empty(f"Becak_Roda{n}_Pivot", (x, y, rad), r, c, .1)
        C.torus(f"Becak_Ban{n}", (0, 0, 0), (0, R(90), 0), rad - .022, .022, kr, p, c, 48, 10); C.torus(f"Becak_Pelek{n}", (0, 0, 0), (0, R(90), 0), rad - .05, .011, logam(), p, c, 48, 8); C.cylinder(f"Becak_As{n}", (0, 0, 0), (0, R(90), 0), .026, .10, logam(), p, c)
        for k in range(12): a = k * math.pi / 6; batang(f"Becak_Jari{n}{k}", (0, .02 * math.cos(a), .02 * math.sin(a)), (0, (rad - .05) * math.cos(a), (rad - .05) * math.sin(a)), .0032, logam(), c, p, 6)
        return p
    roda("Belakang", 0, .60); st = C.empty("Becak_Stang_Pivot", (0, -.42, .86), r, c, .1)
    dp = roda("Depan", 0, -.62); dp.parent = st; dp.location = (0, -.20, -.53)
    L = lambda n, a, b, w=.018, m=cat, q=r: batang(f"Becak_{n}", a, b, w, m, c, q)
    for s in (-1, 1): L(f"Garpu{s}", (s * .045, -.20, -.53), (s * .035, -.03, -.05), .012, cat, st); L(f"RangkaBlkBawah{s}", (s * .045, .60, .33), (s * .03, -.12, .30), .011); L(f"RangkaBlkAtas{s}", (s * .045, .60, .33), (s * .02, .16, .74), .011)
    L("Leher", (0, -.03, -.06), (0, .06, .20), .017, cat, st); L("StangTengah", (-.22, .04, .21), (.22, .04, .21), .012, logam(), st)
    for s in (-1, 1): L(f"StangUjung{s}", (s * .22, .04, .21), (s * .25, .19, .22), .012, logam(), st); L(f"Grip{s}", (s * .243, .12, .216), (s * .254, .21, .222), .019, hitam(), st)
    L("RangkaBawah", (0, -.44, .78), (0, -.12, .30), .021); L("RangkaAtas", (0, -.42, .86), (0, .14, .70), .019); L("TiangSadel", (0, -.12, .30), (0, .17, .80), .018)
    C.rbox("Becak_Sadel", (0, .17, .825), (.17, .26, .055), jok, c, r, .025); C.sphere("Becak_Lampu", (0, -.13, .10), (.05, .055, .05), logam(), st, c, 1); C.sphere("Becak_LampuKaca", (0, -.165, .10), (.042, .028, .042), E("LampuBecak", (1, .80, .5), 2.2), st, c, 1)
    k = C.empty("Becak_Pedal_Pivot", (0, -.12, .30), r, c, .06); C.cylinder("Becak_Gir", (-.05, 0, 0), (0, R(90), 0), .085, .012, logam(), k, c)
    for s in (-1, 1): L(f"Engkol{s}", (s * .07, 0, 0), (s * .08, 0, s * .13), .010, logam(), k); C.rbox(f"Becak_InjakPedal{s}", (s * .125, 0, s * .13), (.09, .08, .022), hitam(), c, k, .008)
    for z in (.385, .215): L(f"Rantai{z}", (-.05, -.12, z), (-.05, .60, .33 + (z - .30) * .5), .006, hitam())
    # gandengan: bak, jok, atap kanvas lipat
    x0 = .74; roda("Samping", 1.20, .12, .30)
    for y in (-.28, .42): L(f"Sambungan{y}", (0, y, .44 if y < 0 else .50), (1.16, y, .30), .017, m2)
    C.rbox("Becak_Lantai", (x0, 0, .30), (.72, 1.02, .05), cat, c, r, .015); C.rbox("Becak_PapanKaki", (x0, -.52, .43), (.72, .045, .28), cat, c, r, .02, (R(14), 0, 0)); C.rbox("Becak_ListKaki", (x0, -.565, .56), (.74, .05, .04), m2, c, r, .015, (R(14), 0, 0))
    C.rbox("Becak_KotakJok", (x0, .22, .45), (.68, .50, .28), cat, c, r, .02); C.rbox("Becak_Jok", (x0, .20, .620), (.66, .52, .085), jok, c, r, .038); C.rbox("Becak_Sandaran", (x0, .49, .86), (.68, .09, .52), jok, c, r, .04, (R(-8), 0, 0))
    for s in (-1, 1): C.rbox(f"Becak_Sisi{s}", (x0 + s * .345, .16, .56), (.035, .68, .46), cat, c, r, .016); C.rbox(f"Becak_ListSisi{s}", (x0 + s * .345, .16, .80), (.05, .70, .035), m2, c, r, .015)
    kv = SF("KanvasBecak", (.13, .20, .13), "fabric", .85); at = C.empty("Becak_Atap_Pivot", (x0, .50, 1.02), r, c, .1)
    vs, fs, nu, nv = [], [], 20, 12
    for j in range(nv + 1):
        t = j / nv; y, z = .08 - 1.0 * t, .72 + .20 * math.sin(math.pi * min(1, t * 1.1 + .1)) - (.012 if j % 4 == 2 else 0)
        for i in range(nu + 1): u = i / nu * 2 - 1; vs.append((u * .40, y, z - .15 * abs(u) ** 3.2))
    for j in range(nv):
        for i in range(nu): q = j * (nu + 1) + i; fs.append((q, q + 1, q + nu + 2, q + nu + 1))
    o = C.mesh("Becak_AtapKanvas", vs, fs, kv, c, at, smooth=True); so = o.modifiers.new("S", "SOLIDIFY"); so.thickness = .018
    o = C.mesh("Becak_KanvasBelakang", [(-.38, .06, -.16), (.38, .06, -.16), (.38, .08, .60), (.2, .08, .77), (-.2, .08, .77), (-.38, .08, .60)], [(0, 1, 2, 3, 4, 5)], kv, c, at); so = o.modifiers.new("S", "SOLIDIFY"); so.thickness = .012
    for s in (-1, 1):
        for j, y in enumerate((-.88, -.42, .04)): L(f"RusukAtap{s}{j}", (s * .375, 0, -.22), (s * .385, y, (.60, .74, .62)[j]), .011, logam(), at)
    C.empty("ANCHOR_Pengayuh", (0, .15, 0), r, c, .1); C.empty("ANCHOR_Penumpang", (x0, .20, .30), r, c, .1)


# ------------------------------------------------------------ properti
def p_laporan(c, r):
    for i, (x, rz) in enumerate(((-.13, 4), (0, -3), (.13, 6))): C.sheet(f"Laporan{i}", .21, .29, IMG(f"Laporan{i}", f"laporan_{i}"), c, r, (x, i * .02, .003 + i * .003), (0, 0, R(rz)), z=lambda u, v: .006 * math.sin(u * 3.1) * v)
def p_kalender_tahun(c, r):
    C.box("KalTahun_Papan", (0, .008, .20), (.30, .010, .42), kayu(), c, r, .003)
    for i, t in enumerate(range(1997, 1985, -1)):
        p = C.empty(f"KalTahun_{t}_Pivot", (0, .001 - i * .0012, .375), r, c, .03); C.sheet(f"KalTahun_{t}", .27, .3375, IMG(f"Tahun{t}", f"tahun_{t}"), c, p, (0, 0, -.169), V, n=10)
    C.box("KalTahun_Jepit", (0, -.012, .385), (.28, .022, .022), logam(), c, r, .004)
def p_papan_benang(c, r):
    """12 laporan mengarah ke satu rumah. Skala-Z Benang*_Pivot 0->1 = benang menjalar dari laporan ke tengah."""
    C.box("Benang_Gabus", (0, .015, .65), (1.9, .02, 1.3), SF("Gabus", (.42, .26, .13), "plaster", .95, scale=2), c, r, 0)
    for z in (0, 1.3): C.box(f"Benang_BingkaiH{z}", (0, 0, z), (1.98, .05, .05), kayu(), c, r)
    for x in (-.965, .965): C.box(f"Benang_BingkaiV{x}", (x, 0, .65), (.05, .05, 1.34), kayu(), c, r)
    C.plane("Benang_Peta", (0, .003, .65), (.62, .426), IMG("Peta", "peta"), c, r, V); mr = M("BenangMerah", (.50, .015, .012), .7); pk = M("PakuMerah", (.60, .05, .04), .35); pusat = Vector((.06, -.022, .66))
    ik = C.empty("Benang_Rumah_Root", (.06, -.006, .66), r, c, .03); kr = M("KertasIkon", (.80, .74, .58), .85); C.box("Benang_KartuRumah", (0, 0, 0), (.15, .003, .15), kr, c, ik, 0); hr = M("IkonRumah", (.05, .04, .04), .8)
    C.mesh("Benang_IkonRumah", [(-.045, -.003, -.05), (.045, -.003, -.05), (.045, -.003, .005), (.062, -.003, .005), (0, -.003, .055), (-.062, -.003, .005), (-.045, -.003, .005)], [(0, 1, 2, 3, 4, 5, 6)], hr, c, ik)
    C.sphere("Benang_PakuPusat", pusat, (.016,) * 3, pk, r, c, 1); rnd = random.Random(5); i = 0
    for x, z in [(-.78, 1.08), (-.46, 1.10), (-.12, 1.10), (.22, 1.10), (.54, 1.08), (.80, 1.06), (-.78, .22), (-.46, .20), (-.12, .20), (.22, .20), (.54, .22), (.80, .24)]:
        e = C.empty(f"Benang_Laporan{i}_Root", (x, -.004, z), r, c, .03); e.rotation_euler.y = R(rnd.uniform(-5, 5)); C.sheet(f"Benang_Laporan{i}", .19, .262, IMG(f"Laporan{i % 3}", f"laporan_{i % 3}"), c, e, (0, 0, 0), V, n=6)
        q = Vector((x, -.022, z + (-.115 if z > .6 else .115))); C.sphere(f"Benang_Paku{i}", q, (.011,) * 3, pk, r, c, 1)
        d = pusat - q; pv = C.empty(f"Benang{i}_Pivot", q, r, c, .02); pv.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); C.cylinder(f"Benang{i}", (0, 0, d.length / 2), (0, 0, 0), .0032, d.length, mr, pv, c, 0, 8); i += 1
def lipatan(c, r, n, loc, warna, w=.26, d=.20, h=.035, rz=0):
    e = C.empty(f"{n}_Root", loc, r, c, .03); e.rotation_euler.z = R(rz); m = C.make_clay_mat(f"DA_{n}", warna, .9, 0, .08)
    for k in range(3): C.rbox(f"{n}_Lipat{k}", (0, k * .004, h * (k + .5) / 3), (w - k * .006, d - k * .008, h / 3 * 1.05), m, c, e, h / 6.5)
def p_kotak_bukti(c, r):
    """Peti kayu: baju terlipat, perhiasan, selendang penumpang di paling atas. Tutup: Peti_Tutup_Pivot (rotasi X; di dalam lemari maksimal -88 derajat)."""
    k, W, D, H = SF("KayuPeti", (.20, .105, .05), "wood", .6), .70, .44, .30
    for n, l, s in (("Depan", (0, -D / 2, H / 2), (W, .025, H)), ("Belakang", (0, D / 2, H / 2), (W, .025, H)), ("Kiri", (-W / 2, 0, H / 2), (.025, D, H)), ("Kanan", (W / 2, 0, H / 2), (.025, D, H)), ("Dasar", (0, 0, .012), (W, D, .024))): C.box(f"Peti_{n}", l, s, k, c, r, .005)
    for x in (-.24, .24): C.box(f"Peti_Plat{x}", (x, -D / 2 - .014, H / 2), (.045, .006, H * .96), karat(), c, r, .002)
    t = C.empty("Peti_Tutup_Pivot", (0, D / 2, H), r, c, .06); t.rotation_euler.x = R(-104); C.box("Peti_Tutup", (0, -D / 2, .02), (W + .03, D + .03, .035), k, c, t, .008); C.box("Peti_Kait", (0, -D - .018, .0), (.06, .012, .07), kuningan(), c, t, .004)
    C.box("Peti_Alas", (0, 0, .13), (W - .04, D - .04, .02), M("KainAlas", (.12, .10, .09), .95), c, r, 0)
    for i, (x, y, w, rz) in enumerate(((-.19, .06, (.16, .26, .36), 4), (.17, .07, (.42, .34, .40), -5), (-.18, .05, (.55, .50, .38), -3), (.18, .06, (.22, .32, .20), 5))): lipatan(c, r, f"BajuLipat{i}", (x, y, .14 + .037 * (i // 2)), w, rz=rz)
    e = C.empty("Selendang_Root", (-.17, .02, .218), r, c, .05); C.sheet("Selendang_Kain", .27, .30, IMG("Selendang", "selendang"), c, e, z=lambda u, v: .012 + .010 * math.sin(u * 9) * math.sin(v * 5 + 1) - .030 * max(0, .22 - v) / .22, n=30).modifiers.new("S", "SOLIDIFY").thickness = .006
    for i in range(13): C.cylinder(f"Selendang_Rumbai{i}", (-.126 + i * .021, -.158, -.022), (R(62), 0, 0), .0035, .035, M("RumbaiSelendang", (.62, .40, .14), .9), e, c, 0, 6)
    em = M("EmasPudar", (.62, .40, .09), .25)
    for i, (x, y, q, z) in enumerate(((.10, -.12, .034, .152), (.145, -.135, .034, .158), (.20, -.10, .030, .152), (.25, -.14, .012, .150), (.06, -.17, .011, .150))): C.torus(f"Perhiasan_Gelang{i}", (x, y, z), (R(6 * i), R(5), 0), q, .0035 if q > .02 else .002, em, r, c, 40, 8)
    for i in range(26): a = i / 25 * 5.2; C.sphere(f"Perhiasan_Kalung{i}", (.235 + .055 * math.cos(a), -.03 + .035 * math.sin(a), .222), (.0052,) * 3, em, r, c, 0, segs=8, rings=6)
def p_mesin_tik(c, r):
    b = M("MesinTik", (.10, .14, .13), .45); C.rbox("Tik_Badan", (0, .05, .07), (.36, .30, .12), b, c, r, .03); C.rbox("Tik_Depan", (0, -.12, .035), (.36, .16, .06), b, c, r, .02, (R(8), 0, 0)); g = C.empty("Tik_Gandar_Pivot", (0, .10, .155), r, c, .05)
    C.cylinder("Tik_Rol", (0, 0, 0), (0, R(90), 0), .024, .38, hitam(), g, c)
    for s in (-1, 1): C.cylinder(f"Tik_Kenop{s}", (s * .205, 0, 0), (0, R(90), 0), .027, .025, b, g, c)
    C.sheet("Tik_Kertas", .21, .24, IMG("Keterangan", "keterangan"), c, g, (0, .028, .128), (R(80), 0, 0), z=lambda u, v: -.02 * (1 - v) ** 2)
    for j in range(4):
        for i in range(11): C.cylinder(f"Tik_Tuts{j}{i}", (-.14 + i * .027 + j * .006, -.175 + j * .033, .072 + j * .011), (R(8), 0, 0), .0105, .010, M("TutsTik", (.70, .65, .54), .5), r, c, .002, 14)
def p_petromaks(c, r):
    k = kuningan(); C.lathe("Petro_Tangki", [(.02, .0), (.085, .003), (.092, .035), (.07, .075), (.03, .088)], k, r, c, 40, subsurf=1); C.cylinder("Petro_Dudukan", (0, 0, .105), (0, 0, 0), .058, .014, k, r, c)
    C.sphere("Petro_Kaos", (0, 0, .165), (.022, .022, .032), E("PetroNyala", (1, .66, .30), 22), r, c, 1); kc = C.lathe("Petro_Kaca", [(.052, .112), (.056, .165), (.052, .225)], G("KacaLampu", (.9, .9, .9), .05), r, c, 32, subsurf=1); kc.visible_shadow = False
    q = kc.data.materials[0].node_tree.nodes["Principled BSDF"]; q.inputs["Alpha"].default_value = .12; C.set_blended(kc.data.materials[0])
    for i in range(4): a = i * math.pi / 2 + .78; batang(f"Petro_Kawat{i}", (.062 * math.cos(a), .062 * math.sin(a), .11), (.062 * math.cos(a), .062 * math.sin(a), .23), .003, k, c, r, 8)
    C.lathe("Petro_Tudung", [(.012, .285), (.05, .27), (.088, .235), (.090, .228)], k, r, c, 40, thickness=.004, subsurf=1); o = C.torus("Petro_Gantungan", (0, 0, .235), V, .098, .003, logam(), r, c); o.scale = (1, 1.15, 1)
    C.light("Petro_Cahaya", "POINT", (0, 0, .165), (0, 0, 0), 13, (1, .66, .34), c).parent = r
    for o in c.objects:
        if o.name.startswith("Petro_"): o.visible_shadow = False
def p_lilin(c, r):
    C.cylinder("Lilin_Piring", (0, 0, .006), (0, 0, 0), .050, .012, M("PiringLilin", (.42, .24, .14), .75), r, c, .004); C.lathe("Lilin_Batang", [(.026, .010), (.025, .09), (.021, .108), (.004, .104)], M("LilinPutih", (.84, .78, .64), .5, .2), r, c, 24, subsurf=1)
    C.cylinder("Lilin_Sumbu", (0, 0, .113), (0, 0, 0), .002, .018, hitam(), r, c, 0, 8); C.lathe("Lilin_Api", [(.001, .112), (.009, .125), (.007, .142), (.0008, .168)], E("ApiLilin", (1, .56, .16), 14), r, c, 16, subsurf=1)
def p_cangkul(c, r):
    batang("Cangkul_Gagang", (0, 0, .02), (0, 0, 1.10), .018, SF("KayuGagang", (.40, .25, .12), "wood", .7), c, r); C.rbox("Cangkul_Mata", (0, -.13, 1.03), (.19, .26, .012), karat(), c, r, .004, (R(22), 0, 0)); C.cylinder("Cangkul_Cincin", (0, 0, 1.075), (0, 0, 0), .030, .07, karat(), r, c)
def p_sekop(c, r):
    batang("Sekop_Gagang", (0, 0, .30), (0, 0, 1.12), .017, SF("KayuGagang", (.40, .25, .12), "wood", .7), c, r); batang("Sekop_Pegangan", (-.07, 0, 1.13), (.07, 0, 1.13), .017, karat(), c, r)
    vs, fs = [], []
    for j in range(9):
        for i in range(9): u, v = i / 4 - 1, j / 8; w = .115 * (1 if v > .4 else math.sqrt(max(.0, 1 - ((.4 - v) / .4) ** 2)) * .75 + .25); vs.append((u * w, .030 * (1 - u * u) * (w / .115) ** 2 - .02 * v, v * .34))
    for j in range(8):
        for i in range(8): q = j * 9 + i; fs.append((q, q + 1, q + 10, q + 9))
    C.mesh("Sekop_Mata", vs, fs, karat(), c, r, smooth=True).modifiers.new("S", "SOLIDIFY").thickness = .006
def p_garis_polisi(c, r):
    for x in (-1.5, 1.5): batang(f"GarisPol_Tiang{x}", (x, 0, 0), (x, 0, 1.05), .022, kayu(), c, r)
    C.sheet("GarisPol_Pita", 3.0, .09, IMG("GarisPolisi", "garis_polisi"), c, r, (0, -.026, .88), V, n=24).data.transform(__import__("mathutils").Matrix.Identity(4))
    for v in bpy.data.objects["GarisPol_Pita"].data.vertices: v.co.y -= .07 * (1 - (v.co.x / 1.5) ** 2)
def p_palu_sidang(c, r):
    k = SF("KayuPalu", (.28, .11, .05), "wood", .35); C.cylinder("Palu_Alas", (0, 0, .016), (0, 0, 0), .075, .032, k, r, c, .006); p = C.empty("Palu_Pivot", (.24, 0, .075), r, c, .04)
    C.cylinder("Palu_Kepala", (-.24, 0, 0), (0, 0, 0), .036, .10, k, p, c, .008); [C.torus(f"Palu_Ring{z}", (-.24, 0, z), (0, 0, 0), .036, .004, kuningan(), p, c) for z in (-.026, .026)]; batang("Palu_Gagang", (-.21, 0, 0), (.03, 0, 0), .011, k, c, p)
def p_borgol(c, r):
    for s in (-1, 1): C.torus(f"Borgol_Gelang{s}", (s * .062, 0, .008), (0, 0, 0), .034, .0062, logam(), r, c); C.rbox(f"Borgol_Kunci{s}", (s * .024, 0, .008), (.022, .034, .014), logam(), c, r, .004)
    for i in range(3): C.torus(f"Borgol_Rantai{i}", ((i - 1) * .011, 0, .008), (R(90 * (i % 2)), 0, 0), .0075, .002, logam(), r, c, 20, 8)
def p_senter(c, r):
    C.cylinder("Senter_Badan", (0, 0, 0), V, .021, .16, logam(), r, c); C.cone("Senter_Kepala", (0, -.10, 0), (R(90), 0, 0), .036, .022, .06, logam(), r, c); C.cylinder("Senter_Kaca", (0, -.130, 0), V, .032, .004, E("SenterNyala", (1, .92, .75), 8), r, c, 0)
    for i in range(5): C.torus(f"Senter_Alur{i}", (0, .01 + i * .015, 0), V, .021, .0018, hitam(), r, c, 30, 6)
    C.light("Senter_Cahaya", "SPOT", (0, -.14, 0), (0, -1, 0), 60, (1, .92, .76), c, spot=42, preset="senter").parent = r
    for o in c.objects: o.visible_shadow = False
def p_berkas_henti(c, r):
    P.map_kasus(c, r, 0); e = C.empty("Berkas_Root", (0, 0, .012), r, c, .03); C.sheet("Berkas_Lembar", .20, .275, IMG("Dihentikan", "dihentikan"), c, e); bpy.data.objects["Map0_Sampul_Pivot"].rotation_euler.y = R(-165)
def p_hp(c, r): P.p_hp(c, r)
def p_lampu_sorot(c, r):
    for i in range(3): a = i * 2.094; batang(f"Sorot_Kaki{i}", (0, 0, .75), (.42 * math.cos(a), .42 * math.sin(a), 0), .014, karat(), c, r)
    batang("Sorot_Tiang", (0, 0, .7), (0, 0, 1.55), .016, karat(), c, r); k = C.empty("Sorot_Kepala_Pivot", (0, 0, 1.62), r, c, .06); k.rotation_euler.x = R(24); C.rbox("Sorot_Rumah", (0, .03, 0), (.34, .12, .24), M("KuningKerja", (.62, .38, .03), .5), c, k, .02); C.box("Sorot_Kaca", (0, -.034, 0), (.30, .008, .20), E("SorotNyala", (1, .88, .66), 6), c, k, 0)
    C.light("Sorot_Cahaya", "SPOT", (0, -.06, 0), (0, -1, 0), 500, (1, .86, .64), c, spot=85, preset="malam").parent = k
def p_tangan_maneh(c, r): P.tangan(c, r, "TManeh", M("KulitManeh", (.80, .56, .40), .64, .14), M("KulitManeh", (.80, .56, .40), .64, .14), "tunjuk")
def p_tangan_polisi(c, r): P.tangan(c, r, "TPolisi", M("KulitPolisi", (.66, .46, .33), .64, .14), M("SeragamCoklat", (.42, .30, .16), .75), "jepit")
def p_map(c, r): P.p_map(c, r)
def p_arsip(c, r): P.p_arsip(c, r)

PROPS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("p_")}


def main():
    for f, tb, pre in (("PROP_dukunas", PROPS, "PROP_"), ("VEH_becak", {"becak": v_becak}, "VEH_")):
        C.clear_scene(); C.world((.05, .055, .065))
        for i, (n, fn) in enumerate(tb.items()): P.pasang(fn, pre + n, C.new_col(pre + n), ((i % 6) * 4, (i // 6) * 4, 0))
        for n, a in (("PROP_kotak_bukti", (.4, -1, 1.0)), ("PROP_laporan", (.1, -.6, 1)), ("PROP_berkas_henti", (.1, -.6, 1)), ("PROP_papan_benang", (.15, -1, .1)), ("PROP_mesin_tik", (.4, -1, .7)), ("PROP_borgol", (.2, -.8, 1)), ("VEH_becak", (.9, -1, .45))):
            if n in bpy.data.collections: bpy.data.collections[n]["arah_qa"] = a
        C.save_blend(C.ASSETS_DIR / f"{f}.blend"); print("@@", f, len(bpy.data.objects))


if __name__ == "__main__": main()
