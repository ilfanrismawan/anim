"""Build CHR_parent.blend: stylized adult caregiver (~1.65 m, head ~1/7 of height), same rigid-part rig style
as CHR_kid (bone-parented parts, deterministic). Meters, faces -Y, Z up, root at the floor between the feet.
Used in S19 only (medium-wide): simplified mitten hands, calm open eyes. No real-person likeness.
Controls on PAR_Root: smile (0..1), eye_look_x (-1..1), eyes_open (0..1)."""
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bmesh
import bpy
from mathutils import Vector
import kt_common as C
import kt_mats as M

deg = math.radians
C.reset()
col = C.collection("CHR_parent")
root = C.empty("PAR_Root", col, kind="CIRCLE", size=0.4)
root["height_m"] = 1.65

SKIN = M.skin("MAT_Par_Skin", (0.6, 0.4, 0.28))
HAIR = M.hair("MAT_Par_Hair", (0.03, 0.02, 0.015))
TOP = M.dotted_fabric("MAT_Par_Top", (0.36, 0.48, 0.42), (0.42, 0.55, 0.48), dot_scale=60, dot_size=0.1)   # soft sage knit
PANTS = C.principled("MAT_Par_Pants", (0.16, 0.17, 0.24), rough=0.85)
SOCK = C.principled("MAT_Par_Sock", (0.75, 0.7, 0.62), rough=0.9)
EYEW = C.principled("MAT_Par_EyeWhite", (0.9, 0.9, 0.88), rough=0.15, coat=1.0)
IRIS = C.principled("MAT_Par_Iris", (0.1, 0.05, 0.025), rough=0.1, coat=1.0)
PUPIL = C.principled("MAT_Par_Pupil", (0.003, 0.003, 0.003), rough=0.05, coat=1.0)
CATCH = C.principled("MAT_Par_Catchlight", (1, 1, 1), rough=0.2, emit=(1, 1, 1), emit_strength=2.0)
LIP = C.principled("MAT_Par_Mouth", (0.32, 0.1, 0.09), rough=0.5)

J = {"hips": (0, 0, 0.93), "chest": (0, 0, 1.36), "neck": (0, 0, 1.43), "head": (0, 0, 1.56),
     "S": (0.19, 0, 1.36), "E": (0.235, 0.01, 1.09), "W": (0.255, 0, 0.84), "tip": (0.265, -0.005, 0.74),
     "Hp": (0.095, 0, 0.9), "K": (0.1, -0.01, 0.5), "A": (0.1, 0, 0.08), "T": (0.1, -0.15, 0.03)}
def m(p, side):
    return (p[0] * side, p[1], p[2])

ad = bpy.data.armatures.new("PAR_RigData"); ad.display_type = "STICK"
rig = bpy.data.objects.new("PAR_Rig", ad); col.objects.link(rig); rig.parent = root
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
def bone(name, h, t, parent=None):
    b = ad.edit_bones.new(name); b.head, b.tail = Vector(h), Vector(t)
    if parent:
        b.parent = ad.edit_bones[parent]
bone("pelvis", J["hips"], (0, 0, 1.02))
bone("spine", (0, 0, 1.0), J["chest"], "pelvis")
bone("neck", J["chest"], J["neck"], "spine")
bone("head", J["neck"], (0, 0, 1.72), "neck")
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

def pivot(name, c, bname):
    sock = C.empty(name + "_Socket", col, loc=c, size=0.01); to_bone(sock, bname)
    p = C.empty(name, col, loc=c, size=0.02); p.parent = sock
    bpy.context.view_layer.update()
    p.matrix_parent_inverse = sock.matrix_world.inverted(); p.location = c; p.rotation_mode = "XYZ"
    return p

def child_of(o, parent):
    bpy.context.view_layer.update()
    mw = o.matrix_world.copy(); o.parent = parent
    o.matrix_parent_inverse = parent.matrix_world.inverted(); o.matrix_basis = mw
    return o

def ell(name, center, scale, mat, bname=None, segs=36):
    o = C.prim("sphere", name, col, segments=segs, ring_count=segs // 2, radius=1.0, location=center)
    o.scale = scale; C.assign(o, mat)
    if bname:
        to_bone(o, bname)
    return o

# body
ell("PAR_Pelvis", (0, 0, 0.96), (0.16, 0.11, 0.11), PANTS, "pelvis")
ell("PAR_Torso", (0, 0, 1.18), (0.17, 0.115, 0.22), TOP, "spine")
ell("PAR_Chest", (0, -0.01, 1.28), (0.18, 0.12, 0.12), TOP, "spine")
col_ = C.prim("torus", "PAR_Collar", col, major_radius=0.065, minor_radius=0.015, location=(0, 0, 1.415))
C.assign(col_, TOP); to_bone(col_, "spine")
# head
ell("PAR_Neck", (0, 0, 1.44), (0.05, 0.05, 0.06), SKIN, "neck")
ell("PAR_Head", J["head"], (0.098, 0.105, 0.122), SKIN, "head", segs=48)
ell("PAR_Jaw", (0, -0.025, 1.495), (0.078, 0.08, 0.06), SKIN, "head")
hair = C.prim("sphere", "PAR_Hair", col, segments=48, ring_count=24, radius=0.118, location=(0, 0.012, 1.575))
hair.scale = (0.9, 1.0, 1.0)
bm = bmesh.new(); bm.from_mesh(hair.data)
kill = [v for v in bm.verts if v.co.z < -0.02 + 0.12 * max(0.0, min(1.0, (-v.co.y + 0.06) / 0.17)) - 0.09 * max(0.0, v.co.y / 0.118)]
bmesh.ops.delete(bm, geom=kill, context="VERTS"); bm.to_mesh(hair.data); bm.free()
sol = hair.modifiers.new("Thick", "SOLIDIFY"); sol.thickness = 0.014; sol.offset = 1.0
C.subsurf(hair, 2); C.assign(hair, HAIR); to_bone(hair, "head")
bun = ell("PAR_HairBun", (0, 0.105, 1.6), (0.045, 0.04, 0.045), HAIR, "head")
ell("PAR_Nose", (0, -0.108, 1.55), (0.013, 0.014, 0.02), SKIN, "head")
for s, side in (("L", 1), ("R", -1)):
    ell(f"PAR_Ear.{s}", (0.098 * side, 0.005, 1.555), (0.011, 0.02, 0.028), SKIN, "head")
# smile: torus arc (lower half) whose height is driven by 'smile'
mouth = C.prim("torus", "PAR_Mouth", col, major_radius=0.022, minor_radius=0.0035, location=(0, -0.098, 1.515),
               major_segments=32, minor_segments=8, rotation=(deg(90), 0, 0))
bm = bmesh.new(); bm.from_mesh(mouth.data)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y > 0.002], context="VERTS")   # keep the lower arc
bm.to_mesh(mouth.data); bm.free()
C.assign(mouth, LIP); mouth.rotation_mode = "XYZ"
mp = pivot("PAR_MouthPivot", (0, -0.098, 1.515), "head"); child_of(mouth, mp)
C.prop(root, "smile", 0.6, "Warm smile 0=neutral line 1=big smile", 0.0, 1.0)
C.drive(mp, "scale", 2, root, "smile", "0.25+0.75*var")
C.prop(root, "eye_look_x", 0.0, "Gaze left/right -1..1", -1.0, 1.0)
C.prop(root, "eyes_open", 1.0, "0 closed .. 1 open (gentle, half-lidded at 0.6)", 0.0, 1.0)
ER = 0.019
for s, side in (("L", 1), ("R", -1)):
    c = Vector((0.036 * side, -0.082, 1.575))
    piv = pivot(f"PAR_EyePivot.{s}", c, "head")
    child_of(ell(f"PAR_Eye.{s}", c, (ER, ER, ER), EYEW), piv)
    child_of(ell(f"PAR_Iris.{s}", c + Vector((0, -ER + 0.0035, 0)), (0.0105, 0.005, 0.0105), IRIS), piv)
    child_of(ell(f"PAR_Pupil.{s}", c + Vector((0, -ER + 0.003, 0)), (0.0052, 0.005, 0.0052), PUPIL), piv)
    cl = ell(f"PAR_Catchlight.{s}", c + Vector((-0.006, -ER - 0.001, 0.007)), (0.0028, 0.001, 0.0028), CATCH, segs=12)
    cl.visible_shadow = False; child_of(cl, piv)
    C.drive(piv, "rotation_euler", 2, root, "eye_look_x", "var*0.45")
    lp = pivot(f"PAR_LidPivot.{s}", c, "head")
    lid = C.prim("sphere", f"PAR_Lid.{s}", col, segments=32, ring_count=16, radius=ER * 1.15, location=c)
    bm = bmesh.new(); bm.from_mesh(lid.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.002], context="VERTS"); bm.to_mesh(lid.data); bm.free()
    lid.modifiers.new("Solid", "SOLIDIFY").thickness = 0.002
    C.assign(lid, SKIN); child_of(lid, lp)
    C.drive(lp, "rotation_euler", 0, root, "eyes_open", "-0.9+(1-var)*2.5")
    C.drive(cl, "hide_render", None, root, "eyes_open", "var<0.35")
    bp = pivot(f"PAR_BrowPivot.{s}", (0.036 * side, -0.088, 1.612), "head")
    child_of(ell(f"PAR_Brow.{s}", (0.036 * side, -0.088, 1.612), (0.019, 0.005, 0.005), HAIR), bp)
    bp.rotation_euler.y = side * 0.12          # soft, kind brows
# limbs (mitten hands: palm + thumb)
for s, side in (("L", 1), ("R", -1)):
    S, E, W, T = (m(J[k], side) for k in ("S", "E", "W", "tip"))
    to_bone(C.ellipsoid_between(f"PAR_UpperArm.{s}", col, S, E, 0.055, TOP), f"upperarm.{s}")
    to_bone(C.ellipsoid_between(f"PAR_Forearm.{s}", col, E, W, 0.048, TOP), f"forearm.{s}")
    ell(f"PAR_Shoulder.{s}", S, (0.065, 0.065, 0.065), TOP, f"upperarm.{s}")
    ell(f"PAR_Elbow.{s}", E, (0.05, 0.05, 0.05), TOP, f"forearm.{s}")
    to_bone(C.ellipsoid_between(f"PAR_Hand.{s}", col, (W[0], W[1], W[2] - 0.01), T, 0.035, SKIN), f"hand.{s}")
    to_bone(C.ellipsoid_between(f"PAR_Thumb.{s}", col, (W[0], -0.02, W[2] - 0.02), (W[0] - 0.006 * side, -0.05, W[2] - 0.06), 0.012, SKIN), f"hand.{s}")
    Hp, K, A = (m(J[k], side) for k in ("Hp", "K", "A"))
    to_bone(C.ellipsoid_between(f"PAR_Thigh.{s}", col, Hp, K, 0.08, PANTS), f"thigh.{s}")
    to_bone(C.ellipsoid_between(f"PAR_Shin.{s}", col, K, (A[0], A[1], A[2] + 0.05), 0.062, PANTS), f"shin.{s}")
    ell(f"PAR_Knee.{s}", K, (0.074, 0.074, 0.074), PANTS, f"shin.{s}")
    ell(f"PAR_Foot.{s}", (A[0], -0.06, 0.045), (0.05, 0.12, 0.045), SOCK, f"foot.{s}")

def bone_empty(name, loc, bname):
    e = C.empty(name, col, loc=loc, size=0.05); return to_bone(e, bname)
bone_empty("ANCHOR_ParHead", (0, 0, 1.56), "head")
bone_empty("ANCHOR_ParHandL", (0.265, -0.01, 0.76), "hand.L")
bone_empty("ANCHOR_ParHandR", (-0.265, -0.01, 0.76), "hand.R")
C.stats(col)
C.save(C.ASSETS / "CHR_parent.blend")
