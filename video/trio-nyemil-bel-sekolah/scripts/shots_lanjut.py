"""S06-S27. Pemakaian sama dengan shots_anim.py: cek Sxx [frame...] | video Sxx langkah a b"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from adegan_b import *  # noqa
import shots_anim as SA  # noqa: E402
CEK = {"S06": (60, 125, 215), "S07": (40, 100, 165), "S08": (30, 125, 215), "S09": (60, 205), "S10": (20, 85), "S11": (5, 100), "S12": (10, 60), "S13": (20, 90), "S14": (30, 120), "S15": (30, 75, 140), "S16": (60,), "S17": (40, 115), "S18": (20, 80), "S19": (12, 60, 165), "S20": (20, 130), "S21": (10, 50, 85), "S22": (60, 190), "S23": (50, 130, 200), "S24": (80, 180), "S25": (90,), "S26": (70, 155), "S27": (60, 135, 168, 205)}
BELAKANG = ("r3_c2_L", "r3_c2_R", "r3_c3_L", "r3_c3_R", "r4_c2_L", "r4_c2_R", "r4_c3_L", "r4_c3_R")
AB = dict(upperarm_L=(.25, -.55, -.8), forearm_L=(-.35, -1, .05), upperarm_R=(-.25, -.55, -.8), forearm_R=(.35, -1, .05))    # tangan Abel di meja


def abel_duduk(loc, rz=0., k=((1, {}),), perut=0., **muka_):
    """Abel duduk; k = (frame, ganti) di atas pose tangan di meja."""
    orang("ABEL", "duduk", loc=loc, rz=rz, ganti={**AB, **k[0][1]}, perut=perut, **muka_)
    orang_("ABEL", *[(f, "duduk", {**AB, **g}) for f, g in k], loc=loc, rz=rz)
    orang("ABEL", "duduk", loc=loc, rz=rz, ganti={**AB, **k[0][1]})


def tangan_meja(P, x, y=-.33):
    for s, k in (("R", -1), ("L", 1)):
        tangan(P, s, (1, (x + k * .13, y, .765)))


def A06():
    kelas(-.56); muat_tokoh("JULE"); minis("JULE"); siswa(range(9)); n = SA.panjang("S06")
    x = -.30
    pose("JULEK", "sit", (x, .02, 0), 28)
    for i, q in enumerate(BELAKANG):
        P = f"STU0{i}"; a, b, c, d = (62 + i % 3 * 3, 104 + i % 4 * 3, 188 + i % 3 * 3, 216)
        aksi(P, kursi(q), 0, (1, "duduk"), (a, "duduk"), (a + 10, "berdiri"), (b, "berdiri"), (b + 9, "duduk"), (c, "duduk"), (c + 10, "berdiri"), (n + 9, "berdiri"), brow_worry=.8)
        G(f"{P}_Root", lz=[K((a, 0), (a + 10, .06), (b, .06), (b + 9, 0), (c, 0), (c + 10, .06)), HIT(.05, a + 8, c + 8, naik=6, turun=8)])
        prop(f"{P}_Root", "mouth_open", K((a, 0), (a + 8, .8), (b, .3), (c, .2), (c + 8, 1)))
    aksi("STU08", (.50, .02, -.06), -72, (1, "duduk")); tl("STU08", "head", "x", SIN(5, 40))
    # nyerocos: tangan ikut mengibas
    M = lambda t: V((x + .20, -.42, 1.02 + t))  # noqa: E731
    tangan("JULEK", "R", *[(f, V((x - .02, -.40, .98)) + V(d)) for f, d in ((1, (0, 0, 0)), (18, (.10, .02, .10)), (36, (-.05, 0, .0)), (54, (.12, .02, .12)), (76, (0, 0, 0)), (100, (.10, 0, .10)), (124, (-.06, 0, .02)), (150, (.10, .02, .12)), (175, (0, 0, 0)), (200, (.12, 0, .12)), (n, (0, 0, 0)))])
    tangan("JULEK", "L", (1, (x + .22, -.33, .80)))
    muka("JULEK", [(1, "neutral")], [(1, "neutral")] + bicara(8, 100) + bicara(106, 176) + bicara(182, n))
    napas("JULEK"); J("Head", "JULEK", x=SIN(4, 19), y=SIN(5, 43), z=SIN(7, 61)); J("Spine", "JULEK", x=SIN(2.5, 37), z=SIN(4, 71)); kedip(50, 140, P="JULEK")
    b = K((1, 0), (54, 0), (62, 1), (106, 1), (116, 0), (180, 0), (188, 1))
    mini("JULE", bunyi=b, lipat=lambda t: 1 - b(t), mouth_open=lambda t: .8 * b(t), lotot=lambda t: .4 * b(t))
    t = T("JULEK_Head", (0, -.17, .22)); SN.kamera("S06", t, 16, 3, 2.12, uv=(.36, .56)); kam((1, {}), (n, dict(h=2.0)))
    cahaya(t, 16)


def A07():
    kelas(-.56); muat_tokoh("ASEP"); minis("ASEP"); siswa(range(8)); n = SA.panjang("S07"); x = .12
    pose("ASEP", "sit", (x, .02, 0), -10)
    KA.load(KA.KELAS, "PROP_Komik"); taruh("KOMIK_Root", (x - .03, -.42, .86), (-14, 0, -8)); O("KOMIK_Root")["buka"] = 1.
    k = T("KOMIK_Root", (0, 0, .10))
    for s, d in (("R", -1), ("L", 1)):
        tangan("ASEP", s, (1, k + V((d * .15, .03, -.04))), (70, k + V((d * .15, .03, -.04))), (82, k + V((d * .15, .03, -.10))))
    for i, q in enumerate(BELAKANG):
        P = f"STU0{i}"; p = kursi(q); a = 118 + i * 3
        aksi(P, p, 0, (1, "duduk"), (a, "duduk"), *langkah(a + 8, n + 8), mouth_open=.6)
        G(f"{P}_Root", rz=K((a, 0), (a + 8, -72)))
        pindah(P, (a, p[0], p[1], p[2]), (a + 8, p[0], p[1] - .12, .02), (a + 62, p[0] - 2.6, p[1] - .75, .02), lompat=.05)
    uang = bahan("Uang", (.25, .55, .30), .7)
    for P in ("STU00", "STU02", "STU03", "STU05"):
        tl(P, "upperarm.R", "x", K((112, 0), (126, 60)))
        segar(); o = kotak("Uang", SN.tulang(P, "hand.R"), (.13, .006, .065), uang); tempel_tulang(o.name, P, "hand.R")
    ex("ASEP", (1, "neutral"), (68, "ketawa"))
    g = K((1, 0), (66, 0), (74, 1))
    J("Head", "ASEP", x=[K((1, 9), (30, 12), (62, 14), (74, -16), (110, -10), (n, -12)), lambda t: 5 * g(t) * math.sin(t * .75)], z=lambda t: 1.4 * (1 - g(t)) * math.sin(t * .9) * min(1, max(0, (t - 26) / 30)))
    J("Spine", "ASEP", x=[K((62, 0), (74, -7)), lambda t: 2.2 * g(t) * math.sin(t * .75 + .5)]); G("ASEP_Root", lz=lambda t: .012 * g(t) * abs(math.sin(t * .375)))
    kedip(20, 48, P="ASEP")
    b = K((1, 0), (112, 0), (120, 1))
    mini("ASEP", bunyi=b, lipat=lambda t: 1 - b(t), lotot=K((66, 0), (72, 1), (112, .4)), mouth_open=b, geleng=lambda t: .5 * g(t) * math.sin(t * .4)); G("KEPSEK_ASEP_Root", rx=lambda t: 5 * g(t) * math.sin(t * .75))
    t = T("ASEP_Head", (0, -.18, .18)); SN.kamera("S07", t, -6, -7, 1.98, uv=(.62, .53)); kam((1, dict(h=2.05)), (64, dict(h=2.0)), (76, dict(h=1.74)), (112, dict(h=1.76)), (128, dict(h=2.1)), (n, dict(h=2.1)))
    cahaya(t, -6); lampu(t + V((-1.4, -.4, .5)), t + V((-1.4, 1.2, 0)), 30, PUTIH, 1.)


def A08():
    kampus(); muat_tokoh("ABEL"); minis("ABEL"); siswa(range(9)); n = SA.panjang("S08"); X, Y = 7.5, -5.75
    ga = dict(upperarm_L=(.3, .05, -1), forearm_L=(.05, -.3, -1), upperarm_R=(-.3, .05, -1), forearm_R=(-.05, -.3, -1))
    tegang = dict(ga, upperarm_L=(.55, .1, -.8), forearm_L=(-.1, -.1, -1), upperarm_R=(-.55, .1, -.8), forearm_R=(.1, -.1, -1), spine=(0, -.08, 1), thigh_L=(-.02, -.25, -1), shin_L=(.06, .3, -1), thigh_R=(.02, -.25, -1), shin_R=(-.06, .3, -1))
    lega = dict(ga, spine=(0, .06, 1), head=(0, .12, 1))
    orang_("ABEL", (1, (), ga), (62, (), ga), (84, (), tegang), (112, (), tegang), (134, (), lega), (n, (), lega), loc=(X, Y, 0), rz=0)
    orang("ABEL", loc=(X, Y, 0), ganti=ga); O("ABEL_Root")["perut"] = .15; gehu((X - .42, Y - .15, .06), 8)
    G("ABEL_Root", lz=[lambda t: .06, K((62, 0), (84, -.03), (112, -.03), (130, 0)), HIT(.05, 101, naik=3, turun=10)])
    tl("ABEL", "head", "z", lambda t: 3.5 * math.sin(t * 1.3) * (80 < t < 100)); prop("ABEL_Root", "brow_up", K((58, 0), (76, 1), (130, 1), (150, .3)))
    prop("ABEL_Root", "smile", K((58, .4), (76, -.7), (112, -.6), (140, .9))); prop("ABEL_Root", "mouth_open", K((96, 0), (101, .8), (120, .2), (150, .1))); prop("ABEL_Root", "blink", lambda t: max(.05, 1 - abs(t - 40) / 5, .95 * (134 < t < 172)))
    debu((X + .05, Y + .28, .82), 100, 9, .42, .055, .25)
    T3 = [r for w in ("MERAH", "BIRU", "KUNING") for r in salin(KA.KELAS, f"PROP_Tas_{w}", f"TAS_{w}", 3)]
    for i in range(9):
        P = f"STU0{i}"; s = -1 if i % 2 == 0 else 1; r = i // 2
        p = (X + s * (.62 + .36 * (r % 3)) + (.2 if i == 8 else 0), Y + (.75, .35, .80, .30, .82)[r], .06); a = 180 + r * 3
        aksi(P, p, s * -25, (1, "berdiri"), (a - 4, "berdiri"), (a + 3, "sorak"), *langkah(a + 9, n + 8)); gendong(P, T3[i])
        ta = O(T3[i]); prop(ta.name, "ayun", K((a, 0), (a + 8, 1)))
        G(f"{P}_Root", rz=K((a, 0), (a + 8, s * 25 + s * 58))); pindah(P, (a, *p), (a + 8, *p), (n + 2, p[0] + s * 2.6, p[1] - 1.2, .06), lompat=.10)
        prop(f"{P}_Root", "mouth_open", K((a - 2, 0), (a + 4, 1))); tl(P, "head", "z", K((1, 0), (100, 0), (108, s * 22), (a, s * 22), (a + 6, 0)))
        prop(f"{P}_Root", "brow_worry", K((98, 0), (106, 1), (a, 1), (a + 6, 0)))
    b = K((1, 0), (166, 0), (176, 1)); h = K((1, 0), (102, 0), (112, 1))
    mini("ABEL", lipat=K((1, 1), (94, 1), (104, 0)), hidung=h, bunyi=b, lotot=K((96, 0), (101, 1), (130, .3)), mouth_open=lambda t: .6 * b(t))
    t = V((X, Y - .15, 1.56)); SN.kamera("S08", t, 0, -3, 3.3, uv=(.5, .62), tembus=False); bpy.context.scene.camera.data.dof.use_dof = False
    kam((1, dict(h=3.25)), (90, dict(h=3.05)), (101, dict(h=2.75)), (174, dict(h=2.75)), (190, dict(h=3.4)), (n, dict(h=3.5)))
    lampu(t + V((-1.4, -2, 1)), t, 60, HANGAT, 1.2); lampu(t + V((1.6, -1.8, .2)), t, 22, PUTIH, 1.6)


def A09():
    kelas(-.52); muat_tokoh("ABEL"); minis("ABEL", lipat=0); siswa(range(4)); n = SA.panjang("S09"); x = .10
    l1 = dict(spine=(0, -.30, 1), neck=(.05, -.55, 1), head=(.22, -.35, 1)); l2 = dict(spine=(0, -.42, 1), neck=(.08, -.7, 1), head=(.30, -.42, 1))
    abel_duduk((x, .05, -.36), -14, ((1, l1), (70, l1), (130, l2), (n, l2)), blink=.45, smile=-.7, brow_up=.6)
    KA.load(KA.ALAT, "PROP_PiringKabel"); taruh("PIRING_Root", (x - .16, -.56, .735), (0, 0, 20)); gehu((x - .40, -.55, .735), 34)
    G("GEHU_Root", ry=SIN(9, 26, 30), rx=SIN(6, 26, 30, ph=.25)); prop("GEHU_Root", "wave", K((1, 0), (30, .7)))
    prop("ABEL_Root", "blink", lambda t: max(.42, 1 - abs(t - 52) / 7, 1 - abs(t - 118) / 9, .75 * (t > 188))); prop("ABEL_Root", "mouth_open", K((76, 0), (84, .35), (120, 0), (160, 0), (170, .4), (200, .1)))
    tl("ABEL", "head", "z", SIN(3, 90)); tl("ABEL", "spine", "x", SIN(1.5, 110))
    T3 = [salin(KA.KELAS, f"PROP_Tas_{w}", f"TAS_{w}", 1)[0] for w in ("MERAH", "BIRU", "KUNING")]
    for i, q in enumerate(("r3_c3_L", "r3_c3_R", "r4_c3_L", "r4_c3_R")):
        P = f"STU0{i}"; p = kursi(q); aksi(P, (p[0], p[1], 0), 12, (1, "berdiri"), brow_worry=1.)
        if i < 3: gendong(P, T3[i])
        G(f"{P}_Root", lz=lambda t, i=i: .025 * abs(math.sin(t * .11 + i))); tl(P, "head", "z", SIN(9, 80, ph=i * .3))
    mini("ABEL", baterai=K((1, 0), (180, 0), (188, 1)), angguk=K((1, .2), (100, .6), (n, 1)), kedip=lambda t: max(.35, 1 - abs(t - 90) / 8) if t < 182 else .6, bunyi=K((180, 0), (190, .75), (n, .75)), lotot=0)
    t = wajah("ABEL"); SN.kamera("S09", t, -24, 5, 1.95, uv=(.60, .56)); kam((1, dict(h=2.0)), (n, dict(h=1.78)))
    cahaya(t, -24)


def A10():
    kelas(-.52); muat_tokoh("ABEL"); minis("ABEL", lipat=0); n = SA.panjang("S10")
    abel_duduk((0, .05, -.36), 0, ((1, dict(spine=(0, -.05, 1))),), smile=-.5, blink=.3); buang_gehu()
    ay = O("KS_ABEL_Ayun"); r0 = ay.rotation_euler.copy(); ay.driver_remove("rotation_euler"); ay.rotation_euler = r0
    r = "KEPSEK_ABEL_Root"; O(r)["bunyi"], O(r)["lotot"] = 1., .3; O(r).update_tag(); bpy.context.scene.frame_set(1); segar()
    G(ay, rx=lambda t: 34 * math.sin(t * .62) * (1 - min(1, max(0, (t - 34) / 14)))); G(ay, ry=GTR(9, 78, 6, 7)); G(ay, rz=GTR(9, 94, 6, 7))
    mini("ABEL", bunyi=1., batu=K((46, 0), (64, 1)), lotot=K((50, .2), (62, 1)), angguk=HIT(1., 78, 94, naik=7, turun=9), geleng=K((1, 0), (30, 0), (44, .55), (n, .55)), mouth_open=K((58, 0), (64, .6), (74, 0)))
    c = O("KS_ABEL_BelKubah"); t = sum((c.matrix_world @ V(q) for q in c.bound_box), V()) / 8
    remah(t + V((.03, -.03, 0)), 78, 8, (0, -.1, .5), .4, (.003, .008), bahan("Batu", (.45, .45, .47), .9)); remah(t + V((.03, -.03, 0)), 94, 8, (0, -.1, .5), .4, (.003, .008), bahan("Batu2", (.45, .45, .47), .9))
    SN.kamera("S10", t, -32, 2, .72, uv=(.36, .64)); kam((1, {}), (n, dict(h=.66)))
    cahaya(t, -32, .6); lampu(t + V((-.5, -.6, .3)), t, 5, PUTIH, .3)


def A11():
    kelas(-.56); muat_tokoh("ABEL"); minis("ABEL", lipat=0); n = SA.panjang("S11"); kosongkan(1, 2, 3, 4, kol=(1,)); letak("SET_Desk_r2_c2", 0, -.62, 1.3)
    pg = dict(upperarm_L=(.6, -.1, -.8), forearm_L=(-.05, -.9, .15), upperarm_R=(-.6, -.1, -.8), forearm_R=(.05, -.9, .15), head=(0, -.25, 1)); pg2 = dict(pg, upperarm_L=(.9, -.2, -.4), forearm_L=(.1, -1, .1), upperarm_R=(-.9, -.2, -.4), forearm_R=(-.1, -1, .1), spine=(0, .12, 1), head=(0, -.05, 1))
    abel_duduk((0, .05, -.36), 0, ((1, pg), (40, pg), (92, pg2)), mouth_open=.3, brow_up=1, smile=-.4); buang_gehu()
    pr = K((1, .05), (8, .05), (20, .28), (50, .30), (60, .58), (70, .60), (86, 1), (n, 1), e="b"); prop("ABEL_Root", "perut", pr); prop("ABEL_Root", "perut_goyang", HIT(1., 20, 60, 88, naik=4, turun=16))
    G("SET_Desk_r2_c2", ly=lambda t: .40 * max(0, pr(t) - .1), rz=GTR(1.2, 84, 5, 10))
    prop("ABEL_Root", "mouth_open", K((1, .2), (74, .3), (86, .9))); mini("ABEL", lotot=K((1, .2), (80, 1)), angguk=K((1, 0), (20, .9)), batu=1.)
    SN.kamera("S11", (0, -.20, 1.0), 90, 3, 1.9, uv=(.47, .50), tembus=False); kam((1, dict(h=1.72)), (n, dict(h=1.95)))
    cahaya((0, -.2, 1.05), 60, .95, .8)


def A12():
    kelas(-.52); kosongkan(1, 2, 3); muat_tokoh("ABEL"); minis("ABEL", lipat=0); siswa(range(7)); n = SA.panjang("S12"); Y = 1.0
    for q in ("Chair_r2_c2_L", "Chair_r2_c3_L", "TeacherChair"): O("SET_" + q).hide_render = True
    O("SET_Desk_r2_c2").hide_render = True; letak("SET_Chair_r2_c2_R", 0, Y)
    ga = dict(upperarm_L=(.9, -.15, -.45), forearm_L=(.6, -.5, .2), upperarm_R=(-.9, -.15, -.45), forearm_R=(-.6, -.5, .2)); gb = dict(ga, upperarm_L=(.9, -.15, -.1), upperarm_R=(-.9, -.15, -.1), spine=(0, .06, 1))
    orang_("ABEL", (1, (), ga), (44, (), gb), (n, (), ga), loc=(0, Y, .45), rz=0); orang("ABEL", loc=(0, Y, .45), ganti=ga, mouth_open=.4, brow_up=1, smile=-.5); buang_gehu()
    prop("ABEL_Root", "perut", K((1, .85), (n, 1))); prop("ABEL_Root", "perut_goyang", lambda t: .6); mini("ABEL", batu=1., telinga=1., lotot=1.)
    KA.load(KA.ALAT, "PROP_TabungOksigen"); taruh("OKSIGEN_Root", (0, .10, 0)); prop("OKSIGEN_Root", "goyang", lambda t: 1.); prop("OKSIGEN_Root", "isi", K((1, .9), (n, .2)))
    G("OKSIGEN_Root", lx=SIN(.07, 44))
    for i, (x, y) in enumerate(((-.50, .05), (.50, .05), (-.88, .18), (.88, .18), (-.58, .55), (.58, .55), (1.15, .60))):
        P = f"STU0{i}"; s = 1 if x < 0 else -1; a, b = ("tarikA", "tarikB") if s > 0 else ("tarikB", "tarikA")
        aksi(P, (x, y, 0), s * 88, *[(f, a if j % 2 == 0 else b) for j, f in enumerate(range(1, n + 24, 22))], mouth_open=.7, brow_worry=1.); G(f"{P}_Root", lx=SIN(.07, 44))
    t = V((0, Y - .15, 1.93)); SN.kamera("S12", t, 0, -7, 3.6, uv=(.5, .63), tembus=False); kam((1, dict(h=3.75)), (n, dict(h=3.3)))
    cahaya((0, .2, 1.2), 0, .9, .5); sp = lampu((0, -.4, 3.1), (0, Y, 1.4), 90, (1, .95, .8), .3, "SPOT"); sp.data.spot_size, sp.data.spot_blend = R(48), .6


def angin(a, b, k=9, f0=1, f1=999):
    """Garis angin kartun dari a ke b."""
    m = bahan("Angin", (.95, .97, 1), .9, .6); a, b = V(a), V(b); d = b - a
    for i in range(k):
        s = V((0, random.uniform(-.25, .25), random.uniform(-.28, .28)))
        bpy.ops.mesh.primitive_cylinder_add(radius=.0055, depth=.20, location=a + s * .3); o = bpy.context.object; o.data.materials.append(m)
        o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); u = lambda t, q=i / k: (t / 26 + q) % 1  # noqa: E731
        G(o, **{"l" + "xyz"[j]: (lambda t, j=j, s=s, u=u: (d[j] + s[j]) * u(t)) for j in range(3)}); G(o, s=lambda t, u=u: math.sin(u(t) * math.pi) if f0 < t < f1 else 0)


def A13():
    kelas(-.52); kosongkan(1, 2, 3); O("SET_Desk_r2_c2").hide_render = True
    for q in ("Chair_r2_c2_L", "Chair_r2_c3_L", "TeacherChair"): O("SET_" + q).hide_render = True
    muat_tokoh("ABEL"); minis("ABEL", lipat=0); siswa(range(5)); n = SA.panjang("S13"); Y = 1.15
    letak("SET_Chair_r2_c2_R", .12, Y)
    ga = dict(upperarm_L=(.9, -.15, -.45), forearm_L=(.6, -.5, .2), upperarm_R=(-.9, -.15, -.45), forearm_R=(-.6, -.5, .2))
    orang_("ABEL", (1, (), ga), loc=(.12, Y, .45), rz=0); orang("ABEL", loc=(.12, Y, .45), ganti=ga, perut=1, mouth_open=.3, brow_up=1, smile=-.5); buang_gehu(); mini("ABEL", batu=1., lotot=1., hidung=1.)
    MS = salin(KA.ALAT, "PROP_MaskerSelam", "MASKER", 5)
    for i in range(5):
        P = f"STU0{i}"; taruh(f"{P}_Root", ((i - 2) * .37, -.05 + .05 * abs(i - 2), 0)); KA.pasang_masker(P, MS[i])
        if P == "STU03":
            k = ((1, "berdiri"), (8, "hirup"), (34, "hirup"), (48, "berdiri"), (58, "angguk"), (68, "berdiri"), (80, "kartu"), (n, "kartu"))
        else:
            k = ((1, "berdiri"), (12, "berdiri"), (30, "hirup"), (50, "hirup"), (62, "angguk"), (72, "berdiri"), (82, "angguk"), (92, "berdiri"), (102, "angguk"), (n, "berdiri"))
        aksi(P, O(f"{P}_Root").location.copy(), 0, *k)
        prop(MS[i], "uap", K((1, 0), (30, .1), (56, 1), (90, .3))); prop(MS[i], "kembang", K((1, 0), (12, 0), (34, 1), (50, 1), (62, 0)))
        prop(f"{P}_Root", "eyes_open", K((1, 1), (20, .1), (52, .1), (62, 1))); G(f"{P}_Root", lz=K((12, 0), (32, .02), (50, .02), (62, 0)))
    KA.load(KA.KELAS, "PROP_KartuNilai"); P = "STU03"
    orang(P, loc=O(f"{P}_Root").location.copy(), ganti=PS["kartu"]); h = (SN.tulang(P, "hand.L") + SN.tulang(P, "hand.R")) / 2
    taruh("NILAI_Root", h + V((0, -.03, -.10))); tempel_tulang("NILAI_Root", P, "spine"); G("NILAI_Root", s=K((1, 0), (66, 0), (78, 1), e="b"))
    orang(P, loc=O(f"{P}_Root").location.copy(), ganti=PS["berdiri"])
    t = V((0, -.1, 1.22)); SN.kamera("S13", t, 0, 18, 2.9, uv=(.48, .47), tembus=False); kam((1, {}), (n, dict(h=2.6)))
    cahaya((0, .1, 1.2), 0, .95, .55)


def A14():
    kelas(-.52); muat_tokoh("ABEL"); minis("ABEL", lipat=0); n = SA.panjang("S14")
    abel_duduk((0, .05, -.36)); buang_gehu(); prop("ABEL_Root", "perut", lambda t: 1.)
    m = [o for o in bpy.data.objects if o.name.startswith("KS_ABEL_Muka")][0]; t = m.matrix_world.translation.copy()
    mini("ABEL", lotot=K((1, 0), (7, 1)), mouth_open=lambda t: K((1, .1), (8, 1), (44, .75), (54, .3), (62, 1), (104, .9), (120, .5))(t) + .08 * math.sin(t * .9), kopiah=K((6, 0), (56, 1), e="k"), geleng=lambda t: .16 * math.sin(t * .55), batu=K((62, 1), (76, 0)), bunyi=K((66, 0), (80, 1)), angguk=-.25)
    SN.kamera("S14", t, 0, -20, .95, uv=(.5, .60), tembus=False); kam((1, dict(h=1.05)), (10, dict(h=.66)), (58, dict(h=.72)), (66, dict(h=.60)), (n, dict(h=.66)), e="k")
    getar(lx=lambda t: .006 * math.sin(t * 2.3) * (8 < t < 44 or 62 < t < 104), rz=lambda t: .8 * math.sin(t * 1.7) * (8 < t < 44 or 62 < t < 104))
    cahaya(t, 0, .35, .8); lampu(t + V((-.25, -.55, -.35)), t, 4.5, (1, .72, .42), .25); lampu(t + V((.5, .5, .4)), t, 7, (.5, .65, 1), .3)


def A15():
    kelas(-.52); O("SET_Desk_r2_c2").hide_render = True; muat_tokoh("ASEP", "ABEL", bel=("PROP_BautBel",)); minis("ASEP", "ABEL"); n = SA.panjang("S15")
    pose("ASEP", "sit", (-.36, -.02, 0), 48); X = .40
    a0 = dict(upperarm_L=(.6, -.2, -.7), forearm_L=(-.1, -1, .1), upperarm_R=(-.6, -.2, -.7), forearm_R=(.1, -1, .1), head=(0, .05, 1)); a1 = dict(a0, spine=(0, -.10, 1), head=(0, -.22, 1)); a2 = dict(a0, spine=(0, .08, 1), head=(0, .20, 1))
    abel_duduk((X, .12, -.36), -42, ((1, a0), (86, a0), (106, a1), (118, a0), (134, a2), (n, a0)), perut=.9, brow_up=1, smile=-.7, blink=.3); buang_gehu()
    M = titik_abel((0, -.17, 1.41)); KT = T("ASEP_Root", (.17, -.20, .62)); TG = T("ASEP_Root", (.10, -.42, 1.02))
    tangan("ASEP", "R", (1, T("ASEP_Root", (-.12, -.30, .62))), (60, T("ASEP_Root", (-.05, -.22, .95))), (110, T("ASEP_Root", (-.05, -.22, .95))), (n, T("ASEP_Root", (-.12, -.30, .62))))
    d = (M - TG).normalized(); UJ = M - d * .10 + V((0, 0, -.05))
    tangan("ASEP", "L", (1, KT), (30, KT), (54, TG), (84, TG), (108, UJ), (118, UJ), (140, KT), pole=(.7, .5, -.8))
    b = O("BAUT_Root"); h = O("ASEP_Hand_L"); segar(); c = sum((h.matrix_world @ V(q) for q in h.bound_box), V()) / 8
    e = O("ASEP_Elbow_L").matrix_world.translation; taruh("BAUT_Root", c + (c - e).normalized() * .055 + V((0, 0, .02)), (20, 0, 20)); tempel("BAUT_Root", "ASEP_Elbow_L")
    G("BAUT_Root", s=K((1, 0), (32, 0), (40, 1), (110, 1), (114, 0)))
    prop("ABEL_Root", "mouth_open", lambda t: K((1, .1), (92, .1), (104, 1), (112, 1), (117, 0))(t) + .45 * abs(math.sin((t - 118) / 11 * math.pi)) * (118 < t < 152)); prop("ABEL_Root", "perut_goyang", HIT(1, 136, naik=4, turun=16))
    prop("ABEL_Root", "smile", K((1, -.7), (118, -.5), (140, .6)))
    remah(M, 122, 7, (-.2, -.5, .3), .35, (.004, .009), bahan("RemahBaut", (.6, .62, .66), .3))
    ex("ASEP", (1, "neutral"))
    for s, k in (("L", 1), ("R", -1)): G(f"ASEP_Brow_{s}", ry=lambda t, k=k: 24 * k, lz=lambda t: .012)
    tetes("ASEP", [T("ASEP_Eye_" + s) + V((.0, -.02, -.045)) for s in "LR"], n)
    J("Head", "ASEP", y=lambda t: 9, x=[lambda t: 6, SIN(2, 70)], z=K((1, -8), (54, 6), (84, 12), (n, 12))); J("Spine", "ASEP", x=K((84, 0), (108, 9), (118, 9), (140, 0))); kedip(44, 100, P="ASEP")
    mini("ASEP", lipat=0, kedip=lambda t: .5, angguk=.6, geleng=SIN(.2, 60)); mini("ABEL", lipat=1, batu=1, lotot=K((1, .2), (118, .2), (136, 1)))
    t = T("ASEP_Head", (0, -.17, .22)); SN.kamera("S15", t, 12, 3, 2.12, uv=(.30, .56)); kam((1, {}), (n, dict(h=1.95)))
    cahaya(t, 12, 1., .7); lampu(t + V((.35, -.3, 1.5)), t + V((.35, 0, -.2)), 26, (1, .74, .45), .3)


def A16():
    kelas(-.52); muat_tokoh("JULE", "ASEP"); minis("JULE", "ASEP"); siswa(range(4)); n = SA.panjang("S16"); x = -.22
    pose("JULEK", "sit", (x, .02, 0), 12); pose("ASEP", "sit", (.38, .10, 0), -30); tangan_meja("ASEP", .38)
    for i, q in enumerate(BELAKANG[:4]): aksi(f"STU0{i}", kursi(q), 0, (1, "duduk"), brow_worry=1.)
    muka("JULEK", [(1, "neutral"), (24, "marah")], [(1, "neutral"), (8, "kaget"), (30, "cemberut")])
    k = bpy.data.materials.get("JULEK_Skin") or O("JULEK_Head").children[0].active_material
    w = O("JULEK_Mouth_Frown").matrix_world.translation
    for s in (-1, 1):
        o = bola(f"Pipi{s}", T("JULEK_Head", (s * .062, -.165, .100)), .046, kulit("JULEK"), (1, .75, .95)); tempel(o.name, "JULEK_Head"); G(o, s=K((1, .01), (26, .01), (44, .8), (58, 1), (66, .94), (74, 1.08), (n, 1.12)))
    J("Head", "JULEK", x=[K((1, 0), (30, -14), (60, -9), (n, -4)), lambda t: 1.2 * math.sin(t * 1.4) * (t > 46)]); J("Spine", "JULEK", x=K((1, 0), (32, -6), (n, -8))); G("JULEK_Torso", s=K((1, 1), (34, 1.07), (n, 1.08))); G("JULEK_Root", lz=K((1, 0), (34, .025)))
    tangan("JULEK", "R", (1, (x - .13, -.33, .765)), (30, (x - .22, -.24, .80))); tangan("JULEK", "L", (1, (x + .13, -.33, .765)), (30, (x + .22, -.24, .80)))
    te = K((1, 0), (24, 0), (38, 1)); mini("JULE", lipat=lambda t: 1 - te(t), telinga=te, lotot=K((14, 0), (20, 1), (40, 0)), angguk=K((38, 0), (52, .7)), geleng=lambda t: .3 * math.sin(t * .8) * (14 < t < 34), kedip=K((40, 0), (48, .9)))
    ex("ASEP", (1, "neutral"), (30, "kaget")); J("Head", "ASEP", z=K((1, 0), (30, -22)), x=K((30, 0), (44, -8))); mini("ASEP", lotot=K((20, 0), (30, 1)))
    t = T("JULEK_Head", (0, -.18, .12)); SN.kamera("S16", t, 4, -6, 1.95, uv=(.40, .51)); kam((1, dict(h=2.1)), (26, dict(h=2.05)), (50, dict(h=1.78)), (n, dict(h=1.72)))
    cahaya(t, 4)


def kulit(P):
    """Bahan kulit wajah: bahan mesh kepala terdepan yang bukan mata/mulut."""
    for n_ in ("Face", "FaceSkin", "Skin", "HeadMesh"):
        if f"{P}_{n_}" in bpy.data.objects: return O(f"{P}_{n_}").active_material
    return next(o.active_material for o in bpy.data.objects if o.name.startswith(P) and ("Nose" in o.name or "Hand" in o.name) and o.active_material)


def A17():
    kelas(-.52); O("SET_Desk_r2_c2").hide_render = True; muat_tokoh("JULE", "ASEP", "ABEL"); minis("JULE", "ASEP", "ABEL"); n = SA.panjang("S17"); JX, JY = .50, .22
    letak("SET_Chair_r2_c3_L", JX, JY); letak("SET_Chair_r2_c2_L", -.42, -.30); letak("SET_Chair_r2_c2_R", -.12, .80); O("SET_TeacherChair").hide_render = True
    pose("JULEK", "idle", (JX, JY, .46), -48); pose("ASEP", "sit", (-.12, .80, 0), 40)
    g0 = dict(upperarm_L=(.6, -.2, -.7), forearm_L=(-.1, -1, .1), upperarm_R=(-.6, -.2, -.7), forearm_R=(.1, -1, .1)); g1 = dict(g0, spine=(0, .28, 1), head=(0, .22, 1))
    abel_duduk((-.42, -.28, -.36), 66, ((1, g0), (10, g1), (70, g1), (90, dict(g1, spine=(0, .16, 1))), (n, g1)), perut=1., brow_up=1, smile=-.6, mouth_open=.4); buang_gehu()
    A_ = T("JULEK_Root", (-.05, -.42, 1.10)); tangan("JULEK", "R", (1, A_), (10, A_ + V((-.02, -.02, -.08))), (26, A_ + V((0, 0, .05))), (32, A_ + V((-.02, -.02, -.07))), (58, A_ + V((0, 0, .06))), (64, A_ + V((-.03, -.02, -.08))), (90, A_ + V((0, 0, .04))), (n, A_)); tangan("JULEK", "L", (1, T("JULEK_Root", (.24, .02, .80))))
    segar(); h = O("JULEK_Hand_R"); c = sum((h.matrix_world @ V(q) for q in h.bound_box), V()) / 8; d = (c - O("JULEK_Elbow_R").matrix_world.translation).normalized()
    o = bola("TelunjukJule", c + d * .055, 1, h.active_material, (.014, .014, .042)); o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); segar(); tempel(o.name, "JULEK_Elbow_R")
    muka("JULEK", [(1, "marah")], bicara(1, 20, "marah", "cemberut", (4, 7)) + bicara(24, 112, "marah", "cemberut", (4, 8)))
    J("Head", "JULEK", x=[lambda t: 10, HIT(9, 9, 32, 64, 82, naik=5, turun=10)], y=SIN(3, 31)); J("Spine", "JULEK", x=[lambda t: 7, HIT(5, 9, 32, 64, naik=5, turun=12)])
    ex("ASEP", (1, "kaget"), (76, "ketawa")); J("Head", "ASEP", x=[K((1, 0), (9, -16), (70, -14), (84, -4)), lambda t: 4 * math.sin(t * .8) * (t > 78), lambda t: 1.5 * math.sin(t * 1.6) * (t < 76)]); J("Spine", "ASEP", x=[K((1, 0), (9, -12), (76, -8)), lambda t: 2 * math.sin(t * .8 + .6) * (t > 78)])
    tangan("ASEP", "R", (1, T("ASEP_Root", (-.14, -.30, .66)))); tangan("ASEP", "L", (1, T("ASEP_Root", (.14, -.30, .66))))
    prop("ABEL_Root", "blink", lambda t: .6 * (8 < t < 60) + .05); prop("ABEL_Root", "perut_goyang", HIT(1, 100, 112, 124, naik=4, turun=10)); prop("ABEL_Root", "mouth_open", K((1, .2), (92, .3), (102, .9)))
    angin(T("JULEK_Head", (0, -.25, .12)), V((-.55, -.05, 1.25)), 10, 4, 116)
    mini("JULE", telinga=1, lipat=0, kedip=.6, angguk=.5); mini("ASEP", lotot=1, bunyi=K((84, 0), (100, .7)), lipat=K((84, 1), (96, 0)), angguk=lambda t: -.4); mini("ABEL", lotot=1, batu=K((100, 1), (124, 0)), angguk=lambda t: -.4)
    t = T("JULEK_Head", (0, -.17, .22)); SN.kamera("S17", t, 6, -4, 3.1, uv=(.68, .63)); bpy.context.scene.camera.data.dof.use_dof = False; kam((1, {}), (n, dict(h=3.0)))
    cahaya(t + V((-.2, 0, -.3)), 6, 1.25)


def A18():
    kelas(-.56); muat_tokoh("JULE", "ASEP", "ABEL"); minis("JULE", "ASEP", "ABEL", lipat=0); n = SA.panjang("S18"); d = .40
    pose("JULEK", "sit", (-d, .02, 0), 6, "kaget"); pose("ASEP", "sit", (0, .02, 0), 0, "ketawa"); tangan_meja("JULEK", -d); tangan_meja("ASEP", 0)
    l0 = dict(spine=(0, -.05, 1)); l1 = dict(spine=(0, .12, 1), head=(0, .18, 1)); abel_duduk((d, .02, -.36), -6, ((1, l0), (8, l0), (22, l1), (n, l1)), mouth_open=.8, brow_up=1, smile=.4); buang_gehu()
    prop("ABEL_Root", "perut", K((1, 1), (6, 1), (56, 0), e="k")); prop("ABEL_Root", "perut_goyang", K((1, 0), (6, 1), (60, 0))); prop("ABEL_Root", "blink", K((10, .05), (24, .95))); prop("ABEL_Root", "smile", K((1, -.4), (24, 1)))
    G("ABEL_Root", lz=[K((4, 0), (12, .06), (56, 0)), lambda t: .012 * math.sin(t * 1.7) * (6 < t < 56)])
    debu((d + .1, .32, .72), 6, 10, .5, .07, .7, umur=60); debu((d + .1, .30, .75), 26, 8, .5, .06, .8, umur=60)
    for P, f, s in (("JULE", 24, 1), ("ASEP", 30, 0), ("ABEL", 27, -1)):
        b = K((1, 0), (f, 0), (f + 8, 1)); mini(P, bunyi=b, lotot=K((1, .2), (f, .2), (f + 6, 1)), mouth_open=lambda t, b=b, s=s: b(t) * (.6 + .4 * math.sin(t * .5 + s)), geleng=(lambda t, b=b, s=s: b(t) * (.75 * s if s else .8 * math.sin(t * .17))), batu=0.)
        G(f"KEPSEK_{P}_Root", lz=lambda t, b=b, s=s: .022 * b(t) * abs(math.sin(t * .31 + s)))
    J("Head", "ASEP", x=lambda t: 3 * math.sin(t * .8)); J("Head", "JULEK", x=K((1, 0), (30, -10)), z=K((1, 0), (12, 14)))
    t = V((0, -.05, 1.70)); SN.kamera("S18", t, 0, -7, 2.4, uv=(.5, .68)); kam((1, {}), (n, dict(h=2.25)))
    cahaya((0, -.1, 1.5), 0, 1.3)


def A19():
    kampus(); KA.load(KA.ASLI, "CHR_KepsekAsli"); ID = [*range(9), *range(10, 15)]; siswa(ID); n = SA.panjang("S19"); X, Y = 7.5, -4.95
    for i in (6, 7, 8): O(f"CAM_CorridorA_Pillar.{i}").hide_render = i == 7 or i == 6
    O("CAM_CorridorA_Roof").hide_render = True
    for q in range(3): O(f"CAM_Block1_Win.{q}").hide_render = q == 1
    gl, ku = bahan("PintuGelap", (.03, .03, .035), .9), bahan("PintuKusen", (.42, .24, .13), .7)
    kotak("PintuLubang", (X, -4.66, 1.10), (1.10, .04, 2.2), gl); kotak("KusenA", (X, -4.68, 2.26), (1.34, .12, .12), ku)
    for s in (-1, 1): kotak("Kusen", (X + s * .61, -4.68, 1.13), (.12, .12, 2.26), ku)
    pl = kotak("PapanKelas", (X, -4.72, 2.52), (.62, .03, .24), bahan("PapanKls", (.12, .32, .24), .6)); 
    bk = bahan("Buku", (.15, .30, .62), .7); T3 = [r for w in ("MERAH", "BIRU", "KUNING") for r in salin(KA.KELAS, f"PROP_Tas_{w}", f"TAS_{w}", 2)]
    # bongkahan di pintu: (x, z angkat, y) per siswa; tiga arus datang berselang mengikuti kata masuk/jajan/pulang
    TJ = [(-.34, 0, -.10), (.34, 0, -.10), (0, 0, -.02), (-.18, .42, .02), (.20, .44, .02), (-.62, 0, -.30), (.62, 0, -.32), (-.02, .85, .06), (-.30, 0, -.55), (.32, 0, -.55), (-.85, 0, -.05), (.88, 0, -.05), (-.62, .0, -.72), (.66, 0, -.74)]
    for i, (dx, z, dy) in enumerate(TJ):
        P = f"STU{ID[i]:02d}"; arus = i % 3; a = int((-46, 14, 70)[arus] + i * 1.5); b = a + 42
        as_ = [(X - 3.2, Y - .5 - .12 * (i % 4)), (X + 3.2, Y - .4 - .12 * (i % 4)), (X + (i % 5 - 2) * .5, Y - 3.6)][arus]
        rz = [90, -90, 180][arus]; p = (*as_, .06); hd = math.degrees(math.atan2(dx, .001)) * 0
        aksi(P, p, rz, *langkah(1, b - 6), (int(b) + 6, "gencet"), (n + 20, "gencet"), mouth_open=.7, brow_worry=.7)
        pindah(P, (a, *p), (b, X + dx, Y + dy, .06 + z), lompat=.05); akhir = [62, -58, 178][arus] + (i * 37 % 40 - 20)
        G(f"{P}_Root", rz=[K((b - 8, 0), (b + 6, ((akhir - rz + 180) % 360) - 180)), lambda t, b=b, i=i: 4 * math.sin(t * .35 + i) * (t > b)], lx=lambda t, b=b, i=i: .015 * math.sin(t * .4 + i * 2) * (t > b))
        if arus == 0:
            segar(); o = kotak("Buku", SN.tulang(P, "hand.R"), (.16, .03, .21), bk); tempel_tulang(o.name, P, "hand.R")
        elif arus == 2 and T3: gendong(P, T3.pop())
    GR = salin(KA.KELAS, "PROP_Gorengan", "GORENGAN", 2)
    for i, g in enumerate(GR): taruh(g, (X + (.35, -.4)[i], Y - .75, (1.15, 1.35)[i])); prop(g, "sebar", K((100 + i * 30, 0), (150 + i * 30, 1), e="l")); G(g, s=K((92 + i * 30, 0), (100 + i * 30, 1)))
    r = "KEPSEK_ASLI_Root"; taruh(r, (X + .02, Y - .28, .06), (0, 0, 0)); G(r, lx=[K((1, 2.6), (30, 2.6), (74, 0)), lambda t: .02 * math.sin(t * .5) * (t > 74)], ly=K((30, -.4), (74, 0)), rz=[K((1, -80), (56, -80), (78, 0)), lambda t: 4 * math.sin(t * .3) * (t > 78)], lz=[lambda t: .05 * abs(math.sin(t * .3)) * (30 < t < 74), K((96, 0), (112, .34))])
    prop(r, "lotot", K((60, 0), (74, 1))); prop(r, "mouth_open", lambda t: (.6 + .4 * math.sin(t * .4)) * (t > 74)); prop(r, "gorengan", K((128, 0), (134, 1), e="c")); prop(r, "nasihat", K((92, 0), (106, 1))); prop(r, "geleng", lambda t: .3 * math.sin(t * .3) * (t > 90))
    t = V((X, Y - .4, 1.15)); SN.kamera("S19", t, -10, 26, 3.5, uv=(.48, .56), tembus=False); bpy.context.scene.camera.data.dof.use_dof = False; kam((1, dict(h=4.7)), (110, dict(h=4.3)), (n, dict(h=3.7)))
    lampu(t + V((-1.4, -2.4, 1.8)), t, 70, HANGAT, 1.4); lampu(t + V((2, -2, .4)), t, 24, PUTIH, 1.6)


def A20():
    langit((.62, .72, .85), (.45, .62, .85), .35); KA.load(KA.RUANG, "SET_RuangKepsek"); KA.load(KA.ASLI, "CHR_KepsekAsli"); muat_tokoh("JULE", "ASEP", "ABEL"); minis("JULE", "ASEP", "ABEL", lipat=0); n = SA.panjang("S20")
    for P, x, z in (("JULEK", -.37, -.90), ("ASEP", -.10, -.96)): pose(P, "idle", (x, .28, z), 0, "neutral")      # kepala di dalam meja: kepsek mini tampak berdiri di atas meja
    orang("ABEL", loc=(.17, .28, -.96), ganti={}, brow_up=1, smile=-.6); orang_("ABEL", (1, (), {}), loc=(.17, .28, -.96), rz=0)
    r = "KEPSEK_ASLI_Root"; taruh(r, (-.12, .98, 0))
    tu = K((1, 0), (52, 0), (60, 1), (90, .82), (96, 1), (128, .82), (134, 1), e="s"); gb = K((1, 0), (4, .3), (10, 1), (40, .8), (54, 0))
    for k, f in dict(gorengan=lambda t: 1., gebrak=gb, tunjuk=tu, lotot=K((1, .3), (10, 1)), geleng=K((1, 0), (50, 0), (60, .12), (n, .12)), angguk=HIT(.5, 10, 92, 134, naik=5, turun=10),
                     mouth_open=lambda t: (.25 + .75 * abs(math.sin(t * .23))) * (8 < t < 170)).items(): prop(r, k, f)
    G(r, lz=HIT(.03, 10, naik=4, turun=10), ry=K((50, 0), (60, 3)))
    for i, P in enumerate(("JULE", "ASEP", "ABEL")):
        f = 98 + i * 7; mini(P, tunjuk=K((f, 0), (f + 7, 1)), angguk=lambda t, f=f: .35 * abs(math.sin((t - f) * .16)) * (t > f), mouth_open=lambda t, f=f: .7 * abs(math.sin(t * .23)) * (t > f), lotot=K((8, .1), (12, 1), (40, .3)), geleng=K((14, 0), (60, 0), (f, .2)))
        G(f"KEPSEK_{P}_Root", lz=HIT(.03, 11, naik=3, turun=9))
    for o in bpy.data.objects:                                 # trio di dalam meja tidak dirender, hanya kepsek mini
        if o.name.startswith(("JULEK", "ASEP_", "ABEL", "ABL_", "GEHU")): o.hide_render = True
    O("RK_PapanNama").hide_render = True; b = O("KS_ASLI_Muka") if "KS_ASLI_Muka" in bpy.data.objects else None
    t = b.matrix_world.translation.copy() if b else V((-.12, .8, 1.55)); SN.kamera("S20", t, -8, -4, 1.72, uv=(.40, .69), tembus=False); kam((1, dict(h=1.95)), (10, dict(h=1.88)), (n, dict(h=1.82))); getar(rz=GTR(.5, 10, 6, 8))
    ruang_cahaya()


def ruang_cahaya(k=1.):
    lampu((-1.35, 1.6, 2.2), (.4, -.6, .4), 40 * k, (1, .94, .82), 1.1); lampu((-1.4, -2.2, 2.6), (.2, .9, .9), 75 * k, (1, .95, .88), 1.6); lampu((.4, .4, 2.8), (.3, .8, 0), 28 * k, (1, .93, .84), 1.6)


def A21():
    langit((.62, .72, .85), (.45, .62, .85), .3); KA.load(KA.RUANG, "SET_RuangKepsek"); KA.load(KA.PRESTASI, "PROP_MapData", "PROP_BuluAyam"); n = SA.panjang("S21")
    taruh("MAP_Root", (0, .34, .765)); prop("MAP_Root", "balik", K((1, 0), (6, 0), (22, 1), (32, 1), (46, 2), (54, 2), (68, 3)))
    for nm in ("RK_PapanNama", "RK_Gelas", "RK_Pena"): O(nm).hide_render = True
    f = lambda t: max(0, (t - 58) / 35)  # noqa: E731
    taruh("BULU_Root", (.06, .34, .79), (70, 0, 20), 1.5); G("BULU_Root", lz=lambda t: .30 * f(t) ** .7 if t > 58 else -.2, lx=lambda t: .10 * math.sin(f(t) * 6), ly=lambda t: -.08 * f(t), rz=lambda t: 200 * f(t), ry=lambda t: 35 * math.sin(f(t) * 6), s=K((58, 0), (64, 1)))
    G("MAP_Root", rz=K((1, 5), (20, 2), (n, 2)))
    SN.kamera("S21", (0, .34, .77), 0, 62, 1.05, uv=(.48, .60), tembus=False); kam((1, dict(h=1.12, el=56)), (n, dict(h=1.0, el=64)))
    ruang_cahaya(.7); lampu((-.5, -.1, 1.7), (0, .34, .77), 6, HANGAT, .5)


def A22():
    kampus(); muat_tokoh("JULE", "ASEP", "ABEL"); minis("JULE", "ASEP", "ABEL"); KA.load(KA.ASLI, "CHR_KepsekAsli"); KA.load(KA.AYAM, "CHR_Ayam_SMP", "CHR_Ayam_KAMPUNG"); KA.load(KA.PRESTASI, "PROP_MejaPanco", "PROP_PialaRaksasa"); n = SA.panjang("S22")
    Y = -8.6; O("CAM_Fence.0").hide_render = True
    XS = dict(JULEK=-.60, ASEP=-.14, ABEL=.30)
    pose("JULEK", "idle", (XS["JULEK"], Y, 0), 8, "ketawa"); pose("ASEP", "idle", (XS["ASEP"], Y, 0), 0, "ketawa"); ga = dict(upperarm_L=(.3, .05, -1), forearm_L=(.05, -.3, -1), upperarm_R=(-.35, -.3, -.9), forearm_R=(.6, -.8, .15)); gs = dict(ga, upperarm_L=(.7, -.1, .7), forearm_L=(.1, -.1, 1))
    orang("ABEL", loc=(XS["ABEL"], Y, 0), ganti=ga, smile=1, mouth_open=.4); orang_("ABEL", (1, (), ga), (50, (), ga), (n, (), ga), loc=(XS["ABEL"], Y, 0), rz=0); buang_gehu()
    M = salin(KA.PRESTASI, "PROP_Medali", "MEDALI", 3); segar()
    for m, (P, x) in zip(M, XS.items()):
        taruh(m, (x, Y - dict(JULEK=.17, ASEP=.05, ABEL=.02)[P], 1.24 if P != "JULEK" else 1.16)); (tempel(m, f"{P}_Spine") if P != "ABEL" else tempel_tulang(m, "ABEL", "chest" if "chest" in O("ABEL_Rig").pose.bones else "spine")); G(m, ry=SIN(4, 50, ph=x))
    taruh("PIALA_Root", (XS["ASEP"], Y - .36, .72), (0, 0, 0), .62); G("PIALA_Root", lz=[HIT(.05, 64, 100, naik=8, turun=14)])
    for s, k in (("R", -1), ("L", 1)): tangan("ASEP", s, (1, (XS["ASEP"] + k * .13, Y - .34, .92)))
    tangan("JULEK", "R", (1, (XS["JULEK"] - .22, Y - .08, .72)), (56, (XS["JULEK"] - .22, Y - .08, .72)), (70, (XS["JULEK"] - .20, Y - .30, 1.52)), (n, (XS["JULEK"] - .20, Y - .30, 1.54))); tangan("JULEK", "L", (1, (XS["JULEK"] + .2, Y - .1, .74)))
    r = "KEPSEK_ASLI_Root"; taruh(r, (.76, Y - .02, 0), (0, 0, -40)); prop(r, "jempol", K((1, 0), (40, 0), (54, 1))); prop(r, "lotot", lambda t: .1); prop(r, "mouth_open", K((40, 0), (56, .5))); prop(r, "kedip", K((160, 0), (188, 0), (191, 1), (200, .3)))
    pd = bahan("Podium", (.75, .20, .16), .7); kotak("PodiumJuara", (XS["ASEP"], Y - 1.0, .18), (1.02, .56, .36), pd); kotak("PodiumList", (XS["ASEP"], Y - 1.0, .37), (1.06, .60, .03), bahan("PodiumEmas", (.9, .66, .2), .4))
    A_, B_ = "AYAM_SMP_Root", "AYAM_KAMPUNG_Root"; taruh("MEJAPANCO_Root", (XS["ASEP"], Y - 1.0, .385)); taruh(A_, (XS["ASEP"] - .30, Y - 1.0, .385), (0, 0, 90)); taruh(B_, (XS["ASEP"] + .30, Y - 1.0, .385), (0, 0, -90))
    q = lambda t: (.32 * math.sin(t * .11) + .16 * math.sin(t * .31)) if t < 150 else K((150, .3 * math.sin(16.5)), (164, -.25), (178, 1), e="s")(t)  # noqa: E731
    for a, s in ((A_, 1), (B_, -1)): prop(a, "siap", lambda t: 1.); prop(a, "panco", lambda t, s=s: s * q(t)); prop(a, "ngotot", K((1, 1), (180, 1), (188, 0))); prop(a, "marah", K((1, .8), (180, .8), (190, .3)))
    prop(A_, "kokok", K((180, 0), (190, 1))); prop(B_, "kedip", K((182, 0), (190, .8)))
    for i, P in enumerate(("JULE", "ASEP", "ABEL")): mini(P, lipat=1, geleng=SIN(.25, 60, ph=i * .3), kedip=lambda t: .35, lotot=K((182, 0), (186, .8)))
    napas("JULEK"); napas("ASEP", .3); G("ASEP_Root", lz=HIT(.04, 64, 100, 186, naik=8, turun=14)); G("ABEL_Root", lz=HIT(.04, 70, 188, naik=8, turun=14))
    t = V((.0, Y - .2, 1.38)); SN.kamera("S22", t, 0, 4, 2.75, uv=(.45, .655), tembus=False); kam((1, dict(h=2.95)), (n, dict(h=3.2)))
    lampu(t + V((-1.6, -2.2, 1.1)), t, 75, HANGAT, 1.3); lampu(t + V((1.7, -2, .3)), t, 28, PUTIH, 1.6)
    kl = lampu(t + V((.3, -2.4, .4)), t, 0, (1, 1, 1), .5); AL.lapis(kl.data, "energy", -1, lambda t: 520 * max(0, 1 - abs(t - 188) / 4) + 380 * max(0, 1 - abs(t - 199) / 4), mutlak=True)


def A23():
    langit((.62, .72, .85), (.45, .62, .85), .35); KA.load(KA.RUANG, "SET_RuangKepsek"); KA.load(KA.ASLI, "CHR_KepsekAsli"); KA.load(KA.AYAM, "CHR_Ayam_SMP"); KA.load(KA.PRESTASI, "PROP_MapData"); n = SA.panjang("S23")
    r = "KEPSEK_ASLI_Root"; taruh(r, (0, 1.05, 0)); O(r)["duduk"] = 1.; prop(r, "duduk", lambda t: 1.); taruh("MAP_Root", (.38, .30, .765), (0, 0, -8), .8); O("MAP_Root")["balik"] = 3.
    O("RK_PapanNama").hide_render = True
    prop(r, "pegang", K((1, .0), (92, 0), (108, .72), (128, .72), (150, 0))); prop(r, "robek", K((126, 0), (150, 1)))
    prop(r, "geleng", K((1, 0), (10, .35), (34, .35), (48, -.75), (84, -.75), (98, 0), (158, 0), (170, .45), (n, .45))); prop(r, "angguk", K((1, .2), (10, .8), (34, .8), (48, -.2), (84, -.2), (100, .5), (130, .3), (n, .75)))
    prop(r, "kedip", lambda t: max(K((90, 0), (110, .35), (150, .5), (n, .75))(t), 1 - abs(t - 26) / 5, 1 - abs(t - 66) / 5)); prop(r, "lotot", K((48, 0), (56, .8), (90, 0))); G(r, lz=K((150, 0), (176, -.03)))
    a = "AYAM_SMP_Root"; taruh(a, (-.50, .66, .765), (0, 0, 55)); prop(a, "tepuk", lambda t: K((158, 0), (170, .8))(t) + .2 * math.sin((t - 170) * .33) * (t > 170)); prop(a, "menoleh", K((1, 0), (50, .5), (84, .5), (110, 0))); prop(a, "marah", lambda t: 0.); prop(a, "kedip", lambda t: max(1 - abs(t - 40) / 5, 1 - abs(t - 120) / 5, 0, K((166, 0), (178, .8))(t)))
    SN.kamera("S23", (-.03, .80, 1.16), 0, 3, 1.95, uv=(.56, .57), tembus=False); kam((1, {}), (n, dict(h=1.85)))
    ruang_cahaya()


def A24():
    kelas(-.62); kosongkan(1, 2, 3, 4, kol=(1,)); letak("SET_Desk_r2_c2", 0, -.62, 1.3, 1.35); O("SET_TeacherChair").hide_render = True; muat_tokoh("ABEL"); minis("ABEL", lipat=0); n = SA.panjang("S24")
    s0 = dict(spine=(0, -.72, .75), neck=(0, -.9, .35), head=(0, -.30, 1), upperarm_L=(.45, -.8, -.45), forearm_L=(-.7, -.7, .02), upperarm_R=(-.45, -.8, -.45), forearm_R=(.7, -.7, .02)); s1 = dict(s0, spine=(0, -.70, .79))
    abel_duduk((0, -.02, -.36), 0, ((1, s0), (52, s1), (104, s0), (156, s1), (n, s0)), blink=1, smile=.2, perut=0); buang_gehu()
    SUKU = (12, 24, 34, 44, 52, 67, 82, 91, 100, 108, 120, 135, 146, 156, 166); prop("ABEL_Root", "blink", lambda t: 1.); prop("ABEL_Root", "mouth_open", lambda t: .08 + HIT(.62, *SUKU, naik=4, turun=6)(t)); tl("ABEL", "head", "x", HIT(-3, 12, 67, 108, 166, naik=5, turun=12))
    M = titik_abel((0, -.17, 1.41)); print("QA mulut", tuple(round(a, 2) for a in M))
    KA.load(KA.KELAS, "PROP_Penghapus"); taruh("PENGHAPUS_Root", (.10, M.y - .24, .735), (0, 0, 90), 1.25); prop("PENGHAPUS_Root", "ngambek", K((84, 0), (112, 1)))
    ge = K((104, 0), (112, -.05), (120, -.05), (130, -.11), (140, -.11), (152, -.18), (166, -.18), (180, -.25)); G("PENGHAPUS_Root", ly=ge, rx=HIT(4, 40, 72, naik=4, turun=8), lz=HIT(.02, 72, naik=4, turun=7))
    mini("ABEL", kedip=1, angguk=lambda t: .8 + .2 * math.sin(t * .055), geleng=.3)
    t = M + V((0, -.10, .10)); SN.kamera("S24", t, 82, 5, 1.85, uv=(.55, .54), tembus=False); cahaya(t, 60, .9)


def A25():
    kelas(-.52); kosongkan(1, 2, 3, 4, kol=(1, 2, 3, 4)); n = SA.panjang("S25")
    for o in bpy.data.objects:
        if o.name.startswith(("SET_Board_Stroke", "SET_Teacher", "SET_Desk_r2", "SET_Chair_r2")): o.hide_render = True
    muat_tokoh("JULE", "ASEP", "ABEL"); minis("JULE", "ASEP", "ABEL"); KA.load(KA.ASLI, "CHR_KepsekAsli"); KA.load(KA.KELAS, "PROP_TulisanPapan")
    r = "KEPSEK_ASLI_Root"; taruh(r, (-.50, -3.35, 0), (0, 0, 172)); prop(r, "nasihat", K((1, .1), (12, .1), (28, 1))); prop(r, "mouth_open", lambda t: (.2 + .5 * abs(math.sin(t * .2))) * (6 < t < 112)); prop(r, "kedip", lambda t: max(.25, 1 - abs(t - 60) / 7)); prop(r, "angguk", HIT(.35, 66, 100, naik=10, turun=16)); prop(r, "geleng", SIN(.12, 90))
    taruh("TULISAN_Root", (.23, -3.925, 1.74), (0, 0, 180), .88)
    for P, x in (("JULEK", .42), ("ASEP", .02)): pose(P, "sit", (x, -2.05, -.66), 0); J("Head", P, x=[lambda t: 8, SIN(3, 44, ph=x)]); tangan(P, "R", (1, T(f"{P}_Root", (-.1, -.33, .8))))
    abel_duduk((-.38, -2.05, -1.02), 0); buang_gehu(); tl("ABEL", "head", "x", SIN(3, 50))
    for i, P in enumerate(("JULE", "ASEP", "ABEL")): mini(P, lipat=1, angguk=lambda t, i=i: .3 + .3 * math.sin(t * .12 + i))
    t = V((-.50, -3.15, 1.52)); SN.kamera("S25", t, 176, -3, 2.0, uv=(.62, .63), tembus=False); kam((1, dict(h=2.85)), (n, dict(h=2.75)))
    cahaya(t, 176, .9)


HANTU = SA.ROOT / "assets/chr_hantu_mie/CHR_HantuMie.blend"


def tiktok():
    """Ganti gambar layar HP dengan tampilan aplikasi video pendek (scripts/gambar_tiktok.py)."""
    im = bpy.data.images.load(str(SA.ROOT / "assets/props/textures/video_tiktok.png")); im.pack()
    for m in O("HP_Layar").data.materials:
        for q in m.node_tree.nodes:
            if q.type == "TEX_IMAGE": q.image = im


def A26():
    """Kepala sekolah menggulir HP raksasa dengan pantat: tiap usapan naik, video berganti."""
    kelas(-.52); kosongkan(1, 2, kol=(1, 2, 3, 4)); n = SA.panjang("S26"); X, Y = 0, -2.62
    for o in bpy.data.objects:
        if o.name.startswith(("SET_Board_Stroke", "SET_Teacher", "SET_Desk_r2", "SET_Chair_r2")): o.hide_render = True
    KA.load(KA.ASLI, "CHR_KepsekAsli"); KA.load(KA.ALAT, "PROP_HP"); tiktok(); TIM = .38 * .85
    SK = 12.4; YL = Y - .0058 * -SK; ZC = .1665 * SK / 2 + .02                                      # bidang layar di y = YL, menghadap +Y
    taruh("HP_Root", (X, Y, ZC), (0, 0, 180), SK); O("HP_Root")["nyala"] = 1.
    r = "KEPSEK_ASLI_Root"; U = ((54, 68), (80, 94), (106, 120), (143, 156))                          # usapan pada: scroll, TikTok, menggunakan, pantat
    dk = K(*[(1, .95)] + [q for a, b in U for q in ((a, .95), (b, .28), (b + 11, .95))][:-1]); lepas = K(*[(1, 0)] + [q for a, b in U for q in ((b, 0), (b + 5, .10), (b + 11, 0))][:-2])
    taruh(r, (X, YL, 0), (0, 0, 180)); prop(r, "duduk", dk); L_ = .20 * 1.62
    O(r)["duduk"] = .6; O(r).rotation_euler.x = R(9); O(r).update_tag(); bpy.context.scene.frame_set(1); segar(); dg = bpy.context.evaluated_depsgraph_get(); yb = 9
    for o in O(r).children_recursive:
        if o.type == "MESH" and not o.hide_render:
            e = o.evaluated_get(dg)
            for c in e.bound_box:
                q = e.matrix_world @ V(c)
                if .42 < q.z < .80 and abs(q.x - X) < .4: yb = min(yb, q.y)
    print("QA pantat", round(yb, 3), "layar", round(YL, 3)); O(r).location.y += YL - yb - .035
    G(r, ly=lepas, lz=[lambda t: L_ * (dk(t) - (1 - math.cos(dk(t) * math.pi / 2)))], ry=[K(*[(1, 0)] + [q for a, b in U for q in ((a, 3), ((a + b) // 2, -5), (b, 3))])])
    ge = K(*[(1, 0)] + [q for i, (a, b) in enumerate(U) for q in ((a + 2, i), (b + 1, i + 1))]); prop("HP_Root", "geser", ge); G("HP_Root", ry=[HIT(.9, *[a + 3 for a, b in U], naik=4, turun=12)])
    prop(r, "mouth_open", lambda t: (.2 + .5 * abs(math.sin(t * .21))) * (8 < t < 160)); prop(r, "geleng", K((1, .5), (40, .5), (56, -.55), (124, -.55), (138, .55), (n, .55))); prop(r, "angguk", HIT(.35, *[b for a, b in U], naik=6, turun=10)); prop(r, "lotot", K((52, 0), (58, .7), (134, .4), (146, 1))); prop(r, "kedip", lambda t: max(0, 1 - abs(t - 40) / 6, 1 - abs(t - 132) / 6))
    # jejak sentuhan di layar: cincin putih muncul di titik tempel dan ikut naik
    cn = bpy.data.meshes.new("Sentuh"); m = bahan("SentuhPutih", (1, 1, 1), .5, 2.2, .75); RR, S_ = .36, 64
    cn.from_pydata([((RR + w * .035) * V((math.cos(math.tau * i / S_), 0, math.sin(math.tau * i / S_)))) for i in range(S_) for w in (0, 1)], [], [(2 * i, 2 * i + 1, (2 * i + 3) % (2 * S_), (2 * i + 2) % (2 * S_)) for i in range(S_)]); cn.materials.append(m)
    c = bpy.data.objects.new("Sentuh", cn); bpy.context.scene.collection.objects.link(c); c.location = (X, YL + .012, .60)
    G(c, lz=lambda t: L_ * (.95 - dk(t)), s=K(*[(1, .001)] + [q for a, b in U for q in ((a - 2, .001), (a + 4, 1.1), (b, 1), (b + 6, .001))]))
    t = V((X - .02, YL + .18, 1.42)); SN.kamera("S26", t, -122, 3, 2.75, uv=(.45, .60), tembus=False); kam((1, dict(h=2.8)), (118, dict(h=2.7)), (n, dict(h=2.5)))
    cahaya(t, -122, .85)


def A27():
    SA.A01(); n = SA.panjang("S27"); D = n - 1                                      # S01 diputar ulang sehingga frame terakhir = frame 1 S01
    for v in AL.LAP.values():
        v[1][:] = [_geser(f, D) for f in v[1]]
    for P, (h, tam) in AL.TULANG.items():
        h[:] = [(f + D, q) for f, q in h]
        for b in tam: tam[b] = [(s, _geser(f, D)) for s, f in tam[b]]
    AL.GETAR[:] = [(a, _geser(f, D)) for a, f in AL.GETAR]
    B = V((0, -.10, 1.12)); W = (168, 190)
    AL.LAP[(O("BEL_Root"), '["gigit"]', -1)][1][:] = [K((1, 0), (194, 1), e="c")]
    G("JULEK_Root", lx=K((1, -1.3), (W[0], -1.3), (W[1], 0), e="b")); G("ASEP_Root", lx=K((1, 1.3), (W[0] + 3, 1.3), (W[1] + 2, 0), e="b")); G("ABEL_Root", lz=K((1, 2.6), (W[0] + 5, 2.6), (W[1] + 4, 0)))
    for o in bpy.data.objects:
        if o.name.startswith("AirMata"): G(o, lz=K((1, 2.6), (W[0] + 5, 2.6), (W[1] + 4, 0)))
    remah(B + V((-.17, -.09, 0)), 194, 9, (-.37, -.45, .55), .5, (.005, .014), bahan_bel()); remah(B + V((.17, -.09, .02)), 197, 9, (.37, -.45, .55), .5, (.005, .014), bahan_bel())
    KA.load(KA.ALAT, "PROP_HP"); KA.load(HANTU, "CHR_HantuMie"); tiktok(); H = V((.08, -.62, .742))
    taruh("HP_Root", H, (-90, 0, 12), 1.5); prop("HP_Root", "nyala", lambda t: 1.); prop("HP_Root", "portal", K((56, 0), (76, 1), (170, 1), (184, 0))); prop("HP_Root", "getar", K((1, 0), (20, 1), (120, 1), (130, 0))); prop("HP_Root", "geser", K((1, 0), (24, 0), (34, 1), (44, 1), (54, 2)))
    G("HP_Root", s=K((176, 1), (188, .001)))
    # lampu kelas mati berkedip saat hantu keluar, menyala lagi sebelum sambungan ke S01
    gl = lambda t: K((50, 1), (56, .25), (59, .8), (64, .10), (68, .35), (72, .075), (164, .075), (170, .5), (173, .2), (180, 1))(t)  # noqa: E731
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.data.animation_data and o.data.animation_data.drivers.find("energy"):      # lampu kelas berdriver: bekukan nilainya dulu
            v = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.energy; o.data.driver_remove("energy"); o.data.energy = v
        if o.type == "LIGHT" and not o.name.startswith("HP_"): AL.lapis(o.data, "energy", -1, lambda t, e=o.data.energy: e * gl(t), mutlak=True)
    w = bpy.context.scene.world.node_tree
    for q in w.nodes:
        if q.type == "BACKGROUND": AL.lapis(w, f'nodes["{q.name}"].inputs[1].default_value', -1, lambda t, e=q.inputs[1].default_value: e * max(.16, gl(t)), mutlak=True)
    # hantu siluman mie ayam merangkak keluar: tangan dulu, rambut mie, lalu wajahnya terangkat ke kamera
    sc = .50; q = V((H.x, H.y + .10, H.z))
    P1 = dict(upperarm_L=(.35, -.25, .95), forearm_L=(.10, -.35, .95), hand_L=(0, -.9, .3), upperarm_R=(-.35, -.25, .95), forearm_R=(-.10, -.35, .95), hand_R=(0, -.9, .3), head=(0, -.85, .5), neck=(0, -.6, .8), spine=(0, -.1, 1))
    P2 = dict(P1, upperarm_L=(.75, -.6, .1), forearm_L=(.25, -.75, -.35), hand_L=(0, -1, -.2), upperarm_R=(-.75, -.6, .1), forearm_R=(-.25, -.75, -.35), hand_R=(0, -1, -.2), head=(0, -.75, .65))
    P3 = dict(P2, upperarm_R=(-.75, -.75, .25), forearm_R=(-.05, -1, .35), hand_R=(.1, -1, .1), upperarm_L=(.8, -.6, .15), forearm_L=(.15, -.9, .45), hand_L=(-.1, -1, .2), head=(.12, -.12, 1), neck=(0, -.3, 1))
    orang("MIE", loc=q, ganti=P1); O("MIE_Root").scale = (sc,) * 3; orang_("MIE", (1, (), P1), (92, (), P1), (108, (), P2), (122, (), P2), (138, (), P3), (n, (), P3), loc=q, rz=0); O("MIE_Root").scale = (sc,) * 3; segar()
    G("MIE_Root", lz=K((1, -.95), (74, -.95), (90, -.58), (98, -.56), (118, -.14), (138, .0), (160, .02), (176, -.95), e="s"), s=K((1, .001), (72, .001), (76, 1), (174, 1), (180, .001)), ly=K((118, 0), (150, -.05)), ry=[lambda t: 2.2 * math.sin(t * .9) * (76 < t < 118) + 1.2 * math.sin(t * .11)])
    prop("MIE_Root", "menganga", K((1, 0), (122, 0), (140, 1), (160, 1), (170, .3))); prop("MIE_Root", "nyala", lambda t: K((1, 0), (118, 0), (134, 1))(t) * (.8 + .2 * math.sin(t * .8))); prop("MIE_Root", "goyang", lambda t: 1.); prop("MIE_Root", "steam", lambda t: 1.); prop("MIE_Root", "noodle_sway", lambda t: 1.)
    # bel melayang di samping hantu, lalu disodorkan ke titik gigit S01
    P0 = V((H.x + .27, H.y - .14, H.z + .34)); bl = O("BEL_Root")
    G(bl, lx=K((1, P0.x - B.x), (154, P0.x - B.x), (177, 0)), ly=K((1, P0.y - B.y), (154, P0.y - B.y), (177, 0)), lz=[K((1, P0.z - B.z - .5), (126, P0.z - B.z - .5), (146, P0.z - B.z), (154, P0.z - B.z), (177, 0))], s=K((1, .001), (126, .001), (142, .34), (154, .34), (177, 1)))
    hj = lampu(H + V((0, -.10, .03)), H + V((0, .06, .6)), 0, (.30, 1, .40), .14); AL.lapis(hj.data, "energy", -1, lambda t: K((56, 0), (78, 5), (166, 5), (182, 0))(t) * (.85 + .15 * math.sin(t * 1.1)), mutlak=True)
    bk = lampu(H + V((.5, .9, 1.0)), H + V((0, .1, .5)), 0, (.45, .65, 1), .5); AL.lapis(bk.data, "energy", -1, K((66, 0), (84, 22), (166, 22), (180, 0)), mutlak=True)
    dp = lampu(H + V((-.5, -1.1, .7)), H + V((0, .1, .5)), 0, (.70, .85, 1), .5); AL.lapis(dp.data, "energy", -1, K((112, 0), (136, 4.5), (164, 4.5), (180, 0)), mutlak=True)
    kam((1, dict(t=H + V((0, 0, .10)), az=-8, el=26, h=.95, uv=(.48, .58))), (70, dict(t=H + V((0, 0, .14)), az=-8, el=20, h=.95, uv=(.48, .56))), (118, dict(t=H + V((0, 0, .40)), az=-8, el=4, h=1.45, uv=(.46, .60))), (156, dict(t=H + V((0, -.02, .52)), az=-6, el=-3, h=1.20, uv=(.45, .62))), (180, dict(t=B, az=-12, el=3, h=1.37, uv=(.50, .64))), (n, dict(t=B, az=-12, el=3, h=1.36, uv=(.50, .64))))


def _geser(f, d):
    g = lambda t: f(t - d)  # noqa: E731
    g.loncat = getattr(f, "loncat", False)
    return g


for _k, _v in list(globals().items()):
    if len(_k) == 3 and _k[0] == "A" and _k[1:].isdigit():
        setattr(SA, _k, _v)
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    if a[0] == "cek":
        SA.susun(a[1]); SA.gambar(a[1], [int(x) for x in a[2:]] or CEK[a[1]], "gerak", 25, 6)
    else:
        bpy.ops.wm.open_mainfile(filepath=str(ROOT / f"scenes/shot_{a[1]}.blend"))
        SA.gambar(a[1], range(int(a[3]), min(int(a[4]), SA.panjang(a[1])) + 1, int(a[2])), "video", 40, 8)
    print("QA JADI", a)
