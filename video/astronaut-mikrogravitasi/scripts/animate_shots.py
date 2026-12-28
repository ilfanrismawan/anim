"""Subject animation (behavior phase). Opens scenes/shots/SHOT_XX.blend (phase 7, left untouched) and saves an
animated copy to scenes/shots_anim/SHOT_XX.blend. All motion is keyframed (deterministic, no simulation).
Usage: blender -b --factory-startup --python animate_shots.py -- [SHOT_01 ...]"""
import math, pathlib, sys
import bpy
from mathutils import Matrix, Quaternion, Vector

PROJ = pathlib.Path(__file__).resolve().parents[1]
SRC, DST = PROJ / "scenes" / "shots", PROJ / "scenes" / "shots_anim"
G = 9.81
V_ORBIT = 7660.0
R_ORBIT_M = (6371.0 + 420.0) * 1000.0
TIME_LAPSE_ORBIT = 60.0          # same user-approved factor as SHOT_11, applied to orbit-path shots
deg = math.radians


def open_shot(sid):
    bpy.ops.wm.open_mainfile(filepath=str(SRC / f"{sid}.blend"))
    sc = bpy.context.scene
    m = {mk.name: mk.frame for mk in sc.timeline_markers}
    return sc, sc.frame_start, sc.frame_end, m


def save_shot(sc, sid, notes):
    sc["animation_notes"] = notes
    DST.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(DST / f"{sid}.blend"), relative_remap=True, compress=True, copy=True)
    print("ANIM_SAVED", sid, notes)


class Interp:
    def __init__(self, kind):
        self.kind = kind
    def __enter__(self):
        p = bpy.context.preferences.edit
        self.old = p.keyframe_new_interpolation_type
        p.keyframe_new_interpolation_type = self.kind
    def __exit__(self, *a):
        bpy.context.preferences.edit.keyframe_new_interpolation_type = self.old


def key_loc_rot(o, f, loc=None, rot=None):
    if loc is not None:
        o.location = loc; o.keyframe_insert("location", frame=f)
    if rot is not None:
        o.rotation_euler = rot; o.keyframe_insert("rotation_euler", frame=f)


def drift(name, f0, f1, dloc, drot):
    """Slow constant drift + tumble of a PLACE empty (residual velocity relative to the cabin)."""
    o = bpy.data.objects[name]
    l0, r0 = o.location.copy(), Vector(o.rotation_euler)
    with Interp("LINEAR"):
        key_loc_rot(o, f0, l0, r0)
        key_loc_rot(o, f1, l0 + Vector(dloc), r0 + Vector(drot))


def pose_sway(rig_name, f0, f1, amp_deg=4.0, bones=None, phase=0.0):
    """Gentle relaxed floating sway: small quaternion offsets on top of the stored pose (3 keys, eased)."""
    rig = bpy.data.objects[rig_name]
    bones = bones or ["upperarm.L", "upperarm.R", "forearm.L", "forearm.R", "head", "shin.L", "shin.R"]
    fm = (f0 + f1) // 2
    for i, bn in enumerate(bones):
        pb = rig.pose.bones[bn]
        pb.rotation_mode = "QUATERNION"
        q0 = pb.rotation_quaternion.copy()
        s = math.sin(phase + i * 1.7)
        for f, k in ((f0, -0.5), (fm, 1.0), (f1, -0.3)):
            pb.rotation_quaternion = q0 @ Quaternion((1, 0, 0), deg(amp_deg * k * s))
            pb.keyframe_insert("rotation_quaternion", frame=f)


def key_prop(obj, prop, frames_vals):
    for f, v in frames_vals:
        obj[prop] = v
        obj.keyframe_insert(f'["{prop}"]', frame=f)


# --------------------------------------------------------------------------- cabin shots
CABIN = {
    # sid: (astro dloc, astro drot deg, sway phase, props {name: (dloc, drot deg)}, wobble)
    "SHOT_01": ((0.06, 0.0, 0.05), (0, 4, 10), 0.0,
                {"PLACE_PROP_Pen_Root": ((-0.08, 0.03, 0.04), (40, 90, 20)),
                 "PLACE_PROP_Notebook_Root": ((-0.05, -0.02, 0.06), (15, -25, 30)),
                 "PLACE_PROP_WaterBlob_Root": ((0.03, -0.03, -0.02), (0, 0, 30))}, 0.4),
    "SHOT_05": ((0.0, 0.0, 0.04), (2, 0, 3), 1.0,
                {"PLACE_PROP_Pen_Root": ((0.05, -0.04, 0.05), (60, 20, 40)),
                 "PLACE_PROP_Notebook_Root": ((-0.04, 0.03, 0.03), (10, 20, 25)),
                 "PLACE_PROP_WaterBlob_Root": ((0.02, 0.0, 0.03), (0, 0, 20))}, 0.3),
    "SHOT_10": ((-0.04, 0.03, 0.05), (-3, 5, 12), 2.0,
                {"PLACE_PROP_Pen_Root": ((0.06, 0.05, 0.05), (90, 30, 60)),
                 "PLACE_PROP_Notebook_Root": ((0.04, -0.03, 0.06), (25, 35, -20)),
                 "PLACE_PROP_WaterBlob_Root": ((-0.04, 0.02, 0.03), (0, 0, 25))}, 0.5),
    "SHOT_15": ((0.03, -0.02, 0.06), (0, -4, 8), 3.0,
                {"PLACE_PROP_Pen_Root": ((-0.05, 0.03, -0.03), (30, 70, 10)),
                 "PLACE_PROP_Notebook_Root": ((0.06, 0.0, -0.03), (40, 10, 20)),
                 "PLACE_PROP_WaterBlob_Root": ((0.03, 0.03, 0.02), (0, 0, 25))}, 0.4),
    "SHOT_16": ((0.0, 0.0, 0.015), (0, 0, 2), 4.0,
                {"PLACE_PROP_Pen_Root": ((0.03, -0.02, 0.02), (25, 60, 15)),
                 "PLACE_PROP_Notebook_Root": ((0.04, 0.02, -0.02), (15, 20, 25)),
                 "PLACE_PROP_WaterBlob_Root": ((0.0, 0.0, 0.006), (0, 0, 15))}, 0.7),
}


def animate_cabin(sid):
    sc, a, b, m = open_shot(sid)
    dloc, drot, ph, props, wob = CABIN[sid]
    drift("PLACE_ASTRO_Root", a, b, dloc, [deg(v) for v in drot])
    pose_sway("ASTRO_Rig", a, b, amp_deg=3.5 if sid != "SHOT_16" else 2.0, phase=ph)
    for n, (dl, dr) in props.items():
        drift(n, a, b, dl, [deg(v) for v in dr])
    blob = bpy.data.objects["PROP_WaterBlob_Root"]
    key_prop(blob, "wobble", [(a, wob * 0.4), ((a + b) // 2, wob), (b, wob * 0.6)])
    save_shot(sc, sid, "Astronaut and props drift/tumble slowly relative to the cabin (shared free fall); water blob wobbles.")


# --------------------------------------------------------------------------- elevator shots
FALL_START_LOCAL = 64          # word "jatuh" in SHOT_06 (VO-aligned)
HOLD_DIRS = {"upperarm.R": (-0.12, -0.55, -0.82), "forearm.R": (-0.05, -0.97, 0.15), "hand.R": (0.0, -1.0, 0.05)}
NBP_KEYS = {}


def capture_pose(rig):
    return {pb.name: pb.rotation_quaternion.copy() for pb in rig.pose.bones}


def aim(rig, bname, d):
    pb = rig.pose.bones[bname]; bn = pb.bone
    bpy.context.view_layer.update()
    q = (bn.tail_local - bn.head_local).normalized().rotation_difference(Vector(d).normalized())
    mat = q.to_matrix().to_4x4() @ bn.matrix_local.to_3x3().to_4x4()
    mat.translation = pb.head
    pb.matrix = mat
    bpy.context.view_layer.update()


def set_pose(rig, qs):
    for n, q in qs.items():
        rig.pose.bones[n].rotation_mode = "QUATERNION"
        rig.pose.bones[n].rotation_quaternion = q
    bpy.context.view_layer.update()


def key_pose(rig, qs, f):
    set_pose(rig, qs)
    for n in qs:
        rig.pose.bones[n].keyframe_insert("rotation_quaternion", frame=f)


def elevator_poses(rig):
    nbp = capture_pose(rig)
    stand = {n: Quaternion() for n in nbp}
    set_pose(rig, stand)
    for bn, d in HOLD_DIRS.items():
        aim(rig, bn, d)
    hold = capture_pose(rig)
    set_pose(rig, nbp)
    return nbp, hold


def shaft_stream(z_lo=-140.0, z_hi=24.0, beam_step=3.5):
    """Shot-local streaming shaft (car frame of reference). The linked shaft contains pit/top slabs that would pass
    through the car, so it is hidden here and replaced by open-ended walls with beams every 3.5 m as motion cues."""
    src = bpy.data.objects["SETI_ELEV_Shaft"]
    src.hide_render = src.hide_viewport = True
    coll = bpy.data.collections.new("SHAFT_Stream"); bpy.context.scene.collection.children.link(coll)
    mover = bpy.data.objects.new("SHAFT_Mover", None); mover.empty_display_type = "ARROWS"; coll.objects.link(mover)
    def mat(name, col, rough, metal=0.0):
        m = bpy.data.materials.new(name); m.use_nodes = True
        bsdf = m.node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Base Color"].default_value = (*col, 1); bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        return m
    conc = mat("MAT_Stream_Concrete", (0.4, 0.39, 0.38), 0.92)
    steel = mat("MAT_Stream_Beam", (0.22, 0.24, 0.27), 0.5, 0.8)
    rail = mat("MAT_Stream_Rail", (0.6, 0.61, 0.63), 0.35, 1.0)
    def box(name, loc, dims, m):
        me = bpy.data.meshes.new(name)
        import bmesh
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(name, me); coll.objects.link(o)
        o.location, o.scale = loc, dims; o.data.materials.append(m); o.parent = mover
        return o
    H = z_hi - z_lo; zc = (z_hi + z_lo) / 2
    SW, SD = 2.2, 2.1
    box("STREAM_WallBack", (0, SD / 2 + 0.1, zc), (SW + 0.4, 0.2, H), conc)
    for sgn in (1, -1):
        box(f"STREAM_WallSide{sgn:+d}", (sgn * (SW / 2 + 0.1), 0, zc), (0.2, SD + 0.4, H), conc)
        box(f"STREAM_Rail{sgn:+d}", (sgn * 1.0, 0, zc), (0.05, 0.1, H), rail)
    n = int(H // beam_step)
    for i in range(n + 1):
        z = z_lo + i * beam_step
        for sgn in (1, -1):
            box(f"STREAM_BeamSide{sgn:+d}_{i}", (sgn * (SW / 2 - 0.05), 0, z), (0.1, SD, 0.16), steel)
        box(f"STREAM_BeamBack_{i}", (0, SD / 2 - 0.05, z), (SW, 0.1, 0.16), steel)
    mover["note"] = "Shot-local streaming shaft walls (no pit/top), moved up by 0.5 g t^2 in the car frame"
    return mover


def key_free_fall(mover, f_start, f_end, t_offset=0.0):
    """Car frame of reference: shaft moves UP by 0.5 g t^2 (baked per frame, linear between)."""
    with Interp("LINEAR"):
        for f in range(f_start, f_end + 1):
            t = max(0.0, (f - f_start) / 30.0) + t_offset
            mover.location = (0, 0, 0.5 * G * t * t)
            mover.keyframe_insert("location", frame=f)


def hand_world(rig, side="R"):
    bpy.context.view_layer.update()
    pb = rig.pose.bones[f"hand.{side}"]
    return rig.matrix_world @ ((pb.head + pb.tail) / 2)


def animate_shot06():
    sid = "SHOT_06"
    sc, a, b, m = open_shot(sid)
    rig = bpy.data.objects["ASTRO_Rig"]
    kid = bpy.data.objects["PLACE_ASTRO_Root"]
    ball = bpy.data.objects["PLACE_BALL_Root"]
    nbp, hold = elevator_poses(rig)
    fs = FALL_START_LOCAL
    # standing on the floor: soles at z = 4.0 (place scale 0.8, pivot offset -0.95)
    kid.location = (kid.location.x, kid.location.y, 4.0 + 0.95 * 0.8 + 0.004)
    key_pose(rig, hold, a); key_pose(rig, hold, fs)
    key_pose(rig, nbp, fs + 50)                       # body relaxes once weightless
    set_pose(rig, hold)
    hw = hand_world(rig)
    ball_rest = hw + Vector((0.0, -0.02, 0.11 * 1.0 + 0.03))
    with Interp("BEZIER"):
        key_loc_rot(kid, a, kid.location.copy(), kid.rotation_euler.copy())
        key_loc_rot(kid, fs, kid.location.copy(), kid.rotation_euler.copy())
        key_loc_rot(kid, b, kid.location + Vector((0, 0, 0.05)), Vector(kid.rotation_euler) + Vector((0, 0, deg(-6))))
    with Interp("LINEAR"):
        key_loc_rot(ball, a, ball_rest, (0, 0, 0))
        key_loc_rot(ball, fs, ball_rest, (0, 0, 0))
        key_loc_rot(ball, b, ball_rest + Vector((-0.07, -0.03, 0.02)), (deg(25), deg(10), deg(40)))
    mover = shaft_stream()
    key_free_fall(mover, fs, b)
    sc["fall"] = f"free fall from frame {fs} (word 'jatuh'); car frame of reference, shaft streams upward"
    save_shot(sc, sid, "Kid holds ball; at 'jatuh' the car free-falls (shaft streams up), ball stays beside the hand, body relaxes.")
    return ball_rest, (b - fs) / 30.0


def animate_shot07(ball_rest, t_fall_before):
    sid = "SHOT_07"
    sc, a, b, m = open_shot(sid)
    rig = bpy.data.objects["ASTRO_Rig"]
    kid = bpy.data.objects["PLACE_ASTRO_Root"]
    ball = bpy.data.objects["PLACE_BALL_Root"]
    kid.location = (kid.location.x, kid.location.y, 4.0 + 0.95 * 0.8 + 0.004 + 0.05)
    kid.rotation_euler = (0, 0, deg(-15 - 6))
    p0 = ball_rest + Vector((-0.07, -0.03, 0.02))
    with Interp("LINEAR"):
        key_loc_rot(ball, a, p0, (deg(25), deg(10), deg(40)))
        key_loc_rot(ball, b, p0 + Vector((-0.09, -0.03, 0.025)), (deg(55), deg(20), deg(95)))
        key_loc_rot(kid, a, kid.location.copy(), kid.rotation_euler.copy())
        key_loc_rot(kid, b, kid.location + Vector((0, 0, 0.02)), Vector(kid.rotation_euler) + Vector((0, 0, deg(-3))))
    pose_sway("ASTRO_Rig", a, b, amp_deg=3.0, bones=["forearm.R", "hand.R", "head", "upperarm.L"], phase=0.5)
    mover = shaft_stream()
    key_free_fall(mover, a, b, t_offset=t_fall_before)
    # reframe the close-up on ball + kid (camera is shot-local; keeps both in frame for the whole shot)
    bpy.context.view_layer.update()
    sc.frame_set(a)
    chest = rig.matrix_world @ rig.pose.bones["spine"].tail
    mid = (p0 + chest) / 2 + Vector((0, 0, -0.05))
    cam = sc.camera; tgt = bpy.data.objects[cam.name + "_Target"]
    cam.location = mid + Vector((-0.15, -1.35, 0.35)); tgt.location = mid
    cam.data.lens = 32
    save_shot(sc, sid, "Fall continues; ball floats and spins slowly beside the kid's hand.")
    return p0 + Vector((-0.09, -0.03, 0.025))


def animate_shot08(ball_end):
    sid = "SHOT_08"
    sc, a, b, m = open_shot(sid)
    kid = bpy.data.objects["PLACE_ASTRO_Root"]
    ball = bpy.data.objects["PLACE_BALL_Root"]
    kid.location = (kid.location.x, kid.location.y, 4.0 + 0.95 * 0.8 + 0.004 + 0.07)
    kid.rotation_euler = (0, 0, deg(-15 - 9))
    ball.location = ball_end
    ball.rotation_euler = (deg(55), deg(20), deg(95))
    sc["freeze"] = "Time-frozen moment (perumpamaan): subjects held still while the camera pulls back"
    save_shot(sc, sid, "Frozen moment: kid and ball held at the end state of SHOT_07; only the camera pulls back.")


# --------------------------------------------------------------------------- orbit shots
def earth_turn(sc, a, b, time_lapse):
    earth = bpy.data.objects["EARTH_Root"]
    if earth.parent and earth.parent.name == "ORBIT_EarthTurn":
        return None
    coll = earth.users_collection[0]
    pivot = bpy.data.objects.new("ORBIT_EarthTurn", None)
    coll.objects.link(pivot)
    pivot.location = earth.location.copy()
    earth.parent = pivot
    earth.location = (0, 0, 0)
    ang = V_ORBIT * ((b - a) / 30.0) * time_lapse / R_ORBIT_M
    with Interp("LINEAR"):
        key_loc_rot(pivot, a, rot=(0, 0, 0))
        key_loc_rot(pivot, b, rot=(0, -ang, 0))
    pivot["time_lapse"] = time_lapse
    return ang


def animate_near(sid):
    sc, a, b, m = open_shot(sid)
    ang = earth_turn(sc, a, b, 1.0)
    save_shot(sc, sid, f"Earth turns under station at true orbital rate ({math.degrees(ang):.3f} deg over shot).")


RING_TILT = deg(28)
FOLLOW = {"SHOT_04": True, "SHOT_09": True, "SHOT_12": False, "SHOT_14": False, "SHOT_18": True}


def animate_orbit_scale(sid):
    sc, a, b, m = open_shot(sid)
    st = bpy.data.objects["SETI_Station"]
    coll = st.users_collection[0]
    tilt = bpy.data.objects.new("ORBIT_RingTilt", None); coll.objects.link(tilt)
    tilt.rotation_euler = (RING_TILT, 0, 0)
    spin = bpy.data.objects.new("ORBIT_StationSpin", None); coll.objects.link(spin)
    spin.parent = tilt
    bpy.context.view_layer.update()
    movers = [st]
    if FOLLOW[sid]:
        cam = sc.camera
        movers += [cam, bpy.data.objects[cam.name + "_Target"]]
    for o in movers:
        o.parent = spin
        o.matrix_parent_inverse = spin.matrix_world.inverted()
    omega = V_ORBIT / R_ORBIT_M * TIME_LAPSE_ORBIT
    ang = omega * (b - a) / 30.0
    with Interp("LINEAR"):
        key_loc_rot(spin, a, rot=(0, 0, 0))
        key_loc_rot(spin, b, rot=(0, 0, ang))
    spin["time_lapse"] = TIME_LAPSE_ORBIT
    sc["time_lapse"] = f"x{TIME_LAPSE_ORBIT:.0f}"
    mode = "camera follows station" if FOLLOW[sid] else "camera fixed, station travels along ring"
    save_shot(sc, sid, f"Station marker travels {math.degrees(ang):.1f} deg along the orbit ring (time-lapse x60); {mode}.")


def copy_unchanged(sid, note):
    sc, a, b, m = open_shot(sid)
    save_shot(sc, sid, note)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ids = set(argv) or {f"SHOT_{i:02d}" for i in range(1, 19)}
    for sid in sorted(ids & set(CABIN)):
        animate_cabin(sid)
    if ids & {"SHOT_06", "SHOT_07", "SHOT_08"}:
        ball_rest, tf = animate_shot06()
        ball_end = animate_shot07(ball_rest, tf)
        animate_shot08(ball_end)
    for sid in sorted(ids & {"SHOT_02", "SHOT_03", "SHOT_13", "SHOT_17"}):
        animate_near(sid)
    if "SHOT_11" in ids:
        copy_unchanged("SHOT_11", "Phase-7 time-lapse x60 Earth turn kept as the subject motion.")
    for sid in sorted(ids & set(FOLLOW)):
        animate_orbit_scale(sid)


main()
