"""Phase 7 (cinematography): build one self-contained Blender scene per shot -> scenes/shot_SXX.blend.
Each scene APPENDS only what it needs (sources untouched), adds shot-scoped lighting fixes, poses/animates the
characters, keys the FX controls and animates CAM_SXX (+ CAM_SXX_Target, Track-To). No text/overlays.
Timing = shot_plan.json (VO-locked, 30-fps frame units). Authored in 30-fps units, then every key is scaled x2 to 60 fps.
Usage: blender -b -P scripts/build_shot_scenes.py -- [S01 S02 ...]   (no ids = all shots)
"""
import json
import math
import re
import sys
import pathlib

import bpy
from mathutils import Vector

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import kw_look  # noqa: E402
import kw_pose as P  # noqa: E402
import fx_purkinje  # noqa: E402

PROJECT = P.PROJECT
FPS = kw_look.FPS
AUTHOR_FPS = kw_look.CONFIG["authoring_base_fps"]
PLAN = json.loads((PROJECT / "shot_plan.json").read_text(encoding="utf-8-sig"))
SHOTS = {s["id"]: s for s in PLAN["shots"]}
deg = math.radians
ob = P.ob
W = P.W
NOTES = {}


# ------------------------------------------------------------------ scene helpers
def fresh(mood):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    kw_look.apply_look(sc, mood)
    return sc


def append_set(blend, coll, world=True):
    """Append collection + its world in ONE load so driver targets (CTRL objects) stay shared."""
    with bpy.data.libraries.load(str(P.ASSETS / blend), link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c == coll]
        if world:
            dst.worlds = list(src.worlds)[:1]
    bpy.context.scene.collection.children.link(dst.collections[0])
    if world and dst.worlds:
        bpy.context.scene.world = dst.worlds[0]
    return dst.collections[0]


def kid(name_pre="KID"):
    P.append_collection("CHR_kid_kelong.blend", "CHR_kid")
    return P.Poser("KID")


def ball():
    P.append_collection(P.BALL, "BALL")
    return ob("BALL_Root")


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


def constant_at(idb, frame):
    """Make the segment that STARTS at `frame` a hard jump (used for invisible / match cuts inside a shot)."""
    for fc in fcurves(idb):
        for kp in fc.keyframe_points:
            if abs(kp.co.x - frame) < 0.01:
                kp.interpolation = "CONSTANT"


def camera(sc, sid, keys, lens_keys=None, dof=None, clip=0.01):
    """keys: [(frame, cam_loc, target_loc), ...]; lens_keys: [(frame, mm)]; dof: (focus_object_name, fstop)."""
    cd = bpy.data.cameras.new(f"CAM_{sid}"); cd.sensor_fit = "VERTICAL"; cd.sensor_height = 24
    cam = bpy.data.objects.new(f"CAM_{sid}", cd); sc.collection.objects.link(cam); sc.camera = cam
    tgt = bpy.data.objects.new(f"CAM_{sid}_Target", None); sc.collection.objects.link(tgt); tgt.empty_display_size = 0.05
    tr = cam.constraints.new("TRACK_TO"); tr.target = tgt; tr.track_axis = "TRACK_NEGATIVE_Z"; tr.up_axis = "UP_Y"
    cd.clip_start = clip; cd.clip_end = 600
    for f, loc, t in keys:
        cam.location = Vector(loc); cam.keyframe_insert("location", frame=f)
        tgt.location = Vector(t); tgt.keyframe_insert("location", frame=f)
    for f, mm in (lens_keys or [(1, 35)]):
        cd.lens = mm; cd.keyframe_insert("lens", frame=f)
    if dof:
        cd.dof.use_dof = True; cd.dof.focus_object = ob(dof[0]) if isinstance(dof[0], str) else dof[0]; cd.dof.aperture_fstop = dof[1]
    return cam, tgt


def yaw_to(src, dst):
    d = Vector(dst) - Vector(src)
    return math.degrees(math.atan2(d.x, -d.y))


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


def drive_from(target, path, src, src_prop, expr):
    fc = target.driver_add(path); d = fc.driver; d.type = "SCRIPTED"
    v = d.variables.new(); v.name = "var"; v.type = "SINGLE_PROP"; v.targets[0].id = src; v.targets[0].data_path = f'["{src_prop}"]'
    d.expression = expr
    return fc


# ------------------------------------------------------------------ sets
def gang(dusk_keys):
    """SET_gang_senja + Phase-7 shot lighting fix (Phase 2/4 notes): the set sun grazes at ~6 deg -> flat, pinkish.
    A shot-scoped key sun at ~16 deg from the end of the gang gives shape + long shadows; a cool sky fill keeps faces
    readable; the parent doorway glow is toned down. All driven by CTRL_Dusk (assets untouched)."""
    append_set("SET_gang_senja.blend", "SET_gang_senja")
    c = ob("CTRL_Dusk")
    key(c, '["dusk"]', dusk_keys)
    k = light("SHOT_KeySun", "SUN", (0, 0, 10), (0.25, -1.0, 10 - 0.29), 3.0, (1.0, 0.62, 0.36), size=deg(3))
    k.data.angle = deg(3)
    drive_from(k.data, "energy", c, "dusk", "max(0.0, 3.2*(1-var)**1.4)")
    f = light("SHOT_SkyFill", "SUN", (0, 0, 10), (-0.3, 0.6, 10 - 1.0), 0.4, (0.55, 0.65, 1.0))
    f.data.angle = deg(30)
    drive_from(f.data, "energy", c, "dusk", "0.25 + 0.35*var")
    m = bpy.data.materials.get("MAT_Doorway_Warm")
    if m:
        m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.4
    dg = ob("HOUSE_L0_DoorGlow"); dg.data.energy = 6
    return c


def kebun(time_keys):
    append_set("SET_kebun_kuburan.blend", "SET_kebun_kuburan")
    c = ob("CTRL_TimeOfDay")
    key(c, '["time"]', time_keys)
    return c


def ground_kebun(x, y):
    """Terrain-only height (Phase 7 fix: ANCHOR_KidSit / ANCHOR_KidHide z in SET_kebun_kuburan were ray-cast onto the
    banana leaves in Phase 2 -> kid floated on the leaves). Shot-scoped correction; master asset untouched."""
    terrain = ob("ENV_Terrain"); dg = bpy.context.evaluated_depsgraph_get(); te = terrain.evaluated_get(dg)
    mw = terrain.matrix_world; inv = mw.inverted()
    hit, loc, *_ = te.ray_cast(inv @ Vector((x, y, 80)), (inv.to_3x3() @ Vector((0, 0, -1))).normalized())
    return (mw @ loc).z if hit else 0.0


def anchor_on_ground(name):
    p = W(name); p.z = ground_kebun(p.x, p.y)
    return p


def moonlight_kebun(energy=0.35):
    m = light("SHOT_Moon", "SUN", (0, 0, 10), (0.4, 0.8, 10 - 0.9), energy, (0.5, 0.62, 1.0))
    m.data.angle = deg(4)
    return m


def place_fx_shadow(loc, presence_keys, caster=False, cast_light=0.0):
    P.append_collection("FX_kelong_shadow.blend", "FX_kelong_shadow")
    r = ob("FX_KelongShadow_Root"); r.location = Vector(loc)
    c = ob("CTRL_KelongShadow"); c["caster_only"] = 1 if caster else 0; c["cast_light"] = cast_light
    key(c, '["presence"]', presence_keys)
    return r, c


def senter_light(rig, name="SHOT_Senter", energy=350, spot=32, target=None):
    """Flashlight beam parented to the hand bone (keeps following the arm)."""
    tail = P.bone_tail(rig, "hand.R")
    tgt = Vector(target) if target is not None else tail + Vector((0, -2, -1))
    tail = tail + (tgt - tail).normalized() * 0.35          # in front of the senter lens (its own mesh would shadow it)
    lo = light(name, "SPOT", tail, tgt, energy, (1.0, 0.93, 0.8), size=0.03, spot=spot)
    bpy.context.view_layer.update()          # matrix_world must be evaluated BEFORE re-parenting to the bone
    P.attach_to_bone(lo, rig, "hand.R", lo.matrix_world.copy())
    return lo


def hold(obj_name, rig, bone, offset=(0, 0, 0), rot=None):
    o = ob(obj_name)
    t = P.bone_tail(rig, bone)
    m = o.matrix_world.copy(); m.translation = t + Vector(offset)
    if rot is not None:
        from mathutils import Euler
        m = Euler(rot).to_matrix().to_4x4(); m.translation = t + Vector(offset)
    P.attach_to_bone(o, rig, bone, m)
    return o


def bake_follow(obj, rig, bone, f0, f1, offset=(0, 0, 0)):
    """Key obj.location to follow a bone tail (props carried in a hand) - deterministic, no constraints."""
    sc = bpy.context.scene
    for f in range(f0, f1 + 1, 2):
        sc.frame_set(f)
        obj.location = P.bone_tail(rig, bone) + Vector(offset)
        obj.keyframe_insert("location", frame=f)


# ------------------------------------------------------------------ retime / save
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
            e2 = re.sub(r"frame/(\d+(?:\.\d+)?)", lambda mm: f"frame/{float(mm.group(1)) * k:g}", e)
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


# ------------------------------------------------------------------ shots (n = shot length in 30-fps frames)
def S01(sid, n):
    sc = fresh("dusk"); gang([(1, 0.25), (n, 0.28)])
    k = kid(); b = ball()
    # ball rolls toward the lens from frame 1 (action immediately), stops right in front of the camera
    p0, p1 = Vector((0.35, 6.5, 0.11)), Vector((0.1, 0.25, 0.11))
    key(b, "location", [(1, p0), (58, p1)])
    key(b, "rotation_euler", [(1, (0, 0, 0)), (58, ((p0 - p1).length / 0.11, 0, 0))])
    for fc in fcurves(b):
        fc.keyframe_points[0].interpolation = "BEZIER"; fc.keyframe_points[0].easing = "EASE_OUT"
    P.run_cycle(k, ((0.3, 9.5, 0), (0.2, 1.0, 0)), 1, 66, step=5, amp=1.2, lean=0.22)
    k.place((0.2, 0.85, 0), 0); k.stand(look_down=0.45); k.key(74)
    camera(sc, sid, [(1, (0.05, -0.55, 0.2), (0.25, 8.0, 0.55)), (n, (0.0, -1.15, 0.24), (0.15, 1.2, 0.5))], [(1, 22)])
    finish(sc, sid, n, "Frame 1 sudah aksi: bola menggelinding ke lensa, anak berlari mengejar; kamera rendah mundur pelan.")


def S02(sid, n):
    sc = fresh("dusk"); gang([(1, 0.42), (n, 0.45)])
    k = kid(); kpos = (0.35, 4.3, 0)
    door = W("ANCHOR_ParentDoor")
    k.place(kpos, yaw_to(kpos, door)); k.stand(); k.key(1)
    P.append_collection(P.KT / "CHR_parent.blend", "CHR_parent")
    par = P.Poser("PAR"); ppos = door + Vector((0.35, 0, 0))
    par.place(ppos, yaw_to(ppos, kpos))
    for f, up in ((1, 0.2), (14, 1.0), (24, 0.6), (34, 1.0), (46, 0.6), (n, 0.9)):   # waving / calling gesture
        par.stand(); par.arm("R", (-0.35, -0.3, up), (-0.1, -0.4, 1.0)); par.key(f)
    ob("PAR_Root")["smile"] = 0.1
    head = W("ANCHOR_HeadCenter")
    back = (head - door).normalized(); back.z = 0; back.normalize()
    right = -Vector((back.y, -back.x, 0))
    cam_p = head + back * 0.42 + right * 0.22 + Vector((0, 0, -0.04))
    tgt = door + Vector((0.3, 0, 1.0))
    camera(sc, sid, [(1, cam_p, tgt), (n, cam_p, tgt)], [(1, 30)], dof=("PAR_Root", 2.2))
    ob(f"CAM_{sid}").data.dof.focus_distance = (cam_p - tgt).length
    ob(f"CAM_{sid}").data.dof.focus_object = None
    finish(sc, sid, n, "OTS bahu kiri anak; ibu melambai memanggil di pintu (glow pintu diturunkan 1.0 -> 0.4).")


def S03(sid, n):
    sc = fresh("dusk"); gang([(1, 0.55), (n, 0.58)])
    k = kid(); k.place((0.3, 20.5, 0), 0); k.stand(); k.key(1)
    kr = ob("KID_Root")
    key(kr, '["brow_worry"]', [(1, 0.15), (30, 0.95)]); key(kr, '["eyes_open"]', [(1, 0.8), (22, 1.0)])
    key(kr, '["mouth_open"]', [(1, 0.0), (30, 0.25)])
    place_fx_shadow(W("ANCHOR_BushEnd") + Vector((-1.3, 0.2, -0.8)), [(1, 0.35), (26, 0.85)])
    hd = W("ANCHOR_HeadCenter"); eye = W("ANCHOR_EyeL")
    light("SHOT_FaceFill", "AREA", hd + Vector((0.5, -1.1, 0.35)), hd, 6.0, (1.0, 0.78, 0.6), size=0.8)
    camera(sc, sid, [(1, hd + Vector((0.35, -0.8, 0.03)), hd + Vector((0.09, 0.17, 0.05))),
                     (n, eye + Vector((-0.02, -0.3, 0.0)), eye + Vector((-0.02, 0, 0)))], [(1, 28), (n, 45)], dof=("ANCHOR_EyeL", 2.8))
    cd = ob(f"CAM_{sid}").data
    for f, fs in ((1, 9.0), (26, 7.0), (n, 2.8)):
        cd.dof.aperture_fstop = fs; cd.dof.keyframe_insert("aperture_fstop", frame=f)
    finish(sc, sid, n, "Dolly push wajah->mata; siluet samar muncul pelan (presence 0->0.8) di samping semak ujung gang, blur DOF.")


def S04(sid, n):
    sc = fresh("dusk"); gang([(1, 0.4), (n, 0.4)])
    k = kid(); k.place((0.3, 6.5, 0.03), 0); k.stride(0, amp=1.2, lean=0.25); k.key(1)
    b = ball(); b.location = (0.33, 5.75, 0.62); key(b, "rotation_euler", [(1, (0.3, 0.2, 0)), (n, (0.5, 0.35, 0.1))])
    c = Vector((0.3, 6.3, 0.7)); keys = []
    for i, f in enumerate(range(1, n + 1, 6)):
        a = deg(-65 + 130 * (f - 1) / (n - 1))
        keys.append((f, c + Vector((2.3 * math.sin(a), -2.3 * math.cos(a), 0.3)), c))
    camera(sc, sid, keys, [(1, 35)])
    finish(sc, sid, n, "Waktu membeku: anak di tengah langkah, bola melayang; orbit kiri->kanan.")


def S05(sid, n):
    sc = fresh("dusk"); gang([(1, 0.3), (n, 0.45)])
    k = kid(); k.place((0.3, 6.0, 0), 160); k.stand(); k.key(1)
    bpy.data.collections["CHR_kid"].instance_offset = (0.3, 6.0, 0)
    for i, (x, y, yaw) in enumerate(((-0.5, 7.4, 20), (0.8, 8.6, -120))):     # two more children (collection instances)
        e = bpy.data.objects.new(f"KID_Extra_{i}", None); e.instance_type = "COLLECTION"
        e.instance_collection = bpy.data.collections["CHR_kid"]; sc.collection.objects.link(e)
        e.location = (x, y, 0); e.rotation_euler = (0, 0, deg(yaw - 160))
    r, c = place_fx_shadow((-0.2, 26.0, 0), [(1, 1.0)], caster=True, cast_light=1.0)
    key(r, "location", [(1, (-0.2, 27.0, 0)), (n, (-0.2, 15.5, 0))])
    camera(sc, sid, [(1, (3.5, 6.0, 5.5), (0.0, 9.0, 0.3)), (n, (7.0, -10.0, 22.0), (0.0, 30.0, 4.0))], [(1, 24), (n, 26)])
    finish(sc, sid, n, "Crane up dari atap ke kampung utuh; hanya BAYANGAN panjang (caster tak terlihat) yang melintas ke arah anak-anak. Anak tambahan = instance koleksi.")


def S06(sid, n):
    sc = fresh("dusk"); gang([(1, 0.55), (n, 0.6)])
    aren = ob("VEG_Aren_Hero")
    key(aren, "rotation_euler", [(f, (deg(0.8 * math.sin(f / 9)), deg(0.6 * math.sin(f / 13 + 1)), deg(15))) for f in range(1, n + 1, 8)])
    base = aren.location.copy()
    cam_p = base + Vector((1.7, -2.6, 0.35))
    camera(sc, sid, [(1, cam_p, base + Vector((0, 0, 1.6))), (n, cam_p, base + Vector((0.15, 0, 9.4)))], [(1, 22)])
    finish(sc, sid, n, "Low angle tilt-up batang -> pucuk kawung melawan langit senja; pohon bergoyang pelan.")


def S07(sid, n):
    sc = fresh("dusk"); gang([(1, 0.72), (n, 0.78)])
    P.append_collection("PROP_sandals.blend", "PROP_sandals")
    s = ob("PROP_sandals_Root"); s.location = W("ANCHOR_SandalsS07"); s.rotation_euler = (0, 0, deg(20))
    b = ball(); b.location = (0.95, 10.6, 0.11)
    camera(sc, sid, [(1, (-0.9, 6.7, 0.5), (-0.5, 10.0, 0.2)), (n, (0.5, 6.9, 0.45), (0.3, 8.5, 0.04))], [(1, 45)])
    finish(sc, sid, n, "Lateral truck: gang kosong, bola diam, sandal anak berakhir di tengah frame.")


def villagers(coll_needed=True):
    P.append_collection("CHR_villagers.blend", "CHR_villagers")
    P.append_collection("PROP_panci_tampah.blend", "PROP_panci_tampah")
    ob("SENTER_Beam").hide_render = True
    return [P.Poser(f"VIL{i}") for i in (1, 2, 3)]


def S08(sid, n):
    sc = fresh("night"); gang([(1, 0.97), (n, 1.0)])
    v1, v2, v3 = villagers()
    starts = {1: (0.4, 9.0, 0), 2: (-0.55, 8.3, 0), 3: (0.75, 7.6, 0)}
    for i, v in ((1, v1), (2, v2), (3, v3)):
        s0 = Vector(starts[i]); s1 = s0 + Vector((0.25 * (i - 2), 6.0, 0))
        f, ph = 1, i % 2
        while f <= n:
            t = (f - 1) / (n - 1)
            v.place(s0.lerp(s1, t) + Vector((0, 0, 0.02 * (ph % 2))), 180)
            v.stride(ph % 2, amp=0.55, lean=0.05, arms=0.4)
            if i == 1:
                v.arm("R", (-0.15, -0.8, -0.35), (-0.05, -1, -0.15), (0, -1, -0.3))      # senter forward-down
            if i == 2:
                v.arm("L", (0.2, -0.6, -0.5), (-0.2, -0.9, 0.1))                          # holds panci
                hit = (f // 4) % 2
                v.arm("R", (-0.2, -0.5, -0.4 if hit else 0.3), (0.3, -0.7, -0.6 if hit else 0.6))
            if i == 3:
                v.arm("L", (0.25, -0.5, -0.6), (-0.1, -0.9, 0.3))                         # holds tampah
                hit = ((f + 2) // 4) % 2
                v.arm("R", (-0.2, -0.6, -0.4 if hit else 0.25), (0.35, -0.7, -0.5 if hit else 0.5))
            v.key(f)
            f += 4; ph += 1
    sc.frame_set(1)
    hold("SENTER_Group", "VIL1_Rig", "hand.R")
    hold("PANCI_Group", "VIL2_Rig", "hand.L"); hold("PEMUKUL_Stick", "VIL2_Rig", "hand.R")
    hold("TAMPAH_Disc", "VIL3_Rig", "hand.L", rot=(deg(80), 0, 0))
    senter_light("VIL1_Rig", energy=900, target=P.bone_tail("VIL1_Rig", "hand.R") + Vector((0.1, 3.0, -1.4)))   # walking +Y
    c0 = Vector((0.2, 8.3, 0)); c1 = c0 + Vector((0, 6.0, 0))
    camera(sc, sid, [(1, c0 + Vector((0.9, -4.4, 2.3)), c0 + Vector((-0.2, 3.0, 0.8))),
                     (n, c1 + Vector((0.8, -4.2, 2.3)), c1 + Vector((-0.2, 3.5, 0.8)))], [(1, 26)])
    finish(sc, sid, n, "Follow rear 3/4: tiga warga berjalan malam, senter + panci + tampah ditabuh (tangan bergantian).")


def S09(sid, n):
    sc = fresh("morning"); kebun([(1, 1.0)])
    k = kid(); sit = anchor_on_ground("ANCHOR_KidSit"); cam0 = W("ANCHOR_Cam_S09")
    k.place(sit - Vector((0, 0, 0.5)), yaw_to(sit, cam0) - 25); k.sit_hug_knees(head_down=0.35); k.key(1)
    hd = W("ANCHOR_HeadCenter")
    camera(sc, sid, [(1, cam0, W("ANCHOR_Look_S09")), (n, hd + (cam0 - hd).normalized() * 2.4 + Vector((0, 0, 0.4)), hd)],
           [(1, 30), (n, 35)])
    finish(sc, sid, n, "Pagi berkabut, high-angle dolly push ke anak yang duduk diam di bawah pohon pisang; nisan di latar.")


def kid_sitting_kebun(head_down, extra_yaw=0.0, curl=0.0, cam_side=None):
    k = kid(); sit = anchor_on_ground("ANCHOR_KidSit")
    k.place(sit - Vector((0, 0, 0.5)), 0 + extra_yaw); k.sit_hug_knees(head_down=head_down, curl=curl)
    return k


def S10(sid, n):
    sc = fresh("morning"); kebun([(1, 1.0)])
    k = kid_sitting_kebun(0.85, extra_yaw=-150)
    kr = ob("KID_Root")
    k.key(1); k.key(36)
    k.sit_hug_knees(head_down=0.0); k.key(110); k.key(n)
    key(kr, '["eyes_open"]', [(1, 0.55), (90, 0.6), (115, 1.0)])
    key(kr, '["eye_look_y"]', [(1, -0.6), (95, -0.4), (115, 0.0)])
    sc.frame_set(n)
    hd = W("ANCHOR_HeadCenter"); fwd = ob("KID_Root").matrix_world.to_3x3() @ Vector((0, -1, 0))
    cam_p = hd + fwd * 0.75 + Vector((0, 0, 0.02))
    light("SHOT_FaceFill", "AREA", hd + fwd * 1.2 + Vector((0.4, 0, 0.5)), hd, 5.0, (1.0, 0.9, 0.78), size=1.0)
    camera(sc, sid, [(1, cam_p, hd), (n, cam_p, hd)], [(1, 50)], dof=("ANCHOR_HeadCenter", 2.4))
    finish(sc, sid, n, "Locked front-on: anak menunduk lalu pelan mengangkat kepala dan menatap kamera (pertanyaan inti).")


def S11(sid, n):
    sc = fresh("eye"); kebun([(1, 1.0)])
    k = kid_sitting_kebun(0.0, extra_yaw=-150); k.key(1)
    kr = ob("KID_Root"); kr["eyes_open"] = 1.0
    pb = bpy.data.materials["MAT_Kid_Pupil"].node_tree.nodes["Principled BSDF"]   # shot-scoped: no sky reflection ->
    pb.inputs["Specular IOR Level"].default_value = 0.0; pb.inputs["Roughness"].default_value = 1.0   # pupil reads BLACK at the cut
    # scaled eye set far away (separate world space); same lens -> distances scale by 1/0.026
    with bpy.data.libraries.load(str(P.ASSETS / "ASSET_eye_cutaway.blend"), link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c == "ASSET_eye_cutaway"]
    sc.collection.children.link(dst.collections[0])
    er = ob("ASSET_eye_cutaway_Root"); er.location = (600, 0, 0); bpy.context.view_layer.update()
    ce = ob("CTRL_Eye"); ce["pupil"] = 0.6
    pupil = ob("KID_Pupil.L").matrix_world.translation.copy(); eyec = ob("KID_Eye.L").matrix_world.translation.copy()
    fwd = (pupil - eyec).normalized()
    big_p = W("ANCHOR_PupilCenter"); fill = W("ANCHOR_CamPupilFill"); inside = W("ANCHOR_CamInside"); fov = W("ANCHOR_Fovea")
    scale = 0.026
    d_fill = (fill - big_p).length * scale
    cut = 22
    cam, tgt = camera(sc, sid, [(1, pupil + fwd * 0.55, pupil), (cut, pupil + fwd * d_fill, pupil),
                                (cut + 1, fill, big_p), (n, inside, fov)], [(1, 50)], clip=0.0008)
    for o in (cam, tgt):
        for fc in fcurves(o):
            kps = fc.keyframe_points
            kps[0].interpolation = "BEZIER"; kps[0].easing = "EASE_IN"
        constant_at(o, cut)
    key(ce, '["inner_glow"]', [(1, 0.0), (cut + 1, 0.0), (cut + 14, 1.0)])
    # hide cornea / lens exactly when the camera crosses them
    ce["cornea_on"] = 0; ce["lens_on"] = 0   # camera starts inside the cornea plane after the cut; glass would haze the pupil
    finish(sc, sid, n, f"Push ke pupil kiri anak; potong tak terlihat di frame {cut}->{cut + 1} (30fps) saat pupil hitam memenuhi layar, lanjut di set mata berskala (x38) menembus pupil -> retina menyala. Kornea/lensa disembunyikan saat dilewati.")


def S12(sid, n):
    sc = fresh("retina"); append_set("ASSET_retina_cells.blend", "ASSET_retina_cells")
    P.append_collection("FX_light_particles.blend", "FX_light_particles")
    ob("CTRL_Shift")["light_level"] = 1.0; ob("CTRL_Photons")["density"] = 1.0
    camera(sc, sid, [(1, (0.0, 0.0, 24.0), (0.0, 0.05, 0)), (n, (0.4, -0.6, 5.2), (0.2, 0.25, 0))], [(1, 35)])
    finish(sc, sid, n, "Crane down top-down: ladang sel retina utuh -> kerucut berwarna & batang abu-abu jelas; garis cahaya turun. (Perspektif 35 mm, bukan ortho, supaya kedalaman terbaca.)")


def S13(sid, n):
    sc = fresh("retina"); append_set("ASSET_retina_cells.blend", "ASSET_retina_cells")
    P.append_collection("FX_light_particles.blend", "FX_light_particles")
    import numpy as np
    me = ob("RET_Cones").data; cp = np.zeros(len(me.vertices) * 3, dtype=np.float32)
    me.attributes["cell_pos"].data.foreach_get("vector", cp); cp = cp.reshape(-1, 3)
    pick = cp[np.argmin((cp[:, 0] - 1.2) ** 2 + (cp[:, 1] + 13.4) ** 2)]
    cx, cy = float(pick[0]), float(pick[1])
    s = ob("CTRL_Shift"); s["sweep_mix"] = 1.0; s["sweep_width"] = 2.5
    key(s, '["sweep_pos"]', [(1, 9.0), (20, 6.0), (90, 0.0), (n, 0.0)])
    key(ob("CTRL_Photons"), '["density"]', [(1, 0.8), (n, 0.35)])
    # multi-scale pullback ends INSIDE the eye looking out: the pupil = a bright circle (matches the S14 lamp bulb)
    with bpy.data.libraries.load(str(P.ASSETS / "ASSET_eye_cutaway.blend"), link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c == "ASSET_eye_cutaway"]
    sc.collection.children.link(dst.collections[0])
    ob("ASSET_eye_cutaway_Root").location = (600, 0, 0); bpy.context.view_layer.update()
    ce = ob("CTRL_Eye"); ce["outside"] = 1.0; ce["inner_glow"] = 0.35; ce["pupil"] = 0.6
    cut = n - 10
    lo = W("ANCHOR_CamLookOut"); pc = W("ANCHOR_PupilCenter")
    cam, tgt = camera(sc, sid, [(1, (cx + 0.1, cy - 1.7, 1.5), (cx, cy, 0.9)), (cut, (0.0, -21.0, 8.0), (0.0, -2.0, 0)),
                                (cut + 1, lo, pc), (n, lo + (pc - lo) * 0.35, pc)], [(1, 35), (cut, 30), (cut + 1, 35)])
    for o in (cam, tgt, cam.data):
        constant_at(o, cut)
    finish(sc, sid, n, "Dolly pull dari satu kerucut -> ladang terbagi, lalu 10 frame terakhir (30fps) dari dalam mata menatap keluar: pupil = lingkaran terang (match ke bohlam S14); garis siang/malam (sweep_pos) bergerak: kerucut meredup, batang menyala, pita senja keduanya menyala.")


def S14(sid, n):
    sc = fresh("dusk"); c = gang([(1, 0.35), (30, 0.4), (n, 0.95)])
    fx_purkinje.apply(sc)
    key(sc, '["purkinje_vision"]', [(1, 1.0), (25, 0.95), (55, 0.6), (100, 0.35), (150, 0.08)])
    k = kid(); k.place((0.55, 9.6, 0), -15); k.stand(); k.key(1)
    bulb = W("ANCHOR_LampBulb")
    end_p, end_t = Vector((-0.2, 5.2, 1.35)), Vector((0.5, 12.0, 1.15))
    d = (bulb - end_p).normalized()
    camera(sc, sid, [(1, bulb - d * 0.45, bulb), (24, end_p, end_t), (n, end_p, end_t)], [(1, 50), (24, 26)])
    cam = ob(f"CAM_{sid}")
    for o in (cam, ob(f"CAM_{sid}_Target"), cam.data):
        for fc in fcurves(o):
            fc.keyframe_points[0].easing = "EASE_OUT"
    finish(sc, sid, n, "Portal match: dibuka dari bohlam lampu jalan (lingkaran terang = pupil dari dalam di akhir S13), mundur cepat lalu TERKUNCI. Purkinje: merah gelap dulu (f55), warna pudar (f100), samar (f150).")


def S15(sid, n):
    sc = fresh("night"); gang([(1, 1.0)]); sc["exposure_offset"] = 0.5; kw_look.apply_look(sc, "night")
    fx_purkinje.apply(sc); sc["purkinje_vision"] = 0.15
    keys = []
    for f in range(1, n + 1, 10):
        t = (f - 1) / (n - 1)
        keys.append((f, (0.1 + 0.15 * t + 0.02 * math.sin(f / 7), 16.0 + 5.0 * t, 1.0 + 0.015 * math.sin(f / 5)), (0.45, 31.0, 0.9)))
    keys.append((n, (0.25, 21.0, 1.0), (0.45, 31.0, 0.9)))
    camera(sc, sid, keys, [(1, 28)])
    finish(sc, sid, n, "POV anak (tinggi mata 1 m), push pelan dengan goyang tangan halus; gang abu-abu & samar (vision 0.15).")


def S16(sid, n):
    sc = fresh("night"); kebun([(1, 0.0)]); moonlight_kebun(0.6)
    k = kid(); hide = anchor_on_ground("ANCHOR_KidHide"); camp = W("ANCHOR_Cam_S16")
    k.place(hide - Vector((0, 0, 0.5)), yaw_to(hide, camp) + 160); k.sit_hug_knees(head_down=0.6, curl=0.6); k.key(1)
    v1, v2, v3 = villagers()
    for nm in ("VIL2_Root", "VIL3_Root", "PANCI_Group", "PEMUKUL_Stick", "TAMPAH_Disc"):
        ob(nm).hide_render = True
        for ch in ob(nm).children_recursive:
            ch.hide_render = True
    vpos = camp + Vector((-0.3, 0.55, 0)); vpos.z = ground_kebun(vpos.x, vpos.y)
    v1.place(vpos, yaw_to(vpos, hide))
    gz = hide.z
    first = Vector((-5.0, 4.6, gz))
    for f, tx in ((1, first), (45, (-3.4, 4.2, gz)), (85, hide + Vector((0.2, 0.1, 0.25))), (125, (0.4, 5.0, gz)), (n, (1.2, 5.4, gz))):
        v1.stand(); bpy.context.view_layer.update()
        rig = ob("VIL1_Rig"); sh = rig.matrix_world @ rig.pose.bones["upperarm.R"].head
        d = (Vector(tx) - sh).normalized()
        P.aim_bone("VIL1_Rig", "upperarm.R", d); P.aim_bone("VIL1_Rig", "forearm.R", d); P.aim_bone("VIL1_Rig", "hand.R", d)
        v1.key(f)
    sc.frame_set(1)
    hold("SENTER_Group", "VIL1_Rig", "hand.R")
    hand = P.bone_tail("VIL1_Rig", "hand.R")
    senter_light("VIL1_Rig", energy=1500, spot=24, target=hand + (first - hand).normalized() * 3)
    head = W("ANCHOR_VIL1Head") if bpy.data.objects.get("ANCHOR_VIL1Head") else W("VIL1_Root") + Vector((0, 0, 1.6))
    back = (vpos - hide); back.z = 0; back.normalize(); side = Vector((-back.y, back.x, 0))
    cam_p = head + back * 0.55 + side * 0.35 + Vector((0, 0, 0.05))
    camera(sc, sid, [(1, cam_p, hide + Vector((0, 0, 0.5))), (n, cam_p, hide + Vector((0, 0, 0.5)))], [(1, 32)])
    ob(f"CAM_{sid}").data.dof.use_dof = True; ob(f"CAM_{sid}").data.dof.focus_distance = (cam_p - hide).length; ob(f"CAM_{sid}").data.dof.aperture_fstop = 2.8
    finish(sc, sid, n, "OTS dari bahu warga: sorot senter menyapu dari kiri, lewat persis di atas anak yang meringkuk di balik daun pisang, lalu ke kanan.")


def S17(sid, n):
    sc = fresh("night"); kebun([(1, 0.0)]); moonlight_kebun(0.45)
    k = kid(); hide = anchor_on_ground("ANCHOR_KidHide")
    k.place(hide - Vector((0, 0, 0.5)), 0); k.sit_hug_knees(head_down=0.25, curl=0.3); k.key(1)
    kr = ob("KID_Root")
    key(kr, '["brow_worry"]', [(1, 0.7), (n, 0.9)]); key(kr, '["eye_look_x"]', [(1, 0.0), (30, 0.0), (45, 0.6), (120, 0.6), (135, 0.2)])
    key(kr, '["breath"]', [(f, 0.5 + 0.5 * math.sin(f / 9)) for f in range(1, n + 1, 6)])
    hd = W("ANCHOR_HeadCenter")
    left = ob("KID_Root").matrix_world.to_3x3() @ Vector((1, 0, 0))
    fwd = ob("KID_Root").matrix_world.to_3x3() @ Vector((0, -1, 0))
    cam_p = hd + left * 0.72 + fwd * 0.4 + Vector((0, 0, 0.0))
    beam = light("SHOT_SenterPass", "SPOT", hd + fwd * 3.5 + left * 2.5 + Vector((0, 0, 0.8)), hd + fwd * 1.5, 500, (1.0, 0.93, 0.8), size=0.05, spot=14)
    src = beam.location.copy()
    for f, tgt in ((1, hd + fwd * 0.5 - left * 2.0), (40, hd + fwd * 0.3 - left * 1.0), (75, hd), (110, hd + left * 1.2), (n, hd + left * 2.2)):
        beam.rotation_euler = (tgt - src).to_track_quat("-Z", "Y").to_euler(); beam.keyframe_insert("rotation_euler", frame=f)
    camera(sc, sid, [(1, cam_p, hd + fwd * 0.04 - Vector((0, 0, 0.08))), (n, cam_p, hd + fwd * 0.04 - Vector((0, 0, 0.08)))], [(1, 45)], dof=("ANCHOR_HeadCenter", 2.8))
    finish(sc, sid, n, "Profil close-up: anak memeluk lutut, mata melirik saat namanya dipanggil (audio di CapCut), cahaya senter lewat di wajah; tetap diam.")


def S18(sid, n):
    sc = fresh("night"); kebun([(1, 0.0)]); moonlight_kebun(0.25)
    k = kid(); hide = anchor_on_ground("ANCHOR_KidHide"); k.place(hide - Vector((0, 0, 0.5)), 30); k.sit_hug_knees(head_down=0.6, curl=0.6); k.key(1)
    P.append_collection("FX_flashlight_trails.blend", "FX_flashlight_trails")
    key(ob("CTRL_Trails"), '["progress"]', [(1, 0.3), (n, 1.0)])
    v = villagers()
    for nm in ("PANCI_Group", "PEMUKUL_Stick", "TAMPAH_Disc", "SENTER_Group"):
        ob(nm).hide_render = True
    for i, p in enumerate(v, start=1):
        r = ob(f"VIL{i}_Root"); p.stride(i % 2, amp=0.55, lean=0.05, arms=0.4)
        r.parent = ob(f"FX_TrailHead_VIL{i}"); r.location = (0, 0, 0); r.rotation_euler = (0, 0, deg(180))
    cam, _ = camera(sc, sid, [(1, hide + Vector((0.0, -0.25, 1.8)), hide), (n, Vector((-1.0, -0.5, 25.0)), Vector((-1.0, 3.2, 0)))], [(1, 30)])
    # Phase 9 fix (owner review 2026-11-29): the crane used to fly THROUGH banana leaves (z 3.4-3.7) and a canopy blob
    # (BUSH_Blob_7, z ~4.8-5.3) -> ~1 s of near-black frames, then the blob hid the kid for the rest of the shot.
    # Shot-scoped cutaway: animated clip_start removes everything above ~CLIP_Z world height while the camera looks
    # down, so the low banana leaves still frame the kid ("di balik daun") but the camera never enters geometry.
    CLIP_Z = 2.95
    for f in range(1, n + 1, 2):
        sc.frame_set(f)
        h = cam.matrix_world.translation.z - (hide.z + CLIP_Z)
        cam.data.clip_start = max(0.01, h); cam.data.keyframe_insert("clip_start", frame=f)
    sc.frame_set(1)
    finish(sc, sid, n, "Top-down crane up: dari anak di balik daun -> tiga jejak senter yang lewat 0.8-1.8 m dari tempat sembunyi; warga di ujung jejak. clip_start beranimasi: kanopi di atas ~3 m tidak dirender supaya kamera tidak menembus daun/kanopi.")


def S19(sid, n):
    sc = fresh("night"); gang([(1, 0.95)])
    fx_purkinje.apply(sc); sc["purkinje_vision"] = 0.35
    k = kid(); kpos = (0.45, 24.6, 0); bush = W("ANCHOR_BushEnd")
    k.place(kpos, yaw_to(kpos, bush)); k.stand(); k.key(1)
    place_fx_shadow(bush + Vector((-1.3, 0.2, -0.8)), [(1, 0.8), (40, 0.75), (110, 0.0)])
    bushi = ob("VEG_Bush_End")
    key(bushi, "rotation_euler", [(f, (deg(2.5 * math.sin(f / 8)), deg(2.0 * math.sin(f / 11)), deg(10))) for f in range(1, n + 1, 6)])
    hd = W("ANCHOR_HeadCenter")
    camera(sc, sid, [(1, bush + Vector((-0.4, -3.6, 0.5)), bush + Vector((-0.7, 0, 0.5))),
                     (n, hd + Vector((0.35, -0.85, 0.2)), bush + Vector((-0.5, 0, 0.2)))], [(1, 45), (n, 26)])
    finish(sc, sid, n, "Reverse dolly reveal: mulai rapat di bentuk gelap, mundur ke OTS anak; siluet memudar (presence 0.8->0) dan ternyata hanya semak yang bergoyang.")


def S20(sid, n):
    sc = fresh("dusk"); gang([(1, 0.85), (n, 0.95)])
    k = kid(); b = ball(); bpos = Vector((0.4, 4.2, 0.11)); b.location = bpos
    home = W("ANCHOR_HomeDoor")
    k.place((0.45, 4.75, 0), 0); k.stand(); k.key(1)
    k.reach_down(1.0); k.key(18); k.key(26)
    k.stand(); k.arm("R", (-0.25, -0.6, -0.5), (0.3, -0.8, 0.2)); k.key(34)
    P.run_cycle(k, ((0.45, 4.6, 0), (home.x - 0.6, home.y, 0)), 38, 104, step=5, amp=1.2, lean=0.22)
    k.place((home.x - 0.6, home.y, 0), yaw_to((0.45, 4.6, 0), home)); k.stand(); k.key(110)
    bake_follow(b, "KID_Rig", "hand.R", 22, 110, offset=(0, 0, -0.05))
    key(b, "location", [(1, bpos), (20, bpos)])
    key(k.root, "hide_render", [(1, False), (112, False), (113, True)], interp="CONSTANT")   # inside the house
    key(b, "hide_render", [(1, False), (112, False), (113, True)], interp="CONSTANT")
    P.append_collection(P.KT / "CHR_parent.blend", "CHR_parent")
    par = P.Poser("PAR"); par.place(home + Vector((-0.35, -0.25, 0)), yaw_to(home, (0.45, 4.6, 0))); par.stand(); par.key(1)
    camera(sc, sid, [(1, (1.7, 7.1, 1.35), (0.0, 3.6, 0.7)), (100, (2.1, 7.6, 3.6), (-1.4, 2.0, 0.9)),
                     (n, (2.2, 7.8, 6.5), (-3.0, -14.0, 16.0))], [(1, 28)])
    finish(sc, sid, n, "Anak memungut bola, lari masuk rumah berlampu hangat; kamera crane up dan tilt ke langit biru tua (loop ke S01).")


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
