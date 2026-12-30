"""Properti baru -> assets/props/PROP_Siluman.blend. Root di (0,0,0), depan -Y."""
import sys, random
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib_siluman import *  # noqa
start(); random.seed(5)
HITAM, PUTIH, MERAH = clayb("SM_Hitam", (30, 28, 34), .5), clayb("SM_Putih", (250, 248, 242), .6, .12), clayb("SM_Merah", (208, 38, 36), .5)
HIJAU, KAYU, KUNING, LOGAM = clayb("SM_Hijau", (58, 140, 70), .5), clayb("SM_Kayu", (176, 118, 66), .7, .3), clayb("SM_Kuning", (248, 200, 70), .55), clayb("SM_Logam", (196, 200, 206), .3, .05, metal=.85)
BIRU, MIE_, KUAH = clayb("SM_Biru", (50, 104, 190), .55), clayb("SM_Mie", (236, 198, 104), .42, .1), clay("SM_Kuah", (132, 74, 26), .12)
KILAP = clay("SM_Kilap", (255, 255, 255), .1, emit=1.2)


def mata(n, x, y, z, r, C, par):
    sph(n + "_P", (x, y, z), (r, r * .55, r * 1.15), PUTIH, C, par, 24); sph(n + "_H", (x, y - r * .45, z - r * .1), (r * .5, r * .3, r * .6), HITAM, C, par, 20); sph(n + "_K", (x + r * .18, y - r * .72, z + r * .2), (r * .14, r * .08, r * .14), KILAP, C, par, 12)


# ---------- sepasang sandal jepit (panjang 0,24 m; perkecil saat dipakai siluman mini)
C = newcol("PROP_SandalMini"); r = empty("SANDAL_Root", (0, 0, 0), C)
for s, nm in ((-1, "L"), (1, "R")):
    P = []
    for i in range(48):
        a = math.tau * i / 48; y = -.12 * math.cos(a); w = .046 - .010 * math.cos(a + math.pi) * -1; P.append((s * .062 + w * math.copysign(abs(math.sin(a)) ** .62, math.sin(a)) * (1 - .12 * max(0, y / .12)), y))
    n = len(P)
    for nm2, z0, z1, m in (("Sol", 0, .012, PUTIH), ("Atas", .012, .020, HIJAU)):
        o = mesh(f"Sandal_{nm2}_{nm}", [(x, y, z) for z in (z0, z1) for x, y in P], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], m, C, smooth=False)
        b = o.modifiers.new("Bevel", "BEVEL"); b.width, b.segments = .003, 3; pas(o, r)
    for k in (-1, 1): curve(f"Sandal_Tali_{nm}{k}", [(s * .062, -.070, .018), (s * .062 + k * .020, -.040, .048), (s * .062 + k * .043, .025, .034), (s * .062 + k * .043, .045, .014)], .0065, KUNING, C, r)
    sph(f"Sandal_Jepit_{nm}", (s * .062, -.070, .024), (.008, .008, .010), KUNING, C, r, 16)

# ---------- penggaris yang takut kereta
C = newcol("PROP_PenggarisGemetar"); r = empty("PENGGARIS_Root", (0, 0, 0), C); prop(r, "gemetar", 0, "menggigil"); prop(r, "kaget", 0, "mulut menganga, alis naik")
B = empty("Pgr_Badan", (0, 0, 0), C, r); drv(B, "rotation_euler", r, "0.05*gemetar*sin(frame*2.3)", 1); drv(B, "location", r, "0.004*gemetar*sin(frame*3.1)", 0)
box("Pgr_Papan", (0, 0, .275), (.090, .016, .43), KUNING, C, B, .006)
for i in range(31):
    pj = .030 if i % 5 == 0 else .016; box("Pgr_Garis", (-.044 + pj / 2, -.0088, .075 + i * .0133), (pj, .001, .0022), HITAM, C, B, 0)
    if i % 5 == 0 and not 15 <= i <= 25: teks("Pgr_Angka", str(i), (.006, -.0092, .075 + i * .0133), .022, HITAM, C, B)
for s in (-1, 1):
    mata(f"Pgr_Mata{s}", .004 + s * .021, -.012, .365, .0165, C, B)
    a = box(f"Pgr_Alis{s}", (.004 + s * .021, -.016, .396), (.024, .004, .005), HITAM, C, B, .002, (0, R(s * 22), 0)); drv(a, "location", r, ".396+.010*kaget", 2)
    curve(f"Pgr_Lengan{s}", [(s * .044, 0, .28), (s * .085, -.01, .245), (s * .060, -.030, .305)], .0065, HITAM, C, B); sph(f"Pgr_Tangan{s}", (s * .060, -.030, .308), (.013, .013, .013), PUTIH, C, B, 16)
    cyl(f"Pgr_Kaki{s}", (s * .022, 0, .035), .0065, .07, HITAM, C, (0, 0, 0), B); sph(f"Pgr_Sepatu{s}", (s * .024, -.010, .010), (.018, .028, .011), MERAH, C, B, 20)
m = sph("Pgr_Mulut", (.004, -.0095, .325), (.013, .003, .005), HITAM, C, B, 20); drv(m, "scale", r, f"{m.scale.z}*(1+2.6*kaget)", 2)

# ---------- kereta mainan: jalan 0..1 = maju 1,2 m ke -X
C = newcol("PROP_KeretaMainan"); r = empty("KERETA_Root", (0, 0, 0), C); prop(r, "jalan", 0, "maju 1,2 m ke kiri")
B = empty("Krt_Badan", (0, 0, 0), C, r); drv(B, "location", r, "-1.2*jalan", 0)
def roda(x, y, q=.018):  # noqa: E302
    e = empty("Krt_Poros", (x, y, q), C, B); drv(e, "rotation_euler", r, f"{-1.2 / q:.2f}*jalan", 1)
    cyl("Krt_Roda", (x, y, q), q, .010, HITAM, C, (R(90), 0, 0), e); box("Krt_Jari", (x, y - .006 if y < 0 else y + .006, q), (q * 1.5, .002, .005), KUNING, C, e, 0)
box("Krt_Dasar", (0, 0, .030), (.150, .058, .014), HITAM, C, B, .004); cyl("Krt_Ketel", (-.022, 0, .062), .026, .095, MERAH, C, (0, R(90), 0), B, 40); box("Krt_Kabin", (.048, 0, .076), (.050, .060, .080), BIRU, C, B, .006)
box("Krt_Atap", (.048, 0, .120), (.066, .074, .010), KUNING, C, B, .004); [box("Krt_Jendela", (.048, y, .088), (.028, .003, .028), PUTIH, C, B, .001) for y in (-.0305, .0305)]
vas("Krt_Cerobong", (-.045, 0, .082), [(0, 0), (.009, 0), (.009, .028), (.016, .042), (0, .042)], HITAM, C, B); cyl("Krt_Muka", (-.071, 0, .062), .020, .004, KUNING, C, (0, R(90), 0), B)
[roda(x, y) for x in (-.048, 0, .048) for y in (-.032, .032)]
for k, mm in ((1, HIJAU), (2, KUNING)):
    x = .150 * k + .012; box(f"Krt_Gerbong{k}", (x, 0, .050), (.118, .056, .050), mm, C, B, .006); box(f"Krt_Sambung{k}", (x - .072, 0, .028), (.034, .010, .006), LOGAM, C, B, .001); [roda(x + dx, y, .015) for dx in (-.036, .036) for y in (-.030, .030)]

# ---------- mangkok ayam jago; isi 0 kosong, 1 mie ayam lengkap
C = newcol("PROP_Mangkok"); r = empty("MANGKOK_Root", (0, 0, 0), C); prop(r, "isi", 1, "1 = mie, kuah, topping; 0 = kosong")
LUAR = [(.036, .010), (.050, .016), (.072, .036), (.086, .060), (.092, .084)]
MK = gambar("SM_MangkokGambar", LIBR / "ketika-maneh-jadi-mie-ayam/assets/mie_ayam_tokoh/textures/mangkok_ayam_jago.png", rough=.25); SG, U = 32, 3
vs, fs, uv = [], [], []
for q in range(U):                                               # pola bunga + ayam (tanpa wajah) diulang tiga kali
    a0 = len(vs)
    for i, (rr, z) in enumerate(LUAR):
        for j in range(SG + 1): a = math.tau * (q + j / SG) / U - math.pi / 2; vs.append((rr * math.cos(a), rr * math.sin(a), z)); uv.append((.005 + .315 * j / SG, .06 + .92 * (z - .010) / .074))
    for i in range(len(LUAR) - 1): fs += [(a0 + i * (SG + 1) + j, a0 + i * (SG + 1) + j + 1, a0 + (i + 1) * (SG + 1) + j + 1, a0 + (i + 1) * (SG + 1) + j) for j in range(SG)]
pas(mesh("Mkk_Luar", vs, fs, MK, C, uvs=uv), r)
KR = clay("SM_Keramik", (240, 235, 222), .25); vas("Mkk_Dalam", (0, 0, 0), [(.092, .084), (.0935, .0865), (.090, .087), (.083, .062), (.068, .038), (.045, .020), (0, .017)], KR, C, r, 72); vas("Mkk_Kaki", (0, 0, 0), [(0, .003), (.030, .003), (.031, 0), (.037, 0), (.037, .011), (0, .011)], KR, C, r, 48)
I = [cyl("Mkk_Kuah", (0, 0, .062), .081, .004, KUAH, C, (0, 0, 0), r, 48)]
G = []
for i in range(34):
    a, q = random.uniform(0, 6.28), random.uniform(.012, .052); G.append(([(q * math.cos(a + t * .5) + .012 * math.cos(a * 3 + t), q * math.sin(a + t * .5) + .012 * math.sin(a * 2 + t), .066 + .014 * math.sin(t * .8 + a) * (1 - q * 8) + .012 * (1 - q / .06)) for t in range(9)], .0034, .0034))
o, *_ = tabung("Mkk_Mie", G, MIE_, C); I.append(pas(o, r)); KC = clayb("SM_AyamKecap", (112, 56, 26), .35, .3)
for i in range(9): I.append(box("Mkk_Ayam", (-.022 + random.uniform(-.018, .018), -.012 + random.uniform(-.016, .016), .088 + random.uniform(0, .008)), (.014, .012, .010), KC, C, r, .003, (random.random(), random.random(), random.random())))
for i in range(4): I.append(bulu("Mkk_Sawi", (.030, .010 + .008 * i, .080), .050, .013, HIJAU, C, r, (R(-62), 0, R(-70 + 26 * i)), .3))
I.append(sph("Mkk_Bakso", (.012, -.044, .082), (.015, .015, .014), clayb("SM_Bakso", (150, 122, 104), .6), C, r, 24))
for o in I: show_if(o, r, "isi>0.5")

# ---------- botol sambal
C = newcol("PROP_BotolSambal"); r = empty("SAMBAL_Root", (0, 0, 0), C)
vas("Sbl_Botol", (0, 0, 0), [(0, 0), (.030, 0), (.034, .004), (.034, .105), (.030, .124), (.018, .138), (.016, .144), (0, .144)], MERAH, C, r, 56); vas("Sbl_Tutup", (0, 0, .143), [(0, 0), (.019, 0), (.019, .014), (.008, .024), (.004, .056), (0, .057)], HIJAU, C, r, 40)
P = [(math.tau * (i / 24 - .5) * .36 - math.pi / 2) for i in range(25)]
pas(mesh("Sbl_Label", [(.0348 * math.cos(a), .0348 * math.sin(a), z) for z in (.030, .092) for a in P], [(i, i + 1, i + 26, i + 25) for i in range(24)], PUTIH, C), r)
teks("Sbl_Teks", "SAMBAL", (0, -.0362, .073), .0125, MERAH, C, r); curve("Sbl_Cabe", [(-.014, -.0365, .052), (-.002, -.0380, .042), (.014, -.0365, .050)], .0042, MERAH, C, r); curve("Sbl_Tangkai", [(-.014, -.0365, .052), (-.018, -.0365, .058)], .0018, HIJAU, C, r)

# ---------- nota pesanan dan pulpen
C = newcol("PROP_NotaPesanan"); r = empty("NOTA_Root", (0, 0, 0), C)
box("Nota_Alas", (0, .004, .075), (.105, .006, .150), BIRU, C, r, .003); [box("Nota_Kertas", (0, -.0005 - .0012 * i, .072), (.098, .001, .138), PUTIH, C, r, 0, (0, R(.5 * i), 0)) for i in range(4)]
[tor("Nota_Spiral", (-.040 + .0133 * i, 0, .148), .0062, .0012, LOGAM, C, (0, R(90), 0), r) for i in range(7)]
teks("Nota_Judul", "PESANAN", (0, -.0052, .124), .0165, MERAH, C, r)
for i, s in enumerate(("1 mie ayam", "tanpa sawi", "sambel: ...?")): teks("Nota_Baris", s, (-.040, -.0052, .098 - .024 * i), .0145, HITAM, C, r, rata="LEFT"); box("Nota_Garis", (0, -.0050, .088 - .024 * i), (.084, .0004, .0008), BIRU, C, r, 0)
e = empty("NOTA_Pulpen", (.075, -.010, .05), C, r); cyl("Nota_PulpenBadan", (.075, -.010, .075), .0048, .10, HIJAU, C, (0, 0, 0), e); vas("Nota_PulpenUjung", (.075, -.010, .008), [(0, 0), (.0012, .001), (.0048, .017), (0, .017)], LOGAM, C, e); cyl("Nota_PulpenKlik", (.075, -.010, .129), .0024, .010, LOGAM, C, (0, 0, 0), e); e.rotation_euler = (R(-14), R(24), 0)

# ---------- struk: keluar dari root, menjuntai 1,05 m, lalu mengalir di lantai ke depan
C = newcol("PROP_StrukPanjang"); r = empty("STRUK_Root", (0, 0, 0), C); prop(r, "panjang", 1, "0 belum keluar, 1 keluar 1,65 m; lantai 1,05 m di bawah root")
L, N, LB, K, TG = 1.65, 160, .16, 24, 1.05
def jalur(s):  # noqa: E302
    """titik di jarak s dari root: jatuh, melengkung (jari-jari .10), lalu bergelombang di lantai."""
    q, lur = .10, TG - .10
    if s <= lur: return (0, -.012 * math.sin(s * 7), -s)
    a = (s - lur) / q
    if a <= math.pi / 2: return (0, -q + q * math.cos(a), -lur - q * math.sin(a) + .003)
    t = s - lur - q * math.pi / 2; return (0, -q - t, -TG + .003 + .022 * math.sin(t * 13) ** 2)
def bentuk(p): return [(x * LB / 2, *jalur(max(0, L * p - L * (1 - i / N)))[1:]) for i in range(N + 1) for x in (-1, 1)]  # noqa: E302,E704
o = mesh("Struk_Kertas", bentuk(0), [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(N)], gambar("SM_Struk", TEX / "struk.png", .12, .8), C, uvs=[(x, 1 - i / N) for i in range(N + 1) for x in (0, 1)]); pas(o, r)
# baris i = 0 (atas struk) paling dekat root
def bentuk(p): return [(x * LB / 2, *jalur(max(0, L * p - L * (1 - i / N)))[1:]) for i in range(N + 1) for x in (-1, 1)]  # noqa: E302,E704,F811
o.shape_key_add(name="Basis")
for k in range(1, K + 1):
    sk = o.shape_key_add(name=f"P{k:02d}"); [setattr(sk.data[j], "co", q) for j, q in enumerate(bentuk(k / K))]; drv(sk, "value", r, f"max(0,1-abs(panjang*{K}-{k}))")

# ---------- papan posko
C = newcol("PROP_PapanPosko"); r = empty("PAPAN_Root", (0, 0, 0), C)
for s in (-1, 1): box(f"Ppn_Tiang{s}", (s * .34, .02, .62), (.055, .045, 1.24), KAYU, C, r, .008)
box("Ppn_Bingkai", (0, 0, 1.00), (.92, .030, .44), KAYU, C, r, .012); box("Ppn_Muka", (0, -.014, 1.00), (.85, .012, .37), PUTIH, C, r, .006)
teks("Ppn_Teks", "POSKO KKN", (0, -.0215, 1.055), .135, BIRU, C, r); teks("Ppn_Desa", "Desa Sukamie", (0, -.0215, .915), .075, HITAM, C, r); [cyl("Ppn_Paku", (x, -.021, z), .009, .006, LOGAM, C, (R(90), 0, 0), r) for x in (-.40, .40) for z in (.84, 1.16)]

# ---------- HP: video + lapisan keranjang (0 = tidak ada, 1..4 = 1, 10, 20, 40 mangkok)
muat(ALAT0, "PROP_HP"); r = bpy.data.objects["HP_Root"]; prop(r, "keranjang", 0, "0 video biasa; 1..4 = 1, 10, 20, 40 mangkok", 0, 4)
m = bpy.data.objects["HP_Layar"].data.materials[0]; nt = m.node_tree; tx = next(n for n in nt.nodes if n.type == "TEX_IMAGE"); tx.image = bpy.data.images.load(str(TEX / "video_tiktok.png")); N_, L_ = nt.nodes.new, nt.links.new
uv, mp, t2, mx, kali = N_("ShaderNodeUVMap"), N_("ShaderNodeMapping"), N_("ShaderNodeTexImage"), N_("ShaderNodeMix"), N_("ShaderNodeMath")
uv.uv_map, mx.data_type, kali.operation, mp.inputs["Scale"].default_value = "UVMap", "RGBA", "MULTIPLY", (1, .25, 1); t2.image = bpy.data.images.load(str(TEX / "keranjang.png"))
drv(mp.inputs["Location"], "default_value", r, "1-0.25*max(1,min(4,floor(keranjang+0.5)))", 1); drv(kali.inputs[1], "default_value", r, "1 if keranjang>0.5 else 0")
tuju = [l.to_socket for l in tx.outputs[0].links]; L_(uv.outputs[0], mp.inputs[0]); L_(mp.outputs[0], t2.inputs[0]); L_(t2.outputs[1], kali.inputs[0]); L_(kali.outputs[0], mx.inputs[0]); L_(tx.outputs[0], mx.inputs[6]); L_(t2.outputs[0], mx.inputs[7]); [L_(mx.outputs[2], s) for s in tuju]
# ---------- garam: mangkok kecil + butiran terlempar ke -Y (tabur = detik sejak lepas, 0..0,8; root butiran di titik lepas)
C = newcol("PROP_Garam"); r = empty("GARAM_Root", (0, 0, 0), C); GR = clay("SM_Garam", (255, 255, 255), .45, emit=.15)
vas("Grm_Mangkok", (0, 0, 0), [(0, 0), (.028, 0), (.030, .004), (.050, .030), (.056, .046), (.053, .047), (.046, .030), (0, .026)], BIRU, C, r, 56); sph("Grm_Gundukan", (0, 0, .034), (.047, .047, .026), GR, C, r, 32)
C = newcol("PROP_GaramTabur"); r = empty("TABUR_Root", (0, 0, 0), C); prop(r, "tabur", 0, "detik sejak garam lepas, 0..0,8"); vs, fs, V0 = [], [], []
for i in range(420):
    a, e, sp, q = random.gauss(0, .30), random.gauss(.28, .20), random.uniform(1.1, 2.5), random.uniform(.0016, .0036); v = V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * sp; o_ = V([random.gauss(0, .012) for _ in range(3)]); k = len(vs)
    vs += [o_ + V(d) * q for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]; V0 += [v] * 6; fs += [tuple(k + j for j in f) for f in ((0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5))]
o = pas(mesh("Grm_Butir", vs, fs, GR, C, smooth=False), r); o.shape_key_add(name="Basis"); show_if(o, r, "tabur>0.001")
for nm, ex, geser in (("Lempar", "tabur", lambda v: v), ("Jatuh", "tabur*tabur", lambda v: V((0, 0, -4.9)))):
    sk = o.shape_key_add(name=nm); drv(sk, "value", r, ex)
    for x, v in zip(sk.data, V0): x.co = x.co + geser(v)
save(PROPS)
