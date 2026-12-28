"""Bangun scene blocking per segmen -> scenes/Sxx.blend (frame global, 60 fps, 1080x1920).
blender -b --factory-startup --python-exit-code 1 -P scripts/build_scenes.py -- S01 S02 ...   (kosong = semua)
Timing dari scripts/timing.json (estimasi sampai VO direkam). Waktu di sini selalu lewat L(baris, 0..1)."""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector as V

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scene_lib as SL  # noqa: E402
from scene_lib import L, key, R  # noqa: E402

ARGS = [a for a in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []) if a.startswith("S")]

# posisi Jule di kamar: duduk di tepi kasur, menghadap +X (tengah kamar)
JPOS = V((-0.95, 0.95, 0.05))
JROT = R(90)


def kamar_base(t0, glow=0.0):
    SL.world("malam")
    SL.load_kamar()
    J = SL.load_jule()
    r = J.root()
    r.location, r.rotation_euler.z = JPOS, JROT
    J.pose("sit")
    J.expr("neutral")
    pv = J.attach_kabel()
    P = bpy.data.objects["PROPS_Root"]
    P["glow"], P["spark"], P["colok"] = glow, 0., 1.
    r["glow"] = 0.
    SL.load_props(["PROP_HP", "PROP_JamDinding"])
    hp = SL.group_root("PROP_HP", "HP")
    jam = SL.group_root("PROP_JamDinding", "JAM")
    jam.location = (-1.38, 1.96, 2.05)
    jam.rotation_euler = (0, 0, R(180))
    jam.scale = (1.3, 1.3, 1.3)
    # cahaya pusar pink ke kamar (selain lampu kecil di prop)
    pz = SL.pusar_world()
    gl = SL.light("PusarFill", "POINT", pz + V((.25, 0, 0)), None, 0, (1, .45, .55), .1)
    return J, r, P, hp, pz, gl


def hp_on_lap(hp, t):
    """HP terbaring di pangkuan, layar menghadap atas, ujung bawah ke arah pusar."""
    loc = JPOS + V((.33, 0.0, .60))
    hp.scale = (1.5, 1.5, 1.5)
    key(hp, "location", t, loc)
    key(hp, "rotation_euler", t, (R(-90), 0, R(90)))


def hp_in_hand(hp, t, near=0.32):
    h = SL.head_world()
    key(hp, "location", t, h + V((near, 0, -.12)))
    key(hp, "rotation_euler", t, (0, 0, R(90)))


def hp_screen(seq):
    return SL.screen_sequence(bpy.data.materials["Layar_HP"], "LayarHP", seq)


def jam_screen(seq):
    return SL.screen_sequence(bpy.data.materials["Jam_Layar"], "LayarJam", seq, emit=3)


# ======================================================================= S01
def S01():
    S, t0, t1 = SL.new_scene("S01")
    J, r, P, hp, pz, gl = kamar_base(t0, glow=1)
    r["glow"] = .35
    hp_on_lap(hp, t0)
    hp_screen([(t0, "hp_001.png")])
    SL.blink(P, '["spark"]', t0, t1, .5, 1., .2)
    gl.data.energy = 8
    co, tg = SL.camera(50)
    SL.cam_keys(co, tg, [(t0, pz + V((.38, -.04, .06)), pz, 50), (t1, pz + V((.55, -.08, .1)), pz + V((0, 0, -.02)), 50)])
    SL.save("S01")


# ======================================================================= S02 x-ray
def S02():
    S, t0, t1 = SL.new_scene("S02")
    SL.world("void")
    SL.load_props(["FX_XrayBaterai"])
    P = bpy.data.objects["PROPS_Root"]
    xr = bpy.data.objects["Xray_Pivot"]
    xr.location = (0, 0, 0)
    # siluet badan Jule transparan biru
    m = bpy.data.materials.new("Xray_Siluet")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (.05, .1, .3, 1)
    b.inputs["Emission Color"].default_value = (.2, .45, 1, 1)
    b.inputs["Emission Strength"].default_value = .25
    b.inputs["Alpha"].default_value = .18
    m.surface_render_method = "BLENDED"
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1, location=(0, 0, .98))
    s = bpy.context.object
    s.name = "Xray_Badan"
    s.scale = (.24, .17, .34)
    s.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    # baterai muncul bertahap mengikuti kata
    key(P, '["baterai"]', L(2, .1), 0.)
    key(P, '["baterai"]', L(2, .75), 1.)
    key(P, '["globe_spin"]', t0, 0.)
    key(P, '["globe_spin"]', t1, 1.2)
    SL.all_interp(P, "LINEAR", '["globe_spin"]')
    SL.light("Key", "AREA", (1.2, -1.5, 1.6), (0, 0, 1), 60, (.6, .8, 1), 1.5)
    co, tg = SL.camera(35)
    SL.cam_keys(co, tg, [(t0, (0, -.18, .9), (0, 0, .9), 35), (L(2, .45), (.15, -.75, 1.0), (0, 0, .98), 35),
                         (L(2, 1), (-.1, -.9, 1.02), (0, 0, .98), 35), (t1, (0, -.16, .9), (0, 0, .9), 35)])
    po, alpha = SL.portal_plane(co)
    SL.fade(alpha, t0, 1.)
    SL.fade(alpha, t0 + .25, 0.)
    SL.fade(alpha, t1 - .3, 0.)
    SL.fade(alpha, t1, 1.)
    SL.save("S02")


# ======================================================================= S03
def S03():
    S, t0, t1 = SL.new_scene("S03")
    J, r, P, hp, pz, gl = kamar_base(t0, glow=.6)
    gl.data.energy = 4
    hp_on_lap(hp, t0)
    hp_screen([(t0, "hp_001.png")])
    h = SL.head_world()
    head = bpy.data.objects["JULE_Head"]
    # kibas rambut saat kata "lelaki"
    tk = L(3, .55)
    key(head, "rotation_euler", tk - .2, (0, 0, 0))
    key(head, "rotation_euler", tk + .1, (0, R(-14), R(-20)))
    key(head, "rotation_euler", tk + .45, (0, 0, 0))
    J.expr("neutral", SL.F(t0))
    J.expr("jule_pout", SL.F(tk + .45))
    co, tg = SL.camera(40)
    SL.cam_keys(co, tg, [(t0, pz + V((.3, 0, .02)), pz, 40), (L(3, .35), h + V((1.0, -.05, -.25)), h + V((0, 0, -.05)), 40),
                         (L(3, 1), h + V((.9, 0, -.1)), h, 40), (t1, JPOS + V((.85, -.05, .8)), JPOS + V((.33, 0.0, .60)), 40)])
    SL.save("S03")


# ======================================================================= S04
def S04():
    S, t0, t1 = SL.new_scene("S04")
    J, r, P, hp, pz, gl = kamar_base(t0, glow=0)
    gl.data.energy = 0
    P["colok"] = 0.
    jam_screen([(t0, "jam_2359.png")])
    hp_screen([(t0, "hp_001.png"), (L(6, .85), "hp_002.png")])
    hp_on_lap(hp, t0)
    # laci nakas terbuka, tiga charger terlempar keluar satu per satu (baris 5)
    SL.load_props(["PROP_Charger3"])
    drawer = bpy.data.objects.get("NS_Drawer")
    if drawer:
        key(drawer, "location", L(5, 0), drawer.location.copy())
        key(drawer, "location", L(5, .1), drawer.location + V((0, -.25, 0)))
    groups = [["ChargerJadul_Kotak", "ChargerJadul_Pin-1", "ChargerJadul_Pin1", "ChargerJadul_Kabel", "ChargerJadul_UjungBulat"],
              ["ChargerLaptop_Bata", "ChargerLaptop_Kabel"],
              ["SikatGigi_Dudukan", "SikatGigi_Badan", "SikatGigi_Leher", "SikatGigi_Bulu"]]
    start = V((-.55, 1.5, .45))
    for i, g in enumerate(groups):
        e = bpy.data.objects.new(f"Lempar{i}", None)
        S.collection.objects.link(e)
        bpy.context.view_layer.update()
        c = sum((bpy.data.objects[n].matrix_world.translation for n in g), V()) / len(g)
        e.location = c
        for n in g:
            o = bpy.data.objects[n]
            o.parent = e
            o.matrix_parent_inverse = e.matrix_world.inverted()
        ta = L(5, .2 + .25 * i)
        key(e, "location", ta - .01, start + V((0, 0, -3)))     # tersembunyi di bawah lantai
        key(e, "location", ta, start)
        key(e, "location", ta + .25, start + V((.3 + .15 * i, -.5, .5)))
        key(e, "location", ta + .55, V((.1 + .25 * i, .6 - .2 * i, .02)))
        key(e, "rotation_euler", ta, (0, 0, 0))
        key(e, "rotation_euler", ta + .55, (R(70 * (i + 1)), R(40), R(120 * i)))
    # Jule menatap pusar lalu mencolok (baris 6)
    J.pose("sit", SL.F(L(6, 0)))
    J.pose("colok_pusar", SL.F(L(6, .45)))
    J.expr("neutral", SL.F(t0))
    J.expr("cemberut", SL.F(L(5, 0)))
    J.expr("kaget", SL.F(L(6, .8)))
    key(P, '["colok"]', L(6, .7), 0.)
    key(P, '["colok"]', L(6, .8), 1.)
    key(P, '["spark"]', L(6, .78), 0.)
    key(P, '["spark"]', L(6, .82), 1.)
    key(P, '["spark"]', L(6, .95), 0.)
    co, tg = SL.camera(45)
    h = SL.head_world()
    hl = JPOS + V((.33, 0.0, .60))
    SL.cam_keys(co, tg, [(t0, hl + V((.12, -.1, .32)), hl, 45), (L(4, .5), hl + V((.16, -.14, .42)), hl, 45),
                         (L(4, 1), V((1.2, -.2, 1.6)), V((-1.1, 1.5, 1.5)), 26),
                         (L(5, .2), V((.9, .1, 1.3)), V((-.6, 1.4, .6)), 30), (L(5, 1), V((.9, .2, 1.2)), V((-.4, 1.0, .5)), 30),
                         (L(6, .4), h + V((1.1, -.1, -.2)), h + V((0, 0, -.25)), 35), (t1, pz + V((.75, -.3, .2)), pz, 45)])
    SL.save("S04")


# ======================================================================= S05
def S05():
    S, t0, t1 = SL.new_scene("S05")
    J, r, P, hp, pz, gl = kamar_base(t0, glow=0)
    jam_screen([(t0, "jam_2359.png"), (L(7, .05), "jam_0000.png")])
    hp_screen([(t0, "hp_002.png"), (L(7, .6), "hp_006.png"), (L(8, .3), "hp_012.png")])
    hp_on_lap(hp, t0)
    J.pose("sit")
    J.expr("kaget")
    tg_on = L(7, .45)
    for obj, path, v in ((P, '["glow"]', 1.), (r, '["glow"]', .6), (gl.data, "energy", 25.)):
        key(obj, path, t0, 0.)
        key(obj, path, tg_on - .2, 0.)
        key(obj, path, tg_on + .3, v)
    SL.blink(P, '["spark"]', tg_on, L(8, 0), .4, 1., .1)
    # kucing berkacamata di kasur
    SL.load_pendukung(["CHR_cat"])
    cat = bpy.data.objects["CAT_Root"]
    cat.location, cat.rotation_euler.z = (-1.55, .2, .52), R(70)
    bpy.data.collections["CAT_Kacamata"].hide_render = False
    cat["loaf"] = 1.
    # "kecerahan full": eksposur meledak lalu turun
    tf = L(8, .82)
    key(S.view_settings, "exposure", tf - .15, 0.)
    key(S.view_settings, "exposure", tf + .05, 4.)
    key(S.view_settings, "exposure", tf + .5, 0.)
    co, tg = SL.camera(35)
    h = SL.head_world()
    SL.cam_keys(co, tg, [(t0, pz + V((.4, -.05, .05)), pz, 40), (L(7, .5), V((.6, .2, 1.0)), JPOS + V((0, 0, .7)), 30),
                         (L(8, .3), V((.9, -.6, 1.3)), V((-1.2, .5, .7)), 24), (L(8, .95), V((.8, -.5, 1.25)), V((-1.3, .3, .65)), 24),
                         (t1 - .25, V((.8, -.4, 1.3)), V((-1.0, .6, .8)), 24), (t1, V((.9, .4, 1.5)), V((2.2, .5, 1.6)), 24)])
    SL.save("S05")


# ======================================================================= S06 tetangga
def S06():
    S, t0, t1 = SL.new_scene("S06")
    J, r, P, hp, pz, gl = kamar_base(t0, glow=1)
    r["glow"] = .6
    gl.data.energy = 25
    bpy.data.objects["SET_WindowSky"].hide_render = True
    J.pose("sit")
    J.expr("kaget")
    hp_on_lap(hp, t0)
    hp_screen([(t0, "hp_012.png"), (L(9, .7), "hp_006.png"), (L(10, .6), "hp_003.png")])
    # gang malam di luar jendela (x > 2)
    import backdrop_lib as BG  # noqa
    gang = bpy.data.collections.new("ENV_Gang")
    S.collection.children.link(gang)
    m_g = bpy.data.materials.new("Gang_Cor")
    m_g.use_nodes = True
    m_g.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.12, .12, .13, 1)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(6, .5, -.01))
    g = bpy.context.object
    g.scale = (8, 6, 1)
    g.data.materials.append(m_g)
    for i, (x, y) in enumerate([(5.5, 4.0), (9.5, 4.0), (5.5, -3.2), (9.5, -3.2)]):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, 1.4))
        h = bpy.context.object
        h.scale = (3.4, 2.4, 2.8)
        mh = bpy.data.materials.new(f"RumahGang{i}")
        mh.use_nodes = True
        mh.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = [(.5, .45, .35, 1), (.35, .45, .5, 1), (.5, .38, .38, 1), (.42, .48, .38, 1)][i]
        h.data.materials.append(mh)
    SL.light("LampuGang", "POINT", (5.5, .5, 2.8), None, 120, (1, .78, .5), .3)
    SL.light("LampuGang2", "POINT", (9, .5, 2.8), None, 80, (1, .78, .5), .3)
    # antrean tetangga membawa rice cooker
    SL.load_pendukung(["CHR_bapak", "CHR_ibu", "CHR_cat"])
    SL.append(r"D:\Anim\video\rice-cooker-matang\assets\rice_cooker_body.blend", ["ASSET_RiceCookerBody"])
    rc_src = bpy.data.collections["ASSET_RiceCookerBody"]
    rcr = bpy.data.objects["RC_Root"]
    bpk, ibu = bpy.data.objects["BPK_Root"], bpy.data.objects["IBU_Root"]
    bpk.location, bpk.rotation_euler.z = (3.1, .1, 0), R(-120)     # Pak RT di depan jendela
    ibu.location, ibu.rotation_euler.z = (3.6, .5, 0), R(-90)
    queue = [ibu]
    for i in range(3):
        src = "CHR_ibu" if i % 2 else "CHR_bapak"
        col, mp = SL.dup_collection(src, f"Tetangga{i}")
        root = next(n for o, n in mp.items() if o.name.endswith("_Root"))
        root.location = (4.5 + i * .9, .5 + (.1 if i % 2 else -.1), 0)
        root.rotation_euler.z = R(-90)
        queue.append(root)
    # rice cooker di depan tiap tetangga + kabel ke jendela
    def rc_at(name, loc, s=.55):
        col, mp = SL.dup_collection("ASSET_RiceCookerBody", name)
        rr = next(n for o, n in mp.items() if o.name == "RC_Root")
        rr.location, rr.scale = loc, (s, s, s)
        return rr
    rc_src.hide_render = True
    win = V((1.98, .5, 1.1))
    cu = bpy.data.curves.new("KabelTetangga", "CURVE")
    cu.dimensions, cu.bevel_depth = "3D", .006
    for q in queue:
        loc = V(q.location) + V((-.28, 0, .85))
        rc_at("RC_" + q.name, loc)
        sp = cu.splines.new("BEZIER")
        sp.bezier_points.add(2)
        for bp, p in zip(sp.bezier_points, [loc + V((0, 0, .05)), (loc + win) / 2 + V((0, 0, -.5)), win]):
            bp.co = p
            bp.handle_left_type = bp.handle_right_type = "AUTO"
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(1)
    for bp, p in zip(sp.bezier_points, [win, pz]):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    mk = bpy.data.materials.new("KabelTetangga_Plastic")
    mk.use_nodes = True
    mk.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.03, .03, .03, 1)
    cu.materials.append(mk)
    ko = bpy.data.objects.new("KabelTetangga", cu)
    S.collection.objects.link(ko)
    # kucing ikut antre dengan rice cooker mini
    cat = bpy.data.objects["CAT_Root"]
    cat.location, cat.rotation_euler.z = (7.4, .5, 0), R(180)
    bpy.data.collections["CAT_Kacamata"].hide_render = False
    rc_at("RC_Kucing", V((7.05, .5, .02)), .22)
    # Pak RT menancapkan tiga kabel (baris 10): tiga kabel tambahan muncul
    for i in range(3):
        c3 = bpy.data.curves.new(f"KabelRT{i}", "CURVE")
        c3.dimensions, c3.bevel_depth = "3D", .006
        sp = c3.splines.new("BEZIER")
        sp.bezier_points.add(1)
        a = V((2.6, .3 + i * .15, 1.0))
        for bp, p in zip(sp.bezier_points, [a, win + V((0, -.1 + i * .1, 0))]):
            bp.co = p
            bp.handle_left_type = bp.handle_right_type = "AUTO"
        c3.materials.append(mk)
        o = bpy.data.objects.new(f"KabelRT{i}", c3)
        S.collection.objects.link(o)
        key(o, "hide_render", t0, True, interp="CONSTANT")
        key(o, "hide_render", L(10, .2 + .15 * i), False, interp="CONSTANT")
    co, tg = SL.camera(28)
    SL.cam_keys(co, tg, [(t0, V((1.3, .5, 1.4)), V((3.0, .3, 1.1)), 24), (L(9, .5), V((1.2, .5, 1.6)), V((4.5, .5, 1.0)), 22),
                         (L(9, 1), V((4.0, -2.2, 2.2)), V((4.5, .5, .9)), 22), (L(10, .5), V((3.4, -1.4, 1.6)), V((2.7, .5, 1.1)), 26),
                         (t1, V((2.6, .5, 1.5)), V((1.0, .9, .9)), 26)])
    SL.save("S06")


# ======================================================================= S07 suara perut + INNAMAA + voice note
def S07():
    S, t0, t1 = SL.new_scene("S07")
    J, r, P, hp, pz, gl = kamar_base(t0, glow=0)
    J.pose("sit")
    J.expr("neutral", SL.F(t0))
    hp_on_lap(hp, t0)
    hp_screen([(t0, "hp_003.png"), (L(14, 0), "hp_min3.png"), (L(15, .3), "hp_003.png")])
    key(gl.data, "energy", t0, 3.)
    SL.blink(P, '["glow"]', L(12, .5), L(13, 1), .22, 1., .15)      # pusar berkedip seirama suara
    pel = bpy.data.objects["JULE_Pelvis"]
    SL.shake(pel, L(11, .1), L(11, 1), .006, .05)
    # INNAMAA: Jule panik, kucing shock
    J.pose("sit", SL.F(L(14, 0) - .1))
    J.pose("panik", SL.F(L(14, .2)))
    J.expr("kaget", SL.F(L(14, 0)))
    SL.load_pendukung(["CHR_cat"])
    cat = bpy.data.objects["CAT_Root"]
    cat.location, cat.rotation_euler.z = (-1.55, .2, .52), R(70)
    bpy.data.collections["CAT_Kacamata"].hide_render = False
    key(cat, '["puff"]', L(14, .3), 0.)
    key(cat, '["puff"]', L(14, .5), 1.)
    # gelembung voice note keluar dari pusar
    SL.load_props(["PROP_VoiceNote"])
    vn = bpy.data.objects["VN_Pivot"]
    vn.location = pz + V((.5, 0, .55))
    vn.rotation_euler.z = R(90)
    vn.scale = (.6, .6, .6)
    key(P, '["gelembung"]', L(15, 0), 0.)
    key(P, '["gelembung"]', L(15, .2), 1.)
    key(P, '["gelembung"]', t1 - .25, 1.)
    key(P, '["gelembung"]', t1, 1.6)
    SL.blink(P, '["wave"]', L(15, .1), t1, .16, .9, .3)
    co, tg = SL.camera(35)
    h = SL.head_world()
    cz = V(cat.location) + V((.2, 0, .35))
    SL.cam_keys(co, tg, [(t0, V((.9, .9, 1.0)), JPOS + V((0, 0, .6)), 32), (L(12, 0), V((.6, .9, .95)), pz, 38),
                         (L(13, 1), pz + V((.45, -.02, .05)), pz, 45), (L(14, 0) + .05, h + V((.9, 0, 0)), h, 40),
                         (L(14, .25), h + V((.45, 0, 0)), h, 50), (L(14, .6), cz + V((.6, -.55, .15)), cz, 50),
                         (L(15, .1), V((1.4, .95, 1.1)), vn.location, 30), (t1, vn.location + V((.6, 0, 0)), vn.location, 30)])
    SL.save("S07")


# ======================================================================= S08 sein + dapur
def S08():
    S, t0, t1 = SL.new_scene("S08")
    J, r, P, hp, pz, gl = kamar_base(t0, glow=.6)
    hp_on_lap(hp, t0)
    hp_screen([(t0, "hp_003.png"), (L(16, .7), "hp_saver.png")])
    J.pose("sit", SL.F(t0))
    head = bpy.data.objects["JULE_Head"]
    key(head, "rotation_euler", L(16, 0), (0, 0, 0))
    key(head, "rotation_euler", L(16, .3), (R(-25), 0, 0))       # menengadah ke jendela/langit
    J.expr("kaget", SL.F(t0))
    SL.blink(r, '["sein_L"]', L(16, .7), t1, .7, 1., 0.)
    # baris 17: berdiri, jalan, belok kanan, menabrak lemari pelan
    J.pose("idle", SL.F(L(17, 0)))
    key(r, "location", L(17, 0), JPOS + V((.35, 0, -.05)))
    key(r, "rotation_euler", L(17, 0), (0, 0, JROT))
    key(r, "location", L(17, .5), JPOS + V((1.0, -.6, -.05)))
    key(r, "rotation_euler", L(17, .5), (0, 0, JROT - R(90)))
    key(r, "location", L(17, .95), JPOS + V((1.0, -1.6, -.05)))
    key(r, "location", L(17, 1), JPOS + V((1.0, -1.55, -.05)))
    J.expr("cemberut", SL.F(L(17, .95)))
    # dapur jauh (x +20), disambung kilat oranye
    SL.append(SL.A / "sets_jule" / "SET_Interior_Jule.blend", ["ENV_Dapur"], ["INTERIOR_Root"])
    ir = bpy.data.objects["INTERIOR_Root"]
    ir.location = (20, 0, 0)
    for o in bpy.data.collections["ENV_Dapur"].all_objects:
        if o.parent is None:
            o.parent = ir
    SL.load_pendukung(["CHR_cat"])
    cat = bpy.data.objects["CAT_Root"]
    cat.location, cat.rotation_euler.z = (21.45, .95, 1.76), R(-120)
    cat["loaf"], cat["blink"] = 1., 1.
    sein = SL.light("SeinDapur", "POINT", (19.0, -.3, 1.5), None, 0, (1, .4, .05), .2)
    SL.blink(sein.data, "energy", L(18, 0) - .2, t1, .7, 160., 15.)
    co, tg = SL.camera(35)
    h = SL.head_world()
    tf = L(18, 0) - .25
    SL.cam_keys(co, tg, [(t0, h + V((1.0, -.2, -.1)), h, 35), (L(16, .6), h + V((.55, 0, 0)), h + V((0, 0, .02)), 50),
                         (L(17, 0), V((1.2, 1.2, 1.4)), JPOS + V((.6, -.5, .9)), 26), (tf, V((1.4, .8, 1.5)), JPOS + V((1.0, -1.5, .9)), 26),
                         (tf + .02, V((18.6, -1.2, 1.5)), V((21.4, .9, 1.7)), 28), (t1, V((19.4, -.8, 1.7)), V((21.4, .9, 1.8)), 34)])
    po, alpha = SL.portal_plane(co, (1, .45, .05), "KilatSein")
    SL.fade(alpha, tf - .15, 0.)
    SL.fade(alpha, tf, 1.)
    SL.fade(alpha, tf + .2, 0.)
    SL.fade(alpha, t1 - .2, 0.)
    SL.fade(alpha, t1, 1.)
    SL.save("S08")


# ======================================================================= S09 konter pagi
def S09():
    S, t0, t1 = SL.new_scene("S09")
    SL.append(SL.A / "sets_jule" / "SET_Konter.blend", ["ENV_Konter", "ENV_Konter_Latar"], ["KONTER_Root"])
    SL.world(name="BG_Langit_Siang")
    sun = SL.light("Matahari", "SUN", (0, 0, 10), None, 3.2, (1, .93, .82))
    sun.rotation_euler = (R(50), 0, R(30))
    J = SL.load_jule()
    r = J.root()
    J.pose("terkapar")
    J.expr("cemberut")
    r.location, r.rotation_euler = (.2, .9, .3), (R(-90), 0, R(80))
    r["glow"] = .8
    SL.blink(r, '["sein_L"]', t0, t1, .7, 1., 0.)
    SL.blink(r, '["sein_R"]', t0, t1, .7, 1., 0.)
    SL.load_pendukung(["CHR_ibu"])
    ibu = bpy.data.objects["IBU_Root"]
    ibu.location, ibu.rotation_euler.z = (1.4, .1, .18), R(120)
    flash = SL.light("FlashHP", "POINT", (1.2, .25, 1.4), None, 0, (1, 1, 1), .05)
    for k, tt in enumerate((L(19, .55), L(19, .68), L(19, .8))):
        key(flash.data, "energy", tt - .02, 0., interp="CONSTANT")
        key(flash.data, "energy", tt, 400., interp="CONSTANT")
        key(flash.data, "energy", tt + .06, 0., interp="CONSTANT")
    # bangkit di akhir segmen
    key(r, "rotation_euler", t1 - .8, (R(-90), 0, R(80)))
    key(r, "location", t1 - .8, (.2, .9, .3))
    key(r, "rotation_euler", t1, (0, 0, R(0)))
    key(r, "location", t1, (.2, .9, .18))
    J.pose("terkapar", SL.F(t1 - .8))
    J.pose("idle", SL.F(t1))
    co, tg = SL.camera(30)
    SL.cam_keys(co, tg, [(t0, V((.4, -1.0, 7.0)), V((.2, .9, .3)), 30), (L(19, .45), V((1.6, -1.6, 2.0)), V((.4, .7, .4)), 30),
                         (L(19, 1), V((-.4, -2.2, 1.7)), V((.3, .8, .45)), 30), (t1, V((-.3, -2.8, 1.5)), V((.2, 1.4, 1.0)), 28)])
    SL.save("S09")


# ======================================================================= S10 kelas
def S10():
    S, t0, t1 = SL.new_scene("S10")
    SL.append(r"D:\Anim\video\kalo-maneh-hamil-ban-stum\assets\env_sekolah\ENV_Sekolah.blend", ["ENV_Kelas"])
    SL.world("pagi")
    SL.light("Jendela", "AREA", (20.5, -1.5, 2.2), (25, -1.5, .8), 900, (1, .95, .85), 4)
    SL.light("Plafon", "AREA", (25, -1.5, 3.0), (25, -1.5, 0), 500, (1, 1, 1), 5)
    bpy.context.view_layer.update()
    chairs = [o for o in bpy.data.objects if o.name.startswith("Kelas_Kursi")]

    def seat(o):
        bb = [o.matrix_world @ V(v) for v in o.bound_box]
        return V((sum(v.x for v in bb) / 8, sum(v.y for v in bb) / 8, max(v.z for v in bb)))
    seats = [seat(c) for c in chairs]
    back_row = sorted([p for p in seats if p.y < 0], key=lambda p: p.x)
    front_row = sorted([p for p in seats if p.y > 0], key=lambda p: p.x)
    back = back_row[2]
    J = SL.load_jule()
    r = J.root()
    J.pose("live")
    J.expr("ketawa")
    r["glow"] = .5
    r.location, r.rotation_euler.z = back + V((0, .05, -.42)), R(180)
    import jule_api  # noqa
    SL.load_props(["PROP_HP"])
    hp = SL.group_root("PROP_HP", "HP")
    h = SL.head_world()
    hp.location = h + V((-.05, .3, -.1))
    hp.rotation_euler = (0, 0, R(180))
    hp_screen([(t0, "hp_live.png")])
    # kucing berseragam di kursi sebelah
    SL.load_pendukung(["CHR_cat", "CHR_bapak", "CHR_ibu"])
    cat = bpy.data.objects["CAT_Root"]
    nb = back_row[3]
    cat.location, cat.rotation_euler.z = nb + V((0, 0, .0)), R(90)
    bpy.data.collections["CAT_Seragam"].hide_render = False
    # teman sekelas = bapak/ibu dipakai sebagai siswa? tidak: pakai Maneh dari begadang
    SL.append(r"D:\Anim\video\begadang-subuh\assets\characters_begadang.blend", ["CHR_maneh"])
    import build_characters as BC  # noqa
    for o in bpy.data.objects:
        if o.get("chr") == "MANEH" and o.get("fx") in ("headset", "eyebag1", "eyebag2", "eyebag3"):
            o.hide_render = True
    BC.apply_pose("MANEH", "sit")
    BC.set_expression("MANEH", "neutral")
    m = bpy.data.objects["MANEH_Root"]
    front = [front_row[2], front_row[0], front_row[1], front_row[3]]
    m.location, m.rotation_euler.z = front[0] + V((0, .05, -.42)), R(180)
    mh = bpy.data.objects["MANEH_Head"]
    key(mh, "rotation_euler", L(20, .3), (0, 0, 0))
    key(mh, "rotation_euler", L(20, .55), (0, 0, R(150)))
    clones = []
    for i, p in enumerate(front[1:4]):
        col, mp = SL.dup_collection("CHR_maneh", f"Teman{i}")
        rr = next(n for o, n in mp.items() if o.name == "MANEH_Root")
        rr.location = p + V((0, .05, -.42))
        hd = next(n for o, n in mp.items() if o.name == "MANEH_Head")
        key(hd, "rotation_euler", L(20, .35 + .08 * i), (0, 0, 0))
        key(hd, "rotation_euler", L(20, .6 + .08 * i), (0, 0, R(-150 if i % 2 else 150)))
    for n in ("CHR_bapak", "CHR_ibu"):
        bpy.data.collections[n].hide_render = True
    co, tg = SL.camera(30)
    SL.cam_keys(co, tg, [(t0, back + V((2.4, 2.9, 1.5)), back + V((0, .6, .7)), 26), (L(20, .5), back + V((1.6, 2.2, 1.3)), back + V((0, .4, .8)), 28),
                         (t1, back + V((1.0, 1.5, 1.2)), back + V((0, 0, .95)), 34)])
    SL.save("S10")


# ======================================================================= S11 tukang servis
def S11():
    S, t0, t1 = SL.new_scene("S11")
    SL.world("malam")
    SL.append(SL.A / "sets_jule" / "SET_Interior_Jule.blend", ["ENV_MejaServis"], ["INTERIOR_Root"])
    ir = bpy.data.objects["INTERIOR_Root"]
    for o in bpy.data.collections["ENV_MejaServis"].all_objects:
        if o.parent is None:
            o.parent = ir
    ox = 8.
    J = SL.load_jule()
    r = J.root()
    J.pose("sit")
    J.expr("cemberut")
    r["glow"] = .3
    r.location, r.rotation_euler.z = (ox - 1.2, .45, .0), R(-15)
    kl = bpy.data.objects["JULE_Knee_L"]
    for k in range(3):
        tk = L(21, .15 + .12 * k)
        key(kl, "rotation_euler", tk, kl.rotation_euler.copy())
        key(kl, "rotation_euler", tk + .1, V(kl.rotation_euler) + V((R(-35), 0, 0)))
    SL.load_props(["PROP_Nota", "PROP_HP"])
    nota = SL.group_root("PROP_Nota", "NOTA")
    key(nota, "location", L(21, .55), V((ox + .1, 1.6, .9)))
    key(nota, "location", L(21, .8), V((ox - .45, 1.0, .82)))
    nota.rotation_euler.z = R(25)
    hp = SL.group_root("PROP_HP", "HP")
    hp.location, hp.rotation_euler = (ox + .2, 1.1, .815), (R(-90), 0, R(10))
    hp_screen([(t0, "hp_088.png"), (L(21, .7), "hp_099.png")])
    SL.load_pendukung(["CHR_bapak", "CHR_ibu"])
    for n, xy in (("BPK_Root", (ox - 2.0, -.4)), ("IBU_Root", (ox - 2.55, -.15))):
        o = bpy.data.objects[n]
        o.location, o.rotation_euler.z = (*xy, 0), R(-60)
    for rig in ("BPK_Rig", "IBU_Rig"):
        rg = bpy.data.objects[rig]
        pb = rg.pose.bones["head"]
        pb.rotation_mode = "XYZ"
        t = L(21, .5)
        s = 1
        while t < t1:
            pb.rotation_euler = (0, 0, R(18 * s))
            pb.keyframe_insert("rotation_euler", frame=SL.F(t))
            t += .3
            s = -s
    co, tg = SL.camera(30)
    SL.cam_keys(co, tg, [(t0, V((ox + .6, -2.6, 1.5)), V((ox - 1.0, .4, .8)), 26), (L(21, .5), V((ox - .4, -1.4, 1.0)), V((ox - 1.2, .45, .5)), 30),
                         (L(21, .85), V((ox - .3, .2, 1.4)), V((ox - .45, 1.0, .82)), 40), (t1, V((ox + .1, .7, 1.05)), V((ox + .2, 1.1, .815)), 45)])
    SL.save("S11")


# ======================================================================= S12 jam 7 + loop
def S12():
    S, t0, t1 = SL.new_scene("S12")
    J, r, P, hp, pz, gl = kamar_base(t0, glow=0)
    bpy.data.objects["LGT_Morning"].hide_render = False
    bpy.data.objects["LGT_MorningFill"].hide_render = False
    jam_screen([(t0, "jam_0700.png")])
    hp_screen([(t0, "hp_100_kemarin.png"), (L(23, .05), "hp_001.png")])
    hp_on_lap(hp, t0)
    J.pose("sit")
    J.expr("neutral", SL.F(t0))
    J.expr("kaget", SL.F(L(22, .7)))
    J.expr("cemberut", SL.F(L(23, .2)))
    J.pose("sit", SL.F(L(23, .3)))
    J.pose("colok_pusar", SL.F(L(23, .55)))
    key(P, '["colok"]', t0, 0.)
    key(P, '["colok"]', L(23, .6), 0.)
    key(P, '["colok"]', L(23, .7), 1.)
    for obj, path, v in ((P, '["glow"]', 1.), (r, '["glow"]', .35), (gl.data, "energy", 8.)):
        key(obj, path, L(23, .7), 0.)
        key(obj, path, L(23, .85), v)
    J.pose("sit", SL.F(t1 - .3))
    SL.blink(P, '["spark"]', L(23, .7), t1, .5, 1., .2)
    co, tg = SL.camera(45)
    hl = JPOS + V((.33, 0.0, .60))
    # akhir = komposisi frame 1 S01 (loop)
    SL.cam_keys(co, tg, [(t0, hl + V((.12, -.1, .3)), hl, 45), (L(22, .8), hl + V((.1, -.08, .22)), hl, 50),
                         (L(23, .4), V((.6, .5, 1.1)), JPOS + V((0, 0, .7)), 35), (t1, pz + V((.38, -.04, .06)), pz, 50)])
    SL.save("S12")


SEGS = ["S01", "S02", "S03", "S04", "S05", "S06", "S07", "S08", "S09", "S10", "S11", "S12"]
for s in (ARGS or SEGS):
    globals()[s]()
