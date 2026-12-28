"""SET_DesaAnu.blend: jalan tanah, gapura, 5 rumah bilik, pohon, pisang, pagar bambu, lampu jalan.
Gapura (jalan keluar) di y=+8; kampung memanjang ke -Y. Lampu punya prop 'preset' (sore/malam)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from da_lib import *  # noqa: E402,F403

C.clear_scene()
S = newcol("SET_DesaAnu")
RNG = random.Random(7)


def tanah(nt, b):
    g = tex(nt, "ShaderNodeTexNoise", 1.6, Detail=9)
    fine = tex(nt, "ShaderNodeTexNoise", 26, Detail=6)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    ab = nt.nodes.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"
    nt.links.new(sep.outputs[0], ab.inputs[0])
    ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"
    nt.links.new(g.outputs[0], ad.inputs[0]); ad.inputs[1].default_value = 1.1; nt.links.new(ab.outputs[0], ad.inputs[2])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs[1].default_value, mr.inputs[2].default_value = 1.6, 2.3
    nt.links.new(ad.outputs[0], mr.inputs[0])
    path = ramp(nt, fine.outputs[0], [(.3, (.20, .115, .06)), (.7, (.42, .27, .16))])
    grass = ramp(nt, fine.outputs[0], [(.3, (.035, .075, .02)), (.7, (.13, .22, .06))])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    nt.links.new(mr.outputs[0], mx.inputs[0]); nt.links.new(path, mx.inputs[6]); nt.links.new(grass, mx.inputs[7])
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = .95
    bump(nt, b, fine.outputs[0], .6, .03)


def hgt(x, y):
    a = max(0, abs(x) - 1.5)
    return min(1, a / 2) * (.10 + .16 * noise.noise(V((x * .35, y * .35, 0)))) + .02 * noise.noise(V((x * 2, y * 2, 3)))


N, W_ = 140, 44
vs = [(-W_ / 2 + W_ * i / N, -30 + 48 * j / N, 0) for j in range(N + 1) for i in range(N + 1)]
vs = [(x, y, hgt(x, y)) for x, y, _ in vs]
fs = [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(N) for i in range(N)]
mesh("DA_Tanah", vs, fs, pmat("DA_Tanah", tanah), S, smooth=True)

# rumput: satu mesh gabungan
gv, gf = [], []
for _ in range(5200):
    x = RNG.choice((-1, 1)) * (1.55 + abs(RNG.gauss(0, 2.6)))
    y = RNG.uniform(-17, 11)
    z, h, a, w = hgt(x, y), RNG.uniform(.07, .24), RNG.uniform(0, 6.28), RNG.uniform(.010, .02)
    lx, ly = RNG.uniform(-.09, .09), RNG.uniform(-.09, .09)
    k = len(gv)
    gv += [(x - w * math.cos(a), y - w * math.sin(a), z - .01), (x + w * math.cos(a), y + w * math.sin(a), z - .01), (x + lx, y + ly, z + h)]
    gf.append((k, k + 1, k + 2))
mesh("DA_Rumput", gv, gf, clay("DA_Rumput", (.12, .24, .06), .8, 0), S)

KAYU, KAYU2 = clay("DA_Kayu", (.23, .12, .055), .75, 0), clay("DA_KayuMuda", (.42, .26, .12), .75, 0)
BATA = clay("DA_Bata", (.42, .13, .07), .85, 0)
PUTIH = clay("DA_Kapur", (.75, .70, .60), .85, 0)
HIJAU = clay("DA_CatHijau", (.05, .22, .13), .6, 0)


def bilik(nt, b):
    ck = tex(nt, "ShaderNodeTexChecker", 9)
    n = tex(nt, "ShaderNodeTexNoise", 40, vec_scale=(1, 1, .1), Detail=4)
    c1 = ramp(nt, n.outputs[0], [(.3, (.42, .28, .13)), (.7, (.66, .48, .25))])
    c2 = ramp(nt, n.outputs[0], [(.3, (.27, .16, .07)), (.7, (.47, .31, .15))])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    nt.links.new(ck.outputs[1], mx.inputs[0]); nt.links.new(c1, mx.inputs[6]); nt.links.new(c2, mx.inputs[7])
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = .8
    bump(nt, b, ck.outputs[1], .5, .015)


def genteng(nt, b):
    w = tex(nt, "ShaderNodeTexWave", 2.2, bands_direction="X")
    w2 = tex(nt, "ShaderNodeTexWave", 1.4, bands_direction="Y", wave_profile="SAW")
    n = tex(nt, "ShaderNodeTexNoise", 5, Detail=6)
    nt.links.new(ramp(nt, n.outputs[0], [(.3, (.16, .055, .03)), (.7, (.40, .15, .07))]), b.inputs["Base Color"])
    a = nt.nodes.new("ShaderNodeMath")
    nt.links.new(w.outputs[1], a.inputs[0]); nt.links.new(w2.outputs[1], a.inputs[1])
    bump(nt, b, a.outputs[0], .9, .05)
    b.inputs["Roughness"].default_value = .8


BILIK, GENTENG = pmat("DA_Bilik", bilik), pmat("DA_Genteng", genteng)
JEND = emit("DA_Jendela", (1, .55, .2), 5)
C.APPLY_BOX_SCALE = True


def rumah(i, x, y, rz):
    r = C.empty(f"DA_Rumah{i}", (x, y, hgt(x, y) - .05), None, S)
    r.rotation_euler.z = R(rz)
    B = lambda n, l, s, m, **k: C.box(f"DA_R{i}_{n}", l, s, m, S, r, **k)  # noqa: E731
    B("Badan", (0, 0, 1.55), (3.4, 2.8, 2.1), BILIK)
    B("Lantai", (0, -.45, .42), (3.8, 3.8, .12), KAYU2)
    for a in (-1.75, 1.75):
        for b in (-2.2, -1.42, 1.35):
            B(f"Tiang{a}{b}", (a, b, 1.3), (.13, .13, 2.65), KAYU)
    B("Pintu", (-.75, -1.42, 1.38), (.85, .06, 1.75), KAYU)
    B("Kusen", (.75, -1.42, 1.65), (1.05, .07, .95), KAYU)
    B("Jendela", (.75, -1.45, 1.65), (.85, .04, .75), JEND, bevel=0)
    for k in (-.14, .14):
        B(f"Kisi{k}", (.75 + k, -1.48, 1.65), (.045, .03, .78), KAYU)
    B("Tangga", (-.75, -2.55, .2), (1., .4, .22), KAYU2)
    B("Pagar", (.75, -2.25, .95), (1.9, .06, .07), KAYU)
    for sg in (-1, 1):
        B(f"Atap{sg}", (0, sg * 1.25 - .35, 3.22), (4.5, 3.05, .11), GENTENG, rot=(R(-sg * 33), 0, 0))
    B("Bubungan", (0, -.35, 4.05), (4.6, .22, .16), KAYU)


for i, h in enumerate([(-5.3, 3.4, 62), (5.4, 1.2, -66), (-5.6, -3.0, 74), (5.6, -5.4, -72), (-5.2, -9.5, 60)]):
    rumah(i, *h)

# gapura
G = C.empty("DA_Gapura", (0, 8, 0), None, S)
for sg in (-1, 1):
    C.box(f"DA_G_Kaki{sg}", (sg * 2.05, 0, .35), (.95, .95, .7), PUTIH, S, G)
    C.box(f"DA_G_Pilar{sg}", (sg * 2.05, 0, 1.85), (.66, .66, 2.5), BATA, S, G)
    C.box(f"DA_G_Topi{sg}", (sg * 2.05, 0, 3.15), (.9, .9, .16), PUTIH, S, G)
C.box("DA_G_Balok", (0, 0, 3.42), (5.4, .38, .62), HIJAU, S, G)
for sg in (-1, 1):
    C.box(f"DA_G_Atap{sg}", (0, sg * .42, 4.02), (6., 1.0, .09), GENTENG, S, G, rot=(R(-sg * 32), 0, 0))
KUNING = clay("DA_HurufKuning", (.95, .68, .12), .5, 0, .01, (.95, .6, .1), .35)
C.text_obj("DA_G_TeksDalam", "DESA ANU", (0, -.21, 3.42), (R(90), 0, 0), .46, KUNING, S, G, .015)
C.text_obj("DA_G_TeksLuar", "DESA ANU", (0, .21, 3.42), (R(90), 0, R(180)), .46, KUNING, S, G, .015)

# pagar bambu & lampu jalan
BAMBU = clay("DA_Bambu", (.52, .46, .18), .6, 0)
for sg in (-1, 1):
    for k in range(26):
        y = 6.6 - k * .62
        if (k % 9) in (3, 4):
            continue
        x = sg * 2.75
        C.cylinder(f"DA_Pgr{sg}{k}", (x, y, .42 + hgt(x, y)), (R(RNG.uniform(-5, 5)), R(RNG.uniform(-5, 5)), 0), .032, .95, BAMBU, None, S, bevel=0, verts=10)
        C.cylinder(f"DA_PgrH{sg}{k}", (x, y - .31, .62 + hgt(x, y)), (R(90), 0, 0), .022, .7, BAMBU, None, S, bevel=0, verts=8)
BOHLAM = emit("DA_Bohlam", (1, .62, .25), 30)
for j, (x, y) in enumerate([(-2.45, 5.6), (2.45, -1.2), (-2.45, -6.6)]):
    s = -1 if x > 0 else 1
    C.cylinder(f"DA_LampuTiang{j}", (x, y, 1.55), (0, 0, 0), .05, 3.1, KAYU, None, S, verts=12)
    C.box(f"DA_LampuLengan{j}", (x + s * .3, y, 3.02), (.7, .05, .05), KAYU, S)
    C.cone(f"DA_LampuTudung{j}", (x + s * .6, y, 2.93), (0, 0, 0), .2, .05, .13, HIJAU, None, S)
    C.sphere(f"DA_LampuBohlam{j}", (x + s * .6, y, 2.85), (.065,) * 3, BOHLAM, None, S, 1)

# pohon & pisang
DAUN = [clay(f"DA_Daun{k}", c, .8, 0) for k, c in enumerate([(.05, .14, .045), (.08, .19, .05), (.04, .11, .06)])]
for i, (x, y, s) in enumerate([(-8.5, 7, 1.4), (8, 6, 1.3), (-9, -1, 1.5), (9.2, -2, 1.5), (-8.5, -7, 1.3), (8.5, -10, 1.6), (-4.6, 10.5, 1.2), (4.8, 11, 1.3), (0, -19, 1.9), (-6, -16, 1.6), (6, -16, 1.6)]):
    C.cone(f"DA_Batang{i}", (x, y, 1.5 * s), (0, R(RNG.uniform(-6, 6)), 0), .24 * s, .11 * s, 3.2 * s, KAYU, None, S, verts=12)
    for k in range(6):
        o = C.sphere(f"DA_Tajuk{i}_{k}", (x + RNG.uniform(-.9, .9) * s, y + RNG.uniform(-.9, .9) * s, (3.1 + RNG.uniform(-.3, 1.1)) * s), tuple(RNG.uniform(.7, 1.05) * s for _ in range(3)), DAUN[k % 3], None, S, 1, segs=14, rings=9)
        for v in o.data.vertices:
            v.co *= 1 + .22 * noise.noise(v.co * 3 + V((i, k, 0)))
for i, (x, y, w, h) in enumerate([(-16, 30, 16, 7), (4, 36, 20, 9.5), (22, 30, 15, 6.5), (-26, 8, 9, 7), (27, 4, 9, 7), (-14, -34, 15, 7), (10, -36, 18, 8)]):
    C.sphere(f"DA_Bukit{i}", (x, y, -1.2), (w, 7, h), DAUN[2], None, S, 1)
C.plane("DA_TanahJauh", (0, 0, -.06), (160, 160), DAUN[2], S)
PIS = clay("DA_Pisang", (.16, .36, .07), .55, .05)
for i, (x, y) in enumerate([(-3.7, 6.2), (3.7, 4.4), (-3.6, -.6), (3.8, -2.6), (-3.8, -5.9), (3.7, -8.6)]):
    z0 = hgt(x, y)
    C.cone(f"DA_PisBtg{i}", (x, y, z0 + .7), (0, 0, 0), .13, .08, 1.5, clay("DA_PisBatang", (.34, .36, .14), .7), None, S, verts=14)
    pv, pf = [], []
    for k in range(8):
        a, L_, up = k * .785 + RNG.uniform(-.2, .2), RNG.uniform(1.1, 1.6), RNG.uniform(.5, 1.1)
        d, sd = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0))
        b0 = len(pv)
        for q in range(9):
            t = q / 8
            c = V((x, y, z0 + 1.4)) + d * L_ * t + V((0, 0, up * t * 1.5 - 1.75 * up * t * t))
            w = .20 * math.sin(math.pi * min(1, t * .93 + .06)) ** .7
            pv += [c - sd * w - V((0, 0, .06)), c, c + sd * w - V((0, 0, .06))]
        for q in range(8):
            o_ = b0 + q * 3
            pf += [(o_, o_ + 1, o_ + 4, o_ + 3), (o_ + 1, o_ + 2, o_ + 5, o_ + 4)]
    mesh(f"DA_PisDaun{i}", pv, pf, PIS, S, smooth=True)


def lampu(n, kind, loc, tgt, e, colr, size, preset):
    l = bpy.data.lights.new(n, kind)
    l.energy, l.color = e, colr
    if kind == "SUN":
        l.angle = R(4)
    elif kind == "AREA":
        l.size = size
    else:
        l.shadow_soft_size = size
    o = bpy.data.objects.new(n, l)
    o.location = loc
    if tgt:
        o.rotation_euler = (V(tgt) - V(loc)).to_track_quat("-Z", "Y").to_euler()
    o["preset"] = preset
    S.objects.link(o)


lampu("DA_Sun_Sore", "SUN", (6, 10, 5), (0, 0, 0), 3.2, (1, .56, .28), 1, "sore")
lampu("DA_Fill_Sore", "SUN", (-4, -8, 8), (0, 0, 0), .9, (.55, .62, 1), 1, "sore")
lampu("DA_Sun_Siang", "SUN", (-5, -7, 9), (0, 0, 0), 3.6, (1, .93, .8), 1, "siang")
lampu("DA_Moon", "SUN", (5, 9, 9), (0, 0, 0), .30, (.42, .56, 1), 1, "malam")
for j, (x, y) in enumerate([(-1.85, 5.6), (1.85, -1.2), (-1.85, -6.6)]):
    lampu(f"DA_LampuJalan{j}", "POINT", (x, y, 2.72), None, 70, (1, .55, .22), .06, "lampu")
save(ASET / "SET_DesaAnu.blend")
