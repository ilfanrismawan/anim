"""Pose/gait helpers for RIG_ant (Phase 4). Rotations are authored around WORLD axes at rest and converted
to each bone's local space, so the math does not depend on bone roll. Rig: head +Y, ground Z=0.
Tripod gait: A = front.L, mid.R, hind.L ; B = front.R, mid.L, hind.R (half a cycle apart)."""
import math

from mathutils import Quaternion, Vector

LEGS = ("front", "mid", "hind")
SIDES = (("L", 1), ("R", -1))
TRIPOD_A = {("front", "L"), ("mid", "R"), ("hind", "L")}


def _local_q(rig, bname, axis_world, angle):
    m = rig.data.bones[bname].matrix_local.to_3x3()
    ax = (m.inverted() @ Vector(axis_world)).normalized()
    return Quaternion(ax, angle)


def reset_pose(rig):
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION" if not pb.name.startswith(("mandible", "antenna_scape", "gaster")) else pb.rotation_mode
        if pb.rotation_mode == "QUATERNION":
            pb.rotation_quaternion = (1, 0, 0, 0)
        pb.location = (0, 0, 0)


def leg_dir(rig, lg, side):
    b = rig.data.bones[f"femur_{lg}.{side}"]
    d = (b.tail_local - b.head_local); d.z = 0
    return d.normalized()


def set_leg(rig, lg, side, swing=0.0, lift=0.0, flex=0.0, splay=0.0):
    """swing>0 moves the foot forward (+Y). lift>0 raises the femur. flex>0 bends the tibia down/in.
    splay>0 pushes the leg outward/down (gripping / dead pose)."""
    s = 1 if side == "L" else -1
    d = leg_dir(rig, lg, side)
    up_axis = d.cross(Vector((0, 0, 1)))  # rotating about this lifts the leg
    fb = f"femur_{lg}.{side}"
    q = _local_q(rig, fb, (0, 0, 1), s * swing) @ _local_q(rig, fb, up_axis, lift - 0.5 * splay)
    rig.pose.bones[fb].rotation_quaternion = q
    tb = f"tibia_{lg}.{side}"
    rig.pose.bones[tb].rotation_quaternion = _local_q(rig, tb, up_axis, -flex + 0.3 * splay)
    ta = f"tarsus_{lg}.{side}"
    rig.pose.bones[ta].rotation_quaternion = _local_q(rig, ta, up_axis, -0.4 * flex)


def set_rot(rig, bname, axis_world, angle):
    rig.pose.bones[bname].rotation_quaternion = _local_q(rig, bname, axis_world, angle)


def set_loc(rig, bname, vec_world):
    m = rig.data.bones[bname].matrix_local.to_3x3()
    rig.pose.bones[bname].location = m.inverted() @ Vector(vec_world)


def gait(rig, phase, amp=0.32, lift=0.35, jitter=None, body_roll=0.0):
    """phase in cycles (float). jitter: dict (lg, side) -> (d_amp, d_phase) for erratic walking."""
    for lg in LEGS:
        for side, s in SIDES:
            off = 0.0 if (lg, side) in TRIPOD_A else 0.5
            da, dp = (jitter or {}).get((lg, side), (0.0, 0.0))
            ph = 2 * math.pi * (phase + off + dp)
            a = amp * (1 + da)
            set_leg(rig, lg, side, swing=a * math.sin(ph), lift=lift * max(0.0, math.cos(ph)), flex=0.15 * max(0.0, math.cos(ph)))
    # body bob twice per cycle and a small roll
    set_rot(rig, "body", (0, 1, 0), body_roll + 0.03 * math.sin(4 * math.pi * phase))


def key_all(rig, frame, props=()):
    for pb in rig.pose.bones:
        if pb.rotation_mode == "QUATERNION":
            pb.keyframe_insert("rotation_quaternion", frame=frame)
        if pb.name == "root":
            pb.keyframe_insert("location", frame=frame)
    for p in props:
        rig.keyframe_insert(f'["{p}"]', frame=frame)


def noise1(x, seed=0.0):
    """Cheap deterministic smooth noise in [-1, 1] (sum of incommensurate sines)."""
    return (math.sin(x * 1.7 + seed) * 0.5 + math.sin(x * 3.1 + seed * 2.3) * 0.3 + math.sin(x * 5.3 + seed * 0.7) * 0.2)
