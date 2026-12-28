"""Prop baru untuk naskah v3 -> assets/props_v3/SET_Props_V3.blend

Jalankan dulu: python scripts/paint_props.py   (tekstur kalender)
blender -b --factory-startup --python-exit-code 1 -P scripts/build_props_v3.py
Meter, Z atas, depan ke -Y. Sub-collection (urut sumbu X):
  PROP_KalenderSobek (x 0, tergantung di z ±1,5)   kontrol: sobek
  PROP_PanciSeblak  (x 1,2)                       kontrol: aduk (1 = satu putaran centong), uap
  KOSTUM_TutupPanci_A / _B (x 2,4 / 2,9)          kontrol: jubah_kibar   (topeng tutup panci + jubah terpal hijau, pas untuk cilok r 0,15 di z 0,16)
  PROP_KalengOli    (x 3,6)
  PROP_TankBaja     (x 6,5)                       kontrol: tank_roda (putaran roda), sirene (lampu sirene damkar opsional)
  FX_AsapTipis      (sekitar tank)                kontrol: asap (0 tipis di tanah, 1 naik & melebar)
  KOSTUM_MuayThai_A (x 2,4)  sarung tinju, pra jiad, mongkhon untuk cilok A ("jadi Kkajhe"; generik, bukan kemiripan orang nyata)
  PROP_RingTinjuMini (x 10)  ring 1,2 m skala cilok
  PROP_Bulu         (x 4,4)  3 helai bulu keriting   kontrol: melayang
  REF_CilokUkur     bola pengganti cilok hanya untuk QA/ukuran; JANGAN di-append ke scene.
Semua generik: tanpa merek, lambang negara/militer, atau desain kostum tokoh berlisensi."""
import sys
import shutil
import random
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import char_lib as LB

LB.setup("SET_Props_V3", "PROPSV3_Root", "props_v3", dict(
    sobek=(0., 0., "lembar kalender atas sobek & terbang"), aduk=(0., 0., "putaran centong seblak (1 = satu putaran)"),
    uap=(.5, 0., "kekuatan uap panci"), jubah_kibar=(0., -1., "jubah berkibar"), tank_roda=(0., 0., "putaran roda tank"),
    sirene=(0., 0., "nyala sirene damkar opsional di kubah tank"), asap=(0., 0., "asap tipis naik & melebar"),
    melayang=(0., 0., "bulu keriting melayang/meliuk")))
from char_lib import *

TAU = 2 * math.pi
rnd = random.Random(33)
LB.TEX.mkdir(parents=True, exist_ok=True)
for f_ in ("kal_atas.png", "kal_bawah.png"):
    shutil.copy(LB.HERE.parent / "assets/sekolah_props/textures" / f_, LB.TEX / f_)


def sc(n):
    return subcollection(n)


def put(o, col):
    for c_ in list(o.users_collection):
        if c_ != col:
            c_.objects.unlink(o)
    if o.name not in col.objects:
        col.objects.link(o)
    o.parent = ROOT
    return o


def box(n, c, s, m, col, bev=.01, seg=3):
    x, y, z = (q / 2 for q in s)
    vs = [V(c) + V((sx * x, sy * y, sz * z)) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    o = mesh(n, vs, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m)
    normals(o)
    for p in o.data.polygons:
        p.use_smooth = False
    if bev:
        mod(o, "BEVEL", width=bev, segments=seg)
    return put(o, col)


def texmat(n, f, rough=.6):
    m = mat(n, (255, 255, 255), rough, bump=0)
    t, _ = img_node(m, f)
    m.node_tree.links.new(t.outputs[0], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    m["polished"] = True
    return m


def lathe(n, c, prof_, m, col, seg=48):
    vs = [V(c) + V((r * math.cos(TAU * j / seg), r * math.sin(TAU * j / seg), z)) for r, z in prof_ for j in range(seg)]
    o = mesh(n, vs, wrap(len(prof_) - 1, seg), m)
    normals(o)
    return put(o, col)


def soft_alpha(m, a=.45):
    """Tepi lembut: alpha mengikuti sudut pandang (untuk uap/asap)."""
    nt = m.node_tree
    N_, L_ = nt.nodes.new, nt.links.new
    b = nt.nodes["Principled BSDF"]
    lw, rp = N_("ShaderNodeLayerWeight"), N_("ShaderNodeMath")
    lw.inputs["Blend"].default_value = .55
    rp.operation = "MULTIPLY"
    rp.inputs[1].default_value = a
    inv = N_("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1
    L_(lw.outputs["Facing"], inv.inputs[1])
    L_(inv.outputs[0], rp.inputs[0])
    L_(rp.outputs[0], b.inputs["Alpha"])
    m.surface_render_method = "BLENDED"
    m.use_backface_culling = True
    m["polished"] = True


# ================================================================ material
PAPER = mat("MAT_V3_KertasKalender", (246, 244, 236), .85, bump=.04, scale=200)
BOARD = mat("MAT_V3_PapanKalender", (170, 40, 40), .5, bump=.03)
WIRE = mat("MAT_V3_SpiralKawat", (200, 200, 206), .25, metal=1, bump=0)
NAIL = mat("MAT_V3_Paku", (90, 90, 96), .3, metal=1, bump=0)
STR = mat("MAT_V3_Tali", (220, 200, 160), .8, bump=0)
ALU = mat("MAT_V3_Aluminium", (196, 198, 204), .28, metal=1, bump=.05, scale=90)
ALUD = mat("MAT_V3_AluminiumGosong", (90, 80, 76), .45, metal=.6, bump=.1)
KUAH = mat("MAT_V3_KuahSeblak", (214, 54, 24), .18, bump=.08, scale=40, coat=.6, emit=.08)
KRUP = mat("MAT_V3_Kerupuk", (246, 214, 150), .55, bump=.25, scale=120)
SOS = mat("MAT_V3_Sosis", (226, 120, 110), .45, bump=.05)
CABE = mat("MAT_V3_Cabai", (200, 20, 24), .3, bump=0, coat=.5)
SAWI = mat("MAT_V3_Sawi", (80, 170, 60), .5, bump=.06)
TELUR = mat("MAT_V3_TelurOrak", (252, 232, 150), .6, bump=.15)
WOODH = mat("MAT_V3_GagangKayu", (120, 70, 36), .6, bump=.1)
STEAM = mat("MAT_V3_Uap", (250, 250, 252), .9, bump=0)
soft_alpha(STEAM, .35)
LID = mat("MAT_V3_TutupPanciTopeng", (186, 190, 198), .32, metal=1, bump=.08, scale=60)
LIDD = mat("MAT_V3_TopengLubang", (14, 14, 18), .9, bump=0)
TARP = mat("MAT_V3_TerpalHijau", (54, 110, 62), .7, bump=.2, scale=40)
TARPD = mat("MAT_V3_TerpalHijauTua", (34, 76, 42), .7, bump=.2, scale=40)
ROPE = mat("MAT_V3_TaliRafia", (236, 190, 40), .6, bump=0)
CAN = mat("MAT_V3_KalengOliHitam", (24, 24, 28), .35, metal=.4, bump=.03, coat=.4)
CANY = mat("MAT_V3_KalengOliKuning", (250, 196, 30), .35, bump=.02, coat=.4)
CANC = mat("MAT_V3_TutupMerah", (210, 40, 40), .35, bump=0)
STRAWW = mat("MAT_V3_SedotanPutih", (250, 250, 250), .3, bump=0)
STRAWR = mat("MAT_V3_SedotanMerah", (230, 50, 70), .3, bump=0)
OLIV = mat("MAT_V3_TankHijau", (104, 118, 72), .62, bump=.12, scale=50)
OLIVD = mat("MAT_V3_TankHijauTua", (78, 90, 54), .65, bump=.12, scale=50)
TRACK = mat("MAT_V3_RantaiTank", (46, 44, 42), .7, metal=.3, bump=.15, scale=80)
WHEEL = mat("MAT_V3_RodaTank", (66, 70, 54), .6, bump=.05)
HUB = mat("MAT_V3_HubRoda", (150, 150, 140), .3, metal=.8, bump=0)
LAMP = mat("MAT_V3_LampuTank", (255, 240, 200), .2, bump=0, emit=.6)
SIRR = mat("MAT_V3_SireneMerah", (240, 30, 30), .2, bump=0)
SIRB = mat("MAT_V3_SireneBiru", (30, 90, 250), .2, bump=0)
for m_ in (SIRR, SIRB):
    m_.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = m_.diffuse_color
    drive(m_.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], "default_value", "sirene", lin=(0., 6.))
SMOKE = mat("MAT_V3_AsapTipis", (200, 196, 190), 1., bump=0)
soft_alpha(SMOKE, .28)
CIL = mat("MAT_V3_REF_Cilok", (214, 196, 170), .7, bump=.1)

# ================================================================ kalender sobek (tergantung di dinding, menghadap -Y)
col = sc("PROP_KalenderSobek")
K0 = V((0, 0, 1.5))
KW, KH = .30, .36
box("Kalender_Papan", K0 + V((0, .006, .015)), (KW + .03, .008, KH + .08), BOARD, col, .004)
box("Kalender_Tumpukan", K0 + V((0, -.002, -.010)), (KW, .010, KH - .02), PAPER, col, .002, 2)
for i in range(9):
    x = -KW / 2 + .03 + i * (KW - .06) / 8
    o = ringcurve(f"Kalender_Spiral_{i}", [K0 + V((x, -.006 + .010 * math.cos(a), KH / 2 - .004 + .012 * math.sin(a))) for a in [TAU * q / 16 for q in range(16)]], .0018, WIRE)
    put(o, col)
put(ellip("Kalender_Paku", K0 + V((0, -.002, KH / 2 + .10)), (.008, .008, .008), NAIL, seg=10), col)
put(tube("Kalender_Tali", [K0 + V((-.08, -.002, KH / 2 + .02)), K0 + V((0, -.004, KH / 2 + .10)), K0 + V((.08, -.002, KH / 2 + .02))], .0025, STR, 16, 6), col)
NX, NZ = 12, 14


def page_uv(o):
    uv = o.data.uv_layers.new(name="UVMap")
    for l in o.data.loops:
        q = l.vertex_index
        uv.data[l.index].uv = ((q % (NX + 1)) / NX, 1 - (q // (NX + 1)) / NZ)


def pagev(sobek=0., y=-.008):
    vs = []
    top = K0.z + KH / 2 - .012
    for i in range(NZ + 1):
        t = i / NZ                                       # 0 atas, 1 bawah
        for j in range(NX + 1):
            u = j / NX
            x = -KW / 2 + KW * u
            z = top - (KH - .02) * t
            if sobek:
                # sobek dari spiral, melengkung lalu terbang ke kiri-bawah sambil berputar
                ang = sobek * (1.2 + 1.6 * t) + .4 * sobek * math.sin(u * 3)
                ry, rz = -math.sin(ang) * (top - z), top - math.cos(ang) * (top - z)
                p = V((x, y + ry, rz))
                p = Matrix.Rotation(-.9 * sobek, 3, "Y") @ (p - K0) + K0
                p += V((-.22, -.25, -.40)) * sobek ** 1.4
                vs.append(p)
            else:
                vs.append(V((x, y, z)))
    return vs


pb = mesh("Kalender_LembarBawah", pagev(0, -.0075), grid(NZ, NX), texmat("MAT_V3_KalenderBawah", "kal_bawah.png"))
page_uv(pb)
put(pb, col)
pa = keyed("Kalender_LembarAtas", lambda sobek=0.: pagev(sobek, -.0085), grid(NZ, NX), texmat("MAT_V3_KalenderAtas", "kal_atas.png"), {"sobek": dict(sobek=1.)})
page_uv(pa)
mod(pa, "SOLIDIFY", thickness=.0008)
put(pa, col)

# ================================================================ panci seblak (diletakkan di gerobak cilok)
col = sc("PROP_PanciSeblak")
P0 = V((1.2, 0, 0))
lathe("Panci_Badan", P0, [(.150, .004), (.172, .012), (.178, .040), (.180, .160), (.186, .168), (.190, .176), (.184, .180), (.172, .172), (.170, .040), (.160, .020), (.001, .016)], ALU, col)
lathe("Panci_DasarGosong", P0, [(.001, 0), (.150, 0), (.152, .004), (.001, .004)], ALUD, col)
for k in (1, -1):
    put(tube(f"Panci_Telinga_{'L' if k > 0 else 'R'}", [P0 + V((k * .176, -.05, .140)), P0 + V((k * .232, -.04, .150)), P0 + V((k * .232, .04, .150)), P0 + V((k * .176, .05, .140))], .010, ALUD, 20, 8), col)
kv = []
for i in range(9):
    r = .168 * i / 8
    for j in range(48):
        a = TAU * j / 48
        kv.append(P0 + V((r * math.cos(a), r * math.sin(a), .140 + .006 * math.sin(a * 3 + r * 40) * (i / 8))))
ko = mesh("Panci_KuahSeblak", kv, wrap(8, 48), KUAH)
normals(ko)
put(ko, col)
# isi seblak ikut berputar saat diaduk: dipasang di empty pusat panci
ISI = empty("Panci_Isi_Pusat", P0 + V((0, 0, .14)), col, .05)
ISI.parent = ROOT
drive(ISI, "rotation_euler", "aduk", lin=(0., -TAU * .35), index=2)
isi = []
for i in range(14):                                     # kerupuk keriting
    a, r = rnd.uniform(0, TAU), rnd.uniform(.02, .14)
    c = V((r * math.cos(a), r * math.sin(a), rnd.uniform(.000, .012)))
    pts = [c + V((math.cos(rnd.uniform(0, TAU)) * .02 * q, math.sin(q * 2.1) * .02, .006 * math.sin(q * 3)))
           for q in range(4)]
    isi.append(tube("k", pts, lambda t: .010 * (1 - .3 * t), KRUP, 12, 8, out=lambda p: V((0, 0, 1)), th=lambda t: .003))
for i in range(8):                                      # irisan sosis
    a, r = rnd.uniform(0, TAU), rnd.uniform(.03, .14)
    isi.append(ellip("s", (r * math.cos(a), r * math.sin(a), .004), (.016, .016, .006), SOS, seg=14,
                     rot=Matrix.Rotation(rnd.uniform(-.5, .5), 3, "X")))
for i in range(12):                                     # cabai rawit
    a, r = rnd.uniform(0, TAU), rnd.uniform(.02, .15)
    c = V((r * math.cos(a), r * math.sin(a), .008))
    d = V((math.cos(a + 1.3), math.sin(a + 1.3), 0)) * .028
    isi.append(tube("c", [c, c + d * .5 + V((0, 0, .004)), c + d], lambda t: .0055 * (1 - .7 * t), CABE, 8, 8))
for i in range(6):                                      # sawi & telur orak
    a, r = rnd.uniform(0, TAU), rnd.uniform(.03, .13)
    isi.append(ellip("w", (r * math.cos(a), r * math.sin(a), .006), (.022, .014, .004), SAWI if i % 2 else TELUR, seg=12, rot=Matrix.Rotation(a, 3, "Z")))
IO = join("Panci_IsiSeblak", isi)
put(IO, col)
IO.parent = ISI
# centong: gagang miring di tepi, kepala di dalam kuah, berputar mengelilingi panci saat diaduk
CEN = empty("Panci_Centong_Pusat", P0 + V((0, 0, .14)), col, .05)
CEN.parent = ROOT
drive(CEN, "rotation_euler", "aduk", lin=(0., -TAU), index=2)
cen = [ellip("h", (.075, 0, .004), (.040, .040, .016), ALU, seg=20),
       tube("g", [(.075, 0, .01), (.10, 0, .10), (.13, 0, .24)], .007, ALU, 16, 8),
       tube("w", [(.13, 0, .24), (.17, 0, .37)], .012, WOODH, 4, 10)]
CO = join("Panci_Centong", cen)
put(CO, col)
CO.parent = CEN


def uapv(uap=.5):
    vs = []
    r_ = random.Random(5)
    for q in range(7):
        a, rr = r_.uniform(0, TAU), r_.uniform(0, .10)
        h = r_.uniform(.06, .22)
        c = P0 + V((rr * math.cos(a), rr * math.sin(a), .19 + h * (.4 + 1.2 * uap)))
        s = (.035 + .03 * r_.random()) * (.6 + .9 * uap)
        for i in range(9):
            th = math.pi * i / 8
            for j in range(16):
                ph = TAU * j / 16
                vs.append(c + V((s * math.sin(th) * math.cos(ph), s * math.sin(th) * math.sin(ph), s * 1.3 * math.cos(th))))
    return vs


UO = keyed("Panci_Uap", lambda uap=0.: uapv(uap), [f_ for q in range(7) for f_ in wrap(8, 16, q * 144)], STEAM, {"uap": dict(uap=1.)})
put(UO, col)

# ================================================================ kostum cilok: topeng tutup panci + jubah terpal hijau (generik)
REF = sc("REF_CilokUkur")


def kostum(tag, X):
    col = sc("KOSTUM_TutupPanci_" + tag)
    C = V((X, 0, .16))
    R = .15
    o = ellip(f"REF_CilokUkur_{tag}", C, (R, R * .93, R * .93), CIL, seg=32)
    put(o, REF)
    # topeng: tutup panci cembung menutupi muka (-Y), dua lubang mata, kenop di tengah jadi "hidung"
    tv, tf, keep = [], [], []
    NR, NA = 14, 48
    for i in range(NR + 1):
        rr = .118 * i / NR
        for j in range(NA):
            a = TAU * j / NA
            x, z = rr * math.cos(a), .012 + rr * math.sin(a)
            dome = .040 * (1 - (rr / .118) ** 2)
            tv.append(C + V((x, -math.sqrt(max(0, R * R - x * x - (z - .0) ** 2)) * .99 - .008 - dome * .35, z)))
    for f_ in wrap(NR, NA):
        cc = sum((tv[q] for q in f_), V((0, 0, 0))) / 4 - C
        if any((cc.x - ex) ** 2 / .024 ** 2 + (cc.z - .030) ** 2 / .014 ** 2 < 1 for ex in (-.048, .048)):
            continue
        keep.append(f_)
    TM = mesh(f"Kostum_{tag}_Topeng", tv, keep, LID)
    normals(TM)
    mod(TM, "SOLIDIFY", thickness=.006, offset=1)
    put(TM, col)
    put(ringcurve(f"Kostum_{tag}_TopengBibir", [tv[NR * NA + j] for j in range(NA)], .006, LID), col)
    put(join(f"Kostum_{tag}_KenopHidung", [ellip("k", C + V((0, -.192, .012)), (.016, .010, .014), LIDD, seg=16),
                                           ellip("k", C + V((0, -.201, .012)), (.010, .006, .009), LIDD, seg=12)]), col)
    for ex in (-.048, .048):                            # rongga gelap di balik lubang mata
        put(ellip(f"Kostum_{tag}_LubangMata_{'L' if ex > 0 else 'R'}", C + V((ex, -.148, .030)), (.024, .006, .014), LIDD, seg=16), col)
    for i in range(3):                                  # baut tutup panci
        a = TAU * i / 3 + .5
        put(ellip(f"Kostum_{tag}_Baut_{i}", C + V((.095 * math.cos(a), -.150, .012 + .095 * math.sin(a))), (.007, .004, .007), ALUD, seg=10), col)

    # tudung + jubah terpal hijau: menutupi atas & belakang, terbuka di muka, menjuntai ke tanah di belakang
    def jubahv(jubah_kibar=0.):
        vs = []
        n1, n2 = 22, 40
        for i in range(n1 + 1):
            t = i / n1                                  # 0 puncak kepala, 1 ujung jubah di tanah
            for j in range(n2 + 1):
                a = -math.pi * .64 + math.pi * 1.28 * j / n2     # buka lebar di depan (-Y)
                if t < .45:                             # tudung mengikuti bola
                    th = math.pi * (.08 + .9 * t / .45) * .6
                    rr = (R + .022) * math.sin(th) + .01
                    z = C.z + (R + .022) * math.cos(th)
                else:                                   # jubah mengembang ke bawah
                    k = (t - .45) / .55
                    rr = (R + .022) * math.sin(math.pi * .54) + .01 + .10 * k ** 1.2
                    z = C.z + (R + .022) * math.cos(math.pi * .54) - (C.z + (R + .022) * math.cos(math.pi * .54) - .004) * k
                x, y = rr * math.sin(a), rr * math.cos(a)
                y += .03 * sm(.45, 1, t)                # condong ke belakang
                fold = 1 + .06 * math.sin(a * 9) * sm(.5, 1, t)
                p = V((x * fold, y * fold, z))
                p.x += .08 * jubah_kibar * sm(.5, 1, t) ** 1.5
                p.y += .04 * abs(jubah_kibar) * sm(.5, 1, t)
                vs.append(C * V((1, 1, 0)) + p)
        return vs

    J = keyed(f"Kostum_{tag}_Jubah", jubahv, grid(22, 40), TARP, {"jubah_kibar": dict(jubah_kibar=1.)})
    J.data.shape_keys.key_blocks["jubah_kibar"].slider_min = -1
    mod(J, "SOLIDIFY", thickness=.006, offset=1)
    put(J, col)
    put(tube(f"Kostum_{tag}_TaliRafia", [C + V((-.14, -.06, .05)), C + V((-.05, -.135, .02)), C + V((.05, -.135, .02)), C + V((.14, -.06, .05))], .006, ROPE, 20, 8), col)
    put(ellip(f"Kostum_{tag}_Simpul", C + V((0, -.142, .015)), (.014, .010, .012), ROPE, seg=12), col)
    for o_ in col.objects:
        o_.parent = ROOT


kostum("A", 2.4)
kostum("B", 2.9)

# ================================================================ kaleng oli + sedotan (generik, tanpa merek)
col = sc("PROP_KalengOli")
O0 = V((3.6, 0, 0))
lathe("KalengOli_Badan", O0, [(.001, 0), (.050, 0), (.055, .006), (.055, .162), (.050, .170), (.001, .170)], CAN, col)
lathe("KalengOli_Label", O0, [(.0562, .040), (.0562, .120)], CANY, col)
for z in (.030, .130):
    put(ringcurve(f"KalengOli_Rusuk_{int(z * 1000)}", [O0 + V((.0565 * math.cos(a), .0565 * math.sin(a), z)) for a in [TAU * q / 48 for q in range(48)]], .0018, CAN), col)
for i in range(6):                                      # strip diagonal hitam di label (pola generik)
    a0 = TAU * i / 6
    put(tube(f"KalengOli_Strip_{i}", [O0 + V((.0572 * math.cos(a0 + .15 * q), .0572 * math.sin(a0 + .15 * q), .045 + .022 * q)) for q in range(4)], .0045, CAN, 12, 6), col)
lathe("KalengOli_Corong", O0 + V((.025, 0, .170)), [(.012, 0), (.012, .016), (.016, .020), (.001, .021)], CANC, col, 20)
st = [O0 + V((.025, 0, .18)), O0 + V((.025, 0, .25)), O0 + V((.02, -.01, .275)), O0 + V((-.005, -.03, .285))]
for i in range(8):                                      # sedotan belang
    put(tube(f"KalengOli_Sedotan_{i}", [cr(st, i / 8), cr(st, (i + 1) / 8)], .0045, STRAWW if i % 2 else STRAWR, 2, 10), col)

# ================================================================ tank baja (stylized clay, tanpa lambang)
col = sc("PROP_TankBaja")
T0 = V((6.5, 0, 0))
HL, HW = 2.6, 1.10
box("Tank_Lambung", T0 + V((0, 0, .66)), (HL, HW, .46), OLIV, col, .08, 4)
box("Tank_LambungMiring", T0 + V((1.20, 0, .58)), (.40, HW - .04, .30), OLIV, col, .08, 4)
box("Tank_Spatbor_L", T0 + V((0, .62, .62)), (HL + .2, .36, .05), OLIVD, col, .02)
box("Tank_Spatbor_R", T0 + V((0, -.62, .62)), (HL + .2, .36, .05), OLIVD, col, .02)
box("Tank_KotakAlat", T0 + V((-.6, -.70, .71)), (.6, .14, .14), OLIVD, col, .03)
lathe("Tank_Kubah", T0 + V((-.15, 0, .88)), [(.001, .45), (.30, .44), (.52, .38), (.62, .24), (.64, .08), (.60, 0), (.001, 0)], OLIV, col, 40)
put(tube("Tank_Laras", [T0 + V((.40, 0, 1.10)), T0 + V((2.05, 0, 1.16))], .075, OLIVD, 4, 20), col)
put(tube("Tank_PangkalLaras", [T0 + V((.32, 0, 1.09)), T0 + V((.62, 0, 1.11))], .13, OLIV, 2, 20), col)
put(tube("Tank_Moncong", [T0 + V((1.95, 0, 1.16)), T0 + V((2.15, 0, 1.17))], .095, OLIVD, 2, 20), col)
lathe("Tank_Palka", T0 + V((-.30, .18, 1.32)), [(.001, .05), (.20, .045), (.22, .02), (.22, 0), (.001, 0)], OLIVD, col, 28)
put(tube("Tank_PegangPalka", [T0 + V((-.38, .18, 1.38)), T0 + V((-.30, .18, 1.42)), T0 + V((-.22, .18, 1.38))], .012, HUB, 16, 8), col)
for k in (1, -1):
    put(ellip(f"Tank_Lampu_{'L' if k > 0 else 'R'}", T0 + V((1.34, k * .40, .82)), (.05, .06, .05), LAMP, seg=16), col)
# rantai & roda (dua sisi). Roda berputar lewat driver tank_roda pada tiap roda.
for k, sd in ((1, "L"), (-1, "R")):
    y = k * .62
    R_, X1, X2, ZC = .27, -1.10, 1.10, .29
    path = [(X1 + .0, ZC + R_ * 0)]
    pts = []
    for i in range(90):                                  # stadion: atas lurus, ujung setengah lingkaran
        s = i / 90
        L = 2 * (X2 - X1) + 2 * math.pi * R_
        d = s * L
        if d < X2 - X1:
            p, tg = V((X1 + d, 0, ZC + R_)), V((1, 0, 0))
        elif d < X2 - X1 + math.pi * R_:
            a = (d - (X2 - X1)) / R_
            p, tg = V((X2 + R_ * math.sin(a), 0, ZC + R_ * math.cos(a))), V((math.cos(a), 0, -math.sin(a)))
        elif d < 2 * (X2 - X1) + math.pi * R_:
            p, tg = V((X2 - (d - (X2 - X1) - math.pi * R_), 0, ZC - R_)), V((-1, 0, 0))
        else:
            a = (d - 2 * (X2 - X1) - math.pi * R_) / R_
            p, tg = V((X1 - R_ * math.sin(a), 0, ZC - R_ * math.cos(a))), V((-math.cos(a), 0, math.sin(a)))
        pts.append((p, tg))
    pads = []
    for p, tg in pts:
        nrm = V((0, 1, 0)).cross(tg).normalized()
        c = T0 + V((p.x, y, p.z)) + nrm * -.02
        M = Matrix((tg, V((0, 1, 0)), -nrm)).transposed()
        pads.append(box("p", c, (.07, .34, .035), TRACK, col, .008, 2))
        pads[-1].data.transform(Matrix.Translation(-c))
        pads[-1].data.transform(M.to_4x4())
        pads[-1].data.transform(Matrix.Translation(c))
    for o_ in pads:
        for m_ in list(o_.modifiers):
            bpy.context.view_layer.objects.active = o_
            bpy.ops.object.modifier_apply(modifier=m_.name)
    put(join(f"Tank_Rantai_{sd}", pads), col)
    for i, x in enumerate((-1.10, -.55, 0, .55, 1.10)):
        rr = .25 if i in (0, 4) else .22
        prof_w = [(.001, -.13), (rr - .035, -.13), (rr, -.10), (rr, .10), (rr - .035, .13), (.001, .13)]
        wv = [V((r * math.cos(TAU * q / 32), z, r * math.sin(TAU * q / 32))) for r, z in prof_w for q in range(32)]
        wm = mesh("w", wv, wrap(len(prof_w) - 1, 32), WHEEL)
        normals(wm)
        for pg in wm.data.polygons:
            pg.use_smooth = abs(pg.normal.y) < .5
        hv_ = [V((r * math.cos(TAU * q / 16), z, r * math.sin(TAU * q / 16))) for r, z in ((.001, -.16), (.07, -.16), (.07, .16), (.001, .16)) for q in range(16)]
        hm_ = mesh("h", hv_, wrap(3, 16), HUB)
        normals(hm_)
        wl = join(f"Tank_Roda_{sd}_{i}", [wm, hm_] +
                  [ellip("b", (rr * .62 * math.cos(TAU * q / 6), k * .145, rr * .62 * math.sin(TAU * q / 6)), (.018, .01, .018), HUB, seg=8) for q in range(6)])
        put(wl, col)
        wl.location = T0 + V((x, y, ZC))
        drive(wl, "rotation_euler", "tank_roda", lin=(0., -TAU), index=1)
# sirene damkar opsional (callback baris 2); tersembunyi saat sirene = 0 lewat skala
SIR = join("Tank_SireneDamkar_Opsional", [box("s", T0 + V((-.15, -.12, 1.36)), (.10, .10, .07), SIRR, col, .02), box("s", T0 + V((-.15, .12, 1.36)), (.10, .10, .07), SIRB, col, .02),
                                          box("b", T0 + V((-.15, 0, 1.33)), (.12, .40, .03), HUB, col, .01)])
put(SIR, col)
SIR["catatan"] = "opsional: tambalan callback damkar, aktifkan dengan unhide + sirene > 0"
SIR.hide_render = True
SIR.hide_viewport = True

# ================================================================ asap tipis lapangan (bukan ledakan)
col = sc("FX_AsapTipis")
PUFFS = [(V((6.5 + rnd.uniform(-2.2, 2.6), rnd.uniform(-1.8, 1.6), rnd.uniform(.05, .25))), rnd.uniform(.25, .55), rnd.uniform(0, TAU)) for _ in range(16)]


def asapv(asap=0.):
    vs = []
    for c, s, ph in PUFFS:
        cc = c + V((.25 * asap * math.cos(ph), .15 * asap * math.sin(ph), .55 * asap * (1 + .4 * math.sin(ph))))
        ss = s * (1 + .9 * asap)
        for i in range(9):
            th = math.pi * i / 8
            for j in range(16):
                a = TAU * j / 16
                w = 1 + .12 * math.sin(a * 3 + ph) * math.sin(th)
                vs.append(cc + V((ss * w * math.sin(th) * math.cos(a), ss * w * math.sin(th) * math.sin(a), ss * .55 * math.cos(th))))
    return vs


AS = keyed("FX_AsapTipis", asapv, [f_ for q in range(len(PUFFS)) for f_ in wrap(8, 16, q * 144)], SMOKE, {"asap": dict(asap=1.)})
put(AS, col)

# ================================================================ perlengkapan Muay Thai generik untuk cilok A ("jadi Kkajhe"; tanpa meniru orang nyata)
GLOVE = mat("MAT_V3_SarungTinjuMerah", (210, 26, 34), .32, bump=.03, coat=.6)
GLOVW = mat("MAT_V3_SarungTinjuPutih", (246, 244, 240), .4, bump=0)
MONG = mat("MAT_V3_MongkhonMerah", (200, 30, 40), .5, bump=.06, scale=80)
MONGW = mat("MAT_V3_MongkhonBenang", (240, 200, 60), .45, bump=0)
PRAJ = mat("MAT_V3_PraJiadBiru", (30, 70, 190), .7, bump=.1, scale=90)
col = sc("KOSTUM_MuayThai_A")
CA = V((2.4, 0, .16))
for k, sd in ((1, "L"), (-1, "R")):
    hd = CA + V((k * .21, -.11, .04))                    # posisi tangan cilok (sama dengan aset cilok)
    g = [ellip("g", hd + V((0, -.012, .006)), (.040, .046, .040), GLOVE, seg=24),
         ellip("j", hd + V((-k * .030, -.030, -.006)), (.016, .020, .022), GLOVE, seg=14),
         tube("c", [hd + V((k * .010, .030, -.004)), hd + V((k * .016, .060, -.010))], .030, GLOVW, 2, 20)]
    put(join(f"MuayThai_SarungTinju_{sd}", g), col)
    sh = CA + V((k * .14, -.02, -.01))                   # pra jiad: kain terikat di lengan atas
    pj = sh.lerp(hd, .35)
    put(join(f"MuayThai_PraJiad_{sd}", [tube("r", [pj + V((0, 0, -.012)), pj + V((0, 0, .012))], .019, PRAJ, 2, 16),
                                        tube("t", [pj + V((k * .016, -.010, 0)), pj + V((k * .040, -.020, -.030)), pj + V((k * .050, -.010, -.060))], lambda t: .006 * (1 - .5 * t), PRAJ, 12, 8)]), col)
# mongkhon: lingkar kepala dipilin, di atas tudung jubah, ekor mencuat ke belakang
mz, mr = CA.z + .105, .135
ring = [CA * V((1, 1, 0)) + V((mr * math.cos(a), mr * math.sin(a) * .97 + .005, mz + .010 * math.sin(a))) for a in [TAU * q / 64 for q in range(64)]]
put(ringcurve("MuayThai_Mongkhon", ring, .011, MONG, k=12), col)
put(join("MuayThai_MongkhonPilin", [ringcurve("w", [p + V((0, 0, .011 * math.sin(q * 1.2))) * 1 + V((0, .0, 0)) for q, p in enumerate(ring)], .0025, MONGW, k=6)]), col)
tail = [CA * V((1, 1, 0)) + V((0, mr + .005, mz + .01)), CA * V((1, 1, 0)) + V((0, mr + .07, mz + .06)), CA * V((1, 1, 0)) + V((0, mr + .13, mz + .07)), CA * V((1, 1, 0)) + V((0, mr + .17, mz + .03))]
put(tube("MuayThai_MongkhonEkor", tail, lambda t: .010 * (1 - .6 * t), MONG, 20, 10), col)

# ================================================================ ring tinju mini (skala cilok, 1,2 m)
col = sc("PROP_RingTinjuMini")
R0 = V((10.0, 0, 0))
RS, RH = .60, .12
box("Ring_Panggung", R0 + V((0, 0, RH / 2)), (2 * RS + .12, 2 * RS + .12, RH), mat("MAT_V3_RingRok", (30, 50, 140), .6, bump=.04), col, .01)
box("Ring_Kanvas", R0 + V((0, 0, RH + .005)), (2 * RS + .10, 2 * RS + .10, .01), mat("MAT_V3_RingKanvas", (232, 228, 214), .85, bump=.15, scale=150), col, .003)
ROPEC = [mat("MAT_V3_TaliRing" + n, c, .4, bump=0, coat=.3) for n, c in (("Merah", (214, 30, 40)), ("Putih", (246, 246, 240)), ("Biru", (30, 80, 200)))]
POSTM = mat("MAT_V3_TiangRing", (60, 60, 66), .35, metal=.6, bump=0)
PADM = [mat("MAT_V3_BantalSudutMerah", (214, 30, 40), .5, bump=0), mat("MAT_V3_BantalSudutBiru", (30, 80, 200), .5, bump=0)]
corners = [V((sx * RS, sy * RS, 0)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
for i, c in enumerate(corners):
    put(tube(f"Ring_Tiang_{i}", [R0 + c + V((0, 0, RH)), R0 + c + V((0, 0, RH + .46))], .018, POSTM, 2, 12), col)
    put(tube(f"Ring_BantalSudut_{i}", [R0 + c + V((0, 0, RH + .10)), R0 + c + V((0, 0, RH + .40))], .030, PADM[i % 2], 2, 14), col)
for h, m_ in zip((.16, .26, .36), ROPEC):
    for i in range(4):
        a, b = corners[i], corners[(i + 1) % 4]
        put(tube(f"Ring_Tali_{int(h * 100)}_{i}", [R0 + a + V((0, 0, RH + h)), R0 + a.lerp(b, .5) + V((0, 0, RH + h - .012)), R0 + b + V((0, 0, RH + h))], .007, m_, 16, 8), col)

# ================================================================ bulu keriting (masuk ke mata ban stum, baris 14)
BULU = mat("MAT_V3_Bulu", (36, 26, 22), .45, bump=0, coat=.3)
col = sc("PROP_Bulu")
B0 = V((4.4, 0, .30))


def buluv(melayang=0., seed=0):
    r = random.Random(seed)
    vs = []
    L, turns, rad = r.uniform(.09, .12), r.uniform(1.0, 1.6), r.uniform(.010, .016)
    ph = r.uniform(0, TAU)
    n, k = 40, 6
    P_ = []
    for i in range(n + 1):
        t = i / n
        a = TAU * turns * t + ph + 1.5 * melayang * t
        P_.append(V((rad * (1 + .4 * t) * math.cos(a) + .015 * melayang * math.sin(t * 6), L * (t - .5), rad * math.sin(a) + .010 * melayang * math.sin(t * 9 + 1))))
    for i, p in enumerate(P_):
        T = (P_[min(n, i + 1)] - P_[max(0, i - 1)]).normalized()
        o = V((0, 0, 1))
        o = (o - T * o.dot(T)).normalized()
        s_ = T.cross(o)
        w = .0016 * (1 - .6 * (i / n))
        for j in range(k):
            a = TAU * j / k
            vs.append(p + s_ * math.cos(a) * w + o * math.sin(a) * w)
    return vs


for q in range(3):
    o = keyed(f"PROP_Bulu_{q + 1}", lambda melayang=0., q=q: buluv(melayang, q), wrap(40, 6), BULU, {"melayang": dict(melayang=1.)})
    o.location = B0 + V((.05 * q, 0, .02 * q))
    o.rotation_euler = (rnd.uniform(-.4, .4), rnd.uniform(0, TAU), rnd.uniform(-.5, .5))
    put(o, col)

finish("SET_Props_V3.blend")
