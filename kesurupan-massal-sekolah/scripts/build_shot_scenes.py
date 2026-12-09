"""Fase 7 (sinematografi): satu scene Blender mandiri per shot -> scenes/shot_SXX.blend.
Tiap scene APPEND aset yang dibutuhkan (sumber tidak diubah), menambah lampu khusus shot, pose/animasi karakter,
key kontrol FX dan kamera CAM_SXX (+ CAM_SXX_Target, Track-To). Tanpa teks/overlay.
Timing = shot_plan.json (terkunci ke VO, satuan frame 30 fps). Ditulis dalam satuan 30 fps lalu tiap key diskalakan x2 -> 60 fps.
Usage: blender -b -P scripts/build_shot_scenes.py -- [S01 S02 ...]   (tanpa id = semua shot)
"""
import json
import math
import re
import sys
import pathlib

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ks_look  # noqa: E402
import ks_pose as P  # noqa: E402
import ks_fx as F  # noqa: E402
import ks_xray as X  # noqa: E402

PROJECT = P.PROJECT
FPS = ks_look.FPS
AUTHOR_FPS = ks_look.CONFIG["authoring_base_fps"]
PLAN = json.loads((PROJECT / "shot_plan.json").read_text(encoding="utf-8-sig"))
SHOTS = {s["id"]: s for s in PLAN["shots"]}
deg = math.radians
ob = P.ob
W = P.W
NOTES = {}
INDEX_SEAT = "SEAT_r3_c2_R"     # siswi pencetus STU00
MATE_SEAT = "SEAT_r3_c2_L"      # teman sebangku STU01


# ------------------------------------------------------------------ generic helpers (dari kelong-wewe, disesuaikan)
def fresh(mood):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    ks_look.apply_look(sc, mood)
    return sc


def append_set(blend, coll, world=True):
    with bpy.data.libraries.load(str(P.ASSETS / blend), link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c == coll]
        if world:
            dst.worlds = list(src.worlds)[:1]
    bpy.context.scene.collection.children.link(dst.collections[0])
    if world and dst.worlds:
        bpy.context.scene.world = dst.worlds[0]
    return dst.collections[0]


def fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    try:
        return list(act.fcurves)
    except AttributeError:
        out = []
        for layer in act.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    out += list(bag.fcurves)
        return out


def key(idb, prop, frames_vals, interp=None):
    for f, v in frames_vals:
        if prop.startswith('["'):
            idb[prop[2:-2]] = v
        else:
            setattr(idb, prop, v)
        idb.keyframe_insert(prop, frame=f)
    if interp:
        for fc in fcurves(idb):
            if fc.data_path == prop:
                for kp in fc.keyframe_points:
                    kp.interpolation = interp


def camera(sc, sid, keys, lens_keys=None, dof=None, clip=0.01, ortho=None):
    cd = bpy.data.cameras.new(f"CAM_{sid}"); cd.sensor_fit = "VERTICAL"; cd.sensor_height = 24
    cam = bpy.data.objects.new(f"CAM_{sid}", cd); sc.collection.objects.link(cam); sc.camera = cam
    tgt = bpy.data.objects.new(f"CAM_{sid}_Target", None); sc.collection.objects.link(tgt); tgt.empty_display_size = 0.05
    tr = cam.constraints.new("TRACK_TO"); tr.target = tgt; tr.track_axis = "TRACK_NEGATIVE_Z"; tr.up_axis = "UP_Y"
    cd.clip_start = clip; cd.clip_end = 600
    if ortho:
        cd.type = "ORTHO"; cd.ortho_scale = ortho
    for f, loc, t in keys:
        cam.location = Vector(loc); cam.keyframe_insert("location", frame=f)
        tgt.location = Vector(t); tgt.keyframe_insert("location", frame=f)
    for f, mm in (lens_keys or [(1, 35)]):
        cd.lens = mm; cd.keyframe_insert("lens", frame=f)
    if dof:
        cd.dof.use_dof = True
        if isinstance(dof[0], (int, float)):
            cd.dof.focus_distance = dof[0]
        else:
            cd.dof.focus_object = ob(dof[0]) if isinstance(dof[0], str) else dof[0]
        cd.dof.aperture_fstop = dof[1]
    return cam, tgt


def light(name, kind, loc, look, energy, color, size=None, spot=None, coll=None):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = color
    if size is not None:
        if kind == "AREA":
            ld.size = size
        else:
            ld.shadow_soft_size = size
    if spot:
        ld.spot_size = deg(spot); ld.spot_blend = 0.45
    lo = bpy.data.objects.new(name, ld); (coll or bpy.context.scene.collection).objects.link(lo)
    lo.location = Vector(loc)
    lo.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return lo


def _anim_ids():
    for coll in (bpy.data.objects, bpy.data.cameras, bpy.data.lights, bpy.data.materials, bpy.data.node_groups,
                 bpy.data.shape_keys, bpy.data.worlds, bpy.data.meshes, bpy.data.scenes, bpy.data.curves):
        for idb in coll:
            yield idb
            nt = getattr(idb, "node_tree", None)
            if nt is not None:
                yield nt


def retime(n30):
    k = FPS / AUTHOR_FPS
    seen = set()
    for idb in _anim_ids():
        ad = getattr(idb, "animation_data", None)
        if not ad:
            continue
        if ad.action and ad.action.name not in seen:
            seen.add(ad.action.name)
            for fc in fcurves(idb):
                for kp in fc.keyframe_points:
                    for attr in ("co", "handle_left", "handle_right"):
                        v = getattr(kp, attr); v.x = 1 + (v.x - 1) * k
        for d in ad.drivers:
            e = d.driver.expression
            e2 = re.sub(r"frame\s*(//?)\s*(\d+(?:\.\d+)?)", lambda mm: f"frame{mm.group(1)}{float(mm.group(2)) * k:g}", e)
            if e2 != e:
                d.driver.expression = e2
    return int(round(1 + (n30 - 1) * k))


def finish(sc, sid, n30, note=""):
    s = SHOTS[sid]
    n60 = round(s["duration_s"] * FPS)
    retime(n30)
    sc.frame_start, sc.frame_end = 1, n60
    sc.render.fps = FPS
    sc["shot_id"] = sid; sc["narration"] = s["narration"]; sc["vo_cut_s"] = str(s.get("vo_cut_s"))
    sc["fps_note"] = f"authored in {AUTHOR_FPS}-fps units, keys scaled x{FPS // AUTHOR_FPS} -> {FPS} fps; {n60} frames"
    sc["phase7_note"] = note
    NOTES[sid] = note
    out = PROJECT / "scenes" / f"shot_{sid}.blend"
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
    print("SAVED", sid, n60, "frames", out)


# ------------------------------------------------------------------ kelas & siswa
def classroom(dim_keys=((1, 0.0),), wind=0.3, fan=1.0, flicker=0.0, roof=True):
    append_set("SET_classroom_smp.blend", "SET_classroom_smp")
    c = ob("CTRL_Class")
    key(c, '["dim"]', list(dim_keys)); c["curtain_wind"] = wind; c["fan_speed"] = fan; c["neon_flicker"] = flicker
    if not roof:
        bpy.data.collections["SET_Roof"].hide_render = True
    return c


def student(var, pre=None, seat=None, yaw=180.0, seated=True, head=(0, -0.12, 1), arms_on_desk=True):
    """Append CHR_STU{var} (00..08). pre = prefix unik untuk klon (mis. 'B12'). Mengembalikan Poser."""
    src = f"STU{var:02d}"
    pre = pre or src
    with bpy.data.libraries.load(str(P.ASSETS / "CHR_students.blend"), link=False) as (s, d):
        d.collections = [f"CHR_{src}"]
    c = d.collections[0]; bpy.context.scene.collection.children.link(c)
    for o in [x for x in c.all_objects if x is not None]:
        base = o.name.rsplit(".", 1)[0] if o.name.rsplit(".", 1)[-1].isdigit() else o.name
        o.name = base.replace(f"{src}_", f"{pre}_")
    c.name = f"CHR_{pre}"
    r = ob(f"{pre}_Root"); r.scale = (1.25,) * 3
    if "seated" in r.keys():
        r["seated"] = 1.0 if seated else 0.0
    po = P.Poser(pre)
    if seat:
        po.sit_chair(W(seat), yaw, head=head, arms_on_desk=arms_on_desk)
    return po


def head_turn(po, target, amount=1.0):
    """Menoleh (yaw) + menunduk/menengadah ke target dunia, setelah pose dasar."""
    rig = ob(po.rig); bpy.context.view_layer.update()
    hp = rig.matrix_world @ rig.pose.bones["head"].head
    d = Vector(target) - hp
    f = po.L((0, -1, 0)); f.z = 0; f.normalize()
    dh = d.copy(); dh.z = 0
    if dh.length < 1e-4:
        return
    dh.normalize()
    yaw = math.degrees(math.atan2(f.x * dh.y - f.y * dh.x, f.dot(dh))) * amount
    yaw = max(-80, min(80, yaw))
    P.twist_bone(po.rig, "neck", yaw * 0.4); P.twist_bone(po.rig, "head", yaw * 0.6)


def cry_pose(po, hands_face=True):
    """Menangis/menutup wajah (empati, bukan seram)."""
    A = po.aim
    A("spine", (0, -0.35, 1)); A("neck", (0, -0.3, 1)); A("head", (0, -0.35, 1))
    if hands_face:
        for s, sg in (("L", 1), ("R", -1)):
            A(f"upperarm.{s}", (0.2 * sg, -0.7, -0.45)); A(f"forearm.{s}", (-0.35 * sg, -0.35, 0.9)); A(f"hand.{s}", (-0.3 * sg, -0.2, 1))


def jolt_pose(po):
    """Tersentak tegak, tangan memegang kepala."""
    A = po.aim
    A("spine", (0, 0.12, 1)); A("neck", (0, 0.1, 1)); A("head", (0, 0.15, 1))
    for s, sg in (("L", 1), ("R", -1)):
        A(f"upperarm.{s}", (0.6 * sg, -0.2, 0.55)); A(f"forearm.{s}", (-0.45 * sg, -0.1, 0.9)); A(f"hand.{s}", (-0.4 * sg, 0, 1))


CLASS_FILL = [  # (varian, seat) teman sekelas; STU00/STU01 diisi terpisah
    (2, "SEAT_r1_c1_L"), (3, "SEAT_r1_c2_R"), (4, "SEAT_r1_c3_L"), (5, "SEAT_r1_c4_R"),
    (6, "SEAT_r2_c1_R"), (7, "SEAT_r2_c2_L"), (8, "SEAT_r2_c3_R"), (2, "SEAT_r2_c4_L"),
    (3, "SEAT_r3_c1_L"), (4, "SEAT_r3_c3_R"), (5, "SEAT_r3_c4_L"), (6, "SEAT_r4_c1_R"),
    (8, "SEAT_r4_c2_L"), (3, "SEAT_r4_c3_L"), (4, "SEAT_r4_c4_R"), (5, "SEAT_r5_c1_L"),
    (7, "SEAT_r5_c2_L"), (6, "SEAT_r5_c3_R"), (8, "SEAT_r5_c4_L"), (2, "SEAT_r2_c2_R"),
]


def populate(seats_filter=None, skip=(), limit=None):
    """Isi kelas dengan klon. Prefix = 'C' + seat (mis. C_r2_c3_L). Mengembalikan {seat: Poser}."""
    out = {}
    for var, seat in CLASS_FILL:
        if seat in skip or (seats_filter and not seats_filter(seat)):
            continue
        pre = "C" + seat[4:]
        out[seat] = student(var, pre, seat)
        if limit and len(out) >= limit:
            break
    return out


def leads(head=(0, -0.12, 1)):
    s0 = student(0, "STU00", INDEX_SEAT, head=head); s1 = student(1, "STU01", MATE_SEAT, head=head)
    return s0, s1


def teacher_at(loc, yaw):
    P.append_collection(P.ASSETS / "CHR_teacher.blend", "CHR_teacher")
    t = P.Poser("TCH"); t.place(loc, yaw); t.stand(); return t


def prop_inst(coll_name, name, loc, rz=0.0, blend="PROP_classroom_props.blend"):
    src = bpy.data.collections.get(coll_name)
    if src is None:
        with bpy.data.libraries.load(str(P.ASSETS / blend), link=False) as (s, d):
            d.collections = [coll_name]
        src = d.collections[0]
    e = bpy.data.objects.new(name, None); e.instance_type = "COLLECTION"; e.instance_collection = src
    bpy.context.scene.collection.objects.link(e); e.location = Vector(loc); e.rotation_euler = (0, 0, rz)
    return e


def face_fill(head, side=(0.6, 0.9, 0.3), energy=8.0, color=(1.0, 0.9, 0.8)):
    """Lampu isi wajah lembut dari depan (siswa menghadap +Y)."""
    h = Vector(head)
    return light("SHOT_FaceFill", "AREA", h + Vector(side), h, energy, color, size=0.9)


def hand_ecu():
    """Titik ECU tangan kanan STU00 di atas meja (S01 frame 1 = S19 frame akhir, untuk loop)."""
    h = P.bone_tail("STU00_Rig", "hand.R"); h.z = max(h.z, 0.74)
    return h


def anc(pre, name):
    return ob(f"ANCHOR_{pre}_{name}")


# ------------------------------------------------------------------ shots (n = panjang shot dalam frame 30 fps)
def S01(sid, n):
    sc = fresh("class_day"); classroom()
    s0, s1 = leads()
    populate(lambda s: s[6] in "234", limit=8)
    s0.sit_chair(W(INDEX_SEAT), 180); s0.key(1); s0.key(10)
    s0.sit_chair(W(INDEX_SEAT), 180); jolt_pose(s0); s0.key(26); s0.key(n)
    r = ob("STU00_Root")
    key(r, '["brow_worry"]', [(1, 0.2), (14, 1.0)]); key(r, '["mouth_open"]', [(1, 0.0), (16, 0.9), (n, 0.7)]); key(r, '["eyes_open"]', [(1, 0.9), (14, 1.0)])
    desk = Vector(ob(INDEX_SEAT)["desk_top"])
    edge = Vector((desk.x + 0.1, desk.y - 0.2, 0.727))
    pen = prop_inst("PROP_pencil", "SHOT_Pencil", edge + Vector((-0.05, 0.05, 0)), deg(12))
    key(pen, "location", [(1, edge + Vector((-0.06, 0.05, 0))), (10, edge + Vector((0.0, -0.02, 0))), (16, edge + Vector((0.03, -0.12, -0.25))), (22, Vector((edge.x + 0.05, edge.y - 0.2, 0.004)))])
    key(pen, "rotation_euler", [(1, (0, 0, deg(12))), (10, (deg(200), 0, deg(12))), (22, (deg(560), deg(40), deg(30)))])
    sc.frame_set(1); hand = hand_ecu()
    key(pen, "location", [(1, Vector((hand.x + 0.09, hand.y + 0.03, 0.729)))])
    hd = W("ANCHOR_STU00_HeadCenter")
    face_fill(hd, (0.5, 1.2, 0.3), 10)
    camera(sc, sid, [(1, hand + Vector((0.26, 0.3, 0.14)), hand + Vector((0.03, 0, -0.01))),
                     (n, hd + Vector((0.45, 1.25, -0.1)), hd + Vector((0, 0, -0.2)))], [(1, 30), (n, 30)])
    finish(sc, sid, n, "ECU tangan/pensil di tepi meja -> pensil jatuh, kamera mundur cepat: siswi pencetus tersentak, tangan ke kepala.")


def S02(sid, n):
    sc = fresh("class_day"); classroom()
    s0, s1 = leads()
    others = populate()
    s0.sit_chair(W(INDEX_SEAT), 180); jolt_pose(s0); s0.key(1)
    ob("STU00_Root")["brow_worry"] = 1.0; ob("STU00_Root")["mouth_open"] = 0.8
    hd = W("ANCHOR_STU00_HeadCenter")
    for i, (seat, po) in enumerate(list(others.items()) + [(MATE_SEAT, s1)]):
        po.sit_chair(W(seat), 180); po.key(1); po.key(6 + (i % 5) * 2)
        po.sit_chair(W(seat), 180); head_turn(po, hd); po.key(16 + (i % 5) * 2)
    t = teacher_at((-1.2, 3.6, 0), 0); t.key(1); head_turn(t, hd); t.key(18)
    camera(sc, sid, [(1, (3.3, -4.2, 2.7), (-0.6, 1.2, 0.9)), (n, (3.3, -4.2, 2.7), (-0.6, 1.2, 0.9))], [(1, 18)])
    finish(sc, sid, n, "Wide CCTV pojok belakang, locked: seluruh kelas menoleh serentak ke bangku siswi pencetus; guru menoleh dari depan.")


def S03(sid, n):
    sc = fresh("class_day"); classroom()
    s0, s1 = leads()
    row = {s: student(v, "C" + s[4:], s) for v, s in ((3, "SEAT_r3_c1_L"), (6, "SEAT_r3_c1_R"), (4, "SEAT_r3_c3_L"), (5, "SEAT_r3_c3_R"))}
    populate(lambda s: s[6] in "45", limit=6)
    order = [(INDEX_SEAT, s0), (MATE_SEAT, s1), ("SEAT_r3_c1_R", row["SEAT_r3_c1_R"]), ("SEAT_r3_c3_L", row["SEAT_r3_c3_L"]),
             ("SEAT_r3_c1_L", row["SEAT_r3_c1_L"]), ("SEAT_r3_c3_R", row["SEAT_r3_c3_R"])]
    beat = max(10, (n - 20) // len(order))
    for i, (seat, po) in enumerate(order):
        po.sit_chair(W(seat), 180); po.key(1); po.key(4 + i * beat)
        po.sit_chair(W(seat), 180); cry_pose(po); po.key(10 + i * beat); po.key(n)
        r = po.root
        key(r, '["brow_worry"]', [(1, 0.3), (10 + i * beat, 1.0)]); key(r, '["mouth_open"]', [(1, 0.0), (10 + i * beat, 0.6)])
    y = W(INDEX_SEAT).y + 1.25
    camera(sc, sid, [(1, (-2.9, y, 1.05), (-1.9, y - 1.3, 0.85)), (n, (0.6, y, 1.05), (1.4, y - 1.3, 0.85))], [(1, 32)])
    finish(sc, sid, n, "Truck lateral menyusuri baris 3 dari depan-samping: reaksi menutup wajah menular berurutan seperti domino (hiji, dua, tilu).")


def S04(sid, n):
    sc = fresh("class_day"); c = classroom(wind=0.9, fan=0.0)
    for o in bpy.data.objects:
        for m in o.modifiers:
            if m.type == "WAVE":
                m.speed = 0.0; m.time_offset = 37          # gorden tertahan di udara (waktu beku)
    s0, s1 = leads()
    near = {s: student(v, "C" + s[4:], s) for v, s in ((3, "SEAT_r3_c1_R"), (4, "SEAT_r3_c3_L"), (6, "SEAT_r2_c2_R"), (8, "SEAT_r4_c2_L"))}
    for seat, po in [(INDEX_SEAT, s0), (MATE_SEAT, s1)] + list(near.items()):
        po.sit_chair(W(seat), 180); cry_pose(po, hands_face=(seat != INDEX_SEAT)); po.key(1)
    s0.sit_chair(W(INDEX_SEAT), 180); jolt_pose(s0); s0.key(1)
    ob("STU00_Root")["brow_worry"] = 1.0; ob("STU00_Root")["mouth_open"] = 0.9
    hd = W("ANCHOR_STU00_HeadCenter")
    for i in range(6):
        p = prop_inst("PROP_paper", f"SHOT_Paper{i}", hd + Vector((-0.6 + i * 0.25, 0.25 + (i % 3) * 0.2, 0.15 + (i % 2) * 0.35)))
        p.rotation_euler = (deg(30 + i * 25), deg(i * 40), deg(i * 60))
    pen = prop_inst("PROP_pencil", "SHOT_PencilAir", hd + Vector((0.15, 0.3, -0.25))); pen.rotation_euler = (deg(70), deg(20), 0)
    ctr = hd + Vector((-0.1, 0, -0.25))
    keys = []
    for i, a in enumerate((-35, -10, 15)):
        f = 1 + i * (n - 1) // 2
        keys.append((f, ctr + Vector((math.sin(deg(a)) * 1.9, math.cos(deg(a)) * 1.9, 0.25)), ctr))
    camera(sc, sid, keys, [(1, 26)])
    finish(sc, sid, n, "Bullet-time: kelas beku (kertas & pensil melayang, gorden tertahan, kipas berhenti); kamera orbit 3/4 di depan siswi pencetus. Beat INNAMMAA.")


def S05(sid, n):
    sc = fresh("campus"); classroom(roof=False)
    bpy.data.collections["SET_Roof"].hide_render = True
    s0, s1 = leads()
    others = populate(limit=14)
    for seat, po in [(INDEX_SEAT, s0), (MATE_SEAT, s1)] + list(others.items()):
        po.sit_chair(W(seat), 180); cry_pose(po, hands_face=(hash(seat) % 3 == 0)); po.key(1)
    append_set("SET_school_campus_mini.blend", "SET_school_campus_mini", world=True)
    ob("CAM_MainClassroom").hide_render = True; ob("CAM_MainClassroom").hide_viewport = True
    idx = W(INDEX_SEAT)
    camera(sc, sid, [(1, idx + Vector((0.2, -0.6, 2.6)), idx + Vector((0, 0.1, 0.5))),
                     (int(n * 0.35), idx + Vector((-0.5, -2.5, 6.0)), idx + Vector((0, 0.5, 0.3))),
                     (n, (-14.0, -18.0, 26.0), (0.0, 8.0, 0.0))], [(1, 24), (n, 26)])
    finish(sc, sid, n, "Multiscale crane up: dari atas bangku siswi pencetus menembus atap (cutaway, SET_Roof disembunyikan) sampai kampus utuh dengan lapangan upacara.")


def S06(sid, n):
    sc = fresh("class_day"); classroom(dim_keys=((1, 0.15),))
    q = student(7, "STU07", "SEAT_r5_c2_L")
    s0, s1 = leads()
    populate(lambda s: s[6] in "345", skip=("SEAT_r5_c2_L", "SEAT_r4_c2_L", "SEAT_r4_c2_R"), limit=8)
    for seat, po in ((INDEX_SEAT, s0), (MATE_SEAT, s1)):
        po.sit_chair(W(seat), 180); cry_pose(po); po.key(1)
    r = ob("STU07_Root")
    key(r, '["brow_worry"]', [(1, 0.5), (40, 0.9)]); key(r, '["eye_look_x"]', [(1, 0.0), (int(n * 0.55), 0.0), (int(n * 0.65), 0.7), (n, 0.7)])
    key(r, '["mouth_open"]', [(1, 0.1), (int(n * 0.7), 0.1), (int(n * 0.75), 0.35), (n, 0.3)])
    hd = W("ANCHOR_STU07_HeadCenter")
    face_fill(hd, (0.3, 1.0, 0.25), 9)
    camera(sc, sid, [(1, hd + Vector((0, 1.05, 0.0)), hd + Vector((0, 0, -0.06))), (n, hd + Vector((0, 1.0, 0.0)), hd + Vector((0, 0, -0.06)))],
           [(1, 50)], dof=(1.02, 2.0))
    finish(sc, sid, n, "CU simetris siswa bangku belakang menatap lensa (pertanyaan inti), lalu mata melirik ke bangku siswi pencetus saat ad-lib 'Min aina li an a'rif?'.")


def S07(sid, n):
    sc = fresh("class_dim"); classroom(dim_keys=((1, 0.0), (n, 0.8)), wind=0.5, fan=0.3)
    s0, s1 = leads()
    populate(lambda s: s[6] in "2345", skip=("SEAT_r4_c2_L", "SEAT_r4_c1_R"), limit=12)
    for seat, po in ((INDEX_SEAT, s0), (MATE_SEAT, s1)):
        po.sit_chair(W(seat), 180, head=(0, -0.25, 1)); po.key(1)
    ob("STU00_Root")["brow_worry"] = 0.6; ob("STU00_Root")["eyes_open"] = 0.6
    hd = W("ANCHOR_STU00_HeadCenter")
    camera(sc, sid, [(1, (-1.7, -3.8, 1.5), hd + Vector((0, 0, -0.2))), (n, (-1.2, -2.7, 1.45), hd + Vector((0, 0, -0.2)))], [(1, 26)])
    finish(sc, sid, n, "Medium wide eye-level, dorong pelan: kelas melambat & meredup (dim 0->0.8), debu di sinar jendela; nada hormat untuk baris 'Soal goib'.")


def S08(sid, n):
    sc = fresh("class_dim"); classroom(dim_keys=((1, 0.8),), fan=0.0)
    s0, s1 = leads(); s0.sit_chair(W(INDEX_SEAT), 180, head=(0, -0.3, 1)); s0.key(1)
    ob("STU00_Root")["brow_worry"] = 0.8
    core = F.add_core(anc("STU00", "Chest"), fear_level=0.0, scale=0.9)
    key(core, '["fear_level"]', [(1, 0.0), (int(n * 0.35), 0.0), (int(n * 0.6), 1.0)])
    ch = W("ANCHOR_STU00_Chest")
    camera(sc, sid, [(1, ch + Vector((0.55, 0.85, 0.85)), ch + Vector((0, 0, 0.15))), (n, ch + Vector((0.4, 0.7, 0.5)), ch + Vector((0, 0, 0.08)))], [(1, 40)], dof=(0.95, 2.4))
    finish(sc, sid, n, "CU 3/4 dari atas, crane down: cahaya kecil jingga menyala di dada siswi pencetus (metafora rasa takut) lalu berdenyut.")


def S09(sid, n):
    sc = fresh("class_dim"); classroom(dim_keys=((1, 0.6),), roof=False, fan=0.0)
    bpy.data.collections["SET_Roof"].hide_render = True
    s0, s1 = leads(); others = populate()
    for seat, po in [(INDEX_SEAT, s0), (MATE_SEAT, s1)] + list(others.items()):
        po.sit_chair(W(seat), 180); po.key(1)
    core = F.add_core(anc("STU00", "Chest"), fear_level=0.0, scale=4.5)
    key(core, '["fear_level"]', [(1, 0.2), (int(n * 0.3), 1.0)])
    hl = light("SHOT_SeatGlow", "POINT", W(INDEX_SEAT) + Vector((0, 0.2, 1.2)), W(INDEX_SEAT), 0.0, (1.0, 0.5, 0.12), size=0.4)
    key(hl.data, "energy", [(1, 20.0), (int(n * 0.3), 160.0)])
    camera(sc, sid, [(1, (0.0, -0.2, 12.0), (0.0, -0.2, 0.0)), (n, (0.0, -0.2, 12.0), (0.0, -0.2, 0.0))], [(1, 50)], ortho=13.5)
    finish(sc, sid, n, "Denah top-down orthografis (plafon disembunyikan): kelas abu-abu, satu bangku menyala jingga = siswa pencetus.")


def S10(sid, n):
    sc = fresh("class_dim"); classroom(dim_keys=((1, 0.6),), fan=0.0)
    s0, s1 = leads()
    s0.sit_chair(W(INDEX_SEAT), 180); head_turn(s0, W(MATE_SEAT) + Vector((0, 0, 1.1))); s0.key(1)
    s1.sit_chair(W(MATE_SEAT), 180); head_turn(s1, W(INDEX_SEAT) + Vector((0, 0, 1.1))); s1.key(1)
    r0 = ob("STU00_Root"); r0["brow_worry"] = 1.0; r0["mouth_open"] = 0.9
    key(ob("STU01_Root"), '["brow_worry"]', [(1, 0.2), (n, 0.8)])
    F.add_core(anc("STU00", "Chest"), fear_level=1.0, scale=1.25)
    th = F.add_thread(anc("STU00", "Mouth"), anc("STU01", "EyeL"), name="THR_00_01", sag=0.05, thickness=0.006)
    key(th["curve"], '["progress"]', [(1, 0.0), (int(n * 0.75), 1.0)])
    rip = F.add_ripples(anc("STU00", "Mouth"), ob("STU01_Ear.L"), name="RIP_00_01")
    a, b = W("ANCHOR_STU00_Mouth"), W("ANCHOR_STU01_EyeL")
    side = Vector((0, 0.35, 0.08))
    camera(sc, sid, [(1, a + side + (a - b).normalized() * 0.1, a.lerp(b, 0.35)), (int(n * 0.75), a.lerp(b, 0.7) + side * 0.8, b), (n, a.lerp(b, 0.75) + side * 0.7, b)],
           [(1, 30)], dof=("ANCHOR_STU01_EyeL", 2.8))
    finish(sc, sid, n, "Signal-follow: kamera menumpang benang cahaya dari wajah siswi pencetus ke mata teman sebangku, riak suara masuk ke telinga.")


def S11(sid, n):
    sc = fresh("class_dim"); classroom(dim_keys=((1, 0.7),), fan=0.0)
    s0, s1 = leads()
    s0.sit_chair(W(INDEX_SEAT), 180); s0.key(1)
    s1.sit_chair(W(MATE_SEAT), 180); s1.key(1)
    r1 = ob("STU01_Root")
    key(r1, '["brow_worry"]', [(1, 0.1), (n, 1.0)]); key(r1, '["mouth_open"]', [(1, 0.0), (int(n * 0.5), 0.1), (n, 0.7)])
    X.append_brain(); X.attach_brain("STU01"); X.apply_xray_skin("STU01_", density=0.45)
    br = ob("BRAIN_Root"); key(br, '["fear_glow"]', [(1, 0.05), (n, 0.9)])
    hd = W("ANCHOR_STU01_HeadCenter")
    keys = [(1 + i * (n - 1) // 2, hd + Vector((math.sin(deg(a)) * 0.85, math.cos(deg(a)) * 0.85, 0.08)), hd + Vector((0, 0, -0.03))) for i, a in enumerate((-40, -20, 0))]
    camera(sc, sid, keys, [(1, 50)])
    finish(sc, sid, n, "X-ray orbit pendek: kulit kepala teman sebangku tembus pandang, otak menyala jingga makin terang sementara wajahnya meniru ekspresi takut.")


def S12(sid, n):
    sc = fresh("class_dim"); classroom(dim_keys=((1, 0.7),), fan=0.0)
    s0, s1 = leads()
    s0.sit_chair(W(INDEX_SEAT), 180 - 25); head_turn(s0, W(MATE_SEAT) + Vector((0, 0, 1.1))); s0.key(1)
    s1.sit_chair(W(MATE_SEAT), 180 + 25); head_turn(s1, W(INDEX_SEAT) + Vector((0, 0, 1.1))); s1.key(1)
    ob("STU00_Root")["brow_worry"] = 1.0; ob("STU00_Root")["mouth_open"] = 0.6
    key(ob("STU01_Root"), '["brow_worry"]', [(1, 0.5), (n, 1.0)]); key(ob("STU01_Root"), '["mouth_open"]', [(1, 0.1), (n, 0.6)])
    c0 = F.add_core(anc("STU00", "Chest"), fear_level=1.0, scale=1.25); c1 = F.add_core(anc("STU01", "Chest"), fear_level=0.1, scale=1.25)
    key(c0, '["fear_level"]', [(1, 1.0), (n, 0.75)]); key(c1, '["fear_level"]', [(1, 0.1), (n, 0.95)])
    th = F.add_thread(anc("STU00", "Mouth"), anc("STU01", "EyeL"), name="THR_face", sag=0.04, thickness=0.006)
    th2 = F.add_thread(anc("STU00", "Chest"), anc("STU01", "Chest"), name="THR_chest", sag=0.18, thickness=0.006)
    h0, h1 = W("ANCHOR_STU00_HeadCenter"), W("ANCHOR_STU01_HeadCenter"); mid = (h0 + h1) / 2
    camera(sc, sid, [(1, mid + Vector((0, 1.9, 0.3)), mid + Vector((0, 0, -0.25))), (n, mid + Vector((0, 1.9, 0.3)), mid + Vector((0, 0, -0.25)))], [(1, 35)])
    finish(sc, sid, n, "Two-shot locked: dua siswa sebangku saling menoleh; cahaya takut berpindah lewat benang dari dada pencetus ke dada teman.")


def S13(sid, n):
    sc = fresh("class_dim"); classroom(dim_keys=((1, 0.75),), fan=0.0)
    s0, s1 = leads(); others = populate(lambda s: s[6] in "2345" and s[9] in "123", limit=10)
    for seat, po in [(INDEX_SEAT, s0), (MATE_SEAT, s1)] + list(others.items()):
        po.sit_chair(W(seat), 180); po.key(1)
    F.add_core(anc("STU00", "Chest"), fear_level=1.0, scale=1.25)
    targets = [("STU01", MATE_SEAT)] + [("C" + s[4:], s) for s in others]
    src = anc("STU00", "HeadCenter")
    for i, (pre, seat) in enumerate(targets):
        f0 = 1 + int(i * (n * 0.7) / max(1, len(targets)))
        th = F.add_thread(src, anc(pre, "HeadCenter"), name=f"THR_{pre}", sag=0.15, thickness=0.01)
        key(th["curve"], '["progress"]', [(1, 0.0), (f0, 0.0), (f0 + 12, 1.0)])
        c = F.add_core(anc(pre, "Chest"), fear_level=0.0, scale=1.25)
        key(c, '["fear_level"]', [(1, 0.0), (f0 + 10, 0.0), (f0 + 20, 0.7)])
    camera(sc, sid, [(1, (-2.8, -3.2, 2.2), (-0.6, -0.5, 0.7)), (n, (-3.2, -4.1, 2.95), (-0.5, -0.3, 0.6))], [(1, 22)])
    finish(sc, sid, n, "High-angle diagonal, crane up: jaring benang cahaya menjalar dari siswi pencetus ke bangku-bangku sekitar, inti cahaya menyala satu per satu.")


def S14(sid, n):
    sc = fresh("class_dim"); classroom(dim_keys=((1, 0.7),), fan=0.0)
    seat = "SEAT_r4_c2_L"
    v = student(8, "C_r4_c2_L", seat); v.sit_chair(W(seat), 180); cry_pose(v); v.key(1)
    ob("C_r4_c2_L_Root")["brow_worry"] = 1.0
    hp = student(6, "STU06", seated=False)
    sp = W(seat); pos = sp + Vector((0.55, 0.05, 0))
    hp.place(pos, -95); hp.reach_down(0.45)
    sh = W("ANCHOR_C_r4_c2_L_Chest") + Vector((0.08, 0, 0.12))
    rig = ob("STU06_Rig"); bpy.context.view_layer.update()
    s_head = rig.matrix_world @ rig.pose.bones["upperarm.L"].head
    d = (sh - s_head).normalized()
    P.aim_bone("STU06_Rig", "upperarm.L", d); P.aim_bone("STU06_Rig", "forearm.L", d); hp.key(1)
    key(ob("STU06_Root"), '["brow_worry"]', [(1, 0.3), (n, 0.9)])
    F.add_core(anc("C_r4_c2_L", "Chest"), fear_level=1.0, scale=1.25)
    c6 = F.add_core(anc("STU06", "Chest"), fear_level=0.0, scale=1.25); key(c6, '["fear_level"]', [(1, 0.0), (int(n * 0.4), 0.0), (n, 0.8)])
    th = F.add_thread(anc("C_r4_c2_L", "HeadCenter"), anc("STU06", "EyeL"), name="THR_help", sag=0.05, thickness=0.006)
    key(th["curve"], '["progress"]', [(1, 0.0), (int(n * 0.7), 1.0)])
    hh = W("ANCHOR_STU06_HeadCenter")
    back = (hh - sp); back.z = 0; back.normalize()
    side = Vector((-back.y, back.x, 0))
    vh = W("ANCHOR_C_r4_c2_L_HeadCenter")
    camera(sc, sid, [(1, hh + back * 0.75 + side * 0.45 + Vector((0, 0, 0.6)), vh + Vector((0, 0, -0.1))), (n, hh + back * 0.6 + side * 0.4 + Vector((0, 0, 0.5)), vh + Vector((0, 0, -0.08)))],
           [(1, 28)], dof=("ANCHOR_C_r4_c2_L_HeadCenter", 4.0))
    finish(sc, sid, n, "OTS dari bahu siswi penolong (STU06): saat menenangkan teman, benang cahaya merambat ke matanya dan inti di dadanya ikut menyala.")


def S15(sid, n):
    sc = fresh("class_dim"); classroom(dim_keys=((1, 0.55),), flicker=0.35, fan=0.4)
    others = populate(lambda s: s[6] in "123", limit=8)
    for seat, po in others.items():
        po.sit_chair(W(seat), 180); po.key(1)
    helper = student(3, "STU03", "SEAT_r2_c2_R"); helper.key(1); helper.key(int(n * 0.45))
    eye0 = W("SEAT_r2_c3_L") + Vector((0, -0.02, 0.75))
    helper.place(Vector((eye0.x + 0.5, eye0.y + 0.45, 0.0)), 180 + 60); helper.reach_down(0.55); helper.key(int(n * 0.7)); helper.key(n)
    lamp = Vector((1.7, 1.8, 3.1))
    keys = [(1, eye0, eye0 + Vector((0.0, 3.0, -0.1)))]
    for i, f in enumerate(range(8, int(n * 0.45), 8)):
        sw = 0.05 * (1 if i % 2 else -1)
        keys.append((f, eye0 + Vector((sw, 0, 0.01 * i)), eye0 + Vector((sw * 6, 3.0, 0.3 * i))))
    keys.append((int(n * 0.6), eye0 + Vector((0.0, -0.05, -0.25)), lamp))
    keys.append((n, eye0 + Vector((0.05, -0.1, -0.5)), W("ANCHOR_STU03_HeadCenter")))
    camera(sc, sid, keys, [(1, 24)], dof=(2.5, 1.4))
    cd = ob(f"CAM_{sid}").data
    key(cd.dof, "focus_distance", [(1, 3.0), (int(n * 0.4), 0.35), (int(n * 0.6), 1.2), (n, 0.6)])
    finish(sc, sid, n, "POV siswa: pandangan bergoyang & kabur (DOF fisik), menengadah ke lampu neon yang berkedip pelan, turun duduk dan wajah teman muncul menopang.")


def S16(sid, n):
    sc = fresh("class_dim"); classroom(dim_keys=((1, 0.6), (n, 0.4)), fan=0.5)
    others = populate(lambda s: s[6] in "1234" and s[9] in "34", limit=8)
    for seat, po in others.items():
        po.sit_chair(W(seat), 180); po.key(1)
    s0 = student(0, "STU00", seated=False)
    t = teacher_at((0, 0, 0), 0)
    door = Vector((3.4, 3.4, 0)); start = W(INDEX_SEAT) + Vector((1.0, 0.4, 0)); start.z = 0
    yaw = P.run_cycle(s0, (start, door + Vector((-0.4, -0.1, 0))), 1, n, step=8, amp=0.45, lean=0.08, arms=0.3)
    P.run_cycle(t, (start + Vector((0.45, -0.35, 0)), door + Vector((-0.05, -0.45, 0))), 1, n, step=8, amp=0.5, lean=0.05, arms=0.3)
    ob("STU00_Root")["brow_worry"] = 0.9
    F.add_core(anc("STU00", "Chest"), fear_level=0.9, scale=1.25)
    for seat in list(others)[:5]:
        pre = "C" + seat[4:]
        th = F.add_thread(anc("STU00", "HeadCenter"), anc(pre, "HeadCenter"), name=f"THR_{pre}", sag=0.15, thickness=0.008)
        key(th["curve"], '["snap"]', [(1, 0.0), (int(n * 0.35), 0.0), (int(n * 0.8), 1.0)])
        key(th["curve"], '["fear_level"]', [(1, 0.8), (n, 0.2)])
    camera(sc, sid, [(1, (-0.3, 4.0, 1.5), start + Vector((0.3, 0, 0.8))), (n, (1.3, 4.1, 1.5), door + Vector((-0.6, -0.4, 0.8)))], [(1, 24)])
    finish(sc, sid, n, "Wide eye-level ke arah pintu, truck lateral: guru membimbing siswi pencetus keluar kelas; benang ke teman-teman menipis lalu putus (snap).")


def S17(sid, n):
    sc = fresh("uks"); append_set("SET_uks_room.blend", "SET_uks_room")
    s0 = student(0, "STU00", seated=True)
    bs = W("ANCHOR_UKS_BedSit")
    s0.sit_chair(bs, 90, seat_h=0.6, arms_on_desk=False, head=(0, -0.2, 1)); s0.key(1)
    t = teacher_at(W("ANCHOR_UKS_TeacherStand") + Vector((0.2, 0, 0)), -90); t.reach_down(0.25)
    t.arm("L", (0.1, -0.45, -0.85), (0.0, -1, 0.05)); t.key(1)
    r = ob("STU00_Root"); key(r, '["brow_worry"]', [(1, 0.8), (n, 0.2)]); key(r, '["breath"]', [(f, 0.5 + 0.5 * math.sin(f / 10)) for f in range(1, n + 1, 5)])
    c = F.add_core(anc("STU00", "Chest"), fear_level=0.8, scale=1.25)
    key(c, '["fear_level"]', [(1, 0.8), (n, 0.35)]); key(c, '["calm"]', [(1, 0.0), (n, 1.0)])
    g = prop_inst("PROP_glass_water", "SHOT_Glass", P.bone_tail("TCH_Rig", "hand.L") + Vector((0, 0, -0.05)))
    hd = W("ANCHOR_STU00_HeadCenter"); th_ = W("TCH_Root")
    mid = (hd + th_ + Vector((0, 0, 1.2))) / 2
    tg = Vector((mid.x, mid.y, 0.95))
    camera(sc, sid, [(1, Vector((mid.x - 0.1, 1.8, 1.4)), tg), (n, Vector((mid.x - 0.1, 1.72, 1.38)), tg)], [(1, 20)])
    finish(sc, sid, n, "Ruang UKS terang, two-shot locked: guru memberi segelas air; cahaya di dada siswi pencetus meredup dan berubah jingga -> biru tenang.")


def S18(sid, n):
    sc = fresh("class_dim"); classroom(dim_keys=((1, 0.4), (n, 0.1)))
    others = populate(lambda s: s[6] in "123", limit=10)
    for seat, po in others.items():
        po.sit_chair(W(seat), 180); po.key(1)
    rec = student(5, "STU05", "SEAT_r4_c3_L")
    rec.sit_chair(W("SEAT_r4_c3_L"), 180); rec.arm("R", (-0.1, -0.6, 0.3), (0.0, -0.4, 0.95)); rec.key(1); rec.key(int(n * 0.3))
    rec.sit_chair(W("SEAT_r4_c3_L"), 180); rec.arm("R", (-0.1, -0.5, -0.6), (0.0, -1, -0.2)); rec.key(int(n * 0.65)); rec.key(n)
    P.append_collection(P.ASSETS / "PROP_phone_generic.blend", "PROP_phone_generic")
    ph = ob("PHONE_Root")
    sc.frame_set(1)
    for f in range(1, n + 1, 2):
        sc.frame_set(f)
        hand = P.bone_tail("STU05_Rig", "hand.R")
        ph.location = hand + Vector((0, 0.03, 0.04)); ph.rotation_euler = (deg(10 if f < n * 0.4 else 60), 0, 0)
        ph.keyframe_insert("location", frame=f); ph.keyframe_insert("rotation_euler", frame=f)
    key(ph, '["rec_on"]', [(1, 1.0), (int(n * 0.55), 1.0), (int(n * 0.6), 0.0)], interp="CONSTANT")
    sc.frame_set(1)
    p0 = W("PHONE_Root")
    camera(sc, sid, [(1, p0 + Vector((0.15, -0.24, 0.1)), p0 + Vector((-0.02, 0.05, 0.0))), (int(n * 0.45), p0 + Vector((0.15, -0.24, 0.1)), p0 + Vector((-0.02, 0.05, 0.0))),
                     (n, p0 + Vector((0.15, -0.26, 0.05)), (-0.6, 1.4, 0.9))],
           [(1, 35)], dof=(0.3, 1.8))
    key(ob(f"CAM_{sid}").data.dof, "focus_distance", [(1, 0.3), (int(n * 0.45), 0.3), (int(n * 0.75), 3.0)])
    finish(sc, sid, n, "CU rendah di balik ponsel yang merekam (titik REC diegetik); ponsel diturunkan, REC mati, fokus pindah ke kelas yang mulai tenang.")


def S19(sid, n):
    sc = fresh("class_day"); classroom(dim_keys=((1, 0.15), (n, 0.0)), wind=0.3)
    s0, s1 = leads()
    populate(lambda s: s[6] in "234", limit=10)
    s0.sit_chair(W(INDEX_SEAT), 180); s0.key(1)
    s1.sit_chair(W(MATE_SEAT), 180); s1.key(1); s1.sit_chair(W(MATE_SEAT), 180); s1.arm("R", (-0.6, -0.6, -0.5), (-1, -0.4, -0.1)); s1.key(int(n * 0.4))
    ob("STU00_Root")["brow_worry"] = 0.0; ob("STU00_Root")["mouth_open"] = 0.0
    t = teacher_at((1.2, 1.8, 0), 160); t.key(1)
    desk = Vector(ob(INDEX_SEAT)["desk_top"]); edge = Vector((desk.x + 0.1, desk.y - 0.2, 0.727))
    hd = W("ANCHOR_STU00_HeadCenter")
    camera(sc, sid, [(1, hd + Vector((0.6, 1.9, 0.1)), hd + Vector((0, 0, -0.25))), (int(n * 0.55), hd + Vector((0.45, 1.25, -0.1)), hd + Vector((0, 0, -0.25))),
                     (n, hand_ecu() + Vector((0.26, 0.3, 0.14)), hand_ecu() + Vector((0.03, 0, -0.01)))], [(1, 30)])
    finish(sc, sid, n, "Payoff + loop: kelas terang & tenang, teman menepuk tangan siswi pencetus, guru datang; kamera mendorong ke ECU tangan di tepi meja = komposisi frame 1 S01.")


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ids = argv or list(SHOTS)
    for sid in ids:
        s = SHOTS[sid]
        n30 = s["end_frame"] - s["start_frame"] + 1
        globals()[sid](sid, n30)
    nf = PROJECT / "scenes" / "phase7_notes.json"
    old = json.loads(nf.read_text(encoding="utf-8")) if nf.exists() else {}
    old.update(NOTES)
    nf.write_text(json.dumps(dict(sorted(old.items())), ensure_ascii=False, indent=1), encoding="utf-8")
