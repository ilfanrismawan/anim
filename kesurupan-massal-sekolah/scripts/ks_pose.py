"""Non-destructive helpers to bring assets into a shot scene and pose the characters (kid + villagers + parent).
Assets are APPENDED from assets/*.blend or other projects (sources never modified).
Directions passed to the pose presets are CHARACTER-LOCAL: x = character's left, -y = forward, z = up.
(Characters face -Y in their rest pose; KID_Eye.L sits at +X.)"""
import math
import pathlib

import bpy
from mathutils import Matrix, Vector

PROJECT = pathlib.Path(__file__).resolve().parents[1]
ASSETS = PROJECT / "assets"
KT = PROJECT.parent / "ketindihan" / "assets"
BALL = PROJECT.parent / "astronaut-mikrogravitasi" / "assets" / "ball.blend"
deg = math.radians


def append_collection(blend, coll_name, link_to=None):
    blend = pathlib.Path(blend)
    if not blend.is_absolute():
        blend = ASSETS / blend
    with bpy.data.libraries.load(str(blend), link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c == coll_name]
    coll = dst.collections[0]
    (link_to or bpy.context.scene.collection).children.link(coll)
    return coll


def append_world(blend, world_name=None):
    with bpy.data.libraries.load(str(ASSETS / blend), link=False) as (src, dst):
        dst.worlds = [w for w in src.worlds if world_name is None or w == world_name][:1]
    bpy.context.scene.world = dst.worlds[0]


def ob(name):
    return bpy.data.objects[name]


def W(name):
    bpy.context.view_layer.update()
    return bpy.data.objects[name].matrix_world.translation.copy()


def reset_pose(rig_name):
    rig = ob(rig_name)
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
    bpy.context.view_layer.update()


def aim_bone(rig_name, name, world_dir):
    """Point a pose bone along a WORLD direction (minimal rotation from its rest direction). Parents first."""
    rig = ob(rig_name)
    bpy.context.view_layer.update()
    pb = rig.pose.bones[name]; b = pb.bone
    d = (rig.matrix_world.to_3x3().inverted() @ Vector(world_dir)).normalized()
    rest = (b.tail_local - b.head_local).normalized()
    q = rest.rotation_difference(d)
    m = q.to_matrix().to_4x4() @ b.matrix_local.to_3x3().to_4x4()
    m.translation = pb.head
    pb.matrix = m
    bpy.context.view_layer.update()


def twist_bone(rig_name, name, angle_deg):
    rig = ob(rig_name)
    bpy.context.view_layer.update()
    pb = rig.pose.bones[name]
    pb.matrix = pb.matrix @ Matrix.Rotation(deg(angle_deg), 4, "Y")
    bpy.context.view_layer.update()


class Poser:
    """Pose a character with character-local directions. pre = 'KID' | 'PAR' | 'VIL1'..'VIL3'."""

    def __init__(self, pre):
        self.pre = pre; self.rig = f"{pre}_Rig"; self.root = ob(f"{pre}_Root")

    def L(self, v):
        return self.root.matrix_world.to_3x3() @ Vector(v)

    def aim(self, bone, v):
        aim_bone(self.rig, bone, self.L(v))

    def place(self, loc, yaw_deg=0.0):
        """Feet on loc; yaw 0 = facing -Y, 180 = facing +Y (down the gang)."""
        self.root.location = Vector(loc); self.root.rotation_euler = (0, 0, deg(yaw_deg))
        bpy.context.view_layer.update()

    def key(self, frame):
        rig = ob(self.rig)
        for pb in rig.pose.bones:
            pb.keyframe_insert("rotation_quaternion", frame=frame)
        self.root.keyframe_insert("location", frame=frame); self.root.keyframe_insert("rotation_euler", frame=frame)

    # ---------------- presets ----------------
    def stand(self, arms_out=0.12, look_down=0.0):
        reset_pose(self.rig)
        A = self.aim
        A("spine", (0, 0, 1)); A("neck", (0, -0.02, 1)); A("head", (0, -look_down, 1))
        for s, sg in (("L", 1), ("R", -1)):
            A(f"upperarm.{s}", (arms_out * sg, 0.02, -1)); A(f"forearm.{s}", (0.05 * sg, -0.12, -1)); A(f"hand.{s}", (0.03 * sg, -0.1, -1))
            A(f"thigh.{s}", (0.04 * sg, 0, -1)); A(f"shin.{s}", (0.02 * sg, 0.02, -1))

    def stride(self, phase, amp=1.0, lean=0.18, arms=1.0):
        """Run/walk key pose. phase 0 = left leg forward, 1 = right leg forward. amp ~1 run, ~0.55 walk."""
        reset_pose(self.rig)
        A = self.aim
        A("spine", (0, -lean, 1)); A("neck", (0, -lean * 0.5, 1)); A("head", (0, -0.05, 1))
        for s, sg in (("L", 1), ("R", -1)):
            fwd = (phase == 0) == (s == "L")
            if fwd:
                A(f"thigh.{s}", (0.03 * sg, -0.75 * amp, -0.75)); A(f"shin.{s}", (0.02 * sg, 0.1 * amp, -1))
                A(f"upperarm.{s}", (0.14 * sg, 0.45 * arms, -0.9)); A(f"forearm.{s}", (0.06 * sg, -0.15 * arms, -1))
            else:
                A(f"thigh.{s}", (0.03 * sg, 0.45 * amp, -0.9)); A(f"shin.{s}", (0.02 * sg, 0.95 * amp, -0.6 if amp > 0.8 else -0.85))
                A(f"upperarm.{s}", (0.14 * sg, -0.5 * arms, -0.85)); A(f"forearm.{s}", (0.05 * sg, -0.95 * arms, -0.1 if arms > 0.8 else -0.6))
            A(f"hand.{s}", (0.04 * sg, -0.3, -1))

    def sit_hug_knees(self, head_down=0.35, curl=0.0):
        """Sitting on the ground hugging the knees (S09, S10, S16, S17). Call AFTER place(); lowers the root."""
        reset_pose(self.rig)
        A = self.aim
        A("spine", (0, -0.3 - 0.4 * curl, 1)); A("neck", (0, -0.3 - 0.3 * curl, 1)); A("head", (0, -head_down - 0.5 * curl, 1))
        for s, sg in (("L", 1), ("R", -1)):
            A(f"thigh.{s}", (0.12 * sg, -0.85, 0.55)); A(f"shin.{s}", (0.0, -0.08, -1)); A(f"foot.{s}", (0.05 * sg, -1, -0.1))
            A(f"upperarm.{s}", (0.25 * sg, -0.75, -0.55)); A(f"forearm.{s}", (-0.75 * sg, -0.55, 0.15)); A(f"hand.{s}", (-0.8 * sg, -0.3, 0.1))

    def sit_chair(self, seat_world, yaw_deg=180.0, lean=0.12, arms_on_desk=True, head=(0, -0.12, 1), seat_h=0.445):
        """Duduk di kursi kelas (kesurupan-massal-sekolah). seat_world = posisi anchor SEAT_* (dunia).
        Root diletakkan supaya pangkal paha (head tulang thigh) berada ~7 cm di atas dudukan."""
        self.place((seat_world[0], seat_world[1], 0.0), yaw_deg)
        reset_pose(self.rig)
        A = self.aim
        A("spine", (0, -lean, 1)); A("neck", (0, -lean * 0.6, 1)); A("head", head)
        for s, sg in (("L", 1), ("R", -1)):
            A(f"thigh.{s}", (0.08 * sg, -1, 0.04)); A(f"shin.{s}", (0.03 * sg, -0.12, -1)); A(f"foot.{s}", (0.05 * sg, -1, -0.15))
            if arms_on_desk:
                A(f"upperarm.{s}", (0.22 * sg, -0.55, -0.7)); A(f"forearm.{s}", (-0.35 * sg, -1, 0.08)); A(f"hand.{s}", (-0.2 * sg, -1, 0.0))
            else:
                A(f"upperarm.{s}", (0.15 * sg, -0.1, -1)); A(f"forearm.{s}", (0.05 * sg, -1, -0.3))
        bpy.context.view_layer.update()
        rig = ob(self.rig)
        hip = rig.matrix_world @ rig.pose.bones["thigh.L"].head
        back = self.L((0, 1, 0)).normalized() * 0.05            # sedikit ke belakang (ke arah sandaran)
        self.root.location = Vector((seat_world[0], seat_world[1], 0.0)) + Vector((back.x, back.y, seat_h + 0.07 - hip.z))
        bpy.context.view_layer.update()

    def reach_down(self, amount=1.0):
        """Bending to pick something up from the ground in front (S20)."""
        reset_pose(self.rig)
        A = self.aim
        A("spine", (0, -0.85 * amount, 1 - 0.45 * amount)); A("neck", (0, -0.9 * amount, 0.6)); A("head", (0, -0.9 * amount, 0.5))
        for s, sg in (("L", 1), ("R", -1)):
            A(f"upperarm.{s}", (0.15 * sg, -0.55 * amount, -1)); A(f"forearm.{s}", (0.05 * sg, -0.35 * amount, -1))
            A(f"thigh.{s}", (0.05 * sg, -0.35 * amount, -1)); A(f"shin.{s}", (0.03 * sg, 0.4 * amount, -1))

    def arm(self, side, upper, fore, hand=None):
        self.aim(f"upperarm.{side}", upper); self.aim(f"forearm.{side}", fore)
        if hand:
            self.aim(f"hand.{side}", hand)


def run_cycle(poser, path, f0, f1, step=6, amp=1.0, bob=0.04, lean=0.18, yaw_deg=None, arms=1.0):
    """Keyframe a stride cycle while the root moves along a straight path (start, end) from frame f0 to f1."""
    p0, p1 = Vector(path[0]), Vector(path[1])
    yaw = yaw_deg if yaw_deg is not None else math.degrees(math.atan2(-(p1 - p0).x, (p1 - p0).y)) + 180
    f, ph = f0, 0
    while f <= f1:
        t = (f - f0) / max(1, f1 - f0)
        poser.place(p0.lerp(p1, t) + Vector((0, 0, bob if ph % 2 else 0)), yaw)
        poser.stride(ph % 2, amp=amp, lean=lean, arms=arms)
        poser.key(f)
        f += step; ph += 1
    return yaw


def attach_to_bone(obj, rig_name, bone, world_matrix):
    """Parent obj to a pose bone keeping the given world transform (evaluate the pose first)."""
    bpy.context.view_layer.update()
    obj.parent = ob(rig_name); obj.parent_type = "BONE"; obj.parent_bone = bone
    bpy.context.view_layer.update()
    obj.matrix_world = world_matrix
    bpy.context.view_layer.update()


def bone_tail(rig_name, bone):
    rig = ob(rig_name); bpy.context.view_layer.update()
    return rig.matrix_world @ rig.pose.bones[bone].tail
