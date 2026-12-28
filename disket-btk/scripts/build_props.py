"""Properti dan kendaraan disket-btk -> assets/PROP_disketbtk.blend, assets/VEH_disketbtk.blend (Blender 5.2+, Eevee, 60 fps).
Run: blender -b --factory-startup --python scripts/build_props.py

Tiap fungsi p_* membuat satu prop di bawah root empty (origin di dasar, muka ke -Y) dan dipakai ulang oleh build_sets.py.
Pivot *_Pivot untuk animasi. Layar dan kertas memakai node gambar berlabel "IMAGE": ganti node.image di shot builder.
"""
import math, pathlib, random, sys
import bpy
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import db_clay as C  # noqa: E402
R = math.radians
UI = C.TEX_DIR / "ui"
V = (R(90), 0, 0)  # bidang tegak menghadap -Y


def M(n, c, r=0.6, sss=0.0): return C.make_clay_mat(f"DB_{n}", c, r, sss)
def SF(n, c, mode, r=0.75, **k): return bpy.data.materials.get(f"DB_{n}") or C.make_surface_mat(f"DB_{n}", c, r, mode, **k)
def G(n, c, r=0.15): return bpy.data.materials.get(f"DB_{n}") or C.make_glossy_mat(f"DB_{n}", c, r)
def E(n, c, s): return bpy.data.materials.get(f"DB_{n}") or C.make_emit_mat(f"DB_{n}", c, s)
def IMG(n, f, e=0.0): return bpy.data.materials.get(f"IMG_{n}") or C.make_image_mat(f"IMG_{n}", UI / f"{f}.png", e)
def krem(): return M("PlastikKrem", (0.62, 0.57, 0.46), 0.5)
def abu(): return M("AbuGelap", (0.13, 0.14, 0.15), 0.5)
def hitam(): return M("Hitam", (0.025, 0.025, 0.03), 0.45)
def logam(): return M("Logam", (0.42, 0.43, 0.45), 0.35)
def kardus(): return M("Kardus", (0.50, 0.33, 0.18), 0.85)
def kertas(): return M("Kertas", (0.80, 0.76, 0.66), 0.85)
def kayu(): return SF("Kayu", (0.30, 0.17, 0.09), "wood", 0.55)


# ------------------------------------------------------------ properti kunci
def p_disket(c, r):
    ungu, u2 = M("DisketUngu", (0.26, 0.09, 0.50), 0.42), M("DisketUnguTua", (0.15, 0.05, 0.30), 0.5)
    w, t, h = 0.090, 0.0036, 0.094
    C.rbox("Disket_Badan", (0, 0, h / 2), (w, t, h), ungu, c, r, 0.0016)
    for s in (-1, 1):
        y = s * (t / 2 + 0.0002)
        C.rbox(f"Disket_Bingkai{s}", (0, y, 0.066), (0.072, 0.0006, 0.050), u2, c, r, 0.0002)
        C.rbox(f"Disket_Label{s}", (0, y * 1.2, 0.067), (0.066, 0.0006, 0.044), M("Label", (0.86, 0.83, 0.74), 0.8), c, r, 0.0002)
    p = C.empty("Disket_Penutup_Pivot", (0, 0, 0), r, c, 0.01)
    C.rbox("Disket_Penutup", (0.006, 0, 0.0155), (0.046, t + 0.0016, 0.031), logam(), c, p, 0.0006)
    C.rbox("Disket_Celah", (-0.008, 0, 0.0155), (0.010, t + 0.002, 0.022), hitam(), c, p, 0.0003)
    C.cylinder("Disket_Poros", (0, t / 2 + 0.0004, 0.036), V, 0.012, 0.0012, logam(), r, c, bevel=0.0003)
    for x in (-0.039, 0.039): C.box(f"Disket_Lubang{x}", (x, 0, 0.088), (0.004, t + 0.0008, 0.004), hitam(), c, r, 0)


def p_surat(c, r):
    m = IMG("Surat", "surat")
    C.sheet("Surat_Lembar", 0.20, 0.28, m, c, r, (0, 0, 0.004), z=lambda u, v: 0.016 * abs(math.sin(v * 3 * math.pi)) + 0.004 * math.sin(u * 3))
    a = M("Amplop", (0.70, 0.62, 0.46), 0.85)
    e = C.empty("Amplop_Pivot", (0.27, 0, 0), r, c, 0.03)
    C.rbox("Amplop_Badan", (0, 0, 0.004), (0.23, 0.12, 0.006), a, c, e, 0.002)
    C.mesh("Amplop_Lidah", [(-0.112, 0.058, 0.0085), (0.112, 0.058, 0.0085), (0, -0.012, 0.0095)], [(0, 2, 1)], M("AmplopTua", (0.56, 0.48, 0.34), 0.85), c, e)


def p_sereal(c, r):
    m = M("SerealSisi", (0.74, 0.33, 0.06), 0.75)
    w, d, h = 0.20, 0.07, 0.29
    for n, l, s in (("Depan", (0, -d / 2, h / 2), (w, .003, h)), ("Belakang", (0, d / 2, h / 2), (w, .003, h)), ("Kiri", (-w / 2, 0, h / 2), (.003, d, h)), ("Kanan", (w / 2, 0, h / 2), (.003, d, h)), ("Dasar", (0, 0, .002), (w, d, .003))):
        C.box(f"Sereal_{n}", l, s, m, c, r, 0.0008)
    C.plane("Sereal_Gambar", (0, -d / 2 - 0.002, h / 2), (w * .985, h * .985), IMG("Sereal", "sereal"), c, r, V)
    for n, y, sg in (("Depan", -d / 2, 1), ("Belakang", d / 2, -1)):
        p = C.empty(f"Sereal_Tutup{n}_Pivot", (0, y, h), r, c, 0.03)
        C.box(f"Sereal_Tutup{n}", (0, sg * d * .27, 0), (w, d * .54, .002), m, c, p, 0)
        p.rotation_euler.x = R(sg * 62)


def p_paket(c, r):
    m, w, h = kardus(), 0.36, 0.20
    for n, l, s in (("Depan", (0, -w / 2, h / 2), (w, .006, h)), ("Belakang", (0, w / 2, h / 2), (w, .006, h)), ("Kiri", (-w / 2, 0, h / 2), (.006, w, h)), ("Kanan", (w / 2, 0, h / 2), (.006, w, h)), ("Dasar", (0, 0, .003), (w, w, .006))):
        C.box(f"Paket_{n}", l, s, m, c, r, 0.002)
    for n, l, s, ax, sg in (("Depan", (0, -w / 2, h), (0, w * .25, 0), 0, 1), ("Belakang", (0, w / 2, h), (0, -w * .25, 0), 0, -1), ("Kiri", (-w / 2, 0, h), (w * .25, 0, 0), 1, -1), ("Kanan", (w / 2, 0, h), (-w * .25, 0, 0), 1, 1)):
        p = C.empty(f"Paket_Lidah{n}_Pivot", l, r, c, 0.04)
        C.box(f"Paket_Lidah{n}", s, (w, w * .5, .004) if ax == 0 else (w * .5, w, .004), m, c, p, 0.001)
        p["buka_deg"] = sg * 125  # 0 = tertutup
    C.box("Paket_Lakban", (0, 0, h + .004), (.05, w + .004, .001), M("Lakban", (0.66, 0.52, 0.30), 0.35), c, r, 0)
    C.box("Paket_Label", (.09, -w / 2 - .004, .12), (.12, .002, .08), kertas(), c, r, 0)


# ------------------------------------------------------------ komputer dan kantor
def monitor(c, r, layar="pc_ikon", nama="Monitor", kenop=False, gelap=False):
    m = abu() if gelap else krem()
    C.rbox(f"{nama}_Kaki", (0, .05, .02), (.26, .26, .04), m, c, r, .015)
    C.rbox(f"{nama}_Leher", (0, .05, .055), (.13, .15, .05), m, c, r, .015)
    C.rbox(f"{nama}_Depan", (0, -.10, .265), (.44, .10, .38), m, c, r, .028)
    C.rbox(f"{nama}_Tabung", (0, .08, .27), (.36, .32, .31), m, c, r, .06)
    C.rbox(f"{nama}_Bibir", (0, -.152, .285), (.372, .012, .286), hitam(), c, r, .005)
    n = 16
    vs, uv = [], []
    for j in range(n + 1):
        for i in range(n + 1):
            u, v = i / n, j / n
            vs.append(((u - .5) * .344, -.160 - .010 * (1 - (2 * u - 1) ** 2) * (1 - (2 * v - 1) ** 2), (v - .5) * .258)); uv.append((u, v))
    C.mesh(f"{nama}_Layar", vs, [(j * 17 + i, j * 17 + i + 1, j * 17 + i + 18, j * 17 + i + 17) for j in range(n) for i in range(n)], IMG(f"Layar_{nama}", layar, 1.3), c, r, (0, 0, .285), True, uv)
    for k in range(3 if kenop else 1): C.cylinder(f"{nama}_Kenop{k}", (.17 - k * .05, -.158, .105), V, .015 if kenop else .008, .02, abu() if not gelap else logam(), r, c, bevel=.003)


def p_komputer(c, r):
    monitor(c, r)
    k = C.empty("CPU_Root", (.40, 0, 0), r, c, .05)
    C.rbox("CPU_Badan", (0, .02, .21), (.19, .42, .42), krem(), c, k, .014)
    C.rbox("CPU_DriveCD", (0, -.192, .365), (.15, .008, .042), M("KremTua", (.50, .46, .37)), c, k, .003)
    C.rbox("CPU_PanelDisket", (0, -.192, .295), (.118, .010, .036), M("KremTua", (.50, .46, .37)), c, k, .003)
    C.box("CPU_SlotDisket", (0, -.198, .299), (.096, .006, .007), hitam(), c, k, 0)
    C.box("CPU_Eject", (.036, -.199, .284), (.014, .006, .006), krem(), c, k, .001)
    C.box("CPU_LampuDisket", (-.040, -.199, .284), (.008, .004, .004), E("LampuHijau", (.2, 1, .35), 6), c, k, 0)
    C.cylinder("CPU_Tombol", (0, -.194, .20), V, .013, .01, logam(), k, c, bevel=.002)
    for i in range(5): C.box(f"CPU_Kisi{i}", (0, -.191, .06 + i * .016), (.11, .004, .005), abu(), c, k, 0)
    e = C.empty("ANCHOR_SlotDisket", (0, -.198, .299), k, c, .03); e.rotation_euler = (R(-90), 0, 0)
    C.rbox("Keyboard", (-.02, -.33, .012), (.43, .15, .022), krem(), c, r, .006)
    tut = M("Tuts", (.76, .72, .62), .55)
    for j in range(5):
        for i in range(14):
            if j == 0 and 3 <= i <= 9: continue
            C.box(f"Tuts_{j}_{i}", (-.215 + i * .030, -.385 + j * .027, .027), (.025, .022, .010), tut, c, r, .002)
    C.box("Tuts_Spasi", (-.035, -.385, .027), (.205, .022, .010), tut, c, r, .002)
    C.sphere("Mouse", (.30, -.33, .012), (.030, .050, .020), krem(), r, c, 1)
    C.box("Mouse_Garis", (.30, -.358, .0285), (.002, .036, .003), abu(), c, r, 0, (R(18), 0, 0))


def p_monitor_cctv(c, r): monitor(c, r, "siaran_0", "CCTV", True, True)


def p_printer(c, r):
    C.rbox("Printer_Badan", (0, 0, .11), (.44, .34, .20), krem(), c, r, .03)
    C.rbox("Printer_Atas", (0, .03, .225), (.36, .22, .035), M("KremTua", (.50, .46, .37)), c, r, .012)
    C.box("Printer_Mulut", (0, -.170, .13), (.30, .01, .03), hitam(), c, r, 0)
    C.box("Printer_Baki", (0, -.25, .085), (.28, .18, .010), abu(), c, r, .004, (R(-8), 0, 0))
    C.sheet("Printer_KertasKeluar", .21, .20, kertas(), c, r, (0, -.24, .112), z=lambda u, v: .02 * math.sin(v * 2.4))
    C.sheet("Printer_KertasMasuk", .21, .24, kertas(), c, r, (0, .14, .33), (R(72), 0, 0))
    for i, m in enumerate((E("LampuHijau", (.2, 1, .35), 6), abu(), abu())): C.cylinder(f"Printer_Tombol{i}", (.15 + i * .022, -.171, .19), V, .007, .008, m, r, c, bevel=.001)


def p_kopi(c, r):
    m = M("Cangkir", (.72, .70, .64), .3)
    C.lathe("Kopi_Cangkir", [(.030, .002), (.040, .02), (.042, .085), (.038, .087), (.036, .02), (.001, .012)], m, r, c, 40, subsurf=1)
    C.torus("Kopi_Gagang", (.050, 0, .046), (R(90), 0, 0), .024, .006, m, r, c)
    C.cylinder("Kopi_Isi", (0, 0, .076), (0, 0, 0), .0375, .002, G("Kopi", (.05, .02, .008), .08), r, c, bevel=0)


def p_telepon(c, r):
    m = abu()
    C.rbox("Telepon_Badan", (0, 0, .03), (.20, .22, .055), m, c, r, .018, (R(6), 0, 0))
    g = C.empty("Telepon_Gagang_Pivot", (-.055, 0, .075), r, c, .04)
    C.rbox("Telepon_Gagang", (0, 0, .012), (.038, .20, .024), m, c, g, .011)
    for y in (-.08, .08): C.rbox(f"Telepon_Corong{y}", (0, y, -.002), (.052, .05, .028), m, c, g, .012)
    for j in range(4):
        for i in range(3): C.box(f"Telepon_Angka{j}{i}", (.015 + i * .027, -.065 + j * .026, .056 + j * .0028), (.019, .017, .010), M("Tuts", (.76, .72, .62), .55), c, r, .003, (R(6), 0, 0))


def p_lampu(c, r):
    m = M("LampuHijauTua", (.06, .20, .14), .35)
    C.cylinder("Lampu_Alas", (0, 0, .012), (0, 0, 0), .085, .024, m, r, c, bevel=.006)
    C.capsule("Lampu_Lengan1", (0, .05, .15), (R(-22), 0, 0), .008, .28, logam(), r, c)
    C.capsule("Lampu_Lengan2", (0, .035, .345), (R(52), 0, 0), .008, .20, logam(), r, c)
    k = C.empty("Lampu_Kepala_Pivot", (0, -.05, .41), r, c, .04); k.rotation_euler = (R(-28), 0, 0)
    C.lathe("Lampu_Kap", [(.022, .05), (.035, .045), (.085, -.045)], m, k, c, 40, thickness=.004, subsurf=1)
    C.sphere("Lampu_Bohlam", (0, 0, -.012), (.026, .026, .03), E("Bohlam", (1, .74, .42), 14), k, c, 1)
    C.light("Lampu_Cahaya", "SPOT", (0, 0, -.03), (0, 0, -1), 22, (1, .74, .45), c, spot=110).parent = k


def p_kalender(c, r):
    C.box("Kalender_Papan", (0, .006, .20), (.30, .010, .42), M("PapanKalender", (.34, .20, .11), .7), c, r, .003)
    for i in (2, 1, 0):
        p = C.empty(f"Kalender_Lembar{i}_Pivot", (0, -.002 - (2 - i) * .003, .375), r, c, .03)
        C.sheet(f"Kalender_Lembar{i}", .27, .3375, IMG(f"Kalender{i}", f"kalender_{i}"), c, p, (0, 0, -.169), V)
    C.box("Kalender_Jepit", (0, -.008, .385), (.28, .016, .022), logam(), c, r, .004)


# ------------------------------------------------------------ arsip
def map_kasus(c, r, i=0, warna=(.62, .44, .20)):
    m = M(f"Map{round(warna[0]*100)}", warna, .85)
    C.box(f"Map{i}_Belakang", (0, 0, .002), (.23, .31, .003), m, c, r, .001)
    C.box(f"Map{i}_Tab", (.06, .162, .002), (.08, .022, .003), m, c, r, .001)
    C.box(f"Map{i}_Isi", (0, -.002, .006), (.215, .29, .006), kertas(), c, r, .001)
    p = C.empty(f"Map{i}_Sampul_Pivot", (-.115, 0, .010), r, c, .03)
    C.box(f"Map{i}_Sampul", (.115, 0, 0), (.23, .30, .003), m, c, p, .001)


def p_map(c, r): map_kasus(c, r)


def p_arsip(c, r):
    rnd, z = random.Random(3), 0
    for i in range(17):
        f = i / 16
        h = rnd.uniform(.012, .034)
        w = (.42 + .20 * f, .28 + .22 * f, .09 + .15 * f)
        e = C.empty(f"Arsip{i}_Pivot", (rnd.uniform(-.014, .014), rnd.uniform(-.014, .014), z), r, c, .02); e.rotation_euler = (0, 0, R(rnd.uniform(-7, 7)))
        mk = M(f"KertasTua{i//4}", (.52 + .06 * (i // 4), .42 + .075 * (i // 4), .24 + .09 * (i // 4)), .9)
        C.box(f"Arsip{i}_Isi", (0, 0, h / 2), (.215, .29, h * .8), mk, c, e, .001)
        for s, zz in (("Bawah", .0015), ("Atas", h - .0015)): C.box(f"Arsip{i}_{s}", (0, 0, zz), (.23, .31, .003), M(f"MapTua{i//4}", w, .9), c, e, .001)
        z += h + .001
    m = C.empty("Arsip_MapBaru_Pivot", (0, 0, z), r, c, .04); map_kasus(c, m, 99)


def p_laci_katalog(c, r):
    k, W, H, D = kayu(), .54, .60, .42
    C.rbox("Katalog_Belakang", (0, D / 2, H / 2), (W, .02, H), k, c, r, .004)
    for i in range(4): C.box(f"Katalog_Tegak{i}", (-W / 2 + i * W / 3, 0, H / 2), (.018, D, H), k, c, r, .003)
    for j in range(5): C.box(f"Katalog_Datar{j}", (0, 0, j * H / 4), (W + .018, D, .018), k, c, r, .003)
    for j in range(4):
        for i in range(3):
            buka = (i, j) == (1, 2)
            p = C.empty("Katalog_LaciBuka_Pivot" if buka else f"Katalog_Laci{i}{j}", (-W / 3 + i * W / 3, -D / 2, (j + .5) * H / 4), r, c, .03)
            C.rbox(f"Katalog_Muka{i}{j}", (0, -.006, 0), (W / 3 - .024, .018, H / 4 - .024), SF("KayuMuka", (.40, .24, .12), "wood", .5), c, p, .004)
            C.box(f"Katalog_Label{i}{j}", (0, -.017, .018), (.07, .003, .03), kertas(), c, p, 0)
            C.sphere(f"Katalog_Tarik{i}{j}", (0, -.026, -.028), (.011, .013, .011), M("Kuningan", (.62, .42, .14), .3), p, c, 1)
            if buka:
                p.location.y -= .30
                for sx in (-1, 1): C.box(f"Katalog_LaciSisi{sx}", (sx * .068, .19, -.02), (.008, .38, .08), k, c, p, .001)
                C.box("Katalog_LaciDasar", (0, .19, -.058), (.14, .38, .006), k, c, p, 0)
                rnd = random.Random(1)
                for q in range(34):
                    if q == 10: continue
                    C.box(f"Kartu{q}", (rnd.uniform(-.002, .002), .024 + q * .0095, -.008 + rnd.uniform(-.002, .003)), (.122, .0014, .086), kertas(), c, p, 0, (R(-7), 0, 0))
                a = C.empty("Kartu_Dicabut_Pivot", (0, .024 + 10 * .0095, -.008), p, c, .03)
                C.box("Kartu_Dicabut", (0, 0, 0), (.122, .0016, .086), M("KartuTerang", (.92, .88, .76), .8), c, a, 0)
                C.box("Kartu_Dicabut_Garis", (0, -.0012, .026), (.10, .0008, .004), M("TintaMerah", (.55, .08, .06)), c, a, 0)


def p_rak_buku(c, r):
    k, rnd = kayu(), random.Random(8)
    W, H, D = 1.5, 2.1, .30
    C.box("Rak_Belakang", (0, D / 2, H / 2), (W, .02, H), k, c, r, .002)
    for s in (-1, 1): C.box(f"Rak_Sisi{s}", (s * W / 2, 0, H / 2), (.035, D, H), k, c, r, .005)
    for j in range(6): C.box(f"Rak_Papan{j}", (0, 0, .03 + j * .405), (W, D, .03), k, c, r, .004)
    pal = [(.20, .07, .05), (.06, .11, .17), (.09, .15, .09), (.28, .19, .09), (.13, .09, .15), (.24, .22, .18)]
    for j in range(5):
        x = -W / 2 + .03
        while x < W / 2 - .07:
            w, h, d = rnd.uniform(.025, .055), rnd.uniform(.24, .33), rnd.uniform(.17, .22)
            if j == 3 and .20 < x + w and x < .275: x = .275; continue
            q = rnd.randrange(6)
            C.rbox(f"Buku{j}_{x:.2f}", (x + w / 2, -.12 + d / 2, .045 + j * .405 + h / 2), (w - .002, d, h), M(f"Buku{q}", pal[q], .7), c, r, .005, segs=2)
            x += w
    b = C.empty("BukuKunci_Pivot", (.2375, -.13, .045 + 3 * .405), r, c, .06)  # punggung buku; tarik -Y, putar sampul
    s = M("BukuKunci", (.72, .20, .07), .55)
    C.rbox("BukuKunci_Punggung", (0, .004, .155), (.055, .010, .31), s, c, b, .004)
    for sg, n in ((-1, "Kiri"), (1, "Kanan")):
        p = C.empty(f"BukuKunci_Sampul{n}_Pivot", (sg * .0255, .006, .155), b, c, .03)
        C.box(f"BukuKunci_Sampul{n}", (0, .10, 0), (.004, .20, .31), s, c, p, .001)
        C.box(f"BukuKunci_Isi{n}", (-sg * .0125, .098, 0), (.021, .19, .295), kertas(), c, p, .001)
    for z in (.05, .26): C.box(f"BukuKunci_Pita{z}", (0, -.0015, z), (.046, .002, .012), M("Kuningan", (.62, .42, .14), .3), c, b, 0)


# ------------------------------------------------------------ koran, sampah, HP, mekanisme
def p_koran(c, r):
    C.sheet("Koran_Lembar", .42, .57, IMG("Koran", "koran_iklan"), c, r, (0, 0, .004), z=lambda u, v: .010 * math.sin(u * 5) * math.sin(v * 4) + .006)
    C.box("Koran_Lapis", (.006, -.004, .002), (.42, .57, .004), M("KoranSisi", (.62, .59, .50), .9), c, r, .001)
    d = C.empty("IklanDekat_Root", (.55, 0, 0), r, c, .05)
    C.sheet("IklanDekat_Lembar", .30, .30, IMG("IklanDekat", "iklan_dekat"), c, d, (0, 0, .002), z=lambda u, v: .003 * math.sin(u * 4))
    p = C.empty("Pena_Pivot", (.62, -.02, .012), r, c, .04); p.rotation_euler = (R(58), 0, R(35))
    C.cylinder("Pena_Badan", (0, 0, .085), (0, 0, 0), .0055, .13, M("TintaMerah", (.55, .08, .06)), p, c, bevel=.001)
    C.cone("Pena_Ujung", (0, 0, .010), (0, 0, 0), .0012, .0055, .020, logam(), p, c)


def p_tong(c, r):
    m = M("TongSeng", (.30, .34, .34), .42)
    C.lathe("Tong_Badan", [(.001, .01), (.23, .01), (.235, .03), (.255, .30), (.262, .32), (.262, .35), (.268, .60), (.282, .72), (.290, .73), (.282, .74)], m, r, c, 56, thickness=.008, subsurf=1)
    for s in (-1, 1): C.torus(f"Tong_Gagang{s}", (s * .29, 0, .56), (0, R(90), 0), .05, .009, m, r, c)
    p = C.empty("Tong_Tutup_Pivot", (0, .29, .745), r, c, .06); p.rotation_euler.x = R(-72)
    C.lathe("Tong_Tutup", [(.300, -.02), (.302, .005), (.20, .05), (.001, .075)], m, p, c, 56, thickness=.008, subsurf=1).location = (0, -.29, 0)
    C.torus("Tong_TutupGagang", (0, -.29, .112), (R(90), 0, 0), .045, .009, m, p, c)
    rnd = random.Random(2)
    pal = [(.70, .67, .58), (.42, .27, .15), (.55, .56, .54), (.20, .30, .34)]
    for i in range(26):
        a, q = rnd.uniform(0, 6.28), rnd.uniform(0, .19)
        o = C.sphere(f"Sampah{i}", (q * math.cos(a), q * math.sin(a), rnd.uniform(.40, .60)), (rnd.uniform(.05, .08),) * 3, M(f"Sampah{i%4}", pal[i % 4], .9), r, c, 0, segs=9, rings=6)
        for v in o.data.vertices: v.co *= rnd.uniform(.72, 1.12)
        for f in o.data.polygons: f.use_smooth = False


def p_hp(c, r):
    C.rbox("HP_Badan", (0, 0, .078), (.076, .0085, .156), hitam(), c, r, .0085)
    C.plane("HP_Layar", (0, -.0046, .078), (.070, .140), IMG("HP", "hp_chat_1", 1.5), c, r, V)
    C.rbox("HP_Kamera", (-.020, .0055, .135), (.026, .004, .030), abu(), c, r, .004)


def p_file_kertas(c, r):  # S27: ikon file jadi kertas; putar root 180 derajat untuk melihat catatan
    p = C.empty("FileKertas_Pivot", (0, 0, .13), r, c, .05)
    C.sheet("FileKertas_Depan", .20, .26, IMG("FileDepan", "file_depan", .25), c, p, (0, -.0008, 0), V)
    C.sheet("FileKertas_Belakang", .20, .26, IMG("Catatan", "catatan_kosong", .25), c, p, (0, .0008, 0), (R(90), 0, R(180)))
    C.box("FileKertas_Isi", (0, 0, 0), (.199, .0008, .259), kertas(), c, p, 0)


def p_dna(c, r):
    for s, x in (("A", -.35), ("B", .35)):
        p = C.empty(f"DNA_{s}_Pivot", (x, 0, 0), r, c, .1)
        m = M(f"DNA_{s}", ((.12, .36, .52), (.52, .30, .12))[s == "B"], .25, .1)
        for k in (0, 1):
            cu = bpy.data.curves.new(f"DNA_{s}_Untai{k}", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .020; cu.bevel_resolution = 4
            sp = cu.splines.new("POLY"); sp.points.add(96)
            for i, q in enumerate(sp.points):
                a = i / 96 * 5 * math.pi + k * math.pi; q.co = (.15 * math.cos(a), .15 * math.sin(a), i / 96 * 1.6, 1)
            cu.materials.append(m); o = bpy.data.objects.new(cu.name, cu); o.parent = p; c.objects.link(o)
        for i in range(20):
            a, z = (i + .5) / 20 * 5 * math.pi, (i + .5) / 20 * 1.6
            cocok = i % 2 == 0  # separuh anak tangga: kecocokan keluarga, bukan identik
            o = C.cylinder(f"DNA_{s}_Tangga{i:02}", (0, 0, z), (0, R(90), a), .011, .29, M("DNA_TanggaCocok" if cocok else "DNA_TanggaBeda" + s, (.70, .62, .40) if cocok else (.20, .23, .27), .4), p, c, bevel=.002, verts=16)
            o["cocok"] = cocok


# ------------------------------------------------------------ tangan berjari (close-up)
JARI = ("Telunjuk", "Tengah", "Manis", "Kelingking")
POSE_TANGAN = {  # derajat tekuk (pangkal, tengah) per jari, lalu jempol (tekuk, rapat)
    "rileks": ((12, 18), (16, 22), (20, 26), (24, 30), (10, 15)), "tunjuk": ((4, 6), (62, 78), (68, 80), (72, 80), (30, 30)),
    "jepit": ((38, 42), (44, 46), (52, 55), (58, 60), (42, 34)), "genggam": ((62, 72), (66, 74), (68, 76), (70, 78), (40, 35)), "buka": ((0, 2), (0, 2), (0, 2), (0, 2), (0, 0))}


def pose_tangan(P, nama):
    q = POSE_TANGAN[nama]
    for i, j in enumerate(JARI):
        for k in (0, 1): bpy.data.objects[f"{P}_{j}{k}_Pivot"].rotation_euler.x = R(-q[i][k])
    bpy.data.objects[f"{P}_Jempol0_Pivot"].rotation_euler = (R(-q[4][0]), 0, R(48 - q[4][1])); bpy.data.objects[f"{P}_Jempol1_Pivot"].rotation_euler.x = R(-q[4][0] * .5)


def tangan(c, r, P, kulit, lengan, pose):
    """Tangan kanan, telapak ke bawah (-Z), jari ke +Y, jempol di sisi -X."""
    C.sphere(f"{P}_Telapak", (0, .048, 0), (.043, .054, .020), kulit, r, c)
    for i, j in enumerate(JARI):
        L, w = (.043, .047, .043, .034)[i], (.0115, .0118, .0112, .0100)[i]
        a = C.empty(f"{P}_{j}0_Pivot", (-.030 + i * .020, .088 + (.004, .008, .005, -.004)[i], .003), r, c, .01)
        C.capsule(f"{P}_{j}0", (0, L / 2, 0), V, w, L + w, kulit, a, c, 1, 16)
        b = C.empty(f"{P}_{j}1_Pivot", (0, L, 0), a, c, .01)
        C.sphere(f"{P}_{j}Buku", (0, 0, 0), (w * .98,) * 3, kulit, b, c, 1)
        C.capsule(f"{P}_{j}1", (0, L * .42, 0), V, w * .94, L * .95 + w, kulit, b, c, 1, 16)
    a = C.empty(f"{P}_Jempol0_Pivot", (-.034, .026, -.004), r, c, .01)
    C.capsule(f"{P}_Jempol0", (0, .020, 0), V, .0135, .054, kulit, a, c, 1, 16)
    b = C.empty(f"{P}_Jempol1_Pivot", (0, .040, 0), a, c, .01)
    C.capsule(f"{P}_Jempol1", (0, .014, 0), V, .0125, .042, kulit, b, c, 1, 16)
    C.capsule(f"{P}_Pergelangan", (0, -.01, 0), V, .027, .07, kulit, r, c)
    C.capsule(f"{P}_Lengan", (0, -.17, 0), V, .043, .28, lengan, r, c); C.torus(f"{P}_Manset", (0, -.036, 0), V, .035, .010, lengan, r, c)
    pose_tangan(P, pose)


def p_tangan_sarung(c, r): tangan(c, r, "TSarung", M("SarungTangan", (.045, .045, .05), .55), M("LenganPelaku", (.09, .10, .10), .85), "jepit")
def p_tangan_maneh(c, r): tangan(c, r, "TManeh", M("KulitManeh", (.80, .56, .40), .64, .14), M("JaketPolisi", (.07, .10, .17), .75), "tunjuk")


# ------------------------------------------------------------ kendaraan (muka ke -Y)
def roda(c, r, P, xs, ys, rad, w):
    for y in ys:
        for x in xs:
            p = C.empty(f"{P}_Roda_{'L' if x > 0 else 'R'}{'D' if y < 0 else 'B'}_Pivot", (x, y, rad), r, c, .1)
            C.torus(f"{P}_Ban", (0, 0, 0), (0, R(90), 0), rad - w * .42, w * .42, M("Karet", (.03, .03, .032), .85), p, c, 40, 14).scale = (1, 1, 1.15)
            C.cylinder(f"{P}_Velg", (0, 0, 0), (0, R(90), 0), rad * .60, w * .72, logam(), p, c, bevel=.01)
            for k in range(5): C.cylinder(f"{P}_Baut{k}", ((.38 * w if x > 0 else -.38 * w), rad * .32 * math.cos(k * 1.257), rad * .32 * math.sin(k * 1.257)), (0, R(90), 0), .035, .02, hitam(), p, c, bevel=.004)


def lampu_mobil(c, r, P, x, yd, yb, z):
    for s in (-1, 1):
        C.cylinder(f"{P}_LampuDepan{s}", (s * x, yd, z), V, .095, .05, logam(), r, c, bevel=.01); C.cylinder(f"{P}_KacaLampu{s}", (s * x, yd - .022, z), V, .078, .02, E("LampuMobil", (1, .86, .62), 2.5), r, c, bevel=.004)
        C.rbox(f"{P}_LampuBelakang{s}", (s * (x + .1), yb, z), (.12, .04, .2), E("LampuRem", (.75, .03, .02), .9), c, r, .012)


def v_jip(c, r):
    P, b = "Jip", G("CatHitam", (.012, .013, .017), .26); k = G("Kaca", (.03, .045, .06), .06)
    C.rbox("Jip_Badan", (0, .10, .80), (1.70, 3.85, .55), b, c, r, .09)
    C.rbox("Jip_Kap", (0, -1.20, 1.09), (1.52, 1.28, .12), b, c, r, .05)
    C.rbox("Jip_Kabin", (0, .75, 1.40), (1.62, 2.50, .72), b, c, r, .10)
    C.rbox("Jip_Atap", (0, .75, 1.78), (1.56, 2.42, .06), b, c, r, .028)
    C.rbox("Jip_KacaDepan", (0, -.49, 1.42), (1.36, .05, .48), k, c, r, .02, (R(-5), 0, 0)); C.rbox("Jip_KacaBelakang", (0, 2.00, 1.44), (1.22, .03, .42), k, c, r, .012)
    for s in (-1, 1):
        for i, (y, w) in enumerate(((-.04, .74), (.80, .74), (1.58, .62))): C.rbox(f"Jip_KacaSisi{s}{i}", (s * .807, y, 1.45), (.025, w, .42), k, c, r, .01)
        for y in (.42, 1.22): C.box(f"Jip_GarisPintu{s}{y}", (s * .852, y, .86), (.006, .012, .46), hitam(), c, r, 0); C.rbox(f"Jip_Gagang{s}{y}", (s * .862, y - .13, .99), (.025, .13, .03), logam(), c, r, .01)
        C.rbox(f"Jip_Spion{s}", (s * .93, -.38, 1.24), (.16, .07, .13), b, c, r, .025)
        for y in (-1.18, 1.32): C.cylinder(f"Jip_Sepatbor{s}{y}", (s * .715, y, .50), (0, R(90), 0), .49, .30, M("PlastikJip", (.035, .037, .04), .7), r, c, bevel=.03)
    for y, n in ((-1.90, "Depan"), (2.08, "Belakang")): C.rbox(f"Jip_Bemper{n}", (0, y, .56), (1.72, .16, .17), M("PlastikJip", (.035, .037, .04), .7), c, r, .04)
    for i in range(3): C.box(f"Jip_Gril{i}", (0, -1.835, .80 + i * .075), (.84, .02, .035), logam(), c, r, .006)
    lampu_mobil(c, r, P, .60, -1.83, 2.02, .88)
    C.torus("Jip_BanSerep", (0, 2.13, 1.08), V, .26, .10, M("Karet", (.03, .03, .032), .85), r, c); C.cylinder("Jip_TutupSerep", (0, 2.17, 1.08), V, .25, .10, hitam(), r, c, bevel=.03)
    roda(c, r, P, (-.80, .80), (-1.18, 1.32), .39, .26)


def v_pikap(c, r):
    P, b = "Pikap", M("CatPikap", (.16, .30, .33), .38); k = G("Kaca", (.03, .045, .06), .06)
    C.rbox("Pikap_Depan", (0, -1.55, .84), (1.70, 1.50, .58), b, c, r, .11); C.rbox("Pikap_Kabin", (0, -.45, 1.10), (1.66, 1.30, 1.16), b, c, r, .16)
    C.rbox("Pikap_KacaDepan", (0, -1.09, 1.42), (1.38, .05, .42), k, c, r, .02, (R(-10), 0, 0)); C.rbox("Pikap_KacaBelakang", (0, .205, 1.44), (1.2, .03, .34), k, c, r, .012)
    for s in (-1, 1):
        C.rbox(f"Pikap_KacaSisi{s}", (s * .828, -.45, 1.43), (.02, .84, .36), k, c, r, .009); C.rbox(f"Pikap_BakSisi{s}", (s * .80, 1.28, .86), (.09, 2.10, .56), b, c, r, .035)
        for y in (-1.55, 1.30): C.cylinder(f"Pikap_Sepatbor{s}{y}", (s * .77, y, .46), (0, R(90), 0), .45, .22, hitam(), r, c, bevel=.03)
        C.rbox(f"Pikap_Gagang{s}", (s * .845, -.02, 1.10), (.025, .13, .03), logam(), c, r, .01)
    C.box("Pikap_BakLantai", (0, 1.28, .66), (1.54, 2.1, .06), M("LantaiBak", (.10, .12, .125), .8), c, r, .005)
    for i in range(7): C.box(f"Pikap_BakAlur{i}", (-.6 + i * .2, 1.28, .695), (.07, 2.05, .018), M("LantaiBak", (.10, .12, .125), .8), c, r, .005)
    C.rbox("Pikap_BakDepan", (0, .27, .88), (1.60, .08, .56), b, c, r, .03); C.rbox("Pikap_BakPintu", (0, 2.33, .86), (1.62, .09, .56), b, c, r, .035)
    for y, n in ((-2.34, "Depan"), (2.42, "Belakang")): C.rbox(f"Pikap_Bemper{n}", (0, y, .52), (1.74, .14, .16), logam(), c, r, .04)
    C.box("Pikap_Gril", (0, -2.31, .84), (.80, .02, .24), hitam(), c, r, .01)
    lampu_mobil(c, r, P, .62, -2.30, 2.37, .84); C.empty("ANCHOR_KotakSereal", (.25, 1.95, .705), r, c, .1); roda(c, r, P, (-.78, .78), (-1.55, 1.30), .36, .23)


def v_dasbor(c, r):  # interior untuk POV S30; kamera di (-.38, .35, 1.18) menghadap -Y
    m = M("Dasbor", (.05, .055, .06), .7)
    C.rbox("Dasbor_Badan", (0, -.55, .80), (1.55, .45, .30), m, c, r, .09); C.rbox("Dasbor_Instrumen", (-.38, -.42, .955), (.42, .22, .10), m, c, r, .04)
    for i, x in enumerate((-.46, -.30)): C.cylinder(f"Dasbor_Jarum{i}", (x, -.318, .945), V, .045, .02, E("PanelInstrumen", (.5, .75, .6), .8), r, c, bevel=.003)
    p = C.empty("Setir_Pivot", (-.38, -.17, .87), r, c, .1); p.rotation_euler = (R(66), 0, 0)
    C.torus("Setir_Lingkar", (0, 0, 0), (0, 0, 0), .185, .016, hitam(), p, c); C.rbox("Setir_Tengah", (0, 0, 0), (.13, .10, .04), m, c, p, .018)
    for a in (0, 180, 270): C.capsule(f"Setir_Jari{a}", (.11 * math.cos(R(a)), .11 * math.sin(R(a)), 0), (0, R(90), R(a)), .012, .15, m, p, c)
    for s in (-1, 1): C.capsule(f"Dasbor_PilarA{s}", (s * .76, -.42, 1.25), (R(28), R(-s * 9), 0), .045, .85, m, r, c)
    C.rbox("Dasbor_Plafon", (0, -.02, 1.60), (1.6, .55, .06), m, c, r, .02); C.rbox("Dasbor_Spion", (0, -.30, 1.47), (.24, .03, .07), m, c, r, .012)


PROPS = {n: globals()["p_" + n] for n in ("disket", "surat", "sereal", "paket", "komputer", "monitor_cctv", "printer", "kopi", "telepon", "lampu", "kalender", "map", "arsip", "laci_katalog", "rak_buku", "koran", "tong", "hp", "file_kertas", "dna", "tangan_sarung", "tangan_maneh")}
VEH = {"jip": v_jip, "pikap": v_pikap, "dasbor": v_dasbor}


def pasang(fn, nama, col, loc=(0, 0, 0), rotz=0, parent=None):
    r = C.empty(nama, loc, parent, col, .1); r.rotation_euler = (0, 0, R(rotz)); fn(col, r); return r


def main():
    for file, tabel, pre, step in (("PROP_disketbtk", PROPS, "PROP_", 2.5), ("VEH_disketbtk", VEH, "VEH_", 6)):
        C.clear_scene(); C.world((.05, .055, .065))
        for i, (n, fn) in enumerate(tabel.items()): pasang(fn, pre + n, C.new_col(pre + n), ((i % 6) * step, (i // 6) * step, 0))
        C.save_blend(C.ASSETS_DIR / f"{file}.blend"); print("@@", file, len(bpy.data.objects))


if __name__ == "__main__": main()
