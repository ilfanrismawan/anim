"""37 scene shot tukang-ledeng -> scenes/shot_Sxx.blend. blender -b --factory-startup -P scripts/build_shots.py -- S01 S02 ... (kosong = semua)"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from shot_dasar import *  # noqa: F401,F403
MALAM, PAGI = (.012, .017, .034), (.36, .40, .45)
JENDELA = ("J1Kiri", "J2Kiri", "J2Kanan", "J3Kiri", "J3Kanan", "JLoteng"); HANGAT = (1, .74, .46); DINGIN = (.55, .68, 1)


# ------------------------------------------------------------------ pembantu
def hilang(*n):
    for q in n: bpy.data.collections[q].hide_render = bpy.data.collections[q].hide_viewport = True
def letak(P, loc, rz=0, ps="idle", **tambah): r = ob(f"{P}_Root"); r.location = loc; r.rotation_euler = (0, 0, R(rz)); pose(P, ps, KINI["t0"], **tambah)
def prop(*n):
    ambil("PROP_tukangledeng", *["PROP_" + q for q in n])
    for q in n: ob("PROP_" + q).rotation_euler = (0, 0, 0)
def taruh(n, loc, rz=0, s=1): o = ob(n); o.location = loc; o.rotation_euler = (0, 0, R(rz)); o.scale = (s,) * 3; return o
def warna(m, w):
    for n in bpy.data.materials[m].node_tree.nodes:
        if n.type == "MIX" and n.data_type == "RGBA": n.inputs[6].default_value = (*[v * .6 for v in w], 1); n.inputs[7].default_value = (*w, 1)
def nyala(m, *kt):
    s = next(n for n in bpy.data.materials[m].node_tree.nodes if n.type == "EMISSION").inputs["Strength"]
    for t, e in kt: s.default_value = e; s.keyframe_insert("default_value", frame=F(t))
def langit(*kt):
    b = next(q for q in bpy.context.scene.world.node_tree.nodes if q.type == "BACKGROUND").inputs[0]
    for t, w in kt: b.default_value = (*w, 1); b.keyframe_insert("default_value", frame=F(t))
def wajah(P, dari, e=9, w=HANGAT, size=.5, n="LGT_Wajah"): m = mata(P, KINI["t0"]); return lampu(n, "AREA", m + V3(dari), m, e, w, size)
def halaman(s, waktu="malam", tutup=0, air="keruh"):
    """Halaman rumah. Engsel tutup saluran dipindah ke sisi +X supaya tidak menabrak pipa."""
    t = mulai(s, "halaman"); preset(waktu); hilang("GRP_BingkaiJendela"); ob("SALURAN_Root").rotation_euler.z = R(-90); ob("Saluran_Tutup_Pivot").rotation_euler.x = R(tutup); PP.set_air(air); langit((t[0], MALAM if waktu == "malam" else PAGI))
    if waktu == "pagi": siang()
    return t
def siang():
    for j in JENDELA:
        e = next(n for n in bpy.data.materials[f"TL_Kaca_{j}"].node_tree.nodes if n.type == "EMISSION"); e.inputs[0].default_value = (.10, .13, .17, 1); e.inputs[1].default_value = .7
    sembunyi(*[f"{j}_Siluet" for j in JENDELA], "Lorong_Bohlam"); ob("Lorong_Cahaya").data.energy = 18; ob("LampuDinding_Bohlam").data.materials[0] = C.make_clay_mat("TL_BohlamMati", (.4, .38, .34), .3, 0)
TUTUP = (-.20, -.50, .025)   # titik pegang di bibir tutup (ruang lokal pivot), sisi dekat maneh
def di_saluran(P="MANEH", loc=(-.20, .66, 0), rz=0, **x): letak(P, loc, rz, "jongkok", **{"Spine": (32, 0, 0), "Head": (-2, 0, 0), **x})
def pegang_tutup(t0, t1, P="MANEH", langkah=.1): ikut(P, "R", "Saluran_Tutup_Pivot", TUTUP, t0, t1, langkah)
def tutup_hidung(P, t, putar=None): e = mata(P, t); h = ob(f"{P}_Head").matrix_world; raih(P, "L", h @ V3((.02, -.30, .150)), t, putar or (.7, .1, -.5))
def kedip(P, *ts):
    for t in ts:
        for q in "LR":
            o = ob(f"{P}_Eye_{q}"); s = o.scale.copy()
            for d, m in ((0, 1), (.05, .12), (.11, 1)): i = max(range(3), key=lambda a: abs((o.matrix_world.to_3x3() @ V3([1 if a == c else 0 for c in range(3)])).normalized().z)); z = s.copy(); z[i] *= m; o.scale = z; o.keyframe_insert("scale", frame=F(t + d))
            o.scale = s
def bawa(n, P, sisi, ofs, t0, t1, rz=None, langkah=.05):
    """Benda n mengikuti telapak tangan (offset dunia), dikunci tiap langkah."""
    t = t0; lembut("LINEAR")
    while t <= t1 + 1e-6:
        bpy.context.scene.frame_set(F(t)); p = ob(f"{P}_Hand_{sisi}").matrix_world.translation; r = ob(f"{P}_Root").matrix_world.to_euler().z; k(n, t, loc=p + V3(ofs), rot=(0, 0, math.degrees(r) + rz) if rz is not None else None); t += langkah
    lembut("BEZIER")
def berjalan(P, a, b, t0, t1, ritme=1.75, ayun=21, fase=0.0, pegang=None):
    a, b = V3(a), V3(b); d = b - a; r = ob(f"{P}_Root"); rz = math.degrees(math.atan2(d.x, -d.y)); lembut("LINEAR"); k(r, t0, loc=a, rot=(0, 0, rz)); k(r, t1, loc=b, rot=(0, 0, rz)); lembut("BEZIER"); n = max(4, round((t1 - t0) * ritme * 4))
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n; f = fase + math.pi * ritme * (t - t0); q = math.sin(f)
        for s, g in (("L", 1), ("R", -1)): k(f"{P}_Leg_{s}", t, rot=(-ayun * q * g, 0, 0)); k(f"{P}_Knee_{s}", t, rot=(6 + 30 * max(0, math.cos(f) * g), 0, 0)); k(f"{P}_Shoulder_{s}", t, rot=((4 if s == pegang else 16) * q * g, 0, 0)); k(f"{P}_Elbow_{s}", t, rot=(-4 if s == pegang else -18, 0, 0))
        k(f"{P}_Spine", t, rot=(3, 0, 4 * q)); k(f"{P}_Pelvis", t, loc=(0, 0, .712 - .012 * abs(q)))
def alas(z=0.0): return C.box("Alas", (0, 0, z - .03), (4, 4, .06), C.make_surface_mat("TL_MejaGelap", (.20, .105, .055), .5, "wood", scale=.6), bpy.context.scene.collection, None, 0)
def pelaku_rumah(t):
    """Penghuni santai: siluet lunak karena cahaya dari belakang, tanpa kesan mengancam."""
    warna("Clay_Shirt_PELAKU", (.085, .10, .14)); warna("Clay_Shirt2_PELAKU", (.065, .078, .11)); warna("TL_KerahPelaku", (.10, .115, .16)); warna("Clay_Pants_PELAKU", (.045, .045, .055)); warna("Clay_Skin_PELAKU", (.040, .042, .050)); warna("Clay_EarIn_PELAKU", (.034, .036, .043))
    c = ob("PROP_cangkir_hijau"); c.parent = ob("ANCHOR_Cangkir"); c.location = (0, 0, 0); c.rotation_euler = (0, 0, 0); c.scale = (1.35,) * 3
def pintu_pelaku(s, *kunci_cangkir):
    t0, t1 = halaman(s); tokoh("CHR_Pelaku"); prop("cangkir_hijau"); letak("PELAKU", (1.68, 3.02, .54), -25, "cangkir"); pelaku_rumah(t0); lampu("LGT_Cangkir", "SPOT", (.7, .9, 2.0), (1.45, 2.75, 1.40), 26, (1, .9, .78), .3, 16); lampu("LGT_Tepi", "AREA", (1.2, 1.4, 2.4), (1.68, 3, 1.6), 9, DINGIN, .8); energi("LampuDinding_Cahaya", (t0, 170)); return t0, t1
def tl(v): return tuple(v)


# ------------------------------------------------------------------ S01-S18
CAM01 = ((.16, -1.60, .30), (.16, -1.42, .31))
def adegan_awal(s, tutup): t = halaman(s, tutup=tutup); tokoh("CHR_maneh"); prop("senter"); q = taruh("PROP_senter", (-.52, -.12, .045)); arah2("PROP_senter", (.05, .45, .55)); lampu("LGT_SenterMuka", "AREA", (-.75, -.45, .60), (-.18, .42, .95), 11, (1, .90, .70), .30); lampu("LGT_Isi", "AREA", (-1.6, -1.5, 1.7), (-.1, .5, .6), 34, DINGIN, 1.4); return t
def arah2(n, ke): o = ob(n); o.rotation_euler = (V3(ke) - o.location).to_track_quat("-Y", "Z").to_euler()
def S01():
    t0, t1 = adegan_awal("S01", -46); p = "Saluran_Tutup_Pivot"
    for t, a in ((t0, -46), (t0 + .9, -56), (t1, -60)): k(p, t, rot=(a, 0, 0))
    di_saluran(); muka("MANEH", "kaget", t0)
    for t, s, h in ((t0, 32, -2), (t0 + .5, 30, -6), (t0 + 1.1, 27, -4), (t1, 26, -3)): k("MANEH_Spine", t, rot=(s, 0, 0)); k("MANEH_Head", t, rot=(h, 0, 5 if t > t0 + .3 else 0))
    pegang_tutup(t0, t1); t = t0
    while t <= t1 + .01: tutup_hidung("MANEH", t); t += .1
    riak(t0, t1); e = mata("MANEH", t0); kamera(28, (t0, CAM01[0], e, .36, .70), (t1, CAM01[1], mata("MANEH", t1), .36, .70), f=8)
def riak(t0, t1):
    a = "Saluran_AirKeruh"; o = ob(a); z = o.location.z; t = t0; i = 0
    while t < t1 + .2: k(a, t, loc=(0, 0, z + .004 * math.sin(i * 1.9)), rot=(0, 0, 5 * math.sin(i * .8))); t += .3; i += 1


def S02():
    t0, t1 = mulai("S02", "potongan_pipa"); preset("penuh"); hilang("GRP_SumurBelah"); langit((t0, (.40, .50, .66))); tokoh("CHR_maneh"); sembunyi(*[f"MANEH_{q}" for q in ("Thigh", "Shin", "KneeCap", "Shoe", "Sole", "Bot", "Hips")]); ob("Sumur_TutupGeser").location.x = .78; letak("MANEH", (0, .52, 0), 0, "jongkok", Spine=(40, 0, 0), Head=(10, 0, 0)); muka("MANEH", "neutral", t0); muka("MANEH", "kaget", t0 + .38)
    for t, y, s, h in ((t0, .74, 44, 18), (t0 + .34, .50, 62, 22), (t0 + .55, .50, 63, 22), (t0 + .85, .60, 54, 14), (t1, .58, 55, 16)): k("MANEH_Root", t, loc=(0, y, 0)); k("MANEH_Spine", t, rot=(s, 0, 0)); k("MANEH_Head", t, rot=(h, 0, 0))
    wajah("MANEH", (-.3, -.5, -.6), 7, (1, .9, .76), .4); kamera(33, (t0, (0, -.02, -1.45), (0, .02, .5), .50, .60, None, (0, -1, 0)), f=11)
def S03():
    t0, t1 = pintu_pelaku("S03")
    for t, h, s in ((t0, (0, 0, 0), -68), (4.3, (3, 5, -4), -68), (4.75, (3, 6, -4), -80), (5.2, (0, 4, 4), -70), (t1, (0, 4, 5), -68)): k("PELAKU_Head", t, rot=h); k("PELAKU_Elbow_R", t, rot=(s, 0, 0))
    for t, a, b in ((t0, -4, -8), (4.2, -4, -8), (4.7, -26, -76), (5.2, -22, -62), (t1, -22, -66)): k("PELAKU_Shoulder_L", t, rot=(a, -8, 0)); k("PELAKU_Elbow_L", t, rot=(b, 0, 28 if b < -20 else 0))
    c = pos("PROP_cangkir_hijau") + V3((0, 0, .06)); kamera(50, (t0, KAM03[0], c, .40, .56), (t1, KAM03[1], c, .40, .56), f=5.6)
KAM03 = ((.55, -.95, 1.48), (.62, -.62, 1.46))
def S04():
    t0, t1 = mulai("S04", None, (.26, .30, .36)); prop("kloset", "ayam_goreng"); sc = bpy.context.scene.collection; C.box("Lantai", (0, 0, -.02), (4, 4, .04), C.make_surface_mat("TL_UbinKrem", (.52, .47, .38), .45, "tile", (.30, .27, .22), .75), sc, None, 0); a = "PROP_ayam_goreng"; ob(a).scale = (.95,) * 3
    lampu("K1", "AREA", (-1, -1.2, 2.0), (0, 0, .35), 46, (1, .90, .76), .9); lampu("K2", "AREA", (1.3, .2, 1.4), (0, 0, .35), 14, DINGIN, 1)
    n = 40; lembut("LINEAR")
    for i in range(n + 1):
        u = i / n; t = t0 + (t1 - t0) * u; j = max(0, (u - .30) / .70); ang = -7.6 * j ** 1.25
        if u < .30: q = u / .30; loc = (.02 + .16 * (1 - q), -.06, .30 + .42 * (1 - q * q)); r = (10, -38 - 20 * (1 - q), 35 + 60 * (1 - q))
        else: rr = .060 * (1 - .55 * j); loc = (rr * math.sin(ang) + .01, -.02 - rr * math.cos(ang), .262 + .02 * math.sin(j * 9) * (1 - j) - .035 * j); r = (10 + 12 * math.sin(j * 8), -38 - 8 * j, 35 + math.degrees(ang))
        k(a, t, loc=loc, rot=r)
    k("Kloset_Air_Pivot", t0, rot=(0, 0, 0)); k("Kloset_Air_Pivot", t0 + .5, rot=(0, 0, -60)); k("Kloset_Air_Pivot", t1, rot=(0, 0, -620)); k("Kloset_Tuas_Pivot", t0, rot=(0, 0, 0)); k("Kloset_Tuas_Pivot", t0 + .3, rot=(0, 30, 0)); k("Kloset_Tuas_Pivot", t1, rot=(0, 0, 0)); lembut("BEZIER")
    kamera(65, (t0, (.30, -1.10, 1.42), (0, -.02, .30), .44, .60), f=8)
def S05():
    t0, t1 = halaman("S05", tutup=-62); tokoh("CHR_maneh"); di_saluran(loc=(-.2, .62, 0), Spine=(16, 0, 0), Head=(18, 0, 0)); muka("MANEH", "neutral", t0); raih("MANEH", "L", (.02, .30, .42), t0); raih("MANEH", "R", (-.32, .28, .42), t0)
    for t, h, s in ((t0, (20, 0, 0), (16, 0, 0)), (8.2, (20, 0, -3), (16, 0, 0)), (8.65, (0, 4, 34), (12, 0, 9)), (9.3, (0, 4, 36), (12, 0, 9)), (9.65, (12, -5, 6), (14, 0, 2)), (t1, (12, -6, 5), (14, 0, 2))): k("MANEH_Head", t, rot=h); k("MANEH_Spine", t, rot=s)
    b = ob("MANEH_Brow_L"); z = b.location.copy()
    for t, d in ((t0, 0), (8.5, 0), (8.75, .022), (t1, .024)): k(b, t, loc=z + V3((0, 0, d)))
    kedip("MANEH", 8.45, 9.55); wajah("MANEH", (-.45, -.75, -.25), 6.5, (1, .88, .68), .4); wajah("MANEH", (.9, -.5, .7), 8, HANGAT, .6, "LGT_Samping"); e = sum((mata("MANEH", t) for t in (t0, 8.75, 9.2, t1)), V3()) / 4; kamera(65, (t0, (.62, -1.80, .98), e, .41, .66), (t1, (.55, -1.62, .98), e, .41, .66), f=5.6)
def S06():
    t0, t1 = halaman("S06", tutup=-62)
    for i, j in enumerate(("J1Kiri", "J2Kanan", "J2Kiri", "J3Kanan", "J3Kiri", "JLoteng")): t = 10.45 + i * .30; nyala(f"TL_Kaca_{j}", (t0, .03), (t, .03), (t + .07, 1.5), (t1, 1.5))
    kamera(24, (t0, (-.35, -3.0, 1.15), (0, 0, .05), .42, .44), (10.45, (-.35, -3.1, 1.2), (0, .3, .2), .42, .44), (12.3, (-.35, -5.0, 1.9), (-.5, 3, 9.2), .42, .70), (t1, (-.35, -5.05, 2.0), (-.5, 3, 9.2), .42, .70), f=11)
def S07():
    t0, t1 = mulai("S07", "jalan_london"); ambil("VEH_van_ledeng", "VEH_van_ledeng"); v = "VEH_van_ledeng"; sembunyi("Tanah0"); lembut("LINEAR"); x0, x1 = -4.6, .6
    for t, x in ((t0, x0), (t1, x1)): k(v, t, loc=(x, -.35, -.03), rot=(0, 0, 90))
    for o in [o for o in bpy.data.objects if o.name.startswith("Van_Roda_") and o.name.endswith("Pivot")]: k(o, t0, rot=(0, 0, 0)); k(o, t1, rot=(math.degrees((x1 - x0) / .33), 0, 0))
    lampu("LGT_Van", "AREA", (-2, -6, 5), (-1.5, -.4, 1), 180, HANGAT, 3); kamera(27, (t0, (-3.4, -9.0, 7.6), (x0, -.35, 1.2), .40, .42), (t1, (1.2, -9.0, 7.6), (x1, -.35, 1.2), .40, .42), f=11); lembut("BEZIER")
def S08():
    t0, t1 = mulai("S08", None, (.012, .014, .022)); prop("kalender", "telepon"); sc = bpy.context.scene.collection; C.box("Dinding", (0, .06, 1), (4, .08, 3), C.make_surface_mat("TL_DindingMeja", (.40, .31, .21), .92, "plaster"), sc, None, 0); alas(0); taruh("PROP_kalender", (-.05, 0, .08)); C.rbox("Dudukan", (.05, -.27, .05), (.30, .24, .10), PP.kayu(), sc, None, .008); taruh("PROP_telepon", (.05, -.27, .10), 20, .92); g = "Telepon_Gagang_Pivot"; z = ob(g).location.copy(); t = t0
    while t < t1:
        q = (t - t0) % 1.55; a = 1 if (q < .42 or .58 < q < 1.0) else 0; i = round((t - t0) * 30); k(g, t, loc=z + V3((0, 0, a * .0035 * (i % 2))), rot=(0, a * (2.4 if i % 2 else -2.4), a * 1.2 * (1 if i % 3 else -1))); t += 1 / 30
    lampu("K1", "SPOT", (-.75, -1.0, 1.25), (-.02, -.05, .32), 52, (1, .78, .48), spot=52); lampu("K2", "AREA", (.9, -.9, .8), (.1, -.1, .2), 5, DINGIN, .6); y = V3((-.05, -.01, .08 + .284)); kamera(58, (t0, (.30, -1.38, .46), y, .42, .70), (t1, (.27, -1.28, .455), y, .42, .70), f=8)
def S09():
    t0, t1 = halaman("S09"); tokoh("CHR_maneh"); prop("kotak_alat"); ambil("VEH_van_ledeng", "VEH_van_ledeng"); taruh("VEH_van_ledeng", (-2.35, -2.6, 0), 180); berjalan("MANEH", (-.55, -2.9, 0), (.55, -.75, 0), t0, t1 + .05, 1.8, pegang="R"); bawa("PROP_kotak_alat", "MANEH", "R", (0, 0, -.33), t0, t1, 90); lampu("LGT_Punggung", "AREA", (1.6, -4.6, 2.8), (0, -2, 1), 85, HANGAT, 1.2); lampu("LGT_Isi", "AREA", (-.6, -5.4, 3.0), (-1.4, -2, .8), 60, DINGIN, 1.5)
    K = []; lembut("LINEAR")
    for i in range(9): t = t0 + (t1 - t0) * i / 8; bpy.context.scene.frame_set(F(t)); p = ob("MANEH_Root").matrix_world.translation + V3((0, 0, .95)); K.append((t, (.95 + .10 * i / 8, p.y - 3.05, 1.55), tl(p), .37, .57))
    kamera(35, *K, f=5.6); lembut("BEZIER")
def S10():
    t0, t1 = mulai("S10", "koridor"); preset("mandi"); hilang("GRP_Loteng"); tokoh("CHR_Penghuni1", "CHR_Penghuni2", "CHR_Penghuni3"); letak("PENGHUNI3", (-.20, 1.25, 0), 62, "antre", Head=(4, 0, -20)); letak("PENGHUNI2", (.10, 2.02, 0), 118, "antre", Head=(0, 0, 34)); letak("PENGHUNI1", (-.16, 2.86, 0), 180, "idle"); muka("PENGHUNI3", "marah", t0); muka("PENGHUNI2", "neutral", t0); muka("PENGHUNI1", "neutral", t0)
    for t, h in ((t0, (4, 0, -26)), (t0 + .55, (4, 0, -26)), (t0 + .9, (0, 0, 14)), (t1, (0, 0, 18))): k("PENGHUNI3_Head", t, rot=h)
    t = t0; i = 0
    while t < t1 + .1: raih("PENGHUNI1", "R", (-.28, 3.46 - (.0 if i % 2 else .07), 1.22), t); k("PENGHUNI3_Knee_L", t, rot=(0 if i % 2 else 7, 0, 0)); k("PENGHUNI2_Spine", t, rot=(3, 2.5 * (-1) ** (i // 2), 0)); t += .16; i += 1
    raih("PENGHUNI1", "L", (.0, 2.86 + .22, .72), t0); wajah("PENGHUNI3", (.7, -.7, .3), 6, HANGAT, .5); e = mata("PENGHUNI3", t0); kamera(50, (t0, (.88, -.62, 1.36), e, .36, .67), (t1, (.86, -.54, 1.36), e, .36, .67), f=4)


# surat: kemajuan tulisan -> titik pena di kertas (meter, relatif pusat kertas .20 x .28)
BARIS = ((12, 235, 90, 830), (7, 430, 90, 740), (12, 620, 90, 850), (11, 765, 90, 700))
def titik_pena(u):
    n = u * sum(b[0] for b in BARIS)
    for h, y, x0, x1 in BARIS:
        if n <= h: return ((x0 + (x1 - x0) * n / h) / 1000 - .5) * .20, (.5 - y / 1400) * .28
        n -= h
    return (.70 - .5) * .20, (.5 - 765 / 1400) * .28
SURAT, UJUNG, PUTAR = V3((0, 0, .0005)), V3((-.026, .168, -.066)), 22
def meja_surat(s, cangkir=False):
    t = mulai(s, None, (.010, .011, .016)); prop("surat", "tangan_pelaku", *(["cangkir_hijau"] if cangkir else [])); alas(0); taruh("PROP_surat", SURAT); C.capsule("TPelaku_LenganPanjang", (0, -.50, 0), (R(90), 0, 0), .050, .90, ob("TPelaku_Lengan").data.materials[0], ob("PROP_tangan_pelaku"), bpy.context.scene.collection); lampu("K1", "SPOT", (.42, .52, .95), (.01, .02, 0), 17, (1, .80, .50), spot=48); lampu("K2", "AREA", (-.5, -.5, .8), (0, 0, 0), 2.2, DINGIN, .5); ob("PROP_tangan_pelaku").rotation_euler.z = R(PUTAR); return t
def tangan_di(x, y, t, angkat=0.0): d = Matrix.Rotation(R(PUTAR), 3, "Z") @ UJUNG; k("PROP_tangan_pelaku", t, loc=(x - d.x, y - d.y, .0065 - d.z + angkat))
def S11():
    t0, t1 = meja_surat("S11"); ts = 24.9; urut = [(t0, "surat_02")] + [(t0 + (ts - t0) * (i - 2) / 22, f"surat_{i:02d}") for i in range(3, 25)]; layar("Surat_Lembar", *urut); lembut("LINEAR"); t = t0; i = 0
    while t < ts: u = 2 / 24 + (22 / 24) * (t - t0) / (ts - t0); x, y = titik_pena(min(1, u)); tangan_di(x, y + .0028 * math.sin(i * 2.2), t, .004 if i % 7 == 6 else 0); t += .035; i += 1
    lembut("BEZIER"); x, y = titik_pena(1); tangan_di(x, y, ts); tangan_di(x + .035, y - .05, t1, .035); kamera(85, (t0, KAM11, (.0, .055, 0), .47, .62, None, (0, 1, 0)), f=11)
KAM11 = (0, .02, .93)
def S12():
    t0, t1 = halaman("S12", tutup=-62); tokoh("CHR_maneh"); prop("kotak_alat"); p = "Saluran_Tutup_Pivot"; langit((t0, (.16, .15, .22)), (26.6, MALAM), (t1, MALAM)); lampu("LGT_Senja", "AREA", (-3, -3, 5), (0, .3, .3), 330, (.95, .62, .55), 4); energi("LGT_Senja", (t0, 330), (26.7, 22), (t1, 16)); energi("LampuDinding_Cahaya", (t0, 0), (26.25, 0), (26.32, 330), (t1, 330)); nyala("DB_BohlamDinding", (t0, .1), (26.25, .1), (26.32, 14), (t1, 14))
    for t, a in ((t0, -62), (25.7, -62), (26.45, -4), (26.52, 0), (t1, 0)): k(p, t, rot=(a, 0, 0))
    di_saluran(); muka("MANEH", "neutral", t0); pegang_tutup(t0, 26.5); T = 27.25
    raih("MANEH", "L", (.05, .42, .36), t0); raih("MANEH", "L", (.05, .42, .36), 26.4); B0 = (-.72, .62, 0); taruh("PROP_kotak_alat", B0, 90); k("PROP_kotak_alat", t0, loc=B0, rot=(0, 0, 90)); k("PROP_kotak_alat", 26.95, loc=B0, rot=(0, 0, 90)); raih("MANEH", "R", (-.60, .60, .33), 26.9)
    BC.apply_pose("MANEH", "jongkok", F(26.85)); k("MANEH_Spine", t0, rot=(32, 0, 0)); k("MANEH_Spine", 26.85, rot=(22, 0, 0)); k("MANEH_Root", 26.95, loc=(-.20, .66, 0), rot=(0, 0, 0)); berjalan("MANEH", (-.24, .60, 0), (-.95, -1.35, 0), T, t1 + .05, 1.9, pegang="R")
    for q in ("Shoulder_R", "Elbow_R", "Shoulder_L", "Elbow_L"):   # lengan: IK sampai 26,95 lalu ayunan jalan (disalin ke daftar IK supaya tidak terhapus)
        o = ob(f"MANEH_{q}"); ks = {}; bpy.context.scene.frame_set(F(T))
        for i in range(F(T), KINI["n"] + 1, 4): bpy.context.scene.frame_set(i); ks[i] = o.rotation_euler.copy()
        IK.setdefault(o.name, {}).update({i: ayun12(q, i) for i in ks})
    IK["MANEH_Shoulder_R"][F(26.95)] = IK["MANEH_Shoulder_R"][F(26.9)]; tulis_ik(); bawa("PROP_kotak_alat", "MANEH", "R", (0, 0, -.33), 27.0, t1, 90)
    lampu("LGT_Isi", "AREA", (-1.8, -2.4, 3), (-.3, .2, .6), 130, DINGIN, 1.6); e = mata("MANEH", t0); kamera(35, (t0, (.75, -2.35, 2.45), (-.2, .45, .62), .42, .60), (26.9, (.9, -2.75, 2.70), (-.2, .45, .75), .42, .60), (t1, (1.15, -4.1, 3.2), (-.85, -1.1, .85), .38, .58), f=8)
def ayun12(q, f): t = (f - 1) / 60 + KINI["t0"]; s = math.sin(math.pi * 1.9 * (t - 27.25)); g = 1 if q.endswith("L") else -1; from mathutils import Euler; return Euler((R((4 if g < 0 else 16) * s * g), 0, 0) if "Shoulder" in q else (R(-4 if g < 0 else -18), 0, 0))
def tulis_ik():
    """Terapkan kunci IK sekarang (dipakai sebelum benda mengikuti tangan)."""
    for n, kf in IK.items():
        o = ob(n); o.animation_data_clear()
        for f in sorted(kf): o.rotation_euler = kf[f]; o.keyframe_insert("rotation_euler", frame=f)
def S13():
    t0, t1 = halaman("S13"); tokoh("CHR_Pelaku"); e = "Ember_Pivot"; b = .47; n = int((t1 - t0) / b) + 2
    for i in range(n): t = t0 + i * b; k(e, t, rot=(0, 11 * (-1) ** i, 0)); k("Ember_Gagang_Pivot", t, rot=(72, 0, 16 * (-1) ** i))
    lembut("LINEAR")
    for i in range(n):
        t = t0 + i * b
        if t + .30 < t1 + .3: k("Tetes_Pivot", t, loc=(-1.55, 1.545, .79), sc=.3); k("Tetes_Pivot", t + .12, loc=(-1.55, 1.545, .765), sc=(1.15, 1.15, 1.5)); k("Tetes_Pivot", t + .30, loc=(-1.55, 1.545, .24)); k("Tetes_Pivot", t + .31, loc=(-1.55, 1.545, -.3)); k("Tetes_Pivot", t + b - .01, loc=(-1.55, 1.545, -.3))
    lembut("BEZIER"); letak("PELAKU", (1.62, 2.72, .54), 0); sembunyi("Tangga_Rel", "Tangga_Tiang"); P = "PELAKU"
    for t, y, z in ((t0, 2.72, .54), (t0 + .3, 2.72, .54), (t0 + 1.0, 2.36, .36), (t0 + 1.25, 2.36, .36), (t0 + 1.95, 2.02, .18), (t0 + 2.15, 2.02, .18), (t1, 1.72, .0)): k(f"{P}_Root", t, loc=(1.62, y, z))
    for i, (a, bb) in enumerate(((t0 + .3, t0 + 1.0), (t0 + 1.25, t0 + 1.95), (t0 + 2.15, t1))):
        s, o = ("L", "R") if i % 2 == 0 else ("R", "L")
        for t, l, kn, ll, lk in ((a, 0, 0, 0, 0), ((a + bb) / 2, -30, 34, 10, 14), (bb, 0, 0, 0, 0)): k(f"{P}_Leg_{s}", t, rot=(l, 0, 0)); k(f"{P}_Knee_{s}", t, rot=(kn, 0, 0)); k(f"{P}_Leg_{o}", t, rot=(ll, 0, 0)); k(f"{P}_Knee_{o}", t, rot=(lk, 0, 0))
    lampu("LGT_Ember", "AREA", (-2.6, .3, 1.5), (-1.55, 1.5, .2), 10, DINGIN, .6); lampu("LGT_Sepatu", "SPOT", (.4, 1.2, 1.6), (1.62, 2.4, .3), 60, HANGAT, spot=40); ob("Tetes_Air").data.materials[0] = C.make_emit_mat("TL_TetesTerang", (.62, .80, 1), .9); kamera(65, (t0, (-3.42, 1.0, .36), (-1.55, 1.52, .20), .38, .37), f=5.6)
def S14():
    t0, t1 = halaman("S14", "pagi", 0, "jernih"); tokoh("CHR_maneh", "CHR_Atasan"); prop("kotak_alat"); taruh("PROP_kotak_alat", (.66, -.62, 0), 14); T = 32.95; p = "Saluran_Tutup_Pivot"; di_saluran(); muka("MANEH", "neutral", t0); letak("ATASAN", (-.20, 1.90, 0), 14, "idle"); muka("ATASAN", "neutral", t0)
    for t, a in ((t0, 0), (T - .15, 0), (T + .1, -6), (T + .9, -58), (t1, -64)): k(p, t, rot=(a, 0, 0))
    for t, s, h in ((t0, 38, 6), (T, 40, 2), (T + .9, 30, 8), (t1, 31, 14)): k("MANEH_Spine", t, rot=(s, 0, 0)); k("MANEH_Head", t, rot=(h, 0, 0))
    pegang_tutup(t0, t1); raih("MANEH", "L", (.05, .40, .36), t0); raih("MANEH", "L", (.05, .40, .36), t1)
    for t, h, s in ((t0, (6, 0, -14), 0), (T + .3, (10, 0, -20), 4), (t1, (18, 0, -22), 9)): k("ATASAN_Head", t, rot=h); k("ATASAN_Spine", t, rot=(s, 0, 0))
    kabut(); e = mata("MANEH", t0); kamera(50, (t0, (1.35, -2.75, 1.22), e, .36, .60), (t1, (1.15, -2.35, 1.18), mata("MANEH", t1), .36, .60), f=5.6)
def kabut(a=.10):
    for i, y in enumerate((1.9, 2.75)): o = C.plane(f"KabutPagi{i}", (0, y, 2.2), (9, 5), C.make_emit_mat(f"TL_KabutPagi{i}", (.55, .60, .66), 1, a), bpy.context.scene.collection, None, (R(90), 0, 0)); o.visible_shadow = False
def S15():
    t0, t1 = halaman("S15", "pagi", -64, "jernih"); tokoh("CHR_maneh"); di_saluran(loc=(-.1, .66, 0), Spine=(14, 0, 0), Head=(16, 0, 0)); muka("MANEH", "kaget", t0); m = "MANEH_"; h = "MANEH_Topi_Pivot"; z = ob(h).location.copy()
    for t, s, a in ((t0, 20, 10), (t0 + .16, 4, 6), (t0 + .32, 9, 14), (t1, 8, 14)): k(m + "Spine", t, rot=(s, 0, 0)); k(m + "Head", t, rot=(a, 0, 0))
    for t, d, r in ((t0, 0, 0), (t0 + .16, .055, -8), (t0 + .36, -.012, 7), (t0 + .75, -.014, 9), (t1, -.018, 11)): k(h, t, loc=z + V3((0, 0, d)), rot=(r, 0, 3 * r / 7))
    for t, x in ((t0, .12), (t0 + .2, .34), (t1, .32)): raih("MANEH", "L", (-.1 + x, .30, .78 if x > .2 else .5), t); raih("MANEH", "R", (-.1 - x, .30, .78 if x > .2 else .5), t)
    wajah("MANEH", (-.4, -.8, .2), 7, (.9, .94, 1), .6); e = mata("MANEH", t0 + .3); kamera(28, (t0, (-.07, -.42, .42), e, .50, .68), (t0 + .3, (-.08, -.28, .43), e, .50, .68), (t1, (-.08, -.24, .43), mata("MANEH", t1), .50, .68), f=8, goyang=.008)
def S16():
    t0, t1 = halaman("S16", "pagi", -118, "jernih"); tokoh("CHR_maneh"); prop("kotak_alat"); taruh("PROP_kotak_alat", (.60, -.66, 0), 12); letak("MANEH", (-.86, .02, 0), 90, "jongkok", Spine=(24, 0, 0), Head=(16, 0, 0)); muka("MANEH", "kaget", t0); raih("MANEH", "R", (-.42, -.18, .22), t0); raih("MANEH", "L", (-.42, .22, .22), t0)
    for t, h in ((t0, (16, 0, 0)), (37.3, (18, 0, 0)), (37.9, (6, 0, -34)), (38.8, (6, 0, -36)), (39.3, (16, 0, 0)), (t1, (16, 0, 0))): k("MANEH_Head", t, rot=h)
    g = "Alat_Gembok_Pivot"; [k(g, t, rot=(0, r, 0)) for t, r in ((t0, 0), (38.3, 0), (38.45, 14), (38.65, -10), (38.85, 5), (39.1, 0))]; j = "Saluran_AirJernih"; [k(j, t, rot=(0, 0, r)) for t, r in ((t0, 0), (t1, 25))]
    kamera(50, (t0, (.02, -.12, 2.35), (0, 0, -.1), .44, .62, None, (0, 1, 0)), (37.3, (.03, -.14, 2.55), (0, 0, -.1), .44, .62, None, (0, 1, 0)), (38.5, (.10, -.40, 4.0), (0, 0, -.1), .44, .62, None, (0, 1, 0)), (t1, (.10, -.41, 4.15), (0, 0, -.1), .44, .62, None, (0, 1, 0)), f=11)
def S17():
    t0, t1 = halaman("S17", "malam", -112, "keruh"); preset("malam", "pagi"); bpy.data.collections["GRP_BingkaiJendela"].hide_render = bpy.data.collections["GRP_BingkaiJendela"].hide_viewport = False; tokoh("CHR_Pelaku"); prop("ember", "senter"); g = t0 + .15, t0 + .95; langit((t0, PAGI), (g[0], PAGI), (g[1], MALAM), (t1, MALAM)); [energi(n, (t0, e), (g[0], e), (g[1], 0), (t1, 0)) for n, e in (("Pagi_Langit", 420), ("Pagi_Matahari", 1.1))]
    for n in ("Bulan", "LampuDinding_Cahaya", "Isi_Malam", "Lorong_Tumpah"): e = ob(n).data.energy; energi(n, (t0, 0), (g[0], 0), (g[1], e), (t1, e))
    P = "PELAKU"; letak(P, (-.72, .16, 0), 90, "jongkok", Spine=(26, 0, 0), Head=(10, 0, 0)); taruh("PROP_ember", (-.10, .66, 0)); taruh("PROP_senter", (-.34, -.44, .04)); arah2("PROP_senter", (.15, .15, .0)); tampil(P, g[0] + .35); [tampil(q, g[0] + .35) for q in ("PROP_ember", "PROP_senter")]; lampu("LGT_Senter", "SPOT", (-.30, -.40, .16), (.2, .3, 0), 26, (1, .92, .74), spot=70); energi("LGT_Senter", (t0, 0), (g[0] + .3, 0), (g[1], 26), (t1, 26)); u = t0
    while u < t1 + .1: w = .5 - .5 * math.cos((u - t0) * 4.2); a, b = V3((-.24, .06, .16)), V3((-.22, .52, .40)); raih(P, "L", a.lerp(b, w) + V3((0, 0, .12 * math.sin(math.pi * w))), u); k(f"{P}_Spine", u, rot=(30 - 6 * w, 0, 16 * w)); u += .12
    raih(P, "R", (-.32, -.12, .16), t0); raih(P, "R", (-.32, -.12, .16), t1); c = kamera(28, (t0, (.55, 2.55, 4.7), (-.55, .20, .45), .54, .56), f=11); bpy.context.view_layer.update(); m = c.matrix_world; q = m.to_3x3(); ob("BingkaiJendela_Root").matrix_world = Matrix.Translation(m @ V3((0, 0, -.8))) @ Matrix((q.col[0], -q.col[2], q.col[1])).transposed().to_4x4()
def tampil(P, t):
    for o in [o for o in bpy.data.objects if (o.name.startswith(P + "_") or o.name == P or anak(o, P)) and o.type in ("MESH", "LIGHT") and not o.hide_render]: ada(o, KINI["t0"], False); ada(o, t, True)
def anak(o, n):
    while o.parent:
        o = o.parent
        if o.name == n: return True
    return False
def S18():
    t0, t1 = mulai("S18", "potongan_pipa"); preset("belah"); hilang("GRP_SumurPenuh"); tokoh("CHR_maneh"); prop("senter"); letak("MANEH", (5.72, .0, 0), 62, "idle", Head=(8, 0, 10)); muka("MANEH", "neutral", t0); T = t0 + 1.35; muka("MANEH", "marah", T + .12); M_ = V3((6.49, .78, 1.28)); s = V3((5.98, -.12, 1.02)); raih("MANEH", "R", s, t0); raih("MANEH", "R", s, t1); sembunyi("Senter_Cahaya"); ob("Belah_Senter").data.spot_size = R(27); ob("Belah_Senter").location = s + V3((.12, .16, .03)); ob("Belah_Senter").data.energy = 70; o = ob("PROP_senter"); o.rotation_mode = "XYZ"
    for t, q in ((t0, (5.75, .98, .70)), (t0 + .55, (6.0, 1.0, 1.75)), (T, tl(M_)), (t1, tl(M_ + V3((.0, 0, -.02))))):
        o.location = s + V3((.03, .02, .02)); o.rotation_euler = (V3(q) - o.location).to_track_quat("-Y", "Z").to_euler("XYZ"); o.keyframe_insert("rotation_euler", frame=F(t)); o.keyframe_insert("location", frame=F(t)); b = ob("Belah_Senter"); b.rotation_euler = (V3(q) - b.location).to_track_quat("-Z", "Y").to_euler("XYZ", b.rotation_euler); b.keyframe_insert("rotation_euler", frame=F(t))
    for t, h in ((t0, (14, 0, 14)), (t0 + .55, (-8, 0, 16)), (T, (0, 0, 20)), (t1, (2, 0, 22))): k("MANEH_Head", t, rot=h)
    wajah("MANEH", (.35, -.75, .1), 7, (1, .88, .68), .5); e = mata("MANEH", T); kamera(40, (t0, (6.18, -2.25, 1.32), e, .36, .66), (T, (6.22, -2.25, 1.32), e, .26, .66), (t1, (6.22, -2.2, 1.32), e, .26, .66), f=5.6)


# ------------------------------------------------------------------ S19-S37 di build_shots_b.py
SEMUA = [f"S{i:02d}" for i in range(1, 38)]
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if any(int(s[1:]) > 18 for s in a or SEMUA): import build_shots_b as B; globals().update({s: getattr(B, s) for s in SEMUA[18:]})
    for s in a or SEMUA: globals()[s](); simpan()
