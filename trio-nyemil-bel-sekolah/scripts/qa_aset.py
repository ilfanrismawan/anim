"""Pratinjau aset. blender -P qa_aset.py -- bel|mini|trio  -> qa/<grup>/NN_nama.png"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib_trio import *  # noqa
import kepsek_api as K
G = sys.argv[sys.argv.index("--") + 1]
OUT = ROOT / "qa" / G
OUT.mkdir(parents=True, exist_ok=True)
start()
s = bpy.context.scene
s.render.resolution_x, s.render.resolution_y = 480, 600
s.eevee.taa_render_samples = 16
w = bpy.data.worlds.new("W"); s.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (.55, .62, .72, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .45
C = newcol("QA")
cd = bpy.data.cameras.new("K"); cam = bpy.data.objects.new("K", cd); C.objects.link(cam); s.camera = cam
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, -1 if G == "bel" else 0)); bpy.context.object.data.materials.append(clay("QA_Lantai", (150, 170, 178), .9))


def lampu(t, k):
    for i, (d, e, c, z) in enumerate((((-1.2, -1.6, 1.6), 55, (1, .93, .84), 1.), ((1.6, -1.2, .7), 18, (.8, .9, 1), 1.4), ((.6, 1.5, 1.5), 60, (1, .95, .9), .8))):
        n = f"L{i}"
        if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n])
        lamp(n, "AREA", V(t) + V(d) * k, t, e * k * k, c, z * k, C)


def shot(n, t, lebar, az=0, el=8, f=1, lens=65, kontrol=()):
    for r, k, v in kontrol: K.set(r, k, v)
    s.frame_set(f)
    d = lebar * lens / 36 * 1.0
    p = V(t) + V((math.sin(R(az)) * math.cos(R(el)), -math.cos(R(az)) * math.cos(R(el)), math.sin(R(el)))) * d
    cam.location, cam.rotation_euler, cd.lens = p, (V(t) - p).to_track_quat("-Z", "Y").to_euler(), lens
    lampu(t, max(.5, lebar))
    s.render.filepath = str(OUT / n); bpy.ops.render.render(write_still=True)
    for r, k, v in kontrol: K.set(r, k, 1 if k == "tumbuh" else 0)


if G == "bel":
    K.load(K.BEL, "PROP_BelSekolah", "PROP_BautBel", "PROP_BelSerpihan", "PROP_BelDudukan")
    b = "BEL_Root"
    shot("01_utuh", (0, -.05, 0), .62, 24, 12)
    for i in (1, 2, 3): shot(f"0{i+1}_gigit{i}", (0, -.05, 0), .62, 14, 8, kontrol=[(b, "gigit", i)])
    shot("05_samping", (0, -.05, 0), .62, 62, 14, kontrol=[(b, "gigit", 2)])
    shot("06_baut", (.6, 0, 0), .16, 48, 18)
    shot("07_serpihan", (1.1, -.05, .05), .9, 0, 5, kontrol=[("SERPIHAN_Root", "sebar", .55)])
    shot("08_dudukan", (1.7, 0, 0), .45, 20, 8)
elif G == "mini":
    K.load(K.MINI, "CHR_KepsekMini_JULE")
    r, t, fx = "KEPSEK_JULE_Root", (0, 0, .21), .66
    shot("01_diam", t, fx, 12)
    shot("02_samping", t, fx, 80)
    shot("03_bunyi", t, fx, 10, f=8, kontrol=[(r, "bunyi", 1), (r, "mouth_open", .4)])
    shot("04_lipat", t, fx, 10, kontrol=[(r, "lipat", 1)])
    shot("05_tunjuk", t, fx, 10, kontrol=[(r, "tunjuk", 1), (r, "mouth_open", .6)])
    shot("06_hidung_bunyi", t, fx, 10, f=13, kontrol=[(r, "hidung", 1), (r, "bunyi", 1)])
    shot("07_telinga", t, fx, 10, kontrol=[(r, "telinga", 1), (r, "kedip", 1)])
    shot("08_innamaa", (0, 0, .30), .48, 0, -14, kontrol=[(r, "lotot", 1), (r, "mouth_open", 1), (r, "kopiah", .3)])
    shot("09_batu_baterai", t, fx, 10, f=3, kontrol=[(r, "batu", 1), (r, "bunyi", 1), (r, "baterai", 1), (r, "angguk", .4)])
    shot("10_tidur", t, fx, 10, kontrol=[(r, "kedip", 1), (r, "angguk", 1)])
    shot("11_tumbuh40", t, fx, 10, kontrol=[(r, "tumbuh", .4)])
    shot("12_tumbuh75", t, fx, 10, kontrol=[(r, "tumbuh", .75)])
elif G == "perut":
    K.load(K.ABEL, "CHR_Abel")
    r, tg = "ABEL_Root", (0, -.1, 1.02)
    for i, (az, p) in enumerate(((20, 0), (20, .5), (20, 1), (-90, .5), (-90, 1), (0, 1))):
        shot(f"0{i+1}_az{az}_p{int(p*100)}", tg, 1.35, az, 3, f=2, kontrol=[(r, "perut", p), (r, "perut_goyang", float(i == 5))])
elif G == "asli":
    K.load(K.ASLI, "CHR_KepsekAsli")
    r, tg = "KEPSEK_ASLI_Root", (0, 0, .95)
    for i, (n, az, kk) in enumerate((("diam", 12, {}), ("tunjuk", 10, dict(tunjuk=1, mouth_open=.7, gorengan=1)), ("nasihat", 10, dict(nasihat=1)), ("gebrak", 10, dict(gebrak=1, lotot=1, mouth_open=.5)),
                                    ("pegang", 0, dict(pegang=1)), ("robek", 0, dict(robek=1, kedip=.4)), ("jempol", 10, dict(jempol=1)), ("duduk", 70, dict(duduk=1, angguk=.5)))):
        shot(f"0{i+1}_{n}", tg, 1.95, az, 4, kontrol=[(r, k, v) for k, v in kk.items()])
elif G == "ayam":
    K.load(K.AYAM, "CHR_Ayam_SMP", "CHR_Ayam_KAMPUNG"); K.load(K.PRESTASI, "PROP_MejaPanco")
    O = bpy.data.objects
    A, B_ = "AYAM_SMP_Root", "AYAM_KAMPUNG_Root"
    O["MEJAPANCO_Root"].location.x = 5
    tg = (0, 0, .36)
    shot("01_smp", tg, .95, 15); O[B_].location.x = 5; shot("02_smp_samping", tg, .95, 80); O[B_].location.x = .8
    shot("03_kampung", (.8, 0, .36), .95, 15)
    shot("04_kokok_sorak", (0, 0, .42), 1.1, 15, kontrol=[(A, "kokok", 1), (A, "sorak", 1)])
    shot("05_tepuk", tg, 1.0, 15, kontrol=[(A, "tepuk", 1), (A, "kedip", 1)])
    O["MEJAPANCO_Root"].location.x = 0                                    # SMP di kiri menghadap kanan, lawan di kanan
    O[A].location, O[A].rotation_euler = (-.30, 0, 0), (0, 0, R(90))
    O[B_].location, O[B_].rotation_euler = (.30, 0, 0), (0, 0, R(-90))
    for i, (n, az, q) in enumerate((("seri", 0, 0), ("smp_menang", 25, 1), ("smp_kalah", 25, -1))):
        shot(f"0{i+6}_panco_{n}", tg, 1.25, az, 8, f=3, kontrol=[(A, "siap", 1), (B_, "siap", 1), (A, "panco", q), (B_, "panco", -q), (A, "ngotot", 1), (B_, "ngotot", 1), (B_, "marah", 1), (A, "marah", 1)])
elif G == "prestasi":
    K.load(K.PRESTASI, "PROP_PialaRaksasa", "PROP_Medali", "PROP_BuluAyam", "PROP_MapData")
    shot("01_piala", (1.2, 0, .42), 1.0, 12)
    bpy.data.objects["MEDALI_Root"].location.z = .4; shot("02_medali", (2.1, -.1, .27), .5, 10); shot("03_bulu", (2.7, 0, .07), .28, 25)
    for i, q in enumerate((0, 1, 2, 3, 2.45)):
        shot(f"0{i+4}_map{q}", (3.6 - .12 * (q > 0), 0, 0), .85, 0, 62, kontrol=[("MAP_Root", "balik", q)])
elif G == "ruang":
    K.load(K.RUANG, "SET_RuangKepsek"); K.load(K.ASLI, "CHR_KepsekAsli"); K.load(K.AYAM, "CHR_Ayam_SMP")
    O = bpy.data.objects
    r, ay = "KEPSEK_ASLI_Root", O["AYAM_SMP_Root"]
    s.eevee.taa_render_samples = 24
    lampu = lambda *a: None  # noqa: E731
    lamp("Matahari", "AREA", (-1.35, 1.6, 2.2), (.4, -.6, .4), 40, (1, .94, .82), 1.1, C)
    lamp("Isi", "AREA", (-1.4, -2.2, 2.6), (.2, .9, .9), 75, (1, .95, .88), 1.8, C)
    lamp("Atas", "AREA", (.4, .4, 2.8), (.3, .8, 0), 28, (1, .93, .84), 1.6, C)
    O[r].location, ay.location.x = (0, 1.05, 0), 9
    shot("01_lebar", (0, .6, 1.25), 3.4, 0, 6, lens=24, kontrol=[(r, "duduk", 1)])
    O[r].location = (0, .98, 0)
    shot("02_S20_tunjuk", (.15, .9, 1.38), 1.5, -14, -8, lens=50, kontrol=[(r, "tunjuk", 1), (r, "mouth_open", .7), (r, "gorengan", 1)])
    O[r].location = (0, 1.05, 0)
    ay.location, ay.rotation_euler = (-.55, .70, .76), (0, 0, R(55))
    shot("03_S23_robek", (-.05, .8, 1.15), 1.35, 0, 3, lens=50, kontrol=[(r, "duduk", 1), (r, "robek", 1), (r, "kedip", .45), (r, "angguk", .3), ("AYAM_SMP_Root", "tepuk", 1)])
    shot("04_pintu", (1.7, .2, 1.3), 2.6, -48, 4, lens=28); shot("05_lemari", (1.28, 1.6, 1.4), 1.7, 0, 2, lens=50)
elif G == "kelas":
    N = ("JamDinding", "Penghapus", "Tas_MERAH", "Tas_BIRU", "Tas_KUNING", "Komik", "KartuNilai", "TulisanPapan", "Gorengan")
    K.load(K.KELAS, *["PROP_" + n for n in N])
    O = bpy.data.objects
    for i, n in enumerate(("JAM", "PENGHAPUS", "TAS_MERAH", "TAS_BIRU", "TAS_KUNING", "KOMIK", "NILAI", "TULISAN", "GORENGAN")):
        O[n + "_Root"].location = (i * 3, 0, .5 if n in ("JAM", "TULISAN") else 0)
    shot("01_jam", (0, 0, .53), .75, 12, 4); shot("02_jam_balik", (0, 0, .53), .75, 168, 20)
    shot("03_penghapus", (3, 0, .03), .26, 20, 25)
    O["TAS_BIRU_Root"].location = (6.36, .05, 0); O["TAS_KUNING_Root"].location = (5.64, .05, 0)
    shot("04_tas", (6, 0, .2), 1.15, 12, 10); shot("05_tas_belakang", (6, 0, .2), 1.15, 160, 12, f=5, kontrol=[(f"TAS_{w}_Root", "ayun", 1) for w in ("MERAH", "BIRU", "KUNING")])
    K.set("KOMIK_Root", "buka", 1); shot("06_komik", (15, 0, .11), .42, 0, 8)
    shot("07_nilai", (18, 0, .15), .5, 10); shot("08_tulisan", (21, 0, .53), 1.2, 0, 0)
    shot("09_gorengan", (24, 0, .08), .42, 20, 28); shot("10_gorengan_sebar", (24, 0, .1), 1.0, 20, 28, kontrol=[("GORENGAN_Root", "sebar", .5)])
elif G == "alat":
    K.load(K.ALAT, *["PROP_" + n for n in ("TabungOksigen", "PiringKabel", "HP", "Proyektor", "LayarProyektor", "Sumpit")])
    K.load(K.BEL, "PROP_BelSekolah")
    O = bpy.data.objects
    for i, n in enumerate(("OKSIGEN", "PIRING", "HP", "PROYEKTOR", "LAYAR", "SUMPIT")):
        O[n + "_Root"].location = (i * 4, 0, .2 if n in ("HP", "SUMPIT") else 0)
    O["BEL_Root"].location.x = 40
    shot("01_oksigen", (.1, 0, .58), 1.3, 12, 6)
    O["OKSIGEN_Ujung"].location = (-.42, -.35, .95); shot("02_oksigen_ditarik", (-.05, 0, .62), 1.4, 12, 6, f=5, kontrol=[("OKSIGEN_Root", "goyang", 1), ("OKSIGEN_Root", "isi", .15)])
    shot("03_piring", (4, 0, .02), .46, 10, 38)
    h = "HP_Root"
    K.set(h, "nyala", 1); shot("04_hp", (8, 0, .2), .23, 12, 6); K.set(h, "nyala", 1)
    shot("05_hp_geser", (8, 0, .2), .23, 0, 4, kontrol=[(h, "geser", 1.5)]); shot("06_hp_belakang", (8, 0, .2), .23, 155, 6)
    shot("07_hp_portal", (8, 0, .2), .23, 12, 6, kontrol=[(h, "portal", 1)])
    shot("08_proyektor", (12, 0, .06), .46, 25, 18)
    for i, q in enumerate((0, 2)): shot(f"{i+9:02d}_layar{q}", (16, 0, 1.05), 2.5, 10, 4, kontrol=[("LAYAR_Root", "geser", q)])
    shot("11_sumpit", (20, -.1, .2), .62, 40, 30)
    b = O["BEL_Root"]                                     # tebal bel di antara dua sumpit: bel tegak lurus arah sumpit
    bpy.context.view_layer.update()
    P = [b.matrix_world.inverted() @ o.matrix_world @ V(c) for o in K.bpy.data.collections["PROP_BelSekolah"].all_objects if o.type == "MESH" and not o.hide_render for c in o.bound_box]
    print("QA bel", [round(min(p[k] for p in P), 3) for k in range(3)], [round(max(p[k] for p in P), 3) for k in range(3)])
    b.location, b.rotation_euler = (20, -.33, .03), (0, 0, R(90))
    for nm, az in (("12_sumpit_bel", 75), ("13_sumpit_bel_depan", 15)): shot(nm, (20, -.2, .12), .9, az, 12, kontrol=[("SUMPIT_Root", "jepit", .55)])
elif G == "masker":
    K.load(K.SISWA, "CHR_STU00", "CHR_STU01"); K.load(K.ALAT, "PROP_MaskerSelam")
    bpy.context.view_layer.update()
    O = bpy.data.objects
    K.pasang_masker("STU01")
    t = O["MASKER_Root"].matrix_world.translation.copy()
    for i, (az, k) in enumerate(((0, {}), (35, {}), (90, {}), (-60, {"uap": 1, "kembang": 1}))): shot(f"0{i+1}_az{az}", t, .62, az, 4, kontrol=[("MASKER_Root", q, v) for q, v in k.items()])
    K.pasang_masker("STU00"); shot("05_rambut_panjang", O["MASKER_Root"].matrix_world.translation.copy(), .62, 35, 4)
elif G == "cangkok":
    K.load(K.MINI, "CHR_KepsekMini_JULE")
    r = "KEPSEK_JULE_Root"
    bpy.data.objects[r].location.z = .43
    sph("QA_Kepala", (0, 0, .22), (.215, .215, .215), clay("QA_Kulit", (236, 226, 212), .7), C)
    for i, c in enumerate((.06, .16, .28, .40, .50, .58, .66, .74, .82, .88, .94, 1)):
        shot(f"{i+1:02d}_c{int(c*100):03d}", (0, 0, .60), .72, 14, 6, f=1 + i * 14, kontrol=[(r, "cangkok", c), (r, "kedip", float(c < .9))])
        bpy.data.objects[r]["cangkok"] = 1.
else:
    K.load(K.TOKOH, "CHR_jule_kerudung", "CHR_asep", "CHR_Abel")
    K.load(K.MINI, *[f"CHR_KepsekMini_{p}" for p in K.DUDUK])
    bpy.data.objects["JULEK_Root"].location.x, bpy.data.objects["ASEP_Root"].location.x = -.62, .62
    for p in K.DUDUK:
        o = K.pasang(p); print("QA", p, [round(q, 3) for q in o.matrix_world.translation], o.parent.name, o.parent_bone)
    L = [("KEPSEK_JULE_Root", "lipat", 1), ("KEPSEK_ASEP_Root", "bunyi", 1), ("KEPSEK_ABEL_Root", "baterai", 1), ("KEPSEK_ABEL_Root", "batu", 1)]
    BAG = sys.argv[-1]
    if BAG == "a": shot("01_bertiga", (0, 0, 1.52), 2.05, 0, 2, f=8, lens=50, kontrol=L)
    for i, (p, x, z) in enumerate(() if BAG == "a" else (("JULE", -.62, 1.70), ("ASEP", .62, 1.76), ("ABEL", 0, 1.76))):
        shot(f"0{2*i+2}_{p}_depan", (x, 0, z), 1.05, 12, 4, f=8, kontrol=L)
        shot(f"0{2*i+3}_{p}_samping", (x, 0, z), 1.05, 90 if p == "ASEP" else -90, 4, f=8, kontrol=L)
    if BAG != "a": sys.exit(0)
    O = bpy.data.objects
    O["JULEK_Head"].rotation_euler = (R(18), 0, R(12)); O["ASEP_Head"].rotation_euler = (R(-15), R(12), 0)
    b = O["ABEL_Rig"].pose.bones[O["KEPSEK_ABEL_Root"].parent_bone]; b.rotation_mode = "XYZ"; b.rotation_euler = (R(20), 0, R(10))
    shot("08_kepala_miring", (0, 0, 1.52), 2.05, 0, 2, f=8, lens=50, kontrol=L)
