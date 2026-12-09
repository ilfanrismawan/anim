"""Assets: stylized rigid-segment characters -> assets/char_hiker.blend, assets/char_operator.blend

Run: blender -b --python scripts/build_characters.py
Each file: collection CHAR_<Name> with armature <NAME>_Rig (bones: root, spine, head, upperarm/forearm/hand .L/.R,
thigh/shin/foot .L/.R) and mesh parts parented to bones (no weights; rigid segments, low-poly look).
Character faces -Y, feet on Z=0, height ~1.72 m.
Pose actions (assign to <NAME>_Rig.animation_data.action; each is 1 frame unless noted):
  hiker:    POSE_Stand, POSE_HoldPhone, POSE_Sit, ANIM_LookAround (frames 1-60, head yaw -35..35 deg)
  operator: POSE_SitDesk
Anchors: ANCHOR_PhoneGrip (child of hand.R; PHONE_Root of phone_exterior_v2 goes here: screen faces the eyes),
         ANCHOR_Eyes, CAM_Target_Face. Illustrative people, no real person.
"""
import math, sys
from pathlib import Path
import bpy, bmesh
from mathutils import Matrix, Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
from asset_lib import *

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"

J = {  # joint positions (x, y, z), right side = -X (character's right when facing -Y is +X? character faces -Y, so its right is -X)
    "pelvis": (0, 0, 0.96), "chest": (0, 0, 1.40), "neck": (0, 0, 1.45), "crown": (0, 0, 1.74),
    "shoulder.L": (0.21, 0, 1.37), "elbow.L": (0.25, 0.02, 1.10), "wrist.L": (0.26, 0, 0.86), "fingers.L": (0.26, 0, 0.76),
    "hip.L": (0.10, 0, 0.94), "knee.L": (0.10, 0, 0.52), "ankle.L": (0.10, 0.02, 0.09), "toe.L": (0.10, -0.15, 0.04),
}
for k in list(J):
    if k.endswith(".L"):
        x, y, z = J[k]
        J[k[:-2] + ".R"] = (-x, y, z)

BONES = [("root", (0, 0, 0), (0, 0, 0.3), None), ("spine", "pelvis", "chest", "root"), ("head", "neck", "crown", "spine")]
for s in ("L", "R"):
    BONES += [(f"upperarm.{s}", f"shoulder.{s}", f"elbow.{s}", "spine"), (f"forearm.{s}", f"elbow.{s}", f"wrist.{s}", f"upperarm.{s}"),
              (f"hand.{s}", f"wrist.{s}", f"fingers.{s}", f"forearm.{s}"),
              (f"thigh.{s}", f"hip.{s}", f"knee.{s}", "root"), (f"shin.{s}", f"knee.{s}", f"ankle.{s}", f"thigh.{s}"),
              (f"foot.{s}", f"ankle.{s}", f"toe.{s}", f"shin.{s}")]


def P(v):
    return Vector(J[v]) if isinstance(v, str) else Vector(v)


def capsule(name, a, b, r, coll, mat, seg=8):
    a, b = Vector(a), Vector(b)
    d = b - a
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r * 0.92, depth=d.length)
    for end, rr in ((-d.length / 2, r), (d.length / 2, r * 0.92)):
        sph = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rr)
        bmesh.ops.translate(bm, vec=(0, 0, end), verts=sph["verts"])
    rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=Matrix.Translation((a + b) / 2) @ rot, verts=bm.verts)
    bmesh.ops.convex_hull(bm, input=bm.verts)
    ob = finish(name, bm, coll, mat)
    flat_shade(ob)
    return ob


def rbox(name, size, loc, coll, mat, bevel=0.03):
    return box(name, size, loc, coll, mat, bevel=bevel, seg=2)


def build(kind):
    reset()
    preview_scene_settings()
    NAME = kind.upper()
    c = new_collection(f"CHAR_{kind.capitalize()}")
    arm_d = bpy.data.armatures.new(f"{NAME}_RigData")
    rig = bpy.data.objects.new(f"{NAME}_Rig", arm_d)
    c.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    for bn, h, t, par in BONES:
        eb = arm_d.edit_bones.new(bn)
        eb.head, eb.tail = P(h), P(t)
        if (eb.tail - eb.head).length < 1e-4:
            eb.tail = eb.head + Vector((0, 0, 0.1))
        if par:
            eb.parent = arm_d.edit_bones[par]
            eb.use_connect = False
    bpy.ops.object.mode_set(mode="OBJECT")
    arm_d.display_type = "STICK"

    skin = material(f"{NAME}_Mat_Skin", (0.62, 0.42, 0.30), rough=0.7)
    hair = material(f"{NAME}_Mat_Hair", (0.06, 0.05, 0.05), rough=0.8)
    dark = material(f"{NAME}_Mat_Dark", (0.03, 0.03, 0.035), rough=0.4)
    if kind == "hiker":
        top = material(f"{NAME}_Mat_Jacket", (0.85, 0.30, 0.08), rough=0.7)
        pants = material(f"{NAME}_Mat_Pants", (0.16, 0.19, 0.22), rough=0.85)
        shoe = material(f"{NAME}_Mat_Boot", (0.30, 0.20, 0.12), rough=0.8)
        accent = material(f"{NAME}_Mat_Pack", (0.10, 0.32, 0.45), rough=0.7)
    else:
        top = material(f"{NAME}_Mat_Shirt", (0.20, 0.42, 0.70), rough=0.7)
        pants = material(f"{NAME}_Mat_Pants", (0.15, 0.15, 0.18), rough=0.85)
        shoe = material(f"{NAME}_Mat_Shoe", (0.08, 0.08, 0.09), rough=0.6)
        accent = material(f"{NAME}_Mat_Headset", (0.12, 0.12, 0.13), rough=0.4)

    parts = []  # (object, bone)
    def add(ob, bone):
        parts.append((ob, bone))
    add(rbox(f"{NAME}_Torso", (0.38, 0.22, 0.50), (0, 0, 1.17), c, top, 0.06), "spine")
    add(rbox(f"{NAME}_Hips", (0.34, 0.20, 0.16), (0, 0, 0.94), c, pants, 0.04), "root")
    add(capsule(f"{NAME}_Neck", (0, 0, 1.40), (0, 0, 1.48), 0.05, c, skin), "spine")
    h = ico(f"{NAME}_Head", 0.125, (0, -0.005, 1.58), c, skin, subdiv=2, scale=(0.95, 1.0, 1.08)); flat_shade(h); add(h, "head")
    for sx in (-1, 1):
        e = ico(f"{NAME}_Eye_{'L' if sx > 0 else 'R'}", 0.014, (0.045 * sx, -0.118, 1.60), c, dark, subdiv=1); add(e, "head")
    add(ico(f"{NAME}_Nose", 0.02, (0, -0.13, 1.565), c, skin, subdiv=1), "head")
    if kind == "hiker":
        cap = uv_sphere(f"{NAME}_Cap", 0.135, (0, 0, 1.62), c, top, seg=16, rings=8, smooth=False)
        bm = bmesh.new(); bm.from_mesh(cap.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < 0.0], context="VERTS"); bm.to_mesh(cap.data); bm.free()
        add(cap, "head")
        add(rbox(f"{NAME}_CapBrim", (0.20, 0.12, 0.012), (0, -0.15, 1.625), c, top, 0.005), "head")
        add(rbox(f"{NAME}_Backpack", (0.32, 0.18, 0.46), (0, 0.19, 1.14), c, accent, 0.05), "spine")
        add(rbox(f"{NAME}_BackpackTop", (0.26, 0.16, 0.10), (0, 0.19, 1.40), c, accent, 0.04), "spine")
        for sx in (-1, 1):
            add(rbox(f"{NAME}_Strap_{'L' if sx > 0 else 'R'}", (0.05, 0.02, 0.42), (0.11 * sx, -0.115, 1.18), c, accent, 0.008), "spine")
    else:
        hr = uv_sphere(f"{NAME}_Hair", 0.13, (0, 0.012, 1.60), c, hair, seg=16, rings=8, smooth=False)
        bm = bmesh.new(); bm.from_mesh(hr.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.02 or (v.co.y < -0.06 and v.co.z < 0.07)], context="VERTS"); bm.to_mesh(hr.data); bm.free()
        add(hr, "head")
        add(arc_band(f"{NAME}_HeadsetBand", 0.135, 0.150, 0, 180, 0.03, (0, 0, 1.60), c, accent), "head")
        for sx in (-1, 1):
            add(cylinder(f"{NAME}_Earcup_{'L' if sx > 0 else 'R'}", 0.04, 0.03, (0.138 * sx, 0, 1.59), c, accent, axis="X", segments=12), "head")
        add(capsule(f"{NAME}_Mic", (0.14, -0.02, 1.57), (0.05, -0.12, 1.52), 0.007, c, accent), "head")
    for s, sx in (("L", 1), ("R", -1)):
        add(capsule(f"{NAME}_UpperArm.{s}", J[f"shoulder.{s}"], J[f"elbow.{s}"], 0.055, c, top), f"upperarm.{s}")
        add(capsule(f"{NAME}_Forearm.{s}", J[f"elbow.{s}"], J[f"wrist.{s}"], 0.048, c, top if kind == "hiker" else skin), f"forearm.{s}")
        add(ico(f"{NAME}_Hand.{s}", 0.05, (0.26 * sx, -0.005, 0.81), c, skin, subdiv=1, scale=(0.7, 1.0, 1.25)), f"hand.{s}")
        add(capsule(f"{NAME}_Thigh.{s}", J[f"hip.{s}"], J[f"knee.{s}"], 0.075, c, pants), f"thigh.{s}")
        add(capsule(f"{NAME}_Shin.{s}", J[f"knee.{s}"], J[f"ankle.{s}"], 0.062, c, pants), f"shin.{s}")
        add(rbox(f"{NAME}_Foot.{s}", (0.11, 0.25, 0.09), (0.10 * sx, -0.06, 0.045), c, shoe, 0.03), f"foot.{s}")

    bpy.context.view_layer.update()
    for ob, bone in parts:
        mw = ob.matrix_world.copy()
        ob.parent, ob.parent_type, ob.parent_bone = rig, "BONE", bone
        bpy.context.view_layer.update()
        ob.matrix_world = mw
    def anchor(name, bone, loc, rot=(0, 0, 0)):
        e = empty(name, (0, 0, 0), c, size=0.05, kind="ARROWS")
        e.matrix_world = Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4()
        mw = e.matrix_world.copy()
        e.parent, e.parent_type, e.parent_bone = rig, "BONE", bone
        bpy.context.view_layer.update(); e.matrix_world = mw
        return e
    # phone screen (-Y local) should face back toward the eyes (+Y world) -> rotate 180 about Z
    anchor("ANCHOR_PhoneGrip", "hand.R", Vector((-0.26, -0.03, 0.80)), (0, 0, math.pi))
    anchor("ANCHOR_Eyes", "head", Vector((0, -0.12, 1.60)))
    anchor("CAM_Target_Face", "head", Vector((0, -0.05, 1.58)))
    rig["note"] = "Rigid stylized character; parts parented to bones. Use pose actions; do not edit rest pose."
    return c, rig


def rot_world(rig, bone, axis, deg):
    pb = rig.pose.bones[bone]
    M = pb.matrix.copy()
    head = M.translation.copy()
    R = Matrix.Translation(head) @ Matrix.Rotation(math.radians(deg), 4, axis) @ Matrix.Translation(-head)
    pb.matrix = R @ M
    bpy.context.view_layer.update()


def make_pose(rig, name, steps, root_loc=(0, 0, 0), frame=1):
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    rig.pose.bones["root"].location = root_loc
    bpy.context.view_layer.update()
    for bone, axis, deg in steps:
        rot_world(rig, bone, axis, deg)
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    rig.animation_data_create(); rig.animation_data.action = act
    for pb in rig.pose.bones:
        pb.keyframe_insert("rotation_quaternion", frame=frame)
        pb.keyframe_insert("location", frame=frame)
    return act


RELAX = [("upperarm.L", "Y", -8), ("upperarm.R", "Y", 8)]
HOLD = [("upperarm.R", "X", -20), ("upperarm.R", "Y", -6), ("forearm.R", "X", -80), ("forearm.R", "Z", 40), ("hand.R", "X", 25),
        ("upperarm.L", "X", -14), ("upperarm.L", "Y", 6), ("forearm.L", "X", -58), ("forearm.L", "Z", -40),
        ("head", "X", 14)]
SIT = [("thigh.L", "X", -88), ("thigh.R", "X", -88), ("shin.L", "X", 88), ("shin.R", "X", 88),
       ("spine", "X", 6)]

from mathutils import Euler

# ---- hiker
c, rig = build("hiker")
make_pose(rig, "POSE_Stand", RELAX)
make_pose(rig, "POSE_Sit", SIT + HOLD, root_loc=(0, 0.0, -0.40))
look = make_pose(rig, "ANIM_LookAround", RELAX, frame=1)
look.name = "ANIM_LookAround"
for f, yaw in ((1, -35), (30, 35), (60, -35)):
    rig.pose.bones["head"].matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    rot_world(rig, "head", "Z", yaw)
    rig.pose.bones["head"].keyframe_insert("rotation_quaternion", frame=f)
hold = make_pose(rig, "POSE_HoldPhone", RELAX[:1] + HOLD)
rig.animation_data.action = hold
bpy.context.view_layer.update()
# re-orient the grip in the HOLD pose so the screen (phone -Y) faces the eyes, phone top pointing away/up
grip, eyes = bpy.data.objects["ANCHOR_PhoneGrip"], bpy.data.objects["ANCHOR_Eyes"]
pos = grip.matrix_world.translation.copy()
n = (eyes.matrix_world.translation - pos).normalized()
Y = -n
up = Vector((0, -1, 0.35))
Z = (up - up.dot(Y) * Y).normalized()
X = Y.cross(Z)
M = Matrix((X, Y, Z)).transposed().to_4x4(); M.translation = pos
grip.matrix_world = M
bpy.context.view_layer.update()

# preview: append phone, put it on the grip
PHONE = ROOT.parent / "iphone-crash-detection" / "assets" / "phone_exterior_v2.blend"
c_prev = new_collection("PREVIEW_Char")
with bpy.data.libraries.load(str(PHONE), link=False) as (src, dst):
    dst.collections = [n for n in src.collections if n.startswith("ASSET_Phone") or n.startswith("PHONE")] or src.collections[:1]
for col in dst.collections:
    c_prev.children.link(col)
proot = bpy.data.objects.get("PHONE_Root")
if proot:
    con = proot.constraints.new("COPY_TRANSFORMS"); con.target = bpy.data.objects["ANCHOR_PhoneGrip"]
for name, loc, tgt, lens in (("PREVIEW_CAM_Front", (1.2, -3.6, 1.3), (0, 0, 0.95), 50),
                             ("PREVIEW_CAM_Side", (3.6, -0.3, 1.2), (0, 0, 0.95), 50),
                             ("PREVIEW_CAM_OverShoulder", (-0.40, 0.22, 2.02), (-0.02, -0.30, 1.18), 42)):
    cd = bpy.data.cameras.new(name); cd.lens = lens
    cam = bpy.data.objects.new(name, cd); cam.location = loc; c_prev.objects.link(cam)
    t = empty(name + "_T", tgt, c_prev, size=0.1)
    k = cam.constraints.new("TRACK_TO"); k.target = t; k.track_axis, k.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
L = bpy.data.lights.new("PREVIEW_Key", "SUN"); L.energy = 3.5
lo = bpy.data.objects.new("PREVIEW_Key", L); lo.rotation_euler = (math.radians(55), 0, math.radians(-30)); c_prev.objects.link(lo)
w = bpy.data.worlds.new("PREVIEW_World"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.45, 0.5, 0.58, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
bpy.context.scene.world = w
floor = box("PREVIEW_Floor", (6, 6, 0.02), (0, 0, -0.01), c_prev, material("PREVIEW_Mat_Floor", (0.5, 0.5, 0.5)))
bpy.context.scene.camera = bpy.data.objects["PREVIEW_CAM_Front"]
bpy.context.view_layer.update()
for n in ("hand.R", "forearm.R", "thigh.L"):
    pb = rig.pose.bones[n]; print("POSED", n, tuple(round(v, 3) for v in pb.head), tuple(round(v, 3) for v in pb.tail))
print("POSED anchor", tuple(round(v, 3) for v in bpy.data.objects["ANCHOR_PhoneGrip"].matrix_world.translation), "phone", proot and tuple(round(v, 3) for v in proot.matrix_world.translation))
save(ASSETS / "char_hiker.blend")

# ---- operator
c, rig = build("operator")
act = make_pose(rig, "POSE_SitDesk", SIT + [("upperarm.L", "X", -25), ("upperarm.R", "X", -25), ("forearm.L", "X", -65), ("forearm.R", "X", -65)],
                root_loc=(0, 0, -0.45))
c_prev = new_collection("PREVIEW_Char")
for name, loc, tgt, lens in (("PREVIEW_CAM_Front", (1.2, -3.4, 1.2), (0, 0, 0.8), 50), ("PREVIEW_CAM_Side", (3.4, -0.3, 1.1), (0, 0, 0.8), 50)):
    cd = bpy.data.cameras.new(name); cd.lens = lens
    cam = bpy.data.objects.new(name, cd); cam.location = loc; c_prev.objects.link(cam)
    t = empty(name + "_T", tgt, c_prev, size=0.1)
    k = cam.constraints.new("TRACK_TO"); k.target = t; k.track_axis, k.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
L = bpy.data.lights.new("PREVIEW_Key", "SUN"); L.energy = 3.5
lo = bpy.data.objects.new("PREVIEW_Key", L); lo.rotation_euler = (math.radians(55), 0, math.radians(-30)); c_prev.objects.link(lo)
w = bpy.data.worlds.new("PREVIEW_World"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.45, 0.5, 0.58, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
bpy.context.scene.world = w
box("PREVIEW_Seat", (0.45, 0.45, 0.48), (0, 0.05, 0.24), c_prev, material("PREVIEW_Mat_Seat", (0.3, 0.3, 0.32)))
bpy.context.scene.camera = bpy.data.objects["PREVIEW_CAM_Front"]
save(ASSETS / "char_operator.blend")
