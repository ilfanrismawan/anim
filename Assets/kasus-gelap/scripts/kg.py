"""Alat bersama library kasus gelap: tokoh, properti umum, perabot, ruang, sedan. Dipakai kasus_*.py lewat build.py.
Muka semua properti/kendaraan/tokoh ke -Y, origin di alas, satuan meter. Kamera set menghadap +Y."""
import math, pathlib, random, sys
import bpy
from mathutils import Vector
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import db_clay as C, bt_props as P, bt_sets as BS, da_props as DA, tl_props as TP, tl_sets as TS, ds_sets as DS  # noqa: E402,E401
import build_characters_fb as BC  # noqa: E402
R, V = math.radians, P.V
M, SF, G, E, IMG, batang = P.M, P.SF, P.G, P.E, P.IMG, DA.batang
logam, hitam, kertas, kayu, abu, kuningan = P.logam, P.hitam, P.kertas, P.kayu, P.abu, DA.kuningan
B, anchor, dinding, boks, tembok, bata, grid = BS.B, BS.anchor, BS.dinding, TS.boks, TS.tembok, TP.bata, DS.grid
_simpan = C.save_blend


def simpan_pack(path):
    """Semua gambar dikemas ke dalam .blend supaya file bisa dipindah/di-append tanpa putus."""
    for im in bpy.data.images:
        if im.source == "FILE" and im.filepath and not im.packed_file: im.pack()
    _simpan(path)


C.save_blend = simpan_pack
def bersih(): C.clear_scene(); BC.C._MAT_CACHE.clear(); C.world((.05, .055, .065))
def W(r, g, b, rough=.6): return M(f"W{round(r * 100):02}{round(g * 100):02}{round(b * 100):02}", (r, g, b), rough)
def kain(r, g, b): return SF(f"Kain{round(r * 100):02}{round(g * 100):02}{round(b * 100):02}", (r, g, b), "fabric", .92)
def putih(): return M("PutihDop", (.74, .73, .70), .55)
def kaca():
    m = G("KacaBening", (.55, .62, .68), .05); m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .14; C.set_blended(m); return m
def mulai(n, dunia): C.clear_scene(); C.world(dunia); return C.new_col(f"SET_{n}"), C.new_col(f"LGT_{n}")
def cam(n, loc, tgt, lens=24, preset="utama", dunia=None): BS.cam(n, loc, tgt, lens, preset, dunia)
def simpan(n): BS.simpan(n)
def taruh(c, fn, nama, loc, rz=0, s=1): r = P.pasang(fn, nama, c, loc, rz); r.scale = (s,) * 3; return r


# ------------------------------------------------------------ tokoh
ph = lambda skin, shirt, pants, hair, shoe, **k: dict(skin=skin, shirt=shirt, pants=pants, hair=hair, shoe=shoe, **k)
GELAP = dict(skin=(.017, .019, .024), shirt=(.026, .030, .038), pants=(.014, .016, .020), hair=(.010, .011, .014), shoe=(.010, .011, .014))
SAWO, KUNING, TERANG, GELAPK = (.58, .37, .25), (.78, .56, .41), (.83, .63, .52), (.40, .25, .17)
O = lambda q, n: bpy.data.objects[f"{q}_{n}"]
MUKA = ("Eye", "Brow", "Mouth", "Blush", "Teeth", "Tongue", "Pupil", "Sweat", "Moustache")


def tokoh(q, i, warna, hair="neat", detail="collar", muka=True, rambut=None, **k):
    """q = awalan objek, i = urutan (jarak 3 m). muka=False -> tanpa fitur wajah (pelaku)."""
    s = dict(warna, col=f"CHR_{q.title()}", hair_style=hair, detail=detail, long_sleeves=k.pop("lengan", True), **k); r = BC.build_character(q, s); r.location.x = i * 3; c = bpy.data.collections[s["col"]]
    if muka: BC.set_expression(q, "neutral")
    else:
        for o in list(c.objects):
            if "expr" in o or any(z in o.name for z in MUKA): bpy.data.objects.remove(o)
        r["tanpa_wajah"] = True
    if rambut: panjang(q, c, *rambut)
    return c


def siluet(q, i, hair="neat", detail="polos", rambut=None, **k):
    c = tokoh(q, i, GELAP, hair, detail, False, rambut, **k); kr = C.make_clay_mat("KG_KerahSiluet", (.020, .023, .030), .8, 0)
    for o in c.objects:
        if o.type == "MESH" and any(z in o.name for z in ("Collar", "Button")): o.data.materials[0] = kr
    return c


def polos(q, i, warna, hair="neat", detail="collar", rambut=None, **k): return tokoh(q, i, warna, hair, detail, False, rambut, **k)
def tg(o, q, fx=None):
    BC.tag(o, q, fx=fx); o.hide_render = o.hide_viewport = False; return o   # fx menyala; matikan lewat BC.set_fx(q, fx, False)


def panjang(q, c, z0=-.10, warna=None):
    """Rambut panjang/bob: cangkang di belakang kepala sampai z0 (lokal kepala)."""
    m = C.make_clay_mat(f"KG_Rambut_{q}", warna, .58, 0, .05) if warna else bpy.data.materials[f"Clay_Hair_{q}"]; h = O(q, "Head"); zc = (z0 + .44) / 2
    tg(C.shell_from_ellipsoid(f"{q}_RambutPanjang", (0, .035, zc + .02), (.232, .205, (.46 - z0) / 2 + .02), lambda x, y, z: z > z0 and y > (.005 if z < .30 else -.02), .016, m, h, c), q)


def dasi(q, c, warna): tg(C.mesh(f"{q}_Dasi", [(-.018, -.128, .365), (.018, -.128, .365), (.030, -.152, .20), (0, -.150, .15), (-.030, -.152, .20)], [(0, 1, 2, 3, 4)], W(*warna), c, O(q, "Spine")), q).modifiers.new("S", "SOLIDIFY").thickness = .010


def jas(q, c, m, bawah=-.34, buka=.055):
    """Jas/jubah luar terbuka di depan (jas dokter, jaket panjang)."""
    p = [(.10, .395), (.165, .36), (.203, .27), (.206, .16), (.203, .06), (.215, -.10), (.232, bawah)]; n = 40; vs = []
    for rr, z in p:
        a0 = math.asin(min(.9, buka / rr))
        for i in range(n + 1): a = -math.pi / 2 + a0 + (math.tau - 2 * a0) * i / n; vs.append((rr * math.cos(a), rr * .78 * math.sin(a), z))
    o = C.mesh(f"{q}_Jas", vs, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(len(p) - 1) for i in range(n)], m, c, O(q, "Spine"), smooth=True); s = o.modifiers.new("S", "SOLIDIFY"); s.thickness = .014; C.add_subsurf(o, 1); tg(o, q, "jas")


def celemek(q, c, m):
    s = O(q, "Spine"); tg(C.shell_from_ellipsoid(f"{q}_Celemek", (0, 0, .10), (.203, .155, .30), lambda x, y, z: y < -.045 and z < .33 and abs(x) < .15, .010, m, s, c), q, "celemek")
    for g in (-1, 1): tg(C.capsule(f"{q}_CelemekTali{g}", (g * .085, -.105, .355), (R(-35), 0, R(8 * g)), .011, .13, m, s, c), q, "celemek")


def kacamata(q, c, m=None):
    h = O(q, "Head"); m = m or hitam(); y = BC.head_surface_y(.08, .235, -.012)
    for g in (-1, 1): tg(C.torus(f"{q}_Kacamata{g}", (g * .078, y - .012, .235), V, .052, .0065, m, h, c), q, "kacamata"); tg(C.capsule(f"{q}_KacamataTangkai{g}", (g * .172, -.075, .240), V, .006, .15, m, h, c), q, "kacamata").rotation_euler.z = R(-22 * g)
    tg(C.capsule(f"{q}_KacamataJembatan", (0, y - .020, .240), (0, R(90), 0), .006, .05, m, h, c), q, "kacamata")


def rata(q): [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith(q + "_") and any(k in o.name for k in ("Parting", "Quiff"))]  # gumpalan rambut menembus topi


def topi(q, c, m, m2=None, pet=True):
    rata(q)
    h = O(q, "Head"); m2 = m2 or m; tg(C.shell_from_ellipsoid(f"{q}_Topi", (0, .004, .225), (.237, .218, .246), lambda x, y, z: z > .33, .012, m, h, c), q, "topi"); o = tg(C.torus(f"{q}_TopiPita", (0, .004, .334), (0, 0, 0), .218, .017, m2, h, c), q, "topi"); o.scale = (1, .92, 1.2)
    if pet: b = tg(C.cylinder(f"{q}_TopiLidah", (0, -.225, .325), (R(-14), 0, 0), .13, .016, m2, h, c, .005), q, "topi"); b.scale = (1, .7, 1)


def kupluk(q, c, m):
    rata(q)
    h = O(q, "Head"); tg(C.shell_from_ellipsoid(f"{q}_Kupluk", (0, .010, .235), (.238, .222, .265), lambda x, y, z: z > .305, .016, m, h, c), q, "topi"); o = tg(C.torus(f"{q}_KuplukLipat", (0, .010, .318), (0, 0, 0), .222, .026, m, h, c), q, "topi"); o.scale = (1, .94, 1.25)


def pasang_tangan(q, c, sisi="R"): a = C.empty(f"ANCHOR_{q}_Tangan{sisi}", (0, -.055, -.245), O(q, f"Elbow_{sisi}"), c, .05); return a


# ------------------------------------------------------------ properti umum
def lembar(c, r, n, w, h, img, loc=(0, 0, .003), rot=(0, 0, 0), lengkung=.004): return C.sheet(n, w, h, IMG(n, img), c, r, loc, rot, z=lambda u, v: lengkung * math.sin(u * 3.1) * v)
def layar(c, r, n, w, h, img, loc, rot=V, e=1.3): return C.sheet(n, w, h, IMG(n, img, e), c, r, loc, rot, n=2)


def hp(c, r, img, n="HP", warna=(.025, .025, .03)):
    C.rbox(f"{n}_Badan", (0, 0, .078), (.076, .0085, .156), W(*warna, .4), c, r, .0085); layar(c, r, f"{n}_Layar", .070, .140, img, (0, -.0046, .078), e=1.4); C.rbox(f"{n}_Kamera", (-.020, .0055, .135), (.026, .004, .030), abu(), c, r, .004)


def laptop(c, r, img, n="Laptop"):
    m = W(.20, .21, .23, .4); C.rbox(f"{n}_Alas", (0, 0, .010), (.34, .24, .018), m, c, r, .007); C.box(f"{n}_Papan", (0, .025, .0195), (.30, .115, .002), hitam(), c, r, 0); t = W(.10, .105, .12)
    [C.rbox(f"{n}_Tuts{j}{i}", (-.138 + i * .0212, -.020 + j * .0215, .0215), (.018, .018, .004), t, c, r, .002, segs=1) for j in range(5) for i in range(14)]; C.rbox(f"{n}_Sentuh", (0, -.078, .0198), (.10, .06, .0015), W(.15, .155, .17), c, r, .0006)
    p = C.empty(f"{n}_Tutup_Pivot", (0, .118, .020), r, c, .04); p.rotation_euler.x = R(-14); C.rbox(f"{n}_Tutup", (0, .004, .115), (.34, .010, .23), m, c, p, .005); layar(c, p, f"{n}_Layar", .315, .197, img, (0, -.0018, .118))


def bingkai(c, r, img, w, h, n="Bingkai", m=None):
    m = m or kayu(); layar(c, r, f"{n}_Gambar", w, h, img, (0, -.004, h / 2 + .02), e=0)
    for s in (-1, 1): C.rbox(f"{n}_Sisi{s}", (s * (w / 2 + .010), 0, h / 2 + .02), (.028, .026, h + .048), m, c, r, .006); C.rbox(f"{n}_Datar{s}", (0, 0, h / 2 + .02 + s * (h / 2 + .010)), (w + .02, .026, .028), m, c, r, .006)
    C.box(f"{n}_Belakang", (0, .006, h / 2 + .02), (w + .01, .008, h + .01), W(.20, .16, .12), c, r, 0)


def buku_terbuka(c, r, img, n="Buku", w=.42, h=.29, sampul=(.12, .20, .34)):
    C.rbox(f"{n}_Sampul", (0, 0, .003), (w + .012, h + .012, .006), W(*sampul), c, r, .002); C.box(f"{n}_Tebal", (0, 0, .010), (w * .985, h * .985, .010), kertas(), c, r, .001); C.sheet(f"{n}_Halaman", w, h, IMG(n, img), c, r, (0, 0, .0165), z=lambda u, v: .012 * abs(math.sin(u * math.tau)) ** .6 * (1 if .02 < u < .98 else 0))


def gembok(c, par, n, loc, s=1.0):
    g = C.empty(f"{n}_Pivot", loc, par, c, .03); g.scale = (s,) * 3; C.rbox(f"{n}_Badan", (0, 0, -.030), (.062, .024, .050), kuningan(), c, g, .007); C.torus(f"{n}_Cincin", (0, 0, 0), V, .020, .0055, logam(), g, c, 28, 8); C.cylinder(f"{n}_Lubang", (0, -.0125, -.028), V, .006, .002, hitam(), g, c, 0, 12); return g


def rantai(c, par, n, a, b, turun=.06, k=16):
    a, b = Vector(a), Vector(b)
    for i in range(k): t = (i + .5) / k; p = a.lerp(b, t) - Vector((0, 0, turun * 4 * t * (1 - t))); o = C.torus(f"{n}{i}", p, (0, 0, 0), (b - a).length / k * .58, .0048, logam(), par, c, 14, 6); d = (b - a).normalized(); o.rotation_euler = (R(90 if i % 2 else 15), 0, math.atan2(d.y, d.x)); o.scale = (1.15, .75, 1)


def gelas(c, r, n, isi=(.05, .02, .008), rad=.036, h=.095):
    C.lathe(f"{n}_Kaca", [(.001, .004), (rad * .8, .003), (rad * .86, .010), (rad, h), (rad * .94, h), (rad * .80, .014), (.001, .012)], kaca(), r, c, 40, subsurf=1); C.lathe(f"{n}_Isi", [(.001, .013), (rad * .78, .014), (rad * .89, h * .78), (.001, h * .78)], G(f"Isi{n}", isi, .08), r, c, 40, subsurf=0)


def piring(c, r, n, warna, rad=.13):
    C.lathe(n, [(.001, .006), (rad * .55, .006), (rad * .60, .004), (rad * .72, .008), (rad, .022), (rad * 1.01, .025), (rad * .99, .027), (rad * .70, .014), (.001, .012)], W(*warna, .25), r, c, 56, subsurf=1)


# ------------------------------------------------------------ perabot
def meja(c, n, loc, w, d, h=.75, rz=0, m=None, bulat=False, taplak=None):
    r = C.empty(n, loc, None, c, .1); r.rotation_euler.z = R(rz); m = m or kayu()
    if bulat: C.cylinder(f"{n}_Atas", (0, 0, h - .02), (0, 0, 0), w / 2, .04, m, r, c, .008, 64); C.cylinder(f"{n}_Tiang", (0, 0, h / 2), (0, 0, 0), .045, h - .05, m, r, c); C.cylinder(f"{n}_Alas", (0, 0, .02), (0, 0, 0), w * .28, .04, m, r, c, .012)
    else:
        C.rbox(f"{n}_Atas", (0, 0, h - .02), (w, d, .04), m, c, r, .012); C.rbox(f"{n}_Rangka", (0, 0, h - .075), (w - .12, d - .12, .07), m, c, r, .006)
        [C.rbox(f"{n}_Kaki{a}{b}", (a * (w / 2 - .07), b * (d / 2 - .07), h / 2 - .02), (.06, .06, h - .04), m, c, r, .010) for a in (-1, 1) for b in (-1, 1)]
    if taplak: C.rbox(f"{n}_Taplak", (0, 0, h + .003), (w * .42, d + .10, .006), taplak, c, r, .002); [C.rbox(f"{n}_TaplakJuntai{s}", (0, s * (d / 2 + .05), h - .075), (w * .42, .006, .15), taplak, c, r, .002) for s in (-1, 1)]
    return r


def kursi(c, n, loc, rz=0, m=None, bantal=None, plastik=False):
    """Kursi kayu/plastik; orang duduk menghadap -Y lokal."""
    r = C.empty(n, loc, None, c, .1); r.rotation_euler.z = R(rz); m = m or kayu(); C.rbox(f"{n}_Alas", (0, 0, .44), (.43, .42, .035), m, c, r, .014)
    for a in (-1, 1): batang(f"{n}_KakiD{a}", (a * .18, -.17, .43), (a * .20, -.20, 0), .018, m, c, r); batang(f"{n}_KakiB{a}", (a * .18, .18, 0), (a * .18, .23, .92), .019, m, c, r)
    if plastik: C.rbox(f"{n}_Sandar", (0, .215, .70), (.40, .025, .42), m, c, r, .012)
    else: [C.rbox(f"{n}_Bilah{i}", (0, .210 + i * .008, .60 + i * .13), (.37, .020, .055), m, c, r, .008) for i in range(3)]
    if bantal: C.rbox(f"{n}_Bantal", (0, -.01, .475), (.38, .37, .045), bantal, c, r, .02)
    return r


def sofa(c, n, loc, w=.95, rz=0, m=None):
    r = C.empty(n, loc, None, c, .1); r.rotation_euler.z = R(rz); m = m or kain(.34, .22, .16); C.rbox(f"{n}_Bawah", (0, 0, .22), (w, .82, .30), m, c, r, .06); C.rbox(f"{n}_Dudukan", (0, -.05, .42), (w - .28, .68, .17), m, c, r, .07); C.rbox(f"{n}_Sandar", (0, .33, .68), (w - .10, .22, .74), m, c, r, .10, (R(-8), 0, 0))
    for s in (-1, 1): C.rbox(f"{n}_Lengan{s}", (s * (w / 2 - .08), -.04, .44), (.18, .80, .40), m, c, r, .08); [C.cylinder(f"{n}_Kaki{s}{y}", (s * (w / 2 - .1), y, .04), (0, 0, 0), .025, .08, kayu(), r, c) for y in (-.33, .33)]
    return r


def lemari(c, n, loc, w, d, h, rz=0, m=None, pintu=2, laci=0):
    r = C.empty(n, loc, None, c, .1); r.rotation_euler.z = R(rz); m = m or kayu(); m2 = SF("KayuMuka", (.40, .24, .12), "wood", .5) if m == kayu() else m; C.rbox(f"{n}_Badan", (0, 0, h / 2), (w, d, h), m, c, r, .010); hl = h * .30 if laci else 0
    for i in range(pintu): x = -w / 2 + (i + .5) * w / pintu; C.rbox(f"{n}_Pintu{i}", (x, -d / 2 - .008, (h - hl) / 2 + hl), (w / pintu - .02, .018, h - hl - .05), m2, c, r, .006); C.sphere(f"{n}_Tarik{i}", (x + (.5 - i % 2) * (w / pintu - .10) * (1 if pintu > 1 else .8), -d / 2 - .028, (h - hl) / 2 + hl), (.012,) * 3, kuningan(), r, c, 1)
    for i in range(laci): C.rbox(f"{n}_Laci{i}", (0, -d / 2 - .008, (i + .5) * hl / laci + .015), (w - .03, .018, hl / laci - .02), m2, c, r, .006); C.box(f"{n}_LaciTarik{i}", (0, -d / 2 - .024, (i + .5) * hl / laci + .015), (.12, .014, .014), kuningan(), c, r, .003)
    return r


def rak(c, n, loc, w, d, h, k, rz=0, m=None, isi=None, seed=1):
    """Rak terbuka; isi = daftar warna kotak/buku acak."""
    r = C.empty(n, loc, None, c, .1); r.rotation_euler.z = R(rz); m = m or kayu(); rnd = random.Random(seed); C.box(f"{n}_Belakang", (0, d / 2 - .008, h / 2), (w, .016, h), m, c, r, .002); [C.box(f"{n}_Sisi{s}", (s * w / 2, 0, h / 2), (.028, d, h), m, c, r, .004) for s in (-1, 1)]
    for j in range(k + 1): C.box(f"{n}_Papan{j}", (0, 0, .015 + j * (h - .03) / k), (w, d, .026), m, c, r, .003)
    if isi:
        for j in range(k):
            x = -w / 2 + .03; hh = (h - .03) / k
            while x < w / 2 - .09:
                b, t = rnd.uniform(.03, .07), rnd.uniform(.55, .84) * hh
                if rnd.random() < .86: C.rbox(f"{n}_Isi{j}_{x:.2f}", (x + b / 2, -.01, .030 + j * hh + t / 2), (b - .003, d * .72, t), W(*rnd.choice(isi)), c, r, .005, segs=2)
                x += b
    return r


def kasur(c, n, loc, rz=0, sprei=None, w=.95, h=.12, z=0, bantal=True):
    r = C.empty(n, loc, None, c, .1); r.rotation_euler.z = R(rz); sprei = sprei or kain(.42, .44, .48)
    if z: C.rbox(f"{n}_Rangka", (0, 0, z / 2 + .05), (w + .06, 2.04, .12), kayu(), c, r, .015); C.rbox(f"{n}_Kepala", (0, 1.02, z / 2 + .30), (w + .06, .05, .75), kayu(), c, r, .02); [C.box(f"{n}_Kaki{a}{b}", (a * w / 2.2, b * .95, z / 4), (.07, .07, z / 2 + .02), kayu(), c, r) for a in (-1, 1) for b in (-1, 1)]
    z0 = z / 2 + .11 if z else 0; C.rbox(f"{n}_Kasur", (0, 0, z0 + h / 2), (w, 1.95, h), putih(), c, r, .04); C.rbox(f"{n}_Selimut", (0, -.28, z0 + h + .012), (w + .04, 1.32, .055), sprei, c, r, .026)
    if bantal: C.rbox(f"{n}_Bantal", (0, .74, z0 + h + .04), (w * .62, .36, .11), putih(), c, r, .05)
    return r


def lampu_gantung(c, l, n, loc, warna=(1, .78, .48), e=30, kap=None, preset="utama", pj=.5):
    r = C.empty(f"{n}_Pivot", (loc[0], loc[1], loc[2] + pj), None, c, .05); batang(f"{n}_Kabel", (0, 0, 0), (0, 0, -pj + .10), .005, hitam(), c, r, 8); C.lathe(f"{n}_Kap", [(.03, -pj + .13), (.06, -pj + .11), (.17, -pj)], kap or W(.16, .20, .19, .4), r, c, 40, thickness=.006, subsurf=1); C.sphere(f"{n}_Bohlam", (0, 0, -pj + .02), (.038,) * 3, E("BohlamGantung", (1, .80, .52), 9), r, c, 1).visible_shadow = False
    C.light(f"{n}_Cahaya", "POINT", (loc[0], loc[1], loc[2] - .08), (0, 0, 0), e, warna, l, preset=preset)


def neon(c, l, n, loc, rz=0, warna=(.80, .94, 1), e=26, preset="utama", w=1.2):
    r = C.empty(f"{n}_Root", loc, None, c, .05); r.rotation_euler.z = R(rz); C.rbox(f"{n}_Rumah", (0, 0, .02), (w, .14, .05), putih(), c, r, .012); C.cylinder(f"{n}_Tabung", (0, 0, -.022), (0, R(90), 0), .018, w - .08, E("TabungNeon", warna, 7), r, c, 0, 16).visible_shadow = False
    C.light(f"{n}_Cahaya", "AREA", (loc[0], loc[1], loc[2] - .06), (loc[0], loc[1], 0), e, warna, l, w * .8, preset=preset)


def ruang(c, w, d, h, wm, tm, lm, belakang=(), kiri=(), kanan=(), plafon=None):
    """Ruang x -w/2..w/2, y 0..d, depan terbuka untuk kamera. Mengembalikan akar tiga dinding (muka lokal -Y)."""
    B("Lantai", (0, d / 2 - .6, -.03), (w + .4, d + 1.6, .06), lm, c, 0)
    if plafon is not False: B("Plafon", (0, d / 2, h + .02), (w + .3, d + .3, .04), plafon or SF("Plafon", (.38, .37, .33), "plaster", .95), c, 0)
    return dinding(c, "Belakang", (-w / 2, d), (w / 2, d), h, wm, tm, list(belakang)), dinding(c, "Kiri", (-w / 2, 0), (-w / 2, d), h, wm, tm, list(kiri)), dinding(c, "Kanan", (w / 2, d), (w / 2, 0), h, wm, tm, list(kanan))


def jendela(c, par, n, l, nyala=False, tirai=None, warna=None, e=.8):
    """Jendela kusen kayu di lubang l=(u0,u1,z0,z1) pada akar dinding."""
    x0, x1, z0, z1 = l; w, h, x, z = x1 - x0, z1 - z0, (x0 + x1) / 2, (z0 + z1) / 2; k = kayu() if tirai != "putih" else putih(); C.box(f"{n}_Langit", (x, .12, z), (w, .01, h), E(f"Langit_{n}", warna or ((1, .72, .40) if nyala else (.10, .16, .30)), e), c, par, 0)
    for s in (-1, 1): C.box(f"{n}_Sisi{s}", (x + s * (w / 2 - .025), .03, z), (.05, .12, h), k, c, par); C.box(f"{n}_Datar{s}", (x, .03, z + s * (h / 2 - .025)), (w, .12, .05), k, c, par)
    C.box(f"{n}_Tegak", (x, .05, z), (.035, .05, h), k, c, par); C.box(f"{n}_Tengah", (x, .05, z), (w, .05, .035), k, c, par); C.box(f"{n}_Ambang", (x, -.04, z0 - .02), (w + .16, .16, .04), k, c, par)
    if tirai and tirai != "putih":
        batang(f"{n}_Rel", (x0 - .12, -.05, z1 + .08), (x1 + .12, -.05, z1 + .08), .012, kuningan(), c, par)
        for s in (-1, 1): b = w * .34; vs = [(x + s * (w / 2 + .08 - b * i / 14), -.055 + .020 * math.sin(i * 1.7), zz) for zz in (z0 - .25, z1 + .08) for i in range(15)]; C.mesh(f"{n}_Tirai{s}", vs, [(i, i + 1, i + 16, i + 15) for i in range(14)], tirai, c, par, smooth=True).modifiers.new("S", "SOLIDIFY").thickness = .008


def pintu(c, par, n, l, warna=(.24, .13, .07), buka=0, panel=True, m=None):
    x0, x1, z0, z1 = l; w, h = x1 - x0, z1 - z0; m = m or SF(f"Daun{n}", warna, "wood", .5); k = W(*[v * .7 for v in warna]); p = C.empty(f"{n}_Pivot", (x0 + .04, .04, z0), par, c, .08); p.rotation_euler.z = R(buka); C.rbox(f"{n}_Daun", (w / 2 - .04, 0, h / 2), (w - .09, .045, h - .04), m, c, p, .008)
    if panel: [C.rbox(f"{n}_Panel{z}{s}", (w / 2 - .04 + s * (w - .1) * .22, -.024, z * h), ((w - .1) * .34, .016, hh * h), m, c, p, .006) for z, hh in ((.24, .30), (.68, .42)) for s in (-1, 1)]
    C.sphere(f"{n}_Kenop", (w - .15, -.055, .98), (.028,) * 3, kuningan(), p, c, 1); C.cylinder(f"{n}_KenopAlas", (w - .15, -.028, .98), V, .034, .010, kuningan(), p, c)
    for s in (0, 1): C.box(f"{n}_Kusen{s}", (x0 + s * w, .02, z0 + h / 2), (.09, .16, h), k, c, par, .008)
    C.box(f"{n}_KusenAtas", ((x0 + x1) / 2, .02, z1), (w + .09, .16, .09), k, c, par, .008); return p


# ------------------------------------------------------------ luar ruang
def tanah(c, n, warna, w=40, d=40, y=10, h=None, langkah=.5, jejak=None, warna2=None):
    m = DS.node_tanah(f"KG_Tanah_{n}", warna, warna2 or warna, jejak); return grid(f"Tanah_{n}", -w / 2, w / 2, y - d / 2, y + d / 2, langkah, h or (lambda x, yy: 0), m, c)


def aspal(): return SF("Aspal", (.055, .057, .062), "plaster", .92)
def beton(): return SF("Beton", (.34, .33, .30), "plaster", .9)


def pohon(c, n, x, y, s=1.0, warna=(.07, .12, .05), z=0, seed=1, gundul=False):
    rnd = random.Random(seed); bt = W(.13, .085, .055, .9); C.cone(f"{n}_Batang", (x, y, z + s * 1.0), (0, 0, 0), .15 * s, .08 * s, 2.0 * s, bt, None, c, 14)
    if gundul:
        for k in range(9): a, zz = k * 2.4, z + s * (1.2 + k * .14); q = Vector((x, y, zz)); u = q + Vector((math.cos(a), math.sin(a), .9)) * s * rnd.uniform(.5, .85); batang(f"{n}_Cabang{k}", q, u, .030 * s, bt, c, None, 7); batang(f"{n}_Ranting{k}", q.lerp(u, .6), u + Vector((math.cos(a + 1), math.sin(a + 1), .5)) * s * .35, .014 * s, bt, c, None, 6)
        return
    for k in range(7): a = k * 1.05; q = rnd.uniform(.62, .92) * s; C.sphere(f"{n}_Daun{k}", (x + .6 * s * math.cos(a) * (k > 0), y + .6 * s * math.sin(a) * (k > 0), z + s * (2.3 + rnd.uniform(-.25, .5))), (q, q, q * .85), W(*[v * rnd.choice((.8, 1, 1.25)) for v in warna], .9), None, c, 1, segs=12, rings=8)


def cemara(c, n, x, y, s=1.0, z=0, salju=False):
    C.cylinder(f"{n}_Batang", (x, y, z + .3 * s), (0, 0, 0), .10 * s, .8 * s, W(.13, .085, .055, .9), None, c, 0, 10)
    for k in range(4): C.cone(f"{n}_Daun{k}", (x, y, z + s * (.95 + k * .62)), (0, 0, k), s * (.95 - k * .20), .02, s * 1.0, W(.035, .085, .055, .9), None, c, 12); salju and C.cone(f"{n}_Salju{k}", (x, y, z + s * (1.13 + k * .62)), (0, 0, k), s * (.66 - k * .14), .02, s * .70, M("Salju", (.78, .82, .90), .8), None, c, 12)


def tiang_listrik(c, n, x, y, h=6, nyala=False, l=None, preset="utama", warna=(1, .74, .42)):
    C.cylinder(f"{n}_Tiang", (x, y, h / 2), (0, 0, 0), .09, h, W(.22, .20, .18, .9), None, c, 0, 14); [B(f"{n}_Palang{k}", (x, y, h - .4 - k * .45), (1.3, .09, .09), W(.18, .14, .11), c) for k in range(2)]; [C.cylinder(f"{n}_Isolator{k}{s}", (x + s * .5, y, h - .30 - k * .45), (0, 0, 0), .035, .12, putih(), None, c, .004, 12) for k in range(2) for s in (-1, 1)]
    if nyala: batang(f"{n}_Lengan", (x, y, h - 1.4), (x - math.copysign(.9, x), y - .1, h - 1.15), .025, logam(), c, None); C.sphere(f"{n}_Lampu", (x - math.copysign(.95, x), y - .1, h - 1.2), (.14, .10, .07), E("LampuJalan", warna, 10), None, c, 1).visible_shadow = False; C.light(f"{n}_Cahaya", "SPOT", (x - math.copysign(.95, x), y - .1, h - 1.3), (x * .55, y - .4, 0), 420, warna, l, spot=110, preset=preset)


def kabel(c, n, a, b, turun=.5, k=14):
    a, b = Vector(a), Vector(b); cu = bpy.data.curves.new(n, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .012; s = cu.splines.new("POLY"); s.points.add(k)
    for i, q in enumerate(s.points): t = i / k; p = a.lerp(b, t); q.co = (p.x, p.y, p.z - turun * 4 * t * (1 - t), 1)
    cu.materials.append(hitam()); o = bpy.data.objects.new(n, cu); c.objects.link(o); return o


def gedung(c, n, x, y, w, d, h, warna, seed=1, nyala=.25, lantai=3.0, kolom=1.6):
    """Gedung latar berjendela; jendela menyala acak, digabung dua mesh."""
    rnd = random.Random(seed); m = SF(f"Gedung{seed}", warna, "plaster", .9); boks(f"{n}_Badan", [(x - w / 2, x + w / 2, y, y + d, 0, h)], m, c); on, off = [], []; k = int((w - .6) // kolom)
    for j in range(int(h // lantai)):
        for i in range(k): u = x - w / 2 + (i + .5) * w / k; (on if rnd.random() < nyala else off).append((u - .45, u + .45, y - .04, y, j * lantai + 1.0, j * lantai + 2.2))
    if on: boks(f"{n}_Nyala", on, E("JendelaGedung", (1, .74, .42), 1.4), c)
    if off: boks(f"{n}_Mati", off, G("KacaMalam", (.03, .045, .07), .12), c)
    B(f"{n}_Atap", (x, y + d / 2, h + .06), (w + .2, d + .2, .16), W(.20, .20, .21, .8), c, .02)


def prisma(n, prof, w, m, c, par, bevel=.05, seg=4, x=0, kecil=None):
    """Profil samping (y,z) diekstrusi selebar w; kecil(z) -> skala lebar."""
    k = len(prof); f = kecil or (lambda z: 1); vs = [(x + s * w / 2 * f(z), y, z) for s in (-1, 1) for y, z in prof]; o = C.mesh(n, vs, [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, k + i, k + (i + 1) % k, (i + 1) % k) for i in range(k)], m, c, par)
    import bmesh
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); b = o.modifiers.new("B", "BEVEL"); b.width, b.segments, b.limit_method, b.angle_limit, b.harden_normals = bevel, seg, "ANGLE", R(25), True; [setattr(p, "use_smooth", True) for p in o.data.polygons]; return o


def sedan(c, r, n="Sedan", cat=(.62, .62, .60), garis=None, tanda=None):
    """Sedan polos tanpa merek, muka -Y, 4,4 m. tanda = tulisan lampu atap (taksi)."""
    b, k = M(f"Cat{n}", cat, .3), G("KacaMobil", (.02, .03, .04), .06); prisma(f"{n}_Badan", [(-2.18, .34), (-2.20, .62), (-2.05, .80), (-.98, .96), (1.42, .98), (2.08, .92), (2.20, .66), (2.16, .34)], 1.76, b, c, r, .09); lb = lambda z: 1 - max(0, z - .95) * .30
    prisma(f"{n}_Kabin", [(-1.02, .93), (-.30, 1.42), (.88, 1.44), (1.55, .95)], 1.62, k, c, r, .05, kecil=lb); prisma(f"{n}_Atap", [(-.36, 1.405), (-.20, 1.455), (.80, 1.470), (.98, 1.405)], 1.62, b, c, r, .03, kecil=lb)
    for s in (-1, 1):
        for i, (a, q) in enumerate((((-1.02, .94), (-.30, 1.43)), ((.22, .95), (.26, 1.44)), ((1.52, .95), (.90, 1.44)))): X = lambda z: s * .815 * lb(z); batang(f"{n}_Pilar{s}{i}", (X(a[1]), *a), (X(q[1]), *q), .034, b, c, r)
        for y in (-.62, .28, 1.12): C.box(f"{n}_CelahPintu{s}{y}", (s * .882, y, .68), (.004, .010, .50), hitam(), c, r, 0)
        for y in (.10, .98): C.rbox(f"{n}_Gagang{s}{y}", (s * .895, y, .84), (.022, .14, .028), logam(), c, r, .008)
        C.rbox(f"{n}_Spion{s}", (s * .98, -.78, 1.00), (.18, .10, .13), b, c, r, .035); C.box(f"{n}_List{s}", (s * .884, .10, .50), (.012, 2.3, .035), hitam(), c, r, .003)
        if garis: C.box(f"{n}_Garis{s}", (s * .886, .10, .74), (.010, 2.6, .10), M(f"Garis{n}", garis, .4), c, r, .002)
        for y in (-1.38, 1.36): C.cylinder(f"{n}_Sepatbor{s}{y}", (s * .79, y, .35), (0, R(90), 0), .375, .19, hitam(), r, c, .01)
    P.lampu_mobil(c, r, n, .64, -2.13, 2.165, .68); P.roda(c, r, n, (-.835, .835), (-1.38, 1.36), .32, .20); C.box(f"{n}_Gril", (0, -2.20, .56), (.80, .02, .13), hitam(), c, r, .006); [C.rbox(f"{n}_Bemper{y}", (0, y, .42), (1.74, .10, .16), W(.12, .12, .13), c, r, .04) for y in (-2.19, 2.19)]; [C.rbox(f"{n}_Pelat{y}", (0, y, .44), (.36, .012, .10), putih(), c, r, .004) for y in (-2.248, 2.248)]
    if tanda: t = C.empty(f"{n}_Tanda_Root", (0, .20, 1.47), r, c, .05); C.rbox(f"{n}_TandaKotak", (0, 0, .08), (.48, .16, .16), E(f"Tanda{n}", (1, .80, .36), 1.6), c, t, .04); C.text_obj(f"{n}_TandaTulisan", tanda, (0, -.084, .08), V, .11, hitam(), c, t, .002)
    for s in (-1, 1): C.light(f"{n}_CahayaLampu{s}", "SPOT", (s * .64, -2.24, .68), (s * .7, -9, .05), 150, (1, .88, .68), c, spot=55, preset="malam").parent = r
    C.empty(f"ANCHOR_{n}_Sopir", (.38, -.10, .30), r, c, .1); C.empty(f"ANCHOR_{n}_Penumpang", (-.38, .85, .30), r, c, .1)


def gundukan(c, n, loc, s=(.5, .4, .16), warna=(.20, .125, .075), seed=1, par=None):
    rnd = random.Random(seed); m = W(*warna, .95); o = C.sphere(n, loc, s, m, par, c, 0, segs=28, rings=16)
    for v in o.data.vertices: v.co *= 1 + .10 * math.sin(v.co.x * 9 + seed) * math.cos(v.co.y * 7)
    for i in range(16): a, q = rnd.uniform(0, 6.28), rnd.uniform(.75, 1.25); t = rnd.uniform(.02, .05); C.sphere(f"{n}_Bongkah{i}", (loc[0] + s[0] * q * math.cos(a), loc[1] + s[1] * q * math.sin(a), loc[2] + t * .4), (t, t * .8, t * .7), m, par, c, 0, segs=8, rings=6)
    return o
