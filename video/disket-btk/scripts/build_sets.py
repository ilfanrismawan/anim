"""Lokasi disket-btk -> assets/SET_*.blend (Blender 5.2+, Eevee, 60 fps). Run: blender -b --factory-startup -P scripts/build_sets.py -- [nama ...]
Kamera menghadap +Y. ANCHOR_* = titik tokoh/prop; lampu punya obj["preset"] ("utama" selalu menyala, lainnya per shot).
CAM_QA_* hanya untuk cek aset, bukan kamera shot."""
import math, pathlib, random, sys
import bpy
from mathutils import Vector
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import db_clay as C  # noqa: E402
import build_props as P  # noqa: E402
R = math.radians
M, SF, G, E, IMG, V = P.M, P.SF, P.G, P.E, P.IMG, P.V


def mulai(n, dunia, s=1.0):
    C.clear_scene(); C.world(dunia, s); return C.new_col(f"SET_{n}"), C.new_col(f"LGT_{n}")
def anchor(c, n, loc, rz=0): e = C.empty(f"ANCHOR_{n}", loc, None, c, .15, "ARROWS"); e.rotation_euler = (0, 0, R(rz)); return e
def cam(n, loc, tgt, lens=28, preset="utama", dunia=None):
    d = bpy.data.cameras.new(f"CAM_QA_{n}"); d.lens = lens; o = bpy.data.objects.new(d.name, d); o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); o["preset"] = preset
    if dunia: o["dunia"] = dunia
    bpy.context.scene.collection.objects.link(o)
def simpan(n): C.save_blend(C.ASSETS_DIR / f"SET_{n}.blend"); print("@@ SET", n, len(bpy.data.objects))
def B(n, l, s, m, c, bv=.006, rot=(0, 0, 0)): return C.box(n, l, s, m, c, None, bv, rot)
def dinding(c, n, a, b, h, m, trim, lubang=()):
    """Dinding dari a ke b (xy) dengan plint, dado, panel, dan lubang [(u0, u1, z0, z1)] dalam meter."""
    a, b = Vector((*a, 0)), Vector((*b, 0)); d = b - a; L = d.length; rz = math.atan2(d.y, d.x); r = C.empty(f"{n}_Root", a, None, c, .1); r.rotation_euler = (0, 0, rz)
    xs = [0] + [q for l in sorted(lubang) for q in l[:2]] + [L]
    for i in range(0, len(xs), 2):
        w = xs[i + 1] - xs[i]
        if w > .01:
            C.box(f"{n}_{i}", (xs[i] + w / 2, .05, h / 2), (w, .10, h), m, c, r, 0)
            C.box(f"{n}_Plint{i}", (xs[i] + w / 2, -.012, .06), (w, .025, .12), trim, c, r, .004); C.box(f"{n}_Dado{i}", (xs[i] + w / 2, -.012, .95), (w, .028, .05), trim, c, r, .004)
            k = max(1, round(w / .75))
            for j in range(k): C.box(f"{n}_Panel{i}_{j}", (xs[i] + (j + .5) * w / k, -.004, .53), (w / k - .14, .016, .62), trim, c, r, .006)
    for i, (u0, u1, z0, z1) in enumerate(lubang):
        for q, (lo, hi) in enumerate(((0, z0), (z1, h))):
            if hi - lo > .01: C.box(f"{n}_Isi{i}{q}", ((u0 + u1) / 2, .05, (lo + hi) / 2), (u1 - u0, .10, hi - lo), m, c, r, 0)
    return r
def kursi(c, n, loc, rz, m=None):
    r = C.empty(n, loc, None, c, .1); r.rotation_euler = (0, 0, R(rz)); m = m or P.abu()
    C.rbox(f"{n}_Dudukan", (0, 0, .43), (.44, .44, .07), m, c, r, .03); C.rbox(f"{n}_Sandar", (0, .22, .76), (.40, .05, .38), m, c, r, .024)
    C.box(f"{n}_Tiang", (0, .22, .52), (.05, .02, .22), P.logam(), c, r, .004); C.cylinder(f"{n}_Poros", (0, 0, .22), (0, 0, 0), .025, .38, P.logam(), r, c)
    for k in range(5): a = k * 1.2566; C.capsule(f"{n}_Kaki{k}", (.13 * math.cos(a), .13 * math.sin(a), .05), (0, R(90), a), .016, .26, P.logam(), r, c)
    return r
def meja(c, n, loc, w, d, rz=0, m=None):
    r = C.empty(n, loc, None, c, .1); r.rotation_euler = (0, 0, R(rz)); m = m or P.kayu()
    C.rbox(f"{n}_Atas", (0, 0, .735), (w, d, .04), m, c, r, .012)
    for s in (-1, 1): C.rbox(f"{n}_Laci{s}", (s * (w / 2 - .22), .02, .36), (.38, d - .10, .70), m, c, r, .01)
    for s in (-1, 1):
        for j in range(3): C.rbox(f"{n}_Muka{s}{j}", (s * (w / 2 - .22), -d / 2 + .065, .14 + j * .22), (.33, .02, .19), SF("KayuMuka", (.40, .24, .12), "wood", .5), c, r, .006); C.box(f"{n}_Tarik{s}{j}", (s * (w / 2 - .22), -d / 2 + .045, .14 + j * .22), (.10, .015, .015), P.logam(), c, r, .004)
    return r


def kantor():
    c, l = mulai("KantorPolisi", (.012, .014, .020)); W, T = SF("DindingKantor", (.33, .32, .25), "plaster", .92), SF("TrimKantor", (.19, .13, .08), "wood", .6)
    B("Lantai", (0, 0, -.02), (5.4, 5.0, .04), SF("LantaiKantor", (.24, .22, .18), "tile", .7, color2=(.11, .10, .09)), c, 0); B("Plafon", (0, .5, 2.82), (5.4, 4, .04), SF("Plafon", (.38, .37, .33), "plaster", .95), c, 0)
    dinding(c, "DindingBelakang", (-2.6, 2.4), (2.6, 2.4), 2.8, W, T, [(3.75, 4.85, 1.05, 2.25)]); dinding(c, "DindingKiri", (-2.6, -2.4), (-2.6, 2.4), 2.8, W, T, [(.5, 1.4, 0, 2.1)]); dinding(c, "DindingKanan", (2.6, 2.4), (2.6, -2.4), 2.8, W, T)
    # jendela + kerai, pintu
    C.plane("Jendela_Langit", (1.7, 2.62, 1.65), (1.3, 1.4), E("LangitJendela", (.22, .32, .50), .9), c, None, V)
    for x in (1.13, 1.7, 2.27): B(f"Jendela_Kusen{x}", (x, 2.40, 1.65), (.05, .08, 1.22), T, c)
    for z in (1.04, 2.26): B(f"Jendela_Ambang{z}", (1.7, 2.37, z), (1.24, .15, .06), T, c)
    for i in range(17): B(f"Kerai{i}", (1.7, 2.335, 1.12 + i * .066), (1.12, .045, .004), M("Kerai", (.55, .51, .42), .6), c, 0, (R(32), 0, 0))
    B("Pintu", (-2.62, -1.45, 1.04), (.05, .88, 2.06), P.kayu(), c, .01); B("Pintu_Kaca", (-2.592, -1.45, 1.55), (.012, .56, .70), G("KacaBuram", (.35, .38, .36), .4), c, .003); C.sphere("Pintu_Gagang", (-2.55, -1.12, 1.0), (.03,) * 3, M("Kuningan", (.62, .42, .14), .3), None, c, 1)
    # papan gabus: siluet kosong + 10 map tertutup
    bx, bz = -.95, 1.62
    B("Papan_Gabus", (bx, 2.375, bz), (2.36, .02, 1.22), SF("Gabus", (.42, .26, .13), "plaster", .95, scale=2), c, 0)
    for z in (-.63, .63): B(f"Papan_BingkaiH{z}", (bx, 2.36, bz + z), (2.46, .045, .05), T, c)
    for x in (-1.205, 1.205): B(f"Papan_BingkaiV{x}", (bx + x, 2.36, bz), (.05, .045, 1.26), T, c)
    C.plane("Papan_Siluet", (bx, 2.361, bz + .06), (.42, .525), IMG("SiluetKosong", "siluet_kosong"), c, None, V); C.sphere("Papan_PakuSiluet", (bx, 2.35, bz + .30), (.013,) * 3, M("PakuMerah", (.60, .05, .04), .35), None, c, 1)
    anchor(c, "SuratDiPapan", (bx, 2.355, bz - .40)); i = 0; rnd = random.Random(4)
    for x, z in [(-1.0, .30), (-.70, .30), (-.40, .30), (-.86, -.24), (-.55, -.24), (.40, .30), (.70, .30), (1.0, .30), (.55, -.24), (.86, -.24)]:
        r = C.empty(f"MapPapan{i}_Root", (bx + x, 2.362, bz + z), None, c, .05); r.rotation_euler = (R(90), R(rnd.uniform(-5, 5)), 0); P.map_kasus(c, r, i); C.sphere(f"MapPapan{i}_Paku", (bx + x, 2.342, bz + z + .13), (.012,) * 3, M("PakuMerah", (.60, .05, .04), .35), None, c, 1); i += 1
    # lemari arsip rendah: printer + kopi (S08); dinding di atasnya kosong untuk kartu Arab
    C.rbox("LemariRendah", (.72, 2.12, .42), (.78, .48, .84), M("LemariBaja", (.22, .26, .24), .45), c, None, .012)
    for j in range(2): C.rbox(f"LemariRendah_Muka{j}", (.72, 1.873, .23 + j * .39), (.70, .02, .35), M("LemariBajaMuka", (.27, .31, .28), .45), c, None, .008); B(f"LemariRendah_Tarik{j}", (.72, 1.855, .30 + j * .39), (.14, .02, .02), P.logam(), c, .005)
    P.pasang(P.p_printer, "PRINTER_Root", c, (.66, 2.12, .84)); P.pasang(P.p_kopi, "KOPI_Root", c, (1.01, 2.0, .84))
    for k in range(3):
        y = .55 + k * .52; C.rbox(f"LemariArsip{k}", (-2.32, y, .66), (.52, .48, 1.32), M("LemariBaja", (.22, .26, .24), .45), c, None, .012)
        for j in range(4): C.rbox(f"LemariArsip{k}_Muka{j}", (-2.052, y, .18 + j * .32), (.02, .42, .29), M("LemariBajaMuka", (.27, .31, .28), .45), c, None, .008); B(f"LemariArsip{k}_Tarik{j}", (-2.035, y, .24 + j * .32), (.02, .13, .02), P.logam(), c, .005)
    P.pasang(P.p_arsip, "ARSIP_Root", c, (-2.32, .75, 1.32), 90)
    # meja kerja di bawah jendela: maneh kiri menghadap kanan, layar kanan
    meja(c, "MejaKerja", (1.55, .55, 0), 1.7, .85, -90); kursi(c, "KursiManeh", (.72, .55, 0), 90)
    P.pasang(P.p_komputer, "KOMPUTER_Root", c, (1.62, .66, .755), -90); P.pasang(P.p_lampu, "LAMPU_Root", c, (1.72, 1.27, .755), -60); P.pasang(P.p_telepon, "TELEPON_Root", c, (1.42, -.17, .755), -70); P.pasang(P.p_kalender, "KALENDER_Root", c, (2.58, .2, 1.45), -90)
    anchor(c, "Maneh_Duduk", (.72, .55, 0), 90); anchor(c, "Maneh_Papan", (-.75, 1.35, 0), 180); anchor(c, "Maneh_TepukTangan", (0, -.1, 0)); anchor(c, "Meja_Properti", (1.32, 1.02, .755)); anchor(c, "HP_S33", (1.30, .98, .765)); anchor(c, "MonitorCCTV", (1.62, .66, .755), -90)
    C.light("LGT_Isi", "AREA", (-.6, -2.2, 2.5), (0, 1, 1), 34, (1, .80, .58), l, 2.0); C.light("LGT_Papan", "SPOT", (-.9, .5, 2.7), (-.95, 2.4, 1.5), 90, (1, .82, .58), l, spot=75); C.light("LGT_Rim", "AREA", (2.2, 2.0, 2.4), (.4, .3, 1.1), 22, (.50, .66, 1), l, 1.0)
    C.light("LGT_Siang", "AREA", (1.7, 2.2, 1.9), (.9, -.3, .7), 95, (1, .93, .80), l, 1.1, preset="siang", on=False); C.light("LGT_LayarCCTV", "AREA", (1.30, .66, 1.1), (.5, .55, 1.3), 9, (.62, .76, .82), l, .35, preset="gelap", on=False)
    cam("1_papan", (-.2, -1.6, 1.5), (-.95, 2.4, 1.5), 30); cam("2_meja", (.35, -2.2, 1.45), (1.2, .7, .95), 32); cam("3_meja_siang", (-.9, -1.9, 2.3), (1.2, .6, .8), 28, "siang"); cam("4_printer", (.70, .1, 1.15), (.72, 2.2, 1.12), 40); simpan("kantor_polisi")


def toko():
    c, l = mulai("TokoParkiran", (.012, .016, .028)); A = SF("Aspal", (.055, .057, .062), "plaster", .92)
    B("Tanah", (0, 2, -.05), (26, 26, .1), A, c, 0); B("Trotoar", (0, 6.2, .06), (14, 1.9, .14), SF("Beton", (.34, .33, .30), "plaster", .9), c, .02); mg = M("Marka", (.58, .57, .50), .8)
    for i in range(6): B(f"Marka{i}", (-6.5 + i * 2.7, 2.6, .003), (.10, 4.4, .008), mg, c, 0)
    W, T = SF("DindingToko", (.40, .30, .22), "tile", .85, color2=(.22, .18, .14), scale=.5), M("KusenToko", (.13, .15, .16), .4)
    B("Toko_Atas", (0, 7.25, 3.45), (13, .3, 1.3), W, c, 0); B("Toko_Atap", (0, 8.4, 4.15), (13.4, 2.8, .16), T, c, .03)
    for x, w in ((-5.9, 1.2), (-1.55, .5), (1.55, .5), (5.9, 1.2)): B(f"Toko_Pilar{x}", (x, 7.25, 1.4), (w, .3, 2.8), W, c, 0)
    dl = E("CahayaToko", (1, .78, .48), .75); C.plane("Toko_Interior", (0, 8.6, 1.5), (12.4, 3.0), dl, c, None, V)
    for x in (-3.55, 3.55):
        B(f"Etalase_Bawah{x}", (x, 7.25, .32), (3.5, .28, .52), W, c, 0); B(f"Etalase_Atas{x}", (x, 7.2, 2.74), (3.5, .1, .10), T, c)
        for k in range(4): B(f"Etalase_Kusen{x}{k}", (x - 1.75 + k * 1.166, 7.2, 1.66), (.07, .1, 2.2), T, c)
        for j in range(3):
            B(f"Rak{x}{j}", (x, 7.9, .75 + j * .55), (3.2, .4, .04), T, c); rnd = random.Random(int(x * 10) + j)
            for k in range(13): h = rnd.uniform(.18, .36); B(f"Barang{x}{j}{k}", (x - 1.45 + k * .24, 7.85, .77 + j * .55 + h / 2), (.15, .12, h), M(f"Barang{k%5}", [(.50, .13, .08), (.62, .44, .12), (.12, .30, .36), (.24, .38, .16), (.60, .56, .46)][k % 5], .7), c, .01)
    for s in (-1, 1):
        B(f"PintuToko{s}", (s * .64, 7.18, 1.3), (.08, .08, 2.4), T, c); B(f"PintuToko_Pinggir{s}", (s * 1.24, 7.18, 1.3), (.08, .08, 2.4), T, c); B(f"PintuToko_Gagang{s}", (s * .12, 7.10, 1.2), (.03, .05, .5), P.logam(), c)
        for z in (.18, 2.46): B(f"PintuToko_H{s}{z}", (s * .64, 7.18, z), (1.24, .08, .10), T, c)
    B("Kanopi", (0, 6.35, 2.95), (12.6, 1.6, .12), M("Kanopi", (.36, .09, .06), .6), c, .03)
    for i in range(3): B(f"Kanopi_Lampu{i}", (-3.6 + i * 3.6, 6.3, 2.88), (1.1, .16, .03), E("LampuKanopi", (1, .86, .62), 7), c, 0)
    C.rbox("Papan_Toko", (0, 7.04, 3.55), (3.2, .10, .82), M("PapanToko", (.12, .20, .24), .5), c, None, .04); C.text_obj("Papan_Tulisan", "TOKO", (0, 6.98, 3.55), V, .62, E("TulisanToko", (1, .86, .60), 2.2), c)
    P.pasang(P.p_tong, "TONG_Root", c, (2.35, 6.35, .13), -90); P.pasang(P.v_pikap, "PIKAP_Root", c, (2.95, 2.3, 0))
    for x in (-7.6, 7.6): C.cylinder(f"TiangLampu{x}", (x, 1.0, 2.6), (0, 0, 0), .06, 5.2, P.logam(), None, c); B(f"TiangLampu_Kepala{x}", (x * .94, 1.0, 5.2), (1.0, .22, .10), P.abu(), c, .02); B(f"TiangLampu_Nyala{x}", (x * .92, 1.0, 5.14), (.6, .16, .02), E("LampuJalan", (1, .74, .42), 9), c, 0)
    anchor(c, "Jip_Mulai", (-1.1, -7, 0), 180); anchor(c, "Jip_Parkir", (-1.1, 2.4, 0), 180); anchor(c, "Pelaku_CCTV", (.42, 1.9, 0), 180); anchor(c, "Pegawai", (1.35, 6.0, .13), 25); anchor(c, "Maneh_Tong", (2.35, 6.95, .13)); anchor(c, "KameraCCTV", (.6, 6.0, 4.6))
    C.light("LGT_Kanopi", "AREA", (0, 5.9, 2.8), (0, 4.5, 0), 190, (1, .82, .56), l, 4, preset="malam"); C.light("LGT_Jalan", "SPOT", (-6.8, 1, 5.1), (-1, 2.4, 0), 900, (1, .74, .42), l, spot=95, preset="malam"); C.light("LGT_Jalan2", "SPOT", (6.8, 1, 5.1), (2.6, 2.4, 0), 900, (1, .74, .42), l, spot=95, preset="malam"); C.light("LGT_Bulan", "SUN", (0, 0, 9), (3, 6, 0), .25, (.45, .60, 1), l, preset="malam")
    C.light("LGT_Matahari", "SUN", (-4, -6, 9), (1, 5, 0), 3.2, (1, .92, .78), l, preset="siang", on=False)
    cam("1_cctv", (.6, 6.0, 4.9), (.2, 1.6, .5), 26, "malam"); cam("2_bak", (3.9, 6.6, 2.3), (3.1, 4.1, .8), 40, "malam"); cam("3_siang", (.2, 1.9, 1.5), (1.7, 7, 1.35), 30, "siang", (.42, .55, .72)); cam("4_depan", (-1.5, -3.5, 1.6), (.4, 6, 1.9), 26, "malam"); simpan("toko_parkiran")


def percetakan():
    c, l = mulai("Percetakan", (.008, .010, .014)); m, t, a = M("MesinHijau", (.10, .20, .18), .42), P.logam(), P.abu()
    B("Lantai", (0, 2, -.02), (9, 12, .04), SF("LantaiPabrik", (.16, .16, .16), "plaster", .7), c, 0); B("DindingBelakang", (0, 7.6, 2), (9, .1, 4), SF("DindingPabrik", (.15, .17, .18), "plaster", .9), c, 0)
    for y in (1.6, 3.6, 5.6):
        for s in (-1, 1): C.rbox(f"Rangka{y}{s}", (s * 1.05, y, 1.15), (.22, 1.0, 2.3), m, c, None, .06); C.cylinder(f"Roda_Gigi{y}{s}", (s * 1.18, y, 1.45), (0, R(90), 0), .30, .06, t, None, c, bevel=.01); C.cylinder(f"Panel{y}{s}", (s * 1.18, y, .8), (0, R(90), 0), .10, .05, M("TombolMerah", (.5, .05, .04)), None, c, bevel=.01)
        for z, r in ((1.72, .20), (1.21, .20), (.72, .15), (2.12, .13)):
            p = C.empty(f"Rol_{y}_{z}_Pivot", (0, y, z), None, c, .1); C.cylinder(f"Rol_{y}_{z}", (0, 0, 0), (0, R(90), 0), r, 1.9, t if z in (1.72, .72) else a, p, c, bevel=.008, verts=48)
            for k in range(3): C.box(f"Rol_{y}_{z}_Pita{k}", (-.6 + k * .6, 0, 0), (.03, 2 * r + .004, .02), a, c, p, 0)
    k = IMG("KoranMesin", "koran_polos"); k = C.make_image_mat("IMG_KoranJalan", P.UI / "koran_polos.png"); nt = k.node_tree; tc, mp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeMapping"); mp.name = mp.label = "GERAK"; mp.inputs["Scale"].default_value = (2, 6, 1)
    nt.links.new(tc.outputs["UV"], mp.inputs[0]); nt.links.new(mp.outputs[0], nt.nodes["IMAGE"].inputs[0])
    def jalur(u, v):  # turun dari belakang lalu mendatar menuju kamera
        y = v * 8.2; return .92 + .52 / (1 + math.exp(-(y - 1.7) * 5)) + .03 * math.sin(y * 3)
    C.sheet("Koran_Jalan", 1.5, 8.2, k, c, None, (0, 3.0, 0), z=jalur, n=60); B("Ban_Keluar", (0, -.35, .80), (1.7, 1.7, .10), a, c, .02)
    for i in range(6): C.cylinder(f"Ban_Rol{i}", (0, -1.1 + i * .3, .86), (0, R(90), 0), .035, 1.66, t, None, c)
    for s in (-1, 1): B(f"Ban_Kaki{s}", (s * .78, -.35, .38), (.08, 1.5, .76), m, c, .01)
    meja(c, "MejaPotong", (1.9, -.9, 0), 1.2, .8); P.pasang(P.p_koran, "KORAN_Root", c, (1.75, -.9, .757)); anchor(c, "Maneh_Koran", (1.75, -.2, 0))
    for i in range(3): C.cylinder(f"LampuPabrik_Kap{i}", (0, .8 + i * 2.2, 3.3), (0, 0, 0), .26, .12, a, None, c); C.cylinder(f"LampuPabrik{i}", (0, .8 + i * 2.2, 3.23), (0, 0, 0), .20, .02, E("LampuPabrik", (1, .80, .52), 7), None, c, bevel=0); C.light(f"LGT_Pabrik{i}", "SPOT", (0, .8 + i * 2.2, 3.2), (0, .6 + i * 2.2, 0), 210, (1, .80, .54), l, spot=100)
    C.light("LGT_Rim", "AREA", (-2.6, 3, 2.6), (0, 1, 1), 60, (.45, .64, 1), l, 1.5); C.light("LGT_Isi", "AREA", (1.6, -2.6, 2), (0, 0, .9), 26, (1, .84, .62), l, 1.5)
    cam("1_jalur", (.55, -2.3, 1.25), (-.05, 2.4, 1.15), 26); cam("2_meja", (1.5, -2.2, 1.7), (1.85, -.9, .75), 40); simpan("percetakan")


def stasiun_tv():
    c, l = mulai("StasiunTV", (.010, .014, .024)); W, T = SF("DindingTV", (.13, .17, .23), "plaster", .9), M("TrimTV", (.07, .09, .12), .5)
    B("Lantai", (0, 1, -.02), (6.4, 8, .04), SF("LantaiTV", (.17, .18, .20), "tile", .45, color2=(.09, .10, .11)), c, 0); dinding(c, "Belakang", (-3.2, 4.2), (3.2, 4.2), 3, W, T); dinding(c, "Kiri", (-3.2, -2.5), (-3.2, 4.2), 3, W, T)
    B("DindingMonitor_Rangka", (.35, 3.98, 1.85), (3.1, .16, 1.72), T, c, .02)
    for j in range(2):
        for i in range(3): r = P.pasang(lambda cc, rr, q=(i + j) % 3, nn=f"TV{j}{i}": P.monitor(cc, rr, f"siaran_{q}", nn, False, True), f"TV{j}{i}_Root", c, (-.67 + i * 1.02, 4.02, 1.02 + j * .84)); r.scale = (2.1, .9, 2.0)
    for s in (-1, 1): B(f"Ban_Sisi{s}", (-.35 + s * .36, .55, .70), (.06, 5.6, .12), P.logam(), c, .012)
    B("Ban_Karet", (-.35, .55, .715), (.64, 5.5, .03), M("Karet", (.03, .03, .032), .85), c, .008)
    for i in range(5): y = -1.9 + i * 1.22; B(f"Ban_Palang{i}", (-.35, y, .36), (.70, .06, .05), P.logam(), c); [B(f"Ban_Kaki{i}{s}", (-.35 + s * .33, y, .34), (.05, .05, .68), P.logam(), c) for s in (-1, 1)]
    for i in range(13): B(f"Ban_Alur{i}", (-.35, -2.1 + i * .44, .732), (.62, .012, .004), P.logam(), c, 0)
    for s, z in enumerate((.45, 1.05, 1.65)): B(f"RakPaket{s}", (2.55, 1.6, z), (.62, 3.2, .04), P.logam(), c)
    for y in (.05, 3.15): [B(f"RakPaket_Tiang{y}{x}", (x, y, 1.1), (.05, .05, 2.2), P.logam(), c) for x in (2.27, 2.83)]
    rnd = random.Random(6)
    for s in range(3):
        for k in range(6): h = rnd.uniform(.18, .42); C.rbox(f"PaketRak{s}{k}", (2.55, .35 + k * .5, .47 + s * .6 + h / 2), (rnd.uniform(.3, .45), rnd.uniform(.28, .42), h), M(f"KardusLain{k%3}", [(.46, .30, .16), (.56, .40, .23), (.62, .59, .50)][k % 3], .85), c, None, .008)
    P.pasang(P.p_paket, "PAKET_Root", c, (-.35, -.5, .73)); anchor(c, "Paket_Mulai", (-.35, 3.0, .73)); anchor(c, "Paket_Akhir", (-.35, -.9, .73))
    C.light("LGT_Atas", "AREA", (-.4, .2, 2.9), (-.35, .2, .7), 75, (1, .90, .76), l, 1.6); C.light("LGT_Monitor", "AREA", (.35, 3.6, 1.8), (0, 0, .8), 40, (.40, .66, 1), l, 2.4); C.light("LGT_Depan", "AREA", (.5, -2.6, 1.9), (-.35, -.4, .8), 34, (1, .86, .68), l, 1.4); C.light("LGT_Rak", "AREA", (1.2, 1.4, 2.8), (2.5, 1.6, .8), 26, (1, .84, .62), l, 1)
    cam("1_ban", (.45, -2.3, 1.05), (-.2, 1.6, 1.15), 26); cam("2_paket", (.25, -1.9, 1.7), (-.35, -.5, .85), 45); simpan("stasiun_tv")


def ruang_serbaguna():
    c, l = mulai("RuangSerbaguna", (.006, .009, .015)); W, T = SF("DindingSerbaguna", (.30, .33, .31), "plaster", .92), SF("TrimSerbaguna", (.22, .16, .10), "wood", .6)
    B("Lantai", (0, 3, -.02), (8, 12, .04), SF("LantaiKayu", (.26, .16, .09), "wood", .38), c, 0); B("Plafon", (0, 4, 3.22), (8, 9, .04), SF("Plafon", (.38, .37, .33), "plaster", .95), c, 0)
    dinding(c, "Belakang", (-3.6, 8), (3.6, 8), 3.2, W, T); dinding(c, "Kiri", (-3.6, 0), (-3.6, 8), 3.2, W, T, [(2.0, 3.2, 1.0, 2.5), (4.8, 6.0, 1.0, 2.5)]); dinding(c, "Kanan", (3.6, 8), (3.6, 0), 3.2, W, T); dinding(c, "Depan", (3.6, 0), (-3.6, 0), 3.2, W, T, [(2.95, 4.25, 0, 2.3)])
    for y in (2.6, 5.4): C.plane(f"Jendela_Malam{y}", (-3.72, y, 1.75), (1.6, 1.3), E("LangitMalam", (.10, .17, .32), .8), c, None, (0, R(90), 0)); [B(f"Jendela_Kusen{y}{q}", (-3.60, y + q, 1.75), (.08, .05, 1.5), T, c) for q in (-.6, 0, .6)]; B(f"Jendela_Ambang{y}", (-3.58, y, 1.0), (.16, 1.3, .06), T, c)
    for x in (-.70, .70): B(f"KusenPintu{x}", (x, -.05, 1.18), (.12, .24, 2.36), T, c, .012)
    B("KusenPintu_Atas", (0, -.05, 2.36), (1.52, .24, .12), T, c, .012); C.rbox("DaunPintu", (1.05, .52, 1.13), (.05, .90, 2.24), T, c, None, .01, (0, 0, R(-24)))
    m = M("MejaLipat", (.44, .40, .33), .5); q = C.empty("MejaUjung_Root", (-.55, 7.1, 0), None, c, .1); C.rbox("MejaUjung_Atas", (0, 0, .735), (1.8, .75, .04), m, c, q, .014)
    for s in (-1, 1): [C.capsule(f"MejaUjung_Kaki{s}{y}", (s * .78, y, .36), (0, 0, 0), .018, .72, P.logam(), q, c) for y in (-.28, .28)]
    P.pasang(P.p_komputer, "KOMPUTER_Root", c, (-.75, 7.12, .755)); P.pasang(P.p_printer, "PRINTER_Root", c, (.05, 7.15, .755)); kursi(c, "KursiUjung", (-.75, 6.25, 0), 200)
    mk = M("KursiPlastik", (.17, .23, .27), .5)
    for k in range(3):  # tumpukan kursi
        for j in range(5): x, y, z = 2.9, 2.0 + k * .8, .45 + j * .11; C.rbox(f"Tumpuk{k}{j}_Alas", (x, y, z), (.44, .44, .03), mk, c, None, .012); C.rbox(f"Tumpuk{k}{j}_Sandar", (x + .21, y, z + .25), (.03, .42, .42), mk, c, None, .012)
        for a in (-.18, .18): [C.capsule(f"Tumpuk{k}_Kaki{a}{b}", (2.9 + a, 2.0 + k * .8 + b, .22), (0, 0, 0), .012, .44, P.logam(), None, c) for b in (-.18, .18)]
    for k in range(3): C.rbox(f"MejaSandar{k}", (-3.30 + k * .07, 7.2, .92), (.04, 1.0, 1.8), m, c, None, .012, (0, R(7), 0))
    C.rbox("PapanInfo", (1.9, 7.94, 1.75), (1.5, .04, .95), SF("Gabus", (.42, .26, .13), "plaster", .95, scale=2), c, None, .01); [B(f"PapanInfo_Kertas{k}", (1.4 + k * .33, 7.91, 1.72 + (k % 2) * .13), (.21, .004, .28), P.kertas(), c, 0) for k in range(4)]
    C.light("LGT_Layar", "AREA", (-.75, 6.75, 1.1), (-.75, 5.4, .8), 20, (.55, .80, .86), l, .5); C.light("LGT_Bulan1", "AREA", (-3.4, 2.6, 2.1), (0, 3.4, 0), 40, (.42, .58, 1), l, 1.1); C.light("LGT_Bulan2", "AREA", (-3.4, 5.4, 2.1), (0, 6.2, 0), 40, (.42, .58, 1), l, 1.1); C.light("LGT_Koridor", "AREA", (.9, -1.6, 2.2), (0, 0, 1.2), 9, (1, .76, .48), l, .8); C.light("LGT_Ujung", "SPOT", (-.4, 5.6, 3.1), (-.5, 7.6, .9), 45, (.75, .88, .86), l, spot=70)
    cam("1_pintu", (.25, -2.2, 1.45), (-.15, 7.0, 1.25), 24); cam("2_komputer", (.5, 5.0, 1.45), (-.4, 7.1, .95), 35); simpan("ruang_serbaguna")


def rumah_jalan():
    c, l = mulai("RumahJalan", (.20, .17, .24), .55); W, T = SF("SidingRumah", (.44, .42, .36), "plaster", .85), M("TrimRumah", (.60, .57, .49), .6); AT = SF("AtapRumah", (.13, .10, .10), "tile", .9, color2=(.07, .06, .06), scale=.7)
    B("Rumput", (0, 4, -.06), (60, 44, .1), SF("Rumput", (.09, .14, .06), "fabric", .95, scale=.2), c, 0); B("Jalan", (0, -5, -.01), (60, 6, .04), SF("Aspal", (.055, .057, .062), "plaster", .92), c, 0); B("Trotoar", (0, -1.4, .02), (60, 1.1, .08), SF("Beton", (.34, .33, .30), "plaster", .9), c, .01); B("JalanMasuk", (3.4, 1.8, .0), (3.2, 7.6, .05), SF("Beton", (.34, .33, .30), "plaster", .9), c, .01)
    for i in range(12): B(f"MarkaJalan{i}", (-22 + i * 4, -5, .013), (1.7, .12, .008), M("Marka", (.58, .57, .50), .8), c, 0)
    def atap(n, x0, x1, y0, y1, z, h): C.mesh(n, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), (x0, (y0 + y1) / 2, z + h), (x1, (y0 + y1) / 2, z + h)], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (0, 3, 2, 1)], AT, c)
    B("Rumah_Badan", (-1.6, 8.5, 1.5), (7, 5.6, 3), W, c, .01); atap("Rumah_Atap", -5.6, 2.4, 5.2, 11.8, 3.0, 1.75); B("Garasi_Badan", (3.5, 8.0, 1.35), (3.4, 4.6, 2.7), W, c, .01); atap("Garasi_Atap", 1.7, 5.6, 5.3, 10.7, 2.7, 1.3)
    for i in range(10): B(f"Siding{i}", (-1.6, 5.69, .2 + i * .29), (7.0, .02, .018), T, c, 0)
    B("Garasi_Pintu", (3.5, 5.68, 1.12), (2.6, .06, 2.2), T, c, .01); [B(f"Garasi_Garis{i}", (3.5, 5.64, .3 + i * .44), (2.5, .015, .03), W, c, 0) for i in range(5)]
    B("PintuRumah", (-1.3, 5.66, 1.12), (.95, .07, 2.1), M("PintuRumah", (.20, .07, .05), .5), c, .01); [B(f"KusenRumah{x}", (x, 5.63, 1.15), (.09, .09, 2.3), T, c) for x in (-1.83, -.77)]; B("KusenRumah_Atas", (-1.3, 5.63, 2.28), (1.18, .09, .1), T, c); B("Teras", (-1.3, 5.0, .12), (2.4, 1.4, .24), SF("Beton", (.34, .33, .30), "plaster", .9), c, .02); B("Teras_Atap", (-1.3, 5.0, 2.55), (2.7, 1.5, .12), T, c, .02); [C.cylinder(f"Teras_Tiang{x}", (x, 4.4, 1.38), (0, 0, 0), .06, 2.3, T, None, c) for x in (-2.4, -.2)]
    for x in (-3.6, .85): B(f"JendelaRumah{x}", (x, 5.67, 1.65), (1.3, .05, 1.1), E("JendelaMenyala", (1, .66, .30), 1.5), c, 0); [B(f"JendelaRumah_V{x}{q}", (x + q, 5.63, 1.65), (.07, .07, 1.2), T, c) for q in (-.66, 0, .66)]; [B(f"JendelaRumah_H{x}{q}", (x, 5.63, 1.65 + q), (1.4, .07, .07), T, c) for q in (-.56, 0, .56)]
    dn, bt = [M(f"Daun{i}", g, .9) for i, g in enumerate(((.07, .12, .05), (.11, .13, .05), (.05, .09, .05)))], M("Batang", (.13, .08, .05), .9); rnd = random.Random(9)
    for i, (x, y, s) in enumerate(((-8, 4, 1.2), (-10.5, 10, 1.5), (8.4, 7, 1.35), (11.5, 2.5, 1.1), (-4.5, 14, 1.7), (5, 14.5, 1.6), (-15, 6, 1.4), (15.5, 9, 1.6))):
        C.cylinder(f"Pohon{i}_Batang", (x, y, s), (0, 0, 0), .16 * s, 2 * s, bt, None, c, bevel=.02)
        for k in range(6): a = k * 1.05; C.sphere(f"Pohon{i}_Daun{k}", (x + .62 * s * math.cos(a) * (k > 0), y + .62 * s * math.sin(a) * (k > 0), s * (2.3 + rnd.uniform(-.25, .55))), (rnd.uniform(.62, .95) * s,) * 3, dn[(i + k) % 3], None, c, 1, segs=14, rings=9)
    for i, x in enumerate((-4.6, -3.7, -2.9, .1, .9)): C.sphere(f"Semak{i}", (x, 5.2, .32), (.46, .38, .40), dn[i % 3], None, c, 1, segs=14, rings=9)
    B("KotakSurat_Tiang", (1.35, -.6, .5), (.08, .08, 1.0), bt, c); C.rbox("KotakSurat", (1.35, -.6, 1.08), (.22, .42, .24), M("KotakSurat", (.20, .23, .27), .45), c, None, .08)
    for x in (-9, 9): C.cylinder(f"TiangListrik{x}", (x, -1.7, 3), (0, 0, 0), .08, 6, bt, None, c); B(f"TiangLampu{x}", (x, -2.3, 5.6), (.10, 1.3, .08), P.logam(), c); B(f"LampuJalan{x}", (x, -2.8, 5.54), (.18, .45, .03), E("LampuJalan", (1, .74, .42), 9), c, 0); C.light(f"LGT_Jalan{x}", "SPOT", (x, -2.8, 5.5), (x * .75, -4, 0), 420, (1, .72, .40), l, spot=105)
    P.pasang(P.v_jip, "JIP_Root", c, (3.4, 2.2, .025)); anchor(c, "Dasbor", (-2.4, -5.2, 0), 180); anchor(c, "Jip_TepiJalan", (3.6, -3.2, .01), 90); anchor(c, "Pelaku", (.2, -3.4, .01), 180); anchor(c, "Polisi1", (-.40, -3.3, .01), 180); anchor(c, "Polisi2", (.80, -3.3, .01), 180)
    C.light("LGT_Senja", "SUN", (-9, 3, 5), (3, 5, 0), 1.6, (1, .52, .28), l); C.light("LGT_Langit", "AREA", (0, -4, 9), (0, 5, 0), 420, (.55, .62, 1), l, 12); C.light("LGT_Teras", "POINT", (-1.3, 5.0, 2.3), (0, 0, 0), 28, (1, .72, .42), l)
    C.light("LGT_SireneMerah", "SPOT", (-3.6, -6.2, 1.9), (.2, -3.3, 1.1), 1600, (1, .06, .04), l, spot=80, preset="sirene", on=False); C.light("LGT_SireneBiru", "SPOT", (4.4, -6.2, 1.9), (.2, -3.3, 1.1), 1600, (.05, .16, 1), l, spot=80, preset="sirene", on=False)
    cam("1_rumah", (-1.2, -5.0, 1.35), (1.2, 5, 1.6), 30); cam("2_jip", (.6, -3.4, 1.3), (3.0, 3.2, 1.0), 40); cam("3_tangkap", (-.5, -8.5, .8), (.9, -3.2, 1.15), 40, "sirene", (.03, .035, .07)); simpan("rumah_jalan")


def perpustakaan():
    c, l = mulai("Perpustakaan", (.006, .007, .010)); B("Lantai", (0, 0, -.02), (12, 9, .04), SF("LantaiKayu", (.26, .16, .09), "wood", .38), c, 0)
    for i, (x, y, z) in enumerate(((0, 1.2, 0), (-1.62, 1.2, 0), (1.62, 1.2, 0))): C.rbox(f"RakAlas{i}", (x, y, .03), (1.56, .36, .06), P.kayu(), c, None, .01)
    P.pasang(P.p_rak_buku, "RAK_Root", c, (0, 1.2, .06))
    def rak_isi(cc, rr):
        P.p_rak_buku(cc, rr)
        for o in [q for q in rr.children_recursive if q.name.startswith("BukuKunci")]: bpy.data.objects.remove(o)
    for i, x in enumerate((-1.62, 1.62)): P.pasang(rak_isi, f"RAK_Samping{i}_Root", c, (x, 1.2, .06))
    C.rbox("Katalog_Meja", (-3.6, -.2, .36), (.80, .60, .72), P.kayu(), c, None, .012); P.pasang(P.p_laci_katalog, "KATALOG_Root", c, (-3.6, -.2, .73)); anchor(c, "Tangan_Kartu", (-3.6, -.62, 1.20)); anchor(c, "BukuKunci_Terbuka", (.24, .35, 1.5))
    C.light("LGT_Buku", "SPOT", (.5, -1.4, 2.7), (.24, 1.1, 1.45), 130, (1, .78, .48), l, spot=46); C.light("LGT_Rak", "AREA", (-1.5, -2, 2.6), (0, 1.2, 1), 14, (.52, .64, 1), l, 2); C.light("LGT_Kartu", "SPOT", (-3.2, -1.7, 2.6), (-3.6, -.5, 1.1), 75, (1, .80, .52), l, spot=34)
    cam("1_rak", (-.5, -1.5, 1.05), (.25, 1.2, 1.45), 35); cam("2_katalog", (-3.2, -1.5, 1.95), (-3.6, -.45, 1.12), 45); simpan("perpustakaan")


SETS = {f.__name__: f for f in (kantor, toko, percetakan, stasiun_tv, ruang_serbaguna, rumah_jalan, perpustakaan)}
if __name__ == "__main__":
    for n in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else SETS): SETS[n]()
