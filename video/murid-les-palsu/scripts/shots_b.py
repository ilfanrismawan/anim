"""S15-S31: kulkas, ruang periksa, chat guru les, 54 HP."""
from shot_dasar import *  # noqa: F401,F403
from shots_a import ayun
TIDUR = (-90, 0, 0)         # HP rebah, layar ke atas, bagian atas HP ke +Y


def rebah_hp(n, loc, rz=0, miring=0): o = ob(n); o.location = loc; o.rotation_euler = (R(-90 + miring), 0, 0); o.rotation_euler = (Matrix.Rotation(R(rz), 3, "Z") @ Matrix.Rotation(R(-90 + miring), 3, "X")).to_euler(); return o
def S15():
    t0, t1 = mulai("S15", "ruang_makan"); preset("dapur"); ob("Meja").location = (.95, 1.78, 0); ob("BUKU_Root").location = (.86, 1.60, .76); ob("GELAS_Root").location = (1.36, 1.95, .76); ob("Gantung_Pivot").location.x = 3; sembunyi("KursiIbu", "KursiSamping", "Gantung"); l = ob("Kulkas_Cahaya").data; l.use_custom_distance = True; l.cutoff_distance = .62; fx("mata")
    p = "Kulkas_Pintu_Pivot"; e = "Mata_Pivot"; u = "Pupil_Pivot"
    for t, a in ((t0, 6), (t0 + .22, 6), (t0 + .75, 54), (t0 + 1.0, 49), (t1, 50)): k(p, t, rot=(0, 0, a))
    for t, x in ((t0, .10), (t0 + .5, .10), (t0 + .85, 0), (t1, 0)): geser(e, t, x)
    for t, x, z in ((t0, 0, 0), (t0 + 1.0, .012, .010), (t0 + 1.2, .012, .010), (t0 + 1.36, -.012, -.022), (t1, -.012, -.022)): geser(u, t, x, 0, z)
    lampu("LGT_Buku", "SPOT", (.2, 1.0, 2.2), (.86, 1.6, .76), 22, (.8, .9, 1), .2, 24); m = pos(e); lampu("LGT_Mata", "SPOT", m + V3((-.55, -1.5, .25)), m, 9, (.85, .93, 1), .1, 11); energi("LGT_Mata", (t0, 0), (t0 + .35, 0), (t0 + .75, 9)); kamera((t0, (m.x - .22, .52, 1.13), m), f=8)


# ------------------------------------------------------------------ ruang periksa (S16, S17, S27, S28, S41): polisi di -Y, siluet di +Y
MJ = (-.85, .45)
def periksa(s, meja_=True):
    t = mulai(s, f"{DB}/SET_kantor_polisi"); preset(); sembunyi("MapPapan", "Papan_Siluet"); ob("LGT_Isi").data.energy *= .35; ob("LGT_Rim").data.energy *= .6; c = kol(); dunia((.012, .016, .026))
    if meja_:
        K.meja(c, "MejaPeriksa", (*MJ, 0), 1.15, .72, .75, 0, SF("KayuPeriksa", (.20, .12, .07), "wood", .6)); C.lathe("LampuPeriksa_Kap", [(.012, .11), (.05, .105), (.14, .0), (.145, -.01), (.13, .0), (.04, .09), (.001, .095)], W(.05, .12, .10, .5), None, c, 40).location = (MJ[0], MJ[1], 1.98); C.cylinder("LampuPeriksa_Kabel", (*MJ, 2.45), (0, 0, 0), .006, .75, W(.04, .04, .04), None, c); C.sphere("LampuPeriksa_Bohlam", (*MJ, 1.99), (.035, .035, .04), E("BohlamPeriksa", (1, .80, .52), 5), None, c); lampu("LGT_Periksa", "SPOT", (*MJ, 1.95), (*MJ, .75), 46, HANGAT, .05, 96)
    return t
def duduk_periksa(t0):
    aset("CHR_Pelaku"); polisi("CHR_Polisi1"); c = kol(); K.kursi(c, "KursiSiluet", (MJ[0] + .05, MJ[1] + .80, 0)); K.kursi(c, "KursiPolisi", (MJ[0] - .06, MJ[1] - .86, 0), 180); letak("PELAKU", (MJ[0] + .05, MJ[1] + .74, .03), 0, "sit"); letak("POLISI1", (MJ[0] - .06, MJ[1] - .80, .0), 180, "sit"); [raih("PELAKU", s, (MJ[0] + .05 + x, MJ[1] + .27, .815), t0) for s, x in (("L", .11), ("R", -.11))]; [raih("POLISI1", s, (MJ[0] - .06 - x, MJ[1] - .28, .83), t0) for s, x in (("L", .16), ("R", -.16))]
    lampu("LGT_TepiSiluet", "SPOT", (MJ[0] + 1.6, MJ[1] + 1.7, 2.3), (MJ[0], MJ[1] + .7, 1.1), 170, MALAM, .3, 46); lampu("LGT_TepiSiluet2", "SPOT", (MJ[0] - 1.5, MJ[1] + 1.7, 2.2), (MJ[0], MJ[1] + .7, 1.1), 110, MALAM, .3, 46)
CAM16 = (-.12, -2.05, 1.52); KEPALA16 = (MJ[0] + .05, MJ[1] + .60, 1.17)
def S16():
    t0, t1 = periksa("S16"); duduk_periksa(t0)
    for t, h in ((t0, 10), (t0 + .55, 2), (t1, 2)): k("PELAKU_Head", t, rot=(h, 0, 0))
    k("POLISI1_Head", t0, rot=(4, 0, 0)); k("POLISI1_Head", t1, rot=(7, 0, -4)); kamera((t0, CAM16, KEPALA16), f=4)
def S17():
    t0, t1 = periksa("S17"); aset("PROP_tangan_pelaku", "PROP_gelas"); h = "PROP_tangan_pelaku"; q = "PROP_gelas"; y = MJ[1] - .05; x = MJ[0]; a, b = g(35.86), g(36.98); jl = ((t0, -.055), (a, -.055), (a + .12, -.055), (b, .055), (t1, .055))
    tangan_mulus("TPelaku", renggang=2)
    for t, d in jl: k(q, t, loc=(x + d, y, .752), rot=(0, 0, 0)); k(h, t, loc=(x + d + .012, y + .150, .835), rot=(-14, 0, 176))
    lampu("LGT_Kiri", "AREA", (x - .6, y - .1, 1.35), (x, y, .78), 5, HANGAT, .25); lampu("LGT_Tangan", "AREA", (x + .5, y + .5, 1.3), (x, y + .1, .82), 4, MALAM, .3); m = (x, y, .80); kamera((t0, (x + .06, y - .86, 1.35), m), f=5.6)


# ------------------------------------------------------------------ kamar les
def kamar(s, waktu="malam", tanpa_buku=False):
    t = mulai(s, "kamar_les"); preset(waktu); D.collections["GRP_LangitMalam"].hide_render = D.collections["GRP_LangitMalam"].hide_viewport = waktu != "malam"
    if tanpa_buku: sembunyi("BukuLes")
    return t
def hp_meja(t0, loc=(-.40, 2.12, .756), rz=0, miring=0, *urut): aset("PROP_hp_les"); rebah_hp("PROP_hp_les", loc, rz, miring); layar("HPLes_Layar", *urut)
def S18():
    t0, t1 = kamar("S18"); sembunyi("KursiMurid"); ob("KursiGuru").rotation_euler.z += R(24); m = (-.34, 1.62, .74); kamera((t0, (-1.12, -.62, 1.30), m), (t1, (-1.02, -.36, 1.27), m), f=4)
def S19():
    """Mundur dua hari: kalender 26 -> 25 -> 24, jendela malam -> sore."""
    t0, t1 = kamar("S19"); ob("KALENDER_Root").scale = (1.5,) * 3; ob("KALENDER_Root").location.z -= .14
    for l in D.objects:
        if l.type == "LIGHT" and l.get("preset") in ("malam", "sore"): l.hide_render = l.hide_viewport = False; e = l.data.energy; energi(l.name, *(((t0, e), (t0 + .35, e), (t1 - .15, 0)) if l["preset"] == "malam" else ((t0, 0), (t0 + .35, 0), (t1 - .15, e))))
    [ada(o, t, y) for o in D.collections["GRP_LangitMalam"].objects for t, y in ((t0, True), (t0 + .80, False))]
    for n, a, b in (("25", t0 + .12, t0 + .55), ("24", t0 + .62, t0 + 1.08)): q = f"Kalender_{n}_Pivot"; k(q, t0, rot=(-168, 0, 0)); k(q, a, rot=(-168, 0, 0)); k(q, b, rot=(-5, 0, 0)); k(q, b + .1, rot=(0, 0, 0))
    lampu("LGT_Kalender", "SPOT", (-.4, 1.6, 2.4), (-1.15, 3.36, 1.55), 24, (1, .92, .82), .2, 26); kamera((t0, (-.28, .95, 2.08), (-1.15, 3.35, 1.55)), f=8)
def S20():
    t0, t1 = kamar("S20", "malam"); tm = g(41.94); ob("BUKU_Root").location = (-.145, 2.245, .75); hp_meja(t0, (-.45, 2.12, .756), 0, 0, (t0, "hp_mati"), (tm, "chat_1")); getar("PROP_hp_les", tm, tm + .5); lampu("LGT_HP", "AREA", (-.8, 2.0, 1.25), (-.45, 2.2, .76), 1.6, HANGAT, .3); lampu("LGT_Layar", "POINT", (-.45, 2.20, .84), (0, 0, 0), 0, (.7, .85, 1)); energi("LGT_Layar", (t0, 0), (tm - .03, 0), (tm + .05, .12)); m = (-.445, 2.12 + .134, .765); kamera((t0, (-.44, 2.215, 1.43), m), (t1, (-.44, 2.225, 1.35), m), f=5.6, atas=(0, 1, 0))
def panggung(s):
    """Panggung kertas (S21, S34, S35)."""
    t = mulai(s, None, (.02, .022, .03)); aset("PROP_siluet_ibu_anak"); c = kol(); B("Alas", (0, -.2, -.05), (5, 4, .06), SF("KayuPanggung", (.22, .13, .075), "wood", .65), c); B("LatarJauh", (0, 1.5, 1), (6, .06, 4), SF("LatarPanggung", (.20, .15, .12), "plaster", .95), c); lampu("LGT_Sorot", "SPOT", (-.9, -1.9, 1.7), (0, 0, .30), 190, HANGAT, .12, 42); lampu("LGT_Isi", "AREA", (1.4, -1.6, 1.4), (0, 0, .3), 9, (.75, .85, 1), 1); return t
CAM21 = (0, -2.05, .42); IBU21 = (-.075, -.10, .355)
def S21():
    t0, t1 = panggung("S21")
    for n, d in (("Ibu", 0), ("Anak", .22)): p = f"Siluet{n}_Pivot"; [k(p, t, rot=(a, 0, 0)) for t, a in ((t0 + d, -82), (t0 + d + .34, 7), (t0 + d + .5, -3), (t0 + d + .64, 0))]
    for i in range(5): t = t0 + 1.1 + i * .4; k("SiluetAnak_Pivot", t, rot=(0, 3 if i % 2 else -3, 0))
    kamera((t0, CAM21, IBU21), f=8)
def ketik(t0, tk, tekan, sesudah, n="PROP_tangan_guru"):
    """Telunjuk mengetuk; root tangan digeser turun-naik di tiap detik `tk`, lalu menekan kirim di `tekan`."""
    o = ob(n); a = o.location.copy(); k(o, t0, loc=a)
    for i, t in enumerate(tk): k(o, t - .06, loc=a + V3(((i % 3 - 1) * .008, 0, .006))); k(o, t, loc=a + V3(((i % 3 - 1) * .008, .002, -.004))); k(o, t + .06, loc=a + V3(((i % 3 - 1) * .008, 0, .006)))
    k(o, tekan - .12, loc=a + V3(sesudah[0]) + V3((0, 0, .008))); k(o, tekan, loc=a + V3(sesudah[0]) + V3((0, 0, -.004))); k(o, tekan + .2, loc=a + V3(sesudah[1]))
def S22():
    t0, t1 = kamar("S22", "sore", True); tm = g(47.86); hp_meja(t0, (-.36, 2.10, .775), 0, 24, (t0, "chat_2"), (g(47.08), "chat_3_ketik"), (tm, "chat_4")); aset("PROP_tangan_guru"); tangan_mulus("TGuru", renggang=1); h = ob("PROP_tangan_guru"); h.location = (-.318, 1.945, .822); h.rotation_euler = (R(-6), 0, R(8)); ketik(t0, [t0 + .12 + i * .17 for i in range(5)], tm, ((.020, .002, .0), (.035, -.055, .02)))
    lampu("LGT_HP", "AREA", (-.9, 1.7, 1.4), (-.36, 2.15, .8), 5, HANGAT, .4); m = (-.352, 2.10 + .072, .775 + .036); kamera((t0, (-.35, 1.86, 1.16), m), f=4, atas=(0, 1, .4))
def S23():
    """HP bergetar maju ke tepi meja (y 2.02) setiap chat masuk; berhenti sebelum jatuh."""
    t0, t1 = kamar("S23", "sore", True); a, b, c_ = g(49.38), g(50.28), g(51.46); aset("PROP_hp_les"); o = rebah_hp("PROP_hp_les", (-.30, 2.21, .756), -8); layar("HPLes_Layar", (t0, "chat_4"), (b, "chat_5"), (c_, "chat_6")); y = 2.21; k(o, t0, loc=o.location, rot=[math.degrees(q) for q in o.rotation_euler]); r0 = [math.degrees(q) for q in o.rotation_euler]
    for i, (ta, lama, dy) in enumerate(((a, .35, .03), (b, .45, .05), (c_, .55, .055), (g(52.08), .5, .035))):
        t, j = ta, 0
        while t < ta + lama: w = (t - ta) / lama; s = 1 if j % 2 else -1; k(o, t, loc=(-.30 + s * .0015, y - dy * w, .756), rot=(r0[0], r0[1], r0[2] + s * 1.4 + i * 1.5 * w)); t += .034; j += 1
        y -= dy; r0[2] += i * 1.5; k(o, ta + lama, loc=(-.30, y, .756), rot=r0)
    lampu("LGT_HP", "AREA", (-1.0, 1.6, 1.5), (-.3, 2.1, .76), 6, HANGAT, .5); m0, m1 = (-.30, 2.29, .765), (-.30, 2.12, .765); c0, c1 = (V3((x, -.55, .84)).normalized() * .38 for x in (-.20, .14)); kamera((t0, V3(m0) + c0, m0), (t1, V3(m1) + c1, m1), f=8)
def S24():
    t0, t1 = kamar("S24", "sore", True); tm = g(54.62); rz = 50; aset("PROP_hp_les", "PROP_tangan_guru"); rebah_hp("PROP_hp_les", (-.24, 2.12, .770), rz, 14); layar("HPLes_Layar", (t0, "chat_6"), (g(54.08), "chat_7_ketik"), (tm, "chat_8")); c = kol(); ob("KursiGuru").location.x = -.50
    pn = C.empty("Pensil_Root", (-.02, 2.42, .762), None, c, .03); C.cylinder("Pensil_Badan", (0, 0, 0), (R(90), 0, 0), .0045, .15, W(.80, .52, .10, .5), pn, c, .001); C.cone("Pensil_Ujung", (0, -.082, 0), (R(90), 0, 0), .0045, .0005, .016, W(.70, .52, .36), pn, c) if hasattr(C, "cone") else None
    for t, d, r in ((t0, .05, 60), (t0 + .3, .012, 200), (t0 + .6, 0, 230)): k(pn, t, loc=(-.02 + d, 2.42, .762), rot=(0, r if r < 0 else 0, 35 + d * 300))
    q = Matrix.Rotation(R(rz), 3, "Z"); tangan_mulus("TGuru", renggang=1); h = ob("PROP_tangan_guru"); h.location = V3((-.24, 2.12, .770)) + q @ V3((.045, -.165, .055)); h.rotation_euler = (R(-6), 0, R(rz + 10)); ketik(t0, [t0 + .55 + i * .2 for i in range(4)], tm, (q @ V3((.016, .004, 0)), q @ V3((.04, -.07, .03))))
    lampu("LGT_HP", "AREA", (.6, 1.5, 1.6), (-.2, 2.1, .78), 7, HANGAT, .5); m = V3((-.24, 2.12, .79)) + q @ V3((0, .06, .01)); kamera((t0, m + (V3((.42, 1.56, 1.42)) - m) * .74, m), f=4)
def S25():
    t0, t1 = mulai("S25", None, (.02, .022, .028)); aset("PROP_interkom"); c = kol(); B("Dinding", (0, .08, 0), (4, .1, 4), SF("DindingLes", (.46, .43, .37), "plaster", .92), c); B("Dado", (0, .018, -.16), (4, .03, .05), W(.34, .25, .17), c); B("Kusen", (.42, .0, 0), (.12, .10, 4), W(.30, .20, .13), c); o = ob("PROP_interkom"); o.location = (0, .01, 0); m = ob("Interkom_Layar").data.materials[0]; s = next(q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED").inputs["Emission Strength"]; e = s.default_value; tm = t0 + .20
    for t, v in ((t0, .03), (tm, .03), (tm + .05, e * 1.6), (tm + .16, e * 1.1), (t1, e * 1.1)): s.default_value = v; s.keyframe_insert("default_value", frame=F(t))
    lampu("LGT_Din", "AREA", (-.7, -.7, .8), (0, 0, .12), 3.0, HANGAT, .4); lampu("LGT_Layar", "POINT", (0, -.10, .185), (0, 0, 0), 0, (.8, .9, 1)); energi("LGT_Layar", (t0, 0), (tm, 0), (tm + .05, .10)); kamera((t0, (.40, -.70, .22), (0, -.02, .182)), f=5.6)
def S26():
    """Pintu baru mulai terbuka di akhir; tidak ada adegan sesudahnya."""
    t0, t1 = mulai("S26", f"{KJ}/SET_koridor_apartemen"); preset(); aset("CHR_Pelakuseragam"); letak("PELAKUSERAGAM", (-.36, 2.08, 0), -90 - 8); B("GelapDalam", (-1.75, 2.1, 1.1), (.05, 2.4, 2.6), M("GelapDalam", (.012, .010, .010), 1), kol()); p = "PintuKiri0_Pivot"; r = [math.degrees(q) for q in ob(p).rotation_euler]
    for t, a in ((t0, 0), (t1 - .42, 0), (t1, 13)): k(p, t, rot=(r[0], r[1], r[2] + a))
    q = "PELAKUSERAGAM"; [k(f"{q}_Head", t, rot=(x, 0, 0)) for t, x in ((t0, 4), (t1 - .5, 4), (t1 - .25, -3), (t1, -3))]; [k(f"{q}_Pelvis", t, loc=(x, 0, .72)) for t, x in ((t0, -.006), (t0 + .9, .008), (t1, -.004))]; ayun(f"{q}_Gantungan_Pivot", t0, t1, 7, .3)
    for o in D.objects:
        if o.name == f"{q}_Gantungan_Pivot" and o.animation_data: pass
    m = V3((-.36, 2.08, 1.36)); kamera((t0, (.98, -.35, 1.42), m), (t1, (.94, -.02, 1.40), m), f=5.6)


# ------------------------------------------------------------------ 54 guru
def S27():
    t0, t1 = periksa("S27"); polisi("CHR_Polisi1"); aset("PROP_laptop"); x, y = MJ; c = kol(); K.kursi(c, "KursiPolisi", (x - .78, y - .02, 0), 78); letak("POLISI1", (x - .72, y - .02, 0), 74, "sit", Head=(6, 0, 0)); L = V3((x - .27, y + .02, .752)); di("PROP_laptop", L, -106 + 0); mp = ob("Laptop_Layar").data.materials[0].node_tree.nodes["GULIR"].inputs["Location"]; a = ob("Laptop_Layar")["gulir_awal"]; lembut("LINEAR"); t = t0
    while t <= t1 + .01: w = (t - t0) / (t1 - t0); mp.default_value = (0, a * (1 - w ** 2.0), 0); mp.keyframe_insert("default_value", frame=F(t)); t += .05
    lembut(); lampu("LGT_Layar", "AREA", L + V3((-.02, 0, .16)), (x - .72, y, 1.15), 5, (.62, .80, 1), .28); t, i = t0, 0
    while t < t1: energi("LGT_Layar", (t, 6.0 if i % 2 else 3.6)); t += max(.06, .22 - .05 * (t - t0)); i += 1
    ob("LGT_Periksa").data.energy *= .28; muka("POLISI1", "neutral", t0); muka("POLISI1", "marah", g(60.82)); kedip("POLISI1", t0 + .7)
    for t, h in ((t0, 6), (g(60.82), 6), (g(60.82) + .3, 13), (t1, 14)): k("POLISI1_Head", t, rot=(h, 0, 0))
    raih("POLISI1", "L", L + V3((-.02, .16, .06)), t0)
    for i in range(12): t = t0 + i * .26; raih("POLISI1", "R", L + V3((-.10, -.02 - (.03 if i % 2 else 0), .055)), t)
    e = mata("POLISI1", t0); lampu("LGT_IsiP", "AREA", e + V3((.5, -1.2, .1)), e, 7, HANGAT, .9); lampu("LGT_TepiP", "SPOT", (x - 1.6, y + 1.6, 2.2), e, 60, HANGAT, .3, 40); kamera((t0, (x + .10, y - 1.52, 1.27), e), (t1, (x + .04, y - 1.38, 1.27), e), f=2.8)
def S28():
    """Beat reaksi: topi melorot, mata membesar."""
    t0, t1 = periksa("S28", False); aset("CHR_Sopir"); c = kol(); x, y = -.75, .2; K.kursi(c, "KursiSaksi", (x, y + .06, 0)); letak("SOPIR", (x, y, .02), 0, "sit"); muka("SOPIR", "neutral", t0); muka("SOPIR", "kaget", t0 + .10); j = t0 + .10
    for t, s, h in ((t0, 6, 8), (j + .14, -7, -8), (j + .32, -3, -3), (t1, -4, -4)): k("SOPIR_Spine", t, rot=(s, 0, 0)); k("SOPIR_Head", t, rot=(h, 0, 0))
    for t, a, z, d in ((t0, 0, 0, 0), (j + .10, -8, 0, .05), (j + .30, 13, 15, .0), (j + .42, 9, 13, .008), (t1, 11, 15, 0)): geser("SOPIR_Topi_Pivot", t, 0, 0, d, rot=(a, z, 0))
    for t, z in ((t0, .95), (j + .2, 1.14), (t1, 1.10)): m = V3((x, y, 0)); raih("SOPIR", "L", m + V3((.30, -.24, z)), t); raih("SOPIR", "R", m + V3((-.30, -.24, z)), t)
    lampu("LGT_Muka", "AREA", (x - .7, y - 1.2, 1.7), (x, y, 1.2), 13, HANGAT, .8); lampu("LGT_IsiM", "AREA", (x + .2, y - 1.3, .9), (x, y, 1.2), 7, HANGAT, 1); lampu("LGT_Tepi", "SPOT", (x + 1.2, y + 1.5, 2.2), (x, y, 1.2), 130, MALAM, .3, 46); e = mata("SOPIR", t1); kamera((t0, (x + .03, y - 1.08, .93), e), (t1, (x + .02, y - .95, .92), e), f=4, goyang=.006)
def S29():
    t0, t1 = mulai("S29", None, (.004, .005, .008)); aset("PROP_dinding_hp"); c = kol(); B("Lantai", (0, 0, -.06), (8, 8, .06), M("LantaiGelap", (.03, .035, .05), .28), c); B("DindingGelap", (0, .10, 1.5), (8, .06, 5), SF("DindingGelap", (.035, .040, .055), "plaster", .9), c); n0, n1 = t0 + .03, t1 - .42
    for i in range(54):
        o = ob(f"LayarHP{i:02}"); t = n0 + (n1 - n0) * (o["urutan"] / 53) ** .72
        for tt, v in ((t0, 0.0), (t, 0.0), (t + .05, 1.0)): o["nyala"] = 1.0 if o["urutan"] == 0 else v; o.keyframe_insert('["nyala"]', frame=F(tt))
    lampu("LGT_Dinding", "AREA", (0, -.9, .9), (0, 0, .9), 0, (.65, .82, 1), 1.2); energi("LGT_Dinding", (t0, .4), (n1, 6)); lampu("LGT_Tepi", "AREA", (-2, -1.4, 2.4), (0, 0, .9), 7, MALAM, 1); m = (0, 0, .86 + .17); kamera((t0, (0, -1.25, 1.03), m), (t1, (0, -2.75, 1.03), m), f=8)
def hp_hitam(s, gambar): t = mulai(s, None, (.0015, .002, .003)); aset("PROP_hp_les"); ganti_gambar("IMG_HPLes_Layar", gambar); return t
def kursor(t0, t1, z=.0195, x=-.0265):
    """Kursor berkedip menutupi kursor gambar."""
    o = B("Kursor", (x, -.0050, z), (.0034, .0004, .0085), E("LatarKotakChat", (.93, .94, .95), 1), kol()); o.parent = ob("PROP_hp_les"); o.visible_shadow = False; t, i = t0, 0
    while t < t1: ada(o, t, i % 2 == 1); t += .45; i += 1
def S30():
    t0, t1 = hp_hitam("S30", "chat_tinggal"); kursor(t0, t1); di("PROP_hp_les", (0, 0, 0), 0); lampu("LGT_Tepi", "AREA", (-.35, .25, .30), (0, 0, .08), 1.2, MALAM, .15); kamera((t0, (.29, -.50, .145), (-.012, -.005, .1165)), f=8)
def S31():
    t0, t1 = kamar("S31", "malam", True); aset("PROP_hp_les"); layar("HPLes_Layar", (t0, "chat_rumah")); L, u, v = SB["S31"]; K0 = V3((.32, 2.80, .824)); P0 = V3((-1.62, .60, 1.05)); d = P0 - K0; a = math.atan2(d.y, d.x) + math.atan((.72 - .5) * 20.25 / L); arah_hp = a + math.atan((.5 - u) * 20.25 / L); A_ = V3((math.cos(arah_hp), math.sin(arah_hp), 0)); H = K0 + A_ * .52
    o = ob("PROP_hp_les"); o.location = (H.x, H.y, .757); o.rotation_euler = (R(-4), 0, math.atan2(-A_.x, A_.y) + 0); C.rbox("SanggaHP", (H.x + A_.x * .045, H.y + A_.y * .045, .795), (.05, .05, .075), W(.16, .11, .08), kol(), None, .008); sembunyi("Lampu_", "LAMPU", "KursiGuru", "KursiMurid"); ob("PintuKamar_Pivot").rotation_euler.z = R(-24)
    lampu("LGT_PintuT", "SPOT", (-.3, 1.0, 2.3), (-1.6, .6, 1.0), 60, MALAM, .2, 40); lampu("LGT_HPt", "AREA", (.5, 2.4, 1.3), H, 1.0, HANGAT, .2); m = V3((H.x, H.y, .757 + .108)) - A_ * .01; kamera((t0, K0, m), (t1, K0 + A_ * .07, m), f=7); tampak((-1.62, .60, 1.05), .72, .66, t1)
