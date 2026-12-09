"""Phase 7 blocking for 'Ngaca Peuting': one self-contained scene per VO-timed shot -> scenes/shot_<ID>.blend (60 fps).

Mirror technique ('mirror world'): the bedroom's front wall gets a shot-scoped boolean hole behind the mirror frame; behind it
an instanced, Y-mirrored copy of the room (SET_bedroom + vanity + mirror frame) and a second kid (RKID) mirrored across
the mirror plane (y = -1.75). RKID normally plays the same actions as the real kid, so the reflection is exact; shots that
need the 'strange-face' illusion give RKID its own action copy or swap its head for a clay mask (MASKS in PROP_ngaca.blend).
Sources (assets/*.blend) are only appended, never modified. No captions/overlays are created (CapCut adds subtitles).
Usage: blender -b --python scripts/build_shot_scenes.py -- [SHOT_01 SHOT_05 ...]   (no ids = all shots)"""
import sys, json, math, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
from mathutils import Vector, Matrix, Euler, Quaternion
import np_pose as P

PROJECT = P.PROJECT
CFG = json.loads((PROJECT / "render_config.json").read_text(encoding="utf-8"))
FPS = CFG["fps"]
PLAN = json.loads((PROJECT / "shot_plan.json").read_text(encoding="utf-8"))
SHOTS = {s["id"]: s for s in PLAN["shots"]}
deg = math.radians

MX, MZ = -0.30, 1.295            # mirror centre (x, z) on the front wall (inner face y = -1.6)
WALL_Y, MIRROR_PLANE_Y = -1.6, -1.75
KID_STAND = (MX, -1.0, 0.0)      # kid standing in front of the vanity, facing the mirror (-Y)
HEADPARTS = ("Head", "Hair", "Ear", "Nose", "Eye", "Iris", "Pupil", "Lid", "Brow", "Mouth", "Catchlight", "Lash", "Cheek")
FEATURES = ("Eye", "Iris", "Pupil", "Lid", "Lash", "Brow", "Nose", "Mouth", "Catchlight")


def f(sec):
    """seconds from shot start -> frame (frame 1 = t 0)."""
    return 1 + int(round(sec * FPS))


# ---------------------------------------------------------------- scene + look
def fresh(mood="night"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.render.fps, sc.render.fps_base = FPS, 1.0
    sc.render.engine = "BLENDER_EEVEE"
    vs = sc.view_settings
    vs.view_transform = "AgX"
    look, exp = {"night": ("AgX - Medium High Contrast", 0.15), "lab": ("AgX - Medium High Contrast", 0.35),
                 "studio": ("AgX - Base Contrast", -0.3), "lamp": ("AgX - Base Contrast", -0.1)}[mood]
    try:
        vs.look = look
    except TypeError:
        vs.look = "None"
    vs.exposure = exp
    e = sc.eevee
    e.use_shadows = True
    e.use_raytracing = True
    e.ray_tracing_method = "SCREEN"
    e.use_fast_gi = True
    e.taa_render_samples = CFG["samples_final"]
    sc["use_volume_haze"] = CFG["use_volume_haze"]          # False: no world volume scatter (froxel artefacts)
    return sc


def W(name):
    bpy.context.view_layer.update()
    return bpy.data.objects[name].matrix_world.translation.copy()


def _fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    out = []
    try:
        for layer in act.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    out += list(bag.fcurves)
    except AttributeError:
        pass
    if not out and hasattr(act, "fcurves"):
        out = list(act.fcurves)
    return out


def key(obj, prop, frames_vals, interp=None):
    """Keyframe a custom prop ('["x"]') or an RNA path at [(frame, value), ...]."""
    for fr, v in frames_vals:
        if prop.startswith('["'):
            obj[prop[2:-2]] = v
        else:
            setattr(obj, prop, v)
        obj.keyframe_insert(prop, frame=fr)
    if interp:
        for fc in _fcurves(obj):
            if fc.data_path == prop:
                for kp in fc.keyframe_points:
                    kp.interpolation = interp


def vis(objs, schedule):
    """schedule [(frame, visible)] -> CONSTANT hide_render keys on each OBJECT (never on collections)."""
    for o in objs:
        for fr, v in schedule:
            o.hide_render = not v
            o.keyframe_insert("hide_render", frame=fr)
        for fc in _fcurves(o):
            if fc.data_path == "hide_render":
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"


def camera(sc, sid, keys, lens=35, dof=None, fstop=2.0, clip=0.01):
    """keys: [(frame, cam_loc, target_loc[, lens])]; Track-To target (no roll)."""
    cd = bpy.data.cameras.new(f"CAM_{sid}")
    cam = bpy.data.objects.new(f"CAM_{sid}", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    tgt = bpy.data.objects.new(f"CAM_{sid}_Target", None)
    sc.collection.objects.link(tgt)
    tgt.empty_display_size = 0.05
    tr = cam.constraints.new("TRACK_TO")
    tr.target, tr.track_axis, tr.up_axis = tgt, "TRACK_NEGATIVE_Z", "UP_Y"
    cd.clip_start, cd.clip_end = clip, 200
    cd.lens = lens
    for k in keys:
        fr, loc, t = k[0], k[1], k[2]
        cam.location = Vector(loc); cam.keyframe_insert("location", frame=fr)
        tgt.location = Vector(t); tgt.keyframe_insert("location", frame=fr)
        if len(k) > 3:
            cd.lens = k[3]; cd.keyframe_insert("lens", frame=fr)
    if dof:
        cd.dof.use_dof = True
        cd.dof.focus_object = bpy.data.objects[dof] if isinstance(dof, str) else dof
        cd.dof.aperture_fstop = fstop
    return cam


def shake(cam, f0, f1, amp=0.006, step=3):
    """Small hand-held jolt between f0..f1 (keys on delta_location, so the main move is untouched)."""
    import random
    rnd = random.Random(7)
    for fr in range(f0, f1 + 1, step):
        d = amp * (1 - (fr - f0) / max(1, f1 - f0))
        cam.delta_location = (rnd.uniform(-d, d), rnd.uniform(-d, d), rnd.uniform(-d, d))
        cam.keyframe_insert("delta_location", frame=fr)
    cam.delta_location = (0, 0, 0); cam.keyframe_insert("delta_location", frame=f1 + step)


def area_light(name, loc, target, energy, color, size=0.4, parent=None):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy, ld.color, ld.size = energy, color, size
    o = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(o)
    o.location = Vector(loc)
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    if parent:
        o.parent = parent
    return o


def finish(sc, sid):
    s = SHOTS[sid]
    n = s["end_frame"] - s["start_frame"] + 1
    sc.frame_start, sc.frame_end = 1, n
    sc["shot_id"] = sid
    sc["timeline_range"] = f"{s['start_frame']}-{s['end_frame']}"
    sc["narration"] = s["narration"]
    sc["timing_status"] = s.get("timing_status", "")
    out = PROJECT / "scenes" / f"shot_{sid}.blend"
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
    print("SAVED", out, n, "frames")


def N(sid):
    s = SHOTS[sid]
    return s["end_frame"] - s["start_frame"] + 1


# ---------------------------------------------------------------- assets
def append_kid(prefix):
    """Append CHR_kid; rename the copy's objects KID_* -> <prefix>_*, ANCHOR_* -> <prefix>ANCHOR_*."""
    before = set(bpy.data.objects)
    coll = P.append_collection("CHR_kid.blend", "CHR_kid")
    if prefix != "KID":
        coll.name = f"CHR_{prefix}"
        for o in set(bpy.data.objects) - before:
            base = o.name.split(".")[0]
            o.name = base.replace("KID_", f"{prefix}_", 1) if base.startswith("KID_") else f"{prefix}{base}"
    return coll


def bedroom(mirror_world=True):
    """Bedroom + wall mirror + vanity + real kid; optional mirror world with reflected kid RKID."""
    P.append_collection("SET_bedroom.blend", "SET_bedroom")
    P.set_world_from("SET_bedroom.blend", "WORLD_Night")
    w = bpy.context.scene.world
    if w.node_tree is None:
        w.use_nodes = True
    mirror = P.append_collection("PROP_ngaca.blend", "PROP_mirror")
    vanity = P.append_collection("PROP_ngaca.blend", "PROP_vanity")
    mr = bpy.data.objects["MIRROR_Root"]; mr.location = (MX, WALL_Y, MZ)
    vr = bpy.data.objects["VANITY_Root"]; vr.location = (MX, WALL_Y, 0.0)
    wall = bpy.data.objects["SET_Wall_Front"]
    bm = wall.modifiers.new("MirrorHole", "BOOLEAN")
    bm.operation, bm.object = "DIFFERENCE", bpy.data.objects["MIRROR_Cutter"]
    try:
        bm.solver = "EXACT"
    except TypeError:
        pass
    for nm in ("PROP_Ball", "PROP_Block0", "PROP_Block1", "PROP_Block2"):   # toys off the kid's standing spot
        if nm in bpy.data.objects:
            bpy.data.objects[nm].location.x += 0.9
    kid = append_kid("KID")
    root = bpy.data.objects["KID_Root"]
    root.location = KID_STAND
    if mirror_world:
        xf = bpy.data.objects.new("MIRROR_Xform", None)
        bpy.context.scene.collection.objects.link(xf)
        xf.location = (0, 2 * MIRROR_PLANE_Y, 0)
        xf.scale = (1, -1, 1)
        mw = bpy.data.collections.new("MIRROR_World")          # not linked to the scene: instanced only
        for c in (bpy.data.collections["SET_bedroom"], vanity, mirror):
            mw.children.link(c)
        inst = bpy.data.objects.new("MIRROR_WorldInst", None)
        bpy.context.scene.collection.objects.link(inst)
        inst.instance_type = "COLLECTION"
        inst.instance_collection = mw
        inst.parent = xf
        append_kid("RKID")
        bpy.data.objects["RKID_Root"].parent = xf
    # motivated soft bounce from the mirror onto the face (+ its reflected twin in the mirror world)
    head = Vector((MX, KID_STAND[1], 1.02))
    area_light("LIGHT_MirrorBounce", (MX + 0.1, -1.45, 1.25), head, 6.0, (0.62, 0.72, 1.0), 0.5)
    if mirror_world:
        lr = area_light("LIGHT_MirrorBounce_R", (MX + 0.1, -1.45, 1.25), head, 6.0, (0.62, 0.72, 1.0), 0.5,
                        parent=bpy.data.objects["MIRROR_Xform"])
    return root


def sync_reflection(own_root=False, own_rig=False):
    """Make RKID mirror the real kid: same transforms/props now, same actions over time.
    own_* = give RKID a COPY of the action so reflection-only keys can be added afterwards."""
    kr, rr = bpy.data.objects["KID_Root"], bpy.data.objects["RKID_Root"]
    krig, rrig = bpy.data.objects["KID_Rig"], bpy.data.objects["RKID_Rig"]
    bpy.context.view_layer.update()
    rr.matrix_parent_inverse = Matrix.Identity(4)
    rr.matrix_basis = kr.matrix_world.copy()
    for k in kr.keys():
        if not k.startswith("_"):
            rr[k] = kr[k]
    for pb in krig.pose.bones:
        rpb = rrig.pose.bones[pb.name]
        rpb.rotation_mode = pb.rotation_mode
        rpb.location, rpb.rotation_quaternion, rpb.rotation_euler, rpb.scale = pb.location, pb.rotation_quaternion, pb.rotation_euler, pb.scale
    for src, dst, own in ((kr, rr, own_root), (krig, rrig, own_rig)):
        if src.animation_data and src.animation_data.action:
            act = src.animation_data.action.copy() if own else src.animation_data.action
            dst.animation_data_create()
            dst.animation_data.action = act
            try:
                if act.slots and dst.animation_data.action_slot is None:
                    dst.animation_data.action_slot = act.slots[0]
            except AttributeError:
                pass
    bpy.context.view_layer.update()


def kid_parts(prefix, names):
    return [o for o in bpy.data.objects if o.name.startswith(prefix + "_") and any(n in o.name for n in names)]


def append_masks(keys, rig="RKID_Rig", anchor="RKIDANCHOR_HeadCenter"):
    """Append the clay mask heads and bone-parent the requested ones to RKID's head (hidden by default)."""
    P.append_collection("PROP_ngaca.blend", "MASKS")
    bpy.context.view_layer.update()
    a = bpy.data.objects[anchor].matrix_world.copy()
    rigo = bpy.data.objects[rig]
    out = {}
    for mr in [o for o in bpy.data.objects if o.name.startswith("MASK_") and o.name.endswith("_Root")]:
        k = mr.name[5:-5]
        objs = [o for o in bpy.data.objects if o.name.startswith(f"MASK_{k}_") and o.type == "MESH"]
        if k not in keys:
            for o in objs:
                o.hide_render = True
            continue
        mr.matrix_world = a
        bpy.context.view_layer.update()
        mw = mr.matrix_world.copy()
        mr.parent, mr.parent_type, mr.parent_bone = rigo, "BONE", "head"
        bpy.context.view_layer.update()
        mr.matrix_world = mw
        out[k] = objs
    return out


def face_schedule(masks, schedule, prefix="RKID"):
    """schedule [(frame, key|None)] - None = the kid's own face. CONSTANT swaps."""
    own = kid_parts(prefix, HEADPARTS)
    for o in own:                       # v2 eye parts use eyes_open drivers on hide_render; keyed swaps need them gone
        for path in ("hide_render", "hide_viewport"):
            try:
                o.driver_remove(path)
            except TypeError:
                pass
    vis(own, [(fr, k is None) for fr, k in schedule])
    for k, objs in masks.items():
        vis(objs, [(fr, kk == k) for fr, kk in schedule])


def over_shoulder(sid, n, push=0.0, lens=(40, 40), side=0.3, keys_extra=()):
    """Over-the-shoulder on the reflection: real kid's head frame-left, reflected face centred."""
    rh = Vector((MX, 2 * MIRROR_PLANE_Y - KID_STAND[1], 1.03))       # reflected head centre
    c0 = Vector((MX + side, -0.45, 1.16))
    c1 = c0 + (rh - c0).normalized() * push
    return [(1, c0, rh, lens[0]), (n, c1, rh, lens[1]), *keys_extra]


# ---------------------------------------------------------------- lab (2010 study)
def lab_room(sc, length=12.0, depth=12.0, back_wall=True):
    import np_build as C
    coll = C.collection("SET_lab")
    floor_m = C.principled("LAB_Floor", (0.07, 0.07, 0.075), rough=0.7)
    nt = floor_m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = C.node(nt, "ShaderNodeTexCoord", loc=(-900, 0))
    br = C.node(nt, "ShaderNodeTexBrick", loc=(-700, 0), Scale=1.6)
    br.inputs["Color1"].default_value = (0.08, 0.08, 0.085, 1); br.inputs["Color2"].default_value = (0.065, 0.065, 0.07, 1)
    br.inputs["Mortar"].default_value = (0.03, 0.03, 0.03, 1); br.inputs["Mortar Size"].default_value = 0.01
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"]); nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    fl = C.prim("plane", "LAB_Floor", coll, size=1.0, location=(length / 2 - 1.5, depth / 2 - 2.0, 0)); fl.scale = (length + 6, depth + 6, 1)
    C.apply_scale(fl); C.assign(fl, floor_m)
    if back_wall:
        wall_m = C.principled("LAB_Wall", (0.16, 0.17, 0.2), rough=0.85)
        pan_m = C.principled("LAB_Wainscot", (0.11, 0.09, 0.08), rough=0.6)
        y = -1.25
        C.assign(C.prim("cube", "LAB_WallBack", coll, size=1.0, location=(length / 2 - 1.5, y - 0.05, 1.6)), wall_m).scale = (length + 6, 0.1, 3.2)
        C.assign(C.prim("cube", "LAB_Wainscot", coll, size=1.0, location=(length / 2 - 1.5, y + 0.01, 0.5)), pan_m).scale = (length + 6, 0.03, 1.0)
        C.assign(C.prim("cube", "LAB_DadoRail", coll, size=1.0, location=(length / 2 - 1.5, y + 0.03, 1.02)), pan_m).scale = (length + 6, 0.05, 0.05)
        C.assign(C.prim("cube", "LAB_Baseboard", coll, size=1.0, location=(length / 2 - 1.5, y + 0.03, 0.06)), pan_m).scale = (length + 6, 0.05, 0.12)
        for i in range(int(length + 6)):
            x = -4.5 + i * 1.1
            C.assign(C.prim("cube", f"LAB_Pilaster{i:02d}", coll, size=1.0, location=(x + 0.55, y + 0.04, 1.6)), pan_m).scale = (0.12, 0.06, 3.2)
    w = bpy.data.worlds.new("WORLD_Lab"); sc.world = w
    if w.node_tree is None:
        w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.004, 0.005, 0.009, 1)
    area_light("LIGHT_LabRim", (length / 2, 8.0, 4.0), (length / 2 - 1.5, 0, 0.8), 260, (0.5, 0.6, 1.0), 6.0)
    return coll


def seat_kid(rig="KID_Rig", root="KID_Root", loc=(0, 0, 0), yaw=0.0, seat_top=0.49):
    """Kid seated on a chair, thighs forward (-Y local), shins down, hands on knees."""
    r = bpy.data.objects[root]
    P.reset_pose(rig)
    r.rotation_euler = (0, 0, yaw)
    r.location = Vector(loc) + Vector((0, 0, seat_top - 0.515))
    bpy.context.view_layer.update()
    rot = Matrix.Rotation(yaw, 3, "Z")
    D = lambda v: rot @ Vector(v)
    A = lambda b, d: P.aim_bone(b, D(d), rig)
    for s, sg in (("L", 1), ("R", -1)):
        A(f"thigh.{s}", (0.05 * sg, -1, -0.03)); A(f"shin.{s}", (0, -0.1, -1)); A(f"foot.{s}", (0, -1, 0.1))
        A(f"upperarm.{s}", (0.12 * sg, -0.45, -1)); A(f"forearm.{s}", (0.02 * sg, -1, -0.35)); A(f"hand.{s}", (0, -0.6, -1))
    return r


def booth_unit(sc):
    """Booth + seated participant in one collection (to be instanced)."""
    booth = P.append_collection("PROP_ngaca.blend", "PROP_booth")
    kidc = append_kid("KID")
    seat_kid(loc=(0, 0, 0))
    kr = bpy.data.objects["KID_Root"]
    kr["eyes_open"] = 1.0; kr["eye_look_y"] = 0.15
    unit = bpy.data.collections.new("BOOTH_Unit")
    sc.collection.children.link(unit)
    for c in (booth, kidc):
        sc.collection.children.unlink(c)
        unit.children.link(c)
    return unit


def instance_grid(unit, cols, rows, dx=1.1, dy=1.9, skip_origin=True):
    out = []
    for j in range(rows):
        for i in range(cols):
            if skip_origin and i == 0 and j == 0:
                continue
            e = bpy.data.objects.new(f"BOOTH_Inst_{j}_{i:02d}", None)
            bpy.context.scene.collection.objects.link(e)
            e.instance_type = "COLLECTION"; e.instance_collection = unit
            e.location = (i * dx, j * dy, 0)
            out.append(e)
    return out


# ---------------------------------------------------------------- shots
def SHOT_01(sid, n):
    """Hook: the reflection's eyes slide to the camera and it blinks, while the real kid stays still."""
    sc = fresh("night"); bedroom(); kr = bpy.data.objects["KID_Root"]
    kr["eye_look_y"] = 0.0; kr["brow_worry"] = 0.1
    bpy.data.objects["SET_Root"]["moon"] = 0.8
    sync_reflection(own_root=True)
    rr = bpy.data.objects["RKID_Root"]
    key(rr, '["eye_look_x"]', [(1, 0.0), (f(1.3), 0.0), (f(1.7), -0.55)])
    key(rr, '["eyes_open"]', [(1, 1.0), (f(2.55), 1.0), (f(2.7), 0.0), (f(2.9), 1.0)])
    key(rr, '["brow_worry"]', [(1, 0.1), (f(2.0), 0.1), (f(2.8), -0.4)])
    camera(sc, sid, over_shoulder(sid, n, push=0.35, lens=(45, 52), side=0.28), dof="RKID_Head", fstop=2.8)
    finish(sc, sid)


def SHOT_02(sid, n):
    """Wide 3/4: kid alone before the old mirror in the moonlit room (orientation shot), slow arc; kid's brows rise."""
    sc = fresh("night"); bedroom()
    kr = bpy.data.objects["KID_Root"]
    key(kr, '["brow_worry"]', [(1, 0.0), (f(3.0), 0.0), (f(4.5), 0.8)])
    key(kr, '["eye_look_y"]', [(1, -0.2), (f(3.0), 0.1)])
    sync_reflection()
    t = Vector((MX, -1.35, 1.05))
    camera(sc, sid, [(1, (1.25, 0.25, 1.55), t, 24), (n, (0.95, 0.05, 1.4), t + Vector((0, -0.1, 0)), 26)])
    finish(sc, sid)


def SHOT_03A(sid, n):
    """2010: a desk calendar flips from 2009 to 2010 in the dark test room; booths blur behind."""
    sc = fresh("lab"); lab_room(sc); unit = booth_unit(sc); instance_grid(unit, 8, 1)
    cal = P.append_collection("PROP_ngaca.blend", "PROP_calendar")
    cr = bpy.data.objects["CAL_Root"]; cr.location = (0.55, 0.9, 0.62); cr.rotation_euler = (0, 0, deg(180 + 15))
    import np_build as C
    stool = C.prim("cyl", "LAB_CalStool", cal, vertices=32, radius=0.18, depth=0.62, location=(0.55, 0.9, 0.31))
    C.assign(stool, bpy.data.materials["NP_MirrorFrameWood"])
    piv = bpy.data.objects["CAL_FlipPivot"]
    key(piv, "rotation_euler", [(1, Euler((0, 0, 0))), (f(0.9), Euler((0, 0, 0))), (f(1.6), Euler((deg(-175), 0, 0)))])
    fl = [o for o in bpy.data.objects if o.name in ("CAL_FlipPage", "CAL_YearOld")]
    vis(fl, [(1, True), (f(1.6), False)])
    vis([bpy.data.objects["CAL_Year"]], [(1, False), (f(1.25), True)])   # 2010 only once the old page has lifted past it
    area_light("LIGHT_CalKey", (0.2, 0.2, 1.3), (0.55, 0.9, 0.72), 18, (1.0, 0.8, 0.55), 0.4)
    c = Vector((0.55, 0.9, 0.72)); d = Vector((-math.sin(deg(15)), -math.cos(deg(15)), 0))
    nrm = Vector((-math.sin(deg(15)), math.cos(deg(15)), 0))          # page normal (calendar yawed 195 deg)
    cam = camera(sc, sid, [(1, c + nrm * 0.78 + Vector((0, 0, 0.12)), c, 50), (n, c + nrm * 0.6 + Vector((0, 0, 0.07)), c, 50)],
                 dof="CAL_Year", fstop=1.8)
    # note: camera sits on the page side (calendar yawed 195 deg faces +Y)
    finish(sc, sid)


def SHOT_03B(sid, n):
    """'25 watt': macro on the bulb label, pull back and up to a row of booths with seated participants, timer running."""
    sc = fresh("lab"); lab_room(sc); unit = booth_unit(sc); instance_grid(unit, 10, 1)
    piv = bpy.data.objects["BOOTH_TimerHandPivot"]
    key(piv, "rotation_euler", [(1, Euler((0, 0, 0))), (n, Euler((0, 0, deg(-300))))])
    bulb = Vector((0, 0.05, 1.66))
    label = Vector((0, 0.068, 1.677))
    camera(sc, sid, [(1, label + Vector((0.04, 0.14, 0.004)), label, 60),
                     (f(2.2), bulb + Vector((0.4, 0.9, 0.25)), Vector((0.4, -0.3, 1.1)), 40),
                     (n, Vector((-1.2, 3.4, 2.9)), Vector((3.5, -0.5, 0.8)), 28)], dof="BOOTH_Bulb", fstop=2.2)
    cam = sc.camera
    cam.data.dof.focus_object = None
    cam.data.dof.focus_distance = 0.146; cam.data.dof.keyframe_insert("focus_distance", frame=1)
    cam.data.dof.focus_distance = 1.2; cam.data.dof.keyframe_insert("focus_distance", frame=f(2.2))
    cam.data.dof.focus_distance = 4.5; cam.data.dof.keyframe_insert("focus_distance", frame=n)
    finish(sc, sid)


def SHOT_04(sid, n):
    """'Kurang dari 1 menit': push-in on the reflection; its features start drifting, a one-frame flicker of another face."""
    sc = fresh("night"); bedroom(); kr = bpy.data.objects["KID_Root"]; kr["brow_worry"] = 0.4
    sync_reflection(own_root=True)
    feats = kid_parts("RKID", ("Eye", "Iris", "Pupil", "Catchlight", "Lid", "Lash"))
    for o in feats:
        s = 1 if ".L" in o.name else -1
        key(o, "delta_location", [(1, Vector((0, 0, 0))), (f(1.5), Vector((0, 0, 0))), (n, Vector((0.006 * s, 0, -0.008 * s)))])
    nose = kid_parts("RKID", ("Nose",)); mouth = kid_parts("RKID", ("Mouth",))
    for o in nose + mouth:
        key(o, "delta_location", [(1, Vector((0, 0, 0))), (f(1.5), Vector((0, 0, 0))), (n, Vector((0.008, 0, 0.004)))])
    masks = append_masks(["parent"])
    face_schedule(masks, [(1, None), (f(3.6), "parent"), (f(3.72), None)])
    camera(sc, sid, over_shoulder(sid, n, push=0.55, lens=(40, 50), side=0.28), dof="RKID_Head", fstop=2.8)
    finish(sc, sid)


def _mirror_front(sid, n, lens=55, dz=0.0, dx=0.0, dist=0.62, dolly=0.0):
    """Straight-on/3-4 close-up of the mirror (camera stands just behind the real kid's shoulder line)."""
    rh = Vector((MX, 2 * MIRROR_PLANE_Y - KID_STAND[1], 1.03))
    c0 = Vector((MX + 0.03 + dx, -1.3, 1.08 + dz))        # between the kid and the glass: nothing blocks the reflection
    return [(1, c0, rh, lens), (n, c0 + (rh - c0).normalized() * dolly, rh, lens)]


def SHOT_05(sid, n):
    """'beungeutna robah gede banget': reflection's head swells (pose-bone scale) - real head unchanged."""
    sc = fresh("night"); bedroom()
    sync_reflection(own_rig=True)
    rig = bpy.data.objects["RKID_Rig"]; pb = rig.pose.bones["head"]
    for fr, s in ((1, 1.0), (f(0.5), 1.0), (f(1.6), 1.55), (n, 1.6)):
        pb.scale = (s, s * 0.95, s); pb.keyframe_insert("scale", frame=fr)
    camera(sc, sid, _mirror_front(sid, n, lens=42, dolly=0.08))
    finish(sc, sid)


def SHOT_06(sid, n):
    """'muka kolotna': the reflection is a parent's face (low 3/4 angle for variety)."""
    sc = fresh("night"); bedroom(); sync_reflection()
    masks = append_masks(["parent"]); face_schedule(masks, [(1, "parent")])
    rh = Vector((MX, 2 * MIRROR_PLANE_Y - KID_STAND[1], 1.06))
    camera(sc, sid, [(1, (MX - 0.18, -1.3, 0.9), rh, 45), (n, (MX - 0.16, -1.32, 0.92), rh, 47)])
    finish(sc, sid)


def SHOT_07(sid, n):
    """'Nenek-nenek, anak kecil': grandma then baby; camera slightly dutched (tilted horizon via target offset)."""
    sc = fresh("night"); bedroom(); sync_reflection()
    masks = append_masks(["grandma", "baby"]); face_schedule(masks, [(1, "grandma"), (f(0.95), "baby")])
    camera(sc, sid, _mirror_front(sid, n, lens=52, dx=0.05, dz=0.03, dolly=0.06))
    sc.camera.rotation_mode = "XYZ"
    finish(sc, sid)


def SHOT_08(sid, n):
    """'ucing, babi, singa': three snap swaps, a small camera bump on each swap."""
    sc = fresh("night"); bedroom(); sync_reflection()
    masks = append_masks(["cat", "pig", "lion"])
    t1, t2 = 0.72, 1.48
    face_schedule(masks, [(1, "cat"), (f(t1), "pig"), (f(t2), "lion")])
    cam = camera(sc, sid, _mirror_front(sid, n, lens=58, dx=-0.04))
    for t in (t1, t2):
        shake(cam, f(t), f(t) + 9, amp=0.008)
    finish(sc, sid)


def SHOT_09(sid, n):
    """'anjing, goblok, bangsat' (subtitle censored in CapCut): dog, donkey, bedbug - visual puns, slight push-in."""
    sc = fresh("night"); bedroom(); sync_reflection()
    masks = append_masks(["dog", "donkey", "bedbug"])
    t1, t2 = 0.6, 1.22
    face_schedule(masks, [(1, "dog"), (f(t1), "donkey"), (f(t2), "bedbug")])
    cam = camera(sc, sid, _mirror_front(sid, n, lens=50, dx=0.06, dz=-0.02, dolly=0.07))
    for t in (t1, t2):
        shake(cam, f(t), f(t) + 9, amp=0.008)
    finish(sc, sid)


def SHOT_10(sid, n):
    """Climax: monster face fades in, kid recoils at 'INNAMAA SYUDUDUU!!' (wide over-shoulder, push + jolt)."""
    sc = fresh("night"); bedroom()
    kr = bpy.data.objects["KID_Root"]; t_scare = 1.65
    key(kr, "location", [(1, Vector(KID_STAND)), (f(t_scare), Vector(KID_STAND)), (f(t_scare + 0.25), Vector(KID_STAND) + Vector((0.03, 0.2, 0.02))),
                         (n, Vector(KID_STAND) + Vector((0.03, 0.22, 0.0)))])
    key(kr, '["brow_worry"]', [(1, 0.5), (f(t_scare), 0.6), (f(t_scare + 0.2), 1.0)])
    key(kr, '["mouth_open"]', [(1, 0.0), (f(t_scare), 0.0), (f(t_scare + 0.2), 0.8)])
    rig = bpy.data.objects["KID_Rig"]
    P.reset_pose("KID_Rig")
    for b in ("upperarm.L", "upperarm.R", "forearm.L", "forearm.R", "spine", "head"):
        pb = rig.pose.bones[b]; pb.rotation_mode = "QUATERNION"; pb.keyframe_insert("rotation_quaternion", frame=f(t_scare))
    P.aim_bone("spine", (0, 0.25, 1)); P.aim_bone("head", (0, 0.35, 1))
    for s, sg in (("L", 1), ("R", -1)):
        P.aim_bone(f"upperarm.{s}", (0.6 * sg, -0.3, 0.2)); P.aim_bone(f"forearm.{s}", (0.1 * sg, -0.3, 1))
    for b in ("upperarm.L", "upperarm.R", "forearm.L", "forearm.R", "spine", "head"):
        rig.pose.bones[b].keyframe_insert("rotation_quaternion", frame=f(t_scare + 0.22))
    sync_reflection()
    masks = append_masks(["monster"]); face_schedule(masks, [(1, None), (f(0.55), "monster")])
    rh = Vector((MX, 2 * MIRROR_PLANE_Y - KID_STAND[1], 1.05))
    cam = camera(sc, sid, [(1, (MX + 0.35, -0.2, 1.3), rh, 30), (f(t_scare), (MX + 0.3, -0.35, 1.25), rh, 32),
                           (n, (MX + 0.24, -0.45, 1.2), rh, 36)])
    shake(cam, f(t_scare), f(t_scare) + 24, amp=0.02, step=2)
    finish(sc, sid)


def SHOT_11(sid, n):
    """'Kabeh 50 orang': crane up over a 10 x 5 grid of booths - every participant leans back at once."""
    sc = fresh("lab"); lab_room(sc, length=12, depth=10, back_wall=False)
    unit = booth_unit(sc); instance_grid(unit, 10, 5)
    rig = bpy.data.objects["KID_Rig"]
    for b in ("spine", "head"):
        pb = rig.pose.bones[b]; pb.keyframe_insert("rotation_quaternion", frame=1); pb.keyframe_insert("rotation_quaternion", frame=f(3.6))
    P.aim_bone("spine", (0, 0.3, 1)); P.aim_bone("head", (0.1, 0.4, 1))
    for b in ("spine", "head"):
        rig.pose.bones[b].keyframe_insert("rotation_quaternion", frame=f(4.1))
    ctr = Vector((4.95, 3.8, 0.6))
    camera(sc, sid, [(1, (-1.4, -2.4, 2.4), (2.5, 1.0, 0.9), 30), (n, (-2.2, -3.4, 7.6), ctr, 26)])
    finish(sc, sid)


def SHOT_12(sid, n):
    """'saraf mata capek': from beside the mirror, push from the kid's face into one staring eye; lids grow heavy."""
    sc = fresh("night"); bedroom()
    kr = bpy.data.objects["KID_Root"]; kr["brow_worry"] = 0.2
    key(kr, '["eyes_open"]', [(1, 1.0), (f(3.0), 1.0), (n, 0.72)])
    sync_reflection()
    eye = W("ANCHOR_EyeL")
    camera(sc, sid, [(1, eye + Vector((0.16, -0.42, 0.05)), eye + Vector((-0.05, 0, -0.02)), 35),
                     (n, eye + Vector((0.03, -0.11, 0.012)), eye, 50)], dof="KID_Iris.L", fstop=2.4)
    finish(sc, sid)


def SHOT_13(sid, n):
    """'Detail muka lalaunan luntur': the reflection's eyes, nose, mouth and brows shrink away (Troxler-like fading)."""
    sc = fresh("night"); bedroom(); sync_reflection()
    for o in kid_parts("RKID", FEATURES):
        key(o, "scale", [(1, Vector(o.scale)), (f(0.3), Vector(o.scale)), (n, Vector(o.scale) * 0.02)])
    camera(sc, sid, _mirror_front(sid, n, lens=70, dolly=0.04))
    finish(sc, sid)


def SHOT_14(sid, n):
    """'otak ngegambar sendiri': features come back in the wrong places and drift like a puzzle being redrawn."""
    sc = fresh("night"); bedroom(); sync_reflection()
    import random
    rnd = random.Random(3)
    parts = kid_parts("RKID", FEATURES)
    for o in parts:
        base = Vector(o.scale)
        wrong = Vector((rnd.uniform(-0.05, 0.05), rnd.uniform(-0.01, 0.01), rnd.uniform(-0.05, 0.06)))
        key(o, "scale", [(1, base * 0.02), (f(0.6 + rnd.uniform(0, 1.0)), base * 1.2), (n, base)])
        key(o, "delta_location", [(1, wrong * 1.6), (f(2.6), wrong), (n, wrong * 0.5)])
        key(o, "delta_rotation_euler", [(1, Euler((0, rnd.uniform(-0.8, 0.8), 0))), (n, Euler((0, rnd.uniform(-0.3, 0.3), 0)))])
    rh = Vector((MX, 2 * MIRROR_PLANE_Y - KID_STAND[1], 1.03))
    camera(sc, sid, [(1, (MX - 0.12, -1.28, 1.1), rh, 58), (n, (MX + 0.12, -1.28, 1.08), rh, 62)])
    finish(sc, sid)


def SHOT_15(sid, n):
    """Random Arabic line ('Aina al-miftaahu?'): locked macro on a motorbike key on the vanity, mirror softly behind."""
    sc = fresh("night"); bedroom()
    P.append_collection("PROP_ngaca.blend", "PROP_key")
    k = bpy.data.objects["KEY_Root"]; k.location = W("ANCHOR_VanityKeySpot") + Vector((-0.1, -0.01, 0)); k.rotation_euler = (0, 0, deg(200))
    for o in bpy.data.objects:            # nobody at the mirror: the key alone (camera would clip the kid's arm)
        if o.name.startswith(("KID_", "RKID_")) and o.type == "MESH":
            o.hide_render = True
    sync_reflection()
    area_light("LIGHT_KeyGlint", (MX + 0.35, -1.25, 1.05), W("KEY_Root"), 5.0, (1.0, 0.85, 0.65), 0.2)
    kp = W("KEY_Root")
    camera(sc, sid, [(1, kp + Vector((0.12, 0.32, 0.14)), kp + Vector((-0.02, -0.02, 0.0)), 70),
                     (n, kp + Vector((0.115, 0.31, 0.138)), kp + Vector((-0.02, -0.02, 0.0)), 70)], dof="KEY_Fob", fstop=2.0)
    finish(sc, sid)


def _sit_floor(rig, root, loc, yaw):
    r = bpy.data.objects[root]
    P.reset_pose(rig)
    r.rotation_euler = (0, 0, yaw); r.location = Vector(loc) + Vector((0, 0, 0.06 - 0.58))
    bpy.context.view_layer.update()
    rot = Matrix.Rotation(yaw, 3, "Z")
    A = lambda b, d: P.aim_bone(b, rot @ Vector(d), rig)
    A("spine", (0, 0.1, 1)); A("neck", (0, 0, 1)); A("head", (0, -0.05, 1))
    for s, sg in (("L", 1), ("R", -1)):
        A(f"thigh.{s}", (0.62 * sg, -0.78, 0.06)); A(f"shin.{s}", (-0.88 * sg, -0.42, -0.04)); A(f"foot.{s}", (-0.3 * sg, -0.2, -1))   # cross-legged
        A(f"upperarm.{s}", (0.2 * sg, -0.35, -1)); A(f"forearm.{s}", (-0.05 * sg, -1, 0.05)); A(f"hand.{s}", (0, -1, -0.2))


def SHOT_16(sid, n):
    """'Dua manusia silih tatap': two kids sit cross-legged on the rug staring at each other; side-on slow dolly."""
    sc = fresh("night"); bedroom(mirror_world=False)
    append_kid("FKID")
    import np_build as C
    pj = C.principled("MAT_Friend_Pyjama", (0.12, 0.5, 0.45), rough=0.85)
    for o in bpy.data.objects:
        if o.name.startswith("FKID_") and o.type == "MESH":
            for i, m in enumerate(o.data.materials):
                if m and m.name.split(".")[0] in ("MAT_Kid_Shirt", "MAT_Kid_Pyjama"):
                    o.data.materials[i] = pj
    _sit_floor("KID_Rig", "KID_Root", (-0.6, -0.76, 0), deg(180))     # faces +Y
    _sit_floor("FKID_Rig", "FKID_Root", (-0.6, -0.02, 0), 0.0)          # faces -Y
    for nm in ("KID_Root", "FKID_Root"):
        r = bpy.data.objects[nm]
        key(r, '["brow_worry"]', [(1, 0.0), (f(3.5), 0.0), (f(5.0), 0.7)])
        key(r, '["eyes_open"]', [(1, 1.0), (n, 0.85)])
    bpy.data.objects["SET_Root"]["lamp_on"] = 0.35
    # over-the-shoulder from the vanity side (mirror behind camera, bed out of the line of sight):
    # back of our kid's head in the foreground, the friend's face staring back
    fh = Vector((-0.6, -0.02, 0.5))
    camera(sc, sid, [(1, (-1.02, -1.26, 0.78), fh, 30), (n, (-0.96, -1.14, 0.76), fh, 34)], dof="FKID_Head", fstop=2.8)
    finish(sc, sid)


def SHOT_17(sid, n):
    """'Coba tag babaturan': kid turns to the viewer and points straight at the lens (send-to-a-friend beat)."""
    sc = fresh("night"); bedroom(mirror_world=False)
    kr = bpy.data.objects["KID_Root"]; kr.location = (-0.2, -0.45, 0); kr.rotation_euler = (0, 0, deg(90))
    bpy.data.objects["SET_Root"]["lamp_on"] = 0.5
    rig = bpy.data.objects["KID_Rig"]; P.reset_pose("KID_Rig")
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"; pb.keyframe_insert("rotation_quaternion", frame=f(0.4))
    P.aim_bone("upperarm.R", (0.85, 0.15, 0.3)); P.aim_bone("forearm.R", (1, 0.05, 0.1)); P.aim_bone("hand.R", (1, 0, 0.05))
    for fn in ("finger2.R", "finger3.R", "finger4.R"):
        P.aim_bone(fn, (0.1, 0.4, -1))
    P.aim_bone("head", (0.05, 0, 1))
    for pb in rig.pose.bones:
        pb.keyframe_insert("rotation_quaternion", frame=f(1.0))
    key(kr, '["brow_worry"]', [(1, 0.0), (f(1.0), -0.6)])
    key(kr, '["eye_look_x"]', [(1, 0.0)])
    hd = W("ANCHOR_HeadCenter")
    camera(sc, sid, [(1, hd + Vector((1.15, 0.05, -0.05)), hd + Vector((0, 0, -0.12)), 35),
                     (n, hd + Vector((0.95, 0.02, -0.04)), hd + Vector((0, 0, -0.1)), 35)])
    area_light("LIGHT_FaceFill", hd + Vector((0.9, -0.5, 0.4)), hd, 10, (1.0, 0.85, 0.7), 0.6)
    finish(sc, sid)


def SHOT_18A(sid, n):
    """'eta lain jurig': calm, normal reflection; slow pull-back from the mirror to the whole quiet room."""
    sc = fresh("night"); bedroom()
    kr = bpy.data.objects["KID_Root"]; key(kr, '["brow_worry"]', [(1, 0.6), (n, 0.0)])
    sync_reflection()
    rh = Vector((MX, 2 * MIRROR_PLANE_Y - KID_STAND[1], 1.03))
    camera(sc, sid, [(1, (MX + 0.3, -0.5, 1.12), rh, 45), (n, (0.9, 0.6, 1.5), Vector((MX, -1.5, 1.0)), 28)])
    finish(sc, sid)


def SHOT_18B(sid, n):
    """'otak ngeusian nu leungit': studio brain glowing, slow orbit (reuses ASSET_neuro)."""
    sc = fresh("studio")
    w = bpy.data.worlds.new("WORLD_Studio"); sc.world = w
    if w.node_tree is None:
        w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.008, 0.01, 0.025, 1)
    for name, loc, e, c in (("Key", (2, -3, 3), 1200, (1, 0.95, 0.9)), ("Rim", (-3, 3, 2), 900, (0.5, 0.6, 1.0))):
        area_light(f"LIGHT_Studio{name}", loc, (0, 0, 0), e, c, 2.0)
    P.append_collection("ASSET_neuro.blend", "NEURO_brain")
    br = bpy.data.objects["BRAIN_Root"]; br.scale = (10, 10, 10); br.location = (0, 0, 0)
    if "dream_glow" in br.keys():
        key(br, '["dream_glow"]', [(1, 0.1), (f(1.2), 1.0), (n, 0.7)])
    tgt = Vector((0, 0.15, -0.2)); r = 4.2
    keys = []
    for i in range(5):
        a = deg(-70 + 40 * i / 4)
        keys.append((1 + int((n - 1) * i / 4), (r * math.cos(a), r * math.sin(a), 0.4), tgt, 40))
    camera(sc, sid, keys)
    finish(sc, sid)


def SHOT_18C(sid, n):
    """'Geus peuting mah sare': lamp clicks on, parent at the door, kid falls backwards onto the pillow (loops to bed/night)."""
    sc = fresh("lamp"); bedroom(mirror_world=False)
    P.append_collection("CHR_parent.blend", "CHR_parent")
    par = bpy.data.objects["PAR_Root"]; par.location = (-1.3, 0.85, 0); par.rotation_euler = (0, 0, deg(70)); par["smile"] = 0.0
    setr = bpy.data.objects["SET_Root"]
    key(setr, '["lamp_on"]', [(1, 0.0), (f(0.25), 0.0), (f(0.4), 1.0)])
    key(setr, '["moon"]', [(1, 1.0), (f(0.4), 0.6)])
    kr = bpy.data.objects["KID_Root"]
    P.place_kid_lying()
    lie_loc, lie_rot = kr.location.copy(), kr.rotation_euler.copy()
    stand = Vector((lie_loc.x, lie_loc.y, 0.5))
    key(kr, "location", [(1, stand), (f(3.4), stand), (f(4.2), lie_loc + Vector((0, 0, 0.04))), (f(4.4), lie_loc)])
    key(kr, "rotation_euler", [(1, Euler((0, 0, 0))), (f(3.4), Euler((0, 0, 0))), (f(4.2), lie_rot), (n, lie_rot)])
    key(kr, '["eye_look_x"]', [(1, 0.6), (f(3.0), 0.0)])
    key(kr, '["brow_worry"]', [(1, 0.7), (f(3.0), 0.3)])
    key(kr, '["eyes_open"]', [(1, 1.0), (f(4.6), 1.0), (f(5.1), 0.0)])
    camera(sc, sid, [(1, (1.55, -1.3, 1.6), (0.25, 0.65, 0.85), 22), (n, (1.45, -1.15, 1.5), (0.4, 0.8, 0.75), 24)])
    finish(sc, sid)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ids = argv or list(SHOTS)
    failed = []
    for sid in ids:
        try:
            globals()[sid](sid, N(sid))
        except Exception as ex:          # keep going; report at the end
            import traceback
            traceback.print_exc()
            failed.append(sid)
    print("FAILED:", failed)
