"""ASSET_skin_section + ASSET_fur_section: potongan kulit stilistik untuk mekanisme merinding (Blender 5.2, Eevee).

blender -b -P scripts/build_skin_section.py -- [--variant skin|fur]

Skala: blok ±3 m = potongan kulit diperbesar (stilistik, BUKAN ukuran nyata).
Permukaan kulit di z=0. Bidang potong (cut face) di y=0, menghadap -Y (kamera depan).
Baris depan folikel berada tepat di bidang potong, jadi folikel, otot, dan saraf terlihat.

Kontrol (pada <PREFIX>_Root):
  goose      0..1  otot mengerut -> folikel & bulu berdiri, bintil kulit naik
  stagger    0..1  sebaran waktu antar-bulu (0 = serempak, 1 = satu per satu)
  nerve_glow 0..1  saraf simpatik menyala (sinyal tiba)
  air        0..1  (khusus fur) lapisan udara hangat terlihat; tebal ikut goose
Penyederhanaan ilmiah: 1 otot per folikel (aslinya 1 otot bisa ke beberapa folikel); tanpa kelenjar minyak/pembuluh.
"""
import math
import pathlib
import random
import sys

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bk_common as C  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
VARIANT = args[args.index("--variant") + 1] if "--variant" in args else "skin"
FUR = VARIANT == "fur"
P = "FUR" if FUR else "SKIN"
NAME = "ASSET_fur_section" if FUR else "ASSET_skin_section"
random.seed(7 if FUR else 3)

W, D = 3.0, 1.4          # lebar X, kedalaman Y (y: 0 = bidang potong .. D)
EPI = 0.12               # tebal epidermis
DERM = 1.0               # tebal dermis
FAT = 0.45               # tebal lemak bawah kulit
BUMP_H = 0.0 if FUR else 0.09
BUMP_R = 0.13
REST_TILT = 62.0 if not FUR else 70.0   # derajat dari vertikal (bulu rebah)
UP_TILT = 8.0                            # bulu berdiri
SHAFT = 0.9 if not FUR else 1.15
FOLL = 0.75 if not FUR else 0.55

sc = C.reset()
root_c = C.collection(NAME)
root = C.empty(f"{P}_Root", root_c, kind="ARROWS", size=0.4)
C.prop(root, "goose", 0.0, "0 = bulu rebah, 1 = merinding (otot mengerut, bulu tegak, bintil naik)", 0.0, 1.0)
C.prop(root, "stagger", 0.0, "0 = semua bulu serempak, 1 = berdiri satu per satu", 0.0, 1.0)
C.prop(root, "nerve_glow", 0.0, "saraf simpatik menyala (sinyal tiba)", 0.0, 1.0)
if FUR:
    C.prop(root, "air", 1.0, "lapisan udara hangat terlihat (tebal mengikuti goose)", 0.0, 1.0)

# ---------- materials ----------
if FUR:
    M_EPI = C.principled("MAT_Fur_Skin", (0.62, 0.48, 0.45), rough=0.6)
    M_HAIR = C.principled("MAT_Fur_Hair", (0.55, 0.30, 0.10), rough=0.45)
else:
    M_EPI = C.principled("MAT_Skin_Epidermis", (0.66, 0.45, 0.32), rough=0.55)
    M_HAIR = C.principled("MAT_Skin_Hair", (0.08, 0.05, 0.035), rough=0.4)
M_DERM = C.principled("MAT_Skin_Dermis", (0.86, 0.50, 0.48), rough=0.7)
M_FAT = C.principled("MAT_Skin_Fat", (0.96, 0.84, 0.52), rough=0.6)
M_FOLL = C.principled("MAT_Skin_Follicle", (0.93, 0.72, 0.62), rough=0.5)
M_BULB = C.principled("MAT_Skin_Bulb", (0.55, 0.32, 0.22), rough=0.5)
M_MUSC = C.principled("MAT_Skin_Muscle", (0.72, 0.16, 0.14), rough=0.45, emit=(1.0, 0.25, 0.15), emit_strength=0.0)
M_NERVE = C.principled("MAT_Skin_Nerve", (1.0, 0.78, 0.12), rough=0.4, emit=(1.0, 0.85, 0.35), emit_strength=0.0)
# kontraksi otot dibuat terbaca: otot sedikit menyala saat goose naik; saraf menyala via nerve_glow
C.drive(M_MUSC.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], "default_value", None, root, "goose", "var*1.2")
C.drive(M_NERVE.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], "default_value", None, root, "nerve_glow", "var*6")


def grid_sheet(name, z_top, thick, mat, xs=72, ys=36, bump_points=(), bump_h=0.0, coll=root_c):
    """Grid lembaran (permukaan atas) + Solidify ke bawah; shape key 'Goose' = bintil di sekitar tiap bulu."""
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=xs, y_segments=ys, size=0.5)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    coll.objects.link(o)
    for v in me.vertices:
        v.co.x = v.co.x * W
        v.co.y = (v.co.y + 0.5) * D
        v.co.z = z_top
    if bump_points and bump_h > 0:
        o.shape_key_add(name="Basis")
        k = o.shape_key_add(name="Goose")
        for i, v in enumerate(me.vertices):
            h = 0.0
            for (bx, by) in bump_points:
                r2 = (v.co.x - bx) ** 2 + (v.co.y - by) ** 2
                h += bump_h * math.exp(-r2 / (2 * BUMP_R ** 2))
            k.data[i].co.z = z_top + h
        C.drive(k, "value", None, root, "goose")
    s = o.modifiers.new("Solidify", "SOLIDIFY")
    s.thickness = thick
    s.offset = -1.0
    s.use_even_offset = True
    C.assign(o, mat)
    for p in me.polygons:
        p.use_smooth = True
    o.parent = root
    return o


# ---------- hair layout ----------
rows = [0.0, 0.38, 0.76, 1.14] if not FUR else [0.0, 0.18, 0.36, 0.54, 0.72, 0.9, 1.08, 1.26]
per_row = 3 if not FUR else 9
hairs = []
for r_i, y in enumerate(rows):
    for k in range(per_row):
        x = -W / 2 + W * (k + 0.5) / per_row
        if r_i > 0:
            x += random.uniform(-0.18, 0.18) * (W / per_row)
            y_j = y + random.uniform(-0.05, 0.05)
        else:
            y_j = y
        hairs.append((x, y_j, r_i == 0))

# ---------- layers ----------
bumps = [(x, y) for x, y, _ in hairs]
EPI_O = grid_sheet(f"{P}_Epidermis", 0.0, EPI, M_EPI, bump_points=bumps, bump_h=BUMP_H)
DERM_O = grid_sheet(f"{P}_Dermis", -EPI, DERM, M_DERM, bump_points=bumps, bump_h=BUMP_H * 0.85)
FAT_O = grid_sheet(f"{P}_Fat", -EPI - DERM, FAT, M_FAT, xs=24, ys=12)

# ---------- follicles, hair shafts, muscles, nerves ----------
def tapered(name, length, r0, r1, mat, segs=12, down=False):
    """Kerucut terpotong sepanjang +Z (atau -Z bila down) dari origin."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r0, radius2=r1, depth=length)
    for v in bm.verts:
        v.co.z += length / 2
        if down:
            v.co.z = -v.co.z
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    root_c.objects.link(o)
    for p in me.polygons:
        p.use_smooth = True
    C.assign(o, mat)
    return o


def hook_tube(name, a_empty, b_empty, radius, mat, rings=10, segs=12):
    """Tabung yang ujung-ujungnya mengikuti dua empty (hook berbobot linier -> memendek tanpa tertekuk)."""
    bpy.context.view_layer.update()
    pa, pb = a_empty.matrix_world.translation.copy(), b_empty.matrix_world.translation.copy()
    bm = bmesh.new()
    me = bpy.data.meshes.new(name)
    axis = pb - pa
    q = axis.to_track_quat("Z", "Y")
    verts = []
    for i in range(rings + 1):
        t = i / rings
        bulge = 1.0 + 0.35 * math.sin(math.pi * t)  # perut otot sedikit menggembung
        c = pa + axis * t
        for j in range(segs):
            ang = 2 * math.pi * j / segs
            off = q @ Vector((math.cos(ang) * radius * bulge, math.sin(ang) * radius * bulge, 0))
            verts.append((bm.verts.new(c + off), t))
    for i in range(rings):
        for j in range(segs):
            a = i * segs + j
            b = i * segs + (j + 1) % segs
            bm.faces.new([verts[a][0], verts[b][0], verts[b + segs][0], verts[a + segs][0]])
    bmesh.ops.contextual_create(bm, geom=[verts[j][0] for j in range(segs)])
    bmesh.ops.contextual_create(bm, geom=[verts[rings * segs + j][0] for j in range(segs)])
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    root_c.objects.link(o)
    ga = o.vertex_groups.new(name="A")
    gb = o.vertex_groups.new(name="B")
    for idx, (_, t) in enumerate(verts):
        ga.add([idx], 1.0 - t, "REPLACE")
        gb.add([idx], t, "REPLACE")
    for g, e in (("A", a_empty), ("B", b_empty)):
        h = o.modifiers.new(f"Hook{g}", "HOOK")
        h.object = e
        h.vertex_group = g
        h.matrix_inverse = e.matrix_world.inverted()
    for p in me.polygons:
        p.use_smooth = True
    C.assign(o, mat)
    return o


stag = 0.35
for i, (x, y, front) in enumerate(hairs):
    tag = f"{i:02d}"
    delay = random.uniform(0.0, stag)
    piv = C.empty(f"{P}_HairPivot_{tag}", root_c, loc=(x, y, 0.0), parent=root, size=0.08)
    piv.rotation_mode = "XYZ"
    piv.rotation_euler = (0, math.radians(REST_TILT), random.uniform(-0.25, 0.25) if not front else 0.0)
    piv[f"delay"] = delay
    # sudut: rebah -> tegak, dengan jeda per bulu dikali stagger
    fc = piv.driver_add("rotation_euler", 1)
    d = fc.driver
    d.type = "SCRIPTED"
    for nm, pth in (("g", '["goose"]'), ("s", '["stagger"]')):
        v = d.variables.new()
        v.name = nm
        v.targets[0].id = root
        v.targets[0].data_path = pth
    d.expression = (f"radians({REST_TILT} - {REST_TILT - UP_TILT} * "
                    f"smoothstep(0, 1, clamp((g * (1 + {stag:.3f} * s) - {delay:.3f} * s), 0, 1)))")
    # pivot naik bersama bintil
    if BUMP_H > 0:
        C.drive(piv, "location", 2, root, "goose", f"var*{BUMP_H:.3f}")
    shaft_r = 0.022 if not FUR else 0.018
    shaft = tapered(f"{P}_HairShaft_{tag}", SHAFT * random.uniform(0.85, 1.1), shaft_r, shaft_r * 0.25, M_HAIR)
    shaft.parent = piv
    foll = tapered(f"{P}_Follicle_{tag}", FOLL, 0.055 if not FUR else 0.04, 0.075 if not FUR else 0.05, M_FOLL, down=True)
    foll.parent = piv
    root_in = tapered(f"{P}_HairRoot_{tag}", FOLL, shaft_r, shaft_r, M_HAIR, down=True)
    root_in.parent = piv
    bulb = C.prim("sphere", f"{P}_Bulb_{tag}", root_c, segments=16, ring_count=8,
                  radius=0.085 if not FUR else 0.06, location=(0, 0, 0))
    bulb.parent = piv
    bulb.location = (0, 0, -FOLL)
    bulb.scale = (1, 1, 1.25)
    C.assign(bulb, M_BULB)
    if not front or FUR and i % 3:
        continue
    # otot arrector pili: dari folikel (sisi sudut tumpul, bawah kemiringan bulu) ke epidermis
    # marker ikut folikel (posisi+rotasi); att hanya menyalin POSISI marker -> hook tidak memuntir otot
    mk = C.empty(f"{P}_MuscleMark_{tag}", root_c, loc=(0, 0, 0), parent=piv, size=0.03)
    mk.location = (0.06, 0.0, -FOLL * 0.62)
    bpy.context.view_layer.update()
    att = C.empty(f"{P}_MuscleAttach_{tag}", root_c, loc=mk.matrix_world.translation.copy(), size=0.05)
    cl = att.constraints.new("COPY_LOCATION")
    cl.target = mk
    anc = C.empty(f"{P}_MuscleAnchor_{tag}", root_c, loc=(x + (0.42 if not FUR else 0.3), y, -EPI - 0.03),
                  parent=root, size=0.05)
    C.prop(anc, "role", "anchor", "titik tempel otot di bawah epidermis")
    hook_tube(f"{P}_Muscle_{tag}", att, anc, 0.05 if not FUR else 0.035, M_MUSC)
    # saraf simpatik: dari bawah (lemak) naik ke perut otot
    bpy.context.view_layer.update()
    p_end = anc.matrix_world.translation.lerp(att.matrix_world.translation, 0.45)
    cu = bpy.data.curves.new(f"{P}_Nerve_{tag}", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.024
    cu.bevel_resolution = 3
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(2)
    pts = [Vector((x + 0.95, y + 0.02, -EPI - DERM - FAT * 0.6)),
           Vector((x + 0.65, y + 0.02, -EPI - DERM * 0.55)),
           p_end + Vector((0, 0.01, 0))]
    for bp, co in zip(sp.bezier_points, pts):
        bp.co = co
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    nv = bpy.data.objects.new(f"{P}_Nerve_{tag}", cu)
    root_c.objects.link(nv)
    nv.parent = root
    C.assign(nv, M_NERVE)

# ---------- lapisan udara (fur) ----------
if FUR:
    M_AIR = C.principled("MAT_Fur_AirWarm", (1.0, 0.42, 0.12), rough=0.9, emit=(1.0, 0.45, 0.15),
                         emit_strength=1.6, alpha=0.25)
    air = C.prim("cube", f"{P}_AirLayer", root_c, size=1.0, location=(0, D / 2, 0))
    air.scale = (W * 0.98, D * 0.98, 1)
    C.apply_scale(air)
    for v in air.data.vertices:  # alas di z=0, tinggi 1 (diskala oleh driver)
        v.co.z = 0.0 if v.co.z < 0 else 1.0
    air.parent = root
    air.location = (0, D / 2, 0.005)
    # tinggi mengikuti ujung bulu: rebah ~cos(70)*L, tegak ~cos(8)*L
    lo, hi = SHAFT * math.cos(math.radians(REST_TILT)) * 0.9, SHAFT * math.cos(math.radians(UP_TILT)) * 0.85
    C.drive(air, "scale", 2, root, "goose", f"{lo:.3f} + {hi - lo:.3f}*var")
    C.drive(M_AIR.node_tree.nodes["Principled BSDF"].inputs["Alpha"], "default_value", None, root, "air", "0.25*var")
    C.assign(air, M_AIR)

C.stats(root_c)
C.save(C.PROJECT / "assets" / f"{NAME}.blend")
