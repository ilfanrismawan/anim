"""Lokasi dukun-as -> assets/SET_*.blend. blender -b --factory-startup -P scripts/build_sets.py -- [jalan_desa ladang_tebu rumah_dukun kantor_polisi pengadilan]
Kamera menghadap +Y. ANCHOR_* = titik tokoh/prop; lampu punya obj["preset"]; GRP_* = kelompok yang dinyalakan/dimatikan per shot.
Pakaian seragam 1997, tanpa lambang resmi, tanpa simbol agama, tanpa jenazah."""
import math, pathlib, random, sys
import bpy
from mathutils import Vector, noise
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import db_clay as C, bt_props as P, bt_sets as BS, build_props as PR  # noqa: E402,E401
R, V = math.radians, P.V; M, SF, G, E, IMG = P.M, P.SF, P.G, P.E, P.IMG
B, anchor, simpan, dinding, meja, batang = BS.B, BS.anchor, BS.simpan, BS.dinding, BS.meja, PR.batang
MALAM, PAGI, SORE = (.010, .014, .028), (.42, .46, .48), (.30, .17, .13)
def mulai(n, d): C.clear_scene(); C.world(d); return C.new_col(f"SET_{n}"), C.new_col(f"LGT_{n}")
def cam(n, loc, tgt, lens=28, preset="utama", dunia=None, sembunyi=""): BS.cam(n, loc, tgt, lens, preset, dunia); bpy.data.objects[f"CAM_QA_{n}"]["sembunyi"] = sembunyi
def pasang(c, n, nama, loc, rz=0, s=1): r = P.pasang(PR.PROPS[n], nama, c, loc, rz); r.scale = (s,) * 3; return r


def tahun97():
    for o in bpy.data.objects:
        if o.name.startswith("KalTahun_1") and not o.name.startswith("KalTahun_1997"): o.hide_render = o.hide_viewport = True


def node_tanah(n, a, b, jejak=None):
    """Tanah dua warna; jejak=(tengah, tepi) memudar dari jalur |x| ke rumput."""
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes["Principled BSDF"]; bs.inputs["Roughness"].default_value = .95; L = nt.links.new
    tc = nt.nodes.new("ShaderNodeTexCoord"); f = nt.nodes.new("ShaderNodeTexNoise"); f.inputs["Scale"].default_value = 18; f.inputs["Detail"].default_value = 8; L(tc.outputs["Object"], f.inputs["Vector"])
    def dua(q): r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .32, .68; r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = [(*[v * k for v in q], 1) for k in (.55, 1.15)]; L(f.outputs[0], r.inputs[0]); return r.outputs[0]
    w = dua(a)
    if jejak:
        g = nt.nodes.new("ShaderNodeTexNoise"); g.inputs["Scale"].default_value = 1.4; L(tc.outputs["Object"], g.inputs["Vector"]); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sp.inputs[0])
        ab = nt.nodes.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; L(sp.outputs[0], ab.inputs[0]); ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; L(g.outputs[0], ad.inputs[0]); ad.inputs[1].default_value = .8; L(ab.outputs[0], ad.inputs[2])
        mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value, mr.inputs[2].default_value = jejak; L(ad.outputs[0], mr.inputs[0]); mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; L(mr.outputs[0], mx.inputs[0]); L(w, mx.inputs[6]); L(dua(b), mx.inputs[7]); w = mx.outputs[2]
    L(w, bs.inputs["Base Color"]); bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .55; bp.inputs["Distance"].default_value = .03; L(f.outputs[0], bp.inputs["Height"]); L(bp.outputs[0], bs.inputs["Normal"]); return m


def grid(n, x0, x1, y0, y1, d, h, m, c):
    nx, ny = round((x1 - x0) / d), round((y1 - y0) / d); vs = [(x0 + i * d, y0 + j * d, h(x0 + i * d, y0 + j * d)) for j in range(ny + 1) for i in range(nx + 1)]; k = nx + 1
    return C.mesh(n, vs, [(j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i) for j in range(ny) for i in range(nx)], m, c, smooth=True)


def rumput(n, c, titik, h, rnd, t=(.06, .2)):
    vs, fs = [], []
    for x, y in titik:
        a, w, q, k = rnd.uniform(0, 6.3), rnd.uniform(.008, .016), h(x, y), len(vs); vs += [(x - w * math.cos(a), y - w * math.sin(a), q - .01), (x + w * math.cos(a), y + w * math.sin(a), q - .01), (x + rnd.uniform(-.07, .07), y + rnd.uniform(-.07, .07), q + rnd.uniform(*t))]; fs.append((k, k + 1, k + 2))
    return C.mesh(n, vs, fs, M("Rumput", (.115, .20, .05), .85), c)


def mesh_tebu(seed):
    """Satu rumpun: 5 batang beruas + daun panjang melengkung. Material 0 batang, 1 buku ruas, 2 daun, 3 daun kering."""
    rnd = random.Random(seed); vs, fs, mt = [], [], []
    for s in range(5):
        a, r0 = s * 1.257 + rnd.uniform(-.4, .4), rnd.uniform(.05, .17); bx, by, H, rad = r0 * math.cos(a), r0 * math.sin(a), rnd.uniform(1.9, 2.5), rnd.uniform(.017, .022); lx, ly = rnd.uniform(-.16, .16), rnd.uniform(-.16, .16); pos = lambda z: Vector((bx + lx * (z / H) ** 2, by + ly * (z / H) ** 2, z)); zs, z = [], 0
        while z < H: zs += [(z, 1.0, 0), (z + .012, 1.22, 1), (z + .026, 1.0, 0)]; z += .17
        k0 = len(vs)
        for z, q, _ in zs: p = pos(z); vs += [(p.x + rad * q * math.cos(i * 1.047), p.y + rad * q * math.sin(i * 1.047), p.z) for i in range(6)]
        for j in range(len(zs) - 1):
            for i in range(6): fs.append((k0 + j * 6 + i, k0 + j * 6 + (i + 1) % 6, k0 + j * 6 + 6 + (i + 1) % 6, k0 + j * 6 + 6 + i)); mt.append(1 if j % 3 != 2 else 0)
        for j in range(11):
            kering = j < 3; z = H * (.38 + .10 * j) if kering else H * (.72 + .035 * (j - 3)); az = j * 2.4 + rnd.uniform(-.3, .3); d, sd = Vector((math.cos(az), math.sin(az), 0)), Vector((-math.sin(az), math.cos(az), 0)); p = pos(min(z, H)); Lg, up = (rnd.uniform(.5, .8), .15) if kering else (rnd.uniform(.85, 1.35), rnd.uniform(1.1, 1.9)); k = len(vs)
            for q in range(8): t = q / 7; cc = p + d * Lg * t * (.75 if kering else .8) + Vector((0, 0, up * t * .8 - (1.0 if kering else 1.25) * up * t * t - (.4 * t * t if kering else 0))); w = .024 * (1 - t) ** .6 * (.35 + 1.3 * min(1, t * 3)) + .001; vs += [cc - sd * w, cc + sd * w]
            for q in range(7): fs.append((k + q * 2, k + q * 2 + 1, k + q * 2 + 3, k + q * 2 + 2)); mt.append(3 if kering else 2)
    me = bpy.data.meshes.new(f"Tebu{seed}"); me.from_pydata([tuple(v) for v in vs], [], fs)
    for m in (M("TebuBatang", (.25, .27, .085), .6), M("TebuRuas", (.20, .11, .06), .7), M("TebuDaun", (.10, .21, .045), .65), M("TebuKering", (.38, .27, .12), .85)): me.materials.append(m)
    me.polygons.foreach_set("material_index", mt); me.polygons.foreach_set("use_smooth", [True] * len(fs)); return me


def tebu(c, titik, h, rnd, ms):
    for i, (x, y) in enumerate(titik):
        o = bpy.data.objects.new(f"{c.name}_Tebu{i}", ms[i % len(ms)]); x += rnd.uniform(-.10, .10); y += rnd.uniform(-.12, .12); o.location = (x, y, h(x, y) - .02); o.rotation_euler = (R(rnd.uniform(-4, 4)), R(rnd.uniform(-4, 4)), rnd.uniform(0, 6.3)); s = rnd.uniform(.88, 1.14); o.scale = (s, s, s * rnd.uniform(.95, 1.1)); c.objects.link(o)


def pisang(c, n, x, y, z0, rnd):
    C.cone(f"{n}_Btg", (x, y, z0 + .8), (0, 0, 0), .13, .08, 1.7, M("PisangBatang", (.30, .32, .13), .7), None, c, 14); vs, fs = [], []
    for k in range(8):
        a, Lg, up = k * .785 + rnd.uniform(-.2, .2), rnd.uniform(1.2, 1.7), rnd.uniform(.5, 1.1); d, sd = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0)); b0 = len(vs)
        for q in range(9): t = q / 8; p = Vector((x, y, z0 + 1.6)) + d * Lg * t + Vector((0, 0, up * t * 1.5 - 1.75 * up * t * t)); w = .21 * math.sin(math.pi * min(1, t * .93 + .06)) ** .7; vs += [p - sd * w - Vector((0, 0, .06)), p, p + sd * w - Vector((0, 0, .06))]
        for q in range(8): o = b0 + q * 3; fs += [(o, o + 1, o + 4, o + 3), (o + 1, o + 2, o + 5, o + 4)]
    C.mesh(f"{n}_Daun", vs, fs, M("PisangDaun", (.14, .31, .065), .55), c, smooth=True)


def cahaya_luar(l, sore=(8, 3, 4.5)):
    C.light("Matahari_Pagi", "SUN", (-6, -5, 8), (0, 0, 0), 2.6, (1, .90, .74), l, preset="pagi"); C.light("Matahari_Sore", "SUN", sore, (0, 0, 0), 3.4, (1, .50, .22), l, preset="sore"); C.light("Isi_Sore", "SUN", (-4, -8, 8), (0, 0, 0), .55, (.50, .56, 1), l, preset="sore"); C.light("Bulan", "SUN", (-5, 9, 9), (0, 0, 0), 1.0, (.42, .56, 1), l, preset="malam")
    for n in ("Matahari_Pagi", "Matahari_Sore", "Isi_Sore", "Bulan"): bpy.data.objects[n].data.angle = R(4)


# ------------------------------------------------------------ 1. jalan desa + rumah dukun dari luar
def seng(): return SF("AtapSeng", (.27, .20, .17), "fabric", .55, scale=.12)
def rumah(c, n, x, y, rz, warna, z=0, pintu=True, nyala=True):
    """Rumah 90-an: setengah tembok, papan, atap seng, teras. Muka lokal -Y."""
    r = C.empty(f"{n}_Root", (x, y, z), None, c, .3); r.rotation_euler.z = R(rz); b = lambda k, l, s, m, bv=.008, rot=(0, 0, 0): C.box(f"{n}_{k}", l, s, m, c, r, bv, rot)
    pp, tb, kx = SF(f"Papan_{n}", warna, "wood", .8, scale=.5), SF("TembokKapur", (.52, .49, .40), "plaster", .95), P.kayu(); b("Pondasi", (0, -.6, .15), (5.6, 5.6, .30), M("Semen", (.30, .29, .27), .9), .02)
    b("Kiri", (-2.55, .7, 1.65), (.10, 3.0, 2.7), pp); b("Kanan", (2.55, .7, 1.65), (.10, 3.0, 2.7), pp); b("Belakang", (0, 2.2, 1.65), (5.2, .10, 2.7), pp); mb = M("DalamGelap", (.03, .024, .02), .95); b("Sekat", (0, .3, 1.65), (5.0, .04, 2.7), mb)
    for i, (u0, u1) in enumerate(((-2.6, -.50), (.50, 2.6))):
        u = (u0 + u1) / 2; w = u1 - u0; b(f"Tembok{i}", (u, -.8, .75), (w, .12, .90), tb); b(f"List{i}", (u, -.87, 1.21), (w, .05, .05), kx)
        for q, (lo, hi) in enumerate(((1.2, 1.35), (2.25, 3.0))): b(f"PapanIsi{i}{q}", (u, -.8, (lo + hi) / 2), (w, .08, hi - lo), pp)
        for q, (a, d) in enumerate(((u0, u - .55), (u + .55, u1))): b(f"PapanSisi{i}{q}", ((a + d) / 2, -.8, 1.8), (d - a, .08, .92), pp)
        b(f"JendelaCahaya{i}", (u, -.72, 1.8), (1.1, .02, .9), E("JendelaHangat", (1, .52, .20), 1.7) if nyala else mb, 0)
        for q in (-.55, 0, .55): b(f"Kusen{i}{q}", (u + q, -.82, 1.8), (.06, .11, .96), kx)
        for q in (1.33, 2.27): b(f"Ambang{i}{q}", (u, -.83, q), (1.2, .14, .06), kx)
        for q in range(6): b(f"Teralis{i}{q}", (u - .46 + q * .184, -.80, 1.8), (.02, .02, .9), kx, 0)
    for k in range(24):   # nat papan
        x = -2.5 + k * .2175
        for i, (lo, hi) in enumerate(((1.24, 2.98),) if .5 < abs(x) < .98 or abs(x) > 2.12 else ((2.36, 2.98),)): b(f"Nat{k}{i}", (x, -.845, (lo + hi) / 2), (.014, .02, hi - lo), kx, 0)
        if k < 14: [b(f"NatSisi{k}{q}", (q * 2.605, -.75 + k * .2175, 1.65), (.02, .014, 2.65), kx, 0) for q in (-1, 1)]
    b("BalokTeras", (0, -3.15, 2.80), (5.2, .10, .10), kx)
    b("AtasPintu", (0, -.8, 2.65), (1.0, .08, .7), pp)
    for q in (-.5, .5): b(f"KusenPintu{q}", (q, -.82, 1.3), (.08, .13, 2.0), kx)
    b("KusenAtas", (0, -.82, 2.32), (1.08, .13, .08), kx); p = C.empty(f"{n}_Pintu_Pivot", (-.46, -.80, .30), r, c, .1); d = SF("DaunPintu", (.16, .20, .17), "wood", .6); C.box(f"{n}_DaunPintu", (.46, 0, .99), (.92, .05, 1.98), d, c, p, .008)
    for q in (.50, 1.42): C.box(f"{n}_PanelPintu{q}", (.46, -.03, q), (.66, .02, .66), kx, c, p, .008)
    C.sphere(f"{n}_Gagang", (.83, -.05, .98), (.028,) * 3, PR.kuningan(), p, c, 1)
    for q in (-2.5, -.85, .85, 2.5): b(f"Tiang{q}", (q, -3.15, 1.53), (.11, .11, 2.55), kx)
    for q in (-1.67, 1.67): b(f"PagarTeras{q}", (q, -3.15, .95), (1.6, .05, .06), kx); [b(f"Jeruji{q}{k}", (q - .66 + k * .22, -3.15, .62), (.035, .035, .62), kx, .003) for k in range(7)]
    for s, l, w, a in (("Belakang", (0, 1.05, 3.62), 3.55, -20), ("Depan", (0, -1.75, 3.40), 3.85, 23)): b(f"Atap{s}", l, (6.3, w, .05), seng(), .004, (R(a), 0, 0)); 
    for i in range(24): b(f"GelombangD{i}", (-3.0 + i * .261, -1.75, 3.435), (.045, 3.85, .035), seng(), .010, (R(23), 0, 0))
    b("Bubungan", (0, -.12, 4.17), (6.35, .24, .07), seng()); 
    for s in (-1, 1): o = C.mesh(f"{n}_Gewel{s}", [(s * 2.55, -.85, 2.98), (s * 2.55, 2.25, 2.98), (s * 2.55, -.1, 4.12)], [(0, 1, 2)], pp, c, r); o.modifiers.new("S", "SOLIDIFY").thickness = .06
    o = C.mesh(f"{n}_GewelTeras", [(-2.6, -.85, 2.98), (2.6, -.85, 2.98), (2.6, -.85, 3.72), (-2.6, -.85, 3.72)], [(0, 1, 2, 3)], pp, c, r); b("Tangga", (0, -3.62, .08), (1.4, .42, .16), M("Semen", (.30, .29, .27), .9), .02); C.sphere(f"{n}_Bohlam", (0, -2.0, 2.62), (.045,) * 3, E("BohlamTeras", (1, .62, .26), 16 if nyala else .02), r, c, 1); batang(f"{n}_Kabel", (0, -2.0, 2.65), (0, -2.0, 3.3), .006, P.hitam(), c, r, 6); return r
def bangku(c, n, loc, rz, w=1.5):
    r = C.empty(n, loc, None, c, .1); r.rotation_euler.z = R(rz); k = P.kayu(); C.box(f"{n}_Atas", (0, 0, .355), (w, .34, .045), k, c, r, .01)
    for s in (-1, 1): C.box(f"{n}_Kaki{s}", (s * (w / 2 - .14), 0, .17), (.06, .28, .34), k, c, r, .006)
    return r
def h_jalan(x, y): a = max(0, abs(x) - 1.7); return min(1, a / 1.5) * (.06 + .09 * noise.noise(Vector((x * .4, y * .4, 0)))) + .014 * noise.noise(Vector((x * 2, y * 2, 3))) - .03 * math.exp(-((abs(x) - .7) / .16) ** 2)
def jalan_desa():
    c, l = mulai("JalanDesa", SORE); rnd = random.Random(4); grid("Tanah", -14, 14, -14, 30, .25, h_jalan, node_tanah("DB_TanahJalan", (.30, .185, .11), (.10, .15, .045), (1.75, 2.5)), c); C.plane("TanahJauh", (0, 0, -.10), (240, 240), M("HijauJauh", (.06, .10, .04), .95), c)
    rumput("Rumput", c, [(rnd.choice((-1, 1)) * (1.9 + abs(rnd.gauss(0, 1.5))), rnd.uniform(-10, 24)) for _ in range(5200)], h_jalan, rnd)
    rumah(c, "RumahDukun", 6.6, 7, -90, (.20, .13, .085), .06); rumah(c, "RumahTetangga", -7.4, 13.5, 90, (.16, .22, .20), .06); bangku(c, "BangkuTeras", (4.55, 8.7, .36), -90)
    ms = [mesh_tebu(i) for i in range(4)]; g = C.new_col("GRP_TebuJalan"); tebu(g, [(x, y) for x in (-3.4, -4.3, -5.2, -6.1) for y in [-9 + k * .8 for k in range(23)]] + [(x, y) for x in (3.4, 4.3, 5.2, 6.1) for y in [-9 + k * .8 for k in range(13)]] + [(x, y) for x in (3.6, 4.5, 5.4) for y in [13 + k * .8 for k in range(17)]], h_jalan, rnd, ms)
    for i, (x, y) in enumerate(((3.3, 2.8), (3.3, 11.4), (-3.2, 10.2), (-3.4, 17.5))): pisang(c, f"Pisang{i}", x, y, h_jalan(x, y), rnd)
    kb = P.hitam(); prev = None
    for i, y in enumerate((-6, 5.0, 16, 27)):
        C.cone(f"TiangListrik{i}", (-2.6, y, 3.1), (0, 0, 0), .10, .07, 6.3, M("TiangBeton", (.36, .35, .32), .9), None, c, 14); B(f"LenganListrik{i}", (-2.6, y, 5.9), (1.1, .07, .08), P.kayu(), c)
        if i in (1, 2): batang(f"LampuJalan_Lengan{i}", (-2.6, y, 4.3), (-1.7, y, 4.5), .02, PR.karat(), c, None); C.cone(f"LampuJalan_Tudung{i}", (-1.65, y, 4.48), (0, 0, 0), .19, .05, .12, PR.karat(), None, c); C.sphere(f"LampuJalan_Bohlam{i}", (-1.65, y, 4.40), (.06,) * 3, E("BohlamJalan", (1, .70, .36), 14), None, c, 1); C.light(f"LampuJalan{i}", "SPOT", (-1.65, y, 4.35), (-1.2, y, 0), 380, (1, .66, .34), l, spot=110, preset="malam")
        if prev is not None:
            for s in (-.5, .5): pt = [Vector((-2.6 + s, prev + (y - prev) * t / 8, 5.97 - .5 * math.sin(math.pi * t / 8))) for t in range(9)]; [batang(f"Kabel{i}{s}{t}", pt[t], pt[t + 1], .011, kb, c, None, 5) for t in range(8)]
        prev = y
    dn = [M(f"TajukPohon{k}", q, .9) for k, q in enumerate(((.045, .10, .035), (.065, .14, .04), (.035, .08, .04)))]
    for i, (x, y, s) in enumerate(((-11, 6, 1.5), (-10, 20, 1.6), (10.5, 15, 1.7), (11.5, -1, 1.4), (-4.5, 27, 1.4), (6, 28, 1.6), (0, 34, 2.0))):
        C.cone(f"Batang{i}", (x, y, 1.6 * s), (0, R(rnd.uniform(-5, 5)), 0), .22 * s, .11 * s, 3.4 * s, P.kayu(), None, c, 12)
        for k in range(6): C.sphere(f"Tajuk{i}{k}", (x + rnd.uniform(-1, 1) * s, y + rnd.uniform(-1, 1) * s, (3.2 + rnd.uniform(-.3, 1.1)) * s), tuple(rnd.uniform(.7, 1.1) * s for _ in range(3)), dn[k % 3], None, c, 1, segs=14, rings=9)
    cahaya_luar(l, (-9, 9, 4.5)); C.light("LampuTeras", "POINT", (4.6, 7, 2.6), (0, 0, 0), 60, (1, .60, .26), l, preset="utama"); C.light("Isi_Rumah", "AREA", (1.0, 5, 3.2), (4.4, 7, 1.4), 30, (.55, .66, 1), l, 3, preset="malam")
    for n, p, z in (("Becak_Jalan", (-.2, -3, 0), 180), ("Becak_DepanRumah", (.6, 5.6, 0), 180), ("Penumpang_Turun", (2.3, 6.4, .05), 90), ("Maneh_Sendiri", (0, -1, 0), 0), ("Dukun_Pintu", (5.4, 7, .36), -90), ("Polisi1", (2.9, 6.5, .06), 90), ("Polisi2", (2.8, 7.7, .06), 90), ("Warga1", (4.3, 8.3, .36), -90), ("Warga2", (3.1, 5.4, .06), 90), ("Warga3", (2.6, 8.8, .06), 90), ("Dukun_Ditangkap", (3.0, 7.0, .06), -90)): anchor(c, n, p, z)
    cam("1_jalan_sore", (.9, -6.5, 1.1), (.3, 6, 1.9), 30, "sore"); cam("2_rumah_malam", (-1.6, 3.6, 1.5), (5.2, 7.2, 1.9), 26, "malam", MALAM); cam("3_teras_pagi", (.6, 9.8, 1.6), (4.9, 7.2, 1.35), 32, "pagi", PAGI); simpan("jalan_desa")


# ------------------------------------------------------------ 2. ladang tebu (utuh / digali / 42 lilin)
LUBANG = [(-2.6, 4.6), (0, 4.9), (2.6, 4.6), (-2.5, 7.4), (.2, 7.6), (2.7, 7.3), (-1.3, 10.0), (1.6, 10.1)]
def h_ladang(x, y): return .04 * noise.noise(Vector((x * .5, y * .5, 1))) + (.05 * math.cos(x * 2 * math.pi / .95) if abs(x) > .75 else 0)
def h_gali(x, y):
    z = .05 * noise.noise(Vector((x * 1.4, y * 1.4, 4)))
    for a, b in LUBANG:
        dx, dy = abs(x - a) - .42, abs(y - b) - .62; d = max(dx, dy); z -= .55 * max(0, min(1, .5 - d / .16)); q = ((x - a - .78) / .30) ** 2 + ((y - b) / .55) ** 2; z += .34 * math.exp(-q) * (1 + .5 * noise.noise(Vector((x * 5, y * 5, 2))))
    return z
def ladang_tebu():
    c, l = mulai("LadangTebu", PAGI); rnd = random.Random(9); g0, g1, g2 = (C.new_col(n) for n in ("GRP_LadangUtuh", "GRP_LadangGalian", "GRP_42Lilin")); tn = node_tanah("DB_TanahLadang", (.20, .125, .075), (.17, .14, .07), (.6, 1.3)); gl = node_tanah("DB_TanahGalian", (.22, .125, .070), None)
    for i, (x0, x1, y0, y1) in enumerate(((-14, 14, -12, 3), (-14, -4, 3, 11.5), (4, 14, 3, 11.5), (-14, 14, 11.5, 22))): grid(f"Tanah{i}", x0, x1, y0, y1, .25, h_ladang, tn, c)
    grid("Tanah_Utuh", -4, 4, 3, 11.5, .25, h_ladang, tn, g0); grid("Tanah_Galian", -4.05, 4.05, 2.95, 11.55, .07, h_gali, gl, g1); C.plane("TanahJauh", (0, 0, -.80), (240, 240), M("HijauJauh", (.06, .10, .04), .95), c)
    ms = [mesh_tebu(i + 10) for i in range(5)]; xs = [s * (1.05 + .95 * k) for k in range(9) for s in (-1, 1)]; ys = [-9 + .72 * k for k in range(38)]; semua = [(x, y) for x in xs for y in ys]; tengah = lambda x, y: abs(x) < 4.2 and 2.8 < y < 11.7
    tebu(c, [q for q in semua if not tengah(*q)] + [(x, 13 + .7 * j) for x in (-.4, .4) for j in range(6)], h_ladang, rnd, ms); tebu(g0, [q for q in semua if tengah(*q)], h_ladang, rnd, ms)
    rumput("Rumput", c, [(rnd.gauss(0, 1) * .9 + rnd.choice((-1, 1)) * .7, rnd.uniform(-9, 3)) for _ in range(1500)], h_ladang, rnd, (.04, .13))
    for i, (x, y, z) in enumerate(((-.0, 3.25, 0), (-3.7, 6.2, 90), (3.75, 8.4, 90))): pasang(g1, "garis_polisi", f"GarisPolisi{i}", (x, y, 0), z)
    pasang(g1, "sekop", "Sekop1", (-1.75, 5.4, .02)).rotation_euler = (R(-14), R(10), R(20)); pasang(g1, "cangkul", "Cangkul1", (1.5, 6.3, .02)).rotation_euler = (R(-8), R(-12), R(-30)); pasang(g1, "lampu_sorot", "LampuSorot1", (-3.4, 9.6, 0), 40); pasang(g1, "lampu_sorot", "LampuSorot2", (3.4, 5.9, 0), -110)
    # 42 lilin (6 x 7), penghormatan pengganti gambar korban; hitung sebenarnya disimpan di properti
    pl = C.new_col("ASLI_Lilin"); P.pasang(PR.PROPS["lilin"], "Lilin_Asli", pl); k = 0
    for j in range(7):
        for i in range(6):
            x, y = -1.75 + i * .7 + (.35 if j % 2 else 0) - .17, 3.6 + j * .72
            for o in pl.objects:
                if o.type == "MESH": q = o.copy(); q.name = f"L42_{k:02d}_{o.name}"; q.parent = None; q.location = Vector((x, y, h_ladang(x, y) + .02)) + Vector(o.location) * 1.5; q.scale = (1.5,) * 3; g2.objects.link(q)
            k += 1
            if i % 2 == 0 and j % 2 == 0: ob = C.light(f"L42_Cahaya{i}{j}", "POINT", (x + .35, y + .3, .42), (0, 0, 0), 5, (1, .55, .20), g2, preset="lilin"); ob.data.shadow_soft_size = .08
    grid("Tanah_Lilin", -4.05, 4.05, 2.95, 11.55, .15, h_ladang, tn, g2)
    g2["jumlah_lilin"] = k; bpy.context.scene.collection.children.unlink(pl); [bpy.data.objects.remove(o) for o in list(pl.objects)]; bpy.data.collections.remove(pl)
    cahaya_luar(l); C.light("Isi_Pagi", "AREA", (0, -4, 6), (0, 4, 1), 160, (.75, .85, 1), l, 6, preset="pagi"); C.light("Isi_Lilin", "AREA", (0, 0, 5), (0, 6, 0), 45, (.40, .52, 1), l, 5, preset="lilin")
    for n, p, z in (("Maneh_Jalur", (0, -1.5, 0), 180), ("Polisi1", (-.9, 2.5, 0), 180), ("Polisi2", (1.0, 2.6, 0), 180), ("Selendang_Tanah", (.35, 1.2, .03), 20), ("Penggali1", (-1.2, 6.2, 0), 150), ("Penggali2", (1.4, 8.8, 0), -40), ("Maneh_Lilin", (0, 2.3, 0), 180)): anchor(c, n, p, z)
    cam("1_jalur_pagi", (.15, -6.2, 1.25), (0, 4, 1.5), 28, "pagi", None, "GRP_LadangGalian,GRP_42Lilin"); cam("2_galian_malam", (0, 1.2, 3.1), (.1, 7.2, .2), 24, "malam", MALAM, "GRP_LadangUtuh,GRP_42Lilin"); cam("3_lilin", (0, .2, 2.5), (0, 6.2, .3), 28, "lilin", MALAM, "GRP_LadangUtuh,GRP_LadangGalian"); cam("4_malam", (-.2, -5.2, .6), (.1, 4, 2.1), 24, "malam", MALAM, "GRP_LadangGalian,GRP_42Lilin"); simpan("ladang_tebu")


# ------------------------------------------------------------ 3. ruang tamu rumah dukun
def tirai(c, n, x, y, w, h, m, par=None):
    vs, fs, N = [], [], 60
    for j in range(9):
        for i in range(N + 1): u, v = i / N, j / 8; vs.append(((u - .5) * w * (.92 + .08 * v), .035 * math.sin(u * 44) * (.55 + .45 * (1 - v)), v * h))
    for j in range(8):
        for i in range(N): q = j * (N + 1) + i; fs.append((q, q + 1, q + N + 2, q + N + 1))
    o = C.mesh(n, vs, fs, m, c, par, (x, y, .04), True); o.modifiers.new("S", "SOLIDIFY").thickness = .008; return o
def rumah_dukun():
    c, l = mulai("RumahDukun", (.012, .011, .012)); W, T = SF("DindingPapan", (.17, .115, .075), "wood", .85, scale=.45), SF("TrimPapan", (.10, .06, .035), "wood", .65)
    B("Lantai", (0, 0, -.02), (5.2, 5.0, .04), SF("LantaiSemen", (.20, .185, .165), "plaster", .8), c, 0); B("Plafon", (0, .4, 2.72), (5.2, 4.2, .04), SF("PlafonTriplek", (.20, .16, .12), "plaster", .95), c, 0)
    dinding(c, "DindingBelakang", (-2.5, 2.4), (2.5, 2.4), 2.7, W, T, [(2.85, 3.80, 0, 2.05)]); dinding(c, "DindingKiri", (-2.5, -2.4), (-2.5, 2.4), 2.7, W, T, [(1.7, 2.8, 1.05, 2.05)]); dinding(c, "DindingKanan", (2.5, 2.4), (2.5, -2.4), 2.7, W, T, [(2.6, 3.55, 0, 2.05)])
    for i in range(16): B(f"SambungPapan{i}", (-2.35 + i * .31, 2.392, 1.85), (.012, .012, 1.65), T, c, 0)
    kn = SF("KainTirai", (.21, .075, .045), "fabric", .9, scale=.6); tirai(c, "Tirai_Belakang", .82, 2.40, 1.05, 2.0, kn); C.cylinder("Tirai_Rel", (.82, 2.36, 2.08), (0, R(90), 0), .012, 1.2, PR.kuningan(), None, c); B("Lorong_Gelap", (.82, 3.0, 1.1), (1.6, .05, 2.4), M("DalamGelap", (.03, .024, .02), .95), c, 0)
    B("Jendela_Langit", (-2.68, -.15, 1.55), (.02, 1.2, 1.1), E("LangitMalam", (.10, .16, .30), .7), c, 0)
    for y in (-.70, -.15, .40): B(f"Jendela_Kusen{y}", (-2.52, y, 1.55), (.10, .05, 1.0), T, c)
    for z in (1.04, 1.55, 2.06): B(f"Jendela_Ambang{z}", (-2.51, -.15, z), (.12, 1.18, .05), T, c)
    p = C.empty("PintuDepan_Pivot", (2.53, -.18, 0), None, c, .1); C.box("PintuDepan", (0, -.47, 1.02), (.05, .92, 2.02), SF("DaunPintu", (.16, .20, .17), "wood", .6), c, p, .008); C.sphere("PintuDepan_Gagang", (-.05, -.85, 1.0), (.028,) * 3, PR.kuningan(), p, c, 1)
    tk = SF("Tikar", (.42, .31, .15), "fabric", .9, scale=.25); o = C.sheet("Tikar", 2.7, 1.9, tk, c, None, (-.2, .1, .012), z=lambda u, v: .006 * math.sin(u * 7) * math.sin(v * 5)); [B(f"Tikar_List{s}", (-.2, .1 + s * .93, .016), (2.7, .06, .008), M("TikarList", (.30, .06, .04), .9), c, .002) for s in (-1, 1)]
    k = P.kayu(); C.rbox("MejaPendek_Atas", (-.2, .45, .34), (1.15, .62, .05), k, c, None, .015)
    for sx in (-1, 1):
        for sy in (-1, 1): C.rbox(f"MejaPendek_Kaki{sx}{sy}", (-.2 + sx * .48, .45 + sy * .22, .165), (.07, .07, .32), k, c, None, .01)
    pasang(c, "petromaks", "Petromaks", (.18, .50, .365), 0, 1.15)
    kr = M("Keramik", (.66, .62, .52), .35)
    for i, (x, y) in enumerate(((-.42, .32), (-.60, .55))): C.lathe(f"Gelas{i}", [(.0, .0), (.030, .002), (.036, .07), (.033, .07), (.028, .008), (0, .008)], kr, None, c, 28, subsurf=1).location = (x, y, .366)
    C.lathe("Teko", [(.0, 0), (.06, .003), (.085, .05), (.075, .11), (.035, .14), (.012, .155), (0, .158)], kr, None, c, 32, subsurf=1).location = (-.22, .60, .366)
    # lemari dua pintu; isinya peti baju dan perhiasan
    r = C.empty("Lemari_Root", (-1.55, 2.08, 0), None, c, .1); kl = SF("KayuLemari", (.17, .085, .045), "wood", .5)
    for n, a, s in (("Kiri", (-.52, 0, .95), (.035, .52, 1.9)), ("Kanan", (.52, 0, .95), (.035, .52, 1.9)), ("Belakang", (0, .25, .95), (1.04, .02, 1.9)), ("Atas", (0, 0, 1.90), (1.12, .58, .05)), ("Bawah", (0, 0, .08), (1.04, .52, .05)), ("Rak", (0, .01, .82), (1.02, .48, .03))): C.box(f"Lemari_{n}", a, s, kl, c, r, .006)
    for s in (-1, 1): q = C.empty(f"Lemari_Pintu{'R' if s > 0 else 'L'}_Pivot", (s * .515, -.265, .11), r, c, .06); C.box(f"Lemari_Daun{s}", (-s * .255, 0, .88), (.505, .03, 1.75), kl, c, q, .006); [C.box(f"Lemari_Panel{s}{z}", (-s * .255, -.018, z), (.36, .015, .66), T, c, q, .008) for z in (.48, 1.27)]; C.sphere(f"Lemari_Kenop{s}", (-s * .46, -.035, .86), (.018,) * 3, PR.kuningan(), q, c, 1)
    pt = pasang(c, "kotak_bukti", "PetiBukti", (-1.55, 2.05, .84), 0, 1.0); bpy.data.objects["Peti_Tutup_Pivot"].rotation_euler.x = 0
    for i, x in enumerate((1.45, 2.05)): kursi_kayu(c, f"KursiTamu{i}", (x, 1.75, 0), 0)
    bangku(c, "BangkuTunggu", (-2.15, -1.1, 0), 90, 1.6); B("Rak_Dinding", (1.75, 2.30, 1.55), (1.0, .20, .03), k, c); rn = random.Random(3)
    for i in range(6): C.lathe(f"Botol{i}", [(0, 0), (.03, .002), (.032, .10), (.012, .135), (.013, .165), (0, .166)], G(f"BotolKaca{i % 3}", ((.05, .10, .06), (.16, .08, .03), (.10, .12, .13))[i % 3], .15), None, c, 24, subsurf=1).location = (1.35 + i * .155, 2.30, 1.566)
    pasang(c, "kalender_tahun", "KalenderDinding", (-.35, 2.375, 1.45)); tahun97(); C.light("Isi_Dingin", "AREA", (-2.2, -.2, 1.7), (.3, .3, .8), 12, (.42, .56, 1), l, 1.0); C.light("Isi_Depan", "AREA", (.6, -2.2, 2.3), (0, 1.2, .9), 17, (1, .74, .52), l, 1.6); C.light("Tepi_Dukun", "AREA", (1.7, 2.0, 2.3), (-.2, .9, .9), 14, (.50, .62, 1), l, .7); C.light("LampuGeledah", "AREA", (-.6, -.8, 2.5), (-1.5, 2.0, .9), 38, (1, .92, .80), l, .8, preset="geledah")
    for n, a, z in (("Dukun_Duduk", (-.2, 1.10, 0), 0), ("Penumpang_Duduk", (-.2, -.35, 0), 180), ("Polisi1", (1.0, -.5, 0), 150), ("Polisi2", (.35, -1.0, 0), 170), ("Polisi_Lemari", (-1.0, 1.1, 0), 165), ("Dukun_Berdiri", (.75, 1.6, 0), 0), ("Warga_Tunggu1", (-2.1, -1.4, 0), 90), ("Warga_Tunggu2", (-2.1, -.8, 0), 90)): anchor(c, n, a, z)
    cam("1_ruang", (1.15, -2.25, 1.45), (-.35, 1.6, 1.0), 24); cam("2_meja", (-1.4, -.75, 1.0), (.25, 1.1, .75), 32); cam("3_lemari", (-.55, .1, 1.45), (-1.6, 2.1, 1.0), 28, "geledah"); simpan("rumah_dukun")


def kursi_kayu(c, n, loc, rz):
    r = C.empty(n, loc, None, c, .1); r.rotation_euler.z = R(rz); k = SF("KayuKursi", (.26, .14, .07), "wood", .55); C.rbox(f"{n}_Dudukan", (0, 0, .36), (.44, .42, .04), k, c, r, .015)
    for sx in (-1, 1): C.rbox(f"{n}_KakiD{sx}", (sx * .19, -.18, .17), (.04, .04, .34), k, c, r, .008); C.rbox(f"{n}_KakiB{sx}", (sx * .19, .19, .46), (.04, .04, .92), k, c, r, .008)
    for z in (.62, .74, .87): C.rbox(f"{n}_Sandar{z}", (0, .19, z), (.40, .022, .07), k, c, r, .008)
    return r


# ------------------------------------------------------------ 4. kantor polisi 1997
def kantor_polisi():
    c, l = mulai("KantorPolisi97", (.012, .014, .018)); W, T = SF("TembokKantor", (.40, .42, .33), "plaster", .92), SF("TrimKantor97", (.13, .17, .12), "wood", .6)
    B("Lantai", (0, 0, -.02), (5.4, 5.0, .04), SF("TegelAbu", (.27, .25, .20), "tile", .6, color2=(.12, .11, .10), scale=.75), c, 0); B("Plafon", (0, .5, 2.82), (5.4, 4, .04), SF("PlafonK", (.38, .37, .33), "plaster", .95), c, 0)
    dinding(c, "DindingBelakang", (-2.6, 2.4), (2.6, 2.4), 2.8, W, T); dinding(c, "DindingKiri", (-2.6, -2.4), (-2.6, 2.4), 2.8, W, T, [(.5, 1.4, 0, 2.1)]); dinding(c, "DindingKanan", (2.6, 2.4), (2.6, -2.4), 2.8, W, T, [(1.3, 2.7, 1.05, 2.25)])
    B("Jendela_Langit", (2.82, .4, 1.65), (.02, 1.5, 1.4), E("LangitSiang", (.52, .60, .62), 1.1), c, 0); [B(f"Jendela_Kusen{y}", (2.61, y, 1.65), (.09, .05, 1.2), T, c) for y in (-.30, .4, 1.10)]; [B(f"Jendela_Ambang{z}", (2.60, .4, z), (.12, 1.48, .05), T, c) for z in (1.05, 2.25)]
    kc = G("KacaNako", (.55, .66, .64), .08); [B(f"Nako{i}{y}", (2.60, y, 1.15 + i * .115), (.10, .64, .008), kc, c, .001, (0, R(38), 0)) for i in range(10) for y in (.05, .75)]
    B("Pintu", (-2.62, -1.45, 1.04), (.05, .88, 2.06), P.kayu(), c, .01); C.sphere("Pintu_Gagang", (-2.55, -1.12, 1.0), (.03,) * 3, PR.kuningan(), None, c, 1)
    pasang(c, "papan_benang", "PapanBenang", (-1.15, 2.345, 1.05), 0, 1.0); pasang(c, "kalender_tahun", "KalenderKantor", (.42, 2.375, 1.45))
    for i, x in enumerate((1.05, 1.62, 2.19)):
        C.rbox(f"LemariArsip{i}", (x, 2.10, .68), (.54, .52, 1.36), M("BajaHijau", (.17, .22, .19), .45), c, None, .012)
        for j in range(4): q = C.empty(f"LemariArsip{i}_Laci{j}_Pivot", (x, 1.835, .19 + j * .33), None, c, .04); C.rbox(f"LemariArsip{i}_Muka{j}", (0, 0, 0), (.48, .02, .30), M("BajaHijauMuka", (.22, .275, .235), .45), c, q, .008); C.box(f"LemariArsip{i}_Tarik{j}", (0, -.018, .05), (.14, .02, .022), P.logam(), c, q, .004); C.box(f"LemariArsip{i}_Kartu{j}", (0, -.012, -.04), (.10, .004, .05), P.kertas(), c, q, 0)
    pasang(c, "arsip", "TumpukanArsip", (1.62, 2.08, 1.36), 0, .8)
    meja(c, "MejaPolisi", (.55, .15, 0), 1.55, .78, 0); pasang(c, "mesin_tik", "MesinTik", (.62, .20, .755), 180); pasang(c, "laporan", "LaporanMeja", (.02, .02, .758), -8, .8); P.pasang(P.p_telepon, "Telepon", c, (1.15, .28, .757), -160); P.pasang(P.p_lampu, "LampuMeja", c, (-.05, .40, .757), 150)
    tahun97(); C.light("LampuMeja_Isi", "SPOT", (.35, .75, 1.75), (.62, .15, .80), 30, (1, .78, .50), l, spot=60, preset="malam"); bpy.data.objects["Lampu_Cahaya"]["preset"] = "malam"; kursi_kayu(c, "KursiPolisi", (.62, .92, 0), 0); kursi_kayu(c, "KursiSaksi", (.55, -.72, 0), 180); kursi_kayu(c, "KursiPinggir", (-2.2, .6, 0), 90)
    k = C.empty("Kipas_Pivot", (.2, .2, 2.52), None, c, .1); C.cylinder("Kipas_Tiang", (.2, .2, 2.68), (0, 0, 0), .018, .26, P.logam(), None, c); C.cylinder("Kipas_Mesin", (0, 0, 0), (0, 0, 0), .10, .09, M("KremKipas", (.50, .47, .38), .5), k, c, .015)
    for i in range(3): a = i * 2.094; C.rbox(f"Kipas_Daun{i}", (.42 * math.cos(a), .42 * math.sin(a), 0), (.62, .13, .012), M("DaunKipas", (.34, .22, .12), .6), c, k, .005, (R(9), 0, a))
    B("Neon_Rumah", (.4, 1.2, 2.77), (1.25, .10, .05), M("KremKipas", (.50, .47, .38), .5), c); C.cylinder("Neon_Tabung", (.4, 1.2, 2.72), (0, R(90), 0), .018, 1.18, E("Neon", (.86, 1, .92), 5), None, c, 0)
    C.light("Neon_Cahaya", "AREA", (.4, 1.1, 2.62), (.2, .4, 0), 52, (.88, 1, .92), l, 1.1, preset="siang"); C.light("Jendela_Cahaya", "AREA", (2.45, .4, 1.8), (-.6, .5, .7), 46, (.86, .93, 1), l, 1.2, preset="siang"); C.light("Papan_Cahaya", "SPOT", (-.9, .5, 2.65), (-1.15, 2.35, 1.6), 55, (1, .84, .60), l, spot=75); C.light("Isi_Kantor", "AREA", (-1.6, -2.0, 2.3), (0, 1.2, .9), 13, (.78, .86, 1), l, 1.8); C.light("Bulan_Jendela", "AREA", (2.45, .4, 1.8), (-.6, .5, .7), 11, (.45, .58, 1), l, 1.2, preset="malam")
    for n, a, z in (("Maneh_Saksi", (.55, -.72, 0), 180), ("Polisi_Meja", (.62, .92, 0), 0), ("Polisi_Papan", (-.35, 1.55, 0), 150), ("Polisi2", (1.55, .9, 0), -30), ("KeluargaTerdekat", (-2.2, .6, 0), 90), ("Berkas_Meja", (.02, .02, .76), 0)): anchor(c, n, a, z)
    cam("1_meja_siang", (-1.5, -2.0, 1.55), (.75, .8, .95), 26, "siang"); cam("2_papan", (-.55, -.35, 1.5), (-1.05, 2.35, 1.68), 26, "malam"); cam("3_mesin_tik", (.30, .95, 1.42), (.62, .12, .88), 40, "malam"); simpan("kantor_polisi")


# ------------------------------------------------------------ 5. ruang sidang
def pengadilan():
    c, l = mulai("Pengadilan", (.014, .013, .013)); W, T = SF("TembokSidang", (.42, .38, .29), "plaster", .92), SF("KayuSidang", (.20, .095, .048), "wood", .45); T2 = SF("KayuSidangTerang", (.30, .16, .08), "wood", .45)
    B("Lantai", (0, 0, -.02), (7.4, 9.0, .04), SF("TegelSidang", (.34, .30, .23), "tile", .5, color2=(.16, .14, .11)), c, 0); B("Plafon", (0, 0, 3.62), (7.4, 9, .04), SF("PlafonS", (.36, .34, .29), "plaster", .95), c, 0)
    dinding(c, "DindingBelakang", (-3.6, 4), (3.6, 4), 3.6, W, T); dinding(c, "DindingKiri", (-3.6, -4), (-3.6, 4), 3.6, W, T, [(2.0, 3.3, 1.2, 2.8), (4.6, 5.9, 1.2, 2.8)]); dinding(c, "DindingKanan", (3.6, 4), (3.6, -4), 3.6, W, T)
    for i, y in enumerate((-1.35, 1.25)): B(f"Jendela_Langit{i}", (-3.80, y, 2.0), (.02, 1.4, 1.7), E("LangitSidang", (.72, .66, .52), 1.2), c, 0); [B(f"Jendela_Kusen{i}{q}", (-3.61, y + q, 2.0), (.09, .06, 1.6), T, c) for q in (-.65, 0, .65)]; [B(f"Jendela_Ambang{i}{z}", (-3.60, y, z), (.13, 1.4, .06), T, c) for z in (1.2, 2.0, 2.8)]
    for i in range(9): C.rbox(f"PanelBelakang{i}", (-2.4 + i * .6, 3.93, 1.75), (.52, .06, 2.7), T2 if i % 2 else T, c, None, .015)
    B("PanelBelakang_List", (0, 3.90, 3.14), (5.5, .12, .10), T, c, .015)
    # timbangan polos sebagai penanda ruang sidang (bukan lambang negara)
    kn = PR.kuningan(); tz = 2.62; batang("Timbangan_Tiang", (0, 3.84, tz - .32), (0, 3.84, tz + .22), .016, kn, c, None); batang("Timbangan_Lengan", (-.34, 3.84, tz + .16), (.34, 3.84, tz + .16), .012, kn, c, None); C.rbox("Timbangan_Alas", (0, 3.84, tz - .34), (.26, .06, .04), kn, c, None, .012)
    for s in (-1, 1): [batang(f"Timbangan_Tali{s}{q}", (s * .34, 3.84, tz + .15), (s * .34 + q, 3.84, tz - .12), .004, kn, c, None, 6) for q in (-.10, .10)]; o = C.lathe(f"Timbangan_Piring{s}", [(0, -.04), (.07, -.03), (.12, 0)], kn, None, c, 32, .5, .006, 1); o.location = (s * .34, 3.84, tz - .12)
    C.rbox("Podium", (0, 2.75, .16), (5.4, 2.1, .32), T2, c, None, .02); B("Podium_Tangga", (-2.3, 1.55, .08), (.8, .35, .16), T2, c, .01); C.rbox("MejaHakim_Badan", (0, 2.05, .80), (3.9, .10, .96), T, c, None, .015); C.rbox("MejaHakim_Atas", (0, 2.25, 1.29), (4.1, .72, .05), T2, c, None, .015)
    for i in range(6): C.rbox(f"MejaHakim_Panel{i}", (-1.6 + i * .64, 1.99, .80), (.52, .03, .70), T2, c, None, .012)
    for s in (-1, 1): C.rbox(f"MejaHakim_Sisi{s}", (s * 1.93, 2.30, .80), (.08, .60, .96), T, c, None, .012)
    for i, x in enumerate((-1.25, 0, 1.25)): h = 1.25 if i == 1 else 1.05; C.rbox(f"KursiHakim{i}_Sandar", (x, 3.32, .32 + .45 + h / 2), (.62, .12, h), M("KulitKursi", (.16, .035, .03), .45), c, None, .05); C.rbox(f"KursiHakim{i}_Duduk", (x, 3.05, .78), (.60, .56, .10), M("KulitKursi", (.16, .035, .03), .45), c, None, .04); C.rbox(f"KursiHakim{i}_Kaki", (x, 3.08, .52), (.40, .40, .42), T, c, None, .02)
    pasang(c, "palu_sidang", "PaluSidang", (.38, 2.12, 1.317), 15, 1.15); [pasang(c, "map", f"MapHakim{i}", (x, 2.22, 1.317), 180, 1) for i, x in enumerate((-1.25, -.15, 1.25))]
    kursi_kayu(c, "KursiTerdakwa", (0, -.35, 0), 180); meja(c, "MejaKiri", (-2.35, .2, 0), 1.3, .65, 90); meja(c, "MejaKanan", (2.35, .2, 0), 1.3, .65, -90)
    for x in (-2.3, 2.3): C.rbox(f"Pagar_Atas{x}", (x, -1.55, .90), (2.3, .10, .07), T2, c, None, .015); [C.rbox(f"Pagar_Tiang{x}{k}", (x - 1.05 + k * .30, -1.55, .43), (.05, .05, .88), T, c, None, .01) for k in range(8)]
    for j, y in enumerate((-2.3, -3.2)):
        for s in (-1, 1): r = bangku(c, f"BangkuUmum{j}{s}", (s * 2.1, y, 0), 0, 2.4); C.box(f"BangkuUmum{j}{s}_Sandar", (0, -.17, .72), (2.4, .04, .30), P.kayu(), c, r, .01)
    for i, y in enumerate((-1.6, 1.4)): C.sphere(f"LampuGantung{i}", (0, y, 3.05), (.15, .15, .15), E("BolaLampu", (1, .84, .60), 2.6), None, c, 2); batang(f"LampuGantung_Tali{i}", (0, y, 3.18), (0, y, 3.6), .010, kn, c, None, 8)
    C.light("Matahari_Jendela", "AREA", (-3.45, 1.25, 2.4), (.2, 1.2, .6), 130, (1, .84, .62), l, 1.3); C.light("Matahari_Jendela2", "AREA", (-3.45, -1.35, 2.4), (.2, -1, .3), 80, (1, .84, .62), l, 1.3); C.light("Sorot_Hakim", "SPOT", (0, .4, 3.5), (0, 3.2, 1.6), 150, (1, .88, .68), l, spot=70); C.light("Sorot_Terdakwa", "SPOT", (0, .9, 3.5), (0, -.35, .6), 90, (.92, .94, 1), l, spot=38); C.light("Isi_Sidang", "AREA", (2.6, -3.4, 3.0), (0, 1.5, 1), 45, (.72, .82, 1), l, 2.5)
    for n, a, z in (("Hakim1", (-1.25, 3.0, .46), 0), ("Hakim2", (0, 3.0, .46), 0), ("Hakim3", (1.25, 3.0, .46), 0), ("Dukun_Terdakwa", (0, -.35, 0), 180), ("Polisi1", (-.95, -.75, 0), 180), ("Polisi2", (.95, -.75, 0), 180), ("Warga1", (-1.7, -2.3, 0), 180), ("Warga2", (1.7, -2.3, 0), 180), ("Maneh_Umum", (-2.4, -2.3, 0), 180)): anchor(c, n, a, z)
    cam("1_sidang", (1.0, -3.7, 1.7), (-.1, 2.6, 1.55), 24); cam("2_hakim", (-.55, .6, 1.25), (.15, 3.3, 1.75), 28); cam("3_palu", (-.15, 1.25, 1.62), (.42, 2.15, 1.34), 45); simpan("pengadilan")


SETS = {f.__name__: f for f in (jalan_desa, ladang_tebu, rumah_dukun, kantor_polisi, pengadilan)}
if __name__ == "__main__":
    for n in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else SETS): SETS[n]()
