"""S06 versi ilustrasi: 18 penderitaan Deyan jadi kejadian 3D (bukan papan teks saja), tepat di kata VO.
Prop dibuat di ruang 'layar': x = kanan layar, -y = ke arah kamera, z = atas; akar diputar 180 karena kamera ada di +Y."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from shot_lib import *  # noqa: E402,F401,F403

LABEL = [(29.50, "SUSAH", .20, .70), (30.56, "REPOT", .80, .47), (31.24, "MISKIN", .79, .49), (31.98, "KELAPARAN", .21, .53), (32.90, "HOMELESS", .5, .90),
         (33.68, "BUSUNG\nLAPAR", .78, .42), (34.68, "PANUAN", .20, .84), (35.48, "PENYAKITAN", .27, .86), (36.34, "PENYAKIT\nORANG MISKIN", .5, .40),
         (37.66, "GAGAL", .20, .72), (38.40, "MENINGGAL\nBESOK", .77, .70), (39.46, "DIMUSUHI\nMASYARAKAT", .27, .80), (40.74, "DIBENCI\nREZIM", .77, .76),
         (41.74, "DIJAUHI\nTEMAN", .24, .80), (43.04, "JOMBLO\nSEUMUR HIDUP", .5, .365), (44.30, "MELARAT", .22, .72), (45.06, "ASAM\nLAMBUNG", .24, .86), (45.92, "DIOMONGIN\nTETANGGA", .5, .39)]
CUT = (31.15, 32.82, 33.64, 37.62, 41.70, 45.02)


def scol():
    return bpy.context.scene.collection


def akar(n, x, y, z, s=1.):
    r = C.empty(n, (-x, y, z), None, scol())
    r.rotation_euler, r.scale = (0, 0, math.pi), (s,) * 3
    return r


def hadir(o, a, z=None):
    """Hanya terlihat dari a sampai z."""
    for t, on in ((26.3, False), (a, True)) + (((z, False),) if z else ()):
        show(o, t, on)


def di(o, *ks, interp=None):
    """Kunci posisi layar: (t, x, y, z)."""
    for t, x, y, z in ks:
        key(o, "location", t, V((-x, y, z)))
    if interp:
        interp_all(o, interp)


def putar(o, *ks):
    for t, x, y, z in ks:
        key(o, "rotation_euler", t, (R(x), R(y), math.pi + R(z)))


def jatuh(o, t, x, y, z, dari=1.3, s=1.):
    """Jatuh dari atas dan memantul gepeng, mendarat di t."""
    di(o, (t - .22, x, y, z + dari), (t, x, y, z))
    for fc in fcurves(o):
        for kp in fc.keyframe_points:
            kp.easing, kp.interpolation = "EASE_IN", "QUAD"
    for tt, a, b in ((t, 1, 1), (t + .05, 1.12, .82), (t + .14, .96, 1.07), (t + .22, 1, 1)):
        key(o, "scale", tt, (s * a, s * a, s * b))


def tempel_kepala(o):
    upd()
    mw = o.matrix_world.copy()
    g = O["DEYAN_Rig"]
    o.parent, o.parent_type, o.parent_bone = g, "BONE", "head"
    upd()
    o.matrix_world = mw


def awan():
    r = akar("Awan", 0, .40, 2.13)
    m, col = clay("AwanMendung", (.20, .22, .27), .8, .1), scol()
    for i, (x, z, s) in enumerate(((0, .02, .19), (-.20, -.02, .15), (.20, -.01, .16), (-.34, -.05, .10), (.35, -.05, .11), (-.10, .10, .13), (.12, .11, .14))):
        C.sphere(f"Awan{i}", (x, .02 * (i % 3), z), (s, s * .8, s * .75), m, r, col, 1)
    air = C.make_glossy_mat("AirHujan", (.35, .62, .95), .08)
    rn = random.Random(3)
    for i in range(34):
        x, y = rn.uniform(-.38, .38), rn.uniform(-.40, .15)
        o = C.capsule(f"Hujan{i}", (x, y, -.12), (0, 0, 0), .0055, .075, air, r, col, 0, 8)
        a = 29.0 + rn.random() * .45
        for t, z in ((a, -.10), (a + .45, -1.55)):
            key(o, "location", t, V((x, y, z)), interp="LINEAR")
        for fc in fcurves(o):
            fc.modifiers.new("CYCLES")
    hadir(r, 29.30)
    di(r, (29.30, 1.2, .4, 2.13), (29.56, 0, .4, 2.13), (31, .02, .4, 2.15), (34, -.02, .4, 2.12), (38, .02, .4, 2.15), (42, -.02, .4, 2.12), (47.5, .02, .4, 2.14))


def beban():
    col = scol()
    g = akar("Galon", -.37, .30, 1.33)
    b = clay("GalonBiru", (.10, .38, .80), .25, .1)
    C.lathe("GalonBadan", [(.001, 0), (.125, 0), (.13, .03), (.118, .10), (.13, .14), (.118, .19), (.13, .23), (.125, .30), (.05, .37), (.045, .43), (.001, .43)], b, g, col)
    C.cylinder("GalonTutup", (0, 0, .44), (0, 0, 0), .05, .04, clay("TutupPutih", (.9, .9, .9), .5), g, col)
    k = akar("GasMelon", .37, .30, 1.33)
    h = clay("GasHijau", (.18, .62, .16), .4, .05)
    C.lathe("GasBadan", [(.001, .01), (.09, .01), (.15, .08), (.165, .16), (.14, .25), (.06, .30), (.001, .30)], h, k, col)
    C.torus("GasRing", (0, 0, .37), (0, 0, 0), .085, .012, h, k, col)
    for q in range(3):
        a = q * 2.1
        C.cylinder(f"GasTiang{q}", (.085 * math.cos(a), .085 * math.sin(a), .32), (0, 0, 0), .01, .10, h, k, col)
    C.cylinder("GasKatup", (0, 0, .32), (0, 0, 0), .02, .08, clay("Kuningan", (.8, .55, .15), .35), k, col)
    e = akar("KardusRepot", 0, .36, 1.78)
    C.box("KardusR", (0, 0, .11), (.34, .28, .21), clay("Kardus", (.62, .42, .22), .85), col, e, bevel=.008)
    C.box("KardusR_Lakban", (0, -.142, .11), (.05, .002, .21), clay("Lakban", (.82, .68, .42), .5), col, e, bevel=0)
    for o, t, p in ((g, 30.50, (-.37, .30, 1.33)), (k, 30.68, (.37, .30, 1.33)), (e, 30.86, (0, .36, 1.80))):
        hadir(o, t - .22, CUT[0])
        jatuh(o, t, *p)


def miskin():
    col = scol()
    s = clay("SayapNgengat", (.62, .36, .12), .8, 0)
    bd = clay("BadanNgengat", (.25, .18, .12), .8)
    for i, (dt, lx, lz) in enumerate(((0, .10, .30), (.14, -.12, .24), (.26, .02, .42))):
        r = akar(f"Ngengat{i}", .355, .88, 1.32)
        C.capsule(f"NgB{i}", (0, 0, 0), (R(70), 0, 0), .009, .05, bd, r, col, 1, 10)
        for sg in (-1, 1):
            p = C.empty(f"NgP{i}{sg}", (0, 0, 0), r, col)
            mesh(f"NgS{i}{sg}", [(0, 0, .018), (sg * .062, 0, .052), (sg * .070, 0, .022), (sg * .036, 0, -.004), (sg * .046, 0, -.034), (sg * .022, 0, -.044), (0, 0, -.018)], [tuple(range(7))], s, col, p)
            mesh(f"NgT{i}{sg}", [(sg * .062, -.002, .052), (sg * .070, -.002, .022), (sg * .060, -.002, .024), (sg * .052, -.002, .044)], [(0, 1, 2, 3)], bd, col, p)
            for q in range(26):
                key(p, "rotation_euler", 31.2 + q * .065, (0, 0, R(sg * (62 if q % 2 else -12))))
        a = 31.22 + dt
        hadir(r, a, CUT[1])
        di(r, (a, .355, .88, 1.30), (a + .25, .355 + lx * .5, .95, 1.32 + lz * .5), (a + .6, .355 + lx * -.6, 1.0, 1.32 + lz * .8), (a + 1.1, .355 + lx * 1.4, 1.0, 1.32 + lz), (32.8, .355 + lx * .3, 1.0, 1.36 + lz * 1.25))


def lapar():
    col = scol()
    r = akar("Piring", -.02, 1.12, 1.06)
    pt, tl = C.make_glossy_mat("Keramik", (.93, .93, .90), .2), clay("Tulang", (.88, .82, .68), .6)
    p = C.empty("PiringMiring", (0, 0, 0), r, col)
    p.rotation_euler.x = R(62)
    C.lathe("PiringBadan", [(.001, 0), (.10, 0), (.17, .025), (.175, .032), (.10, .012), (.001, .010)], pt, p, col)
    C.torus("PiringGaris", (0, 0, .030), (0, 0, 0), .158, .003, clay("GarisBiru", (.1, .25, .7), .4), p, col)
    C.capsule("IkanTulang", (0, 0, .03), (0, R(90), 0), .005, .20, tl, p, col, 1, 10)
    for i in range(5):
        h = .045 - .006 * i
        C.capsule(f"IkanRusuk{i}", (-.045 + i * .028, 0, .03), (R(90), 0, 0), .004, 2 * h, tl, p, col, 1, 8)
    C.sphere("IkanKepala", (-.105, 0, .032), (.034, .030, .014), tl, p, col, 1)
    C.sphere("IkanMata", (-.112, .006, .046), (.007, .007, .004), clay("Hitam", (.02, .02, .02), .5), p, col, 1, segs=10, rings=8)
    for sg in (-1, 1):
        C.sphere(f"IkanEkor{sg}", (.108, sg * .018, .03), (.022, .012, .005), tl, p, col, 1, rot=(0, 0, R(sg * 35)), segs=12, rings=8)
    hadir(r, 31.80, CUT[1])
    di(r, (31.80, -.02, 1.12, .55), (32.0, -.02, 1.12, 1.09), (32.1, -.02, 1.12, 1.06))
    putar(r, *((32.1 + .07 * i, 0, 4 if i % 2 else -4, 0) for i in range(11)))


def rumah_kardus():
    col = scol()
    r = akar("RumahKardus", 0, .40, 0)
    m, d = clay("Kardus", (.62, .42, .22), .85), clay("KardusGelap", (.42, .27, .13), .9)
    C.box("RK_Belakang", (0, .46, .88), (1.16, .02, 1.76), d, col, r, bevel=.004)
    for sg in (-1, 1):
        C.box(f"RK_Sisi{sg}", (sg * .58, 0, .88), (.02, .92, 1.76), m, col, r, bevel=.004)
        C.box(f"RK_Atap{sg}", (sg * .31, -.02, 1.90), (.76, 1.06, .022), m, col, r, bevel=.004, rot=(0, R(sg * 26), 0))
        C.box(f"RK_Lidah{sg}", (sg * .70, -.52, .88), (.26, .015, 1.5), m, col, r, bevel=.004, rot=(0, 0, R(sg * 22)))
    C.box("RK_Papan", (0, -.50, 1.86), (.62, .02, .15), clay("KardusTerang", (.80, .62, .38), .8), col, r, bevel=.004)
    C.text_obj("RK_Teks", "KOS DEYAN", (0, -.513, 1.86), (R(90), 0, 0), .092, clay("Spidol", (.03, .03, .04), .7), col, r, .001)
    hadir(r, 32.82, CUT[2])
    jatuh(r, 33.0, 0, .40, 0, 1.6)


def sakit():
    """Panu, termometer, hidung merah, kompres, koyo menempel di kepala; kuman mengitari."""
    col = scol()
    c, rd = V((0, .41, 1.545)), V((.192, .172, .187))

    def muka_(n, az, el, r3, mat, t, z=None):
        d = V((-math.sin(R(az)) * math.cos(R(el)), math.cos(R(az)) * math.cos(R(el)), math.sin(R(el))))
        p = V((c[i] + rd[i] * d[i] for i in range(3)))
        nrm = V((d[i] / rd[i] for i in range(3))).normalized()
        o = C.sphere(n, p, r3, mat, None, col, 1, segs=16, rings=10)
        o.rotation_euler = nrm.to_track_quat("Z", "Y").to_euler()
        tempel_kepala(o)
        b = o.scale.copy()
        for tt, k in ((t - .02, .0001), (t + .10, 1.3), (t + .18, 1)):
            key(o, "scale", tt, b * k)
        hadir(o, t - .02, z)
        return o
    pn = clay("Panu", (.97, .93, .86), .85, .1)
    for i, (az, el, s) in enumerate(((-38, -14, .026), (34, -20, .030), (-12, -34, .020), (48, 6, .020), (-52, 8, .022), (22, -38, .016), (-30, -32, .014), (55, -14, .015), (8, 24, .018))):
        muka_(f"Panu{i}", az, el, (s, s * .8, .004), pn, 34.66 + i * .07)
    muka_("HidungMerah", 0, -10, (.034, .034, .034), clay("Merah", (.85, .06, .04), .35, .1), 35.46)
    ko = clay("Koyo", (.90, .72, .48), .8)
    for i, az in enumerate((-60, 60)):
        muka_(f"Koyo{i}", az, 14, (.036, .030, .006), ko, 36.36 + i * .1)
    kp = C.sphere("Kompres", (0, .43, 1.79), (.12, .10, .055), clay("KompresBiru", (.25, .55, .92), .35, .1), None, col, 2)
    kt = C.cylinder("KompresTutup", (0, .43, 1.85), (0, 0, 0), .035, .03, clay("TutupPutih", (.9, .9, .9), .5), None, col)
    kc = C.make_glossy_mat("Kaca", (.88, .93, .96), .08)
    tr = [C.capsule("Termometer", (-.085, .66, 1.475), (R(-72), 0, R(36)), .010, .17, kc, None, col, 1, 12),
          C.sphere("TermoUjung", (-.132, .722, 1.501), (.016,) * 3, clay("Merah", (.85, .06, .04), .35, .1), None, col, 1, segs=12, rings=8)]
    for o in (kp, kt, *tr):
        tempel_kepala(o)
        b = o.scale.copy()
        for tt, k in ((35.44, .0001), (35.58, 1.2), (35.66, 1)):
            key(o, "scale", tt, b * k)
        hadir(o, 35.44)
    hj, pt, ht = clay("Kuman", (.30, .72, .10), .5, .15), clay("Putih", (.96, .96, .96), .4), clay("Hitam", (.02, .02, .02), .5)
    for i in range(4):
        r = akar(f"Kuman{i}", 0, .5, 1.5)
        C.sphere(f"KmB{i}", (0, 0, 0), (.048,) * 3, hj, r, col, 1)
        for q in range(11):
            u = V((0, 0, 1)); u.rotate(Euler((q * 1.9, q * .77, q * 2.4)))
            C.sphere(f"KmD{i}{q}", u * .055, (.011,) * 3, hj, r, col, 0, segs=8, rings=6)
        for sg in (-1, 1):
            C.sphere(f"KmM{i}{sg}", (sg * .018, -.042, .010), (.014,) * 3, pt, r, col, 1, segs=12, rings=8)
            C.sphere(f"KmP{i}{sg}", (sg * .016, -.055, .008), (.006,) * 3, ht, r, col, 1, segs=8, rings=6)
        C.sphere(f"KmX{i}", (0, -.047, -.016), (.014, .005, .006), ht, r, col, 1, segs=10, rings=6)
        hadir(r, 36.20, CUT[3])
        for q in range(15):
            t = 36.20 + q * .1
            a, k = i * 1.571 + q * .32, max(.30, .75 - q * .12)
            key(r, "location", t, V((-math.cos(a) * k, .86 + .06 * math.sin(a * 2), 1.52 + math.sin(a) * k * .82)))


def gagal():
    col = scol()
    r = akar("KertasNilai", 0, 1.10, 1.02)
    C.box("KN_Kertas", (0, 0, 0), (.42, .008, .54), clay("Kertas", (.95, .94, .90), .8), col, r, bevel=.002)
    ht, mr = clay("Spidol", (.03, .03, .04), .7), clay("TintaMerah", (.80, .03, .02), .6, 0, .0, (1, .05, .03), .25)
    C.text_obj("KN_Judul", "SKRIPSI DEYAN", (0, -.007, .215), (R(90), 0, 0), .042, ht, col, r, .0008)
    for i in range(4):
        C.box(f"KN_Garis{i}", (0, -.006, .165 - i * .028), (.32, .002, .007), clay("Garis", (.6, .6, .62), .8), col, r, bevel=0)
    C.text_obj("KN_Nilai", "E", (0, -.008, -.04), (R(90), 0, 0), .24, mr, col, r, .002)
    C.text_obj("KN_Tolak", "DITOLAK", (0, -.009, -.205), (R(90), R(-7), 0), .064, mr, col, r, .0015)
    hadir(r, 37.62, 39.60)
    di(r, (37.62, .0, 2.2, 1.35), (37.76, 0, 1.0, 1.04), (39.15, 0, 1.0, 1.02), (39.58, .12, 1.15, -.4))
    putar(r, (37.62, 0, 40, 0), (37.76, 0, 3, 0), (39.15, 0, 2, 0), (39.58, 30, 50, 0))


def meninggal():
    col = scol()
    r = akar("NisanBesok", .49, 1.04, -1.25, .86)
    bt = batu("BatuNisan")
    C.box("NB_Badan", (0, 0, .56), (.40, .11, 1.12), bt, col, r, bevel=.02)
    C.cylinder("NB_Atas", (0, 0, 1.12), (R(90), 0, 0), .20, .11, bt, r, col, .012)
    ht = clay("UkirHitam", (.03, .03, .035), .8)
    for i, (s, z, u) in enumerate((("DEYAN", 1.16, .070), ("BONTENG", 1.085, .058), ("WAFAT:", .985, .050), ("BESOK", .905, .088))):
        C.text_obj(f"NB_T{i}", s, (0, -.058, z), (R(90), 0, 0), u, ht, col, r, .001)
    hadir(r, 38.30, CUT[4])
    di(r, (38.30, .49, 1.04, -1.25), (38.52, .49, 1.04, .05), (38.62, .49, 1.04, 0))
    tn = akar("NB_Tanah", .49, 1.04, 0)
    for i in range(12):
        a = i * .5236
        C.sphere(f"NB_Gumpal{i}", (.25 * math.cos(a), .12 * math.sin(a), 0), (.07, .06, .05), clay("TanahGali", (.36, .22, .12), .95), tn, col, 1, segs=12, rings=8)
    hadir(tn, 38.36, CUT[4])
    pop(tn, 38.38)


def musuh():
    """Sandal warga beterbangan, lalu CCTV rezim menyorot."""
    col = scol()
    wr = [(.85, .10, .08), (.10, .35, .80), (.95, .70, .10), (.12, .55, .25)]
    tk = [(-1.0, 2.6, .9, -.18, .82, 1.30), (1.0, 2.6, 1.7, .16, .60, 1.62), (-.9, 2.8, 1.9, -.22, .80, 1.05), (.9, 2.6, .8, .20, .85, .98), (-1.0, 2.4, 1.5, -.10, .62, 1.66), (.7, 2.9, 1.2, .05, .88, 1.18), (-.5, 3.0, .7, .0, .86, .92)]
    for i, (x0, y0, z0, x1, y1, z1) in enumerate(tk):
        r = akar(f"SandalLempar{i}", x0, y0, z0, 1.1)
        w = clay(f"KaretSandal{i % 4}", wr[i % 4], .7)
        C.sphere(f"SL_Sol{i}", (0, 0, 0), (.055, .13, .014), clay("SolPutih", (.92, .90, .86), .8), r, col, 1)
        C.sphere(f"SL_Alas{i}", (0, 0, -.012), (.053, .128, .010), w, r, col, 1)
        for sg in (-1, 1):
            C.capsule(f"SL_Tali{i}{sg}", (sg * .022, -.035, .028), (R(68), 0, R(sg * 28)), .007, .10, w, r, col, 1, 8)
        t = 39.30 + i * .19
        hadir(r, t, t + .82)
        di(r, (t, x0, y0, z0), (t + .16, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2 + .16), (t + .28, x1, y1, z1), (t + .48, x1 * 1.9, y1 + .35, z1 + .12), (t + .80, x1 * 3.2, y1 + .6, -.2))
        putar(r, (t, 40, 0, 0), (t + .28, 330 + 30 * i, 60, 40), (t + .80, 800, 160, 90))
    p = akar("CCTV", -.56, .55, -1.9)
    ab, ht = clay("CCTVAbu", (.72, .74, .76), .4), clay("CCTVHitam", (.03, .03, .04), .3)
    C.cylinder("CC_Tiang", (0, 0, .85), (0, 0, 0), .022, 1.75, ab, p, col)
    for i, (z, dx) in enumerate(((1.74, 0), (1.44, .0))):
        k = C.empty(f"CC_Kepala{i}", (dx, -.03, z), p, col)
        C.box(f"CC_B{i}", (0, -.04, 0), (.11, .24, .10), ab, col, k, bevel=.015)
        C.cylinder(f"CC_L{i}", (0, -.165, 0), (R(90), 0, 0), .038, .03, ht, k, col)
        C.sphere(f"CC_M{i}", (0, -.182, 0), (.016,) * 3, clay("LampuMerah", (1, .05, .03), .4, 0, .0, (1, .03, .02), 9), k, col, 1, segs=10, rings=8)
        # menoleh dari depan ke arah Deyan (kanan layar)
        for t, a in ((40.80, -30), (40.98, -30), (41.10, 48), (41.65, 52)):
            key(k, "rotation_euler", t, (R(-8 if i == 0 else 4), 0, R(a)))
    hadir(p, 40.62, CUT[4])
    di(p, (40.62, -.56, .55, -1.9), (40.80, -.56, .55, .04), (40.88, -.56, .55, 0))
    for i, z in enumerate((1.72, 1.42)):
        s = spot_hp(f"SorotCCTV{i}", (.46, .85, z), (0, .62, 1.52 - .25 * i), 0, 26, (1, .05, .03))
        for t, e in ((41.06, 0), (41.12, 60), (CUT[4] - .02, 60), (CUT[4], 0)):
            s.data.energy = e
            s.data.keyframe_insert("energy", frame=F(t))


def teman():
    cast(MANEH=((.62, -.10, 0), 180), ASEP=((-.62, -.10, 0), 180))
    for P, sg in (("MANEH", 1), ("ASEP", -1)):
        r = O[f"{P}_Root"]
        # kunci hanya objek yang memang terlihat (fx/ekspresi lain tetap diatur expr)
        r.location.z = 0
        expr(P, "kaget", CUT[4])
        clay_pose(P, "idle", CUT[4])
        for t, a in ((CUT[4], 180), (42.02, 180), (42.20, 180 - sg * 90)):
            key(r, "rotation_euler", t, (0, 0, R(a)))
        key(r, "scale", CUT[4] - .02, (.0001,) * 3, interp="CONSTANT")
        key(r, "scale", CUT[4], (1, 1, 1))
        jalan(P, 42.12, 43.38, (sg * .62, -.10, 0), (sg * 1.62, -.10, 0), .36, 30)
        key(r, "scale", 43.42, (1, 1, 1), interp="CONSTANT")
        key(r, "scale", 43.44, (.0001,) * 3)


def jomblo():
    col = scol()
    m = clay("HatiMerah", (.88, .05, .10), .3, .1)
    n = 40
    pt = []
    for i in range(n + 1):                       # setengah kanan hati, dari lekuk atas ke ujung bawah
        a = math.pi * i / n
        pt.append((.016 * 16 * math.sin(a) ** 3, .016 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))))
    zz = [(.030, -.17), (-.028, -.08), (.030, .0)]  # garis retak
    r = akar("Hati", 0, 1.22, 1.25)
    for sg in (1, -1):
        p = C.empty(f"HatiP{sg}", (0, 0, 0), r, col)
        luar = [(sg * x, z) for x, z in pt]
        poli = luar + [(x, z) for x, z in zz]
        k = len(poli)
        vs = [(x, y, z) for y in (-.035, .035) for x, z in poli]
        fs = [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)]
        o = mesh(f"HatiB{sg}", vs, fs, m, col, p)
        b = o.modifiers.new("B", "BEVEL")
        b.width, b.segments = .016, 3
        for t, a, dx, dz in ((43.42, 0, 0, 0), (43.52, sg * 13, sg * .03, .02), (43.80, sg * 18, sg * .05, 0), (44.20, sg * 75, sg * .30, -1.7)):
            key(p, "rotation_euler", t, (0, R(a), 0))
            key(p, "location", t, V((dx, 0, dz)))
    hadir(r, 43.02, 44.22)
    pop(r, 43.04, 1.0)


def melarat():
    col = scol()
    r = akar("Tong", 0, .44, 0)
    ky = [clay(f"KayuTong{i}", c, .75) for i, c in enumerate(((.46, .27, .12), (.40, .22, .09), (.52, .31, .15)))]
    bs = clay("BesiTong", (.22, .23, .25), .4)
    n = 20
    for i in range(n):
        a = i / n * math.tau
        vs, fs = [], []
        for q in range(7):
            z = .32 + q * .117
            rr = .53 + .055 * math.sin(math.pi * q / 6)
            for d in (0, -.03):
                for s in (-.47, .47):
                    b = a + s * math.tau / n
                    vs.append(((rr + d) * math.cos(b), (rr + d) * math.sin(b), z))
        for q in range(6):
            j = q * 4
            fs += [(j, j + 1, j + 5, j + 4), (j + 3, j + 2, j + 6, j + 7), (j + 2, j, j + 4, j + 6), (j + 1, j + 3, j + 7, j + 5)]
        fs += [(0, 2, 3, 1), (24, 25, 27, 26)]
        mesh(f"Tong{i}", vs, fs, ky[i % 3], col, r)
    C.lathe("TongDalam", [(.500, .33), (.548, .67), (.500, 1.01), (.492, 1.01), (.540, .67), (.492, .33)], clay("TongGelap", (.10, .055, .025), .9), r, col)
    for i, (z, rr) in enumerate(((.42, .565), (.92, .565))):
        C.lathe(f"TongBesi{i}", [(rr, z - .025), (rr + .012, z - .025), (rr + .012, z + .025), (rr, z + .025)], bs, r, col)
    for sg in (-1, 1):
        k = kabel(f"TongTali{sg}", [(-sg * .24, .98, 1.0), (-sg * .24, .86, 1.24), (-sg * .24, .52, 1.42), (-sg * .24, .20, 1.36), (-sg * .24, -.06, 1.0)], .020, (.33, .20, .10))
        upd()
        mw = k.matrix_world.copy()
        k.parent = r
        k.matrix_parent_inverse = r.matrix_world.inverted()
        k.matrix_world = mw
    hadir(r, 44.08)
    jatuh(r, 44.30, 0, .44, 0, 1.5)


def asam():
    col = scol()
    m = C.make_glossy_mat("Asam", (.45, .85, .06), .06)
    rn = random.Random(9)
    for i in range(16):
        s = rn.uniform(.018, .045)
        o = C.sphere(f"Asam{i}", (0, .60, 1.45), (s,) * 3, m, None, col, 1, segs=14, rings=10)
        t = 45.08 + i * .055
        dx, dz = rn.uniform(-.34, .34), rn.uniform(.05, .42)
        b = o.scale.copy()
        for tt, k in ((t - .02, .0001), (t + .12, 1), (t + .75, 1.1), (t + .80, .0001)):
            key(o, "scale", tt, b * k)
        key(o, "location", t, V((.01, .58, 1.45)))
        key(o, "location", t + .25, V((dx * .5, .85, 1.45 + dz * .7)))
        key(o, "location", t + .8, V((dx, .95, 1.45 + dz)))
        hadir(o, t - .02, t + .82)
    l = light("MukaHijau", "POINT", (0, .95, 1.35), None, 0, (.35, 1, .08), .08)
    for t, e in ((45.04, 0), (45.14, 9), (45.95, 9), (46.2, 2.5)):
        l.data.energy = e
        l.data.keyframe_insert("energy", frame=F(t))


def tetangga():
    col = scol()
    kl, ht, bb = clay("KulitTetangga", (.70, .44, .28), .6, .1), clay("Hitam", (.02, .02, .02), .5), clay("BalonPutih", (.96, .96, .94), .6)
    pt = clay("Putih", (.96, .96, .96), .4)
    for i, (sg, w, tx) in enumerate(((-1, (.62, .14, .36), "psst..."), (1, (.10, .42, .52), "kasihan ya"))):
        r = akar(f"Tetangga{i}", sg * 1.0, 1.15, 1.30)
        k = C.empty(f"TtKepala{i}", (0, 0, 0), r, col)
        k.rotation_euler = (0, R(-sg * 12), R(-sg * 38))        # menoleh ke Deyan
        jb = clay(f"Jilbab{i}", w, .8, .1)
        C.sphere(f"TtJ{i}", (0, .025, .01), (.150, .145, .165), jb, k, col, 2)
        C.sphere(f"TtBahu{i}", (0, .05, -.25), (.20, .15, .17), jb, k, col, 2)
        C.sphere(f"TtM{i}", (0, -.050, -.005), (.108, .090, .122), kl, k, col, 2)
        for s in (-1, 1):
            C.sphere(f"TtE{i}{s}", (s * .042, -.128, .020), (.021, .014, .024), pt, k, col, 1, segs=12, rings=8)
            C.sphere(f"TtP{i}{s}", (s * .042 - sg * .007, -.140, .020), (.010, .007, .012), ht, k, col, 1, segs=10, rings=8)
            C.capsule(f"TtA{i}{s}", (s * .042, -.128, .062), (0, R(90 + s * 16), 0), .005, .044, ht, k, col, 1, 8)
        C.sphere(f"TtH{i}", (0, -.146, -.010), (.013, .012, .011), kl, k, col, 1, segs=10, rings=8)
        ml = C.sphere(f"TtMl{i}", (0, -.132, -.056), (.026, .012, .014), clay("MulutMerah", (.55, .05, .06), .5), k, col, 1, segs=12, rings=8)
        b = ml.scale.copy()
        for q in range(15):
            key(ml, "scale", 46.0 + q * .1, V((b.x, b.y, b.z * (1.7 if (q + i) % 2 else .5))))
        hadir(r, 45.80)
        x = sg * .33
        di(r, (45.80 + .1 * i, sg * 1.0, 1.15, 1.26), (46.02 + .1 * i, x, 1.15, 1.30), (46.7, x, 1.15, 1.285), (47.5, x, 1.15, 1.30))
        bl = akar(f"Balon{i}", sg * .235, 1.12, 1.62 + .10 * i)
        C.sphere(f"BlB{i}", (0, 0, 0), (.150 if i else .115, .012, .058), bb, bl, col, 2)
        C.cone(f"BlE{i}", (sg * .05, 0, -.062), (R(180), 0, 0), .022, .0, .05, bb, bl, col, 16)
        C.text_obj(f"BlT{i}", tx, (0, -.018, 0), (R(90), 0, 0), .050, ht, col, bl, .0008)
        hadir(bl, 46.10 + .28 * i)
        pop(bl, 46.12 + .28 * i)


def label(co):
    """Label kecil, satu per satu, menempel di kamera supaya selalu terbaca dan tidak menutupi wajah / pita subtitle."""
    col, sc = scol(), bpy.context.scene
    colr = [(.62, .02, .015), (.02, .08, .42), (.36, .02, .25), (.62, .20, .01)]
    wt = clay("TintaPutih", (.97, .95, .90), .6, 0, .0, (1, .97, .9), .55)
    for i, (t, s, u, v) in enumerate(LABEL):
        sc.frame_set(F(t + .1))
        x0, x1, y0, y1, z = cc._frame_box(co, sc)
        d = .60
        k = d / -z
        r = C.empty(f"Label{i}", (0, 0, 0), None, col)
        r.parent = co
        r.location = ((x0 + u * (x1 - x0)) * k, (y0 + v * (y1 - y0)) * k, -d)
        r.rotation_euler = (0, 0, R((-6, 5, 4, -5)[i % 4]))
        g = (y1 - y0) * k * .021                # tinggi huruf mengikuti lensa
        n = s.split("\n")
        w, h = g * (.80 * max(map(len, n)) + 1.2), g * (1.28 * len(n) + .75)
        C.box(f"Lb{i}_K", (0, 0, 0), (w, h, .002), clay(f"KertasTinta{i % 4}", colr[i % 4], .7, 0, .01, colr[i % 4], .35), col, r, bevel=.0015)
        C.text_obj(f"Lb{i}_T", s, (0, 0, .0016), (0, 0, 0), g * 1.25, wt, col, r, .0004)
        z_ = min([LABEL[i + 1][0] - .06 if i + 1 < len(LABEL) else 47.5] + [c for c in CUT if c > t + .3])
        hadir(r, t - .04, z_)
        for tt, q in ((t - .05, 1.5), (t + .06, .92), (t + .13, 1)):
            key(r, "scale", tt, (q,) * 3)


def S06():
    t0, t1 = new_scene("S06", "siang", 0)
    cast(DEYAN=((0, .4, 0), 180))
    g = O["DEYAN_Rig"]
    keyrig("DEYAN", t0)
    for k in ("smile", "look_x", "look_y"):       # batas bawah asli 0: cemberut & lirik kanan/bawah ikut terkunci
        O["DEYAN_Root"].id_properties_ui(k).update(min=-1.5, soft_min=-1.5)
        for o in tree(O["DEYAN_Root"]):
            kb = o.data.shape_keys.key_blocks.get(k) if o.type == "MESH" and o.data.shape_keys else None
            if kb:
                kb.slider_min = -1.5
    for t, kw in ((t0, dict(smile=.4, brow_up=.5, mouth_open=0, look_y=0, look_x=0)), (29.3, dict(smile=.4, brow_up=.5, look_y=0)), (29.6, dict(smile=-.7, brow_up=1, look_y=.8)), (30.8, dict(smile=-1, brow_up=1, look_y=.6)),
                  (31.2, dict(smile=-1, brow_up=1, look_y=-.3, look_x=-.8)), (31.95, dict(look_x=-.8, look_y=-.3)), (32.1, dict(look_x=0, look_y=-.9, smile=-1)), (33.6, dict(look_y=0, smile=-1, mouth_open=0)),
                  (33.75, dict(mouth_open=.7, look_y=-.8)), (34.6, dict(mouth_open=.2, look_y=0)), (35.4, dict(mouth_open=0, brow_up=1)), (36.5, dict(look_x=.8)), (37.0, dict(look_x=-.8)), (37.6, dict(look_x=0, look_y=0)),
                  (37.8, dict(look_y=-.8, mouth_open=.4)), (38.5, dict(look_y=0, look_x=-.8)), (39.3, dict(look_x=0, mouth_open=.5)), (40.9, dict(look_x=.8, mouth_open=.2)), (41.72, dict(look_x=0)), (42.2, dict(look_x=.8)), (42.8, dict(look_x=-.8)),
                  (43.1, dict(look_x=0, look_y=-.4)), (44.3, dict(look_y=-.8, mouth_open=.4)), (45.0, dict(look_y=0, mouth_open=.1, smile=-1)), (45.12, dict(mouth_open=1, smile=0)), (45.9, dict(mouth_open=.8)), (46.05, dict(mouth_open=.05, smile=-1, look_x=.7)), (46.7, dict(look_x=-.7)), (47.5, dict(look_x=0, look_y=.2))):
        prop("DEYAN", t=t, **kw)
    # badan tersentak tiap kena
    r = O["DEYAN_Root"]
    key(r, "scale", t0, (1, 1, 1))
    for t in (30.50, 30.68, 30.86, 33.0, 37.76, 39.58, 39.77, 39.96, 40.15, 40.34, 40.53, 40.72, 44.30):
        for dt, z in ((0, 1), (.04, .955), (.11, 1.015), (.17, 1)):
            key(r, "scale", t + dt, (2 - z, 2 - z, z))
    # busung lapar: perut menggembung, lengan & kepala tidak ikut membesar
    for b in ("neck", "upperarm.L", "upperarm.R"):
        g.data.bones[b].inherit_scale = "NONE"
    for b, k in (("spine", 1.), ("chest", .55)):
        p = g.pose.bones[b]
        if b == "chest":
            g.data.bones[b].inherit_scale = "NONE"
        for t, s in ((33.66, 0), (33.95, .42), (34.05, .34), (34.2, .38), (35.3, .38), (37.6, .38), (CUT[3], 0)):
            p.scale = (1 + s * k * .55, 1, 1 + s * k)
            p.keyframe_insert("scale", frame=F(t))
    awan(), beban(), miskin(), lapar(), rumah_kardus(), sakit(), gagal(), meninggal(), musuh(), teman(), jomblo(), melarat(), asam(), tetangga()
    light("Key", "AREA", (1.4, 2.8, 2.6), (0, .4, 1.4), 80, (1, .93, .82), 1)
    light("Isi", "AREA", (-1.6, 3.2, 1.4), (0, .5, 1.2), 30, (.8, .9, 1), 1.2)
    a, e = V((0, .4, 1.60)), 1 / 60
    sh = lambda t, *k: (t, *k)
    cam([sh(t0, (0, 3.75, 1.42), a, (.5, .62), 44), sh(CUT[0] - e, (0, 3.62, 1.42), a, (.5, .62), 44),
         sh(CUT[0], (.05, 2.65, 1.40), (-.20, .84, 1.30), (.60, .60), 40), sh(CUT[1] - e, (.05, 2.55, 1.42), (-.17, .84, 1.30), (.60, .60), 40),
         sh(CUT[1], (.25, 4.55, 1.10), a, (.5, .64), 44), sh(CUT[2] - e, (.22, 4.35, 1.10), a, (.5, .64), 44),
         sh(CUT[2], (.35, 3.15, 1.25), a, (.5, .66), 40), sh(34.6, (.18, 2.65, 1.36), a, (.5, .65), 42), sh(CUT[3] - e, (-.12, 2.35, 1.46), a, (.5, .63), 42),
         sh(CUT[3], (0, 4.15, .95), a, (.5, .66), 44), sh(CUT[4] - e, (.0, 3.95, 1.0), a, (.5, .66), 44),
         sh(CUT[4], (0, 4.75, 1.50), a, (.5, .63), 46), sh(CUT[5] - e, (0, 3.95, 1.45), a, (.5, .63), 46),
         sh(CUT[5], (.10, 3.05, 1.40), a, (.5, .66), 46), sh(t1, (0, 2.95, 1.46), a, (.5, .66), 46)])
    co = O["CAM"]
    for fc in fcurves(co) + fcurves(co.data):    # potongan kamera tajam: tidak ada gerak di antara dua sudut
        for kp in fc.keyframe_points:
            if any(int(round(kp.co.x)) == F(c - e) for c in CUT):
                kp.interpolation = "CONSTANT"
    label(co)
    sc = bpy.context.scene
    for c in CUT:                                # tanpa blur gerak di frame potongan
        for f, v in ((F(c) - 2, .5), (F(c) - 1, 0.), (F(c), 0.), (F(c) + 1, .5)):
            sc.render.motion_blur_shutter = v
            sc.render.keyframe_insert("motion_blur_shutter", frame=f)
    sc.render.motion_blur_shutter = .5
    simpan("S06")


if __name__ == "__main__":
    S06()
