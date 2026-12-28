"""Cilok berubah jadi Kkajhe (petinju Muay Thai) + lawan "Dr. Doom" generik -> assets/kkajhe/CHR_Kkajhe_Doom.blend

blender -b --factory-startup --python-exit-code 1 -P scripts/build_kkajhe.py
Meter, Z atas, wajah ke -Y. Prefix objek: KKJ_ (Kkajhe), DOOM_ (lawan), UBAH_ (transformasi).

Isi (semua di bawah KKJ_Root):
  KKJ_Pos  (x 0)     Kkajhe ±1,75 m, clay/stylized. Penanda identitas: nama "KKAJHE" di sabuk celana Muay Thai,
                     mongkhon, pra jiad, sarung tinju merah, pelindung kaki. Bukan tiruan wajah/tubuh orang nyata:
                     proporsi & wajah memakai gaya karakter channel yang sama dengan Abel.
                     Kostum "Dr. Doom" buatan sendiri (topeng tutup panci + tudung & jubah terpal hijau) di-toggle kkajhe_kostum.
  DOOM_Pos (x 1,6)   lawan "Dr. Doom" generik: zirah abu, topeng besi polos, tudung + tunik + jubah hijau. Tanpa logo/lambang.
  UBAH_    (x -1,2)  transformasi: UBAH_CilokMorph (bola cilok sama persis dengan CHR_Cilok -> memanjang jadi siluet badan),
                     UBAH_Mata (ikut naik), FX_PuffBerubah (awan + bintang).

Kontrol KKJ_Root:
  kkajhe_blink, kkajhe_smile, kkajhe_mouth, kkajhe_brow, kkajhe_look_x  wajah Kkajhe
  kkajhe_kostum   0 tanpa kostum, 1 pakai topeng tutup panci + tudung + jubah
  kkajhe_muncul   skala Kkajhe (0 hilang, 1 normal, sampai 1,3 untuk overshoot "pop")
  jubah_kibar     jubah Kkajhe & Doom berkibar
  doom_muncul     skala Doom
  berubah         0 bola cilok, 1 siluet badan setinggi Kkajhe
  puff            0 kuncup di tengah, 1 awan meledak keluar;  puff_hilang  1 = awan mengecil hilang (pakai setelah puff 1)
  RING_Pos (x 8)     ring tinju ukuran penuh: sisi dalam 4,8 m, panggung 0,55 m, tali 0,5/0,9/1,3 m di atas kanvas (pinggang–dada
                     tokoh 1,75 m), bantal sudut merah/biru, tangga. Taruh tokoh di z 0,55 (permukaan kanvas).
Pose (aksi): KKJ_POSE_Kuda2 (default), KKJ_POSE_Netral, KKJ_POSE_Menang, DOOM_POSE_Kuda2 (default), DOOM_POSE_Netral.

Urutan transformasi di "terus jadi": cilok asli disembunyikan, UBAH_CilokMorph muncul di posisinya (berubah 0) ->
berubah 0->1 sambil puff 0->1 menutupi -> di puncak puff: morph disembunyikan, kkajhe_muncul 0->1,15->1 -> puff_hilang 0->1."""
import sys
import random
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils.bvhtree import BVHTree
import char_lib as LB

LB.setup("CHR_Kkajhe_Doom", "KKJ_Root", "kkajhe", dict(
    kkajhe_blink=(.10, 0., "kelopak Kkajhe"), kkajhe_smile=(.45, 0., "senyum percaya diri"),
    kkajhe_mouth=(0., 0., "mulut terbuka (teriak/bicara)"), kkajhe_brow=(-.3, -1., "alis naik (+) / menukik (-)"),
    kkajhe_look_x=(0., -1., "lirikan kiri-kanan"),
    kkajhe_kostum=(0., 0., "pakai kostum Dr. Doom buatan sendiri"), kkajhe_muncul=(1., 0., "skala muncul Kkajhe"),
    jubah_kibar=(0., 0., "jubah berkibar"), doom_muncul=(1., 0., "skala muncul Doom"),
    berubah=(0., 0., "bola cilok -> siluet badan"), puff=(0., 0., "awan transformasi meledak"),
    puff_hilang=(0., 0., "awan transformasi mengecil hilang")))
from char_lib import *

for k in ("kkajhe_muncul", "doom_muncul"):
    ROOT.id_properties_ui(k).update(max=1.3, soft_max=1.3)
TAU = 2 * math.pi
SIDES = (("L", 1), ("R", -1))
rnd = random.Random(21)

# ================================================================ material
SKIN = mat("MAT_KKJ_Skin", (122, 80, 56), .5, sss=.12, bump=.02)
SKIND = mat("MAT_KKJ_SkinGelap", (104, 66, 46), .55, sss=.1, bump=0)
HAIR = mat("MAT_KKJ_Rambut", (22, 18, 16), .7, bump=.2, scale=160)
SHORTS = mat("MAT_KKJ_CelanaMuayThaiMerah", (206, 28, 36), .35, bump=.02, scale=120, coat=.5)
WAIST = mat("MAT_KKJ_SabukPutih", (246, 244, 238), .38, bump=0, coat=.4)
INK = mat("MAT_KKJ_TulisanNama", (20, 20, 24), .4, bump=0)
TRIM = mat("MAT_KKJ_ListEmas", (232, 186, 60), .3, metal=.6, bump=0)
GLOVE = mat("MAT_KKJ_SarungTinju", (210, 26, 34), .32, bump=.03, coat=.6)
GLOVW = mat("MAT_KKJ_SarungTinjuManset", (246, 244, 240), .4, bump=0)
MONG = mat("MAT_KKJ_Mongkhon", (200, 30, 40), .5, bump=.06, scale=80)
MONGW = mat("MAT_KKJ_MongkhonBenang", (240, 200, 60), .45, bump=0)
PRAJ = mat("MAT_KKJ_PraJiad", (246, 244, 238), .7, bump=.1, scale=90)
PRAJR = mat("MAT_KKJ_PraJiadMerah", (206, 28, 36), .6, bump=0)
ANKLE = mat("MAT_KKJ_PelindungKaki", (30, 30, 34), .7, bump=.12, scale=120)
SCL = mat("MAT_KKJ_Sclera", (250, 248, 244), .18, bump=0, coat=1)
IRIS = mat("MAT_KKJ_Iris", (70, 40, 22), .2, bump=0, coat=1)
PUP = mat("MAT_KKJ_Pupil", (10, 8, 10), .15, bump=0, coat=1)
CATCH = mat("MAT_KKJ_Catch", (255, 255, 255), .2, bump=0, emit=1.5)
LID = mat("MAT_KKJ_Lid", (110, 70, 50), .55, sss=.1, bump=0)
LASH = mat("MAT_KKJ_Lash", (16, 12, 10), .5, bump=0)
MOUTH = mat("MAT_KKJ_Mouth", (80, 24, 28), .6, bump=0)
TEETH = mat("MAT_KKJ_Teeth", (250, 248, 240), .3, bump=0, coat=.4)
# kostum Dr. Doom buatan sendiri (tutup panci + terpal) & Doom "asli" generik
ALU = mat("MAT_KKJ_TutupPanci", (196, 200, 206), .28, metal=1, bump=.05, scale=50)
ALUD = mat("MAT_KKJ_TutupPanciGelap", (60, 62, 68), .4, metal=.8, bump=0)
TARP = mat("MAT_KKJ_TerpalHijau", (40, 120, 60), .6, bump=.15, scale=70)
ROPE = mat("MAT_KKJ_TaliRafia", (40, 110, 210), .5, bump=.1, scale=200)
IRON = mat("MAT_DOOM_Besi", (120, 124, 130), .32, metal=.9, bump=.06, scale=40)
IROND = mat("MAT_DOOM_BesiGelap", (52, 54, 60), .4, metal=.8, bump=.05, scale=40)
GREEN = mat("MAT_DOOM_KainHijau", (28, 96, 48), .72, bump=.12, scale=90)
GREENL = mat("MAT_DOOM_KainHijauDalam", (20, 70, 36), .8, bump=.1, scale=90)
EYEG = mat("MAT_DOOM_MataNyala", (120, 255, 140), .3, bump=0, emit=4)
LEATH = mat("MAT_DOOM_Sabuk", (60, 40, 26), .5, bump=.08, scale=90)
GOLDB = mat("MAT_DOOM_Gesper", (220, 176, 60), .28, metal=1, bump=0)
CIL = mat("MAT_UBAH_Cilok", (232, 220, 200), .45, sss=.25, bump=.06, scale=60)
PUFF = mat("MAT_UBAH_Puff", (246, 244, 250), .9, sss=.3, bump=.1, scale=20)
STAR = mat("MAT_UBAH_Bintang", (255, 220, 90), .3, bump=0, emit=3)
for m in (SKIN, SKIND, HAIR, SCL, IRIS, PUP, LID, PUFF, STAR):
    m["polished"] = True


def scale_driver(o, prop):
    for i in range(3):
        drive(o, "scale", prop, index=i)


def pos_empty(n, x):
    e = empty(n, (x, 0, 0), size=.3)
    e.parent = ROOT
    return e


def ringsect(n, tab, m, bones, off=0., p=3, seg=56):
    vs = []
    for z, rx, ry in tab:
        for j in range(seg):
            a = TAU * j / seg
            vs.append(V(((rx + off) * math.cos(a), (ry + off) * math.sin(a) + .008, z)))
    o = mesh(n, vs, wrap(len(tab) - 1, seg), m)
    normals(o)
    skin(o, bones, p)
    return o


def body_rig(n):
    J = dict(S=V((.20, 0, 1.385)), E=V((.32, .015, 1.13)), W=V((.37, -.01, .90)), T=V((.385, -.02, .80)),
             Hp=V((.10, 0, .94)), K=V((.11, -.01, .52)), A=V((.11, .015, .09)), Toe=V((.12, -.15, .02)))
    new_rig(n)
    bone("pelvis", (0, 0, .92), (0, 0, 1.04))
    bone("spine", (0, 0, 1.04), (0, 0, 1.22), "pelvis")
    bone("chest", (0, 0, 1.22), (0, 0, 1.42), "spine")
    bone("neck", (0, 0, 1.42), (0, 0, 1.50), "chest")
    bone("head", (0, 0, 1.50), (0, 0, 1.86), "neck")
    for s, k in SIDES:
        bone("upperarm." + s, mir(J["S"], k), mir(J["E"], k), "chest")
        bone("forearm." + s, mir(J["E"], k), mir(J["W"], k), "upperarm." + s)
        bone("hand." + s, mir(J["W"], k), mir(J["T"], k), "forearm." + s)
        bone("thigh." + s, mir(J["Hp"], k), mir(J["K"], k), "pelvis")
        bone("shin." + s, mir(J["K"], k), mir(J["A"], k), "thigh." + s)
        bone("foot." + s, mir(J["A"], k), mir(J["Toe"], k), "shin." + s)
    end_rig()
    return J


H = V((0, 0, 1.655))
HR = V((.128, .124, .150))


def headpt(d):
    x, y, z = d
    p = V((HR.x * x, HR.y * y, HR.z * z))
    t = max(0, -z)
    p.x *= 1 - .24 * t ** 1.6                    # rahang tegas
    p.y *= 1 - .06 * t ** 2
    if y < 0:
        g = lambda cx, cz, sx, sz: math.exp(-((p.x - cx) / sx) ** 2 - ((p.z - cz) / sz) ** 2)
        dy = .006 * (g(.062, -.050, .035, .03) + g(-.062, -.050, .035, .03))
        dy += .010 * g(0, -.034, .010, .015) + .005 * g(0, -.008, .008, .022)
        dy -= .005 * (g(.050, .012, .026, .014) + g(-.050, .012, .026, .014))
        dy += .006 * g(0, -.118, .030, .020)                                         # dagu
        p.y -= dy * min(1, -y * 2)
    return p + H


def make_head(n, m, bone_="head"):
    ns, nr = 96, 64
    vs = [headpt((math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a)))
          for a in [math.pi * i / nr for i in range(nr + 1)] for b in [TAU * j / ns for j in range(ns)]]
    fs = wrap(nr, ns)
    o = mesh(n, vs, fs, m)
    weld(o)
    rigid(o, bone_)
    BV = BVHTree.FromPolygons(vs, fs)

    def F(x, z, off=0):
        h, nn, _, _ = BV.ray_cast(V((x, -1, H.z + z)), V((0, 1, 0)))
        if h is None:
            h, nn, _, _ = BV.find_nearest(V((x, -.1, H.z + z)))
        if nn.y > 0:
            nn = -nn
        return h + nn * off
    return o, F


def shell(n, m, rs, z0, z1, a0, a1, nu=24, nv=40, thick=.008):
    """Cangkang elipsoid di sekitar kepala; a = sudut dari arah depan (-Y)."""
    vs = []
    for i in range(nu + 1):
        s = z1 + (z0 - z1) * i / nu
        c = math.sqrt(max(0, 1 - s * s))
        for j in range(nv + 1):
            a = a0 + (a1 - a0) * j / nv
            vs.append(H + V((math.sin(a) * c * HR.x * rs, -math.cos(a) * c * HR.y * rs, s * HR.z * rs)))
    o = mesh(n, vs, grid(nu, nv), m)
    normals(o)
    mod(o, "SOLIDIFY", thickness=thick, offset=1)
    return o


def cape(n, m, prop, length=.95):
    def capev(**kw):
        kib = kw.get(prop, 0.)
        out = []
        for i in range(31):
            t = i / 30
            z = 1.41 - length * t
            for j in range(25):
                u = j / 24 - .5
                w = (.40 + .30 * t) * u
                y = .13 + .05 * t + .03 * math.cos(u * math.pi) + .10 * t * t
                y += kib * (.30 * t ** 1.5 + .06 * math.sin(u * 7 + t * 5) * t)
                x = w + kib * .05 * math.sin(t * 6 + u * 3) * t
                zz = z + kib * .16 * t ** 2
                out.append(V((x, y, zz)))
        return out
    o = keyed(n, capev, grid(30, 24), m, {prop: {prop: 1.}})
    mod(o, "SOLIDIFY", thickness=.008, offset=0)
    rigid(o, "chest")
    return o


def doom_costume(P, plate, plated, homemade, kost_prop=None):
    """Topeng + tudung + jubah. homemade: topeng tutup panci (kenop hidung, baut, tali rafia)."""
    objs = []
    msk = shell(P + "Topeng", plate, 1.16, -.92, .62, -1.05, 1.05, 22, 36, .010)
    rigid(msk, "head")
    objs.append(msk)
    det = []
    for k in (1, -1):                                       # celah mata
        det.append(ellip("e", H + V((k * .048, -HR.y * 1.17 - .002, .018)), (.026, .006, .010 if homemade else .007), plated, seg=16))
    if homemade:
        det.append(ellip("k", H + V((0, -HR.y * 1.20 - .010, -.020)), (.020, .014, .016), plated, seg=16))   # kenop = hidung
        det.append(tube("k", [H + V((0, -HR.y * 1.19 - .002, -.020)), H + V((0, -HR.y * 1.19 - .012, -.020))], .010, plated, 2, 12))
        for i in range(8):
            a = TAU * i / 8 + .3
            det.append(ellip("b", H + V((.085 * math.cos(a), -HR.y * 1.12 - .004, -.010 + .095 * math.sin(a))), (.006, .004, .006), plated, seg=10))
        det.append(tube("r", [H + V((-.15, -.02, .02)), H + V((-.10, -.12, .01)), H + V((.10, -.12, .01)), H + V((.15, -.02, .02))], .005, ROPE, 20, 8))
    else:
        for k in (1, -1):
            det.append(ellip("g", H + V((k * .048, -HR.y * 1.16, .018)), (.020, .004, .005), EYEG, seg=12))
        det.append(tube("m", [H + V((-.03, -HR.y * 1.12 - .003, -.085)), H + V((.03, -HR.y * 1.12 - .003, -.085))], .0035, plated, 2, 8))
        for k in (1, -1):
            for q in range(3):
                det.append(ellip("r", H + V((k * .102, -HR.y * .95 - .006, .05 - .06 * q)), (.006, .005, .006), plated, seg=10))
    d = join(P + "TopengDetail", det)
    rigid(d, "head")
    objs.append(d)
    hood = shell(P + "Tudung", TARP if homemade else GREEN, 1.30, -.70, 1.0, .95, TAU - .95, 22, 44, .012)
    rigid(hood, "head")
    objs.append(hood)
    col_ = [V((.24 * math.cos(a), .02 + .15 * math.sin(a), 1.43 - .015 * max(0, -math.sin(a)))) for a in [TAU * i / 40 for i in range(40)]]
    k = ringcurve(P + "KerahJubah", col_, .02, TARP if homemade else GREEN)
    rigid(k, "chest")
    objs.append(k)
    objs.append(cape(P + "Jubah", TARP if homemade else GREEN, "jubah_kibar", .80 if homemade else 1.05))
    if kost_prop:
        for o in objs:
            scale_driver(o, kost_prop)
    return objs


# ================================================================ 1. KKAJHE
POS_K = pos_empty("KKJ_Pos", 0)
scale_driver(POS_K, "kkajhe_muncul")
J = body_rig("KKJ_Rig")
RIG_K = LB.RIG
HEAD, F = make_head("KKJ_Head", SKIN)
for s, k in SIDES:
    rigid(join("KKJ_Ear_" + s, [ellip("e", H + V((k * .126, .010, -.012)), (.018, .026, .040), SKIN, seg=16),
                                ellip("e", H + V((k * .135, .002, -.012)), (.007, .016, .026), SKIND, seg=12)]), "head")
ER = V((.026, .018, .029))


def irisv(E0, kkajhe_look_x=0.):
    out = []
    ax = .45 * kkajhe_look_x
    for lay, (rad, dep) in enumerate(((.016, .0), (.008, .0012), (.0038, .0026))):
        for i in range(7):
            th = (rad / ER.x) * .95 * i / 6
            for j in range(20):
                ph = TAU * j / 20
                d = V((math.sin(th) * math.cos(ph), -math.cos(th), math.sin(th) * math.sin(ph)))
                d = V((d.x * math.cos(ax) - d.y * math.sin(ax), d.x * math.sin(ax) + d.y * math.cos(ax), d.z))
                p = E0 + V((d.x * ER.x, d.y * ER.y, d.z * ER.z)) * (1.015 + dep * 5)
                if lay == 2:
                    p += V((-.005, -.001, .007))
                out.append(p)
    return out


def lidv(E0, kkajhe_blink=0.):
    out = []
    lo = math.radians(64 + 116 * kkajhe_blink)
    for i in range(11):
        th = lo * i / 10
        for j in range(28):
            ph = TAU * j / 28
            d = V((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)))
            out.append(E0 + V((d.x * (ER.x + .004), d.y * (ER.y + .004), d.z * (ER.z + .004))))
    return out


for s, k in SIDES:
    E0 = F(k * .050, .014, -.008)
    rigid(ellip("KKJ_Sclera_" + s, E0, ER, SCL, seg=32), "head")
    fs, fm = [], []
    for lay in range(3):
        f_ = wrap(6, 20, lay * 7 * 20)
        fs += f_
        fm += [lay] * len(f_)
    rigid(keyed("KKJ_Iris_" + s, lambda kkajhe_look_x=0., E0=E0: irisv(E0, kkajhe_look_x), fs, [IRIS, PUP, CATCH],
                {"kkajhe_look_x": dict(kkajhe_look_x=1.)}, fm=fm), "head")
    rigid(keyed("KKJ_Lid_" + s, lambda kkajhe_blink=0., E0=E0: lidv(E0, kkajhe_blink), wrap(10, 28), [LID, LASH], {"kkajhe_blink": dict(kkajhe_blink=1.)},
                fm=[int(i >= 9) for i in range(10) for j in range(28)]), "head")

    def browv(kkajhe_brow=0., k=k):
        return [F(k * x, z + .011 * kkajhe_brow * (1 - .4 * t) - .006 * (t < .5) * min(0, kkajhe_brow), .006) for t, (x, z) in
                [(i / 3, p) for i, p in enumerate(((.022, .056), (.042, .064), (.064, .064), (.082, .056)))]]
    P0 = browv()
    o = keyed("KKJ_Brow_" + s, lambda kkajhe_brow=0., k=k: tubegeo(browv(kkajhe_brow, k), lambda t: .0095 - .003 * abs(t - .4), lambda t: .006, None, 16, 10)[0],
              tubegeo(P0, lambda t: .01, lambda t: .01, None, 16, 10)[1], HAIR, {"kkajhe_brow": dict(kkajhe_brow=1.)})
    o.data.shape_keys.key_blocks["kkajhe_brow"].slider_min = -1
    rigid(o, "head")


def mouthv(kkajhe_smile=0., kkajhe_mouth=0.):
    mw = .028 + .018 * kkajhe_smile
    out = [F(0, -.080 - .008 * kkajhe_smile - .012 * kkajhe_mouth, .0015)]
    for j in range(40):
        t = TAU * j / 40
        x = mw * math.cos(t)
        up = .008 * (x / mw) ** 2 * (1 + 1.3 * kkajhe_smile) + .004 * kkajhe_smile * (x / mw)      # senyum miring percaya diri
        h = .003 + .016 * kkajhe_smile + .026 * kkajhe_mouth
        z = -.077 + up + (h * math.sin(t) if math.sin(t) < 0 else (.003 * kkajhe_smile + .006 * kkajhe_mouth) * math.sin(t))
        out.append(F(x, z, .0015))
    return out


MK = {"kkajhe_smile": dict(kkajhe_smile=1.), "kkajhe_mouth": dict(kkajhe_mouth=1.)}
rigid(keyed("KKJ_Mouth", mouthv, [(0, 1 + (j + 1) % 40, 1 + j) for j in range(40)], MOUTH, MK), "head")


def teethv(kkajhe_smile=0., kkajhe_mouth=0.):
    out = []
    mw = (.028 + .018 * kkajhe_smile) * .78
    for i in range(21):
        x = mw * (i / 10 - 1)
        top = -.077 + .008 * (x / (mw / .78)) ** 2 * (1 + 1.3 * kkajhe_smile) + .004 * kkajhe_smile * (x / (mw / .78)) + .003 * kkajhe_smile + .0005
        for j in range(3):
            out.append(F(x, top - .008 * kkajhe_smile * j / 2 * (1 - (x / mw) ** 4), .0024))
    return out


rigid(keyed("KKJ_Teeth", teethv, grid(20, 2), TEETH, MK), "head")
rigid(join("KKJ_Nose", [ellip("n", F(0, -.036, .002), (.014, .011, .010), SKIN, seg=16),
                        ellip("n", F(0, -.046, .0), (.020, .010, .008), SKIN, seg=16)]), "head")

# rambut: pendek keriting rapat (blob kecil di atas & belakang kepala)
blobs = []
N = 520
for i in range(N):
    z = 1 - 2 * (i + .5) / N
    r = math.sqrt(1 - z * z)
    a = i * 2.39996
    d = V((r * math.cos(a), r * math.sin(a), z))
    if z < .05 or (d.y < -.30 and z < .62) or (abs(d.x) > .86 and z < .35):
        continue
    c = headpt(d) + d * .010
    s_ = rnd.uniform(.012, .017)
    blobs.append(ellip("h", c, (s_, s_, s_ * .85), HAIR, seg=8))
rigid(join("KKJ_Rambut", blobs), "head")

# mongkhon: lingkar kepala dipilin + ekor ke belakang
mz = H.z + .060
ring = [V((HR.x * 1.06 * math.cos(a), HR.y * 1.06 * math.sin(a), mz + .010 * math.sin(a))) for a in [TAU * q / 64 for q in range(64)]]
rigid(ringcurve("KKJ_Mongkhon", ring, .012, MONG, k=12), "head")
rigid(ringcurve("KKJ_MongkhonPilin", [p + V((0, 0, .012 * math.sin(q * 1.3))) for q, p in enumerate(ring)], .003, MONGW, k=6), "head")
rigid(tube("KKJ_MongkhonEkor", [V((0, HR.y * 1.05, mz + .01)), V((0, HR.y + .07, mz + .05)), V((0, HR.y + .13, mz + .04)), V((0, HR.y + .16, mz - .01))],
           lambda t: .012 * (1 - .6 * t), MONG, 20, 10), "head")

# badan: dada atletis telanjang
skin(tube("KKJ_Neck", [(0, .006, 1.37), (0, .006, 1.46), (0, .004, 1.54)], .064, SKIN, 6, 20), ["chest", "neck", "head"], 3)
TORSO = [(1.47, .07, .065), (1.445, .15, .095), (1.415, .225, .118), (1.37, .235, .132), (1.30, .222, .134), (1.22, .196, .122),
         (1.12, .172, .112), (1.04, .168, .108), (.98, .176, .114), (.92, .182, .118)]
ringsect("KKJ_Badan", TORSO, SKIN, ["chest", "spine", "pelvis"])
musc = []
for k in (1, -1):
    musc.append(ellip("p", V((k * .080, -.118, 1.330)), (.096, .016, .048), SKIN, seg=20))          # dada
    for q in range(3):
        musc.append(ellip("a", V((k * .036, -.108 + .004 * q, 1.205 - .052 * q)), (.030, .006, .020), SKIN, seg=12))   # perut
rigid(join("KKJ_Otot", musc), "chest")

# celana Muay Thai: sabuk lebar bertulis nama, kaki celana lebar & pendek
ringsect("KKJ_CelanaPinggul", [(1.00, .190, .126), (.93, .198, .132), (.86, .198, .130)], SHORTS, ["pelvis"], .010)
WB = (.975, 1.055, .194, .128)
ringsect("KKJ_Sabuk", [(WB[1], WB[2] - .004, WB[3] - .004), ((WB[0] + WB[1]) / 2, WB[2], WB[3]), (WB[0], WB[2], WB[3])], WAIST, ["pelvis", "spine"], .014)
for zz in (WB[0] - .002, WB[1] + .002):
    rigid(ringcurve(f"KKJ_SabukList_{int(zz * 1000)}", [V(((WB[2] + .016) * math.cos(a), (WB[3] + .016) * math.sin(a) + .008, zz)) for a in [TAU * i / 56 for i in range(56)]], .005, TRIM), "pelvis")


def text_on_belt(n, body, size, zc, m):
    cu = bpy.data.curves.new(n + "_txt", "FONT")
    cu.body = body
    cu.size = size
    cu.extrude = .0012
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.space_character = 1.05
    to = bpy.data.objects.new(n + "_txt", cu)
    COL.objects.link(to)
    upd()
    me = bpy.data.meshes.new_from_object(to.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(to)
    rx, ry = WB[2] + .0145, WB[3] + .0145
    rm = (rx + ry) / 2
    for v in me.vertices:
        x, y, d = v.co
        a = -math.pi / 2 + x / rm
        k = 1 + (d + .0012) * 3
        v.co = V((rx * k * math.cos(a), ry * k * math.sin(a) + .008, zc + y))
    o = bpy.data.objects.new(n, me)
    COL.objects.link(o)
    me.materials.append(m)
    return o


rigid(text_on_belt("KKJ_SabukNama", "KKAJHE", .052, (WB[0] + WB[1]) / 2, INK), "pelvis")
for s, k in SIDES:
    Hp, K, A, Toe = (mir(J[x], k) for x in ("Hp", "K", "A", "Toe"))
    skin(tube("KKJ_CelanaKaki_" + s, [Hp + V((k * .020, 0, .03)), Hp.lerp(K, .45), Hp.lerp(K, .70)], lambda t: .112 + .026 * t, SHORTS, 12, 24), ["pelvis", "thigh." + s], 3)
    rigid(ringcurve("KKJ_CelanaKelim_" + s, [Hp.lerp(K, .70) + V((.137 * math.cos(a), .137 * math.sin(a), 0)) for a in [TAU * i / 40 for i in range(40)]], .006, TRIM), "thigh." + s)
    skin(tube("KKJ_Kaki_" + s, [Hp.lerp(K, .5), K, A + V((0, 0, .02))], lambda t: .088 - .036 * t + .016 * math.sin(math.pi * max(0, min(1, (t - .45) * 2.4))), SKIN, 20, 18), ["thigh." + s, "shin." + s], 3)
    skin(tube("KKJ_PelindungKaki_" + s, [A + V((0, 0, .095)), A + V((0, 0, .015))], lambda t: .047 + .004 * t, ANKLE, 4, 18), ["shin." + s, "foot." + s], 3)
    ft = [ellip("f", A + V((0, -.050, -.058)), (.045, .095, .030), SKIN, seg=20),
          ellip("f", A + V((0, .010, -.050)), (.040, .045, .040), SKIN, seg=16)]
    for q in range(4):
        ft.append(ellip("t", A + V((k * (-.026 + .018 * q), -.138 + .006 * abs(q - 1.5), -.072)), (.010, .012, .010), SKIN, seg=10))
    rigid(join("KKJ_Telapak_" + s, ft), "foot." + s)
    Sh, El, Wr, Tp = (mir(J[x], k) for x in "SEWT")
    skin(tube("KKJ_Lengan_" + s, [Sh + V((-k * .03, 0, 0)), El, Wr], lambda t: .066 - .018 * t + .014 * math.sin(math.pi * min(1, t * 2.2)) * (t < .5), SKIN, 22, 18), ["chest", "upperarm." + s, "forearm." + s], 3)
    rigid(ellip("KKJ_Bahu_" + s, Sh + V((k * .010, 0, .012)), (.072, .070, .064), SKIN, seg=20), "upperarm." + s)
    pj = Sh.lerp(El, .42)
    rigid(join("KKJ_PraJiad_" + s, [tube("r", [pj + V((0, 0, -.016)), pj + V((0, 0, .016))], .067, PRAJ, 2, 20),
                                    tube("r", [pj + V((0, 0, -.004)), pj + V((0, 0, .004))], .069, PRAJR, 2, 20),
                                    tube("t", [pj + V((k * .062, -.010, 0)), pj + V((k * .090, -.030, -.030)), pj + V((k * .096, -.020, -.070))], lambda t: .008 * (1 - .5 * t), PRAJ, 12, 8)]), "upperarm." + s)
    hd = Wr.lerp(Tp, .55)
    rigid(join("KKJ_SarungTinju_" + s, [ellip("g", hd + V((0, -.020, -.004)), (.080, .094, .088), GLOVE, seg=28),
                                        ellip("j", hd + V((-k * .056, -.050, .014)), (.028, .036, .040), GLOVE, seg=14),
                                        tube("c", [Wr + V((0, 0, .075)), Wr + V((0, 0, .005))], lambda t: .054 + .006 * t, GLOVW, 2, 22)]), "hand." + s)

kost_k = doom_costume("KKJ_Kostum", ALU, ALUD, True, "kkajhe_kostum")

# pose Kkajhe
clear()
aim("upperarm.L", (.35, .05, -1))
aim("forearm.L", (.25, -.15, -1))
aim("upperarm.R", (-.35, .05, -1))
aim("forearm.R", (-.25, -.15, -1))
store("KKJ_POSE_Netral")
clear()
rot("pelvis", z=-14)
rot("chest", z=8, x=6)
rot("head", z=6, x=-4)
for s, k, fw in (("L", 1, .10), ("R", -1, -.06)):
    aim("thigh." + s, (k * .30, fw - .02, -1))
    aim("shin." + s, (k * .14, -fw * .3 + .10, -1))
    aim("foot." + s, (k * .25, -1, -.05))
aim("upperarm.L", (.55, -.55, -.62))
aim("forearm.L", (-.25, -.45, .86))
aim("upperarm.R", (-.55, -.35, -.75))
aim("forearm.R", (.30, -.50, .82))
store("KKJ_POSE_Kuda2")
clear()
aim("upperarm.R", (-.25, -.05, 1))
aim("forearm.R", (-.05, -.05, 1))
aim("upperarm.L", (.35, .05, -1))
aim("forearm.L", (.20, -.30, -1))
rot("chest", x=-6)
rot("head", x=-10, z=-6)
store("KKJ_POSE_Menang")
clear()
RIG_K.animation_data.action = bpy.data.actions["KKJ_POSE_Kuda2"]
RIG_K.parent = POS_K

# ================================================================ 2. DOOM generik
POS_D = pos_empty("DOOM_Pos", 1.6)
scale_driver(POS_D, "doom_muncul")
LB.SEG.clear()
J = body_rig("DOOM_Rig")
RIG_D = LB.RIG
make_head("DOOM_Kepala", IROND)
skin(tube("DOOM_Leher", [(0, .006, 1.37), (0, .006, 1.46), (0, .004, 1.54)], .060, IROND, 6, 20), ["chest", "neck", "head"], 3)
ringsect("DOOM_Zirah", TORSO, IRON, ["chest", "spine", "pelvis"], .010)
rigid(join("DOOM_ZirahDada", [ellip("p", V((k * .080, -.124, 1.330)), (.100, .018, .052), IRON, seg=20) for k in (1, -1)]
           + [ellip("r", V((k * .150, -.122, 1.250 + .05 * q)), (.007, .005, .007), IROND, seg=10) for k in (1, -1) for q in range(3)]), "chest")
tun = [(1.08, .186, .124), (1.00, .200, .132), (.90, .230, .160), (.78, .262, .190), (.66, .285, .212)]
ringsect("DOOM_Tunik", tun, GREEN, ["pelvis", "spine"], .012)
mod(bpy.data.objects["DOOM_Tunik"], "SOLIDIFY", thickness=.008, offset=1)
ringsect("DOOM_Sabuk", [(1.035, .200, .134), (.985, .203, .136)], LEATH, ["pelvis", "spine"], .016)
rigid(join("DOOM_Gesper", [ellip("g", V((0, -.160, 1.010)), (.034, .010, .030), GOLDB, seg=20),
                           ellip("g", V((0, -.166, 1.010)), (.016, .006, .014), IROND, seg=14)]), "pelvis")
for s, k in SIDES:
    Hp, K, A, Toe = (mir(J[x], k) for x in ("Hp", "K", "A", "Toe"))
    skin(tube("DOOM_Kaki_" + s, [Hp + V((k * .010, 0, .03)), K, A + V((0, 0, .02))], lambda t: .094 - .030 * t, IROND, 20, 18), ["pelvis", "thigh." + s, "shin." + s], 3)
    skin(tube("DOOM_Sepatu_" + s, [K.lerp(A, .45), A + V((0, 0, .01))], lambda t: .066 + .008 * t, IRON, 6, 18), ["shin." + s], 3)
    rigid(join("DOOM_Telapak_" + s, [ellip("f", A + V((0, -.050, -.056)), (.055, .115, .036), IRON, seg=20),
                                     ellip("f", A + V((0, -.042, -.080)), (.060, .125, .012), IROND, seg=18),
                                     ellip("d", K + V((0, -.050, 0)), (.052, .030, .048), IRON, seg=16)]), "foot." + s)
    Sh, El, Wr, Tp = (mir(J[x], k) for x in "SEWT")
    skin(tube("DOOM_Lengan_" + s, [Sh + V((-k * .03, 0, 0)), El, Wr], lambda t: .064 - .012 * t, IROND, 20, 18), ["chest", "upperarm." + s, "forearm." + s], 3)
    rigid(ellip("DOOM_Bahu_" + s, Sh + V((k * .018, 0, .016)), (.090, .086, .074), IRON, seg=22), "upperarm." + s)
    skin(tube("DOOM_Sarung_" + s, [El.lerp(Wr, .35), Wr + V((0, 0, -.01))], lambda t: .056 + .014 * t, IRON, 6, 20), ["forearm." + s], 3)
    hd = Wr.lerp(Tp, .55)
    rigid(join("DOOM_Kepalan_" + s, [ellip("g", hd + V((0, -.006, -.004)), (.046, .054, .056), IRON, seg=22),
                                     ellip("j", hd + V((-k * .032, -.034, .010)), (.017, .022, .024), IRON, seg=12)]), "hand." + s)
doom_costume("DOOM_Kostum", IRON, IROND, False)
clear()
aim("upperarm.L", (.30, .05, -1))
aim("forearm.L", (.20, -.10, -1))
aim("upperarm.R", (-.30, .05, -1))
aim("forearm.R", (-.20, -.10, -1))
store("DOOM_POSE_Netral")
clear()
rot("pelvis", z=12)
rot("chest", z=-6, x=4)
for s, k, fw in (("L", 1, -.06), ("R", -1, .12)):
    aim("thigh." + s, (k * .32, fw, -1))
    aim("shin." + s, (k * .12, .08, -1))
    aim("foot." + s, (k * .25, -1, -.05))
aim("upperarm.L", (.60, -.30, -.74))
aim("forearm.L", (-.20, -.55, .80))
aim("upperarm.R", (-.55, -.50, -.66))
aim("forearm.R", (.28, -.55, .78))
rot("head", x=6)
store("DOOM_POSE_Kuda2")
RIG_D.parent = POS_D

# ================================================================ 3. transformasi cilok
UB = pos_empty("UBAH_Pos", -1.2)
C0 = V((0, 0, .15))
NU, NV = 48, 48
SIL = [(1.82, .00), (1.78, .09), (1.70, .13), (1.62, .13), (1.53, .085), (1.47, .075), (1.42, .20), (1.36, .27), (1.24, .23),
       (1.10, .19), (1.00, .20), (.90, .21), (.60, .17), (.30, .14), (.10, .13), (.03, .12), (0.0, .00)]


def silr(z):
    for (z1, r1), (z2, r2) in zip(SIL, SIL[1:]):
        if z1 >= z >= z2:
            t = (z1 - z) / (z1 - z2)
            t = t * t * (3 - 2 * t)
            return r1 + (r2 - r1) * t
    return 0.


def morphv(berubah=0.):
    out = []
    for i in range(NU + 1):
        th = math.pi * i / NU
        for j in range(NV):
            ph = TAU * j / NV
            d = V((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)))
            p0 = C0 + V((d.x * .15, d.y * .14, d.z * .14))
            z = 1.82 - 1.82 * i / NU
            r = silr(z)
            p1 = V((math.cos(ph) * r, math.sin(ph) * r * .66, z))
            out.append(p0.lerp(p1, berubah))
    return out


mo = keyed("UBAH_CilokMorph", morphv, wrap(NU, NV), CIL, {"berubah": dict(berubah=1.)})
mo.modifiers.new("s", "SUBSURF").levels = 1
mo.parent = UB


def eyesv(berubah=0.):
    out = []
    for k in (1, -1):
        a = C0 + V((k * .048, -.128, .03))
        b = V((k * .050, -.090, 1.665))
        c = a.lerp(b, berubah)
        for i in range(9):
            th = math.pi * i / 8
            for j in range(16):
                ph = TAU * j / 16
                out.append(c + V((math.sin(th) * math.cos(ph) * .026, math.sin(th) * math.sin(ph) * .012, math.cos(th) * .030)))
    return out


ef = wrap(8, 16) + wrap(8, 16, 9 * 16)
ey = keyed("UBAH_Mata", eyesv, ef, [SCL], {"berubah": dict(berubah=1.)})
ey.parent = UB
rr = random.Random(5)
PB = []
for q in range(44):
    d = V((rr.uniform(-1, 1), rr.uniform(-1, .6), rr.uniform(-.2, 1))).normalized()
    PB.append((V((0, 0, .95)) + V((d.x * .50, d.y * .36, d.z * .80)) + V((0, 0, rr.uniform(-.35, .25))), rr.uniform(.14, .25)))
STARS = [(V((rr.uniform(-.75, .75), rr.uniform(-.55, -.15), rr.uniform(.4, 1.9))), rr.uniform(.04, .07), rr.uniform(0, TAU)) for _ in range(12)]
C_P = V((0, 0, .25))


def puffv(puff=0., puff_hilang=0.):
    """basis: kuncup kecil di C_P; puff: mekar di posisi akhir; puff_hilang (dipakai setelah puff=1): mengecil di tempat.
    Kunci hilang = basis + (kecil_di_tempat - mekar), jadi puff 1 + puff_hilang 1 = awan kecil di posisi akhir."""
    out = []

    def put_(c, u):
        if puff_hilang:
            out.append(C_P + u * (.04 - 1))
        else:
            out.append(C_P.lerp(c, puff) + u * (.02 + .98 * puff))
    for c, r in PB:
        for i in range(7):
            th = math.pi * i / 6
            for j in range(12):
                ph = TAU * j / 12
                put_(c, V((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th))) * r)
    for c, r, a0 in STARS:
        put_(c, V((0, 0, 0)))
        for j in range(8):
            a = a0 + TAU * j / 8
            rad = r if j % 2 == 0 else r * .38
            put_(c, V((math.cos(a) * rad, 0, math.sin(a) * rad)))
    return out


pf, pm = [], []
for q in range(len(PB)):
    f_ = wrap(6, 12, q * 84)
    pf += f_
    pm += [0] * len(f_)
o0 = len(PB) * 84
for q in range(len(STARS)):
    c = o0 + q * 9
    f_ = [(c, c + 1 + j, c + 1 + (j + 1) % 8) for j in range(8)]
    pf += f_
    pm += [1] * len(f_)
po = keyed("FX_PuffBerubah", puffv, pf, [PUFF, STAR], {"puff": dict(puff=1.), "puff_hilang": dict(puff_hilang=1.)}, fm=pm)
po.parent = UB
po.location = (0, -.15, 0)

# ================================================================ 4. ring tinju ukuran penuh (untuk Kkajhe & Doom ±1,75 m)
RING = pos_empty("RING_Pos", 8.0)
RS, RH = 2.4, .55                       # sisi dalam 4,8 m, panggung 0,55 m (tali 0,5/0,9/1,3 m di atas kanvas = pinggang–dada)


def kotak(n, c, d, m, bev=.02):
    x, y, z = (q / 2 for q in d)
    vs = [c + V((sx * x, sy * y, sz * z)) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    o = mesh(n, vs, fs, m)
    if bev:
        mod(o, "BEVEL", width=bev, segments=3)
    return o


RINGM = dict(rok=mat("MAT_RING_Rok", (30, 50, 140), .6, bump=.04), kanvas=mat("MAT_RING_Kanvas", (232, 228, 214), .85, bump=.15, scale=40),
             tiang=mat("MAT_RING_Tiang", (60, 60, 66), .35, metal=.6, bump=0), tangga=mat("MAT_RING_Tangga", (70, 72, 80), .4, metal=.5, bump=.02),
             tali=[mat("MAT_RING_Tali" + n, c, .4, bump=0, coat=.3) for n, c in (("Merah", (214, 30, 40)), ("Putih", (246, 246, 240)), ("Biru", (30, 80, 200)))],
             bantal=[mat("MAT_RING_BantalMerah", (214, 30, 40), .5, bump=0), mat("MAT_RING_BantalBiru", (30, 80, 200), .5, bump=0),
                     mat("MAT_RING_BantalPutih", (240, 240, 236), .5, bump=0)])
O = V((0, 0, 0))
ring_objs = [kotak("RING_Panggung", O + V((0, 0, RH / 2 - .01)), (2 * RS + .9, 2 * RS + .9, RH - .02), RINGM["rok"], .03),
             kotak("RING_Kanvas", O + V((0, 0, RH)), (2 * RS + .8, 2 * RS + .8, .03), RINGM["kanvas"], .012)]
cor = [V((sx * RS, sy * RS, 0)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
for i, c in enumerate(cor):
    ring_objs.append(tube(f"RING_Tiang_{i}", [c + V((0, 0, RH)), c + V((0, 0, RH + 1.50))], .055, RINGM["tiang"], 2, 16))
    ring_objs.append(tube(f"RING_BantalSudut_{i}", [c + V((0, 0, RH + .35)), c + V((0, 0, RH + 1.42))], .10, RINGM["bantal"][(0, 2, 1, 2)[i]], 2, 18))
for h, m_ in zip((.50, .90, 1.30), RINGM["tali"]):
    for i in range(4):
        a, b = cor[i], cor[(i + 1) % 4]
        ring_objs.append(tube(f"RING_Tali_{int(h * 100)}_{i}", [a + V((0, 0, RH + h)), a.lerp(b, .5) + V((0, 0, RH + h - .03)), b + V((0, 0, RH + h))], .022, m_, 20, 10))
for q in range(3):                       # tangga naik di sisi depan-kanan
    ring_objs.append(kotak(f"RING_Tangga_{q}", V((RS - .5, -RS - .45 - .25 * (2 - q) - .12, (q + 1) * RH / 4)), (.7, .26, .05), RINGM["tangga"], .01))
ring_objs.append(tube("RING_TanggaPegangan", [V((RS - .85, -RS - 1.25, .05)), V((RS - .85, -RS - 1.25, .95)), V((RS - .85, -RS - .45, RH + .9))], .02, RINGM["tiang"], 12, 8))
for o in ring_objs:
    o.parent = RING
finish("CHR_Kkajhe_Doom.blend")
