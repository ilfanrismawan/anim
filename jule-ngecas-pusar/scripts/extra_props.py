"""Prop tambahan revisi 19 Des (dibuat langsung di scene, tanpa file aset):
  petinju(loc, s)   petinju clay generik (Kkajhe = boxer Indonesia; sengaja TIDAK meniru wajah/sosok orang asli),
                    celana merah-putih, sarung tinju merah. Kembalikan (root, pivot_lengan_kanan).
  palu_petir(loc, s) palu godam generik + awan badai (visual "kekuatan Thor" tanpa meniru desain film).
  mangkok_mie(loc, s) semangkok mie ayam utuh: mangkok putih list biru-merah, mie, ayam kecap, sawi, sendok, sumpit.
Semua tanpa SUBSURF (preview PC tetap cepat); bentuk halus dari UV sphere + shade_smooth."""
import math
import random

import bpy
from mathutils import Vector as V

TAU = 2 * math.pi
_M = {}


def srgb(c):
    return tuple(((x / 255) ** 2.2) for x in c) + (1,)


def clay(n, c, rough=.55, emit=0., metal=0., coat=0.):
    if bpy.data.materials.get(n) is not None:
        return bpy.data.materials[n]
    m = bpy.data.materials.new(n)
    m.use_nodes = True
    i = m.node_tree.nodes["Principled BSDF"].inputs
    i["Base Color"].default_value = srgb(c)
    i["Roughness"].default_value = rough
    i["Metallic"].default_value = metal
    i["Coat Weight"].default_value = coat
    if emit:
        i["Emission Color"].default_value = srgb(c)
        i["Emission Strength"].default_value = emit
    m.diffuse_color = srgb(c)
    _M[n] = m
    return m


def _link(o, col, par):
    for c in o.users_collection:
        c.objects.unlink(o)
    col.objects.link(o)
    if par is not None:
        o.parent = par
        o.matrix_parent_inverse = par.matrix_world.inverted()
    return o


def sph(n, loc, s, m, col, par=None, seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=1, location=loc)
    o = bpy.context.object
    o.name, o.scale = n, s
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return _link(o, col, par)


def cyl(n, loc, r, d, m, col, rot=(0, 0, 0), par=None, seg=24, smooth=True):
    bpy.ops.mesh.primitive_cylinder_add(vertices=seg, radius=r, depth=d, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = n
    o.data.materials.append(m)
    if smooth:
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
    return _link(o, col, par)


def box(n, loc, s, m, col, par=None, bev=.02, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.name, o.scale = n, s
    o.data.materials.append(m)
    if bev:
        b = o.modifiers.new("Bevel", "BEVEL")
        b.width, b.segments, b.affect = bev, 3, "EDGES"
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
    return _link(o, col, par)


def tor(n, loc, R, r, m, col, rot=(0, 0, 0), par=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=48, minor_segments=12, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = n
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return _link(o, col, par)


def empty(n, loc, col, par=None):
    e = bpy.data.objects.new(n, None)
    e.location = loc
    e.empty_display_size = .2
    col.objects.link(e)
    if par is not None:
        e.parent = par
        e.matrix_parent_inverse = par.matrix_world.inverted()
    return e


def newcol(n):
    c = bpy.data.collections.new(n)
    bpy.context.scene.collection.children.link(c)
    return c


# ---------------------------------------------------------------- petinju
def petinju(name="Petinju", loc=(0, 0, 0), s=1.):
    """Dibangun di origin, tinggi ±1,75 m menghadap -Y, lalu root dipindah/diskalakan."""
    col = newcol(name)
    root = empty(name + "_Root", (0, 0, 0), col)
    kulit = clay("Tinju_Kulit", (196, 140, 102), .5)
    rambut = clay("Tinju_Rambut", (25, 22, 22), .7)
    merah = clay("Tinju_Merah", (205, 30, 40), .35, coat=.6)
    putih = clay("Tinju_Putih", (245, 243, 238), .5)
    emas = clay("Tinju_Emas", (240, 190, 60), .25, metal=.8)
    hitam = clay("Tinju_Hitam", (20, 20, 24), .4)
    sph(name + "_Badan", (0, 0, 1.12), (.27, .19, .33), kulit, col, root)
    sph(name + "_Dada", (0, -.05, 1.26), (.3, .17, .16), kulit, col, root)
    sph(name + "_Kepala", (0, -.02, 1.66), (.19, .18, .2), kulit, col, root)
    sph(name + "_Rambut", (0, .01, 1.75), (.192, .18, .14), rambut, col, root)
    for sx in (-1, 1):
        sph(f"{name}_Mata{sx}", (.065 * sx, -.19, 1.68), (.028, .014, .036), hitam, col, root, 16)
        sph(f"{name}_Alis{sx}", (.068 * sx, -.185, 1.735), (.045, .014, .012), rambut, col, root, 12).rotation_euler.y = -.35 * sx
    sph(name + "_Mulut", (0, -.195, 1.59), (.045, .012, .014), hitam, col, root, 12)
    sph(name + "_Hidung", (0, -.205, 1.64), (.026, .024, .03), kulit, col, root, 12)
    # celana merah-putih + sabuk juara
    cyl(name + "_CelanaAtas", (0, 0, .86), .25, .12, merah, col, par=root)
    cyl(name + "_CelanaBawah", (0, 0, .76), .25, .1, putih, col, par=root)
    tor(name + "_Pinggang", (0, 0, .93), .25, .035, putih, col, par=root)
    box(name + "_Sabuk", (0, -.2, .97), (.2, .06, .1), emas, col, root, .015)
    for sx in (-1, 1):
        cyl(f"{name}_Kaki{sx}", (.12 * sx, 0, .45), .11, .6, kulit, col, par=root)
        box(f"{name}_Sepatu{sx}", (.12 * sx, -.04, .08), (.17, .28, .17), merah, col, root, .06)
    piv = {}
    for sx in (-1, 1):
        sh = (.31 * sx, -.02, 1.33)
        p = empty(f"{name}_Bahu{sx}", sh, col, root)
        piv[sx] = p
        sph(f"{name}_Lengan{sx}", (.31 * sx, -.12, 1.2), (.07, .16, .07), kulit, col, p)
        sph(f"{name}_Sarung{sx}", (.26 * sx, -.3, 1.33), (.11, .12, .11), merah, col, p)
        cyl(f"{name}_Manset{sx}", (.27 * sx, -.2, 1.3), .07, .07, putih, col, rot=(math.pi / 2, 0, 0), par=p)
    root.location, root.scale = loc, (s, s, s)
    return root, piv[1], piv[-1], col


def pukul(piv, t0, t_hit, t_back, key, arah=(-.06, -.32, .02)):
    """Pukulan lurus: bahu ditarik ke belakang, lalu tinju meluncur ke arah `arah` (koordinat lokal petinju)."""
    b, d = V(piv.location), V(arah)
    key(piv, "location", t0, b)
    key(piv, "location", t_hit - .12, b - d * .25)
    key(piv, "location", t_hit, b + d)
    key(piv, "location", t_back, b)


# ---------------------------------------------------------------- palu petir
def palu_petir(name="Palu", loc=(0, 0, 0), s=1.):
    col = newcol(name)
    root = empty(name + "_Root", (0, 0, 0), col)
    besi = clay("Palu_Besi", (200, 205, 215), .25, metal=.7)
    besi2 = clay("Palu_BesiGelap", (110, 115, 128), .3, metal=.8)
    nyala = clay("Palu_Nyala", (120, 200, 255), .3, emit=6)
    kulit = clay("Palu_Gagang", (95, 55, 30), .6)
    kepala = box(name + "_Kepala", (0, 0, .55), (.62, .36, .36), besi, col, root, .06)
    for sx in (-1, 1):
        box(f"{name}_Muka{sx}", (.32 * sx, 0, .55), (.04, .3, .3), besi2, col, root, .02)
    box(name + "_Pita", (0, 0, .55), (.2, .372, .372), nyala, col, root, .01)
    cyl(name + "_Gagang", (0, 0, .1), .045, .75, kulit, col, par=root)
    for k in range(6):
        tor(f"{name}_Lilit{k}", (0, 0, -.18 + k * .1), .048, .012, kulit, col, par=root)
    sph(name + "_Ujung", (0, 0, -.28), (.06, .06, .05), besi, col, root, 16)
    tor(name + "_Tali", (0, -.0, -.42), .1, .012, kulit, col, rot=(math.pi / 2, 0, 0), par=root)
    root.location, root.scale = loc, (s, s, s)
    return root, kepala, col


def awan_badai(name="AwanBadai", loc=(0, 0, 0), s=1., seed=5):
    col = newcol(name)
    root = empty(name + "_Root", (0, 0, 0), col)
    m = clay("Awan_Badai", (95, 100, 120), .9)
    rnd = random.Random(seed)
    for k in range(11):
        x, y = rnd.uniform(-1.3, 1.3), rnd.uniform(-.4, .4)
        r = rnd.uniform(.35, .6)
        sph(f"{name}_{k}", (x, y, rnd.uniform(-.1, .15)), (r * 1.2, r, r * .8), m, col, root, 24)
    root.location, root.scale = loc, (s, s, s)
    return root, m, col


def kilat(name, a, b, col, mat, seed=1, w=.05, n=9, amp=.35):
    """Zigzag petir dari titik a ke b (dunia), sebagai kurva dengan bevel."""
    rnd = random.Random(seed)
    a, b = V(a), V(b)
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", w, 2
    sp = cu.splines.new("POLY")
    sp.points.add(n)
    for i in range(n + 1):
        f = i / n
        p = a.lerp(b, f)
        if 0 < i < n:
            p += V((rnd.uniform(-amp, amp), rnd.uniform(-amp, amp) * .4, 0))
        sp.points[i].co = (p.x, p.y, p.z, 1)
        sp.points[i].radius = 1.2 - .8 * f
    cu.materials.append(mat)
    o = bpy.data.objects.new(name, cu)
    col.objects.link(o)
    return o


# ---------------------------------------------------------------- mangkok mie ayam
def _lathe(n, prof, m, col, par, seg=64):
    vs, fs = [], []
    for j in range(seg):
        a = TAU * j / seg
        for r, z in prof:
            vs.append((r * math.cos(a), r * math.sin(a), z))
    k = len(prof)
    for j in range(seg):
        jn = (j + 1) % seg
        for i in range(k - 1):
            fs.append((j * k + i, jn * k + i, jn * k + i + 1, j * k + i + 1))
    me = bpy.data.meshes.new(n)
    me.from_pydata(vs, [], fs)
    me.update()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(m)
    o = bpy.data.objects.new(n, me)
    col.objects.link(o)
    o.parent = par
    return o


def mangkok_mie(name="Mangkok", loc=(0, 0, 0), s=1., seed=7):
    """Dibangun di origin (dasar z=0): diameter mulut ±0,9 m, tinggi mangkok 0,42 m, sumpit sampai ±1,05 m."""
    col = newcol(name)
    root = empty(name + "_Root", (0, 0, 0), col)
    putih = clay("Mangkok_Keramik", (248, 246, 240), .18, coat=.8)
    biru = clay("Mangkok_ListBiru", (40, 90, 190), .2, coat=.8)
    merah = clay("Mangkok_ListMerah", (215, 45, 40), .2, coat=.8)
    kuah = clay("Mie_Kuah", (180, 120, 55), .15, coat=.5)
    mie = clay("Mie_Kuning", (245, 205, 95), .35, coat=.3)
    ayam = clay("Mie_AyamKecap", (120, 62, 30), .35, coat=.5)
    sawi = clay("Mie_Sawi", (70, 160, 60), .4)
    sawi2 = clay("Mie_SawiBatang", (195, 225, 150), .4)
    daun = clay("Mie_DaunBawang", (60, 170, 70), .4)
    kayu = clay("Mie_Sumpit", (205, 160, 100), .5)
    # dinding mangkok (luar lalu dalam, ketebalan di bibir)
    prof = [(0.0, .0), (.2, .0), (.22, .02), (.3, .08), (.38, .18), (.44, .32), (.46, .42), (.45, .43), (.43, .42),
            (.41, .31), (.35, .18), (.27, .1), (.0, .09)]
    _lathe(name + "_Badan", prof, putih, col, root)
    _lathe(name + "_Kaki", [(.17, .0), (.2, .0), (.2, .03), (.17, .03)], putih, col, root)
    tor(name + "_ListBiru", (0, 0, .425), .452, .012, biru, col, par=root)
    _lathe(name + "_ListMerah", [(.405, .245), (.415, .265), (.425, .285), (.435, .305)], merah, col, root)
    for k in range(10):    # motif kembang merah di dinding luar
        a = TAU * k / 10
        sph(f"{name}_Motif{k}", (.432 * math.cos(a), .432 * math.sin(a), .26), (.03, .03, .03), merah, col, root, 12)
    _lathe(name + "_Kuah", [(0, .33), (.395, .33), (.405, .34)], kuah, col, root)
    # mie: kurva-kurva melingkar membentuk gundukan
    rnd = random.Random(seed)
    cu = bpy.data.curves.new(name + "_Mie", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", .011, 2
    for k in range(26):
        sp = cu.splines.new("BEZIER")
        npt = 6
        sp.bezier_points.add(npt - 1)
        r0 = rnd.uniform(.05, .3)
        a0 = rnd.uniform(0, TAU)
        for i, bp in enumerate(sp.bezier_points):
            a = a0 + i * rnd.uniform(.7, 1.2)
            r = r0 + rnd.uniform(-.06, .06)
            h = .34 + .16 * (1 - (r / .36) ** 2) + rnd.uniform(-.02, .03)
            bp.co = (r * math.cos(a), r * math.sin(a), max(.335, h))
            bp.handle_left_type = bp.handle_right_type = "AUTO"
    cu.materials.append(mie)
    o = bpy.data.objects.new(name + "_Mie", cu)
    col.objects.link(o)
    o.parent = root
    # ayam kecap potong dadu di atas
    for k in range(9):
        a, r = rnd.uniform(0, TAU), rnd.uniform(.0, .17)
        b = box(f"{name}_Ayam{k}", (r * math.cos(a) + .06, r * math.sin(a) - .04, .5 + rnd.uniform(-.02, .02)),
                (.075, .065, .055), ayam, col, root, .02, rot=(rnd.uniform(-.4, .4), rnd.uniform(-.4, .4), rnd.uniform(0, 3)))
    # sawi di sisi kiri
    for k in range(3):
        a = math.radians(150 + k * 22)
        sph(f"{name}_Sawi{k}", (.24 * math.cos(a), .24 * math.sin(a), .44), (.13, .06, .02), sawi, col, root, 20).rotation_euler = (0, .25, a)
        sph(f"{name}_SawiBtg{k}", (.16 * math.cos(a), .16 * math.sin(a), .43), (.08, .025, .018), sawi2, col, root, 16).rotation_euler = (0, .2, a)
    for k in range(14):
        a, r = rnd.uniform(0, TAU), rnd.uniform(.05, .3)
        tor(f"{name}_Bawang{k}", (r * math.cos(a), r * math.sin(a), .45 + .1 * (1 - r / .36) + rnd.uniform(0, .04)), .014, .005,
            daun, col, rot=(rnd.uniform(-.5, .5), rnd.uniform(-.5, .5), 0), par=root)
    # sendok keramik + sepasang sumpit menancap
    sph(name + "_SendokKepala", (.25, .2, .42), (.09, .06, .03), putih, col, root, 20).rotation_euler = (0, -.5, .7)
    cyl(name + "_SendokGagang", (.36, .3, .5), .018, .26, putih, col, rot=(0, .9, .7), par=root)
    for k, dx in enumerate((-.03, .03)):
        cyl(f"{name}_Sumpit{k}", (.12 + dx, .1, .72), .012, .78, kayu, col, rot=(.18, -.2 + dx * 2, 0), par=root, seg=10)
    root.location, root.scale = loc, (s, s, s)
    return root, col


def poof(name, loc, col_name, t, key, s=1., seed=3):
    """Kepulan asap transformasi: bola-bola putih membesar lalu mengecil (tanpa alpha agar murah)."""
    col = newcol(col_name)
    m = clay("Poof_Asap", (240, 240, 245), .9, emit=.4)
    rnd = random.Random(seed)
    for k in range(12):
        d = V((rnd.uniform(-1, 1), rnd.uniform(-.6, .6), rnd.uniform(-.3, 1))).normalized()
        c = V(loc) + d * .1 * s
        r = rnd.uniform(.12, .22) * s
        o = sph(f"{name}_{k}", c, (0, 0, 0), m, col, None, 20)
        key(o, "scale", t - .01, (0, 0, 0))
        key(o, "location", t - .01, c)
        key(o, "scale", t + .1, (r, r, r))
        key(o, "location", t + .35, V(loc) + d * .55 * s)
        key(o, "scale", t + .45, (0, 0, 0))
    return col


# ---------------------------------------------------------------- power bank besar (berdiri, muka menghadap -Y)
def powerbank(name="PB", loc=(0, 0, 0), s=1., kabel=True):
    """Tinggi .55 m, lebar .3 m pada s=1: badan biru tua, panel depan, logo petir kuning menyala, 4 LED level,
    2 port USB di atas + kabel USB keluar. Kembalikan (root, [led0..3], col)."""
    col = newcol(name)
    root = empty(name + "_Root", (0, 0, 0), col)
    badan = clay("PB_Badan", (35, 70, 140), .3, coat=.7)
    panel = clay("PB_Panel", (20, 30, 55), .2, coat=.9)
    logo = clay("PB_Logo", (255, 210, 50), .3, emit=5)
    hitam = clay("PB_Port", (10, 10, 12), .5)
    perak = clay("PB_Perak", (200, 200, 210), .25, metal=.8)
    kab = clay("PB_Kabel", (240, 240, 240), .4)
    box(name + "_Badan", (0, 0, .275), (.3, .09, .55), badan, col, root, .035)
    box(name + "_Panel", (0, -.043, .3), (.24, .01, .4), panel, col, root, .02)
    # logo petir (poligon datar)
    pts = [(.03, .2), (-.06, .0), (.0, .0), (-.03, -.16), (.07, .04), (.01, .04), (.05, .2)]
    vs = [(x, -.05, .33 + z) for x, z in pts]
    me = bpy.data.meshes.new(name + "_Logo")
    me.from_pydata(vs, [], [tuple(range(len(vs)))])
    me.materials.append(logo)
    o = bpy.data.objects.new(name + "_Logo", me)
    col.objects.link(o)
    o.parent = root
    s_ = o.modifiers.new("Tebal", "SOLIDIFY")
    s_.thickness = .008
    leds = []
    for i in range(4):
        m = clay(f"PB_LED{i}", (90, 235, 255), .3, emit=6)
        mo = clay("PB_LEDMati", (40, 60, 70), .4)
        l_on = sph(f"{name}_LED{i}", (-.075 + i * .05, -.05, .1), (.016, .008, .016), m, col, root, 12)
        sph(f"{name}_LEDm{i}", (-.075 + i * .05, -.047, .1), (.016, .008, .016), mo, col, root, 12)
        leds.append(l_on)
    for dx in (-.06, .06):
        box(f"{name}_Port{dx}", (dx, 0, .552), (.07, .025, .01), hitam, col, root, 0)
    if kabel:
        box(name + "_Colokan", (.06, 0, .585), (.06, .022, .06), perak, col, root, .005)
        cu = bpy.data.curves.new(name + "_Kabel", "CURVE")
        cu.dimensions, cu.bevel_depth = "3D", .01
        sp = cu.splines.new("BEZIER")
        sp.bezier_points.add(2)
        for bp, p in zip(sp.bezier_points, [(.06, 0, .61), (.2, -.02, .75), (.32, .0, .6)]):
            bp.co = p
            bp.handle_left_type = bp.handle_right_type = "AUTO"
        cu.materials.append(kab)
        k = bpy.data.objects.new(name + "_Kabel", cu)
        col.objects.link(k)
        k.parent = root
    root.location, root.scale = loc, (s, s, s)
    return root, leds, col


def led_isi(leds, t0, t1, key):
    """LED menyala satu per satu (mengisi) lalu ulang, t0..t1."""
    for l in leds:
        key(l, "hide_render", t0 - .02, True, interp="CONSTANT")
    t, step = t0, .18
    while t < t1:
        for i, l in enumerate(leds):
            key(l, "hide_render", t + i * step, False, interp="CONSTANT")
        t += step * 5
        if t < t1:
            for l in leds:
                key(l, "hide_render", t - .02, True, interp="CONSTANT")


# ---------------------------------------------------------------- motor matic generik (spakbor mengilap)
def _arc(n, ctr, r, w, a0, a1, m, col, par, seg=28):
    """Lengkung spakbor: busur di bidang XZ (as roda sumbu Y)."""
    vs, fs = [], []
    for i in range(seg + 1):
        a = math.radians(a0 + (a1 - a0) * i / seg)
        for y in (-w / 2, w / 2):
            vs.append((ctr[0] + r * math.cos(a), ctr[1] + y, ctr[2] + r * math.sin(a)))
    for i in range(seg):
        fs.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    me = bpy.data.meshes.new(n)
    me.from_pydata(vs, [], fs)
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(m)
    o = bpy.data.objects.new(n, me)
    col.objects.link(o)
    o.parent = par
    so = o.modifiers.new("Tebal", "SOLIDIFY")
    so.thickness = .02
    return o


def motor(name="Motor", loc=(0, 0, 0), s=1., rz=0.):
    """Motor matic generik tanpa merek, panjang ±1,8 m, depan ke +X. Kembalikan (root, spakbor_belakang, col)."""
    col = newcol(name)
    root = empty(name + "_Root", (0, 0, 0), col)
    cat = clay("Motor_Cat", (210, 40, 45), .2, coat=1)
    krom = clay("Motor_Krom", (235, 236, 242), .05, metal=1)
    ban = clay("Motor_Ban", (20, 20, 22), .8)
    jok = clay("Motor_Jok", (30, 28, 30), .6)
    abu = clay("Motor_Abu", (70, 72, 78), .5)
    lampu = clay("Motor_Lampu", (255, 250, 220), .2, emit=6)
    rem = clay("Motor_LampuRem", (255, 40, 30), .2, emit=5)
    for nm, x in (("Depan", .68), ("Belakang", -.62)):
        tor(f"{name}_Ban{nm}", (x, 0, .25), .19, .07, ban, col, rot=(math.pi / 2, 0, 0), par=root)
        cyl(f"{name}_Velg{nm}", (x, 0, .25), .14, .05, krom, col, rot=(math.pi / 2, 0, 0), par=root, seg=32)
        cyl(f"{name}_As{nm}", (x, 0, .25), .04, .1, abu, col, rot=(math.pi / 2, 0, 0), par=root, seg=16)
    mulus = clay("Motor_SpakborMulus", (235, 238, 248), .08, metal=.35, coat=1)
    spb = _arc(name + "_SpakborBelakang", (-.62, 0, .25), .31, .22, 20, 175, mulus, col, root)
    _arc(name + "_SpakborDepan", (.68, 0, .25), .29, .17, 30, 150, cat, col, root)
    sph(name + "_BodiBelakang", (-.3, 0, .74), (.42, .19, .15), cat, col, root)
    box(name + "_Dek", (.12, 0, .36), (.62, .3, .06), abu, col, root, .02)
    box(name + "_BodiTengah", (-.3, 0, .56), (.5, .3, .36), cat, col, root, .08)
    box(name + "_Kolong", (.45, 0, .45), (.18, .3, .2), cat, col, root, .05)
    box(name + "_Tameng", (.5, 0, .7), (.12, .32, .62), cat, col, root, .05, rot=(0, -.35, 0))
    box(name + "_Jok", (-.3, 0, .92), (.6, .26, .09), jok, col, root, .04)
    cyl(name + "_Setang", (.62, 0, 1.12), .025, .66, krom, col, rot=(math.pi / 2, 0, 0), par=root)
    cyl(name + "_Garpu", (.66, 0, .66), .03, .85, krom, col, rot=(0, -.3, 0), par=root)
    box(name + "_KepalaSetang", (.62, 0, 1.12), (.18, .3, .14), cat, col, root, .04)
    sph(name + "_LampuDepan", (.72, 0, 1.12), (.03, .09, .06), lampu, col, root, 16)
    box(name + "_LampuRem", (-.72, 0, .76), (.05, .2, .07), rem, col, root, .015)
    for sy in (-1, 1):
        cyl(f"{name}_Spion{sy}", (.6, .25 * sy, 1.24), .01, .22, krom, col, par=root, seg=8)
        sph(f"{name}_SpionKaca{sy}", (.6, .27 * sy, 1.36), (.04, .055, .035), krom, col, root, 12)
    cyl(name + "_Knalpot", (-.55, .2, .3), .05, .45, krom, col, rot=(0, math.pi / 2, 0), par=root)
    root.location, root.scale, root.rotation_euler.z = loc, (s, s, s), rz
    return root, spb, col
