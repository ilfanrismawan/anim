"""Prop baris 2 & 6–12 -> assets/sekolah_props/SET_Props_BanStum.blend
Jalankan dulu: python scripts/paint_props.py
blender -b --factory-startup --python-exit-code 1 -P scripts/build_props_sekolah.py
Sub-collection (urut sumbu X): PROP_HP_* (x -2), PROP_BukuPR (x -1), CHR_BelGuruBK (x 0), PROP_SeblakPel (x 1),
CHR_Cilok (x 2), PROP_GerobakCilok (x 3.4), CHR_SapiTeh (x 5.5). Depan ke -Y.
Kontrol (PROPS_Root): gepeng, dentang, marah, semprot, cilok_senyum, seruput."""
import sys
import random
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import char_lib as LB

LB.setup("SET_Props_BanStum", "PROPS_Root", "sekolah_props", dict(
    gepeng=(0., 0., "buku PR digilas jadi gepeng"), dentang=(0., -1., "palu bel berayun + getar (-1..1)"),
    marah=(1., 0., "alis bel guru BK menukik"), semprot=(0., 0., "cilok menyemprot kuah"),
    cilok_senyum=(0., 0., "cilok nyengir puas"), seruput=(0., 0., "sapi menyeruput (mata merem, cangkir naik)")))
from char_lib import *

TAU = 2 * math.pi
rnd = random.Random(11)


def sc(n):
    return subcollection(n)


def box(n, c, s, m, col, bev=.01, seg=3):
    x, y, z = (q / 2 for q in s)
    vs = [V(c) + V((sx * x, sy * y, sz * z)) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    o = mesh(n, vs, fs, m, col)
    normals(o)
    for p in o.data.polygons:
        p.use_smooth = False
    if bev:
        mod(o, "BEVEL", width=bev, segments=seg)
    o.parent = ROOT
    return o


def P(o):
    o.parent = ROOT
    return o


def texmat(n, f, emit=0., rough=.3):
    m = mat(n, (255, 255, 255), rough, bump=0)
    t, _ = img_node(m, f)
    b = m.node_tree.nodes["Principled BSDF"].inputs
    m.node_tree.links.new(t.outputs[0], b["Base Color"])
    if emit:
        m.node_tree.links.new(t.outputs[0], b["Emission Color"])
        b["Emission Strength"].default_value = emit
    return m


def uvquad(n, c, w, h, m, col, nrm="-Y"):
    c = V(c)
    if nrm == "-Y":
        vs = [c + V((-w / 2, 0, -h / 2)), c + V((w / 2, 0, -h / 2)), c + V((w / 2, 0, h / 2)), c + V((-w / 2, 0, h / 2))]
    else:                                                    # menghadap +Z (rebah)
        vs = [c + V((-w / 2, -h / 2, 0)), c + V((w / 2, -h / 2, 0)), c + V((w / 2, h / 2, 0)), c + V((-w / 2, h / 2, 0))]
    o = mesh(n, vs, [(0, 1, 2, 3)], m, col)
    uv = o.data.uv_layers.new(name="UVMap")
    for l, q in zip(o.data.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[l.index].uv = q
    return P(o)


def face(prefix, c, s, col, white, black, catch, eye_dx=.05, eye_r=(.026, .012, .032), eye_z=.02):
    """Sepasang mata kartun sederhana di depan titik c (menghadap -Y)."""
    obs = []
    for k in (1, -1):
        e = V(c) + V((k * eye_dx * s, 0, eye_z * s))
        obs.append(ellip("e", e, tuple(r * s for r in eye_r), white, col, seg=20))
        obs.append(ellip("e", e + V((0, -eye_r[1] * s * .7, -.004 * s)), (eye_r[0] * s * .52, eye_r[1] * s * .5, eye_r[2] * s * .55), black, col, seg=16))
        obs.append(ellip("e", e + V((-.006 * s, -eye_r[1] * s * 1.05, .008 * s)), (.0055 * s, .003 * s, .0065 * s), catch, col, seg=10))
    return P(join(prefix + "_Eyes", obs))


# ================================================================ material
BLK = mat("MAT_P_Black", (18, 18, 22), .3, bump=0, coat=.5)
WHITE = mat("MAT_P_EyeWhite", (250, 250, 248), .2, bump=0, coat=1)
PUP = mat("MAT_P_Pupil", (12, 10, 14), .2, bump=0, coat=1)
CATCH = mat("MAT_P_Catch", (255, 255, 255), .2, bump=0, emit=1.5)
MOUTH = mat("MAT_P_Mouth", (80, 22, 26), .6, bump=0)
RED = mat("MAT_P_BellRed", (206, 34, 30), .28, bump=.02, coat=.6)
METAL = mat("MAT_P_Metal", (196, 198, 206), .25, metal=1, bump=.02)
WOOD = mat("MAT_P_Wood", (150, 96, 54), .6, bump=.15, scale=25)
DWOOD = mat("MAT_P_DarkWood", (96, 60, 34), .55, bump=.12, scale=25)
COVER = mat("MAT_P_BookCover", (40, 90, 180), .55, bump=.04)
SEB = mat("MAT_P_Seblak", (222, 64, 30), .35, sss=.1, bump=.06, coat=.6)
SEBK = mat("MAT_P_SeblakKerupuk", (246, 170, 80), .5, sss=.1, bump=.1)
CHILI = mat("MAT_P_Chili", (190, 20, 20), .3, bump=0, coat=.6)
BOWL = mat("MAT_P_Bowl", (246, 246, 240), .3, bump=0, coat=.4)
PUDDLE = mat("MAT_P_KuahSeblak", (214, 70, 30), .05, bump=0, coat=1)
CILOK = mat("MAT_P_Cilok", (232, 220, 200), .45, sss=.25, bump=.06, scale=60)
SAUCE = mat("MAT_P_BumbuKacang", (150, 86, 36), .35, bump=.1, coat=.4)
SPRAYM = mat("MAT_P_SemprotKuah", (196, 120, 50), .1, bump=0, coat=1)
HELMR = mat("MAT_P_HelmDamkar", (212, 30, 26), .25, bump=0, coat=.8)
HELMY = mat("MAT_P_HelmShield", (252, 196, 30), .3, bump=0, coat=.6)
HOSE = mat("MAT_P_Selang", (230, 200, 40), .45, bump=.02)
PLAST = mat("MAT_P_PlastikBening", (240, 240, 250), .05, bump=0, coat=1)
PLAST.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = .8
GLASS = mat("MAT_P_KacaGerobak", (220, 236, 245), .03, bump=0, coat=1)
GLASS.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = .9
ALU = mat("MAT_P_Dandang", (200, 202, 206), .3, metal=1, bump=.03)
UMB = [mat(f"MAT_P_Payung{i}", c, .5, bump=.02) for i, c in enumerate(((236, 50, 50), (250, 210, 40), (40, 130, 220), (60, 180, 90)))]
TIRE = mat("MAT_P_Ban", (30, 30, 32), .7, bump=.1)
COW = mat("MAT_P_Sapi", (248, 246, 240), .6, sss=.08, bump=.03)
SPOT = mat("MAT_P_SapiTotol", (30, 28, 30), .6, bump=.03)
SNOUT = mat("MAT_P_Moncong", (250, 176, 186), .45, sss=.1, bump=0)
HORN = mat("MAT_P_Tanduk", (236, 220, 180), .4, bump=0)
CUP = mat("MAT_P_Cangkir", (250, 250, 250), .2, bump=0, coat=.8)
TEA = mat("MAT_P_Teh", (150, 70, 20), .05, bump=0, coat=1)
STEAM = mat("MAT_P_Uap", (255, 255, 255), .5, bump=0)
STEAM.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .35
CARD = mat("MAT_P_IDCard", (250, 250, 250), .4, bump=0)
LAN = mat("MAT_P_Lanyard", (30, 90, 170), .5, bump=0)
SKIN = mat("MAT_P_FotoKulit", (220, 170, 140), .6, bump=0)

# ================================================================ HP (3 layar)
for i, (n, f_) in enumerate((("Damkar", "hp_damkar.png"), ("TopGlobal", "hp_topglobal.png"), ("Menfess", "hp_menfess.png"), ("AlarmDND", "hp_alarm_dnd.png"))):
    col = sc("PROP_HP_" + n)
    x = -2.25 + i * .14
    c = V((x, 0, .09))
    P(join("HP_" + n, [box("b", c, (.076, .009, .158), BLK, col, .006, 4)]))
    uvquad("HP_" + n + "_Layar", c + V((0, -.0052, 0)), .068, .147, texmat("MAT_Layar_" + n, f_, 1.2, .15), col)
    box("HP_" + n + "_Kamera", c + V((-.022, .006, .058)), (.022, .004, .028), BLK, col, .004, 2)

# ================================================================ Buku PR (terbuka, bisa gepeng)
col = sc("PROP_BukuPR")
BC = V((-1.0, 0, .0))
NU, NV = 32, 10
PRM = texmat("MAT_BukuPR_Halaman", "buku_pr.png", 0., .7)


def pages(gepeng=0.):
    vs = []
    for i in range(NU + 1):
        u = i / NU
        x = (u - .5) * .42 * (1 + .18 * gepeng)
        curl = (1 - gepeng) * .035 * math.sin(math.pi * u) ** .5 * (1 - .9 * math.exp(-((u - .5) / .03) ** 2))
        for j in range(NV + 1):
            v = j / NV
            y = (v - .5) * .30 * (1 + .14 * gepeng)
            wob = gepeng * .0010 * math.sin(u * 37 + v * 23)
            vs.append(BC + V((x, y, .012 * (1 - gepeng * .6) + curl + wob)))
    return vs


o = keyed("BukuPR_Halaman", pages, grid(NU, NV), PRM, {"gepeng": dict(gepeng=1.)})
uv = o.data.uv_layers.new(name="UVMap")
for l in o.data.loops:
    q = l.vertex_index
    uv.data[l.index].uv = ((q // (NV + 1)) / NU, (q % (NV + 1)) / NV)
P(o)
COL.objects.unlink(o)
col.objects.link(o)


def coverv(gepeng=0.):
    vs = []
    for i in range(NU + 1):
        u = i / NU
        x = (u - .5) * .44 * (1 + .18 * gepeng)
        for j in range(NV + 1):
            y = (j / NV - .5) * .32 * (1 + .14 * gepeng)
            vs.append(BC + V((x, y, .004 - .008 * gepeng)))
    return vs


cv = keyed("BukuPR_Sampul", coverv, grid(NU, NV), COVER, {"gepeng": dict(gepeng=1.)})
mod(cv, "SOLIDIFY", thickness=.004, offset=-1)
P(cv)
COL.objects.unlink(cv)
col.objects.link(cv)

# ================================================================ Bel sekolah = guru BK yang berubah (menghadap -Y)
col = sc("CHR_BelGuruBK")
B0 = V((0, 0, .55))
box("BelBK_Papan", B0 + V((0, .03, 0)), (.42, .03, .52), DWOOD, col, .01)
R0 = .17
vs = []
for i in range(25):
    th = math.pi / 2 * i / 24
    for j in range(48):
        ph = TAU * j / 48
        vs.append(B0 + V((R0 * math.sin(th) * math.cos(ph), -R0 * math.cos(th) * .78 - .015, R0 * math.sin(th) * math.sin(ph))))
dome = mesh("BelBK_Kubah", vs, wrap(24, 48), RED, col)
normals(dome)
mod(dome, "SOLIDIFY", thickness=.01)
P(dome)
P(ringcurve("BelBK_Bibir", [B0 + V((R0 * math.cos(a), -.015, R0 * math.sin(a))) for a in [TAU * i / 48 for i in range(48)]], .010, RED, col))
fc = B0 + V((0, -.15, .02))
face("BelBK", fc, 1.2, col, WHITE, PUP, CATCH, .048, (.028, .012, .030), .01)
for k in (1, -1):                                      # kacamata guru
    P(ringcurve(f"BelBK_Kacamata_{k}", [fc + V((k * .058 + .040 * math.cos(a), -.020, .012 + .034 * math.sin(a))) for a in [TAU * i / 32 for i in range(32)]], .0045, BLK, col))
P(tube("BelBK_KacamataJembatan", [fc + V((-.018, -.026, .022)), fc + V((0, -.030, .026)), fc + V((.018, -.026, .022))], .004, BLK, 8, 8, col=col))


def brows(marah=0.):
    vs = []
    for k in (1, -1):
        P_ = [fc + V((k * (.025 + .07 * t), -.024 + .01 * t, .070 + .010 * t - marah * (.020 * (1 - t) - .010 * t) + .004 * math.sin(math.pi * t))) for t in (0, .5, 1)]
        v, _ = tubegeo(P_, lambda t: .008, lambda t: .007, None, 12, 8)
        vs += v
    return vs


_, f1 = tubegeo([V((0, 0, 0)), V((0, 0, 1)), V((0, 0, 2))], lambda t: 1, lambda t: 1, None, 12, 8)
_, f2 = tubegeo([V((0, 0, 0)), V((0, 0, 1)), V((0, 0, 2))], lambda t: 1, lambda t: 1, None, 12, 8, off=13 * 8)
bw = keyed("BelBK_Alis", brows, f1 + f2, BLK, {"marah": dict(marah=1.)})
P(bw)
COL.objects.unlink(bw)
col.objects.link(bw)
P(join("BelBK_Kumis", [tube("k", [fc + V((k * .004, -.040, -.040)), fc + V((k * .040, -.036, -.050)), fc + V((k * .062, -.026, -.070))], lambda t: .012 - .008 * t, BLK, 12, 8, col=col) for k in (1, -1)]))
P(ellip("BelBK_Mulut", fc + V((0, -.030, -.075)), (.030, .006, .010), MOUTH, col, seg=16))
# palu & tuas: berayun lewat 'dentang' (rotasi Y di pivot samping)
PV = empty("BelBK_PaluPivot", B0 + V((.13, -.02, -.20)), col, .05)
PV.parent = ROOT
drive(PV, "rotation_euler", "dentang", (0, .45), 1)
ham = join("BelBK_Palu", [tube("h", [V((0, 0, 0)), V((-.02, -.035, .10)), V((-.05, -.060, .155))], .006, METAL, 8, 8, col=col),
                          ellip("h", (-.052, -.064, .162), (.020, .020, .020), METAL, col, seg=16)])
ham.parent = PV
box("BelBK_Kotak", B0 + V((.13, -.010, -.215)), (.06, .04, .05), METAL, col, .006)
# getar suara (busur) muncul saat dentang
arcs = []
for i, r in enumerate((.24, .30, .36)):
    for k in (1, -1):
        arcs.append(tube("a", [B0 + V((k * r * math.cos(a), -.10, r * math.sin(a))) for a in (-.5, 0, .5)], .007, BLK, 12, 6, col=col))
WAVE = P(join("BelBK_Getar", arcs))
for i in range(3):
    drive(WAVE, "scale", "dentang", None, i)
# tali ID guru (kartu foto polos, tanpa tulisan)
P(tube("BelBK_Lanyard", [B0 + V((-.07, -.05, -.16)), B0 + V((-.02, -.07, -.27)), B0 + V((.02, -.07, -.27)), B0 + V((.07, -.05, -.16))], .005, LAN, 16, 6, col=col))
box("BelBK_IDCard", B0 + V((0, -.075, -.315)), (.07, .004, .095), CARD, col, .003)
box("BelBK_IDFoto", B0 + V((0, -.078, -.300)), (.030, .003, .036), SKIN, col, 0)

# ================================================================ Seblak pel
col = sc("PROP_SeblakPel")
S0 = V((1.0, 0, 0))
P(tube("SeblakPel_Gagang", [S0 + V((0, 0, .20)), S0 + V((.05, 0, 1.25))], .016, WOOD, 4, 12, col=col))
bvs = []
for i in range(13):
    th = math.pi / 2 * i / 12
    for j in range(40):
        ph = TAU * j / 40
        bvs.append(S0 + V((.14 * math.sin(th) * math.cos(ph), .14 * math.sin(th) * math.sin(ph), .16 + .09 * math.cos(th))))
bo = mesh("SeblakPel_Mangkuk", bvs, wrap(12, 40), BOWL, col)
normals(bo)
mod(bo, "SOLIDIFY", thickness=.008)
P(bo)
strands = []
for i in range(46):
    a = TAU * i / 46 + rnd.uniform(-.05, .05)
    r0 = .12 * rnd.uniform(.4, 1)
    p0 = S0 + V((math.cos(a) * r0, math.sin(a) * r0, .17))
    pts = [p0]
    for q in range(1, 6):
        pts.append(p0 + V((math.cos(a) * .03 * q + math.sin(q * 2.1 + i) * .012, math.sin(a) * .03 * q + math.cos(q * 1.7 + i) * .012, -.033 * q)))
    pts[-1].z = max(pts[-1].z, .006)
    strands.append(tube("s", pts, .0075, SEB, 24, 8, col=col))
for i in range(10):
    a = rnd.uniform(0, TAU)
    strands.append(ellip("k", S0 + V((math.cos(a) * .11, math.sin(a) * .11, .07 + rnd.uniform(0, .06))), (.028, .006, .020), SEBK, col, rot=Matrix.Rotation(rnd.uniform(0, 3), 3, "Z"), seg=12))
for i in range(8):
    a = rnd.uniform(0, TAU)
    strands.append(ellip("c", S0 + V((math.cos(a) * .13, math.sin(a) * .13, .05 + rnd.uniform(0, .07))), (.006, .006, .016), CHILI, col, seg=10))
P(join("SeblakPel_Kepala", strands))
pv = [S0 + V((0, 0, .002))] + [S0 + V((.55 * math.cos(TAU * j / 40) * (1 + .15 * math.sin(5 * TAU * j / 40)) - .25, .32 * math.sin(TAU * j / 40) * (1 + .1 * math.cos(3 * TAU * j / 40)), .002)) for j in range(40)]
P(mesh("SeblakPel_Genangan", pv, [(0, 1 + j, 1 + (j + 1) % 40) for j in range(40)], PUDDLE, col))

# ================================================================ Cilok push rank, helm damkar, selang kuah
col = sc("CHR_Cilok")
C0 = V((2.0, 0, .16))
P(ellip("Cilok_Badan", C0, (.15, .14, .14), CILOK, col, seg=40))
P(join("Cilok_Bumbu", [ellip("b", C0 + V((rnd.uniform(-.10, .10), rnd.uniform(-.06, .10), .10 + rnd.uniform(-.02, .03))), (.03, .025, .012), SAUCE, col, seg=12) for _ in range(9)]))
face("Cilok", C0 + V((0, -.13, .00)), 1.0, col, WHITE, PUP, CATCH, .048, (.026, .012, .030), .02)


def cmouth(cilok_senyum=0.):
    out = [C0 + V((0, -.141, -.050 - .010 * cilok_senyum))]
    for j in range(32):
        t = TAU * j / 32
        mw = .028 + .016 * cilok_senyum
        x = mw * math.cos(t)
        h = .004 + .020 * cilok_senyum
        z = -.045 + .010 * (x / mw) ** 2 + (h * math.sin(t) if math.sin(t) < 0 else .002 * math.sin(t))
        yy = -math.sqrt(max(0, 1 - (x / .15) ** 2 - (z / .14) ** 2)) * .14 - .002
        out.append(C0 + V((x, yy, z)))
    return out


cm = keyed("Cilok_Mulut", cmouth, [(0, 1 + (j + 1) % 32, 1 + j) for j in range(32)], MOUTH, {"cilok_senyum": dict(cilok_senyum=1.)})
P(cm)
COL.objects.unlink(cm)
col.objects.link(cm)
# helm damkar
hv = []
for i in range(17):
    th = math.pi / 2 * i / 16
    for j in range(48):
        ph = TAU * j / 48
        brim = 1 + .35 * sm(.8, 1, i / 16) * (1 if math.sin(ph) > 0 else .25)
        hv.append(C0 + V((.135 * math.sin(th) * math.cos(ph) * brim, .135 * math.sin(th) * math.sin(ph) * brim, .07 + .11 * math.cos(th) * (1 - .4 * sm(.8, 1, i / 16)))))
hm = mesh("Cilok_HelmDamkar", hv, wrap(16, 48), HELMR, col)
normals(hm)
mod(hm, "SOLIDIFY", thickness=.008)
P(hm)
P(join("Cilok_HelmDetail", [box("s", C0 + V((0, -.105, .185)), (.06, .012, .07), HELMY, col, .006),
                            tube("r", [C0 + V((0, .13, .17)), C0 + V((0, 0, .245)), C0 + V((0, -.12, .18))], .010, HELMR, 16, 8, col=col)]))
# lengan + HP top global di tangan kiri (+X), nozzle selang di tangan kanan (-X)
for k in (1, -1):
    sh = C0 + V((k * .14, -.02, -.01))
    hd = sh + V((k * .07, -.09, .05))
    P(tube(f"Cilok_Lengan_{k}", [sh, sh.lerp(hd, .5) + V((0, 0, -.02)), hd], .012, CILOK, 12, 8, col=col))
    P(ellip(f"Cilok_Tangan_{k}", hd, (.020, .020, .020), CILOK, col, seg=12))
hp = C0 + V((.22, -.13, .08))
box("Cilok_HP", hp, (.050, .006, .100), BLK, col, .004)
uvquad("Cilok_HP_Layar", hp + V((0, -.0034, 0)), .045, .094, bpy.data.materials["MAT_Layar_TopGlobal"], col)
cup = C0 + V((-.30, .05, -.10))
P(tube("Cilok_GelasKuah", [cup + V((0, 0, -.06)), cup + V((0, 0, .06))], lambda t: .045 + .010 * t, PLAST, 4, 24, col=col))
P(ellip("Cilok_KuahDiGelas", cup + V((0, 0, .00)), (.046, .046, .040), SAUCE, col, seg=16))
noz = C0 + V((-.22, -.13, .06))
P(tube("Cilok_Selang", [cup + V((0, 0, .05)), cup + V((.02, -.05, .13)), noz + V((-.02, .03, .01)), noz], .008, HOSE, 24, 8, col=col))
P(tube("Cilok_Nozzle", [noz, noz + V((-.04, -.05, .01))], lambda t: .010 + .004 * t, METAL, 4, 10, col=col))
spray = []
for i in range(90):
    t = rnd.uniform(0, 1) ** .8
    p = noz + V((-.05, -.06, .01)) + V((-.40, -.70, .12 - .25 * t)) * t + V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * .07 * t
    s = .004 + .007 * t
    spray.append(ellip("d", p, (s, s * 1.8, s), SPRAYM, col, seg=8))
SPR = P(join("Cilok_Semprotan", spray))
SPR.location = noz
for v in SPR.data.vertices:
    v.co = v.co - noz
for i in range(3):
    drive(SPR, "scale", "semprot", None, i)

# ================================================================ Gerobak cilok
col = sc("PROP_GerobakCilok")
G0 = V((3.4, 0, 0))
box("Gerobak_Badan", G0 + V((0, 0, .55)), (1.00, .55, .50), WOOD, col, .015)
box("Gerobak_ListMerah", G0 + V((0, -.28, .55)), (1.02, .02, .10), RED, col, .005)
box("Gerobak_Etalase", G0 + V((-.18, 0, .95)), (.58, .48, .30), GLASS, col, .01)
box("Gerobak_Atap", G0 + V((-.18, 0, 1.11)), (.62, .52, .02), WOOD, col, .005)
P(tube("Gerobak_Dandang", [G0 + V((.28, 0, .80)), G0 + V((.28, 0, 1.05))], lambda t: .16 - .01 * t, ALU, 4, 32, col=col))
P(ellip("Gerobak_TutupDandang", G0 + V((.28, 0, 1.06)), (.16, .16, .05), ALU, col, seg=24))
P(ellip("Gerobak_Gagang", G0 + V((.28, 0, 1.12)), (.02, .02, .02), BLK, col, seg=10))
P(join("Gerobak_CilokEtalase", [ellip("c", G0 + V((-.38 + .07 * (i % 6), -.12 + .08 * (i // 6), .84)), (.03, .03, .028), CILOK, col, seg=12) for i in range(18)]))
for k in (1, -1):
    P(ringcurve(f"Gerobak_Roda_{k}", [G0 + V((-.30 + .26 * math.cos(a), k * .31, .26 + .26 * math.sin(a))) for a in [TAU * i / 40 for i in range(40)]], .030, TIRE, col))
    P(join(f"Gerobak_Jari_{k}", [tube("j", [G0 + V((-.30, k * .31, .26)), G0 + V((-.30 + .25 * math.cos(a), k * .31, .26 + .25 * math.sin(a)))], .006, METAL, 2, 6, col=col) for a in [TAU * i / 8 for i in range(8)]]))
P(tube("Gerobak_Pegangan", [G0 + V((.50, -.22, .70)), G0 + V((.85, -.22, .78)), G0 + V((.85, .22, .78)), G0 + V((.50, .22, .70))], .016, METAL, 24, 8, col=col))
P(tube("Gerobak_TiangPayung", [G0 + V((.05, .20, .80)), G0 + V((.05, .20, 1.85))], .015, METAL, 2, 8, col=col))
uv_ = []
for q in range(8):
    vs = [G0 + V((.05, .20, 1.95))]
    for j in range(7):
        a = TAU * (q + j / 6) / 8
        vs.append(G0 + V((.05 + .75 * math.cos(a), .20 + .75 * math.sin(a), 1.62)))
    o = mesh(f"Gerobak_Payung_{q}", vs, [(0, j, j + 1) for j in range(1, 7)], UMB[q % 4], col)
    normals(o)
    mod(o, "SOLIDIFY", thickness=.006)
    P(o)

# ================================================================ Sapi minum teh (duduk di bangku kantin)
col = sc("CHR_SapiTeh")
K0 = V((5.5, 0, 0))
box("Sapi_Bangku", K0 + V((0, .10, .20)), (.50, .36, .04), WOOD, col, .01)
for sx in (-1, 1):
    for sy in (-1, 1):
        box("Sapi_KakiBangku", K0 + V((sx * .21, .10 + sy * .14, .10)), (.04, .04, .20), WOOD, col, .005)
box("Sapi_Meja", K0 + V((0, -.42, .42)), (.80, .45, .04), WOOD, col, .01)
for sx in (-1, 1):
    for sy in (-1, 1):
        box("Sapi_KakiMeja", K0 + V((sx * .35, -.42 + sy * .18, .21)), (.04, .04, .42), WOOD, col, .005)
body = K0 + V((0, .08, .48))
P(ellip("Sapi_Badan", body, (.22, .20, .26), COW, col, seg=40))
P(join("Sapi_Totol", [ellip("s", body + V((.14 * math.cos(a), .14 * math.sin(a) + .02, z)) * 1, (.08, .06, .07), SPOT, col, seg=16)
                      for a, z in ((.4, .08), (2.6, -.05), (4.2, .12), (5.4, -.10), (1.6, .14))]))
head = body + V((0, -.05, .36))
P(ellip("Sapi_Kepala", head, (.17, .15, .15), COW, col, seg=40))
P(ellip("Sapi_TotolKepala", head + V((.08, -.02, .09)), (.07, .08, .05), SPOT, col, seg=16))
P(ellip("Sapi_Moncong", head + V((0, -.12, -.06)), (.12, .07, .075), SNOUT, col, seg=32))
for k in (1, -1):
    P(ellip(f"Sapi_Hidung_{k}", head + V((k * .040, -.188, -.055)), (.014, .006, .020), MOUTH, col, seg=10))
    P(tube(f"Sapi_Tanduk_{k}", [head + V((k * .09, 0, .12)), head + V((k * .16, .01, .17)), head + V((k * .17, .02, .23))], lambda t: .020 - .014 * t, HORN, 12, 10, col=col))
    P(ellip(f"Sapi_Telinga_{k}", head + V((k * .19, .02, .06)), (.07, .025, .035), COW, col, seg=16, rot=Matrix.Rotation(k * -.4, 3, "Y")))
    P(tube(f"Sapi_Kaki_{k}", [body + V((k * .12, -.05, -.22)), body + V((k * .14, -.22, -.26)), body + V((k * .14, -.30, -.36))], .045, COW, 12, 12, col=col))
    P(ellip(f"Sapi_Kuku_{k}", body + V((k * .14, -.32, -.40)), (.05, .05, .03), BLK, col, seg=16))


def sapi_mata(seruput=0.):
    vs = []
    for k in (1, -1):
        c = head + V((k * .065, -.125, .045))
        vs += [c + V((.028 * math.cos(TAU * j / 16), 0, (.026 * (1 - .9 * seruput)) * math.sin(TAU * j / 16) + .0)) for j in range(16)]
        vs += [c + V((0, -.004, 0))]
    return vs


fs = []
for k in range(2):
    o_ = k * 17
    fs += [(o_ + 16, o_ + j, o_ + (j + 1) % 16) for j in range(16)]
eye = keyed("Sapi_Mata", sapi_mata, fs, PUP, {"seruput": dict(seruput=1.)})
P(eye)
COL.objects.unlink(eye)
col.objects.link(eye)
# lengan memegang cangkir, cangkir naik saat seruput
CUPP = empty("Sapi_CangkirPivot", head + V((0, -.22, -.17)), col, .05)
CUPP.parent = ROOT
drive(CUPP, "location", "seruput", (CUPP.location.z, .06), 2)
c0 = V((0, 0, 0))
cupo = join("Sapi_Cangkir", [tube("c", [c0 + V((0, 0, -.04)), c0 + V((0, 0, .03))], lambda t: .034 + .010 * t, CUP, 4, 24, col=col),
                            ellip("t", c0 + V((0, 0, .022)), (.040, .040, .004), TEA, col, seg=20),
                            ringcurve("h", [c0 + V((.045 + .018 * math.cos(a), 0, .018 * math.sin(a))) for a in [TAU * i / 20 for i in range(20)]], .005, CUP, col)])
cupo.parent = CUPP
stm = join("Sapi_Uap", [tube("u", [c0 + V((i * .015, 0, .04)), c0 + V((i * .015 + .015, -.005, .09)), c0 + V((i * .015 - .01, 0, .14))], lambda t: .008 * (1 - t) + .002, STEAM, 12, 6, col=col) for i in (-1, 0, 1)])
stm.parent = CUPP
for k in (1, -1):
    P(tube(f"Sapi_Lengan_{k}", [body + V((k * .18, -.02, .14)), body + V((k * .16, -.20, .06)), head + V((k * .05, -.22, -.18))], .040, COW, 16, 12, col=col))



def lumpy(o, s=.1, size=.3):
    t = bpy.data.textures.new(o.name + "_tx", "CLOUDS")
    t.noise_scale = size
    mod(o, "DISPLACE", True, texture=t, strength=s, mid_level=.5)
    return o

# ================================================================ DETAIL (polish pass)
SCREW = mat("MAT_P_Sekrup", (170, 172, 178), .3, metal=1, bump=0)
CONDUIT = mat("MAT_P_PipaKabel", (236, 236, 230), .45, bump=0)
BAG = mat("MAT_P_KantongPlastic", (236, 96, 120), .15, bump=0, coat=1)
BAG.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .75
SAUS = mat("MAT_P_BotolSausPlastic", (210, 30, 30), .3, bump=0, coat=.6)
KECAP = mat("MAT_P_BotolKecap", (40, 25, 20), .15, bump=0, coat=1)
BAMBU = mat("MAT_P_TusukBambu", (225, 200, 150), .7, bump=0)
GORENG = mat("MAT_P_GorenganCrisp", (200, 130, 50), .6, bump=0)
PLATE = mat("MAT_P_PiringPlastic", (240, 240, 236), .3, bump=0)
TISU = mat("MAT_P_KotakTisuPlastic", (60, 150, 210), .4, bump=0)
GREENB = mat("MAT_P_GarisHijau", (40, 140, 60), .3, bump=0)
dd = []
for sx in (-1, 1):                                       # sekrup papan bel
    for sz in (-1, 1):
        dd.append(ellip("sk", B0 + V((sx * .17, .012, sz * .22)), (.012, .006, .012), SCREW, COL, seg=10))
dd.append(tube("conduit", [B0 + V((0, .045, .26)), B0 + V((0, .045, .9))], .016, CONDUIT, 2, 10))
dd.append(box("klem", B0 + V((0, .04, .45)), (.05, .03, .02), SCREW, COL, .003))
P(join("BelBK_Detail", dd))
# mangkok ayam-jago-style: garis merah + hijau di bibir mangkok seblak
rim = [ringcurve("r", [S0 + V((.138 * math.cos(a), .138 * math.sin(a), .222)) for a in [TAU * i / 48 for i in range(48)]], .006, CHILI),
       ringcurve("g", [S0 + V((.131 * math.cos(a), .131 * math.sin(a), .238)) for a in [TAU * i / 48 for i in range(48)]], .004, GREENB)]
bits = []
for i in range(14):
    a = rnd.uniform(0, TAU)
    r = rnd.uniform(.18, .45)
    c = S0 + V((math.cos(a) * r - .2, math.sin(a) * r * .6, .008))
    if i % 2:
        bits.append(ellip("k", c, (.03, .02, .006), SEBK, rot=Matrix.Rotation(a, 3, "Z"), seg=10))
    else:
        bits.append(tube("m", [c, c + V((.05, .02, 0)), c + V((.08, -.02, 0))], .006, SEB, 8, 6))
P(join("SeblakPel_Detail", rim + bits))
# gerobak: kantong plastik gantung, botol saus & kecap, tusuk bambu
gg = []
for i in range(4):
    c = G0 + V((-.45 + i * .1, -.29, .66))
    gg.append(lumpy(ellip("bag", c, (.042, .02, .075), BAG, seg=12), .008, .04))
    gg.append(ellip("ikat", c + V((0, 0, .085)), (.012, .012, .02), BAG, seg=8))
    gg.append(tube("tali", [c + V((0, 0, .1)), c + V((0, 0, .12))], .003, SCREW, 2, 4))
gg.append(tube("gantungan", [G0 + V((-.5, -.285, .76)), G0 + V((-.1, -.285, .76))], .005, SCREW, 2, 6))
for i, m in enumerate((SAUS, KECAP, SAUS)):
    c = G0 + V((.38 + i * .07, -.18, .80))
    gg.append(tube("botol", [c, c + V((0, 0, .14)), c + V((0, 0, .18))], lambda t: .025 if t < .7 else .01, m, 6, 12))
gg.append(tube("gelasTusuk", [G0 + V((-.4, .15, 1.12)), G0 + V((-.4, .15, 1.24))], .035, PLAST, 2, 14))
for i in range(12):
    a = TAU * i / 12
    gg.append(tube("tusuk", [G0 + V((-.4 + .015 * math.cos(a), .15 + .015 * math.sin(a), 1.13)), G0 + V((-.4 + .04 * math.cos(a), .15 + .04 * math.sin(a), 1.36))], .003, BAMBU, 2, 4))
for x in (-.47, .11):
    gg.append(tube("rangkaKaca", [G0 + V((x, -.24, .8)), G0 + V((x, -.24, 1.1))], .008, METAL, 2, 6))
gg.append(tube("standar", [G0 + V((.42, 0, .3)), G0 + V((.45, 0, .0))], .02, METAL, 2, 8))
P(join("Gerobak_Detail", gg))
# sapi: ekor, piring gorengan, tisu, botol sambal di meja
ss = [tube("ekor", [body + V((0, .18, -.15)), body + V((.08, .32, -.25)), body + V((.12, .38, -.35))], .015, COW, 12, 8),
      ellip("jumbai", body + V((.13, .39, -.39)), (.035, .035, .05), SPOT, seg=12),
      tube("piring", [K0 + V((-.22, -.45, .445)), K0 + V((-.22, -.45, .455))], .13, PLATE, 2, 24)]
for i in range(4):
    ss.append(lumpy(ellip("goreng", K0 + V((-.25 + (i % 2) * .07, -.47 + (i // 2) * .06, .48)), (.05, .03, .02), GORENG, rot=Matrix.Rotation(i, 3, "Z"), seg=12), .006, .02))
ss.append(box("tisu", K0 + V((.27, -.35, .5)), (.16, .1, .08), TISU, COL, .01))
ss.append(lumpy(ellip("tisuKeluar", K0 + V((.27, -.35, .56)), (.04, .02, .04), PLATE, seg=10), .01, .02))
ss.append(tube("sambal", [K0 + V((.12, -.25, .44)), K0 + V((.12, -.25, .56)), K0 + V((.12, -.25, .6))], lambda t: .03 if t < .7 else .012, SAUS, 6, 12))
P(join("Sapi_Detail", ss))

for o in list(COL.objects):
    if o is ROOT:
        continue
    pre = o.name.split("_")[0]
    tgt = {"HP": None, "BukuPR": "PROP_BukuPR", "BelBK": "CHR_BelGuruBK", "SeblakPel": "PROP_SeblakPel", "Cilok": "CHR_Cilok", "Gerobak": "PROP_GerobakCilok", "Sapi": "CHR_SapiTeh"}.get(pre)
    if pre == "HP":
        tgt = "PROP_HP_" + o.name.split("_")[1]
    if tgt:
        COL.objects.unlink(o)
        bpy.data.collections[tgt].objects.link(o)
finish("SET_Props_BanStum.blend")
