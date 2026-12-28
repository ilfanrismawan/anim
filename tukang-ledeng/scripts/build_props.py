"""Properti + van tukang-ledeng -> assets/PROP_tukangledeng.blend, VEH_van_ledeng.blend. blender -b --factory-startup -P scripts/build_props.py
Satu koleksi = satu prop di bawah empty bernama sama (origin di alas, muka ke -Y). *_Pivot untuk animasi; node gambar berlabel IMAGE.
HIJAU HANYA untuk PROP_cangkir_hijau."""
import math, pathlib, random, sys
import bpy
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import db_clay as C, bt_props as P, da_props as DA  # noqa: E402,E401
R, V = math.radians, P.V; M, SF, G, E, IMG = P.M, P.SF, P.G, P.E, P.IMG
logam, hitam, kertas, kayu, batang, karat, kuningan = P.logam, P.hitam, P.kertas, P.kayu, DA.batang, DA.karat, DA.kuningan
def porselen(): return M("Porselen", (.78, .77, .73), .22)
def seng(): return M("Seng", (.40, .43, .46), .38)
def beton(): return SF("BetonBibir", (.30, .29, .27), "plaster", .92)
def besi(): return M("BesiTutup", (.115, .105, .10), .5)


def bata(n, c, nat, mode="tembok", w=.215, h=.075, beda=.78, r=.88):
    """Bata bertumpuk. mode: tembok (sumbu x+y mendatar, z tegak) | silinder (keliling, z tegak) | lantai (x, y)."""
    if f"DB_{n}" in bpy.data.materials: return bpy.data.materials[f"DB_{n}"]
    m = bpy.data.materials.new(f"DB_{n}"); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes.new, nt.links.new; bs = nt.nodes["Principled BSDF"]; bs.inputs["Roughness"].default_value = r
    tc, sp, cb = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeCombineXYZ"); L(tc.outputs["Object"], sp.inputs[0])
    if mode == "lantai": L(sp.outputs[0], cb.inputs[0]); L(sp.outputs[1], cb.inputs[1])
    else:
        q = N("ShaderNodeMath"); L(sp.outputs[2], cb.inputs[1])
        if mode == "silinder": q.operation = "ARCTAN2"; L(sp.outputs[1], q.inputs[0]); L(sp.outputs[0], q.inputs[1]); k = N("ShaderNodeMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = .9 / math.pi * round(math.pi * .5 / w) * w / .45; L(q.outputs[0], k.inputs[0]); L(k.outputs[0], cb.inputs[0])
        else: L(sp.outputs[0], q.inputs[0]); L(sp.outputs[1], q.inputs[1]); L(q.outputs[0], cb.inputs[0])
    b = N("ShaderNodeTexBrick"); b.inputs["Scale"].default_value = 1; b.inputs["Mortar Size"].default_value = .006; b.inputs["Mortar Smooth"].default_value = .35; b.inputs["Brick Width"].default_value = w; b.inputs["Row Height"].default_value = h; b.inputs["Color1"].default_value = (*c, 1); b.inputs["Color2"].default_value = (*[v * beda for v in c], 1); b.inputs["Mortar"].default_value = (*nat, 1); L(cb.outputs[0], b.inputs["Vector"])
    ns = N("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 3.5; ns.inputs["Detail"].default_value = 5; L(tc.outputs["Object"], ns.inputs["Vector"]); mr = N("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = .3; mr.inputs["From Max"].default_value = .7; mr.inputs["To Min"].default_value = .72; mr.inputs["To Max"].default_value = 1.12; L(ns.outputs[0], mr.inputs[0])
    mx = N("ShaderNodeVectorMath"); mx.operation = "SCALE"; L(b.outputs["Color"], mx.inputs[0]); L(mr.outputs[0], mx.inputs["Scale"]); L(mx.outputs[0], bs.inputs["Base Color"])
    iv = N("ShaderNodeMath"); iv.operation = "SUBTRACT"; iv.inputs[0].default_value = 1; L(b.outputs["Fac"], iv.inputs[1]); bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = .5; bp.inputs["Distance"].default_value = .012; L(iv.outputs[0], bp.inputs["Height"]); L(bp.outputs[0], bs.inputs["Normal"]); return m


def uap(c, r, n, z, s=1.0):
    """Tiga helai uap tipis; sembunyikan/gerakkan lewat <n>_Uap_Pivot."""
    m = C.make_emit_mat(f"DB_Uap{n}", (.85, .88, .92), .55, .16) if f"DB_Uap{n}" not in bpy.data.materials else bpy.data.materials[f"DB_Uap{n}"]
    p = C.empty(f"{n}_Uap_Pivot", (0, 0, z), r, c, .02)
    for k in range(3):
        x0 = (k - 1) * .018 * s; vs = [(x0 + .010 * s * math.sin(t * .75 + k * 2) + q * .0055 * s * math.sin(math.pi * (t + .3) / 12.6), q * .002, t * .0095 * s) for t in range(13) for q in (-1, 1)]
        C.mesh(f"{n}_Uap{k}", vs, [(2 * t, 2 * t + 1, 2 * t + 3, 2 * t + 2) for t in range(12)], m, c, p, smooth=True).visible_shadow = False


def p_cangkir_hijau(c, r):
    m = M("CangkirHijau", (.015, .36, .12), .22)
    C.lathe("Cangkir_Badan", [(.001, .004), (.030, .003), (.037, .012), (.044, .05), (.047, .092), (.0465, .097), (.043, .094), (.040, .05), (.032, .014), (.001, .012)], m, r, c, 48, subsurf=1)
    o = C.torus("Cangkir_Gagang", (.055, 0, .052), V, .024, .0065, m, r, c); o.scale = (.9, 1.12, 1); C.torus("Cangkir_Kaki", (0, 0, .004), (0, 0, 0), .030, .004, m, r, c)
    C.cylinder("Cangkir_Teh", (0, 0, .083), (0, 0, 0), .0425, .002, G("Teh", (.22, .075, .018), .08), r, c, 0); uap(c, r, "Cangkir", .10)


def p_ayam_goreng(c, r):
    """Paha ayam goreng clay tanpa merek; AyamGoreng_Pivot untuk meluncur."""
    p = C.empty("AyamGoreng_Pivot", (0, 0, .05), r, c, .04); m = M("KulitAyam", (.52, .21, .045), .62, .06); m2 = M("RemahAyam", (.66, .33, .08), .75); t = M("TulangAyam", (.80, .74, .60), .5)
    C.lathe("Ayam_Daging", [(.001, -.062), (.026, -.058), (.045, -.035), (.049, -.005), (.040, .030), (.024, .062), (.015, .080), (.001, .084)], m, p, c, 36).rotation_euler = (0, R(90), 0)
    rnd = random.Random(4); prof = lambda x: .049 * math.sqrt(max(0, 1 - ((x + .008) / .058) ** 2)) if x < .02 else max(.014, .046 - .52 * (x - .012))
    for i in range(130): x, a = rnd.uniform(-.052, .068), rnd.uniform(0, 6.283); q = prof(x) * .98; s = rnd.uniform(.0035, .0085); C.sphere(f"Ayam_Remah{i}", (x, q * math.cos(a), q * math.sin(a)), (s, s * rnd.uniform(.7, 1), s * .7), m2 if i % 3 else m, p, c, 0, segs=8, rings=6)
    batang("Ayam_Tulang", (.07, 0, 0), (.122, 0, 0), .0085, t, c, p)
    for s in (-1, 1): C.sphere(f"Ayam_Ujung{s}", (.127, s * .0085, 0), (.012, .011, .011), t, p, c, 1)


def p_kloset(c, r):
    m = porselen(); el = lambda x, y, z: (x, y * 1.22 - .02, z)
    C.lathe("Kloset_Luar", [(.115, 0), (.120, .02), (.095, .10), (.105, .20), (.165, .31), (.190, .375), (.188, .395), (.150, .395), (.143, .37), (.125, .30), (.085, .235), (.040, .215), (.001, .212)], m, r, c, 56, deform=el, subsurf=1)
    C.rbox("Kloset_Leher", (0, .20, .19), (.17, .16, .37), m, c, r, .05); C.rbox("Kloset_Tangki", (0, .355, .57), (.40, .17, .36), m, c, r, .035); C.rbox("Kloset_TutupTangki", (0, .352, .765), (.43, .195, .035), m, c, r, .014)
    d = C.empty("Kloset_Dudukan_Pivot", (0, .20, .400), r, c, .05); o = C.torus("Kloset_Dudukan", (0, -.225, .006), (0, 0, 0), .166, .026, SF("KayuDudukan", (.25, .11, .05), "wood", .35), d, c, 56, 12); o.scale = (1, 1.20, .45)
    t = C.empty("Kloset_Tutup_Pivot", (0, .20, .412), r, c, .05); t.rotation_euler.x = R(-91); C.lathe("Kloset_Tutup", [(.001, .016), (.16, .016), (.190, .008), (.188, 0), (.001, 0)], SF("KayuDudukan", (.25, .11, .05), "wood", .35), t, c, 48, 1.18, subsurf=1).location.y = -.225
    g = C.empty("Kloset_Tuas_Pivot", (-.150, .262, .68), r, c, .03); batang("Kloset_Tuas", (0, -.012, 0), (.075, -.018, -.012), .008, logam(), c, g)
    # air berputar: putar Kloset_Air_Pivot
    a = C.empty("Kloset_Air_Pivot", (0, -.02, 0), r, c, .04); air = G("AirKloset", (.30, .47, .55), .05); vs = []
    for j in range(17):
        q = j / 16
        for i in range(64): w = i / 64 * math.tau; rr = .112 * q; vs.append((rr * math.cos(w), rr * 1.18 * math.sin(w), .285 - .052 * (1 - q) ** 2 + .0045 * q * math.sin(3 * w + q * 9)))
    C.mesh("Kloset_Air", vs, [(j * 64 + i, j * 64 + (i + 1) % 64, j * 64 + 64 + (i + 1) % 64, j * 64 + 64 + i) for j in range(16) for i in range(64)], air, c, a, smooth=True)
    bu = M("BuihAir", (.82, .88, .90), .4)
    for k in range(3):
        for i in range(16): q = .25 + i / 16 * .70; w = k * 2.094 - q * 3; C.sphere(f"Kloset_Buih{k}{i}", (.112 * q * math.cos(w), .132 * q * math.sin(w), .287 - .052 * (1 - q) ** 2), (.0085 * q + .002, .0085 * q + .002, .0025), bu, a, c, 0, segs=10, rings=6)
    C.empty("ANCHOR_Ayam", (0, -.02, .33), r, c, .04)


def p_ember(c, r):
    """Goyangkan Ember_Pivot (poros di alas). Ember_Air bisa disembunyikan."""
    p = C.empty("Ember_Pivot", (0, 0, 0), r, c, .1); m = seng(); C.lathe("Ember_Badan", [(.001, .012), (.098, .012), (.100, 0), (.106, .004), (.150, .275), (.157, .282), (.153, .290), (.146, .284), (.100, .018), (.001, .018)], m, p, c, 56, subsurf=1)
    for z, q in ((.09, .1195), (.19, .1365)): C.torus(f"Ember_Gelang{z}", (0, 0, z), (0, 0, 0), q, .0035, m, p, c)
    C.cylinder("Ember_Air", (0, 0, .225), (0, 0, 0), .138, .003, G("AirEmber", (.10, .14, .17), .04), p, c, 0, 48); g = C.empty("Ember_Gagang_Pivot", (0, 0, .272), p, c, .05); g.rotation_euler.x = R(72)
    for s in (-1, 1): C.sphere(f"Ember_Kuping{s}", (s * .156, 0, .268), (.012, .016, .018), m, p, c, 1)
    pt = [(.158 * math.cos(a), 0, .165 * math.sin(a)) for a in [math.pi * i / 16 for i in range(17)]]; [batang(f"Ember_Gagang{i}", pt[i], pt[i + 1], .0042, m, c, g, 8) for i in range(16)]; batang("Ember_Pegangan", (-.045, 0, .160), (.045, 0, .160), .012, kayu(), c, g)


def p_kotak_alat(c, r):
    m, W, D, H = M("MerahAlat", (.50, .035, .025), .38), .46, .22, .20; C.rbox("Alat_Badan", (0, 0, H / 2), (W, D, H), m, c, r, .012)
    t = C.empty("Alat_Tutup_Pivot", (0, D / 2, H), r, c, .05); C.rbox("Alat_Tutup", (0, -D / 2, .030), (W + .012, D + .012, .062), m, c, t, .022); C.box("Alat_List", (0, -D / 2, .003), (W + .016, D + .016, .008), logam(), c, t, .002)
    for s in (-1, 1): C.box(f"Alat_Sudut{s}", (s * (W / 2 - .018), -D / 2 - .002, H / 2), (.038, .006, H - .02), logam(), c, r, .002); batang(f"Alat_TiangGagang{s}", (s * .09, -D / 2, .055), (s * .09, -D / 2, .100), .007, logam(), c, t)
    batang("Alat_Gagang", (-.095, -D / 2, .102), (.095, -D / 2, .102), .013, hitam(), c, t); C.rbox("Alat_Kait", (0, -D / 2 - .006, H - .012), (.055, .012, .075), logam(), c, r, .004)
    g = C.empty("Alat_Gembok_Pivot", (0, -D / 2 - .022, H - .040), r, c, .03); C.rbox("Alat_Gembok", (0, 0, -.030), (.062, .022, .050), kuningan(), c, g, .007); C.torus("Alat_GembokCincin", (0, 0, 0), V, .020, .0052, logam(), g, c, 32, 10); C.cylinder("Alat_LubangKunci", (0, -.0115, -.028), V, .006, .002, hitam(), g, c, 0)


def bibir(c, r, n="Saluran", rad=.30, sisi=.90):
    """Bingkai beton persegi berlubang bundar (atas di z=0)."""
    N, vs = 64, []
    for z in (0, -.12):
        for i in range(N): a = i / N * math.tau; vs.append((rad * math.cos(a), rad * math.sin(a), z))
        for i in range(N): a = i / N * math.tau; q = sisi / 2 / max(abs(math.cos(a)), abs(math.sin(a))); vs.append((q * math.cos(a), q * math.sin(a), z))
    fs = []
    for i in range(N): j = (i + 1) % N; fs += [(i, N + i, N + j, j), (i, j, 2 * N + j, 2 * N + i), (N + j, N + i, 3 * N + i, 3 * N + j)]
    return C.mesh(f"{n}_Bibir", vs, fs, beton(), c, r)


def p_tutup_saluran(c, r):
    """Atas di z=0. Tutup: Saluran_Tutup_Pivot (engsel di tepi +Y; rotasi X -55 = setengah terbuka). Air: Saluran_AirKeruh / Saluran_AirJernih (nyalakan satu)."""
    bibir(c, r); C.torus("Saluran_Cincin", (0, 0, .004), (0, 0, 0), .302, .014, besi(), r, c, 64, 10)
    C.lathe("Saluran_Dinding", [(.298, 0), (.298, -.9)], bata("DindingSaluran", (.17, .10, .075), (.075, .068, .062), "silinder", r=.55), r, c, 64, subsurf=0); C.cylinder("Saluran_Dasar", (0, 0, -.9), (0, 0, 0), .30, .02, M("DasarSaluran", (.13, .12, .11), .4), r, c, 0)
    p = C.empty("Saluran_Tutup_Pivot", (0, .30, .016), r, c, .1); C.cylinder("Saluran_Tutup", (0, -.30, .012), (0, 0, 0), .298, .026, besi(), p, c, .005, 64)
    for q in (.255, .15): C.torus(f"Saluran_TutupAlur{q}", (0, -.30, .026), (0, 0, 0), q, .006, besi(), p, c, 64, 8)
    for i in range(7):
        for j in range(7):
            x, y = (i - 3) * .062, (j - 3) * .062
            if .165 < math.hypot(x, y) < .240 or math.hypot(x, y) < .130: C.rbox(f"Saluran_Tapak{i}{j}", (x, -.30 + y, .027), (.030, .013, .008), besi(), c, p, .003, (0, 0, R(45 if (i + j) % 2 else -45)), 2)
    C.torus("Saluran_Pegangan", (0, -.525, .032), (R(62), 0, 0), .028, .007, logam(), p, c, 32, 10)
    k = C.empty("Saluran_Kait_Pivot", (.62, 0, .012), r, c, .05); batang("Saluran_Kait", (0, -.25, 0), (0, .16, 0), .009, logam(), c, k); batang("Saluran_KaitUjung", (0, .16, 0), (.035, .19, 0), .009, logam(), c, k); batang("Saluran_KaitGagang", (-.055, -.25, 0), (.055, -.25, 0), .012, kayu(), c, k)
    def riak(n, z, m, amp, rad=.297):
        vs = [(0, 0, z)]; [vs.append((rad * j / 14 * math.cos(i / 48 * math.tau), rad * j / 14 * math.sin(i / 48 * math.tau), z + amp * math.sin(j * 1.1) * (1 - j / 18) + amp * .5 * math.sin(i / 48 * math.tau * 3 + j))) for j in range(1, 15) for i in range(48)]
        fs = [(0, 1 + i, 1 + (i + 1) % 48) for i in range(48)] + [(1 + j * 48 + i, 49 + j * 48 + i, 49 + j * 48 + (i + 1) % 48, 1 + j * 48 + (i + 1) % 48) for j in range(13) for i in range(48)]; return C.mesh(n, vs, fs, m, c, r, smooth=True)
    kr = G("AirKeruh", (.15, .115, .065), .12); a = riak("Saluran_AirKeruh", .012, kr, .0035); bh = M("BuihKeruh", (.40, .34, .24), .5); rnd = random.Random(6)
    for i in range(34): w, q = rnd.uniform(0, 6.283), rnd.uniform(.05, .28); s = rnd.uniform(.004, .013); C.sphere(f"Saluran_Buih{i}", (q * math.cos(w), q * math.sin(w), .014), (s, s, s * .55), bh, a, c, 0, segs=12, rings=8)
    ph = [rnd.uniform(0, 6.283) for _ in range(4)]; tepi = lambda w: .37 + .055 * math.sin(w + ph[0]) + .035 * math.sin(3 * w + ph[1]) + .018 * math.sin(7 * w + ph[2])
    vs = [((.300 + (tepi(i / 96 * math.tau) - .300) * k / 4) * math.cos(i / 96 * math.tau), (.300 + (tepi(i / 96 * math.tau) - .300) * k / 4) * math.sin(i / 96 * math.tau), z) for z, k in ((.0135, 0), (.013, 1), (.011, 2), (.008, 3), (.0004, 4)) for i in range(96)]
    C.mesh("Saluran_Luapan", vs, [(q * 96 + i, q * 96 + 96 + i, q * 96 + 96 + (i + 1) % 96, q * 96 + (i + 1) % 96) for q in range(4) for i in range(96)], kr, c, a, smooth=True)
    j = riak("Saluran_AirJernih", -.30, G("AirJernih", (.10, .17, .22), .02), .0012); j.hide_render = j.hide_viewport = True


def set_air(jenis, awalan=""):
    """'keruh' | 'jernih' | 'kosong'. Anak (buih, luapan) ikut."""
    for n in ("AirKeruh", "AirJernih"):
        o = bpy.data.objects[f"{awalan}Saluran_{n}"]; off = n[3:].lower() != jenis
        for q in [o] + list(o.children): q.hide_render = q.hide_viewport = off


def p_bilik_telepon(c, r):
    """Bilik polos: kusen biru tua tanpa tulisan/lambang. Pintu: Bilik_Pintu_Pivot. Kaca depan bisa disembunyikan."""
    m, W, H = M("CatBilik", (.045, .075, .15), .4), .96, 2.35; k = G("KacaBilik", (.55, .65, .72), .06); bs = k.node_tree.nodes["Principled BSDF"]; bs.inputs["Alpha"].default_value = .10; C.set_blended(k)
    C.rbox("Bilik_Alas", (0, 0, .04), (W, W, .08), M("AlasBilik", (.16, .15, .15), .8), c, r, .015); C.rbox("Bilik_Atap", (0, 0, H), (W + .06, W + .06, .14), m, c, r, .04)
    for x in (-1, 1):
        for y in (-1, 1): C.rbox(f"Bilik_Tiang{x}{y}", (x * (W / 2 - .04), y * (W / 2 - .04), H / 2), (.08, .08, H), m, c, r, .012)
    def panel(n, par, y, kaca=True):
        for z in (.42, 1.05, 1.68): C.rbox(f"Bilik_{n}_Palang{z}", (0, y, z), (W - .14, .035, .04), m, c, par, .008)
        for x in (-.14, .14): C.rbox(f"Bilik_{n}_Tegak{x}", (x, y, H / 2 + .02), (.028, .032, H - .15), m, c, par, .006)
        C.box(f"Bilik_{n}_Papan", (0, y, .24), (W - .14, .03, .33), m, c, par, .006)
        if kaca: C.box(f"Bilik_{n}_Kaca", (0, y, 1.33), (W - .14, .006, 1.86), k, c, par, 0).visible_shadow = False
    for n, z in (("Belakang", 0), ("Kiri", 90), ("Kanan", -90)): e = C.empty(f"Bilik_{n}_Root", (0, 0, 0), r, c, .05); e.rotation_euler.z = R(z); panel(n, e, W / 2 - .04)
    d = C.empty("Bilik_Pintu_Pivot", (-W / 2 + .08, -W / 2 + .04, 0), r, c, .08); e = C.empty("Bilik_Pintu_Geser", (W / 2 - .08, 0, 0), d, c, .03); panel("Pintu", e, 0)
    C.rbox("Bilik_Papan", (0, .36, 1.30), (.52, .05, .72), M("PapanTelepon", (.13, .13, .14), .5), c, r, .012); C.rbox("Bilik_Rak", (0, .30, .92), (.56, .20, .03), logam(), c, r, .008); b = C.empty("Bilik_Telepon_Root", (0, .30, 1.30), r, c, .05)
    C.rbox("Bilik_Pesawat", (.04, 0, 0), (.24, .10, .38), M("PesawatKoin", (.05, .05, .055), .35), c, b, .02); C.cylinder("Bilik_Putar", (.04, -.055, .02), V, .058, .012, logam(), b, c, .003); [C.cylinder(f"Bilik_Putar_Lubang{i}", (.04 + .040 * math.cos(i * .56), -.063, .02 + .040 * math.sin(i * .56)), V, .0085, .003, hitam(), b, c, 0, 14) for i in range(10)]; C.box("Bilik_Koin", (.04, -.052, .14), (.05, .006, .012), logam(), c, b, .001)
    g = C.empty("Bilik_Gagang_Pivot", (-.15, -.03, .05), b, c, .04); C.rbox("Bilik_Gagang", (0, 0, 0), (.030, .034, .20), hitam(), c, g, .012); [C.cylinder(f"Bilik_GagangCorong{s}", (0, -.022, s * .085), V, .029, .034, hitam(), g, c, .006) for s in (-1, 1)]
    C.box("Bilik_LampuKaca", (0, 0, H - .085), (.42, .42, .02), E("LampuBilik", (1, .80, .50), 4), c, r, 0); C.light("Bilik_Cahaya", "AREA", (0, 0, H - .12), (0, 0, 0), 14, (1, .80, .52), c, .4).parent = r; C.empty("ANCHOR_Penelepon", (0, -.06, .08), r, c, .1)


def p_formulir(c, r):
    """Coretan: Formulir_Coret_Pivot skala X 0->1. Pena: Formulir_Pena_Pivot."""
    C.box("Formulir_PapanJepit", (0, 0, .003), (.25, .35, .006), SF("PapanJepit", (.26, .14, .07), "wood", .6), c, r, .003); C.sheet("Formulir_Lembar", .21, .294, IMG("Formulir", "formulir"), c, r, (0, -.008, .0075)); C.rbox("Formulir_Jepitan", (0, .152, .012), (.09, .028, .014), logam(), c, r, .005)
    k = C.empty("Formulir_Coret_Pivot", (-.074, .0265, .0085), r, c, .02); m = M("TintaCoret", (.55, .02, .015), .6); C.box("Formulir_Coret", (.074, 0, 0), (.150, .0065, .0006), m, c, k, 0).rotation_euler.z = R(5); pena(c, r, "Formulir", (.080, .036, .009), m)
def pena(c, r, n, loc, m, rot=(42, 0, -38)):
    p = C.empty(f"{n}_Pena_Pivot", loc, r, c, .03); p.rotation_euler = tuple(map(R, rot)); C.cylinder(f"{n}_PenaBadan", (0, 0, .083), (0, 0, 0), .0055, .125, m, p, c, .001); C.cone(f"{n}_PenaUjung", (0, 0, .0105), (0, 0, 0), .0009, .0055, .021, logam(), p, c); C.cylinder(f"{n}_PenaTutup", (0, 0, .147), (0, 0, 0), .0062, .012, logam(), p, c, .001); return p


def p_kotak_bukti(c, r):
    W, D, H = .22, .15, .13; m = M("KotakBuram", (.46, .47, .49), .55); C.rbox("Bukti_Badan", (0, 0, H / 2), (W, D, H), m, c, r, .014); C.rbox("Bukti_Tutup", (0, 0, H + .008), (W + .014, D + .014, .022), M("TutupBukti", (.17, .18, .20), .45), c, r, .008)
    s = M("SegelMerah", (.52, .035, .025), .5); C.box("Bukti_SegelAtas", (0, 0, H + .0205), (.032, D + .017, .0015), s, c, r, 0); C.box("Bukti_SegelDepan", (0, -D / 2 - .008, H * .62), (.032, .0015, H * .95), s, c, r, 0); C.plane("Bukti_Label", (-.060, -D / 2 - .0012, .055), (.075, .032), IMG("LabelBukti", "label_bukti"), c, r, V)


def p_surat(c, r):
    """Ganti gambar node IMAGE ke surat_00..surat_24 untuk menulis. Bawaan: surat selesai."""
    C.sheet("Surat_Lembar", .20, .28, IMG("SuratProtes", "surat_24"), c, r, (0, 0, .003), z=lambda u, v: .0035 * math.sin(u * 3.1) * v + .004 * max(0, u + v - 1.6)).modifiers.new("S", "SOLIDIFY").thickness = .0006


def p_telepon(c, r):
    """Telepon putar. Telepon_Gagang_Pivot (angkat/getar), Telepon_Putar_Pivot (rotasi Z)."""
    m = M("Bakelit", (.035, .033, .035), .25); lp = [(.105, 0), (.108, .012), (.098, .040), (.070, .078), (.058, .086), (.001, .088)]; C.lathe("Telepon_Badan", lp, m, r, c, 48, .92, subsurf=1)
    d = C.empty("Telepon_Muka", (0, -.070, .066), r, c, .03); d.rotation_euler.x = R(42); C.cylinder("Telepon_PiringAngka", (0, 0, 0), (0, 0, 0), .052, .014, M("PiringAngka", (.74, .70, .60), .5), d, c, .003)
    q = C.empty("Telepon_Putar_Pivot", (0, 0, .010), d, c, .03); C.cylinder("Telepon_Putar", (0, 0, 0), (0, 0, 0), .049, .006, logam(), q, c, .002); C.cylinder("Telepon_PutarTengah", (0, 0, .004), (0, 0, 0), .017, .004, M("PiringAngka", (.74, .70, .60), .5), q, c, .001); [C.cylinder(f"Telepon_Lubang{i}", (.0345 * math.cos(i * .55 + .7), .0345 * math.sin(i * .55 + .7), .0032), (0, 0, 0), .0072, .0012, M("PiringAngka", (.74, .70, .60), .5), q, c, 0, 18) for i in range(10)]
    for s in (-1, 1): C.rbox(f"Telepon_Dudukan{s}", (s * .052, .018, .096), (.020, .058, .030), m, c, r, .007)
    g = C.empty("Telepon_Gagang_Pivot", (0, .018, .118), r, c, .04); C.capsule("Telepon_Gagang", (0, 0, .012), (0, R(90), 0), .0135, .18, m, g, c); [C.lathe(f"Telepon_Corong{s}", [(.016, .014), (.024, -.004), (.031, -.022), (.029, -.028), (.001, -.028)], m, g, c, 32, subsurf=1).__setattr__("location", (s * .094, 0, .004)) for s in (-1, 1)]
    pt = [(-.105 - .10 * i / 40 * 1.1 + .010 * math.cos(i * 1.5), .02 + .010 * math.sin(i * 1.5), .012) for i in range(41)]; [batang(f"Telepon_Kabel{i}", pt[i], pt[i + 1], .0032, m, c, r, 6) for i in range(40)]


def p_kalender(c, r):
    C.box("Kalender_Papan", (0, .006, .20), (.30, .010, .42), kayu(), c, r, .003)
    for i in (1, 0): p = C.empty(f"Kalender_Lembar{i}_Pivot", (0, -.002 - (1 - i) * .003, .375), r, c, .03); C.sheet(f"Kalender_Lembar{i}", .27, .3375, IMG("Kalender1983", "kalender_1983"), c, p, (0, 0, -.169), V)
    C.box("Kalender_Jepit", (0, -.008, .385), (.28, .016, .022), logam(), c, r, .004)


def p_map(c, r):
    P.map_kasus(c, r, 0, (.46, .29, .13)); C.sheet("Map_Label", .165, .058, IMG("LabelMap", "label_map"), c, bpy.data.objects["Map0_Sampul_Pivot"], (.115, .045, .0022), n=2)
def p_tangan_pelaku(c, r):
    """Tangan kanan memegang pena; manset kemeja polos. Ujung pena di TPelaku_Pena_Pivot."""
    P.tangan(c, r, "TPelaku", M("KulitTanganP", (.56, .39, .29), .64, .14), M("KemejaPolos", (.30, .33, .38), .8), "jepit"); pena(c, r, "TPelaku", (-.026, .168, -.066), M("PenaHitam", (.03, .03, .04), .3), (40, 0, -12))
def p_senter(c, r): DA.p_senter(c, r)
def p_lilin(c, r): DA.p_lilin(c, r)
PROPS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("p_")}


# ------------------------------------------------------------ van tukang ledeng (muka ke -Y), polos tanpa merek
def v_van_ledeng(c, r):
    b, b2, k = M("CatVan", (.60, .54, .42), .36), M("CatVanTua", (.33, .10, .055), .42), G("Kaca", (.03, .045, .06), .06)
    C.rbox("Van_Badan", (0, .35, 1.12), (1.78, 3.70, 1.56), b, c, r, .17); C.rbox("Van_Bawah", (0, 0, .56), (1.82, 4.35, .46), b, c, r, .11); C.rbox("Van_Hidung", (0, -1.72, .84), (1.72, .92, .62), b, c, r, .20)
    C.rbox("Van_KacaDepan", (0, -1.475, 1.50), (1.44, .06, .56), k, c, r, .025, (R(-7), 0, 0)); C.box("Van_KacaTiang", (0, -1.51, 1.50), (.035, .06, .58), b, c, r, .006, (R(-7), 0, 0))
    for s in (-1, 1):
        C.rbox(f"Van_KacaSisi{s}", (s * .885, -.86, 1.50), (.025, .74, .46), k, c, r, .011); C.box(f"Van_Garis{s}", (s * .892, .35, 1.02), (.014, 3.30, .13), b2, c, r, .004)
        for y in (-1.28, -.42): C.box(f"Van_GarisPintu{s}{y}", (s * .893, y, 1.12), (.006, .012, 1.0), hitam(), c, r, 0)
        C.rbox(f"Van_Gagang{s}", (s * .905, -.55, 1.14), (.025, .13, .03), logam(), c, r, .01); batang(f"Van_SpionTiang{s}", (s * .86, -1.42, 1.22), (s * 1.02, -1.50, 1.36), .010, logam(), c, r); C.rbox(f"Van_Spion{s}", (s * 1.03, -1.50, 1.42), (.12, .035, .17), logam(), c, r, .014)
        for y in (-1.42, 1.35): C.cylinder(f"Van_Sepatbor{s}{y}", (s * .80, y, .42), (0, R(90), 0), .42, .22, hitam(), r, c, .02)
        d = C.empty(f"Van_PintuBelakang{s}_Pivot", (s * .84, 2.20, 0), r, c, .1); C.rbox(f"Van_PintuBelakang{s}", (-s * .42, .022, 1.16), (.83, .05, 1.28), b, c, d, .02); C.rbox(f"Van_KacaBelakang{s}", (-s * .42, .050, 1.50), (.50, .02, .34), k, c, d, .008); C.box(f"Van_GagangBelakang{s}", (-s * .76, .058, 1.06), (.03, .03, .15), logam(), c, d, .006)
    C.box("Van_Gril", (0, -2.185, .86), (.92, .02, .20), hitam(), c, r, .008); [C.box(f"Van_GrilBilah{i}", (0, -2.196, .795 + i * .045), (.90, .012, .014), logam(), c, r, .003) for i in range(4)]
    for y, n in ((-2.22, "Depan"), (2.24, "Belakang")): C.rbox(f"Van_Bemper{n}", (0, y, .46), (1.80, .12, .14), logam(), c, r, .04)
    P.lampu_mobil(c, r, "Van", .66, -2.17, 2.215, .86); P.roda(c, r, "Van", (-.82, .82), (-1.42, 1.35), .33, .20)
    for x in (-.62, .62): batang(f"Van_RakRel{x}", (x, -.95, 2.00), (x, 1.95, 2.00), .018, logam(), c, r); [batang(f"Van_RakKaki{x}{y}", (x, y, 1.88), (x, y, 2.00), .014, logam(), c, r) for y in (-.8, .5, 1.8)]
    [batang(f"Van_RakPalang{y}", (-.62, y, 2.00), (.62, y, 2.00), .015, logam(), c, r) for y in (-.8, .5, 1.8)]
    for i, (x, w) in enumerate(((-.34, .038), (-.24, .038), (-.15, .028))): batang(f"Van_Pipa{i}", (x, -1.0, 2.05), (x, 1.95, 2.05), w, M("PipaTembaga", (.50, .20, .09), .32), c, r)
    for x in (.18, .50): batang(f"Van_TanggaRel{x}", (x, -.95, 2.045), (x, 1.9, 2.045), .020, kayu(), c, r)
    [batang(f"Van_TanggaAnak{i}", (.18, -.75 + i * .30, 2.045), (.50, -.75 + i * .30, 2.045), .013, kayu(), c, r) for i in range(9)]
    for s in (-1, 1): C.light(f"Van_CahayaLampu{s}", "SPOT", (s * .66, -2.26, .86), (s * .75, -9, .1), 160, (1, .84, .60), c, spot=58, preset="malam").parent = r


def main():
    for f, tb, pre in (("PROP_tukangledeng", PROPS, "PROP_"), ("VEH_van_ledeng", {"van_ledeng": v_van_ledeng}, "VEH_")):
        C.clear_scene(); C.world((.05, .055, .065))
        for i, (n, fn) in enumerate(tb.items()): P.pasang(fn, pre + n, C.new_col(pre + n), ((i % 6) * 4, (i // 6) * 4, 0))
        if pre == "PROP_": bpy.data.objects["Saluran_Tutup_Pivot"].rotation_euler.x = R(-55)
        for n, a in (("PROP_surat", (.05, -.5, 1)), ("PROP_formulir", (.1, -.6, 1)), ("PROP_map", (.1, -.6, 1)), ("PROP_kloset", (.35, -.7, .75)), ("PROP_tutup_saluran", (.4, -1, .8)), ("PROP_tangan_pelaku", (-.7, .5, 1)), ("PROP_kalender", (.15, -1, .1)), ("PROP_bilik_telepon", (.35, -1, .15)), ("PROP_ember", (.4, -1, .7)), ("VEH_van_ledeng", (.9, -1, .45))):
            if n in bpy.data.collections: bpy.data.collections[n]["arah_qa"] = a
        C.save_blend(C.ASSETS_DIR / f"{f}.blend"); print("@@", f, len(bpy.data.collections), len(bpy.data.objects))


if __name__ == "__main__": main()
