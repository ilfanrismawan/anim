"""Kasus: wowon-aki-banyu, jung-yoo-jung, erin-patterson, lee-choon-jae."""
from kg import *  # noqa: F401,F403
import kg as K
SQ = {"Pelvis_z": .30, "Leg_L": (R(-115), 0, R(12)), "Knee_L": (R(130), 0, 0), "Leg_R": (R(-115), 0, R(-12)), "Knee_R": (R(130), 0, 0)}
POSE = {"telepon": {"Head": (0, R(8), 0), "Shoulder_R": (R(-28), R(20), 0), "Elbow_R": (R(-138), 0, R(-12))}, "jongkok": dict(SQ, Spine=(R(20), 0, 0), Shoulder_L=(R(-50), 0, 0), Elbow_L=(R(-25), 0, 0), Shoulder_R=(R(-50), 0, 0), Elbow_R=(R(-25), 0, 0)),
        "baca": {"Head": (R(12), 0, 0), "Shoulder_L": (R(-34), 0, 0), "Elbow_L": (R(-66), 0, R(-20)), "Shoulder_R": (R(-34), 0, 0), "Elbow_R": (R(-66), 0, R(20))}, "bawa": {"Shoulder_L": (R(-20), 0, 0), "Elbow_L": (R(-70), 0, 0), "Shoulder_R": (R(-20), 0, 0), "Elbow_R": (R(-70), 0, 0)},
        "tarik_koper": {"Shoulder_R": (R(28), 0, 0), "Elbow_R": (R(-8), 0, 0), "Leg_L": (R(-14), 0, 0), "Leg_R": (R(12), 0, 0), "Spine": (R(5), 0, 0)}}


def arah(*a):
    def f(fn): fn.arah = a; return fn
    return f


# ============================================================ WOWON
def c_wowon():
    c = siluet("WOWON_DUKUN", 0, "peci", scale=1.05); h = O("WOWON_DUKUN", "Head"); m = C.make_clay_mat("KG_KainDukun", (.030, .024, .024), .9, 0)
    for o in c.objects:
        if o.type == "MESH" and "Peci" in o.name: o.data.materials[0] = m
    tg(C.lathe("WOWON_DUKUN_Sarung", [(.180, .08), (.205, -.10), (.225, -.40), (.235, -.60), (.225, -.62)], m, O("WOWON_DUKUN", "Pelvis"), c, 40, .82, .012, 1), "WOWON_DUKUN"); pasang_tangan("WOWON_DUKUN", c)
    c = siluet("WOWON_REKAN1", 1, "cap", cap=(.02, .022, .028), belly=1.12); c = siluet("WOWON_REKAN2", 2, "neat", scale=.98)
    c = tokoh("WOWON_TKW", 3, ph(SAWO, (.50, .22, .24), (.12, .13, .20), (.03, .025, .025), (.30, .18, .14), hijab=(.62, .42, .36)), "hijab", "skirt", scale=.96); pasang_tangan("WOWON_TKW", c)
    tokoh("WOWON_TETANGGA", 4, ph(SAWO, (.62, .58, .48), (.16, .15, .17), (.05, .045, .045), (.10, .08, .07)), "peci", "collar", belly=1.2, lengan=False)


@arah(.3, -1, .25)
def p_hp_jadul(c, r):
    """HP tombol; layar 'AKI BANYU' (node HPJadul). Getarkan HPJadul_Pivot."""
    p = C.empty("HPJadul_Pivot", (0, 0, 0), r, c, .03); m = W(.10, .13, .22, .4); C.rbox("HPJadul_Badan", (0, 0, .058), (.048, .017, .116), m, c, p, .009); C.rbox("HPJadul_Bingkai", (0, -.0082, .084), (.040, .003, .040), hitam(), c, p, .002); layar(c, p, "HPJadul_Layar", .034, .0255, "hp_banyu", (0, -.0102, .084), e=1.6); C.cylinder("HPJadul_Antena", (.017, .002, .122), (0, 0, 0), .0045, .020, hitam(), p, c, .001); C.rbox("HPJadul_Navigasi", (0, -.0092, .055), (.017, .004, .009), logam(), c, p, .002)
    [C.rbox(f"HPJadul_Tuts{j}{i}", (-.0135 + i * .0135, -.0092, .044 - j * .0105), (.011, .004, .0075), W(.72, .72, .68), c, p, .0018, segs=2) for j in range(4) for i in range(3)]


@arah(.2, -.7, 1)
def p_amplop_uang(c, r):
    """Trik gandakan uang. Lidah: AmplopUang_Lidah_Pivot; uang keluar: AmplopUang_Isi_Pivot (geser Y)."""
    a = W(.80, .77, .69, .85); C.rbox("AmplopUang_Belakang", (0, 0, .002), (.24, .125, .003), a, c, r, .001); q = C.empty("AmplopUang_Isi_Pivot", (0, .045, .005), r, c, .03)
    for i in range(6): lembar(c, q, f"AmplopUang_Lembar{i}", .165, .075, "uang", (-.006 + i * .003, i * .004, i * .0012), (0, 0, R(-4 + i * 1.6)), .003).name = f"AmplopUang_Lembar{i}"
    C.mesh("AmplopUang_Depan", [(-.12, -.0625, .013), (.12, -.0625, .013), (.12, .030, .013), (0, -.010, .016), (-.12, .030, .013)], [(0, 1, 2, 3, 4)], a, c, r).modifiers.new("S", "SOLIDIFY").thickness = .0012
    p = C.empty("AmplopUang_Lidah_Pivot", (0, .0625, .004), r, c, .02); C.mesh("AmplopUang_Lidah", [(-.12, 0, 0), (.12, 0, 0), (0, .075, .012)], [(0, 1, 2)], W(.70, .66, .57, .85), c, p)


@arah(.4, -1, .6)
def p_sesajen(c, r):
    """Nampan: kopi hitam, bunga, telur, dupa. Asap: Sesajen_Uap_Pivot."""
    C.lathe("Sesajen_Nampan", [(.001, .004), (.20, .004), (.225, .022), (.232, .024), (.226, .014), (.205, 0), (.001, 0)], SF("Anyaman", (.42, .27, .12), "fabric", .85, scale=.7), r, c, 56, subsurf=1); g = C.empty("Sesajen_Kopi_Root", (-.10, -.05, .005), r, c, .03); gelas(c, g, "Sesajen_Kopi"); rnd = random.Random(4)
    for i in range(46): a, q = rnd.uniform(0, 6.28), rnd.uniform(0, .075); C.sphere(f"Sesajen_Bunga{i}", (.09 + q * math.cos(a), -.05 + q * math.sin(a), .012 + rnd.uniform(0, .016) * (1 - q / .08)), (.011, .008, .003), W(*((.62, .08, .10), (.80, .76, .66), (.70, .30, .40))[i % 3]), r, c, 0, (rnd.uniform(-.6, .6), rnd.uniform(-.6, .6), a), 10, 6)
    for i in range(3): C.sphere(f"Sesajen_Telur{i}", (-.04 + i * .045, .085, .028), (.020, .020, .026), W(.72, .52, .38, .5), r, c, 1)
    C.lathe("Sesajen_Pedupaan", [(.001, .0), (.036, .002), (.030, .014), (.044, .040), (.046, .052), (.040, .050), (.030, .030), (.001, .028)], W(.34, .16, .09, .85), r, c, 36, subsurf=1).location = (.125, .085, .006); C.sphere("Sesajen_Bara", (.125, .085, .046), (.028, .028, .010), E("Bara", (1, .22, .04), 3), r, c, 1); q = C.empty("Sesajen_Asap_Root", (.125, .085, 0), r, c, .02); TP.uap(c, q, "Sesajen", .06, 1.4)


@arah(.35, -1, .3)
def p_wayang_golek(c, r):
    """Wayang golek polos (bukan tokoh tertentu). Kepala: Golek_Kepala_Pivot; tangan: Golek_Tangan-1/1_Pivot."""
    ky, kn = W(.62, .34, .20, .45), kain(.10, .13, .24); batang("Golek_Tusuk", (0, 0, 0), (0, 0, .30), .008, kayu(), c, r); C.lathe("Golek_Sarung", [(.095, .05), (.090, .12), (.062, .24), (.050, .30), (.068, .345), (.050, .385), (.001, .39)], kn, r, c, 40, .8, subsurf=1); [C.torus(f"Golek_Lis{z}", (0, 0, z), (0, 0, 0), q, .005, kuningan(), r, c).__setattr__("scale", (1, .8, 1)) for z, q in ((.07, .095), (.30, .052))]
    h = C.empty("Golek_Kepala_Pivot", (0, 0, .39), r, c, .03); C.cylinder("Golek_Leher", (0, 0, .015), (0, 0, 0), .014, .04, ky, h, c); C.sphere("Golek_Kepala", (0, 0, .070), (.040, .042, .050), ky, h, c); C.cone("Golek_Hidung", (0, -.048, .068), V, .009, .002, .024, ky, h, c); [C.sphere(f"Golek_Mata{s}", (s * .016, -.037, .080), (.006, .004, .004), hitam(), h, c, 1) for s in (-1, 1)]
    C.lathe("Golek_Mahkota", [(.043, .092), (.050, .098), (.046, .112), (.036, .135), (.018, .155), (.004, .185), (.001, .188)], kuningan(), h, c, 36, subsurf=1); [C.torus(f"Golek_Sumping{s}", (s * .046, .008, .085), (0, R(90), 0), .016, .006, kuningan(), h, c, 24, 8) for s in (-1, 1)]
    for s in (-1, 1): p = C.empty(f"Golek_Tangan{s}_Pivot", (s * .066, 0, .345), r, c, .03); batang(f"Golek_Lengan{s}", (0, 0, 0), (s * .045, -.02, -.10), .011, ky, c, p); batang(f"Golek_Hasta{s}", (s * .045, -.02, -.10), (s * .075, -.085, -.055), .009, ky, c, p); C.sphere(f"Golek_Telapak{s}", (s * .080, -.093, -.047), (.012, .013, .012), ky, p, c, 1); C.torus(f"Golek_Gelang{s}", (s * .068, -.070, -.066), (R(50), 0, 0), .011, .004, kuningan(), p, c, 20, 6); batang(f"Golek_Tuding{s}", (s * .080, -.095, -.05), (s * .10, -.075, -.36), .003, kayu(), c, p)


def p_kopi_tubruk(c, r):
    """Gelas kopi di tatakan; simbol saja, tanpa bahan apa pun yang ditunjukkan."""
    piring(c, r, "Tubruk_Tatakan", (.70, .68, .62), .075); g = C.empty("Tubruk_Gelas_Pivot", (0, 0, .012), r, c, .03); gelas(c, g, "Tubruk"); TP.uap(c, g, "Tubruk", .10); batang("Tubruk_Sendok", (.055, -.06, .030), (.10, .05, .024), .0035, logam(), c, r); C.sphere("Tubruk_SendokUjung", (.052, -.068, .028), (.012, .017, .004), logam(), r, c, 1)
@arah(.35, -1, .55)
def p_paspor_tiket(c, r):
    """Pekerja migran: tas pakaian + paspor polos."""
    m = kain(.18, .28, .46); C.rbox("TasMigran_Badan", (0, 0, .17), (.56, .28, .32), m, c, r, .09); C.box("TasMigran_Ritsleting", (0, 0, .333), (.46, .014, .006), logam(), c, r, .001); C.rbox("TasMigran_Saku", (0, -.148, .14), (.34, .03, .18), W(.12, .20, .34, .9), c, r, .012)
    for y in (-.07, .07):
        pt = [(-.15 + .30 * i / 12, y, .31 + .13 * math.sin(math.pi * i / 12)) for i in range(13)]; [batang(f"TasMigran_Tali{y}{i}", pt[i], pt[i + 1], .011, W(.12, .20, .34, .9), c, r, 8) for i in range(12)]
    e = C.empty("Paspor_Pivot", (.10, -.30, 0), r, c, .03); e.rotation_euler.z = R(14); C.rbox("Paspor_Badan", (0, 0, .005), (.125, .090, .009), W(.16, .23, .21), c, e, .002); lembar(c, e, "Paspor_Sampul", .122, .087, "paspor", (0, 0, .0100), lengkung=0)


def s_kontrakan():
    """Ruang belakang kontrakan: lantai keramik dibongkar, lubang kosong 'septic tank'."""
    c, l = mulai("Kontrakan", (.012, .013, .020)); w, t = SF("TembokKontrakan", (.36, .42, .40), "plaster", .95), SF("KayuKontrakan", (.24, .15, .09), "wood", .7); W0, D, H = 3.2, 4.4, 2.7; lm = SF("KeramikKontrakan", (.46, .43, .37), "tile", .5, color2=(.20, .18, .15), scale=.8); hx, hy, q = .35, 2.35, .52
    boks("Lantai", [(-1.8, hx - q, -.9, 4.6, -.06, 0), (hx + q, 1.8, -.9, 4.6, -.06, 0), (hx - q, hx + q, -.9, hy - q, -.06, 0), (hx - q, hx + q, hy + q, 4.6, -.06, 0)], lm, c); B("Plafon", (0, D / 2, H), (3.5, D + .3, .04), SF("Plafon", (.34, .33, .29), "plaster", .95), c, 0)
    a = dinding(c, "Belakang", (-1.6, D), (1.6, D), H, w, t, [(.25, 1.10, 0, 2.05)]); b = dinding(c, "Kiri", (-1.6, 0), (-1.6, D), H, w, t); k = dinding(c, "Kanan", (1.6, D), (1.6, 0), H, w, t, [(1.0, 1.9, 1.1, 2.1)]); K.pintu(c, a, "PintuBelakang", (.25, 1.10, 0, 2.05), (.20, .26, .28)); K.jendela(c, k, "JendelaSamping", (1.0, 1.9, 1.1, 2.1), tirai=kain(.42, .20, .16))
    tm = W(.17, .105, .06, .95); boks("Lubang_Dinding", [(hx - q - .05, hx - q, hy - q, hy + q, -1.3, -.05), (hx + q, hx + q + .05, hy - q, hy + q, -1.3, -.05), (hx - q, hx + q, hy - q - .05, hy - q, -1.3, -.05), (hx - q, hx + q, hy + q, hy + q + .05, -1.3, -.05)], tm, c); B("Lubang_Dasar", (hx, hy, -1.3), (1.1, 1.1, .05), W(.09, .055, .035, .98), c, 0)
    gundukan(c, "TanahGalian", (-.85, 2.75, .02), (.55, .62, .34)); rnd = random.Random(3)
    for i in range(9): B(f"PecahanKeramik{i}", (hx + rnd.uniform(-.9, .8), hy - .80 + rnd.uniform(-.18, .12), .012 + i * .004), (rnd.uniform(.08, .2), rnd.uniform(.08, .16), .012), lm, c, .001, (0, R(rnd.uniform(-9, 9)), rnd.uniform(0, 3)))
    taruh(c, DA.p_cangkul, "CANGKUL_Root", (-1.05, 3.75, 0), 20); C.rbox("PapanPenutup", (1.28, 3.35, .62), (.05, .9, 1.25), t, c, None, .01, (0, R(-10), 0)); taruh(c, TP.p_ember, "EMBER_Root", (1.15, 1.25, 0), 30)
    B("Tikar", (-.72, .72, .006), (1.35, 1.6, .012), SF("Tikar", (.48, .36, .17), "fabric", .9, scale=.35), c, .003); taruh(c, p_kopi_tubruk, "KOPI_Root", (-.55, .75, .012), 0, 1.15); taruh(c, p_hp_jadul, "HPJADUL_Root", (-.95, .55, .02)).rotation_euler.x = R(-88)
    anchor(c, "Penggali", (-.35, 1.55, 0), 200); anchor(c, "BibirLubang", (hx, hy - q, 0)); anchor(c, "DasarLubang", (hx, hy, -1.27)); anchor(c, "Tetangga_Pintu", (-.92, 4.0, 0)); lampu_gantung(c, l, "Bohlam", (.1, 2.0, 2.15), e=52, kap=W(.30, .28, .22)); C.light("Isi", "AREA", (-.6, -.9, 2.1), (.2, 2.4, .3), 26, (.55, .66, 1), l, 1.6); C.light("DalamLubang", "SPOT", (hx - .1, hy - .1, 2.2), (hx, hy, -1.2), 60, (1, .78, .5), l, spot=26)
    K.cam("1_lubang", (-.45, -1.7, 1.95), (.10, 2.5, .35), 24); K.cam("2_atas", (.10, 1.1, 2.45), (hx, hy + .05, -.6), 24); simpan("kontrakan")


def s_rumah_cianjur():
    """Rumah desa; tanah di samping punya bekas galian yang sudah rata (GRP_Garis = garis polisi)."""
    c, l = mulai("RumahCianjur", (.045, .058, .105)); tanah(c, "Halaman", (.20, .13, .075), 30, 26, 6, lambda x, y: .05 * math.sin(x * 1.3) * math.cos(y * .9), .4, (1.4, 3.2), (.085, .13, .045)); DS.rumah(c, "Rumah", -1.0, 9.0, 0, (.34, .40, .36)); rnd = random.Random(2)
    for i, (x, y) in enumerate(((3.7, 7.5), (4.8, 9.5), (-5.0, 8.5), (5.6, 6.0))): DS.pisang(c, f"Pisang{i}", x, y, 0, rnd)
    for i, (x, y) in enumerate(((-6.5, 12), (-2, 14.5), (3.5, 14), (7.5, 12))): pohon(c, f"Pohon{i}", x, y, 1.6 + .2 * i, seed=i)
    DS.rumput("RumputTepi", c, [(rnd.choice((-1, 1)) * rnd.uniform(2.4, 8), rnd.uniform(-2, 9)) for _ in range(1500)], lambda x, y: 0, rnd, (.08, .26)); p = W(.13, .08, .045, .98)
    for i, (x, y) in enumerate(((1.7, 3.6), (2.5, 5.1), (1.1, 5.4))): o = gundukan(c, f"BekasGalian{i}", (x, y, .0), (.72, .42, .085), (.12, .075, .042), i); o["catatan"] = "tanah rata, tanpa isi"
    g = C.new_col("GRP_Garis"); [taruh(g, DA.p_garis_polisi, f"GARIS{i}_Root", (x, y, 0), z) for i, (x, y, z) in enumerate(((1.8, 2.5, 0),))]; tiang_listrik(c, "Tiang", -4.6, 4.6, 6, True, l, "malam"); anchor(c, "Warga", (-.8, 2.6, 0), 0); anchor(c, "Penggali", (1.0, 4.4, 0), -40); anchor(c, "Teras", (-1.0, 6.4, .3), 0)
    C.light("Bulan", "SUN", (-5, -4, 9), (0, 5, 0), 1.8, (.45, .58, 1), l, preset="malam"); C.light("Siang", "SUN", (-5, -5, 8), (0, 5, 0), 3, (1, .92, .78), l, preset="siang", on=False); C.light("TerasLampu", "POINT", (-1.0, 6.6, 2.3), (0, 0, 0), 60, (1, .70, .38), l, preset="malam"); C.light("Senter", "SPOT", (.2, .2, 1.6), (1.8, 4.3, 0), 1100, (1, .93, .78), l, spot=34, preset="malam")
    K.cam("1_malam", (.3, -3.6, 1.7), (.4, 6.5, 1.25), 26, "malam"); K.cam("2_siang", (.6, -1.6, 2.6), (1.5, 4.8, .2), 26, "siang", (.45, .56, .72)); simpan("rumah_cianjur")


# ============================================================ JUNG
def c_jung():
    q = "JUNG_MURIDPALSU"; c = polos(q, 0, ph(TERANG, (.74, .72, .68), (.055, .07, .13), (.02, .018, .02), (.03, .03, .035)), "neat", "skirt", ("-",)[:0], scale=.96); panjang(q, c, -.06); jas(q, c, C.make_clay_mat("KG_BlazerSeragam", (.055, .07, .13), .85, 0), -.02, .07); dasi(q, c, (.42, .06, .07)); pasang_tangan(q, c)
    for g in (-1, 1): tg(C.capsule(f"{q}_TaliTas{g}", (g * .115, -.13, .25), (R(-8), 0, R(3 * g)), .016, .22, W(.10, .10, .11), O(q, "Spine"), c), q, "tas")
    tg(C.rbox(f"{q}_Tas", (0, .22, .20), (.30, .15, .36), W(.10, .10, .11), c, O(q, "Spine"), .05), q, "tas")
    q = "JUNG_GURULES"; c = tokoh(q, 1, ph(KUNING, (.66, .52, .40), (.22, .24, .32), (.05, .03, .025), (.62, .58, .52)), "neat", "collar", scale=.98); panjang(q, c, -.02); pasang_tangan(q, c)
    q = "JUNG_SOPIR"; c = tokoh(q, 2, ph(KUNING, (.28, .38, .52), (.10, .10, .12), (.36, .35, .34), (.05, .05, .05)), "neat", "collar", belly=1.15); topi(q, c, W(.08, .10, .16, .8)); dasi(q, c, (.10, .12, .20))
@arah(.25, -1, .15)
def p_hp_les(c, r): "Aplikasi cari guru les (tanpa merek). Node HPLes."; hp(c, r, "hp_les", "HPLes", (.75, .75, .77))


@arah(.6, -1, .4)
def p_koper_troli(c, r):
    """Koper selalu tertutup. Miring untuk ditarik: Koper_Pivot rotasi X; gagang: Koper_Gagang_Pivot geser Z; roda *_Pivot."""
    p = C.empty("Koper_Pivot", (0, .08, .045), r, c, .1); m = W(.035, .037, .045, .38); C.rbox("Koper_Badan", (0, -.08, .33), (.42, .24, .58), m, c, p, .05); C.box("Koper_Belah", (0, -.08, .33), (.424, .010, .584), hitam(), c, p, .002); [C.rbox(f"Koper_Alur{i}", (-.14 + i * .07, -.203, .33), (.018, .010, .48), W(.055, .058, .07, .4), c, p, .004) for i in range(5)]
    C.rbox("Koper_PeganganSamping", (.222, -.08, .36), (.02, .035, .16), hitam(), c, p, .008); C.rbox("Koper_Kunci", (.214, -.125, .36), (.012, .03, .06), logam(), c, p, .003); g = C.empty("Koper_Gagang_Pivot", (0, .015, .62), p, c, .05)
    for s in (-1, 1): batang(f"Koper_Batang{s}", (s * .10, 0, -.18), (s * .10, 0, .36), .009, logam(), c, g)
    C.rbox("Koper_Gagang", (0, 0, .37), (.25, .032, .034), hitam(), c, g, .014)
    for x in (-.17, .17):
        for y in (-.16, .0): C.rbox(f"Koper_Dudukan{x}{y}", (x, y, .030), (.04, .045, .03), hitam(), c, p, .008); w = C.empty(f"Koper_Roda{x}{y}_Pivot", (x, y, -.012), p, c, .02); C.cylinder(f"Koper_Roda{x}{y}", (0, 0, 0), (0, R(90), 0), .032, .026, W(.05, .05, .055), w, c, .006)


@arah(.3, -1, .1)
def p_seragam(c, r):
    """Seragam digantung (penyamaran). Seragam_Pivot untuk ayunan."""
    p = C.empty("Seragam_Pivot", (0, 0, 1.18), r, c, .05); [batang(f"Seragam_Gantungan{i}", a, b, .007, logam(), c, p) for i, (a, b) in enumerate((((0, 0, 0), (0, 0, -.07)), ((0, 0, -.07), (-.19, 0, -.16)), ((0, 0, -.07), (.19, 0, -.16)), ((-.19, 0, -.16), (.19, 0, -.16))))]; C.torus("Seragam_Kait", (0, 0, .02), V, .022, .005, logam(), p, c, 24, 6)
    nv, pt = kain(.055, .07, .13), kain(.70, .68, .64); dl = lambda x, y, z: (x * 1.05, y, z)
    C.lathe("Seragam_Kemeja", [(.055, -.085), (.10, -.10), (.185, -.15), (.180, -.30), (.170, -.52), (.176, -.60)], pt, p, c, 40, .36, .006, 1, dl); C.lathe("Seragam_Jas", [(.115, -.115), (.205, -.155), (.200, -.30), (.192, -.52), (.205, -.62)], nv, p, c, 40, .42, .010, 1, dl)
    C.mesh("Seragam_KemejaDepan", [(-.05, -.096, -.13), (.05, -.096, -.13), (0, -.100, -.40)], [(0, 2, 1)], pt, c, p); C.mesh("Seragam_Dasi", [(-.014, -.103, -.14), (.014, -.103, -.14), (.024, -.106, -.33), (0, -.106, -.37), (-.024, -.106, -.33)], [(0, 1, 2, 3, 4)], W(.42, .06, .07), c, p)
    for s in (-1, 1): batang(f"Seragam_Lengan{s}", (s * .195, 0, -.19), (s * .27, -.01, -.58), .052, nv, c, p); C.sphere(f"Seragam_Bahu{s}", (s * .185, 0, -.185), (.062, .058, .055), nv, p, c)
    [C.sphere(f"Seragam_Kancing{i}", (.022, -.092, -.44 - i * .07), (.009, .005, .009), kuningan(), p, c, 1) for i in range(2)]; n = 30; vs = [(((.15 + .06 * j) * math.cos(a) * (1 + .05 * (i % 2))), (.15 + .06 * j) * .42 * math.sin(a) * (1 + .05 * (i % 2)), -.62 - .42 * j) for j in (0, 1) for i in range(n) for a in (math.tau * i / n,)]; C.mesh("Seragam_Rok", vs, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], kain(.09, .11, .19), c, p).modifiers.new("S", "SOLIDIFY").thickness = .006


@arah(.3, -1, .1)
def p_interkom(c, r):
    """Panel bel pintu; layar menampilkan siluet (node Interkom)."""
    C.rbox("Interkom_Badan", (0, 0, .13), (.17, .035, .26), putih(), c, r, .014); layar(c, r, "Interkom_Layar", .13, .101, "cctv_lift", (0, -.019, .185)); [C.box(f"Interkom_Kisi{i}", (0, -.0185, .105 - i * .010), (.07, .003, .004), hitam(), c, r, 0) for i in range(4)]; C.cylinder("Interkom_Tombol", (0, -.021, .040), V, .018, .010, W(.18, .42, .66, .4), r, c)
@arah(.2, -.9, .9)
def p_buku_les(c, r): "Buku soal + pensil."; buku_terbuka(c, r, "buku_les", "BukuLes"); TP.pena(c, r, "BukuLes", (.10, -.05, .024), W(.86, .60, .12), (78, 0, 30))
def p_monitor_lift(c, r): "Rekaman kamera lift: siluet + koper."; P.monitor(c, r, "cctv_lift", "MonitorLift", False, True)


def s_koridor_apartemen():
    c, l = mulai("KoridorApartemen", (.012, .016, .024)); w, t = SF("DindingApt", (.46, .45, .42), "plaster", .9), W(.20, .22, .25); a, b, k = K.ruang(c, 2.2, 7.0, 2.6, w, t, SF("LantaiApt", (.34, .33, .32), "tile", .35, color2=(.16, .16, .16)), belakang=[(.45, 1.75, 0, 2.2)], kiri=[(1.6, 2.55, 0, 2.1), (4.3, 5.25, 0, 2.1)], kanan=[(1.6, 2.55, 0, 2.1), (4.3, 5.25, 0, 2.1)])
    bj = W(.22, .30, .36, .4); [K.pintu(c, q, f"Pintu{n}{i}", (x, x + .95, 0, 2.1), (.22, .30, .36), 0, False, bj) for n, q in (("Kiri", a and b), ("Kanan", k)) for i, x in enumerate((1.6, 4.3))]
    [C.text_obj(f"Nomor{i}", s, (x + .48, -.035, 1.62), V, .10, kuningan(), c, b, .003) for i, (s, x) in enumerate((("701", 1.6), ("702", 4.3)))]; taruh(c, p_interkom, "INTERKOM_Root", (-1.08, 2.85, 1.22), 90)
    for s in (-1, 1): p = C.empty(f"Lift_Pintu{s}_Pivot", (1.10 + s * .325, .06, 0), a, c, .05); C.box(f"Lift_Daun{s}", (0, 0, 1.08), (.64, .03, 2.16), M("BajaLift", (.44, .45, .47), .28), c, p, .003); p["geser_x"] = s * .6
    [C.box(f"Lift_Kusen{s}", (1.10 + s * .69, -.01, 1.12), (.08, .14, 2.26), t, c, a) for s in (-1, 1)]; C.box("Lift_KusenAtas", (1.10, -.01, 2.26), (1.46, .14, .10), t, c, a); C.box("Lift_Angka", (1.10, -.02, 2.42), (.26, .04, .12), hitam(), c, a); C.text_obj("Lift_Tulisan", "7", (1.10, -.045, 2.42), V, .10, E("AngkaLift", (1, .22, .10), 3), c, a, .001); C.rbox("Lift_Tombol", (1.95, -.02, 1.15), (.09, .03, .18), logam(), c, a, .006); B("LiftDalam", (0, 7.9, 1.1), (1.5, 1.5, 2.3), W(.30, .30, .31), c, 0)
    [neon(c, l, f"Neon{i}", (0, 1.4 + i * 2.7, 2.52), 0, e=22, w=.9) for i in range(2)]; C.rbox("Keset", (-.72, 2.08, .01), (.42, .66, .02), kain(.18, .14, .12), c, None, .006); anchor(c, "Murid", (-.35, 2.08, 0), 90); anchor(c, "Koper", (.25, 2.4, 0)); anchor(c, "KameraLift", (.8, 6.7, 2.45)); K.cam("1_koridor", (.55, -1.2, 1.45), (-.25, 5.2, 1.15), 24); K.cam("2_pintu", (.85, .75, 1.45), (-1.0, 2.2, 1.2), 24); simpan("koridor_apartemen")


def s_kamar_les():
    c, l = mulai("KamarLes", (.02, .02, .028)); a, b, k = K.ruang(c, 3.2, 3.4, 2.6, SF("DindingLes", (.50, .46, .38), "plaster", .92), putih(), SF("LantaiLes", (.36, .23, .13), "wood", .45), belakang=[(1.0, 2.3, .95, 2.15)]); K.jendela(c, a, "Jendela", (1.0, 2.3, .95, 2.15), warna=(.95, .55, .32), tirai=kain(.62, .56, .46), e=1.2)
    r = K.meja(c, "MejaLes", (.05, 2.35, 0), 1.35, .65, m=SF("KayuTerang", (.55, .38, .22), "wood", .5)); K.kursi(c, "KursiGuru", (-.32, 1.70, 0), 180, SF("KayuTerang", (.55, .38, .22), "wood", .5), kain(.24, .34, .40)); K.kursi(c, "KursiMurid", (.42, 1.70, 0), 180, SF("KayuTerang", (.55, .38, .22), "wood", .5), kain(.24, .34, .40)); taruh(c, p_buku_les, "BUKU_Root", (.05, 2.28, .75)); taruh(c, P.p_lampu, "LAMPU_Root", (.56, 2.48, .75), 30)
    rak(c, "Rak", (-1.38, 2.0, 0), 1.1, .28, 1.9, 5, 90, isi=[(.42, .16, .12), (.14, .26, .38), (.62, .52, .32), (.20, .34, .26), (.60, .58, .54)]); K.kasur(c, "Kasur", (1.10, .95, 0), 180, kain(.46, .30, .30), .85, .16, .36); B("Karpet", (0, 1.35, .008), (1.5, 1.3, .014), kain(.50, .42, .34), c, .004); taruh(c, p_hp_les, "HPLES_Root", (-.42, 2.22, .76)).rotation_euler.x = R(-88)
    anchor(c, "Guru", (-.32, 1.70, 0), 180); anchor(c, "Murid", (.42, 1.70, 0), 180); anchor(c, "Pintu", (0, -.2, 0), 180); C.light("Jendela_Senja", "AREA", (.05, 3.2, 1.7), (0, 1.2, .5), 45, (1, .60, .36), l, 1.1); C.light("Plafon_Cahaya", "AREA", (0, 1.4, 2.5), (0, 1.8, 0), 32, (1, .86, .68), l, 1); K.cam("1_kamar", (-.35, -1.5, 1.55), (.0, 2.4, .95), 24); K.cam("2_meja", (.2, .75, 1.75), (.05, 2.4, .8), 28); simpan("kamar_les")


def air(n, x0, x1, y0, y1, z, c, warna=(.02, .035, .05)):
    m = G(f"Air{n}", warna, .08); return grid(n, x0, x1, y0, y1, .3, lambda x, y: z + .018 * math.sin(x * 2.1 + y * .7) + .012 * math.sin(y * 3.3 - x), m, c)
def s_tepi_sungai():
    """Tepi sungai menjelang subuh, ilalang tinggi, jembatan jauh. Taksi di ANCHOR_Taksi."""
    c, l = mulai("TepiSungai", (.075, .105, .175)); h = lambda x, y: -.9 * max(0, min(1, (y - 6.2) / 2.6)) + .04 * math.sin(x * 1.7) * math.cos(y); tanah(c, "Tepi", (.17, .13, .09), 40, 16, 1, h, .4, (1.5, 2.6), (.07, .09, .04)); air("Sungai", -30, 30, 7.4, 44, -.55, c); rnd = random.Random(5)
    DS.rumput("Ilalang", c, [(x, y) for x, y in ((rnd.uniform(-9, 9), rnd.uniform(1.5, 8.2)) for _ in range(5200)) if abs(x) > 1.15 + .4 * math.sin(y)], h, rnd, (.55, 1.5)); bpy.data.objects["Ilalang"].data.materials[0] = W(.20, .16, .08, .9)
    B("Jembatan_Dek", (0, 34, 3.2), (70, 2.2, .5), beton(), c, .05); [B(f"Jembatan_Tiang{i}", (-28 + i * 8, 34, 1.2), (.9, 1.6, 4), beton(), c, .05) for i in range(8)]; [C.sphere(f"Jembatan_Lampu{i}", (-26 + i * 4, 32.8, 4.4), (.13,) * 3, E("LampuJembatan", (1, .70, .36), 12), None, c, 0) for i in range(14)]; [gedung(c, f"Gedung{i}", -26 + i * 7.5, 46, 5, 4, 9 + (i * 5) % 9, (.10, .12, .16), i + 1, .22) for i in range(8)]
    B("Jalan", (0, -3.6, .015), (40, 3.4, .05), aspal(), c, 0); anchor(c, "Taksi", (.2, -3.4, .04), 90); anchor(c, "Koper", (.35, 4.6, 0), 180); anchor(c, "Murid", (-.15, 4.4, 0), 180); anchor(c, "Sopir", (-1.4, -1.6, 0), 180)
    C.light("Fajar", "SUN", (6, 20, 3), (0, 0, 0), 1.2, (1, .56, .40), l); C.light("LangitBiru", "AREA", (-3, -4, 7), (0, 5, 0), 1500, (.45, .60, 1), l, 8); C.light("LampuTaksi", "SPOT", (1.2, -2.6, .9), (0, 5.5, .3), 2600, (1, .86, .62), l, spot=48, preset="taksi"); K.cam("1_tepi", (.5, -1.4, 1.55), (-.1, 9, 1.35), 24, "taksi"); K.cam("2_tinggi", (2.0, -4.2, 3.6), (-.3, 6, .4), 24); simpan("tepi_sungai")


def v_taksi(c, r): "Taksi polos."; sedan(c, r, "Taksi", (.78, .77, .74), (.72, .34, .08), "TAKSI")
v_taksi.arah = (.9, -1, .45)


# ============================================================ PATTERSON
def c_patterson():
    q = "PATTERSON_TUANRUMAH"; c = polos(q, 0, ph(TERANG, (.42, .16, .20), (.13, .14, .18), (.14, .085, .055), (.10, .09, .09)), "neat", "polos", belly=1.12); panjang(q, c, -.02); celemek(q, c, kain(.66, .62, .52)); pasang_tangan(q, c); pasang_tangan(q, c, "L")
    u = (.60, .59, .57); tokoh("PATTERSON_TAMU1", 1, ph(TERANG, (.24, .34, .46), (.20, .19, .20), u, (.14, .10, .08)), "neat", "collar", belly=1.1); kacamata("PATTERSON_TAMU1", bpy.data.collections["CHR_Patterson_Tamu1"]); tokoh("PATTERSON_TAMU2", 2, ph(TERANG, (.54, .34, .42), (.54, .34, .42), u, (.30, .22, .20)), "bun", "gamis", scale=.96); tokoh("PATTERSON_TAMU3", 3, ph(TERANG, (.36, .42, .28), (.15, .15, .17), (.44, .40, .36), (.12, .09, .07)), "quiff", "stripe"); tokoh("PATTERSON_TAMU4", 4, ph(TERANG, (.30, .44, .48), (.30, .44, .48), (.38, .27, .20), (.24, .18, .16)), "bun", "gamis", scale=.97)


def wellington(c, r, n, x=0, y=0, z=.016):
    m = W(.62, .36, .14, .5); C.rbox(f"{n}_Kulit", (x, y, z + .030), (.115, .078, .060), m, c, r, .026); [C.capsule(f"{n}_Anyam{i}", (x - .036 + i * .024, y, z + .0615), (R(90), 0, R(28 if i % 2 else -28)), .0045, .072, W(.72, .46, .20, .5), r, c, 1, 8) for i in range(4)]
@arah(.3, -1, .75)
def p_lima_piring(c, r):
    """Petunjuk kunci: empat piring abu-abu, satu jingga. Tiap Piring{i}_Pivot bisa dipindah."""
    for i in range(5):
        a = R(-90 + (i - 2) * 38) if i != 2 else R(-90); p = C.empty(f"Piring{i}_Pivot", (.42 * (i - 2) * .82, .16 * abs(i - 2) - (.06 if i == 2 else 0), 0), r, c, .05); beda = i == 2; p["beda"] = beda; piring(c, p, f"Piring{i}", (.68, .33, .10) if beda else (.27, .28, .30)); wellington(c, p, f"Hidangan{i}", -.025, .01); [C.sphere(f"Hidangan{i}_Buncis{k}", (.062 + .010 * (k % 3), -.045 + k * .016, .024), (.005, .030, .005), W(.16, .30, .08, .5), p, c, 0, (0, 0, .5 + k * .1), 8, 6) for k in range(5)]; C.sphere(f"Hidangan{i}_Kentang", (-.02, -.070, .026), (.038, .024, .018), W(.76, .64, .36, .7), p, c)
@arah(.4, -1, .5)
def p_wellington(c, r):
    """Satu hidangan terbelah: kulit pastri, lapisan jamur cincang, daging. Belahan: Belah_Pivot."""
    piring(c, r, "PiringSaji", (.27, .28, .30), .17); ps, jm, dg = W(.62, .36, .14, .5), W(.13, .085, .055, .95), W(.36, .10, .085, .6)
    sup = lambda w, h: [(w / 2 * math.copysign(abs(math.cos(t)) ** .55, math.cos(t)), .042 + h / 2 * math.copysign(abs(math.sin(t)) ** .55, math.sin(t))) for t in (i / 28 * math.tau for i in range(28))]
    for s, n in ((-1, "Kiri"), (1, "Kanan")):
        p = C.empty("Belah_Pivot" if s > 0 else "Belah_Diam", (.045, .005, .016) if s > 0 else (-.012, 0, .016), r, c, .03); p.rotation_euler.z = R(62 if s > 0 else 0)
        for q, (w, h, m) in enumerate(((.094, .078, ps), (.082, .066, jm), (.066, .050, dg))): prisma(f"Wellington_{n}{q}", sup(w, h), .088 + q * .0016, m, c, p, .0008 if q else .003, 2, x=s * .044)
        [C.capsule(f"Wellington_{n}Anyam{i}", (s * (.018 + i * .022), 0, .082), (R(90), 0, R(25 if i % 2 else -25)), .004, .070, W(.72, .46, .20, .5), p, c, 1, 8) for i in range(3)]
@arah(.45, -1, .4)
def p_pengering_makanan(c, r):
    """Alat pengering makanan tanpa merek. Rak: Rak{i}_Pivot geser -Y; pintu: Pengering_Pintu_Pivot."""
    m = W(.055, .058, .065, .4); [C.rbox(f"Pengering_{n}", l, s, m, c, r, .012) for n, l, s in (("Dasar", (0, 0, .03), (.40, .42, .06)), ("Atas", (0, 0, .385), (.40, .42, .05)), ("Kiri", (-.19, 0, .21), (.022, .42, .34)), ("Kanan", (.19, 0, .21), (.022, .42, .34)), ("Belakang", (0, .20, .21), (.38, .022, .34)))]; rnd = random.Random(2)
    for i in range(5):
        p = C.empty(f"Rak{i}_Pivot", (0, -.14 if i == 2 else 0, .085 + i * .060), r, c, .04); [batang(f"Rak{i}_K{k}", (-.17 + k * .034, -.19, 0), (-.17 + k * .034, .18, 0), .0018, logam(), c, p, 6) for k in range(11)]; [batang(f"Rak{i}_L{k}", (-.175, -.19 + k * .123, 0), (.175, -.19 + k * .123, 0), .0028, logam(), c, p, 6) for k in range(4)]
        [C.sphere(f"Rak{i}_Irisan{k}", (rnd.uniform(-.14, .14), rnd.uniform(-.16, .15), .006), (rnd.uniform(.014, .022), rnd.uniform(.010, .016), .004), W(.46, .33, .20, .9), p, c, 0, (0, 0, k), 10, 6) for k in range(12)]
    d = C.empty("Pengering_Pintu_Pivot", (-.20, -.215, .21), r, c, .04); d.rotation_euler.z = R(-105); C.rbox("Pengering_Pintu", (.20, 0, 0), (.39, .014, .33), kaca(), c, d, .005); C.rbox("Pengering_PintuGagang", (.37, -.018, 0), (.016, .02, .14), logam(), c, d, .005); C.cylinder("Pengering_Kenop", (.12, -.212, .387), V, .017, .014, logam(), r, c)
@arah(.3, -1, .7)
def p_jamur(c, r):
    """Jamur generik di atas kain; bukan panduan jenis apa pun."""
    C.sheet("Jamur_Kain", .44, .34, kain(.56, .50, .40), c, r, (0, 0, .004), z=lambda u, v: .006 * math.sin(u * 9) * math.sin(v * 7)); rnd = random.Random(8); k1, k2 = W(.40, .25, .13, .6), W(.78, .74, .64, .7)
    for i in range(7):
        x, y, s = -.15 + (i % 4) * .10 + rnd.uniform(-.015, .015), -.06 + (i // 4) * .12, rnd.uniform(.75, 1.2); p = C.empty(f"Jamur{i}_Pivot", (x, y, .008), r, c, .02); p.rotation_euler = (R(rnd.uniform(-14, 14)), R(rnd.uniform(-14, 14)), 0) if i % 3 else (R(82), 0, R(rnd.choice((70, 110, -75)))); p.scale = (s,) * 3; p.location.z += 0 if i % 3 else .016; C.lathe(f"Jamur{i}_Batang", [(.013, 0), (.009, .015), (.008, .05), (.009, .062)], k2, p, c, 20, subsurf=1); C.lathe(f"Jamur{i}_Payung", [(.006, .058), (.032, .054), (.036, .058), (.031, .072), (.018, .084), (.001, .088)], k1, p, c, 32, subsurf=1)
@arah(.2, -.9, .9)
def p_buku_resep(c, r): "Buku resep terbuka."; buku_terbuka(c, r, "resep", "BukuResep", sampul=(.42, .14, .12))


def s_ruang_makan():
    """Meja lima orang; piring ke-3 berbeda warna. Kursi tamu ANCHOR_Tamu1-4, tuan rumah ANCHOR_TuanRumah."""
    c, l = mulai("RuangMakan", (.05, .05, .055)); a, b, k = K.ruang(c, 4.4, 4.8, 2.7, SF("DindingMakan", (.50, .50, .43), "plaster", .92), putih(), SF("LantaiMakan", (.34, .21, .12), "wood", .42), belakang=[(.7, 2.0, .95, 2.2), (2.7, 3.55, 0, 2.1)], kiri=[(1.9, 3.3, .95, 2.2)])
    K.jendela(c, a, "Jendela1", (.7, 2.0, .95, 2.2), warna=(.62, .74, .86), tirai=kain(.62, .50, .38), e=1.6); K.jendela(c, b, "Jendela2", (1.9, 3.3, .95, 2.2), warna=(.62, .74, .86), tirai=kain(.62, .50, .38), e=1.6); K.pintu(c, a, "PintuDapur", (2.7, 3.55, 0, 2.1), (.52, .48, .40)); K.meja(c, "MejaMakan", (0, 2.4, 0), 1.75, 1.0, taplak=kain(.60, .56, .47))
    sj = [(-.52, 1.78, 180), (.52, 1.78, 180), (-.52, 3.05, 0), (.52, 3.05, 0), (1.12, 2.4, -90)]; pj = [(-.50, 2.08), (.50, 2.08), (-.50, 2.72), (.50, 2.72), (.70, 2.4)]
    for i, (x, y, z) in enumerate(sj):
        K.kursi(c, f"Kursi{i}", (x, y, 0), z, bantal=kain(.40, .20, .17)); anchor(c, "TuanRumah" if i == 4 else f"Tamu{i + 1}", (x, y, 0), z); p = C.empty(f"Saji{i}_Pivot", (*pj[i], .757), None, c, .04); p.rotation_euler.z = R(z); piring(c, p, f"Saji{i}_Piring", (.68, .33, .10) if i == 4 else (.27, .28, .30)); wellington(c, p, f"Saji{i}_Hidangan")
        for s, n in ((-1, "Garpu"), (1, "Pisau")): C.rbox(f"Saji{i}_{n}", (s * .165, 0, .003), (.012, .17, .003), logam(), c, p, .001)
    for i, (x, y) in enumerate(((-.12, 2.12), (.16, 2.70), (-.14, 2.68))): g = C.empty(f"Gelas{i}_Root", (x, y, .757), None, c, .03); gelas(c, g, f"Gelas{i}", (.20, .26, .28), .032, .11)
    C.lathe("Vas", [(.03, 0), (.055, .03), (.05, .09), (.026, .14), (.034, .16)], W(.30, .42, .46, .3), None, c, 36, thickness=.005).location = (0, 2.42, .757); [batang(f"Vas_Tangkai{i}", (0, 2.42, .86), (.09 * math.cos(i * 1.26), 2.42 + .09 * math.sin(i * 1.26), 1.06), .004, W(.14, .26, .08), c, None, 6) for i in range(5)]; [C.sphere(f"Vas_Bunga{i}", (.09 * math.cos(i * 1.26), 2.42 + .09 * math.sin(i * 1.26), 1.07), (.030, .030, .022), W(.80, .72, .42), None, c, 1) for i in range(5)]
    K.lemari(c, "Bufet", (1.55, 4.52, 0), 1.0, .42, .95, laci=1); taruh(c, p_pengering_makanan, "PENGERING_Root", (1.55, 4.50, .95), 0, .92); K.rak(c, "RakPiring", (-1.95, .75, 0), .9, .30, 1.9, 4, 90, isi=[(.60, .58, .52), (.30, .40, .42), (.52, .30, .20)]); lampu_gantung(c, l, "Gantung", (0, 2.4, 1.85), e=26)
    C.light("Siang", "AREA", (-2.0, 2.6, 1.7), (.3, 2.3, .8), 85, (.86, .93, 1), l, 1.4); C.light("Isi", "AREA", (.6, -.9, 2.4), (0, 2.4, .8), 40, (1, .90, .76), l, 1.8); K.cam("1_meja", (.0, -1.75, 1.95), (.05, 2.6, .80), 24); K.cam("2_atas", (-.05, 1.55, 2.62), (.10, 2.45, .75), 22); K.cam("3_piring_beda", (.05, 1.75, 1.35), (.72, 2.45, .78), 32); simpan("ruang_makan")


def s_tempat_buang():
    """Tempat pembuangan sampah dengan CCTV; tempat alat pengering dibuang."""
    c, l = mulai("TempatBuang", (.40, .47, .54)); B("Aspal", (0, 6, -.05), (26, 26, .1), aspal(), c, 0); m = W(.12, .28, .30, .5)
    for i, x in enumerate((-2.7, .2, 3.1)):
        r = C.empty(f"Kontainer{i}_Root", (x, 6.5, 0), None, c, .1); [C.box(f"Kontainer{i}_{n}", p, s, m, c, r, .01) for n, p, s in (("Depan", (0, -.9, .75), (2.5, .06, 1.3)), ("Belakang", (0, .9, .85), (2.5, .06, 1.5)), ("Kiri", (-1.22, 0, .8), (.06, 1.8, 1.4)), ("Kanan", (1.22, 0, .8), (.06, 1.8, 1.4)), ("Dasar", (0, 0, .12), (2.5, 1.8, .06)))]; [C.box(f"Kontainer{i}_Rusuk{k}", (-1 + k * .5, -.95, .75), (.07, .06, 1.24), W(.09, .22, .24, .5), c, r, .006) for k in range(5)]; rnd = random.Random(i)
        for k in range(26): q = rnd.uniform(.12, .24); C.rbox(f"Kontainer{i}_Barang{k}", (rnd.uniform(-1, 1), rnd.uniform(-.65, .65), rnd.uniform(.95, 1.35)), (q * 1.5, q, q), W(*rnd.choice(((.46, .32, .18), (.56, .54, .50), (.20, .22, .26), (.40, .16, .12)))), c, r, .02, (rnd.random(), rnd.random(), rnd.random()), 2)
    B("Dinding", (0, 9.2, 1.8), (13, .2, 3.6), SF("SengDinding", (.38, .40, .41), "fabric", .6, scale=.10), c, 0); B("Atap", (0, 6.9, 3.7), (13, 5.2, .10), W(.30, .32, .33), c, .02); [B(f"Tiang{x}", (x, 4.5, 1.85), (.14, .14, 3.7), logam(), c) for x in (-5.4, -1.25, 1.65, 5.4)]
    k = C.empty("CCTV_Pivot", (1.65, 4.38, 3.15), None, c, .08); k.rotation_euler = (R(-24), 0, R(22)); C.rbox("CCTV_Badan", (0, -.16, 0), (.10, .30, .10), putih(), c, k, .02); C.cylinder("CCTV_Lensa", (0, -.315, 0), V, .036, .02, G("LensaCCTV", (.01, .012, .02), .05), k, c); C.sphere("CCTV_Lampu", (.034, -.312, .034), (.007,) * 3, E("LampuMerah", (1, .05, .03), 12), k, c, 0); C.empty("ANCHOR_CCTV", (0, -.33, 0), k, c, .05)
    taruh(c, p_pengering_makanan, "PENGERING_Root", (.35, 4.7, 0), -16, 1.1); anchor(c, "Pelaku", (.2, 4.0, 0), 180); anchor(c, "Mobil", (-2.6, .6, 0), 90); [B(f"Garis{i}", (-4.5 + i * 3, 2.2, .003), (.10, 4, .006), M("Marka", (.58, .57, .50), .8), c, 0) for i in range(4)]
    C.light("Matahari", "SUN", (-5, -7, 9), (0, 6, 0), 2.8, (1, .94, .84), l); C.light("BawahAtap", "AREA", (0, 5.2, 3.5), (0, 6.5, .8), 120, (.85, .92, 1), l, 4); K.cam("1_kontainer", (-.6, -.9, 1.6), (.5, 6.4, 1.35), 24); K.cam("2_cctv", (2.0, 1.6, 3.3), (.25, 4.7, .5), 24); simpan("tempat_buang")


# ============================================================ LEE
def c_lee():
    siluet("LEE_BAYANGAN", 0, "neat", scale=1.02); q = "LEE_YOON"; c = tokoh(q, 1, ph(KUNING, (.44, .46, .44), (.24, .26, .28), (.03, .028, .03), (.16, .12, .10)), "neat", "polos", scale=.96); tg(C.rbox(f"{q}_NomorTahanan", (.075, -.142, .22), (.075, .010, .032), putih(), c, O(q, "Spine"), .003), q, "tahanan")
    q = "LEE_YOONTUA"; tokoh(q, 2, ph(KUNING, (.15, .17, .22), (.10, .10, .12), (.46, .45, .44), (.06, .05, .05)), "neat", "collar", belly=1.1, scale=.96); q = "LEE_DETEKTIF"; c = tokoh(q, 3, ph(KUNING, (.70, .68, .62), (.15, .14, .14), (.03, .028, .03), (.08, .06, .05)), "neat", "collar", belly=1.05); jas(q, c, C.make_clay_mat("KG_MantelDetektif", (.34, .26, .17), .85, 0), -.40); dasi(q, c, (.20, .10, .09)); pasang_tangan(q, c)
@arah(.15, -1, .1)
def p_kalender_7326(c, r):
    """7.326 hari dipenjara. Lembar: Kal7326_Lembar_Pivot."""
    C.box("Kal7326_Papan", (0, .006, .20), (.33, .010, .43), kayu(), c, r, .003); p = C.empty("Kal7326_Lembar_Pivot", (0, -.004, .385), r, c, .03); lembar(c, p, "Kal7326_Lembar", .30, .375, "kalender_7326", (0, 0, -.188), V, 0); C.box("Kal7326_Jepit", (0, -.009, .392), (.31, .018, .024), logam(), c, r, .004)
@arah(.3, -1, .35)
def p_sampel_dna(c, r):
    """Tabung sampel tertutup + kantong bukti berlabel."""
    C.rbox("Sampel_Rak", (0, 0, .025), (.24, .08, .05), W(.24, .34, .42, .4), c, r, .010); [(C.cylinder(f"Sampel_Tabung{i}", (-.085 + i * .057, 0, .085), (0, 0, 0), .012, .10, kaca(), r, c, .003), C.cylinder(f"Sampel_Isi{i}", (-.085 + i * .057, 0, .070), (0, 0, 0), .0095, .05, G("CairanSampel", (.52, .60, .62), .1), r, c, .002), C.cylinder(f"Sampel_Tutup{i}", (-.085 + i * .057, 0, .142), (0, 0, 0), .0135, .020, W(*((.52, .08, .06), (.10, .24, .46), (.16, .36, .20), (.62, .46, .10))[i], .4), r, c, .003)) for i in range(4)]
    k = C.empty("Kantong_Pivot", (0, -.13, 0), r, c, .03); C.rbox("Kantong_Badan", (0, 0, .012), (.20, .14, .020), W(.52, .40, .24, .9), c, k, .009); lembar(c, k, "Kantong_Label", .15, .065, "label_sampel", (0, -.01, .0235), lengkung=0); C.box("Kantong_Segel", (0, .058, .0225), (.20, .018, .002), W(.55, .04, .03), c, k, 0)
@arah(.12, -1, .1)
def p_sketsa(c, r): "Sketsa tanpa wajah di papan jepit."; C.box("Sketsa_Papan", (0, .006, .20), (.30, .008, .40), SF("PapanJepit", (.26, .14, .07), "wood", .6), c, r, .004); lembar(c, r, "Sketsa_Lembar", .27, .345, "sketsa", (0, -.001, .185), V, 0); C.rbox("Sketsa_Jepit", (0, -.008, .385), (.10, .02, .03), logam(), c, r, .006)
@arah(.3, -1, .35)
def p_radio(c, r):
    """Radio/TV era 80-an untuk berita."""
    C.rbox("Radio_Badan", (0, 0, .11), (.38, .11, .20), W(.26, .12, .08, .5), c, r, .02); C.rbox("Radio_Muka", (0, -.054, .11), (.35, .012, .17), W(.60, .55, .42), c, r, .006); [C.cylinder(f"Radio_Speaker{i}", (-.085, -.062, .11), V, .066 - i * .012, .004 + i * .001, hitam() if i % 2 == 0 else logam(), r, c, 0) for i in range(5)]; C.box("Radio_Skala", (.085, -.062, .145), (.14, .004, .034), E("SkalaRadio", (1, .70, .32), 1.2), c, r, 0); j = C.empty("Radio_Jarum_Pivot", (.06, -.065, .145), r, c, .02); C.box("Radio_Jarum", (0, 0, 0), (.003, .003, .034), W(.60, .04, .03), c, j, 0); [C.cylinder(f"Radio_Kenop{i}", (.045 + i * .08, -.066, .070), V, .022, .020, hitam(), r, c, .004) for i in range(2)]; batang("Radio_Antena", (.16, .03, .20), (.28, .03, .52), .003, logam(), c, r)


def s_jalan_sawah():
    """Jalan kecil di antara sawah, malam berkabut. GRP tidak ada korban; sosok hanya di ANCHOR_Bayangan."""
    c, l = mulai("JalanSawah", (.012, .017, .030)); h = lambda x, y: -.30 * max(0, min(1, (abs(x) - 1.35) / .5)) + .02 * math.sin(x * 3 + y); tanah(c, "Sawah", (.17, .13, .085), 26, 40, 14, h, .4, (1.3, 2.0), (.06, .075, .035)); rnd = random.Random(3); air("AirKiri", -13, -2.0, -5, 33, -.27, c, (.03, .04, .05)); air("AirKanan", 2.0, 13, -5, 33, -.27, c, (.03, .04, .05))
    DS.rumput("Padi", c, [(s * (2.15 + i * .34) + rnd.uniform(-.10, .10), -2 + j * .24 + rnd.uniform(-.09, .09)) for s in (-1, 1) for i in range(22) for j in range(100)], lambda x, y: -.28, rnd, (.38, .72)); bpy.data.objects["Padi"].data.materials[0] = W(.13, .20, .06, .85); DS.rumput("RumputTepi", c, [(rnd.choice((-1, 1)) * rnd.uniform(1.0, 1.7), rnd.uniform(-3, 26)) for _ in range(1600)], h, rnd, (.08, .28))
    for i, y in enumerate((3, 12, 21)): tiang_listrik(c, f"Tiang{i}", -1.85, y, 6, i == 0, l)
    [kabel(c, f"Kabel{i}{s}", (-1.85 + s * .5, 3 + i * 9, 5.75), (-1.85 + s * .5, 12 + i * 9, 5.75)) for i in range(2) for s in (-1, 1)]; [C.sphere(f"Bukit{i}", (-16 + i * 8, 44, -1), (9, 5, 5 + (i * 3) % 4), W(.022, .030, .045, 1), None, c, 1) for i in range(5)]; B("Gubuk", (4.6, 17, .9), (2.4, 2, 2), W(.12, .10, .09, .9), c, .02); B("Gubuk_Atap", (4.6, 17, 2.0), (3.0, 2.6, .16), W(.08, .075, .08), c, .03); B("Gubuk_Jendela", (4.3, 15.98, 1.1), (.6, .03, .5), E("JendelaGubuk", (1, .62, .28), 2), c, 0)
    anchor(c, "Pejalan", (.3, 2.6, 0), 180); anchor(c, "Bayangan", (-.35, 11.5, 0), 0); C.light("Bulan", "SUN", (6, 14, 9), (0, 4, 0), .7, (.42, .56, 1), l); C.light("Kabut", "AREA", (0, 19, 3.2), (0, 6, .8), 520, (.46, .60, .92), l, 6); C.light("Isi", "AREA", (1.5, -4, 3), (0, 4, .5), 45, (.40, .52, .9), l, 3); K.cam("1_jalan", (.45, -2.8, 1.45), (-.25, 12, 1.55), 24); K.cam("2_tinggi", (2.8, -4.2, 5.2), (-.4, 9, .2), 26); simpan("jalan_sawah")


def coretan(c, par, n, x0, z0, nx, nz):
    m = W(.62, .60, .55, .9); return boks(n, [(x0 + i * .085 + k * .014, x0 + i * .085 + k * .014 + .0045, -.006, 0, z0 - j * .085, z0 - j * .085 + .055) for j in range(nz) for i in range(nx) for k in range(4)], m, c, par)
def s_sel():
    """Sel dengan dinding penuh goresan hari. Pintu geser: Pintu_Pivot."""
    c, l = mulai("Sel", (.010, .013, .020)); w = SF("DindingSel", (.27, .30, .29), "plaster", .95); a, b, k = K.ruang(c, 2.3, 3.0, 2.6, w, W(.18, .21, .21), SF("LantaiSel2", (.24, .235, .22), "plaster", .7), belakang=[(.80, 1.50, 1.65, 2.2)]); C.box("Jendela_Langit", (1.15, .16, 1.92), (.7, .01, .55), E("LangitSel", (.42, .58, .86), 1.3), c, a, 0); [batang(f"Jeruji{i}", (.86 + i * .145, .05, 1.65), (.86 + i * .145, .05, 2.2), .014, DA.karat(), c, a) for i in range(5)]
    coretan(c, b, "Goresan_Kiri", .55, 2.05, 17, 10); coretan(c, a, "Goresan_Belakang", .10, 1.50, 7, 5); K.kasur(c, "Tikar", (.55, 1.75, 0), 0, kain(.24, .27, .31), .80, .08); K.meja(c, "MejaKecil", (-.72, 2.55, 0), .55, .42, .36); taruh(c, p_kalender_7326, "KALENDER_Root", (.62, 2.97, 1.02)); g = C.empty("Gelas_Root", (-.72, 2.5, .36), None, c, .03); C.lathe("GelasSeng", [(.001, .002), (.034, .002), (.038, .075), (.035, .075), (.031, .006), (.001, .006)], logam(), g, c, 32, subsurf=0)
    p = C.empty("Pintu_Pivot", (0, .02, 0), None, C.new_col("GRP_Jeruji"), .1); g = bpy.data.collections["GRP_Jeruji"]; [batang(f"PintuJeruji{i}", (-1.05 + i * .15, 0, 0), (-1.05 + i * .15, 0, 2.5), .015, DA.karat(), g, p) for i in range(15)]; [batang(f"PintuPalang{z}", (-1.1, 0, z), (1.1, 0, z), .018, DA.karat(), g, p) for z in (.12, 1.1, 2.4)]
    anchor(c, "Yoon_Duduk", (-.15, 1.9, 0), 0); anchor(c, "Pengunjung", (0, -.7, 0), 180); C.light("Sorot", "SPOT", (.05, 3.0, 2.15), (-.35, 1.1, 0), 420, (.72, .84, 1), l, spot=44); C.light("Lorong", "AREA", (.6, -1.2, 2.3), (0, 1.8, .9), 26, (1, .80, .54), l, 1); C.light("Isi", "AREA", (0, .6, 2.5), (-.6, 2, .8), 16, (.60, .72, 1), l, 1); K.cam("1_jeruji", (.35, -1.7, 1.45), (-.1, 2.6, 1.10), 24); K.cam("2_goresan", (.75, .35, 1.5), (-1.1, 2.1, 1.35), 24); simpan("sel")


def s_ruang_periksa():
    c, l = mulai("RuangPeriksa", (.008, .009, .012)); a, b, k = K.ruang(c, 3.0, 3.6, 2.6, SF("DindingPeriksa", (.24, .27, .24), "plaster", .95), W(.14, .16, .15), SF("LantaiPeriksa", (.18, .17, .15), "tile", .7, color2=(.09, .085, .08)), belakang=[(.8, 2.2, 1.1, 1.9)], kanan=[(1.9, 2.75, 0, 2.05)])
    C.box("CerminSatuArah", (1.5, .04, 1.5), (1.4, .02, .8), G("CerminGelap", (.035, .045, .05), .06), c, a, 0); [C.box(f"Cermin_Bingkai{i}", p, s, logam(), c, a, .005) for i, (p, s) in enumerate((((1.5, -.01, 1.1), (1.5, .08, .06)), ((1.5, -.01, 1.9), (1.5, .08, .06)), ((.8, -.01, 1.5), (.06, .08, .86)), ((2.2, -.01, 1.5), (.06, .08, .86))))]; K.pintu(c, k, "Pintu", (1.9, 2.75, 0, 2.05), (.18, .22, .24), 0, False)
    K.meja(c, "Meja", (0, 1.9, 0), 1.3, .7, m=W(.20, .22, .22, .4)); K.kursi(c, "KursiSaksi", (0, 2.62, 0), 0, W(.16, .17, .18), plastik=True); K.kursi(c, "KursiPolisi", (.1, 1.12, 0), 180, W(.16, .17, .18), plastik=True); taruh(c, DA.p_mesin_tik, "MESINTIK_Root", (-.30, 1.75, .75), 180, .9); taruh(c, P.p_map, "MAP_Root", (.35, 1.80, .755), 12); taruh(c, p_sketsa, "SKETSA_Root", (-1.44, 2.3, 1.25), 90); anchor(c, "Saksi", (0, 2.62, 0)); anchor(c, "Polisi", (.1, 1.12, 0), 180)
    lampu_gantung(c, l, "Gantung", (0, 1.95, 1.75), e=42); C.light("Isi", "AREA", (-.8, -.8, 2.2), (0, 2, .9), 16, (.50, .62, .95), l, 1.4); K.cam("1_ruang", (.35, -1.6, 1.55), (-.05, 2.4, 1.05), 24); simpan("ruang_periksa")


KASUS = {
    "wowon-aki-banyu": dict(chr=c_wowon, prop=dict(hp_jadul=p_hp_jadul, amplop_uang=p_amplop_uang, sesajen=p_sesajen, wayang_golek=p_wayang_golek, kopi_tubruk=p_kopi_tubruk, tas_paspor=p_paspor_tiket, cangkul=DA.p_cangkul, sekop=DA.p_sekop, garis_polisi=DA.p_garis_polisi), set=dict(kontrakan=s_kontrakan, rumah_cianjur=s_rumah_cianjur)),
    "jung-yoo-jung": dict(chr=c_jung, prop=dict(hp_les=p_hp_les, koper_troli=p_koper_troli, seragam=p_seragam, interkom=p_interkom, buku_les=p_buku_les, monitor_lift=p_monitor_lift), veh=dict(taksi=v_taksi), set=dict(koridor_apartemen=s_koridor_apartemen, kamar_les=s_kamar_les, tepi_sungai=s_tepi_sungai)),
    "erin-patterson": dict(chr=c_patterson, prop=dict(lima_piring=p_lima_piring, wellington=p_wellington, pengering_makanan=p_pengering_makanan, jamur=p_jamur, buku_resep=p_buku_resep, palu_sidang=DA.p_palu_sidang), set=dict(ruang_makan=s_ruang_makan, tempat_buang=s_tempat_buang)),
    "lee-choon-jae": dict(chr=c_lee, prop=dict(kalender_7326=p_kalender_7326, sampel_dna=p_sampel_dna, sketsa=p_sketsa, radio=p_radio, dna=P.p_dna, borgol=DA.p_borgol, arsip=P.p_arsip), set=dict(jalan_sawah=s_jalan_sawah, sel=s_sel, ruang_periksa=s_ruang_periksa))}
