"""Shot builder live-uji-nyali (Blender 5.2+, Eevee, 60 fps, 1080x1920): satu .blend per shot di scenes/.

Rentang frame = waktu absolut rekaman (storyboard.md, dikunci ke Whisper). Juga menulis
postproduction/capcut_handoff/shot_timing.json. UI live, subtitle, dan kartu Arab dipasang di CapCut, bukan di sini.

Lokasi (offset dunia supaya beberapa lokasi bisa dalam satu file untuk potongan di dalam shot):
  rumah  (0, 0, 0)    assets/SET_rumah_terbengkalai.blend
  kamar  (40, 0, 0)   begadang-subuh/assets/SET_kamar_gamer.blend  (kamar Abel, tempat maneh menginap)
  jule   (80, 0, 0)   Assets/pocong-ketuk-panto/assets/SET_bedroom.blend
  gang   (0, 200, 0)  Assets/pocong-ketuk-panto/assets/SET_gang.blend
Tokoh dari Assets/characters/CHR_Seri.blend. Tokoh clay (MANEH/ASEP/JULE) memakai API pose foto-bertiga;
tokoh ber-rig (ABEL/WOWO/KUNTI) memakai pose bone + properti di *_Root.

Pakai: blender -b --factory-startup --python scripts/build_shots.py [-- S01 S05 ...]
Level: BLOCKING (posisi, pose kunci, kamera, lampu). Polish gerak dilakukan setelah animatic disetujui.
"""
import json
import math
import pathlib
import random
import sys

import bpy
from mathutils import Euler, Matrix, Vector

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(1, r"D:\Anim\video\foto-bertiga\scripts")
import lu_clay as C  # noqa: E402
import build_characters as BC  # noqa: E402

R = math.radians
ROOT = C.ROOT
SCENES = ROOT / "scenes"
SCENES.mkdir(exist_ok=True)
A = C.ASSETS_DIR
SERI = pathlib.Path(r"D:\Anim\Assets\characters\CHR_Seri.blend")
BLEND = {
    "rumah": (A / "SET_rumah_terbengkalai.blend", (0, 0, 0)),
    "kamar": (pathlib.Path(r"D:\Anim\video\begadang-subuh\assets\SET_kamar_gamer.blend"), (40, 0, 0)),
    "jule": (pathlib.Path(r"D:\Anim\Assets\pocong-ketuk-panto\assets\SET_bedroom.blend"), (80, 0, 0)),
    "gang": (pathlib.Path(r"D:\Anim\Assets\pocong-ketuk-panto\assets\SET_gang.blend"), (0, 200, 0)),
}
CHR = {"MANEH": "CHR_maneh", "ASEP": "CHR_asep", "JULE": "CHR_jule", "ABEL": "CHR_Abel",
       "WOWO": "CHR_PakWowo", "KUNTI": "CHR_Kunti_Baddie"}
ROOTNAME = {"MANEH": "MANEH_Root", "ASEP": "ASEP_Root", "JULE": "JULE_Root", "ABEL": "ABEL_Root",
            "WOWO": "WOWO_Root", "KUNTI": "KUNTI_Root"}
RIG = {"ABEL": "ABEL_Rig", "WOWO": "WOWO_Rig", "KUNTI": "KUNTI_Rig"}

# (shot, detik mulai, detik akhir) = storyboard.md
TABLE = [("S01", 0.00, 3.86), ("S02", 3.86, 11.30), ("S03", 11.30, 19.26), ("S04", 19.26, 26.70), ("S05", 26.70, 31.70),
         ("S06", 31.70, 34.76), ("S07", 34.76, 39.72), ("S08", 39.72, 47.08), ("S09", 47.08, 54.70), ("S10", 54.70, 57.68),
         ("S11", 57.68, 65.64), ("S12", 65.64, 78.58), ("S13", 78.58, 90.28), ("S14", 90.28, 96.92), ("S15", 96.92, 101.40),
         ("S16", 101.40, 109.04), ("S17", 109.04, 118.80), ("S18", 118.80, 128.16), ("S19", 128.16, 131.36),
         ("S20", 131.36, 137.50), ("S21", 137.50, 147.06), ("S22", 147.06, 150.48), ("S23", 150.48, 157.06),
         ("S24", 157.06, 158.56), ("S25", 158.56, 168.00), ("S26", 168.00, 174.00), ("S27", 174.00, 181.06),
         ("S28", 181.06, 190.08), ("S29", 190.08, 195.96), ("S30", 195.96, 203.55)]


import timemap as TM  # noqa: E402  (peta waktu VO lama -> VO final sesudah tambalan ElevenLabs)


def fr(t):
    """detik VO LAMA (storyboard/naskah) -> frame absolut di VO final (frame 1 = detik 0)."""
    return int(round(TM.remap(t) * 60)) + 1


SHOTS = {}
for i, (sid, a, b) in enumerate(TABLE):
    SHOTS[sid] = {"shot": sid, "start_s": a, "end_s": b, "start_frame": fr(a),
                  "end_frame": (fr(TABLE[i + 1][1]) - 1) if i + 1 < len(TABLE) else int(round(TM.DUR_NEW * 60)),
                  "start_s_final": round(TM.remap(a), 3), "end_s_final": round(TM.remap(b), 3)}


class Shot:
    def __init__(self, sid):
        self.sid = sid
        s = SHOTS[sid]
        self.f0, self.f1 = s["start_frame"], s["end_frame"]

    def T(self, sec):
        return max(self.f0, min(self.f1, fr(sec)))


# ---------------------------------------------------------------- scene basics
def new_scene(sh):
    C.clear_scene()
    C._MAT_CACHE.clear()
    sc = bpy.context.scene
    sc.name = f"shot_{sh.sid}"
    sc.frame_start, sc.frame_end = sh.f0, sh.f1
    sc.frame_current = sh.f0
    sc.render.fps, sc.render.fps_base = 60, 1.0
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.eevee.taa_render_samples = 32
    sc.render.use_motion_blur = True
    sc.view_settings.view_transform = "AgX"
    sc["shot"] = sh.sid
    return sc


def _append(blend, names=None, world=False):
    with bpy.data.libraries.load(str(blend), link=False) as (src, dst):
        dst.collections = [c for c in src.collections if names is None or c in names]
        if world:
            dst.worlds = list(src.worlds)
    out = []
    for c in dst.collections:
        if c is None:
            continue
        if not any(c.name in p.children for p in bpy.data.collections if p is not c) \
                and c.name not in bpy.context.scene.collection.children:
            bpy.context.scene.collection.children.link(c)
        out.append(c)
    if world and dst.worlds and bpy.context.scene.world is None:
        bpy.context.scene.world = dst.worlds[0]
    return out


def add_set(key, world=True):
    blend, off = BLEND[key]
    before = set(bpy.data.objects)
    _append(blend, world=world)
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        o["lokasi"] = key
        if o.parent is None:
            o.location = Vector(o.location) + Vector(off)
    bpy.context.view_layer.update()
    return new


def W(name):
    bpy.context.view_layer.update()
    return bpy.data.objects[name].matrix_world.translation.copy()


def off(key, x, y, z):
    return Vector(BLEND[key][1]) + Vector((x, y, z))


def vis(ob, on, f=None):
    ob.hide_render = ob.hide_viewport = not on
    if f is not None:
        ob.keyframe_insert("hide_render", frame=f)
        ob.keyframe_insert("hide_viewport", frame=f)


def tree_vis(root, on, f=None):
    for ob in [root, *root.children_recursive]:
        vis(ob, on, f)


def key(obj, path, f, value):
    setattr(obj, path, value)
    obj.keyframe_insert(path, frame=f)


def keyprop(obj, prop, f, value):
    obj[prop] = value
    obj.keyframe_insert(f'["{prop}"]', frame=f)


def lights_by_preset(lokasi, on_presets, f=None):
    for ob in bpy.data.objects:
        if ob.type == "LIGHT" and ob.get("lokasi") == lokasi and "preset" in ob:
            vis(ob, ob["preset"] in on_presets, f)


# ---------------------------------------------------------------- characters
def add_cast(placement):
    """placement: {P: (Vector lokasi, rot_z derajat)}. Tokoh menghadap -Y saat rot 0."""
    _append(SERI, [CHR[P] for P in placement])
    roots = {}
    for P, (loc, rz) in placement.items():
        r = bpy.data.objects[ROOTNAME[P]]
        r.location = loc
        r.rotation_euler = (0, 0, R(rz))
        roots[P] = r
        if P == "WOWO":
            for ob in list(bpy.data.objects):
                if ob is None or ob.get("lokasi"):
                    continue
                if ob.name.startswith(("MASJID_", "TOA_", "WOWO_AsapKuping", "CENTONG")) or \
                        (ob.parent and ob.parent.name.startswith("CENTONG")):
                    vis(ob, False)
        if P == "ABEL":
            g = bpy.data.objects.get("GEHU_Root")
            if g:
                tree_vis(g, False)
        if P in ("MANEH", "ASEP", "JULE"):
            BC.set_expression(P, "neutral")
            for fx in ("eyebag1", "eyebag2", "eyebag3", "headset", "sweat", "finger_up"):
                BC.set_fx(P, fx, False)
            for d in ("coret_alis", "coret_jenggot", "coret_kacamata", "coret_kumis", "coret_pipi"):
                for ob in bpy.data.objects:
                    if ob.get("chr") == P and (ob.get("fx") == d or ob.get("doodle") == d):
                        vis(ob, False)
    bpy.context.view_layer.update()
    return roots


HOLD = {}


def pose_at(P, pose, f, pelvis_z=None):
    d = dict(BC.POSES[pose] if isinstance(pose, str) else pose)
    if d.get("_hold") and P in HOLD:
        d.update(HOLD[P])
    for pv in BC.PIVOTS:
        ob = bpy.data.objects.get(f"{P}_{pv}")
        if ob is None:
            continue
        ob.rotation_euler = d.get(pv, (0, 0, 0))
        ob.keyframe_insert("rotation_euler", frame=f)
    pel = bpy.data.objects[f"{P}_Pelvis"]
    pel.location.z = pelvis_z if pelvis_z is not None else d.get("Pelvis_z", 0.72)
    pel.keyframe_insert("location", frame=f)


def expr(P, e, f=None):
    BC.set_expression(P, e, f)


def bone(P, b, f, rot):
    """Rotasi pose bone tokoh ber-rig (Euler XYZ, derajat)."""
    pb = bpy.data.objects[RIG[P]].pose.bones[b]
    pb.rotation_mode = "XYZ"
    pb.rotation_euler = tuple(R(v) for v in rot)
    pb.keyframe_insert("rotation_euler", frame=f)


def rig_pose(P, f, pose):
    for b, rot in pose.items():
        bone(P, b, f, rot)


def talk(P, f0, f1, amp=0.7, every=7, seed=3):
    """Mulut buka-tutup kasar selama bicara (tokoh ber-rig)."""
    rr = random.Random(seed)
    r = bpy.data.objects[ROOTNAME[P]]
    k = 0
    for f in range(f0, f1, every):
        keyprop(r, "mouth_open", f, rr.uniform(0.35, 1.0) * amp if k % 2 == 0 else 0.05)
        k += 1
    keyprop(r, "mouth_open", f1, 0.0)


def bob(obj, path, idx, f0, f1, amp, period, base=None):
    """Osilasi sinus pada satu sumbu (joget, langkah)."""
    base = getattr(obj, path)[idx] if base is None else base
    for f in range(f0, f1 + 1, max(1, period // 4)):
        v = list(getattr(obj, path))
        v[idx] = base + amp * math.sin(2 * math.pi * (f - f0) / period)
        setattr(obj, path, v)
        obj.keyframe_insert(path, frame=f, index=idx)


def hand(P, sd):
    return W(f"{P}_Hand_{sd}")


def reach(P, sd, target, hint):
    """IK dua sendi sederhana (dari begadang-subuh): Hand_<sd> ke titik dunia `target`."""
    bpy.context.view_layer.update()
    sp = bpy.data.objects[f"{P}_Spine"].matrix_world.copy()
    so = bpy.data.objects[f"{P}_Shoulder_{sd}"].location.copy()
    eo = bpy.data.objects[f"{P}_Elbow_{sd}"].location.copy()
    ho = bpy.data.objects[f"{P}_Hand_{sd}"].location.copy()
    tgt = Vector(target)
    h = [*hint[0], hint[1][0]]

    def dist(v):
        m = (sp @ Matrix.Translation(so) @ Euler(v[:3]).to_matrix().to_4x4() @ Matrix.Translation(eo)
             @ Euler((v[3], 0, 0)).to_matrix().to_4x4())
        return (m @ ho - tgt).length

    def cost(v):
        return dist(v) + 0.004 * sum((a - b) ** 2 for a, b in zip(v, h)) + max(0.0, v[3]) + max(0.0, -2.5 - v[3])
    v, c, step = list(h), cost(h), 0.5
    while step > 0.002:
        better = False
        for i in range(4):
            for d in (step, -step):
                w = list(v)
                w[i] += d
                cw = cost(w)
                if cw < c - 1e-7:
                    v, c, better = w, cw, True
        if not better:
            step *= 0.6
    return {f"Shoulder_{sd}": tuple(v[:3]), f"Elbow_{sd}": (v[3], 0, 0)}


SIT = BC.POSES["sit"]
SIT_PHONE = dict(SIT, **{"Shoulder_L": (R(-62), 0, R(-8)), "Elbow_L": (R(-58), 0, R(-4)),
                         "Shoulder_R": (R(-62), 0, R(8)), "Elbow_R": (R(-58), 0, R(4)), "Head": (R(14), 0, 0), "Spine": (R(6), 0, 0),
                         "_hold": True})


def frame_axes(P):
    m = bpy.data.objects[ROOTNAME[P]].matrix_world.to_3x3()
    return (m @ Vector((0, -1, 0))).normalized(), (m @ Vector((1, 0, 0))).normalized()


def compute_hold(P, base, f, up=-0.12, out=0.30, half=0.07, pelvis_z=None):
    """Kedua tangan memegang tepi HP di depan dada/wajah (IK). Hasil disimpan di HOLD[P] dan dipakai pose '_hold'."""
    HOLD.pop(P, None)
    pose_at(P, base, f, pelvis_z)
    bpy.context.view_layer.update()
    fwd, side = frame_axes(P)
    c = W(f"{P}_Head") + fwd * out + Vector((0, 0, up))
    arms = {}
    for sd, sg in (("L", 1), ("R", -1)):
        arms.update(reach(P, sd, c + side * sg * half, (base[f"Shoulder_{sd}"], base[f"Elbow_{sd}"])))
    HOLD[P] = arms
    pose_at(P, base, f, pelvis_z)
    return arms


def bone_reach(P, sd, target, f=None):
    """IK numerik rig: upperarm (xyz) + forearm (x, z) sampai kepala bone hand.<sd> di `target`."""
    rig = bpy.data.objects[RIG[P]]
    ub, fb, hb = (rig.pose.bones[f"{n}.{sd}"] for n in ("upperarm", "forearm", "hand"))
    for b in (ub, fb):
        b.rotation_mode = "XYZ"
    tgt = Vector(target)

    def cost(v):
        ub.rotation_euler = v[0:3]
        fb.rotation_euler = (v[3], 0, v[4])
        bpy.context.view_layer.update()
        return (rig.matrix_world @ hb.head - tgt).length + 0.002 * sum(x * x for x in v)
    v = [0.0] * 5
    c, step = cost(v), 0.5
    while step > 0.01:
        better = False
        for i in range(5):
            for d in (step, -step):
                w = list(v)
                w[i] += d
                cw = cost(w)
                if cw < c - 1e-6:
                    v, c, better = w, cw, True
        if not better:
            step *= 0.5
    cost(v)
    if f is not None:
        ub.keyframe_insert("rotation_euler", frame=f)
        fb.keyframe_insert("rotation_euler", frame=f)
    return v


def cam_med(cam, f, P="MANEH", dist=1.5, side=-0.55, up=0.12, lens=35):
    """Medium shot tokoh duduk: wajah + HP terlihat."""
    fwd, sv = frame_axes(P)
    head = W(f"{P}_Head")
    cam_key(cam, f, head + fwd * dist + sv * side + Vector((0, 0, up)), head + fwd * 0.18 + Vector((0, 0, -0.12)), lens=lens)


def pov_cam(cam, f, ph, lens=38):
    eye = W("MANEH_Head") + Vector((0, 0, 0.12))
    p = ph.matrix_world.translation
    cam_key(cam, f, eye + (p - eye) * 0.25 + Vector((0, 0, 0.03)), p + Vector((0, 0, -0.02)), lens=lens)
SELFIE = {"Shoulder_R": (R(-80), 0, R(-12)), "Elbow_R": (R(-20), 0, 0), "Shoulder_L": (R(-8), 0, R(6)), "Elbow_L": (R(-20), 0, 0)}
WAVE = dict(SELFIE, **{"Shoulder_L": (R(-20), 0, R(70)), "Elbow_L": (R(-40), 0, R(40))})
BRAVE = dict(SELFIE, **{"Spine": (R(-6), 0, 0), "Shoulder_L": (0, 0, R(35)), "Elbow_L": (R(-60), 0, R(-75))})
LOOK_DOWN = dict(SELFIE, **{"Head": (R(28), 0, 0), "Spine": (R(10), 0, 0), "Shoulder_R": (R(-45), 0, R(-10)), "Elbow_R": (R(-70), 0, 0)})


def phone_for(P, img=None, glow=3.0, scale=1.4):
    """HP sederhana di antara kedua tangan, layar menghadap mata; diparent ke root (ikut tokoh)."""
    bpy.context.view_layer.update()
    mid = (hand(P, "L") + hand(P, "R")) / 2
    head = bpy.data.objects[f"{P}_Head"].matrix_world @ Vector(BC.HEAD_C)
    n = (head - mid).normalized()
    col = bpy.context.scene.collection
    ph = C.empty(f"{P}_PHONE", mid + n * 0.015, None, col, size=0.03)
    z = Vector((0, 0, 1))
    z = (z - n * z.dot(n)).normalized()
    y = -n
    x = y.cross(z).normalized()
    ph.matrix_world = Matrix.Translation(mid + n * 0.015) @ Matrix((x, y, z)).transposed().to_4x4()
    ph.scale = (scale,) * 3
    C.box(f"{P}_PHONE_Body", (0, 0, 0), (0.072, 0.009, 0.15), C.make_clay_mat("PH_Body", (0.05, 0.05, 0.06), 0.4, 0.0), col, ph, bevel=0.004)
    imgs = img if isinstance(img, list) else [(None, img)]
    for k, (fk, im) in enumerate(imgs):
        if im:
            mat = C.make_image_mat(f"PH_Screen_{P}_{k}", A / "tex" / "ui" / im, emission_strength=1.6)
        else:
            mat = C.make_emit_mat(f"PH_Screen_{P}_{k}", (0.55, 0.7, 1.0), 2.0)
        scr = C.plane(f"{P}_PHONE_Screen{k}", (0, -0.0055 - 0.0003 * k, 0), (0.066, 0.14), mat, col, ph, rot=(R(90), 0, 0))
        if len(imgs) > 1:
            f_on = fk if fk is not None else 1
            f_off = imgs[k + 1][0] if k + 1 < len(imgs) else None
            if k:
                vis(scr, False, f_on - 1)
            vis(scr, True, f_on)
            if f_off:
                vis(scr, False, f_off)
    li = bpy.data.lights.new(f"{P}_PHONE_Glow", "POINT")
    li.energy, li.color, li.shadow_soft_size = glow, (0.7, 0.8, 1.0), 0.12
    g = bpy.data.objects.new(f"{P}_PHONE_Glow", li)
    g.parent = ph
    g.location = (0, -0.25, 0)
    g.visible_camera = False
    col.objects.link(g)
    mw = ph.matrix_world.copy()
    ph.parent = bpy.data.objects[ROOTNAME[P]]
    ph.matrix_world = mw
    return ph


def add_props(names):
    _append(A / "PROP_liveujinyali.blend", ["PROP_LiveUjiNyali"])
    for ob in list(bpy.data.objects):
        if ob.name.startswith("PROP_") and ob.parent is None and ob.type == "EMPTY":
            tree_vis(ob, ob.name[5:] in names)
    sun = bpy.data.objects.get("PR_Sun")
    if sun:
        bpy.data.objects.remove(sun)
    return {n: bpy.data.objects[f"PROP_{n}"] for n in names}


def place(ob, loc, rz=0.0, scale=1.0):
    ob.location = loc
    ob.rotation_euler = (0, 0, R(rz))
    ob.scale = (scale,) * 3


# ---------------------------------------------------------------- camera
def look_at(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


def camera(name="CAM", lens=30):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_start = 0.01
    cam = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    return cam


def cam_key(cam, f, loc, target, lens=None, roll=0.0):
    prev = cam.rotation_euler.copy() if cam.animation_data else None
    cam.location = loc
    look_at(cam, target)
    if roll:
        cam.rotation_euler.rotate_axis("Z", R(roll))
    if prev is not None:
        e = cam.rotation_euler.copy()
        e.make_compatible(prev)
        cam.rotation_euler = e
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)
    if lens is not None:
        cam.data.lens = lens
        cam.data.keyframe_insert("lens", frame=f)


def cuts(pairs):
    sc = bpy.context.scene
    for f, cam in pairs:
        sc.timeline_markers.new(f"cut_{f}", frame=f).camera = cam
    sc.camera = pairs[0][1]


def handheld(cam, f0, f1, amp=0.006, rot=0.35, seed=1, step=10):
    """Goyang tangan HP live (ditambah di atas key yang ada)."""
    rr = random.Random(seed)
    sc = bpy.context.scene
    for f in range(f0, f1 + 1, step):
        sc.frame_set(f)
        l, r = cam.location.copy(), cam.rotation_euler.copy()
        cam.location = l + Vector((rr.uniform(-amp, amp), rr.uniform(-amp, amp), rr.uniform(-amp, amp)))
        cam.rotation_euler = (r.x + R(rr.uniform(-rot, rot)), r.y + R(rr.uniform(-rot, rot) * 0.5), r.z + R(rr.uniform(-rot, rot)))
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)


def dof(cam, dist, fstop=2.2):
    cam.data.dof.use_dof = True
    cam.data.dof.focus_distance = dist
    cam.data.dof.aperture_fstop = fstop


def black_card(cam, f_on, f_off):
    m = C.make_emit_mat("KartuHitam", (0, 0, 0), 0.0)
    p = C.plane("KARTU_Hitam", (0, 0, -0.05), (1, 1), m, bpy.context.scene.collection, cam)
    vis(p, False, f_on - 1)
    vis(p, True, f_on)
    vis(p, False, f_off)


def save(sh):
    p = SCENES / f"shot_{sh.sid}.blend"
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(p), compress=True)
    b1 = p.with_suffix(".blend1")
    if b1.exists():
        b1.unlink()
    print(f"[shot] {p.name} {sh.f0}-{sh.f1}", flush=True)


# ---------------------------------------------------------------- setup berulang
CAMLIVE = Vector((0, -1.15, 1.45))
ASEP_AT = Vector((-0.38, 0.2, 0))


def kunti_far(K, anchor, f=None, cover=1.0, lev=0.25):
    loc = W(anchor)
    K.location = loc
    K.rotation_euler = (0, 0, 0)
    for p, v in (("hair_cover", cover), ("levitate", lev), ("eye_glow", 0.6), ("blink", 0.0)):
        if f is None:
            K[p] = v
        else:
            keyprop(K, p, f, v)
    if f is not None:
        K.keyframe_insert("location", frame=f)


def sway(K, f0, f1):
    for f in range(f0, f1, 40):
        keyprop(K, "skirt_sway", f, 0.4 if (f // 40) % 2 else -0.4)
        keyprop(K, "hair_sway", f, -0.3 if (f // 40) % 2 else 0.3)


def face_light(name, loc, watt, color, parent=None, size=0.25):
    li = bpy.data.lights.new(name, "POINT")
    li.energy, li.color, li.shadow_soft_size = watt, color, size
    ob = bpy.data.objects.new(name, li)
    ob.location = loc
    ob.visible_camera = False
    bpy.context.scene.collection.objects.link(ob)
    if parent is not None:
        mw = ob.matrix_world.copy()
        ob.parent = parent
        ob.matrix_parent_inverse = parent.matrix_world.inverted()
    return ob


def rumah_live(sh, cast, senter=False, ramai=True):
    """Lokasi rumah + Asep selfie live. Kamera = HP Asep di ANCHOR_CamLive."""
    add_set("rumah")
    lights_by_preset("rumah", {"malam", "senter"} if senter else {"malam"})
    pl = {"ASEP": (ASEP_AT, 0)}
    pl.update(cast)
    roots = add_cast(pl)
    pose_at("ASEP", SELFIE, sh.f0)
    cam = camera("CAM_Live", 24)
    cam_key(cam, sh.f0, CAMLIVE, Vector((0.12, 4.0, 1.25)))
    face_light("LGT_LayarHP_Live", CAMLIVE + Vector((0, 0.1, 0.05)), 45, (0.75, 0.85, 1.0), cam)   # cahaya layar HP live
    dof(cam, 1.35, 2.8)
    return roots, cam


def kamar(sh, maneh_pose=SIT_PHONE, img="live_asep_ramai.png", abel=True, preset=("night",)):
    """Kamar Abel (maneh menginap): maneh duduk di tepi kasur pegang HP, Abel molor di kasur lantai."""
    add_set("kamar")
    lights_by_preset("kamar", set(preset))
    o = BLEND["kamar"][1]
    pl = {"MANEH": (off("kamar", -1.02, 1.15, 0.13), 90)}
    if abel:
        pl["ABEL"] = (off("kamar", 0.35, 0.95, 0.16), 0)
    roots = add_cast(pl)
    if abel:
        col = bpy.context.scene.collection
        C.box("KASUR_Lantai", off("kamar", 0.35, 0.55, 0.07), (0.9, 2.0, 0.14),
              C.make_surface_mat("KM_KasurLantai", (0.55, 0.62, 0.70), 0.9, "fabric"), col, bevel=0.04)
        C.box("BANTAL_Abel", off("kamar", 0.35, 1.35, 0.19), (0.55, 0.32, 0.12),
              C.make_surface_mat("KM_BantalAbel", (0.85, 0.85, 0.80), 0.9, "fabric"), col, bevel=0.05)
        ab = roots["ABEL"]
        ab.rotation_euler = (R(-90), 0, 0)          # telentang, kepala ke +Y
        ab.location = off("kamar", 0.35, -0.35, 0.30)
        ab["blink"] = 1.0
        ab["smile"] = 0.0
    compute_hold("MANEH", maneh_pose, sh.f0, pelvis_z=0.47)
    ph = phone_for("MANEH", img)
    return roots, ph


def abel_sleep_talk(f0, f1):
    pass   # mulut Abel digerakkan lip-sync (polish)


# ---------------------------------------------------------------- shots
def S01(sh):
    roots, cam = rumah_live(sh, {"KUNTI": (Vector((0, 9.9, 0)), 0)})
    expr("ASEP", "ketawa")
    kunti_far(roots["KUNTI"], "ANCHOR_Kunti_Ujung")
    keyprop(roots["KUNTI"], "look_x", sh.f0, 0.0)
    handheld(cam, sh.f0, sh.f1, seed=11)


def S02(sh):
    roots, ph = kamar(sh)
    expr("MANEH", "kaget")
    cam = camera("CAM", 28)
    tgt = ph.matrix_world.translation
    cam_key(cam, sh.f0, tgt + Vector((0.12, -0.0, 0.02)) + (W("MANEH_Head") - tgt) * 0.25, tgt, lens=40)
    cam_key(cam, sh.T(7.0), off("kamar", 0.9, -1.6, 1.35), off("kamar", -0.6, 1.0, 0.7), lens=26)
    cam_key(cam, sh.f1, off("kamar", 0.95, -1.75, 1.38), off("kamar", -0.6, 1.0, 0.7), lens=26)


def S03(sh):
    add_set("gang")
    for ob in bpy.data.objects:
        if ob.type == "LIGHT" and ob.get("lokasi") == "gang":
            vis(ob, ob.data.type == "SUN")
            if ob.data.type == "SUN":
                ob.data.energy, ob.data.color = 3.5, (1.0, 0.72, 0.45)
                ob.rotation_euler = (R(70), 0, R(60))
    w = bpy.context.scene.world
    if w and w.node_tree:
        bg = w.node_tree.nodes.get("Background")
        if bg:
            bg.inputs[0].default_value = (0.55, 0.40, 0.30, 1)
            bg.inputs[1].default_value = 0.8
    door = W("ANCHOR_DoorA_Outside")
    roots = add_cast({"WOWO": (door + Vector((-0.4, -0.9, 0)), -60), "ASEP": (door + Vector((-1.4, -1.6, 0)), 120)})
    W_ = roots["WOWO"]
    keyprop(W_, "galak", sh.f0, 0.8)
    W_["asap_kuping"] = 0.0
    rig_pose("WOWO", sh.f0, {"upperarm.R": (0, 0, 0)})
    rig_pose("WOWO", sh.T(12.3), {"upperarm.R": (-70, 0, -20), "forearm.R": (-30, 0, 0)})     # telunjuk naik
    rig_pose("WOWO", sh.T(15.4), {"upperarm.R": (-60, 0, -40), "forearm.R": (-80, 0, 0),
                                  "upperarm.L": (-60, 0, 40), "forearm.L": (-80, 0, 0)})      # tangan menyilang
    rig_pose("WOWO", sh.T(18.4), {"upperarm.R": (-75, 0, -10), "forearm.R": (-10, 0, 0),
                                  "upperarm.L": (0, 0, 0), "forearm.L": (0, 0, 0)})
    expr("ASEP", "neutral")
    cam = camera("CAM", 32)
    mid = (door + roots["ASEP"].location) / 2 + Vector((0, 0, 1.2))
    cam_key(cam, sh.f0, mid + Vector((-1.2, -3.2, 0.3)), mid)
    cam_key(cam, sh.T(18.4), mid + Vector((-0.8, -2.4, 0.3)), mid + Vector((0.4, 0.4, 0)))
    cam_key(cam, sh.f1, mid + Vector((-0.2, -1.4, 0.4)), door + Vector((0.6, 0, 1.3)))


def jule_room(sh, base, img=None):
    add_set("jule")
    for ob in bpy.data.objects:
        if ob.type == "LIGHT" and ob.get("lokasi") == "jule" and ob.data.type == "SUN":
            vis(ob, False)
    add_cast({"JULE": (off("jule", 0.0, 0.3, 0), 0)})
    C.box("JULE_Duduk", off("jule", 0.0, 0.42, 0.22), (0.6, 0.5, 0.44), C.make_clay_mat("JL_Pouf", (0.75, 0.35, 0.55)),
          bpy.context.scene.collection, bevel=0.08)
    compute_hold("JULE", base, sh.f0, pelvis_z=0.47)
    head = W("JULE_Head") + Vector((0, 0, 0.15))
    face_light("LGT_KeyJule", head + Vector((0.6, -1.0, 0.4)), 40, (1.0, 0.9, 0.8), size=0.5)
    face_light("LGT_FillJule", head + Vector((-0.5, -0.6, -0.1)), 10, (0.7, 0.8, 1.0), size=0.4)
    return phone_for("JULE", img, glow=6.0)


def S04(sh):
    jule_room(sh, dict(SIT_PHONE, Head=(R(6), 0, R(-6))))
    expr("JULE", "ketawa")
    expr("JULE", "jule_pout", sh.T(22.4))
    expr("JULE", "ketawa", sh.T(24.3))
    cam = camera("CAM", 35)
    cam_med(cam, sh.f0, "JULE", dist=1.55, side=0.35)
    cam_med(cam, sh.f1, "JULE", dist=1.2, side=0.25)


def S05(sh):
    roots, cam = rumah_live(sh, {}, senter=True)
    expr("ASEP", "ketawa")
    pose_at("ASEP", SELFIE, sh.f0)
    pose_at("ASEP", WAVE, sh.T(28.6))
    pose_at("ASEP", SELFIE, sh.T(31.3))
    handheld(cam, sh.f0, sh.f1, seed=5)


def S06(sh):
    roots, cam = rumah_live(sh, {"KUNTI": (Vector((0, 9.9, 0)), 0)}, senter=True)
    expr("ASEP", "ketawa")
    K = roots["KUNTI"]
    kunti_far(K, "ANCHOR_Kunti_Ujung")
    keyprop(K, "look_x", sh.T(32.5), 0.0)
    keyprop(K, "look_x", sh.T(34.0), 0.6)            # kepala pelan menoleh ke Asep
    A_ = roots["ASEP"]
    cam_key(cam, sh.f0, CAMLIVE + Vector((0, -0.4, 0)), Vector((0, 4.0, 1.1)), lens=22)
    for k, f in enumerate(range(sh.f0, sh.f1, 15)):  # joget: pinggul + lengan bergantian
        s = 1 if k % 2 else -1
        pose_at("ASEP", {"Spine": (0, R(12 * s), R(6 * s)), "Head": (0, 0, R(-6 * s)),
                         "Shoulder_L": (R(-30), 0, R(60 if s > 0 else 20)), "Elbow_L": (R(-60), 0, 0),
                         "Shoulder_R": (R(-30), 0, R(-20 if s > 0 else -60)), "Elbow_R": (R(-60), 0, 0),
                         "Leg_L": (R(-15 * s), 0, 0), "Knee_L": (R(20) if s > 0 else 0, 0, 0)}, f, pelvis_z=0.70 if s > 0 else 0.66)
    handheld(cam, sh.f0, sh.f1, amp=0.004, seed=6)


def S07(sh):
    """Kunti membangun jalan tol di lorong: tiap langkah satu potong aspal bermarka + cone muncul, mendekat ke Asep."""
    roots, _ = rumah_live(sh, {"KUNTI": (Vector((0, 9.9, 0)), 0)})
    K = roots["KUNTI"]
    kunti_far(K, "ANCHOR_Kunti_Ujung")
    col = bpy.context.scene.collection
    m_as = C.make_surface_mat("TOL_Aspal", (0.07, 0.07, 0.08), 0.85, "plaster")
    m_pt = C.make_emit_mat("TOL_MarkaPutih", (0.95, 0.95, 0.9), 0.6)
    m_kn = C.make_emit_mat("TOL_MarkaKuning", (1.0, 0.75, 0.1), 0.6)
    m_or = C.make_clay_mat("TOL_Oranye", (0.95, 0.38, 0.06), 0.55, 0.0)
    m_hj = C.make_clay_mat("TOL_Hijau", (0.05, 0.40, 0.20), 0.5, 0.0)
    m_wt = C.make_emit_mat("TOL_Teks", (1, 1, 1), 1.2)
    # papan "JALAN TOL" di ujung lorong
    for sx in (-1, 1):
        C.cylinder(f"TOL_Tiang{sx}", (sx * 0.55, 10.3, 0.75), (0, 0, 0), 0.025, 1.5, C.make_clay_mat("TOL_Besi", (0.5, 0.5, 0.52)), None, col)
    C.box("TOL_Papan", (0, 10.28, 1.55), (1.3, 0.04, 0.42), m_hj, col, bevel=0.01)
    C.text_obj("TOL_Tulisan", "JALAN TOL", (0, 10.25, 1.5), (R(90), 0, 0), 0.2, m_wt, col)
    n = 7
    t_a, t_b = 35.0, 39.5
    for k in range(n):
        y = 9.6 - 0.5 * k
        seg = C.empty(f"TOL_Seg{k}", (0, y, 0), None, col, size=0.05)
        C.box(f"TOL_Aspal{k}", (0, 0, 0.02), (1.1, 0.5, 0.04), m_as, col, seg, bevel=0.005)
        C.box(f"TOL_Putus{k}", (0, 0, 0.041), (0.05, 0.25, 0.003), m_pt, col, seg, bevel=0)
        for sx in (-1, 1):
            C.box(f"TOL_Tepi{k}{sx}", (sx * 0.48, 0, 0.041), (0.03, 0.5, 0.003), m_kn, col, seg, bevel=0)
        if k % 2 == 0:
            for sx in (-1, 1):
                C.box(f"TOL_ConeAlas{k}{sx}", (sx * 0.66, 0, 0.01), (0.16, 0.16, 0.02), m_or, col, seg, bevel=0.005)
                C.cone(f"TOL_Cone{k}{sx}", (sx * 0.66, 0, 0.16), (0, 0, 0), 0.06, 0.012, 0.28, m_or, seg, col)
                C.torus(f"TOL_ConeStrip{k}{sx}", (sx * 0.66, 0, 0.19), (0, 0, 0), 0.036, 0.008, m_pt, seg, col)
        f_on = sh.f0 if k < 2 else sh.T(t_a + (t_b - t_a) * (k - 1) / (n - 1))
        if f_on > sh.f0:
            tree_vis(seg, False, sh.f0)
            tree_vis(seg, False, f_on - 1)
            tree_vis(seg, True, f_on)
            seg.scale = (1, 1, 0.01)
            seg.keyframe_insert("scale", frame=f_on - 1)
            seg.scale = (1, 1, 1)
            seg.keyframe_insert("scale", frame=f_on + 6)
        K.location = Vector((0, y + 0.55, 0))
        K.keyframe_insert("location", frame=max(sh.f0, f_on - 12))
    rig_pose("KUNTI", sh.f0, {"spine": (48, 0, 0), "chest": (25, 0, 0), "neck": (-25, 0, 0), "head": (-20, 0, 0)})
    keyprop(K, "levitate", sh.f0, 0.04)
    bpy.context.view_layer.update()
    for k, f in enumerate(range(sh.f0, sh.f1, 36)):
        sh_ = 0.08 if k % 2 else -0.08
        sh_K = K.location if False else None
        sc_ = bpy.context.scene
        sc_.frame_set(f)
        base = K.matrix_world.translation
        bone_reach("KUNTI", "L", base + Vector((0.2 + sh_, -0.55, 0.08)), f)
        bone_reach("KUNTI", "R", base + Vector((-0.2 + sh_, -0.55, 0.08)), f)
    sway(K, sh.f0, sh.f1)
    cam = camera("CAM", 28)                           # sudut samping rendah: jalan + Kunti terlihat
    cam_key(cam, sh.f0, Vector((0.6, 5.6, 0.75)), Vector((-0.05, 8.9, 0.55)))
    cam_key(cam, sh.f1, Vector((0.55, 5.1, 0.8)), Vector((-0.05, 7.9, 0.5)))
    dof(cam, 3.0, 4.0)


def S08(sh):
    roots, ph = kamar(sh)
    expr("MANEH", "kaget")
    pose_at("MANEH", dict(SIT_PHONE, Spine=(R(-4), 0, 0), Head=(R(10), 0, 0)), sh.T(41.0), pelvis_z=0.47)
    cam = camera("CAM", 35)
    cam_med(cam, sh.f0, dist=1.6)
    cam_med(cam, sh.f1, dist=1.25)


def pov_hide_head(P):
    hd = bpy.data.objects[f"{P}_Head"]
    for ob in [hd, *hd.children_recursive]:
        ob.visible_camera = False


def S09(sh):
    roots, ph = kamar(sh, img=[(sh.f0, "live_asep_37.png"), (sh.T(50.2), "gift_karedok.png")])
    pov_hide_head("MANEH")
    cam = camera("CAM", 30)
    pov_cam(cam, sh.f0, ph)
    pov_cam(cam, sh.f1, ph, lens=46)
    for f in range(sh.T(47.4), sh.T(48.9), 8):        # jempol mengetik
        for sd in "LR":
            ob = bpy.data.objects[f"MANEH_Elbow_{sd}"]
            base = HOLD["MANEH"][f"Elbow_{sd}"]
            ob.rotation_euler = (base[0] - (R(4) if (f // 8 + (sd == "R")) % 2 else 0), base[1], base[2])
            ob.keyframe_insert("rotation_euler", frame=f)


def S10(sh):
    roots, cam = rumah_live(sh, {"KUNTI": (Vector((0, 5.6, 0)), 0)}, senter=True)
    expr("ASEP", "ketawa")
    K = roots["KUNTI"]
    kunti_far(K, "ANCHOR_Kunti_Tengah", sh.f0, cover=1.0)
    K.location = Vector((0, 5.2, 0))
    K.keyframe_insert("location", frame=sh.f1)
    for k, f in enumerate(range(sh.f0, sh.f1, 15)):
        s = 1 if k % 2 else -1
        pose_at("ASEP", {"Spine": (0, R(12 * s), 0), "Shoulder_L": (R(-30), 0, R(40 + 20 * s)), "Elbow_L": (R(-60), 0, 0),
                         "Shoulder_R": (R(-30), 0, R(-40 + 20 * s)), "Elbow_R": (R(-60), 0, 0)}, f, pelvis_z=0.69)
    handheld(cam, sh.f0, sh.f1, seed=10)


def S11(sh):
    roots, ph = kamar(sh)
    ab = roots["ABEL"]
    abel_sleep_talk(sh.T(62.9), sh.T(65.3))
    keyprop(ab, "brow_up", sh.T(62.6), 0.0)
    keyprop(ab, "brow_up", sh.T(63.4), 0.6)
    keyprop(ab, "brow_up", sh.T(65.3), 0.0)
    head = W("ABEL_Root") + Vector((0, 1.45, 0.05))
    cam = camera("CAM", 32)
    cam_key(cam, sh.f0, head + Vector((0.9, -1.0, 0.9)), head)
    cam_key(cam, sh.f1, head + Vector((0.6, -0.7, 0.7)), head)


def S12(sh):
    """Potongan: maneh menelepon (kamar) -> Asep menolak (live) -> maneh -> Asep."""
    roots_k, ph = kamar(sh, img="telepon_memanggil_asep.png")
    roots_r, cam_live = rumah_live(sh, {})
    expr("MANEH", "neutral")
    expr("ASEP", "marah", sh.T(68.4))
    pose_at("ASEP", LOOK_DOWN, sh.T(68.4))
    pose_at("ASEP", SELFIE, sh.T(71.0))
    cam_k = camera("CAM_Kamar", 30)
    head = W("MANEH_Head")
    cam_key(cam_k, sh.f0, head + Vector((1.2, -0.6, 0.1)), head)
    cam_key(cam_k, sh.f1, head + Vector((1.0, -0.5, 0.1)), head)
    handheld(cam_live, sh.f0, sh.f1, seed=12)
    cuts([(sh.f0, cam_k), (sh.T(68.38), cam_live), (sh.T(76.38), cam_k), (sh.T(77.3), cam_live)])


def S13(sh):
    """Asep membujuk HP-nya seperti membujuk pacar: HP di depan wajah, tangan kiri mengelus casing."""
    roots, _ = rumah_live(sh, {}, senter=True)
    hp = add_props(["HP_Asep"])["HP_Asep"]
    expr("ASEP", "ketawa")
    base = {"Head": (R(8), 0, R(-6)), "Spine": (R(4), 0, 0), "Shoulder_L": (R(-60), 0, R(-8)), "Elbow_L": (R(-70), 0, 0),
            "Shoulder_R": (R(-60), 0, R(8)), "Elbow_R": (R(-70), 0, 0), "_hold": True}
    compute_hold("ASEP", base, sh.f0, up=0.02, out=0.32, half=0.06)
    bpy.context.view_layer.update()
    mid = (hand("ASEP", "L") + hand("ASEP", "R")) / 2
    sc = 1.3
    place(hp, mid - Vector((0, 0, 0.09 * sc)), 180, sc)
    hp.parent = bpy.data.objects["ASEP_Root"]
    hp.matrix_parent_inverse = bpy.data.objects["ASEP_Root"].matrix_world.inverted()
    for k, f in enumerate(range(sh.f0, sh.f1, 36)):   # kepala miring manja + jempol kiri mengelus
        pose_at("ASEP", dict(base, Head=(R(8), 0, R(10 if k % 2 else -10))), f)
        e = bpy.data.objects["ASEP_Elbow_L"]
        e.rotation_euler = (e.rotation_euler[0] + (R(6) if k % 2 else 0), e.rotation_euler[1], e.rotation_euler[2])
        e.keyframe_insert("rotation_euler", frame=f)
    cam = camera("CAM", 35)
    head = W("ASEP_Head") + Vector((0, 0, 0.12))
    tgt = (head + mid) / 2
    cam_key(cam, sh.f0, tgt + Vector((0.75, -1.05, 0.05)), tgt)
    cam_key(cam, sh.f1, tgt + Vector((0.6, -0.85, 0.04)), tgt)


def S14(sh):
    """Asep menunduk; Kunti muncul di belakang punuknya memegang wayang golek Jekjeknong seperti dalang."""
    ax, ay = ASEP_AT.x, ASEP_AT.y
    roots, cam = rumah_live(sh, {"KUNTI": (Vector((ax + 0.22, ay + 0.62, 0)), 0)}, senter=True)
    wy = add_props(["Wayang_Jekjeknong"])["Wayang_Jekjeknong"]
    K = roots["KUNTI"]
    expr("ASEP", "neutral")
    pose_at("ASEP", LOOK_DOWN, sh.f0)
    K.location = Vector((ax + 0.22, ay + 1.4, 0))
    K.keyframe_insert("location", frame=sh.f0)
    K.location = Vector((ax + 0.22, ay + 0.62, 0))
    K.keyframe_insert("location", frame=sh.T(93.5))
    for p, v in (("hair_cover", 0.0), ("levitate", 0.15), ("eye_glow", 0.9), ("creepy_smile", 0.5), ("look_x", -0.3), ("look_y", -0.3)):
        keyprop(K, p, sh.f0, v)
    sc = bpy.context.scene
    sc.frame_set(sh.T(93.5))
    rig = bpy.data.objects["KUNTI_Rig"]
    bone_reach("KUNTI", "R", Vector((ax + 0.42, ay + 0.35, 1.05)), sh.f0)
    bone_reach("KUNTI", "L", Vector((ax + 0.05, ay + 0.35, 1.2)), sh.f0)   # tangan kiri seperti memegang tuding
    bpy.context.view_layer.update()
    hb = rig.pose.bones["hand.R"]
    wy.parent = rig
    wy.parent_type = "BONE"
    wy.parent_bone = "hand.R"
    wy.matrix_world = Matrix.Translation(rig.matrix_world @ hb.head - Vector((0, 0, 0.12)))
    cam_key(cam, sh.f0, CAMLIVE, Vector((ax + 0.15, 1.0, 1.35)), lens=26)
    handheld(cam, sh.f0, sh.f1, amp=0.003, seed=14)


def S15(sh):
    roots, cam_live = rumah_live(sh, {"KUNTI": (Vector((0.32, 0.75, 0)), 0)}, senter=True)
    K = roots["KUNTI"]
    for p, v in (("hair_cover", 1.0), ("levitate", 0.2), ("eye_glow", 0.4)):
        K[p] = v
    A_ = roots["ASEP"]
    expr("ASEP", "neutral")
    key(A_, "rotation_euler", sh.f0, (0, 0, 0))
    key(A_, "rotation_euler", sh.T(99.3), (0, 0, R(150)))     # menoleh pelan
    roots_k, ph = kamar(sh)
    expr("MANEH", "neutral")
    expr("MANEH", "kaget", sh.T(99.44))
    pose_at("MANEH", SIT_PHONE, sh.T(99.3), pelvis_z=0.47)
    pose_at("MANEH", dict(SIT_PHONE, Spine=(R(-14), 0, 0), Head=(R(-10), 0, 0)), sh.T(99.6), pelvis_z=0.55)
    cam_k = camera("CAM_Kamar", 35)
    cam_med(cam_k, sh.f0, dist=1.6)
    cam_med(cam_k, sh.f1, dist=1.35)
    cam_key(cam_live, sh.f0, CAMLIVE + Vector((0, 0.2, 0)), Vector((0.2, 1.2, 1.3)), lens=24)
    handheld(cam_live, sh.f0, sh.f1, seed=15)
    cuts([(sh.f0, cam_live), (sh.T(99.44), cam_k)])


def S16(sh):
    roots, cam = rumah_live(sh, {"WOWO": (Vector((0.32, 0.95, 0)), 0)}, senter=True)
    pr = add_props(["Buku_Iuran", "Kalkulator"])
    Wo = roots["WOWO"]
    A_ = roots["ASEP"]
    A_.rotation_euler = (0, 0, R(150))
    keyprop(Wo, "galak", sh.f0, 0.3)
    keyprop(Wo, "smile", sh.f0, 0.3)
    rig_pose("WOWO", sh.f0, {"upperarm.R": (-60, 0, -15), "forearm.R": (-40, 0, 0)})
    rig_pose("WOWO", sh.T(105.4), {"upperarm.L": (-80, 0, 15), "forearm.L": (-20, 0, 0)})   # tiga jari
    bpy.context.view_layer.update()
    place(pr["Buku_Iuran"], W("WOWO_Root") + Vector((-0.25, -0.35, 1.05)), 0, 1.6)
    pr["Buku_Iuran"].rotation_euler = (R(70), 0, R(180))
    place(pr["Kalkulator"], W("WOWO_Root") + Vector((0.25, -0.35, 1.0)), 0, 1.6)
    pr["Kalkulator"].rotation_euler = (R(70), 0, R(180))
    tree_vis(pr["Kalkulator"], False, sh.T(106.5) - 1)
    tree_vis(pr["Kalkulator"], True, sh.T(106.5))
    lights_by_preset("rumah", {"malam", "senter"})
    cam = camera("CAM_Terang", 30)
    tgt = W("WOWO_Root") + Vector((0, 0, 1.2))
    cam_key(cam, sh.f0, tgt + Vector((1.5, -1.3, 0.05)), tgt + Vector((-0.2, 0, 0)))
    cam_key(cam, sh.f1, tgt + Vector((1.2, -1.0, 0.05)), tgt + Vector((-0.2, 0, 0)))


def S17(sh):
    roots, cam_live = rumah_live(sh, {"WOWO": (Vector((-1.6, -0.6, 0)), 120)}, senter=True)
    Wo = roots["WOWO"]
    expr("ASEP", "ketawa")
    expr("ASEP", "neutral", sh.T(111.5))
    key(Wo, "location", sh.f0, Vector((-1.2, 0.2, 0)))
    key(Wo, "location", sh.T(111.0), W("ANCHOR_PintuDepan") + Vector((0.2, 0.3, 0)))
    tree_vis(Wo, True, sh.T(111.4) - 1)
    tree_vis(Wo, False, sh.T(111.4))
    roots_k, ph = kamar(sh)
    expr("MANEH", "kaget", sh.T(113.94))
    cam_live_wide = camera("CAM_LivePintu", 24)
    cam_key(cam_live_wide, sh.f0, CAMLIVE + Vector((0.4, 0.3, 0)), W("ANCHOR_PintuDepan") + Vector((0.3, 0.3, 1.1)))
    cam_k = camera("CAM_Kamar", 35)
    cam_med(cam_k, sh.T(113.94), dist=1.6)
    cam_med(cam_k, sh.f1, dist=1.3)
    handheld(cam_live, sh.f0, sh.f1, seed=17)
    cuts([(sh.f0, cam_live), (sh.T(111.0), cam_live_wide), (sh.T(113.94), cam_k), (sh.T(117.0), cam_live_wide)])


def S18(sh):
    roots, cam_live = rumah_live(sh, {"KUNTI": (Vector((0, 5.0, 0)), 0)}, senter=True)
    kunti_far(roots["KUNTI"], "ANCHOR_Kunti_Tengah", cover=1.0)
    roots["KUNTI"].location = Vector((0, 3.4, 0))
    roots_k, ph = kamar(sh)
    expr("MANEH", "neutral")
    expr("ASEP", "ketawa", sh.T(121.8))
    pose_at("ASEP", SELFIE, sh.f0)
    pose_at("ASEP", BRAVE, sh.T(122.5))
    cam_k = camera("CAM_Kamar", 35)
    cam_med(cam_k, sh.f0, dist=1.7)
    cam_med(cam_k, sh.T(121.7), dist=1.4)
    cam_key(cam_live, sh.T(121.8), CAMLIVE, Vector((0, 3.0, 1.3)), lens=22)
    cam_key(cam_live, sh.T(124.9), CAMLIVE + Vector((0, 0.35, 0.0)), Vector((0, 3.0, 1.3)), lens=22)   # dorong saat teriak
    handheld(cam_live, sh.T(121.8), sh.f1, amp=0.01, seed=18)
    cuts([(sh.f0, cam_k), (sh.T(121.8), cam_live)])


def S19(sh):
    roots, cam = rumah_live(sh, {}, senter=True)
    expr("ASEP", "ketawa")
    pose_at("ASEP", BRAVE, sh.f0)
    cam_key(cam, sh.f0, CAMLIVE + Vector((0, 0.25, 0.05)), Vector((0, 1.0, 1.4)), lens=24)
    handheld(cam, sh.f0, sh.f1, seed=19)


def S20(sh):
    """Kamera live dibalik ke depan: terlihat tangan pucat Kunti memegang HP (POV)."""
    roots, cam = rumah_live(sh, {"KUNTI": (Vector((0, -1.55, 0)), 0)}, senter=True)
    K = roots["KUNTI"]
    tree_vis(roots["ASEP"], False)
    K.rotation_euler = (0, 0, R(180))                   # menghadap +Y (ke dalam rumah), kamera = HP di tangannya
    rig_pose("KUNTI", sh.f0, {"upperarm.R": (-80, 0, 10), "forearm.R": (-10, 0, 0), "hand.R": (0, 0, 0)})
    bpy.context.view_layer.update()
    cam_key(cam, sh.f0, Vector((0, -1.0, 1.45)), Vector((0, 3.0, 1.2)), lens=24)
    cam_key(cam, sh.T(134.2), Vector((0, -1.0, 1.45)), Vector((0, 3.0, 1.2)), lens=24)
    cam_key(cam, sh.T(135.6), Vector((0.05, -1.05, 1.5)), Vector((0.15, 0.2, 0.6)), lens=24)   # turun: melihat tangan
    handheld(cam, sh.f0, sh.f1, amp=0.003, seed=20)


def S21(sh):
    roots, ph = kamar(sh, img="vn_pak_wowo.png")
    expr("MANEH", "kaget")
    pov_hide_head("MANEH")
    cam = camera("CAM", 30)
    pov_cam(cam, sh.f0, ph)
    pov_cam(cam, sh.f1, ph, lens=46)


def S22(sh):
    roots, cam = rumah_live(sh, {}, senter=True)
    pr = add_props(["Batu_Kepala"])
    expr("ASEP", "ketawa")
    for k, f in enumerate(range(sh.f0, sh.f1, 15)):
        s = 1 if k % 2 else -1
        pose_at("ASEP", {"Spine": (0, R(12 * s), 0), "Shoulder_L": (R(-30), 0, R(40 + 20 * s)), "Elbow_L": (R(-60), 0, 0),
                         "Shoulder_R": (R(-30), 0, R(-40 + 20 * s)), "Elbow_R": (R(-60), 0, 0)}, f, pelvis_z=0.69)
    head = bpy.data.objects["ASEP_Head"]
    b = pr["Batu_Kepala"]
    bpy.context.view_layer.update()
    place(b, head.matrix_world @ Vector(BC.HEAD_C) - Vector((0, 0, 0.2)), 0, 1.7)
    b.parent = head
    b.matrix_parent_inverse = head.matrix_world.inverted()
    f_on = sh.T(148.7)
    tree_vis(b, False, f_on - 1)
    tree_vis(b, True, f_on)
    for ob in head.children_recursive:
        if ob.type == "MESH" and not ob.name.startswith("Batu"):
            vis(ob, True, f_on - 1)
            vis(ob, False, f_on)
    cam_key(cam, sh.f0, CAMLIVE + Vector((0.3, 0.1, -0.1)), Vector((0, 0.2, 1.2)), lens=26)
    handheld(cam, sh.f0, sh.f1, seed=22)


def S23(sh):
    roots, cam_live = rumah_live(sh, {"KUNTI": (Vector((1.8, 1.2, 0)), 220)}, senter=True)
    pr = add_props(["Masjid_Mini", "Bata"])
    K = roots["KUNTI"]
    for p, v in (("hair_cover", 0.3), ("levitate", 0.1), ("eye_glow", 0.5), ("creepy_smile", 0.3)):
        K[p] = v
    m = pr["Masjid_Mini"]
    place(m, W("ANCHOR_Masjid"), 160, 1.3)
    for i, f in enumerate(range(sh.T(151.9), sh.T(153.7), 18)):       # tersusun bertahap
        s = min(1.0, 0.2 + i * 0.2)
        m.scale = (1.3, 1.3, 1.3 * s)
        m.keyframe_insert("scale", frame=f)
    m.scale = (1.3, 1.3, 0.001)
    m.keyframe_insert("scale", frame=sh.f0)
    for k, f in enumerate(range(sh.T(151.9), sh.T(153.9), 12)):
        rig_pose("KUNTI", f, {"upperarm.L": (-60 - 20 * (k % 2), 0, 10), "upperarm.R": (-60 - 20 * ((k + 1) % 2), 0, -10),
                              "spine": (20, 0, 0)})
    place(pr["Bata"], W("ANCHOR_Masjid") + Vector((0.5, -0.4, 0)), 20, 1.3)
    A_ = roots["ASEP"]
    expr("ASEP", "kaget", sh.T(154.0))
    BC.set_fx("ASEP", "sweat", False)
    for ob in bpy.data.objects:
        if ob.get("chr") == "ASEP" and ob.get("fx") == "sweat":
            vis(ob, False, sh.T(154.6) - 1)
            vis(ob, True, sh.T(154.6))
    cam = camera("CAM_Lebar", 22)
    cam_key(cam, sh.f0, Vector((-1.8, -1.6, 1.7)), W("ANCHOR_Masjid") + Vector((-0.3, 0, 0.6)))
    cam_key(cam, sh.T(153.9), Vector((-1.4, -1.3, 1.6)), W("ANCHOR_Masjid") + Vector((-0.4, 0, 0.6)))
    cam_key(cam_live, sh.T(154.0), CAMLIVE, Vector((0, 0.2, 1.4)), lens=26)
    handheld(cam_live, sh.T(154.0), sh.f1, amp=0.01, seed=23)
    cuts([(sh.f0, cam), (sh.T(154.0), cam_live)])


def S24(sh):
    roots, cam = rumah_live(sh, {}, senter=True)
    expr("ASEP", "kaget")
    pose_at("ASEP", BC.POSES["shock"], sh.f0)
    cam_key(cam, sh.f0, CAMLIVE + Vector((0, 0.45, 0.05)), Vector((0, 0.2, 1.5)), lens=24)
    handheld(cam, sh.f0, sh.f1, amp=0.015, rot=0.8, seed=24, step=4)


def S25(sh):
    roots, cam = rumah_live(sh, {}, senter=True)
    A_ = roots["ASEP"]
    expr("ASEP", "kaget")
    for ob in bpy.data.objects:
        if ob.get("chr") == "ASEP" and ob.get("fx") == "sweat":
            vis(ob, True)
    for k, f in enumerate(range(sh.f0, sh.f1, 30)):
        s = 1 if k % 2 else -1
        pose_at("ASEP", {"Head": (R(-10), 0, R(8 * s)), "Spine": (R(-6), 0, R(4 * s)),
                         "Shoulder_L": (R(-150), 0, R(20)), "Elbow_L": (R(-60), 0, 0),
                         "Shoulder_R": (R(-150), 0, R(-20)), "Elbow_R": (R(-60), 0, 0)}, f)
        key(A_, "rotation_euler", f, (0, 0, R(25 * s)))
    cam = camera("CAM", 28)
    cam_key(cam, sh.f0, Vector((0.8, -1.6, 1.3)), Vector((0, 0.2, 1.1)))
    cam_key(cam, sh.f1, Vector((0.5, -1.2, 1.3)), Vector((0, 0.2, 1.2)))


def S26(sh):
    add_set("gang")
    door = W("ANCHOR_DoorA_Outside")
    roots = add_cast({"ASEP": (door + Vector((-0.3, -9.0, 0)), 0)})
    A_ = roots["ASEP"]
    expr("ASEP", "kaget")
    key(A_, "location", sh.f0, door + Vector((-0.3, -9.0, 0)))
    key(A_, "location", sh.f1, door + Vector((-0.3, -1.8, 0)))
    A_.rotation_euler = (0, 0, R(180))                    # lari ke +Y
    # celana baggy melorot: kain celana turun, boxer kelihatan, tangan kiri menahan pinggang
    hips = bpy.data.objects["ASEP_Hips"]
    boxer = hips.copy()
    boxer.data = hips.data.copy()
    boxer.name = "ASEP_Boxer"
    boxer.data.materials.clear()
    boxer.data.materials.append(C.make_surface_mat("ASEP_BoxerMat", (0.85, 0.12, 0.15), 0.8, "stripe", color2=(0.95, 0.95, 0.9), scale=2.0))
    boxer.scale = hips.scale * 0.97
    bpy.context.scene.collection.objects.link(boxer)
    z0 = hips.location.z
    key(hips, "location", sh.f0, (hips.location.x, hips.location.y, z0))
    key(hips, "location", sh.T(169.6), (hips.location.x, hips.location.y, z0 - 0.07))
    key(hips, "location", sh.T(171.5), (hips.location.x, hips.location.y, z0 - 0.24))
    for k, f in enumerate(range(sh.f0, sh.f1, 9)):
        s = 1 if k % 2 else -1
        pose_at("ASEP", {"Leg_L": (R(30 * s), 0, 0), "Leg_R": (R(-30 * s), 0, 0), "Knee_L": (R(40) if s < 0 else 0, 0, 0),
                         "Knee_R": (R(40) if s > 0 else 0, 0, 0), "Shoulder_L": (R(20), 0, R(18)), "Elbow_L": (R(-95), 0, R(-30)),
                         "Shoulder_R": (R(40 * s), 0, R(-10)), "Elbow_R": (R(-70), 0, 0), "Spine": (R(12), 0, 0),
                         "Head": (R(-8), 0, R(10 * s))}, f, pelvis_z=0.72 + 0.03 * s)
    cam = camera("CAM", 30)
    cam_key(cam, sh.f0, door + Vector((-0.9, -4.6, 1.2)), door + Vector((-0.3, -8.6, 0.9)))
    cam_key(cam, sh.f1, door + Vector((-0.9, 1.6, 1.2)), door + Vector((-0.3, -2.0, 0.9)))


def S27(sh):
    add_set("gang")
    door = W("ANCHOR_DoorA_Outside")                  # pintu di dinding kanan gang (x=1.41), menghadap -X
    roots = add_cast({"ASEP": (door + Vector((-0.12, 0.05, 0)), 90)})   # menghadap pintu (+X)
    expr("ASEP", "kaget")
    leaf = Vector((door.x + 0.47, door.y - 0.05, 1.3))
    base = {"Spine": (R(6), 0, 0), "Shoulder_L": (R(-20), 0, R(10)), "Elbow_L": (R(-40), 0, 0),
            "Shoulder_R": (R(-80), 0, R(-10)), "Elbow_R": (R(-30), 0, 0)}
    pose_at("ASEP", base, sh.f0)
    for k, f in enumerate(range(sh.T(176.4), sh.T(179.0), 10)):
        pose_at("ASEP", base, f)
        bpy.context.view_layer.update()
        sd = "R" if k % 2 == 0 else "L"
        tgt = leaf + Vector((0 if k % 4 < 2 else -0.12, 0.06 if sd == "L" else -0.06, 0.05 * (k % 2)))
        arms = reach("ASEP", sd, tgt, (base[f"Shoulder_{sd}"], base[f"Elbow_{sd}"]))
        pose_at("ASEP", dict(base, **arms), f)
    cam_g = camera("CAM_Gang", 30)
    cam_key(cam_g, sh.f0, door + Vector((-1.25, -2.3, 1.45)), door + Vector((0.25, 0, 1.15)))
    rk, ph = kamar(sh, abel=True)
    ab = rk["ABEL"]
    keyprop(ab, "blink", sh.f0, 1.0)
    keyprop(ab, "blink", sh.T(179.0), 0.3)
    key(ab, "rotation_euler", sh.T(178.8), (R(-90), 0, 0))
    key(ab, "rotation_euler", sh.T(179.6), (R(-35), 0, 0))     # setengah bangun
    expr("MANEH", "kaget", sh.T(178.2))
    cam_k = camera("CAM_Kamar", 28)
    cam_key(cam_k, sh.T(178.2), off("kamar", 1.4, -1.6, 1.3), off("kamar", -0.2, 0.9, 0.6))
    cuts([(sh.f0, cam_g), (sh.T(178.9), cam_k)])


def S28(sh):
    jule_room(sh, dict(SIT_PHONE, Head=(R(16), 0, 0)))
    expr("JULE", "cemberut")
    expr("JULE", "kaget", sh.T(186.6))
    cam_j = camera("CAM_Jule", 35)
    cam_med(cam_j, sh.f0, "JULE", dist=1.45, side=0.3)
    # live: Kunti joget pargoy di depan masjid mini
    add_set("rumah", world=False)
    lights_by_preset("rumah", {"malam", "senter"})
    rk = add_cast({"KUNTI": (W("ANCHOR_Masjid") + Vector((-0.8, -0.6, 0)), 0)})
    pr = add_props(["Masjid_Mini", "RingLight"])
    place(pr["Masjid_Mini"], W("ANCHOR_Masjid"), 160, 1.3)
    place(pr["RingLight"], W("ANCHOR_Masjid") + Vector((-1.7, -1.0, 0)), 200, 1.0)
    K = rk["KUNTI"]
    for p, v in (("hair_cover", 0.0), ("levitate", 0.05), ("eye_glow", 0.8), ("creepy_smile", 1.0)):
        K[p] = v
    for k, f in enumerate(range(sh.T(186.6), sh.f1, 12)):
        s = 1 if k % 2 else -1
        rig_pose("KUNTI", f, {"pelvis": (0, 0, 14 * s), "spine": (0, 0, -10 * s),
                              "upperarm.L": (-30, 0, 30 + 25 * s), "upperarm.R": (-30, 0, -30 + 25 * s)})
        keyprop(K, "skirt_sway", f, 0.8 * s)
    cam_l = camera("CAM_LiveKunti", 24)
    cam_key(cam_l, sh.T(186.6), W("ANCHOR_Masjid") + Vector((-0.8, -2.3, 1.3)), W("ANCHOR_Masjid") + Vector((-0.6, -0.4, 1.0)))
    handheld(cam_l, sh.T(186.6), sh.f1, seed=28)
    cuts([(sh.f0, cam_j), (sh.T(186.6), cam_l)])


def S29(sh):
    jule_room(sh, dict(SIT_PHONE, Head=(R(16), 0, 0)))
    expr("JULE", "kaget")
    scream = dict(SIT, **{"Spine": (R(-12), 0, 0), "Head": (R(-14), 0, 0), "Shoulder_L": (R(-20), 0, R(60)),
                          "Elbow_L": (R(-70), 0, R(20)), "Shoulder_R": (R(-20), 0, R(-60)), "Elbow_R": (R(-70), 0, R(-20))})
    ph = bpy.data.objects["JULE_PHONE"]
    pose_at("JULE", scream, sh.T(193.98), pelvis_z=0.47)
    tree_vis(ph, True, sh.T(193.98) - 1)
    tree_vis(ph, False, sh.T(193.98))                   # HP dilempar ke kasur (keluar frame)
    expr("JULE", "marah", sh.T(193.98))
    cam = camera("CAM", 35)
    cam_med(cam, sh.f0, "JULE", dist=1.5, side=0.3)
    cam_med(cam, sh.T(193.98), "JULE", dist=1.25, side=0.2)
    handheld(cam, sh.T(193.98), sh.f1, amp=0.01, rot=0.6, seed=29, step=5)


def sarung(name, center, r_top, z_top, mat):
    col = bpy.context.scene.collection
    prof = [(r_top * 0.98, z_top), (r_top * 1.04, z_top - 0.12), (r_top * 1.02, z_top * 0.55), (r_top * 0.95, 0.05)]
    ob = C.lathe(name, prof, mat, None, col, thickness=0.01, subsurf=1)
    ob.location = center
    return ob


def S30(sh):
    """Siang, kamar Abel: Asep & Abel salat berdiri (sedekap) di atas sajadah masing-masing, bersarung.
    HP di stand berisi video call. Tenang dan sopan, tanpa lelucon pada gerakan salat."""
    add_set("kamar")
    lights_by_preset("kamar", {"morning"})
    pa, pb = off("kamar", 0.15, 0.35, 0), off("kamar", 0.95, 0.35, 0)
    roots = add_cast({"ASEP": (pa, 0), "ABEL": (pb, 0)})
    pr = add_props(["Sajadah", "HP_Asep"])
    col = bpy.context.scene.collection
    saj_b = pr["Sajadah"].copy()
    col.objects.link(saj_b)
    for ch in pr["Sajadah"].children:
        c2 = ch.copy()
        col.objects.link(c2)
        c2.parent = saj_b
    place(pr["Sajadah"], pa + Vector((0, -0.12, 0.012)), 180)
    place(saj_b, pb + Vector((0, -0.12, 0.012)), 180)
    # Asep: berdiri, tangan bersedekap di dada, kepala sedikit menunduk
    base = {"Head": (R(14), 0, 0)}
    pose_at("ASEP", base, sh.f0)
    bpy.context.view_layer.update()
    fwd, side = frame_axes("ASEP")
    chest = W("ASEP_Head") + Vector((0, 0, -0.25)) + fwd * 0.17
    arms = {}
    for sd, sg in (("L", 1), ("R", -1)):     # tangan kanan di atas tangan kiri, menempel di dada
        arms.update(reach("ASEP", sd, chest + side * sg * 0.035 + fwd * (0.0 if sd == "L" else 0.03), ((R(-30), 0, 0), (R(-100), 0, 0))))
    pose_at("ASEP", dict(base, **arms), sh.f0)
    for ob in ("ASEP_Shoe_L", "ASEP_Shoe_R", "ASEP_Sole_L", "ASEP_Sole_R"):
        vis(bpy.data.objects[ob], False)                  # salat tanpa alas kaki
    # Abel: sedekap via IK rig
    ab = roots["ABEL"]
    ab["blink"] = 0.35
    rig = bpy.data.objects["ABEL_Rig"]
    bpy.context.view_layer.update()
    cb = rig.matrix_world @ rig.pose.bones["chest"].head
    bone_reach("ABEL", "R", cb + Vector((0.03, -0.17, 0.0)), sh.f0)
    bone_reach("ABEL", "L", cb + Vector((-0.03, -0.18, 0.03)), sh.f0)
    # sarung kotak-kotak
    m1 = C.make_surface_mat("Sarung_Asep", (0.15, 0.22, 0.45), 0.85, "stripe", color2=(0.65, 0.15, 0.15), scale=5.0)
    m2 = C.make_surface_mat("Sarung_Abel", (0.18, 0.35, 0.22), 0.85, "stripe", color2=(0.85, 0.75, 0.40), scale=5.0)
    hz = max((bpy.data.objects["ASEP_Hips"].matrix_world @ Vector(c)).z for c in bpy.data.objects["ASEP_Hips"].bound_box)
    hr = max(max(abs((bpy.data.objects[n].matrix_world @ Vector(c) - pa).x) for c in bpy.data.objects[n].bound_box)
             for n in ("ASEP_Hips", "ASEP_Thigh_L", "ASEP_Thigh_R"))
    sarung("SARUNG_Asep", Vector((pa.x, pa.y, 0)), hr * 1.05, min(hz - 0.04, W("ASEP_Pelvis").z + 0.1), m1)
    sarung("SARUNG_Abel", Vector((pb.x, pb.y, 0)), 0.2, (rig.matrix_world @ rig.pose.bones["pelvis"].tail).z, m2)
    # HP di stand: video call
    st = C.make_clay_mat("STAND_Hitam", (0.05, 0.05, 0.06), 0.5, 0.0)
    sp = off("kamar", 0.55, -0.75, 0)
    C.cylinder("STAND_Tiang", sp + Vector((0, 0, 0.5)), (0, 0, 0), 0.012, 1.0, st, None, col)
    for k in range(3):
        a = R(90 + 120 * k)
        C.cylinder(f"STAND_Kaki{k}", sp + Vector((0.12 * math.cos(a), 0.12 * math.sin(a), 0.06)),
                   (R(70) * math.sin(a), -R(70) * math.cos(a), 0), 0.008, 0.28, st, None, col)
    place(pr["HP_Asep"], sp + Vector((0, 0, 0.98)), 0, 1.6)
    pr["HP_Asep"].rotation_euler = (0, 0, R(180))         # layar ke arah mereka
    cam = camera("CAM", 28)
    cam_key(cam, sh.f0, off("kamar", 1.25, -1.45, 1.3), off("kamar", 0.55, 0.2, 0.85))
    cam_key(cam, sh.f1, off("kamar", 1.15, -1.3, 1.28), off("kamar", 0.55, 0.2, 0.85))


# ---------------------------------------------------------------- POLISH: lip-sync, kedip, napas
ENV = json.loads((ROOT / "postproduction" / "vo_alignment" / "envelope_60fps.json").read_text(encoding="utf-8"))["env"]
# rentang dialog tokoh (detik, dari naskah_final.md + Whisper). Narator tidak di-lip-sync.
LINES = {
    "WOWO": [(14.4, 19.25), (103.3, 109.0)],
    "JULE": [(22.5, 26.65), (194.0, 195.95)],
    "ASEP": [(28.6, 31.65), (78.6, 90.25), (124.9, 128.15), (128.2, 131.35), (158.6, 167.95)],
    "ABEL": [(62.9, 65.55), (179.1, 181.05)],
}


def fcurves_of(ob):
    from bpy_extras import anim_utils
    ad = ob.animation_data
    if not ad or not ad.action:
        return []
    cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
    return list(cb.fcurves) if cb else []


def env_at(f):
    i = f - 1
    return ENV[i] if 0 <= i < len(ENV) else 0.0


def present(P):
    r = bpy.data.objects.get(ROOTNAME[P])
    return r is not None and not r.hide_render


def lipsync(sh):
    for P, spans in LINES.items():
        if not present(P):
            continue
        for a, b in spans:
            f0, f1 = max(sh.f0, fr(a)), min(sh.f1, fr(b))
            if f1 <= f0:
                continue
            if P in RIG:
                r = bpy.data.objects[ROOTNAME[P]]
                keyprop(r, "mouth_open", f0 - 2, 0.0)
                for f in range(f0, f1 + 1, 2):
                    keyprop(r, "mouth_open", f, round(min(1.0, env_at(f) * 1.1) ** 0.8, 3))
                keyprop(r, "mouth_open", f1 + 3, 0.0)
            else:   # tokoh clay: mulut (semua varian ekspresi) membuka ikut volume VO
                mouths = [o for o in bpy.data.objects if o.get("chr") == P and o.name.startswith(f"{P}_Mouth")]
                for m in mouths:
                    base = m.scale.copy()
                    m.keyframe_insert("scale", frame=f0 - 2)
                    for f in range(f0, f1 + 1, 2):
                        e = env_at(f)
                        m.scale = (base.x * (1 - 0.15 * e), base.y, base.z * (0.6 + 2.2 * e))
                        m.keyframe_insert("scale", frame=f)
                    m.scale = base
                    m.keyframe_insert("scale", frame=f1 + 3)


def blinks(sh):
    rr = random.Random(int(sh.sid[1:]) * 7919)
    for P in ("MANEH", "ASEP", "JULE"):
        if not present(P):
            continue
        eyes = [o for o in bpy.data.objects if o.get("chr") == P and
                any(k in o.name for k in ("_Eye_", "_EyeWhite", "_Pupil")) and "Arc" not in o.name]
        f = sh.f0 + rr.randint(20, 90)
        while f + 8 < sh.f1:
            for o in eyes:
                z = o.scale.z
                o.keyframe_insert("scale", frame=f)
                o.scale.z = z * 0.08
                o.keyframe_insert("scale", frame=f + 3)
                o.scale.z = z
                o.keyframe_insert("scale", frame=f + 7)
            f += rr.randint(150, 260)
    for P in ("ABEL", "WOWO"):
        if not present(P):
            continue
        r = bpy.data.objects[ROOTNAME[P]]
        b0 = float(r.get("blink", 0.0))
        if b0 > 0.9:
            continue                                   # sedang tidur
        f = sh.f0 + rr.randint(20, 90)
        while f + 8 < sh.f1:
            keyprop(r, "blink", f, b0)
            keyprop(r, "blink", f + 3, 1.0)
            keyprop(r, "blink", f + 7, b0)
            f += rr.randint(150, 260)


def breathe(sh):
    """Napas/idle halus: modifier noise di spine & kepala tokoh clay, dada tokoh rig."""
    rr = random.Random(7)
    for P in ("MANEH", "ASEP", "JULE"):
        if not present(P):
            continue
        for pv, idx, amp in (("Spine", 0, 0.025), ("Head", 2, 0.03), ("Head", 0, 0.02)):
            ob = bpy.data.objects.get(f"{P}_{pv}")
            if ob is None:
                continue
            if not ob.animation_data:
                ob.keyframe_insert("rotation_euler", frame=sh.f0)
            for fc in fcurves_of(ob):
                if fc.data_path == "rotation_euler" and fc.array_index == idx:
                    m = fc.modifiers.new("NOISE")
                    m.scale, m.strength, m.phase = 70, amp, rr.uniform(0, 100)
    for P in RIG:
        if not present(P):
            continue
        rig = bpy.data.objects[RIG[P]]
        pb = rig.pose.bones["chest"]
        pb.rotation_mode = "XYZ"
        if not any(fc.data_path.startswith('pose.bones["chest"]') for fc in fcurves_of(rig)):
            pb.keyframe_insert("rotation_euler", frame=sh.f0)
        for fc in fcurves_of(rig):
            if fc.data_path == 'pose.bones["chest"].rotation_euler' and fc.array_index == 0:
                m = fc.modifiers.new("NOISE")
                m.scale, m.strength, m.phase = 90, 0.03, rr.uniform(0, 100)


def polish(sh):
    lipsync(sh)
    blinks(sh)
    breathe(sh)


# ---------------------------------------------------------------- main
def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = ROOT / "postproduction" / "capcut_handoff" / "shot_timing.json"
    out.write_text(json.dumps({"fps": 60, "vo": "voice_over_final.wav", "note": "start_s/end_s = timeline lama; frame & *_final = VO final",
                               "shots": list(SHOTS.values())}, indent=1), encoding="utf-8")
    for sid in (args or [s[0] for s in TABLE]):
        sh = Shot(sid)
        new_scene(sh)
        globals()[sid](sh)
        polish(sh)
        bpy.context.scene.frame_set(sh.f0)
        save(sh)


if __name__ == "__main__":
    main()
