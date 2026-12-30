"""Taksi dan lokasi murid-les-palsu. Set lama dipinjam dari kasus_a.py lalu ditambah; file aslinya tidak diubah."""
from aset_alat import *  # noqa: F401,F403
import aset_tokoh_prop as T


def tutup_simpan(n): simpan(n)
def cam2(n, loc, tgt, lens, preset="utama", sembunyi="", dunia=None): K.cam(n, loc, tgt, lens, preset, dunia); bpy.data.objects[f"CAM_QA_{n}"]["sembunyi"] = sembunyi


# ============================================================ taksi luar
@KA.arah(.9, 1, .55)
def v_taksi(c, r):
    """Taksi tanpa merek, muka -Y. Bagasi: Taksi_Bagasi_Pivot rotasi X 0-62 derajat; koper rebah di ANCHOR_Taksi_Koper. Lampu rem: material DB_LampuRem.
    fx 'aliran' = cairan gelap dari bibir bagasi ke bumper (x 0.37). fx 'pintu' = pintu sopir terbuka (Taksi_PintuSopir_Pivot rotasi Z 0 tertutup, -62 terbuka), matikan kalau pintu tertutup."""
    sedan(c, r, "Taksi", (.78, .77, .74), (.72, .34, .08), "TAKSI"); b, d = bpy.data.materials["DB_CatTaksi"], W(.045, .048, .055, .9); o = bpy.data.objects["Taksi_Badan"]; terapkan(o); bpy.context.view_layer.update()
    lubangi(o, [((0, 1.915, .90), (1.24, .63, .80)), ((0, 2.15, .96), (1.24, .40, .66))]); [setattr(q, "use_smooth", False) for q in o.data.polygons]; o.modifiers.new("WN", "WEIGHTED_NORMAL")
    C.box("Taksi_BagasiAlas", (0, 1.90, .515), (1.22, .60, .02), d, c, r, 0); C.box("Taksi_BagasiDepan", (0, 1.612, .72), (1.22, .02, .42), d, c, r, 0); [C.box(f"Taksi_BagasiSisi{s}", (s * .612, 1.89, .70), (.02, .56, .38), d, c, r, 0) for s in (-1, 1)]; C.box("Taksi_BagasiBibir", (0, 2.185, .570), (1.22, .035, .10), d, c, r, .008)
    p = C.empty("Taksi_Bagasi_Pivot", (0, 1.60, .955), r, c, .08); p["buka_deg"] = 62; p["setengah_deg"] = 34; prisma("Taksi_BagasiTutup", [(.005, .020), (.44, -.020), (.585, -.085), (.610, -.300), (.575, -.300), (.545, -.110), (.42, -.055), (.005, -.018)], 1.226, b, c, p, .012, 2); C.rbox("Taksi_BagasiLis", (0, .604, -.215), (.42, .018, .030), logam(), c, p, .006)
    C.light("Taksi_BagasiCahaya", "POINT", (.45, 1.68, .88), (0, 0, 0), 1.4, (1, .84, .62), c, preset="bagasi").parent = r; [setattr(C.light(f"Taksi_CahayaRem{s}", "AREA", (s * .74, 2.22, .68), (s * .74, 4, .35), 16, (1, .05, .03), c, .16, preset="rem"), "parent", r) for s in (-1, 1)]
    a = C.empty("ANCHOR_Taksi_Koper", (0, 1.90, .53), r, c, .08); a["catatan"] = "koper rebah melintang"
    a = [C.sphere(f"Taksi_Aliran{i}", (.37 + dx, y, z), sk, T.CAIR(), r, c) for i, (dx, y, z, sk) in enumerate(((0, 2.180, .623, (.050, .030, .005)), (.004, 2.205, .56, (.013, .006, .07)), (-.004, 2.225, .502, (.040, .026, .005)), (0, 2.243, .43, (.010, .006, .085)), (.014, 2.242, .455, (.006, .005, .045)), (0, 2.232, .345, (.012, .012, .010))))]; tandai(a, "aliran", False)
    e = C.empty("Taksi_PintuSopir_Pivot", (.90, -.62, 0), r, c, .1); e.rotation_euler.z = R(-62); L = .92; a = [C.rbox("Taksi_PintuDaun", (0, L / 2, .66), (.055, L, .56), b, c, e, .024), C.rbox("Taksi_PintuDalam", (-.036, L / 2, .68), (.03, L - .10, .44), W(.14, .13, .12, .8), c, e, .014), C.rbox("Taksi_PintuGagang", (.036, L - .12, .84), (.022, .14, .028), logam(), c, e, .008)]
    a += [batang(f"Taksi_PintuRangka{i}", u, v, .020, b, c, e) for i, (u, v) in enumerate((((0, .03, .93), (-.10, .34, 1.40)), ((-.10, .34, 1.40), (-.10, L - .03, 1.42)), ((-.10, L - .03, 1.42), (0, L - .03, .93))))]; g = C.box("Taksi_PintuCelah", (.886, -.16, .67), (.010, .86, .54), W(.012, .012, .015, .9), c, r, 0); q = [o for o in c.objects if o.name.startswith("Taksi_Pintu") and o.type == "MESH"]; tandai(q, "pintu", False)


VEH = {"taksi": v_taksi}


# ============================================================ dalam taksi
def s_dalam_taksi():
    """Kabin (setir kiri = +X, muka -Y), ukuran diperbesar untuk tokoh clay. S03-S05. Spion: ganti gambar IMG_Spion dengan rekaman kamera CAM_SPION (sudah dibalik kiri-kanan)."""
    c, l = mulai("DalamTaksi", (.010, .014, .026)); m, m2, kl, b = M("DasborTaksi", (.055, .058, .066), .7), W(.10, .10, .11, .75), kain(.20, .19, .18), M("CatTaksi", (.78, .77, .74), .3); B("Lantai", (0, .4, -.02), (2.0, 3.4, .04), m, c, 0); B("Atap", (0, .55, 1.86), (1.9, 2.2, .06), kain(.42, .40, .36), c, .03)
    C.rbox("Dasbor", (0, -1.10, .78), (1.90, .50, .36), m, c, None, .10); C.rbox("Dasbor_Panel", (0, -.87, .74), (.44, .10, .34), m2, c, None, .03); C.rbox("Dasbor_Instrumen", (.45, -.90, .985), (.46, .22, .12), m, c, None, .05); [C.cylinder(f"Dasbor_Jarum{i}", (.36 + i * .18, -.786, .980), V, .055, .012, E("PanelInstrumen", (.45, .72, .62), .9), None, c, .003) for i in range(2)]
    [C.rbox(f"Dasbor_Angin{i}", (-.16 + i * .32, -.815, .845), (.13, .012, .055), hitam(), c, None, .008) for i in range(2)]; r = C.empty("Argo_Root", (0, -.93, .985), None, c, .05); C.rbox("Argo_Badan", (0, 0, .055), (.25, .10, .11), hitam(), c, r, .012); layar(c, r, "Argo_Layar", .22, .088, "argo", (0, -.0, 0), e=1.6).location = (0, .052, .055); bpy.data.objects["Argo_Layar"].rotation_euler = (R(90), 0, R(180))
    k = C.empty("KalenderDasbor_Root", (-.25, -.90, .965), None, c, .04); k.rotation_euler.z = R(-14); C.rbox("KalenderDasbor_Alas", (0, 0, .008), (.15, .07, .016), kayu(), c, k, .005); q = C.empty("KalenderDasbor_Pivot", (0, 0, .150), k, c, .03); C.box("KalenderDasbor_Papan", (0, 0, -.066), (.140, .006, .140), kayu(), c, q, .002); C.sheet("KalenderDasbor_Lembar", .130, .130, IMG("KalenderDasbor", "kalender_dasbor", .25), c, q, (0, .0045, -.066), (R(90), 0, R(180)), n=2); [batang(f"KalenderDasbor_Tiang{s}", (s * .073, 0, .012), (s * .073, 0, .155), .004, logam(), c, k, 8) for s in (-1, 1)]
    p = C.empty("Setir_Pivot", (.45, -.60, .90), None, c, .1); p.rotation_euler.x = R(62); C.torus("Setir_Lingkar", (0, 0, 0), (0, 0, 0), .205, .018, hitam(), p, c); C.rbox("Setir_Tengah", (0, 0, -.004), (.15, .11, .045), m, c, p, .02); [C.capsule(f"Setir_Jari{a}", (.12 * math.cos(R(a)), .12 * math.sin(R(a)), 0), (0, R(90), R(a)), .013, .17, m, p, c) for a in (0, 180, 270)]; batang("Setir_Batang", (.45, -.61, .89), (.45, -.92, .72), .03, m, c, None)
    C.cylinder("Tuas", (0, -.42, .44), (R(12), 0, 0), .012, .26, logam(), None, c); C.sphere("Tuas_Kenop", (0, -.45, .58), (.032,) * 3, hitam(), None, c); C.rbox("Konsol", (0, -.10, .22), (.24, 1.1, .34), m, c, None, .05)
    for i, x in enumerate((.45, -.45)): C.rbox(f"Jok{i}", (x, .02, .34), (.56, .60, .18), kl, c, None, .07); C.rbox(f"Jok{i}_Sandar", (x, .36, .74), (.54, .17, .66), kl, c, None, .07, (R(-10), 0, 0)); C.rbox(f"Jok{i}_Kepala", (x, .46, 1.17), (.28, .11, .16), kl, c, None, .05, (R(-6), 0, 0)); [batang(f"Jok{i}_Tiang{s}", (x + s * .06, .44, 1.02), (x + s * .06, .46, 1.14), .008, logam(), c, None, 8) for s in (-1, 1)]
    C.rbox("Bangku", (0, 1.22, .34), (1.66, .60, .20), kl, c, None, .08); C.rbox("Bangku_Sandar", (0, 1.55, .74), (1.66, .18, .68), kl, c, None, .08, (R(-10), 0, 0)); B("RakBelakang", (0, 1.82, 1.02), (1.7, .42, .04), m2, c, .01)
    for s in (-1, 1):
        C.rbox(f"PintuDalam{s}", (s * .95, .35, .56), (.08, 2.7, .96), m2, c, None, .03); C.rbox(f"PintuDalam_Lengan{s}", (s * .895, .10, .80), (.07, .50, .05), m, c, None, .02); C.box(f"PintuDalam_Lis{s}", (s * .905, .35, 1.0), (.012, 2.5, .02), logam(), c, None, .003)
        for i, (u, v) in enumerate((((.93, -1.05, .98), (.82, -.44, 1.84)), ((.93, .58, 1.0), (.84, .55, 1.84)), ((.92, 1.98, 1.02), (.82, 1.55, 1.84)))): batang(f"Pilar{s}{i}", (s * u[0], *u[1:]), (s * v[0], *v[1:]), .042, m2, c, None)
        batang(f"RelAtap{s}", (s * .84, -.46, 1.83), (s * .84, 1.58, 1.83), .035, m2, c, None)
    B("KapDepan", (0, -2.0, .84), (1.7, 1.3, .08), b, c, .04); [batang(f"Rangka{y}", (-.84, y, 1.83), (.84, y, 1.83), .035, m2, c, None) for y in (-.46, 1.58)]
    sp = C.empty("Spion_Pivot", (0, -.42, 1.66), None, c, .05); sp.rotation_euler = (R(-6), 0, R(-16)); C.rbox("Spion_Badan", (0, -.012, 0), (.40, .03, .13), hitam(), c, sp, .014); batang("Spion_Batang", (0, -.02, .05), (0, -.06, .16), .010, hitam(), c, sp, 10); C.sheet("Spion_Kaca", .375, .109, IMG("Spion", "spion", 1.0), c, sp, (0, .0045, 0), (R(90), 0, R(180)), n=2)
    anchor(c, "Sopir", (.45, .02, -.02), 0); anchor(c, "Penumpang", (-.42, 1.18, -.02), 0); anchor(c, "DiLuarBelakang", (-.25, 3.0, 0), 0)
    lu = C.new_col("GRP_LuarKaca"); B("Luar_Jalan", (0, 6, -.45), (30, 60, .05), aspal(), lu, 0); [C.sphere(f"Luar_Bokeh{i}", (q.uniform(-9, 9), -q.uniform(9, 26), q.uniform(1.2, 5)), (.16,) * 3, E(f"Bokeh{i % 3}", ((1, .68, .32), (.55, .75, 1), (1, .85, .6))[i % 3], 6), None, lu, 0, segs=12, rings=8) for q in (random.Random(3),) for i in range(26)]; [gedung(lu, f"Luar_Gedung{i}", -16 + i * 8, 24, 6, 4, 10 + (i * 5) % 8, (.08, .10, .14), i + 3, .3) for i in range(5)]; C.sphere("Luar_LampuBelakang", (2.4, 9, 3.4), (.14,) * 3, E("Bokeh0", (1, .68, .32), 6), None, lu, 0)
    C.light("Instrumen", "AREA", (.45, -.74, .98), (.45, .1, 1.25), 3.2, (.55, .85, .80), l, .3); C.light("LampuLewat", "AREA", (1.7, -1.6, 2.1), (.35, .0, 1.2), 55, (1, .70, .40), l, .7); C.light("IsiBiru", "AREA", (-1.6, -1.8, 1.8), (0, .3, 1.0), 26, (.42, .58, 1), l, 1.2); C.light("JalanBelakang", "SPOT", (1.6, 6.0, 3.6), (-.25, 3.0, .7), 420, (1, .72, .42), l, spot=50); C.light("KabinBelakang", "AREA", (0, 1.0, 1.78), (0, 1.3, .8), 5, (.50, .62, 1), l, .5)
    cam2("1_sopir", (-.62, -1.02, 1.34), (.42, .10, 1.24), 28); cam2("2_dasbor", (.10, -.05, 1.24), (-.16, -.92, 1.03), 50); cam2("3_spion", (.42, .22, 1.52), (.02, -.42, 1.65), 60); cam2("4_kabin", (0, .95, 1.42), (.08, -1.0, 1.10), 22)
    d = bpy.data.cameras.new("CAM_SPION"); d.lens, d.sensor_width = 30, 36; o = bpy.data.objects.new("CAM_SPION", d); o.location = (0, -.30, 1.60); o.rotation_euler = (Vector((-.18, 3.0, .85)) - o.location).to_track_quat("-Z", "Y").to_euler(); bpy.context.scene.collection.objects.link(o); tutup_simpan("dalam_taksi")


# ============================================================ jalan malam
def pagar_jalan(c, n, y, x0, x1, m):
    batang(f"{n}_Rel0", (x0, y, .98), (x1, y, .98), .035, m, c, None); batang(f"{n}_Rel1", (x0, y, .55), (x1, y, .55), .022, m, c, None); k = int((x1 - x0) / 1.6); boks(f"{n}_Tiang", [(x0 + i * 1.6 - .03, x0 + i * 1.6 + .03, y - .03, y + .03, 0, .98) for i in range(k + 1)], m, c)


def lampu_jalan(c, l, n, x, y, arah_y, nyala=True, e=420):
    m = W(.16, .18, .20, .5); C.cone(f"{n}_Tiang", (x, y, 2.5), (0, 0, 0), .075, .045, 5.0, m, None, c, 14); batang(f"{n}_Lengan", (x, y, 4.95), (x, y + arah_y * 1.2, 5.25), .035, m, c, None); C.rbox(f"{n}_Kepala", (x, y + arah_y * 1.45, 5.25), (.20, .55, .09), m, c, None, .03); C.rbox(f"{n}_Kaca", (x, y + arah_y * 1.45, 5.198), (.14, .44, .03), E("LampuJalan", (1, .74, .42), 10), c, None, .01).visible_shadow = False
    if nyala: C.light(f"{n}_Cahaya", "SPOT", (x, y + arah_y * 1.45, 5.15), (x, y + arah_y * 1.8, 0), e, (1, .72, .40), l, spot=118)


def s_jalan_malam():
    """Pinggir jalan sepi (S01, S45, S46). Taksi menghadap -X di ANCHOR_Taksi, bagasinya ke +X menghadap kamera."""
    c, l = mulai("JalanMalam", (.012, .018, .034)); m = SF("AspalBasah", (.040, .042, .048), "plaster", .32); B("Aspal", (0, 0, -.03), (60, 7, .06), m, c, 0); [B(f"Marka{i}", (-27 + i * 4, -.6, .003), (1.9, .11, .006), W(.62, .60, .52, .7), c, 0) for i in range(14)]; B("GarisTepi", (0, 2.55, .003), (60, .09, .006), W(.62, .60, .52, .7), c, 0)
    B("Kerb", (0, 3.45, .07), (60, .18, .18), beton(), c, .02); B("Trotoar", (0, 4.6, .05), (60, 2.2, .14), bata("PavingTrotoar", (.24, .23, .22), (.09, .09, .09), "lantai", .40, .20, .86, .7), c, 0); B("Tembok", (0, 6.0, .85), (60, .22, 1.7), SF("TembokJalan", (.20, .21, .22), "plaster", .9), c, .01); B("Tembok_Atas", (0, 6.0, 1.74), (60, .32, .10), beton(), c, .02); B("TanahSeberang", (0, -6.5, -.05), (60, 6, .1), W(.05, .06, .045, .95), c, 0)
    [pohon(c, f"Pohon{i}", x, 7.4, 1.25, (.045, .075, .040), 0, i + 1) for i, x in enumerate((-19, -11, -4.5, 4, 12))]; [gedung(c, f"Gedung{i}", -34 + i * 8.5, 15 + (i % 3) * 3, 6.5, 5, 9 + (i * 7) % 11, (.07, .085, .115), i + 1, .20) for i in range(9)]; [gedung(c, f"GedungJauh{i}", -40, -8 + i * 6, 5, 4, 8 + (i * 5) % 8, (.07, .085, .115), i + 20, .25) for i in range(3)]
    [lampu_jalan(c, l, f"Lampu{i}", x, 3.9, -1, i in (1, 2, 3), 560) for i, x in enumerate((-26, -17, -8, 3.4, 15))]; [C.sphere(f"Bokeh{i}", (-30 - q.uniform(0, 14), q.uniform(-7, 5), q.uniform(.6, 4.5)), (.14,) * 3, E(f"Bokeh{i % 3}", ((1, .68, .32), (.55, .75, 1), (1, .85, .6))[i % 3], 6), None, c, 0, segs=12, rings=8) for q in (random.Random(9),) for i in range(18)]
    C.rbox("TutupGot", (3.6, 3.15, .002), (.62, .42, .012), TP.besi(), c, None, .004); [C.box(f"TutupGot_Celah{i}", (3.38 + i * .073, 3.15, .0095), (.028, .32, .004), hitam(), c, None, 0) for i in range(7)]; P.pasang(P.p_tong, "TongSampah", c, (-3.4, 4.9, .12), 20)
    anchor(c, "Taksi", (0, 1.9, 0), -90); anchor(c, "Koper", (2.35, 1.9, 0), 90); anchor(c, "You", (3.0, 1.35, 0), -60); C.light("LangitBiru", "AREA", (4, -6, 7), (0, 2, 0), 420, (.40, .55, 1), l, 6); C.light("RimBelakang", "SPOT", (-7, 4.6, 4.4), (2.2, 1.9, .7), 900, (1, .70, .40), l, spot=36)
    cam2("1_belakang_taksi", (4.6, .7, .42), (1.0, 2.05, .95), 32); cam2("2_jalan", (7.5, -3.6, 1.9), (-3, 2.6, 1.2), 26); tutup_simpan("jalan_malam")


def s_jembatan_malam():
    """Jembatan kota pelabuhan (S02), generik. Taksi melintas -X ke +X di y -1.6 (ANCHOR_Taksi)."""
    c, l = mulai("JembatanMalam", (.022, .034, .066)); KA.air("Teluk", -70, 70, -45, 60, -7.0, c, (.012, .024, .042)); bj = W(.42, .46, .50, .5); B("Dek", (0, 0, -.35), (140, 8.4, .7), beton(), c, .05); B("Aspal", (0, 0, .01), (140, 7.2, .03), SF("AspalBasah", (.040, .042, .048), "plaster", .32), c, 0); boks("Marka", [(-68 + i * 4, -66 + i * 4, -.06, .06, .02, .032) for i in range(34)], W(.62, .60, .52, .7), c); [pagar_jalan(c, f"Pagar{s}", s * 3.95, -64, 64, bj) for s in (-1, 1)]
    for i, x in enumerate((-22, 22)):
        for s in (-1, 1): B(f"Menara{i}{s}", (x, s * 4.6, 6.0), (1.1, .8, 26), bj, c, .08); [batang(f"Kabel{i}{s}{k}", (x, s * 4.6, 17.5 - k * .7), (x + (k - 4.5) * 4.2, s * 4.25, .1), .045, bj, c, None, 6) for k in range(10)]
        [B(f"MenaraPalang{i}{z}", (x, 0, z), (.9, 9.2, .8), bj, c, .06) for z in (9.5, 16.5)]
    [lampu_jalan(c, l, f"Lampu{i}", -40 + i * 10, 3.75, -1, 2 <= i <= 6, 380) for i in range(9)]; q = random.Random(4); [gedung(c, f"Gedung{i}", -60 + i * 6.2, 40 + q.uniform(0, 9), 4.6, 4, q.uniform(9, 25), (.085, .105, .145), i + 1, .36) for i in range(20)]; B("Tepian", (0, 47, -4.2), (140, 17, 5.6), W(.05, .06, .08, .9), c, .1)
    [C.cone(f"Bukit{i}", (x, 74, 2), (0, 0, 0), 26, 3, h, W(.022, .034, .048, .95), None, c, 40, 1) for i, (x, h) in enumerate(((-46, 24), (4, 31), (48, 22)))]; [C.sphere(f"LampuDermaga{i}", (-58 + i * 6, 37.6, -1.0), (.16,) * 3, E("LampuJembatan", (1, .70, .36), 12), None, c, 0, segs=10, rings=6) for i in range(20)]
    anchor(c, "Taksi", (-3, -1.6, .025), 90); C.light("LangitBiru", "AREA", (-8, -16, 16), (0, 6, 0), 5200, (.42, .56, 1), l, 14); C.light("Kota", "AREA", (0, 32, 12), (0, 46, 6), 2600, (.55, .66, 1), l, 26); cam2("1_tinggi", (7.5, -13.5, 9.5), (-3.2, 7.5, 1.5), 28); tutup_simpan("jembatan_malam")


# ============================================================ kamar les (versi video ini)
def s_kamar_les():
    """SET_kamar_les library + pintu di dinding kiri (PintuKamar_Pivot, rotasi Z -35 = sedikit terbuka), kalender mundur, buku bahasa Inggris.
    Preset lampu 'sore' dan 'malam' (pilih satu). GRP_LangitMalam menutup langit senja; sembunyikan untuk sore. Lampu meja: Lampu_Cahaya + material DB_Bohlam."""
    lama, asli, ak = K.ruang, KA.simpan, {}
    def ruang2(c, *a, **k): k["kiri"] = [(.15, 1.05, 0, 2.1)]; ak["d"] = lama(c, *a, **k); return ak["d"]
    K.ruang, KA.simpan = ruang2, lambda n: None
    try: KA.s_kamar_les()
    finally: K.ruang, KA.simpan = lama, asli
    c, l = bpy.data.collections["SET_KamarLes"], bpy.data.collections["LGT_KamarLes"]; a, b, _ = ak["d"]; p = K.pintu(c, b, "PintuKamar", (.15, 1.05, 0, 2.1), (.46, .30, .17)); p["sedikit_deg"] = -35; p.rotation_euler.z = R(-35)
    B("LorongGelap", (-2.35, .6, 1.2), (1.2, 1.6, 2.5), W(.010, .010, .013, .95), c, 0); bpy.data.objects["LorongGelap"].data.flip_normals(); C.empty("KALENDER_Root", (.45, -.03, 1.42), a, c, .05); T.p_kalender(c, bpy.data.objects["KALENDER_Root"]); ganti_gambar("IMG_BukuLes", "buku_inggris"); bpy.data.objects.remove(bpy.data.objects["HPLES_Root"], do_unlink=True)
    for o in [o for o in c.objects if o.name.startswith("HPLes")]: bpy.data.objects.remove(o)
    anchor(c, "HP", (-.40, 2.20, .752)); bpy.data.objects["Jendela_Senja"]["preset"] = bpy.data.objects["Plafon_Cahaya"]["preset"] = "sore"; g = C.new_col("GRP_LangitMalam"); C.box("Jendela_LangitMalam", (1.65, .108, 1.55), (1.3, .006, 1.2), E("LangitMalam", (.030, .055, .13), .9), g, a, 0)
    C.light("Malam_Jendela", "AREA", (.05, 3.2, 1.8), (0, 1.0, .5), 14, (.38, .54, 1), l, 1.1, preset="malam"); C.light("Malam_Isi", "AREA", (.6, -.8, 2.3), (0, 2.0, .7), 9, (.42, .54, .95), l, 1.6, preset="malam"); C.light("Malam_Meja", "POINT", (.40, 2.20, 1.12), (0, 0, 0), 9, (1, .70, .40), l, preset="malam").data.use_shadow = False; C.light("Malam_Pintu", "SPOT", (.2, .2, 2.3), (-1.6, .6, 1.1), 60, (.45, .58, 1), l, spot=50, preset="malam")
    for o in list(bpy.data.objects):
        if o.type == "CAMERA": bpy.data.objects.remove(o)
    cam2("1_malam", (-.55, -1.3, 1.62), (.05, 2.5, .98), 26, "malam"); cam2("2_sore", (-.35, -1.5, 1.95), (-.15, 3.0, 1.25), 24, "sore", "GRP_LangitMalam"); cam2("3_pintu", (.55, 2.62, 1.12), (-1.55, 1.0, 1.02), 30, "malam"); tutup_simpan("kamar_les")


# ============================================================ ruang makan rumah biasa + dapur gelap
def s_ruang_makan():
    """Rumah biasa. Preset 'hangat' (S32: ibu di ANCHOR_Ibu) dan 'dapur' (S15: kulkas mengintip buku di meja)."""
    c, l = mulai("RuangMakan", (.020, .022, .032)); a, b, k = K.ruang(c, 3.6, 3.8, 2.6, SF("DindingRumah", (.54, .47, .34), "plaster", .92), W(.44, .32, .20), SF("LantaiRumah", (.42, .36, .28), "tile", .4, color2=(.30, .25, .19)), belakang=[(.55, 1.55, 1.05, 2.05)]); K.jendela(c, a, "Jendela", (.55, 1.55, 1.05, 2.05), warna=(.035, .06, .14), tirai=kain(.58, .30, .16), e=.9)
    K.meja(c, "Meja", (-.15, 1.75, 0), 1.10, .75, m=SF("KayuTerang", (.55, .38, .22), "wood", .5), taplak=kain(.30, .44, .38)); K.kursi(c, "KursiIbu", (-.15, 2.42, 0), 0, bantal=kain(.56, .26, .16)); K.kursi(c, "KursiSamping", (-1.02, 1.72, 0), 90, bantal=kain(.56, .26, .16)); anchor(c, "Ibu", (-.15, 2.40, 0), 0); anchor(c, "BukuPR", (.12, 1.62, .757), 8)
    taruh(c, T.p_kulkas, "KULKAS_Root", (1.22, 3.40, 0), 0); bpy.data.objects["KULKAS_Root"]["tutup"] = "Kulkas_Pintu_Pivot rotasi Z 0 dan fx mata mati untuk S32"; r = taruh(c, KA.p_buku_les, "BUKU_Root", (.12, 1.62, .757), 8); ganti_gambar("IMG_BukuLes", "buku_inggris"); tandai([o for o in c.objects if o.name.startswith("BukuLes")], "buku_pr")
    K.rak(c, "RakPiring", (-1.62, 2.95, 0), .95, .28, 1.75, 4, 90, isi=[(.66, .60, .48), (.28, .42, .40), (.56, .28, .16), (.62, .50, .24)])
    C.lathe("Toples", [(.001, .004), (.045, .003), (.052, .012), (.052, .085), (.040, .098), (.040, .104)], kaca(), None, c, 36, thickness=.003).location = (-.52, 1.60, .757); [C.sphere(f"Toples_Kue{i}", (-.52 + .022 * math.cos(i * 2.2), 1.60 + .022 * math.sin(i * 2.2), .775 + i * .009), (.018, .018, .008), W(.62, .40, .16), None, c, 1) for i in range(7)]; e = C.empty("GELAS_Root", (.28, 1.98, .757), None, c, .03); gelas(c, e, "GelasTeh", (.24, .085, .02), .032, .09)
    lampu_gantung(c, l, "Gantung", (-.15, 1.85, 1.72), e=34, kap=W(.62, .30, .10, .5), preset="hangat"); C.light("Hangat_Isi", "AREA", (.8, -.4, 2.2), (-.1, 2.1, .9), 38, (1, .80, .56), l, 1.6, preset="hangat"); C.light("Hangat_Rim", "AREA", (-1.4, 3.3, 2.1), (-.15, 2.3, 1.1), 18, (1, .70, .42), l, .8, preset="hangat"); C.light("Dapur_Bulan", "AREA", (-.75, 3.5, 2.1), (0, 1.6, .7), 22, (.36, .52, 1), l, 1.0, preset="dapur"); C.light("Dapur_Isi", "AREA", (-1.0, -1.0, 2.2), (.9, 2.4, .8), 16, (.36, .48, .90), l, 1.6, preset="dapur"); bpy.data.objects["Kulkas_Cahaya"]["preset"] = "dapur"; bpy.data.objects["Kulkas_Cahaya"].data.energy = 6
    cam2("1_hangat", (.55, .10, 1.42), (-.22, 2.4, 1.10), 28, "hangat"); cam2("2_dapur", (-1.15, .10, 1.30), (.62, 2.6, .92), 30, "dapur"); tutup_simpan("ruang_makan")


SET = {n: globals()["s_" + n] for n in ("dalam_taksi", "jalan_malam", "jembatan_malam", "kamar_les", "ruang_makan")}
