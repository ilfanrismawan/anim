"""Non-destructive helpers to bring assets into a shot/preview scene and pose the kid.
Assets are APPENDED from assets/*.blend (source files never modified)."""
import math, pathlib
import bpy
from mathutils import Vector

PROJECT = pathlib.Path(__file__).resolve().parents[1]
ASSETS = PROJECT / "assets"
deg = math.radians


def append_collection(blend_name, coll_name, link_to=None):
    path = str(ASSETS / blend_name)
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c == coll_name]
    coll = dst.collections[0]
    (link_to or bpy.context.scene.collection).children.link(coll)
    return coll


def set_world_from(blend_name, world_name):
    with bpy.data.libraries.load(str(ASSETS / blend_name), link=False) as (src, dst):
        dst.worlds = [w for w in src.worlds if w == world_name]
    bpy.context.scene.world = dst.worlds[0]


TILT = deg(8)


def reset_pose(rig_name="KID_Rig"):
    """Clear every pose-bone transform back to the rest pose (call before switching between pose presets)."""
    rig = bpy.data.objects[rig_name]
    for pb in rig.pose.bones:
        pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.rotation_euler = (0, 0, 0); pb.scale = (1, 1, 1)
    bpy.context.view_layer.update()   # head end raised on the pillow


def place_kid_lying(head_anchor="ANCHOR_SleepHead"):
    """KID_Root rotated onto its back (head toward +Y, face up), head centre on the bedroom pillow anchor."""
    root = bpy.data.objects["KID_Root"]
    reset_pose("KID_Rig")
    bpy.context.view_layer.update()
    a = bpy.data.objects[head_anchor].matrix_world.translation.copy()
    head_local = 1.01                      # head centre height in rest pose
    root.rotation_euler = (-math.pi / 2 + TILT, 0, 0)
    root.location = Vector((a.x, a.y - head_local * math.cos(TILT), a.z - 0.04 - head_local * math.sin(TILT)))
    bpy.context.view_layer.update()
    return root


def pose_bone(name, rot_xyz_deg):
    rig = bpy.data.objects["KID_Rig"]
    pb = rig.pose.bones[name]
    pb.rotation_mode = "XYZ"
    pb.rotation_euler = tuple(deg(v) for v in rot_xyz_deg)


def aim_bone(name, world_dir, rig_name="KID_Rig"):
    """Point a pose bone along a WORLD direction (minimal rotation from its rest direction).
    Call parents before children."""
    rig = bpy.data.objects[rig_name]
    bpy.context.view_layer.update()
    pb = rig.pose.bones[name]; b = pb.bone
    d = (rig.matrix_world.to_3x3().inverted() @ Vector(world_dir)).normalized()
    rest = (b.tail_local - b.head_local).normalized()
    q = rest.rotation_difference(d)
    m = q.to_matrix().to_4x4() @ b.matrix_local.to_3x3().to_4x4()
    m.translation = pb.head
    pb.matrix = m
    bpy.context.view_layer.update()


def twist_bone(name, angle_deg, rig_name="KID_Rig"):
    """Rotate a pose bone about its own long (Y) axis - turns heads/torsos without tilting them."""
    from mathutils import Matrix
    rig = bpy.data.objects[rig_name]
    bpy.context.view_layer.update()
    pb = rig.pose.bones[name]
    pb.matrix = pb.matrix @ Matrix.Rotation(deg(angle_deg), 4, "Y")
    bpy.context.view_layer.update()


def pose_hand_on_blanket(side="L"):
    """Lying kid: arm comes up out of the blanket and the hand rests palm-down on the belly (S03)."""
    s = 1 if side == "L" else -1
    aim_bone(f"upperarm.{side}", (0.15 * s, -0.7, 0.75))
    aim_bone(f"forearm.{side}", (-0.75 * s, -0.6, -0.05))
    aim_bone(f"hand.{side}", (-0.6 * s, -0.75, -0.25))
    for f in ("finger1", "finger2", "finger3", "finger4"):
        aim_bone(f"{f}.{side}", (-0.55 * s, -0.7, -0.45))
    aim_bone(f"thumb.{side}", (-0.2 * s, -0.9, -0.2))


# ---------------- sitting poses (S17 / S19) ----------------
def place_kid_sitting(hip_y=1.02, mattress_top=0.5):
    """Kid sitting up against the pillow, legs straight under the blanket, facing the bed foot (-Y)."""
    bpy.context.view_layer.update()
    root = bpy.data.objects["KID_Root"]; bx = bpy.data.objects["ANCHOR_SleepHead"].matrix_world.translation.x
    reset_pose("KID_Rig")
    root.rotation_euler = (0, 0, 0)
    root.location = (bx, hip_y, mattress_top + 0.06 - 0.58)
    bpy.context.view_layer.update()
    A = aim_bone
    A("spine", (0, 0.18, 1)); A("neck", (0, 0.05, 1)); A("head", (0, -0.05, 1))
    for s, sg in (("L", 1), ("R", -1)):
        A(f"thigh.{s}", (0.05 * sg, -1, -0.04)); A(f"shin.{s}", (0.02 * sg, -1, -0.02)); A(f"foot.{s}", (0.05 * sg, -0.35, 1))
        A(f"upperarm.{s}", (0.18 * sg, -0.15, -1)); A(f"forearm.{s}", (-0.15 * sg, -1, -0.15)); A(f"hand.{s}", (-0.2 * sg, -1, -0.3))
    return root


def place_parent_on_bed_edge(seat=(0.2, 0.62), mattress_top=0.5, reach_target=None):
    """Parent sits on the -X edge of the bed (thighs off the side, feet on the floor), torso turned to the kid.
    reach_target: world point for the right hand (e.g. the kid's lap)."""
    bpy.context.view_layer.update()
    root = bpy.data.objects["PAR_Root"]
    reset_pose("PAR_Rig")
    root.rotation_euler = (0, 0, deg(-90))                 # faces -X (off the bed side); character right = +Y
    root.location = (seat[0], seat[1], mattress_top + 0.05 - 0.93)
    bpy.context.view_layer.update()
    R = "PAR_Rig"; A = lambda b, d: aim_bone(b, d, R)
    A("spine", (0.12, 0.1, 1)); A("neck", (0.05, 0.05, 1)); A("head", (0.02, 0.02, 1))
    twist_bone("spine", -50, R); twist_bone("head", -75, R)            # torso + face turned toward the kid (+X+Y)
    for s, sg in (("L", -1), ("R", 1)):                     # L is toward -Y, R toward +Y
        A(f"thigh.{s}", (-1, 0.08 * sg, -0.05)); A(f"shin.{s}", (-0.12, 0.02 * sg, -1)); A(f"foot.{s}", (-1, 0, -0.1))
    A("upperarm.L", (-0.1, -0.25, -1)); A("forearm.L", (-0.6, 0.1, -0.5)); A("hand.L", (-0.5, 0.2, -0.6))
    if reach_target is not None:
        rig = bpy.data.objects[R]; bpy.context.view_layer.update()
        sh = rig.matrix_world @ rig.pose.bones["upperarm.R"].head
        t = Vector(reach_target); d = t - sh
        mid = sh + d * 0.5 + Vector((0, 0, -0.12))          # elbow drops a little below the line
        A("upperarm.R", mid - sh)
        bpy.context.view_layer.update()
        el = rig.matrix_world @ rig.pose.bones["forearm.R"].head
        A("forearm.R", t - el); A("hand.R", (t - el).normalized() + Vector((0, 0, -0.6)))
    return root
