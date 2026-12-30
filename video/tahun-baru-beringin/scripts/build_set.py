"""Beringin tua kampung, malam tahun baru -> assets/sets/SET_Beringin.blend. Kamera dari -Y, pohon di (0, 4.4), area main y -2.5..2."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib_tb import *  # noqa
start(); random.seed(44)
C = newcol("SET_Beringin"); root = empty("BRG_Root", (0, 0, 0), C)
prop(root, "api", 1, "besar semua obor 0..1"); prop(root, "lampu", 1, "lampu hias"); prop(root, "bulan", 1, "cahaya bulan")
TX, TY = 0., 4.4
def tinggi(x, y): return .06 * noise.noise(V((x * .5, y * .5, 0))) + .025 * noise.noise(V((x * 1.7, y * 1.7, 4))) + .28 * math.exp(-((x - TX) ** 2 + (y - TY) ** 2) / 5) - .75 * max(0, min(1, (math.hypot(x, y - 2) - 7.5) / 3)) ** 2
def jalan(x, y): d = abs(x - .5 * math.sin(y * .5)) + .25 * noise.noise(V((x * 1.4, y * 1.4, 7))); return max(0, min(1, (1.75 - d) / .7)) if y < 2 else max(0, min(1, (3.1 - math.hypot(x, (y - 3.6))) / .8))
n, L_ = 110, 22.; P = [((i / n - .5) * L_, (j / n - .5) * L_ + 2) for j in range(n + 1) for i in range(n + 1)]
TN = stone("BRG_Tanah", (88, 118, 62), (54, 80, 42), .96, .9, 4); o = mesh("BRG_Lahan", [(x, y, tinggi(x, y)) for x, y in P], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)], TN, C, root)
at = o.data.attributes.new("jalan", "FLOAT", "POINT")
for i, p in enumerate(P): at.data[i].value = jalan(*p)
nt, b = TN.node_tree, bsdf(TN); a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = "jalan"; ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 7; tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Object"], ns.inputs["Vector"]); rp = nt.nodes.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = srgb((92, 66, 48)), srgb((142, 106, 76)); rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = .35, .65; nt.links.new(ns.outputs[0], rp.inputs[0]); mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; s0 = b.inputs["Base Color"].links[0].from_socket; nt.links.new(a.outputs["Fac"], mx.inputs[0]); nt.links.new(s0, mx.inputs[6]); nt.links.new(rp.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], b.inputs["Base Color"])
# ---- beringin
KL, GL, PC = kayu("BRG_Kulit", (134, 108, 84), (72, 54, 46), .88, 3.2, .7), kayu("BRG_KulitGelap", (82, 62, 52), (38, 29, 28), .92, 4, .7), kayu("BRG_AkarPucat", (172, 144, 112), (110, 84, 62), .82, 5, .5)
inti = Akar().add([(TX, TY, -.2, 1.05), (TX, TY, .5, .86), (TX, TY, 1.6, .72), (TX, TY, 2.8, .80), (TX, TY, 3.8, .62)], 22, 26, .15); inti.jadi("BRG_Inti", GL, C, root)
A, G = Akar(), Akar()
for i in range(30):                                      # batang = akar-akar yang menyatu
    a = i * math.tau / 30 + random.uniform(-.09, .09); depan = abs(((a - math.pi * 1.5 + math.pi) % math.tau) - math.pi)
    if depan < .30: continue                             # celah gelap di depan
    pl = random.uniform(-.35, .35); w = random.uniform(.10, .19); q = random.uniform(1.9, 3.1); pts = [(TX + math.cos(a) * q, TY + math.sin(a) * q, tinggi(TX + math.cos(a) * q, TY + math.sin(a) * q) - .02, w * .35), (TX + math.cos(a) * (.9 + .4 * q / 3), TY + math.sin(a) * (.9 + .4 * q / 3), .34 + w, w * .95)]
    for z, r_ in ((.75, .98), (1.6, .80), (2.6, .82), (3.6, .74), (4.4, .9)): a2 = a + pl * z / 4; pts.append((TX + math.cos(a2) * r_, TY + math.sin(a2) * r_, z, w * (1.15 - .06 * z)))
    (A if i % 4 else G).add(pts, 26, 9, .3)
dahan = []
for i, (a, L2, z) in enumerate(((10, 4.4, 5.2), (52, 3.6, 6.2), (98, 3.2, 6.4), (140, 3.8, 6.0), (176, 4.5, 5.1), (222, 3.7, 5.3), (255, 2.7, 5.9), (290, 2.9, 5.8), (325, 3.8, 5.2))):
    c, s = math.cos(R(a)), math.sin(R(a)); pts = [(TX + c * .3, TY + s * .3, 3.1, .36), (TX + c * 1.1, TY + s * 1.1, 4.2, .29), (TX + c * L2 * .6, TY + s * L2 * .6, z - .35, .20), (TX + c * L2, TY + s * L2, z, .10)]; A.add(pts, 18, 10, .25); dahan.append(catmull(pts, 24))
A.jadi("BRG_Batang", KL, C, root); G.jadi("BRG_BatangGelap", GL, C, root)
sph("BRG_Celah", (TX, TY - .86, 1.05), (.30, .22, .82), clay("BRG_Gelap", (2, 2, 3), 1), C, root, 32)
H1, H2 = Akar(), Akar()
for i in range(120):                                     # akar gantung
    p = V(random.choice(dahan)[random.randrange(9, 24)][:3]); x, y = p.x + random.uniform(-.25, .25), p.y + random.uniform(-.25, .25); sampai = i % 9 == 0 and y > 2.3 and math.hypot(x - TX, y - TY) > 1.6; z1 = tinggi(x, y) - .05 if sampai else random.uniform(2.3, 4.2)
    if p.z - z1 < .5: continue
    w = random.uniform(.05, .08) if sampai else random.uniform(.010, .026); pts = [(x + .10 * math.sin(k * 1.7 + i) * (k / 5), y + .08 * math.cos(k * 1.3 + i) * (k / 5), p.z + (z1 - p.z) * k / 5, w * (1 if sampai else 1.05 - .19 * k)) for k in range(6)]; (H2 if i % 3 else H1).add(pts, 14, 6, .35)
H1.jadi("BRG_AkarGantungA", PC, C, root); H2.jadi("BRG_AkarGantungB", KL, C, root)
TJ = [stone(f"BRG_Tajuk{i}", c, d, .95, .9, 5) for i, (c, d) in enumerate((((58, 92, 50), (30, 54, 32)), ((44, 78, 48), (22, 42, 28))))]; DN = [clay(f"BRG_Daun{i}", c, .6) for i, c in enumerate(((74, 122, 60), (52, 98, 54), (96, 138, 66)))]; T = [[], [], []]
for i in range(46):
    d_ = dahan[i % 9]; q = d_[random.choice((14, 17, 20, 23))] if i < 36 else (TX + random.uniform(-1.6, 1.6), TY + random.uniform(-1.2, 1.2), 6.6); c_ = V(q[:3]) + V((random.uniform(-.5, .5), random.uniform(-.5, .5), random.uniform(.25, .95))); rr = random.uniform(.75, 1.25)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1, location=c_); o = bpy.context.object; o.name = f"BRG_Tajuk{i}"
    for v in o.data.vertices: v.co = v.co * (1 + .28 * noise.noise(v.co * 2.1 + V((i, 0, 0)))) * rr; v.co.z *= .68
    o.data.materials.append(TJ[i % 2]); bpy.ops.object.shade_smooth(); relink(o, C, root)
    for _ in range(190): v = random.choice(o.data.vertices); T[random.randrange(3)].append((c_ + v.co * random.uniform(.94, 1.06), v.normal + V((0, 0, .3))))
for k in range(3): daun(f"BRG_DaunTajuk{k}", T[k], DN[k], C, root, (.24, .085))
G_ = [];                                                 # daun gugur
for _ in range(170): x, y = random.uniform(-4.5, 4.5), random.uniform(-2.5, 6); G_.append(((x, y, tinggi(x, y) + .015), (random.gauss(0, .25), random.gauss(0, .25), 1)))
daun("BRG_DaunGugur", G_, clay("BRG_DaunKering", (150, 104, 52), .8), C, root, (.12, .045))
# ---- papan larangan
KY, BB = stone("BRG_Kayu", (138, 98, 64), (88, 58, 40), .75, .4, 8), stone("BRG_Bambu", (178, 156, 92), (130, 108, 60), .65, .25, 8)
S = empty("BRG_Papan", (-1.75, 2.0, tinggi(-1.75, 2.0)), C, root)
for x in (-.38, .38): box(f"BRG_PapanTiang{x}", (-1.75 + x, 2.03, .78), (.075, .06, 1.62), KY, C, S, .012)
box("BRG_PapanDasar", (-1.75, 1.985, 1.22), (1.20, .05, .82), KY, C, S, .015); plane("BRG_PapanMuka", (-1.75, 1.957, 1.22), 1.10, .72, LN.img_mat("BRG_Larangan", "papan_larangan.png", rough=.7), C, S)
for x in (-.55, .55):
    for z in (-.35, .35): sph(f"BRG_Paku{x}{z}", (-1.75 + x, 1.955, 1.22 + z), (.014,) * 3, clay("BRG_Paku", (90, 90, 96), .4, metal=.9), C, S, 10)
S.rotation_euler = (0, R(3.5), R(10))
# ---- spanduk + bendera segitiga + lampu hias
S = empty("BRG_Spanduk", (3.3, 2.1, 0), C, root)
for x in (1.75, 4.85): cyl(f"BRG_SpTiang{x}", (x, 2.1, 1.45), .045, 3.1, BB, C, par=S)
vs, fs, uv, nx, nz = [], [], [], 40, 8
for j in range(nz + 1):
    for i in range(nx + 1): u, v = i / nx, j / nz; vs.append((1.82 + 2.96 * u, 2.06 + .05 * math.sin(u * 9 + v * 2), 2.08 + .78 * v - .10 * math.sin(math.pi * u))); uv.append((u, v))
for j in range(nz):
    for i in range(nx): a = j * (nx + 1) + i; fs.append((a, a + 1, a + nx + 2, a + nx + 1))
mesh("BRG_SpandukKain", vs, fs, LN.img_mat("BRG_SpandukMat", "spanduk.png", rough=.8), C, S, uvs=uv); S.rotation_euler.z = R(-20); S.location, S.scale = (2.75, 2.0, 0), (.86, .86, .94)
WR = [(255, 90, 80), (255, 206, 90), (100, 200, 255), (130, 230, 130)]; BO = [nyala_mat(f"BRG_Bohlam{i}", c, 2) for i, c in enumerate(WR)]; KN = [clay(f"BRG_Bendera{i}", c, .8) for i, c in enumerate(WR)]
for m in BO: drv(bsdf(m).inputs["Emission Strength"], "default_value", root, ".04+2.4*lampu")
cyl("BRG_TiangKiri", (-4.3, .6, 1.6), .045, 3.3, BB, C, par=root); cyl("BRG_TiangKanan", (4.2, .2, 1.6), .045, 3.3, BB, C, par=root)
for q, (a, b_, sag) in enumerate((((-4.3, .6, 3.2), (-.9, 3.6, 4.0), .55), ((4.2, .2, 3.2), (.9, 3.6, 4.0), .55))):
    a, b_ = V(a), V(b_); pt = lambda t: a.lerp(b_, t) - V((0, 0, sag * 4 * t * (1 - t))); curve(f"BRG_Kabel{q}", [pt(i / 12) for i in range(13)], .010, clay("BRG_KabelMat", (24, 24, 28), .8), C, root)
    for i in range(1, 15): sph(f"BRG_Lampu{q}{i}", pt(i / 15) - V((0, 0, .05)), (.040, .040, .052), BO[i % 4], C, root, 14)
    vs, fs = [], []
    for i in range(12): p, w = pt((i + .5) / 12) - V((0, 0, .32)), (b_ - a).normalized() * .11; k = len(vs); vs += [p - w, p + w, p - V((0, 0, .26))]; fs.append((k, k + 1, k + 2))
    curve(f"BRG_TaliBendera{q}", [pt(i / 12) - V((0, 0, .32)) for i in range(13)], .006, clay("BRG_Tali", (220, 214, 200), .8), C, root); o = mesh(f"BRG_BenderaSet{q}", vs, fs, KN[0], C, root, smooth=False); [o.data.materials.append(m) for m in KN[1:]]
    for p in o.data.polygons: p.material_index = p.index % 4
    l = lamp(f"BRG_CahayaHias{q}", "AREA", pt(.45) - V((0, 0, .1)), (0, 0, .6), 45, (1, .74, .48), 1.6, C, root); drv(l.data, "energy", root, "45*lampu")
# ---- obor (dari PROP_TahunBaru), pagar bambu, semak rumput, batu
for i, (x, y) in enumerate(((-2.75, .75), (2.55, .55), (-3.1, 3.3), (3.0, 3.7))):
    z = tinggi(x, y); cyl(f"BRG_OborTiang{i}", (x, y, z + .74), .036, 1.55, BB, C, (R(random.uniform(-3, 3)), 0, 0), root); cyl(f"BRG_OborKain{i}", (x, y, z + 1.52), .046, .10, stone("BRG_KainObor", (120, 96, 74), (44, 34, 30), .95, .9, 30), C, par=root); api(f"BRG_Obor{i}", (x, y, z + 1.55), .36, root, C, ".10+.90*api", .09, 75, None, i * 1.7)
for s in (-1, 1):
    for i in range(24): cyl(f"BRG_Pagar{s}{i}", (s * (5.0 + .25 * math.sin(i * .5)), -2.4 + i * .30, .48 + random.uniform(-.06, .06)), .042, 1.15, BB, C, (R(random.uniform(-4, 4)), R(random.uniform(-3, 3)), 0), root, 10)
    for z in (.32, .78): curve(f"BRG_Palang{s}{z}", [(s * (4.95 + .25 * math.sin(i * .5)), -2.4 + i * .30, z) for i in range(0, 24, 3)], .03, BB, C, root)
vs, fs = [], []
for i in range(1500):
    x, y = random.uniform(-6.5, 6.5), random.uniform(-3.5, 8)
    if jalan(x, y) > .35: continue
    for _ in range(3): h, a, w = random.uniform(.09, .26), random.random() * 6.28, .014; q, k = V((x + random.uniform(-.06, .06), y + random.uniform(-.06, .06), 0)), len(vs); q.z = tinggi(q.x, q.y) - .01; d_ = V((math.cos(a), math.sin(a), 0)); vs += [q - d_ * w, q + d_ * w, q + V((d_.y * .06, -d_.x * .06, h))]; fs.append((k, k + 1, k + 2))
mesh("BRG_Rumput", vs, fs, clay("BRG_RumputMat", (84, 128, 62), .8), C, root, smooth=False)
for i in range(16): a = random.random() * 6.28; q = random.uniform(2.1, 3.0); x, y = TX + math.cos(a) * q, TY + math.sin(a) * q; k = random.uniform(.10, .24); sph(f"BRG_Batu{i}", (x, y, tinggi(x, y) + k * .2), (k, k * .8, k * .6), stone("BRG_Batu", (140, 142, 148), (88, 90, 100), .9, .5, 7), C, root, 18)
# ---- latar kampung 360 (ENV_Sekitar), yang masuk area set dibuang
with bpy.data.libraries.load(r"D:\Anim\Assets\jule-nyemil-batu-nisan\assets\sets\ENV_Sekitar.blend", link=False) as (s_, d_): d_.collections = ["ENV_Luar"]
E = d_.collections[0]; bpy.context.scene.collection.children.link(E); bpy.context.view_layer.update(); O = bpy.data.objects
for o in list(E.all_objects):
    if o.name.startswith(("Env_Semak", "Env_Batang", "Env_Tajuk", "Env_Tiang", "Env_Palang", "Env_Kabel")):
        c_ = sum((o.matrix_world @ V(v) for v in o.bound_box), V()) / 8
        if (c_.xy - V((0, 2))).length < 10.5 or (c_.y < -4 and abs(c_.x) < 5): bpy.data.objects.remove(o)
O["ENV_Root"].location.z = -.15
mn = clay("BRG_Bulan", (246, 242, 214), .8, emit=1); drv(bsdf(mn).inputs["Emission Strength"], "default_value", root, "1.5*bulan"); sph("BRG_BulanBola", (-8, 30, 17), (1.7,) * 3, mn, C, root, 40).visible_shadow = False
su = bpy.data.lights.new("BRG_CahayaBulan", "SUN"); su.color, su.angle = (.55, .70, 1), .05; so = relink_new(bpy.data.objects.new("BRG_CahayaBulan", su), C, root); so.rotation_euler = (V((0, 2, 0)) - V((-5, -6, 9))).to_track_quat("-Z", "Y").to_euler(); drv(su, "energy", root, "1.9*bulan")
l = lamp("BRG_RimBelakang", "AREA", (2.5, 7.5, 5.5), (0, 2, 1.2), 320, (.42, .58, 1), 3, C, root); drv(l.data, "energy", root, "320*bulan")
for nm, p in (("BRG_Slot_Trio", (0, -.4, 0)), ("BRG_Slot_Jurig", (0, 1.6, 0)), ("BRG_Slot_Unggun", (0, -1.5, 0))): empty(nm, p, C, root)
W = bpy.data.worlds.new("BRG_Langit"); W.use_nodes = True; W.node_tree.nodes["Background"].inputs[0].default_value = (.016, .024, .060, 1); bpy.context.scene.world = W; W.use_fake_user = True
save("sets/SET_Beringin.blend")
