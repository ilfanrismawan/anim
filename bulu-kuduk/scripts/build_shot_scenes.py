"""Fase 7: satu scene Blender mandiri per shot -> scenes/shot_SXX.blend (bulu-kuduk).

Tiap scene meng-append HANYA aset yang dibutuhkan (sumber tidak diubah), memasang look (bk_look), pose,
keyframe aksi kunci (timing dari shot_plan.json yang sudah terkunci ke VO) dan kamera CAM_SXX + CAM_SXX_Target (Track-To).
Tanpa teks/overlay. Ditulis dalam satuan frame 30 fps lalu diskala ke 60 fps (render_config.json).
Usage: blender -b --python scripts/build_shot_scenes.py -- [S01 S02 ...]   (tanpa id = semua shot)
"""
import json
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import bk_fx as F  # noqa: E402
import bk_look  # noqa: E402
import bk_pose as P  # noqa: E402

PROJECT = P.PROJECT
FPS = bk_look.FPS
AUTHOR_FPS = 30
PLAN = json.loads((PROJECT / "shot_plan.json").read_text(encoding="utf-8"))
SHOTS = {s["id"]: s for s in PLAN["shots"]}
N30 = {}
deg = math.radians
W = P.W


# ---------------------------------------------------------------- umum
def fresh(mood="night", bloom=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc["bloom"] = 1 if bloom else 0
    bk_look.apply_look(sc, mood)
    return sc


def studio_world(sc, key=380, rim=420):
    w = bpy.data.worlds.new("WORLD_Studio")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.006, 0.009, 0.022, 1)
    for name, loc, e, c in (("Key", (2.5, -3.5, 3), key, (1, 0.94, 0.88)), ("Rim", (-3, 3, 2), rim, (0.5, 0.62, 1.0))):
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = e
        ld.color = c
        ld.size = 2.5
        o = bpy.data.objects.new(f"LIGHT_Studio{name}", ld)
        sc.collection.objects.link(o)
        o.location = loc
        o.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def light(name, kind, loc, target, energy, color=(1, 1, 1), size=0.2, spot=None):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    ld.color = color
    if kind == "AREA":
        ld.size = size
    else:
        ld.shadow_soft_size = size
    if spot:
        ld.spot_size = deg(spot)
        ld.spot_blend = 0.4
    o = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def bedroom(kid=True):
    P.append_collection("SET_bedroom.blend", "SET_bedroom")
    P.set_world_from("SET_bedroom.blend", "WORLD_Night")
    if kid:
        P.append_collection("CHR_kid.blend", "CHR_kid")


def _fcurves(idb):
    act = idb.animation_data.action
    try:
        return list(act.fcurves)
    except AttributeError:  # layered actions (Blender 4.4+/5.x)
        out = []
        for layer in act.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    out += list(bag.fcurves)
        return out


def key(obj, prop, frames_vals, interp="BEZIER", index=-1):
    for f, v in frames_vals:
        if prop.startswith('["'):
            obj[prop[2:-2]] = v
        else:
            setattr(obj, prop, v)
        obj.keyframe_insert(prop, frame=f, index=index)
    if interp != "BEZIER":
        for fc in _fcurves(obj):
            if fc.data_path == prop:
                for kp in fc.keyframe_points:
                    kp.interpolation = interp


def key_pose(rig_name, frame):
    rig = bpy.data.objects[rig_name]
    for pb in rig.pose.bones:
        pb.keyframe_insert("rotation_quaternion", frame=frame)
        pb.keyframe_insert("location", frame=frame)


def camera(sc, sid, n, start, end, tgt_start, tgt_end, lens=(35, 35), ortho=None, clip=0.01, mids=()):
    """mids: [(frame, cam_loc, target_loc), ...] kunci tambahan (busur / jalur)."""
    cd = bpy.data.cameras.new(f"CAM_{sid}")
    cam = bpy.data.objects.new(f"CAM_{sid}", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    tgt = bpy.data.objects.new(f"CAM_{sid}_Target", None)
    sc.collection.objects.link(tgt)
    tgt.empty_display_size = 0.05
    tr = cam.constraints.new("TRACK_TO")
    tr.target = tgt
    tr.track_axis = "TRACK_NEGATIVE_Z"
    tr.up_axis = "UP_Y"
    cd.clip_start = clip
    cd.clip_end = 200
    cd.sensor_fit = "VERTICAL"
    cd.sensor_height = 36
    if ortho:
        cd.type = "ORTHO"
        for f, v in ((1, ortho[0]), (n, ortho[1])):
            cd.ortho_scale = v
            cd.keyframe_insert("ortho_scale", frame=f)
    else:
        for f, v in ((1, lens[0]), (n, lens[1])):
            cd.lens = v
            cd.keyframe_insert("lens", frame=f)
    for f, loc, t in [(1, start, tgt_start)] + list(mids) + [(n, end, tgt_end)]:
        cam.location = Vector(loc)
        cam.keyframe_insert("location", frame=f)
        tgt.location = Vector(t)
        tgt.keyframe_insert("location", frame=f)
    return cam


def _all_anim_ids():
    for coll in (bpy.data.objects, bpy.data.cameras, bpy.data.lights, bpy.data.materials, bpy.data.node_groups,
                 bpy.data.shape_keys, bpy.data.worlds, bpy.data.meshes, bpy.data.scenes, bpy.data.curves):
        for idb in coll:
            yield idb
            nt = getattr(idb, "node_tree", None)
            if nt is not None:
                yield nt


def retime(k):
    seen = set()
    for idb in _all_anim_ids():
        ad = getattr(idb, "animation_data", None)
        if not ad or not ad.action or ad.action.name in seen:
            continue
        seen.add(ad.action.name)
        for fc in _fcurves(idb):
            for kp in fc.keyframe_points:
                for attr in ("co", "handle_left", "handle_right"):
                    v = getattr(kp, attr)
                    v.x = 1 + (v.x - 1) * k


def finish(sc, sid):
    n30 = N30[sid]
    k = FPS / AUTHOR_FPS
    retime(k)
    sc.frame_start, sc.frame_end = 1, int(round(n30 * k))
    sc.render.fps = FPS
    s = SHOTS[sid]
    sc["shot_id"] = sid
    sc["timeline_range_30fps"] = f"{s['start_frame']}-{s['end_frame']}"
    sc["vo_cut_s"] = str(s.get("vo_cut_s"))
    sc["fps_note"] = f"authored at {AUTHOR_FPS} fps units, keyframes scaled x{int(k)} to {FPS} fps"
    sc["narration"] = s["narration"]
    bk_look.apply_look(sc, sc.get("mood", "night"))
    out = PROJECT / "scenes" / f"shot_{sid}.blend"
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
    print("SAVED", out, sc.frame_end, "frames")


# ---------------------------------------------------------------- elemen set
def open_door_and_hall(angle=70):
    """Shot-scoped: lubang pintu di salinan dinding kiri, daun pintu terbuka ke dalam, lorong berlampu hangat."""
    sc = bpy.context.scene
    wall = bpy.data.objects["SET_Wall_Left"]
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-1.8, 0.9, 1.0))
    cut = bpy.context.active_object
    cut.name = "CUT_Doorway"
    cut.scale = (0.4, 0.86, 2.0)
    cut.hide_render = True
    cut.display_type = "WIRE"
    b = wall.modifiers.new("Doorway", "BOOLEAN")
    b.operation = "DIFFERENCE"
    b.object = cut
    b.solver = "EXACT"
    hinge = bpy.data.objects.new("DOOR_Hinge", None)
    sc.collection.objects.link(hinge)
    hinge.location = (-1.73, 1.33, 0)
    for nm in ("SET_Door", "SET_DoorKnob"):
        o = bpy.data.objects[nm]
        P.bpy.context.view_layer.update()
        mw = o.matrix_world.copy()
        o.parent = hinge
        o.matrix_world = mw
    hinge.rotation_euler = (0, 0, deg(angle))
    # lorong
    mats = {}
    for nm, col in (("HALL_Floor", (0.32, 0.24, 0.17)), ("HALL_Wall", (0.62, 0.55, 0.44))):
        m = bpy.data.materials.new(nm)
        m.use_nodes = True
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*col, 1)
        m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.8
        mats[nm] = m
    for nm, loc, sc_, mat in (("HALL_Floor", (-2.8, 0.9, -0.01), (2.0, 2.6, 0.02), "HALL_Floor"),
                              ("HALL_Back", (-3.8, 0.9, 1.35), (0.05, 2.6, 2.7), "HALL_Wall"),
                              ("HALL_SideA", (-2.8, -0.4, 1.35), (2.0, 0.05, 2.7), "HALL_Wall"),
                              ("HALL_SideB", (-2.8, 2.2, 1.35), (2.0, 0.05, 2.7), "HALL_Wall"),
                              ("HALL_Ceil", (-2.8, 0.9, 2.72), (2.0, 2.6, 0.04), "HALL_Wall")):
        bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
        o = bpy.context.active_object
        o.name = nm
        o.scale = sc_
        o.data.materials.append(mats[mat])
    return light("LIGHT_Hall", "AREA", (-3.1, 0.9, 2.55), (-3.1, 0.9, 0), 140, (1.0, 0.72, 0.42), size=0.8)


def cat(loc=(0, 0, 0), rot_z=0.0, scale=1.0, **props):
    P.append_collection("CHR_cat.blend", "CHR_cat")
    r = bpy.data.objects["CAT_Root"]
    r.location = loc
    r.rotation_euler = (0, 0, deg(rot_z))
    r.scale = (scale,) * 3
    for k_, v in props.items():
        r[k_] = v
    return r


NAPE_DIR = Vector((-0.86, 0.3, -0.42))  # ruang rest anak: kanan(-X), sedikit ke belakang, bawah


def nape_frame():
    """'Tengkuk' versi CHR_kid: kepala stilistik ini rambutnya menutupi seluruh belakang kepala dan kerah menutupi leher,
    jadi tambalan bulu ditaruh di kulit kepala yang terlihat: belakang telinga kanan, di atas leher.
    -> (titik kulit, normal, arah turun, arah samping) dari pose saat ini."""
    rig = bpy.data.objects["KID_Rig"]
    bpy.context.view_layer.update()
    pb = rig.pose.bones["head"]
    rest_to_pose = (rig.matrix_world @ pb.matrix) @ (rig.matrix_world @ pb.bone.matrix_local).inverted()
    hb, ht = P.bone_world("head", "head"), P.bone_world("head", "tail")
    axis = (ht - hb).normalized()
    hc = hb + axis * 0.13
    d = (rest_to_pose.to_3x3() @ (bpy.data.objects["KID_Root"].matrix_world.to_3x3() @ NAPE_DIR)).normalized()
    hit = P.surface_hit(hc + d * 0.4, -d)
    if hit:
        print("NAPE hit", hit[2].name)
    p, nrm = (hit[0], hit[1]) if hit else (hc + d * 0.13, d)
    down = -axis
    side = nrm.cross(down).normalized()
    return p, nrm, down, side


def hair_nape(stand_keys=None, stagger=1.0, show_arm=False):
    P.append_collection("FX_hair_strands.blend", "FX_hair_strands")
    for o in bpy.data.objects:
        if o.name.startswith("HAIR_Arm") and not show_arm:
            o.hide_render = True
    p, nrm, down, side = nape_frame()
    r = P.attach_patch("HAIR_Nape_Root", p, nrm, down, "neck", scale=0.6)
    r["stagger"] = stagger
    if stand_keys:
        key(r, '["stand"]', stand_keys)
        key(r, '["bumps"]', stand_keys)
    return r, (p, nrm, down, side)


def hair_arm(stand_keys, side="L"):
    a, b = P.bone_world(f"forearm.{side}", "head"), P.bone_world(f"forearm.{side}", "tail")
    mid = a.lerp(b, 0.45)
    hit = P.surface_hit(mid + Vector((0, 0, 0.25)), Vector((0, 0, -1)))
    p, nrm = (hit[0], hit[1]) if hit else (mid + Vector((0, 0, 0.03)), Vector((0, 0, 1)))
    along = (b - a).normalized()
    r = P.attach_patch("HAIR_Arm_Root", p, nrm, along, f"forearm.{side}", scale=0.5)
    for o in bpy.data.objects:
        if o.name.startswith("HAIR_Arm"):
            o.hide_render = False
    key(r, '["stand"]', stand_keys)
    key(r, '["bumps"]', stand_keys)
    r["stagger"] = 0.6
    return r, p


def head_turn(total_deg):
    P.twist_bone("neck", total_deg * 0.35)
    P.twist_bone("head", total_deg * 0.65)


def kid_sitting_scene(mood="night"):
    sc = fresh(mood)
    bedroom()
    P.place_kid_sitting()
    return sc


# ---------------------------------------------------------------- shot
def S01(sid, n):
    sc = kid_sitting_scene()
    sc["exposure_offset"] = -1.2  # makro dekat jendela: kulit jangan putih terbakar
    r, (p, nrm, down, side) = hair_nape([(1, 0.0), (8, 0.0), (n - 10, 1.0)])
    if side.x > 0:
        side = -side  # kamera di sisi -X, cahaya bulan dari jendela +X jadi rim di belakang bulu
    light("LIGHT_S01_Rim", "AREA", p - side * 0.3 + nrm * 0.06, p, 4, (0.55, 0.7, 1.0), size=0.12)
    cam_p = p + side * 0.075 + nrm * 0.013 + down * -0.004
    camera(sc, sid, n, cam_p, cam_p, p + nrm * 0.006, p + nrm * 0.006, (62, 62), clip=0.002)
    finish(sc, sid)


def S02(sid, n):
    sc = kid_sitting_scene()
    hall = open_door_and_hall()
    hall.data.energy = 35  # lorong redup; kucing hanya terlihat sebagai siluet dari cahaya belakang
    light("LIGHT_S02_Back", "AREA", (-3.6, 0.9, 0.5), (-2.3, 0.9, 0.3), 120, (1.0, 0.7, 0.4), size=0.9)
    cat((-2.3, 0.9, 0.0), 0, 1.0, puff=0.0)
    for o in bpy.data.collections["CHR_cat"].all_objects:  # shot-scoped: siluet samar (salinan material, aset utuh)
        if o.type in ("MESH", "CURVE") and o.data.materials:
            o.data = o.data.copy()
            m = o.data.materials[0].copy()
            m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.02, 0.018, 0.016, 1)
            m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.0
            o.data.materials[0] = m
    head_turn(-65)
    kid = bpy.data.objects["KID_Root"]
    kid["eye_look_x"] = -0.4
    kid["brow_worry"] = 0.5
    door = Vector((-1.8, 0.9, 0.55))
    camera(sc, sid, n, (0.97, 0.6, 1.13), (0.84, 0.63, 1.09), door, door + Vector((0, 0, -0.05)), (30, 34))
    finish(sc, sid)


def S03(sid, n):
    sc = kid_sitting_scene()
    P.pose_scared_hands()
    kid = bpy.data.objects["KID_Root"]
    key(kid, '["mouth_open"]', [(1, 0.2), (6, 0.9)])
    key(kid, '["brow_worry"]', [(1, 0.6), (5, 1.0)])
    kid["eyes_open"] = 1.0
    h = P.bone_world("head", "head") + Vector((0, 0, 0.12))
    camera(sc, sid, n, h + Vector((0, -0.85, 0.02)), h + Vector((0, -0.5, 0.0)), h + Vector((0, 0, -0.06)), h + Vector((0, 0, -0.04)), (40, 45))
    finish(sc, sid)


def S04(sid, n):
    sc = kid_sitting_scene()
    open_door_and_hall()
    P.pose_scared_hands()
    kid = bpy.data.objects["KID_Root"]
    kid["mouth_open"] = 0.9
    kid["brow_worry"] = 1.0
    r, (p, nrm, down, side) = hair_nape([(1, 1.0)])
    c = P.bone_world("neck", "tail") + Vector((0, 0, 0.05))
    R, z = 0.5, 0.04
    mids = []
    a0, a1 = deg(-90), deg(-222)  # depan (-Y) -> sisi pintu (-X) -> belakang 3/4
    for i in range(1, 6):
        t = i / 6
        a = a0 + (a1 - a0) * t
        mids.append((int(1 + (n - 1) * t), c + Vector((R * math.cos(a), R * math.sin(a), z)), c.lerp(p, t)))
    camera(sc, sid, n, c + Vector((R * math.cos(a0), R * math.sin(a0), z)), c + Vector((R * math.cos(a1), R * math.sin(a1), z)),
           c + Vector((0, 0, 0.08)), p + nrm * 0.01, (45, 55), mids=mids)
    finish(sc, sid)


def skin_studio(variant="skin"):
    sc = fresh("studio", bloom=True)
    studio_world(sc)
    P.append_collection(f"ASSET_{variant}_section.blend", f"ASSET_{variant}_section")
    return sc


def S05(sid, n):
    sc = skin_studio()
    root = bpy.data.objects["SKIN_Root"]
    root["goose"] = 0.0
    camera(sc, sid, n, (0.05, -0.15, 1.35), (0.05, -1.9, -0.42), (0.0, 0.25, 0.0), (0.0, 0.0, -0.42), (35, 35),
           mids=[(int(n * 0.45), (0.05, -1.0, 0.55), (0.0, 0.1, -0.1))])
    finish(sc, sid)


def S06(sid, n):
    sc = skin_studio()
    root = bpy.data.objects["SKIN_Root"]
    key(root, '["goose"]', [(1, 0.0), (8, 0.0), (n - 6, 1.0)])
    key(root, '["nerve_glow"]', [(1, 0.0), (5, 0.8), (n, 0.5)])
    c = Vector((0.1, 0.0, -0.35))
    camera(sc, sid, n, c + Vector((0, -4, 0)), c + Vector((0, -4, 0)), c, c, ortho=(1.9, 1.9))
    finish(sc, sid)


def S07(sid, n):
    sc = skin_studio()
    root = bpy.data.objects["SKIN_Root"]
    key(root, '["goose"]', [(1, 0.0), (4, 0.0), (n - 4, 1.0)])
    camera(sc, sid, n, (-1.3, -0.55, 0.26), (-0.6, -0.55, 0.26), (-0.55, 0.9, -0.02), (0.15, 0.9, -0.02), (30, 30))
    finish(sc, sid)


def xray_studio():
    sc = fresh("studio", bloom=True)
    studio_world(sc, key=300, rim=500)
    P.append_collection("CHR_kid.blend", "CHR_kid")
    P.append_xray_kid()
    P.append_brain_to_head(cutaway=1.0)
    P.append_collection("FX_nerve_signal.blend", "FX_nerve_signal")
    F.attach_signal_to_kid()
    return sc, bpy.data.objects["SIG_Root"]


def S08(sid, n):
    sc, sig = xray_studio()
    key(sig, '["from_skin"]', [(1, 0.02), (n - 8, 1.0)])
    sig["path_glow"] = 1.0
    camera(sc, sid, n, (-0.62, 0.12, 0.8), (-0.62, 0.04, 1.06), (-0.02, 0.07, 0.83), (0.0, 0.0, 0.97), (40, 40))
    finish(sc, sid)


def S09(sid, n):
    sc, sig = xray_studio()
    sig["from_skin"] = 1.0
    sig["path_glow"] = 0.35
    key(sig, '["alarm"]', [(1, 0.0), (10, 1.0)])
    wk = []
    for start in range(6, n, 24):
        wk += [(start, 0.0), (start + 22, 1.0)]
    key(sig, '["alarm_wave"]', wk, interp="LINEAR")
    a = Vector((-0.004, -0.004, 0.985))
    camera(sc, sid, n, a + Vector((-0.34, -0.02, 0.02)), a + Vector((-0.30, -0.02, 0.02)), a, a, (50, 50))
    finish(sc, sid)


def S10(sid, n):
    sc, sig = xray_studio()
    sig["from_brain"] = 1.0
    sig["path_glow"] = 0.5
    sig["alarm"] = 0.7
    key(sig, '["pulse_on"]', [(1, 1.0)])
    key(sig, '["pulse_pos"]', [(1, 0.0), (n - 12, 1.0)])
    key(sig, '["arrive"]', [(1, 0.0), (n - 12, 0.0), (n, 1.0)])
    camera(sc, sid, n, (-0.36, -0.12, 1.22), (-0.33, 0.06, 1.04), (0.0, 0.02, 0.95), (-0.02, 0.085, 0.86), (45, 50))
    finish(sc, sid)


def S11(sid, n):
    sc = kid_sitting_scene()
    open_door_and_hall()
    c = cat((-2.05, 0.9, 0.0), 0, 1.0, puff=0.0)
    key(c, '["puff"]', [(1, 0.0), (7, 1.0)])
    key(c, "location", [(1, Vector((-2.05, 0.9, 0.0))), (4, Vector((-2.05, 0.9, 0.09))), (9, Vector((-2.05, 0.9, 0.0)))])
    bpy.data.objects["SET_Root"]["moon"] = 1.0
    camera(sc, sid, n, (-0.95, 0.3, 0.3), (-0.95, 0.3, 0.3), (-2.05, 0.95, 0.27), (-2.05, 0.95, 0.27), (35, 35))
    finish(sc, sid)


def S12(sid, n):
    sc = kid_sitting_scene()
    open_door_and_hall()
    cat((-1.4, 0.2, 0.0), 15, 1.0, puff=1.0)
    st = bpy.data.objects["SET_Root"]
    st["lamp_on"] = 1.0
    st["moon"] = 0.4
    # lampu meja dekat bantal = sumber bayangan besar kucing di dinding kiri
    light("LIGHT_S12_LampKey", "POINT", (-0.85, 0.45, 0.22), (-1.4, 0.2, 0.3), 22, (1.0, 0.78, 0.5), size=0.03)
    camera(sc, sid, n, (-0.45, -0.75, 0.1), (-0.45, -0.75, 0.6), (-1.45, 0.05, 0.3), (-1.7, -0.15, 0.85), (22, 22))
    finish(sc, sid)


def S13(sid, n):
    sc = skin_studio("fur")
    root = bpy.data.objects["FUR_Root"]
    root["air"] = 1.0
    key(root, '["goose"]', [(1, 0.0), (6, 0.0), (n - 8, 1.0)])
    camera(sc, sid, n, (-0.9, -3.3, 0.35), (0.6, -3.3, 0.35), (-0.9, 0.0, 0.25), (0.6, 0.0, 0.25), (48, 48))
    finish(sc, sid)


def lap_point():
    tl = P.bone_world("thigh.L", "head").lerp(P.bone_world("thigh.L", "tail"), 0.75)
    tr = P.bone_world("thigh.R", "head").lerp(P.bone_world("thigh.R", "tail"), 0.75)
    return (tl + tr) / 2 + Vector((0, 0, 0.05))


def S14(sid, n):
    sc = kid_sitting_scene()
    lap = lap_point() + Vector((0, -0.12, 0))  # di atas lutut, menjauhi kepala dari pandangan atas
    cat(lap + Vector((0, 0, -0.02)), 0, 0.8, loaf=1.0, puff=0.0, blink=0.5)
    P.pose_hug_lap(lap + Vector((0, 0, 0.08)))
    bpy.data.objects["SET_Root"]["lamp_on"] = 1.0
    c = lap + Vector((0, -0.1, 0))
    camera(sc, sid, n, c + Vector((0, 0.001, 1.6)), c + Vector((0, 0.001, 1.6)), c, c, ortho=(0.62, 0.62))
    finish(sc, sid)


def S15(sid, n):
    sc = fresh("night")
    bedroom()
    P.append_collection("FX_ancestor_shadow.blend", "FX_ancestor_shadow")
    F.attach_ancestor_shadow()  # sebelum pose: cangkang ikut tulang
    P.place_kid_sitting()
    st = bpy.data.objects["SET_Root"]
    st["moon"] = 0.35
    lamp = light("LIGHT_S15_Lamp", "SPOT", (0.6, -0.95, 0.85), (0.6, 1.6, 1.15), 260, (1.0, 0.82, 0.6), size=0.03, spot=65)
    others = [o for o in bpy.data.collections["SET_bedroom"].all_objects if o.type == "MESH" and o.name != "SET_Wall_Back"]
    F.split_light_for_ancestor_shadow(lamp.name, [bpy.data.objects["SET_Wall_Back"]], extra_kid_receivers=others)
    anc = bpy.data.objects["ANC_Root"]
    key(anc, '["furry"]', [(1, 0.0), (int(n * 0.45), 1.0), (int(n * 0.65), 1.0), (n, 0.0)])
    anc["spike"] = 1.5
    camera(sc, sid, n, (1.5, 0.8, 1.2), (1.3, 0.6, 1.2), (0.45, 1.6, 1.2), (0.6, 1.6, 1.2), (26, 26))
    finish(sc, sid)


def earphones():
    P.append_collection("PROP_earphone.blend", "PROP_earphone")
    root = bpy.data.objects["KID_Root"]
    ears = [o for o in bpy.data.objects if o.name.startswith("KID_") and "Ear" in o.name and o.type == "MESH"]
    bpy.context.view_layer.update()
    hc = P.bone_world("head", "head")
    for side in ("L", "R"):
        sg = 1 if side == "L" else -1
        cands = [o for o in ears if (o.matrix_world.translation.x - root.location.x) * sg > 0]
        if cands:
            e = cands[0]
            pts = [e.matrix_world @ Vector(c) for c in e.bound_box]
            ctr = sum(pts, Vector()) / 8
        else:
            ctr = hc + Vector((0.12 * sg, 0, 0.1))
        att = bpy.data.objects[f"EAR_Attach_{side}"]
        att.matrix_world = Matrix.Translation(ctr + Vector((0.012 * sg, 0, 0)))
        P.bone_parent(att, "head")
    sp = bpy.data.objects["EAR_Split"]
    sp.matrix_world = Matrix.Translation(hc + Vector((0, -0.08, -0.17)))
    P.bone_parent(sp, "spine")
    bpy.data.objects["EAR_Root"]["led"] = 1.0


def roll_sleeve(side="L"):
    """Shot-scoped: lengan piyama bawah 'digulung' -> mesh lengan bawah memakai material kulit (salinan data, aset utuh)."""
    skin = next((m for m in bpy.data.materials if m.name.startswith("MAT_Kid_Skin") and "Face" not in m.name), None)
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith("KID_") and "Forearm" in o.name and o.name.endswith(side):
            o.data = o.data.copy()
            o.data.materials.clear()
            o.data.materials.append(skin)
            print("ROLL", o.name)


def S16(sid, n):
    sc = kid_sitting_scene()
    head_turn(55)
    earphones()
    P.append_collection("FX_hair_strands.blend", "FX_hair_strands")
    for o in bpy.data.objects:
        if o.name.startswith("HAIR_Nape"):
            o.hide_render = True
    roll_sleeve("L")
    r, p = hair_arm([(1, 0.0), (int(n * 0.45), 0.0), (n - 6, 1.0)])
    for nm, s in (("SET_Curtain_L", 1), ("SET_Curtain_R", -1)):
        o = bpy.data.objects[nm]
        base = o.rotation_euler.copy()
        kk = []
        for f in range(1, n + 1, 15):
            e = base.copy()
            e.z += deg(6) * s * math.sin(f * 0.35)
            kk.append((f, e))
        for f, e in kk:
            o.rotation_euler = e
            o.keyframe_insert("rotation_euler", frame=f)
    bpy.data.objects["SET_Root"]["moon"] = 1.2
    camera(sc, sid, n, (1.4, 0.45, 2.0), p + Vector((0.2, -0.2, 0.16)), (0.85, 0.8, 0.95), p, (32, 48))
    finish(sc, sid)


def S17(sid, n):
    sc = kid_sitting_scene()
    lap = lap_point()
    cat(lap + Vector((0, 0, -0.02)), 0, 0.8, loaf=1.0, puff=0.0, blink=0.6)
    P.pose_hug_lap(lap + Vector((0, 0, 0.08)))
    r, (p, nrm, down, side) = hair_nape([(1, 1.0), (int(n * 0.3), 0.0)])
    if side.x > 0:
        side = -side
    cam0 = p + side * 0.075 + nrm * 0.013 + down * -0.004
    bpy.data.objects["SET_Root"]["lamp_on"] = 1.0
    # sama dengan S01 supaya loop nyambung; lampu tepi redup keluar saat kamera mundur
    rim = light("LIGHT_S17_Rim", "AREA", p - side * 0.3 + nrm * 0.06, p, 4, (0.55, 0.7, 1.0), size=0.12)
    key(rim.data, "energy", [(1, 4.0), (int(n * 0.35), 4.0), (int(n * 0.6), 0.0)])
    camera(sc, sid, n, cam0, (-0.25, 0.2, 1.0), p + nrm * 0.006, (0.6, 0.85, 0.82), (62, 35), clip=0.002,
           mids=[(int(n * 0.3), p + side * 0.08 + nrm * 0.12, p + nrm * 0.01),
                 (int(n * 0.6), p + nrm * 0.5 + Vector((0, -0.15, 0.05)), (0.6, 0.95, 0.9))])
    finish(sc, sid)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ids = argv or list(SHOTS)
    for sid in ids:
        s = SHOTS[sid]
        N30[sid] = s["end_frame"] - s["start_frame"] + 1
        globals()[sid](sid, N30[sid])
