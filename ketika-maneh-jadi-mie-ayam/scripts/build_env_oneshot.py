"""Environment one-shot -> assets/env_oneshot/ENV_OneShot.blend

Tiap collection memakai koordinat lokal stasiunnya di build_oneshot.py (kamera umumnya melihat ke +Y):
ENV_Kampung (Pak Wowo), ENV_Ruko (ramen dan kipas), ENV_Kantor (PNS dan HP), ENV_WC (guling), ENV_Atap (badai), ENV_Langit_* (kubah langit)."""
import random
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from PIL_tanda import buat                  # gambar papan nama, dibuat oleh python biasa
import char_lib as LB

LB.setup("ENV_OneShot", "ENVIRON_Root", "env_oneshot", dict(angin=(0., -1., "jemuran, tirai, dan lampion terayun")))
from char_lib import *
from face_lib import *

random.seed(21)


# ================================================================ alat
def ke(o, p=None):
    o.parent = p or ROOT
    return o


def kotak(n, c, h, r, m, seg=2, rz=0.):
    R = Matrix.Rotation(rz, 3, "Z")
    vs = [V(c) + R @ V((x * h[0], y * h[1], z * h[2])) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    o = mesh(n, vs, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m)
    normals(o)
    if r:
        mod(o, "BEVEL", True, width=r, segments=seg)
    o.data.set_sharp_from_angle(angle=math.radians(50))
    return o


def gambar(n, c, w, f, emit=0., rz=0., asp=None):
    """Bidang bergambar menghadap -Y (sebelum diputar rz). w = setengah lebar."""
    m = mat("MAT_" + n, (255, 255, 255), .6, bump=0)
    t, _ = img_node(m, f)
    b = m.node_tree.nodes["Principled BSDF"].inputs
    m.node_tree.links.new(t.outputs[0], b["Base Color"])
    if emit:
        m.node_tree.links.new(t.outputs[0], b["Emission Color"])
        b["Emission Strength"].default_value = emit
    h = w * t.image.size[1] / t.image.size[0]
    R = Matrix.Rotation(rz, 3, "Z")
    o = mesh(n, [V(c) + R @ V((x * w, 0, z * h)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], m)
    set_uv(o, [(0, 0), (1, 0), (1, 1), (0, 1)])
    return ke(o)


def pola(n, c1, c2, nat, skala, lebar=.5, tinggi=.25, geser=.5, rough=.7, bump=.35, coat=0., poros="XY"):
    """Bata/ubin/papan prosedural dari koordinat objek (meter)."""
    m = mat(n, c1, rough, bump=0, coat=coat)
    nt = m.node_tree
    N_, L = nt.nodes.new, nt.links.new
    tc, sp, cb, br, bp, nz, mx = (N_("ShaderNode" + q) for q in ("TexCoord", "SeparateXYZ", "CombineXYZ", "TexBrick", "Bump", "TexNoise", "Mix"))
    L(tc.outputs["Object"], sp.inputs[0])
    for i, p in enumerate(poros):
        L(sp.outputs[p], cb.inputs[i])
    L(cb.outputs[0], br.inputs["Vector"])
    br.offset = geser
    for k, v in (("Scale", skala), ("Brick Width", lebar), ("Row Height", tinggi), ("Mortar Size", .012), ("Mortar Smooth", .3)):
        br.inputs[k].default_value = v
    br.inputs["Color1"].default_value, br.inputs["Color2"].default_value, br.inputs["Mortar"].default_value = srgb(c1), srgb(c2), srgb(nat)
    nz.inputs["Scale"].default_value = 3.5
    nz.inputs["Detail"].default_value = 4
    L(tc.outputs["Object"], nz.inputs["Vector"])
    mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
    mx.inputs[0].default_value = .55
    L(br.outputs["Color"], mx.inputs[6])
    L(nz.outputs[0], mx.inputs[7])
    bp.inputs["Strength"].default_value = bump
    bp.inputs["Distance"].default_value = .012
    bp.invert = True
    L(br.outputs["Fac"], bp.inputs["Height"])
    b = nt.nodes["Principled BSDF"].inputs
    L(mx.outputs[2], b["Base Color"])
    L(bp.outputs[0], b["Normal"])
    return m


def ayun(o, prop, fn):
    morph(o, prop, fn)
    o.data.shape_keys.key_blocks[-1].slider_min = -1
    return o


def masuk(nama, tanpa_bayangan=()):
    c = subcollection(nama)
    for o in list(COL.objects):
        if o != ROOT:
            COL.objects.unlink(o)
            c.objects.link(o)
            if any(k in o.name for k in tanpa_bayangan):
                o.visible_shadow = False


def langit(nama, warna, bintang=0., awan=None):
    """Kubah langit emisi: warna = [(ketinggian 0..1, rgb)]; awan = rgb gumpalan lembut."""
    m = bpy.data.materials.new("MAT_" + nama)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N_, L = nt.nodes.new, nt.links.new
    tc, sp, rp, em, out, add = (N_("ShaderNode" + q) for q in ("TexCoord", "SeparateXYZ", "ValToRGB", "Emission", "OutputMaterial", "Mix"))
    L(tc.outputs["Object"], sp.inputs[0])
    dv = N_("ShaderNodeMath")
    dv.operation = "DIVIDE"
    dv.inputs[1].default_value = 38
    L(sp.outputs["Z"], dv.inputs[0])
    L(dv.outputs[0], rp.inputs[0])
    e = rp.color_ramp.elements
    while len(e) > 1:
        e.remove(e[-1])
    e[0].position, e[0].color = warna[0][0], srgb(warna[0][1])
    for p, c in warna[1:]:
        e.new(p).color = srgb(c)
    src = rp.outputs[0]
    if awan:
        mp, nz, r2, mx = (N_("ShaderNode" + q) for q in ("Mapping", "TexNoise", "ValToRGB", "Mix"))
        mp.inputs["Scale"].default_value = (.055, .055, .17)
        nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 1.6, 5
        r2.color_ramp.elements[0].position, r2.color_ramp.elements[1].position = .50, .68
        mx.data_type = "RGBA"
        L(tc.outputs["Object"], mp.inputs[0])
        L(mp.outputs[0], nz.inputs["Vector"])
        L(nz.outputs[0], r2.inputs[0])
        L(r2.outputs[0], mx.inputs[0])
        L(src, mx.inputs[6])
        mx.inputs[7].default_value = srgb(awan)
        src = mx.outputs[2]
    if bintang:
        vo, r3, ad = (N_("ShaderNode" + q) for q in ("TexVoronoi", "ValToRGB", "Mix"))
        vo.inputs["Scale"].default_value = .42
        r3.color_ramp.elements[0].position, r3.color_ramp.elements[1].position = .0, .05
        r3.color_ramp.elements[0].color, r3.color_ramp.elements[1].color = (bintang,) * 3 + (1,), (0, 0, 0, 1)
        ad.data_type, ad.blend_type = "RGBA", "ADD"
        ad.inputs[0].default_value = 1
        L(tc.outputs["Object"], vo.inputs["Vector"])
        L(vo.outputs["Distance"], r3.inputs[0])
        L(src, ad.inputs[6])
        L(r3.outputs[0], ad.inputs[7])
        src = ad.outputs[2]
    L(src, em.inputs[0])
    em.name = "Emission"
    L(em.outputs[0], out.inputs[0])
    vs = [V((38 * math.cos(a) * math.cos(b), 38 * math.cos(a) * math.sin(b), 38 * math.sin(a))) for a in [-.12 + (math.pi / 2 + .12 - 1e-3) * i / 20 for i in range(21)] for b in [TAU * j / 64 for j in range(64)]]
    o = ke(mesh(nama, vs, wrap(20, 64), m))
    o.visible_shadow = False
    masuk("ENV_" + nama)


# ================================================================ bahan bersama
KAYU = mat("MAT_Env_Kayu", (146, 96, 62), .6, bump=.12, scale=14, coat=.15)
KAYU2 = mat("MAT_Env_KayuTua", (92, 58, 44), .6, bump=.12, scale=14, coat=.15)
BESI = mat("MAT_Env_Besi", (62, 68, 84), .4, metal=.6, bump=.04)
PUTIH = mat("MAT_Env_Putih", (236, 232, 220), .7, bump=.05)
MERAH = mat("MAT_Env_Merah", (206, 58, 56), .5, bump=.04, coat=.3)
BIRU = mat("MAT_Env_Biru", (48, 108, 186), .5, bump=.04, coat=.3)
HIJAU = mat("MAT_Env_Hijau", (64, 150, 104), .5, bump=.04, coat=.3)
KUNING = mat("MAT_Env_Kuning", (244, 190, 72), .5, bump=.04, coat=.3)
DAUN = mat("MAT_Env_Daun", (66, 136, 84), .65, bump=.10)
DAUN2 = mat("MAT_Env_DaunTua", (40, 96, 78), .7, bump=.10)
BATANG = mat("MAT_Env_Batang", (126, 92, 70), .85, bump=.25, scale=20)
POT = mat("MAT_Env_Pot", (196, 100, 70), .8, bump=.1)
BOHLAM = mat("MAT_Env_Bohlam", (255, 204, 116), .4, bump=0, emit=7)
NYALA = mat("MAT_Env_Nyala", (255, 190, 98), .5, bump=0, emit=2.4)
HITAM = mat("MAT_Env_Hitam", (30, 32, 42), .4, bump=.03, coat=.4)
GENT = pola("MAT_Env_Genteng", (172, 82, 62), (146, 66, 54), (90, 44, 40), 3.2, .5, .3, .5, bump=.7)
TEMBOK = [mat(f"MAT_Env_Tembok{i}", c, .9, bump=.16, scale=10) for i, c in enumerate(((230, 178, 120), (126, 178, 176), (222, 136, 124), (168, 152, 196)))]


def rumah(x, y, w, d, t, warna, rz=0., lampu_=True):
    """Rumah kampung: tembok, atap pelana, pintu, jendela menyala."""
    R = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(rz, 4, "Z")
    g = [kotak("r", (0, 0, t / 2), (w, d, t / 2), .02, warna)]
    vs = [V((a * (w + .25), b * (d + .35), t - .05)) for a in (-1, 1) for b in (-1, 1)] + [V((a * (w + .25), 0, t + d * .75)) for a in (-1, 1)]
    e = mesh("r", vs, [(0, 2, 5, 4), (1, 4, 5, 3), (0, 4, 1), (2, 3, 5), (0, 1, 3, 2)], GENT)
    normals(e)
    for p in e.data.polygons:
        p.use_smooth = False
    g.append(e)
    g += [kotak("r", (-w * .35, -d - .02, .95), (.34, .03, .95), .01, KAYU2), kotak("r", (w * .38, -d - .02, 1.45), (.50, .035, .42), .01, KAYU2)]
    h = [kotak("r", (w * .38 + k * .24, -d - .05, 1.45), (.21, .02, .35), .008, NYALA if lampu_ else BIRU) for k in (1, -1)]
    o = join("KAMPUNG_Rumah", g + h)
    o.data.transform(R)
    return ke(o)


def kelapa(x, y, t, s=1., col="KAMPUNG_Kelapa"):
    l = random.uniform(-.5, .5)
    P = [V((x, y, 0)), V((x + l * .3, y, t * .5)), V((x + l, y, t))]
    g = [tube("k", P, lambda q: (.13 - .05 * q) * s, BATANG, 24, 12)]
    for i in range(11):
        b, j = i * TAU / 11 + random.uniform(-.2, .2), random.uniform(1.2, 1.6) * s
        c = V((math.cos(b), math.sin(b), 0))
        g.append(tube("k", [P[2], P[2] + c * j * .5 + V((0, 0, .34 * s)), P[2] + c * j + V((0, 0, -.12 * s)), P[2] + c * j * 1.3 + V((0, 0, -.75 * s))], lambda q: .16 * s * math.sin(math.pi * min(1, .06 + q * .94)) + .004, DAUN, 16, 6, th=lambda q: .012))
    g += [ellip("k", P[2] + V((.14 * math.cos(a), .14 * math.sin(a), -.10)), (.10 * s,) * 3, POT, seg=12) for a in (0, 2.1, 4.2)]
    return ke(join(col, g))


def semak(n, pts):
    g = []
    for x, y, s in pts:
        for i in range(7):
            b = i * 2.4
            r = s * random.uniform(.35, .6)
            g.append(ellip("s", (x + s * .5 * math.cos(b), y + s * .35 * math.sin(b), r * .75), (r, r, r * .85), DAUN if i % 3 else DAUN2, seg=14))
    return ke(join(n, g))


def tanaman(n, x, y, s=1., m=None):
    g = [lathe("q", [(0, .0001), (0, .13 * s), (.26 * s, .18 * s), (.30 * s, .19 * s), (.30 * s, .0001)], (0, 0, 1), (x, y, 0), m or POT, 28)]
    for i in range(12):
        b, r, t = i * 2.4, (.16 + .10 * random.random()) * s, (.7 + .5 * random.random()) * s
        c = V((math.cos(b), math.sin(b), 0))
        g.append(tube("q", [V((x, y, .28 * s)), V((x, y, t * .75)) + c * r * .6, V((x, y, t)) + c * r * 1.5, V((x, y, t * .86)) + c * r * 2.3], lambda q: .055 * s * math.sin(math.pi * min(1, .08 + q * .92)) + .002, DAUN if i % 2 else DAUN2, 14, 6, th=lambda q: .006))
    return ke(join(n, g))


def untai(n, a, b, turun, jml, kabel=HITAM):
    a, b = V(a), V(b)
    P = [a.lerp(b, i / 60) - V((0, 0, turun * math.sin(math.pi * i / 60))) for i in range(61)]
    ke(tube(n + "_Kabel", P, .008, kabel, 60, 6))
    ke(join(n + "_Bohlam", [ellip("b", P[round((i + .5) * 60 / jml)] - V((0, 0, .07)), (.045, .045, .06), BOHLAM, seg=14) for i in range(jml)]))


# ================================================================ 0. GANG MALAM (koordinat dunia; pelengkap SET_Gang: tiang di (1.1,4.8), Sundel di (2.05,5.75), tembok ujung di y=11.5)
BATA = pola("MAT_GangEnv_Bata", (142, 78, 76), (112, 62, 70), (70, 60, 74), 4., .5, .25, .5, rough=.9, bump=.8, poros="XZ")
BATAS = pola("MAT_GangEnv_BataSamping", (142, 78, 76), (112, 62, 70), (70, 60, 74), 4., .5, .25, .5, rough=.9, bump=.8, poros="YZ")
PAV = pola("MAT_GangEnv_Paving", (92, 92, 112), (74, 76, 98), (40, 42, 58), 2.8, .5, .25, .5, rough=.45, bump=.6, coat=.35)
ke(kotak("GANGENV_Paving", (1.7, 6.6, .003), (2.40, 4.95, .006), 0, PAV))
ke(kotak("GANGENV_Bata", (1.7, 11.50, .75), (2.45, .03, .75), 0, BATA))
ke(kotak("GANGENV_BataKiri", (-.62, 6.6, .50), (.03, 4.95, .50), 0, BATAS))
ke(kotak("GANGENV_BataKanan", (4.05, 6.6, .55), (.03, 4.95, .55), 0, BATAS))
WX = 2.75                                   # warung di ujung kanan
g = [kotak("w", (WX, 10.9, .48), (.95, .28, .48), .02, HIJAU), kotak("w", (WX, 10.85, .98), (1.02, .36, .03), .01, KAYU), kotak("w", (WX, 11.44, 1.55), (.98, .03, .62), 0, NYALA), kotak("w", (WX, 11.30, 1.50), (.92, .10, .018), .004, KAYU2), kotak("w", (WX, 11.30, 1.85), (.92, .10, .018), .004, KAYU2)]
g += [kotak("w", (WX + a * .98, 10.95, 1.15), (.035, .035, 1.15), .006, KAYU2) for a in (1, -1)]
for i in range(8):                          # atap terpal bergaris
    e = kotak("w", (WX - 1.05 + i * .30, 10.72, 2.30), (.15, .62, .02), .006, MERAH if i % 2 else PUTIH)
    e.data.transform(Matrix.Translation((0, 11.3, 2.42)) @ Matrix.Rotation(.28, 4, "X") @ Matrix.Translation((0, -11.3, -2.42)))
    g.append(e)
for i in range(14):                         # toples, botol, dan bungkus gantung
    m = (MERAH, KUNING, BIRU, PUTIH, HIJAU)[i % 5]
    g.append(lathe("w", [(0, .0001), (0, .05), (.12, .05), (.14, .035), (.17, .035), (.17, .0001)], (0, 0, 1), (WX - .82 + (i % 7) * .27, 11.28, (1.52, 1.87)[i // 7]), m, 20))
    g.append(kotak("w", (WX - .85 + i * .13, 10.62, 1.86 - .05 * (i % 3)), (.045, .010, .085), .006, (KUNING, MERAH, HIJAU)[i % 3]))
g += [lathe("w", [(0, .0001), (0, .07), (.12, .08), (.15, .05), (.15, .0001)], (0, 0, 1), (WX + .55, 10.78, 1.01), BESI, 28), lathe("w", [(0, .0001), (0, .04), (.09, .05), (.09, .0001)], (0, 0, 1), (WX - .30, 10.70, 1.01), PUTIH, 24)]
ke(join("GANGENV_Warung", g))
gambar("GANGENV_PapanWarung", (WX, 10.05, 2.56), .88, buat("warung"), .9)
ke(ellip("GANGENV_WarungLampu", (WX, 10.6, 2.02), (.07, .07, .09), BOHLAM, seg=16))
g = [kotak("b", (WX - .1, 10.15, .42), (.75, .14, .025), .01, KAYU)] + [kotak("b", (WX - .1 + a * .62, 10.15, .20), (.03, .11, .20), .006, KAYU2) for a in (1, -1)]
g += [lathe("b", [(0, .0001), (0, .20), (.62, .24), (.64, .26), (.67, .26), (.70, .0001)], (0, 0, 1), (.35, 11.05, 0), BIRU, 32), kotak("b", (.05, 10.75, .16), (.20, .16, .16), .03, HITAM)]
ke(join("GANGENV_Bangku", g))
g = [kotak("d", (.45, 11.47, 1.05), (.42, .04, 1.05), .012, BIRU), kotak("d", (.45, 11.44, 2.14), (.50, .06, .04), .01, KAYU2), kotak("d", (1.28, 11.46, 2.05), (.26, .03, .30), .01, KAYU2), kotak("d", (1.28, 11.42, 2.05), (.21, .02, .25), .004, NYALA), kotak("d", (1.28, 11.40, 2.05), (.012, .02, .25), .002, KAYU2)]
ke(join("GANGENV_Pintu", g))
gambar("GANGENV_Dicari", (-.58, 7.0, 1.45), .24, buat("dicari"), .08, rz=math.pi / 2)
gambar("GANGENV_Ronda", (4.01, 6.9, 1.62), .42, buat("ronda"), .08, rz=-math.pi / 2)
c1, c2 = V((3.62, 8.2, .25)), V((3.62, 9.25, .25))          # motor parkir
g = []
for c in (c1, c2):
    g += [ringcurve("m", [c + V((0, .21 * math.cos(a), .21 * math.sin(a))) for a in [TAU * j / 36 for j in range(36)]], .055, HITAM, k=10), lathe("m", [(-.03, .0001), (-.03, .12), (.03, .12), (.03, .0001)], (1, 0, 0), c, PUTIH, 28)]
g += [tube("m", [c1, (3.62, 8.34, .72), (3.62, 8.40, .98)], .035, BESI, 16, 10), tube("m", [(3.32, 8.46, 1.02), (3.62, 8.38, 1.0), (3.92, 8.46, 1.02)], .020, HITAM, 16, 10), kotak("m", (3.62, 8.74, .44), (.11, .30, .07), .05, MERAH, 3), ellip("m", (3.62, 8.36, .72), (.13, .09, .26), MERAH, seg=24), ellip("m", (3.62, 9.14, .58), (.14, .34, .16), MERAH, seg=24), ellip("m", (3.62, 9.05, .76), (.13, .36, .06), HITAM, seg=24), ellip("m", (3.62, 8.26, .92), (.07, .04, .07), BOHLAM, seg=16)]
ke(join("GANGENV_Motor", g))
untai("GANGENV_Untai_1", (-.6, 7.6, 2.75), (4.05, 8.0, 2.85), .42, 10)
untai("GANGENV_Untai_2", (-.6, 10.2, 2.7), (4.05, 9.6, 2.9), .38, 10)
g = [tube("j", [(-.6, 9.0, 3.25), (1.7, 9.0, 3.10), (4.05, 9.0, 3.25)], .007, HITAM, 24, 6)]
ke(join("GANGENV_TaliJemur", g))
g = []
for x, w, t, m in ((-.05, .24, .55, PUTIH), (.62, .20, .46, MERAH), (3.15, .25, .60, BIRU), (3.75, .18, .44, KUNING)):
    g.append(mesh("b", [V((x + (a / 5 - 1) * w, 9.0 + .015 * math.sin(a * 1.7 + x), 3.17 - t * b / 10)) for a in range(11) for b in range(11)], grid(10, 10), m))
o = join("GANGENV_Jemuran", g)
ayun(o, "angin", lambda p: V((p.x, p.y - .30 * max(0, 3.15 - p.z) ** 1.4, p.z + .08 * max(0, 3.15 - p.z) ** 2)))
mod(o, "SOLIDIFY", thickness=.008)
ke(o)
GENANG = mat("MAT_GangEnv_Genangan", (66, 76, 112), .06, bump=0, coat=1.)
ke(join("GANGENV_Genangan", [ellip("g", p, (a, b, .004), GENANG, seg=40) for p, a, b in (((.55, 6.5, .010), .50, .28), ((2.9, 7.7, .010), .62, .30), ((1.5, 9.3, .010), .55, .34), ((2.9, 4.4, .010), .45, .25))]))
for x, y, t, s in ((-1.9, 13.6, 5.2, .9), (4.9, 13.8, 5.6, 1.), (1.9, 16, 6.0, 1.1)):
    kelapa(x, y, t, s, "GANGENV_Kelapa")
tanaman("GANGENV_Tanaman_1", -.30, 10.6, 1.1)
tanaman("GANGENV_Tanaman_2", 1.45, 11.1, .8, KUNING)
masuk("ENV_Gang", ("Kabel", "Untai", "Tali"))

# ================================================================ 1. KAMPUNG SENJA (pelataran Pak Wowo; tokoh di (0,0), kamera dari -Y)
PAVING = pola("MAT_Kampung_Paving", (170, 132, 118), (146, 112, 106), (92, 76, 80), 2.6, .5, .25, .5, rough=.75, bump=.5, coat=.15)
ke(kotak("KAMPUNG_Lantai", (0, 1.0, -.05), (11, 12, .05), 0, PAVING))
for x, y, w, d, t, i, rz in ((-6.6, 5.2, 1.9, 1.4, 2.5, 0, .28), (-2.4, 8.6, 2.0, 1.4, 2.7, 1, .04), (2.5, 8.9, 2.0, 1.4, 2.5, 2, -.05), (6.8, 5.4, 1.9, 1.4, 2.6, 3, -.3), (-8.0, .4, 1.8, 1.4, 2.6, 2, 1.25), (8.2, .2, 1.8, 1.4, 2.6, 1, -1.25)):
    rumah(x, y, w, d, t, TEMBOK[i], rz)
for x, y, t, s in ((-4.3, 7.4, 5.0, 1.), (4.6, 7.8, 5.6, 1.1), (.3, 11.0, 6.2, 1.1), (-8.8, 8.6, 5.6, 1.), (9.0, 8.8, 5.2, 1.), (-5.6, 1.8, 4.6, .9)):
    kelapa(x, y, t, s)
semak("KAMPUNG_Semak", [(-4.4, 5.9, .8), (4.5, 6.2, .8), (0, 8.2, .7), (-6.0, 3.0, .6), (6.2, 3.2, .7), (-.9, 8.4, .5), (5.4, 2.6, .5)])
g = []                                      # pagar bambu
for i in range(27):
    x = -5.2 + i * .40
    if abs(x) < 1.2:
        continue
    g.append(tube("p", [(x, 4.9, 0), (x, 4.9, .85 + .05 * math.sin(i * 2.1))], .035, KUNING, 2, 10))
for k in (1, -1):
    g += [tube("p", [(k * 1.2, 4.86, z), (k * 5.3, 4.86, z)], .025, KUNING, 2, 8) for z in (.30, .65)]
ke(join("KAMPUNG_Pagar", g))
GX, GY = -2.75, 1.5                         # gerobak bubur
g = [kotak("g", (GX, GY, .78), (.74, .36, .34), .02, BIRU), kotak("g", (GX, GY, 1.14), (.80, .42, .025), .01, KAYU), kotak("g", (GX, GY, 2.02), (.92, .56, .045), .02, MERAH)]
g += [kotak("g", (GX + a * .74, GY + b * .36, 1.58), (.025, .025, .44), .006, KAYU) for a in (1, -1) for b in (1, -1)]
g += [kotak("g", (GX, GY + .30, 1.45), (.70, .02, .28), .01, PUTIH), kotak("g", (GX + .95, GY, .98), (.25, .03, .025), .01, KAYU)]
for a in (1, -1):
    c = V((GX + a * .42, GY - .40, .34))
    g.append(ringcurve("g", [c + V((.32 * math.cos(w), 0, .32 * math.sin(w))) for w in [TAU * j / 40 for j in range(40)]], .032, HITAM, k=8))
    g += [tube("g", [c, c + V((.31 * math.cos(w), 0, .31 * math.sin(w)))], .009, PUTIH, 2, 6) for w in [TAU * j / 8 for j in range(8)]]
for i in range(5):                          # mangkok dan toples
    g.append(lathe("g", [(0, .0001), (0, .05), (.06, .10), (.065, .10), (.01, .045), (.01, .0001)], (0, 0, 1), (GX - .5 + i * .22, GY - .1, 1.165 + (.05 if i % 2 else 0)), PUTIH if i % 2 else HIJAU, 24))
g.append(lathe("g", [(0, .0001), (0, .20), (.26, .21), (.27, .0001)], (0, 0, 1), (GX + .42, GY + .1, 1.165), BESI, 32))
ke(join("KAMPUNG_Gerobak", g))
gambar("KAMPUNG_Papan_Bubur", (GX, GY - .375, .80), .66, buat("bubur"))
gambar("KAMPUNG_Papan_Atas", (GX, GY - .58, 2.22), .80, buat("bubur_atas"), .35)
ke(ellip("KAMPUNG_Gerobak_Lampu", (GX, GY - .2, 1.88), (.06, .06, .08), BOHLAM, seg=16))
g = []                                      # meja dan bangku plastik
for x, y, m in ((2.35, 1.5, MERAH), (3.45, 1.2, BIRU), (3.0, 2.3, HIJAU), (-4.2, 1.0, MERAH)):
    g.append(lathe("k", [(0, .17), (.02, .18), (.40, .135), (.43, .135), (.44, .11), (.44, .0001)], (0, 0, 1), (x, y, 0), m, 28))
g += [kotak("k", (2.95, 1.6, .66), (.42, .36, .022), .015, KUNING)] + [kotak("k", (2.95 + a * .34, 1.6 + b * .28, .32), (.022, .022, .32), .006, BESI) for a in (1, -1) for b in (1, -1)]
g += [lathe("k", [(0, .0001), (0, .035), (.10, .045), (.10, .0001)], (0, 0, 1), (2.8, 1.5, .68), HIJAU, 20), lathe("k", [(0, .0001), (0, .05), (.06, .10), (.065, .0001)], (0, 0, 1), (3.1, 1.6, .68), PUTIH, 24)]
ke(join("KAMPUNG_Meja", g))
untai("KAMPUNG_Untai_1", (-5.0, 3.2, 3.3), (5.2, 3.2, 3.4), .55, 13)
untai("KAMPUNG_Untai_2", (-6.5, 1.0, 3.0), (-1.2, 5.0, 3.5), .45, 8)
ke(join("KAMPUNG_Tiang_Untai", [tube("t", [(x, 3.2, 0), (x, 3.2, 3.45)], .045, KAYU2, 2, 12) for x in (-5.0, 5.2)]))
TIKAR = pola("MAT_Kampung_Tikar", (214, 172, 104), (190, 92, 74), (164, 128, 80), 9., .5, .5, .5, rough=.9, bump=.5)
ke(kotak("KAMPUNG_Tikar", (-.10, -2.0, .004), (1.15, 1.0, .005), .003, TIKAR))
g = []                                      # bukit jauh
for x, w, t in ((-16, 11, 6.2), (-3, 10, 5.0), (12, 12, 6.8), (24, 10, 5.2)):
    g.append(ellip("b", (x, 29, -.5), (w, 3, t), mat(f"MAT_Bukit_{x}", (92, 78, 128), 1, bump=0), seg=40))
ke(join("KAMPUNG_Bukit", g))
masuk("ENV_Kampung", ("Bukit", "Kabel"))

# ================================================================ 2. RUKO RAMEN (mangkok di (0,0); kamera melihat +Y lalu berputar ke +X)
LKAYU = pola("MAT_Ruko_Lantai", (164, 108, 72), (138, 88, 62), (78, 50, 42), 1.5, 1.6, .28, .37, rough=.45, bump=.25, coat=.35)
DPAN = pola("MAT_Ruko_Panel", (136, 84, 60), (118, 72, 54), (70, 42, 38), 2., .36, 4., 0., rough=.6, bump=.5, poros="XZ")
DBATA = pola("MAT_Ruko_Bata", (186, 98, 78), (160, 80, 68), (206, 188, 170), 4.2, .5, .25, .5, rough=.85, bump=.6, poros="XZ")
ke(kotak("RUKO_Lantai", (2.5, -1.5, -.05), (8.5, 7., .05), 0, LKAYU))
YB = 2.7
ke(kotak("RUKO_Dinding_Bata", (1.2, YB + .06, 2.6), (7.0, .06, 1.4), 0, DBATA))
ke(kotak("RUKO_Dinding_Panel", (1.2, YB + .02, .62), (7.0, .06, .62), 0, DPAN))
ke(kotak("RUKO_Dinding_Lis", (1.2, YB - .05, 1.25), (7.0, .05, .035), .01, KAYU2))
g = [kotak("r", (-.55, YB - .20, z), (1.5, .20, .025), .008, KAYU2) for z in (1.62, 2.12)]
g += [kotak("r", (x, YB - .20, 1.72), (.03, .20, .45), .006, KAYU2) for x in (-2.0, .9)]
for i in range(11):                         # isi rak: mangkok, botol, toples
    x, z = -1.82 + i * .26, (1.645, 2.145)[i % 2]
    m = (PUTIH, MERAH, HIJAU, BIRU, KUNING)[i % 5]
    g.append(lathe("r", [(0, .0001), (0, .05), (.09, .105), (.095, .0001)] if i % 3 else [(0, .0001), (0, .045), (.18, .045), (.24, .018), (.30, .018), (.30, .0001)], (0, 0, 1), (x, YB - .2, z), m, 24))
    g.append(lathe("r", [(0, .0001), (0, .055), (.16, .055), (.17, .04), (.20, .04), (.20, .0001)], (0, 0, 1), (x + .12, YB - .22, (2.145, 1.645)[i % 2]), (KAYU, BIRU, PUTIH)[i % 3], 20))
ke(join("RUKO_Rak", g))
gambar("RUKO_Neon", (-.45, YB - .03, 3.0), 1.05, buat("ramen"), 2.2)
gambar("RUKO_Menu", (2.25, YB - .03, 1.98), .48, buat("menu"), .10)
NOREN = mat("MAT_Ruko_Noren", (44, 66, 128), .9, sss=.1, bump=.14, scale=60)
LAMPION = mat("MAT_Ruko_Lampion", (236, 74, 52), .6, bump=.06, emit=1.5)
g = []
for i in range(5):                          # tirai noren di pintu dapur
    x0 = 3.35 + i * .30
    vs = [V((x0 + .28 * a / 8, YB - .14 - .015 * math.sin(a * 1.6 + i), 2.15 - .62 * b / 10)) for a in range(9) for b in range(11)]
    g.append(mesh("n", vs, grid(8, 10), NOREN))
o = join("RUKO_Noren", g)
ayun(o, "angin", lambda p: V((p.x + .05 * (2.15 - p.z), p.y - .16 * (max(0, 2.15 - p.z) / .62) ** 1.5, p.z)))
mod(o, "SOLIDIFY", thickness=.006)
ke(o)
ke(join("RUKO_Pintu", [kotak("p", (4.1, YB - .02, 1.05), (.75, .05, 1.1), 0, HITAM), kotak("p", (3.30, YB - .06, 1.1), (.05, .07, 1.15), .01, KAYU2), kotak("p", (4.90, YB - .06, 1.1), (.05, .07, 1.15), .01, KAYU2), kotak("p", (4.1, YB - .06, 2.24), (.88, .08, .05), .01, KAYU2)]))
for i, (x, y, z) in enumerate(((-1.75, 1.75, 2.55), (1.35, 1.95, 2.65), (2.95, 1.6, 2.45), (5.4, 1.4, 2.6))):
    vs = []
    for a in range(33):
        q = a / 32
        r = .20 * math.sin(math.pi * (.12 + .76 * q)) ** .6 * (1 + .03 * math.sin(q * 50))
        vs += [V((r * math.cos(b), r * math.sin(b), (q - .5) * .44)) for b in [TAU * j / 40 for j in range(40)]]
    g = [mesh("l", vs, wrap(32, 40), LAMPION), lathe("l", [(-.25, .0001), (-.25, .10), (-.205, .10), (-.205, .0001)], (0, 0, 1), (0, 0, 0), HITAM, 24), lathe("l", [(.205, .0001), (.205, .10), (.25, .10), (.25, .0001)], (0, 0, 1), (0, 0, 0), HITAM, 24), tube("l", [(0, 0, .25), (0, 0, 1.6)], .006, HITAM, 2, 6)]
    o = ke(join(f"RUKO_Lampion_{i + 1}", g))
    o.location = (x, y, z)
    drive(o, "rotation_euler", "angin", (0, .12 * (-1) ** i), 1)
g = [kotak("m", (-2.7, .9, .62), (.55, .9, .03), .015, KAYU)] + [kotak("m", (-2.7 + a * .45, .9 + b * .78, .30), (.035, .035, .30), .008, KAYU2) for a in (1, -1) for b in (1, -1)]
g += [lathe("m", [(0, .16), (.04, .16), (.05, .04), (.40, .04), (.42, .17), (.47, .17), (.48, .0001)], (0, 0, 1), p, MERAH, 28) for p in ((-1.75, 1.5, 0), (-1.8, .5, 0), (.35, 2.15, 0), (1.2, 2.2, 0), (2.05, 2.15, 0))]
g += [kotak("m", (1.2, YB - .28, .98), (1.35, .20, .03), .015, KAYU)] + [kotak("m", (x, YB - .25, .48), (.04, .15, .48), .008, KAYU2) for x in (0, 1.2, 2.4)]
g += [lathe("m", [(0, .0001), (0, .05), (.08, .11), (.085, .0001)], (0, 0, 1), (x, YB - .3, 1.01), m, 24) for x, m in ((.5, HIJAU), (1.6, PUTIH), (2.1, MERAH))]
ke(join("RUKO_Meja", g))
tanaman("RUKO_Tanaman_1", 2.85, 2.25, 1.15)
tanaman("RUKO_Tanaman_2", -3.1, 2.2, 1.3, BIRU)
TATAMI = pola("MAT_Ruko_Tatami", (184, 186, 120), (170, 174, 110), (52, 74, 60), 1., 1.25, .95, .5, rough=.9, bump=.3)
ke(kotak("RUKO_Tatami", (0, 0, .004), (1.25, 1.05, .006), .003, TATAMI))
ke(join("RUKO_Balok", [kotak("b", (x, -.8, 3.55), (.07, 3.5, .10), .01, KAYU2) for x in (-2.6, -.2, 2.2, 4.6, 7.0)] + [kotak("b", (2.2, -.8, 3.70), (7., 3.6, .04), 0, KAYU)]))
ke(ellip("RUKO_Karpet", (2.75, -.72, .004), (1.15, 1.15, .008), mat("MAT_Ruko_Karpet", (214, 110, 96), 1., bump=.4, scale=90), seg=64))
masuk("ENV_Ruko", ("Balok", "Dinding", "Lampion"))

# ================================================================ 3. KANTOR DINAS KONTEN (PNS di (0,0), HP grup di (1.35, .1); kamera dari -Y)
DKAN = mat("MAT_Kantor_Dinding", (112, 158, 156), .9, bump=.10, scale=12)
DLIS = pola("MAT_Kantor_Panel", (176, 124, 82), (160, 110, 74), (96, 62, 48), 2., .5, 4., 0., rough=.5, bump=.45, coat=.2, poros="XZ")
LKAN = pola("MAT_Kantor_Lantai", (206, 204, 194), (186, 188, 184), (132, 134, 138), 1., .6, .6, 0., rough=.3, bump=.2, coat=.5)
YK = 1.65
ke(kotak("KANTOR_Lantai", (.5, -.15, .002), (3.6, 1.9, .004), 0, LKAN))
ke(kotak("KANTOR_Dinding", (-.2, YK + .05, 1.8), (6.6, .05, 1.8), 0, DKAN))
ke(kotak("KANTOR_Panel", (-.2, YK - .02, .52), (6.6, .05, .52), 0, DLIS))
gambar("KANTOR_Papan", (-.02, YK - .02, 2.12), .92, buat("dinas"), .15)
gambar("KANTOR_Grafik", (-1.45, YK - .02, 1.62), .36, buat("grafik"), .08)
gambar("KANTOR_Spanduk", (2.35, YK - .02, 2.45), .85, buat("spanduk"), .10)
g = []
for x, m in ((-1.15, BESI), (-1.62, BESI), (.95, BESI)):     # lemari arsip
    g.append(kotak("a", (x, YK - .30, .62), (.22, .24, .62), .012, m))
    for i in range(4):
        g += [kotak("a", (x, YK - .55, .16 + i * .30), (.19, .015, .13), .006, HIJAU if i % 2 else PUTIH), kotak("a", (x, YK - .575, .20 + i * .30), (.06, .012, .010), .003, HITAM)]
for i in range(6):                          # tumpukan map
    g.append(kotak("a", (-1.38 + .01 * (i % 3), YK - .30, 1.26 + i * .035), (.17, .13, .016), .003, (MERAH, KUNING, BIRU)[i % 3], rz=.1 * (-1) ** i))
ke(join("KANTOR_Lemari", g))
g = [lathe("j", [(0, .0001), (0, .20), (.03, .21), (.045, .19), (.045, .0001)], (0, -1, 0), (1.72, YK, 1.86), PUTIH, 48), kotak("j", (1.72, YK - .055, 1.92), (.008, .006, .07), .002, HITAM), kotak("j", (1.76, YK - .055, 1.86), (.055, .006, .008), .002, HITAM)]
ke(join("KANTOR_Jam", g))
g = [kotak("w", (2.45, YK - .02, 1.45), (.62, .03, .46), .01, KAYU2)]
ke(join("KANTOR_Jendela", g))
ke(join("KANTOR_Jendela_Kota", [kotak("w", (2.45 + k * .29, YK - .05, 1.45), (.265, .012, .40), .004, mat(f"MAT_Kantor_Kaca{k}", (64, 78, 140), .2, bump=0, emit=.5)) for k in (1, -1)] + [kotak("w", (2.0 + i * .13, YK - .066, 1.16 + .05 * (i * 7 % 5)), (.05, .004, .10 + .05 * (i * 5 % 4)), 0, NYALA if i % 3 == 0 else HITAM) for i in range(8)]))
tanaman("KANTOR_Tanaman", 2.35, .95, 1.05, PUTIH)
tanaman("KANTOR_Tanaman_2", -2.15, 1.05, 1.15, KUNING)
g = [tube("l", [(-2.6, YK - .06, 2.92), (3.6, YK - .06, 2.92)], .022, mat("MAT_Kantor_LED1", (236, 84, 190), .4, bump=0, emit=5), 2, 10), tube("l", [(-2.6, YK - .06, 1.07), (3.6, YK - .06, 1.07)], .012, mat("MAT_Kantor_LED2", (72, 200, 246), .4, bump=0, emit=4), 2, 10)]
ke(join("KANTOR_LED", g))
masuk("ENV_Kantor", ("Dinding", "Panel"))

# ================================================================ 4. KAMAR MANDI: dinding atas, samping, plafon (koordinat guling)
PLES = mat("MAT_WC_Plester", (236, 214, 176), .9, bump=.10, scale=14)
UBS = pola("MAT_WC_UbinSamping", (232, 238, 234), (214, 228, 226), (120, 128, 130), 2.78, 1., 1., 0., rough=.2, bump=.3, coat=.6, poros="YZ")
LWC = pola("MAT_WC_LantaiLuar", (150, 204, 206), (232, 238, 234), (120, 128, 130), 2.78, 1., 1., 0., rough=.25, bump=.3, coat=.6)
ke(kotak("KMENV_Atas", (0, 1.03, 2.95), (1.75, .05, .80), 0, PLES))
ke(kotak("KMENV_Lantai", (0, -2.2, -.045), (1.75, 3.3, .03), 0, LWC))
for k in (1, -1):
    ke(kotak(f"KMENV_Samping_{k}", (k * 1.40, -1.5, 1.07), (.05, 2.55, 1.09), 0, UBS))
    ke(kotak(f"KMENV_SampingAtas_{k}", (k * 1.40, -1.5, 2.95), (.05, 2.55, .80), 0, PLES))
ke(kotak("KMENV_Plafon", (0, -1.5, 3.45), (1.6, 2.6, .04), 0, PUTIH))
ke(join("KMENV_Lis", [kotak("l", (0, .965, 2.17), (1.36, .022, .03), .008, HIJAU)] + [kotak("l", (k * 1.34, -1.5, 2.17), (.022, 2.5, .03), .008, HIJAU) for k in (1, -1)]))
g = [kotak("v", (0, .97, 2.72), (.42, .03, .24), .01, KAYU2)] + [kotak("v", (0, .955, 2.56 + i * .08), (.38, .02, .022), .006, KAYU) for i in range(5)]
ke(join("KMENV_Ventilasi", g))
g = [kotak("s", (-.95, .86, 1.62), (.26, .10, .015), .006, PUTIH)]
for i, (m, t) in enumerate(((BIRU, .20), (KUNING, .16), (MERAH, .22), (HIJAU, .14))):
    g.append(lathe("s", [(0, .0001), (0, .038), (t * .75, .038), (t * .85, .016), (t, .016), (t, .0001)], (0, 0, 1), (-1.12 + i * .115, .86, 1.635), m, 20))
g += [tube("s", [(.78, .95, 1.75), (1.24, .95, 1.75)], .012, BESI, 2, 10)]
vs = [V((.82 + .36 * a / 12, .925 - .012 * math.sin(a * 1.3), 1.76 - .52 * b / 10)) for a in range(13) for b in range(11)]
e = mesh("s", vs, grid(12, 10), MERAH)
g.append(e)
ke(join("KMENV_Rak", g))
gambar("KMENV_Tanda", (.02, .955, 1.98), .40, buat("wc"))
ke(lathe("KMENV_Lampu", [(0, .0001), (0, .16), (.06, .15), (.09, .08), (.09, .0001)], (0, 0, -1), (0, -.3, 3.41), BOHLAM, 32))
masuk("ENV_WC", ("KMENV",))

# ================================================================ 5. ROOFTOP KOS (awan di (-.4,.8), tokoh di (.2,-.1), kipas di (.84,-.62); kamera dari -Y)
BETON = pola("MAT_Atap_Lantai", (142, 136, 152), (128, 124, 144), (88, 84, 106), .9, 1., 1., 0., rough=.8, bump=.35)
DBT = mat("MAT_Atap_Tembok", (196, 142, 132), .9, bump=.18, scale=10)
ke(kotak("ATAP_Lantai", (.4, -.6, -.06), (5.6, 5.0, .06), 0, BETON))
g = [kotak("t", (.4, 4.35, .42), (5.6, .10, .42), .02, DBT), kotak("t", (-5.2, -.6, .42), (.10, 5.0, .42), .02, DBT), kotak("t", (6.0, -.6, .42), (.10, 5.0, .42), .02, DBT), kotak("t", (.4, 4.35, .87), (5.7, .15, .035), .012, PUTIH)]
ke(join("ATAP_Parapet", g))
g = [kotak("k", (3.9, 2.9, 1.25), (1.25, 1.1, 1.25), .02, TEMBOK[1]), kotak("k", (3.9, 2.9, 2.55), (1.42, 1.27, .06), .02, PUTIH), kotak("k", (3.45, 1.78, .98), (.40, .03, .96), .01, KAYU2), kotak("k", (4.45, 1.78, 1.45), (.28, .03, .30), .01, NYALA)]
ke(join("ATAP_Tangga", g))
g = [lathe("n", [(0, .0001), (0, .62), (.05, .64), (.30, .62), (.34, .64), (.62, .62), (.66, .64), (.95, .62), (1.12, .42), (1.20, .20), (1.26, .20), (1.26, .0001)], (0, 0, 1), (3.9, 2.9, 3.05), mat("MAT_Atap_Toren", (240, 128, 52), .45, bump=.05, coat=.3), 48)]
g += [kotak("n", (3.9 + a * .45, 2.9 + b * .45, 2.82), (.04, .04, .24), .006, BESI) for a in (1, -1) for b in (1, -1)]
ke(join("ATAP_Toren", g))
ke(join("ATAP_Jemuran_Tiang", [tube("j", [(x, 3.2, 0), (x, 3.2, 2.0)], .03, BESI, 2, 10) for x in (-4.6, 2.2)] + [tube("j", [(-4.6, 3.2, 1.95), (-1.2, 3.2, 1.82), (2.2, 3.2, 1.95)], .006, HITAM, 30, 6)]))
g = []
for x, w, t, m in ((-4.0, .34, .80, MERAH), (-3.1, .30, .62, KUNING), (-2.25, .36, .95, BIRU), (-1.3, .28, .60, PUTIH), (-.45, .34, .75, HIJAU), (.5, .32, .66, MERAH), (1.4, .34, .88, BIRU)):
    z0 = 1.83 + .12 * ((x + 1.2) / 3.4) ** 2
    vs = []
    for a in range(13):
        for b in range(13):
            u, q = a / 6 - 1, b / 12
            lb = w * (1.45 if q < .28 else 1.) if w > .31 else w     # kaus berlengan
            vs.append(V((x + u * lb, 3.2 + .02 * math.sin(u * 5 + x), z0 - t * q)))
    g.append(mesh("b", vs, grid(12, 12), m))
o = join("ATAP_Jemuran", g)
ayun(o, "angin", lambda p: V((p.x - .22 * max(0, 1.85 - p.z), p.y - .55 * max(0, 1.85 - p.z) ** 1.4 + .05 * math.sin(p.x * 9 + p.z * 5), p.z + .16 * max(0, 1.85 - p.z) ** 2)))
mod(o, "SOLIDIFY", thickness=.010)
ke(o)
for i, (x, y, s) in enumerate(((-4.3, 2.0, 1.1), (-4.5, .7, .9), (2.5, 3.6, 1.), (1.6, 3.75, .8), (4.9, .6, 1.15))):
    tanaman(f"ATAP_Tanaman_{i + 1}", x, y, s, (POT, BIRU, KUNING)[i % 3])
g = [kotak("c", (-3.2, 3.7, .18), (.35, .25, .18), .02, HIJAU), kotak("c", (-2.6, 3.8, .14), (.22, .20, .14), .02, MERAH), kotak("c", (5.2, 1.7, .55), (.42, .30, .30), .02, PUTIH), lathe("c", [(0, .0001), (0, .20), (.012, .20), (.012, .0001)], (0, -1, 0), (5.2, 1.40, .57), HITAM, 32), tube("c", [(2.9, 3.4, 2.6), (2.9, 3.4, 4.3)], .02, BESI, 2, 8)]
g += [tube("c", [(2.9 - w, 3.4, z), (2.9 + w, 3.4, z)], .010, BESI, 2, 6) for w, z in ((.50, 4.2), (.42, 4.0), (.34, 3.8), (.26, 3.6))]
ke(join("ATAP_Barang", g))
untai("ATAP_Untai", (-5.1, 2.4, 2.9), (2.7, 1.9, 2.9), .45, 11)
ke(join("ATAP_Untai_Tiang", [tube("t", [(-5.1, 2.4, 0), (-5.1, 2.4, 2.95)], .03, BESI, 2, 10)]))
g, h = [], []                               # siluet kota
KOTA = [mat(f"MAT_Kota_{i}", c, 1, bump=0) for i, c in enumerate(((74, 70, 116), (92, 80, 128), (112, 92, 140)))]
for i in range(34):
    lap = i % 3
    x, y = -24 + i * 1.5 + random.uniform(-.4, .4), (11, 17, 24)[lap] + random.uniform(-1, 1)
    w, t = random.uniform(.8, 1.5), random.uniform(1.2, 4.2) + lap * 1.6
    g.append(kotak("k", (x, y, t / 2 - 2), (w, .9, t / 2 + 2), 0, KOTA[lap]))
    for a in range(3):
        for b in range(int(t / .62)):
            if random.random() < .42:
                h.append(kotak("k", (x + (a - 1) * w * .58, y - .92, t - .38 - b * .62), (w * .17, .01, .13), 0, NYALA))
ke(join("ATAP_Kota", g))
ke(join("ATAP_Kota_Jendela", h))
masuk("ENV_Atap", ("Kota", "Kabel", "Untai"))

# ================================================================ langit
langit("Langit_Malam", [(0, (70, 74, 128)), (.10, (46, 54, 108)), (.35, (24, 30, 70)), (1, (10, 14, 40))], bintang=1.1, awan=(58, 64, 112))
langit("Langit_Senja", [(0, (255, 176, 108)), (.07, (246, 132, 106)), (.18, (190, 92, 128)), (.38, (96, 66, 136)), (1, (38, 36, 92))], bintang=.5, awan=(236, 130, 130))
langit("Langit_Badai", [(0, (240, 160, 150)), (.06, (176, 116, 160)), (.18, (98, 84, 152)), (.42, (54, 56, 116)), (1, (28, 32, 76))], awan=(70, 66, 118))
finish("ENV_OneShot.blend")
