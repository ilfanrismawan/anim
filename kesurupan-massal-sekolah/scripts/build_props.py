"""Fase 2 props untuk kesurupan-massal-sekolah (Blender 5.2, Eevee).
Run: blender -b -P scripts/build_props.py
- assets/PROP_classroom_props.blend : satu collection per prop (PROP_desk_double, PROP_chair, PROP_pencil, PROP_book_closed,
  PROP_book_open, PROP_bag, PROP_paper, PROP_glass_water). Origin = dasar prop, +Y = depan (arah papan tulis), meter.
- assets/PROP_phone_generic.blend   : ponsel tanpa merek; layar emissive dengan UI kamera diegetik (bingkai + titik REC merah),
  kontrol PHONE_Root["rec_on"] 0/1 (titik REC berkedip saat 1). Tanpa teks/logo.
"""
import math
import sys
import pathlib

import bpy

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ks_common as C  # noqa: E402
import ks_mats as M  # noqa: E402

A = C.ASSETS
deg = math.radians


def box(name, coll, loc, dims, mat, parent=None, bev=0.0):
    o = C.prim("cube", name, coll, size=1, location=loc)
    o.scale = dims
    C.apply_scale(o)
    C.assign(o, mat)
    if bev:
        C.bevel(o, bev, 2)
    if parent:
        C.keep_parent(o, parent)
    return o


def root(coll, name, **props):
    r = C.empty(f"{name}_Root", coll, kind="ARROWS", size=0.3)
    for k, v in props.items():
        r[k] = v
    return r


def desk_double(top_c, mats):
    c = C.collection("PROP_desk_double", top_c)
    r = root(c, "DESK", width_m=1.2, depth_m=0.5, height_m=0.72, note="bangku kayu dua siswa, laci terbuka ke arah kursi (-Y)")
    box("DESK_Top", c, (0, 0, 0.71), (1.2, 0.5, 0.025), mats["wood"], r, 0.006)
    box("DESK_Shelf", c, (0, 0.02, 0.56), (1.12, 0.42, 0.015), mats["wood_dark"], r)
    box("DESK_Front", c, (0, 0.235, 0.47), (1.16, 0.018, 0.46), mats["wood"], r, 0.004)
    for sx in (-1, 1):
        box(f"DESK_Side.{'L' if sx < 0 else 'R'}", c, (sx * 0.585, 0.02, 0.47), (0.02, 0.44, 0.46), mats["wood"], r, 0.004)
        for sy in (-1, 1):
            box(f"DESK_Leg.{sx}{sy}", c, (sx * 0.57, sy * 0.21, 0.12), (0.035, 0.035, 0.24), mats["metal"], r)
    for side, x in (("L", -0.3), ("R", 0.3)):
        C.empty(f"ANCHOR_DeskTop.{side}", c, loc=(x, -0.05, 0.725), parent=r, size=0.08)
    return c


def chair(top_c, mats):
    c = C.collection("PROP_chair", top_c)
    r = root(c, "CHAIR", seat_h_m=0.43, note="kursi kayu satu siswa, sandaran di -Y")
    box("CHAIR_Seat", c, (0, 0, 0.43), (0.4, 0.38, 0.025), mats["wood"], r, 0.005)
    box("CHAIR_Back", c, (0, -0.18, 0.72), (0.38, 0.02, 0.22), mats["wood"], r, 0.005)
    for sx in (-1, 1):
        for sy in (-1, 1):
            h = 0.84 if sy < 0 else 0.42
            box(f"CHAIR_Leg.{sx}{sy}", c, (sx * 0.17, sy * 0.16, h / 2), (0.028, 0.028, h), mats["metal"], r)
    C.empty("ANCHOR_Seat", c, loc=(0, 0.02, 0.445), parent=r, size=0.08)
    return c


def pencil(top_c, mats):
    c = C.collection("PROP_pencil", top_c)
    r = root(c, "PENCIL", length_m=0.17, note="lying along +X; rolls about X")
    b = C.prim("cyl", "PENCIL_Body", c, vertices=6, radius=0.0038, depth=0.15, location=(0, 0, 0.0038), rotation=(0, deg(90), 0), smooth=False)
    C.assign(b, mats["yellow"]); C.keep_parent(b, r)
    t = C.prim("cone", "PENCIL_Tip", c, vertices=6, radius1=0.0038, radius2=0.0006, depth=0.02, location=(0.085, 0, 0.0038), rotation=(0, deg(90), 0))
    C.assign(t, mats["wood_raw"]); C.keep_parent(t, r)
    e = C.prim("cyl", "PENCIL_Eraser", c, vertices=12, radius=0.0039, depth=0.012, location=(-0.081, 0, 0.0038), rotation=(0, deg(90), 0))
    C.assign(e, mats["pink"]); C.keep_parent(e, r)
    return c


def book(top_c, mats, opened):
    name = "PROP_book_open" if opened else "PROP_book_closed"
    c = C.collection(name, top_c)
    r = root(c, "BOOKO" if opened else "BOOKC", size="A5 buku tulis")
    if opened:
        for sx, rot in ((-1, 4), (1, -4)):
            p = box(f"BOOKO_Page.{sx}", c, (sx * 0.075, 0, 0.004), (0.148, 0.21, 0.006), mats["paper"], r, 0.002)
            p.rotation_euler.y = deg(rot)
            # garis buku tulis lewat material bergaris
            C.assign(p, mats["lined"])
        box("BOOKO_Cover", c, (0, 0, 0.001), (0.31, 0.215, 0.002), mats["cover_blue"], r)
    else:
        box("BOOKC_Pages", c, (0, 0, 0.006), (0.146, 0.206, 0.01), mats["paper"], r)
        box("BOOKC_Cover", c, (0, 0, 0.006), (0.15, 0.21, 0.012), mats["cover_blue"], r, 0.001).scale = (1, 1, 1)
    return c


def bag(top_c, mats):
    c = C.collection("PROP_bag", top_c)
    r = root(c, "BAG", note="ransel, digantung di sandaran kursi atau di lantai")
    b = box("BAG_Body", c, (0, 0, 0.2), (0.28, 0.14, 0.38), mats["bag"], r, 0.04)
    C.subsurf(b, 1)
    box("BAG_Pocket", c, (0, -0.08, 0.13), (0.22, 0.05, 0.16), mats["bag_dark"], r, 0.02)
    for sx in (-1, 1):
        s = box(f"BAG_Strap.{sx}", c, (sx * 0.08, 0.08, 0.22), (0.04, 0.02, 0.32), mats["bag_dark"], r, 0.005)
    return c


def paper(top_c, mats):
    c = C.collection("PROP_paper", top_c)
    r = root(c, "PAPER", note="selembar kertas folio bergaris; bengkok sedikit untuk S04 (melayang)")
    p = C.prim("plane", "PAPER_Sheet", c, size=1, location=(0, 0, 0.001))
    p.scale = (0.215, 0.33, 1); C.apply_scale(p)
    C.subdivide_long_edges(p, "y", 6)
    bend = p.modifiers.new("Bend", "SIMPLE_DEFORM"); bend.deform_method = "BEND"; bend.deform_axis = "X"; bend.angle = deg(18)
    C.assign(p, mats["lined"]); C.keep_parent(p, r)
    return c


def glass_water(top_c, mats):
    c = C.collection("PROP_glass_water", top_c)
    r = root(c, "GLASS", height_m=0.11, note="gelas bening berisi air (UKS, S17)")
    g = C.prim("cyl", "GLASS_Shell", c, vertices=32, radius=0.036, depth=0.11, location=(0, 0, 0.055))
    sol = g.modifiers.new("Solid", "SOLIDIFY"); sol.thickness = 0.003
    C.assign(g, mats["glass"]); C.keep_parent(g, r)
    # buka tutup atas
    import bmesh
    bm = bmesh.new(); bm.from_mesh(g.data)
    top = [f for f in bm.faces if f.normal.z > 0.9]
    bmesh.ops.delete(bm, geom=top, context="FACES"); bm.to_mesh(g.data); bm.free()
    w = C.prim("cyl", "GLASS_Water", c, vertices=32, radius=0.033, depth=0.075, location=(0, 0, 0.042))
    C.assign(w, mats["water"]); C.keep_parent(w, r)
    return c


def phone():
    C.reset()
    c = C.collection("PROP_phone_generic")
    r = C.empty("PHONE_Root", c, kind="ARROWS", size=0.1)
    C.prop(r, "rec_on", 1.0, "1 = titik REC merah berkedip (S18)", 0.0, 1.0)
    r["note"] = "ponsel generik tanpa merek/logo; layar menghadap -Y (ke pemegang), kamera belakang +Y. Tinggi 0.16 m"
    body = box("PHONE_Body", c, (0, 0, 0), (0.075, 0.009, 0.158), C.principled("MAT_Phone_Body", (0.06, 0.065, 0.075), 0.35, 0.6), r, 0.006)
    # layar: emisi = feed kamera (abu-abu biru lembut) + bingkai UI + titik REC
    m = bpy.data.materials.new("MAT_Phone_Screen"); m.use_nodes = True
    nt, L = m.node_tree, m.node_tree.links
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 1.6
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["UV"], sep.inputs[0])
    # feed: gradien vertikal (silau jendela kelas) -> warna dasar
    feed = C.ramp(nt, [(0.0, (0.18, 0.2, 0.24)), (0.6, (0.42, 0.45, 0.5)), (1.0, (0.75, 0.78, 0.8))])
    L.new(sep.outputs["Y"], feed.inputs["Fac"])
    # titik REC: jarak UV ke (0.15, 0.93) < 0.035
    vec = nt.nodes.new("ShaderNodeVectorMath"); vec.operation = "DISTANCE"; vec.inputs[1].default_value = (0.16, 0.94, 0)
    L.new(tc.outputs["UV"], vec.inputs[0])
    lt = nt.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = 0.035
    L.new(vec.outputs["Value"], lt.inputs[0])
    blink = nt.nodes.new("ShaderNodeValue"); blink.name = "REC_Blink"
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    L.new(lt.outputs[0], mul.inputs[0]); L.new(blink.outputs[0], mul.inputs[1])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.inputs["B"].default_value = (1.0, 0.05, 0.03, 1)
    L.new(mul.outputs[0], mix.inputs["Factor"]); L.new(feed.outputs["Color"], mix.inputs["A"])
    # bingkai UI tipis (rule of thirds) sebagai garis putih samar, bukan teks
    L.new(mix.outputs["Result"], em.inputs["Color"]); L.new(em.outputs[0], out.inputs["Surface"])
    fc = blink.outputs[0].driver_add("default_value"); d = fc.driver; d.type = "SCRIPTED"
    v = d.variables.new(); v.name = "rec"; v.targets[0].id = r; v.targets[0].data_path = '["rec_on"]'
    d.expression = "rec * (1 if (frame // 15) % 2 == 0 else 0)"
    scr = C.prim("plane", "PHONE_Screen", c, size=1, location=(0, -0.0047, 0), rotation=(deg(90), 0, 0))
    scr.scale = (0.069, 0.152, 1); C.apply_scale(scr)
    scr.data.uv_layers.new(name="UV")
    C.assign(scr, m); C.keep_parent(scr, r)
    lens = C.prim("cyl", "PHONE_Lens", c, vertices=24, radius=0.007, depth=0.003, location=(-0.022, 0.0055, 0.06), rotation=(deg(90), 0, 0))
    C.assign(lens, C.principled("MAT_Phone_Lens", (0.01, 0.01, 0.015), 0.1, 0.2)); C.keep_parent(lens, r)
    C.empty("ANCHOR_Grip", c, loc=(0, 0, -0.03), parent=r, size=0.03)
    C.stats(c)
    C.save(A / "PROP_phone_generic.blend")


def lined_paper(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt, L = m.node_tree, m.node_tree.links
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "Y"
    wv.inputs["Scale"].default_value = 40.0; wv.inputs["Distortion"].default_value = 0.0
    L.new(tc.outputs["Object"], wv.inputs["Vector"])
    r = C.ramp(nt, [(0.0, (0.55, 0.65, 0.85)), (0.08, (0.95, 0.95, 0.92)), (1.0, (0.95, 0.95, 0.92))])
    L.new(wv.outputs["Fac"], r.inputs["Fac"]); L.new(r.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.9
    m.diffuse_color = (0.95, 0.95, 0.92, 1)
    return m


def main():
    C.reset()
    mats = {
        "wood": M.wood_grain("MAT_Desk_Wood", (0.42, 0.24, 0.12), 0.55),
        "wood_dark": M.wood_grain("MAT_Desk_WoodDark", (0.28, 0.16, 0.08), 0.6),
        "wood_raw": C.principled("MAT_Pencil_Wood", (0.8, 0.6, 0.4), 0.7),
        "metal": C.principled("MAT_Desk_Metal", (0.15, 0.17, 0.2), 0.45, 0.8),
        "yellow": C.principled("MAT_Pencil_Yellow", (0.95, 0.7, 0.05), 0.5),
        "pink": C.principled("MAT_Pencil_Eraser", (0.9, 0.45, 0.5), 0.8),
        "paper": C.principled("MAT_Paper", (0.95, 0.95, 0.92), 0.9),
        "lined": lined_paper("MAT_Paper_Lined"),
        "cover_blue": C.principled("MAT_Book_Cover", (0.1, 0.25, 0.55), 0.6),
        "bag": C.principled("MAT_Bag", (0.12, 0.2, 0.35), 0.8),
        "bag_dark": C.principled("MAT_Bag_Dark", (0.05, 0.06, 0.08), 0.8),
        "glass": C.principled("MAT_Glass", (0.95, 0.97, 1.0), 0.02, transmission=1.0, ior=1.45),
        "water": C.principled("MAT_Water", (0.85, 0.93, 1.0), 0.02, transmission=1.0, ior=1.33),
    }
    top = C.collection("PROP_classroom_props")
    for i, fn in enumerate([desk_double, chair, pencil, lambda t, m: book(t, m, False), lambda t, m: book(t, m, True),
                            bag, paper, glass_water]):
        c = fn(top, mats)
        # sebar di viewport supaya preview terbaca (posisi tidak berpengaruh pada instance: origin = Root)
        for o in c.objects:
            if o.parent is None:
                o.location.x += (i % 4) * 1.6
                o.location.y += (i // 4) * 1.2
        c.instance_offset = (c.objects[0].location.x, c.objects[0].location.y, 0)
        C.stats(c)
    C.save(A / "PROP_classroom_props.blend")
    phone()


main()
