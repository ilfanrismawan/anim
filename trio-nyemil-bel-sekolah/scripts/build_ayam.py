"""Dua ayam jago lucu untuk adu panco -> assets/chr_ayam/CHR_AyamJago.blend
CHR_Ayam_SMP (kemeja putih, dasi biru, celana biru) dan CHR_Ayam_KAMPUNG (ikat kepala). Root AYAM_<X>_Root, tinggi ±0,72 m, depan -Y.
Titik genggam panco: 0,30 m di depan root, meja setinggi 0,26 m. Jadi dua ayam berhadapan berjarak 0,60 m; panco lawan = kebalikan tandanya."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib_rakit import *  # noqa

start()
random.seed(11)
KTR = [("siap", 0, "sayap kanan ke posisi panco", 0, 1), ("panco", 0, "1 menang, -1 kalah (butuh siap=1)", -1, 1), ("ngotot", 0, "badan gemetar menahan", 0, 1), ("kokok", 0, "paruh terbuka, leher naik", 0, 1),
       ("kedip", 0, "mata menutup", 0, 1), ("marah", .4, "alis menukik", 0, 1), ("menoleh", 0, "kepala kiri/kanan", -1, 1), ("sorak", 0, "dua sayap ke atas", 0, 1), ("tepuk", 0, "sayap kiri menepuk ke samping", 0, 1)]
MERAH, KUNING, PUTIH = clayb("AY_Merah", (214, 32, 34), .55, .3), clayb("AY_Kuning", (242, 176, 44), .5), clay("AY_Putih", (248, 248, 242), .25, coat=.5)
HITAM, PUPIL, MULUT = clayb("AY_Hitam", (24, 22, 26), .6), clay("AY_Pupil", (8, 8, 10), .08, coat=1.), clay("AY_Mulut", (110, 20, 26), .7)
KEMEJA, BIRU = clayb("AY_Kemeja", (244, 244, 246), .8, .3), clayb("AY_Biru", (28, 56, 128), .75, .3)
JENIS = {"SMP": dict(badan=(190, 74, 30), hackle=(240, 160, 50), sayap=(150, 48, 24), ekor=[(18, 74, 70), (22, 46, 92), (30, 96, 60)]),
         "KAMPUNG": dict(badan=(48, 44, 52), hackle=(222, 214, 196), sayap=(84, 78, 90), ekor=[(30, 30, 40), (60, 58, 74), (200, 196, 186)])}
LA = LB = .178

for n_, (P, w) in enumerate(JENIS.items()):
    C, X = newcol(f"CHR_Ayam_{P}"), f"AY_{P}_"
    root = empty(f"AYAM_{P}_Root", (0, 0, 0), C)
    for a in KTR:
        prop(root, *a)
    BD, HK, SY = clayb(X + "MBadan", w["badan"], .72, .4, 45), clayb(X + "MHackle", w["hackle"], .7, .4, 45), clayb(X + "MSayap", w["sayap"], .72, .4, 45)
    B = empty(X + "Badan", (0, 0, .13), C, root)
    drv(B, "rotation_euler", root, "0.02*ngotot*sin(frame*1.9)", 1)
    drv(B, "location", root, "0.003*ngotot*sin(frame*2.6)", 0)
    smp = P == "SMP"
    # kaki dan cakar
    for s in (-1, 1):
        cyl(X + "Kaki", (s * .060, .01, .075), .014, .13, KUNING, C, (0, 0, 0), root, 16)
        for k, a in enumerate((-32, 0, 32)):
            sph(X + "Cakar", (s * .060 + .034 * math.sin(R(a)), .01 - .038 * math.cos(R(a)), .014), (.013, .042, .013), KUNING, C, root, 16, (0, 0, R(a)))
        sph(X + "CakarBlk", (s * .060, .040, .014), (.011, .026, .011), KUNING, C, root, 16)
        sph(X + "Paha", (s * .062, .005, .155), (.054, .060, .062), BIRU if smp else BD, C, B, 24)
    # badan
    sph(X + "Tubuh", (0, .01, .265), (.132, .140, .155), KEMEJA if smp else BD, C, B, 48)
    if smp:
        sph(X + "Celana", (0, .012, .200), (.128, .136, .100), BIRU, C, B, 40)
        tor(X + "Sabuk", (0, .011, .238), .1290, .0095, HITAM, C, (0, 0, 0), B).scale = (1.02, 1.075, 1)
        box(X + "Gesper", (0, -.139, .238), (.030, .010, .022), KUNING, C, B, .004)
        sph(X + "DasiSimpul", (0, -.112, .368), (.018, .013, .015), BIRU, C, B, 16)
        sph(X + "Dasi", (0, -.126, .316), (.021, .009, .054), BIRU, C, B, 24, (R(-18), 0, 0))
        for s in (-1, 1):
            box(X + "Kerah", (s * .034, -.098, .385), (.060, .012, .030), KEMEJA, C, B, .005, (R(-30), R(s * 28), R(s * 16)))
        box(X + "Saku", (.064, -.108, .312), (.046, .008, .040), KEMEJA, C, B, .005, (R(8), 0, R(30)))
        box(X + "Bet", (.064, -.114, .318), (.024, .006, .022), KUNING, C, B, .003, (R(8), 0, R(30)))
    # ekor
    for i in range(9):
        a = (i - 4) / 4
        bulu(X + f"Ekor{i}", (a * .035, .125, .275 + .02 * (1 - abs(a))), .30 - .07 * abs(a), .026, clayb(X + f"MEkor{i % 3}", w["ekor"][i % 3], .45, .3), C, B, (R(-28 - 8 * (i % 3)), R(a * 30), 0), .75)
    # leher + kepala
    L = empty(X + "Leher", (0, -.02, .375), C, B)
    vas(X + "LeherM", (0, -.02, .335), [(0, 0), (.092, .0), (.082, .05), (.062, .11), (.052, .17), (0, .185)], HK, C, L)
    for lap, (r0, z0, nb, pj) in enumerate(((.060, .455, 11, .090), (.052, .505, 9, .080))):
        for i in range(nb):
            a = i * math.tau / nb + lap * .3
            if smp and lap == 0 and math.sin(a) < -.6:
                continue                                           # dasi tetap terlihat
            bulu(X + f"Rumbai{lap}{i}", (r0 * math.cos(a), -.02 + r0 * math.sin(a), z0), pj, .023, HK, C, L, (R(158), 0, a + R(90)), .12)
    H = empty(X + "Kepala", (0, -.025, .535), C, L)
    drv(H, "rotation_euler", root, "0.8*menoleh+0.05*ngotot*sin(frame*2.3)", 2)
    drv(H, "rotation_euler", root, "0.18*ngotot-0.45*kokok", 0)
    drv(L, "location", root, f"{L.location.z:.4f}+0.03*kokok", 2)
    sph(X + "Muka", (0, -.030, .570), (.070, .072, .072), HK, C, H, 40)
    for i, (y, z, r) in enumerate(((-.075, .640, .024), (-.040, .658, .030), (.0, .652, .028), (.034, .630, .022))):
        sph(X + f"Jengger{i}", (0, y, z), (.012, r * .85, r * 1.25), MERAH, C, H, 20)
    for s in (-1, 1):
        sph(X + "Pial", (s * .016, -.092, .508), (.013, .013, .030), MERAH, C, H, 20)
        sph(X + "Mata", (s * .036, -.082, .585), (.024, .018, .027), PUTIH, C, H, 28)
        sph(X + "Pupil", (s * .034, -.098, .584), (.010, .006, .012), PUPIL, C, H, 20)
        o = sph(X + "Kelopak", (s * .036, -.081, .585), (.027, .021, .030), HK, C, H, 28)
        drv(o, "location", root, f"{o.location.z:.4f}+0.030*(1-kedip)", 2)
        drv(o, "location", root, f"{o.location.y:.4f}+0.018*(1-kedip)", 1)
        o = sph(X + "Alis", (s * .037, -.092, .620), (.029, .009, .009), HITAM, C, H, 20)
        drv(o, "rotation_euler", root, f"{-s * .55}*marah", 1)
        drv(o, "location", root, f"{o.location.z:.4f}-0.008*marah", 2)
        sph(X + "Kuping", (s * .068, -.015, .560), (.008, .016, .020), MERAH, C, H, 16)
    pa = empty(X + "ParuhAtas", (0, -.090, .555), C, H)
    pb = empty(X + "ParuhBawah", (0, -.088, .548), C, H)
    sph(X + "ParuhA", (0, -.118, .556), (.021, .042, .015), KUNING, C, pa, 24, (R(12), 0, 0))
    sph(X + "ParuhB", (0, -.108, .543), (.016, .030, .009), KUNING, C, pb, 24)
    sph(X + "RonggaMulut", (0, -.094, .549), (.013, .018, .010), MULUT, C, H, 16)
    drv(pa, "rotation_euler", root, "-0.40*kokok-0.10*ngotot", 0)
    drv(pb, "rotation_euler", root, "0.65*kokok+0.05*ngotot", 0)
    if not smp:
        tor(X + "IkatKepala", (0, -.030, .603), .064, .011, MERAH, C, (R(-8), 0, 0), H)
        for s in (-1, 1):
            bulu(X + f"IkatEkor{s}", (s * .008, .036, .605), .090, .013, MERAH, C, H, (R(-125), R(s * 22), 0), .25)
    # sayap sebagai lengan
    for S, s in (("L", 1), ("R", -1)):
        sh = (s * .122, -.015, .345)
        bh = empty(X + "Bahu" + S, sh, C, B)
        sk = empty(X + "Siku" + S, (sh[0], sh[1], sh[2] - LA), C, bh)
        kain = KEMEJA if smp else SY
        sph(X + "SayapBahu" + S, (sh[0], sh[1], sh[2] - .02), (.044, .050, .050), kain, C, bh, 28)
        sph(X + "SayapAtas" + S, (sh[0], sh[1], sh[2] - LA * .5), (.034, .042, LA * .58), kain, C, bh, 28)
        if smp:
            tor(X + "Manset" + S, (sh[0], sh[1], sh[2] - LA * .86), .030, .008, KEMEJA, C, (0, 0, 0), bh)
        sph(X + "SayapSiku" + S, (sh[0], sh[1], sh[2] - LA), (.030, .034, .034), SY, C, sk, 24)
        sph(X + "SayapBawah" + S, (sh[0], sh[1], sh[2] - LA - LB * .48), (.027, .036, LB * .54), SY, C, sk, 28)
        for k in range(3):                                         # bulu ujung = jari
            sph(X + f"Jari{S}{k}", (sh[0] - s * .010, sh[1] + (.022 - .022 * k), sh[2] - LA - LB * 1.02), (.015, .014, .036), HK if k == 1 else SY, C, sk, 16, (R((k - 1) * -14), 0, 0))
        rest = ik(sh, (s * .185, -.030, .075), (s, .6, 0), LA, LB)
        po = {"sorak": ik(sh, (s * .235, -.03, .655), (s, 0, -.4), LA, LB)}
        if S == "L":
            po["tepuk"] = ik(sh, (.36, 0, .25), (0, -.2, 1), LA, LB)
            po["siap"] = ik(sh, (.130, -.245, .285), (1, .1, .3), LA, LB)       # tangan bebas bertumpu di meja
        g = [ik(sh, (.150 * math.sin(R(35) * q), -.30, .275 + .150 * math.cos(R(35) * q)), (-.8, .1, -1), LA, LB) for q in (-1, 0, 1)]
        for j, o in enumerate((bh, sk)):
            for a in range(3):
                wr = lambda v: (v + math.pi) % math.tau - math.pi  # noqa: E731
                e = f"{rest[j][a]:.4f}"
                for k, q in po.items():
                    e += f"{wr(q[j][a] - rest[j][a]):+.4f}*{k}"
                if S == "R":
                    t0, tm, tp = wr(g[1][j][a] - rest[j][a]), wr(g[0][j][a] - g[1][j][a]), wr(g[2][j][a] - g[1][j][a])
                    e += f"+siap*({t0:.4f}{(tp - tm) / 2:+.4f}*panco{(tp + tm) / 2:+.4f}*panco*panco)"
                drv(o, "rotation_euler", root, e, a)
    root.location.x = n_ * .8
save("chr_ayam/CHR_AyamJago.blend")
