"""Properti kecil alat -> assets/props/PROP_KecilAlat.blend. Root di (0,0,0); depan -Y.
TabungOksigen, MaskerSelam, PiringKabel, HP, Proyektor, LayarProyektor, Sumpit. HP dan layar memakai gambar yang sama: samakan nilai `geser`."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib_rakit import *  # noqa
from lib_nisan import bsdf, trans
start()
HITAM, PUTIH, MERAH = clayb("KA_Hitam", (30, 28, 34), .55), clayb("KA_Putih", (248, 246, 240), .6, .12), clayb("KA_Merah", (208, 40, 42), .55)
LOGAM, KARET, KUNING = clayb("KA_Logam", (190, 194, 200), .3, .05, metal=.85), clayb("KA_Karet", (44, 48, 58), .7), clayb("KA_Kuning", (246, 190, 40), .55)
IMG = bpy.data.images.load(str(ROOT / "assets/props/textures/video_hp.png"))
IMG.pack()


def layar(n, loc, w, h, root, col, par, kuat, hijau=False):
    """Bidang layar menghadap -Y; geser 0..3 menggulir video, nyala 0..1."""
    m = bpy.data.materials.new(n)
    m.use_nodes = True
    nt = m.node_tree
    uv, mp, tx, b = nt.nodes.new("ShaderNodeUVMap"), nt.nodes.new("ShaderNodeMapping"), nt.nodes.new("ShaderNodeTexImage"), bsdf(m)
    uv.uv_map, tx.image, tx.extension = "UVMap", IMG, "REPEAT"
    mp.inputs["Scale"].default_value = (1, .25, 1)
    drv(mp.inputs["Location"], "default_value", root, "0.75-0.25*geser", 1)
    nt.links.new(uv.outputs[0], mp.inputs[0]); nt.links.new(mp.outputs[0], tx.inputs[0])
    warna = tx.outputs[0]
    if hijau:
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.inputs[7].default_value = (.015, .62, .09, 1)
        drv(mx.inputs[0], "default_value", root, "portal")
        nt.links.new(warna, mx.inputs[6])
        warna = mx.outputs[2]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (.004, .004, .006, 1), .25
    nt.links.new(warna, b.inputs["Emission Color"])
    drv(b.inputs["Emission Strength"], "default_value", root, f"{kuat}*nyala" + ("*(1+0.5*portal)" if hijau else ""))
    x, y, z = loc
    return pas(T.mesh(n, [(x - w / 2, y, z - h / 2), (x + w / 2, y, z - h / 2), (x + w / 2, y, z + h / 2), (x - w / 2, y, z + h / 2)], [(0, 1, 2, 3)], m, col, None, False, [(0, 0), (1, 0), (1, 1), (0, 1)]), par)


def selang(n, pts, r, m, col, par, ujung):
    """Selang bezier; titik terakhir mengikuti empty `ujung` (hook), jadi masker bisa ditarik ke mana saja."""
    cu = bpy.data.curves.new(n, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.resolution_u = "3D", r, 3, 20
    s = cu.splines.new("BEZIER")
    s.bezier_points.add(len(pts) - 1)
    for b, q in zip(s.bezier_points, pts):
        b.co, b.handle_left_type, b.handle_right_type = q, "AUTO", "AUTO"
    cu.materials.append(m)
    o = bpy.data.objects.new(n, cu)
    col.objects.link(o)
    o.parent = par
    bpy.context.view_layer.update()
    h = o.modifiers.new("Ujung", "HOOK")
    h.object = ujung
    k = 3 * (len(pts) - 1)
    h.vertex_indices_set([k, k + 1, k + 2])
    h.matrix_inverse = ujung.matrix_world.inverted() @ o.matrix_world
    return o


# ---------- tabung oksigen
C = newcol("PROP_TabungOksigen")
r = empty("OKSIGEN_Root", (0, 0, 0), C)
prop(r, "isi", 1, "jarum pengukur; turun saat dihirup")
prop(r, "goyang", 0, "tabung miring kiri-kanan ditarik-tarik")
B = empty("Oks_Badan", (0, 0, 0), C, r)
drv(B, "rotation_euler", r, "0.16*goyang*sin(frame*0.32)", 1)
B_OKS = B
TB = clayb("KA_Tabung", (54, 150, 116), .45, .15)
vas("Oks_Tabung", (0, 0, 0), [(0, .02), (.13, .02), (.150, .04), (.152, .10), (.152, .82), (.140, .90), (.100, .955), (.055, .975), (.050, 1.0), (0, 1.0)], TB, C, B, 64)
tor("Oks_Alas", (0, 0, .035), .150, .020, HITAM, C, (0, 0, 0), B)
for z in (.30, .74):
    tor("Oks_Gelang", (0, 0, z), .1525, .008, PUTIH, C, (0, 0, 0), B)
box("Oks_Label", (0, -.156, .52), (.225, .012, .26), PUTIH, C, B, .012)
teks("Oks_O2", "O2", (0, -.1635, .565), .125, TB, C, B)
teks("Oks_Teks", "OKSIGEN", (0, -.1635, .455), .043, HITAM, C, B)
cyl("Oks_Leher", (0, 0, 1.03), .032, .08, LOGAM, C, (0, 0, 0), B)
cyl("Oks_Katup", (0, 0, 1.09), .020, .06, LOGAM, C, (0, 0, 0), B)
tor("Oks_Roda", (0, 0, 1.125), .050, .012, MERAH, C, (0, 0, 0), B)
box("Oks_RodaPalang", (0, 0, 1.125), (.10, .014, .010), MERAH, C, B, .003)
cyl("Oks_PipaUkur", (0, -.055, 1.04), .012, .08, LOGAM, C, (R(90), 0, 0), B)
cyl("Oks_Ukur", (0, -.105, 1.04), .060, .036, LOGAM, C, (R(90), 0, 0), B, 48)
cyl("Oks_UkurMuka", (0, -.1235, 1.04), .052, .003, PUTIH, C, (R(90), 0, 0), B, 48)
for i in range(7):
    a = R(-120 + 40 * i)
    box(f"Oks_Garis{i}", (.040 * math.sin(a), -.1255, 1.04 + .040 * math.cos(a)), (.005, .002, .013), MERAH if i < 2 else HITAM, C, B, 0, (0, a, 0))
j = empty("Oks_PorosJarum", (0, -.127, 1.04), C, B)
box("Oks_Jarum", (0, -.127, 1.055), (.006, .002, .042), MERAH, C, j, .0005)
drv(j, "rotation_euler", r, "-2.094+4.188*isi+0.05*goyang*sin(frame*2.1)", 1)
u = empty("OKSIGEN_Ujung", (.36, -.22, .62), C, r)               # pegangan masker: gerakkan ini
bpy.context.view_layer.update()
selang("Oks_Selang", [(.03, 0, 1.04), (.17, -.02, .98), (.27, -.10, .50), (.36, -.185, .62)], .0125, KARET, C, B_OKS, u)
vas("Oks_Sungkup", (.36, -.22, .62), [(0, .035), (.022, .035), (.030, .018), (.060, -.012), (.064, -.030), (.056, -.032), (.052, -.014), (.024, .012), (0, .014)], trans("KA_Sungkup", (170, 230, 214), .55, .2), C, u)
bpy.data.objects["Oks_Sungkup"].rotation_euler = (R(90), 0, 0)
bpy.data.objects["Oks_Sungkup"].rotation_euler.x = R(-90)

# ---------- masker selam: root = pusat kepala siswa (lebar kepala 0,30; mata 1,5 cm di atas root)
C = newcol("PROP_MaskerSelam")
r = empty("MASKER_Root", (0, 0, 0), C)
prop(r, "uap", 0, "kaca berembun saat mengendus")
prop(r, "kembang", 0, "masker mengembang sedikit tiap tarikan napas")
M = empty("Msk_Muka", (0, -.150, .010), C, r)
for a, q in enumerate((.03, .06, .05)):
    drv(M, "scale", r, f"1+{q}*kembang", a)


def bingkai(n, rx, rz, y, tb, m, lengkung=.045):
    """Bingkai lonjong melengkung mengikuti muka."""
    P = []
    for i in range(40):
        a = math.tau * i / 40
        c, s = math.cos(a), math.sin(a)
        x, z = rx * math.copysign(abs(c) ** .65, c), .010 + rz * math.copysign(abs(s) ** .75, s)
        if s < 0:
            z -= .018 * max(0, 1 - abs(x) / .05)                   # turun menutup hidung
        P.append((x, y + lengkung * (x / rx) ** 2, z))
    cu = bpy.data.curves.new(n, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", tb, 4
    s = cu.splines.new("NURBS")
    s.points.add(len(P) - 1)
    for p, q in zip(s.points, P):
        p.co = (*q, 1)
    s.use_cyclic_u, s.order_u = True, 4
    cu.materials.append(m)
    o = bpy.data.objects.new(n, cu)
    C.objects.link(o)
    pas(o, M)
    return P


bingkai("Msk_Karet", .122, .066, -.150, .017, KARET)
P = bingkai("Msk_Bingkai", .124, .068, -.176, .010, KUNING)
KC = trans("KA_Kaca", (150, 220, 240), .16, .04)
o = T.mesh("Msk_Kaca", [(0, -.178, .010)] + P, [(0, i + 1, (i + 1) % 40 + 1) for i in range(40)], KC, C)
pas(o, M)
bs = bsdf(KC)
drv(bs.inputs["Alpha"], "default_value", r, "0.16+0.50*uap")
drv(bs.inputs["Roughness"], "default_value", r, "0.04+0.6*uap")
TL = []                                                        # tali hanya di samping dan belakang kepala
for i in range(25):
    a = R(-48 + 276 * i / 24)
    TL.append((.172 * math.cos(a), .012 + .176 * math.sin(a), .015))
for dz in (-.009, .009):
    T.curve("Msk_Tali", [(x, y, z + dz) for x, y, z in TL], .0095, KARET, C, r)
for s in (-1, 1):
    box("Msk_Gesper", (s * .122, -.124, .012), (.026, .044, .042), KUNING, C, r, .008, (0, 0, R(s * 40)))
MO = clayb("KA_Oranye", (244, 110, 40), .5)
T.curve("Msk_Snorkel", [(.030, -.165, -.092), (.100, -.165, -.110), (.172, -.090, -.085), (.190, -.020, .03), (.188, .0, .15), (.180, .012, .27)], .0150, KUNING, C, r)
cyl("Msk_SnorkelUjung", (.180, .012, .262), .020, .050, MO, C, (0, 0, 0), r)
sph("Msk_Gigitan", (.018, -.160, -.090), (.036, .018, .016), KARET, C, r)

# ---------- piring kabel charger ala spageti
C = newcol("PROP_PiringKabel")
r = empty("PIRING_Root", (0, 0, 0), C)
vas("Piring", (0, 0, 0), [(0, 0), (.075, 0), (.085, .008), (.135, .024), (.140, .029), (.134, .030), (.082, .015), (0, .012)], PUTIH, C, r, 64)
tor("Piring_Garis", (0, 0, .0265), .127, .0022, clayb("KA_Biru", (50, 100, 190), .5), C, (0, 0, 0), r)
pt = []
for i in range(150):
    a, t = i * .42, i / 149
    q = (.066 - .034 * t) * (1 + .16 * math.sin(i * 1.13))
    pt.append((q * math.cos(a) + .010 * math.sin(a * .31), q * math.sin(a) + .010 * math.cos(a * .27), .020 + .044 * t + .004 * math.sin(i * 1.7)))
KB = clayb("KA_Kabel", (250, 244, 232), .5, .08)
ek1 = [(.060, -.055, .045), (.105, -.085, .040), (.125, -.100, .036)]
T.curve("Kabel_Spageti", [(-.115, -.060, .034), (-.085, -.045, .040)] + pt + ek1, .0042, KB, C, r)
for nm, (x, y, z), a, uk in (("C", (.137, -.108, .034), R(55), (.011, .030, .008)), ("A", (-.133, -.068, .034), R(-62), (.017, .036, .010))):
    e = empty(f"Kabel_Colok{nm}", (x, y, z), C, r)
    e.rotation_euler.z = a
    box(f"Kabel_Kepala{nm}", (x, y, z), uk, KB, C, e, .003)
    box(f"Kabel_Logam{nm}", (x, y - uk[1] * .72, z), (uk[0] * .72, uk[1] * .5, uk[2] * .6), LOGAM, C, e, .0012)
for s, nm in ((-1, "Garpu"), (1, "Sendok")):
    cyl(f"{nm}_Gagang", (s * .185, -.015, .005), .0045, .15, LOGAM, C, (R(90), 0, 0), r, 12)
    if s > 0:
        sph("Sendok_Kepala", (.185, .078, .006), (.020, .030, .005), LOGAM, C, r, 24)
    else:
        box("Garpu_Kepala", (-.185, .065, .005), (.030, .022, .005), LOGAM, C, r, .002)
        for k in range(4):
            box("Garpu_Gigi", (-.1968 + .0079 * k, .092, .005), (.0040, .036, .004), LOGAM, C, r, .001)

# ---------- HP
C = newcol("PROP_HP")
r = empty("HP_Root", (0, 0, 0), C)                              # pusat HP; layar ke -Y
prop(r, "geser", 0, "video ke-0..3, digulir", 0, 6)
prop(r, "nyala", 1, "layar menyala")
prop(r, "portal", 0, "layar jadi cahaya hijau tempat mie ayam keluar")
prop(r, "getar", 0, "HP bergetar")
B = empty("HP_Badan", (0, 0, 0), C, r)
drv(B, "location", r, "0.0025*getar*sin(frame*2.9)", 0)
CS = clayb("KA_Casing", (236, 96, 120), .55, .15)
box("HP_Casing", (0, .001, 0), (.0835, .0110, .1665), CS, C, B, .0105 / 2)
box("HP_Muka", (0, -.0046, 0), (.0775, .0020, .1605), HITAM, C, B, .001)
layar("HP_Layar", (0, -.0058, 0), .0725, .1290 * 1.19, r, C, B, 1.3, True)
cyl("HP_Kamera", (0, -.0060, .0725), .0021, .0008, HITAM, C, (R(90), 0, 0), B, 16)
box("HP_PulauKamera", (.020, .0080, .058), (.032, .005, .034), HITAM, C, B, .003)
for x, z in ((.013, .066), (.027, .066), (.020, .051)):
    cyl("HP_Lensa", (x, .0110, z), .0056, .002, LOGAM, C, (R(90), 0, 0), B, 20)
box("HP_Tombol", (.0425, .001, .025), (.0025, .005, .024), HITAM, C, B, .001)
lp = bpy.data.lights.new("HP_CahayaPortal", "POINT")
lp.color, lp.shadow_soft_size = (.15, 1, .35), .05
lo = bpy.data.objects.new("HP_CahayaPortal", lp)
C.objects.link(lo)
lo.location = (0, -.06, 0)
pas(lo, B)
drv(lp, "energy", r, "1.6*portal*(1+0.15*sin(frame*0.9))")

# ---------- proyektor + layar tripod
C = newcol("PROP_Proyektor")
r = empty("PROYEKTOR_Root", (0, 0, 0), C)                       # lensa ke -Y
prop(r, "nyala", 1, "lampu lensa")
box("Pry_Badan", (0, 0, .062), (.30, .23, .090), PUTIH, C, r, .020)
for x, y in ((-.11, -.08), (.11, -.08), (-.11, .08), (.11, .08)):
    cyl("Pry_Kaki", (x, y, .010), .014, .020, HITAM, C, (0, 0, 0), r, 16)
cyl("Pry_Tabung", (.070, -.120, .064), .038, .040, HITAM, C, (R(90), 0, 0), r, 40)
sk = clay("KA_LensaP", (190, 220, 255), .05, emit=1.)
cyl("Pry_Lensa", (.070, -.139, .064), .029, .006, sk, C, (R(90), 0, 0), r, 40)
drv(bsdf(sk).inputs["Emission Strength"], "default_value", r, "0.05+7*nyala")
for i in range(6):
    box(f"Pry_Sirip{i}", (-.115 + .022 * i, -.1155, .062), (.008, .004, .048), HITAM, C, r, .001)
for i in range(3):
    cyl("Pry_Tombol", (-.06 + .035 * i, .02, .108), .009, .005, (MERAH, KARET, KARET)[i], C, (0, 0, 0), r, 20)

C = newcol("PROP_LayarProyektor")
r = empty("LAYAR_Root", (0, 0, 0), C)                           # lantai, gambar ke -Y, tinggi total 2,15 m
prop(r, "geser", 0, "samakan dengan HP_Root geser", 0, 6)
prop(r, "nyala", 1, "gambar proyektor")
box("Lyr_Kain", (0, 0, 1.42), (1.70, .008, 1.16), PUTIH, C, r, .002)
box("Lyr_Hitam", (0, -.005, 1.42), (1.62, .003, 1.08), HITAM, C, r, .001)
layar("Lyr_Gambar", (0, -.0075, 1.42), .5963, 1.06, r, C, r, 1.1)
cyl("Lyr_Tabung", (0, .01, 2.03), .034, 1.80, KARET, C, (0, R(90), 0), r, 32)
cyl("Lyr_Pemberat", (0, 0, .835), .016, 1.74, KARET, C, (0, R(90), 0), r, 24)
cyl("Lyr_Tiang", (0, .05, 1.10), .017, 1.95, LOGAM, C, (0, 0, 0), r, 24)
for i in range(3):
    a = R(90 + 120 * i)
    T.curve(f"Lyr_Kaki{i}", [(0, .05, .55), (.25 * math.cos(a), .05 + .25 * math.sin(a), .26), (.46 * math.cos(a), .05 + .46 * math.sin(a), .012)], .012, LOGAM, C, r)

# ---------- sumpit: root di pegangan, ujung ke -Y; bel digantung di SUMPIT_Ujung
C = newcol("PROP_Sumpit")
r = empty("SUMPIT_Root", (0, 0, 0), C)
prop(r, "jepit", 1, "1 menjepit, 0 terbuka")
SM = clayb("KA_SumpitMerah", (196, 34, 36), .4, .1)
SK = clayb("KA_SumpitKayu", (222, 176, 112), .6, .3)
for s in (-1, 1):
    q = empty(f"Sumpit_Poros{s}", (s * .012, .10, 0), C, r)
    drv(q, "rotation_euler", r, f"{s}*(0.16-0.135*jepit)", 2)
    for nm, y0, y1, r0, r1, m in (("Merah", .14, -.10, .0085, .0070, SM), ("Kayu", -.10, -.36, .0070, .0042, SK)):
        o = vas(f"Sumpit_{nm}{s}", (s * .012, y0, 0), [(0, 0), (r0, .001), (r1, y0 - y1 - .001), (0, y0 - y1)], m, C, q, 20)
        o.rotation_euler.x = R(90)
    tor(f"Sumpit_Cincin{s}", (s * .012, -.10, 0), .0072, .0018, clayb("KA_Emas", (244, 190, 58), .3, metal=.8), C, (R(90), 0, 0), q)
empty("SUMPIT_Ujung", (0, -.345, 0), C, r)
save("props/PROP_KecilAlat.blend")
