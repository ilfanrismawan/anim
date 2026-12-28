"""42 scene shot dukun-as -> scenes/shot_Sxx.blend. blender -b --factory-startup -P scripts/build_shots.py -- S01 S02 ... (kosong = semua)"""
import random, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from shot_dasar import *  # noqa: F401,F403
MALAM, SORE = (.010, .014, .028), (.30, .17, .13)
hal = lambda u: u * u * (3 - 2 * u)


def langit(bawah, atas, kuat=1.0):
    """Langit gradasi (cakrawala -> atas) pengganti warna datar."""
    nt = bpy.context.scene.world.node_tree; bg = next(q for q in nt.nodes if q.type == "BACKGROUND"); tc, sp, rp = (nt.nodes.new(f"ShaderNode{x}") for x in ("TexCoord", "SeparateXYZ", "ValToRGB")); rp.color_ramp.elements[0].color = (*bawah, 1); rp.color_ramp.elements[1].color = (*atas, 1); rp.color_ramp.elements[1].position = .55
    nt.links.new(tc.outputs["Generated"], sp.inputs[0]); nt.links.new(sp.outputs[2], rp.inputs[0]); nt.links.new(rp.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = kuat
def tanpa_bayangan(*kata):
    """Kabel dan daun tebu tidak menjatuhkan bayangan: belang di wajah hilang dan render lebih cepat."""
    n = 0
    for o in bpy.data.objects:
        if o.type in ("MESH", "CURVE") and any(q in o.name for q in kata): o.visible_shadow = False; n += 1
    print("@@ tanpa bayangan", n)


def becak(s, y=-3.0, penumpang=False, laju=0.0):
    """Jalan desa sore; maneh di sadel (penumpang di gandengan). laju m/dtk ke +Y: roda, pedal, dan kaki ikut berputar."""
    t0, t1 = mulai(s, "jalan_desa"); preset("sore"); langit((.62, .30, .13), (.13, .15, .27)); tanpa_bayangan("Tebu", "Kabel", "Tiang"); tokoh("CHR_maneh", *(["CHR_Penumpang"] if penumpang else [])); ambil("VEH_becak", "VEH_becak"); sembunyi("Becak_Atap", "Becak_Kanvas", "Becak_Rusuk", "Becak_ListAtap")
    b = ob("VEH_becak"); b.rotation_euler.z = R(180); b.location = (-.2, y, 0)
    for n, a in (("MANEH", "Pengayuh"), ("PENUMPANG", "Penumpang"))[:2 if penumpang else 1]: r = ob(f"{n}_Root"); r.parent = ob(f"ANCHOR_{a}"); r.location = (0, 0, 0); r.rotation_euler = (0, 0, 0)
    pose("MANEH", "kayuh", t0)
    if penumpang: pose("PENUMPANG", "sit", t0)
    if laju:
        lembut("LINEAR"); T = t1 - t0 + .1; k(b, t0, loc=(-.2, y, 0)); k(b, t1, loc=(-.2, y + laju * (t1 - t0), 0))
        for n, r in (("RodaBelakang", .33), ("RodaDepan", .33), ("RodaSamping", .30)): k(f"Becak_{n}_Pivot", t0, rot=(0, 0, 0)); k(f"Becak_{n}_Pivot", t1, rot=(math.degrees(laju * (t1 - t0) / r), 0, 0))
        put = 330 * laju / 1.6; k("Becak_Pedal_Pivot", t0, rot=(0, 0, 0)); k("Becak_Pedal_Pivot", t1, rot=(put * (t1 - t0), 0, 0)); t = t0
        while t < t1 + .05:
            for sisi, x in (("L", 1), ("R", -1)): bpy.context.scene.frame_set(F(t)); q = ob(f"Becak_InjakPedal{x}").matrix_world.translation; kaki("MANEH", sisi, q + V3((0, 0, .03)), t)
            t += .06
        lembut("BEZIER")
    return t0, t1


def selebaran(rz=-127, tegak=78):
    ambil("PROP_dukunas", "PROP_laporan"); sembunyi("Laporan1", "Laporan2"); o = ob("Laporan0"); o.location = (0, 0, 0); o.rotation_euler = (0, 0, 0); ob("PROP_laporan").scale = (1.3,) * 3; return "PROP_laporan"


def wajah(P, jenis):
    """Mulut melengkung (senyum / sedih) pengganti mulut datar pada ekspresi neutral; sedih juga menaikkan ujung dalam alis."""
    m = ob(f"{P}_Mouth"); bahan, h, col = m.data.materials[0], m.parent, m.users_collection[0]; bpy.data.objects.remove(m); sd = jenis == "sedih"; z = .108 if sd else .150
    o = BC.half_torus(f"{P}_Mouth", (0, BC.head_surface_y(0, .125, .002), z), .032, .0062, bahan, h, col, sd, .62); o.scale = (1, .62, 1); BC.tag(o, P, "neutral")
    if sd:
        for q, g in (("L", 1), ("R", -1)): ob(f"{P}_Brow_{q}").rotation_euler.y = R(90 + 17 * g)
def jubah(duduk=False):
    """Baju longgar dukun: satu garis luar dari leher ke lutut dan lengan lebar, supaya sendi boneka tidak terlihat."""
    b, c = bpy.data.materials["DA_SiluetBaju"], bpy.data.collections["CHR_Dukun"]; sembunyi("DUKUN_CollarFlap", "DUKUN_Button", "DUKUN_Collar", "DUKUN_WristCuff")
    prof = [(.085, .455), (.150, .432), (.225, .398), (.272, .345), (.278, .27), (.262, .15), (.258, .02)] + ([] if duduk else [(.268, -.16), (.285, -.36), (.280, -.37)])
    C.lathe("DUKUN_Jubah", prof, b, ob("DUKUN_Spine"), c, 48, .66, .012, 2)
    for q, g in (("L", 1), ("R", -1)):
        C.lathe(f"DUKUN_LenganAtas_{q}", [(.02, .075), (.066, .055), (.080, 0), (.080, -.12), (.084, -.25)], b, ob(f"DUKUN_Shoulder_{q}"), c, 32, 1, .008, 2).location.x = g * .008; C.lathe(f"DUKUN_LenganBawah_{q}", [(.05, .07), (.082, .03), (.086, -.06), (.100, -.175), (.094, -.180)], b, ob(f"DUKUN_Elbow_{q}"), c, 32, 1, .008, 2)
def berjalan(P, a, b, t0, t1, ritme=1.75, ayun=21, mulai_fase=0.0):
    """Tokoh melangkah dari a ke b dengan muka searah jalan; ritme = langkah per detik."""
    a, b = V3(a), V3(b); d = b - a; r = ob(f"{P}_Root"); rz = math.degrees(math.atan2(d.x, -d.y)); lembut("LINEAR"); k(r, t0, loc=a, rot=(0, 0, rz)); k(r, t1, loc=b, rot=(0, 0, rz)); lembut("BEZIER"); BC.apply_pose(P, "idle"); n = max(4, round((t1 - t0) * ritme * 4))
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n; f = mulai_fase + math.pi * ritme * (t - t0); q = math.sin(f)
        for s, g in (("L", 1), ("R", -1)): k(f"{P}_Leg_{s}", t, rot=(-ayun * q * g, 0, 0)); k(f"{P}_Knee_{s}", t, rot=(6 + 30 * max(0, math.cos(f) * g), 0, 0)); k(f"{P}_Shoulder_{s}", t, rot=(16 * q * g, 0, 0)); k(f"{P}_Elbow_{s}", t, rot=(-18, 0, 0))
        k(f"{P}_Spine", t, rot=(3, 0, 4 * q)); k(f"{P}_Pelvis", t, loc=(0, 0, .712 - .012 * abs(q)))
def salin(P, loc, rz, warna=None, goyang=0.0):
    """Salinan diam tokoh P (pose saat ini) untuk mengisi antrean; warna = baju lain."""
    bpy.context.view_layer.update(); r = ob(f"{P}_Root"); inv = r.matrix_world.inverted(); e = bpy.data.objects.new(f"SALIN_{P}", None); bpy.context.scene.collection.objects.link(e); e.location = loc; e.rotation_euler = (0, 0, R(rz)); e.scale = r.scale; mt = {}
    for o in [o for o in bpy.data.objects if o.name.startswith(P + "_") and o.type == "MESH" and not o.hide_render]:
        q = o.copy(); q.animation_data_clear(); bpy.context.scene.collection.objects.link(q); q.parent = e; q.matrix_parent_inverse = Matrix(); q.matrix_basis = Matrix.Diagonal((*[1 / v for v in r.scale], 1)) @ Matrix.Diagonal((*r.scale, 1)) @ inv @ o.matrix_world
        if warna and "Shirt" in q.data.materials[0].name:
            q.data = q.data.copy(); m0 = q.data.materials[0]
            if m0.name not in mt: m = mt[m0.name] = m0.copy(); BSDF(m).inputs["Base Color"].default_value = (*[v * (.75 if "Shirt2" in m0.name else 1) for v in warna], 1); [m.node_tree.links.remove(l) for l in list(m.node_tree.links) if l.to_socket == BSDF(m).inputs["Base Color"]]
            q.data.materials[0] = mt[m0.name]
    if goyang:
        for i in range(4): k(e, KINI["t0"] + i * .9, rot=(goyang * math.sin(i * 2 + loc[0] * 3), 0, rz + goyang * 2 * math.sin(i * 1.7 + loc[0])))
    return e
def BSDF(m): return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
def kuningkan(o, f):
    """Kertas lebih tua: warna gambar dikali f."""
    m = o.data.materials[0].copy(); o.data.materials[0] = m; nt = m.node_tree; b = BSDF(m).inputs["Base Color"]; l = b.links[0]; x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; x.inputs[7].default_value = (*f, 1); a = l.from_socket; nt.links.new(a, x.inputs[6]); nt.links.new(x.outputs[2], b)
def alas(z=0.0, jenis="kayu"):
    m = PP.kayu() if jenis == "kayu" else C.make_surface_mat("DA_TanahDekat", (.27, .165, .10), .95, "plaster", scale=3); return C.box("Alas", (0, 0, z - .03), (4, 4, .06), m, bpy.context.scene.collection, None, 0)
def tangan_polisi(h="PROP_tangan_polisi"):
    ambil("PROP_dukunas", h); C.capsule("TPolisi_LenganPanjang", (0, -.52, 0), (R(90), 0, 0), .052, .95, ob("TPolisi_Lengan").data.materials[0], ob(h), bpy.context.scene.collection); return h
def hilang(*nama):
    for n in nama: bpy.data.collections[n].hide_render = bpy.data.collections[n].hide_viewport = True
def polisi(*xs):
    """Posisikan tokoh: (P, lokasi, rz, pose)."""
    for P, loc, rz, ps in xs: r = ob(f"{P}_Root"); r.location = loc; r.rotation_euler.z = R(rz); pose(P, ps, KINI["t0"])
def tembok_depan(): C.box("Tembok_Depan", (0, -2.45, 1.4), (5.4, .08, 2.8), C.make_clay_mat("DA_TembokDepan", (.40, .42, .33), .92, 0), bpy.context.scene.collection, None, 0)
def pintu_terang(kuat=.34, x=5.78, lebar=1.05):
    ob("RumahDukun_Pintu_Pivot").rotation_euler.z += R(100); C.plane("Cahaya_Dalam", (x, 7.0, 1.45), (lebar, 2.1), C.make_emit_mat("DA_CahayaDalam", (.95, .40, .13), kuat), bpy.context.scene.collection).rotation_euler = (R(90), 0, R(-90))

def jari(P, sisi):
    """Telunjuk lurus di ujung tangan (menunjuk / jari di depan mulut)."""
    e = ob(f"{P}_Elbow_{sisi}"); return C.capsule(f"{P}_Telunjuk", (0, -.012, -.292), (0, 0, 0), .0165, .10, ob(f"{P}_Hand_{sisi}").data.materials[0], e, e.users_collection[0])
def arah(o, t, ke): o = ob(o); o.rotation_mode = "XYZ"; o.rotation_euler = (V3(ke) - o.location).to_track_quat("-Z", "Y").to_euler("XYZ", o.rotation_euler); o.keyframe_insert("rotation_euler", frame=F(t))
def bersihkan_depan(y=3.2, x=3.2):
    for o in bpy.data.objects:
        if "Tebu" in o.name and o.type == "MESH" and o.matrix_world.translation.y < y and abs(o.matrix_world.translation.x) < x: o.hide_render = o.hide_viewport = True
def latar_selatan():
    """Isi cakrawala arah -Y (set aslinya hanya rapi ke arah +Y): pohon dan kebun tebu."""
    sc = bpy.context.scene.collection; rnd = random.Random(6); t = [o for o in bpy.data.objects if "Tebu" in o.name and o.type == "MESH"][:40]
    for i, (x, y, z) in enumerate(((-9.5, -20, 1.0), (-4.6, -25, .9), (5.4, -22, 1.05), (10.5, -17, .9), (3.6, -31, 1.1))):
        a = ob(f"Batang{i}").location.copy()
        for o in [ob(f"Batang{i}")] + [ob(f"Tajuk{i}{k}") for k in range(6)]: q = o.copy(); sc.objects.link(q); d = o.location - a; q.location = (x + d.x, y + d.y, o.location.z * z)
    n = 0
    for x in (-10.5, -9.2, -8, -6.8, -5.6, -4.4, -3.3, 3.3, 4.4, 5.6, 6.8, 8, 9.2, 10.5):
        for y in ((-15.5, -14.6, -13.7, -12.8, -11.9, -11, -10.1) if abs(x) < 5 else (-14.6, -13.7)): q = t[n % 40].copy(); q.animation_data_clear(); sc.objects.link(q); q.location = (x + rnd.uniform(-.2, .2), y + rnd.uniform(-.2, .2), 0); n += 1
MATI = (2, 7, 11)   # benang yang tidak tersambung ("kebanyakan", bukan semua)
def benang_menyala():
    b = BSDF(ob("Benang0").data.materials[0]); b.inputs["Base Color"].default_value = (.80, .02, .015, 1); b.inputs["Emission Color"].default_value = (.9, .02, .01, 1); b.inputs["Emission Strength"].default_value = .35



FLY = (-.36, -2.82, 1.20)  # posisi selebaran di depan dada maneh


def S01():
    t0, t1 = becak("S01"); p = selebaran()
    pose("MANEH", "kayuh", t0, Spine=(6, 0, 0), Head=(16, 0, 14)); pose("MANEH", "kayuh", t0 + .5, Spine=(6, 0, 0), Head=(16, 0, 16)); pose("MANEH", "kayuh", t0 + 1.0, Spine=(3, 0, 6), Head=(10, 0, 52)); pose("MANEH", "kayuh", t1, Spine=(3, 0, 6), Head=(12, 0, 55)); muka("MANEH", "kaget", t0)
    k(p, t0, loc=FLY, rot=(76, 0, -127)); k(p, t1, loc=V3(FLY) - V3((0, 0, .03)), rot=(72, 0, -127)); ikut("MANEH", "R", p, (.09, -.10, -.015), t0, t1)
    kamera(38, (t0, (-2.20, -1.62, 1.62), mata("MANEH", t0), .34, .72), (t1, (-2.05, -1.76, 1.60), mata("MANEH", t1), .34, .72), f=5.6)


def S02():
    t0, t1 = becak("S02", -5.2, True, 1.5); n = 14
    pose("PENUMPANG", "sit", t0, Head=(0, 0, -8)); pose("PENUMPANG", "sit", t0 + 1.0, Spine=(2, 0, 0), Head=(0, 0, -20)); pose("PENUMPANG", "sit", t0 + 1.9, Spine=(4, -9, -14), Head=(4, 0, -40)); pose("PENUMPANG", "sit", t1, Spine=(4, -10, -16), Head=(4, 0, -44))
    for t, h in ((t0, 0), (t0 + 1.5, 4), (t0 + 2.2, 34), (t1, 38)): k("MANEH_Head", t, rot=(4, 0, h))
    K = []
    for i in range(n + 1): t = t0 + (t1 - t0) * i / n; bpy.context.scene.frame_set(F(t)); P = ob("PENUMPANG_Spine").matrix_world @ V3((0, 0, .36)); K.append((t, (P.x - 1.75 + .25 * i / n, P.y - 1.75, 1.72), tuple(P), .36, .58))
    lembut("LINEAR"); kamera(45, *K, f=4); bpy.context.scene.camera.data.clip_start = .8  # tiang listrik dan tebu di jalur kamera


def S03():
    t0, t1 = becak("S03", -2.0, True); ob("PENUMPANG_Root").location = (-.24, 0, .24); pose("PENUMPANG", "sit", t0, Spine=(6, -12, -20)); pose("PENUMPANG", "sit", t1, Spine=(6, -13, -20)); sembunyi("PENUMPANG_Head", "PENUMPANG_Hair", "PENUMPANG_Rambut", "PENUMPANG_Ear", "PENUMPANG_Side")
    for t, x, z in ((t0, 6, 22), (t0 + .7, 8, 26), (t0 + 1.4, 4, 18), (t1, 2, 8)): k("MANEH_Head", t, rot=(x, 4, z))
    muka("MANEH", "neutral", t0); muka("MANEH", "kaget", t0 + 1.35); e = mata("MANEH", t0)
    for t, d in ((t0, .02), (t0 + .5, .0), (t1, .01)): raih("PENUMPANG", "R", e + V3((-.27, .02 + d, -.10)), t)
    kamera(80, (t0, (e.x - 1.15, e.y + 1.75, 1.66), e, .38, .67), (t1, (e.x - 1.00, e.y + 1.50, 1.66), mata("MANEH", t1), .38, .67), f=2.8)


def S04():
    t0, t1 = becak("S04"); p = selebaran(); j = t0 + .12
    pose("MANEH", "kayuh", t0, Spine=(3, 0, 6), Head=(12, 0, 50)); pose("MANEH", "kayuh", j + .16, Spine=(-16, 0, -4), Head=(-12, 0, 40)); pose("MANEH", "kayuh", j + .5, Spine=(-8, 0, -2), Head=(-4, 0, 42)); pose("MANEH", "kayuh", t1, Spine=(-10, 0, -2), Head=(-4, 0, 38)); muka("MANEH", "kaget", t0)
    z = ob("MANEH_Pelvis"); [k(z, j + d, loc=(0, 0, .92 + h)) for d, h in ((0, 0), (.13, .10), (.32, 0))]
    F0 = V3(FLY); ob(p).rotation_mode = "XYZ"
    for t, d, r in ((t0, (0, 0, 0), (72, 0, -127)), (j + .05, (0, 0, .02), (72, 0, -127)), (j + .22, (-.34, -.06, .08), (86, 14, -118)), (j + .5, (-.56, -.18, .44), (100, 25, -110)), (j + .95, (-.60, -.24, .54), (60, -30, -140)), (j + 1.5, (-.66, -.32, .30), (95, 24, -118)), (t1, (-.72, -.42, .02), (50, -18, -130))): k(p, t, loc=F0 + V3(d), rot=r)
    ikut("MANEH", "R", p, (.09, -.10, -.015), t0, j)
    for t in (j + .22, t1): raih("MANEH", "R", (-.02, -2.72, 1.55), t); raih("MANEH", "L", (-.60, -2.80, 1.28), t)
    e = mata("MANEH", j + .5); kamera(30, (t0, (-1.95, -1.15, .95), e, .36, .70), (t1, (-1.88, -1.22, .95), e, .36, .70), f=5.6, goyang=.006)


def S10():
    t0, t1 = becak("S10", -5.6, False, 1.7); wajah("MANEH", "senyum"); muka("MANEH", "neutral", t0); K = []; n = 24
    for i in range(3 * 4 + 1): t = t0 + (t1 - t0) * i / 12; k("MANEH_Spine", t, rot=(10, 2.5 * math.sin(i * 1.55), 0)); k("MANEH_Head", t, rot=(-4, -2 * math.sin(i * 1.55), -8))
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n; u = hal(max(0, min(1, (t - t0 - .45) / 1.25))); m = mata("MANEH", t); y = ob("VEH_becak").location.y; a = V3((-.2, y + .10, .52)); T = a.lerp(m, u); K.append((t, (1.02 + .58 * u, y + 1.05 + .70 * u, .40 + .80 * u), tuple(T), .42 - .06 * u, .52 + .15 * u))
    lembut("LINEAR"); kamera(38, *K, f=4)


def S22():
    t0, t1 = mulai("S22", "jalan_desa"); preset("malam"); dunia(MALAM); [setattr(o, "hide_render", True) for o in bpy.data.objects if "Tebu" in o.name]; tokoh("CHR_Dukun", "CHR_Polisi1"); jubah(); D, P = ob("DUKUN_Root"), ob("POLISI1_Root"); D.location = (5.45, 7.0, .36); D.rotation_euler.z = R(-90); P.location = (4.25, 7.74, .36); P.rotation_euler.z = R(76); ob("RumahDukun_Pintu_Pivot").rotation_euler.z += R(100)
    for t, x, z in ((t0, 2, 4), (51.0, 5, 6), (51.6, 1, 6), (52.4, 5, 10), (t1, 2, 8)): pose("DUKUN", "idle", t, Head=(x, 0, z))
    for t, d in ((t0, (-.16, .26, .85)), (50.9, (-.16, .26, .85)), (51.5, (-.36, .20, 1.16)), (52.6, (-.37, .16, 1.19)), (t1, (-.30, .22, 1.05))): raih("DUKUN", "R", D.location + V3(d), t)
    for t, x in ((t0, 0), (51.8, 3), (t1, 0)): pose("POLISI1", "idle", t, Head=(x, 0, 0))
    C.plane("Cahaya_Dalam", (5.78, 7.0, 1.45), (1.05, 2.1), C.make_emit_mat("DA_CahayaDalam", (.95, .40, .13), .34), bpy.context.scene.collection).rotation_euler = (R(90), 0, R(-90)); lampu("LGT_Tepi22", "AREA", (5.72, 6.45, 2.2), (5.4, 7.0, 1.5), 9, (1, .58, .28), .3); e = D.location + V3((-.1, 0, 1.50))
    kamera(50, (t0, (3.05, 7.62, 1.98), e, .63, .67), (t1, (3.13, 7.60, 1.97), e, .63, .67), f=4)


def S27():
    t0, t1 = mulai("S27", "kantor_polisi"); preset("malam"); mati = (2, 7, 11); j = [i for i in range(12) if i not in mati]; random.Random(3).shuffle(j); a = 66.35; akhir = 69.0
    for i in range(12):
        o = ob(f"Benang{i}_Pivot")
        if i in mati: k(o, t0, sc=(1, 1, .0001)); ada(f"Benang{i}", t0, False); continue
        s = a + (akhir - .7 - a) * j.index(i) / 8; k(o, t0, sc=(1, 1, .0001)); k(o, s, sc=(1, 1, .0001)); k(o, s + .7, sc=(1, 1, 1)); ada(f"Benang{i}", t0, False); ada(f"Benang{i}", s, True)
    b = next(n for n in ob("Benang0").data.materials[0].node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (.80, .02, .015, 1); b.inputs["Emission Color"].default_value = (.9, .02, .01, 1); b.inputs["Emission Strength"].default_value = .35
    c = pos("Benang_Rumah_Root"); r = ob("Benang_Rumah_Root"); k(r, akhir - .1, sc=1); k(r, akhir + .08, sc=1.18); k(r, akhir + .3, sc=1.08); lampu("LGT_Rumah27", "SPOT", (c.x, .9, 2.5), tuple(c), 0, (1, .80, .52), spot=16); energi("LGT_Rumah27", (t0, 0), (akhir - .3, 0), (akhir + .15, 34))
    kamera(35, (t0, (-1.75, -.95, 1.45), c, .54, .62), (t1, (-1.09, .05, 1.62), c, .50, .62), f=5.6)


def S29():
    t0, t1 = mulai("S29", "rumah_dukun"); preset("geledah"); [k(f"Lemari_Pintu{s}_Pivot", t, rot=(0, 0, q)) for s, a in (("L", -108), ("R", 108)) for t, q in ((t0, a * .55), (t0 + .75, a))]
    T = "Peti_Tutup_Pivot"; b = t0 + .85; k(T, t0, rot=(0, 0, 0)); k(T, b, rot=(0, 0, 0)); k(T, b + 1.0, rot=(-88, 0, 0)); p = pos("PetiBukti") + V3((0, 0, .20))
    lampu("LGT_Senter29", "SPOT", (-1.0, .55, 1.95), tuple(p), 0, (1, .90, .72), spot=30); energi("LGT_Senter29", (t0, 44), (b, 44), (b + .9, 70)); o = ob("LGT_Senter29"); w = o.rotation_euler.copy(); k(o, t0, rot=[math.degrees(v) + d for v, d in zip(w, (6, 0, 9))]); k(o, b + .5, rot=[math.degrees(v) for v in w])
    ambil("PROP_dukunas", "PROP_tangan_polisi"); h = "PROP_tangan_polisi"; q = pos("PetiBukti") + V3((.25, .22, .30)); sr = bpy.data.materials["Clay_SeragamPanjang"] if "Clay_SeragamPanjang" in bpy.data.materials else ob("TPolisi_Lengan").data.materials[0]; C.capsule("TPolisi_LenganPanjang", (0, -.52, 0), (R(90), 0, 0), .052, .95, sr, ob(h), bpy.context.scene.collection)
    bibir = lambda a: q + V3((0, -.50 * math.cos(R(a)), .50 * math.sin(R(a))))
    k(h, t0, loc=q + V3((.10, -.95, .10)), rot=(-10, 0, 8)); k(h, b - .08, loc=bibir(0) + V3((0, -.09, -.01)), rot=(-4, 0, 6))
    for i in range(11): u = i / 10; a = 88 * hal(u); k(h, b + u, loc=bibir(a) + V3((.02 * u, -.09, -.03 * u)), rot=(-6 + 30 * u, 0, 14 + 10 * u))
    k(h, b + 1.45, loc=q + V3((.42, -.75, .40)), rot=(20, 0, 20)); k(h, b + 1.7, loc=q + V3((.7, -1.2, .3)), rot=(10, 0, 30))
    kamera(42, (t0, (-1.20, .30, 1.75), p, .47, .58), (t1, (-1.36, .72, 1.86), p, .46, .60), f=5.6)


def S33():
    t0, t1 = mulai("S33", "ladang_tebu"); preset("lilin"); dunia(MALAM); tanpa_bayangan("Tebu")
    for n in ("GRP_LadangUtuh", "GRP_LadangGalian"): bpy.data.collections[n].hide_render = bpy.data.collections[n].hide_viewport = True
    api = [o for o in bpy.data.objects if o.name.startswith("L42_") and "Api" in o.name]; assert len(api) == 42; nyala = lambda q: 80.62 + .95 * (q.y - 3.5) / 5.5
    for o in api: s = nyala(o.location) + random.Random(o.name).uniform(-.05, .05); ada(o, t0, False); ada(o, s, True); z = o.scale.copy(); [k(o, s + d, sc=(z.x * f, z.y * f, z.z * g)) for d, f, g in ((0, .3, .2), (.14, 1.15, 1.3), (.30, 1, 1), (.62, .95, 1.12), (.94, 1.03, .94), (1.3, 1, 1.06))]
    for o in [o for o in bpy.data.objects if o.name.startswith("L42_Cahaya")]: s = nyala(o.location); energi(o.name, (t0, 0), (s, 0), (s + .2, 17), (t1, 15))
    energi("Isi_Lilin", (t0, 14), (81.6, 85)); T = (0, 5.0, .45)
    for o in bpy.data.objects:   # batang tebu yang berdiri di jalur mundur kamera
        if "Tebu" in o.name and o.matrix_world.translation.y < 3.2 and abs(o.matrix_world.translation.x) < 3.2: o.hide_render = o.hide_viewport = True
    kamera(29, (t0, (.30, 2.7, .85), (0, 4.9, .35), .46, .54), (t1, (-.12, -1.75, 2.75), (-.1, 6.0, .35), .48, .56), f=8)


def S36():
    t0, t1 = mulai("S36", None, (.004, .005, .010)); ambil("PROP_dukunas", "PROP_hp", "PROP_tangan_maneh"); ob("PROP_hp").location = (0, .6, 1.15); h = ob("PROP_tangan_maneh"); h.location = (.030, .650, 1.085); h.rotation_euler = (R(90), 0, R(180)); PP.P.pose_tangan("TManeh", "buka")
    layar("HP_Layar", (t0, "hp_chat_1"), (t0 + .10, "hp_chat_2")); lampu("LGT_HP", "AREA", (0, .3, 1.4), (0, .6, 1.2), .6, (.6, .75, 1), .2); lampu("LGT_Tepi", "AREA", (-.5, .9, 1.4), (0, .62, 1.2), 3, (.35, .5, 1), .3)
    kamera(100, (t0, (0, .14, 1.241), (0, .5954, 1.241), .5, .62), (t1, (0, .165, 1.236), (0, .5954, 1.236), .5, .62), f=8)


def S05():
    t0, t1 = mulai("S05", None); ambil("PROP_dukunas", "PROP_laporan"); alas(0, "tanah"); lampu("LGT_Sore5", "AREA", (-.9, .8, 1.3), (0, 0, 0), 30, (1, .66, .42), .5); lampu("LGT_Isi5", "AREA", (.9, -.6, 1.6), (0, 0, 0), 8, (.55, .62, 1), 1.2)
    asal = [ob(f"Laporan{i}") for i in range(3)]; tua = ((.80, .66, .42), (.70, .54, .32), (.62, .47, .27))
    for i, (x, y, rz) in enumerate(((-.17, .10, 13), (.17, -.05, -11), (-.10, -.20, -7), (.13, .27, 9), (-.21, .38, -16), (.24, -.33, 17), (-.25, -.44, 9), (.02, -.50, -5))): q = asal[(i + 1) % 3].copy(); q.data = q.data.copy(); bpy.context.scene.collection.objects.link(q); q.parent = None; q.location = (x, y, .002 + .0035 * i); q.rotation_euler = (0, 0, R(rz)); kuningkan(q, tua[i % 3])
    sembunyi("Laporan1", "Laporan2"); o = ob("Laporan0"); o.parent = None; j = t0 + .62
    for t, l, r in ((t0, (-.10, .10, .62), (26, -20, 28)), (t0 + .26, (.07, .04, .34), (-20, 22, -4)), (t0 + .46, (-.03, .01, .12), (12, -10, 8)), (j, (0, 0, .036), (0, 0, -4)), (t1, (0, 0, .036), (0, 0, -4))): k(o, t, loc=l, rot=r)
    kamera(85, (t0, (0, -.05, 1.75), (0, .02, 0), .46, .60, None, (0, 1, 0)), (j + .1, (0, -.05, 1.80), (0, .02, 0), .46, .60, None, (0, 1, 0)), (t1, (0, -.05, 2.60), (0, .02, 0), .46, .60, None, (0, 1, 0)), f=8)


def S06():
    t0, t1 = mulai("S06", None, (.010, .014, .030)); ambil("PROP_dukunas", "PROP_kalender_tahun"); r = ob("PROP_kalender_tahun"); r.location = (0, 0, 1.0); sc = bpy.context.scene.collection
    lampu("LGT_Kal", "AREA", (-.5, -1.1, 1.75), (0, 0, 1.2), 7, (1, .80, .58), .35); lampu("LGT_KalTepi", "AREA", (.7, .5, 1.7), (0, 0, 1.2), 5, (.45, .58, 1), .3); s = t0 + .22; jarak = (14.36 - s - .1) / 11
    dn, at = C.make_clay_mat("DA_RumahJauh", (.10, .085, .10), .9, 0), C.make_clay_mat("DA_AtapJauh", (.05, .045, .06), .9, 0); C.box("Bukit", (0, 9.6, -.4), (9, 6, .3), C.make_clay_mat("DA_Bukit", (.04, .06, .05), .95, 0), sc, None, 0, (R(12), 0, 0))
    for i in range(11):
        g = -1 if i % 2 else 1; x = g * (.98 + .10 * ((i * 7) % 3 - 1)); y = 6.0 + .16 * i; z = .42 + .235 * i; w = .50; C.box(f"RmhJauh{i}", (x, y, z), (w, .4, .34), dn, sc, None, .01); C.mesh(f"AtapJauh{i}", [(x - .32, y - .26, z + .17), (x + .32, y - .26, z + .17), (x + .32, y + .26, z + .17), (x - .32, y + .26, z + .17), (x - .3, y, z + .37), (x + .3, y, z + .37)], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)], at, sc)
        for q in (-.12, .12): e = C.box(f"JendelaJauh{i}{q}", (x + q, y - .21, z), (.13, .02, .16), C.make_emit_mat("DA_JendelaJauh", (1, .55, .20), 3.2), sc, None, 0); ada(e, t0, True); ada(e, s + i * jarak + .10, False)
        p = f"KalTahun_{1986 + i}_Pivot"; q0 = ob(p).location.copy(); a = s + i * jarak; k(p, t0, loc=q0, rot=(0, 0, 0)); k(p, a, loc=q0, rot=(0, 0, 0)); k(p, a + .09, loc=q0 + V3((0, -.02, .0)), rot=(-38, 0, g * 4)); k(p, a + .30, loc=q0 + V3((g * .10, -.26, -.30)), rot=(-75, g * 14, g * 16)); k(p, a + .46, loc=q0 + V3((g * .16, -.30, -.85)), rot=(-110, g * 25, g * 24)); n = f"KalTahun_{1986 + i}"; ada(n, t0, True); ada(n, a + .47, False)
    kamera(65, (t0, (.05, -1.92, 1.02), (0, 0, 1.20), .47, .63), (t1, (.02, -1.80, 1.04), (0, 0, 1.20), .47, .63), f=11)


def S07():
    t0, t1 = mulai("S07", "ladang_tebu"); preset("malam"); hilang("GRP_LadangGalian", "GRP_42Lilin"); langit((.085, .12, .23), (.018, .026, .055)); energi("Bulan", (t0, 3.2)); lampu("LGT_Ujung", "AREA", (0, 10.5, 3.4), (0, -4, .4), 800, (.42, .56, 1), 2.4); rnd = random.Random(7)
    for o in [o for o in bpy.data.objects if "Tebu" in o.name and o.type == "MESH" and abs(o.location.x) < 2.3 and -5.5 < o.location.y < 6]:
        r0 = [math.degrees(v) for v in o.rotation_euler]; f = rnd.uniform(0, 1.2)
        for i in range(5): t = t0 + (t1 - t0) * i / 4; a = 2.6 * math.sin(i * 1.5 + f + o.location.y * .5); k(o, t, rot=(r0[0] + a * .4, r0[1] + a, r0[2]))
    kamera(24, (t0, (-.12, -5.3, .75), (0, 7, 1.0), .50, .60), (t1, (-.04, -4.1, .80), (0, 7, 1.0), .50, .60), f=5.6)


def S08():
    t0, t1 = mulai("S08", None); alas(); W, Hh = 1.0, .6875; sc = bpy.context.scene.collection; C.sheet("PetaMeja", W, Hh, C.make_image_mat("DA_PetaMeja", UI / "peta.png"), sc, None, (0, 0, .004), z=lambda u, v: .004 * math.sin(u * 19) * math.sin(v * 13) + .003 * abs(math.sin(u * 6.3)), n=60); Q = lambda x, y: V3(((x / 1600 - .5) * W, (.5 - y / 1100) * Hh, .008))
    lampu("LGT_Peta", "SPOT", (.10, .30, .85), (.02, -.02, 0), 26, (1, .74, .44), spot=70); lampu("LGT_PetaIsi", "AREA", (-.8, -.6, 1.0), (0, 0, 0), 2.2, (.5, .62, 1), .8); K = []
    for i, (x, y) in enumerate(((345, 330), (400, 432), (660, 490), (900, 542), (985, 640), (992, 760))): p = Q(x, y); u = i / 5; K.append((t0 + (t1 - t0) * u, (p.x + .02 * (1 - u), p.y - .30 + .26 * hal(u), .56 + .10 * u), tuple(p), .44 + .02 * u, .60, None, (0, 1, 0)))
    kamera(65, *K, f=5.6)


def S09():
    t0, t1 = becak("S09", -9.5, False, 1.75); latar_selatan(); tanpa_bayangan("Tebu"); b = ob("VEH_becak"); muka("MANEH", "neutral", t0); wajah("MANEH", "senyum"); langit((.95, .46, .17), (.16, .15, .30), 1.0)
    l = bpy.data.lights.new("LGT_LampuBecak", "SPOT"); l.energy = 90; l.color = (1, .80, .50); l.spot_size = R(70); o = bpy.data.objects.new(l.name, l); bpy.context.scene.collection.objects.link(o); o.parent = b; o.location = (0, -.75, .95); o.rotation_euler = (R(80), 0, R(180)); s = C.sphere("KacaLampuBecak", (0, -.70, .95), (.06, .03, .06), C.make_emit_mat("DA_LampuBecak", (1, .80, .45), 14), b, bpy.context.scene.collection)
    m = lambda t: tuple(V3((-.35, -9.5 + 1.75 * (t - t0), 1.15))); lembut("LINEAR"); kamera(42, *[(t0 + (t1 - t0) * i / 4, (.55, 1.6, 1.62), m(t0 + (t1 - t0) * i / 4), .42 - .01 * i, .56) for i in range(5)], f=5.6)


def S11():
    t0, t1 = becak("S11", -2.6, True, 1.4); energi("LampuTeras", (t0, 150)); pose("PENUMPANG", "sit", t0); K = []
    k("PENUMPANG_Head", t0, rot=(0, 0, 0)); k("PENUMPANG_Head", t0 + 1.0, rot=(0, 0, 0)); k("PENUMPANG_Head", t0 + 1.7, rot=(0, 0, -20)); k("MANEH_Head", t0, rot=(0, 0, 0)); k("MANEH_Head", t0 + 1.3, rot=(2, 0, -14))
    for i in range(9): t = t0 + (t1 - t0) * i / 8; bpy.context.scene.frame_set(F(t)); P = ob("PENUMPANG_Spine").matrix_world @ V3((0, 0, .34)); K.append((t, (P.x - 1.05, P.y - 3.5, 1.95), tuple(P), .34, .56))
    lembut("LINEAR"); kamera(35, *K, f=5.6)


def S12():
    t0, t1 = mulai("S12", "jalan_desa"); preset("sore"); langit((.62, .30, .13), (.13, .15, .27)); tanpa_bayangan("Tebu", "Kabel"); tokoh("CHR_Dukun", "CHR_Warga1", "CHR_Warga3"); jubah(); sembunyi("RumahDukun_Tiang0.85", "RumahDukun_Pagar", "RumahDukun_Jeruji1.67"); pintu_terang(.55); energi("LampuTeras", (t0, 90))
    polisi(("DUKUN", (5.42, 7.0, .36), -90, "idle"), ("WARGA1", (4.45, 7.30, .36), 100, "idle"), ("WARGA3", (4.10, 6.26, .36), 56, "idle"))
    for P, d in (("WARGA1", 0), ("WARGA3", .25)):
        for t, a, b in ((t0, 4, 4), (t0 + .35 + d, 4, 4), (t0 + 1.05 + d, 24, 24), (t1, 26, 26)): k(f"{P}_Spine", t, rot=(a, 0, 0)); k(f"{P}_Head", t, rot=(b, 0, 0))
    k("DUKUN_Head", t0, rot=(0, 0, 0)); k("DUKUN_Head", t1, rot=(5, 0, 6)); e = V3((5.42, 7.0, 1.86)); kamera(50, (t0, (1.45, 6.15, 1.85), e, .58, .68), (t1, (1.62, 6.18, 1.85), e, .58, .68), f=5.6)


def S13():
    t0, t1 = mulai("S13", "jalan_desa"); preset("sore"); langit((.62, .30, .13), (.13, .15, .27)); tanpa_bayangan("Tebu", "Kabel", "Tiang"); tokoh("CHR_Warga1", "CHR_Warga2", "CHR_Warga3"); energi("LampuTeras", (t0, 90)); pintu_terang(.55)
    polisi(("WARGA1", (.55, 6.92, .03), 90, "idle"), ("WARGA2", (1.45, 7.08, .03), 88, "idle"), ("WARGA3", (2.35, 6.94, .06), 93, "idle"))
    for P, z in (("WARGA1", 1), ("WARGA2", -1), ("WARGA3", 1)): k(f"{P}_Head", t0, rot=(6, 0, 0)); k(f"{P}_Head", t0 + 1.0, rot=(10, 0, z * 13)); k(f"{P}_Head", t1, rot=(6, 0, z * 4))
    salin("WARGA2", (-.35, 7.06, .02), 91, (.18, .34, .28), 1.2); salin("WARGA1", (3.95, 7.0, .36), 90, (.50, .40, .18), 1.0); salin("WARGA3", (4.75, 7.02, .36), 90, (.30, .20, .16), 1.0); salin("WARGA1", (-1.2, 6.95, .02), 90, (.46, .30, .20), 1.0)
    kamera(35, (t0, (-2.2, 4.75, 1.72), (.55, 6.92, 1.45), .40, .62), (t1, (-1.05, 4.60, 1.72), (1.45, 7.08, 1.45), .40, .62), f=5.6)


def pita(y, x=0, s=.68):
    ambil("PROP_dukunas", "PROP_garis_polisi"); o = ob("PROP_garis_polisi"); o.location = (x, y, 0); o.scale = (s, 1, 1); return o


def S14():
    t0, t1 = mulai("S14", "ladang_tebu"); preset("pagi"); hilang("GRP_LadangGalian", "GRP_42Lilin"); langit((.62, .62, .58), (.34, .42, .52)); tokoh("CHR_Polisi1", "CHR_Polisi2"); pita(1.25)
    polisi(("POLISI1", (-.58, .45, .0), 174, "idle"), ("POLISI2", (.60, .72, .0), 188, "idle"))
    for t, a in ((t0, 0), (t0 + 1.2, 10), (t1, 14)): k("POLISI1_Head", t, rot=(a, 0, -a)); k("POLISI2_Head", t + .1, rot=(a * 1.3, 0, 0))
    for o in bpy.data.objects:
        if "Tebu" in o.name and o.type == "MESH" and o.location.y < 1.0 and abs(o.location.x) < 1.7: o.hide_render = o.hide_viewport = True
    kamera(28, (t0, (.15, -4.3, 2.75), (0, 1.25, .88), .44, .56), (t1, (.10, -3.5, 2.55), (0, 1.25, .88), .44, .56), f=8)


def S15():
    t0, t1 = mulai("S15", "ladang_tebu"); preset("pagi"); hilang("GRP_LadangGalian", "GRP_42Lilin"); langit((.62, .62, .58), (.34, .42, .52)); tokoh("CHR_maneh"); pita(1.35, .15); tanpa_bayangan("Tebu"); bersihkan_depan(1.75, 3.2); wajah("MANEH", "sedih"); BC.set_fx("MANEH", "caping", True); polisi(("MANEH", (0, 1.95, 0), 0, "idle"),)
    h = ob("MANEH_Head"); e = C.empty("Caping_Pivot", (0, 0, 0), h, h.users_collection[0], .05); [setattr(o, "parent", e) for o in bpy.data.objects if o.get("fx") == "caping"]
    for t, x in ((t0, 4), (t0 + .45, 8), (t0 + 1.0, 24), (t1, 28)): k("MANEH_Head", t, rot=(x, 0, 0)); k("MANEH_Spine", t, rot=(x * .35, 0, 0))
    a = t0 + .10
    for t, l, r in ((t0, (0, 0, 0), (0, 0, 0)), (a, (0, 0, .01), (0, 0, 0)), (a + .26, (0, -.12, .035), (-8, 0, 0)), (a + .56, (0, -.42, -.14), (12, 0, 0)), (a + .85, (0, -.42, -.42), (18, 0, 0)), (t1, (0, -.42, -.44), (18, 0, 0))): k(e, t, loc=l, rot=r)
    for s, g in (("L", 1), ("R", -1)): ikut("MANEH", s, "Caping_Pivot", (g * .27, -.10, .345), t0, t1, .08)
    kamera(65, (t0, (.05, -1.25, 1.42), (0, 1.80, 1.44), .40, .66), (t1, (.05, -1.12, 1.40), (0, 1.80, 1.40), .40, .66), f=2.8)


def S16():
    t0, t1 = becak("S16", -3.0); latar_selatan(); tanpa_bayangan("Tebu"); preset("malam", "sore"); energi("Matahari_Sore", (t0, .9)); langit((.26, .20, .24), (.05, .07, .15)); wajah("MANEH", "sedih"); muka("MANEH", "kaget", t0); BC.set_fx("MANEH", "sweat", True); lampu("LGT_Wajah16", "AREA", (.9, -.9, 2.1), (-.2, -2.85, 1.6), 16, (1, .76, .55), .6); b = mata("MANEH", t0); rnd = random.Random(2); t = t0; i = 0
    while t <= t1 + .01:
        g = 1.0 if i % 2 else -1.0; k("MANEH_Spine", t, rot=(8 + .35 * g, .3 * g, 0)); k("MANEH_Head", t, rot=(-5 + .4 * rnd.uniform(-1, 1), 0, .6 * rnd.uniform(-1, 1)))
        for s, q in (("L", 1), ("R", -1)): k(f"MANEH_Shoulder_{s}", t, rot=(-62 + 1.3 * g * q, .8 * g, 4 * q)); k(f"MANEH_Elbow_{s}", t, rot=(-6 - 1.6 * g, 0, 0))
        t += .07; i += 1
    kamera(42, (t0, (-.42, .72, 1.52), b, .47, .64), (t1, (-.40, .42, 1.52), b, .47, .64), f=4)


def S17():
    t0, t1 = mulai("S17", "kantor_polisi"); preset("siang"); sembunyi("Benang"); tokoh("CHR_Warga1", "CHR_Polisi1", "CHR_Polisi2"); wajah("WARGA1", "sedih")
    polisi(("WARGA1", (-2.12, .6, -.03), 90, "sit"), ("POLISI1", (-1.12, 1.22, 0), -112, "idle"), ("POLISI2", (-1.02, -.06, 0), -66, "idle"))
    for t, x, z in ((t0, 4, 0), (t0 + .9, 6, 8), (t0 + 1.7, 24, 4), (t1, 26, 0)): k("WARGA1_Head", t, rot=(x, 0, z)); k("WARGA1_Spine", t, rot=(4 + x * .3, 0, 0))
    k("POLISI1_Head", t0, rot=(8, 0, 0)); k("POLISI1_Head", t0 + 1.4, rot=(14, 0, 6)); [k("POLISI2_Head", t, rot=(10, 0, z)) for t, z in ((t0, 0), (t0 + .8, 0), (t0 + 1.3, -14), (t1, -14))]
    kamera(35, (t0, (1.05, .72, 2.25), (-2.0, .6, 1.12), .42, .56), (t1, (.72, .71, 2.10), (-2.0, .6, 1.12), .42, .56), f=5.6)


def S18():
    t0, t1 = mulai("S18", None); ambil("PROP_dukunas", "PROP_map", "PROP_laporan"); alas(); sembunyi("Map0_Isi", "Laporan1", "Laporan2"); p = next(o.name for o in bpy.data.objects if o.name.startswith("Map0_Sampul_Pivot")); o = ob("Laporan0"); o.parent = None; o.location = (.004, -.004, .0062); o.rotation_euler = (0, 0, R(-3)); o.scale = (.80,) * 3; h = tangan_polisi(); a = t0 + .16
    lampu("LGT_Meja18", "AREA", (-.5, .5, .9), (0, 0, 0), 9, (1, .80, .55), .3); lampu("LGT_Isi18", "AREA", (.8, -.4, 1.1), (0, 0, 0), 3, (.7, .82, 1), .8); k(p, t0, rot=(0, 0, 0)); k(p, a, rot=(0, 0, 0)); k(h, t0, loc=(.150, -.235, .034), rot=(6, 0, 14)); lembut("LINEAR")
    for i in range(13): u = i / 12; q = 168 * hal(u); t = a + .62 * u; k(p, t, rot=(0, -q, 0)); k(h, t, loc=(-.115 + .225 * math.cos(R(q)) + .03 * (1 - u), -.235, .034 + .225 * math.sin(R(q))), rot=(6, -q * .30, 14 - 22 * u))
    lembut("BEZIER"); k(h, a + .82, loc=(-.40, -.30, .06), rot=(6, -40, -10)); k(h, a + 1.15, loc=(-.62, -.62, .10), rot=(6, -30, -14)); kamera(85, (t0, (-.02, -.10, 1.92), (0, 0, 0), .52, .60, None, (0, 1, 0)), (t1, (-.02, -.10, 1.78), (0, 0, 0), .52, .60, None, (0, 1, 0)), f=8)


def S19():
    t0, t1 = mulai("S19", "kantor_polisi"); preset("siang"); sembunyi("Benang", "PROP_laporan"); tembok_depan(); layar("Tik_Kertas", (t0, "ketik_00")); ob("MesinTik").location.x += .17; tokoh("CHR_maneh", "CHR_Polisi1"); polisi(("MANEH", (.55, -.66, -.02), 180, "sit"), ("POLISI1", (.72, .95, -.02), -4, "sit"))
    for t, s, x, z in ((t0, 2, 0, 0), (t0 + .5, 14, -4, 4), (t0 + 1.0, 15, 2, 4), (t0 + 1.35, 15, -5, 2), (t1, 15, -2, 2)): k("MANEH_Spine", t, rot=(s, 0, 0)); k("MANEH_Head", t, rot=(x, 0, z))
    for t, d in ((t0, (.20, -.18, .85)), (t0 + .5, (.16, -.04, 1.0)), (t0 + 1.0, (.24, .0, 1.06)), (t1, (.14, -.02, .98))): raih("MANEH", "R", d, t)
    for t, d in ((t0, (.80, -.18, .82)), (t1, (.80, -.16, .82))): raih("MANEH", "L", d, t)
    k("POLISI1_Head", t0, rot=(4, 0, 0)); k("POLISI1_Head", t0 + 1.2, rot=(12, 0, 0)); k("POLISI1_Head", t1, rot=(5, 0, 0)); lampu("LGT_Muka19", "AREA", (-.6, .4, 2.1), (.5, -.6, 1.2), 14, (.95, 1, .92), .6)
    kamera(55, (t0, (.02, 1.95, 1.52), mata("MANEH", t0 + .8), .60, .66), (t1, (.05, 1.80, 1.50), mata("MANEH", t0 + .8), .60, .66), f=4)


def S20():
    t0, t1 = mulai("S20", None); ambil("PROP_dukunas", "PROP_mesin_tik"); alas(); lampu("LGT_Meja20", "SPOT", (-.45, -.35, .95), (0, .1, .2), 16, (1, .80, .54), spot=60); lampu("LGT_Tepi20", "AREA", (.7, .5, .8), (0, .1, .2), 3, (.55, .7, 1), .4); n = 14; a, b = t0 + .08, 47.80
    layar("Tik_Kertas", (t0, "ketik_00"), *[(a + (b - a) * i / n, f"ketik_{i:02d}") for i in range(1, n + 1)]); g = "Tik_Gandar_Pivot"; q = ob(g).location.copy(); rnd = random.Random(1); lembut("LINEAR"); k(g, t0, loc=q + V3((.022, 0, 0)))
    for i in range(1, n + 1):
        t = a + (b - a) * i / n; k(g, t, loc=q + V3((.022 - .044 * i / n, 0, 0))); o = ob(f"Tik_Tuts{rnd.randrange(4)}{rnd.randrange(2, 9)}"); z = o.location.copy(); k(o, t - .05, loc=z); k(o, t, loc=z - V3((0, 0, .009))); k(o, t + .05, loc=z)
    k(g, t1, loc=q - V3((.022, 0, 0))); lembut("BEZIER"); kamera(100, (t0, (0, -1.16, .72), (0, .10, .215), .48, .60), (t1, (0, -1.13, .705), (0, .10, .215), .48, .59), f=8)


def S21():
    t0, t1 = mulai("S21", "jalan_desa"); preset("malam"); dunia(MALAM); langit((.030, .042, .085), (.008, .011, .024)); tokoh("CHR_Polisi1", "CHR_Polisi2"); energi("LampuTeras", (t0, 150)); energi("Isi_Rumah", (t0, 60)); lampu("LGT_Tepi21", "AREA", (.2, 9.2, 2.8), (1.6, 7.2, 1), 40, (.45, .60, 1), 1.0)
    berjalan("POLISI1", (.45, 6.62, .03), (2.05, 6.80, .05), t0, t1, 1.6); berjalan("POLISI2", (1.25, 7.55, .03), (2.85, 7.40, .06), t0, t1, 1.6, 21, 1.4); K = []
    for i in range(5): u = i / 4; K.append((t0 + (t1 - t0) * u, (-2.75 + 1.5 * u, 5.35 + .1 * u, .85), (.45 + 1.6 * u, 6.62 + .18 * u, 1.45), .38, .62))
    lembut("LINEAR"); kamera(28, *K, f=5.6)


def S23():
    t0, t1 = mulai("S23", "jalan_desa"); preset("sore"); energi("Matahari_Sore", (t0, 1.5)); energi("Isi_Sore", (t0, 1.1)); langit((.80, .52, .46), (.36, .33, .46)); tanpa_bayangan("Tebu", "Kabel", "Tiang"); energi("LampuTeras", (t0, 40)); tokoh("CHR_Penumpang"); berjalan("PENUMPANG", (-.35, 1.2, 0), (-.15, 3.9, 0), t0, t1, 1.75)
    for m in {m for o in bpy.data.objects if o.name.startswith("PENUMPANG_") and o.type == "MESH" for m in o.data.materials}:
        m.surface_render_method = "DITHERED"; q = BSDF(m).inputs["Alpha"]; q.default_value = 1; q.keyframe_insert("default_value", frame=F(54.95)); q.default_value = 0; q.keyframe_insert("default_value", frame=F(55.95))
    lembut("LINEAR"); K = [(t0 + (t1 - t0) * i / 4, (.55, -4.6, 1.5), (-.35 + .05 * i, 1.2 + 2.7 * i / 4, 1.25), .42, .60) for i in range(5)]; kamera(75, *K, f=5.6)


def S24():
    t0, t1 = mulai("S24", None, (.003, .004, .006)); ambil("PROP_dukunas", "PROP_berkas_henti"); alas(); h = tangan_polisi(); p = "Map0_Sampul_Pivot"; a, b = 58.62, 59.12
    lampu("LGT_Meja24", "SPOT", (-.42, .34, .80), (0, 0, 0), 20, (1, .76, .46), spot=64); lampu("LGT_Isi24", "AREA", (.8, -.4, 1.0), (0, 0, 0), .9, (.45, .60, 1), .8); energi("LGT_Meja24", (t0, 20), (59.24, 20), (59.29, 0))
    k(p, t0, rot=(0, -165, 0)); k(p, a, rot=(0, -165, 0)); k(h, t0, loc=(-.55, -.60, .10), rot=(6, -30, -14)); k(h, a - .55, loc=(-.55, -.60, .10), rot=(6, -30, -14)); k(h, a, loc=(-.335, -.225, .085), rot=(6, -44, -8)); lembut("LINEAR")
    for i in range(13): u = i / 12; q = 165 * (1 - hal(u)); t = a + (b - a) * u; k(p, t, rot=(0, -q, 0)); k(h, t, loc=(-.115 + .225 * math.cos(R(q)), -.225, .034 + .225 * math.sin(R(q))), rot=(6, -q * .28, -8 + 20 * u))
    lembut("BEZIER"); k(h, t1, loc=(.12, -.25, .034), rot=(6, 0, 12)); kamera(65, (t0, (-.02, -.62, 1.02), (0, 0, .02), .50, .60), (t1, (-.02, -.56, .94), (0, 0, .02), .50, .60), f=5.6)


def S25():
    t0, t1 = mulai("S25", "kantor_polisi"); preset("malam"); sembunyi("Benang"); sc = bpy.context.scene.collection; kt, bj = C.make_clay_mat("DA_KertasLaci", (.66, .56, .38), .9, 0), ob("LemariArsip0").data.materials[0]
    lampu("LGT_Arsip", "AREA", (1.0, .2, 2.5), (1.6, 2.0, 1.2), 46, (1, .84, .62), .6)
    for n, (i, j) in enumerate(((0, 2), (1, 1), (2, 2), (1, 3), (0, 0), (2, 0))):
        q = f"LemariArsip{i}_Laci{j}_Pivot"; L = ob(q).location.copy(); C.box(f"BakLaci{n}", (0, .20, -.05), (.44, .38, .17), bj, sc, ob(q), .004)
        for g in range(9): C.box(f"IsiLaci{n}{g}", (0, .04 + g * .036, .035 + .008 * (g % 3)), (.38, .010, .20), kt, sc, ob(q), .001)
        a = 59.72 + n * .30; k(q, t0, loc=L); k(q, a, loc=L); k(q, a + .34, loc=L - V3((0, .33 - .04 * j, 0)))
    N = 17
    for i in range(N + 1):
        q = f"Arsip{i}_Pivot" if i < N else "Arsip_MapBaru_Pivot"; L = ob(q).location.copy(); a = 60.75 + 2.35 * i / N; kids = [o for o in bpy.data.objects if o.parent == ob(q) and o.type == "MESH"]
        if i == N: kids = [o for o in bpy.data.objects if o.name.startswith("Map99")and o.type == "MESH"]
        [ada(o, t0, False) for o in kids]; [ada(o, a, True) for o in kids]; k(q, a, loc=L + V3((0, -.03, .10))); k(q, a + .10, loc=L)
    kamera(35, (t0, (1.95, -.55, .95), (1.55, 1.8, .82), .58, .56), (60.6, (1.95, -.52, 1.0), (1.55, 1.8, .92), .58, .57), (t1 - .3, (1.92, -.28, 1.32), (1.62, 2.05, 1.72), .58, .66), (t1, (1.92, -.26, 1.33), (1.62, 2.05, 1.72), .58, .66), f=5.6)


def S26():
    t0, t1 = mulai("S26", "kantor_polisi"); preset("malam"); w = ob("PapanBenang").matrix_world.translation.copy()
    for i in range(12): sembunyi(f"Benang{i}")
    for i in (3, 4, 5, 9, 10, 11): sembunyi(f"Benang_Paku{i}", f"Benang_Laporan{i}")
    sembunyi("Benang_Rumah", "Benang_KartuRumah", "Benang_IkonRumah", "Benang_PakuPusat"); h = tangan_polisi(); lampu("LGT_Papan26", "AREA", (-1.5, 1.0, 2.6), tuple(w + V3((.3, 0, 1.05))), 16, (1, .84, .60), .3); lembut("BEZIER")
    for i, s in ((3, 64.18), (4, 64.98)):
        r, pk = f"Benang_Laporan{i}_Root", f"Benang_Paku{i}"; L, Q = ob(r).location.copy(), ob(pk).location.copy(); rr = [math.degrees(v) for v in ob(r).rotation_euler]; ob(f"Benang_Laporan{i}").hide_render = ob(f"Benang_Laporan{i}").hide_viewport = False; q = ob(pk); q.hide_render = q.hide_viewport = False
        A0 = V3((.12, -.62, -.34)); 
        for t, d in ((t0, A0), (s - .42, A0), (s - .10, V3((0, -.035, 0))), (s, V3((0, 0, 0)))): k(r, t, loc=L + d, rot=(rr[0], rr[1], rr[2])); k(pk, t, loc=Q + d + (V3((0, -.02, 0)) if t < s else V3()))
        g = w + Q + V3((.055, -.125, -.035)); rt = (22, 0, 24)
        if i == 3: k(h, t0, loc=g + A0, rot=rt)
        k(h, s - .42 if i == 3 else s - .40, loc=g + A0, rot=rt); k(h, s - .10, loc=g + V3((0, -.035, 0)), rot=rt); k(h, s, loc=g, rot=rt); k(h, s + .08, loc=g, rot=rt)
    k(h, t1, loc=g + V3((.10, -.30, -.16)), rot=rt); T = w + V3((.38, -.02, 1.02)); kamera(70, (t0, tuple(T + V3((-1.02, -1.72, -.10))), tuple(T), .45, .62), (t1, tuple(T + V3((-.94, -1.60, -.10))), tuple(T), .45, .62), f=4)


def S28():
    t0, t1 = mulai("S28", "rumah_dukun"); preset(); sembunyi("Petro_"); [energi(n, (t0, e)) for n, e in (("Isi_Dingin", 16), ("Isi_Depan", 3), ("Tepi_Dukun", 12))]; ob("PintuDepan_Pivot").rotation_euler.z = R(-70)
    L = (1.28, -1.75, 1.42); n = lampu("LGT_Senter28", "SPOT", L, (.8, 2.4, 1.2), 620, (1, .93, .78), spot=26).name; ob(n).data.spot_blend = .35
    for t, p in ((t0, (1.9, 2.3, 1.2)), (t0 + .30, (.85, 2.4, 1.3)), (t0 + .62, (-.30, 2.4, 1.6)), (t0 + 1.02, (-1.62, 2.0, .95)), (t0 + 1.2, (-1.52, 2.0, 1.05)), (t1, (-1.55, 2.0, 1.03))): arah(n, t, p)
    kamera(24, (t0, (1.12, -1.95, 1.55), (.85, 2.3, 1.2), .46, .60), (t0 + .35, (1.10, -1.90, 1.55), (.35, 2.3, 1.2), .46, .60), (t0 + 1.12, (1.0, -1.72, 1.52), (-1.55, 2.0, 1.05), .44, .60), (t1, (.95, -1.55, 1.50), (-1.55, 2.0, 1.05), .43, .60), f=8, goyang=.008)


def S30():
    t0, t1 = mulai("S30", None, (.010, .011, .014)); ambil("PROP_dukunas", "PROP_kotak_bukti"); alas(); sembunyi("Peti_Tutup", "Peti_Kait"); s = pos("Selendang_Root"); lampu("LGT_Isi30", "AREA", (.7, -.5, 1.4), (0, 0, .2), 2.6, (.60, .72, 1), .8); n = lampu("LGT_Senter30", "SPOT", (.35, -.55, 1.25), tuple(s), 34, (1, .92, .76), spot=20).name; ob(n).data.spot_blend = .5; arah(n, t0, s + V3((.42, -.10, 0))); arah(n, t0 + .55, s); arah(n, t1, s)
    tokoh("CHR_Penumpang"); ambil("VEH_becak", "VEH_becak"); sembunyi("Becak_Atap", "Becak_Kanvas", "Becak_Rusuk", "Becak_ListAtap"); X = V3((12, 0, 0)); ob("VEH_becak").location = X; r = ob("PENUMPANG_Root"); r.parent = ob("ANCHOR_Penumpang"); r.location = (0, 0, 0); pose("PENUMPANG", "sit", t0)
    C.plane("LangitKilas", tuple(X + V3((-3.6, -2.4, 1.4))), (12, 8), C.make_emit_mat("DA_LangitKilas", (.60, .27, .12), .8), bpy.context.scene.collection).rotation_euler = (R(90), 0, R(121)); q = BSDF(ob("Selendang_Kain").data.materials[0]); q.inputs["Roughness"].default_value = 1; q.inputs["Specular IOR Level"].default_value = 0; lampu("LGT_Kilas", "AREA", tuple(X + V3((2.4, 2.2, 2.6))), tuple(X + V3((.74, .2, 1.2))), 130, (1, .60, .34), .8); energi("LGT_Kilas", (t0, 80)); lampu("LGT_KilasIsi", "AREA", tuple(X + V3((-1.4, 2.4, 1.8))), tuple(X + V3((.74, .2, 1.2))), 30, (.6, .66, 1), 1.0)
    P = ob("PENUMPANG_Spine").matrix_world @ V3((.22, .10, .33)); a, b = 75.88, 76.56; f = 1 / 60; at = lambda t, d: (t, (s.x + .02, s.y - .30, s.z + d), tuple(s), .45, .61); kl = lambda t, d: (t, (P.x + d * .86, P.y + d * .52, P.z + .22), tuple(P), .45, .61)
    lembut("LINEAR"); kamera(70, at(t0, 1.12), at(a - f, 1.02), kl(a, 1.75), kl(b - f, 1.66), at(b, 1.00), at(t1, .97), f=5.6)


def S31():
    t0, t1 = mulai("S31", "jalan_desa"); preset("malam"); langit((.030, .042, .085), (.008, .011, .024)); tokoh("CHR_Dukun", "CHR_Polisi1", "CHR_Polisi2"); jubah(); pintu_terang(.34); energi("LampuTeras", (t0, 170)); energi("Isi_Rumah", (t0, 70)); lampu("LGT_Jalan31", "AREA", (-1.6, 9.6, 3.4), (.9, 5.6, .9), 130, (1, .72, .42), 1.0); D = 1.05
    for P, x, y, f in (("DUKUN", 1.0, 4.5, 0), ("POLISI1", .38, 4.42, .5), ("POLISI2", 1.62, 4.38, 1.0)): berjalan(P, (x, y, .02), (x - .02, y + D, .02), t0, t1, 1.5, 17, f)
    for o in ("Shoulder_L", "Shoulder_R", "Elbow_L", "Elbow_R"): q = ob(f"DUKUN_{o}"); q.animation_data_clear(); q.rotation_euler = CH.BC.POSES["borgol"][o]
    k("DUKUN_Head", t0, rot=(14, 0, 0)); k("DUKUN_Head", t1, rot=(20, 0, 0)); lg = C.make_clay_mat("DA_Borgol", (.62, .64, .68), .3, 0); cl = bpy.context.scene.collection; [setattr(ob(f"DUKUN_LenganBawah_{q}"), "hide_render", True) for q in "LR"]; bpy.context.scene.frame_set(1); bpy.context.view_layer.update(); sp = ob("DUKUN_Spine"); W = [sp.matrix_world.inverted() @ (ob(f"DUKUN_Elbow_{q}").matrix_world @ V3((0, 0, -.175))) for q in "LR"]
    [C.torus(f"Borgol_{q}", (0, 0, -.175), (0, 0, 0), .060, .010, lg, ob(f"DUKUN_Elbow_{q}"), cl) for q in "LR"]; [C.sphere(f"Borgol_Rantai{i}", tuple(W[0].lerp(W[1], .25 + .125 * i) + V3((0, .055, -.02))), (.013,) * 3, lg, sp, cl, 1) for i in range(5)]; lampu("LGT_Punggung31", "AREA", (1.9, 1.6, 2.6), (1.0, 4.9, 1.0), 34, (.72, .80, 1), .5)
    t = t0
    while t <= t1 + .01:
        bpy.context.scene.frame_set(F(t)); L, Rr = (ob(f"DUKUN_Elbow_{s}").matrix_world.translation.copy() for s in "LR"); raih("POLISI1", "R", L + V3((-.07, -.02, .03)), t); raih("POLISI2", "L", Rr + V3((.07, -.02, .03)), t); t += .1
    kamera(45, (t0, (.35, .85, 2.75), (1.0, 4.5, 1.25), .46, .60), (t1, (.30, .55, 2.95), (1.0, 5.5, 1.25), .46, .60), f=5.6)


def S32():
    t0, t1 = mulai("S32", "ladang_tebu"); preset("malam"); hilang("GRP_LadangUtuh", "GRP_42Lilin"); langit((.030, .042, .085), (.008, .011, .024)); tanpa_bayangan("Tebu"); bersihkan_depan(); tokoh("CHR_Polisi1", "CHR_Polisi2"); ambil("PROP_dukunas", "PROP_sekop"); polisi(("POLISI1", (-1.15, 6.15, .02), -10, "idle"), ("POLISI2", (1.35, 8.75, .02), 20, "idle"))
    for i, o in enumerate(sorted((o for o in bpy.data.objects if o.type == "LIGHT" and "Sorot_Cahaya" in o.name), key=lambda o: o.matrix_world.translation.x)): s = t0 + .10 + .28 * i; energi(o.name, (t0, 0), (s, 0), (s + .05, 700), (s + .10, 250), (s + .18, 760))
    q = "PROP_sekop"; ob(q).rotation_mode = "XYZ"; B = V3((-1.10, 5.70, .02))
    for t, d, r in ((t0, (0, 0, .02), (16, 0, 0)), (t0 + .45, (0, 0, -.12), (24, 0, 0)), (t0 + .95, (.02, -.02, .14), (52, 0, 8)), (t0 + 1.35, (.16, .0, .30), (58, 0, 30)), (t1, (.05, 0, .10), (30, 0, 8))): k(q, t, loc=B + V3(d), rot=(-r[0], r[1], r[2]))
    for t, a in ((t0, 14), (t0 + .45, 24), (t0 + .95, 20), (t0 + 1.35, 8), (t1, 14)): k("POLISI1_Spine", t, rot=(a, 0, 0)); k("POLISI1_Head", t, rot=(10, 0, 0))
    ikut("POLISI1", "R", q, (0, 0, .95), t0, t1); ikut("POLISI1", "L", q, (0, 0, .66), t0, t1); k("POLISI2_Head", t0, rot=(20, 0, 0)); k("POLISI2_Head", t1, rot=(26, 0, 12))
    kamera(24, (t0, (-.25, 1.35, 2.35), (0, 5.4, .2), .46, .50), (t1, (-.10, 1.15, 3.05), (0, 5.4, .2), .46, .50), f=8)


def S34():
    t0, t1 = mulai("S34", "ladang_tebu"); preset("lilin"); dunia(MALAM); tanpa_bayangan("Tebu"); hilang("GRP_LadangUtuh", "GRP_LadangGalian"); tokoh("CHR_maneh"); wajah("MANEH", "sedih"); polisi(("MANEH", (0, 2.45, .0), 152, "idle"),); [k("MANEH_" + n, t0, rot=r) for n, r in (("Knee_L", (92, 0, 0)), ("Knee_R", (92, 0, 0)))]; k("MANEH_Pelvis", t0, loc=(0, 0, .37))
    for t, x, z in ((t0, 20, 0), (t0 + 1.0, 18, 4), (t0 + 1.8, 6, -8), (t1, 4, -9)): k("MANEH_Head", t, rot=(x, 0, z)); k("MANEH_Spine", t, rot=(6 + x * .2, 0, 0))
    lampu("LGT_LilinMuka", "POINT", (.42, 3.12, .62), (0, 0, 0), 20, (1, .56, .22)).data.shadow_soft_size = .12; rnd = random.Random(4); energi("LGT_LilinMuka", *[(t0 + i * .11, 18 + 5 * rnd.uniform(-1, 1)) for i in range(28)]); lampu("LGT_Tepi34", "AREA", (-1.3, 1.5, 1.9), (0, 2.4, 1.0), 14, (.40, .54, 1), .5)
    for o in bpy.data.objects:
        if "Tebu" in o.name and o.type == "MESH" and o.location.y > 1.7 and abs(o.location.x) < 2.2 and o.location.y < 6: o.hide_render = o.hide_viewport = True
    kamera(62, *[(t, (.10 + .02 * u, 4.55 - .22 * u, 1.05), mata("MANEH", t), .57, .67) for t, u in ((t0, 0), (t0 + 1.0, .35), (t0 + 1.8, .65), (t1, 1))], f=2.8)


def S35():
    t0, t1 = mulai("S35", None, (.004, .005, .010)); ambil("PROP_dukunas", "PROP_hp", "PROP_tangan_maneh"); ob("PROP_hp").location = (0, .6, 1.15); h = ob("PROP_tangan_maneh"); h.location = (.030, .650, 1.085); h.rotation_euler = (R(90), 0, R(180)); PP.P.pose_tangan("TManeh", "buka"); d = [(86.95 + i * .23, f"hp_titik_{i % 3}") for i in range(9)]
    layar("HP_Layar", (t0, "hp_mati"), (t0 + .14, "hp_chat_0"), (86.10, "hp_chat_1"), *d); lampu("LGT_HP", "AREA", (0, .3, 1.4), (0, .6, 1.2), 0, (.6, .75, 1), .2); energi("LGT_HP", (t0, .05), (t0 + .12, .05), (t0 + .18, .6)); lampu("LGT_Tepi", "AREA", (-.5, .9, 1.4), (0, .62, 1.2), 3, (.35, .5, 1), .3)
    kamera(60, (t0, (0, .10, 1.236), (0, .5954, 1.236), .48, .60), (t1, (0, .15, 1.236), (0, .5954, 1.236), .48, .61), f=8)


def S37():
    t0, t1 = mulai("S37", "rumah_dukun"); tokoh("CHR_Dukun", "CHR_Penumpang"); jubah(True); jari("DUKUN", "R"); polisi(("DUKUN", (-.28, 1.12, 0), 6, "sila"), ("PENUMPANG", (-.42, -.32, 0), 180, "sila")); lampu("LGT_Dinding37", "SPOT", (.2, 1.35, .5), (-.35, 2.39, 1.15), 60, (1, .55, .25), spot=85); ob("LGT_Dinding37").data.shadow_soft_size = .3; energi("Isi_Depan", (t0, 9))
    a = 92.3; bpy.context.scene.frame_set(1); H0 = ob("DUKUN_Head").matrix_world; m = H0 @ V3((.0, -.255, .035)); r0 = ob("DUKUN_Elbow_R").matrix_world @ V3((0, 0, -.225))
    for t, q in ((t0, r0), (a - .45, r0), (a, m + V3((-.03, -.06, -.06))), (a + .2, m), (t1, m)): raih("DUKUN", "R", q, t, (-.9, -.1, -.5))
    for t, x in ((t0, 0), (a, 6), (t1, 8)): k("DUKUN_Head", t, rot=(x, 0, 0))
    for t, x in ((t0, 0), (a + .15, 0), (a + .45, 12), (a + .75, 0), (t1, 2)): k("PENUMPANG_Head", t, rot=(x, 0, 0))
    e = V3((-.28, 1.12, .84)); kamera(35, (t0, (.52, -1.72, 1.22), e, .55, .60), (t1, (.46, -1.60, 1.20), e, .55, .60), f=5.6)


def S38():
    t0, t1 = mulai("S38", "jalan_desa"); preset("sore"); energi("Matahari_Sore", (t0, 2.2)); langit((.40, .24, .17), (.10, .12, .22)); tanpa_bayangan("Tebu", "Kabel", "Tiang"); tokoh("CHR_Warga1", "CHR_Warga2", "CHR_Warga3"); [wajah(P, "sedih") for P in ("WARGA1", "WARGA2", "WARGA3")]; lampu("LGT_Isi38", "AREA", (.6, 3.4, 2.6), (1, 7, 1.4), 60, (1, .80, .66), 1.6)
    for i, (P, x) in enumerate((("WARGA3", -.1), ("WARGA2", .95), ("WARGA1", 2.0))):
        r = ob(f"{P}_Root"); r.location = (x, 7.0, .04); r.rotation_euler.z = R(78); BC.apply_pose(P, "idle"); s = t0 + .18 + i * .86
        for t, a, z in ((t0, 2, -60), (s, 4, -60), (s + .5, 20, 16), (t1, 22, 20)): k(f"{P}_Head", t, rot=(a, 0, z)); k(f"{P}_Spine", t, rot=(2 + a * .3, 0, z * .12))
    K = [(t0 + (t1 - t0) * u, (-.35 + 2.0 * u, 3.55, 1.52), (-.1 + 2.1 * u, 6.85, 1.47), .42, .66) for u in (0, .12, .30, .48, .66, .86, 1)]; lembut("LINEAR"); kamera(65, *K, f=4)


def S39():
    t0, t1 = mulai("S39", "kantor_polisi"); preset("malam"); benang_menyala(); j = [i for i in range(12) if i not in MATI]; random.Random(3).shuffle(j); j = j[::-1]; a, b = 97.45, 99.75
    for i in range(12):
        n = f"Benang{i}"
        if i in MATI: ada(n, t0, False); continue
        s = a + (b - .7 - a) * j.index(i) / 8; k(n + "_Pivot", t0, sc=1); k(n + "_Pivot", s, sc=1); k(n + "_Pivot", s + .7, sc=(1, 1, .0001)); ada(n, t0, True); ada(n, s + .7, False)
    c = pos("Benang_Rumah_Root"); lampu("LGT_Rumah39", "SPOT", (c.x, .9, 2.5), tuple(c), 34, (1, .80, .52), spot=16); energi("LGT_Rumah39", (t0, 34), (99.1, 34), (100.1, 0)); e = ob("Papan_Cahaya").data.energy; energi("Papan_Cahaya", (t0, e), (99.0, e), (100.2, e * .42))
    kamera(35, (t0, (-.42, .22, 1.62), c, .50, .61), (t1, (.10, -1.02, 1.66), c, .50, .61), f=5.6)


def S40():
    t0, t1 = mulai("S40", "pengadilan"); tokoh("CHR_Dukun", "CHR_Hakim", "CHR_Polisi1", "CHR_Polisi2"); jubah(True); polisi(("DUKUN", (0, -.33, -.03), 180, "sit"), ("HAKIM", (0, 2.92, .46), 0, "idle"), ("POLISI1", (-.98, -.62, 0), 180, "idle"), ("POLISI2", (1.02, -.55, 0), 180, "idle")); p = ob("PaluSidang"); p.location = (.27, 2.24, 1.317); p.rotation_euler.z = R(90); lampu("LGT_Dukun40", "AREA", (1.6, .9, 2.8), (0, -.3, 1.1), 26, (.62, .74, 1), .8); T = 102.60; q = "Palu_Pivot"
    for t, r in ((t0, 0), (T - .75, 0), (T - .28, 52), (T - .12, 54), (T, 0), (T + .07, 7), (T + .15, 0), (t1, 0)): k(q, t, rot=(0, r, 0))
    for t, x, h in ((t0, 6, 4), (T - .3, 8, 2), (T, 14, 10), (t1, 10, 6)): k("HAKIM_Spine", t, rot=(x, 0, 0)); k("HAKIM_Head", t, rot=(h, 0, 0))
    ikut("HAKIM", "L", q, (-.01, 0, .0), t0, t1, .05); raih("HAKIM", "R", (-.24, 2.50, 1.36), t0); raih("HAKIM", "R", (-.24, 2.50, 1.36), t1); k("DUKUN_Head", t0, rot=(0, 0, 0)); k("DUKUN_Head", T, rot=(2, 0, 0)); k("DUKUN_Head", T + .45, rot=(22, 0, 0)); k("DUKUN_Head", t1, rot=(24, 0, 0)); e = mata("HAKIM", t0)
    kamera(30, (t0, (.35, -3.55, 2.65), e, .50, .68), (t1, (.22, -2.75, 2.50), e, .50, .69), f=8)


def S41():
    t0, t1 = mulai("S41", "jalan_desa"); preset("malam"); langit((.030, .042, .085), (.008, .011, .024)); pintu_terang(.55, 6.22, 1.8); sembunyi("RumahDukun_Tiang0.85", "RumahDukun_Tiang-0.85", "RumahDukun_JendelaCahaya"); p = "RumahDukun_Pintu_Pivot"; z = math.degrees(ob(p).rotation_euler.z); tutup = z - 100; energi("LampuTeras", (t0, 60), (104.2, 60), (105.6, 5)); energi("Isi_Rumah", (t0, 34)); energi("LampuJalan1", (t0, 60)); lampu("LGT_Celah", "SPOT", (5.95, 6.95, 1.7), (3.2, 6.7, .3), 130, (1, .52, .20), spot=70); energi("LGT_Celah", (t0, 130), (104.0, 120), (106.0, 6)); ob("RumahDukun_Bohlam").hide_render = True
    for t, u in ((t0, 100), (t0 + .35, 98), (105.0, 38), (106.0, 5.5), (t1, 4.5)): k(p, t, rot=(0, 0, tutup + u))
    e = V3((5.78, 6.62, 1.62)); kamera(60, (t0, (.55, 6.78, 1.72), e, .60, .61), (t1, (1.35, 6.72, 1.70), e, .60, .61), f=5.6)


def S42():
    t0, t1 = becak("S42"); muka("MANEH", "neutral", t0); jari("MANEH", "R"); a = 107.55
    for t, x, z, s in ((t0, 26, 8, 8), (t0 + .35, 26, 8, 8), (a - .25, -2, 30, 4), (a + .30, -4, 20, 2), (t1, -4, 20, 2)): k("MANEH_Head", t, rot=(x, 0, z)); k("MANEH_Spine", t, rot=(s, 0, 0))
    g = ob("Becak_Stang_Pivot"); bpy.context.scene.frame_set(1); r0 = ob("MANEH_Elbow_R").matrix_world @ V3((0, 0, -.225))
    for t, q in ((t0, r0), (a - .30, r0), (a + .02, (.16, -2.62, 1.50)), (a + .22, (.12, -2.44, 1.46)), (t1, (.12, -2.44, 1.46))): raih("MANEH", "R", q, t)
    e = mata("MANEH", a + .3); kamera(35, (t0, (-2.10, -1.70, 1.60), e, .46, .71), (t1, (-2.20, -1.62, 1.62), e, .46, .71), f=5.6)


SEMUA = [f"S{i:02d}" for i in range(1, 43)]
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for s in a or SEMUA: globals()[s](); simpan()
