"""Scene 3D 'Jangan Pernah Maneh Nyemilin Ban Stum' -> scenes/Sxx.blend (frame global, 60 fps, 1080x1920).
blender -b --factory-startup --python-exit-code 1 -P scripts/build_scenes.py -- S01 S04 ...   (kosong = semua)
Waktu dari scripts/timing.json: L(baris, 0..1) dan W(indeks kata). Kamera pakai compose_camera (subjek di titik sepertiga)."""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector as V

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scene_lib as SL  # noqa: E402
import v3_lib as K  # noqa: E402
import props_jns as PJ  # noqa: E402
import extra_props as XP  # noqa: E402
import backdrop_lib as BD  # noqa: E402
import compose_camera as cc  # noqa: E402
from scene_lib import L, W, key, R, ck_list, pop, hide_at  # noqa: E402

ARGS = [a for a in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []) if a.startswith("S")]
UL, UR, C = cc.UPPER_LEFT, cc.UPPER_RIGHT, (0.5, 0.62)


# ======================================================================= helper tokoh
def jule(loc=(0, 0, 0), rz=0., p="idle", e="neutral"):
    K.load_jule()
    r = K.root("JULE")
    r.location, r.rotation_euler = loc, (0, 0, R(rz))
    K.pose("JULE", p)
    K.expr("JULE", e)
    return r


def jpos(n):
    return K.wpos(f"JULE_{n}")


def jhead():
    return K.head("JULE")


def talk(root, prop, t0, t1, amp=1., per=.16):
    """Mulut buka-tutup (custom property) selama t0..t1."""
    t, s = t0, 0
    while t < t1:
        key(root, f'["{prop}"]', t, amp * (.35 + .65 * (s % 2)) if s % 2 else .05)
        t += per
        s += 1
    key(root, f'["{prop}"]', t1, 0.)


def studio(c=(.02, .02, .06), lantai=None, z=0.):
    w = SL.world("void")
    w.node_tree.nodes["Background"].inputs[0].default_value = (*c, 1)
    if lantai:
        bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, z))
        o = bpy.context.object
        o.name = "Lantai"
        o.data.materials.append(XP.clay("Lantai_Studio", lantai, .7))
    return w


def world_img(img, strength=1.):
    w = bpy.data.worlds.new("W_Img")
    w.use_nodes = True
    nt = w.node_tree
    tx = nt.nodes.new("ShaderNodeTexEnvironment")
    tx.image = bpy.data.images.load(str(SL.TP / img))
    nt.links.new(tx.outputs[0], nt.nodes["Background"].inputs[0])
    nt.nodes["Background"].inputs[1].default_value = strength
    bpy.context.scene.world = w


def kamar_malam(jam=True):
    K.load_kamar("malam")
    out = {}
    if jam:
        for o in bpy.data.objects:            # jam set asli diganti jam pink beranimasi
            if o.name.startswith("CLOCK_"):
                o.hide_render = o.hide_viewport = True
        out["jam"] = PJ.jam((-.9, 1.93, 1.75), 1.0)
    return out


def ban(loc, rz=0., missing=True):
    b = PJ.banstum()
    b.location, b.rotation_euler = loc, (0, 0, R(rz))
    return b


def jule_glow_merah():
    """Ganti warna pendar Jule ke merah semangka (khusus scene pagi)."""
    for o in bpy.data.collections["CHR_jule"].all_objects:
        for s in getattr(o, "material_slots", []):
            m = s.material
            if m and m.use_nodes:
                for n in m.node_tree.nodes:
                    if n.type == "BSDF_PRINCIPLED" and n.inputs["Emission Strength"].is_linked is False:
                        ad = m.node_tree.animation_data
                        if ad and any("Emission Strength" in d.data_path for d in ad.drivers):
                            n.inputs["Emission Color"].default_value = (1., .05, .06, 1)


def street(preset="siang"):
    import char_lib as LB
    col = XP.newcol("SET_Jalan")
    LB.S, LB.COL = bpy.context.scene, col
    for d in (BD._MC, getattr(LB, "_MATS", {}), XP._M):
        d.clear()
    LB.ROOT = XP.empty("JALAN_Root", (0, 0, 0), col)
    BD.sky(preset)
    BD.ground(col, (0, 0), 200)
    BD.road(col, -2.5, 2.5, -60, 60)
    BD.house_row("RumahBlk", -25, 25, 6.5, col)
    BD.house_row("RumahJauh", -40, 40, 16, col, haze=.3)
    for x in (-7, 4.5, 11):
        BD.tree_round(f"Pohon{x}", (x, 4.2, 0), 1.2, col)
    BD.power_line("Listrik", -40, 40, 3.6, col)
    BD.lamp("Matahari", (6, -8, 12), 6, col, kind="SUN", rot=(R(40), R(10), R(30)))
    return col


# ======================================================================= S01 nyemilin ban stum (konflik di frame 1)
def S01():
    S, t0, t1 = SL.new_scene("S01")
    kamar_malam(jam=False)
    j = jule((-1.45, .05, K.KASUR_TOP), 0, PJ_POSE["snack"], "ketawa")
    b = ban((-.5, -.85, 0), -50)
    b["cry"], b["dot"] = 1., 0.
    whl = PJ.snack_wheel()
    b.rotation_euler.y = R(-8)                         # miring karena roda belakang hilang
    _hold(whl, "Hand_R", (-.06, -.02, .1), (0, 0, R(75)), s=.8)
    hp, _ = PJ.hp(img=("hp_feed_0.png",))
    _hold(hp, "Hand_L", (0, -.04, .08), (R(-25), 0, R(-10)), s=1.5)
    # gigit kriuk: kepala maju-mundur di tiap kata, tangan mendekat ke mulut
    hd = bpy.data.objects["JULE_Head"]
    for k, t in enumerate([W(i) for i in range(0, 9)]):
        key(hd, "rotation_euler", t, (R(8 if k % 2 else -4), 0, R(-6)))
    key(b, '["look_x"]', t0, .6)
    key(b, '["look_x"]', W(7), -.4)
    SL.shake(b, W(6), t1, .006, .05)
    SL.light("Key_HP", "AREA", jhead() + V((.1, -.6, .1)), jhead(), 25, (.6, .8, 1), .5)
    SL.light("Rim", "AREA", (-2.4, 1.6, 2.2), jhead(), 120, (1, .6, .8), 1.5)
    co = SL.ccam(40)
    h, bh = jhead(), K.wpos("BANSTUM_Root") + V((0, 0, .45))
    ck_list(co, [(t0, (-.75, -2.9, 1.3), h, .34, .7, 30),
                 (W(5), (-.8, -2.7, 1.28), h, .34, .7, 30),
                 (W(7), (-1.0, -2.2, 1.0), bh, .6, .6, 40),
                 (t1, (-.95, -2.05, .98), bh, .6, .6, 40)])
    SL.save("S01")


PJ_POSE = {
    "snack": {**K.POSES["sit"], "Spine": (R(6), 0, 0), "Head": (R(4), 0, R(-6)),
              "Shoulder_R": (R(-80), 0, R(-25)), "Elbow_R": (R(-115), 0, R(50)),
              "Shoulder_L": (R(-45), 0, R(12)), "Elbow_L": (R(-70), 0, R(-35))},
    "tidur_tangan": {"Head": (R(-12), 0, R(15)), "Shoulder_L": (0, 0, R(8)), "Shoulder_R": (R(10), 0, R(-80)), "Elbow_R": (R(-10), 0, 0)},
    "melayang": {"Spine": (R(-10), 0, 0), "Head": (R(-14), 0, 0), "Shoulder_L": (0, 0, R(60)), "Shoulder_R": (0, 0, R(-60)),
                 "Elbow_L": (R(-20), 0, 0), "Elbow_R": (R(-20), 0, 0), "Leg_L": (R(10), 0, R(8)), "Leg_R": (R(-15), 0, R(-8)), "Knee_L": (R(20), 0, 0)},
    "pikul": {"Spine": (R(8), 0, 0), "Shoulder_L": (R(-160), 0, R(10)), "Elbow_L": (R(-30), 0, 0), "Shoulder_R": (R(-160), 0, R(-10)),
              "Elbow_R": (R(-30), 0, 0)},
}


def _hold(obj, hand, off, rot, s=1.):
    """Taruh obj di dunia (tangan + off), lalu jadikan anak tangan dengan transform dunia tetap."""
    from mathutils import Matrix, Euler
    bpy.context.view_layer.update()
    hnd = bpy.data.objects[f"JULE_{hand}"]
    tgt = hnd.matrix_world.translation + V(off)
    obj.parent = None
    obj.matrix_world = Matrix.Translation(tgt) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((s, s, s, 1))
    bpy.context.view_layer.update()
    mw = obj.matrix_world.copy()
    obj.parent = hnd
    obj.matrix_parent_inverse = hnd.matrix_world.inverted()
    obj.matrix_world = mw


# ======================================================================= S02 kalimat Arab: ban stum marah
def S02():
    S, t0, t1 = SL.new_scene("S02")
    kamar_malam(jam=False)
    j = jule((-1.45, .05, K.KASUR_TOP), 0, {**PJ_POSE["snack"], "Shoulder_R": (R(-40), 0, R(-30)), "Elbow_R": (R(-50), 0, R(30))}, "kaget")
    b = ban((-.5, -.85, 0), -50)
    b["dot"], b["cry"] = 0., 1.
    whl = PJ.snack_wheel()
    b.rotation_euler.y = R(-8)
    _hold(whl, "Hand_R", (-.05, -.04, 0), (0, 0, R(75)), s=.8)
    hp, _ = PJ.hp()
    _hold(hp, "Hand_L", (0, -.04, .08), (R(-25), 0, R(-10)), s=1.5)
    # ban stum "bicara": melar-gepeng tiap suku kata, lirik Jule
    key(b, '["look_x"]', t0, .7)
    t, s = L(2, 0), 0
    while t < L(2, 1):
        key(b, '["squash"]', t, .25 if s % 2 else -.15)
        t += .14
        s += 1
    key(b, '["squash"]', L(2, 1) + .05, 0.)
    key(b, '["cry"]', L(2, 1) - .3, 1.)
    key(b, '["cry"]', L(2, 1), 0.)
    SL.light("Rim", "AREA", (-2.4, 1.6, 2.2), jhead(), 120, (1, .6, .8), 1.5)
    SL.light("Key", "AREA", (.6, -2., 1.4), jhead(), 60, (1, .9, .8), 1.)
    co = SL.ccam(50)
    bh = K.wpos("BANSTUM_Root") + V((0, 0, .5))
    h = jhead()
    # OTS dari belakang ban stum ke wajah Jule yang kaget
    ck_list(co, [(t0, (-.35, -1.45, 1.12), h, .4, .67, 40), (t1, (-.45, -1.25, 1.1), h, .4, .67, 50)])
    SL.save("S02")


# ======================================================================= S03 tubuh jadi perangkat canggih (armor)
def S03():
    S, t0, t1 = SL.new_scene("S03")
    studio((.01, .02, .06), (40, 50, 80))
    j = jule((0, 0, 0), 0, "idle", "neutral")
    plat = XP.cyl("Platform", (0, 0, .03), .6, .06, XP.clay("Platform", (60, 200, 255), .3, emit=3.), bpy.context.scene.collection)
    # cincin pemindai turun-naik
    scan = XP.tor("Scan", (0, 0, 1.8), .55, .015, XP.clay("ScanM", (90, 220, 255), .2, emit=12.), bpy.context.scene.collection)
    for k, t in enumerate([t0, W(14), W(17), W(19)]):
        key(scan, "location", t, (0, 0, 1.8 if k % 2 == 0 else .05))
    col, parts, mask, flames = PJ.armor("JULE")
    snap = W(19)                                     # "perubahan"
    for k, o in enumerate(parts):
        ts = snap + k * .09
        d = V(((k % 3 - 1) * 1.5, -1.2, 1.2 - (k % 2) * 1.6))
        loc, sc0 = o.location.copy(), tuple(o.scale)
        key(o, "location", ts - .4, loc + d)
        key(o, "scale", ts - .4, (0, 0, 0))
        key(o, "scale", ts - .35, sc0)
        key(o, "location", ts, loc)
        hide_at(o, ts - .4, rec=False)
    # topeng turun di "Iron"
    ml = mask.location.copy()
    key(mask, "location", W(24) - .2, ml + V((0, 0, .25)))
    key(mask, "location", W(24), ml)
    hide_at(mask, W(24) - .2, rec=False)
    for f in flames:
        hide_at(f, W(25))
        key(f, "scale", W(25), (1, 1, .2))
        key(f, "scale", W(25) + .15, (1, 1, 1.4))
    r = K.root("JULE")
    key(r, "location", W(25), (0, 0, 0))
    key(r, "location", t1, (0, 0, .35))
    K.expr("JULE", "kaget", W(19))
    K.pose("JULE", "idle", W(19))
    K.pose("JULE", {"Shoulder_L": (0, 0, R(25)), "Shoulder_R": (0, 0, R(-25)), "Head": (R(-8), 0, 0)}, W(24))
    SL.light("Key", "AREA", (1.6, -2.2, 2.4), (0, 0, 1), 300, (1, .95, .9), 2)
    SL.light("Rim", "AREA", (-1.8, 1.6, 2.2), (0, 0, 1.2), 400, (.3, .7, 1), 2)
    co = SL.ccam(24)
    ck_list(co, [(t0, (.9, -2.6, .55), (0, 0, 1.3), .4, .64, 24),
                 (W(19), (.7, -2.1, .45), (0, 0, 1.35), .42, .64, 24),
                 (t1, (.5, -1.7, .35), (0, 0, 1.6), .45, .66, 22)])
    SL.save("S03")


# ======================================================================= S04 KTP: "seorang lelaki bernama Jule"
def S04():
    S, t0, t1 = SL.new_scene("S04")
    studio((.03, .04, .09), None)
    card = SL.tex_plane("KTP", "ktp_jule.png", 1.6, 1.0, (0, 0, 1.4), (R(90), 0, R(-8)), emit=.25)
    key(card, "rotation_euler", t0, (R(80), R(-6), R(-18)))
    key(card, "rotation_euler", t1, (R(90), R(-2), R(-6)))
    cap = SL.tex_plane("Cap", "cap_lakilaki.png", .62, .23, (-.12, -.03, 1.33), (R(90), 0, R(-8)), emit=.5, alpha=True)
    key(cap, "rotation_euler", t0, (R(80), R(-6), R(-18)))
    key(cap, "rotation_euler", t1, (R(90), R(-2), R(-6)))
    tc = W(31)                                         # "lelaki"
    key(cap, "scale", tc - .01, (0, 0, 0))
    key(cap, "scale", tc, (2.4, 2.4, 2.4))
    key(cap, "scale", tc + .12, (1, 1, 1))
    SL.shake(card, tc + .1, tc + .5, .01, .05)
    SL.light("Key", "AREA", (.8, -2, 2.2), (0, 0, 1.4), 200, (1, .97, .9), 2)
    co = SL.ccam(50)
    ck_list(co, [(t0, (-.2, -2.6, 1.45), (0, 0, 1.4), .5, .62, 24),
                 (tc, (0, -2.3, 1.42), (0, 0, 1.4), .5, .62, 24),
                 (t1, (0, -2.2, 1.42), (0, 0, 1.4), .5, .62, 24)])
    SL.save("S04")


# ======================================================================= S05 tertidur, jari menempel ban stum
def kamar_tidur(sc_name, glow_from=None):
    S, t0, t1 = SL.new_scene(sc_name)
    out = kamar_malam()
    jule((-.5, 0, 0), 0, "idle", "neutral")
    K.lie("JULE", x=-.5)
    K.pose("JULE", PJ_POSE["tidur_tangan"])
    K.expr("JULE", "tidur")
    bpy.context.view_layer.update()
    b = ban((-1.42, -.25, K.KASUR_TOP), 75)
    b["blink"], b["dot"] = 1., 1.
    PJ.snack_wheel("1").location.z = -10          # roda sudah habis dimakan
    b.rotation_euler.y = R(-8)
    hd = K.wpos("JULE_Hand_R")
    b.location = (hd.x - .42, hd.y + .02, K.KASUR_TOP)        # drum depan ban stum tepat di ujung jari
    return S, t0, t1, out, b


def S05():
    S, t0, t1, out, b = kamar_tidur("S05")
    fin = K.wpos("JULE_Hand_R") + V((-.04, 0, .02))
    sp = XP.clay("Kilau", (255, 240, 180), .2, emit=15.)
    s = XP.sph("Kilau", fin, (.025,) * 3, sp, bpy.context.scene.collection)
    pop(s, W(40), .03)
    SL.blink(s, '["dummy"]', 0, 0, 1, 0, 0) if False else None
    key(b, '["blink"]', W(40), 1.)
    key(b, '["blink"]', W(40) + .15, 0.)
    key(b, '["blink"]', W(40) + .45, 1.)
    co = SL.ccam(28)
    ck_list(co, [(t0, (.9, -2.8, 2.3), (-.9, .1, .3), .45, .6, 28),
                 (W(39), fin + V((.8, -1.3, 1.2)), fin + V((-.1, .1, .15)), .5, .6, 30),
                 (t1, fin + V((.55, -.95, .85)), fin + V((-.1, .1, .12)), .5, .6, 32)])
    SL.light("KeyJari", "AREA", fin + V((.4, -.6, 1.0)), fin, 40, (1, .85, .75), .6)
    SL.save("S05")


# ======================================================================= S06 tengah malam: jam berdering, puser menyala
def S06():
    S, t0, t1, out, b = kamar_tidur("S06")
    jr, (hj, hm) = out["jam"]
    key(hj, "rotation_euler", t0, (0, R(-300), 0))
    key(hm, "rotation_euler", t0, (0, R(-300 * 12), 0))
    key(hj, "rotation_euler", W(53), (0, R(-360), 0))
    key(hm, "rotation_euler", W(53), (0, R(-360 * 12), 0))
    SL.shake(jr, W(53), W(53) + 1.2, .02, .04, "rotation_euler")
    r = K.root("JULE")
    key(r, '["glow"]', W(54), 0.)
    key(r, '["glow"]', W(60), 1.)
    pz = K.wpos("JULE_Pusar")
    pl = SL.light("PusarGlow", "POINT", pz + V((0, 0, .15)), None, 0, (1, .45, .55), .1)
    key(pl.data, "energy", W(54), 0.)
    key(pl.data, "energy", W(60), 60.)
    key(b, '["blink"]', W(56), 1.)
    key(b, '["blink"]', W(57), 0.)
    key(b, '["look_x"]', W(57), -.8)
    co = SL.ccam(28)
    jw = K.wpos("Jam")
    ck_list(co, [(t0, (.9, -2.9, 1.8), (-.9, .2, .4), .45, .58, 28),
                 (W(50), (.6, -2.6, 1.7), (-.9, .2, .5), .45, .58, 28),
                 (W(51), (-.4, -.6, 1.7), jw, .5, .64, 40),
                 (W(53) + .45, (-.5, -.4, 1.72), jw, .5, .64, 45),
                 (W(54) + .35, pz + V((.3, -.9, 1.1)), pz, .5, .6, 35),
                 (t1 - .3, pz + V((.08, -.3, .55)), pz, .5, .6, 35),
                 (t1, pz + V((.02, -.06, .14)), pz, .5, .58, 35)])
    SL.save("S06")


# ======================================================================= S07 suara Pak Wowo dari dalam perut
def S07():
    S, t0, t1 = SL.new_scene("S07")
    studio((.4, .05, .1))
    PJ.perut()
    w = PJ.wowo()
    w.location = (0, .6, -2.55)
    key(w, '["mouth_open"]', 0, 0.)
    talk(w, "mouth_open", W(68), L(8, 1))
    key(w, '["gelombang"]', W(68), 0.)
    key(w, '["gelombang"]', W(69), 1.)
    SL.light("Dalam", "POINT", (0, -.8, -1.2), None, 400, (1, .55, .6), 1.)
    SL.light("Atas", "AREA", (0, -.5, 1.5), (0, .6, -2.5), 300, (1, .8, .75), 3)
    co = SL.ccam(24)
    hw = V((0, .6, -1.15))
    ck_list(co, [(t0, (0, -3.5, 1.5), hw + V((0, 0, -1)), .5, .5, 18),
                 (W(66), (.6, -2.6, -.6), hw, .45, .62, 24),
                 (t1, (.45, -1.7, -1.0), hw, .4, .66, 30)])
    SL.save("S07")


# ======================================================================= S08 "Tolong, belikan saya speaker mesjid"
def S08():
    S, t0, t1 = SL.new_scene("S08")
    studio((.4, .05, .1))
    PJ.perut()
    w = PJ.wowo()
    w.location = (0, .6, -2.55)
    w["frown"], w["galak"] = .9, 0.
    talk(w, "mouth_open", L(9, 0), L(9, 1))
    bub = SL.tex_plane("Bubble", "bubble_toa.png", .8, .6, (-.3, .2, -.85), (R(90), 0, R(-10)), emit=.6, alpha=True)
    pop(bub, W(77), 1.)
    SL.light("Dalam", "POINT", (0, -.8, -1.2), None, 400, (1, .55, .6), 1.)
    SL.light("Key", "AREA", (.8, -1.4, -.4), (0, .6, -1.15), 120, (1, .9, .85), 1.5)
    co = SL.ccam(45)
    hw = V((0, .6, -1.15))
    ck_list(co, [(t0, (.35, -1.0, -1.05), hw, .62, .62, 45),
                 (W(77), (.2, -1.3, -1.0), hw + V((-.25, 0, .2)), .55, .62, 40),
                 (t1, (.15, -1.4, -.95), hw + V((-.25, 0, .2)), .55, .62, 40)])
    SL.save("S08")


# ======================================================================= S09 energi kosmik -> otak jadi kadal raksasa di 7 benua
def S09():
    S, t0, t1 = SL.new_scene("S09")
    world_img("langit_bintang.png", .9)
    jule((0, 0, 0), 0, PJ_POSE["melayang"], "kaget")
    r = K.root("JULE")
    r["glow"] = 1.
    key(r, "rotation_euler", t0, (R(-10), 0, R(-15)))
    key(r, "rotation_euler", t1, (R(-6), 0, R(25)))
    PJ.kosmik(jpos("Pusar"), W(80), W(88), key, n=90, rad=4.)
    # otak keluar dari kepala, terbang ke bumi
    h = jhead()
    otak = XP.sph("Otak", h + V((0, 0, .15)), (.12, .14, .1), XP.clay("Otak", (255, 150, 180), .4, emit=.3), bpy.context.scene.collection)
    tx = bpy.data.textures.new("OtakLipat", "MARBLE")
    d = otak.modifiers.new("Lipat", "DISPLACE")
    d.texture, d.strength = tx, .03
    bumi, pts = PJ.globe("Bumi", (2.4, 4.5, 2.6), 1.3)
    key(bumi, "rotation_euler", t0, (R(20), 0, 0))
    key(bumi, "rotation_euler", t1, (R(20), 0, R(70)))
    SL.all_interp(bumi, "LINEAR")
    key(otak, "scale", W(88) - .01, (0, 0, 0))
    key(otak, "scale", W(88) + .2, (.12, .14, .1))
    key(otak, "location", W(88) + .2, h + V((0, 0, .3)))
    key(otak, "location", W(92), V((2.4, 4.5, 2.6)))
    key(otak, "scale", W(92), (0, 0, 0))
    for i, n in enumerate(pts):
        kj = PJ.kaiju(f"Kaiju{i}", (0, 0, 0), .55)
        kj.parent = bumi
        kj.location = n * 1.2
        kj.rotation_euler = n.to_track_quat("Z", "Y").to_euler()
        pop(kj, W(92) + i * ((W(97) - W(92)) / 7), .35 / .35)
    SL.light("Key", "AREA", (1.5, -2.5, 3), (0, 0, 1), 250, (1, .9, 1), 3)
    SL.light("BumiKey", "AREA", (1, 1, 6), (2.4, 4.5, 2.6), 700, (1, 1, 1), 4)
    co = SL.ccam(30)
    ck_list(co, [(t0, (1.2, -3.2, 1.0), jpos("Pusar"), .4, .6, 30),
                 (W(86), (.8, -2.4, 1.2), jpos("Pusar"), .45, .6, 30),
                 (W(88), (.4, -1.2, 1.5), h, .45, .62, 35),
                 (W(92), (.0, -3.5, 2.4), V((2.4, 4.5, 2.6)), .55, .62, 30),
                 (t1, (.3, -2.2, 2.5), V((2.4, 4.5, 2.6)), .55, .62, 30)])
    SL.save("S09")


# ======================================================================= S10 pagi: terkapar menyala merah, mata jadi sein
def jalan_terkapar(sc_name):
    S, t0, t1 = SL.new_scene(sc_name)
    street()
    jule((0, 0, 0), 0, "idle", "kaget")
    r = K.root("JULE")
    r.location = (0, -.3, .12)
    r.rotation_euler = (R(-90), 0, R(15))
    K.pose("JULE", K.POSES["terkapar"])
    jule_glow_merah()
    r["glow"] = 1.
    for k, (x, y) in enumerate([(-.7, .3), (.8, -.6), (.6, .9)]):
        s = PJ.semangka(f"Semangka{k}", (x, y, 0), .9)
        s.rotation_euler = (0, 0, R(30 * k))
    PJ.semangka("SemangkaUtuh", (-.9, -.8, 0), 1.2, potong=False)
    return S, t0, t1, r


def S10():
    S, t0, t1, r = jalan_terkapar("S10")
    t = W(114)
    while t < t1:
        key(r, '["sein_L"]', t, 1., interp="CONSTANT")
        key(r, '["sein_R"]', t, 1., interp="CONSTANT")
        key(r, '["sein_L"]', t + .2, 0., interp="CONSTANT")
        key(r, '["sein_R"]', t + .2, 0., interp="CONSTANT")
        t += .4
    h = jhead()
    co = SL.ccam(30)
    ck_list(co, [(t0, (0, -1.2, 9.5), (0, 0, 0), .5, .55, 30),
                 (W(102), (1.6, -3.0, 2.2), jpos("Pusar"), .5, .58, 30),
                 (W(106), (1.2, -2.2, 1.6), jpos("Pusar"), .5, .6, 35),
                 (W(111), h + V((.5, -.9, .9)), h, .5, .64, 40),
                 (t1, h + V((.3, -.55, .6)), h, .5, .64, 45)])
    SL.save("S10")


def S11():
    S, t0, t1, r = jalan_terkapar("S11")
    t = t0
    while t < t1:
        for s in ("sein_L", "sein_R"):
            key(r, f'["{s}"]', t, 1., interp="CONSTANT")
            key(r, f'["{s}"]', t + .08, 0., interp="CONSTANT")
        t += .16
    K.expr("JULE", "marah")
    h = jhead()
    co = SL.ccam(35)
    ck_list(co, [(t0, h + V((.15, -.7, 1.6)), h, .5, .62, 35), (t0 + .25, h + V((.06, -.3, .75)), h, .5, .62, 35, 8),
                 (t1, h + V((.05, -.27, .68)), h, .5, .62, 35, -6)])
    SL.shake(co, t0 + .25, t1, .012, .045, "delta_location")
    SL.save("S11")


# ======================================================================= S12 pihak Avatar & pemerintah gagal memutus kabel ke Markondah
def S12():
    S, t0, t1, r = jalan_terkapar("S12")
    pz = jpos("Pusar")
    tg = PJ.tiang("TiangMarkondah", (3.2, 1.4, 0), 6., papan_img="papan_markondah.png")
    kab = PJ.kabel_tebal("KabelMarkondah", [pz, pz + V((1, -.2, .6)), V((3.2, 1.2, 5.7))], r=.05)
    bm, rings = PJ.biksu_angin("Biksu", (-1.4, -.6, .5), 1.)
    key(bm, "location", t0, (-1.4, -.6, .5))
    key(bm, "location", t1, (-1.3, -.7, .7))
    for k, rg in enumerate(rings):
        key(rg, "rotation_euler", t0, (0, 0, 0))
        key(rg, "rotation_euler", t1, (0, 0, R(720 * (1 + k))))
        SL.all_interp(rg, "LINEAR")
    PJ.pendukung(("CHR_bapak",))
    bp = bpy.data.objects["BPK_Root"]
    bp.location, bp.rotation_euler = (1.6, -.9, 0), (0, 0, R(-30))
    g, (ga, gb) = PJ.gunting("Gunting", (1.35, -.6, .95), 1.1)
    g.rotation_euler = (0, 0, R(150))
    tcut = W(133)
    for p, d in ((ga, 1), (gb, -1)):
        key(p, "rotation_euler", t0, (0, d * R(30), 0))
        key(p, "rotation_euler", tcut - .3, (0, d * R(35), 0))
        key(p, "rotation_euler", tcut, (0, d * R(3), 0))
        key(p, "rotation_euler", tcut + .25, (0, d * R(30), 0))
    sp = XP.clay("Percik", (255, 230, 120), .2, emit=20.)
    for k in range(8):
        s = XP.sph(f"Percik_{k}", (1.3, -.6, .95), (.025,) * 3, sp, bpy.context.scene.collection, None, 8)
        key(s, "scale", tcut - .01, (0, 0, 0))
        key(s, "scale", tcut + .02, (.03,) * 3)
        a = k / 8 * 2 * math.pi
        key(s, "location", tcut + .4, (1.3 + math.cos(a) * .5, -.6, .95 + math.sin(a) * .5))
        key(s, "scale", tcut + .45, (0, 0, 0))
    SL.shake(g, tcut, tcut + .5, .03, .04)
    co = SL.ccam(26)
    ck_list(co, [(t0, (-.4, -5.2, 1.8), V((-1.4, -.6, 1.4)), .38, .64, 26),
                 (W(129), (.6, -5.0, 1.9), V((1.6, -.9, 1.4)), .6, .64, 26),
                 (tcut, (1.0, -2.8, 1.4), V((1.35, -.6, .95)), .5, .62, 32),
                 (W(136), (.2, -6.0, 3.2), V((3.2, 1.4, 4.2)), .66, .7, 26),
                 (t1, (.2, -6.2, 3.3), V((3.2, 1.4, 4.2)), .66, .7, 26)])
    SL.save("S12")


# ======================================================================= S13 aliran bawah tanah ajeb-ajeb
def S13():
    S, t0, t1, r = jalan_terkapar("S13")
    for o in bpy.data.objects:                       # potong jalan: sembunyikan tanah/jalan di depan
        if o.name.startswith(("Ground", "Road", "Jalan", "Tanah_", "Rumput")) and o.type == "MESH":
            pass
    PJ.tanah_potong("Tanah", -6, 6, -1.0, -3.)
    beat = .3
    cols = [(255, 60, 200), (60, 220, 255), (255, 230, 60)]
    for k in range(5):
        z = -.6 - k * .45
        kb = PJ.kabel_tebal(f"Aliran_{k}", [V((-6, -1.05, z)), V((-2, -1.05, z + .2)), V((0, -1.05, -.2)), V((2, -1.05, z - .1)), V((6, -1.05, z))],
                            emit=0., c=cols[k % 3], r=.06)
        m = kb.data.materials[0]
        b = m.node_tree.nodes["Principled BSDF"]
        t, s = t0, 0
        while t < t1:
            b.inputs["Emission Strength"].default_value = 14. if (s + k) % 2 == 0 else 1.
            b.inputs["Emission Strength"].keyframe_insert("default_value", frame=SL.F(t))
            t += beat
            s += 1
    t, s = t0, 0
    while t < t1:                                    # badan Jule memantul ikut dentuman
        key(r, "location", t, (0, -.3, .12 + (.1 if s % 2 else 0)))
        t += beat
        s += 1
    for k, c in enumerate(cols):
        l = SL.light(f"Disko_{k}", "SPOT", (k - 1, -2.5, 2.5), (0, 0, 0), 0, tuple(x / 255 for x in c), .2)
        tt, s = t0, 0
        while tt < t1:
            key(l.data, "energy", tt, 900. if (s + k) % 3 == 0 else 0., interp="CONSTANT")
            tt += beat
            s += 1
    co = SL.ccam(24)
    ck_list(co, [(t0, (0, -4.5, 1.2), jpos("Pusar"), .5, .64, 24),
                 (W(138), (0, -5.2, -.6), V((0, -1, -1.2)), .5, .55, 22),
                 (t1, (.3, -5.0, -.4), V((0, -1, -1.1)), .5, .55, 22)])
    SL.save("S13")


# ======================================================================= S14 sertifikat resmi orowodol dari Pak Wowo
def S14():
    S, t0, t1, r = jalan_terkapar("S14")
    w = PJ.wowo()
    w.location, w.rotation_euler = (1.0, .2, 0), (0, 0, R(20))
    w["smile"], w["frown"], w["galak"] = .8, 0., 0.
    cert = SL.tex_plane("Sertifikat", "sertifikat.png", .8, .575, (.8, -.3, .78), (R(90), 0, R(15)), emit=.3)
    fr = XP.box("Bingkai", (.8, -.28, .78), (.86, .02, .63), XP.clay("Bingkai", (150, 100, 40), .4), bpy.context.scene.collection, None, .01, (0, 0, R(15)))
    for o in (cert, fr):
        key(o, "rotation_euler", W(153) - .3, (R(90), 0, R(15 + 180)))
        key(o, "rotation_euler", W(153), (R(90), 0, R(15)))
    seg = SL.tex_plane("Segel", "segel.png", .22, .22, (1.02, -.37, .64), (R(90), 0, R(15)), emit=.4, alpha=True)
    key(seg, "scale", W(155) - .01, (0, 0, 0))
    key(seg, "scale", W(155), (2.5, 2.5, 2.5))
    key(seg, "scale", W(155) + .12, (1, 1, 1))
    talk(w, "mouth_open", W(157), L(15, 1), .6)
    co = SL.ccam(32)
    ck_list(co, [(t0, (-.6, -3.4, 1.4), jpos("Pusar"), .45, .6, 30),
                 (W(153), (.1, -2.9, 1.2), V((.9, .1, 1.05)), .5, .64, 30),
                 (t1, (.25, -2.6, 1.2), V((.9, .1, 1.05)), .5, .64, 32)])
    SL.save("S14")


# ======================================================================= S15 keluarga menolak; engsel ditanggung IndiHome
def S15():
    S, t0, t1 = SL.new_scene("S15")
    street()
    papan = SL.tex_plane("PapanRumahDuka", "papan_rumahduka.png", 2.4, .63, (0, 4.4, 2.9), emit=.3)
    j = jule((0, -.4, 0), 0, "idle", "cemberut")
    PJ.pendukung(("CHR_ibu", "CHR_bapak"))
    roots = [bpy.data.objects["IBU_Root"], bpy.data.objects["BPK_Root"]]
    for o, x in zip(roots, (-1.1, 1.1)):
        o.location, o.rotation_euler = (x, .4, 0), (0, 0, R(-20 if x > 0 else 20))
    # geleng: kepala keluarga kiri-kanan saat "menolak"
    for o in bpy.data.objects:
        if o.name.endswith("_Head") and o.name.split("_")[0] in ("IBU", "BPK"):
            t, s = W(162), 0
            while t < W(162) + 1.6:
                key(o, "rotation_euler", t, (0, 0, R(18 if s % 2 else -18)))
                t += .2
                s += 1
            key(o, "rotation_euler", t, (0, 0, 0))
    # engsel di pinggang, badan atas berayun seperti pintu (krieeet)
    pel = jpos("Spine")
    eng = PJ.engsel("Engsel", pel + V((-.2, -.12, 0)), 1.)
    hide_at(eng, W(171) - .1)
    pop(eng, W(171), 1.)
    sp = bpy.data.objects["JULE_Spine"]
    t, s = W(171), 0
    while t < t1:
        key(sp, "rotation_euler", t, (0, 0, R(28 if s % 2 else -28)))
        t += .45
        s += 1
    bp = SL.tex_plane("PapanBPJS", "papan_bpjs.png", 1.0, .42, (-1.4, -1.0, 2.2), (R(90), 0, R(12)), emit=.4)
    tx = SL.tex_plane("TandaX", "tanda_x.png", .5, .5, (-1.1, -1.1, 2.2), (R(90), 0, R(12)), emit=.6, alpha=True)
    hide_at(bp, W(174))
    pop(bp, W(174))
    hide_at(tx, W(174) + .35)
    pop(tx, W(174) + .35)
    ip = SL.tex_plane("PapanIndihome", "papan_indihome.png", 1.3, .42, (1.35, -1.0, 2.25), (R(90), 0, R(-12)), emit=.4)
    ok = SL.tex_plane("TandaOK", "tanda_ok.png", .5, .5, (1.75, -1.1, 2.25), (R(90), 0, R(-12)), emit=.6, alpha=True)
    rt, leds = PJ.router("Router", (1.35, -1.05, 1.75), 1.2)
    for o in (ip, rt):
        hide_at(o, W(177))
        pop(o, W(177))
    hide_at(ok, W(177) + .3)
    pop(ok, W(177) + .3)
    for k, ld in enumerate(leds):
        SL.blink(ld, "hide_render", W(177) + k * .07, t1, .25, False, True)
    co = SL.ccam(28)
    h = jhead()
    ck_list(co, [(t0, (.3, -5.5, 2.0), V((0, 4.4, 2.9)), .5, .7, 30),
                 (W(162), (.2, -4.6, 1.5), h, .5, .64, 28),
                 (W(171), (.6, -2.6, 1.2), pel, .45, .6, 32),
                 (W(174), (.1, -4.4, 1.8), V((0, -1, 2.0)), .5, .66, 26),
                 (t1, (.1, -4.6, 1.8), V((0, -1, 2.0)), .5, .66, 26)])
    SL.save("S15")


# ======================================================================= S16 segera beli tiang listrik sebelum hujan
def S16():
    S, t0, t1 = SL.new_scene("S16")
    street("sore")
    j = jule((-2.5, -.6, 0), 45, PJ_POSE["pikul"], "kaget")
    bpy.context.view_layer.update()
    tg = PJ.tiang("TiangBeli", (0, 0, 0), 3.)
    tg.rotation_euler = (0, R(90), R(45))
    tg.location = jhead() + V((-1.06, -1.06, .3))
    bpy.context.view_layer.update()
    mw = tg.matrix_world.copy()
    tg.parent = K.root("JULE")
    tg.matrix_world = mw
    r = K.root("JULE")
    key(r, "location", t0, (-2.5, -.6, 0))
    key(r, "location", t1, (1.5, -.6, 0))
    SL.all_interp(r, "LINEAR", "location")
    t, s = t0, 0
    while t < t1:
        key(r, "location", t, (-2.5 + 4 * (t - t0) / (t1 - t0), -.6, .05 if s % 2 else 0.), index=-1)
        t += .18
        s += 1
    for k in range(3):
        a = PJ.awan(f"Awan{k}", (-6 + k * 4, 6, 9), 2.2, gelap=True, seed=k)
        key(a, "location", t0, (-10 + k * 4, 6, 9))
        key(a, "location", t1, (-3 + k * 4, 6, 7.5))
    PJ.hujan("Hujan", (0, -1, 0), (10, 6), 7., 240, W(186) - .3, t1 + .5, key)
    sun = bpy.data.objects.get("Matahari")
    if sun:
        key(sun.data, "energy", t0, 6.)
        key(sun.data, "energy", W(186), 1.)
    co = SL.ccam(28)
    ck_list(co, [(t0, (1.2, -4.6, 1.5), V((-2.3, -.6, 1.3)), .4, .64, 28),
                 (W(183), (1.8, -4.4, 1.6), V((-.6, -.6, 1.4)), .45, .64, 28),
                 (t1, (2.4, -4.8, 2.0), V((.9, -.6, 2.0)), .5, .68, 26)])
    SL.save("S16")


if __name__ == "__main__":
    ALL = [f"S{i:02d}" for i in range(1, 17)]
    for s in (ARGS or ALL):
        globals()[s]()
