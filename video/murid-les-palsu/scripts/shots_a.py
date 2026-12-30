"""S01-S14: taksi, tepi sungai, telepon polisi."""
from shot_dasar import *  # noqa: F401,F403
LGT_REM = (1, .10, .05)


# ------------------------------------------------------------------ taksi di pinggir jalan (S01, S45, S46)
SUDUT = (2.23, 1.55, .60)   # bibir bagasi tempat cairan mengalir
CAM01 = ((3.90, .93, .33), (3.78, .97, .335))
def tetes(i, t, z0=.40, z1=.012, lama=.27, besar=1.5):
    """Satu tetes jatuh dari z0 ke z1 (ruang root koper) dengan percepatan, lalu hilang."""
    n = f"Koper_Tetes{i}_Pivot"; o = ob(n); x, y = o.location.x, o.location.y; lembut("LINEAR"); k(n, t - .10, loc=(x, y, z0), sc=.01); k(n, t, loc=(x, y, z0), sc=besar)
    for a in (.35, .6, .8, 1): k(n, t + lama * a, loc=(x, y, z0 + (z1 - z0) * a * a), sc=besar)
    k(n, t + lama + .017, loc=(x, y, z0), sc=.01); lembut()
def genangan(*kt):
    for t, s in kt: k("Koper_Genangan_Pivot", t, sc=(s, s, 1))
def adegan_bagasi(s, buka=40):
    t = mulai(s, "jalan_malam"); aset("VEH_taksi", "PROP_koper"); di("VEH_taksi", (0, 1.9, 0), -90); ob("Taksi_Bagasi_Pivot").rotation_euler.x = R(buka); fx("pintu", False); fx("aliran"); fx("genangan"); fx("tetes"); fx("basah"); preset("rem", "bagasi")
    bpy.context.view_layer.update(); m = ob("VEH_taksi").matrix_world; ob("PROP_koper").matrix_world = m @ Matrix.Translation((.198, 2.385, 0)); bpy.context.view_layer.update()
    ob("Koper_Pivot").matrix_world = m @ Matrix.Translation((.33, 1.96, .655)) @ Matrix(((0, 0, -1, 0), (1, 0, 0, 0), (0, -1, 0, 0), (0, 0, 0, 1))) @ Matrix.Translation((0, .08, 0)); ob("Koper_Gagang_Pivot").location.z = .29
    lampu("LGT_DalamBagasi", "AREA", (3.0, 1.2, 1.35), (1.9, 1.75, .75), 9, (.80, .88, 1), .4); lampu("LGT_Aliran", "AREA", (3.3, 1.0, 1.1), (2.2, 1.5, .45), 7, (.80, .88, 1), .5); lampu("LGT_Genangan", "AREA", (1.5, 3.2, .9), (2.45, 1.5, 0), 7, LGT_REM, .5); lampu("LGT_Kilap", "AREA", (1.9, 3.0, .8), (2.5, 1.5, 0), 5, (.75, .86, 1), .5)
    for x in ("-1", "1"): ob(f"Taksi_CahayaRem{x}").data.energy = 5
    return t
def S01():
    t0, t1 = adegan_bagasi("S01"); tetes(0, t0 + .10); tetes(1, t0 + .55); tetes(2, t0 + 1.02); genangan((t0, 1.0), (t1, 1.12))
    for t, a in ((t0, 40), (t1, 43)): k("Taksi_Bagasi_Pivot", t, rot=(a, 0, 0))
    kamera((t0, CAM01[0], SUDUT), (t1, CAM01[1], SUDUT), f=5.6)


def S02():
    t0, t1 = mulai("S02", "jembatan_malam"); aset("VEH_taksi"); fx("aliran", False); fx("pintu", False); preset("rem", "malam"); lembut("LINEAR"); a, b = -8.6, -1.4
    for t, x in ((t0, a), (t1, b)):
        k("VEH_taksi", t, loc=(x, -1.6, .025), rot=(0, 0, 90))
        for q in ("LB", "LD", "RB", "RD"): k(f"Taksi_Roda_{q}_Pivot", t, rot=(math.degrees((x - a) / .32), 0, 0))
    lembut(); kamera((t0, (2.0, -13.0, 8.6), (a, -1.6, .9)), (t1, (8.4, -13.0, 8.6), (b, -1.6, .9)), f=8)
def S03():
    t0, t1 = kabin("S03"); p = "KalenderDasbor_Pivot"; t, i = t0, 0
    while t < t1 + .2: w = 5.5 * math.exp(-(t - t0) * .5); k(p, t, rot=(w * math.sin(i * 1.57), 0, w * .8 * math.sin(i * 1.57 + .5))); t += .16; i += 1
    lampu("LGT_Kal", "AREA", (.25, .1, 1.7), (-.25, -.9, 1.05), 3.2, HANGAT, .3); bokeh_jalan(t0, t1); kamera((t0, (.30, .16, 1.25), (-.25, -.88, 1.015)), f=5.6)
def kabin(s): t = mulai(s, "dalam_taksi"); ob("Argo_Root").location.x = -.50; ob("Setir_Pivot").location.y += .09; [setattr(o.location, "y", o.location.y + .09) for o in D.objects if o.name == "Setir_Batang"]; return t
def bokeh_jalan(t0, t1, v=5):
    e = D.objects.new("BokehJalan", None); kol().objects.link(e)
    for o in D.objects:
        if o.name.startswith("Luar_Bokeh"): o.parent = e
    lembut("LINEAR"); k(e, t0, loc=(0, 0, 0)); k(e, t1, loc=(0, v * (t1 - t0) * .5, 0)); lembut()
def sopir_nyetir(t0):
    aset("CHR_Sopir"); letak("SOPIR", (.45, .02, -.02), 0, "setir"); muka("SOPIR", "neutral", t0); [raih("SOPIR", s, (.45 + x, -.425, .985), t0) for s, x in (("L", .175), ("R", -.175))]
def S04():
    t0, t1 = kabin("S04"); sopir_nyetir(t0); BC.set_fx("SOPIR", "ngantuk", True); sembunyi("Argo", "Jok1", "KalenderDasbor"); bokeh_jalan(t0, t1)
    for t, h, z in ((t0, 3, 0), (t0 + .9, 6, 2), (t0 + 1.7, 13, 3), (t0 + 1.95, 2, -2), (t0 + 2.4, 3, -2), (t1, 7, 0)): k("SOPIR_Head", t, rot=(h, 0, z))
    for i in range(4): t = t0 + .15 + i * .9; energi("LampuLewat", (t, 8), (t + .28, 95), (t + .60, 8))
    lampu("LGT_Muka", "AREA", (.05, -1.0, 1.55), (.45, -.1, 1.2), 5, MALAM, .5); kamera((t0, (-.62, -1.14, 1.27), mata("SOPIR", t0)), (t1, (-.59, -1.11, 1.27), mata("SOPIR", t0)), f=2.8, goyang=.004)
def S05():
    """Isi kaca = rangkaian gambar scenes/spion (dibuat scripts/spion.py); sebelum ada, dipakai gambar diam tex/ui/spion.png."""
    t0, t1 = kabin("S05"); sopir_nyetir(t0); k("SOPIR_Head", t0, rot=(2, 0, 0)); k("SOPIR_Head", t0 + 1.0, rot=(-3, 0, 14)); k("SOPIR_Head", t1, rot=(-3, 0, 14)); n = next(q for q in ob("Spion_Kaca").data.materials[0].node_tree.nodes if q.type == "TEX_IMAGE"); q = PJ / "scenes/spion/s_0001.png"
    if q.exists(): im = D.images.load(str(q)); im.source = "SEQUENCE"; n.image = im; n.image_user.frame_duration = KINI["n"]; n.image_user.frame_start = 1; n.image_user.use_auto_refresh = True
    lampu("LGT_Topi", "AREA", (1.4, -.6, 2.2), (.45, 0, 1.3), 10, MALAM, .6); s = pos("Spion_Kaca"); kamera((t0, (.60, 1.22, 1.61), s), (t1, (.55, 1.08, 1.61), s), f=4)


# ------------------------------------------------------------------ tepi sungai
TX = lambda x, y, z=0: (.2 - y, x - 3.4, z + .04)     # titik lokal taksi -> dunia
def sungai(s, taksi=True, bagasi=62, malam=True):
    t = mulai(s, f"{KJ}/SET_tepi_sungai")
    if taksi: aset("VEH_taksi"); di("VEH_taksi", (.2, -3.4, .04), 90); ob("Taksi_Bagasi_Pivot").rotation_euler.x = R(bagasi); fx("aliran", False); fx("pintu", False); preset("rem", "bagasi")
    else: preset()
    if malam: dunia((.020, .030, .056)); ob("LangitBiru").data.energy *= .45
    return t
CAM06 = (-1.75, -5.75, 1.22)
def angkat_koper(t0, jatuh=True):
    """You di belakang bagasi menghadap +X; koper diangkat keluar bagasi."""
    aset("CHR_Sopir", "PROP_koper"); letak("SOPIR", (-2.90, -3.4, .04), 90, "idle", Spine=(16, 0, 0), Head=(12, 0, 0)); muka("SOPIR", "neutral", t0); fx("genangan", False); fx("basah"); fx("tetes"); ob("Koper_Gagang_Pivot").location.z = .13
    for l in D.objects:
        if l.type == "LIGHT" and l.get("preset") == "rem": l.data.energy *= .35
    lampu("LGT_YouMuka", "AREA", (-1.5, -5.2, 2.3), (-2.8, -3.4, 1.2), 34, (.80, .88, 1), .9); lampu("LGT_YouTepi", "SPOT", (-5, -1.2, 3), (-2.8, -3.4, 1.2), 240, MALAM, .3, 50)
def S06():
    t0, t1 = sungai("S06"); angkat_koper(t0); p = "PROP_koper"
    for t, x, z, r in ((t0, -2.30, .50, 0), (t0 + .55, -2.34, .64, -5), (t0 + 1.05, -2.36, .60, 3), (t1, -2.36, .59, 0)): k(p, t, loc=(x, -3.4, z), rot=(r, 0, 90))
    for t, s, h in ((t0, 24, 14), (t0 + .55, 12, 10), (t0 + 1.05, 6, 12), (t1, 5, 14)): k("SOPIR_Spine", t, rot=(s, 0, 0)); k("SOPIR_Head", t, rot=(h, 0, 0))
    for s, x in (("L", .235), ("R", -.235)): ikut("SOPIR", s, p, (x, .02, .40), t0, t1)
    ayun("Koper_Gantungan_Pivot", t0, t1, 16); tetes(0, t0 + .62, .05, -.62, .36); tetes(1, t0 + 1.02, .05, -.62, .36); tetes(2, t0 + 1.42, .05, -.62, .36); kamera((t0, CAM06, mata("SOPIR", t0 + 1.05)), f=4)
def ayun(n, t0, t1, a, redam=.9, sumbu=0):
    t, i = t0, 0
    while t < t1 + .15: w = a * math.exp(-(t - t0) * redam); r = [0, 0, 0]; r[sumbu] = w * math.cos(i * math.pi / 2); r[1 - sumbu if sumbu < 2 else 0] = w * .4 * math.sin(i * math.pi / 2); k(n, t, rot=r); t += .17; i += 1
def S07():
    t0, t1 = sungai("S07", False); aset("PROP_tangan_you"); fx("tangan_basah"); q = "PROP_tangan_you"; [setattr(ob(f"TanganYou{n}_Pivot").location, "x", x) for n, x in (("Ka", .064), ("Ki", -.064))]
    for t, z, r in ((t0, 1.02, 34), (t0 + .5, 1.12, 40), (t1, 1.13, 41)): k(q, t, loc=(-1.4, -1.40, z), rot=(r, 0, 0))
    [tangan_mulus(n, True) for n in ("YouKa", "YouKi")]; ob(q).scale = (1.25,) * 3
    for i, n in enumerate(("YouKi_Jatuh0", "YouKa_Jatuh0", "YouKi_Jatuh1", "YouKa_Jatuh1")): tetes_tangan(f"{n}_Pivot", t0 + .35 + i * .36)
    lampu("LGT_Tangan", "AREA", (-2.3, -.3, 1.9), (-1.4, -1.3, 1.1), 4.5, MALAM, .6); lampu("LGT_TanganB", "AREA", (-.6, -1.9, 1.7), (-1.4, -1.3, 1.1), .8, (1, .86, .7), .4); kamera((t0, (-1.40, -1.72, 1.50), (-1.464, -1.24, 1.17)), (t1, (-1.40, -1.72, 1.50), (-1.464, -1.24, 1.17)), f=4, goyang=.005)
def tetes_tangan(n, t):
    o = ob(n); a = o.location.copy(); b = (o.matrix_world.to_3x3().inverted() @ V3((0, 0, -1))).normalized(); lembut("LINEAR"); k(n, t - .2, loc=a, sc=1)
    for q in (.4, .7, 1): k(n, t + .3 * q, loc=a + b * .5 * q * q, sc=1)
    k(n, t + .32, loc=a + b * .5, sc=.01); lembut()
def S08():
    t0, t1 = sungai("S08", True); aset("CHR_Sopir"); P_ = (-3.10, -2.75, .04); letak("SOPIR", P_, -32, "idle"); muka("SOPIR", "neutral", t0); BC.set_fx("SOPIR", "basah", True); bpy.context.view_layer.update(); m = ob("SOPIR_Root").matrix_world.copy(); W_ = lambda *l: m @ V3(l)
    for i in range(5): t = t0 + i * .11; d = .05 if i % 2 else -.05; raih("SOPIR", "L", W_(.24, -.30, 1.02 + d), t); raih("SOPIR", "R", W_(-.24, -.30, 1.02 - d), t)
    for t, z in ((t0 + .72, .78), (t0 + 1.0, .66), (t0 + 1.22, .76), (t1, .68)): raih("SOPIR", "L", W_(.17, -.12, z), t); raih("SOPIR", "R", W_(-.17, -.12, z), t)
    for t, h in ((t0, (10, 0, 0)), (t0 + .7, (4, 7, 6)), (t1, (2, 9, 8))): k("SOPIR_Head", t, rot=h)
    for t, z in ((t0, 0), (t0 + .7, 0), (t0 + .95, .025), (t1, .02)): k("SOPIR_Spine", t, loc=(0, 0, .06 + z))
    lampu("LGT_You", "AREA", (-4.4, -4.6, 2.3), (-3.1, -2.7, 1.2), 42, (.80, .88, 1), 1); lampu("LGT_Tepi", "SPOT", (-1.4, -.6, 2.6), (-3.1, -2.7, 1.2), 200, MALAM, .3, 50); kamera((t0, (-3.0, -4.85, 1.42), mata("SOPIR", t0)), f=4); tangan_rinci("SOPIR", t0 + .22, 1.25, (-3.0, -4.85, 1.42))
def S09():
    t0, t1 = sungai("S09"); aset("CHR_Sopir"); BC.set_fx("SOPIR", "basah", True); Tm = g(18.52)
    for t, x in ((t0, -3.03), (t0 + .95, -2.95), (t1, -2.95)): k("SOPIR_Root", t, loc=(x, -2.95, .04), rot=(0, 0, 58))
    BC.apply_pose("SOPIR", "idle"); muka("SOPIR", "neutral", t0); muka("SOPIR", "kaget", Tm)
    for t, s, h in ((t0, 4, 6), (t0 + 1.1, 10, 20), (Tm - .1, 11, 22), (Tm + .25, 2, 4), (t1, 1, 2)): k("SOPIR_Spine", t, rot=(s, 0, 0)); k("SOPIR_Head", t, rot=(h, 0, 0))
    t = t0
    while t <= t1 + .01:
        bpy.context.scene.frame_set(F(t)); m = ob("SOPIR_Root").matrix_world; a = min(1, max(0, (t - t0) / .9))
        for s, x in (("L", .12), ("R", -.12)): raih("SOPIR", s, m @ V3((x * 1.05, -.35, .95 + .145 * a)), t)
        t += .12
    lampu("LGT_Merah", "AREA", (-2.05, -3.5, 1.15), (-2.95, -2.95, 1.4), 0, LGT_REM, .35); energi("LGT_Merah", (t0, 0), (t0 + .75, 2), (g(17.9), 9), (Tm, 20), (t1, 20)); lampu("LGT_Biru", "AREA", (-4.2, -4.0, 2.4), (-2.95, -2.95, 1.4), 26, MALAM, .8)
    e = mata("SOPIR", t1); kamera((t0, (-2.45, -4.95, .98), e), (t1, (-2.50, -4.72, 1.00), e), f=5.6); tangan_rinci("SOPIR", Tm, 1.25, (-2.5, -4.72, 1.0)); bpy.context.view_layer.update(); h = ob("SOPIR_Elbow_R").matrix_world @ V3((0, 0, -.25)); lampu("LGT_TanganPutih", "SPOT", h + V3((.55, -.9, .75)), h, 0, (1, .95, .88), .15, 30); energi("LGT_TanganPutih", (t0, 5), (g(17.4), 5), (g(17.9), 26), (t1, 26))
def S10():
    t0, t1 = sungai("S10", False); aset("CHR_Pelaku", "PROP_koper"); [fx(x, False) for x in ("tetes", "genangan", "basah")]; letak("PELAKU", (-.12, .55, .02), 180); di("PROP_koper", (-.60, .60, .02), 0); ob("Koper_Gagang_Pivot").location.z = .50; raih("PELAKU", "L", V3((-.52, .66, .95)), t0)
    for t, h in ((t0, 0), (t0 + 1.7, 0), (t0 + 2.6, -11), (t1, -12)): k("PELAKU_Head", t, rot=(0, 0, h))
    lampu("LGT_TepiS", "SPOT", (-2.6, 3.2, 3.2), (-.1, .55, 1.0), 420, MALAM, .3, 40); lampu("LGT_TepiK", "SPOT", (2.8, 2.6, 2.4), (.1, .55, .9), 260, MALAM, .3, 40); lampu("LGT_Pink", "SPOT", (.4, -1.8, 1.3), (-.54, .4, .62), 40, (1, .95, .9), .1, 14); kamera((t0, (.30, -8.0, 1.45), (-.12, .55, 1.42)), f=5.6)


ARAH11 = V3((.55, -1.75, 1.02)).normalized(); KOPER12 = V3((-.60, .35, .02))
def S11():
    """Bayangan you: dermaga cerah. Letak koper di layar sama dengan S12."""
    t0, t1 = mulai("S11", None, (.30, .56, .82)); aset("PROP_koper", "PROP_topi_pantai"); [fx(x, False) for x in ("tetes", "genangan", "basah")]; c = kol(); ob("Koper_Gagang_Pivot").location.z = .29
    for i in range(26): B(f"Papan{i}", (0, -2.6 + i * .235, -.03), (1.7, .222, .06), SF(f"KayuDermaga{i % 3}", ((.62, .46, .30), (.56, .41, .26), (.66, .50, .33))[i % 3], "wood", .75), c)
    B("Air", (0, 4, -.6), (30, 30, .1), M("AirCerah", (.10, .42, .62), .25), c)
    for x in (-.78, .78): [C.cylinder(f"Tiang{x}{y}", (x, y, .28), (0, 0, 0), .09, .75, SF("KayuTiang", (.42, .29, .18), "wood", .8), None, c, .012) for y in (-.6, 1.3, 3.2)]; C.capsule(f"Tali{x}", (x, 1.3, .52), (R(90), 0, 0), .022, 4.2, W(.82, .76, .62, .9), None, c)
    di("PROP_topi_pantai", (0, 0, .69)); q = ob("KacamataPantai_Pivot"); q.location = (-.02, -.165, .055); lampu("Matahari", "SUN", (3, -3, 5), (0, 0, 0), 3.6, (1, .93, .80)); lampu("Isi", "AREA", (-3, -3, 3), (0, 0, .4), 60, (.75, .88, 1), 2)
    for t, r in ((t0, -4), (t0 + .7, 3), (t1, -2)): k("TopiPantai_Pivot", t, rot=(0, r * .6, r))
    ayun("Koper_Gantungan_Pivot", t0, t1, 9, .4); kamera((t0, V3((0, 0, .42)) + ARAH11 * 2.75, (0, 0, .42)), f=5.6)
def S12():
    t0, t1 = sungai("S12", False); aset("PROP_koper"); [fx(x, False) for x in ("tetes", "genangan", "basah")]; ob("Koper_Gagang_Pivot").location.z = .29; o = ob("Ilalang"); KOPER = V3((1.45, 1.80, .0)); di("PROP_koper", KOPER, 0)
    for i in range(5): t = t0 + i * .5; k(o, t, rot=[math.degrees(q) + d for q, d in zip(o.get("rot0", list(o.rotation_euler)), ((1.4 if i % 2 else -.8), (1.8 if i % 2 else -1.2), 0))])
    ayun("Koper_Gantungan_Pivot", t0, t1, 9, .3); lampu("LGT_K", "SPOT", (3.0, -.4, 2.0), KOPER + V3((0, 0, .4)), 150, (.85, .92, 1), .3, 36); lampu("LGT_KT", "SPOT", (-1.8, 3.6, 2.6), KOPER + V3((0, 0, .4)), 260, MALAM, .3, 40); z = V3((0, 0, .42)); kamera((t0, KOPER + z + ARAH11 * 2.75 * .7, KOPER + z), f=5.6)


def S13():
    """You jongkok di balik pintu taksi; HP di telinga kiri supaya kelihatan dari jendela pintu."""
    t0, t1 = sungai("S13", True, 0); fx("pintu"); aset("CHR_Sopir", "PROP_hp_les"); ganti_gambar("IMG_HPLes_Layar", "hp_telepon"); v = lambda *l: V3(TX(*l)); letak("SOPIR", v(1.30, -.02, .14), 90 - 24, "jongkok", Spine=(8, 0, 0), Head=(0, 0, 0)); muka("SOPIR", "kaget", t0)
    h = ob("PROP_hp_les"); h.parent = ob("SOPIR_Head"); h.matrix_parent_inverse.identity(); h.location = (.295, -.10, .13); h.rotation_euler = (R(8), 0, R(-90 + 38)); h.scale = (1.4,) * 3
    for o in h.children_recursive:
        if o.type == "MESH" and "Layar" not in o.name: o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(W(.42, .47, .55, .5))
    for t, z, x in ((t0, 0, 0), (t0 + .7, 9, 2), (t0 + 1.2, -4, 3), (t1, -4, 4)): k("SOPIR_Head", t, rot=(x, 0, z))
    t = t0
    while t <= t1 + .01: raih("SOPIR", "L", kepala("SOPIR", t, .325, -.10, .10), t, (.25, .5, -1)); raih("SOPIR", "R", kepala("SOPIR", t, -.03, -.262, .105), t, (-.8, .1, -.6)); t += .12
    e = mata("SOPIR", t0); lampu("LGT_YouT", "AREA", e + V3((1.3, .5, .6)), e, 9, (.82, .90, 1), .5); lampu("LGT_HP", "POINT", e + V3((.25, .22, .0)), e, .5, (.6, .8, 1)); kamera((t0, v(1.62, -2.95, 1.10), e), (t1, v(1.60, -2.75, 1.10), e), f=4)
def S14():
    t0, t1 = sungai("S14", False, malam=False); dunia((.30, .34, .40), 1.0); aset("CHR_Pelaku", "PROP_koper"); polisi("CHR_Polisi1", "CHR_Polisi2"); [fx(x, False) for x in ("tetes", "genangan", "basah")]; di("PROP_koper", (.36, -.56, .02), 14); ob("Koper_Gagang_Pivot").location.z = .29; letak("PELAKU", (-.10, .30, .02), 0); letak("POLISI1", (-.66, .36, .02), 16); letak("POLISI2", (.48, .38, .02), -16)
    k("PELAKU_Head", t0, rot=(10, 0, 0)); k("PELAKU_Head", t1, rot=(16, 0, 0)); raih("POLISI1", "L", (-.34, .24, 1.02), t0); raih("POLISI2", "R", (.15, .24, 1.02), t0); [muka(q, "neutral", t0) for q in ("POLISI1", "POLISI2")]
    for s, z in ((1, -6), (2, 8)): k(f"POLISI{s}_Head", t0, rot=(4, 0, 0)); k(f"POLISI{s}_Head", t1, rot=(6, 0, z))
    c = kol(); kn, ht = W(.86, .66, .08, .5), W(.06, .06, .06, .5)
    for i, x in enumerate((-1.45, 1.55)): C.cylinder(f"Tiang{i}", (x, -.38, .45), (0, 0, 0), .022, .9, ht, None, c); C.cylinder(f"TiangAlas{i}", (x, -.38, .02), (0, 0, 0), .14, .03, ht, None, c)
    n = 24; [B(f"Pita{i}", (-1.45 + (i + .5) * 3 / n, -.38, .80 - .05 * math.sin(math.pi * (i + .5) / n)), (3 / n + .002, .004, .07), kn if i % 2 else ht, c) for i in range(n)]
    lampu("Fajar1", "AREA", (-3.5, -4, 4.5), (0, 0, .8), 260, (.80, .86, .96), 3); lampu("Fajar2", "SPOT", (4, 5, 4), (0, .2, 1), 500, (1, .86, .74), .5, 40); lampu("LGT_Koper", "AREA", (1.6, -2.7, 1.7), (.4, -.55, .4), 22, (1, .96, .9), .5)
    e = (-.10, .16, 1.32); kamera((t0, (1.20, -3.50, 2.30), e), (t1, (1.40, -4.10, 2.50), e), f=5.6); [tampak(V3((.36, -.56, z)), .5, .36, t) for z in (.02, .70) for t in (t0, t1)]
