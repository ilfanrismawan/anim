"""Lingkungan pengisi latar -> assets/sets/ENV_Sekitar.blend
ENV_Luar: kampung 360 derajat di sekeliling kuburan (tanah, semak, pohon, rumah tetangga, tiang listrik, bukit, awan). ENV_Plafon: langit-langit ruangan."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib_nisan import *  # noqa

start(); random.seed(21)
C = newcol("ENV_Luar"); root = empty("ENV_Root", (0, 0, 0), C); prop(root, "lampu", 1, "jendela & lampu jalan menyala")
TNH = stone("Env_Tanah", (62, 92, 44), (38, 62, 30), .97, .8, 1.6)


def dup(o, n, loc, sc, rz=0.):
    d = bpy.data.objects.new(n, o.data)
    d.modifiers.clear()
    C.objects.link(d); d.parent = root
    d.location, d.scale, d.rotation_euler = loc, sc, (0, 0, rz)
    return d


def gumpal(n, m, seed, bola):
    """Beberapa bola disatukan jadi satu gumpalan clay."""
    random.seed(seed); os_ = []
    for i, (p, s) in enumerate(bola):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1, location=p); o = bpy.context.object; o.scale = s; os_.append(o)
    o = join(os_, n)
    for v in o.data.vertices:
        k = noise.noise(v.co * 2.2 + V((seed, 0, 0)))
        v.co += v.normal * k * .10
    o.data.materials.clear(); o.data.materials.append(m)
    for p in o.data.polygons:
        p.use_smooth = True
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    for c in list(o.users_collection):
        c.objects.unlink(o)
    return o


bpy.context.scene.cursor.location = (0, 0, 0)
# tanah luas bergelombang, tepat di bawah lahan kuburan
n = 64; vs = []; fs = []
for j in range(n + 1):
    for i in range(n + 1):
        x, y = (i / n - .5) * 110, (j / n - .5) * 110; d = max(abs(x), abs(y))
        vs.append((x, y, -.16 + (0 if d < 7 else min(1, (d - 7) / 12) * .9 * (noise.noise(V((x * .09, y * .09, 0))) + .15))))
fs = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]
mesh("Env_Tanah", vs, fs, TNH, C, root)
D1, D2, D3 = stone("Env_Daun1", (70, 116, 52), (40, 76, 36), .95, .9, 7), stone("Env_Daun2", (92, 128, 56), (54, 84, 38), .95, .9, 7), stone("Env_Daun3", (48, 92, 62), (28, 58, 42), .95, .9, 7)
BTG = stone("Env_Batang", (112, 80, 56), (70, 48, 34), .95, .8, 9)
taj = [gumpal(f"_t{k}", m, k + 3, [((0, 0, 0), (1, 1, .85)), ((.7, .1, -.2), (.7,) * 3), ((-.65, .2, -.15), (.72,) * 3), ((.1, -.6, -.1), (.68,) * 3), ((0, .1, .6), (.7,) * 3)]) for k, m in enumerate((D1, D2, D3))]
semak = [gumpal(f"_s{k}", m, k + 11, [((0, 0, .3), (.6, .5, .42)), ((.5, .1, .2), (.42, .4, .3)), ((-.5, 0, .22), (.45, .4, .33))]) for k, m in enumerate((D1, D2, D3))]
bpy.ops.mesh.primitive_cone_add(vertices=14, radius1=.16, radius2=.09, depth=1, location=(0, 0, .5)); bt = bpy.context.object; bpy.ops.object.origin_set(type="ORIGIN_CURSOR"); bt.data.materials.append(BTG); bpy.context.collection.objects.unlink(bt)
random.seed(5)


def z0(x, y):
    d = max(abs(x), abs(y)); return -.16 + (0 if d < 7 else min(1, (d - 7) / 12) * .9 * (noise.noise(V((x * .09, y * .09, 0))) + .15))


rumah = [(-13, 9, .5), (-3, 17, .1), (9, 14, -.35), (16, 2, -1.4), (14, -11, -2.3), (3, -16, 3.0), (-9, -14, 2.5), (-17, -3, 1.4)]
k = 0
for ring, (r, m, s) in enumerate(((7.8, 34, .9), (10.8, 26, 1.35), (20, 40, 1.9), (30, 46, 2.5))):
    for i in range(m):
        a = 2 * math.pi * (i + random.uniform(-.3, .3)) / m; q = r * random.uniform(.93, 1.12); x, y = q * math.cos(a), q * math.sin(a)
        if any((x - h[0]) ** 2 + (y - h[1]) ** 2 < 14 for h in rumah) or (abs(x + 1.2) < 4 and 2 < y < 8.6):
            continue
        g = random.uniform(.8, 1.2) * s; k += 1; z = z0(x, y)
        if ring == 0:
            dup(random.choice(semak), f"Env_Semak{k}", (x, y, z - .05), (g * 1.15, g, g * 1.1), random.uniform(0, 6))
        else:
            t = random.uniform(1.3, 2.0) * s * .8
            dup(bt, f"Env_Batang{k}", (x, y, z - .1), (g, g, t + .3)); dup(random.choice(taj), f"Env_Tajuk{k}", (x, y, z + t + .45 * g), (g, g, g * random.uniform(.9, 1.2)), random.uniform(0, 6))
# rumah tetangga
JN = clay("Env_Jendela", (255, 206, 120), .4, emit=1); drv(bsdf(JN).inputs["Emission Strength"], "default_value", root, "0.05+2.6*lampu")
PT = clay("Env_Pintu", (110, 70, 46), .7)
for i, (x, y, rz) in enumerate(rumah):
    e = empty(f"Env_Rumah{i}", (0, 0, 0), C, root); w, d, h = random.uniform(4, 5.4), 3.4, random.uniform(2.3, 2.8)
    td = clay(f"Env_Tembok{i % 4}", ((222, 200, 164), (176, 204, 196), (226, 176, 150), (196, 196, 214))[i % 4], .85); at = stone(f"Env_Atap{i % 3}", ((168, 74, 52), (120, 84, 70), (150, 96, 60))[i % 3], ((120, 48, 38), (84, 58, 50), (106, 66, 42))[i % 3], .85, .8, 12)
    box(f"Env_Dinding{i}", (0, 0, h / 2), (w, d, h), td, C, e, .06)
    a, b, t = w / 2 + .45, d / 2 + .5, 1.25
    mesh(f"Env_Atap{i}", [(-a, -b, h), (a, -b, h), (a, b, h), (-a, b, h), (-a * .72, 0, h + t), (a * .72, 0, h + t)], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (3, 2, 1, 0)], at, C, e, smooth=False)
    box(f"Env_Pintu{i}", (.2, -d / 2 - .02, .95), (.85, .08, 1.9), PT, C, e, .02)
    for sx in (-1, 1):
        box(f"Env_Jendela{i}{sx}", (sx * w * .32, -d / 2 - .02, 1.35), (.8, .06, .85), JN, C, e, .02); box(f"Env_Kusen{i}{sx}", (sx * w * .32, -d / 2 - .05, 1.35), (.05, .05, .85), PT, C, e, 0)
    e.location, e.rotation_euler = (x, y, z0(x, y) - .1), (0, 0, rz)
# tiang listrik + kabel melengkung
TG, KB = clay("Env_Tiang", (136, 130, 124), .8), clay("Env_Kabel", (26, 26, 30), .6)
tp = [(-9.5, 12.5), (6.2, 10.4), (12.4, -4.5), (.6, -11.6), (-12, -6.2)]
for i, (x, y) in enumerate(tp):
    z = z0(x, y); cyl(f"Env_Tiang{i}", (x, y, z + 2.9), .09, 5.9, TG, C, par=root); box(f"Env_Palang{i}", (x, y, z + 5.5), (1.1, .1, .1), TG, C, root, .01)
    X, Y = tp[(i + 1) % len(tp)]; Z = z0(X, Y)
    for dx in (-.45, .45):
        curve(f"Env_Kabel{i}{dx}", [(x + (X - x) * u + dx, y + (Y - y) * u, z + (Z - z) * u + 5.55 - 1.1 * 4 * u * (1 - u)) for u in [q / 8 for q in range(9)]], .014, KB, C, root)
# bukit jauh berlapis
for j, (r, hh, col) in enumerate(((38, 5.5, (58, 88, 78)), (46, 9.5, (70, 96, 112)))):
    vs = []; m = 120
    for i in range(m):
        a = 2 * math.pi * i / m; p = V((math.cos(a), math.sin(a), 0)); q = hh * (.55 + .6 * abs(noise.noise(p * 3.1 + V((j * 9, 0, 0)))) + .25 * noise.noise(p * 8))
        vs += [tuple(p * (r - 5) + V((0, 0, -1))), tuple(p * r + V((0, 0, q)))]
    mesh(f"Env_Bukit{j}", vs, [(2 * i, 2 * i + 1, (2 * i + 3) % (2 * m), (2 * i + 2) % (2 * m)) for i in range(m)], stone(f"Env_Bukit{j}", col, tuple(int(c * .75) for c in col), .98, .3, .5), C, root)
# awan clay
AW = clay("Env_Awan", (236, 238, 246), .95)
aw = [gumpal(f"_a{k}", AW, k + 31, [((0, 0, 0), (1.5, .7, .55)), ((1.1, 0, -.1), (.9, .55, .4)), ((-1.2, 0, -.1), (1., .55, .42)), ((.3, 0, .4), (.8, .5, .5))]) for k in range(2)]
for i in range(22):
    a = 2 * math.pi * (i + random.uniform(-.25, .25)) / 22; r = random.uniform(26, 34); g = random.uniform(1.3, 2.6)
    dup(aw[i % 2], f"Env_Awan{i}", (r * math.cos(a), r * math.sin(a), random.uniform(10, 22)), (g, g, g * .8), a + math.pi / 2)
# ------- plafon 5 x 4.6 m (titik asal di tengah, bidang bawah z=0), panel 60 cm dengan nat
C = newcol("ENV_Plafon"); root = empty("PLAFON_Root", (0, 0, 0), C)
P1, P2, NT = stone("Plafon_Panel", (232, 232, 226), (216, 217, 212), .95, .5, 22), stone("Plafon_Panel2", (222, 224, 220), (204, 206, 204), .95, .5, 22), clay("Plafon_Nat", (150, 156, 158), .6)
for i in range(8):
    for j in range(8):
        box(f"Plafon_{i}{j}", (-2.17 + i * .62, -2.17 + j * .62, .03), (.592, .592, .04), P1 if (i + j) % 2 else P2, C, root, .012)
box("Plafon_Dasar", (0, 0, .07), (5, 5, .02), NT, C, root, 0)
for s in (-1, 1):
    box(f"Plafon_LisX{s}", (0, s * 2.12, -.04), (4.7, .10, .10), P1, C, root, .03); box(f"Plafon_LisY{s}", (s * 2.12, 0, -.04), (.10, 4.7, .10), P1, C, root, .03)
for o in C.objects:
    o.visible_shadow = False
# ------- hiasan dinding kamar (cocok untuk SET_kamar_gamer: dinding x=+-2, y=2)
C = newcol("ENV_HiasKamar"); root = empty("HIAS_Root", (0, 0, 0), C)
WP, WQ = clay("Hias_Garis", (124, 104, 142), .92), clay("Hias_Titik", (226, 184, 120), .85)
TX = [clay(f"Hias_Gambar{i}", c, .8) for i, c in enumerate(((226, 120, 96), (104, 168, 176), (240, 206, 120), (150, 126, 190)))]
KY, KR = clay("Hias_Bingkai", (92, 62, 44), .7), clay("Hias_Kertas", (240, 234, 220), .9)
for i in range(20):                                  # wallpaper garis + titik, dinding belakang dan kiri/kanan
    u = -1.9 + i * .2
    box(f"Hias_GB{i}", (u, 1.992, 1.88), (.085, .008, 1.74), WP, C, root, 0)
    for sx in (-1, 1):
        if sx < 0 or not -.6 < u < 1.6:
            box(f"Hias_GS{i}{sx}", (sx * 1.992, u, 1.88), (.008, .085, 1.74), WP, C, root, 0)
    for k in range(5):
        cyl(f"Hias_T{i}{k}", (u + .1, 1.99, 1.18 + k * .34 + (.17 if i % 2 else 0)), .016, .008, WQ, C, (R(90), 0, 0), root, 12)
        if u < 1.7:
            cyl(f"Hias_S{i}{k}", (-1.99, u + .1, 1.18 + k * .34 + (.17 if i % 2 else 0)), .016, .008, WQ, C, (0, R(90), 0), root, 12)
random.seed(4)
for i, (x, z, w, h) in enumerate(((-.98, 1.42, .30, .38), (-.98, 2.02, .24, .24), (1.12, 1.78, .34, .26), (1.62, 1.62, .26, .36), (1.58, 2.16, .34, .24))):
    box(f"Hias_Bingkai{i}", (x, 1.975, z), (w + .05, .03, h + .05), KY, C, root, .008); box(f"Hias_Alas{i}", (x, 1.958, z), (w, .01, h), KR, C, root, 0)
    sph(f"Hias_Bulat{i}", (x - w * .12, 1.952, z + h * .1), (w * .24, .005, w * .24), TX[i % 4], C, root); box(f"Hias_Kotak{i}", (x, 1.952, z - h * .28), (w * .8, .008, h * .22), TX[(i + 1) % 4], C, root, 0)
for i, (y, z) in enumerate(((.55, 1.6), (1.15, 1.75), (-1.0, 1.7))):
    box(f"Hias_BingkaiK{i}", (-1.975, y, z), (.03, .36, .46), KY, C, root, .008); box(f"Hias_AlasK{i}", (-1.958, y, z), (.01, .30, .40), TX[i], C, root, 0); sph(f"Hias_BulatK{i}", (-1.95, y, z + .03), (.006, .08, .10), KR, C, root)
LP = clay("Hias_Bohlam", (255, 214, 140), .4, emit=5)    # lampu tumblr
for nm, P in (("B", [(-2 + 4 * q / 24, 1.95, 2.52 - .10 * abs(math.sin(q / 24 * math.pi * 4))) for q in range(25)]), ("K", [(-1.95, -2 + 4 * q / 24, 2.52 - .10 * abs(math.sin(q / 24 * math.pi * 4))) for q in range(25)])):
    curve(f"Hias_KabelLampu{nm}", P, .004, KY, C, root)
    for q, p_ in enumerate(P):
        sph(f"Hias_Bohlam{nm}{q}", (p_[0], p_[1], p_[2] - .025), (.016, .016, .022), LP, C, root, 12)
save("sets/ENV_Sekitar.blend")
