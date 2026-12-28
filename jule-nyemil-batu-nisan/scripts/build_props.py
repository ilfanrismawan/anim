"""Prop -> assets/props/PROP_Nisan.blend. Tiap collection punya root & kontrol sendiri, aman di-append satu per satu.
Tata letak pameran di X: nisan 0, serpihan 1.2, keripik 2, gigi 2.7, KTP 3.4, nasi kuning 4.2, mimbar 5.6"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib_nisan import *  # noqa

start()
random.seed(7)
BATU = stone("Nisan_Batu")
BEKAS = stone("Nisan_BekasGigit", (206, 206, 208), (170, 170, 176), .9, .6, 14)
LUMUT = stone("Nisan_Lumut", (92, 138, 60), (48, 84, 34), .95, .8, 30)
TANAH = stone("Nisan_Tanah", (112, 78, 52), (62, 42, 30), .98, 1., 12)


def slab(n, w, h, t, m, col):
    """Lempeng nisan beratap lengkung, bagian bawah di z=0."""
    pts = [(-w / 2, 0), (w / 2, 0)] + [(w / 2 * math.cos(a), h - w / 2 + w / 2 * math.sin(a)) for a in [math.pi * i / 24 for i in range(25)]]
    k = len(pts)
    vs = [(x, -t / 2, z) for x, z in pts] + [(x, t / 2, z) for x, z in pts]
    fs = [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i + k, (i + 1) % k + k, (i + 1) % k, i) for i in range(k)]
    o = mesh(n, vs, fs, m, col, smooth=False)
    bpy.context.view_layer.objects.active = o
    return o


# ---------------- 1. nisan camilan: 4 tahap gigitan
C = newcol("PROP_NisanCamilan")
root = empty("NISAN_Root", (0, 0, 0), C)
prop(root, "gigit", 0, "0 utuh, 1/2/3 = jumlah gigitan", 0, 3)
W, H, T = .46, .74, .11
bites = [(.20, .66, .105), (.02, .765, .115), (-.17, .64, .125)]
for st in range(4):
    o = slab(f"Nisan_Tahap{st}", W, H, T, BATU, C)
    o.data.materials.append(BEKAS)
    for i, (x, z, r) in enumerate(bites[:st]):
        cuts = []
        for k in range(7):                                     # cetakan gigi: deret lingkaran kecil di tepi gigitan
            a = R(180 + (x > .1) * -25 + (x < -.1) * 25 + 30 * k)
            cuts.append((x + r * .82 * math.cos(a), z + r * .82 * math.sin(a), r * .3))
        cuts.append((x, z, r * .92))
        for cx, cz, cr in cuts:
            bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=cr, depth=.4, location=(cx, 0, cz), rotation=(R(90), 0, 0))
            c = bpy.context.object
            c.data.materials.append(BEKAS)
            bm = o.modifiers.new("b", "BOOLEAN")
            bm.object, bm.operation, bm.solver = c, "DIFFERENCE", "EXACT"
            bm.material_mode = "TRANSFER"
            bpy.context.view_layer.objects.active = o
            bpy.ops.object.modifier_apply(modifier="b")
            bpy.data.objects.remove(c)
    b = o.modifiers.new("Bevel", "BEVEL")
    b.width, b.segments, b.limit_method, b.angle_limit = .012, 3, "ANGLE", R(50)
    b.use_clamp_overlap = True
    o.parent = root
    show_if(o, root, f"round(gigit) == {st}")
um = img_mat("Nisan_Ukiran", "ukiran_nisan.png", alpha=True, rough=.9)
plane("Nisan_Teks", (0, -T / 2 - .0015, .30), .39, .35, um, C, root)
base = box("Nisan_Alas", (0, 0, -.03), (.60, .24, .08), BATU, C, root, .015)
for i in range(16):
    x = random.uniform(-.3, .3)
    s = random.uniform(.018, .042)
    sph(f"Nisan_LumutGumpal{i}", (x, random.choice((-.115, -.105, .1)), random.uniform(.0, .02)), (s * 1.4, s, s * .7), LUMUT, C, root, 12)

# ---------------- 2. serpihan (siap digenggam) + remah
C = newcol("PROP_Serpihan")
root = empty("SERPIHAN_Root", (1.2, 0, 0), C)


def rock(n, loc, s, m, col, par, seed):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1, location=loc)
    o = bpy.context.object
    o.name = n
    for v in o.data.vertices:
        v.co *= 1 + .55 * noise.noise(v.co * 1.3 + V((seed * 3.1, seed, 0)))
        v.co = V([round(c * 2.6) / 2.6 * .45 + c * .55 for c in v.co])
    o.scale = s
    o.rotation_euler = (0, 0, seed)
    o.data.materials.append(m)
    return relink(o, col, par)


rock("Serpihan_Genggam", (1.2, 0, .06), (.075, .035, .055), BATU, C, root, 1)
rock("Serpihan_B", (1.38, .03, .035), (.05, .035, .034), BATU, C, root, 2)
rock("Serpihan_C", (1.04, .05, .03), (.045, .04, .028), BEKAS, C, root, 3)
rock("Serpihan_D", (1.28, -.13, .024), (.035, .03, .024), BATU, C, root, 4)
for i in range(18):
    s = random.uniform(.005, .013)
    rock(f"Remah{i}", (1.2 + random.uniform(-.24, .24), random.uniform(-.2, .12), s * .7), (s, s, s * .8), random.choice((BATU, BEKAS)), C, root, i + 5)

# ---------------- 3. bungkus keripik nisan
C = newcol("PROP_KeripikNisan")
root = empty("KERIPIK_Root", (2, 0, 0), C)
bm = img_mat("Keripik_Bungkus", "bungkus_keripik.png", rough=.28)
FOIL = clay("Keripik_Foil", (196, 196, 206), .25, metal=.8)
nx, nz = 24, 30
w, h = .30, .40
for side, mt in ((-1, bm), (1, clay("Keripik_Belakang", (70, 48, 118), .3))):
    vs, uv, fs = [], [], []
    for j in range(nz + 1):
        for i in range(nx + 1):
            u, v = i / nx, j / nz
            puff = (math.sin(math.pi * u) * math.sin(math.pi * v)) ** .55 * .062
            kr = .004 * noise.noise(V((u * 9, v * 5, side))) * (1 if .04 < v < .96 else 0)
            vs.append((2 + (u - .5) * w * (1 - .06 * math.sin(math.pi * v)), side * (puff + kr + .001), v * h + .002))
            uv.append((u, v))
    for j in range(nz):
        for i in range(nx):
            a = j * (nx + 1) + i
            q = (a, a + 1, a + nx + 2, a + nx + 1)
            fs.append(q if side < 0 else q[::-1])
    mesh(f"Keripik_Sisi{side}", vs, fs, mt, C, root, uvs=uv)
for z in (.007, h - .005):
    box(f"Keripik_Segel{z:.2f}", (2, 0, z), (w, .006, .018), FOIL, C, root, .002)
for i, (x, y, z) in enumerate([(1.80, -.10, .02), (2.20, -.12, .02), (2.12, -.20, .018), (1.90, -.21, .018)]):
    k = slab(f"Keripik_Nisan{i}", .07, .10, .016, BATU, C)
    b = k.modifiers.new("Bevel", "BEVEL")
    b.width, b.segments = .004, 2
    k.location, k.rotation_euler = (x, y, .012), (R(-82), 0, random.uniform(-1, 1))
    relink(k, C, root)

# ---------------- 4. gigi rontok
C = newcol("PROP_GigiRontok")
root = empty("GIGI_Root", (2.7, 0, 0), C)
GIGI = clay("Gigi_Putih", (250, 246, 232), .22, coat=.6)
MERAH = clay("Gigi_Mata", (20, 20, 24), .1)
for i, (x, y, rz) in enumerate([(2.62, 0, .3), (2.76, -.06, -.4), (2.70, .10, 1.2)]):
    g = [sph("g", (x + dx, y, .062), (.021, .024, .024), GIGI, C, None, 20) for dx in (-.013, .013)]
    g += [sph("g", (x + dx, y, .032), (.0105, .013, .034), GIGI, C, None, 16) for dx in (-.018, .018)]
    o = join(g, f"Gigi_{i}")
    rm = o.modifiers.new("Lebur", "REMESH")
    rm.mode, rm.voxel_size = "VOXEL", .0022
    rm.use_smooth_shade = True
    o.modifiers.new("Halus", "SMOOTH").iterations = 8
    relink(o, C, root)
    for sx in (-1, 1):                                         # mata mungil: gigi ikut kaget
        sph(f"Gigi_{i}_Mata{sx}", (x + .011 * sx, y - .022, .062), (.0042, .003, .0055), MERAH, C, o, 12)
    sph(f"Gigi_{i}_Mulut", (x, y - .024, .049), (.0035, .003, .0045), MERAH, C, o, 12)

# ---------------- 5. KTP yang berubah status
C = newcol("PROP_KTP")
root = empty("KTP_Root", (3.4, 0, 0), C)
prop(root, "nasi", 0, "0 = STATUS MANUSIA, 1 = STATUS NASI KUNING")
piv = empty("KTP_Pivot", (3.4, 0, .20), C, root)
box("KTP_Kartu", (3.4, .0045, .20), (.56, .007, .35), clay("KTP_Plastik", (240, 240, 236), .3, coat=.5), C, piv, .003)
plane("KTP_Muka", (3.4, 0, .20), .55, .344, img_mix("KTP_Gambar", "ktp_manusia.png", "ktp_nasikuning.png", root, "nasi"), C, piv)

# ---------------- 6. nasi kuning
C = newcol("PROP_NasiKuning")
root = empty("NASI_Root", (4.2, 0, 0), C)
prop(root, "mata", 1, "1 = tumpeng punya wajah Jule (mata + poni telur dadar)")
NASI = stone("Nasi_Kuning", (255, 206, 44), (236, 164, 14), .55, 1., 45)
DAUN = clay("Nasi_Daun", (52, 120, 48), .45)
cyl("Nasi_Piring", (4.2, 0, .012), .25, .024, clay("Nasi_PiringPutih", (244, 244, 240), .18, coat=.8), C, par=root, seg=48)
tor("Nasi_Bibir", (4.2, 0, .026), .245, .014, bpy.data.materials["Nasi_PiringPutih"], C, par=root)
for i in range(8):
    a = i * math.tau / 8
    p = V((4.2 + .15 * math.cos(a), .15 * math.sin(a), .034))
    sph(f"Nasi_Daun{i}", p, (.095, .045, .006), DAUN, C, root, 16).rotation_euler.z = a
prof = [(.142, .035), (.146, .06), (.120, .13), (.085, .21), (.05, .285), (.022, .325), (.0, .335)]
vs, fs, S = [], [], 40
for r, z in prof:
    for k in range(S):
        a = k * math.tau / S
        q = r * (1 + .03 * noise.noise(V((math.cos(a) * 3, math.sin(a) * 3, z * 25))))
        vs.append((4.2 + q * math.cos(a), q * math.sin(a), z))
for j in range(len(prof) - 1):
    for k in range(S):
        fs.append((j * S + k, j * S + (k + 1) % S, (j + 1) * S + (k + 1) % S, (j + 1) * S + k))
o = mesh("Nasi_Tumpeng", vs, fs, NASI, C, root)
o.modifiers.new("Sub", "SUBSURF").render_levels = 2
bulir = clay("Nasi_Bulir", (255, 214, 70), .5)
g = []
for i in range(90):
    z = random.uniform(.05, .29)
    r = .146 * (1 - (z - .05) / .30) + .002
    a = random.uniform(0, math.tau)
    if math.sin(a) < -.75 and .10 < z < .22:
        continue
    s = sph("b", (4.2 + r * math.cos(a), r * math.sin(a), z), (.0095, .0045, .0045), bulir, C, None, 8)
    s.rotation_euler = (random.random() * 3, random.random() * 3, random.random() * 3)
    g.append(s)
relink(join(g, "Nasi_BulirBulir"), C, root)
CABE = clay("Nasi_Cabe", (214, 30, 26), .2, coat=.7)
sph("Nasi_CabePucuk", (4.2, 0, .345), (.014, .014, .036), CABE, C, root, 16)
for sx, y in ((.17, -.07), (-.175, -.05)):
    sph(f"Nasi_TelurPutih{sx}", (4.2 + sx, y, .05), (.048, .038, .016), clay("Nasi_TelurP", (252, 250, 242), .3), C, root, 24)
    sph(f"Nasi_TelurKuning{sx}", (4.2 + sx, y, .062), (.021, .021, .013), clay("Nasi_TelurK", (255, 160, 24), .2, coat=.6), C, root, 20)
for i in range(5):
    cyl(f"Nasi_Timun{i}", (4.2 - .07 + i * .036, -.178 - .012 * math.sin(i), .047), .026, .006, clay("Nasi_TimunMat", (176, 216, 124), .4), C, (R(-28), 0, 0), root, 24)
gel = clay("Nasi_Mata", (12, 12, 14), .05)
muka = []
for sx in (-1, 1):
    muka.append(sph(f"Nasi_Mata{sx}", (4.2 + .034 * sx, -.094, .172), (.012, .009, .015), gel, C, root, 20))
    muka.append(sph(f"Nasi_Pipi{sx}", (4.2 + .060 * sx, -.096, .140), (.013, .006, .008), clay("Nasi_PipiMat", (250, 110, 110), .6), C, root, 16))
muka.append(curve("Nasi_Mulut", [(4.2 - .018, -.110, .143), (4.2, -.116, .134), (4.2 + .018, -.110, .143)], .003, gel, C, root))
for o in muka:
    show_if(o, root, "mata > 0.5")

# ---------------- 7. mimbar pidato (tanpa sosok/lambang negara asli)
C = newcol("PROP_MimbarPidato")
root = empty("MIMBAR_Root", (5.6, 0, 0), C)
prop(root, "lampu_mic", 1, "LED merah mikrofon")
KAYU = stone("Mimbar_Kayu", (128, 70, 40), (84, 42, 24), .35, .1, 5)
EMAS = clay("Mimbar_Emas", (236, 186, 70), .25, metal=.9)
HIT = clay("Mimbar_Hitam", (24, 24, 28), .45)
box("Mimbar_Kaki", (5.6, 0, .05), (.86, .56, .10), KAYU, C, root, .02)
box("Mimbar_Badan", (5.6, 0, .53), (.70, .40, .88), KAYU, C, root, .03)
box("Mimbar_List", (5.6, 0, .965), (.80, .50, .03), EMAS, C, root, .01)
box("Mimbar_Atas", (5.6, .01, 1.02), (.82, .52, .05), KAYU, C, root, .015, (R(12), 0, 0))
box("Mimbar_PapanBingkai", (5.6, -.205, .62), (.60, .02, .27), EMAS, C, root, .01)
plane("Mimbar_Papan", (5.6, -.217, .62), .56, .235, img_mat("Mimbar_PapanMat", "papan_mimbar.png"), C, root)
sph("Mimbar_Lencana", (5.6, -.20, .30), (.085, .02, .085), EMAS, C, root, 32)
LED = clay("Mimbar_LED", (255, 40, 30), .3, emit=1.)
drv(bsdf(LED).inputs["Emission Strength"], "default_value", root, "3*lampu_mic")
for i, (x, rz) in enumerate([(-.17, .25), (0, 0), (.17, -.25)]):
    top = (5.6 + x * .8, -.13, 1.33)
    curve(f"Mic_Leher{i}", [(5.6 + x, -.10, 1.02), (5.6 + x, -.06, 1.15), (5.6 + x * .9, -.06, 1.26), top], .008, HIT, C, root)
    sph(f"Mic_Busa{i}", (top[0], -.125, 1.36), (.034, .034, .046), clay(f"Mic_BusaMat{i}", [(200, 40, 40), (40, 40, 46), (40, 90, 180)][i], .95), C, root, 20)
    tor(f"Mic_Ring{i}", (top[0], -.13, 1.322), .019, .005, LED, C, par=root)
for sx in (-1, 1):                                              # umbul-umbul merah-putih polos di kiri/kanan
    x = 5.6 + .66 * sx
    cyl(f"Mimbar_Tiang{sx}", (x, .22, .95), .014, 1.9, EMAS, C, par=root)
    sph(f"Mimbar_Bola{sx}", (x, .22, 1.92), (.032, .032, .032), EMAS, C, root, 20)
    for k, cc in enumerate([(206, 24, 34), (246, 244, 240)]):
        vs, fs = [], []
        for j in range(13):
            for i in range(9):
                u, v = i / 8, j / 12
                vs.append((x + sx * (.015 + .24 * u * (1 - .35 * (v + k) / 2)), .22 + .028 * math.sin(u * 9 + v) * u, 1.86 - (v + k) * .42 - .05 * u * u))
        for j in range(12):
            for i in range(8):
                a = j * 9 + i
                fs.append((a, a + 1, a + 10, a + 9))
        o = mesh(f"Mimbar_Kain{sx}_{k}", vs, fs, clay(f"Mimbar_Kain{k}", cc, .8), C, root)
        o.modifiers.new("Tebal", "SOLIDIFY").thickness = .006
save("props/PROP_Nisan.blend")
