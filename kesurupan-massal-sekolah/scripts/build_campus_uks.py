"""Fase 2: SET_school_campus_mini (S05) + SET_uks_room (S17). Blender 5.2, Eevee.
Run: blender -b -P scripts/build_campus_uks.py
- SET_school_campus_mini.blend : kampus SMP skala 1:1 (bukan maket kecil): kelas utama = INSTANCE collection SET_classroom_smp
  di origin (atapnya bisa disembunyikan di shot), plus 2 deret kelas lain (kotak beratap), koridor beratap, lapangan upacara,
  tiang bendera, pagar, pohon (instance PROP_bush/PROP_banana_tree dari kelong-wewe-folklore, sumber hanya dibaca).
  Skala 1:1 dipilih supaya crane-up S05 kontinu tanpa trik ganti skala (scale_transition_strategy diperbarui di catatan).
- SET_uks_room.blend : ruang UKS 3.6 x 4 m, ranjang + tirai pembatas, meja, galon, lemari obat, jendela terang. +Y = dinding jendela.
  Anchor: ANCHOR_UKS_BedSit (siswa duduk di tepi ranjang), ANCHOR_UKS_TeacherStand.
"""
import math
import random
import sys
import pathlib

import bmesh
import bpy

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ks_common as C  # noqa: E402
import ks_mats as M  # noqa: E402

A = C.ASSETS
KW = C.PROJECT.parent / "kelong-wewe-folklore" / "assets"
deg = math.radians
rng = random.Random(11)


def box(name, coll, loc, dims, mat, parent=None, bev=0.0, rz=0.0):
    o = C.prim("cube", name, coll, size=1, location=loc)
    o.scale = dims
    C.apply_scale(o)
    o.rotation_euler.z = rz
    C.assign(o, mat)
    if bev:
        C.bevel(o, bev, 2)
    if parent:
        C.keep_parent(o, parent)
    return o


def inst_from(blend, coll_name, name, coll, loc, rz=0.0, s=1.0, parent=None):
    src = bpy.data.collections.get(coll_name)
    if src is None:
        with bpy.data.libraries.load(str(blend), link=False) as (df, dt):
            dt.collections = [coll_name]
        src = bpy.data.collections[coll_name]
    e = bpy.data.objects.new(name, None)
    e.instance_type = "COLLECTION"; e.instance_collection = src
    e.location = loc; e.rotation_euler = (0, 0, rz); e.scale = (s,) * 3
    coll.objects.link(e)
    if parent:
        C.keep_parent(e, parent)
    return e


def gable(name, coll, loc, hw, hd, rh, mat, parent):
    bm = bmesh.new()
    v = [bm.verts.new(p) for p in [(-hw, -hd, 0), (hw, -hd, 0), (hw, hd, 0), (-hw, hd, 0), (-hw, 0, rh), (hw, 0, rh)]]
    for f in [(0, 3, 4), (1, 5, 2), (0, 4, 5, 1), (3, 2, 5, 4)]:
        bm.faces.new([v[i] for i in f])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); coll.objects.link(o); o.location = loc
    C.assign(o, mat); o.modifiers.new("Solid", "SOLIDIFY").thickness = 0.08
    C.keep_parent(o, parent)
    return o


def classroom_block(i, coll, x, y, rz, mats, R):
    """Kelas lain: kotak dinding dua warna + jendela gelap + atap pelana (ridge sejajar X)."""
    box(f"CAM_Block{i}_Body", coll, (x, y, 1.6), (7.8, 9.3, 3.2), mats["wall"], R, rz=rz)
    for k in range(3):
        box(f"CAM_Block{i}_Win.{k}", coll, (x + (k - 1) * 2.4, y - 4.66, 1.7), (1.5, 0.04, 1.4), mats["glass_dark"], R)
    box(f"CAM_Block{i}_Door", coll, (x + 3.2, y - 4.66, 1.05), (0.9, 0.04, 2.1), mats["door"], R)
    gable(f"CAM_Block{i}_Roof", coll, (x, y, 3.25), 4.4, 5.2, 1.5, mats["roof"], R)


def campus():
    C.reset()
    top = C.collection("SET_school_campus_mini")
    cs = C.collection("CAM_Structure", top); cg = C.collection("CAM_Ground", top); cv = C.collection("CAM_Vegetation", top)
    R = C.empty("CAM_Root", top, kind="ARROWS", size=2.0)
    R["note"] = "Kampus SMP fiktif skala 1:1. Kelas utama (instance SET_classroom_smp) di origin, menghadap +Y."
    mats = {
        "wall": M.painted_wall("MAT_Cam_Wall", (0.88, 0.84, 0.72), (0.36, 0.55, 0.45), split_z=1.0),
        "roof": C.principled("MAT_Cam_Roof", (0.5, 0.22, 0.13), 0.8),
        "glass_dark": C.principled("MAT_Cam_GlassDark", (0.12, 0.16, 0.2), 0.1),
        "door": M.wood_grain("MAT_Cam_Door", (0.38, 0.22, 0.1), 0.55),
        "grass": C.principled("MAT_Cam_Grass", (0.2, 0.42, 0.14), 0.95),
        "court": C.principled("MAT_Cam_Court", (0.55, 0.55, 0.53), 0.85),
        "line": C.principled("MAT_Cam_Line", (0.95, 0.95, 0.92), 0.8),
        "path": C.principled("MAT_Cam_Path", (0.68, 0.66, 0.62), 0.9),
        "fence": C.principled("MAT_Cam_Fence", (0.2, 0.32, 0.25), 0.6, 0.4),
        "pole": C.principled("MAT_Cam_Pole", (0.75, 0.76, 0.78), 0.3, 0.9),
        "red": C.principled("MAT_Cam_Red", (0.75, 0.05, 0.05), 0.8),
        "white": C.principled("MAT_Cam_White", (0.95, 0.95, 0.95), 0.8),
        "pillar": C.principled("MAT_Cam_Pillar", (0.9, 0.88, 0.82), 0.8),
    }
    box("CAM_Ground", cg, (0, 0, -0.12), (80, 80, 0.2), mats["grass"], R)
    # kelas utama + 2 kelas tetangga dalam satu deret (sumbu X), deret seberang di +Y, koridor depan tiap deret
    inst_from(A / "SET_classroom_smp.blend", "SET_classroom_smp", "CAM_MainClassroom", cs, (0, 0, 0), 0.0, 1.0, R)
    for i, x in enumerate((-8.2, 8.2)):
        classroom_block(i, cs, x, 0, 0, mats, R)
    for i, x in enumerate((-8.2, 0, 8.2)):
        b = classroom_block(10 + i, cs, x, 26, 0, mats, R)
    for yy, nm in ((-5.6, "A"), (20.4, "B")):
        box(f"CAM_Corridor{nm}_Floor", cg, (0, yy, 0.0), (26, 2.2, 0.12), mats["path"], R)
        box(f"CAM_Corridor{nm}_Roof", cs, (0, yy, 3.1), (26, 2.6, 0.08), mats["roof"], R)
        for k in range(9):
            box(f"CAM_Corridor{nm}_Pillar.{k}", cs, (-12 + k * 3, yy - 1.0, 1.55), (0.18, 0.18, 3.1), mats["pillar"], R)
    # lapangan upacara di antara dua deret
    box("CAM_Court", cg, (0, 13, -0.01), (22, 11, 0.04), mats["court"], R)
    for k, (sx, sy) in enumerate(((20, 0.08), (20, 0.08), (0.08, 9), (0.08, 9))):
        off = [(0, 4.5), (0, -4.5), (-10, 0), (10, 0)][k]
        box(f"CAM_CourtLine.{k}", cg, (off[0], 13 + off[1], 0.015), (sx, sy, 0.01), mats["line"], R)
    box("CAM_FlagBase", cs, (0, 17.6, 0.15), (1.6, 1.6, 0.3), mats["pillar"], R)
    p = C.prim("cyl", "CAM_FlagPole", cs, vertices=16, radius=0.05, depth=8.0, location=(0, 17.6, 4.3)); C.assign(p, mats["pole"]); C.keep_parent(p, R)
    box("CAM_Flag_Red", cs, (0.62, 17.6, 7.9), (1.2, 0.02, 0.4), mats["red"], R)
    box("CAM_Flag_White", cs, (0.62, 17.6, 7.5), (1.2, 0.02, 0.4), mats["white"], R)
    # pagar keliling
    for k, (loc, dims) in enumerate((((0, -9.5, 0.7), (34, 0.08, 1.4)), ((0, 34, 0.7), (34, 0.08, 1.4)),
                                     ((-17, 12.25, 0.7), (0.08, 43.5, 1.4)), ((17, 12.25, 0.7), (0.08, 43.5, 1.4)))):
        box(f"CAM_Fence.{k}", cs, loc, dims, mats["fence"], R)
    # vegetasi (instance aset kelong, hanya dibaca)
    for k in range(14):
        x = rng.choice((-1, 1)) * rng.uniform(13, 16); y = rng.uniform(-8, 32)
        if rng.random() < 0.5:
            inst_from(KW / "PROP_bush.blend", "PROP_bush", f"CAM_Bush.{k}", cv, (x, y, 0), rng.uniform(0, 6.28), rng.uniform(0.9, 1.4), R)
        else:
            inst_from(KW / "PROP_banana_tree.blend", "PROP_banana_tree", f"CAM_Banana.{k}", cv, (x, y, 0), rng.uniform(0, 6.28), rng.uniform(0.8, 1.1), R)
    sun = bpy.data.objects.new("LGT_CamSun", bpy.data.lights.new("LGT_CamSun", "SUN")); top.objects.link(sun)
    sun.data.energy = 4.0; sun.data.color = (1.0, 0.92, 0.8); sun.rotation_euler = (deg(40), deg(8), deg(-60))
    w = bpy.data.worlds.new("WRL_Campus"); bpy.context.scene.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.7, 0.9, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.8
    C.empty("ANCHOR_CAM_MainClassroom_Roof", top, loc=(0, 0, 3.3), parent=R, size=0.5)
    C.stats(top)
    C.save(A / "SET_school_campus_mini.blend")


def uks():
    C.reset()
    top = C.collection("SET_uks_room")
    R = C.empty("UKS_Root", top, kind="ARROWS", size=1.0)
    R["note"] = "Ruang UKS fiktif, terang dan tenang (S17). Jendela di +Y."
    mats = {
        "wall": M.painted_wall("MAT_Uks_Wall", (0.92, 0.95, 0.93), (0.7, 0.85, 0.8), split_z=1.0),
        "floor": C.principled("MAT_Uks_Floor", (0.85, 0.85, 0.83), 0.3),
        "bed": C.principled("MAT_Uks_BedFrame", (0.85, 0.87, 0.9), 0.35, 0.6),
        "sheet": C.principled("MAT_Uks_Sheet", (0.95, 0.96, 0.98), 0.9),
        "pillow": C.principled("MAT_Uks_Pillow", (0.85, 0.92, 0.98), 0.9),
        "curtain": C.principled("MAT_Uks_Curtain", (0.7, 0.88, 0.85), 0.9),
        "wood": M.wood_grain("MAT_Uks_Wood", (0.55, 0.38, 0.22), 0.55),
        "galon": C.principled("MAT_Uks_Galon", (0.6, 0.8, 0.95), 0.05, transmission=0.8),
        "cab": C.principled("MAT_Uks_Cabinet", (0.92, 0.92, 0.92), 0.4),
        "glass": C.principled("MAT_Uks_Glass", (0.85, 0.9, 0.95), 0.03, transmission=0.9, alpha=0.3),
        "outside": C.principled("MAT_Uks_Outside", (0.8, 0.9, 0.8), 1.0, emit=(0.85, 0.95, 0.85), emit_strength=2.2),
        "cross": C.principled("MAT_Uks_Cross", (0.85, 0.1, 0.1), 0.6),
    }
    W, D, H = 1.8, 2.0, 3.0
    box("UKS_Floor", top, (0, 0, -0.05), (2 * W + 0.3, 2 * D + 0.3, 0.1), mats["floor"], R)
    box("UKS_WallBack", top, (0, -D - 0.075, H / 2), (2 * W + 0.3, 0.15, H), mats["wall"], R)
    box("UKS_WallL", top, (-W - 0.075, 0, H / 2), (0.15, 2 * D + 0.3, H), mats["wall"], R)
    box("UKS_WallR", top, (W + 0.075, 0, H / 2), (0.15, 2 * D + 0.3, H), mats["wall"], R)
    # dinding jendela (+Y) dengan bukaan 2.0 x 1.4
    for k, (x, w) in enumerate(((-1.4, 1.0), (1.4, 1.0))):
        box(f"UKS_WallF_Pier.{k}", top, (x, D + 0.075, H / 2), (w + 0.3, 0.15, H), mats["wall"], R)
    box("UKS_WallF_Low", top, (0, D + 0.075, 0.45), (1.8, 0.15, 0.9), mats["wall"], R)
    box("UKS_WallF_High", top, (0, D + 0.075, 2.65), (1.8, 0.15, 0.7), mats["wall"], R)
    g = box("UKS_Window_Glass", top, (0, D + 0.075, 1.6), (1.8, 0.01, 1.4), mats["glass"], R); g.visible_shadow = False
    o = C.prim("plane", "UKS_Outside", top, size=1, location=(0, D + 2.5, 1.6), rotation=(deg(90), 0, 0)); o.scale = (8, 5, 1)
    C.assign(o, mats["outside"]); C.keep_parent(o, R); o.visible_shadow = False
    box("UKS_Ceiling", top, (0, 0, H + 0.03), (2 * W + 0.3, 2 * D + 0.3, 0.06), mats["sheet"], R)
    # ranjang di sisi kiri, kepala ranjang ke dinding belakang
    box("UKS_Bed_Frame", top, (-1.05, -0.6, 0.42), (0.95, 1.95, 0.08), mats["bed"], R, 0.01)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"UKS_Bed_Leg.{sx}{sy}", top, (-1.05 + sx * 0.42, -0.6 + sy * 0.92, 0.2), (0.04, 0.04, 0.4), mats["bed"], R)
    box("UKS_Bed_Head", top, (-1.05, -1.6, 0.7), (0.95, 0.04, 0.6), mats["bed"], R, 0.01)
    m = box("UKS_Bed_Mattress", top, (-1.05, -0.6, 0.53), (0.9, 1.9, 0.14), mats["sheet"], R, 0.04)
    p = box("UKS_Bed_Pillow", top, (-1.05, -1.35, 0.64), (0.6, 0.32, 0.1), mats["pillow"], R, 0.04); C.subsurf(p, 1)
    # tirai pembatas (rel + kain) di sisi kanan ranjang
    box("UKS_CurtainRail", top, (-0.5, -0.6, 2.4), (0.03, 2.2, 0.03), mats["bed"], R)
    bm = bmesh.new(); nx, nz = 18, 6
    vs = [[bm.verts.new((0.06 * math.sin(i * 1.4), (i / nx - 0.5) * 1.6, -j / nz * 2.0)) for j in range(nz + 1)] for i in range(nx + 1)]
    for i in range(nx):
        for j in range(nz):
            bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
    me = bpy.data.meshes.new("UKS_Curtain"); bm.to_mesh(me); bm.free()
    cu = bpy.data.objects.new("UKS_Curtain", me); top.objects.link(cu); cu.location = (-0.5, -0.9, 2.38)
    C.set_smooth(cu); C.assign(cu, mats["curtain"]); cu.modifiers.new("Solid", "SOLIDIFY").thickness = 0.005; C.keep_parent(cu, R)
    # meja + galon + lemari obat (tanda palang merah sederhana, tanpa teks)
    box("UKS_Table", top, (1.2, 0.9, 0.74), (0.9, 0.55, 0.04), mats["wood"], R, 0.005)
    for sx in (-1, 1):
        box(f"UKS_Table_Leg.{sx}", top, (1.2 + sx * 0.4, 0.9, 0.37), (0.04, 0.5, 0.74), mats["wood"], R)
    gal = C.prim("cyl", "UKS_Galon", top, vertices=24, radius=0.14, depth=0.42, location=(1.45, 0.9, 0.97)); C.assign(gal, mats["galon"]); C.keep_parent(gal, R)
    box("UKS_MedCabinet", top, (1.2, -D + 0.18, 1.5), (0.8, 0.3, 0.9), mats["cab"], R, 0.01)
    box("UKS_Cross_V", top, (1.2, -D + 0.335, 1.6), (0.06, 0.005, 0.22), mats["cross"], R)
    box("UKS_Cross_H", top, (1.2, -D + 0.335, 1.6), (0.22, 0.005, 0.06), mats["cross"], R)
    inst_from(A / "PROP_classroom_props.blend", "PROP_chair", "UKS_Chair", top, (0.3, -0.2, 0), deg(100), 1.0, R)
    inst_from(A / "PROP_classroom_props.blend", "PROP_glass_water", "UKS_GlassOnTable", top, (0.95, 0.85, 0.76), 0.0, 1.0, R)
    C.empty("ANCHOR_UKS_BedSit", top, loc=(-0.65, -0.3, 0.6), parent=R, size=0.15)["note"] = "siswa duduk di tepi ranjang menghadap +X"
    C.empty("ANCHOR_UKS_TeacherStand", top, loc=(0.05, -0.25, 0.0), parent=R, size=0.15)["note"] = "guru berdiri/jongkok menghadap -X"
    sun = bpy.data.objects.new("LGT_UksSun", bpy.data.lights.new("LGT_UksSun", "SUN")); top.objects.link(sun)
    sun.data.energy = 5.0; sun.data.color = (1.0, 0.95, 0.85)
    from mathutils import Vector
    sun.rotation_euler = Vector((-0.35, -0.75, -0.55)).normalized().to_track_quat("-Z", "Y").to_euler()
    a = bpy.data.lights.new("LGT_UksCeil", "AREA"); a.size = 1.2; a.energy = 120; a.color = (0.95, 1.0, 1.0)
    ao = bpy.data.objects.new("LGT_UksCeil", a); top.objects.link(ao); ao.location = (0, 0, H - 0.05)
    w = bpy.data.worlds.new("WRL_Uks"); bpy.context.scene.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.8, 0.88, 0.9, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.4
    C.stats(top)
    C.save(A / "SET_uks_room.blend")


campus()
uks()
