"""Tokoh dan properti murid-les-palsu. Pink hanya untuk p_gantungan. Muka properti ke -Y."""
from aset_alat import *  # noqa: F401,F403
arah = KA.arah
SK_P = lambda: C.make_clay_mat("KG_KulitSiluet", (.055, .060, .072), .6, .02)
CAIR = lambda: G("CairanGelap", (.012, .010, .011), .04)


# ============================================================ tokoh
def seragam(q, c):
    panjang(q, c, -.06); jas(q, c, C.make_clay_mat("KG_BlazerSeragam", (.055, .07, .13), .85, 0), -.02, .07); dasi(q, c, (.42, .06, .07)); pasang_tangan(q, c); t = W(.10, .10, .11)
    for g in (-1, 1): tg(C.capsule(f"{q}_TaliTas{g}", (g * .115, -.13, .25), (R(-8), 0, R(3 * g)), .016, .22, t, O(q, "Spine"), c), q, "tas")
    tg(C.rbox(f"{q}_Tas", (0, .22, .20), (.30, .15, .36), t, c, O(q, "Spine"), .05), q, "tas"); tg(C.rbox(f"{q}_TasSaku", (0, .30, .12), (.22, .04, .15), W(.13, .13, .145), c, O(q, "Spine"), .018), q, "tas")
    p = C.empty(f"{q}_Gantungan_Pivot", (.085, .325, .235), O(q, "Spine"), c, .03); p.rotation_euler.z = R(180); a = set(bpy.data.objects); p_gantungan(c, p, q + "_Gantungan", 1.35); [tg(o, q, "tas") for o in set(bpy.data.objects) - a if o.type == "MESH"]


def tokoh_semua():
    q = "SOPIR"; c = tokoh(q, 0, ph(KUNING, (.28, .38, .52), (.10, .10, .12), (.36, .35, .34), (.05, .05, .05)), "neat", "collar", belly=1.15); topi(q, c, W(.08, .10, .16, .8)); dasi(q, c, (.10, .12, .20)); h = O(q, "Head"); pasang_tangan(q, c, "R"); pasang_tangan(q, c, "L")
    p = C.empty(f"{q}_Topi_Pivot", (0, .05, .30), h, c, .06)
    for o in list(c.objects):
        if o.name.startswith(f"{q}_Topi") and o.type == "MESH": o.parent = p; o.location -= p.location
    kl = bpy.data.materials[f"Clay_Skin_{q}"]
    for s in (-1, 1): y = BC.head_surface_y(s * .072, .23, .010); tg(C.shell_from_ellipsoid(f"{q}_Kelopak{s}", (s * .072, y, .23), (.030, .023, .033), lambda x, yy, z: z > .232, .004, kl, h, c), q, "ngantuk")
    b = G("KulitBasah", (.030, .012, .011), .06); C.set_blended(b); b.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .80
    for s in ("L", "R"): e = O(q, f"Elbow_{s}"); tg(C.sphere(f"{q}_Basah_{s}", (0, 0, -.232), (.0605, .0545, .060), b, e, c), q, "basah")
    [BC.set_fx(q, f, False) for f in ("ngantuk", "basah")]
    q = "PELAKU"; c = siluet(q, 1, rambut=(-.03,), scale=.96); pasang_tangan(q, c); q = "PELAKUSERAGAM"; c = polos(q, 2, ph(TERANG, (.74, .72, .68), (.055, .07, .13), (.02, .018, .02), (.03, .03, .035)), "neat", "skirt", scale=.96); seragam(q, c)
    q = "IBU"; c = tokoh(q, 3, ph(KUNING, (.20, .40, .40), (.20, .40, .40), (.045, .035, .035), (.52, .34, .20)), "bun", "gamis", belly=1.08, lengan=False, scale=.97); kacamata(q, c, W(.34, .14, .06, .4)); m = W(.78, .66, .36); pasang_tangan(q, c, "L"); pasang_tangan(q, c, "R"); pel = O(q, "Pelvis")
    for i in range(22): a, z = -math.pi / 2 + (i * 2.399) % 2.5 - 1.25, -.04 - (i % 8) * .070; rr = .200 + (-z) * .115; tg(C.sphere(f"{q}_Motif{i}", (rr * math.cos(a), rr * .80 * math.sin(a), z), (.017, .010, .017), m, pel, c, 1), q)
    for k in ("SOPIR", "IBU"): BC.set_expression(k, "neutral")


# ============================================================ gantungan, koper
@arah(.25, -1, .1)
def p_gantungan(c, r, n="Gantungan", s=1.0):
    """KUNCI CERITA: kelinci pink. Origin di cincin; ayunkan root. Satu-satunya benda pink."""
    p = C.empty(f"{n}_Badan_Pivot", (0, 0, 0), r, c, .02); p.scale = (s,) * 3; m = C.make_clay_mat("PINK_Gantungan", (.92, .16, .42), .5, .08); C.torus(f"{n}_Cincin", (0, 0, -.010), V, .011, .0018, logam(), p, c, 28, 8)
    [C.torus(f"{n}_Rantai{i}", (0, 0, -.026 - i * .008), (R(90), 0, R(90 * (i % 2))), .0048, .0013, logam(), p, c, 16, 6) for i in range(3)]
    C.sphere(f"{n}_Kepala", (0, 0, -.074), (.026, .019, .024), m, p, c); C.sphere(f"{n}_Tubuh", (0, 0, -.110), (.021, .016, .022), m, p, c)
    for g in (-1, 1): C.sphere(f"{n}_Kuping{g}", (g * .014, 0, -.047), (.0080, .006, .021), m, p, c, rot=(0, R(12 * g), 0)); C.sphere(f"{n}_Mata{g}", (g * .0095, -.0175, -.071), (.0032, .002, .0038), hitam(), p, c, 1); C.sphere(f"{n}_Kaki{g}", (g * .012, -.006, -.129), (.009, .011, .008), m, p, c, 1); C.sphere(f"{n}_Lengan{g}", (g * .021, -.004, -.103), (.006, .007, .011), m, p, c, 1)
    C.sphere(f"{n}_Hidung", (0, -.0195, -.078), (.0026, .0018, .002), hitam(), p, c, 1)


@arah(.6, -1, .4)
def p_koper(c, r):
    """Koper selalu tertutup, gantungan pink di pegangan atas. Koper_Pivot rotasi X; Koper_Gagang_Pivot geser Z (0 naik, -.33 masuk).
    fx 'tetes' (Koper_Tetes0-2_Pivot jatuh lewat Z), fx 'genangan' (skala Koper_Genangan_Pivot 0-1), fx 'basah' (sudut basah)."""
    KA.p_koper_troli(c, r); p = bpy.data.objects["Koper_Pivot"]; bpy.data.objects["Koper_Gagang_Pivot"].location.z = .29
    [C.rbox(f"Koper_AtasKaki{s}", (s * .07, -.13, .628), (.022, .030, .030), hitam(), c, p, .006) for s in (-1, 1)]; C.rbox("Koper_PeganganAtas", (0, -.13, .648), (.17, .030, .018), hitam(), c, p, .008)
    batang("Koper_TaliGantungan", (.055, -.142, .648), (.062, -.222, .625), .0035, hitam(), c, p); g = C.empty("Koper_Gantungan_Pivot", (.062, -.224, .628), p, c, .03); p_gantungan(c, g, "KoperGantungan", 1.45)
    m = CAIR(); a = [C.sphere("Koper_Basah0", (.165, -.185, .060), (.050, .022, .034), m, p, c), C.sphere("Koper_Basah1", (.120, -.196, .044), (.065, .010, .014), m, p, c), C.capsule("Koper_Alir", (.186, -.190, .10), (0, R(-6), 0), .005, .11, m, p, c)]; tandai(a, "basah")
    for i in range(3): e = C.empty(f"Koper_Tetes{i}_Pivot", (.172 - i * .004, -.112, .058 - i * .016), r, c, .02); tandai([C.lathe(f"Koper_Tetes{i}", [(.0001, .016), (.0022, .009), (.0052, 0), (.0040, -.0045), (.0001, -.006)], m, e, c, 20, subsurf=1)], "tetes")
    e = C.empty("Koper_Genangan_Pivot", (.16, -.13, .001), r, c, .05); o = C.mesh("Koper_Genangan", [(0, 0, .003)] + [((.15 + .030 * math.sin(3 * u) + .018 * math.cos(5 * u + 1)) * math.cos(u) * 1.25, (.13 + .026 * math.sin(2 * u + .6) + .016 * math.cos(5 * u)) * math.sin(u), 0) for i in range(72) for u in (i * math.tau / 72,)], [(0, 1 + i, 1 + (i + 1) % 72) for i in range(72)], m, c, e, smooth=True); tandai([o], "genangan")


# ============================================================ HP dan layar
@arah(.25, -1, .15)
def p_hp_les(c, r): "HP cerita. Layar: ganti_gambar('IMG_HPLes_Layar', nama). Getar: geser/putar root."; hp(c, r, "chat_2", "HPLes", (.09, .10, .12))
@arah(.25, -1, .15)
def p_hp_ibu(c, r): "HP ibu yang lagi nyari guru (S32), bisa ditempel di tangan."; hp(c, r, "chat_ibu", "HPIbu", (.70, .66, .58))


@arah(.12, -1, .05)
def p_dinding_hp(c, r):
    """54 HP (6 x 9). Tiap layar punya properti objek ['nyala'] 0-1; urutan nyala = LayarHP00 sampai LayarHP53."""
    mt = IMG("DindingHP", "chat_massal", 1.4); nt = mt.node_tree; b = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED"); at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_type, at.attribute_name = "OBJECT", "nyala"; mu = nt.nodes.new("ShaderNodeVectorMath"); mu.operation = "SCALE"; tx = nt.nodes["IMAGE"].outputs["Color"]
    nt.links.new(tx, mu.inputs[0]); nt.links.new(at.outputs["Fac"], mu.inputs["Scale"]); nt.links.new(mu.outputs[0], b.inputs["Base Color"]); nt.links.new(mu.outputs[0], b.inputs["Emission Color"]); b.inputs["Roughness"].default_value = .3
    C.box("DindingHP_Papan", (0, .03, .86), (.86, .03, 1.76), W(.035, .040, .052, .8), c, r, .01); u = list(range(54)); random.Random(5).shuffle(u); d0 = l0 = None
    for i in range(54):
        x, z = -.325 + (i % 6) * .13, 1.62 - (i // 6) * .19; e = C.empty(f"DindingHP_{i:02}_Pivot", (x, 0, z - .091), r, c, .02); e.scale = (1.17,) * 3
        if d0 is None: d0 = C.rbox("BadanHP00", (0, 0, .078), (.076, .0085, .156), W(.05, .055, .065, .4), c, e, .0085, segs=3); l0 = C.sheet("LayarHP00", .070, .140, mt, c, e, (0, -.0046, .078), V, n=1); o = l0
        else: q = bpy.data.objects.new(f"BadanHP{i:02}", d0.data); q.parent = e; q.location = d0.location; q.scale = d0.scale; c.objects.link(q); [setattr(q.modifiers.new("B", "BEVEL"), k, v) for k, v in (("width", .0085),)]; o = bpy.data.objects.new(f"LayarHP{i:02}", l0.data); o.parent = e; o.location = l0.location; o.rotation_euler = l0.rotation_euler; c.objects.link(o)
        o["nyala"] = 1.0; o["urutan"] = u[i]; C.box(f"DindingHP_Jepit{i:02}", (0, .010, .078), (.03, .02, .03), hitam(), c, e, 0)


@arah(.35, -1, .45)
def p_laptop(c, r):
    """Laptop polisi. Daftar 54 chat digulir lewat material IMG_LaptopDaftar, node 'GULIR' (Location Y 0 -> -0.88)."""
    laptop(c, r, "daftar_kepala"); mt = IMG("LaptopDaftar", "daftar_chat", 1.2); nt = mt.node_tree; mp = nt.nodes.new("ShaderNodeMapping"); mp.name = "GULIR"; uv = nt.nodes.new("ShaderNodeUVMap"); uv.uv_map = "UV"; nt.links.new(uv.outputs[0], mp.inputs[0]); nt.links.new(mp.outputs[0], nt.nodes["IMAGE"].inputs["Vector"])
    k = .197 / .315 * 1000 / 5760; mp.inputs["Scale"].default_value = (1, k, 1); mp.inputs["Location"].default_value = (0, 1 - k, 0); o = bpy.data.objects["Laptop_Layar"]; o.data.materials[0] = mt; o["gulir_akhir"] = 0.0; o["gulir_awal"] = 1 - k


@arah(.3, -1, .1)
def p_interkom(c, r):
    "Panel bel; layar IMG_Interkom_Layar: murid sendirian, tanpa koper."
    KA.p_interkom(c, r); ganti_gambar("IMG_Interkom_Layar", "interkom_murid")


# ============================================================ kertas
def siluet_garis(anak=False):
    """Garis luar (x, z) potongan orang dari beberapa bentuk; tinggi ibu 1.0."""
    if anak: return [bulat(0, .60, .095, .10), [(-.05, .52), (.05, .52), (.105, .47), (.085, .27), (.135, .13), (-.135, .13), (-.085, .27), (-.105, .47)], [(-.075, .14), (-.025, .14), (-.030, 0), (-.085, 0)], [(.025, .14), (.075, .14), (.085, 0), (.030, 0)], [(-.095, .47), (-.075, .41), (-.175, .30), (-.205, .325)], [(.095, .47), (.140, .28), (.108, .27), (.075, .41)], [(.06, .50), (.165, .46), (.165, .27), (.06, .27)], bulat(-.075, .575, .035, .06), bulat(.075, .575, .035, .06)]
    return [bulat(0, .885, .100, .105), bulat(.06, .985, .055), [(-.05, .79), (.05, .79), (.135, .74), (.095, .52), (.195, .16), (-.195, .16), (-.095, .52), (-.135, .74)], [(-.09, .17), (-.03, .17), (-.035, 0), (-.105, 0)], [(.03, .17), (.09, .17), (.105, 0), (.035, 0)], [(-.125, .74), (-.085, .70), (-.185, .43), (-.225, .44)], [(.125, .74), (.085, .70), (.265, .345), (.300, .37)]]


def potongan(c, par, n, anak, s, m, t=.006): [potong(c, par, f"{n}_{i}", [(x * s, z * s) for x, z in g], m, t + .0004 * i) for i, g in enumerate(siluet_garis(anak))]


@arah(.15, -1, .18)
def p_siluet_ibu_anak(c, r):
    """Panggung kertas. SiluetIbu_Pivot dan SiluetAnak_Pivot jatuh ke depan: rotasi X 0 -> 90 derajat."""
    kr, tn = M("KertasPanggung", (.62, .56, .44), .9), M("KertasSiluet", (.035, .040, .055), .9); C.rbox("Panggung_Alas", (0, -.10, -.012), (.92, .72, .024), kayu(), c, r, .008); n = 14; vs = [(sx * .44, y, z) for y, z in [(-.42, .001), (.12, .001)] + [(.12 + .10 * math.sin(i * math.pi / 2 / n), .001 + .10 * (1 - math.cos(i * math.pi / 2 / n))) for i in range(1, n + 1)] + [(.22, .84)] for sx in (-1, 1)]
    C.mesh("Panggung_Latar", vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(vs) // 2 - 1)], kr, c, r, smooth=True); rm, at = M("KertasRumah", (.46, .40, .30), .9), M("KertasAtap", (.30, .16, .10), .9)
    potong(c, r, "Rumah_Badan", [(-.25, 0), (.25, 0), (.25, .40), (-.25, .40)], rm, .008, .13); potong(c, r, "Rumah_Atap", [(-.31, .385), (.31, .385), (0, .64)], at, .010, .122); potong(c, r, "Rumah_Pintu", [(-.05, 0), (.05, 0), (.05, .21), (-.05, .21)], at, .004, .124); [potong(c, r, f"Rumah_Jendela{s}", [(s * .16 - .045, .20), (s * .16 + .045, .20), (s * .16 + .045, .30), (s * .16 - .045, .30)], M("KertasJendela", (.80, .62, .26), .9), .004, .124) for s in (-1, 1)]
    a = C.empty("SiluetIbu_Pivot", (-.075, -.10, .002), r, c, .05); potongan(c, a, "SiluetIbu", False, .40, tn); b = C.empty("SiluetAnak_Pivot", (.128, -.10, .002), r, c, .05); potongan(c, b, "SiluetAnak", True, .40, tn)
    for p, x in ((a, 0), (b, 0)): C.box(f"{p.name[:-6]}_Kaki", (x, .018, .004), (.06, .034, .006), tn, c, p, .001)


@arah(.05, -1, .02)
def p_bayangan_dua(c, r):
    """S36: dua bayangan seukuran orang untuk ditempel di dinding (muka -Y), ibu di kiri dan anak di kanan. Tumbuh lewat skala *_Pivot, pudar lewat Alpha material BayanganDinding."""
    m = M("BayanganDinding", (.006, .007, .010), 1.0); a = C.empty("BayanganIbu_Pivot", (-.36, 0, 0), r, c, .1); potongan(c, a, "BayanganIbu", False, 1.75, m, .002); b = C.empty("BayanganAnak_Pivot", (.52, 0, 0), r, c, .1); potongan(c, b, "BayanganAnak", True, 1.75, m, .002)
    for o in c.objects:
        if o.type == "MESH": o.visible_shadow = False


@arah(.15, -1, .1)
def p_kalender(c, r):
    """Kalender dinding harian. Mundur waktu: Kalender_25_Pivot lalu Kalender_24_Pivot rotasi X -168 -> 0 (lembar turun kembali)."""
    C.box("Kalender_Papan", (0, .006, .20), (.30, .010, .42), M("PapanKalender", (.34, .20, .11), .7), c, r, .003)
    for i, t in enumerate((26, 25, 24)): p = C.empty(f"Kalender_{t}_Pivot", (0, -.002 - i * .003, .375), r, c, .03); C.sheet(f"Kalender_{t}", .27, .3375, IMG(f"Kalender{t}", f"kalender_{t}"), c, p, (0, 0, -.169), V, n=8)
    C.box("Kalender_Jepit", (0, -.010, .385), (.28, .020, .022), logam(), c, r, .004)


@arah(.1, -.5, 1)
def p_map(c, r):
    "Map kasus berlabel nama pelaku. Map0_Sampul_Pivot untuk membuka."
    P.map_kasus(c, r); C.sheet("Map_Label", .165, .077, IMG("MapLabel", "label_map"), c, bpy.data.objects["Map0_Sampul_Pivot"], (.115, .055, .0022), n=2)


@arah(.15, -.6, 1)
def p_buku_catatan(c, r):
    """Catatan pemeriksaan. Tinta melebar: skala Catatan_Tinta_Pivot 0.15 -> 1. Pena: Catatan_Pena_Pivot."""
    C.rbox("Catatan_Tebal", (0, 0, .008), (.200, .262, .014), kertas(), c, r, .003); C.sheet("Catatan_Lembar", .198, .258, IMG("Catatan", "catatan_periksa"), c, r, (0, 0, .0154), n=2); C.rbox("Catatan_Alas", (0, 0, .001), (.212, .274, .004), W(.10, .12, .16), c, r, .001)
    x, y = .0045, .0505; t = C.empty("Catatan_Tinta_Pivot", (x, y, .0157), r, c, .01); C.mesh("Catatan_Tinta", [(0, 0, 0)] + [((.0095 + .0016 * math.sin(i * 1.9) + .001 * math.cos(i * 3.1)) * math.cos(i * math.tau / 32), (.0090 + .0014 * math.cos(i * 2.3)) * math.sin(i * math.tau / 32), 0) for i in range(32)], [(0, 1 + i, 1 + (i + 1) % 32) for i in range(32)], G("Tinta", (.012, .015, .06), .12), c, t); TP.pena(c, r, "Catatan", (x, y, .0158), W(.05, .06, .10, .3), (38, 0, 40))


@arah(.3, -1, .1)
def p_seragam(c, r):
    """Seragam di gantungan baju, label BEKAS (Label_Pivot berayun), gantungan pink di saku jas."""
    KA.p_seragam(c, r); p = bpy.data.objects["Seragam_Pivot"]; C.rbox("Seragam_Saku", (.105, -.083, -.40), (.075, .010, .012), W(.10, .12, .20), c, p, .003, (0, 0, R(18)))
    g = C.empty("Seragam_Gantungan_Pivot", (.105, -.092, -.40), p, c, .03); p_gantungan(c, g, "SeragamGantungan", 1.15); q = C.empty("Label_Pivot", (-.085, -.100, -.27), p, c, .03); batang("Label_Tali", (0, .004, .02), (0, -.004, -.045), .0016, W(.60, .52, .40), c, q, 8); C.sheet("Label_Kertas", .150, .090, IMG("LabelBekas", "label_bekas", .15), c, q, (0, -.006, -.088), V, n=2); C.box("Label_Belakang", (0, -.0045, -.088), (.150, .002, .090), kertas(), c, q, 0)


@arah(.1, -.7, 1)
def p_seragam_lipat(c, r):
    "Seragam terlipat rapi (S44)."
    nv = kain(.055, .07, .13); C.rbox("Lipat_Rok", (0, 0, .018), (.30, .24, .036), kain(.09, .11, .19), c, r, .014); C.rbox("Lipat_Jas", (0, 0, .055), (.29, .23, .040), nv, c, r, .018); C.rbox("Lipat_Kemeja", (0, .035, .078), (.13, .15, .012), kain(.70, .68, .64), c, r, .005)
    for s in (-1, 1): C.rbox(f"Lipat_Kerah{s}", (s * .036, .080, .088), (.062, .040, .010), kain(.70, .68, .64), c, r, .004, (0, 0, R(-28 * s))); C.rbox(f"Lipat_Lapel{s}", (s * .082, .010, .080), (.050, .19, .012), nv, c, r, .005, (0, 0, R(10 * s)))
    C.mesh("Lipat_Dasi", [(-.014, .075, .0885), (.014, .075, .0885), (.024, -.075, .0885), (0, -.100, .0885), (-.024, -.075, .0885)], [(4, 3, 2, 1, 0)], W(.42, .06, .07), c, r).modifiers.new("S", "SOLIDIFY").thickness = .004


# ============================================================ benda kecil
@arah(.35, -1, .5)
def p_topi_pantai(c, r):
    "Topi pantai dan kacamata hitam; TopiPantai_Pivot dan KacamataPantai_Pivot dipasang di atas koper."
    p = C.empty("TopiPantai_Pivot", (0, 0, 0), r, c, .05); m = kain(.74, .56, .30); C.lathe("TopiPantai", [(.001, .130), (.055, .126), (.092, .095), (.100, .022), (.115, .010), (.165, .006), (.215, .016), (.217, .010), (.165, 0), (.105, 0)], m, p, c, 56, subsurf=1); [C.torus(f"TopiPantai_Anyam{i}", (0, 0, .009 + i * .0015), (0, 0, 0), .13 + i * .026, .0035, W(.62, .44, .22), p, c, 56, 6) for i in range(4)]; C.torus("TopiPantai_Pita", (0, 0, .034), (0, 0, 0), .099, .012, W(.10, .34, .52), p, c, 48, 10).scale = (1, 1, 1.5)
    q = C.empty("KacamataPantai_Pivot", (0, -.26, .035), r, c, .04)
    for s in (-1, 1): C.sphere(f"KacamataPantai_Lensa{s}", (s * .043, 0, 0), (.036, .006, .030), G("LensaHitam", (.01, .012, .02), .05), q, c); C.torus(f"KacamataPantai_Bingkai{s}", (s * .043, 0, 0), V, .035, .0055, W(.80, .52, .10, .35), q, c, 40, 10); batang(f"KacamataPantai_Tangkai{s}", (s * .078, .004, .008), (s * .074, .115, .004), .004, W(.80, .52, .10, .35), c, q, 10)
    batang("KacamataPantai_Hidung", (-.010, 0, .006), (.010, 0, .006), .005, W(.80, .52, .10, .35), c, q, 10)


@arah(.3, -1, .4)
def p_gelas(c, r): "Gelas air polos."; gelas(c, r, "GelasAir", (.30, .38, .42), .034, .105)


@arah(-.55, -1, .12)
def p_kulkas(c, r):
    """Kulkas clay. Kulkas_Pintu_Pivot rotasi Z 0 (tutup), 34 (mengintip), 100 (terbuka); engsel di kanan; Mata_Pivot dan Pupil_Pivot (geser X/Z) melirik; fx 'mata'."""
    m, d = M("KulkasClay", (.42, .56, .52), .55), M("KulkasDalam", (.075, .11, .13), .6); w, h, t = .68, 1.55, .62
    for n, l, s in (("Kiri", (-w / 2 + .025, 0, h / 2 + .05), (.05, t, h)), ("Kanan", (w / 2 - .025, 0, h / 2 + .05), (.05, t, h)), ("Atas", (0, 0, h + .02), (w, t, .06)), ("Bawah", (0, 0, .08), (w, t, .06)), ("Belakang", (0, t / 2 - .02, h / 2 + .05), (w, .04, h)), ("Sekat", (0, 0, 1.10), (w - .04, t - .02, .05))): C.rbox(f"Kulkas_{n}", l, s, m, c, r, .018)
    C.box("Kulkas_Lapis", (0, t / 2 - .045, .58), (w - .10, .01, .98), d, c, r, 0); [C.box(f"Kulkas_LapisSisi{s}", (s * (w / 2 - .053), .0, .58), (.006, t - .06, .98), d, c, r, 0) for s in (-1, 1)]; [C.box(f"Kulkas_Rak{i}", (0, .05, .40 + i * .34), (w - .11, t - .18, .014), M("RakKulkas", (.55, .66, .70), .25), c, r, .003) for i in range(2)]
    e = C.empty("Kulkas_Pintu_Pivot", (w / 2, -t / 2, .06), r, c, .1); e.rotation_euler.z = R(34); C.rbox("Kulkas_Pintu", (-w / 2, -.035, .515), (w, .07, 1.02), m, c, e, .030); C.rbox("Kulkas_Tangkai", (-w + .07, -.095, .62), (.035, .045, .34), logam(), c, e, .015); f = C.empty("Kulkas_Freezer_Pivot", (w / 2, -t / 2, 1.115), r, c, .1); C.rbox("Kulkas_Freezer", (-w / 2, -.035, .24), (w, .07, .47), m, c, f, .030); C.rbox("Kulkas_TangkaiFreezer", (-w + .07, -.095, .14), (.035, .045, .18), logam(), c, f, .015)
    C.cylinder("Kulkas_Engsel", (w / 2 - .012, -t / 2 - .012, .57), (0, 0, 0), .030, 1.02, m, r, c); [C.cylinder(f"Kulkas_Kaki{a}{b}", (a * .27, b * .24, .025), (0, 0, 0), .03, .05, hitam(), r, c) for a in (-1, 1) for b in (-1, 1)]; [C.rbox(f"Kulkas_Botol{i}", (.06 + i * .10, .12, .50), (.07, .07, .17), W(*w_), c, r, .02) for i, w_ in enumerate(((.62, .42, .12), (.24, .42, .22)))]
    q = C.empty("Mata_Pivot", (-.165, -.215, .84), r, c, .05); u = C.empty("Pupil_Pivot", (0, 0, 0), q, c, .03); a = []
    for s in (-1, 1): a += [C.sphere(f"Mata_Putih{s}", (s * .058, 0, 0), (.052, .040, .062), M("PutihMata", (.92, .92, .88), .3), q, c), C.sphere(f"Mata_Pupil{s}", (s * .058, -.034, -.010), (.022, .012, .026), G("PupilHitam", (.01, .01, .012), .04), u, c)]
    tandai(a, "mata"); C.light("Kulkas_Cahaya", "POINT", (.0, -.02, 1.02), (0, 0, 0), 5, (.86, .95, 1), c, preset="kulkas").parent = r


# ============================================================ tangan
def _basah(P0, r, c):
    b = G("KulitBasah", (.030, .012, .011), .06); C.set_blended(b); b.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .74; a = []
    for o in [o for o in c.objects if o.name.startswith(P0 + "_") and o.type == "MESH" and not any(k in o.name for k in ("Lengan", "Manset", "Pergelangan"))]:
        q = o.copy(); q.data = o.data.copy(); q.name = o.name + "_Film"; q.data.materials.clear(); q.data.materials.append(b); c.objects.link(q); d = q.modifiers.new("D", "DISPLACE"); d.strength, d.mid_level = .0010, 0; a.append(q)
    [a.append(C.lathe(f"{P0}_Jatuh{i}", [(.0001, -.012), (.0016, -.004), (.0040, .004), (.0030, .008), (.0001, .010)], CAIR(), C.empty(f"{P0}_Jatuh{i}_Pivot", l, r, c, .01), c, 20, subsurf=1)) for i, l in enumerate(((.044, .040, .016), (.030, .010, .026)))]
    return a


@arah(.0, -.75, 1)
def p_tangan_you(c, r):
    """Dua telapak you menghadap atas, jari ke +Y (S07, S46). fx 'tangan_basah'. Tepuk: geser X TanganYouKa/Ki_Pivot. Pose: P.pose_tangan('YouKa', ...)."""
    k, l = M("KulitManeh", (.78, .56, .41), .64, .14), M("LenganSopir", (.28, .38, .52), .8); a = []
    for n, s in (("Ka", 1), ("Ki", -1)):
        p = C.empty(f"TanganYou{n}_Pivot", (s * .085, 0, .05), r, c, .05); p.rotation_euler = (R(8), 0, R(6 * s)); q = C.empty(f"You{n}_Root", (0, 0, 0), p, c, .03); q.rotation_euler.y = R(180); q.scale = (s, 1, 1); P.tangan(c, q, f"You{n}", k, l, "rileks"); a += _basah(f"You{n}", q, c)
    tandai(a, "tangan_basah")


@arah(-.5, .4, 1)
def p_tangan_guru(c, r): "Tangan guru mengetik, lengan krem. Pose: P.pose_tangan('TGuru', ...)."; P.tangan(c, r, "TGuru", M("KulitGuru", (.78, .56, .41), .64, .14), M("KemejaGuru", (.66, .52, .40), .8), "tunjuk")
@arah(-.5, .4, 1)
def p_tangan_pelaku(c, r): "Tangan siluet, lengan polos (menggeser gelas S17)."; P.tangan(c, r, "TPelaku", SK_P(), M("LenganSiluet", (.026, .030, .038), .85), "genggam"); P.POSE_TANGAN["gelas"] = ((30, 40), (32, 42), (34, 44), (38, 48), (18, 20)); P.pose_tangan("TPelaku", "gelas")


PROP = {n: globals()["p_" + n] for n in ("gantungan", "koper", "hp_les", "hp_ibu", "dinding_hp", "laptop", "interkom", "siluet_ibu_anak", "bayangan_dua", "kalender", "map", "buku_catatan", "seragam", "seragam_lipat", "topi_pantai", "gelas", "kulkas", "tangan_you", "tangan_guru", "tangan_pelaku")}
