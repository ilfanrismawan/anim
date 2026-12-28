"""Prop proyek jule-ngecas-pusar -> assets/props_jule/PROP_Jule.blend
Jalankan dulu: python scripts/paint_jule.py
blender -b --factory-startup --python-exit-code 1 -P scripts/build_props_jule.py
Sub-collection (urut sumbu X, depan ke -Y, skala nyata; Jule ±1,68 m, pusar ±0,85 m):
  PROP_HP (x -3)            HP + layar bertekstur (ganti gambar node "LayarHP") + stiker Abel Gehu di belakang
  PROP_KabelPusar (x -2)    colokan di pusar + cincin cahaya + percikan; kabel = kurva Bezier "KabelPusar_Kurva" (edit titiknya per shot)
  PROP_Charger3 (x -1)      charger HP jadul colokan bulat, charger laptop, sikat gigi listrik + dudukan
  PROP_Nota (x 0)           nota servis "BAYAR: 10 GB (kuota malam)"
  PROP_JamDinding (x .8)    jam digital (ganti gambar node "LayarJam": jam_2359 / jam_0000 / jam_0700)
  PROP_VoiceNote (x 2.4)    gelembung voice note raksasa (±1,2 m), 24 batang gelombang
  FX_XrayBaterai (x 5)      x-ray rusuk -> sel baterai + globe mini (skala badan Jule)
  PROP_Kacamata (x 6.5)     kacamata hitam kucing
Kontrol (PROPS_Root): glow, spark, colok, wave, baterai, globe_spin, gelembung."""
import sys
import random
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import char_lib as LB

LB.setup("SET_Props_Jule", "PROPS_Root", "props_jule", dict(
    glow=(1., 0., "cahaya pusar pink kecoklatan (0 mati, 1 menyala)"),
    spark=(0., 0., "percikan listrik di pusar"),
    colok=(1., 0., "colokan masuk pusar (0 lepas 6 cm, 1 tertancap)"),
    wave=(.5, 0., "tinggi gelombang voice note"),
    baterai=(0., 0., "x-ray: 0 tulang rusuk, 1 sel baterai"),
    globe_spin=(0., -1., "putaran globe mini (1 = satu putaran)"),
    gelembung=(1., 0., "skala gelembung voice note (0 kempis, 1 penuh)")))
from char_lib import *

TAU = 2 * math.pi
rnd = random.Random(7)


def sc(n):
    return subcollection(n)


def P(o, par=None):
    o.parent = par or ROOT
    return o


def box(n, c, s, m, col, bev=.004, seg=3, par=None):
    x, y, z = (q / 2 for q in s)
    vs = [V(c) + V((sx * x, sy * y, sz * z)) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    o = mesh(n, vs, fs, m, col)
    normals(o)
    for p in o.data.polygons:
        p.use_smooth = False
    if bev:
        mod(o, "BEVEL", width=bev, segments=seg)
    return P(o, par)


def cyl(n, c, r, h, m, col, seg=32, axis="Z", cap=True, par=None):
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
    fs = wrap(1, seg)
    if cap:
        fs += [tuple(range(seg))[::-1], tuple(range(seg, 2 * seg))]
    o = mesh(n, vs, fs, m, col)
    normals(o)
    mod(o, "BEVEL", width=min(r, h) * .15, segments=2)
    return P(o, par)


def texmat(n, f, emit=0., rough=.3):
    m = mat(n, (255, 255, 255), rough, bump=0)
    t, _ = img_node(m, f)
    t.name = t.label = n
    b = m.node_tree.nodes["Principled BSDF"].inputs
    m.node_tree.links.new(t.outputs[0], b["Base Color"])
    if emit:
        m.node_tree.links.new(t.outputs[0], b["Emission Color"])
        b["Emission Strength"].default_value = emit
    return m


def quad(n, c, w, h, m, col, nrm="-Y", par=None):
    c = V(c)
    if nrm == "-Y":
        vs = [c + V((-w / 2, 0, -h / 2)), c + V((w / 2, 0, -h / 2)), c + V((w / 2, 0, h / 2)), c + V((-w / 2, 0, h / 2))]
    elif nrm == "+Y":
        vs = [c + V((w / 2, 0, -h / 2)), c + V((-w / 2, 0, -h / 2)), c + V((-w / 2, 0, h / 2)), c + V((w / 2, 0, h / 2))]
    else:  # +Z
        vs = [c + V((-w / 2, -h / 2, 0)), c + V((w / 2, -h / 2, 0)), c + V((w / 2, h / 2, 0)), c + V((-w / 2, h / 2, 0))]
    o = mesh(n, vs, [(0, 1, 2, 3)], m, col)
    uv = o.data.uv_layers.new(name="UVMap")
    for i, d in enumerate(uv.data):
        d.uv = [(0, 0), (1, 0), (1, 1), (0, 1)][i] if nrm != "+Z" else [(0, 1), (1, 1), (1, 0), (0, 0)][i]
    o.data.polygons[0].use_smooth = False
    return P(o, par)


def emit_mat(n, c, s):
    return mat(n, c, .4, bump=0, emit=s)


def drive_emit(m, prop, lin):
    b = m.node_tree.nodes["Principled BSDF"]
    drive(b.inputs["Emission Strength"], "default_value", prop, lin)


# ================================================================ PROP_HP
c = sc("PROP_HP")
hx = -3.
m_body = mat("HP_Body_Plastic", (52, 56, 72), .35, bump=0, coat=.5)
m_lens = mat("HP_Lens_Glass", (12, 12, 16), .1, bump=0, coat=1)
hp = box("HP_Body", (hx, 0, .08), (.074, .0085, .158), m_body, c, bev=.006, seg=4)
quad("HP_Layar", (hx, -.0044, .08), .068, .148, texmat("Layar_HP", "hp_001.png", emit=1.4, rough=.15), c)
bpy.data.materials["Layar_HP"].node_tree.nodes["Layar_HP"].name = "LayarHP"
quad("HP_StikerAbel", (hx + .006, .0044, .06), .05, .025, texmat("Stiker_Abel", "stiker_abel.png", rough=.5), c, nrm="+Y")
for i, dz in enumerate((.142, .126)):
    cyl(f"HP_Lensa{i}", (hx - .02, .0047, dz), .0055, .002, m_lens, c, axis="Y")
# port di bawah
box("HP_Port", (hx, 0, .0012), (.01, .003, .002), mat("HP_Port_Metal", (30, 30, 34), .3, metal=1, bump=0), c, bev=0)

# ================================================================ PROP_KabelPusar
c = sc("PROP_KabelPusar")
kx = -2.
pivot = P(empty("KabelPusar_Pivot", (kx, 0, .85), c, .05))
m_plug = mat("Plug_Plastic", (238, 238, 242), .3, bump=0, coat=.4)
m_pin = mat("Plug_Metal", (190, 192, 200), .25, metal=1, bump=0)
plug = P(empty("Colokan", (0, -.02, 0), c, .03), pivot)
drive(plug, "location", "colok", (-.08, .06), index=1)          # y = -0.02 (tertancap) .. -0.08 (lepas)
cyl("Colokan_Kepala", (0, -.018, 0), .009, .032, m_plug, c, axis="Y", par=plug)
cyl("Colokan_Leher", (0, -.04, 0), .004, .016, m_plug, c, axis="Y", par=plug)
box("Colokan_Pin", (0, .003, 0), (.008, .012, .003), m_pin, c, bev=.0008, par=plug)
m_glow = emit_mat("Pusar_Glow", (255, 120, 170), 6)
drive_emit(m_glow, "glow", (0, 9))
ring = ellip("Pusar_Cincin", (0, .004, 0), (.03, .003, .03), m_glow, c, seg=32)
P(ring, pivot)
core = ellip("Pusar_Inti", (0, .006, 0), (.016, .002, .016), emit_mat("Pusar_Inti_Glow", (255, 235, 220), 12), c)
drive_emit(bpy.data.materials["Pusar_Inti_Glow"], "glow", (0, 16))
P(core, pivot)
L = bpy.data.lights.new("Pusar_Light", "POINT")
L.color, L.shadow_soft_size = (1, .55, .62), .03
o = bpy.data.objects.new("Pusar_Light", L)
c.objects.link(o)
o.location = (0, -.06, 0)
P(o, pivot)
drive(L, "energy", "glow", (0, 18))
# percikan: bintang kecil yang membesar dengan spark
m_sp = emit_mat("Spark_Glow", (255, 240, 170), 20)
for i in range(7):
    a = TAU * i / 7 + rnd.uniform(-.3, .3)
    rr = rnd.uniform(.035, .06)
    pts = []
    for k in range(8):
        b = TAU * k / 8
        r2 = .007 if k % 2 == 0 else .0022
        pts.append(V((r2 * math.cos(b), 0, r2 * math.sin(b))))
    sp = mesh(f"Spark_{i}", pts + [V((0, 0, 0))], [(8, k, (k + 1) % 8) for k in range(8)], m_sp, c)
    sp.location = (rr * math.cos(a), -.01, rr * math.sin(a))
    sp.rotation_euler.y = rnd.uniform(0, TAU)
    P(sp, pivot)
    for ax in range(3):
        drive(sp, "scale", "spark", (0, 1), index=ax)
# kabel: kurva Bezier
cu = bpy.data.curves.new("KabelPusar_Kurva", "CURVE")
cu.dimensions = "3D"
cu.bevel_depth = .0028
cu.bevel_resolution = 4
cu.resolution_u = 24
sp = cu.splines.new("BEZIER")
KP = [(0, -.05, 0), (.05, -.16, -.10), (.18, -.22, -.22), (.32, -.12, -.30)]
sp.bezier_points.add(len(KP) - 1)
for bp, p in zip(sp.bezier_points, KP):
    bp.co = p
    bp.handle_left_type = bp.handle_right_type = "AUTO"
cu.materials.append(mat("Kabel_Plastic", (240, 240, 244), .35, bump=0))
ko = bpy.data.objects.new("KabelPusar_Kurva", cu)
c.objects.link(ko)
P(ko, plug)
ko.location = (0, .02, 0)
plug2 = P(empty("Kabel_UjungHP", V(KP[-1]) + V((0, .02, 0)), c, .02), plug)
cyl("Kabel_UjungHP_Kepala", (.012, 0, 0), .006, .022, m_plug, c, axis="X", par=plug2)

# ================================================================ PROP_Charger3 (salah semua)
c = sc("PROP_Charger3")
cx = -1.
m_blk = mat("Charger_Plastic_Black", (34, 34, 38), .45, bump=0)
m_wht = mat("Charger_Plastic_White", (236, 236, 236), .35, bump=0)
# 1. charger HP jadul colokan bulat
box("ChargerJadul_Kotak", (cx - .18, 0, .025), (.04, .03, .05), m_blk, c, bev=.004)
for s in (-1, 1):
    cyl(f"ChargerJadul_Pin{s}", (cx - .18 + s * .009, 0, .058), .002, .018, m_pin, c)
P(tube("ChargerJadul_Kabel", [V((cx - .18, 0, 0)), V((cx - .14, -.04, .005)), V((cx - .08, -.02, .004)), V((cx - .06, .03, .004))], .0018, m_blk, col=c))
cyl("ChargerJadul_UjungBulat", (cx - .05, .03, .004), .0028, .016, m_blk, c, axis="X")
# 2. charger laptop (bata)
box("ChargerLaptop_Bata", (cx, 0, .018), (.11, .055, .032), m_blk, c, bev=.006)
P(tube("ChargerLaptop_Kabel", [V((cx + .055, 0, .015)), V((cx + .09, -.03, .006)), V((cx + .07, -.08, .004)), V((cx + .03, -.09, .004))], .0025, m_blk, col=c))
# 3. sikat gigi listrik + dudukan
cyl("SikatGigi_Dudukan", (cx + .2, 0, .012), .028, .024, m_wht, c)
cyl("SikatGigi_Badan", (cx + .2, 0, .1), .014, .16, mat("SikatGigi_Plastic_Mint", (120, 220, 200), .3, bump=0), c)
cyl("SikatGigi_Leher", (cx + .2, 0, .2), .005, .05, m_wht, c)
box("SikatGigi_Bulu", (cx + .2, -.006, .222), (.01, .012, .018), mat("SikatGigi_Bulu", (90, 170, 240), .8, bump=0), c, bev=.002)

# ================================================================ PROP_Nota
c = sc("PROP_Nota")
nota = quad("Nota_Kertas", (0, 0, .001), .1, .15, texmat("Nota_Kertas", "nota.png", rough=.8), c, nrm="+Z")
mod(nota, "SUBSURF", levels=0, render_levels=0)
mod(nota, "SIMPLE_DEFORM", deform_method="BEND", angle=.35, deform_axis="X")

# ================================================================ PROP_JamDinding
c = sc("PROP_JamDinding")
jx = .8
box("Jam_Badan", (jx, 0, 0), (.3, .045, .14), mat("Jam_Plastic", (40, 40, 46), .4, bump=0), c, bev=.01)
q = quad("Jam_Layar", (jx, -.0235, 0), .27, .12, texmat("Jam_Layar", "jam_2359.png", emit=3, rough=.1), c)
bpy.data.materials["Jam_Layar"].node_tree.nodes["Jam_Layar"].name = "LayarJam"

# ================================================================ PROP_VoiceNote
c = sc("PROP_VoiceNote")
vx = 2.4
vroot = P(empty("VN_Pivot", (vx, 0, .6), c, .2))
for ax in range(3):
    drive(vroot, "scale", "gelembung", (0, 1), index=ax)
m_vn = mat("VN_Bubble_Plastic", (60, 190, 160), .3, bump=0, coat=.6)
# gelembung = kapsul pipih
cap = []
nseg, rg = 64, 12
W2, H2, D2 = .62, .2, .07
se = lambda u: math.copysign(abs(u) ** .25, u)
for i in range(rg + 1):
    a = math.pi * i / rg
    k = abs(math.sin(a)) ** .3
    for j in range(nseg):
        b = TAU * j / nseg
        cap.append(V((se(math.cos(b)) * W2 * k, D2 * math.cos(a), se(math.sin(b)) * H2 * k)))
bub = mesh("VN_Gelembung", cap, wrap(rg, nseg), m_vn, c)
weld(bub)
mod(bub, "SUBSURF", levels=1, render_levels=2)
P(bub, vroot)
# ekor gelembung
ekor = mesh("VN_Ekor", [V((-.45, -.02, -.12)), V((-.62, -.02, -.3)), V((-.3, -.02, -.16)), V((-.45, .03, -.12)), V((-.62, .0, -.3)), V((-.3, .03, -.16))],
            [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], m_vn, c)
normals(ekor)
P(ekor, vroot)
pf = mesh("VN_Profil", [V((-.43 + .13 * math.cos(TAU * j / 40), -.075, .13 * math.sin(TAU * j / 40))) for j in range(40)], [tuple(range(40))],
          texmat("VN_Profil", "vn_profil.png", emit=.6, rough=.5), c)
uv = pf.data.uv_layers.new(name="UVMap")
for d, li in zip(uv.data, pf.data.loops):
    v = pf.data.vertices[li.vertex_index].co
    d.uv = ((v.x + .43) / .26 + .5, v.z / .26 + .5)
normals(pf)
pf.data.polygons[0].use_smooth = False
P(pf, vroot)
m_w = mat("VN_Putih", (250, 250, 250), .3, bump=0, emit=.5)
tri = mesh("VN_Play", [V((-.24, -.076, -.06)), V((-.24, -.076, .06)), V((-.15, -.076, 0))], [(0, 2, 1)], m_w, c)
P(tri, vroot)
amp = [rnd.uniform(.25, 1.) for _ in range(24)]
for i, a in enumerate(amp):
    bar = box(f"VN_Bar{i:02d}", (-.08 + i * .023, -.072, 0), (.012, .012, .2), m_w, c, bev=.004, par=vroot)
    drive(bar, "scale", "wave", (.08, a), index=2)
dot = ellip("VN_Durasi", (.5, -.072, -.12), (.018, .005, .018), m_w, c)
P(dot, vroot)

# ================================================================ FX_XrayBaterai (skala badan Jule, pusat dada z 1.0)
c = sc("FX_XrayBaterai")
xx = 5.
xr = P(empty("Xray_Pivot", (xx, 0, 0), c, .1))
m_x = mat("Xray_Bone_Glow", (120, 200, 255), .3, bump=0, emit=3)
m_cell = mat("Xray_Cell_Glow", (120, 255, 170), .3, bump=0, emit=4)
m_cap = mat("Xray_CellCap_Glow", (230, 255, 240), .3, bump=0, emit=6)
for i in range(9):  # tulang belakang
    cyl(f"Xray_Ruas{i}", (0, .06, .74 + i * .055), .022, .04, m_x, c, par=xr)
for i in range(6):
    z = 1.22 - i * .075
    w = .13 + .03 * math.sin(math.pi * (i + 1) / 7)
    for s in (-1, 1):
        pts = [V((s * .02, .06, z)), V((s * w * .8, .02, z - .01)), V((s * w, -.05, z - .03)), V((s * w * .55, -.11, z - .06))]
        rib = P(tube(f"Xray_Rusuk{i}_{'L' if s > 0 else 'R'}", pts, .009, m_x, col=c), xr)
        rib.parent = xr
        # sel baterai di posisi rusuk
        cell = P(empty(f"Xray_Sel{i}_{'L' if s > 0 else 'R'}", (s * w * .62, -.03, z - .03), c, .02), xr)
        cyl(cell.name + "_Badan", (0, 0, 0), .022, .06, m_cell, c, axis="X", par=cell)
        cyl(cell.name + "_Kutub", (s * .034, 0, 0), .009, .01, m_cap, c, axis="X", par=cell)
        for ax in range(3):
            drive(cell, "scale", "baterai", (0, 1), index=ax)
        for ax in range(3):
            drive(rib, "scale", "baterai", (1, -1), index=ax)
gl = P(empty("Globe_Pivot", (0, -.02, .9), c, .05), xr)
drive(gl, "rotation_euler", "globe_spin", (0, TAU), index=2)
g = ellip("Globe_Mini", (0, 0, 0), (.06, .06, .06), texmat("Globe_Mini", "globe.png", emit=.8, rough=.4), c, seg=48)
uv = g.data.uv_layers.new(name="UVMap")
for d, li in zip(uv.data, g.data.loops):
    v = g.data.vertices[li.vertex_index].co.normalized()
    d.uv = (math.atan2(v.y, v.x) / TAU + .5, math.asin(max(-1, min(1, v.z))) / math.pi + .5)
P(g, gl)

# ================================================================ PROP_Kacamata (kucing)
c = sc("PROP_Kacamata")
kx2 = 6.5
m_lensa = mat("Kacamata_Lensa_Glass", (10, 10, 14), .05, bump=0, coat=1)
m_frame = mat("Kacamata_Frame_Plastic", (20, 20, 24), .3, bump=0)
for s in (-1, 1):
    ellip(f"Kacamata_Lensa{s}", (kx2 + s * .032, 0, .2), (.026, .006, .019), m_lensa, c)
    P(bpy.data.objects[f"Kacamata_Lensa{s}"])
box("Kacamata_Jembatan", (kx2, 0, .207), (.02, .006, .005), m_frame, c, bev=.001)
for s in (-1, 1):
    box(f"Kacamata_Gagang{s}", (kx2 + s * .058, .03, .205), (.004, .06, .004), m_frame, c, bev=.001)

LB.POLISH = False   # prop sudah halus; jangan diberi noise
finish("PROP_Jule.blend")
