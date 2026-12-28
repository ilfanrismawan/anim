"""26 shot naskah v4 -> scenes/shot_Sxx.blend (frame global 60 fps, 1080x1920, Eevee).
blender -b --factory-startup --python-exit-code 1 -P scripts/build_shots.py -- S01 S02 ...   (kosong = semua)
Arah: gapura (jalan keluar) di y=+8, kampung ke -Y. Kepala kades tertanam di KEPALA."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from shot_lib import *  # noqa: E402,F403

KEPALA = (0., 2.6)
ATAS, KIRI, KANAN, TENGAH = (.5, .667), (.34, .667), (.66, .667), (.5, .6)


# ======================================================================= bersama
def deyan_angkat_kaki(tinggi, t=None, maju=.34):
    """Kaki kanan Deyan terangkat; telapak sandal setinggi 'tinggi' di depan tubuh."""
    g = O["DEYAN_Rig"]
    hip = g.pose.bones["thigh.R"].head
    a = max(-1, min(1, (hip.z - .30 - tinggi) / .29))
    aim("DEYAN", "thigh.R", (-.05, -math.sqrt(max(.02, 1 - a * a)), -a), t)
    aim("DEYAN", "shin.R", (0, -.10, -1), t)
    aim("DEYAN", "foot.R", (0, -1, -.12), t)


def adegan_injak(sid, preset="siang", injak=None, akhir=False):
    t0, t1 = new_scene(sid, preset, 0)
    kx, ky = KEPALA
    # Deyan menghadap +Y (menuju gapura); kaki kanannya tepat di atas kepala
    cast(DEYAN=((kx - .19, ky - .40, 0), 180), SUNDEL=((0, 0, 0), 0))
    hantu_dalam_tanah(KEPALA)
    prop("DEYAN", look_y=.5, smile=.8, brow_up=.4)
    keyrig("DEYAN", t0)
    return t0, t1


# ======================================================================= S01 frame 1: sandal sejengkal di atas kepala
def S01():
    t0, t1 = adegan_injak("S01")
    deyan_angkat_kaki(.37, t0)
    deyan_angkat_kaki(.31, L(1, 1))
    deyan_angkat_kaki(.255, L(2, .35))
    deyan_angkat_kaki(.275, L(2, .5))
    deyan_angkat_kaki(.235, t1)
    p = V((KEPALA[0], KEPALA[1], .20))
    light("Key", "AREA", p + V((1.4, 1.5, 1.2)), p + V((0, 0, .1)), 60, (1, .92, .8), .8)
    light("Isi", "AREA", p + V((-1.5, 1.2, .5)), p + V((0, -.3, .7)), 25, (.7, .8, 1), 1)
    cam([(t0, p + V((.72, 1.75, .02)), p + V((0, 0, .02)), (.40, .52), 35), (L(2, .2), p + V((.62, 1.45, -.02)), p + V((0, 0, .02)), (.40, .52), 35),
         (t1, p + V((.50, 1.15, -.04)), p + V((0, 0, .02)), (.42, .53), 35)], p, 5)
    simpan("S01")


# ======================================================================= S02 pulang -> jadi batu ginyal
def S02():
    t0, t1 = new_scene("S02", "sore", .007)
    cast(MANEH=((0, 3.2, 0), 180))
    g, = props("PROP_Ginyal_Maneh")
    tb = L(3, .84)
    clay_pose("MANEH", "idle", t0)
    expr("MANEH", "ketawa", t0)
    jalan("MANEH", t0, tb - .5, (0, 2.6, 0), (0, 7.4, 0), .46, 30)
    r = O["MANEH_Root"]
    expr("MANEH", "kaget", tb - .5)
    clay_pose("MANEH", "shock", tb - .3)
    key(r, "scale", tb - .08, (1, 1, 1))
    key(r, "scale", tb + .06, (1.15, 1.15, .02))
    show(r, tb + .06, True)
    show(r, tb + .09, False)
    g.rotation_euler.z = R(180)
    pop(g, tb + .05, 1.5)
    key(g, "location", tb + .05, (0, 7.4, .55))
    key(g, "location", tb + .28, (0, 7.4, 0))
    key(g, "location", tb + .40, (0, 7.4, .10))
    key(g, "location", tb + .52, (0, 7.4, 0))
    light("Key", "AREA", (1.6, 10.2, 2.4), (0, 7.4, .9), 90, (1, .8, .62), 1)
    cam([(t0, (.55, 7.2, 1.05), (0, 2.8, 1.3), (.42, .66), 32), (tb - .4, (.5, 10.3, .95), (0, 7.4, 1.3), (.42, .667), 32),
         (tb + .3, (.35, 9.7, .55), (0, 7.4, .45), (.45, .56), 35), (t1, (.25, 9.2, .5), (0, 7.4, .45), (.48, .56), 40)], (0, 7.4, .6), 4)
    simpan("S02")


# ======================================================================= S03 INNAMAA: batu ginyal melotot
def S03():
    t0, t1 = new_scene("S03", "sore", .007)
    g, = props("PROP_Ginyal_Maneh")
    g.location, g.rotation_euler.z = (0, 7.4, 0), R(180)
    g.scale = (1.5,) * 3
    for o in tree(g):
        if "Putih" in o.name or "Pupil" in o.name:
            b = o.scale.copy()
            for t, k in ((t0, 1), (L(4, .15), 1.45), (L(4, .9), 1.45), (t1, 1.2)):
                key(o, "scale", t, V((b.x * k, b.y, b.z * k)) if "Putih" in o.name else V((b.x * (2 - k), b.y, b.z * (2 - k))))
        if "Mulut" in o.name:
            b = o.scale.copy()
            key(o, "scale", t0, b)
            key(o, "scale", L(4, .2), V((b.x * 1.7, b.y, b.z * 2.6)))
    getar(g, L(4, .15), L(4, .95), .012, .045)
    light("Key", "AREA", (1.1, 8.9, 1.3), (0, 7.4, .5), 45, (1, .8, .62), .6)
    light("Rim", "AREA", (-1.2, 6.5, 1.4), (0, 7.4, .5), 60, (1, .45, .3), .6)
    m = V((.08, 7.2, .43))
    cam([(t0, (.1, 9.4, .5), m, (.5, .62), 45), (L(4, .18), (.08, 8.55, .46), m, (.5, .60), 45), (t1, (.08, 8.45, .46), m, (.5, .60), 45)], m, 4)
    simpan("S03")


# ======================================================================= S04 Deyan Bonteng, KKN
def S04():
    t0, t1 = new_scene("S04", "siang", 0)
    cast(DEYAN=((0, 1.2, 0), 180))
    prop("DEYAN", smile=.9, brow_up=.5, t=t0)
    keyrig("DEYAN", t0)
    jalan("DEYAN", t0, t1, (.1, -.9, 0), (.1, 1.0, 0), .62, 20)
    light("Key", "AREA", (1.6, 3.6, 2.4), (0, .6, 1.2), 90, (1, .93, .82), 1)
    cam([(t0, (-.75, 2.6, 1.05), (.1, -.9, 1.58), (.60, .70), 40), (t1, (-.55, 3.3, 1.25), (.1, 1.0, 1.58), (.60, .69), 45)], (.1, .2, 1.4), 4)
    simpan("S04")


# ======================================================================= S05 keinjak, dilihat dari atas
def S05():
    t0, t1 = adegan_injak("S05")
    ti = L(6, .55)
    deyan_angkat_kaki(.33, t0)
    deyan_angkat_kaki(.36, ti - .25)
    deyan_angkat_kaki(.165, ti)
    deyan_angkat_kaki(.165, t1)
    prop("DEYAN", smile=.8, brow_up=.3, mouth_open=0, t=ti)
    prop("DEYAN", smile=-.4, brow_up=1, mouth_open=.7, look_y=-1, t=ti + .3)
    s = O["SUNDEL_Root"]
    z = s.location.z
    for t, d in ((ti - .02, 0), (ti + .08, -.045), (ti + .3, -.02)):
        key(s, "location", t, V((s.location.x, s.location.y, z + d)))
    for k in range(14):                      # debu clay
        a = k * .449
        o = C.sphere(f"Debu{k}", (KEPALA[0], KEPALA[1], .06), (.05, .05, .04), clay("Debu", (.55, .40, .26), .9, 0), None, bpy.context.scene.collection, 1, segs=10, rings=7)
        b = V(o.location)
        key(o, "scale", ti - .02, (.0001,) * 3)
        key(o, "location", ti, b)
        key(o, "scale", ti + .12, (.055, .055, .045))
        key(o, "location", ti + .45, b + V((.6 * math.cos(a), .6 * math.sin(a), .14 + .05 * (k % 3))))
        key(o, "scale", ti + .7, (.0001,) * 3)
    p = V((KEPALA[0], KEPALA[1], .2))
    light("Key", "AREA", p + V((1.4, 1.5, 1.8)), p, 60, (1, .92, .8), .8)
    cam([(t0, p + V((1.25, 1.0, 1.75)), p, (.42, .55), 40), (ti, p + V((1.10, .9, 1.45)), p, (.42, .55), 42), (t1, p + V((1.05, .85, 1.35)), p, (.42, .55), 42)], p, 5)
    simpan("S05")


# ======================================================================= S06 hujan stempel penderitaan
STEMPEL = [(3 / 26, "SUSAH"), (5 / 26, "RIPUH"), (10 / 26, "PANUAN"), (11 / 26, "PENYAKITAN"), (15 / 26, "GAGAL"), (16.5 / 26, "MENINGGAL\nBESOK"), (18.5 / 26, "DIMUSUHI\nMASYARAKAT"),
           (20 / 26, "DIBENCI\nREZIM"), (21.5 / 26, "DIJAUHI\nBABATEMEN"), (23 / 26, "JOMBLO\nSEUMUR HIDUP"), (24.6 / 26, "ASAM\nLAMBUNG"), (25.4 / 26, "DIOMONGIN\nTETANGGA")]


def S06():
    t0, t1 = new_scene("S06", "siang", 0)
    cast(DEYAN=((0, .4, 0), 180))
    keyrig("DEYAN", t0)
    for k, (sm, br) in enumerate(((.4, .5), (0, .9), (-.5, 1), (-.8, 1))):
        prop("DEYAN", smile=sm, brow_up=br, t=t0 + (t1 - t0) * k / 3.4)
    turn("DEYAN", "chest", x=-4, t=t1 - 1)
    light("Key", "AREA", (1.4, 2.8, 2.6), (0, .4, 1.4), 80, (1, .93, .82), 1)
    co = cam([(t0, (0, 3.6, 1.42), (0, .4, 1.60), (.5, .64), 44), (t1, (0, 3.35, 1.42), (0, .4, 1.60), (.5, .64), 44)])
    upd()
    colr = [(.62, .02, .015), (.02, .08, .42), (.36, .02, .25), (.62, .20, .01)]
    slot = [(.22, .885), (.74, .88), (.21, .81), (.76, .80), (.19, .735), (.80, .715), (.24, .41), (.75, .405), (.22, .52), (.70, .52), (.80, .615), (.5, .655)]
    M, fb = co.matrix_world.copy(), cc._frame_box(co, bpy.context.scene)
    for i, ((k, teks), (u, v)) in enumerate(zip(STEMPEL, slot)):
        d = 1.75 - i * .012
        x0, x1, y0, y1, z = fb
        pos = M @ (V((x0 + u * (x1 - x0), y0 + v * (y1 - y0), z)) * (d / -z))
        r = C.empty(f"Stempel{i}", pos, None, bpy.context.scene.collection)
        r.rotation_euler = (M.to_3x3() @ Matrix.Rotation(R((-9, 7, 6, -8, 11, -6, -7, 8, 5, -9, -4, 3)[i]), 3, "Z")).to_euler()
        n = teks.split("\n")
        w, h = .036 * max(map(len, n)) + .06, .060 * len(n) + .05
        warna = clay("TintaPutih", (.97, .95, .90), .6, 0, .0, (1, .97, .9), .35)
        col = bpy.context.scene.collection
        C.box(f"St{i}_Kertas", (0, 0, 0), (w, h, .006), clay(f"KertasTinta{i % 4}", colr[i % 4], .7, 0, .01), col, r, bevel=.004)
        for sg in (-1, 1):
            C.box(f"St{i}_H{sg}", (0, sg * (h / 2 - .011), .0045), (w - .018, .006, .003), warna, col, r, bevel=0)
            C.box(f"St{i}_V{sg}", (sg * (w / 2 - .011), 0, .0045), (.006, h - .018, .003), warna, col, r, bevel=0)
        C.text_obj(f"St{i}_Teks", teks, (0, 0, .0045), (0, 0, 0), .047, warna, col, r, .0012)
        t = L(7, k)
        key(r, "scale", t - .10, (.0001,) * 3)
        key(r, "scale", t - .08, (1.4,) * 3)
        key(r, "scale", t + .05, (.68,) * 3)
        key(r, "scale", t + .14, (.74,) * 3)
    simpan("S06")


# ======================================================================= S07 kabar sampai ke trio (kantin sekolah)
def S07():
    t0, t1 = new_scene("S07", "polos", 0, (.35, .40, .48), set_=False)
    append(r"D:\Anim\video\kalo-maneh-hamil-ban-stum\assets\env_sekolah\ENV_Sekolah.blend", ["ENV_Kantin"])
    upd()
    lo = [min((o.matrix_world @ V(c))[i] for o in bpy.data.collections["ENV_Kantin"].objects if o.type == "MESH" for c in o.bound_box) for i in range(3)]
    hi = [max((o.matrix_world @ V(c))[i] for o in bpy.data.collections["ENV_Kantin"].objects if o.type == "MESH" for c in o.bound_box) for i in range(3)]
    k = O["Kantin_Konter"]
    kb = [k.matrix_world @ V(c) for c in k.bound_box]
    print("KANTIN", lo, hi, "KONTER", [min(p[i] for p in kb) for i in range(3)], [max(p[i] for p in kb) for i in range(3)])
    x, y = sum(p.x for p in kb) / 8, min(p.y for p in kb) - 1.0
    cast(JULE=((x, y - .1, 0), 0), ASEP=((x + .46, y + .30, 0), -18), ABEL=((x - .46, y + .30, 0), 20))
    clay_pose("JULE", "idle", t0, Head=(R(12), 0, 0), Spine=(R(5), 0, 0))
    hp, = props("PROP_HP")
    h = head("JULE")
    hp.location = h + V((.02, -.30, -.30))
    face_to(hp, h)
    layar(hp, "Penuh")
    for s, sg in (("L", 1), ("R", -1)):
        reach("JULE", s, hp.location + V((sg * .05, .0, -.03)), t=t0)
    clay_pose("ASEP", "idle", t0, Head=(R(10), 0, R(14)), Spine=(R(8), 0, 0))
    te = L(8, .45)
    for P in ("JULE", "ASEP"):
        expr(P, "neutral", t0)
        expr(P, "kaget", te)
    O["JULE_Head"].rotation_euler.x = R(-4)
    O["JULE_Head"].keyframe_insert("rotation_euler", frame=F(te + .2))
    expr("ASEP", "ketawa", L(8, .75))
    prop("ABEL", blink=1, smile=.2, t=t0)
    turn("ABEL", "head", x=14, y=10, t=t0)
    keyrig("ABEL", t0)
    light("HPGlow", "POINT", hp.location + V((0, .08, .04)), None, 2.2, (.7, .95, .85), .08)
    light("Key", "AREA", (x + 1.4, y - 2.2, 2.5), (x, y, 1.3), 95, (1, .93, .84), 1.2)
    light("Isi", "AREA", (x - 2, y - 1.5, 1.6), (x, y, 1.2), 35, (.75, .85, 1), 1.2)
    light("Rim", "AREA", (x - .6, y + 1.0, 2.6), (x, y, 1.4), 40, (1, .85, .7), 1)
    cam([(t0, (x - .25, y - 2.75, 1.36), h, (.5, .64), 36), (te, (x - .2, y - 2.55, 1.36), h, (.5, .65), 36), (t1, (x - .12, y - 2.25, 1.38), h, (.5, .66), 36)], h, 4)
    simpan("S07")


# ======================================================================= S08 nekat lewat gapura
def trio_jalan(t0, t1, y0, y1, x=(-.75, 0, .75), rz=0):
    xs = dict(zip(("JULE", "ABEL", "ASEP"), x))
    cast(**{P: ((xs[P], y0, 0), rz) for P in xs})
    for P in xs:
        dy = dict(JULE=0, ABEL=.35, ASEP=.1)[P] * (-1 if rz else 1)
        if P == "ABEL":
            keyrig(P, t0)
        else:
            clay_pose(P, "idle", t0)
        jalan(P, t0, t1, (xs[P], y0 + dy, 0), (xs[P], y1 + dy, 0), .5 + .03 * (P == "ASEP"), 24)


def S08():
    t0, t1 = new_scene("S08", "sore", .007)
    trio_jalan(t0, t1, 9.6, 5.8)
    expr("JULE", "ketawa", t0)
    expr("ASEP", "ketawa", t0)
    O["JULE_Shoulder_R"].rotation_euler = (R(-105), 0, R(-8))      # Jule menunjuk ke depan
    prop("ABEL", blink=.75, smile=.1, t=t0)
    light("Key", "AREA", (1.5, 3.4, 2.3), (0, 6.5, 1.2), 130, (1, .80, .62), 1.2)
    light("Rim", "AREA", (-1.5, 11, 3), (0, 7, 1.2), 160, (1, .5, .3), 1.5)
    cam([(t0, (.55, 4.6, .55), (0, 9.6, 1.5), (.5, .54), 30), (t1, (.35, 2.6, .75), (0, 5.8, 1.45), (.5, .64), 32)], (0, 6.4, 1.2), 5)
    simpan("S08")


# ======================================================================= S09 igauan Arab: kucing kecil di taman
def S09():
    t0, t1 = new_scene("S09", "sore", .007)
    cast(ABEL=((-1.25, 4.6, 0), 12))
    prop("ABEL", blink=1, smile=.4, brow_up=-.2, t=t0)
    turn("ABEL", "head", x=8, y=-12)
    keyrig("ABEL", t0)
    n = 9
    for i in range(n + 1):
        prop("ABEL", mouth_open=.55 if i % 2 else .1, t=L(10, i / n))
    prop("ABEL", mouth_open=0, t=t1)
    napas("ABEL", t0, t1, 3, 2.0)
    append(r"D:\Anim\video\jule-ngecas-pusar\assets\chr_pendukung\CHR_Pendukung.blend", ["CHR_cat"])
    c = O["CAT_Root"]
    col = bpy.context.scene.collection
    C.cylinder("Tunggul", (-.74, 4.35, .46), (0, 0, 0), .24, .92, clay("Tunggul", (.33, .19, .10), .8, 0), None, col, .02)
    c.location, c.rotation_euler, c.scale = (-.74, 4.35, .92), (0, 0, R(-25)), (.8,) * 3
    for i in range(7):
        key(c, "location", L(10, i / 6), (-.74, 4.35, .92 + (.10 if i % 2 else 0)))
        key(c, "rotation_euler", L(10, i / 6), (0, 0, R(-25 + (16 if i % 2 else -10))))
    warna = [(.95, .25, .35), (1, .75, .1), (.9, .4, .85)]
    RN = random.Random(4)
    for k in range(26):                      # taman bunga
        x, y, h = RN.uniform(-1.9, .3), RN.uniform(3.2, 4.0), RN.uniform(.25, .75)
        C.cylinder(f"Bt{k}", (x, y, h / 2), (0, 0, 0), .006, h, clay("Batang", (.12, .32, .08), .7, 0), None, col, 0, 6)
        m = clay(f"Bunga{k % 3}", warna[k % 3], .5, .1)
        for q in range(5):
            C.sphere(f"Bg{k}{q}", (x + .032 * math.cos(q * 1.257), y - .01, h + .032 * math.sin(q * 1.257)), (.022, .012, .022), m, None, col, 0, segs=8, rings=6)
        C.sphere(f"Bp{k}", (x, y - .018, h), (.016,) * 3, clay("Putik", (1, .8, .15), .5), None, col, 0, segs=8, rings=6)
    h = head("ABEL")
    light("Key", "AREA", (.3, 2.4, 2.2), h, 75, (1, .85, .7), .8)
    light("Rim", "AREA", (-2.2, 6.0, 2.4), h, 70, (1, .5, .35), .8)
    cam([(t0, (-.95, 1.95, 1.32), h, (.31, .70), 36), (t1, (-.95, 2.15, 1.30), h, (.31, .70), 36)], h, 4)
    simpan("S09")


# ======================================================================= S10 kabut menyergap, lampu mati satu-satu
def S10():
    t0, t1 = new_scene("S10", "malam", .03)
    trio_jalan(t0, L(11, .55), 4.4, 3.1, (-.62, 0, .62))
    for P in ("JULE", "ASEP"):
        clay_pose(P, "shock", L(11, .7), Head=(R(-4), 0, R(12 if P == "JULE" else -12)))
        expr(P, "neutral", t0)
        expr(P, "kaget", L(11, .6))
    fog_key(t0, .03)
    fog_key(L(11, .35), .04)
    fog_key(L(11, .75), .17)
    mats = {}
    for i, (nm, k) in enumerate((("DA_LampuJalan2", .52), ("DA_LampuJalan1", .68), ("DA_LampuJalan0", .86))):
        l, t = O[nm].data, L(11, k)
        for tt, e in ((t0, 80), (t - .12, 80), (t - .08, 15), (t - .04, 90), (t, 0)):
            l.energy = e
            l.keyframe_insert("energy", frame=F(tt))
        b = O[nm.replace("LampuJalan", "LampuBohlam")]
        m = b.active_material.copy()
        b.material_slots[0].material = m
        s = next(n for n in m.node_tree.nodes if n.type == "EMISSION").inputs["Strength"]
        for tt, e in ((t - .02, 30), (t, .02)):
            s.default_value = e
            s.keyframe_insert("default_value", frame=F(tt))
    s = next(n for n in bpy.data.materials["DA_Jendela"].node_tree.nodes if n.type == "EMISSION").inputs["Strength"]
    for tt, e in ((L(11, .60), 5), (L(11, .62), .02)):
        s.default_value = e
        s.keyframe_insert("default_value", frame=F(tt))
    light("RimBulan", "AREA", (1.8, 6.5, 3.6), (0, 3.4, 1.2), 95, (.45, .6, 1), 1.2)
    cam([(t0, (.5, 7.3, 1.75), (0, 4.4, 1.5), (.5, .56), 32), (t1, (.35, 6.3, 1.55), (0, 3.1, 1.5), (.5, .60), 35)])
    simpan("S10")


# ======================================================================= trio malam + HP (S11, S13, S14)
TRIO = dict(JULE=((-.55, 2.75, 0), 14), ABEL=((0, 3.0, 0), 0), ASEP=((.55, 2.75, 0), -14))


def hp_trio(t, status):
    hp, = props("PROP_HP")
    out = {}
    for P in ("JULE", "ABEL", "ASEP"):
        q = hp if P == "JULE" else dup(hp, f"HP_{P}")
        f, s = axes(P)
        h = head(P)
        q.location = h + f * .36 - s * .10 + V((0, 0, -.30))
        face_to(q, h)
        tgt = q.location + V((0, 0, -.045)) - f * .01
        if P == "ABEL":
            ik(P, "R", tgt - f * .06, (-.6, .3, -1), (.1, -.7, .7), t)
        else:
            reach(P, "R", tgt, ((-70, 0, 0), -55), t)
        layar(q, status)
        g = light(f"Layar_{P}", "POINT", q.location + (h - q.location) * .32, None, 3.2, (.6, .75, 1), .05)
        out[P] = (q, g)
    return out


def S11():
    t0, t1 = new_scene("S11", "malam", .07)
    for n in ("DA_LampuJalan0", "DA_LampuJalan1", "DA_LampuJalan2"):
        O[n].hide_render = True
    for n in ("DA_Bohlam", "DA_Jendela"):
        next(k for k in bpy.data.materials[n].node_tree.nodes if k.type == "EMISSION").inputs["Strength"].default_value = .02
    cast(**TRIO)
    for P in ("JULE", "ASEP"):
        clay_pose(P, "idle", t0, Head=(R(12), 0, 0))
    turn("ABEL", "head", x=10)
    keyrig("ABEL", t0)
    prop("ABEL", blink=.5, smile=0, t=t0)
    hp = hp_trio(t0, "Penuh")
    for i, P in enumerate(("JULE", "ASEP", "ABEL")):
        q, g = hp[P]
        t = L(12, .40 + i * .07)
        layar(q, "Penuh", t0)
        layar(q, "Lowbat", t)
        for tt, e, c in ((t0, 3.2, (.6, .85, .9)), (t - .02, 3.2, (.6, .85, .9)), (t, 5.0, (1, .12, .06)), (L(12, .82), 3.2, (1, .12, .06)), (t1, 1.3, (1, .10, .05))):
            g.data.energy, g.data.color = e, c
            g.data.keyframe_insert("energy", frame=F(tt))
            g.data.keyframe_insert("color", frame=F(tt))
        if P != "ABEL":
            expr(P, "neutral", t0)
            expr(P, "kaget", t + .1)
    prop("ABEL", brow_up=0, t=L(12, .5))
    prop("ABEL", brow_up=1, blink=.1, mouth_open=.4, t=L(12, .6))
    light("Bulan", "AREA", (1.5, 5.0, 3.2), (0, 2.9, 1.3), 60, (.4, .55, 1), 1)
    light("Isi", "AREA", (0, .4, 2.2), (0, 2.9, 1.3), 9, (.5, .6, 1), 1.5)
    h = head("ABEL")
    q = dup(O["PROP_HP"], "HP_CloseUp")                # HP khusus sisipan, jauh dari set supaya tangan tidak menutup angka
    q.location = (0, 0, 40)
    upd()
    face_to(q, (0, -1, 40.15))
    layar(q, "Lowbat")
    light("CloseUp", "AREA", (-.5, -.5, 40.5), (0, 0, 40), 4, (.45, .6, 1), .4)
    upd()
    tc = L(12, .52)                       # potongan di dalam shot: layar 1% dari sudut pandang Jule
    hj = head("JULE")
    co = cam([(t0, (0, .55, 1.42), h, (.5, .66), 32), (tc - .017, (0, .85, 1.42), h, (.5, .66), 32),
              (tc, q.location + V((.05, -.34, .06)), q.location, (.5, .60), 45), (L(12, .70), q.location + V((.03, -.28, .05)), q.location, (.5, .60), 45),
              (L(12, .70) + .017, (.15, 1.0, 1.25), h, (.5, .66), 32), (t1, (.10, 1.25, 1.28), h, (.5, .66), 32)])
    interp_all(co, "LINEAR")
    simpan("S11")


# ======================================================================= S12 kilas balik: sarapan power bank
def powerbank():
    append(r"D:\Anim\Assets\powerbank-boneka\powerbank_boneka.blend", ["PB_PowerBank"])
    r = O["PB_Root"]
    r["warna"], r["led"] = 0, 4
    r.update_tag()
    return r


def S12():
    t0, t1 = new_scene("S12", "siang", 0)
    cast(ABEL=((0, -.2, 0), 180))
    col = bpy.context.scene.collection
    C.APPLY_BOX_SCALE = True
    C.box("Meja", (0, .42, .86), (1.5, .72, .05), clay("KayuMeja", (.40, .21, .09), .5, 0), col, bevel=.012)
    C.box("Taplak", (0, .42, .888), (.62, .52, .006), clay("Taplak", (.80, .16, .14), .8, 0), col, bevel=.002)
    m, = props("PROP_Mangkok")
    m.location, m.scale = (.02, .42, .892), (1.35,) * 3
    p = powerbank()
    p.location, p.rotation_euler, p.scale = (.02, .43, .955), (R(10), R(-7), R(180)), (2.0,) * 3
    for i in range(9):
        key(p, "location", L(13, i / 8), (.02, .43, .955 + (.014 if i % 2 else 0)))
        key(p, "rotation_euler", L(13, i / 8), (R(10), R(-7 if i % 2 else 5), R(180)))
    keyrig("ABEL", t0)
    turn("ABEL", "head", x=16)
    keyrig("ABEL", t0)
    prop("ABEL", smile=.8, blink=.1, mouth_open=0, brow_up=.3, look_y=-.8, t=t0)
    prop("ABEL", smile=.9, blink=.1, mouth_open=.15, brow_up=.6, look_y=-.8, t=L(13, .55))
    prop("ABEL", smile=.6, blink=0, mouth_open=1, brow_up=1, look_y=-.9, t=L(13, .95))
    # sendok di tangan kanan
    s = C.empty("Sendok", (0, 0, 0), None, col, .02)
    logam = C.make_glossy_mat("Logam", (.7, .7, .72), .18)
    logam.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1
    C.capsule("SendokGagang", (0, 0, 0), (0, 0, 0), .006, .17, logam, s, col, 1, 10)
    C.sphere("SendokKepala", (0, 0, .105), (.024, .010, .034), logam, s, col, 1)
    for t, z in ((t0, 1.12), (L(13, .5), 1.10), (L(13, .95), 1.22)):
        w = V((.26, .22, z))
        ik("ABEL", "R", w, (-.8, .2, -.8), (.2, -.8, .5), t)
        key(s, "location", t, handw("ABEL", "R") + V((-.02, .03, .05)))
        key(s, "rotation_euler", t, (R(-18), R(-28), 0))
    light("Key", "AREA", (1.4, 2.0, 2.2), (0, .1, 1.2), 70, (1, .93, .8), .9)
    light("Isi", "AREA", (-1.6, 1.6, 1.4), (0, .1, 1.2), 25, (.8, .88, 1), 1)
    h = head("ABEL")
    cam([(t0, (-.34, 2.05, 1.30), h, (.56, .73), 42), (L(13, .5), (-.28, 1.75, 1.27), h, (.56, .745), 42), (t1, (-.22, 1.55, 1.25), h, (.55, .76), 42)], h + V((0, .25, 0)), 6)
    simpan("S12")


# ======================================================================= S13 ngecas di puser Abel
def puser_abel(t0, colok, glow=26):
    """Cahaya pink + siluet power bank di balik kaos + tiga kabel ke tiga HP."""
    g = O["ABEL_Rig"]
    upd()
    f, s = axes("ABEL")
    p = O["ABEL_Root"].matrix_world @ V((0, -.135, .99))
    col = bpy.context.scene.collection
    m = emit("PuserPendar", (1, .16, .48), 7, .55)
    d = C.sphere("PuserPendar", p + f * -.012, (.075, .02, .075), m, None, col, 1)
    c = C.sphere("PuserInti", p + f * .002, (.026, .014, .026), emit("PuserInti", (1, .45, .7), 22), None, col, 1)
    l = light("PuserLampu", "POINT", p + f * .22, None, glow, (1, .25, .55), .1)
    for t, k in ((t0, .02), (colok - .1, .02), (colok + .25, 1.25), (colok + .6, 1)):
        for o, b in ((d, V((.075, .02, .075))), (c, V((.026, .014, .026)))):
            key(o, "scale", t, b * k)
        l.data.energy = glow * k
        l.data.keyframe_insert("energy", frame=F(t))
    return p, f


def S13():
    t0, t1 = new_scene("S13", "malam", .05)
    for n in ("DA_LampuJalan0", "DA_LampuJalan1", "DA_LampuJalan2"):
        O[n].hide_render = True
    cast(**TRIO)
    for P in ("JULE", "ASEP"):
        clay_pose(P, "idle", t0, Head=(R(8), 0, R(-14 if P == "JULE" else 14)))
        expr(P, "kaget", t0)
        expr(P, "ketawa", L(14, .6))
    keyrig("ABEL", t0)
    prop("ABEL", blink=.2, smile=.3, brow_up=.4, t=t0)
    prop("ABEL", blink=.45, smile=.9, brow_up=.2, t=L(14, .6))
    hp = hp_trio(t0, "Lowbat")
    p, f = puser_abel(t0, L(14, .22))
    for i, P in enumerate(("JULE", "ASEP", "ABEL")):
        q, g = hp[P]
        b = q.location + V((0, 0, -.118))
        side = dict(JULE=-.12, ABEL=.03, ASEP=.12)[P]
        k = kabel(f"Kabel_{P}", [p, p + f * .10 + V((side * .4, 0, -.02)), p + f * .16 + V((side, 0, -.20)), (p + b) / 2 + V((0, -.05, -.24)), b + V((0, -.01, -.12)), b], .0065, (1, .5, .72), .5)
        k.data.bevel_factor_end = 0
        t = L(14, .22 + i * .1)
        for tt, v in ((t - .02, 0.), (t + .55, 1.)):
            k.data.bevel_factor_end = v
            k.data.keyframe_insert("bevel_factor_end", frame=F(tt))
        layar(q, "Lowbat", t0)
        layar(q, "Penuh", t + .62)
        for tt, e, c in ((t + .60, 2.0, (1, .12, .06)), (t + .62, 4.5, (.35, 1, .55))):
            g.data.energy, g.data.color = e, c
            g.data.keyframe_insert("energy", frame=F(tt))
            g.data.keyframe_insert("color", frame=F(tt))
    light("Bulan", "AREA", (1.5, 5.0, 3.2), (0, 2.9, 1.3), 60, (.4, .55, 1), 1)
    light("Isi", "AREA", (0, .4, 2.2), (0, 2.9, 1.3), 14, (.6, .65, 1), 1.5)
    cam([(t0, (.10, .35, 1.12), p, (.5, .48), 34), (L(14, .30), (.08, 1.35, 1.05), p, (.5, .52), 36), (L(14, .55), (.08, 1.25, 1.05), p, (.5, .52), 36), (t1, (.10, .05, 1.14), p, (.5, .47), 34)])
    simpan("S13")


# ======================================================================= S14 senter nyala, wajah pucat mendekat
def gelapkan():
    for n in ("DA_LampuJalan0", "DA_LampuJalan1", "DA_LampuJalan2"):
        O[n].hide_render = True
    for n in ("DA_Bohlam", "DA_Jendela"):
        next(k for k in bpy.data.materials[n].node_tree.nodes if k.type == "EMISSION").inputs["Strength"].default_value = .02


def S14():
    t0, t1 = new_scene("S14", "malam", .06)
    gelapkan()
    cast(SUNDEL=((0, -4.5, 0), 180))
    prop("SUNDEL", blink=.25, creepy_smile=.0, ghost_eyes=0, brow_angry=.2, t=t0)
    keyrig("SUNDEL", t0)
    r = O["SUNDEL_Root"]
    tn, tm = L(15, .22), L(15, .52)
    ey = 2.55
    key(r, "location", t0, (.05, -4.5, .06))
    key(r, "location", L(15, .40), (.05, -3.6, .08))
    key(r, "location", tm, (.04, .9, .05), interp="BEZIER")
    key(r, "location", tm + .45, (.03, ey - .62, .03))
    key(r, "location", t1, (.03, ey - .55, .03))
    prop("SUNDEL", creepy_smile=0, t=tm)
    prop("SUNDEL", creepy_smile=.55, t=t1)
    turn("SUNDEL", "head", y=14, t=t1)
    for i, x in enumerate((-.35, .06, .40)):
        s = spot_hp(f"Senter{i}", (x, ey - .1, 1.15), (x * .4, -4, 1.75), 0, 30)
        for t, e in ((tn + i * .12 - .02, 0), (tn + i * .12, 170), (tm + .1, 170), (tm + .5, 9)):
            s.data.energy = e
            s.data.keyframe_insert("energy", frame=F(t))
    w = light("Wajah", "AREA", (.45, ey + .1, 1.05), (0, ey - .6, 1.5), 0, (.85, .92, 1), .35)
    for t, e in ((tm, 0), (tm + .45, 5)):
        w.data.energy = e
        w.data.keyframe_insert("energy", frame=F(t))
    light("Rim", "AREA", (-.9, ey - 1.5, 2.2), (0, ey - .6, 1.4), 26, (.35, .5, 1), .6)
    e1 = V((.03, ey - .55, 1.52))
    cam([(t0, (.02, ey + .12, 1.50), (0, -4, 1.45), (.5, .60), 28), (tm, (.02, ey + .10, 1.50), (0, -2, 1.48), (.5, .62), 28), (tm + .45, (.02, ey + .06, 1.50), e1, (.5, .64), 30),
         (t1, (.02, ey + .06, 1.50), e1, (.5, .645), 30)], e1, 5)
    simpan("S14")


# ======================================================================= S15 mata putih polos, tawa
def S15():
    t0, t1 = new_scene("S15", "malam", .06)
    gelapkan()
    cast(SUNDEL=((0, 1.9, 0), 180))
    prop("SUNDEL", blink=.0, ghost_eyes=0, creepy_smile=.5, t=t0)
    prop("SUNDEL", ghost_eyes=1, creepy_smile=.6, t=L(16, .22))
    for i in range(9):
        prop("SUNDEL", mouth_open=(.9 if i % 2 else .3), creepy_smile=1, t=L(16, .45 + i * .06))
    prop("SUNDEL", mouth_open=.4, t=t1)
    turn("SUNDEL", "head", y=10)
    keyrig("SUNDEL", t0)
    b = O["SUNDEL_Rig"].pose.bones["head"]
    q = b.rotation_quaternion.copy()
    for i in range(13):
        b.rotation_quaternion = q @ Quaternion((1, 0, 0), R(3.2 if i % 2 else -2))
        b.keyframe_insert("rotation_quaternion", frame=F(L(16, .42) + i * .13))
    h = head("SUNDEL")
    light("Bawah", "AREA", h + V((.15, .55, -.45)), h, 7, (.85, .93, 1), .3)
    light("Rim", "AREA", h + V((-.6, -.6, .5)), h, 22, (.5, .3, 1), .4)
    light("Rim2", "AREA", h + V((.7, -.5, .3)), h, 14, (.3, .55, 1), .4)
    m = V((-.0, 2.05, 1.52))
    cam([(t0, (.02, 2.90, 1.48), m, (.55, .66), 60), (L(16, .4), (.02, 2.84, 1.48), m, (.55, .66), 60), (t1, (.04, 3.00, 1.40), m, (.52, .67), 54, 6)], m, 5)
    simpan("S15")


# ======================================================================= S16 menutup jalan keluar, punggung bolong
def belatung(P0, n=9, rad=.062):
    b, = props("PROP_Belatung")
    out = []
    for k in range(n):
        q = b if k == 0 else dup(b, f"Belatung{k}")
        a = k / n * math.tau + .3 * (k % 2)
        q.location = V(P0) + V((rad * math.cos(a), .012 * (k % 3) - .008, rad * math.sin(a)))
        q.rotation_euler = (R(-90), 0, a)
        q.scale = (1.15,) * 3
        out.append(q)
    return out


def S16():
    t0, t1 = new_scene("S16", "malam", .05)
    gelapkan()
    cast(SUNDEL=((0, 6.3, .06), 180))
    prop("SUNDEL", hair_reveal=0, hair_float=.1, t=t0)
    prop("SUNDEL", hair_reveal=1, hair_float=.35, t=L(17, .62))
    keyrig("SUNDEL", t0)
    r = O["SUNDEL_Root"]
    upd()
    hole = O["SUNDEL_Rig"].matrix_world @ V((0, .10, .985))
    for q in belatung(hole):
        q.parent = None
        a0 = q.rotation_euler.copy()
        for i in range(8):
            a0.z += R(9 if i % 2 else -9)
            key(q, "rotation_euler", t0 + (t1 - t0) * i / 7, a0)
    hitam = C.sphere("LubangHitam", hole + V((0, .035, 0)), (.074, .012, .074), clay("LubangHitam", (.002, .001, .002), 1, 0), None, bpy.context.scene.collection, 1)
    light("LubangKey", "AREA", hole + V((-.6, -.9, .5)), hole, 0, (.8, .88, 1), .3)
    kl = O["LubangKey"].data
    for t, e in ((L(17, .45), 0), (L(17, .72), 9)):
        kl.energy = e
        kl.keyframe_insert("energy", frame=F(t))
    light("Gerbang", "SPOT", (0, 11, 4.2), (0, 5, .6), 900, (.45, .60, 1), .25, 46)
    s = spot_hp("Senter", (.25, 2.6, 1.35), hole, 60, 26)
    light("Isi", "AREA", (-1.4, 4.2, 1.9), (0, 6.3, 1.1), 10, (.5, .65, 1), .8)
    h = V((0, 6.3, 1.5))
    cam([(t0, (.25, 1.9, 1.35), h, (.5, .60), 32), (L(17, .45), (.20, 2.7, 1.30), h, (.5, .63), 32), (L(17, .72), (.10, 5.15, 1.12), hole, (.5, .60), 42), (t1, (.08, 5.42, 1.10), hole, (.5, .60), 45)])
    simpan("S16")


# ======================================================================= S17 tangan dingin di leher Abel
def S17():
    t0, t1 = new_scene("S17", "malam", .06)
    gelapkan()
    cast(ABEL=((0, 3.0, 0), 0), SUNDEL=((.15, 3.30, .20), 0))
    keyrig("ABEL", t0)
    O["SUNDEL_Root"].scale = (1.08,) * 3
    prop("SUNDEL", ghost_eyes=1, creepy_smile=.35, blink=0, t=t0)
    prop("ABEL", blink=.45, smile=.2, brow_up=0, t=t0)
    ti = L(18, .30)
    prop("ABEL", blink=.45, brow_up=0, mouth_open=0, smile=.2, look_x=0, t=ti - .1)
    prop("ABEL", blink=0, brow_up=1, smile=0, mouth_open=0, look_x=.8, t=ti + .2)
    n = V((0, 3.0, 1.335))                       # leher Abel
    keyrig("SUNDEL", t0)
    turn("SUNDEL", "head", x=6, y=16, t=t0)
    for s, sg in (("L", 1), ("R", -1)):
        ik("SUNDEL", s, n + V((sg * .30, .10, -.12)), (sg, .2, -.2), (-sg * .3, -1, .2), t0)
        ik("SUNDEL", s, n + V((sg * .30, .06, -.10)), (sg, .2, -.2), (-sg * .3, -1, .2), ti - .5)
        ik("SUNDEL", s, n + V((sg * .150, -.055, -.02)), (sg, .1, -.45), (-sg * .62, -.75, .05), ti)
        ik("SUNDEL", s, n + V((sg * .150, -.055, -.02)), (sg, .1, -.45), (-sg * .62, -.75, .05), t1)
    for i in range(12):                          # "Jangan pulang... beliin dulu nasi koneng."
        prop("SUNDEL", mouth_open=.6 if i % 2 else .1, t=L(18, .56 + i * .037))
    prop("SUNDEL", mouth_open=0, t=t1)
    turn("ABEL", "head", x=-5, y=6, t=ti + .2)
    h = head("ABEL")
    light("Key", "AREA", h + V((-.8, -1.1, -.15)), h, 17, (.80, .90, 1), .5)
    light("Rim", "AREA", h + V((1.0, 1.0, .7)), h + V((0, .2, 0)), 45, (.40, .5, 1), .6)
    light("Pink", "POINT", V((0, 2.65, 1.0)), None, 5, (1, .25, .55), .1)
    cam([(t0, (-.12, 1.45, 1.40), h, (.42, .62), 45), (ti, (-.10, 1.55, 1.40), h, (.42, .60), 45), (t1, (-.10, 1.42, 1.43), h, (.42, .60), 45, 5)], h, 4)
    simpan("S17")


# ======================================================================= S18 Asep beli nasi koneng, karetnya dua
def S18():
    t0, t1 = new_scene("S18", "malam", .04)
    cast(ASEP=((-.42, 3.6, 0), 28), SUNDEL=((.50, 3.55, 0), -58))
    clay_pose("ASEP", "idle", t0, Spine=(R(-6), 0, 0))
    expr("ASEP", "kaget", t0)
    expr("ASEP", "ketawa", L(19, .5))
    keyrig("SUNDEL", t0)
    prop("SUNDEL", ghost_eyes=1, creepy_smile=.2, look_y=-.5, t=t0)
    turn("SUNDEL", "head", x=12, t=t0)
    turn("SUNDEL", "head", x=6, y=9, t=L(19, .8))
    b, = props("PROP_NasiBungkus")
    b.scale = (1.35,) * 3
    f, s = axes("ASEP")
    for t, z, d in ((t0, .92, .26), (L(19, .35), 1.12, .40), (t1, 1.13, .41)):
        p = V((-.42, 3.6, z)) + f * d + V((.05, 0, 0))
        key(b, "location", t, p)
        key(b, "rotation_euler", t, (R(22), 0, R(24)))
        for sd, sg in (("L", 1), ("R", -1)):
            reach("ASEP", sd, p + s * sg * .125 + V((0, 0, .02)), t=t)
    h = head("ASEP")
    light("Key", "AREA", (-.9, 1.7, 2.1), (0, 3.4, 1.2), 42, (1, .85, .68), .8)
    light("Rim", "AREA", (1.5, 5.0, 2.6), (.2, 3.4, 1.3), 60, (.42, .55, 1), .8)
    cam([(t0, (.05, 1.05, 1.24), h, (.27, .67), 34), (t1, (.06, 1.25, 1.26), h, (.27, .67), 34)], h, 5)
    simpan("S18")


# ======================================================================= S19 disuap, keluar lagi dari punggung
def makan(t0, rz=90, loc=(0, 3.2, 0)):
    """Sundel menghadap +X (rz=90): lubang punggung terlihat dari sisi -X."""
    prop("SUNDEL", ghost_eyes=1, creepy_smile=.2, hair_reveal=1, t=t0)
    keyrig("SUNDEL", t0)
    return O["SUNDEL_Rig"].matrix_world @ V((0, .11, .985))


def S19():
    t0, t1 = new_scene("S19", "malam", .035)
    cast(SUNDEL=((.12, 3.1, 0), 105), ASEP=((1.05, 3.65, 0), -62))
    clay_pose("ASEP", "idle", t0, Head=(R(8), 0, 0))
    expr("ASEP", "ketawa", t0)
    expr("ASEP", "kaget", L(20, .45))
    hole = makan(t0)
    f, s = axes("SUNDEL")
    k, sp = props("PROP_NasiKoneng", "PROP_NasiSuap")
    k.scale = (.95,) * 3
    k.location = O["SUNDEL_Rig"].matrix_world @ V((.17, -.34, .98))
    ik("SUNDEL", "L", k.location - f * .05 + s * .08 + V((0, 0, -.03)), (1, .2, -.6), (-.3, -.9, 0), t0)
    mul = O["SUNDEL_Rig"].matrix_world @ V((-.03, -.17, 1.40))
    RN = random.Random(5)
    n = 5
    for i in range(n):
        a = L(20, .06 + i * .17)
        ik("SUNDEL", "R", k.location + V((0, 0, .14)) - f * .04, (-1, .1, -.5), (.4, -.8, -.4), a - .24)
        ik("SUNDEL", "R", mul + f * .07 - V((0, 0, .05)), (-1, .1, -.5), (.4, .5, .5), a)
        prop("SUNDEL", mouth_open=.1, t=a - .24)
        prop("SUNDEL", mouth_open=.8, t=a)
        prop("SUNDEL", mouth_open=.15, t=a + .12)
        for q in range(3):                       # keluar dari lubang, jatuh parabola, menumpuk
            o = dup(sp, f"Suap{i}_{q}")
            tt = a + .20 + q * .07
            b = -f
            land = hole + b * (.24 + RN.uniform(0, .16)) + s * RN.uniform(-.10, .10)
            land.z = .03 + .022 * i
            sc_ = RN.uniform(.7, 1.05)
            key(o, "scale", tt - .02, (.0001,) * 3)
            key(o, "scale", tt + .04, (sc_,) * 3)
            for u in (0, .33, .66, 1):
                p = hole.lerp(land, u)
                p.z = hole.z + (land.z - hole.z) * u * u + .05 * math.sin(math.pi * min(1, u * 1.6)) * (u < .62)
                key(o, "location", tt + .42 * u, p)
                key(o, "rotation_euler", tt + .42 * u, (u * RN.uniform(1, 4), u * 2, u))
    show(sp, None, False)
    light("Key", "AREA", (-1.3, 1.3, 1.9), hole, 45, (1, .87, .70), .7)
    light("Rim", "AREA", (1.6, 4.8, 2.6), (.1, 3.1, 1.3), 65, (.42, .55, 1), .8)
    cam([(t0, (-1.35, 1.35, 1.32), hole, (.42, .60), 40), (L(20, .5), (-1.45, 1.55, 1.22), hole, (.42, .60), 40), (t1, (-1.50, 1.75, 1.12), hole, (.42, .60), 38)])
    simpan("S19")


# ======================================================================= S20 disumbat gehu. Pas.
def S20():
    t0, t1 = new_scene("S20", "malam", .035)
    cast(SUNDEL=((.12, 3.1, 0), 90), ABEL=((-.36, 3.56, 0), 50))
    hole = makan(t0)
    keyrig("ABEL", t0)
    prop("ABEL", blink=.35, smile=.5, t=t0)
    g = O["GEHU_Root"]
    show(g, None, True)
    upd()
    k0 = g.matrix_world.to_scale().x
    g.parent = None
    f = V((1, 0, 0))
    ts = L(21, .72)
    body = .115                                   # tinggi pusat badan gehu dari akar
    tgt = hole + V((.035, 0, 0))
    pos = lambda c: c - V((0, 0, body))           # noqa: E731
    G = [(t0, hole + V((-.36, .10, .06))), (L(21, .45), hole + V((-.24, .02, .01))), (ts - .12, hole + V((-.17, 0, 0))), (ts, tgt)]
    g.rotation_euler = (0, 0, R(-90))             # wajah gehu menghadap keluar lubang (-X)
    for t, c in G:
        key(g, "location", t, pos(c))
        key(g, "scale", t, (k0,) * 3)
        if t < ts:
            ik("ABEL", "R", c + V((-.07, .10, -.02)), (-.6, .4, -1), (.2, -1, 0), t)
    key(g, "scale", ts + .06, (1.12 * k0, 1.12 * k0, .92 * k0))
    key(g, "scale", ts + .18, (k0,) * 3)
    ik("ABEL", "R", hole + V((-.30, .26, -.10)), (-.6, .4, -1), (.2, -1, .1), ts + .45)
    for t, v in ((t0, .3), (ts, 0), (ts + .3, 1)):
        g["smile"] = v
        g.keyframe_insert('["smile"]', frame=F(t))
    for i in range(6):
        g["wave"] = float(i % 2)
        g.keyframe_insert('["wave"]', frame=F(ts + .3 + i * .14))
    prop("SUNDEL", brow_angry=0, blink=0, t=ts)
    light("Key", "AREA", (-1.1, 1.5, 1.8), hole, 40, (1, .87, .70), .6)
    light("Rim", "AREA", (1.4, 4.6, 2.4), (.1, 3.1, 1.2), 60, (.42, .55, 1), .8)
    cam([(t0, (-1.95, 2.35, 1.25), hole, (.70, .50), 36), (ts - .1, (-1.70, 2.45, 1.18), hole, (.68, .51), 38), (t1, (-1.20, 2.55, 1.08), hole, (.56, .55), 55)], hole, 5)
    simpan("S20")


# ======================================================================= S21 kenyang, bilang nuhun, balik tidur ke tanah
def S21():
    t0, t1 = new_scene("S21", "malam", .03)
    cast(SUNDEL=((KEPALA[0], KEPALA[1], 0), 180), JULE=((-.62, .95, 0), 170), ASEP=((.66, 1.0, 0), 190))
    keyrig("SUNDEL", t0)
    prop("SUNDEL", ghost_eyes=0, creepy_smile=0, blink=.55, t=t0)
    n = O["SUNDEL_Rig"].matrix_world @ V((0, -.20, 1.16))
    for s, sg in (("L", 1), ("R", -1)):           # tangan ditangkupkan: nuhun
        ik("SUNDEL", s, n + V((-sg * .035, 0, -.06)), (sg, .2, -.7), (-sg * .1, -.2, 1), t0)
    turn("SUNDEL", "head", x=6, t=t0)
    turn("SUNDEL", "head", x=16, t=L(22, .30))
    turn("SUNDEL", "spine", x=12, t=L(22, .30))
    r = O["SUNDEL_Root"]
    ta, tb = L(22, .40), L(22, .74)
    key(r, "location", ta, (KEPALA[0], KEPALA[1], 0))
    key(r, "location", tb, (KEPALA[0], KEPALA[1], KUBUR))
    prop("SUNDEL", blink=1, t=ta)
    for P in ("JULE", "ASEP"):
        clay_pose(P, "idle", t0)
        clay_pose(P, "idle", tb, Shoulder_R=(R(-20), 0, R(-8)), Head=(R(10), 0, 0))
        clay_pose(P, "laugh", tb + .5)
    o = gundukan(KEPALA)
    for t, z in ((ta, -.08), (ta + .4, 0)):
        key(o, "location", t, (0, 0, z))
    h = head("SUNDEL")
    light("Key", "AREA", (-1.0, 5.0, 2.2), (0, 2.3, 1.0), 70, (1, .86, .68), .8)
    light("Rim", "AREA", (1.4, .0, 2.8), (0, 2.6, 1.0), 80, (.45, .58, 1), .8)
    top = V((KEPALA[0], KEPALA[1], .2))
    cam([(t0, (.10, 5.95, 1.45), (0, 2.6, 1.55), (.5, .69), 38), (ta, (.10, 5.95, 1.45), (0, 2.6, 1.5), (.5, .67), 38), (tb, (.10, 5.75, 1.25), top, (.5, .46), 38), (t1, (.10, 5.55, 1.20), top, (.5, .46), 38)])
    simpan("S21")


# ======================================================================= S22 Jule jalan sambil main HP
def S22():
    t0, t1 = new_scene("S22", "malam", .035)
    ky = KEPALA[1]
    cast(JULE=((0, -1.6, 0), 180), SUNDEL=((0, 0, 0), 0))
    hantu_dalam_tanah((KEPALA[0] + .10, ky))
    clay_pose("JULE", "idle", t0, Head=(R(20), 0, 0), Spine=(R(5), 0, 0))
    expr("JULE", "ketawa", t0)
    hp, = props("PROP_HP")
    h = head("JULE")
    f, s = axes("JULE")
    hp.location = h + f * .30 + V((0, 0, -.27))
    face_to(hp, h)
    layar(hp, "Penuh")
    for sd, sg in (("L", 1), ("R", -1)):
        reach("JULE", sd, hp.location + s * sg * .05 - V((0, 0, .03)), t=t0)
    g = light("Layar", "POINT", hp.location - f * .10 + V((0, 0, .05)), None, 5, (.45, 1, .7), .05)
    upd()
    for o in (hp, g):
        mw = o.matrix_world.copy()
        o.parent = O["JULE_Root"]
        o.matrix_world = mw
    jalan("JULE", t0, t1, (0, -1.6, 0), (0, ky - .75, 0), .56, 22)
    light("Key", "AREA", (-1.4, 4.2, 1.8), (0, 1.0, 1.1), 45, (1, .85, .68), .8)
    light("Rim", "AREA", (1.5, -1.8, 2.6), (0, .8, 1.2), 90, (.42, .55, 1), .8)
    p = V((KEPALA[0] + .10, ky, .17))
    light("KeyKepala", "AREA", p + V((.7, 1.0, .5)), p, 7, (.8, .88, 1), .4)
    cam([(t0, (.42, ky + 1.55, .36), p, (.62, .47), 32), (t1, (.36, ky + 1.35, .34), p, (.62, .47), 32)], V((0, 1.2, 1.1)), 6)
    simpan("S22")


# ======================================================================= S23 Krek (cermin S01)
def S23():
    t0, t1 = new_scene("S23", "malam", .03)
    kx, ky = KEPALA
    cast(JULE=((kx + .085, ky - .10, .17), 180), SUNDEL=((0, 0, 0), 0))
    hantu_dalam_tanah(KEPALA)
    ti = t0 + .22
    clay_pose("JULE", "idle", t0, Head=(R(20), 0, 0))
    r = O["JULE_Root"]
    key(r, "location", t0, (kx + .085, ky - .30, .27))
    clay_pose("JULE", "idle", ti, Head=(R(20), 0, 0))
    key(r, "location", ti, (kx + .085, ky - .04, .085))
    expr("JULE", "ketawa", t0)
    expr("JULE", "kaget", ti + .45)
    clay_pose("JULE", "idle", ti + .5, Head=(R(34), 0, 0), Shoulder_L=(R(-15), 0, R(50)), Shoulder_R=(R(-15), 0, R(-50)))
    s = O["SUNDEL_Root"]
    b = s.location.copy()
    for t, d in ((ti - .02, 0), (ti + .06, -.03), (ti + .22, -.012)):
        key(s, "location", t, b + V((0, 0, d)))
    p = V((kx, ky, .20))
    light("Key", "AREA", p + V((1.2, 1.4, 1.0)), p + V((0, 0, .1)), 28, (.85, .92, 1), .7)
    light("Rim", "AREA", p + V((-1.3, -1.4, 1.8)), p + V((0, 0, .4)), 55, (.42, .55, 1), .8)
    light("Hangat", "AREA", p + V((-1.2, 1.2, 1.4)), p + V((0, 0, .9)), 16, (1, .82, .62), .7)
    cam([(t0, p + V((.62, 1.45, -.02)), p + V((0, 0, .02)), (.42, .53), 35), (ti + .2, p + V((.55, 1.25, -.02)), p + V((0, 0, .02)), (.42, .53), 35), (t1, p + V((.55, 1.40, .10)), p + V((0, 0, .02)), (.42, .50), 30)], p, 6)
    simpan("S23")


# ======================================================================= S24 ternyata kepala desanya
def S24():
    t0, t1 = new_scene("S24", "malam", .035)
    kx, ky = KEPALA
    cast(SUNDEL=((kx, ky, -1.2), 180))
    keyrig("SUNDEL", t0)
    prop("SUNDEL", ghost_eyes=1, creepy_smile=0, brow_angry=.0, blink=1, t=t0)
    pk, *gs = props("PROP_PapanKades", "PROP_Ginyal_Jule", "PROP_Ginyal_Asep", "PROP_Ginyal_Abel")
    r = O["SUNDEL_Root"]
    tu, tr, tb = L(25, .10), L(25, .48), L(25, 1) + .15
    key(r, "location", t0, (kx, ky, KUBUR))
    key(r, "location", tu, (kx, ky, KUBUR + .02))
    key(r, "location", tr, (kx, ky, 0))
    prop("SUNDEL", blink=0, brow_angry=1, t=tr)
    prop("SUNDEL", creepy_smile=.8, t=tb)
    pk.scale = (1.15,) * 3
    pk.parent, pk.location, pk.rotation_euler = r, (-.01, -.175, 1.27), (0, 0, 0)
    for t, a in ((tr - .1, 0), (tr + .15, 13), (tr + .40, -9), (tr + .65, 5), (tr + .9, 0)):
        key(pk, "rotation_euler", t, (0, R(a), pk.rotation_euler.z))
    for i, (g, x, yy) in enumerate(zip(gs, (-.36, .40, .03), (.52, .50, .72))):
        p = V((kx + x, ky + yy, 0))
        g.rotation_euler.z = R(180 + (12, -12, 0)[i])
        t = tb + i * .13
        pop(g, t, .85)
        key(g, "location", t, p + V((0, 0, .55)))
        key(g, "location", t + .2, p)
        key(g, "location", t + .28, p + V((0, 0, .05)))
        key(g, "location", t + .36, p)
    f = V((kx, ky + .5, 1.1))
    light("Key", "AREA", (-.9, ky + 2.0, .9), (kx, ky, 1.2), 34, (.88, .93, 1), .7)
    light("Papan", "SPOT", (.5, ky + 2.2, 1.5), (kx, ky, 1.05), 55, (1, .92, .75), .1, 20)
    light("Rim", "AREA", (1.2, ky - 1.5, 2.6), (kx, ky, 1.3), 90, (.40, .52, 1), .8)
    cam([(t0, (.10, ky + 2.55, .62), (kx, ky, .2), (.5, .50), 34), (tu, (.10, ky + 2.55, .62), (kx, ky, .2), (.5, .50), 34), (tr, (.06, ky + 2.45, .82), (kx, ky, 1.5), (.5, .735), 34), (t1, (.04, ky + 2.65, .85), (kx, ky, 1.5), (.5, .755), 34)])
    simpan("S24")


# ======================================================================= S25 puskesmas: tiga batu ginyal
def puskesmas():
    col = bpy.context.scene.collection
    C.APPLY_BOX_SCALE = True
    C.box("PK_Lantai", (0, 0, -.03), (6, 6, .06), clay("PK_Ubin", (.62, .66, .62), .35, 0), col, bevel=0)
    for k in range(-7, 8):
        for ax in (0, 1):
            C.box(f"PK_Nat{ax}{k}", (k * .4 * (1 - ax), k * .4 * ax, .001), ((.008, 6, .003) if ax == 0 else (6, .008, .003)), clay("PK_Nat", (.35, .38, .36), .8, 0), col, bevel=0)
    C.box("PK_Dinding", (0, 1.5, 1.6), (6, .1, 3.2), clay("PK_Krem", (.80, .80, .70), .85, 0), col, bevel=0)
    C.box("PK_DindingBawah", (0, 1.44, .55), (6, .03, 1.1), clay("PK_Hijau", (.20, .44, .36), .6, 0), col, bevel=0)
    C.box("PK_List", (0, 1.42, 1.12), (6, .05, .05), clay("PK_ListKayu", (.86, .84, .76), .5, 0), col)
    C.box("PK_Papan", (0, 1.42, 2.36), (1.9, .04, .36), clay("PK_PapanHijau", (.03, .26, .15), .5, 0), col, bevel=.015)
    C.text_obj("PK_Tulisan", "PUSKESMAS DESA ANU", (0, 1.395, 2.36), (R(90), 0, 0), .135, clay("PK_Huruf", (1, .95, .8), .5, 0, .01, (1, .95, .8), .3), col, None, .004)


def S25():
    t0, t1 = new_scene("S25", "polos", 0, (.30, .36, .38), set_=False)
    puskesmas()
    cast(DEYAN=((-.60, .55, 0), 14))
    prop("DEYAN", hp=0, dompet=0, smile=0, mouth_open=.35, brow_up=1, blink=.1, look_x=.9, t=t0)
    g = O["DEYAN_Rig"].matrix_world
    for s, sg in (("L", 1), ("R", -1)):
        ik("DEYAN", s, g @ V((sg * .40, .10, .80)), (sg, .5, 0), (-sg * .6, .3, -.5))     # memegang pinggang
    turn("DEYAN", "spine", x=6)
    keyrig("DEYAN", t0)
    u, *gs = props("PROP_USG", "PROP_Ginyal_Jule", "PROP_Ginyal_Asep", "PROP_Ginyal_Abel")
    C.box("PK_Meja", (.62, .55, .42), (1.2, .7, .84), clay("PK_MejaPutih", (.82, .84, .82), .4, 0), bpy.context.scene.collection)
    u.location, u.rotation_euler.z, u.scale = (.52, .55, .84), R(-10), (.92,) * 3
    upd()
    xs = (-.30, .0, .30)
    for i, (q, x) in enumerate(zip(gs, xs)):
        w = u.matrix_world @ V((x, -.10, .40))
        q.location, q.rotation_euler.z = w, R(-10)
        pop(q, L(26, .52 + i * .06), .80)
    w = gs[2].location
    # HP dicas dari batu Abel
    hp, = props("PROP_HP")
    hp.scale = (1.1,) * 3
    tp = L(26, .80)
    hp.location = w + V((-.02, -.33, -.10))
    hp.rotation_euler = (R(-52), 0, R(-6))
    pop(hp, tp, 1.1)
    layar(hp, "Lowbat", t0)
    layar(hp, "Penuh", L(26, .94))
    port = w + V((-.045, -.115, .09))
    k = kabel("KabelGinyal", [port, port + V((0, -.09, 0)), port + V((.10, -.16, -.06)), hp.location + V((.11, -.05, .0)), hp.location + V((.025, -.06, -.066)), hp.location + V((0, -.048, -.062))], .006, (1, .5, .72), .6)
    k.data.bevel_factor_end = 0
    for t, v in ((tp - .02, 0.), (tp + .35, 1.)):
        k.data.bevel_factor_end = v
        k.data.keyframe_insert("bevel_factor_end", frame=F(t))
    light("GlowAbel", "POINT", w + V((0, -.25, .1)), None, 1.6, (1, .25, .55), .06)
    light("Key", "AREA", (1.2, -2.2, 2.6), (0, .5, 1.2), 95, (1, .97, .9), 1.2)
    light("Isi", "AREA", (-1.8, -1.6, 1.8), (-.4, .5, 1.2), 40, (.75, .9, 1), 1.2)
    h = head("DEYAN")
    c1, c2 = u.matrix_world @ V((0, -.05, .66)), w + V((0, 0, .18))
    cam([(t0, (-.05, -2.5, 1.40), h, (.33, .70), 36), (L(26, .42), (-.02, -2.3, 1.40), h, (.31, .70), 36), (L(26, .60), (.48, -1.15, 1.42), c1, (.5, .60), 36),
         (L(26, .74), (.48, -1.10, 1.42), c1, (.5, .60), 36), (L(26, .88), (.66, -1.00, 1.40), c2, (.5, .76), 38), (t1, (.66, -.96, 1.40), c2, (.5, .76), 38)])
    simpan("S25")


# ======================================================================= S26 loop ke frame 1
def S26():
    t0, t1 = adegan_injak("S26")
    p = V((KEPALA[0], KEPALA[1], .20))
    deyan_angkat_kaki(.05, t0)
    deyan_angkat_kaki(.45, t0 + (t1 - t0) * .55)
    deyan_angkat_kaki(.37, t1)
    light("Key", "AREA", p + V((1.4, 1.5, 1.2)), p + V((0, 0, .1)), 60, (1, .92, .8), .8)
    light("Isi", "AREA", p + V((-1.5, 1.2, .5)), p + V((0, -.3, .7)), 25, (.7, .8, 1), 1)
    cam([(t0, p + V((.95, 2.9, .9)), p + V((-.19, -.4, 1.40)), (.42, .74), 35), (t1, p + V((.72, 1.75, .02)), p + V((0, 0, .02)), (.40, .52), 35)], p, 5)
    simpan("S26")


if __name__ == "__main__":
    want = [a for a in sys.argv[sys.argv.index("--") + 1:]] if "--" in sys.argv else []
    for sid in want or list(TM["shots"]):
        globals()[sid]()
