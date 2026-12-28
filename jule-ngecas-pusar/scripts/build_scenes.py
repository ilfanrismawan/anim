"""Scene blocking naskah v3 -> scenes/Sxx.blend (frame global, 60 fps, 1080x1920).
blender -b --factory-startup --python-exit-code 1 -P scripts/build_scenes.py -- S01 S04 ...   (kosong = semua)
Timing dari scripts/timing.json; waktu selalu lewat L(baris, 0..1). Arsip builder v2: build_scenes_v2.py (butuh timing_v2.json)."""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector as V

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scene_lib as SL  # noqa: E402
import v3_lib as K  # noqa: E402
import extra_props as XP  # noqa: E402
from scene_lib import L, key, R  # noqa: E402

ARGS = [a for a in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []) if a.startswith("S")]


# ======================================================================= dasar kamar
def kamar(t0, preset="malam", abel_pose="sit_hp", glow=1.0, cables=True, solo=False):
    SL.world("malam" if preset == "malam" else "pagi")
    K.load_kamar(preset)
    if solo:
        K.cast_boys(("ABEL",))
        cables = False
        J = None
    else:
        K.cast_boys()
        J = K.load_jule()
        K.make_pusar("ASEP")
        K.lie("JULE")
        K.lie("ASEP")
        K.expr("JULE", "tidur")
        K.expr("ASEP", "tidur")
        K.snap_pusar_down("JULE")
        K.snap_pusar_down("ASEP")
    K.sit("ABEL", abel_pose)
    SL.load_props(["PROP_HP", "PROP_JamDinding"])
    hp = SL.group_root("PROP_HP", "HP")
    hp.scale = (1.4, 1.4, 1.4)
    hl = hp_hand(hp, t0)
    jam = SL.group_root("PROP_JamDinding", "JAM")
    jam.location, jam.rotation_euler, jam.scale = (-1.38, 1.95, 2.05), (0, 0, 0), (1.3, 1.3, 1.3)
    out = dict(J=J, hp=hp, jam=jam, P=None, cab=[], hl=hl)
    if cables:
        _, _, tj = K.kabel_prop("JULE")
        _, _, ta = K.kabel_prop("ASEP")
        out["P"] = bpy.data.objects["PROPS_Root"]
        out["P"]["glow"], out["P"]["colok"], out["P"]["spark"] = glow, 1., 0.
        bpy.context.view_layer.update()
        out["cab"] = [K.hooked_cable("Kabel_Jule", tj, hp, mid=V((-1.0, -.35, .16))),
                      K.hooked_cable("Kabel_Asep", ta, hp, mid=V((0.0, -.35, .16)))]
        out["tails"] = (tj, ta)
    if J is not None:
        bpy.data.objects["JULE_Root"]["glow"] = .25 * glow
    return out


def hp_hand(hp, t, P="ABEL"):
    h = K.head(P)
    key(hp, "location", t, h + V((0, -.30, -.38)))
    key(hp, "rotation_euler", t, (R(-55), 0, R(180)))  # layar menghadap ke atas-belakang, ke wajah Abel (POV bahu)
    return h + V((0, -.30, -.38))


def hp_floor(hp, t, x=-.5):
    key(hp, "location", t, V((x, -.55, .16)))
    key(hp, "rotation_euler", t, (R(-90), 0, 0))       # layar menghadap atas


def hp_screen(seq, emit=1.4):
    return SL.screen_sequence(bpy.data.materials["Layar_HP"], "LayarHP", seq, emit=emit)


def jam_screen(seq):
    return SL.screen_sequence(bpy.data.materials["Jam_Layar"], "LayarJam", seq, emit=3)


def pz(P):
    return K.wpos(f"{P}_Pusar")


# ======================================================================= S01
def S01():
    S, t0, t1 = SL.new_scene("S01")
    B = kamar(t0)
    hp_floor(B["hp"], t0, -1.05)
    hp_screen([(t0, "v3_hp_001.png")])
    jam_screen([(t0, "jam_0700.png")])
    SL.blink(B["P"], '["spark"]', t0, t1, .5, 1., .2)
    p = pz("JULE")
    co, tg = SL.camera(45)
    SL.cam_keys(co, tg, [(t0, p + V((-.28, .30, .30)), p + V((0, -.04, .02)), 40), (t1, p + V((-.36, .40, .40)), p + V((.02, -.1, 0)), 35)])
    SL.save("S01")


# ======================================================================= S02 x-ray + label Kkajhe
def S02():
    S, t0, t1 = SL.new_scene("S02")
    SL.world("void")
    SL.load_props(["FX_XrayBaterai"])
    P = bpy.data.objects["PROPS_Root"]
    bpy.data.objects["Xray_Pivot"].location = (0, 0, 0)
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
    key(P, '["baterai"]', L(2, .1), 0.)
    key(P, '["baterai"]', L(2, .6), 1.)
    key(P, '["globe_spin"]', t0, 0.)
    key(P, '["globe_spin"]', t1, 1.4)
    SL.all_interp(P, "LINEAR", '["globe_spin"]')
    # "jadi power bank": tubuh x-ray mengecil, power bank besar muncul di tempatnya, LED mengisi
    tp = 6.40
    xp = bpy.data.objects["Xray_Pivot"]
    key(xp, "scale", tp, (1., 1., 1.))
    key(xp, "location", tp, (0., 0., 0.))
    key(xp, "scale", tp + .16, (0., 0., 0.))
    key(xp, "location", tp + .16, (0., 0., 1.))
    key(s, "scale", tp, tuple(s.scale))
    key(s, "scale", tp + .16, (0., 0., 0.))
    pb, leds, _ = XP.powerbank("PBXray", (0, -.02, .68), 1.1)
    pb.rotation_euler.z = R(8)
    key(pb, "scale", tp + .06, (0., 0., 0.))
    key(pb, "scale", tp + .22, (1.25, 1.25, 1.25))
    key(pb, "scale", tp + .32, (1.1, 1.1, 1.1))
    XP.led_isi(leds, tp + .3, t1, key)
    lab = K.ctrl_free(K.load_v3(["PROP_LabelKkajhe"])["PROP_LabelKkajhe"])
    lab.location = (.16, -.3, 1.47)
    key(lab, "scale", L(2, .7), (0., 0., 0.))
    key(lab, "scale", L(2, .82), (1.15, 1.15, 1.15))
    key(lab, "scale", L(2, .9), (1., 1., 1.))
    SL.light("Key", "AREA", (1.2, -1.5, 1.6), (0, 0, 1), 60, (.6, .8, 1), 1.5)
    # Kkajhe = petinju (generik, bukan wajah orang asli): muncul di "berkapasitas", meninju ke kamera di "Kkajhe"
    tb, tk = L(2, .72), L(2, .85)
    pr, kan, kiri, _ = XP.petinju("Petinju", (.4, -.05, .63), .36)
    pr.rotation_euler.z = R(-28)               # menghadap tubuh x-ray, meninju ke arah baterai
    key(pr, "scale", tb - .01, (0., 0., 0.))
    key(pr, "scale", tb + .14, (.42, .42, .42))
    key(pr, "scale", tb + .22, (.36, .36, .36))
    SL.blink(pr, "location", tb + .22, t1, .28, V((.4, -.05, .65)), V((.4, -.05, .63)))
    XP.pukul(kiri, tb + .25, tb + .42, tb + .55, key, (.05, -.3, .02))
    XP.pukul(kan, tk - .2, tk, tk + .35, key, (0, -.3, .03))
    SL.light("KeyTinju", "AREA", (1.1, -1.3, 1.5), (.4, 0, 1.0), 45, (1, .9, .8), 1.)
    fl = SL.light("FlashTinju", "POINT", (.18, -.3, 1.0), None, 0, (.7, .85, 1), .1)
    for t, e in ((tk - .01, 0), (tk + .02, 60), (tk + .2, 0)):
        key(fl.data, "energy", t, e)
    co, tg = SL.camera(35)
    SL.cam_keys(co, tg, [(t0, (0, -.18, .9), (0, 0, .9), 35), (L(2, .45), (.15, -.75, 1.0), (0, 0, .98), 35),
                         (L(2, .66), (.1, -1.15, 1.06), (.08, 0, 1.03), 35), (tb + .2, (.18, -1.8, 1.1), (.18, 0, 1.06), 35),
                         (tk, (.18, -1.65, 1.1), (.18, 0, 1.06), 35), (t1, (.2, -1.55, 1.12), (.2, 0, 1.07), 35)])
    po, alpha = SL.portal_plane(co)
    SL.fade(alpha, t0, 1.)
    SL.fade(alpha, t0 + .25, 0.)
    SL.save("S02")


# ======================================================================= S03 Abel
def S03():
    S, t0, t1 = SL.new_scene("S03")
    B = kamar(t0, abel_pose="sit_cool")
    hp_floor(B["hp"], t0)
    hp_screen([(t0, "v3_hp_001.png")])
    jam_screen([(t0, "jam_0700.png")])
    K.expr("ABEL", "neutral", t0)
    K.expr("ABEL", "ketawa", L(3, .6))
    h = K.head("ABEL")
    co, tg = SL.camera(40)
    SL.cam_keys(co, tg, [(t0, h + V((.15, -1.7, -.15)), h + V((0, 0, -.25)), 35), (L(3, .6), h + V((.05, -1.0, -.05)), h + V((0, 0, -.1)), 40),
                         (t1, h + V((0, -.8, 0)), h, 45)])
    SL.save("S03")


# ======================================================================= S04 HP 1%, jam, foto Jule, colok
def S04():
    S, t0, t1 = SL.new_scene("S04")
    B = kamar(t0, glow=0.)
    hp, P = B["hp"], B["P"]
    hp_screen([(t0, "v3_hp_001.png"), (L(6, .9), "v3_hp_002.png")])
    jam_screen([(t0, "jam_0700.png")])
    K.expr("ABEL", "cemberut", t0)
    # foto Jule di dinding atas nakas
    f = K.ctrl_free(K.load_v3(["PROP_Foto"])["PROP_Foto"])
    f.location, f.scale = (-0.55, 1.955, 1.2), (1.6, 1.6, 1.6)
    f.rotation_euler.z = R(4)
    # baris 6: HP diletakkan di lantai, Abel mencolok kabel ke puser Jule & Asep
    hp_hand(hp, L(6, .05))
    hp_floor(hp, L(6, .3))
    K.pose("ABEL", "sit_hp", L(6, .1))
    K.pose("ABEL", "sit_colok", L(6, .4))
    K.expr("ABEL", "ketawa", L(6, .4))
    for c in B["cab"]:
        key(c, "hide_render", t0, True, interp="CONSTANT")
        key(c, "hide_render", L(6, .35), False, interp="CONSTANT")
    key(P, '["colok"]', t0, 0.)
    key(P, '["colok"]', L(6, .55), 0.)
    key(P, '["colok"]', L(6, .65), 1.)
    key(P, '["spark"]', L(6, .63), 0.)
    key(P, '["spark"]', L(6, .68), 1.)
    key(P, '["spark"]', L(6, .85), 0.)
    co, tg = SL.camera(40)
    hl = B["hl"]
    SL.cam_keys(co, tg, [(t0, hl + V((.15, .12, .30)), hl, 45), (L(4, .5), hl + V((.12, .1, .25)), hl, 50),
                         (L(4, .62), V((0.2, .3, 1.7)), V((-1.38, 1.95, 2.0)), 30), (L(4, .85), V((0.4, .3, 1.6)), V((2.0, .5, 1.6)), 30),
                         (L(5, .1), V((-.35, .6, 1.25)), V((-.55, 1.95, 1.2)), 35), (L(5, .7), V((-.5, 1.3, 1.2)), V((-.55, 1.95, 1.2)), 40),
                         (L(6, .1), V((-.5, -2.0, 1.9)), V((-.5, .15, .3)), 26), (t1, V((-.7, -1.4, 1.5)), V((-.9, .1, .35)), 30)])
    SL.save("S04")


# ======================================================================= S05 puser Jule nyala, silau, spakbor, guling ngambek
def S05():
    S, t0, t1 = SL.new_scene("S05")
    B = kamar(t0, glow=0.)
    hp, P = B["hp"], B["P"]
    hp_floor(hp, t0)
    hp_screen([(t0, "v3_hp_002.png"), (L(8, .2), "v3_hp_003.png" if False else "hp_003.png")])
    jam_screen([(t0, "jam_0700.png")])
    J = bpy.data.objects["JULE_Root"]
    gl = SL.light("PusarFill", "POINT", pz("JULE") + V((0, -.1, .3)), None, 0, (1, .45, .55), .1)
    ton = L(7, .5)
    for obj, path, v in ((P, '["glow"]', 1.), (J, '["glow"]', .6), (gl.data, "energy", 30.)):
        key(obj, path, t0, 0.)
        key(obj, path, ton - .2, 0.)
        key(obj, path, ton + .3, v)
    SL.blink(P, '["spark"]', ton, t1, .45, 1., .15)
    tf = L(8, .38)
    key(S.view_settings, "exposure", tf - .15, 0.)
    key(S.view_settings, "exposure", tf + .05, 4.)
    key(S.view_settings, "exposure", tf + .45, 0.)
    # spakbor mulus muncul berkilau di kaki kasur Jule
    ts0, ts1 = 37.40, 39.05                  # "spakbor mulus"
    MX = V((30, 0, 0))
    mt, spb, _ = XP.motor("MotorMatic", MX, 1.)
    lt = XP.clay("Studio_Lantai", (45, 45, 55), .5)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=2.2, depth=.02, location=MX + V((0, 0, -.01)))
    fl_ = bpy.context.object
    fl_.data.materials.append(lt)
    SL.light("StudioKey", "AREA", tuple(MX + V((-1.2, -1.6, 2.2))), tuple(MX + V((-.5, 0, .4))), 500, (1, .95, .9), 1.5)
    SL.light("StudioRim", "AREA", tuple(MX + V((-1.8, 1.2, 1.4))), tuple(MX + V((-.6, 0, .4))), 300, (.7, .8, 1), 1.)
    kl = SL.light("KilauSpakbor", "POINT", tuple(MX + V((-.75, -.55, .7))), None, 0, (1, 1, 1), .05)
    key(kl, "location", ts0 + .2, MX + V((-.35, -.5, .7)))
    key(kl, "location", ts0 + 1.1, MX + V((-1.0, -.5, .45)))
    SL.blink(kl.data, "energy", ts0 + .2, ts1, .22, 150., 30.)
    kb = SL.light("KilauBintang", "POINT", tuple(MX + V((-.62, -.15, .58))), None, 0, (1, 1, 1), .02)
    for t, e in ((37.62, 0), (37.70, 200), (37.85, 0), (38.10, 0), (38.18, 200), (38.32, 0)):
        key(kb.data, "energy", t, e)
    # guling ngambek di samping Jule
    SL.append(K.MIE + r"\prop_bolster_ngambek_wc.blend", ["PROP_Bolster_Ngambek_WC"])
    gr = bpy.data.objects["BOLSTER_WC_Root"]
    gr.location, gr.scale = (-0.98, .3, .17), (.45, .45, .45)
    key(gr, "rotation_euler", L(8, .8), (0, 0, R(0)))
    key(gr, "rotation_euler", L(8, .95), (0, 0, R(160)))     # memalingkan badan: ngambek
    p = pz("JULE")
    co, tg = SL.camera(40)
    SL.cam_keys(co, tg, [(t0, p + V((.30, -.22, .17)), p + V((0, 0, .05)), 45), (L(7, .8), p + V((.5, -.9, .8)), p + V((0, -.1, 0)), 32),
                         (ts0 - .02, p + V((.45, -.85, .75)), p + V((0, -.1, 0)), 32),
                         (ts0, MX + V((-1.2, -3.3, 1.0)), MX + V((-.15, 0, .55)), 32), (37.66, MX + V((-1.35, -2.4, .8)), MX + V((-.5, 0, .45)), 32),
                         (ts1, MX + V((-1.5, -1.5, .62)), MX + V((-.62, 0, .42)), 32),
                         (ts1 + 1 / 60, V((-1.25, -.75, 1.15)), V((-.98, .3, .25)), 32), (L(8, 1), V((-1.2, -.65, 1.05)), V((-.98, .32, .25)), 35),
                         (t1, V((1.0, .2, 1.4)), V((2.2, .5, 1.5)), 26)])
    SL.save("S05")


# ======================================================================= gang luar jendela (S06, S08)
def gang(t0, wowo_loc=(3.2, .2, 0)):
    bpy.data.objects["SET_WindowSky"].hide_render = True
    col = bpy.data.collections.new("ENV_Gang")
    bpy.context.scene.collection.children.link(col)
    m_g = bpy.data.materials.new("Gang_Cor")
    m_g.use_nodes = True
    m_g.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.12, .12, .13, 1)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(7, .5, -.01))
    g = bpy.context.object
    g.scale = (10, 9, 1)
    g.data.materials.append(m_g)
    for i, (x, y) in enumerate([(6.0, 4.4), (10.0, 4.4), (6.0, -3.6), (10.0, -3.6)]):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, 1.4))
        h = bpy.context.object
        h.scale = (3.4, 2.4, 2.8)
        mh = bpy.data.materials.new(f"RumahGang{i}")
        mh.use_nodes = True
        mh.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = [(.5, .45, .35, 1), (.35, .45, .5, 1), (.5, .38, .38, 1), (.42, .48, .38, 1)][i]
        h.data.materials.append(mh)
    SL.light("LampuGang", "POINT", (5.0, .5, 2.8), None, 150, (1, .78, .5), .3)
    SL.light("LampuGang2", "POINT", (8.5, .5, 2.8), None, 120, (1, .78, .5), .3)
    T = K.load_v3(["SET_TendaSunat", "PROP_PowerBank", "PROP_Petir"])
    tenda = K.ctrl_free(T["SET_TendaSunat"])
    tenda.location, tenda.rotation_euler.z = (5.4, .5, 0), R(-90)
    SL.light("LampuTenda", "AREA", (5.4, .5, 2.4), (5.4, .5, 0), 200, (1, .85, .6), 2.5)
    SL.append(K.MIE + r"\pak_wowo\CHR_PakWowo.blend", ["CHR_PakWowo"])
    w = bpy.data.objects["WOWO_Root"]
    w.location, w.rotation_euler.z = wowo_loc, R(-90)
    for o in bpy.data.collections.get("PROP_Centong", bpy.data.collections.new("x")).all_objects:
        o.hide_render = True
    return T, w


# ======================================================================= S06 tetangga + power bank Thor, Pak Wowo sunatan
def S06():
    S, t0, t1 = SL.new_scene("S06")
    B = kamar(t0, glow=1.)
    bpy.data.objects["JULE_Root"]["glow"] = .6
    hp_floor(B["hp"], t0)
    hp_screen([(t0, "hp_003.png")])
    jam_screen([(t0, "jam_0700.png")])
    T, w = gang(t0)
    SL.load_pendukung(["CHR_bapak", "CHR_ibu"])
    bpk, ibu = bpy.data.objects["BPK_Root"], bpy.data.objects["IBU_Root"]
    bpk.location, bpk.rotation_euler.z = (3.9, -.6, 0), R(-110)
    ibu.location, ibu.rotation_euler.z = (4.4, .1, 0), R(-90)
    queue = [bpk, ibu]
    for i in range(3):
        src = "CHR_ibu" if i % 2 else "CHR_bapak"
        col, mp = SL.dup_collection(src, f"Tetangga{i}")
        r = next(n for o, n in mp.items() if o.name.endswith("_Root"))
        r.location = (5.2 + i * .8, -.9 + (.25 if i % 2 else 0), 0)
        r.rotation_euler.z = R(-100)
        queue.append(r)
    pb_src = T["PROP_PowerBank"]
    pt_src = T["PROP_Petir"]
    win = V((1.98, .5, 1.1))
    mk = bpy.data.materials.new("KabelTetangga_Plastic")
    mk.use_nodes = True
    mk.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.03, .03, .03, 1)
    for k, q in enumerate(queue):
        loc = V(q.location) + V((-.3, 0, 1.0))
        pb, leds, _ = XP.powerbank(f"PBT{k}", loc + V((0, -.05, -.15)), .6, kabel=False)
        pb.rotation_euler.z = R(-90)
        XP.led_isi(leds, 46.6 + .07 * k, t1, key)
        col2, mp2 = SL.dup_collection("PROP_Petir", f"PT_{k}")
        pt = next(n for o, n in mp2.items() if o.name.endswith("_Ctrl"))
        pt.parent = None
        pt.location = loc + V((0, -.05, .2))
        pt.scale = (.6, .6, .6)
        SL.blink(pt, "rotation_euler", t0 + .1 * k, t1, .2, V((0, 0, R(20))), V((0, 0, R(-20))))
        cu = bpy.data.curves.new(f"KabelTetangga{k}", "CURVE")
        cu.dimensions, cu.bevel_depth = "3D", .006
        sp = cu.splines.new("BEZIER")
        sp.bezier_points.add(2)
        for bp, p in zip(sp.bezier_points, [loc, (loc + win) / 2 + V((0, 0, -.6)), win]):
            bp.co = p
            bp.handle_left_type = bp.handle_right_type = "AUTO"
        cu.materials.append(mk)
        o = bpy.data.objects.new(f"KabelTetangga{k}", cu)
        S.collection.objects.link(o)
    for c in ("PROP_PowerBank", "PROP_Petir"):
        for o in bpy.data.collections[c].all_objects:
            o.hide_render = True
    # "kekuatan Thor": awan badai -> palu godam turun berputar -> petir ke palu lalu ke semua power bank
    tt = L(9, .74)                          # "pake"
    th = 48.02                              # "Thor"
    awan, m_aw, _ = XP.awan_badai("AwanBadai", (5.0, .6, 6.6), 1.)
    key(awan, "scale", tt - .3, (0., 0., 0.))
    key(awan, "scale", tt + .1, (1., 1., 1.))
    palu, _, _ = XP.palu_petir("PaluPetir", (5.0, -.6, 6.0), 1.7)
    key(palu, "location", tt, V((5.0, -.6, 6.3)))
    key(palu, "location", th, V((5.0, -.6, 3.85)))
    key(palu, "location", th + .12, V((5.0, -.6, 4.0)))
    key(palu, "location", t1, V((5.0, -.6, 4.1)))
    pl = SL.light("LampuPalu", "AREA", (3.8, -2.4, 4.6), (5.0, -.6, 4.4), 300, (.8, .9, 1), 1.5)
    key(palu, "rotation_euler", tt, (0, 0, 0))
    key(palu, "rotation_euler", th, (0, R(-720), 0))
    key(palu, "rotation_euler", th + .15, (0, R(-725), 0))
    m_k = XP.clay("Kilat_Emit", (200, 230, 255), .3, emit=25)
    kcol = XP.newcol("KilatThor")
    hk = V((5.0, -.6, 4.75))
    ks = [XP.kilat("Kilat_Awan", (5.0, .3, 6.3), hk + V((0, 0, .25)), kcol, m_k, 11, .07, 8, .3)]
    for k, q in enumerate(queue):
        ks.append(XP.kilat(f"Kilat_PB{k}", hk + V((0, 0, -1.0)), V(q.location) + V((-.3, 0, 1.05)), kcol, m_k, 20 + k, .035, 9, .22))
    for i, o in enumerate(ks):
        key(o, "hide_render", t0, True, interp="CONSTANT")
        on = th + (0 if i == 0 else .05)
        for j in range(7):                   # kedip-kedip
            key(o, "hide_render", on + j * .1, False, interp="CONSTANT")
            key(o, "hide_render", on + j * .1 + .06, j % 3 == 2, interp="CONSTANT")
        key(o, "hide_render", on + .75, True, interp="CONSTANT")
    fl = SL.light("FlashThor", "POINT", tuple(hk), None, 0, (.75, .85, 1), .3)
    for t, e in ((th - .01, 0), (th + .02, 9000), (th + .15, 2500), (th + .25, 7000), (th + .8, 0)):
        key(fl.data, "energy", t, e)
    # Pak Wowo: tiga kabel (baris 10)
    for i in range(3):
        c3 = bpy.data.curves.new(f"KabelWowo{i}", "CURVE")
        c3.dimensions, c3.bevel_depth = "3D", .008
        sp = c3.splines.new("BEZIER")
        sp.bezier_points.add(1)
        a = V(w.location) + V((-.2, -.15 + i * .15, 1.0))
        for bp, p in zip(sp.bezier_points, [a, win + V((0, -.12 + i * .12, .05))]):
            bp.co = p
            bp.handle_left_type = bp.handle_right_type = "AUTO"
        c3.materials.append(mk)
        o = bpy.data.objects.new(f"KabelWowo{i}", c3)
        S.collection.objects.link(o)
        key(o, "hide_render", t0, True, interp="CONSTANT")
        key(o, "hide_render", L(10, .15 + .15 * i), False, interp="CONSTANT")
    key(w, '["smile"]', L(10, 0), 0.)
    key(w, '["smile"]', L(10, .5), 1.)
    th0, th1 = 43.30, 44.45
    sk = bpy.data.materials["Clay_Skin_ABEL"].copy()
    sk.name = "Clay_Skin_ABEL_Hurung"
    bs = sk.node_tree.nodes["Principled BSDF"].inputs
    bs["Emission Color"].default_value = (1, .85, .55, 1)
    for t, e in ((th0 - .01, 0.), (th0 + .1, 0.), (th0 + .16, 3.), (th1 - .1, 2.5), (th1, 0.)):
        key(bs["Emission Strength"], "default_value", t, e)
    for n in ("ABEL_HeadMesh", "ABEL_Ear_L", "ABEL_Ear_R"):
        bpy.data.objects[n].material_slots[0].material = sk
    K.expr("ABEL", "kaget", th0 + .1)
    hA = K.head("ABEL")
    fa = SL.light("WajahHurung", "POINT", tuple(hA + V((0, -.35, .05))), None, 0, (1, .85, .55), .2)
    for t, e in ((th0 + .1, 0), (th0 + .16, 60), (th1 - .1, 50), (th1, 0)):
        key(fa.data, "energy", t, e)
    co, tg = SL.camera(26)
    wl = V(w.location)
    SL.cam_keys(co, tg, [(t0, V((1.2, .5, 1.45)), V((3.5, .2, 1.1)), 24), (th0 - .02, V((1.3, .5, 1.5)), V((3.9, .1, 1.08)), 24),
                         (th0, hA + V((0, -.8, .05)), hA + V((0, 0, -.02)), 45), (th1, hA + V((0, -.65, .05)), hA + V((0, 0, -.02)), 45),
                         (th1 + 1 / 60, V((1.5, .5, 1.57)), V((4.6, -.3, 1.03)), 23), (L(9, .45), V((1.6, .5, 1.6)), V((5.0, -.5, 1.0)), 22),
                         (L(9, .78), V((1.7, .45, 1.6)), V((5.0, -.5, 1.0)), 23),   # cut (1 frame) keluar rumah, jangan tembus dinding
                         (L(9, .78) + 1 / 60, V((3.3, -3.1, 1.4)), V((5.0, -.4, 3.6)), 22), (L(9, .9), V((3.35, -3.0, 1.45)), V((5.0, -.4, 3.0)), 22),
                         (L(9, 1), V((3.4, -2.9, 1.55)), V((5.0, -.3, 2.7)), 22), (L(10, .2), wl + V((-.2, -1.9, 1.1)), wl + V((0, 0, 1.15)), 30),
                         (L(10, .8), wl + V((-.4, -1.3, 1.25)), wl + V((-.3, .1, 1.1)), 32), (t1, V((2.6, .4, 1.5)), V((.5, .3, .6)), 26)])
    SL.save("S06")


# ======================================================================= S07 ajeb-ajeb, suara, Kunti Baddie, INNAMAA, helikopter VN
def S07():
    S, t0, t1 = SL.new_scene("S07")
    B = kamar(t0, glow=.6)
    hp_floor(B["hp"], t0)
    hp_screen([(t0, "hp_003.png"), (L(14, 0), "hp_min3.png")])
    jam_screen([(t0, "jam_0700.png")])
    P = B["P"]
    for n in ("JULE", "ASEP"):
        SL.shake(bpy.data.objects[f"{n}_Pelvis"], L(11, .25), L(11, 1), .012, .12)
    cols = [(1, .2, .7), (.2, .8, 1)]
    for i, c in enumerate(cols):
        dl = SL.light(f"Dugem{i}", "POINT", (-.5 + i * .6, -.6, 1.2), None, 0, c, .2)
        SL.blink(dl.data, "energy", L(11, .25) + .12 * i, L(11, 1) + .3, .24, 60., 0.)
    SL.blink(P, '["glow"]', L(12, .4), L(13, 1), .2, 1., .15)
    K.expr("ABEL", "kaget", L(11, .3))
    K.pose("ABEL", "sit", L(11, .3))
    # Kunti Baddie gentayangan di luar jendela
    bpy.data.objects["SET_WindowSky"].hide_render = True
    SL.append(K.MIE + r"\kunti_baddie\CHR_Kunti_Baddie.blend", ["CHR_Kunti_Baddie"])
    ku = bpy.data.objects["KUNTI_Root"]
    ku.location, ku.rotation_euler.z = (2.9, .5, .2), R(-90)
    ku["eye_glow"], ku["levitate"], ku["creepy_smile"] = 1., 1., 1.
    key(ku, "location", L(12, .5), V((3.4, .5, .2)))
    key(ku, "location", L(13, 1), V((2.7, .5, .25)))
    SL.light("KuntiRim", "SPOT", (4.2, -.6, 2.4), (2.8, .5, 1.2), 120, (.6, .75, 1), .2)
    # INNAMAA: semua kaget
    for n in ("JULE", "ASEP"):
        K.expr(n, "tidur", L(13, .9))
        K.expr(n, "kaget", L(14, .05))
    # helikopter mini membawa gelembung voice note, masuk lewat jendela
    H = K.ctrl_free(K.load_v3(["PROP_Heli"])["PROP_Heli"])
    V3 = bpy.data.objects["V3_Root"]
    key(V3, '["heli_spin"]', t0, 0.)
    key(V3, '["heli_spin"]', t1, (t1 - t0) * 6)
    SL.all_interp(V3, "LINEAR")
    SL.load_props(["PROP_VoiceNote"])
    vn = bpy.data.objects["VN_Pivot"]
    kait = bpy.data.objects["Heli_Kait"]
    vn.parent = kait
    vn.matrix_parent_inverse.identity()
    vn.location, vn.rotation_euler = (0, 0, -.12), (0, 0, 0)
    key(P, '["gelembung"]', L(15, 0), .35)
    key(P, '["wave"]', L(15, 0), .5)
    SL.blink(P, '["wave"]', L(15, .05), t1, .16, .9, .3)
    path = [(L(15, 0), (3.2, .5, 1.75), 180), (L(15, .4), (1.2, .3, 1.7), 180), (L(15, .8), (-.3, -.4, 1.6), 200), (t1, (-1.4, -1.0, 1.75), 210)]
    key(H, "location", t0, V((5, .5, 1.8)))
    for t, p, rz in path:
        key(H, "location", t, V(p))
        key(H, "rotation_euler", t, (0, R(-8), R(rz)))
    co, tg = SL.camera(32)
    pj, pa, h = pz("JULE"), pz("ASEP"), K.head("ABEL")
    SL.cam_keys(co, tg, [(t0, V((-.5, -2.1, 1.3)), V((-.5, .1, .35)), 24), (L(11, .9), V((-.4, -1.6, 1.0)), V((-.5, .1, .4)), 26),
                         (L(12, 0), pj + V((.35, -.4, .4)), pj, 40), (L(12, 1), pa + V((-.3, -.4, .4)), pa, 40),
                         (L(13, 0), V((1.1, .2, 1.4)), V((2.8, .5, 1.3)), 30), (L(13, .1), V((1.1, .2, 1.4)), V((2.8, .5, 1.3)), 30), (L(13, .9), V((1.5, .4, 1.5)), V((2.8, .5, 1.4)), 35),
                         (L(14, 0) + .02, h + V((0, -.75, 0)), h, 40), (L(14, .3), h + V((0, -.6, .05)), h, 45), (L(14, 1), h + V((0, -.55, .05)), h, 45),
                         (L(15, .05), V((.6, -1.3, 1.5)), V((1.4, .3, 1.6)), 28), (t1, V((-.6, -2.0, 1.6)), V((-1.4, -1.0, 1.6)), 30)])
    SL.save("S07")


# ======================================================================= S08 serap energi Pak Wowo, mata sein, dapur (Arab)
def S08():
    S, t0, t1 = SL.new_scene("S08")
    B = kamar(t0, glow=.8)
    hp_floor(B["hp"], t0)
    hp_screen([(t0, "hp_min3.png"), (L(16, .6), "hp_006.png")])
    jam_screen([(t0, "jam_0700.png")])
    T, w = gang(t0, wowo_loc=(2.9, .5, 0))
    for c in ("PROP_PowerBank", "PROP_Petir"):
        for o in bpy.data.collections[c].all_objects:
            o.hide_render = True
    for n in ("JULE", "ASEP"):
        K.sit(n, "sit_panik", y=.05, t=L(16, .05))
        K.expr(n, "kaget", t0)
    K.lie("JULE", t=t0)
    K.lie("ASEP", t=t0)
    K.expr("ABEL", "kaget", t0)
    # sinar energi dari Pak Wowo ke puser Jule & Asep
    bpy.context.view_layer.update()
    me = bpy.data.materials.new("Energi")
    me.use_nodes = True
    b = me.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (1, .6, .2, 1)
    b.inputs["Emission Strength"].default_value = 10
    src = V(w.location) + V((0, 0, 1.0))
    beams = []
    for n in ("JULE", "ASEP"):
        dst = K.wpos(f"{n}_Pusar")
        cu = bpy.data.curves.new(f"Energi_{n}", "CURVE")
        cu.dimensions, cu.bevel_depth = "3D", .02
        sp = cu.splines.new("BEZIER")
        sp.bezier_points.add(2)
        for bp, p in zip(sp.bezier_points, [src, V((1.95, .5, 1.5)), dst]):
            bp.co = p
            bp.handle_left_type = bp.handle_right_type = "AUTO"
        cu.materials.append(me)
        cu.bevel_factor_start = 0
        o = bpy.data.objects.new(f"Energi_{n}", cu)
        S.collection.objects.link(o)
        cu.bevel_factor_end = 0.
        cu.keyframe_insert("bevel_factor_end", frame=SL.F(L(16, .25)))
        cu.bevel_factor_end = 1.
        cu.keyframe_insert("bevel_factor_end", frame=SL.F(L(16, .45)))
        beams.append(o)
    key(w, "scale", L(16, .3), (1, 1, 1))
    key(w, "scale", L(16, .75), (.8, .8, .72))       # Pak Wowo mengempis
    # mata jadi sein
    J = bpy.data.objects["JULE_Root"]
    SL.blink(J, '["sein_L"]', L(16, .7), t1, .7, 1., 0.)
    SL.blink(J, '["sein_R"]', L(16, .7), t1, .7, 1., 0.)
    for s in K.sein_lamps("ASEP").values():
        K.blink_vis(s, L(16, .7), t1)
    # dapur jauh (x +20) + kucing di kulkas, disambung kilat oranye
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
    SL.blink(sein.data, "energy", L(17, 0) - .2, t1, .7, 160., 15.)
    co, tg = SL.camera(30)
    tf = L(17, 0) - .2
    hj = V((-1.45, -.05, 1.0))
    SL.cam_keys(co, tg, [(t0, V((-.5, -2.2, 1.5)), V((-.5, .1, .6)), 24), (L(16, .45), V((.9, -1.5, 1.6)), V((1.6, .4, 1.2)), 24), (L(16, .55), V((-1.0, -1.6, 1.2)), hj, 30),
                         (L(16, .7), hj + V((.15, -.7, .05)), hj, 40), (L(16, .9), V((.6, -.7, 1.0)), V((.45, -.05, 1.0)), 40),
                         (tf, V((.6, -.8, 1.05)), V((.45, -.05, 1.0)), 40),
                         (tf + .02, V((18.6, -1.2, 1.5)), V((21.4, .9, 1.7)), 28), (t1, V((19.4, -.8, 1.7)), V((21.4, .9, 1.8)), 34)])
    po, alpha = SL.portal_plane(co, (1, .45, .05), "KilatSein")
    SL.fade(alpha, tf - .15, 0.)
    SL.fade(alpha, tf, 1.)
    SL.fade(alpha, tf + .2, 0.)
    SL.save("S08")


# ======================================================================= konter dasar (S09, S10)
def konter(sign):
    SL.append(SL.A / "sets_jule" / "SET_Konter.blend", ["ENV_Konter", "ENV_Konter_Latar"], ["KONTER_Root"])
    SL.world(name="BG_Langit_Siang")
    sun = SL.light("Matahari", "SUN", (0, 0, 10), None, 3.2, (1, .93, .82))
    sun.rotation_euler = (R(50), 0, R(30))
    new = bpy.data.images.load(str(SL.A / "sets_jule" / "textures" / sign))
    for m in bpy.data.materials:
        if m.node_tree:
            for n in m.node_tree.nodes:
                if n.type == "TEX_IMAGE" and n.image and n.image.name.startswith("papan_konter"):
                    n.image = new


def terdampar(t=None):
    K.cast_boys(("ASEP",))
    K.load_jule()
    K.make_pusar("ASEP")
    for n, loc, rz in (("JULE", (.25, .95, .3), 80), ("ASEP", (-.75, 1.05, .3), 100)):
        r = K.root(n)
        K.pose(n, "terkapar")
        r.location, r.rotation_euler = loc, (R(-90), 0, R(rz))
        K.expr(n, "tidur" if n == "ASEP" else "cemberut")
    bpy.data.objects["JULE_Root"]["glow"] = .5


# ======================================================================= S09 konter pulsa listrik Kkajhe
def S09():
    S, t0, t1 = SL.new_scene("S09")
    konter("v3_papan_listrik.png")
    terdampar()
    J = bpy.data.objects["JULE_Root"]
    SL.blink(J, '["sein_L"]', t0, t1, .7, 1., 0.)
    for s in K.sein_lamps("ASEP").values():
        K.blink_vis(s, t0, t1)
    T = K.load_v3(["PROP_Petir"])
    base = K.ctrl_free(T["PROP_Petir"])
    base.location = (-1.2, 2.0, 2.4)
    for k, x in enumerate((-.5, .4, 1.3)):
        col, mp = SL.dup_collection("PROP_Petir", f"PetirPapan{k}")
        pt = next(n for o, n in mp.items() if o.name.endswith("_Ctrl"))
        pt.parent = None
        pt.location = (x, 2.0, 2.5 + .1 * (k % 2))
        SL.blink(pt, "scale", t0 + .07 * k, t1, .18, V((1, 1, 1)), V((0, 0, 0)))
    co, tg = SL.camera(30)
    SL.cam_keys(co, tg, [(t0, V((-.2, -1.0, 6.5)), V((-.2, 1.0, .3)), 30), (L(18, .45), V((1.4, -1.6, 2.0)), V((-.2, 1.0, .4)), 30),
                         (L(18, .8), V((0.2, -2.6, 2.4)), V((0, 2.0, 2.2)), 28), (t1, V((0.2, -3.0, 2.2)), V((-.2, 1.2, 1.0)), 26)])
    SL.save("S09")


# ======================================================================= S10 keluarga sekampung, toko material promo
def S10():
    S, t0, t1 = SL.new_scene("S10")
    konter("v3_papan_material.png")
    terdampar()
    M = K.load_v3(["PROP_Material"])
    m = K.ctrl_free(M["PROP_Material"])
    m.location = (1.9, 1.8, .18)
    bpy.data.objects["Material_Papan"].hide_render = True
    SL.load_pendukung(["CHR_bapak", "CHR_ibu"])
    fam = [bpy.data.objects["BPK_Root"], bpy.data.objects["IBU_Root"]]
    for i in range(4):
        src = "CHR_ibu" if i % 2 else "CHR_bapak"
        col, mp = SL.dup_collection(src, f"Warga{i}")
        fam.append(next(n for o, n in mp.items() if o.name.endswith("_Root")))
    rigs = []
    for i, r in enumerate(fam):
        r.location = (-1.9 + i * .75, -.9 - .25 * (i % 2), 0)
        r.rotation_euler.z = R(180 + (i - 2.5) * 6)
        rig = next((c for c in r.children_recursive if c.type == "ARMATURE"), None)
        if rig:
            rigs.append(rig)
    for k, rg in enumerate(rigs):
        pb = rg.pose.bones.get("head")
        if pb is None:
            continue
        pb.rotation_mode = "XYZ"
        t, s = L(19, .15) + .05 * k, 1
        while t < t1:
            pb.rotation_euler = (0, 0, R(20 * s))
            pb.keyframe_insert("rotation_euler", frame=SL.F(t))
            t += .32
            s = -s
    co, tg = SL.camera(28)
    SL.cam_keys(co, tg, [(t0, V((-4.2, .2, 1.7)), V((0, .2, .9)), 26), (L(19, .35), V((-.3, 1.1, 1.35)), V((-.4, -.9, 1.35)), 26),
                         (L(19, .65), V((.2, 1.0, 1.3)), V((.3, -.9, 1.35)), 30), (L(19, .8), V((-.6, -.2, 1.3)), V((.3, 1.55, .9)), 30),
                         (t1, V((-.4, -.4, 1.4)), V((.6, 1.6, 1.0)), 30)])
    SL.save("S10")


# ======================================================================= S11 HP Abel full, hitungan 2 juta
def S11():
    S, t0, t1 = SL.new_scene("S11")
    B = kamar(t0, preset="sore", solo=True)
    hp = B["hp"]
    seq = [(t0, "v3_hp_100.png")] + [(L(20, a), f"v3_calc{i}.png") for i, a in enumerate((.12, .3, .42, .52, .64, .82), 1)]
    hp_screen(seq, emit=4.)
    jam_screen([(t0, "jam_1700.png")])
    K.expr("ABEL", "kaget", t0)
    K.expr("ABEL", "ketawa", L(20, .64))
    hl = B["hl"]
    h = hl + V((0, .30, .38))
    co, tg = SL.camera(40)
    SL.cam_keys(co, tg, [(t0, V((0.2, .3, 1.7)), V((-1.38, 1.95, 2.0)), 30), (L(20, .08), hl + V((.15, .12, .30)), hl, 45),
                         (L(20, .6), hl + V((.12, .1, .25)), hl, 50), (L(20, .66), h + V((0, -.8, -.05)), h, 40),
                         (L(20, .8), hl + V((.15, .12, .28)), hl, 48), (t1, hl + V((.12, .1, .25)), hl, 50)])
    SL.save("S11")


# ======================================================================= S12 moral: jadi mie ayam
def S12():
    S, t0, t1 = SL.new_scene("S12")
    B = kamar(t0, preset="sore", glow=0., cables=False)
    hp_floor(B["hp"], t0)
    hp_screen([(t0, "v3_calc6.png")])
    jam_screen([(t0, "jam_1700.png")])
    for n in ("JULE", "ASEP"):
        K.sit(n, "sit", y=.05)
        K.expr(n, "neutral")
    K.sit("ABEL", "sit")
    K.expr("ABEL", "neutral")
    ta, tm = 113.66, 114.38                 # "jol weh" -> "jadi mie ayam"
    spots = {"JULE": (-1.35, -.1), "ABEL": (-.5, .3), "ASEP": (.35, -.1)}
    for i, n in enumerate(("JULE", "ABEL", "ASEP")):
        K.expr(n, "kaget", ta)
        r = K.root(n)
        s0, rz = V(r.scale), r.rotation_euler.z
        for t, f in ((ta, (1, 1, 1)), (ta + .2, (.9, .9, 1.15)), (ta + .4, (1.12, 1.12, .85)), (tm - .05, (.85, .85, 1.2)), (tm + .04, (0, 0, 0))):
            key(r, "scale", t, (s0.x * f[0], s0.y * f[1], s0.z * f[2]))
        key(r, "rotation_euler", ta, (0, 0, rz))
        key(r, "rotation_euler", tm + .04, (0, 0, rz + R(720)))
        x, y = spots[n]
        mk, _ = XP.mangkok_mie(f"Mangkok{n}", (x, y, K.KASUR_TOP), 1.2, seed=7 + i)
        key(mk, "scale", tm - .01, (0., 0., 0.))
        key(mk, "scale", tm + .12, (1.4, 1.4, 1.28))
        key(mk, "scale", tm + .22, (1.14, 1.14, 1.24))
        key(mk, "scale", tm + .3, (1.2, 1.2, 1.2))
        key(mk, "rotation_euler", tm, (0, 0, R(-90)))
        key(mk, "rotation_euler", tm + .3, (0, 0, R(-20 + 15 * i)))
        XP.poof(f"Poof{n}", (x, y - .1, .7), f"PoofCol{n}", tm, key, 1.4, seed=3 + i)
    co, tg = SL.camera(30)
    SL.cam_keys(co, tg, [(t0, V((-.5, -1.6, 1.1)), V((-.5, .1, .6)), 30), (L(21, .6), V((-.5, -2.3, 1.4)), V((-.5, .1, .5)), 26),
                         (ta, V((-.5, -2.5, 1.45)), V((-.5, .1, .55)), 24), (tm + .3, V((-.5, -2.95, 1.55)), V((-.5, .1, .62)), 20),
                         (t1, V((-.5, -2.8, 1.5)), V((-.5, .1, .62)), 20)])
    SL.save("S12")


SEGS = ["S01", "S02", "S03", "S04", "S05", "S06", "S07", "S08", "S09", "S10", "S11", "S12"]
for s in (ARGS or SEGS):
    globals()[s]()
