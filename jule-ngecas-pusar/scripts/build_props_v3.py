"""Prop tambahan naskah v3 -> assets/props_jule/PROP_V3.blend
Jalankan dulu: python scripts/paint_v3.py
blender -b --factory-startup --python-exit-code 1 -P scripts/build_props_v3.py
Sub-collection (sumbu X, depan -Y, skala nyata), masing-masing punya empty <NAMA>_Ctrl di pusatnya:
  PROP_Heli (x 0)          helikopter mini gentayangan (±0,55 m), rotor diputar kontrol heli_spin
  PROP_Petir (x 1.5)       sambaran petir zigzag (emisi biru-putih, kontrol petir)
  PROP_PowerBank (x 2.5)   power bank generik + LED
  PROP_Spakbor (x 3.5)     spakbor motor mengilap
  PROP_Foto (x 4.5)        polaroid "jule & charger, 2004½"
  PROP_LabelKkajhe (x 5.5)  label "KAPASITAS KKAJHE mAh" untuk x-ray
  SET_TendaSunat (x 9)     tenda hajatan sunatan 3×3 m + spanduk
  PROP_Material (x 14)     karung semen, pipa, papan toko material, banner promo sewa konsol game
Kontrol (V3_Root): heli_spin, petir."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import char_lib as LB
from mathutils import Matrix

LB.setup("SET_Props_V3", "V3_Root", "props_jule", dict(
    heli_spin=(0., -1000., "putaran rotor helikopter (1 = satu putaran)"),
    petir=(1., 0., "terang petir (0 mati)")))
from char_lib import *  # noqa

TAU = 2 * math.pi
rnd = random.Random(3)
ST = "../../sets_jule/textures/"


def sc(n):
    return subcollection(n)


def P(o, par=None):
    """Mesh dibuat di koordinat dunia; parent ke *_Ctrl memakai invers lokasi Ctrl. Anak rotor (dibuat di origin) tanpa invers."""
    o.parent = par or ROOT
    if par is not None and not par.name.startswith(("Heli_RotorPivot", "Heli_TailRotor")):
        o.matrix_parent_inverse = Matrix.Translation(-V(par.location))
    return o


def box(n, c, s, m, col, bev=.004, par=None):
    x, y, z = (q / 2 for q in s)
    vs = [V(c) + V((sx * x, sy * y, sz * z)) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    o = mesh(n, vs, fs, m, col)
    normals(o)
    for p in o.data.polygons:
        p.use_smooth = False
    if bev:
        mod(o, "BEVEL", width=bev, segments=3)
    return P(o, par)


def cyl(n, c, r, h, m, col, seg=24, axis="Z", par=None):
    vs = []
    for z in (-h / 2, h / 2):
        for j in range(seg):
            a = TAU * j / seg
            p = V((r * math.cos(a), r * math.sin(a), z))
            if axis == "Y":
                p = V((p.x, p.z, p.y))
            elif axis == "X":
                p = V((p.z, p.y, p.x))
            vs.append(p + V(c))
    fs = wrap(1, seg) + [tuple(range(seg))[::-1], tuple(range(seg, 2 * seg))]
    o = mesh(n, vs, fs, m, col)
    normals(o)
    return P(o, par)


def blob(n, c, s, m, col, par=None):
    o = ellip(n, c, s, m, col) if "ellip" in globals() else None
    if o is None:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1, location=c)
        o = bpy.context.object
        o.name = n
        o.scale = s
        o.data.materials.append(m)
        for cc in o.users_collection:
            cc.objects.unlink(o)
        col.objects.link(o)
        bpy.ops.object.shade_smooth()
    return P(o, par)


def texmat(n, f, emit=0., rough=.4):
    m = mat(n, (255, 255, 255), rough, bump=0)
    t, _ = img_node(m, f)
    t.name = t.label = n
    b = m.node_tree.nodes["Principled BSDF"].inputs
    m.node_tree.links.new(t.outputs[0], b["Base Color"])
    if emit:
        m.node_tree.links.new(t.outputs[0], b["Emission Color"])
        b["Emission Strength"].default_value = emit
    return m


def quad(n, c, w, h, m, col, par=None):
    c = V(c)
    vs = [c + V((-w / 2, 0, -h / 2)), c + V((w / 2, 0, -h / 2)), c + V((w / 2, 0, h / 2)), c + V((-w / 2, 0, h / 2))]
    o = mesh(n, vs, [(0, 1, 2, 3)], m, col)
    uv = o.data.uv_layers.new(name="UVMap")
    for i, d in enumerate(uv.data):
        d.uv = [(0, 0), (1, 0), (1, 1), (0, 1)][i]
    o.data.polygons[0].use_smooth = False
    return P(o, par)


def ctrl(n, c, col):
    e = empty(n + "_Ctrl", c, col, .15)
    return P(e)


# ================================================================ PROP_Heli
c = sc("PROP_Heli")
hx = 0.
hc = ctrl("Heli", (hx, 0, 1.2), c)
m_body = mat("Heli_Body", (225, 70, 60), .35, bump=0, coat=.6)
m_kaca = mat("Heli_Kaca", (120, 190, 235), .08, bump=0, coat=1)
m_hit = mat("Heli_Hitam", (35, 35, 40), .5, bump=0)
blob("Heli_Badan", (hx, 0, 1.2), (.16, .11, .11), m_body, c, hc)
blob("Heli_Kaca", (hx + .07, 0, 1.23), (.09, .085, .08), m_kaca, c, hc)
cyl("Heli_Ekor", (hx - .25, 0, 1.22), .025, .28, m_body, c, axis="X", par=hc)
box("Heli_Sirip", (hx - .38, 0, 1.27), (.05, .012, .1), m_body, c, .004, hc)
for s in (-1, 1):
    cyl(f"Heli_Skid{s}", (hx, .07 * s, 1.07), .008, .26, m_hit, c, axis="X", par=hc)
    for dx in (-.06, .06):
        cyl(f"Heli_Kaki{s}{dx}", (hx + dx, .07 * s, 1.1), .006, .06, m_hit, c, par=hc)
rp = empty("Heli_RotorPivot", (hx, 0, 1.33), c, .05)
rp.parent = hc
rp.matrix_parent_inverse = hc.matrix_world.inverted()
drive(rp, "rotation_euler", "heli_spin", (0, TAU), index=2)
cyl("Heli_Mast", (hx, 0, 1.31), .01, .04, m_hit, c, par=hc)
for k in range(2):
    b = box(f"Heli_Bilah{k}", (0, 0, 0), (.5, .03, .006), m_hit, c, .002, rp)
    b.location = (0, 0, 0)
    b.rotation_euler.z = k * math.pi / 2
tp = empty("Heli_TailRotor", (hx - .38, .02, 1.27), c, .03)
tp.parent = hc
tp.matrix_parent_inverse = hc.matrix_world.inverted()
drive(tp, "rotation_euler", "heli_spin", (0, 2 * TAU), index=1)
for k in range(2):
    b = box(f"Heli_BilahEkor{k}", (0, 0, 0), (.11, .004, .016), m_hit, c, .001, tp)
    b.rotation_euler.y = k * math.pi / 2
# tali gantungan voice note (gelembung dipasang di scene pada Heli_Kait)
cyl("Heli_Tali", (hx, 0, .97), .003, .2, m_hit, c, par=hc)
k = empty("Heli_Kait", (hx, 0, .87), c, .04)
k.parent = hc
k.matrix_parent_inverse = hc.matrix_world.inverted()

# ================================================================ PROP_Petir
c = sc("PROP_Petir")
px = 1.5
pc = ctrl("Petir", (px, 0, .3), c)
m_p = mat("Petir_Emit", (190, 225, 255), .3, bump=0, emit=6)
b = m_p.node_tree.nodes["Principled BSDF"]
drive(b.inputs["Emission Strength"], "default_value", "petir", (0, 8))
pts = [V((0, 0, .6)), V((.08, 0, .42)), V((-.03, 0, .36)), V((.07, 0, .16)), V((-.05, 0, .1)), V((.02, 0, -.05))]
vs, fs = [], []
for i, p in enumerate(pts):
    w = .035 * (1 - i / len(pts)) + .008
    vs += [V((px, 0, 0)) + p + V((-w, -.01, 0)), V((px, 0, 0)) + p + V((w, -.01, 0)), V((px, 0, 0)) + p + V((0, .012, 0))]
for i in range(len(pts) - 1):
    a, bb = 3 * i, 3 * (i + 1)
    fs += [(a, bb, bb + 1, a + 1), (a + 1, bb + 1, bb + 2, a + 2), (a + 2, bb + 2, bb, a)]
o = mesh("Petir_Zigzag", vs, fs, m_p, c)
normals(o)
P(o, pc)

# ================================================================ PROP_PowerBank
c = sc("PROP_PowerBank")
bx = 2.5
bc = ctrl("PowerBank", (bx, 0, .02), c)
box("PowerBank_Badan", (bx, 0, .02), (.075, .14, .025), mat("PowerBank_Plastik", (60, 64, 80), .4, bump=0, coat=.4), c, .008, bc)
m_led = mat("PowerBank_LED", (90, 230, 255), .3, bump=0, emit=5)
for i in range(4):
    box(f"PowerBank_LED{i}", (bx - .02 + i * .013, -.071, .025), (.006, .003, .004), m_led, c, 0, bc)

# ================================================================ PROP_Spakbor
c = sc("PROP_Spakbor")
sx = 3.5
spc = ctrl("Spakbor", (sx, 0, .25), c)
m_chr = mat("Spakbor_Krom", (235, 236, 242), .05, metal=1, bump=0)
n, rg = 24, 6
vs = []
for i in range(n + 1):
    a = math.radians(-20 + 200 * i / n)
    for j in range(rg + 1):
        y = -.06 + .12 * j / rg
        bulge = .012 * math.sin(math.pi * j / rg)
        r = .3 + bulge
        vs.append(V((sx + r * math.cos(a), y, .05 + r * math.sin(a) * .8)))
fs = [(i * (rg + 1) + j, (i + 1) * (rg + 1) + j, (i + 1) * (rg + 1) + j + 1, i * (rg + 1) + j + 1) for i in range(n) for j in range(rg)]
o = mesh("Spakbor_Badan", vs, fs, m_chr, c)
mod(o, "SOLIDIFY", thickness=.008)
mod(o, "SUBSURF", levels=1, render_levels=2)
P(o, spc)

# ================================================================ PROP_Foto
c = sc("PROP_Foto")
fx = 4.5
fc = ctrl("Foto", (fx, 0, .15), c)
box("Foto_Kertas", (fx, .002, .15), (.2, .003, .235), mat("Foto_Putih", (245, 243, 235), .6, bump=0), c, .001, fc)
quad("Foto_Gambar", (fx, -.0005, .15), .195, .229, texmat("Foto_Jule", "v3_foto_jule.png", rough=.5), c, fc)
box("Foto_Selotip", (fx, -.002, .27), (.07, .002, .025), mat("Foto_Selotip", (240, 230, 170), .4, bump=0), c, 0, fc)

# ================================================================ PROP_LabelKkajhe
c = sc("PROP_LabelKkajhe")
lx = 5.5
lc = ctrl("Label", (lx, 0, .1), c)
quad("Label_Kkajhe", (lx, 0, .1), .4, .1, texmat("Label_Kkajhe", "v3_label_kkajhe.png", emit=2.5), c, lc)

# ================================================================ SET_TendaSunat
c = sc("SET_TendaSunat")
tx = 9.
tc = ctrl("Tenda", (tx, 0, 0), c)
m_tiang = mat("Tenda_Tiang", (200, 200, 205), .3, metal=.8, bump=0)
m_atap = mat("Tenda_Atap", (40, 130, 80), .7, bump=.02)
m_atap2 = mat("Tenda_Atap2", (245, 240, 225), .7, bump=.02)
for ix in (-1.5, 1.5):
    for iy in (-1.5, 1.5):
        cyl(f"Tenda_Tiang{ix}{iy}", (tx + ix, iy, 1.25), .03, 2.5, m_tiang, c, par=tc)
for k in range(8):
    a0, a1 = -1.5 + k * .375, -1.5 + (k + 1) * .375
    vs = [V((tx + a0, -1.6, 2.5)), V((tx + a1, -1.6, 2.5)), V((tx + a1, 1.6, 2.5)), V((tx + a0, 1.6, 2.5)), V((tx, 0, 3.1))]
    o = mesh(f"Tenda_Atap{k}", vs[:4], [(0, 1, 2, 3)], m_atap if k % 2 else m_atap2, c)
    P(o, tc)
vs = [V((tx - 1.6, -1.6, 2.5)), V((tx + 1.6, -1.6, 2.5)), V((tx + 1.6, 1.6, 2.5)), V((tx - 1.6, 1.6, 2.5)), V((tx, 0, 3.2))]
o = mesh("Tenda_Puncak", vs, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], m_atap, c)
normals(o)
P(o, tc)
for k in range(12):  # rumbai segitiga di tepi depan
    x0 = tx - 1.5 + k * .25
    o = mesh(f"Tenda_Rumbai{k}", [V((x0, -1.61, 2.5)), V((x0 + .25, -1.61, 2.5)), V((x0 + .125, -1.61, 2.32))], [(0, 1, 2)],
             m_atap if k % 2 else m_atap2, c)
    P(o, tc)
quad("Tenda_Spanduk", (tx, -1.62, 2.05), 2.4, .6, texmat("Tenda_Spanduk", ST + "v3_spanduk_sunatan.png", rough=.6), c, tc)
m_kursi = mat("Tenda_Kursi", (200, 40, 50), .5, bump=0)
for i in range(6):
    for j in range(2):
        x, y = tx - 1.0 + i * .4, -.3 + j * .7
        box(f"Tenda_KursiDuduk{i}{j}", (x, y, .45), (.36, .36, .03), m_kursi, c, .01, tc)
        box(f"Tenda_KursiSandar{i}{j}", (x, y + .17, .7), (.36, .03, .48), m_kursi, c, .01, tc)
        for dx in (-.15, .15):
            for dy in (-.15, .15):
                cyl(f"Tenda_KursiKaki{i}{j}{dx}{dy}", (x + dx, y + dy, .22), .01, .44, m_tiang, c, 8, par=tc)
m_lampu = mat("Tenda_Lampu", (255, 220, 140), .3, bump=0, emit=4)
for k in range(9):
    blob(f"Tenda_Lampu{k}", (tx - 1.5 + k * .375, -1.58, 2.45 - .08 * math.sin(math.pi * k / 8)), (.03, .03, .03), m_lampu, c, tc)

# ================================================================ PROP_Material
c = sc("PROP_Material")
mx = 14.
mc = ctrl("Material", (mx, 0, 0), c)
m_semen = mat("Material_Karung", (215, 205, 185), .85, bump=.05)
m_semen2 = mat("Material_KarungMerah", (190, 50, 45), .8, bump=.03)
for i in range(3):
    for j in range(3 - i):
        o = box(f"Material_Karung{i}{j}", (mx - .6 + j * .42 + i * .21, 0, .07 + i * .14), (.4, .6, .14), m_semen, c, .04, mc)
        box(f"Material_KarungPita{i}{j}", (mx - .6 + j * .42 + i * .21, -.301, .07 + i * .14), (.3, .004, .05), m_semen2, c, 0, mc)
m_pipa = mat("Material_Pipa", (240, 240, 240), .3, bump=0)
m_pipa2 = mat("Material_PipaAbu", (120, 125, 135), .4, bump=0)
for i in range(7):
    cyl(f"Material_Pipa{i}", (mx + .9, -.3 + i * .06 if i < 4 else -.27 + (i - 4) * .06, .05 + (0 if i < 4 else .055)), .03, 2.2,
        m_pipa if i % 2 else m_pipa2, c, 16, axis="Y", par=mc)
quad("Material_Papan", (mx, -.2, 1.6), 1.6, .4, texmat("Material_Papan", ST + "v3_papan_material.png", rough=.5), c, mc)
quad("Material_Banner", (mx - .9, -.5, 1.0), 1.12, .4, texmat("Material_Banner", ST + "v3_banner_promo.png", rough=.5), c, mc)
for dx in (-.55, .55):
    cyl(f"Material_TiangBanner{dx}", (mx - .9 + dx, -.49, .6), .015, 1.2, m_pipa2, c, 8, par=mc)

finish("PROP_V3.blend")
