"""S32-S46: pemicu share, jawaban, bukti, penutup, loop ke S01."""
from shot_dasar import *  # noqa: F401,F403
from shots_a import CAM01, CAM06, SUDUT, adegan_bagasi, angkat_koper, ayun, genangan, sungai, tetes
from shots_b import CAM16, CAM21, IBU21, KEPALA16, duduk_periksa, hp_hitam, kamar, panggung, periksa


def S32():
    t0, t1 = mulai("S32", "ruang_makan"); preset("hangat"); sembunyi("KursiSamping"); ob("Kulkas_Pintu_Pivot").rotation_euler.z = 0; fx("mata", False); aset("CHR_Ibu", "PROP_hp_ibu"); letak("IBU", (-.15, 2.38, 0), 0, "sit"); muka("IBU", "neutral", t0); H = V3((-.02, 1.96, .82)); h = ob("PROP_hp_ibu"); h.location = H; h.rotation_euler = (R(-24), 0, R(180 - 6)); h.scale = (1.3,) * 3
    raih("IBU", "L", H + V3((.045, .03, .05)), t0); t, i = t0, 0
    while t < t1 - .1: d = (0, .012, -.010, .006)[i % 4]; raih("IBU", "R", H + V3((-.055 + d, .115, .125)), t); raih("IBU", "R", H + V3((-.045 + d, .085, .105)), t + .10); raih("IBU", "R", H + V3((-.055 + d, .115, .125)), t + .20); t += (.42, .30, .52)[i % 3]; i += 1
    for t, x, z in ((t0, 18, 4), (t0 + 1.3, 21, 6), (t0 + 2.1, 16, 2), (t1, 19, 4)): k("IBU_Head", t, rot=(x, 0, z))
    kedip("IBU", t0 + 1.0, t0 + 2.6); e = mata("IBU", t0); lampu("LGT_HP", "POINT", H + V3((0, .10, .12)), e, .35, (.75, .88, 1)); lampu("LGT_Muka", "AREA", (-.9, 1.3, 1.9), e, 7, HANGAT, .5); kamera((t0, (-1.00, .72, 1.34), e), (t1, (-.92, .86, 1.33), e), f=2.8)
def S33():
    t0, t1 = hp_hitam("S33", "profil_bunga"); tm = g(74.90); layar("HPLes_Layar", (t0, "profil_bunga"), (tm, "profil_kosong")); o = ob("PROP_hp_les"); o.rotation_euler = (R(-90), 0, 0); lampu("LGT_Tepi", "AREA", (-.4, .45, .20), (0, .08, 0), 1.2, MALAM, .15); m = (0, .092, .005); kamera((t0, (0, .06, .66), m), (tm, (0, .068, .50), m), (t1, (0, .072, .45), m), f=8, atas=(0, 1, 0))
def jatuh(p, t):
    for d, a in ((0, 0), (.10, -4), (.24, 4), (.62, 84), (.70, 78), (.79, 85)): k(p, t + d, rot=(a, 0, 0))
def S34():
    t0, t1 = panggung("S34"); jatuh("SiluetIbu_Pivot", g(76.08) - .12); kamera((t0, CAM21, IBU21), f=8)
def S35():
    t0, t1 = panggung("S35"); ob("SiluetIbu_Pivot").rotation_euler.x = R(85); jatuh("SiluetAnak_Pivot", g(77.74) - .10); m = (.128, -.10, .20); kamera((t0, (.12, -1.75, 1.05), m), f=8)
def S36():
    """Jawaban: satu orang, dua bayangan."""
    t0, t1 = mulai("S36", None, (.010, .012, .018)); c = kol(); B("Lantai", (0, 0, -.02), (8, 8, .04), W(.20, .18, .16), c); B("Dinding", (0, 1.6, 1.8), (8, .06, 4), SF("DindingLes", (.50, .46, .38), "plaster", .92), c); aset("CHR_Pelaku", "PROP_bayangan_dua"); letak("PELAKU", (-.42, .0, 0), 180)
    for o in D.collections["CHR_Pelaku"].objects: o.visible_shadow = False
    tm = t0 + .28; di("PROP_bayangan_dua", (.45, 1.562, 0)); ob("BayanganIbu_Pivot").location.x = -2.07; ob("BayanganAnak_Pivot").location.x = -.60
    for n, x in (("Ibu", 0), ("Anak", .12)): p = f"Bayangan{n}_Pivot"; [ada(o, t, y) for o in ob(p).children_recursive if o.type == "MESH" for t, y in ((t0, False), (tm, True))]; [k(p, t, sc=(1, 1, s)) for t, s in ((t0, .80), (tm + x, .80), (tm + x + .45, 1.06), (tm + x + .65, 1.0))]
    lampu("LGT_Sorot", "SPOT", (.3, -3.2, 1.5), (-.75, 1.6, 1.10), 0, (1, .80, .54), .12, 66); energi("LGT_Sorot", (t0, 6), (tm - .02, 6), (tm + .05, 620), (t1, 620)); lampu("LGT_TepiS", "SPOT", (-2.2, 1.2, 2.6), (-.42, 0, 1.1), 130, MALAM, .3, 40)
    k("PELAKU_Head", t0, rot=(6, 0, 0)); k("PELAKU_Head", tm + .5, rot=(6, 0, 0)); k("PELAKU_Head", t1, rot=(-2, 0, -10)); m = (-.42, 0, 1.36); kamera((t0, (.62, -3.10, 1.42), m), (t1, (.86, -3.75, 1.46), m), f=8)
def S37():
    t0, t1 = mulai("S37", None, (.02, .022, .028)); aset("PROP_seragam"); c = kol(); B("Dinding", (0, .30, 1), (5, .06, 4), SF("DindingLemari", (.40, .37, .33), "plaster", .92), c); B("Lis", (0, .25, .42), (5, .03, .06), W(.28, .20, .13), c); C.cylinder("Batang", (0, 0, 1.262), (0, R(90), 0), .012, 3, logam(), None, c)
    tm = g(83.16); ayun("Seragam_Pivot", t0, t1, 2.0, .3, 1); ayun("Seragam_Gantungan_Pivot", t0, t1, 14, .35); t, i = t0, 0
    while t < t1 + .1: w = 16 * math.exp(-abs(t - tm) * 1.1); k("Label_Pivot", t, rot=(0, w * math.sin(i * 1.57), 7 * math.sin(i * 1.57 + .7) * w / 16)); t += .18; i += 1
    lampu("LGT_Kunci", "AREA", (-1.0, -1.3, 1.7), (0, -.05, .85), 26, HANGAT, .5); lampu("LGT_Isi", "AREA", (1.2, -1.0, 1.0), (0, 0, .85), 8, MALAM, .7); l = V3((-.085, -.106, .82)); kamera((t0, (.62, -1.10, 1.20), l + V3((.05, .02, .20))), (tm, (.60, -1.08, .93), l), (t1, (.60, -1.08, .92), l), f=5.6)
def S38():
    """Bukti: komposisi S06 (koper sudah terangkat), lalu kamera turun ke gantungan pink."""
    t0, t1 = sungai("S38"); angkat_koper(t0); fx("tetes", False); p = "PROP_koper"; di(p, (-2.36, -3.4, .59), 90); k("SOPIR_Spine", t0, rot=(5, 0, 0)); k("SOPIR_Head", t0, rot=(14, 0, 0)); k("SOPIR_Head", t0 + 1.0, rot=(14, 0, 0)); k("SOPIR_Head", t1, rot=(24, 0, 0)); [raih("SOPIR", s, (-2.36, -3.4 + y, .99), t0) for s, y in (("L", .235), ("R", -.235))]
    tm = g(85.26); ayun("Koper_Gantungan_Pivot", t0, t1, 12, .15); q = pos("KoperGantungan_Badan_Pivot") + V3((0, 0, -.12)); lampu("LGT_Pink", "SPOT", q + V3((.7, -1.5, .6)), q, 0, (1, .95, .9), .15, 14); energi("LGT_Pink", (t0, 0), (tm - .3, 0), (t1, 34)); kamera((t0, CAM06, mata("SOPIR", t0), .36, .68), (t0 + .75, CAM06, mata("SOPIR", t0), .36, .68), (t1 - .25, tuple(q + V3((.42, -.92, .05))), q), (t1, tuple(q + V3((.41, -.90, .05))), q), f=4)
def S39():
    t0, t1 = mulai("S39", None, (.02, .022, .028)); aset("PROP_map"); c = kol(); B("Meja", (0, 0, -.03), (3, 3, .06), SF("KayuPeriksa", (.20, .12, .07), "wood", .6), c); di("PROP_map", (0, 0, 0), 3); bpy.context.view_layer.update(); m = pos("Map_Label"); lampu("LGT_Kiri", "SPOT", (-1.0, .35, .9), m, 26, HANGAT, .08, 34); lampu("LGT_Isi", "AREA", (.7, -.5, 1.2), m, 2.5, MALAM, .5); s = tuple(m + V3((.06, -.05, 1.12)))
    for t, x in ((t0, .012), (t0 + .22, 0), (t1, 0)): k("PROP_map", t, loc=(x, -x * .6, 0), rot=(0, 0, 3 - x * 60))
    kamera((t0, s, m), f=8, atas=(0, 1, 0))
def S40():
    t0, t1 = kamar("S40", "malam"); tm = g(90.80); ob("LAMPU_Root").location = (-.20, 2.46, .75); [ob(n).__setattr__("location", V3(l)) for n, l in (("KursiGuru", (-.44, 1.45, 0)), ("KursiMurid", (.44, 1.45, 0)))]; ob("KursiGuru").rotation_euler.z = R(90); ob("KursiMurid").rotation_euler.z = R(-90); sembunyi("Kasur"); ob("Lampu_Cahaya").location = ob("Lampu_Cahaya").location if ob("Lampu_Cahaya").parent else V3((-.17, 2.40, 1.13)); ob("Malam_Meja").location = (-.15, 2.2, 1.12)
    for n, r in (("Lampu_Cahaya", 0), ("Malam_Meja", 0), ("Malam_Isi", .5), ("Malam_Pintu", .5)): e = ob(n).data.energy; energi(n, (t0, e), (tm, e), (tm + .04, e * r), (t1, e * r))
    for m in D.materials:
        if m.node_tree and ("Bohlam" in m.name or "Lampu" in m.name):
            for q in m.node_tree.nodes:
                i = q.inputs.get("Emission Strength") if q.type == "BSDF_PRINCIPLED" else q.inputs.get("Strength") if q.type == "EMISSION" else None
                if i and i.default_value > 0: v = i.default_value; [(setattr(i, "default_value", w), i.keyframe_insert("default_value", frame=F(t))) for t, w in ((t0, v), (tm, v), (tm + .04, 0))]
    m = (-.20, 2.42, 1.14); kamera((t0, (.05, -.90, 1.20), m), (t1, (.05, -1.25, 1.22), m), f=8)
def S41():
    t0, t1 = periksa("S41"); duduk_periksa(t0); aset("PROP_buku_catatan"); di("PROP_buku_catatan", (MJ41[0] + .22, MJ41[1] - .16, .752), 180 - 172, 1.25); k("PELAKU_Head", t0, rot=(2, 0, 0)); k("POLISI1_Head", t0, rot=(7, 0, -4)); k("POLISI1_Head", g(92.26), rot=(5, 0, -2)); d = (V3(KEPALA16) - V3(CAM16)).normalized(); kamera((t0, CAM16, KEPALA16), (t1, V3(CAM16) + d * .22, KEPALA16), f=4)
MJ41 = (-.85, .45)
def S42():
    t0, t1 = mulai("S42", None, (.02, .022, .028)); aset("PROP_buku_catatan"); B("Meja", (0, 0, -.03), (3, 3, .06), SF("KayuPeriksa", (.20, .12, .07), "wood", .6), kol()); p = "Catatan_Pena_Pivot"; tm = g(94.78); t, i = t0, 0
    while t < tm - .15: w = (t - t0) / (tm - .15 - t0); geser(p, t, -.010 * (1 - w) + .0008 * math.sin(i * 1.7), .0022 * (1 if i % 2 else -1) * (1 - w), .0002); t += .07; i += 1
    geser(p, tm - .12, 0, 0, 0); geser(p, t1, 0, 0, 0); q = "Catatan_Tinta_Pivot"
    for t, s in ((t0, .02), (tm - .10, .02), (tm + .05, .22), (t1, 1.0)): k(q, t, sc=(s, s, 1))
    sembunyi("Catatan_Tinta"); n = 56; r_ = [.0085 * (1 + .07 * math.sin(3 * a) + .05 * math.sin(5 * a + 1) + .03 * math.sin(9 * a + 2)) for a in (math.tau * j / n for j in range(n))]; me = D.meshes.new("Noda"); me.from_pydata([(q * math.cos(math.tau * j / n), q * math.sin(math.tau * j / n), .0004) for j, q in enumerate(r_)], [], [list(range(n))]); me.materials.append(M("TintaNoda", (.012, .012, .02), .35)); o = D.objects.new("NodaTinta", me); kol().objects.link(o); o.parent = ob("Catatan_Tinta_Pivot")
    m = (.0045, .0505, .016); lampu("LGT_Kiri", "SPOT", (-.55, .25, .55), m, 9, HANGAT, .05, 40); lampu("LGT_Isi", "AREA", (.4, -.3, .6), m, .8, MALAM, .3); kamera((t0, (.05, -.24, .47), m), f=8)
def S43():
    t0, t1 = mulai("S43", f"{TL}/SET_sel"); preset(); hilang("GRP_DindingKamera"); p = "PintuSel_Pivot"; tm = g(97.0)
    for t, a in ((t0, 72), (tm, 0), (tm + .06, 1.6), (tm + .14, 0), (t1, 0)): k(p, t, rot=(0, 0, a))
    l = ob("CahayaJendela").data; w0 = l.spot_size
    for t, w in ((t0, w0), (tm, w0 * .92), (t1, w0 * .45)): l.spot_size = w; l.keyframe_insert("spot_size", frame=F(t))
    energi("CahayaJendela", (t0, 2600), (t1, 1500)); energi("Isi_Sel", (t0, 46), (tm, 34), (t1, 24)); energi("Lorong_Cahaya", (t0, 60), (tm, 5), (t1, 3)); m = (0, .30, 0); kamera((t0, (-.95, -3.00, 3.05), m), (t1, (-1.05, -3.40, 3.42), m), f=11)
def S44():
    t0, t1 = mulai("S44", None, (.02, .024, .03)); aset("PROP_koper", "PROP_seragam_lipat", "PROP_hp_les"); [fx(x, False) for x in ("tetes", "genangan", "basah")]; B("Lantai", (0, 0, -.03), (5, 5, .06), SF("LantaiKayu", (.30, .20, .13), "wood", .6), kol()); o = ob("PROP_koper"); o.rotation_euler = (R(-90), 0, 0); o.location = (0, -.38, .10); ob("Koper_Gagang_Pivot").location.z = .29; di("PROP_seragam_lipat", (.36, .02, 0), 0, 1.0); h = ob("PROP_hp_les"); h.rotation_euler = (R(-90), 0, 0); h.location = (-.325, -.14, .006); h.scale = (1.7,) * 3; ganti_gambar("IMG_HPLes_Layar", "chat_8")
    lampu("LGT_Kiri", "AREA", (-1.4, 1.0, 1.9), (0, 0, 0), 46, HANGAT, .5); lampu("LGT_Isi", "AREA", (1.4, -1.2, 1.8), (0, 0, 0), 14, MALAM, .8); m = (0, .02, .22); kamera((t0, (.10, -.12, 2.85), m), f=8, atas=(0, 1, 0))
def S45():
    """Kamera mengikuti tetes turun dari bagasi, berakhir mendekati S01."""
    t0, t1 = adegan_bagasi("S45"); tm = g(101.98); jt = tm + .38; tetes(0, t0 + .30, besar=2.2); tetes(1, tm - .04, .40, .012, .42, 3.0); tetes(2, t1 - .62, .40, .012, .30, 2.2); genangan((t0, .75), (jt, .80), (jt + .25, 1.05), (t1, 1.12)); a = V3((2.24, 1.55, .60)); q = pos("Koper_Tetes1_Pivot"); b = V3((q.x, q.y, .012)); c = kol(); air = G("RiakAir", (.10, .10, .12), .08)
    for i, (ti, w) in enumerate(((jt, .13), (jt + .14, .09), (t1 - .30, .11))):  # riak di titik jatuh
        o = C.torus(f"Riak{i}", (b.x, b.y, .0065), (0, 0, 0), 1.0, .035, air, None, c); [ada(o, t, y) for t, y in ((t0, False), (ti, True), (ti + .55, False)) if t <= t1]; lembut("LINEAR"); k(o, ti, sc=(.012, .012, .03)); k(o, ti + .55, sc=(w, w, .006)); lembut()
    lampu("LGT_Pantul", "AREA", (b.x - .55, b.y + 1.9, .62), b, 16, (.80, .88, 1), .9); lampu("LGT_Titik", "SPOT", (b.x + 1.2, b.y + .9, 1.1), b, 16, (.85, .92, 1), .2, 34); d = V3((1.62, -.70, -.10)); d2 = V3((.95, -1.45, .62)).normalized(); kamera((t0, a + d * .78, a), (tm, a + d * .78, a), (tm + .42, b + d2 * 1.45, b), (t1, b + d2 * 1.38, b), f=8)
def S46():
    """Loop: tepuk di 'josjis', tangan keluar frame, gambar akhir = S01 frame 1."""
    t0, t1 = adegan_bagasi("S46"); genangan((t0, 1.0), (t1, 1.0)); tj = g(103.34); K0, T0 = V3(CAM01[0]), V3(SUDUT); ob("Taksi_Bagasi_Pivot").rotation_euler.x = R(40); cam = kamera((t0, K0 + (K0 - T0).normalized() * .16, SUDUT), (t1, K0, SUDUT), f=5.6); aset("PROP_tangan_you"); fx("tangan_basah", False); [tangan_mulus(n) for n in ("YouKa", "YouKi")]; [C.capsule(f"{n}_LenganPanjang", (0, -.60, 0), (R(90), 0, 0), .043, 1.10, ob(f"{n}_Lengan").data.materials[0], ob(f"{n}_Root"), kol()) for n in ("YouKa", "YouKi")]
    bpy.context.scene.frame_set(KINI["n"]); m = cam.matrix_world.copy(); q = ob("PROP_tangan_you"); rt = (m.to_quaternion() @ Quaternion((1, 0, 0), R(-45))).to_euler()
    for t, e in ((t0, .50), (t0 + .20, 0), (tj + .10, 0), (tj + .30, .50), (t1, .60)): k(q, t, loc=m @ V3((-.01, -.03 - .707 * e, -.66 + .707 * e)), rot=[math.degrees(a) for a in rt])
    for n, s in (("Ka", 1), ("Ki", -1)):
        for t, x in ((t0, .13), (tj - .10, .14), (tj, .026), (tj + .05, .024), (tj + .16, .085), (t1, .12)): k(f"TanganYou{n}_Pivot", t, loc=(s * x, 0, .03), rot=(0, -84 * s, 0))
    lampu("LGT_Tepuk", "SPOT", m @ V3((-.6, .5, .2)), m @ V3((0, 0, -.66)), 8, (.85, .92, 1), .1, 40); energi("LGT_Tepuk", (t0, 8), (tj + .12, 8), (tj + .30, 0), (t1, 0))
