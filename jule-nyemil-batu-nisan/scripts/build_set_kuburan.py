"""Kuburan belakang rumah, malam -> assets/sets/SET_KuburanBelakang.blend (root KUB_Root). Kamera dari -Y.
Perlu PROP_Nisan.blend (mesh nisan utuh & tergigit dipakai ulang)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from set_lib import *  # noqa

start()
random.seed(21)
C = newcol("SET_KuburanBelakang")
root = empty("KUB_Root", (0, 0, 0), C)
prop(root, "lampu_rumah", 1, "lampu teras + jendela rumah")
prop(root, "bulan", 1, "cahaya bulan")
with bpy.data.libraries.load(str(ROOT / "assets/props/PROP_Nisan.blend"), link=False) as (s, d):
    d.meshes = [f"Nisan_Tahap{i}" for i in range(4)]
NIS = list(d.meshes)
RUMPUT = stone("KUB_Rumput", (72, 104, 58), (46, 70, 42), .95, .8, 5)
TANAH = stone("KUB_Tanah", (112, 80, 56), (70, 48, 36), .95, 1., 9)
BATU = NIS[0].materials[0]


def tinggi(x, y):
    return .07 * noise.noise(V((x * .5, y * .5, 0))) + .03 * noise.noise(V((x * 1.7, y * 1.7, 4)))


n, L_ = 70, 11.
vs = [((i / n - .5) * L_, (j / n - .5) * L_, tinggi((i / n - .5) * L_, (j / n - .5) * L_)) for j in range(n + 1) for i in range(n + 1)]
fs = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]
mesh("KUB_Lahan", vs, fs, RUMPUT, C, root)
# jalan setapak dari pintu ke kuburan
for i in range(9):
    t = i / 8
    x, y = -1.75 + 1.4 * t + .15 * math.sin(i * 2), 2.55 - 3.6 * t
    sph(f"KUB_Pijakan{i}", (x, y, tinggi(x, y) + .012), (.22, .17, .035), BATU, C, root, 20)
# makam: gundukan + nisan
for i, (x, y, r, st, k) in enumerate([(.55, .10, -6, 3, 1.), (-.75, .55, 8, 0, .95), (1.75, .75, -12, 2, 1.05), (.45, 1.55, 4, 0, 1.), (1.65, 2.05, 9, 1, .9), (-2.1, -.35, 14, 2, .9), (2.75, -.35, -16, 0, 1.)]):
    z = tinggi(x, y)
    sph(f"KUB_Gundukan{i}", (x, y - .62 * k, z), (.34 * k, .70 * k, .115), TANAH, C, root, 32)
    o = bpy.data.objects.new(f"KUB_Nisan{i}", NIS[st])
    C.objects.link(o)
    o.parent, o.location, o.scale, o.rotation_euler = root, (x, y, z - .03), (k,) * 3, (R(random.uniform(-7, 3)), R(random.uniform(-5, 5)), R(r))
    b = o.modifiers.new("Bevel", "BEVEL")
    b.width, b.segments, b.limit_method, b.angle_limit = .012, 2, "ANGLE", R(50)
    for q in range(3 if st else 0):
        a = random.uniform(-.35, .35)
        sph(f"KUB_Remah{i}{q}", (x + a, y - .25 - random.random() * .2, z + .12), (.03, .025, .02), BATU, C, root, 8)
# rumah: dinding belakang, atap, pintu, jendela menyala, lampu teras
hy = 3.6
DD, BW, KAYU, GT = stone("KUB_Dinding", (226, 206, 168), (204, 182, 144), .9, .2, 3), stone("KUB_DindingBawah", (128, 162, 150), (108, 142, 132), .8, .2, 3), stone("KUB_Kayu", (126, 78, 48), (84, 50, 32), .6, .2, 6), stone("KUB_Genteng", (176, 84, 56), (134, 58, 42), .8, .3, 8)
box("KUB_RumahAtas", (-1.2, hy, 1.75), (5.0, .2, 1.9), DD, C, root, .02)
box("KUB_RumahBawah", (-1.2, hy - .02, .42), (5.04, .22, .84), BW, C, root, .02)
for j in range(5):
    for i in range(22):
        o = cyl(f"KUB_Gt{j}_{i}", (-3.75 + i * .245, hy - .62 + j * .30, 2.52 + j * .19), .125, .42, GT, C, (R(122), 0, 0), root, 12)
        o.scale.y = .55
box("KUB_Lisplang", (-1.2, hy - .82, 2.43), (5.5, .04, .16), KAYU, C, root, .01)
box("KUB_Kusen", (-1.9, hy - .11, 1.05), (.98, .08, 2.1), clay("KUB_Kusen", (236, 230, 214), .6), C, root, .015)
box("KUB_Pintu", (-1.9, hy - .15, 1.02), (.82, .05, 1.98), KAYU, C, root, .015)
for z in (.62, 1.45):
    box(f"KUB_PintuPanel{z}", (-1.9, hy - .185, z), (.58, .02, .62), KAYU, C, root, .02)
sph("KUB_Gagang", (-1.57, hy - .21, 1.0), (.03, .03, .03), clay("KUB_Emas", (230, 184, 80), .3, metal=.8), C, root, 16)
NY = clay("KUB_Nyala", (255, 196, 104), .5, emit=1)
drv(bsdf(NY).inputs["Emission Strength"], "default_value", root, "0.03+2.2*lampu_rumah")
box("KUB_Jendela", (.05, hy - .11, 1.45), (1.0, .06, .95), bpy.data.materials["KUB_Kusen"], C, root, .015)
plane("KUB_JendelaKaca", (.05, hy - .145, 1.45), .86, .81, NY, C, root)
for a in ((.05, .05, .82), (.05, .88, .05)):
    box(f"KUB_Teralis{a[1]}", (.05, hy - .155, 1.45), (a[1], .03, a[2]), bpy.data.materials["KUB_Kusen"], C, root, .006)
cyl("KUB_LampuKap", (-1.9, hy - .32, 2.30), .11, .05, KAYU, C, par=root)
sph("KUB_LampuBohlam", (-1.9, hy - .32, 2.24), (.05, .05, .06), NY, C, root, 20)
l = lamp("KUB_LampuTeras", "POINT", (-1.9, hy - .50, 2.12), None, 45, (1, .70, .38), .10, C, root)
drv(l.data, "energy", root, "45*lampu_rumah")
l = lamp("KUB_LampuJendela", "AREA", (.05, hy - .3, 1.45), (.3, 0, .2), 40, (1, .72, .4), .8, C, root)
drv(l.data, "energy", root, "40*lampu_rumah")
# jemuran (isi: kaus, handuk) & pagar bambu
for x in (1.75, 4.0):
    cyl(f"KUB_JemurTiang{x}", (x, 3.0, .85), .03, 1.75, KAYU, C, par=root)
curve("KUB_Tali", [(1.75, 3.0, 1.66), (2.9, 3.0, 1.56), (4.0, 3.0, 1.66)], .006, clay("KUB_TaliMat", (220, 220, 210), .8), C, root)
for i, (x, c, w, h) in enumerate([(2.15, (150, 118, 220), .42, .55), (2.75, (244, 214, 96), .36, .70), (3.32, (226, 104, 110), .42, .52)]):
    kain("KUB", f"Jemuran{i}", root, C, 3.0, x - w / 2, x + w / 2, 1.60, 1.60 - h, clay(f"KUB_Kain{i}", c, .85), 2, .02, "x")
BB = stone("KUB_Bambu", (176, 156, 96), (132, 112, 66), .7, .2, 5)
for sgn in (-1, 1):
    for i in range(20):
        y = -1.6 + i * .27
        x = sgn * 4.35
        cyl(f"KUB_Pagar{sgn}{i}", (x, y, .50 + random.uniform(-.05, .05)), .042, 1.1, BB, C, (R(random.uniform(-3, 3)), 0, 0), root, 12)
    for z in (.35, .80):
        cyl(f"KUB_PagarPalang{sgn}{z}", (sgn * 4.30, 1.0, z), .03, 5.5, BB, C, (R(90), 0, 0), root, 12)
# pohon kamboja
PH = stone("KUB_Pohon", (138, 124, 112), (98, 86, 78), .85, .4, 6)
DN, BG = clay("KUB_Daun", (62, 122, 66), .55), clay("KUB_Bunga", (252, 246, 236), .5)
tx, ty = 3.15, 1.35
curve("KUB_Batang", [(tx, ty, -.05), (tx - .05, ty, .6), (tx + .04, ty, 1.2), (tx, ty, 1.6)], .11, PH, C, root)
ujung = [(-.95, -.15, 2.45), (-.35, .30, 2.85), (.45, -.25, 2.75), (.95, .20, 2.35), (0, -.45, 2.35)]
for i, (dx, dy, z) in enumerate(ujung):
    curve(f"KUB_Dahan{i}", [(tx, ty, 1.45), (tx + dx * .35, ty + dy * .3, 1.8), (tx + dx * .9, ty + dy * .8, z - .35), (tx + dx, ty + dy, z)], .055, PH, C, root)
    for k in range(9):
        a, t = k * 2.4, .7 + .5 * (k % 3) / 2
        v_ = V((math.cos(a) * math.sin(t), math.sin(a) * math.sin(t), math.cos(t)))
        sph(f"KUB_Daun{i}_{k}", V((tx + dx, ty + dy, z)) + v_ * .24, (.075, .018, .24), DN, C, root, 12).rotation_euler = v_.to_track_quat("Z", "Y").to_euler()
    for k in range(3):
        p = V((tx + dx + random.uniform(-.12, .12), ty + dy - .08, z + random.uniform(.02, .16)))
        for q in range(5):
            a = q * math.tau / 5
            sph(f"KUB_Bunga{i}{k}{q}", p + V((math.cos(a) * .035, -.02, math.sin(a) * .035)), (.026, .012, .026), BG, C, root, 8)
# bunga gugur + rumpun rumput
for i in range(14):
    x, y = tx + random.uniform(-1.9, .7), ty + random.uniform(-1.8, .8)
    sph(f"KUB_Gugur{i}", (x, y, tinggi(x, y) + .015), (.035, .035, .010), BG, C, root, 10)
gb = []
for i in range(60):
    x, y = random.uniform(-4, 4), random.uniform(-2.6, 3.1)
    for k in range(5):
        h = random.uniform(.08, .20)
        bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=.012, radius2=0, depth=h, location=(x + random.uniform(-.06, .06), y + random.uniform(-.06, .06), tinggi(x, y) + h / 2 - .01), rotation=(random.uniform(-.4, .4), random.uniform(-.4, .4), 0))
        o = bpy.context.object
        o.data.materials.append(DN)
        gb.append(o)
relink(join(gb, "KUB_RumpunRumput"), C, root)
# langit + bulan
W = bpy.data.worlds.new("KUB_Langit")
W.use_nodes = True
W.node_tree.nodes["Background"].inputs[0].default_value = (.030, .045, .105, 1)
bpy.context.scene.world = W
MN = clay("KUB_Bulan", (246, 242, 214), .8, emit=1)
drv(bsdf(MN).inputs["Emission Strength"], "default_value", root, "1.6*bulan")
sph("KUB_BulanBola", (3.6, 16, 9.2), (.95, .95, .95), MN, C, root, 48).visible_shadow = False
su = bpy.data.lights.new("KUB_CahayaBulan", "SUN")
su.color, su.angle = (.58, .72, 1), .03
so = relink_new(bpy.data.objects.new("KUB_CahayaBulan", su), C, root)
so.rotation_euler = (V((0, 0, 0)) - V((-3, -4.5, 6))).to_track_quat("-Z", "Y").to_euler()
drv(su, "energy", root, "1.5*bulan")
for nm, p in (("KUB_Slot_Jule", (-.15, -.75, 0)), ("KUB_Slot_Akuarium", (-.6, .9, 0))):
    empty(nm, p, C, root)
save("sets/SET_KuburanBelakang.blend")
