"""Build astronaut_generic.blend (meters, faces -Y, Z up). Stylized kid-friendly crew member in a
generic flight coverall (no spacesuit: inside a pressurized cabin a suit is not worn). No logos.
Rigid-part rig: each mesh part is bone-parented (deterministic, no weights).
Default pose = approximate microgravity 'neutral body posture' (NASA-documented relaxed float posture)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bmesh
import bpy
from mathutils import Vector, Matrix
import am_common as C

C.reset()
col = C.collection("ASTRO_generic")
root = C.empty("ASTRO_Root", col, kind="CIRCLE", size=0.4)
root["default_pose"] = "neutral_body_posture (approximate, stylized)"
root["height_m"] = 1.75

SUIT = C.principled("MAT_Astro_Coverall", (0.05, 0.10, 0.25), rough=0.75)
SUIT2 = C.principled("MAT_Astro_CoverallTrim", (0.55, 0.62, 0.72), rough=0.6)
SKIN = C.principled("MAT_Astro_Skin", (0.62, 0.41, 0.29), rough=0.55)
HAIR = C.principled("MAT_Astro_Hair", (0.035, 0.022, 0.016), rough=0.45)
EYE = C.principled("MAT_Astro_Eye", (0.005, 0.005, 0.006), rough=0.08, coat=1.0)
LIP = C.principled("MAT_Astro_Mouth", (0.25, 0.08, 0.07), rough=0.5)
SHOE = C.principled("MAT_Astro_Shoe", (0.82, 0.83, 0.85), rough=0.6)
SOLE = C.principled("MAT_Astro_Sole", (0.12, 0.12, 0.13), rough=0.7)
BELT = C.principled("MAT_Astro_Belt", (0.03, 0.05, 0.11), rough=0.6)
PATCH = C.principled("MAT_Astro_PatchOrange", (0.9, 0.38, 0.06), rough=0.6)

J = {  # joint positions (A-pose rest)
    "hips": (0, 0, 0.95), "chest": (0, 0, 1.37), "neck": (0, 0, 1.45), "head": (0, 0, 1.60),
    "S": (0.21, 0, 1.355), "E": (0.27, 0, 1.10), "W": (0.31, 0, 0.865), "tip": (0.33, 0, 0.76),
    "Hp": (0.10, 0, 0.92), "K": (0.11, -0.01, 0.52), "A": (0.11, 0, 0.11), "T": (0.11, -0.16, 0.04),
}
def m(p, side):  # mirror x for right side
    return (p[0] * side, p[1], p[2])

# ---- armature -------------------------------------------------------------------
ad = bpy.data.armatures.new("ASTRO_RigData"); ad.display_type = "STICK"
rig = bpy.data.objects.new("ASTRO_Rig", ad); col.objects.link(rig); rig.parent = root
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
def bone(name, h, t, parent=None):
    b = ad.edit_bones.new(name); b.head, b.tail = Vector(h), Vector(t)
    if parent: b.parent = ad.edit_bones[parent]
    return b
bone("pelvis", J["hips"], (0, 0, 1.03))
bone("spine", (0, 0, 1.0), J["chest"], "pelvis")
bone("neck", J["chest"], J["neck"], "spine")
bone("head", J["neck"], (0, 0, 1.78), "neck")
for s, side in (("L", 1), ("R", -1)):
    bone(f"upperarm.{s}", m(J["S"], side), m(J["E"], side), "spine")
    bone(f"forearm.{s}", m(J["E"], side), m(J["W"], side), f"upperarm.{s}")
    bone(f"hand.{s}", m(J["W"], side), m(J["tip"], side), f"forearm.{s}")
    bone(f"thigh.{s}", m(J["Hp"], side), m(J["K"], side), "pelvis")
    bone(f"shin.{s}", m(J["K"], side), m(J["A"], side), f"thigh.{s}")
    bone(f"foot.{s}", m(J["A"], side), m(J["T"], side), f"shin.{s}")
bpy.ops.object.mode_set(mode="OBJECT")

def to_bone(o, bname):
    bpy.context.view_layer.update()
    mw = o.matrix_world.copy()
    o.parent = rig; o.parent_type = "BONE"; o.parent_bone = bname
    bpy.context.view_layer.update()
    o.matrix_world = mw
    return o

def ell(name, center, scale, mat, bname):
    o = C.prim("sphere", name, col, segments=40, ring_count=20, radius=1.0, location=center)
    o.scale = scale; C.assign(o, mat); return to_bone(o, bname)

# ---- body -------------------------------------------------------------------------
ell("ASTRO_Pelvis", (0, 0, 0.97), (0.165, 0.12, 0.12), SUIT, "pelvis")
ell("ASTRO_Torso", (0, 0, 1.19), (0.185, 0.13, 0.22), SUIT, "spine")
belt = C.prim("torus", "ASTRO_Belt", col, major_radius=1.0, minor_radius=0.06, location=(0, 0, 1.03))
belt.scale = (0.17, 0.126, 0.25); C.assign(belt, BELT); to_bone(belt, "pelvis")
collar = C.prim("torus", "ASTRO_Collar", col, major_radius=0.07, minor_radius=0.022, location=(0, 0, 1.385))
C.assign(collar, SUIT2); to_bone(collar, "spine")
patch = C.prim("cyl", "ASTRO_ChestPatch", col, vertices=32, radius=0.032, depth=0.01,
               location=(0.085, -0.122, 1.27), rotation=(1.42, 0, 0.25))
C.assign(patch, PATCH); to_bone(patch, "spine")
tag = C.prim("cube", "ASTRO_NameTag", col, size=1.0, location=(-0.085, -0.123, 1.27), rotation=(1.42, 0, -0.25))
tag.scale = (0.07, 0.008, 0.025); C.assign(tag, SUIT2); to_bone(tag, "spine")

# ---- head ---------------------------------------------------------------------------
ell("ASTRO_Neck", (0, 0, 1.43), (0.055, 0.055, 0.06), SKIN, "neck")
ell("ASTRO_Head", J["head"], (0.158, 0.152, 0.172), SKIN, "head")
hair = C.prim("sphere", "ASTRO_Hair", col, segments=48, ring_count=24, radius=0.168, location=(0, 0.008, 1.615))
bm = bmesh.new(); bm.from_mesh(hair.data)
kill = []
for v in bm.verts:
    t = max(0.0, min(1.0, (-v.co.y + 0.168) / 0.336))     # 0 back .. 1 front
    if v.co.z < -0.115 + 0.2 * t:
        kill.append(v)
bmesh.ops.delete(bm, geom=kill, context="VERTS"); bm.to_mesh(hair.data); bm.free()
sol = hair.modifiers.new("Thick", "SOLIDIFY"); sol.thickness = 0.012; sol.offset = 1.0
C.subsurf(hair, 2); C.assign(hair, HAIR); to_bone(hair, "head")
for s in (1, -1):
    ell(f"ASTRO_Eye{'L' if s > 0 else 'R'}", (0.054 * s, -0.138, 1.615), (0.021, 0.014, 0.026), EYE, "head")
    br = ell(f"ASTRO_Brow{'L' if s > 0 else 'R'}", (0.056 * s, -0.142, 1.668), (0.028, 0.01, 0.0075), HAIR, "head")
    ell(f"ASTRO_Ear{'L' if s > 0 else 'R'}", (0.156 * s, 0.0, 1.6), (0.014, 0.03, 0.038), SKIN, "head")
ell("ASTRO_Nose", (0, -0.153, 1.585), (0.017, 0.016, 0.02), SKIN, "head")
mouth = ell("ASTRO_Mouth", (0, -0.141, 1.535), (0.032, 0.008, 0.009), LIP, "head")

# ---- limbs ---------------------------------------------------------------------------
for s, side in (("L", 1), ("R", -1)):
    S, E, W, T = (m(J[k], side) for k in ("S", "E", "W", "tip"))
    to_bone(C.ellipsoid_between(f"ASTRO_UpperArm.{s}", col, S, E, 0.058, SUIT), f"upperarm.{s}")
    to_bone(C.ellipsoid_between(f"ASTRO_Forearm.{s}", col, E, W, 0.052, SUIT), f"forearm.{s}")
    ell(f"ASTRO_Shoulder.{s}", S, (0.072, 0.072, 0.072), SUIT, f"upperarm.{s}")
    ell(f"ASTRO_Elbow.{s}", E, (0.054, 0.054, 0.054), SUIT, f"forearm.{s}")
    cuff = C.prim("torus", f"ASTRO_Cuff.{s}", col, major_radius=0.047, minor_radius=0.008, location=W)
    cuff.rotation_mode = "QUATERNION"; cuff.rotation_quaternion = (Vector(W) - Vector(E)).to_track_quat("Z", "Y")
    C.assign(cuff, SUIT2); to_bone(cuff, f"forearm.{s}")
    to_bone(C.ellipsoid_between(f"ASTRO_Hand.{s}", col, W, T, 0.038, SKIN), f"hand.{s}")
    to_bone(C.ellipsoid_between(f"ASTRO_Thumb.{s}", col, (W[0], -0.02, W[2] - 0.02), (W[0] - 0.005 * side, -0.05, W[2] - 0.06), 0.014, SKIN), f"hand.{s}")
    Hp, K, A = (m(J[k], side) for k in ("Hp", "K", "A"))
    to_bone(C.ellipsoid_between(f"ASTRO_Thigh.{s}", col, Hp, K, 0.08, SUIT), f"thigh.{s}")
    to_bone(C.ellipsoid_between(f"ASTRO_Shin.{s}", col, K, A, 0.066, SUIT), f"shin.{s}")
    ell(f"ASTRO_Knee.{s}", K, (0.07, 0.07, 0.07), SUIT, f"shin.{s}")
    ell(f"ASTRO_Shoe.{s}", (A[0], -0.055, 0.06), (0.06, 0.12, 0.055), SHOE, f"foot.{s}")
    ell(f"ASTRO_Sole.{s}", (A[0], -0.055, 0.025), (0.058, 0.118, 0.02), SOLE, f"foot.{s}")

# ---- anchors on bones -----------------------------------------------------------------
def bone_empty(name, loc, bname):
    e = C.empty(name, col, loc=loc, size=0.06)
    return to_bone(e, bname)
bone_empty("ANCHOR_HandL", (0.33, -0.02, 0.78), "hand.L")
bone_empty("ANCHOR_HandR", (-0.33, -0.02, 0.78), "hand.R")
bone_empty("ANCHOR_HeadLook", (0, -0.4, 1.62), "head")
bone_empty("ANCHOR_CenterOfMass", (0, 0, 1.0), "pelvis")

# ---- default pose: neutral body posture (world-space aiming, parents first) --------------
def aim(bname, d):
    pb = rig.pose.bones[bname]; b = pb.bone
    bpy.context.view_layer.update()
    rest_dir = (b.tail_local - b.head_local).normalized()
    q = rest_dir.rotation_difference(Vector(d).normalized())
    mat = q.to_matrix().to_4x4() @ b.matrix_local.to_3x3().to_4x4()
    mat.translation = pb.head
    pb.matrix = mat
    bpy.context.view_layer.update()

NBP = [("spine", (0, -0.12, 1)), ("neck", (0, -0.25, 1)), ("head", (0, -0.28, 1))]
for s, side in (("L", 1), ("R", -1)):
    NBP += [(f"upperarm.{s}", (0.55 * side, -0.45, -0.3)), (f"forearm.{s}", (0.2 * side, -0.8, 0.3)),
            (f"hand.{s}", (0.15 * side, -0.75, 0.2)), (f"thigh.{s}", (0.15 * side, -0.62, -0.75)),
            (f"shin.{s}", (0.05 * side, 0.45, -0.9)), (f"foot.{s}", (0, -0.75, -0.65))]
for bname, d in NBP:
    aim(bname, d)
root["pose_reset_howto"] = "Select ASTRO_Rig > Pose > Clear Transform returns to A-pose rest"

C.stats(col)
C.save(C.ASSETS / "astronaut_generic.blend")
