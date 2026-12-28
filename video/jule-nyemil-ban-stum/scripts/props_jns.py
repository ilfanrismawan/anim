"""Prop prosedural jule-nyemil-ban-stum (dibuat langsung di scene, gaya clay, tanpa subsurf berat).
Semua bentuk generik: armor merah-emas (bukan desain film), kadal raksasa hijau lucu (bukan desain film),
biksu angin generik berjubah biru (bukan tokoh kartun tertentu)."""
import math
import random

import bpy
from mathutils import Vector as V

import extra_props as XP
from extra_props import clay, sph, cyl, box, tor, empty, newcol

R = math.radians
TAU = 2 * math.pi


# ---------------------------------------------------------------- aset luar
def append_col(path, cols, scene=None):
    with bpy.data.libraries.load(str(path), link=False) as (src, dst):
        dst.collections = [c for c in cols if c in src.collections]
    sc = (scene or bpy.context.scene).collection
    for c in dst.collections:
        sc.children.link(c)
    return dst.collections


BANSTUM = r"D:\Anim\video\kalo-maneh-hamil-ban-stum\assets\ban_stum\PROP_BanStum.blend"
WOWO = r"D:\Anim\video\ketika-maneh-jadi-mie-ayam\assets\pak_wowo\CHR_PakWowo.blend"
PENDUKUNG = r"D:\Anim\video\jule-ngecas-pusar\assets\chr_pendukung\CHR_Pendukung.blend"


def banstum():
    append_col(BANSTUM, ["PROP_BanStum"])
    return bpy.data.objects["BANSTUM_Root"]


def snack_wheel(side=None):
    """Roda belakang ban stum dicopot: salinan roda jadi camilan (dengan bekas gigitan), roda asli disembunyikan.
    side None = roda yang paling dekat ke kamera depan (y terkecil)."""
    bpy.context.view_layer.update()
    if side is None:
        side = min(("1", "-1"), key=lambda s: bpy.data.objects[f"BANSTUM_RodaPivot_{s}"].matrix_world.translation.y)
    piv = bpy.data.objects[f"BANSTUM_RodaPivot_{side}"]
    pts = [o.matrix_world @ V(v) for o in [piv, *piv.children_recursive] if o.type == "MESH" for v in o.bound_box]
    ctr = sum(pts, V()) / len(pts)
    col = newcol("PROP_RodaCamilan")
    root = empty("RodaCamilan", ctr, col)
    for o in [piv, *piv.children_recursive]:
        if o.type != "MESH":
            continue
        n = o.copy()
        n.data = o.data.copy()
        n.animation_data_clear()
        for c in list(n.constraints):
            n.constraints.remove(c)
        col.objects.link(n)
        n.parent = None
        n.matrix_world = o.matrix_world.copy()
        mw = n.matrix_world.copy()
        n.parent = root
        n.matrix_world = mw
        o.hide_render = o.hide_viewport = True
    # gigitan: 3 bola pemotong di tepi atas
    bm = clay("Gigit_Cutter", (255, 0, 0))
    bpy.context.view_layer.update()
    rad = max(max(p.z for p in pts) - ctr.z, .05)
    cut = []
    for k in range(3):
        c = sph(f"GigitCut_{k}", ctr + V(((k - 1) * .5 * rad, 0, rad * (.95 + .08 * (k % 2)))), (.35 * rad, 2 * rad, .35 * rad), bm, col, root, 16)
        c.hide_render = c.hide_viewport = True
        cut.append(c)
    for o in root.children:
        if o.type == "MESH" and not o.name.startswith("GigitCut"):
            for c in cut:
                b = o.modifiers.new("Gigit", "BOOLEAN")
                b.object, b.operation, b.solver = c, "DIFFERENCE", "EXACT"
    return root


def wowo():
    append_col(WOWO, ["CHR_PakWowo"])
    return bpy.data.objects["WOWO_Root"]


def pendukung(cols=("CHR_ibu", "CHR_bapak")):
    return append_col(PENDUKUNG, list(cols))


# ---------------------------------------------------------------- HP
def hp(name="HP", col=None, img=("hp_feed_0.png",)):
    import scene_lib as SL
    col = col or newcol("PROP_HPJule")
    root = empty(name, (0, 0, 0), col)
    body = box(name + "_Body", (0, 0, 0), (.075, .010, .155), clay("HP_Body", (30, 30, 36), .35), col, root, .006)
    scr = SL.tex_plane(name + "_Layar", img[0], .068, .146, (0, -.0056, 0), (R(90), 0, 0), emit=2.2, col=col, parent=root)
    return root, scr


# ---------------------------------------------------------------- armor merah-emas
def armor(P="JULE"):
    """Keping armor menempel di pivot tubuh Jule. Kembalikan list (obj, pivot) supaya bisa dianimasikan terbang masuk."""
    col = newcol("FX_Armor")
    red = clay("Armor_Merah", (200, 28, 36), .28, metal=.6, coat=.6)
    gold = clay("Armor_Emas", (240, 182, 52), .25, metal=.8, coat=.5)
    core = clay("Armor_Inti", (150, 235, 255), .2, emit=9.)
    bpy.context.view_layer.update()
    W = lambda n: bpy.data.objects[f"{P}_{n}"].matrix_world.translation.copy()
    head = W("Head") + V((0, 0, .21))
    spine = W("Spine")
    out = []

    def put(o, piv):
        mw = o.matrix_world.copy()
        o.parent = bpy.data.objects[f"{P}_{piv}"]
        o.matrix_world = mw
        out.append(o)

    ch = sph("Armor_Dada", spine + V((0, -.06, .22)), (.2, .12, .17), red, col)
    put(ch, "Spine")
    put(cyl("Armor_Inti", spine + V((0, -.185, .24)), .045, .03, core, col, (R(90), 0, 0)), "Spine")
    put(tor("Armor_IntiRing", spine + V((0, -.19, .24)), .055, .012, gold, col, (R(90), 0, 0)), "Spine")
    for s, side in ((1, "L"), (-1, "R")):
        sh = W(f"Shoulder_{side}")
        put(sph(f"Armor_Bahu_{side}", sh + V((s * .03, 0, .02)), (.09, .09, .07), red, col), f"Shoulder_{side}")
        el = W(f"Elbow_{side}")
        put(cyl(f"Armor_Lengan_{side}", el + V((0, 0, -.11)), .055, .17, gold, col), f"Elbow_{side}")
        kn = W(f"Knee_{side}")
        put(cyl(f"Armor_Sepatu_{side}", V((kn.x, kn.y - .02, .08)), .075, .16, red, col), f"Knee_{side}")
    # helm: cangkang merah + topeng emas yang turun
    put(sph("Armor_Helm", head + V((0, .01, .02)), (.215, .21, .22), red, col), "Head")
    mask = sph("Armor_Topeng", head + V((0, -.12, -.01)), (.17, .1, .16), gold, col)
    put(mask, "Head")
    eye = clay("Armor_Mata", (180, 240, 255), .2, emit=12.)
    for s in (1, -1):
        put(box(f"Armor_MataSlit_{'L' if s > 0 else 'R'}", head + V((s * .065, -.215, .03)), (.06, .01, .016), eye, col, bev=.004), "Head")
    # api pendorong di bawah sepatu
    fire = clay("Armor_Api", (255, 190, 90), .5, emit=14.)
    flames = []
    for side in ("L", "R"):
        kn = W(f"Knee_{side}")
        f = bpy.data.objects.new(f"Armor_Api_{side}", None)
        col.objects.link(f)
        f.location = V((kn.x, kn.y - .02, 0))
        c = XP.sph(f"Armor_ApiBola_{side}", V((kn.x, kn.y - .02, -.08)), (.05, .05, .13), fire, col, f, 16)
        put(f, f"Knee_{side}")
        flames.append(f)
    return col, out, mask, flames


# ---------------------------------------------------------------- jam dinding analog
def jam(loc=(0, 0, 0), s=1., col=None):
    col = col or newcol("PROP_Jam")
    root = empty("Jam", loc, col)
    pink = clay("Jam_Pink", (255, 95, 126), .4)
    face = clay("Jam_Muka", (255, 249, 232), .6)
    ink = clay("Jam_Tinta", (32, 18, 43), .5)
    cyl("Jam_Badan", V(loc), .26 * s, .06 * s, pink, col, (R(90), 0, 0), root, 40)
    cyl("Jam_Muka", V(loc) + V((0, -.032 * s, 0)), .22 * s, .01 * s, face, col, (R(90), 0, 0), root, 40)
    for k in range(12):
        a = k / 12 * TAU
        box(f"Jam_Tik_{k}", V(loc) + V((math.sin(a) * .18 * s, -.04 * s, math.cos(a) * .18 * s)),
            (.012 * s, .006 * s, (.04 if k % 3 == 0 else .022) * s), ink, col, root, 0, (0, -a, 0))
    for d in (-1, 1):
        sph(f"Jam_Lonceng_{d}", V(loc) + V((d * .17 * s, 0, .25 * s)), (.08 * s, .05 * s, .07 * s), pink, col, root, 20)
    hands = []
    for n, ln, w in (("Jam_Jarum_Jam", .11, .018), ("Jam_Jarum_Menit", .17, .011)):
        p = empty(n + "_Piv", V(loc) + V((0, -.05 * s, 0)), col, root)
        box(n, V(loc) + V((0, -.05 * s, ln * s / 2)), (w * s, .006 * s, ln * s), ink if "Jam" in n[9:] else clay("Jam_Merah", (232, 51, 74), .4), col, p, 0)
        hands.append(p)
    return root, hands


# ---------------------------------------------------------------- ruang perut
def perut(col=None):
    col = col or newcol("SET_Perut")
    m = bpy.data.materials.new("Perut_Daging")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.
    rp = nt.nodes.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].color = (.55, .08, .14, 1)
    rp.color_ramp.elements[1].color = (1., .42, .52, 1)
    nt.links.new(nz.outputs[0], rp.inputs[0])
    nt.links.new(rp.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = .35
    b.inputs["Subsurface Weight"].default_value = .2
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=4)
    o = bpy.context.object
    o.name = "Perut_Dinding"
    o.scale = (1.2, 1.6, .9)
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    tx = bpy.data.textures.new("PerutBump", "CLOUDS")
    tx.noise_scale = .9
    d = o.modifiers.new("Benjol", "DISPLACE")
    d.texture, d.strength = tx, .5
    for c in list(o.users_collection):
        c.objects.unlink(o)
    col.objects.link(o)
    # lantai "ban dalam": cincin karet gelap tempat Pak Wowo berdiri
    tor("Perut_BanDalam", (0, .6, -2.9), 1.6, .45, clay("BanDalam", (40, 34, 40), .7), col)
    for k in range(9):        # vili lembek
        a = k / 9 * TAU
        sph(f"Perut_Vili_{k}", (math.cos(a) * 2.8, math.sin(a) * 3.6, -2.2 + .3 * math.sin(a * 3)), (.25, .25, .6),
            clay("Vili", (255, 140, 160), .4), col, None, 16)
    return col


# ---------------------------------------------------------------- kadal raksasa hijau (generik)
def kaiju(name="Kaiju", loc=(0, 0, 0), s=1., col=None, seed=1):
    col = col or newcol("CHR_" + name)
    root = empty(name, loc, col)
    g = clay("Kaiju_Hijau", (70, 170, 90), .5)
    gl = clay("Kaiju_Perut", (190, 225, 140), .55)
    sp = clay("Kaiju_Duri", (230, 240, 255), .3, emit=.6)
    wh = clay("Kaiju_MataPutih", (255, 255, 255), .3)
    bk = clay("Kaiju_Pupil", (20, 20, 25), .3)
    L = lambda x, y, z: V(loc) + V((x, y, z)) * s
    sph(name + "_Badan", L(0, 0, .45), (.3 * s, .28 * s, .42 * s), g, col, root)
    sph(name + "_Perut", L(0, -.12, .4), (.2 * s, .18 * s, .3 * s), gl, col, root)
    sph(name + "_Kepala", L(0, -.08, .95), (.22 * s, .22 * s, .2 * s), g, col, root)
    sph(name + "_Moncong", L(0, -.26, .9), (.15 * s, .13 * s, .1 * s), g, col, root)
    for d in (-1, 1):
        sph(f"{name}_Mata_{d}", L(d * .1, -.2, 1.04), (.07 * s,) * 3, wh, col, root, 16)
        sph(f"{name}_Pupil_{d}", L(d * .1, -.26, 1.04), (.035 * s,) * 3, bk, col, root, 12)
        sph(f"{name}_Tangan_{d}", L(d * .28, -.14, .6), (.07 * s, .07 * s, .13 * s), g, col, root, 16)
        sph(f"{name}_Kaki_{d}", L(d * .17, -.05, .1), (.12 * s, .16 * s, .12 * s), g, col, root, 16)
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=.18 * s, depth=.7 * s, location=L(0, .45, .3), rotation=(R(-70), 0, 0))
    t = bpy.context.object
    t.name = name + "_Ekor"
    t.data.materials.append(g)
    bpy.ops.object.shade_smooth()
    XP._link(t, col, root)
    for k in range(5):
        bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=.08 * s, depth=.16 * s, location=L(0, .2 + k * .03, 1.0 - k * .17), rotation=(R(-20 - k * 8), 0, 0))
        c = bpy.context.object
        c.name = f"{name}_Duri_{k}"
        c.data.materials.append(sp)
        XP._link(c, col, root)
    return root


# ---------------------------------------------------------------- bola dunia 7 benua
def globe(name="Bumi", loc=(0, 0, 0), r=1., col=None, seed=7):
    col = col or newcol("PROP_" + name)
    root = empty(name, loc, col)
    sph(name + "_Laut", V(loc), (r, r, r), clay("Bumi_Laut", (40, 110, 220), .4), col, root, 48)
    land = clay("Bumi_Darat", (90, 190, 90), .6)
    # 7 benua: (lat, lon, ukuran)
    BENUA = [(45, -100, .45), (-15, -60, .35), (50, 15, .28), (5, 20, .4), (50, 90, .5), (-25, 135, .25), (-80, 0, .4)]
    pts = []
    for i, (la, lo, sz) in enumerate(BENUA):
        la, lo = R(la), R(lo)
        n = V((math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)))
        o = sph(f"{name}_Benua_{i}", V(loc) + n * r * .93, (sz * r, sz * r * .8, .14 * r), land, col, root, 24)
        o.rotation_euler = n.to_track_quat("Z", "Y").to_euler()
        pts.append(n)
    return root, pts


# ---------------------------------------------------------------- semangka
def semangka(name="Semangka", loc=(0, 0, 0), s=1., col=None, potong=True):
    col = col or newcol("PROP_" + name)
    root = empty(name, loc, col)
    hijau = clay("Semangka_Kulit", (40, 130, 60), .45)
    merah = clay("Semangka_Daging", (240, 50, 70), .5, emit=.3)
    biji = clay("Semangka_Biji", (20, 15, 15), .3)
    if not potong:
        sph(name + "_Utuh", V(loc) + V((0, 0, .25 * s)), (.3 * s, .26 * s, .26 * s), hijau, col, root)
        return root
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=.3 * s, depth=.06 * s, location=V(loc) + V((0, 0, .2 * s)), rotation=(R(90), 0, 0))
    o = bpy.context.object
    o.name = name + "_Iris"
    o.data.materials.append(merah)
    o.data.materials.append(hijau)
    XP._link(o, col, root)
    tor(name + "_Kulit", V(loc) + V((0, 0, .2 * s)), .3 * s, .03 * s, hijau, col, (R(90), 0, 0), root)
    for k in range(7):
        a = k / 7 * TAU
        sph(f"{name}_Biji_{k}", V(loc) + V((math.cos(a) * .17 * s, -.032 * s, .2 * s + math.sin(a) * .17 * s)), (.02 * s, .01 * s, .03 * s), biji, col, root, 10)
    return root


# ---------------------------------------------------------------- toa / speaker masjid
def toa(name="Toa", loc=(0, 0, 0), s=1., col=None):
    col = col or newcol("PROP_" + name)
    root = empty(name, loc, col)
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=.22 * s, radius2=.06 * s, depth=.36 * s, location=V(loc), rotation=(R(-90), 0, 0))
    c = bpy.context.object
    c.name = name + "_Corong"
    c.data.materials.append(clay("Toa_Putih", (235, 238, 245), .4))
    bpy.ops.object.shade_smooth()
    XP._link(c, col, root)
    cyl(name + "_Belakang", V(loc) + V((0, .22 * s, 0)), .09 * s, .14 * s, clay("Toa_Abu", (140, 150, 170), .4), col, (R(90), 0, 0), root)
    return root


# ---------------------------------------------------------------- partikel kosmik
def kosmik(target, t0, t1, key, n=60, rad=6., col=None, seed=3):
    col = col or newcol("FX_Kosmik")
    rnd = random.Random(seed)
    cols = [clay(f"Kosmik_{i}", c, .3, emit=10.) for i, c in enumerate([(120, 200, 255), (255, 120, 220), (255, 230, 120)])]
    for k in range(n):
        d = V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized()
        st = V(target) + d * rad
        o = sph(f"Kosmik_{k}", st, (.03, .03, .03), cols[k % 3], col, None, 10)
        dur = rnd.uniform(.8, 1.6)
        t = t0 + rnd.uniform(0, max(.1, t1 - t0 - dur))
        key(o, "location", t, st)
        key(o, "scale", t, (0, 0, 0))
        key(o, "scale", t + .1, (.04, .04, .16))
        o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        key(o, "location", t + dur, V(target))
        key(o, "scale", t + dur, (0, 0, 0))
    return col


# ---------------------------------------------------------------- jalan & tiang listrik
def tiang(name="Tiang", loc=(0, 0, 0), h=6., col=None, papan_img=None):
    import scene_lib as SL
    col = col or newcol("PROP_" + name)
    root = empty(name, loc, col)
    abu = clay("Tiang_Beton", (190, 190, 186), .8)
    cyl(name + "_Batang", V(loc) + V((0, 0, h / 2)), .09, h, abu, col, (0, 0, 0), root, 16)
    box(name + "_Palang", V(loc) + V((0, 0, h - .4)), (1.4, .08, .08), clay("Tiang_Besi", (90, 90, 96), .5, metal=.6), col, root, .01)
    for d in (-.6, .6):
        cyl(f"{name}_Isolator_{d}", V(loc) + V((d, 0, h - .3)), .04, .12, clay("Isolator", (240, 240, 245), .3), col, (0, 0, 0), root, 12)
    if papan_img:
        pp = SL.tex_plane(name + "_Papan", papan_img, 1.6, .42, V(loc) + V((0, -.12, h * .55)), emit=.4, col=col)
        pp.parent = root
        pp.matrix_parent_inverse = root.matrix_world.inverted()
    return root


def kabel_tebal(name, pts, col=None, emit=6., c=(255, 80, 160), r=.05):
    col = col or bpy.context.scene.collection
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", r, 4
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    cu.materials.append(clay(name + "_M", c, .3, emit=emit))
    o = bpy.data.objects.new(name, cu)
    col.objects.link(o)
    return o


def gunting(name="Gunting", loc=(0, 0, 0), s=1., col=None):
    """Gunting raksasa: dua bilah berpivot. Kembalikan (root, pivot_bilah_atas, pivot_bilah_bawah)."""
    col = col or newcol("PROP_" + name)
    root = empty(name, loc, col)
    besi = clay("Gunting_Besi", (200, 205, 215), .2, metal=.9)
    gag = clay("Gunting_Gagang", (230, 60, 60), .4)
    piv = []
    for k, d in enumerate((1, -1)):
        p = empty(f"{name}_Piv_{k}", loc, col, root)
        box(f"{name}_Bilah_{k}", V(loc) + V((.35 * s, 0, 0)), (.7 * s, .02 * s, .07 * s), besi, col, p, .01)
        tor(f"{name}_Gagang_{k}", V(loc) + V((-.22 * s, 0, d * .08 * s)), .09 * s, .025 * s, gag, col, (R(90), 0, 0), p)
        piv.append(p)
    sph(name + "_Baut", V(loc), (.03 * s,) * 3, besi, col, root, 12)
    return root, piv


def biksu_angin(name="BiksuAngin", loc=(0, 0, 0), s=1., col=None):
    """Tokoh generik 'pihak Avatar': bocah botak berjubah biru-putih melayang di atas pusaran angin."""
    col = col or newcol("CHR_" + name)
    root = empty(name, loc, col)
    kulit = clay("Biksu_Kulit", (240, 200, 160), .5)
    jubah = clay("Biksu_Jubah", (60, 120, 200), .6)
    putih = clay("Biksu_Putih", (245, 245, 240), .6)
    L = lambda x, y, z: V(loc) + V((x, y, z)) * s
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=.28 * s, radius2=.12 * s, depth=.7 * s, location=L(0, 0, .55))
    c = bpy.context.object
    c.name = name + "_Jubah"
    c.data.materials.append(jubah)
    bpy.ops.object.shade_smooth()
    XP._link(c, col, root)
    sph(name + "_Selendang", L(0, 0, .86), (.2 * s, .17 * s, .08 * s), putih, col, root)
    sph(name + "_Kepala", L(0, 0, 1.08), (.17 * s,) * 3, kulit, col, root)
    for d in (-1, 1):
        sph(f"{name}_Mata_{d}", L(d * .055, -.15, 1.1), (.022 * s, .01 * s, .03 * s), clay("Biksu_Mata", (20, 20, 30), .3), col, root, 10)
        sph(f"{name}_Tangan_{d}", L(d * .3, -.05, .75), (.05 * s,) * 3, kulit, col, root, 12)
    ang = clay("Angin", (210, 240, 255), .3, emit=2.)
    rings = []
    for k in range(3):
        rr = tor(f"{name}_Angin_{k}", L(0, 0, .12 + k * .1), (.32 - k * .06) * s, .025 * s, ang, col, (0, 0, 0), root)
        rings.append(rr)
    return root, rings


# ---------------------------------------------------------------- potongan tanah
def tanah_potong(name="Tanah", x0=-3, x1=3, y=0., z0=-3., col=None):
    col = col or newcol("SET_" + name)
    lap = [((120, 80, 50), 0, -.5), ((95, 62, 40), -.5, -1.3), ((70, 50, 40), -1.3, -2.2), ((50, 40, 40), -2.2, z0)]
    for i, (c, za, zb) in enumerate(lap):
        box(f"{name}_Lapis_{i}", ((x0 + x1) / 2, y + 1.5, (za + zb) / 2), (x1 - x0, 3, za - zb), clay(f"Tanah_{i}", c, .95), col, None, 0)
    batu = clay("Tanah_Batu", (130, 120, 110), .9)
    rnd = random.Random(2)
    for k in range(14):
        sph(f"{name}_Batu_{k}", (rnd.uniform(x0, x1), y - .01, rnd.uniform(z0 + .3, -.3)), (rnd.uniform(.08, .2), .05, rnd.uniform(.06, .14)), batu, col, None, 12)
    return col


def router(name="Router", loc=(0, 0, 0), s=1., col=None):
    col = col or newcol("PROP_" + name)
    root = empty(name, loc, col)
    box(name + "_Badan", V(loc), (.5 * s, .32 * s, .08 * s), clay("Router_Putih", (240, 240, 245), .4), col, root, .02)
    leds = []
    for k in range(4):
        leds.append(sph(f"{name}_LED_{k}", V(loc) + V(((k - 1.5) * .09 * s, -.165 * s, 0)), (.015 * s,) * 3, clay(f"LED_{k}", (60, 255, 120), .3, emit=12.), col, root, 10))
    for d in (-1, 1):
        cyl(f"{name}_Antena_{d}", V(loc) + V((d * .2 * s, .1 * s, .2 * s)), .012 * s, .36 * s, clay("Router_Antena", (60, 60, 70), .4), col, (0, 0, 0), root, 10)
    return root, leds


def engsel(name="Engsel", loc=(0, 0, 0), s=1., col=None):
    """Engsel pintu besar (dua daun + pin), dipasang di pinggang Jule."""
    col = col or newcol("PROP_" + name)
    root = empty(name, loc, col)
    besi = clay("Engsel_Besi", (170, 150, 110), .3, metal=.85)
    for d in (-1, 1):
        box(f"{name}_Daun_{d}", V(loc) + V((d * .09 * s, 0, 0)), (.16 * s, .012 * s, .22 * s), besi, col, root, .01)
        for z in (-.07, .07):
            cyl(f"{name}_Sekrup_{d}_{z}", V(loc) + V((d * .1 * s, -.01 * s, z * s)), .012 * s, .01 * s, clay("Sekrup", (90, 90, 95), .3, metal=.9), col, (R(90), 0, 0), root, 10)
    cyl(name + "_Pin", V(loc), .022 * s, .26 * s, besi, col, (0, 0, 0), root, 16)
    return root


def hujan(name="Hujan", c=(0, 0, 0), size=(8, 6), h=7., n=260, t0=0., t1=1., key=None, col=None, seed=5):
    col = col or newcol("FX_" + name)
    rnd = random.Random(seed)
    m = clay("Hujan_Tetes", (200, 220, 255), .1, emit=1.5)
    for k in range(n):
        x, y = c[0] + rnd.uniform(-size[0] / 2, size[0] / 2), c[1] + rnd.uniform(-size[1] / 2, size[1] / 2)
        o = box(f"{name}_{k}", (x, y, h), (.008, .008, .25), m, col, None, 0)
        ph = rnd.uniform(0, .5)
        t = t0 + ph
        o.hide_render = True
        key(o, "hide_render", 0, True, interp="CONSTANT")
        key(o, "hide_render", t, False, interp="CONSTANT")
        while t < t1:
            key(o, "location", t, (x, y, h), interp="LINEAR")
            key(o, "location", t + .5, (x, y, -.2), interp="LINEAR")
            t += .5
    return col


def awan(name="Awan", c=(0, 0, 0), s=1., col=None, gelap=True, seed=2):
    col = col or newcol("FX_" + name)
    root = empty(name, c, col)
    m = clay("Awan_Gelap" if gelap else "Awan_Putih", (90, 95, 110) if gelap else (250, 250, 250), .9)
    rnd = random.Random(seed)
    for k in range(7):
        sph(f"{name}_{k}", V(c) + V((rnd.uniform(-1, 1) * s, rnd.uniform(-.3, .3) * s, rnd.uniform(-.2, .3) * s)), (rnd.uniform(.5, .8) * s,) * 3, m, col, root, 20)
    return root
