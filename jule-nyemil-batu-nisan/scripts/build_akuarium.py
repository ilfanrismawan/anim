"""Akuarium seukuran Jule -> assets/props/PROP_Akuarium.blend (collection PROP_Akuarium, root AKUARIUM_Root)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib_nisan import *  # noqa

start()
random.seed(11)
C = newcol("PROP_Akuarium")
root = empty("AKUARIUM_Root", (0, 0, 0), C)
prop(root, "air", 1, "tinggi air 0 kosong .. 1 penuh")
prop(root, "gelembung", 1, "ukuran gelembung")
prop(root, "gelembung_fase", 0, "animasikan naik terus (1 = satu siklus)", 0, 1000)
prop(root, "lumut", .5, "kerak lumut di kaca dan bibir")
prop(root, "lampu", 1, "lampu akuarium")
prop(root, "ayun", 0, "ayunan tanaman, -1..1", -1, 1)
W, D, H, Z0 = 1.60, 1.10, 1.95, .42                        # ruang dalam; lantai kaca di z=.42
KAYU = stone("Aku_Kayu", (112, 72, 50), (74, 44, 30), .45, .12, 5)
HIT = clay("Aku_Rangka", (30, 32, 38), .4)
box("Aku_Lemari", (0, 0, .20), (W + .10, D + .10, .40), KAYU, C, root, .02)
for sx in (-1, 1):
    box(f"Aku_Pintu{sx}", (sx * W / 4, -D / 2 - .055, .20), (W / 2 - .06, .02, .30), KAYU, C, root, .012)
    sph(f"Aku_Gagang{sx}", (sx * .42, -D / 2 - .08, .21), (.017, .017, .017), clay("Aku_Emas", (230, 184, 80), .3, metal=.8), C, root, 16)
for z, h in ((Z0 - .005, .05), (Z0 + H, .06)):
    for sy in (-1, 1):
        box(f"Aku_RangkaX{z:.1f}{sy}", (0, sy * D / 2, z), (W + .06, .04, h), HIT, C, root, .008)
    for sx in (-1, 1):
        box(f"Aku_RangkaY{z:.1f}{sx}", (sx * W / 2, 0, z), (.04, D + .06, h), HIT, C, root, .008)
for sx in (-1, 1):
    for sy in (-1, 1):
        box(f"Aku_Sudut{sx}{sy}", (sx * W / 2, sy * D / 2, Z0 + H / 2), (.028, .028, H), HIT, C, root, .006)
kaca = trans("Aku_Kaca", (200, 235, 240), .07, .04)
plane("Aku_KacaDepan", (0, -D / 2, Z0 + H / 2), W, H, kaca, C, root)
plane("Aku_KacaKiri", (-W / 2, 0, Z0 + H / 2), D, H, kaca, C, root, (R(90), 0, R(-90)))
plane("Aku_KacaKanan", (W / 2, 0, Z0 + H / 2), D, H, kaca, C, root, (R(90), 0, R(90)))
# belakang: latar laut bergradasi
bk = bpy.data.materials.new("Aku_Latar")
bk.use_nodes = True
nt, b = bk.node_tree, bsdf(bk)
tc, sp, rp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB")
nt.links.new(tc.outputs["UV"], sp.inputs[0])
nt.links.new(sp.outputs[1], rp.inputs[0])
rp.color_ramp.elements[0].color = srgb((10, 58, 84))
rp.color_ramp.elements[1].color = srgb((74, 190, 200))
nt.links.new(rp.outputs[0], b.inputs["Base Color"])
nt.links.new(rp.outputs[0], b.inputs["Emission Color"])
drv(b.inputs["Emission Strength"], "default_value", root, "0.05+0.45*lampu")
plane("Aku_LatarBelakang", (0, D / 2 - .01, Z0 + H / 2), W, H, bk, C, root)
# air: kotak dengan origin di dasar, tinggi ikut kontrol
AH = H - .16
air = trans("Aku_Air", (70, 180, 200), .16, .05)
v = [(sx * (W / 2 - .02), sy * (D / 2 - .02), z) for z in (0, 1) for sy in (-1, 1) for sx in (-1, 1)]
o = mesh("Aku_Air", v, [(0, 1, 5, 4), (1, 3, 7, 5), (3, 2, 6, 7), (2, 0, 4, 6)], air, C, smooth=False)
o.location, o.parent = (0, 0, Z0 + .02), root
drv(o, "scale", root, f"max(0.001,{AH}*air)", 2)
o.visible_shadow = False
n = 32
vs = [((i / n - .5) * (W - .04), (j / n - .5) * (D - .04), .010 * math.sin(i * .7 + j * .4) + .007 * math.sin(j * .9 - i * .3)) for j in range(n + 1) for i in range(n + 1)]
fs = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]
o = mesh("Aku_Permukaan", vs, fs, trans("Aku_PermukaanMat", (170, 236, 240), .42, .03), C)
o.parent, o.location = root, (0, 0, 0)
drv(o, "location", root, f"{Z0 + .02}+{AH}*air", 2)
show_if(o, root, "air > 0.02")
o.visible_shadow = False
# pasir
vs = [((i / n - .5) * (W - .03), (j / n - .5) * (D - .03), Z0 + .09 + .05 * noise.noise(V((i * .16, j * .16, 3))) + .05 * j / n) for j in range(n + 1) for i in range(n + 1)]
top = len(vs)
rim = [j * (n + 1) + i for i, j in [(i, 0) for i in range(n)] + [(n, j) for j in range(n)] + [(i, n) for i in range(n, 0, -1)] + [(0, j) for j in range(n, 0, -1)]]
vs += [(vs[i][0], vs[i][1], Z0 + .01) for i in rim]
fs2 = fs + [(rim[k], top + k, top + (k + 1) % len(rim), rim[(k + 1) % len(rim)])[::-1] for k in range(len(rim))]
mesh("Aku_Pasir", vs, fs2, stone("Aku_PasirMat", (236, 206, 150), (206, 168, 112), .95, .8, 60), C, root)
KR = [clay(f"Aku_Kerikil{i}", c, .4) for i, c in enumerate([(240, 120, 150), (110, 190, 230), (250, 210, 90), (150, 220, 150)])]
for i in range(46):
    x, y = random.uniform(-.74, .74), random.uniform(-.5, .45)
    s = random.uniform(.013, .028)
    sph(f"Aku_Kerikil_{i}", (x, y, Z0 + .10 + .05 * (y / D + .5)), (s, s, s * .7), random.choice(KR), C, root, 12)
# nisan mini sebagai hiasan
BATU = stone("Aku_Nisan", (168, 170, 176), (104, 106, 116))
for x, y, s, r in ((.56, .28, 1., .2), (-.60, .32, .75, -.25)):
    k = [box("n", (x, y, Z0 + .13 + .13 * s), (.20 * s, .06 * s, .26 * s), BATU, C, None, .012),
         cyl("n", (x, y, Z0 + .13 + .26 * s), .10 * s, .06 * s, BATU, C, (R(90), 0, 0), None, 32)]
    k = join(k, f"Aku_NisanMini{x}")
    k.rotation_euler.y = r * .5
    relink(k, C, root)
# tanaman pita (goyang lewat shape key)
HJ = [clay(f"Aku_Daun{i}", c, .5) for i, c in enumerate([(60, 160, 70), (40, 122, 72), (128, 186, 60)])]
for i in range(20):
    side = random.choice((-1, 1))
    x, y = side * random.uniform(.46, .74), random.uniform(-.12, .46)
    h, w, ph = random.uniform(.45, 1.25), random.uniform(.018, .034), random.random() * 6
    vs, fs = [], []
    for j in range(15):
        t = j / 14
        ox = .05 * math.sin(t * 5 + ph) * t
        ww = w * (1 - t ** 3) + .001
        vs += [(ox - ww, .012 * math.sin(t * 7), h * t), (ox + ww, -.012 * math.sin(t * 7), h * t)]
    fs = [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(14)]
    o = mesh(f"Aku_Pita{i}", vs, fs, random.choice(HJ), C)
    o.parent, o.location, o.rotation_euler = root, (x, y, Z0 + .10), (0, 0, random.uniform(-.6, .6))
    o.shape_key_add(name="Basis")
    k = o.shape_key_add(name="Ayun")
    k.slider_min = -1
    for q in range(len(vs)):
        k.data[q].co.x += .13 * (vs[q][2] / 1.0) ** 2
    drv(k, "value", root, f"ayun*{random.uniform(.6, 1):.2f}")
    o.modifiers.new("Tebal", "SOLIDIFY").thickness = .004
# gelembung: naik berulang mengikuti gelembung_fase
gb = trans("Aku_GelembungMat", (214, 246, 255), .45, .03, .25)
for i in range(26):
    cx = random.choice((-.52, .50, .12))
    x, y, off, s = cx + random.uniform(-.05, .05), random.uniform(-.42, .1), random.random(), random.uniform(.009, .026)
    o = sph(f"Aku_Gelembung{i}", (0, 0, 0), (s,) * 3, gb, C, None, 14)
    o.parent = root
    p = f"fmod(gelembung_fase*{random.choice((1, 2))}+{off:.3f},1)"
    drv(o, "location", root, f"{x:.3f}+0.02*sin(6.283*({p})*2+{i})", 0)
    o.location.y = y
    drv(o, "location", root, f"{Z0 + .14}+{AH - .16:.3f}*air*{p}", 2)
    for a in range(3):
        drv(o, "scale", root, f"{s:.4f}*gelembung*(1 if air > 0.3 else 0)", a)
    o.visible_shadow = False
# lumut di bibir & sudut
LM = stone("Aku_Lumut", (96, 150, 58), (44, 88, 34), .95, .9, 36)
for i in range(44):
    e = random.random()
    if e < .5:
        p = (random.uniform(-W / 2, W / 2), -D / 2 - .012, Z0 + H - random.uniform(0, .05))
    elif e < .8:
        p = (random.choice((-1, 1)) * (W / 2 - .01), -D / 2 - .01, Z0 + random.uniform(.05, H))
    else:
        p = (random.uniform(-W / 2, W / 2), -D / 2 - .012, Z0 + random.uniform(.02, .06))
    s = random.uniform(.022, .05)
    g = [sph("g", (random.uniform(-1.1, 1.1), random.uniform(-.3, .3), random.uniform(-.8, .8)), (random.uniform(.3, .65),) * 3, LM, C, None, 8) for _ in range(12)]
    o = join(g, f"Aku_LumutGumpal{i}")
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    o.location, o.rotation_euler.y = p, random.random() * 3
    relink(o, C, root)
    for a, f_ in enumerate((1.3, .5, 1)):
        drv(o, "scale", root, f"{s * f_:.4f}*min(1,lumut*2)", a)
for i in range(12):                                            # juntai lumut dari bibir atas
    x, l = random.uniform(-.75, .75), random.uniform(.08, .26)
    o = curve(f"Aku_Juntai{i}", [(0, 0, 0), (.012, -.012, -l * .5), (-.008, -.004, -l)], .006, LM, C)
    o.parent, o.location = root, (x, -D / 2 - .02, Z0 + H - .01)
    drv(o, "scale", root, "max(0.001,lumut)", 2)
# papan nama
box("Aku_PapanBingkai", (0, -D / 2 - .078, .205), (.66, .016, .245), clay("Aku_PapanTepi", (34, 96, 44), .5), C, root, .008)
plane("Aku_Papan", (0, -D / 2 - .0875, .205), .63, .22, img_mat("Aku_PapanMat", "papan_akuarium.png"), C, root)
# tutup lampu
box("Aku_Tutup", (0, .33, Z0 + H + .07), (W + .04, .42, .08), HIT, C, root, .02)
L = lamp("Aku_Lampu", "AREA", (0, .1, Z0 + H + .02), (0, 0, 0), 30, (.72, .95, 1), 1.1, C, root)
drv(L.data, "energy", root, "34*lampu")
L2 = lamp("Aku_LampuDepan", "AREA", (0, -D / 2 + .06, Z0 + H - .06), (0, .1, Z0 + .7), 9, (.75, .95, 1), .9, C, root)
drv(L2.data, "energy", root, "13*lampu")
a = empty("AKUARIUM_Slot_Jule", (0, -.05, Z0 + .10), C, root)
a["guna"] = "tempatkan JULE_Root di sini (skala 1, berdiri; kepala ±0,1 m di bawah permukaan air)"
save("props/PROP_Akuarium.blend")
