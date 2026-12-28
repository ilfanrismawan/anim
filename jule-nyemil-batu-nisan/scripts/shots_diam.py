"""Gambar uji diam per shot (momen puncak tiap shot), belum animasi.
blender -b -t 2 --factory-startup --python-exit-code 1 -P scripts/shots_diam.py -- [--skala 50] [--sampel 16] S01 S02 ..."""
import sys
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from scene_nisan import *  # noqa
OUT = ROOT / "qa" / "shots"
K = V((-.50, 0, .29))                    # kasur yang dipakai (permukaan atas)
AK = V((-.5, .5, 0))                     # aquarium di kuburan


# ================= KAMAR
def kamar(malam=False, kasur=True):
    baru((.012, .016, .035), 1.)
    muat("SET_kamar_gamer", "ENV_Plafon", "ENV_HiasKamar"); taruh("PLAFON_Root", (0, 0, 2.77))
    nyala = bpy.data.materials.new("LampuPlafonNyala"); nyala.use_nodes = True; b = nyala.node_tree.nodes["Principled BSDF"].inputs
    b["Emission Color"].default_value, b["Emission Strength"].default_value = (1, .80, .52, 1), 0 if malam else 3
    O("SET_CeilLamp").data.materials.clear(); O("SET_CeilLamp").data.materials.append(nyala)
    sembunyi(lambda n: n.startswith(("KASUR_ASEP", "KASUR_MANEH", "PROP_Camilan", "TD_Rug", "CHAIR_")) or (not kasur and n.startswith(("KASUR", "PROP_Lampu"))))
    if malam:
        O("PROP_Lampu_Light").data.energy = 0
        lampu((1.7, .5, 1.9), (-.5, 0, .3), 60, (.42, .56, 1), .9)
    else:
        lampu((-1.6, -1.2, 2.3), (-.3, .8, .8), 22, (1, .74, .5), 1.2); lampu((.2, .9, 2.5), (-.2, 2, 1.4), 16, (1, .80, .58), 1.2)


def di_kasur(pose_, expr, rz=0, **k):
    """Jule duduk di kasur (rok menutup kaki)."""
    jule(pose_, expr, K + V((0, .15, -.42)), (0, 0, rz), **k)


def tangan(s):
    """Lewat siku: tangan disembunyikan saat jadi dugong, jadi matriksnya basi."""
    return T(f"JULE_Elbow_{s}", (0, 0, -.22))


def nisan_di_tangan(sc=.55, gigit=2, dz=-.20, dy=-.07, miring=-12):
    N.set("NISAN_Root", "gigit", gigit)
    t = (tangan("L") + tangan("R")) / 2
    rz = math.degrees(O("JULE_Root").rotation_euler.z)
    maju = Euler((0, 0, R(rz))).to_matrix() @ V((0, dy, 0))
    taruh("NISAN_Root", t + maju + V((0, 0, dz)), (miring, 0, rz), sc)


def nisan_diam(gigit, loc, rot=(0, 0, 0), sc=.6):
    """Salinan beku nisan bekas gigitan; NISAN_Root sendiri tetap bebas dipakai setelahnya."""
    N.set("NISAN_Root", "gigit", gigit); taruh("NISAN_Root", loc, rot, sc); segar()
    dg = bpy.context.evaluated_depsgraph_get()
    for o in list(bpy.data.collections["PROP_NisanCamilan"].objects):
        e = o.evaluated_get(dg)
        if o.type != "MESH" or e.hide_render:
            continue
        c = bpy.data.objects.new("NisanDiam_" + o.name, bpy.data.meshes.new_from_object(e))
        c.matrix_world = e.matrix_world.copy(); bpy.context.scene.collection.objects.link(c)


def S01():
    kamar(); muat("CHR_jule", "PROP_NisanCamilan")
    di_kasur("gigit_nisan", "neutral", 12); nisan_di_tangan(.5, 1)
    m = T("JULE_Head", MATA); tiga(m, -30, 30, fill=12); kamera("S01", m, 30, 3, .95)


def S02():
    kamar(); muat("CHR_jule", "PROP_NisanCamilan")
    nisan_diam(3, K + V((.40, -.44, .04)), (-72, 0, -30), .55); nisan_diam(2, K + V((-.38, -.46, .04)), (-76, 0, 34), .55); nisan_diam(3, K + V((-.46, .02, .02)), (-10, 0, 40), .5)
    di_kasur("gigit_nisan", "neutral", -8); nisan_di_tangan(.62, 3, -.27, -.10, -22)
    m = T("JULE_Head", MATA); tiga(m, -30, 26); kamera("S02", m + V((0, -.1, -.1)), 14, 40, 1.75)


def S03():
    kamar(); muat("CHR_jule", "PROP_GigiRontok")
    di_kasur("kaku", "ketawa", 0, ompong=1)
    m = T("JULE_Head", MULUT)
    taruh("GIGI_Root", (0, 0, 0))
    for i, p in enumerate(((-.05, -.12, -.10), (.05, -.16, -.19), (.0, -.10, -.27))):
        o = O(f"Gigi_{i}"); d = m + V(p) - o.matrix_world.translation
        for q in [x for x in bpy.data.objects if x.name.startswith(f"Gigi_{i}")]:
            if q.parent is None or not q.parent.name.startswith("Gigi_"):
                q.location += O("GIGI_Root").matrix_world.to_3x3().inverted() @ d
    segar(); tiga(m, -30, 14); kamera("S03", m, 10, -14, .62)


def S04():
    kamar(); muat("CHR_jule", "CHR_bapak")
    di_kasur(gabung("kaku", Head=(0, -9, -26)), "jule_pout")
    m = T("JULE_Head", MATA)
    orang("BPK", "berdiri", loc=(m.x - .33, m.y - .62, -.10), rz=150)
    tiga(m, 30, 24); kamera("S04", m, 0, 2, 1.2)


def S05():
    kamar(); muat("CHR_jule", "CHR_bapak", "PROP_NisanCamilan", "PROP_SelimutNisan")
    jule(gabung("kaku", Shoulder_R=(-72, 0, 8), Elbow_R=(-14, 0, 0), Head=(6, 0, 0)), "ketawa", K + V((-.30, -.1, -.42)), (0, 0, 62), ompong=1)
    taruh("NISAN_Root", K + V((.20, .0, 0)), (0, 0, -14), 1.0); taruh("SELIMUT_Root", K + V((.20, .0, -.01)), (0, 0, -14), .92)
    orang("BPK", "ulur", loc=(.26, .18, 0), rz=-52, brow_worry=1)
    m = T("JULE_Head", MATA); tiga(m + V((.4, 0, -.2)), -25, 40, r=2); kamera("S05", m, -4, 4, 2.95)


def S10():
    kamar(); muat("CHR_jule")
    jule(gabung("kaku", Head=(16, 0, 6), Shoulder_L=(-32, 0, 6), Elbow_L=(-82, 0, -38), Shoulder_R=(-10, 0, -40), Elbow_R=(-60, 0, 10)), "kaget", (.35, -.35, 0), (0, 0, -10), dingin=1)
    m = T("JULE_Head", MATA); tiga(m + V((0, 0, -.3)), 30, 34); lampu(m + V((.2, -1, -.6)), m + V((0, 0, -.6)), 8, (.35, .65, 1), .4)
    kamera("S10", m, -26, 2, 1.65)


def S11():
    kamar(); muat("CHR_jule")
    jule(gabung("kaku", Head=(-8, 0, 0), Shoulder_R=(-55, 0, 22), Elbow_R=(-105, 0, 8)), "ketawa", (.35, -.35, 0), (0, 0, 22), bau=1, bau_fase=.3)
    m = T("JULE_Head", HIDUNG); tiga(m, -35, 24); kamera("S11", m, -26, -15, 1.2, uv=(.42, .60))


def S12():
    kamar(); muat("CHR_jule")
    jule("kaku", "neutral", (.3, -.3, 0), marmer=1, marmer_baju=.5)
    m = T("JULE_Head", (0, -.27, .2)); tiga(m, -40, 26, (1, .97, .92), 60, (.8, .9, 1), 4); kamera("S12", m, 10, 2, 1.25)


def rebah(expr="kaget", z=.13, **k):
    jule("kaku", expr, K + V((0, -.72, z)), (-90, 0, 0), marmer=1, **k)


def S13():
    kamar(True); muat("CHR_jule", "PROP_Nyamuk"); rebah()
    m = T("JULE_Head", MATA)
    p = T("JULE_Head", (.135, -.245, .13)); taruh("NYAMUK_Root", p, (0, 0, 200), 1.7); N.set("NYAMUK_Root", "bengkok", 1)
    lampu(m + V((-.8, -.6, 1.2)), m, 14, (.6, .72, 1), .6); lampu(m + V((.9, .5, .5)), m, 8, (1, .8, .6), .4)
    kamera("S13", m, 0, 86, 1.45)


def S14():
    kamar(kasur=False); muat("CHR_ibu", "CHR_bapak", "PROP_Sendok")
    orang("IBU", "bungkuk", loc=(-.26, .55, 0), rz=10, mouth_open=.7, brow_worry=1)
    orang("BPK", "sendok", loc=(.27, .60, 0), rz=-12, mouth_open=.5, brow_worry=1)
    h = tulang("BPK", "hand.R"); taruh("SENDOK_Root", h + V((-.01, -.06, -.13)), (22, 0, 12), 1.25)
    m = (wajah("IBU") + wajah("BPK")) / 2; w = wajah("IBU")
    lampu(m + V((-.5, -1., -.35)), m, 16, (1, .86, .7), .6); lampu(m + V((.6, -.9, .4)), m, 10, (.55, .68, 1), .6)
    kamera("S14", w, 6, -48, 1.4)


def S15():
    kamar(); muat("CHR_jule", "CHR_ibu"); rebah(ukiran=1)
    m = T("JULE_Head", DAHI)
    orang("IBU", "bungkuk", loc=(m.x + .72, m.y - .55, 0), rz=205)
    lampu(m + V((-.7, -.3, .9)), m, 14, (1, .86, .68), .3); lampu(m + V((.7, .6, .6)), m, 8, (.5, .65, 1), .5)
    kamera("S15", m, 16, 62, .95)


def S16():
    kamar(); muat("CHR_jule"); rebah(ukiran=1)
    m = T("JULE_Head", DAHI)
    lampu(m + V((-.75, .1, .28)), m, 9, (1, .88, .7), .12); lampu(m + V((.5, -.3, .9)), m, 4, (.6, .72, 1), .6)
    kamera("S16", m, 0, 84, .62)


# ================= RUMAH SAKIT
def rs(**k):
    baru((.3, .33, .38)); muat("SET_RumahSakit", "ENV_Plafon"); taruh("PLAFON_Root", (0, 0, 3.0))
    for a, b in k.items():
        N.set("RS_Root", a, b)


def jule_rs(expr="kaget"):
    jule("kaku", expr, (.78, .35, .92), (-90, 0, 90), marmer=1, ukiran=1)


def S17():
    rs(); muat("CHR_jule", "CHR_ibu", "CHR_bapak")
    jule("kaku", "kaget", (-1.12, -1.06, .98), (0, 90, 0), marmer=1, ukiran=1)
    orang("BPK", "gotong", loc=(.0, -.74, 0), rz=90, mouth_open=.8, brow_worry=1); orang("IBU", "gotong", loc=(-.78, -.74, 0), rz=90, mouth_open=.8, brow_worry=1)
    m = T("JULE_Head", (0, 0, .2)); lampu((-.6, -2.6, 2.6), (-.4, -.9, 1), 45, (1, .97, .92), 1.5)
    kamera("S17", V((-.36, -1., 1.35)), -8, -3, 3.4)


def S18():
    rs(pindai=1); muat("CHR_jule", "CHR_dokter"); jule_rs()
    N.pose("DOKTER", "tolak"); N.expr("DOKTER", "kaget"); taruh("DOKTER_Root", (.95, -.42, 0), (0, 0, -22))
    m = T("DOKTER_Head", MATA); tiga(m, 25, 12, (1, .97, .92), 20, (.7, .85, 1), 3); kamera("S18", m, -24, -9, 1.3)


def S19():
    rs(pindai=0, hasil=1, alarm=1); muat("CHR_jule"); jule_rs()
    kamera("S19", (.62, 1.5, 1.79), 7, 0, 2.5)


def S20():
    rs(pindai=1, hasil=1); muat("CHR_jule", "CHR_Kipas", "PROP_HP_Kipas"); jule_rs()
    hp = [o for o in bpy.data.collections["PROP_HP_Kipas"].objects if o.parent is None]     # HP tidak terikat ke KIPAS_Root
    asal = {o: o.matrix_world.copy() for o in hp}
    taruh("KIPAS_Root", (-1.18, -.58, 0), (0, 0, 16), 1.12)
    for o in hp:
        o.matrix_world = O("KIPAS_Root").matrix_world @ asal[o]
    m = T("KIPAS_Root", (0, -.1, 1.13)); lampu((-1, -2.4, 2.4), (0, 0, 1), 30, (1, .96, .9), 1.2); kamera("S20", m, 10, 20, 2.75)


# ================= KELURAHAN
def kel():
    baru((.3, .33, .38)); muat("SET_Kelurahan", "ENV_Plafon"); taruh("PLAFON_Root", (0, 0, 3.0))


def S21():
    kel(); muat("CHR_petugas", "CHR_ibu", "CHR_jule")
    N.pose("PETUGAS", "tolak"); N.expr("PETUGAS", "kaget"); taruh("PETUGAS_Root", (0, .92, 0))
    jule("kaku", "kaget", (.46, -.62, -.12), (0, -9, -16), marmer=1, ukiran=1)
    orang("IBU", "ulur", loc=(-.40, -.86, -.12), rz=168)
    m = T("PETUGAS_Head", MATA); lampu((.6, -2.2, 2.4), m, 26, (1, .93, .82), 1); kamera("S21", m, 2, 7, 3.0, uv=(.52, .69))


def meja_maju(d):
    """Khusus CU dari atas: tepi depan meja loket dimajukan supaya lantai tidak ikut masuk gambar; bantal & stempel pindah ke bawah KTP."""
    o = O("KEL_MejaAtas"); o.data = o.data.copy(); m = o.matrix_world; mi = m.inverted()
    for v in o.data.vertices:
        w = m @ v.co
        if w.y < .27:
            v.co = mi @ (w - V((0, d, 0)))
    for n, g in (("KEL_BantalStempel", (-.68, -.49, 0)), ("KEL_StempelAlas", (-.52, -.56, 0)), ("KEL_StempelLeher", (-.52, -.56, 0)), ("KEL_StempelKepala", (-.52, -.56, 0))):
        w = O(n).matrix_world.copy(); w.translation += V(g); O(n).matrix_world = w
    segar()


def S22():
    kel(); muat("PROP_KTP", "PROP_NasiKuning"); N.set("KTP_Root", "nasi", 0)
    taruh("KTP_Root", (0, .10, 1.045), (-84, 0, 0)); taruh("NASI_Root", (0, .27, 1.032), (0, 0, 0), .95)
    p = O("KTP_Pivot"); an = [(c, c.matrix_world.copy()) for c in p.children]; w = p.matrix_world.copy(); w.translation = T("KTP_Kartu"); p.matrix_world = w; segar()   # titik putar aset ada 3,4 m dari kartu
    for c, m in an:
        c.matrix_world = m
    segar()
    meja_maju(.75)
    for o in bpy.data.lights:
        o.energy *= .6
    lampu((-.6, -.8, 2.2), (0, 0, 1), 7, (1, .92, .8), .8)
    sembunyi(lambda n: n.startswith("KEL_") and any(k in n for k in ("Kipas", "Loket", "Plang"))); kamera("S22", (0, .30, 1.06), 0, 74, 1.24, lensa=50, uv=(.455, .71))


def S23():
    kel(); muat("CHR_jule")
    jule("kaku", "neutral", (0, -.75, 0), marmer=1, ukiran=1, sein_L=1, sein_R=1, air_terjun=1, aliran=.4)
    m = T("JULE_Head", MATA); tiga(m, -35, 22, (1, .93, .84)); kamera("S23", m, 0, 2, 1.62)


# ================= KUBURAN
def kub(waktu="malam", rumah=1.):
    baru(); muat("SET_KuburanBelakang", "ENV_Luar"); N.set("ENV_Root", "lampu", 0 if waktu == "pagi" else 1)
    N.set("KUB_Root", "lampu_rumah", rumah)
    if waktu == "malam":
        langit((.030, .050, .110), (.008, .014, .040), 1., .9, (.085, .115, .20))
    elif waktu == "senja":
        langit((.62, .26, .17), (.055, .065, .19), .9, .25, (.80, .40, .30)); N.set("KUB_Root", "bulan", .25)
        lampu((6, 4, 1.6), (0, 0, 1), 1.6, (1, .5, .28), 3, "SUN")
    else:
        langit((.95, .66, .42), (.20, .38, .70), .75, 0, (1., .93, .84)); N.set("KUB_Root", "bulan", 0); N.set("KUB_Root", "lampu_rumah", 0); O("KUB_BulanBola").hide_render = True
        lampu((-5, -4, 4), (0, 0, 1), 3.0, (1, .80, .55), 2, "SUN")


def jk(pose_, expr, loc, rz=0, **k):
    jule(pose_, expr, loc, (0, 0, rz), **k)


def S06():
    kub(); muat("CHR_jule"); jk("gigit_nisan", "kaget", (.05, -.62, .02), 14); muat("PROP_NisanCamilan"); nisan_di_tangan(.62, 1, -.27, -.09)
    m = T("JULE_Head", MATA); lampu(m + V((-1.4, -1.6, .9)), m, 34, (1, .82, .6), .8); lampu(m + V((.5, -1.5, .2)), m, 12, (1, .86, .7), .5); lampu(m + V((1.2, 1.4, .9)), m, 34, (.45, .6, 1), .6)
    kamera("S06", m, 24, 20, 4.3)


def S07():
    kub(); muat("CHR_jule", "PROP_NisanCamilan")
    jk(gabung("kaku", Head=(16, 6, -10), Shoulder_R=(-62, 0, 4), Elbow_R=(-40, 0, 20), Shoulder_L=(-38, 0, -4), Elbow_L=(-95, 0, -40)), "jule_pout", (.10, -.75, .02), -8)
    h = T("JULE_Hand_R"); taruh("NISAN_Root", h + V((.06, -.12, -.50)), (0, 0, 186), .85)
    m = T("JULE_Head", MATA); tiga(m, -30, 26); kamera("S07", m, 12, -13, 1.35)


def S08():
    kub(); muat("CHR_jule", "PROP_NisanCamilan"); jk("gigit_nisan", "neutral", (.2, -.7, .02), -58); nisan_di_tangan(.62, 3, -.27, -.10, -16)
    m = T("JULE_Head", MULUT); tiga(m, -40, 22); kamera("S08", m, -8, 2, 1.3)


def S09():
    kub(); muat("CHR_jule", "PROP_NisanCamilan")
    for i, x in enumerate((-.34, .06, .46)):                      # barisan yang sudah habis digigit
        nisan_diam((3, 2, 3)[i], (x, -.40 + .62 * i, .03), (0, 0, (8, -6, 4)[i]), .85)
    jk("gigit_nisan", "neutral", (-.95, .15, .02), 98); nisan_di_tangan(.62, 2, -.27, -.09)
    t = T("JULE_Head", (0, .2, .15)); lampu((1.6, -2.6, 2), (-.3, -.6, .9), 60, (.55, .68, 1), .8); kamera("S09", t, 14, 3, 2.9)


def aku(lumut=1, jule_=True, waktu="malam", pose_="melayang", expr="jule_pout", loc=(0, -.02, .56), rot=(0, 0, 0), fase=.35, **k):
    kub(waktu); muat("PROP_Akuarium"); taruh("AKUARIUM_Root", AK)
    N.set("AKUARIUM_Root", "gelembung_fase", fase); N.set("AKUARIUM_Root", "lumut", lumut)
    O("KUB_Nisan1").hide_render = True; sembunyi(lambda n: n.startswith("KUB_Gundukan1"))
    if jule_:
        muat("CHR_jule"); jule(pose_, expr, AK + V(loc), rot, **{"marmer": .6, "lumut": 1, **k})


def tanpa_kaca():
    """CU: kaca depan disembunyikan supaya gambar tidak pucat."""
    sembunyi(lambda n: n.startswith("Aku_KacaDepan"))


def S24():
    aku(.2, waktu="senja", expr="cemberut", loc=(0, -.02, .74), fase=.6)
    N.set("JULE_Root", "lumut", 0)
    m = T("JULE_Head", MATA); lampu(AK + V((-1.6, -3, 1.6)), AK + V((0, 0, 1.2)), 30, (1, .72, .5), 1); kamera("S24", m, 22, -7, 3.0)


def S25():
    aku(1, waktu="senja")
    tanpa_kaca(); m = T("JULE_Head", MATA); lampu(m + V((-.9, -1.9, .3)), m, 16, (1, .86, .72), .6); kamera("S25", m, -24, 2, 1.45)


def S26():
    aku(1); muat("CHR_PakWowo", "PROP_Senter"); sembunyi(lambda n: n.startswith(("Centong", "CENTONG")))
    orang("WOWO", "senter", loc=(.55, -2.6, 0), rz=-6, ganti=dict(head=(.18, -.05, 1), upperarm_R=(-.10, -.45, -.85), forearm_R=(.65, -.65, .35), hand_R=(-.3, -.8, .3)), galak=0, frown=.2, look_x=-.6)
    taruh("SENTER_Root", tulang("WOWO", "hand.R") + V((-.02, .0, -.01)), (0, 0, -62), 1.5)
    m = wajah("WOWO"); tiga(m, 28, 20, (1, .84, .62), 40); kamera("S26", m, 4, 1, 1.62, uv=(.56, .70))


def S27():
    aku(1, pose_="gigit_nisan", expr="neutral"); muat("CHR_PakWowo", "PROP_NisanCamilan"); nisan_di_tangan(.72, 2, -.32, -.15); tanpa_kaca(); sembunyi(lambda n: n.startswith(("Centong", "CENTONG")))
    orang("WOWO", "berdiri", loc=(-.60, -1.32, 0), rz=165)
    m = T("JULE_Head", MATA); lampu(m + V((.3, -1.6, .2)), m, 12, (.8, .95, 1), .5); lampu((-2.4, -3, 2), (-1, -1.45, 1.3), 16, (.5, .64, 1), .6)
    kamera("S27", m, 6, 2, 3.0)


def S28():
    aku(1, pose_=gabung("melayang", Shoulder_R=(-120, 0, -30), Elbow_R=(-45, 0, 0)), expr="ketawa", ompong=1, loc=(0, -.10, .56))
    tanpa_kaca(); m = T("JULE_Head", MATA); lampu(m + V((-.6, -1.6, .3)), m, 14, (1, .92, .84), .5); kamera("S28", m, 0, 0, 1.1)


def S29():
    aku(.6, loc=(-.50, .02, .56), rot=(0, 0, 0)); muat("CHR_ibu", "CHR_bapak", "CHR_PakWowo"); tanpa_kaca(); sembunyi(lambda n: n.startswith(("Centong", "CENTONG")))
    c = AK + V((.08, -1.35, 0))
    orang("IBU", "hormat", loc=c + V((-.10, 0, 0)), rz=180, brow_worry=.3); orang("BPK", "hormat", loc=c + V((.28, -.06, 0)), rz=176); orang("WOWO", "hormat", loc=c + V((.60, .10, .08)), rz=186, galak=0, frown=0, smile=.6)
    m = wajah("IBU"); lampu(m + V((.2, 1.0, .5)), m, 45, (.8, .92, 1), .8); lampu(m + V((.6, -1.8, .9)), m, 30, (.5, .62, 1), .5)
    kamera("S29", m, 178, 0, 2.25, tembus=False, uv=(.74, .66))


def kursi(P, warna, tanah=0.):
    """Kursi plastik hajatan pas di bawah tokoh yang berpose duduk."""
    from lib_nisan import box, clay, empty
    segar(); rig = O(f"{P}_Rig"); W = rig.matrix_world; b = rig.pose.bones
    a, d = (W @ b["thigh.L"].head + W @ b["thigh.R"].head) / 2, (W @ b["shin.L"].head + W @ b["shin.R"].head) / 2
    maju = (d - a).to_2d().normalized(); e = empty(f"KURSI_{P}", (a.x, a.y, tanah), bpy.context.scene.collection)
    e.rotation_euler = (0, 0, math.atan2(maju.y, maju.x) + math.pi / 2)      # depan kursi = -Y lokal
    m = clay(f"KursiPlastik_{P}", warna, .38); z = a.z - tanah - .11; c = bpy.context.scene.collection
    def k(n, loc, sz, rot=(0, 0, 0)):
        o = box(f"KURSI_{P}_{n}", (0, 0, 0), sz, m, c, e, .012); o.matrix_parent_inverse.identity(); o.location, o.rotation_euler = loc, rot; return o
    k("Dudukan", (0, -.10, z), (.40, .40, .035))
    for x in (-1, 1):
        for y in (-.27, .07):
            k(f"Kaki{x}{y}", (x * .17, y, z / 2), (.04, .04, z))
        k(f"Tiang{x}", (x * .17, .17, z + .17), (.04, .035, .36), (R(-8), 0, 0))
    for i in range(3):
        k(f"Sandar{i}", (0, .165 + .012 * i, z + .14 + .085 * i), (.36, .022, .06), (R(-8), 0, 0))
    segar()


def S30():
    aku(1, pose_="pidato", expr="kaget", loc=(0, -.05, .60)); muat("PROP_MimbarPidato", "CHR_ibu", "CHR_bapak", "CHR_PakWowo"); sembunyi(lambda n: n.startswith(("Centong", "CENTONG")))
    taruh("MIMBAR_Root", AK + V((.06, -1.2, 0)), (0, 0, 0), .82); N.set("MIMBAR_Root", "lampu_mic", 1)
    c = AK + V((0, -2.45, -.16))
    orang("IBU", "duduk", "tepuk", loc=c + V((-.82, .10, -.25)), rz=172); orang("BPK", "duduk", "tepuk", loc=c + V((-.38, .02, -.25)), rz=176); orang("WOWO", "tepuk", loc=c + V((.70, 0, 0)), rz=188)
    m = T("JULE_Head", MATA); lampu(AK + V((-1.5, -3.2, 3.4)), AK + V((0, -.8, 1)), 110, (1, .84, .6), .5); lampu(AK + V((2, -5, 2.2)), c + V((0, 0, 1.2)), 24, (.5, .64, 1), .8)
    sembunyi(lambda n: n in ("IBU_Hem", "BPK_Hem")); kursi("IBU", (196, 44, 40)); kursi("BPK", (40, 92, 170))
    kamera("S30", m, 0, 7, 6.2)


def S31():
    aku(.6, jule_=False); muat("CHR_jule"); tanpa_kaca()
    jule(gabung("melayang", Head=(-6, 0, 0), Shoulder_L=(-168, 0, 14), Shoulder_R=(-168, 0, -14), Elbow_L=(-8, 0, 0), Elbow_R=(-8, 0, 0)), "neutral", marmer=.6, lumut=1)
    taruh_pusat("JULE_Root", AK + V((-.20, -.02, 1.22)), (0, 52, -4), (0, 0, .92)); O("JULE_Root").scale = [.70] * 3; segar()
    m = T("JULE_Head", MATA); lampu(m + V((-.4, -1.8, .4)), m, 14, (.9, .97, 1), .6); kamera("S31", AK + V((0, -.05, 1.30)), 8, 1, 3.05, uv=(.5, .63))


def S32():
    aku(.3, waktu="pagi", expr="kaget"); tanpa_kaca(); m = T("JULE_Head", MATA)
    lampu(m + V((1.1, -1.5, .5)), m, 16, (1, .82, .55), .4); kamera("S32", m, 14, 0, .46).data.dof.use_dof = False


def S33():
    aku(.3, waktu="pagi", expr="ketawa", pose_=gabung("gigit_nisan", Shoulder_R=(-48, 0, 16), Shoulder_L=(-48, 0, -16), Elbow_R=(-82, 0, 8), Elbow_L=(-82, 0, -8)), loc=(0, .06, .56), dugong=1, moncong=1, kibas=-.4, fase=.7); muat("PROP_NisanCamilan"); nisan_di_tangan(.42, 1, -.12, -.20); tanpa_kaca()
    m = T("JULE_Head", MATA); lampu(m + V((-.8, -2.4, .3)), m, 18, (1, .88, .7), .8); kamera("S33", m, 0, -5, 2.75)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    opt = {"--skala": 50, "--sampel": 16}
    ids = []
    while a:
        x = a.pop(0)
        if x in opt:
            opt[x] = int(a.pop(0))
        else:
            ids.append(x)
    OUT.mkdir(parents=True, exist_ok=True)
    gagal = 0
    for s in ids:
        t0 = time.time()
        try:
            globals()[s]()
            S = bpy.context.scene
            S.render.resolution_percentage, S.eevee.taa_render_samples = opt["--skala"], opt["--sampel"]
            S.render.filepath = str(OUT / f"{s}.png")
            bpy.ops.render.render(write_still=True)
            print(f"JADI {s} {time.time() - t0:.1f}s", flush=True)
        except Exception as e:  # satu shot gagal tidak menghentikan yang lain
            import traceback
            gagal += 1
            print(f"GAGAL {s} {type(e).__name__}: {e} | {traceback.format_exc().splitlines()[-3].strip()}", flush=True)
    sys.exit(1 if gagal else 0)
