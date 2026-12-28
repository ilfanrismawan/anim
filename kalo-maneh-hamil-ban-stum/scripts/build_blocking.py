"""Blocking scene per beat (storyboard v2) -> scenes/blocking/Sxx_blocking.blend + renders/blocking/Sxx/fNNNN.png

blender -b --factory-startup --python-exit-code 1 -P scripts/build_blocking.py -- [S01 S05 ...] [--norender]
Aset di-APPEND (bukan link) supaya kontrol & pose bisa diubah di tiap scene. Kunci ditulis terhadap BEATS
(estimasi storyboard), lalu di-remap ke timing VO asli dari postproduction/vo_alignment/beat_timing.json. Kamera 9:16, 60 fps. Hanya blocking: gerak kasar 2–4 kunci per beat."""
import json
import math
import sys
from pathlib import Path
import bpy
from mathutils import Matrix, Vector as V

P = Path(__file__).resolve().parents[1]
A = P / "assets"
OUT, FR = P / "scenes" / "blocking", P / "renders" / "blocking"
F = dict(
    MANEH=A / "maneh_hamil/CHR_MieAyam_Hamil.blend", BAN=A / "ban_stum/PROP_BanStum.blend", ABEL=A / "abel/CHR_Abel.blend",
    DAJJAL=A / "dajjal_bocil/CHR_Dajjal_Bocil.blend", SUNDEL=A / "sundel_baddie_v2/CHR_Sundel_Baddie.blend",
    KUNTI=P.parent / "ketika-maneh-jadi-mie-ayam/assets/kunti_baddie/CHR_Kunti_Baddie.blend",
    SEK=A / "env_sekolah/ENV_Sekolah.blend", GEHU=A / "gehu_toge/SET_PohonToge_AbelGehu.blend", PROPS=A / "sekolah_props/SET_Props_BanStum.blend",
    V3=A / "props_v3/SET_Props_V3.blend", LOMBA=A / "lomba_props/SET_Props_Lomba.blend", KKJ=A / "kkajhe/CHR_Kkajhe_Doom.blend",
    BED=P.parent / "ketindihan/assets/SET_bedroom.blend", GURU=A / "guru_bk/CHR_GuruBK.blend",
    BAN1=A / "ban_stum/PROP_BanStum_v1_silinder.blend", DAMKAR=A / "damkar/PROP_Damkar.blend")
STUM, BANSC = 3.0, 1.6                         # skala stum utuh (ukuran asli ±2 m) & ban/drum saja (S10 dst., Ø ±0,83 m)
BEATS = dict(S01=(1, 204), S02=(205, 360), S03=(361, 606), S04=(607, 972), S05=(973, 1140), S06=(1141, 1548), S07=(1549, 1824),
             S08=(1825, 2208), S09=(2209, 2304), S10=(2305, 2580), S11=(2581, 2802), S12=(2803, 3168), S13=(3169, 3390),
             S14=(3391, 3828), S15=(3829, 4074), S16=(4075, 4278), S17=(4279, 4410))
# BEATS = rentang tempat kunci ditulis (estimasi lama). VO = rentang asli hasil Whisper; kunci di-remap ke sini.
_T = json.loads((P / "postproduction/vo_alignment/beat_timing.json").read_text(encoding="utf-8"))
_ids = list(_T["beats"])
_st = [round(_T["beats"][k][0] * 60) + 1 for k in _ids] + [round(_T["end_sec"] * 60) + 1]
VO = {k: (_st[i], _st[i + 1] - 1) for i, k in enumerate(_ids)}
ANCH = {k: [(BEATS[k][0] + o, round(t * 60) + 1) for o, t, *_ in v] for k, v in _T["anchors"].items()}
FROZEN = {}                                   # kunci bawaan aset {aksi: {(path, idx, frame)}}; tidak di-remap
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
RENDER = "--norender" not in args
SEL = [a for a in args if a in BEATS] or list(BEATS)
STAGE = None
KX, NX = 25.0, -25.0                          # kelas & kantin di ENV_Sekolah


class Asset:
    def __init__(self, objs, acts):
        self.objs, self.acts = objs, acts

    def o(self, n):
        for x in self.objs:
            if x.name == n or x.name.rsplit(".", 1)[0] == n:
                return x
        raise KeyError(n)

    def rig(self):
        return next(x for x in self.objs if x.type == "ARMATURE")


def load(key, cols, actions=()):
    before = set(bpy.data.actions)
    with bpy.data.libraries.load(str(F[key]), link=False) as (src, dst):
        miss = [c for c in cols if c not in src.collections]
        if miss:
            raise KeyError(f"{miss} tidak ada di {F[key].name}")
        dst.collections = list(cols)
        dst.actions = [a for a in actions if a in src.actions]
    for act in set(bpy.data.actions) - before:  # hanya aksi yang baru datang dari file aset
        if act.name not in FROZEN:
            FROZEN[act.name] = {(fc.data_path, fc.array_index, kp.co.x) for fc in fcurves(act) for kp in fc.keyframe_points}
    acts = {a.name.rsplit(".", 1)[0] if a.name[-4:-3] == "." else a.name: a for a in dst.actions}
    objs = []
    for c in dst.collections:
        STAGE.children.link(c)
        objs += list(c.all_objects)
    extra = []
    for x in objs:                            # root induk yang ada di luar sub-collection ikut masuk scene
        p_ = x.parent
        while p_ is not None:
            if not p_.users_collection:
                STAGE.objects.link(p_)
                extra.append(p_)
            p_ = p_.parent
    return Asset(objs + extra, acts)


def group(asset, name):
    e = bpy.data.objects.new(name, None)
    STAGE.objects.link(e)
    for o in asset.objs:
        if o.parent is None and o is not e:
            o.parent = e
    return e


def hide_names(prefixes):
    for o in bpy.data.objects:
        if o.name.startswith(prefixes):
            o.hide_render = o.hide_viewport = True


def kloc(o, keys, rot=None):
    for f, p in keys:
        o.location = p
        o.keyframe_insert("location", frame=f)
    if rot is not None:
        o.rotation_euler.z = math.radians(rot)


def krot(o, keys):
    for f, z in keys:
        o.rotation_euler.z = math.radians(z)
        o.keyframe_insert("rotation_euler", index=2, frame=f)


def kprop(o, k, keys):
    for f, v in keys:
        o[k] = float(v)
        o.keyframe_insert(f'["{k}"]', frame=f)


def pose(asset, name, rig=None):
    r = rig or asset.rig()
    r.animation_data_create()
    r.animation_data.action = asset.acts[name]


def hide_keys(objs, keys):
    for o in objs:
        for f, h in keys:
            o.hide_render = h
            o.hide_viewport = h
            o.keyframe_insert("hide_render", frame=f)
            o.keyframe_insert("hide_viewport", frame=f)


def place(root, local, target, rotz=0.):
    """Geser root supaya titik lokal aset jatuh di target (rotz derajat)."""
    R = Matrix.Rotation(math.radians(rotz), 3, "Z")
    root.location = V(target) - R @ V(local)
    root.rotation_euler.z = math.radians(rotz)


def cam(keys, lens):
    d = bpy.data.cameras.new("CAM")
    d.sensor_fit = "VERTICAL"
    d.lens, d.clip_start, d.clip_end = lens, .02, 3000
    o = bpy.data.objects.new("CAM", d)
    STAGE.objects.link(o)
    for f, p, t in keys:
        o.location = p
        o.rotation_euler = (V(t) - V(p)).to_track_quat("-Z", "Y").to_euler()
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("rotation_euler", frame=f)
    bpy.context.scene.camera = o
    return o


def light(kind, loc, tgt, e, col=(1, .95, .9), size=2.):
    d = bpy.data.lights.new(kind, kind)
    d.energy, d.color = e, col
    if kind == "AREA":
        d.size = size
    if kind == "SUN":
        d.angle = .06
    o = bpy.data.objects.new("LIGHT_" + kind, d)
    STAGE.objects.link(o)
    o.location = loc
    o.rotation_euler = (V(tgt) - V(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def world(key=None, name=None, col=(.05, .06, .09), strength=1.):
    if key:
        with bpy.data.libraries.load(str(F[key]), link=False) as (src, dst):
            dst.worlds = [name]
        bpy.context.scene.world = dst.worlds[0]
        return
    w = bpy.data.worlds.new("W")
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*col, 1)
    bg.inputs[1].default_value = strength
    bpy.context.scene.world = w


def indoor(c, e=1.):
    light("AREA", (c[0] - 2.5, c[1] - 3.5, 3.0), c, 700 * e, (1, .9, .8), 4)
    light("AREA", (c[0] + 3, c[1] - 1.5, 2.2), c, 260 * e, (.7, .8, 1), 3)
    light("AREA", (c[0], c[1] + 3, 3.0), c, 420 * e, (.6, .7, 1), 3)


def outdoor(sore=False):
    light("SUN", (0, 0, 10), (-3, 4, 0) if not sore else (4, 3, 0), 2.2 if sore else 3.4, (1, .72, .5) if sore else (1, .95, .88))


# ================================================================ beat
def maneh(act, loc_keys, rotz=0., hamil=0., extra=()):
    m = load("MANEH", ["CHR_MieAyam"], [act] + list(extra))
    r = m.o("MIE_Root")
    kloc(r, loc_keys, rotz)
    r["hamil"] = float(hamil)
    pose(m, act)
    return m


def ban(loc_keys, roll=None, sc=STUM, yaw=None, v=2, **pr):
    """v=2: stum utuh (mesin gilas, depan -Y), yaw None = otomatis menghadap arah gerak; angka = tetap; list = kunci.
    v=1: hanya ban/drum berwajah (dipakai mulai S10 "nyaho-nyaho nyah"), sumbu gelinding Y, wajah -Y, yaw default 0."""
    if v == 1:
        sc = BANSC if sc == STUM else sc
        yaw = 0. if yaw is None else yaw
    b = load("BAN" if v == 2 else "BAN1", ["PROP_BanStum"])
    r = b.o("BANSTUM_Root")
    r.scale = (sc, sc, sc)
    kloc(r, loc_keys)
    if yaw is None:
        ys, prev = [], None
        for i, (f, p) in enumerate(loc_keys):
            q = loc_keys[i + 1][1] if i + 1 < len(loc_keys) else p
            o_ = p if i + 1 < len(loc_keys) else (loc_keys[i - 1][1] if i else p)
            d = V(q) - V(o_) if i + 1 < len(loc_keys) else V(p) - V(o_)
            y = math.degrees(math.atan2(d.x, -d.y)) if d.xy.length > .05 else prev
            if y is not None and prev is not None:
                y = prev + (y - prev + 180) % 360 - 180          # jalan terpendek
            ys.append(y)
            prev = y if y is not None else prev
        first = next((y for y in ys if y is not None), 0.)
        ys = [first if y is None else y for y in ys]
        for i in range(1, len(ys)):
            if ys[i] is None:
                ys[i] = ys[i - 1]
        krot(r, [(f, y) for (f, _), y in zip(loc_keys, ys)])
    elif isinstance(yaw, list):
        krot(r, yaw)
    else:
        r.rotation_euler.z = math.radians(yaw)
    if roll:
        kprop(r, "roll", roll)
    for k, v in pr.items():
        kprop(r, k, v) if isinstance(v, list) else r.__setitem__(k, float(v))
    return b


def bedroom():
    bd = load("BED", ["SET_bedroom"])
    r = bd.o("SET_Root")
    r["front_wall_visible"] = 0.
    r["lamp_on"] = 1.
    return bd


MB, MR = V((-.55, -.45, 0)), -20.                      # posisi & arah maneh di kamar


def ml(x, y, z):
    """titik lokal maneh (depan -Y) -> dunia."""
    return MB + Matrix.Rotation(math.radians(MR), 3, "Z") @ V((x, y, z))


KELUAR = ml(0, -.52, .40)                                # stum setengah keluar dari bawah hoodie perut


def kamar(a, b, hamil_keys, cam_keys):
    bedroom()
    world(col=(.02, .025, .05), strength=.4)
    m = maneh("POSE_Panik", [(a, tuple(MB))], MR)
    kprop(m.o("MIE_Root"), "hamil", hamil_keys)
    kprop(m.o("MIE_Root"), "panic", [(a, 1)])
    indoor((-.5, -.4, 1), .6)
    cam(cam_keys, 32)


def S01(a, b):
    # keguguran absurd: stum mini nyelonong keluar dari bawah hoodie, "plok" ke lantai, perut kempes kayak balon
    kamar(a, b, [(a, 1), (a + 26, 1), (a + 40, -.15), (a + 48, 0)],
          [(a, (.65, -3.0, 1.05), (-.50, -.60, .72)), (a + 36, (.65, -3.0, 1.05), (-.50, -.75, .55)),
           (a + 64, (2.7, -3.6, 1.6), (-.55, -1.2, 1.0)), (b, (2.6, -3.9, 1.4), (-.7, -1.4, .9))])
    # keluar kecil (frame 1 terbaca), plok ke lantai, lalu "dor" membesar ke ukuran asli dan melaju pergi
    bs = ban([(a, KELUAR), (a + 18, ml(0, -.62, .36)), (a + 28, ml(.18, -.72, .18)), (a + 34, ml(.35, -.75, 0)), (a + 40, ml(.35, -.75, 0)),
              (a + 58, (-.35, -1.75, 0)), (a + 95, (-.35, -1.75, 0)), (b, (-.45, -3.9, 0))],
             [(a, 0), (a + 95, 0), (b, -2)], sc=.38, yaw=[(a, MR), (a + 40, MR), (a + 58, 0), (b, 3)],
             squash=[(a + 33, 0), (a + 35, -.6), (a + 42, .2), (a + 48, 0)], cry=[(a, 0), (a + 34, .6), (a + 50, 0)], dot=1)
    r = bs.o("BANSTUM_Root")
    hide_names(("PROP_Ball", "SET_Skirting_F"))         # bola & list lantai depan (dinding depan memang disembunyikan)
    big = 2.4                                            # kamar cuma 3,7 x 3,2 m: celah lemari-kasur ±1,1 m
    for f, v in ((a + 40, .38), (a + 52, big * 1.12), (a + 58, big * .96), (a + 64, big)):
        r.scale = (v, v, v)
        r.keyframe_insert("scale", frame=f)


def S17(a, b):
    # loop ke frame 1: stum balik di perut dan mulai nyelonong keluar lagi
    kamar(a, b, [(a, 1)], [(a, (.65, -3.0, 1.05), (-.50, -.60, .72)), (b, (.65, -3.0, 1.05), (-.50, -.60, .72))])
    ban([(a, ml(0, -.40, .40)), (b, ml(0, -.50, .40))], None, sc=.55, yaw=MR, v=1, dot=1)          # yang tersisa hanya ban


def S02(a, b):
    """"jangan langsung manggil damkar, kalemin weh!": jempol di 113 -> di kata "damkar" mobil damkar berwajah ngerem
    di depan jendela, sirene merah-biru menyapu kamar, meriam air dari mulutnya menyemprot muka maneh -> "kalemin weh":
    semprot & sirene mati, mobil mundur pergi, maneh (lebih tenang) lari ke pintu."""
    bd = bedroom()
    world(col=(.02, .025, .05), strength=.4)
    hp = load("PROPS", ["PROP_HP_Damkar"])
    place(hp.o("PROPS_Root"), (-2.25, 0, .09), (-.47, -1.47, 1.15), 15)   # di depan mi maneh (posisi maneh S02 baru)
    hp_off = a + 44                                     # HP disimpan saat cut ke kamar
    hide_keys(hp.objs, [(a, False), (hp_off + 1, True)])
    # luar jendela: langit malam dimundurkan supaya ada ruang untuk mobil, jalan aspal di luar dinding kanan
    sky = bd.o("SET_WindowSky")
    bpy.context.view_layer.update()
    c = sum((sky.matrix_world @ V(q) for q in sky.bound_box), V()) / 8
    sky.matrix_world = Matrix.Translation(c + V((8, 0, 2.5))) @ Matrix.Scale(4.5, 4) @ Matrix.Translation(-c) @ sky.matrix_world
    me = bpy.data.meshes.new("LUAR_Aspal")
    me.from_pydata([(1.86, -9, -.01), (14, -9, -.01), (14, 11, -.01), (1.86, 11, -.01)], [], [(0, 1, 2, 3)])
    asp = bpy.data.materials.new("MAT_LuarAspal")
    asp.diffuse_color = (.03, .03, .035, 1)
    asp.use_nodes = True
    asp.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.03, .03, .035, 1)
    asp.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .55
    me.materials.append(asp)
    STAGE.objects.link(bpy.data.objects.new("LUAR_Aspal", me))
    # maneh: panik menghadap jendela (rig 1), lalu lari ke pintu (rig 2); build_anim memperhalus pergantiannya
    t = a + 100
    M0 = V((-.2, -.95, 0))                              # maneh kiri frame, wajah mobil di jendela, semprotan lewat jendela
    m1 = maneh("POSE_Panik", [(a, tuple(M0))], 128)
    kprop(m1.o("MIE_Root"), "panic", [(a, .8)])
    m2 = maneh("POSE_Lari", [(t, tuple(M0)), (b, (-1.2, .42, 0))], -138)
    kprop(m2.o("MIE_Root"), "panic", [(a, .8)])
    hide_keys(m1.objs, [(a, False), (t, True)])
    hide_keys(m2.objs, [(a, True), (t, False)])
    # mobil damkar: depan menghadap -X (ke jendela), wajah pas di bingkai jendela
    dk = load("DAMKAR", ["PROP_Damkar"])
    R = dk.o("DAMKAR_Root")
    R.rotation_euler.z = math.radians(-90)
    PARK = V((5.43, 2.5, 0))                            # air lewat kaca kanan, bukan tiang tengah jendela                            # mulut mobil segaris muka maneh -> tengah jendela
    tiba, pergi0, pergi1 = a + 50, a + 96, a + 126
    kloc(R, [(a + 44, PARK + V((0, 7.5, 0))), (tiba - 3, PARK + V((0, -.15, 0))), (tiba, PARK), (pergi0, PARK),
             (pergi1, PARK + V((0, -8, 0)))])
    # roda: mobil bergerak ke -Y dunia = ke kanan-lokalnya (badan diputar -90), jadi roda dihitung dari jarak saja
    kprop(R, "roda", [(a + 44, 0), (tiba - 3, 7.35 / (math.tau * .45)), (tiba, 7.5 / (math.tau * .45)), (pergi0, 7.5 / (math.tau * .45)),
                      (pergi1, 7.5 / (math.tau * .45) + 8 / (math.tau * .45))])
    # ngerem: badan mengangguk ke depan lalu balik (sumbu lokal X = sumbu dunia Y setelah diputar)
    for f, ang in ((tiba - 4, 0), (tiba, 4), (tiba + 6, -1.5), (tiba + 12, 0)):
        R.rotation_euler.y = math.radians(ang)
        R.keyframe_insert("rotation_euler", index=1, frame=f)
    # sirene kedip bergantian, lampu merah-biru menyapu kamar lewat jendela
    lr = light("POINT", (2.25, .35, 1.75), (0, 0, 0), 0, (1, .08, .06))
    lb = light("POINT", (2.25, .95, 1.75), (0, 0, 0), 0, (.1, .3, 1))
    lr.data.shadow_soft_size = lb.data.shadow_soft_size = .3
    on = list(range(a + 45, pergi0 + 4, 6))
    for i, f in enumerate(on):
        red = i % 2 == 0
        kprop(R, "lampu_merah", [(f, 1 if red else .05)])
        kprop(R, "lampu_biru", [(f, .05 if red else 1)])
        for L, val in ((lr, 2600 if red else 0), (lb, 0 if red else 2600)):
            L.data.energy = val
            L.data.keyframe_insert("energy", frame=f)
    kprop(R, "lampu_merah", [(a, 0), (a + 44, 0), (pergi0 + 6, 0)])
    kprop(R, "lampu_biru", [(a, 0), (a + 44, 0), (pergi0 + 6, 0)])
    for L in (lr, lb):
        for f in (a, a + 44, pergi0 + 6):
            L.data.energy = 0
            L.data.keyframe_insert("energy", frame=f)
    for L in (lr, lb):                                  # kedip tegas, bukan memudar
        for fc in L.data.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            for k in fc.keyframe_points:
                k.interpolation = "CONSTANT"
    light("AREA", (4.0, -1.2, 3.2), PARK + V((-2.2, 0, 1.2)), 260, (1, .85, .65), 2)   # lampu jalan menerangi wajah mobil
    # meriam air: diarahkan ke muka maneh (rig 1), panjang = jarak moncong -> muka
    S = bpy.context.scene
    S.frame_set(tiba + 10)
    R.location = PARK
    bpy.context.view_layer.update()
    lip = next(o for o in m1.objs if o.name.split(".")[0] == "MIE_Bibir")
    mouth = sum((lip.matrix_world @ V(q) for q in lip.bound_box), V()) / 8
    mer, arah = dk.o("Damkar_Meriam"), dk.o("Damkar_Arah")
    piv = mer.matrix_world.translation
    tgt = mouth + V((.1, .06, .02))                     # sedikit di depan muka (permukaan wajah)
    q = (tgt - piv).to_track_quat("-Y", "Z")
    mer.matrix_world = Matrix.Translation(piv) @ q.to_matrix().to_4x4()
    bpy.context.view_layer.update()
    arah.scale.y = (tgt - arah.matrix_world.translation).length
    kprop(R, "semprot", [(a, 0), (tiba + 2, 0), (tiba + 6, 1), (pergi0 - 6, 1), (pergi0 - 3, 0)])
    indoor((-.5, -.4, 1), .6)
    # kamera: insert HP -> cut ke kamar (bahu maneh, jendela + wajah damkar) -> cut lebar saat maneh lari ke pintu
    cam([(a, (-.40, -1.84, 1.2), (-.47, -1.47, 1.15)), (a + 44, (-.38, -1.94, 1.2), (-.47, -1.47, 1.13)),
         (a + 45, (-.78, -2.6, 1.75), (1.55, .4, 1.3)), (t - 1, (-.7, -2.48, 1.72), (1.55, .42, 1.3)),
         (t, (.5, -2.4, 1.25), (-1.0, .2, .95)), (b, (.4, -2.6, 1.25), (-1.2, .3, .9))], 22)
    # (kamera kamar di luar dinding depan yang disembunyikan, kanan lemari; posisi lama masuk ke lemari)
    c_ = S.camera
    for f, ln in ((a, 40), (a + 44, 40), (a + 45, 20)):   # insert HP tetap tele 40 mm, kamar lebar 20 mm
        c_.data.lens = ln
        c_.data.keyframe_insert("lens", frame=f)
    c_.data.animation_data.action.layers[0].strips[0].channelbags[0].fcurves[0].keyframe_points[1].interpolation = "CONSTANT"
    for fc in c_.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
        for k in fc.keyframe_points:                    # cut keras antar shot
            if int(k.co.x) in (a + 44, t - 1):
                k.interpolation = "CONSTANT"


def kampung():
    load("GEHU", ["ENV_PohonToge", "ENV_RumahAbel", "ENV_LatarKampung"])
    world("GEHU", "BG_Langit_Sore")
    outdoor(True)


def S03(a, b):
    kampung()
    ab = load("ABEL", ["CHR_Abel"], ["POSE_Lambai"])
    kloc(ab.o("ABEL_Root"), [(a, (2.2, 0.0, 0))], -15)       # di halaman antara pagar & teras, bukan di pot
    pose(ab, "POSE_Lambai")
    kprop(ab.o("GEHU_Root"), "wave", [(a, 0), (a + 60, 1), (a + 120, 0), (a + 180, 1)])
    # jalan kampung y -2: stum (lebar 1,4 m) bebas dari pagar (y -0,45) & tembok tetangga (x 4,25, y > -1,35)
    ban([(a, (3.8, -2.3, 0)), (a + 150, (-1.6, -2.1, 0)), (a + 175, (-2.2, -2.1, .5)), (b, (-2.9, -2.0, 0))], [(a, 0), (b, -8)])
    maneh("POSE_Lari", [(a, (6.6, -2.1, 0)), (b, (1.2, -2.0, 0))], -90)       # hadap arah lari (-X); dulu 95 = lari mundur
    cam([(a, (8.8, -6.8, 1.6), (3.4, -.8, 1.0)), (a + 120, (3.0, -7.6, 1.8), (.4, -.6, 1.1)), (b, (-.4, -7.2, 1.6), (-2.4, -.8, 1.0))], 26)


def S04(a, b):
    kampung()
    dj = load("DAJJAL", ["CHR_Dajjal_Bocil"], ["POSE_Gandeng"])
    ku = load("KUNTI", ["CHR_Kunti_Baddie"], ["POSE_Baddie"])
    su = load("SUNDEL", ["CHR_Sundel_Baddie"], ["POSE_Baddie"])
    # revisi 20 Des: Kunti & Sundel wajib jelas. Dulu Sundel di x .05 terpotong tepi kanan, dan ketiganya
    # sudah membalik badan (-120) sebelum kata "Sundel" (VO 716 = beat a+164), jadi wajah tak terlihat.
    # Sekarang: Kunti kiri, Dajjal tengah, Sundel kanan, semua masuk frame, menghadap kamera sampai
    # "Sundel Badi" selesai (a+200), lalu berbalik 3/4 (-70, bukan membelakangi) dan berjalan ke kiri.
    for x, (asset, root, act) in zip((-1.05, -1.85, -.25), ((dj, "DAJJAL_Root", "POSE_Gandeng"), (ku, "KUNTI_Root", "POSE_Baddie"), (su, "SUNDEL_Root", "POSE_Baddie"))):
        kloc(asset.o(root), [(a + 205, (x, -1.0, 0)), (b, (x - 1.6, -.95, 0))])      # di luar pagar (y -0,45)
        krot(asset.o(root), [(a, 0), (a + 200, 0), (a + 225, -70)])
        pose(asset, act)
    # sinar sore datang dari belakang mereka: wajah & baju hitam Sundel gelap -> lampu isi dari sisi kamera
    light("AREA", (-.6, -4.2, 2.4), (-1.05, -1.0, 1.1), 260, (1, .9, .82), 3.0)
    light("AREA", (.9, -2.6, 1.9), (-.25, -1.0, 1.2), 90, (1, .88, .8), 1.2)      # aksen ekstra untuk Sundel
    # revisi 19 Des: tidak dipegang (tembus badan); stum ikut nyelonong di belakang Dajjal seperti dituntun
    ban([(a, (3.2, -1.45, 0)), (a + 110, (2.0, -1.45, 0)), (a + 120, (2.0, -1.45, 0)), (b, (-.2, -1.45, 0))], [(a, 0), (b, 3)])
    maneh("POSE_Lari", [(a, (5.2, -1.9, 0)), (b, (1.4, -1.8, 0))], -90)
    # bertiga masuk frame: mulai condong ke Kunti ("Kunti Badi" a+67), geser ke Sundel ("Sundel Badi" a+164),
    # lalu mundur melebar mengikuti mereka berjalan + ban stum & maneh masuk dari kanan
    cam([(a, (-1.0, -4.1, .75), (-1.35, -1.0, 1.05)), (a + 100, (-1.15, -3.9, .8), (-1.4, -1.0, 1.05)),
         (a + 150, (-.45, -3.9, .8), (-.75, -1.0, 1.05)), (a + 205, (-.4, -4.0, .8), (-.8, -1.0, 1.0)),
         (a + 270, (-.6, -5.4, 1.1), (-1.9, -1.0, .95)), (b, (-.4, -7.0, 1.5), (-2.3, -1.0, .9))], 28)


def sekolah(cols, siang=True):
    load("SEK", cols)
    if siang:
        world("SEK", "BG_Langit_Siang")
        outdoor()


def S05(a, b):
    sekolah(["ENV_Kantin"], False)
    world(col=(.35, .4, .5), strength=.6)
    sp = load("PROPS", ["CHR_SapiTeh"])
    place(sp.o("PROPS_Root"), (5.5, 0, 0), (NX + .6, 1.9, 0))
    kprop(sp.o("PROPS_Root"), "seruput", [(a, 0), (a + 50, 1), (b, 1)])
    maneh("POSE_Lari", [(a, (NX + 3.2, -.6, 0)), (b, (NX - 3.4, -.6, 0))], -90)
    indoor((NX, 1, 1), 1.1)
    cam([(a, (NX + 2.6, -3.2, 1.2), (NX + 2.0, .8, .9)), (b, (NX - 2.4, -3.2, 1.2), (NX - 1.6, .8, .9))], 34)


def kelas():
    sekolah(["ENV_Kelas"], False)
    world(col=(.45, .5, .6), strength=.7)
    indoor((KX, 0, 1), 1.2)


def S06(a, b):
    kelas()
    pr = load("PROPS", ["PROP_BukuPR"])
    place(pr.o("PROPS_Root"), (-1.0, 0, 0), (KX, 1.6, .74))
    dj = load("DAJJAL", ["CHR_Dajjal_Bocil"], ["POSE_Dorong"])
    kloc(dj.o("DAJJAL_Root"), [(a, (KX + .85, 1.05, 0))], 30)
    pose(dj, "POSE_Dorong")
    b_ = ban([(a, (KX + .15, 1.74, .74)), (a + 300, (KX - .15, 1.74, .74)), (a + 320, (KX - .1, 1.0, 1.0)), (a + 340, (KX - .3, .48, 0)),
              (b, (KX - 2.0, .5, 0))], sc=1.6)                  # lompati kursi, mendarat di lorong
    kprop(b_.o("BANSTUM_Root"), "squash", [(a, 0), (a + 300, .8), (a + 320, 0)])
    kprop(pr.o("PROPS_Root"), "gepeng", [(a, 0), (a + 300, 1)])
    maneh("POSE_Bingung", [(a, (KX - .9, -.2, 0))], -40)
    cam([(a, (KX + 1.4, -1.6, 2.4), (KX, 1.5, 1.0)), (a + 220, (KX + 1.6, -2.4, 1.9), (KX, 1.4, .9)), (b, (KX + 1.4, -3.2, 1.4), (KX - .7, .8, .7))], 26)


def S07(a, b):
    # revisi 19 Des: guru BK tampil dulu, ngambek, menggembung, puff -> jadi bel
    kelas()
    bel = load("PROPS", ["CHR_BelGuruBK"])
    BR = bel.o("PROPS_Root")
    place(BR, (0, 0, 0), (KX, 3.8, 0))
    ts = a + 180                                            # saat tukar guru -> bel ("terus berubah")
    for f, v in ((a, .01), (ts - 1, .01), (ts + 10, 1.15), (ts + 18, 1)):
        BR.scale = (v, v, v)
        BR.keyframe_insert("scale", frame=f)
    kprop(BR, "marah", [(ts, .3), (ts + 60, 1)])
    g = load("GURU", ["CHR_GuruBK"], ["POSE_Marah", "POSE_Tunjuk"])
    GR = g.o("GBK_Root")
    GR.location = (KX, 3.55, 0)
    pose(g, "POSE_Tunjuk")
    kprop(GR, "mouth_open", [(a, .2), (a + 40, 1), (a + 70, .3), (a + 100, 1), (a + 120, .2)])
    kprop(GR, "gembung", [(a + 120, 0), (a + 170, 1)])
    kprop(GR, "blink", [(a + 120, .1), (a + 165, .7)])
    for f, v in ((a + 170, 1), (ts - 2, 1.1), (ts, .01)):
        GR.scale = (v, v, v)
        GR.keyframe_insert("scale", frame=f)
    k = load("KKJ", ["CHR_Kkajhe_Doom"])
    R = k.o("KKJ_Root")
    for o in k.objs:
        if o.name.split(".")[0] not in ("FX_PuffBerubah", "UBAH_Pos", "KKJ_Root"):
            o.hide_render = o.hide_viewport = True
    k.o("UBAH_Pos").location = (KX, 3.45, 0)
    kprop(R, "puff", [(a + 160, 0), (ts, 1)])
    kprop(R, "puff_hilang", [(ts + 8, 0), (ts + 45, 1)])
    hide_keys([k.o("FX_PuffBerubah")], [(a, True), (a + 159, True), (a + 160, False), (ts + 46, True)])
    maneh("POSE_Bingung", [(a, (KX - 1.0, 1.0, 0))], 170)
    cam([(a, (KX + .9, -1.6, 1.6), (KX - .1, 3.5, .95)), (a + 150, (KX + .55, .2, 1.45), (KX, 3.6, 1.0)),
         (ts + 20, (KX + .45, .6, 1.5), (KX, 3.8, 1.05)), (b, (KX + .3, 1.6, 1.45), (KX, 3.8, 1.25))], 30)


def S08(a, b):
    kelas()
    bel = load("PROPS", ["CHR_BelGuruBK"])
    R = bel.o("PROPS_Root")
    place(R, (0, 0, 0), (KX, 3.8, 0))
    R["marah"] = 1.
    kprop(R, "dentang", [(a + i * 30, (i % 2)) for i in range(0, (b - a) // 30)])
    hp = load("PROPS", ["PROP_HP_AlarmDND"])
    HPP = V((KX + .9, -1.2, 1.12))
    place(hp.o("PROPS_Root"), (-1.83, 0, .09), HPP)
    kal = load("V3", ["PROP_KalenderSobek"])
    KAL = V((KX - 3.3, 4.38, 1.95))
    place(kal.o("PROPSV3_Root"), (0, 0, 1.54), KAL)
    kprop(kal.o("PROPSV3_Root"), "sobek", [(a + 250, 0), (a + 320, 1), (a + 335, .6), (b, 1)])
    maneh("POSE_Panik", [(a, (KX - 1.0, 1.0, 0))], 170)
    t1, t2 = a + 110, a + 230                               # cut ke insert HP, lalu whip ke kalender
    cam([(a, (KX + .9, -1.8, 1.75), (KX - .4, 2.6, .85)), (t1 - 1, (KX + .9, -1.8, 1.75), (KX - .4, 2.6, .9)),
         (t1, HPP + V((0, -.30, .02)), HPP), (t2 - 1, HPP + V((0, -.26, .02)), HPP),
         (t2 + 12, (KX - 2.7, 2.5, 1.9), KAL), (b, (KX - 3.15, 3.15, 1.95), KAL)], 32)


def S09(a, b):
    sekolah(["ENV_DepanSekolah", "ENV_Latar"])
    # stum utuh terlempar; di puncak drum-nya copot: badan terus terbang menjauh, yang tersisa hanya ban
    t = a + 50
    st = ban([(a, (0, -1.0, 3.5)), (t, (0, -1.0, 6.5)), (b, (1.6, .2, 12.0))], [(a, 0), (b, 2)], yaw=0.)
    hide_keys([o for o in st.objs if o.name.split(".")[0] in ("BANSTUM_Drum", "BANSTUM_Weld_L", "BANSTUM_Weld_R") or
               o.name.startswith(("BANSTUM_DrumCap", "BANSTUM_DrumBolt", "BANSTUM_DrumHub"))], [(a, False), (t, True)])
    b1 = ban([(t, V((0, -1.0, 6.5)) + V((0, -.20, .16 - .26 * BANSC / STUM)) * STUM), (b, (0, -1.9, 6.0))], [(t, 0), (b, 1)], v=1)
    hide_keys(b1.objs, [(a, True), (t, False)])
    maneh("POSE_Bingung", [(a, (0, -.6, 0))], 0)
    cam([(a, (1.6, -4.0, .3), (0, -1.0, 5.0)), (b, (1.6, -4.0, .3), (.3, -1.2, 7.0))], 18)


def S10(a, b):
    sekolah(["ENV_DepanSekolah", "ENV_Latar"])
    lo = load("LOMBA", ["SET_Props_Lomba"])
    R = lo.o("LOMBA_Root")
    G = group(lo, "LOMBA_Tempat")
    G.location = (-3.5, -1.0, 0)
    for i, ph in enumerate((0, 14, 28)):
        kprop(R, f"lompat_{i + 1}", [(a + ph + q * 28, (1 if q % 2 == 0 else -1)) for q in range(0, (b - a - ph) // 28)])
    kprop(R, "putus", [(a + 110, 0), (a + 130, 1)])
    kprop(R, "konfeti", [(a + 115, 0), (b, 1)])
    kprop(R, "piala_kilau", [(a, 0), (b, 1)])
    ban([(a, (-3.5, 2.2, 0)), (a + 120, (-3.5, -1.0, 0)), (b, (-3.4, -3.0, 0))], [(a, 0), (b, 6)], v=1)
    maneh("POSE_Lari", [(a, (-2.7, 3.4, 0)), (b, (-2.8, -.2, 0))], 0)
    cam([(a, (-2.7, -3.7, .45), (-3.5, -.6, .55)), (b, (-1.8, -3.8, 3.0), (-3.5, -.4, .4))], 24)


def gerobak():
    g = load("PROPS", ["PROP_GerobakCilok", "CHR_Cilok"])
    place(g.o("PROPS_Root"), (3.5, .2, 0), (4.0, -5.6, 0))
    return g


def S11(a, b):
    sekolah(["ENV_DepanSekolah", "ENV_Latar"])
    gerobak()
    ban([(a, (3.2, -3.0, 2.6)), (a + 90, (3.9, -5.4, 1.3)), (b, (3.9, -5.5, 1.2))], [(a, 0), (a + 90, 2)], sc=1.0, v=1)
    maneh("POSE_Panik", [(a, (5.2, -3.4, 0))], 190)
    cam([(a, (5.4, -9.2, 1.6), (4.3, -4.6, 1.3)), (b, (5.2, -8.8, 1.5), (4.3, -4.8, 1.1))], 24)


def S12(a, b):
    sekolah(["ENV_DepanSekolah", "ENV_Latar"])
    g = gerobak()
    v3 = load("V3", ["PROP_PanciSeblak"])
    place(v3.o("PROPSV3_Root"), (1.2, 0, 0), (4.4, -5.75, .86))
    kprop(v3.o("PROPSV3_Root"), "aduk", [(a, 0), (a + 120, 1)])
    v3.o("PROPSV3_Root")["uap"] = 1.
    k = load("KKJ", ["CHR_Kkajhe_Doom"], ["KKJ_POSE_Kuda2", "KKJ_POSE_Menang", "DOOM_POSE_Kuda2"])
    R = k.o("KKJ_Root")
    t0, t1, t2 = a + 120, a + 170, a + 235                  # "terus jadi" / Kkajhe muncul / pindah ke ring
    cil = (2.85, -5.8, 0)                                   # cilok berdiri di samping gerobak (CHR_Cilok lokal x 1,95)
    k.o("UBAH_Pos").location = V(cil) + V((0, 0, 0))
    hide_keys([o for o in g.objs if o.name.startswith("Cilok_")], [(a, False), (t0, True)])
    hide_keys([o for o in k.objs if o.name.startswith("UBAH_")] + [k.o("FX_PuffBerubah")], [(a, True), (t0, False), (t2, True)])
    kprop(R, "berubah", [(t0, 0), (t1, 1)])
    kprop(R, "puff", [(t0 + 10, 0), (t1, 1)])
    kprop(R, "puff_hilang", [(t1 + 10, 0), (t1 + 50, 1)])
    kprop(R, "kkajhe_muncul", [(t1, 0), (t1 + 12, 1.15), (t1 + 22, 1)])
    kprop(R, "kkajhe_kostum", [(t1 + 40, 0), (t1 + 41, 1)])
    ring = (-4.0, .5, 0)
    hide_names(("Voli_",))
    k.o("RING_Pos").location = ring
    kp, dp = k.o("KKJ_Pos"), k.o("DOOM_Pos")
    kloc(kp, [(t1 - 1, cil), (t2 - 1, cil), (t2, V(ring) + V((-1.0, 0, .55)))])
    kloc(dp, [(a, V(ring) + V((1.0, 0, .55)))])
    for o, keys in ((kp, [(t1, 0), (t2 - 1, 0), (t2, 90)]), (dp, [(a, -90)])):
        krot(o, keys)
    pose(k, "KKJ_POSE_Kuda2", bpy.data.objects[[o.name for o in k.objs if o.name.startswith("KKJ_Rig")][0]])
    pose(k, "DOOM_POSE_Kuda2", bpy.data.objects[[o.name for o in k.objs if o.name.startswith("DOOM_Rig")][0]])
    maneh("POSE_Bingung", [(a, (5.2, -6.6, 0)), (t2 - 1, (5.2, -6.6, 0)), (t2, (-.6, -2.9, 0))], 120)
    cam([(a, (4.6, -6.9, 1.35), (4.4, -5.75, .95)), (t0 - 20, (4.3, -7.6, 1.2), (3.3, -5.8, .7)),
         (t1 + 40, (3.4, -9.4, 1.4), (2.9, -5.8, 1.0)), (t2 - 1, (3.4, -9.4, 1.4), (2.9, -5.8, 1.0)),
         (t2, (-2.6, -3.7, 2.0), (-3.8, .5, 1.3)), (b, (-2.9, -3.6, 1.9), (-3.8, .5, 1.4))], 22)


def S13(a, b):
    kelas()
    hp = load("PROPS", ["PROP_HP_Menfess"])
    place(hp.o("PROPS_Root"), (-1.97, 0, .09), (KX, -1.0, 1.05), 0)
    cam([(a, (KX, -1.33, 1.07), (KX, -1.0, 1.05)), (b, (KX, -1.30, 1.06), (KX, -1.0, 1.04))], 40)


def S14(a, b):
    kelas()
    sp = load("PROPS", ["PROP_SeblakPel"])
    place(sp.o("PROPS_Root"), (.75, 0, 0), (KX + 1.0, -2.6, 0), 0)
    b_ = ban([(a, (KX + .2, -2.6, 0)), (a + 150, (KX - .5, -2.55, 0)), (b, (KX - .5, -2.55, 0))], [(a, 0), (a + 150, -2)],
             yaw=[(a, 0), (a + 140, 0), (a + 175, 67)], v=1)                 # berbalik menghadap kamera sebelum bulu datang
    kprop(b_.o("BANSTUM_Root"), "cry", [(a + 200, 0), (a + 240, 1)])
    bu = load("V3", ["PROP_Bulu"])
    R = bu.o("PROPSV3_Root")
    R.rotation_euler.z = 0
    kloc(R, [(a + 150, V((KX + .4, -3.2, 1.1)) - V((4.45, 0, .3))), (a + 215, V((KX - .16, -2.70, .48)) - V((4.45, 0, .3)))])
    kprop(R, "melayang", [(a + 150, 0), (a + 215, 1)])
    t = a + 240                                            # berlutut & memeluk
    m1 = maneh("POSE_Lari", [(a, (KX + 1.6, -1.6, 0)), (t - 1, (KX - .2, -1.6, 0))], -90)
    m2 = maneh("POSE_Peluk", [(t, (KX - .5, -1.85, 0))], 0)
    hide_keys(m1.objs, [(a, False), (t, True)])
    hide_keys(m2.objs, [(a, True), (t, False)])
    cam([(a, (KX + 2.4, -3.8, .6), (KX + .4, -2.5, .4)), (a + 240, (KX + 1.6, -4.0, .6), (KX - .4, -2.4, .5)),
         (b, (KX + .9, -3.7, .55), (KX - .5, -2.45, .5))], 30)


def lapangan():
    sekolah(["ENV_DepanSekolah", "ENV_Latar"])
    v3 = load("V3", ["PROP_TankBaja", "FX_AsapTipis", "PROP_KalengOli"])
    R = v3.o("PROPSV3_Root")
    place(R, (6.87, 0, 0), (-4.0, -1.6, 0))
    return v3, R


def S15(a, b):
    v3, R = lapangan()
    kprop(R, "asap", [(a, .2), (b, .8)])
    bs = ban([(a, (1.0, -2.9, 0)), (a + 170, (-2.0, -2.9, 0)), (b, (-2.4, -2.85, 0))], [(a, 0), (a + 170, -6), (b, -6.4)], v=1)
    r = bs.o("BANSTUM_Root")                                # "gugur": terguling telentang, wajah menatap langit
    for f, ang in ((a + 170, 0), (a + 195, -75), (a + 205, -95), (b, -90)):
        r.rotation_euler.x = math.radians(ang)
        r.keyframe_insert("rotation_euler", index=0, frame=f)
    kprop(r, "cry", [(a + 190, 0), (a + 205, 1)])
    maneh("POSE_Lari", [(a, (3.0, -2.3, 0)), (a + 150, (.6, -2.4, 0)), (b, (.6, -2.4, 0))], -90)
    cam([(a, (1.6, -3.75, .7), (-3.2, -2.0, .6)), (b, (.4, -3.65, .6), (-3.0, -2.4, .55))], 26)


def S16(a, b):
    v3, R = lapangan()
    R["asap"] = .1
    m = maneh("POSE_DudukSantai", [(a, (-3.2, -2.95, 0))], 0)
    bpy.context.view_layer.update()
    rig = m.rig()
    pb = rig.pose.bones["hand.R"]
    hand = rig.matrix_world @ pb.head.lerp(pb.tail, .6)
    kal = [o for o in v3.objs if o.name.startswith("Kaleng")] or [o for o in v3.objs if "Oli" in o.name]
    # kaleng: geser semua objek kaleng (lokal x 3,6) ke tangan kanan; root bersama tank tetap
    for o in kal:
        o.location += hand - (R.matrix_world @ V((3.6, 0, .12)))
    # medium wide (storyboard): seluruh badan duduk + kaleng oli di tangan + roda rantai tank terbaca; dulu close-up
    # 1,1 m sehingga kaleng terpotong di tepi kiri dan maneh tampak tidak memegang apa-apa
    hide_names(("Gerbang_Pagar", "Spanduk_Tiang", "Spanduk_Kain", "FX_AsapTipis"))   # pagar sekolah (y -4) & tiang spanduk di antara kamera dan maneh; asap S15 jadi kotak kabut di kaki
    cam([(a, (-2.35, -5.55, 1.15), (-3.3, -2.75, .62)), (b, (-2.45, -5.35, 1.1), (-3.3, -2.75, .62))], 28)


def fcurves(act):
    for L in getattr(act, "layers", ()):
        for st in L.strips:
            for cb in st.channelbags:
                yield from cb.fcurves
    yield from getattr(act, "fcurves", ())


def remap(sid):
    """Geser semua kunci buatan skrip dari rentang BEATS ke rentang VO (piecewise linear lewat anchor kata)."""
    (a0, b0), (a1, b1) = BEATS[sid], VO[sid]
    pts = [(a0, a1)] + ANCH.get(sid, []) + [(b0, b1)]

    def m(x):
        if x <= pts[0][0]:
            return pts[0][1] + x - pts[0][0]
        if x >= pts[-1][0]:
            return pts[-1][1] + x - pts[-1][0]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            if x <= x1:
                return y0 + (x - x0) * (y1 - y0) / (x1 - x0)
    n = 0
    for act in bpy.data.actions:
        fz = FROZEN.get(act.name, set())
        for fc in fcurves(act):
            prev = None
            for kp in fc.keyframe_points:      # urut menaik; cut 1 frame tetap terpisah setelah pembulatan
                if (fc.data_path, fc.array_index, kp.co.x) in fz:
                    continue
                x = round(m(kp.co.x))
                if prev is not None and x <= prev:
                    x = prev + 1
                d = x - kp.co.x
                kp.co.x = x
                kp.handle_left.x += d
                kp.handle_right.x += d
                prev = x
                n += 1
            fc.update()
    return n


def build(sid):
    global STAGE
    bpy.ops.wm.read_factory_settings(use_empty=True)
    FROZEN.clear()
    a, b = BEATS[sid]
    S = bpy.context.scene
    S.name = sid
    S.render.engine = "BLENDER_EEVEE"
    S.render.fps = 60
    S.frame_start, S.frame_end = a, b
    S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1080, 1920, 35
    S.eevee.taa_render_samples = 16
    S.view_settings.view_transform = "AgX"
    S.view_settings.look = "AgX - Medium High Contrast"
    S["timing"] = "VO asli (beat_timing.json), remap dari estimasi storyboard v2"
    STAGE = bpy.data.collections.new("SHOT_" + sid)
    S.collection.children.link(STAGE)
    globals()[sid](a, b)
    n = remap(sid)
    a, b = VO[sid]
    S.frame_start, S.frame_end = a, b
    print(f"REMAP {sid} {BEATS[sid]} -> {VO[sid]} ({n} kunci)", flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    S.frame_set(a)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / f"{sid}_blocking.blend"), compress=True)
    if RENDER:
        d = FR / sid
        d.mkdir(parents=True, exist_ok=True)
        for f in sorted({a, (a + b) // 2, b}):
            S.frame_set(f)
            S.render.filepath = str(d / f"f{f:04d}.png")
            bpy.ops.render.render(write_still=True)
    print("BLOCKED", sid, flush=True)


for sid in SEL:
    build(sid)
