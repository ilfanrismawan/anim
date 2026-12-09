"""Build CHR_kid.blend: stylized ~1.15 m child in pyjamas (meters, faces -Y, Z up, root at floor between feet).
Rigid-part rig (bone-parented meshes, deterministic, no weights) like the astronaut asset.
Face controls on KID_Root (keyframeable): eyes_open, eye_look_x, eye_look_y, mouth_open, brow_worry, breath.
Finger bones (finger1..4, thumb .L/.R) allow the small twitch in S03. No logos, no real person likeness."""
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bmesh
import bpy
from mathutils import Vector
import kt_common as C
import kt_mats as M

deg = math.radians
C.reset()
col = C.collection("CHR_kid")
root = C.empty("KID_Root", col, kind="CIRCLE", size=0.3)
root["height_m"] = 1.15
root["style"] = "stylized child, large head ratio, no real-person likeness"

SKIN = M.skin("MAT_Kid_Skin", (0.66, 0.45, 0.32))
HAIR = M.hair("MAT_Kid_Hair", (0.025, 0.017, 0.012))
# mustard + navy striped pyjamas: reads as pyjamas, separates from both skin tone and the blue night
PJ = M.striped_fabric("MAT_Kid_Pyjama", (0.95, 0.58, 0.07), (0.1, 0.13, 0.36), scale=9.0, width=0.4, coord="Generated")
PJ2 = C.principled("MAT_Kid_PyjamaTrim", (0.96, 0.88, 0.66), rough=0.8)
EYEW = C.principled("MAT_Kid_EyeWhite", (0.9, 0.9, 0.88), rough=0.15, coat=1.0)
IRIS = C.principled("MAT_Kid_Iris", (0.12, 0.06, 0.03), rough=0.1, coat=1.0)
PUPIL = C.principled("MAT_Kid_Pupil", (0.003, 0.003, 0.003), rough=0.05, coat=1.0)
LIP = C.principled("MAT_Kid_Mouth", (0.3, 0.08, 0.08), rough=0.5)
CATCH = C.principled("MAT_Kid_Catchlight", (1, 1, 1), rough=0.2, emit=(1, 1, 1), emit_strength=2.5)
LASH = C.principled("MAT_Kid_Lash", (0.015, 0.01, 0.01), rough=0.6)
# face skin = skin + soft cheek blush (object space of the unit head sphere: front = -Y)
FACE = M.skin("MAT_Kid_SkinFace", (0.66, 0.45, 0.32))
_nt = FACE.node_tree; _L = _nt.links; _b = _nt.nodes["Principled BSDF"]
_tc = _nt.nodes.new("ShaderNodeTexCoord")
_acc = None
for _sx in (0.5, -0.5):
    _d = _nt.nodes.new("ShaderNodeVectorMath"); _d.operation = "DISTANCE"; _d.inputs[1].default_value = (_sx, -0.8, -0.22)
    _L.new(_tc.outputs["Object"], _d.inputs[0])
    _acc = _d if _acc is None else _acc
    if _sx < 0:
        _mn = _nt.nodes.new("ShaderNodeMath"); _mn.operation = "MINIMUM"
        _L.new(_acc.outputs["Value"], _mn.inputs[0]); _L.new(_d.outputs["Value"], _mn.inputs[1]); _acc = _mn
_mr = _nt.nodes.new("ShaderNodeMapRange"); _mr.inputs["From Min"].default_value = 0.12; _mr.inputs["From Max"].default_value = 0.42
_mr.inputs["To Min"].default_value = 0.45; _mr.inputs["To Max"].default_value = 0.0
_L.new(_acc.outputs[0], _mr.inputs["Value"])
_mx = _nt.nodes.new("ShaderNodeMix"); _mx.data_type = "RGBA"
_mx.inputs["A"].default_value = (0.66, 0.45, 0.32, 1); _mx.inputs["B"].default_value = (0.78, 0.36, 0.32, 1)
_L.new(_mr.outputs["Result"], _mx.inputs["Factor"]); _L.new(_mx.outputs["Result"], _b.inputs["Base Color"])
NAIL = C.principled("MAT_Kid_Nail", (0.7, 0.5, 0.45), rough=0.4)

J = {
    "hips": (0, 0, 0.58), "chest": (0, 0, 0.84), "neck": (0, 0, 0.88), "head": (0, 0, 1.01),
    "S": (0.135, 0, 0.83), "E": (0.17, 0.01, 0.66), "W": (0.19, 0, 0.5), "tip": (0.2, -0.005, 0.44),
    "Hp": (0.068, 0, 0.56), "K": (0.072, -0.01, 0.32), "A": (0.072, 0, 0.07), "T": (0.072, -0.1, 0.025),
}
def m(p, side):
    return (p[0] * side, p[1], p[2])

# ---------------- armature ----------------
ad = bpy.data.armatures.new("KID_RigData"); ad.display_type = "STICK"
rig = bpy.data.objects.new("KID_Rig", ad); col.objects.link(rig); rig.parent = root
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
def bone(name, h, t, parent=None):
    b = ad.edit_bones.new(name); b.head, b.tail = Vector(h), Vector(t)
    if parent:
        b.parent = ad.edit_bones[parent]
    return b
bone("pelvis", J["hips"], (0, 0, 0.64))
bone("spine", (0, 0, 0.62), J["chest"], "pelvis")
bone("neck", J["chest"], J["neck"], "spine")
bone("head", J["neck"], (0, 0, 1.15), "neck")
FING = {}   # finger base offsets relative to wrist (x along palm width, z down the hand)
for s, side in (("L", 1), ("R", -1)):
    bone(f"upperarm.{s}", m(J["S"], side), m(J["E"], side), "spine")
    bone(f"forearm.{s}", m(J["E"], side), m(J["W"], side), f"upperarm.{s}")
    bone(f"hand.{s}", m(J["W"], side), m(J["tip"], side), f"forearm.{s}")
    W = Vector(m(J["W"], side))
    for i, dy in enumerate((-0.018, -0.006, 0.006, 0.017)):
        base = W + Vector((0.008 * side, dy, -0.055))
        tip = base + Vector((0.002 * side, -0.003, -0.04 + 0.006 * abs(i - 1.5)))
        bone(f"finger{i + 1}.{s}", base, tip, f"hand.{s}")
        FING[f"finger{i + 1}.{s}"] = (base, tip)
    tb = W + Vector((-0.004 * side, -0.022, -0.02)); tt = tb + Vector((-0.004 * side, -0.016, -0.028))
    bone(f"thumb.{s}", tb, tt, f"hand.{s}"); FING[f"thumb.{s}"] = (tb, tt)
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
    """World-aligned pivot under a bone: socket follows bone, pivot basis == world at rest."""
    sock = C.empty(name + "_Socket", col, loc=c, size=0.01); to_bone(sock, bname)
    p = C.empty(name, col, loc=c, size=0.02); p.parent = sock
    bpy.context.view_layer.update()
    p.matrix_parent_inverse = sock.matrix_world.inverted()
    p.location = c
    p.rotation_mode = "XYZ"
    return p

def child_of(o, parent):
    bpy.context.view_layer.update()
    mw = o.matrix_world.copy(); o.parent = parent
    o.matrix_parent_inverse = parent.matrix_world.inverted()
    o.matrix_basis = mw
    return o

def ell(name, center, scale, mat, bname=None, parent=None, segs=36):
    o = C.prim("sphere", name, col, segments=segs, ring_count=segs // 2, radius=1.0, location=center)
    o.scale = scale; C.assign(o, mat)
    if bname:
        to_bone(o, bname)
    elif parent:
        C.keep_parent(o, parent)
    return o

# ---------------- body ----------------
ell("KID_Pelvis", (0, 0, 0.6), (0.115, 0.085, 0.085), PJ, "pelvis")
torso = ell("KID_Torso", (0, 0, 0.73), (0.125, 0.09, 0.15), PJ, "spine")
C.prop(root, "breath", 0.0, "Chest breathing 0=exhaled 1=inhaled (scales torso depth/width)", 0.0, 1.0)
C.drive(torso, "scale", 1, root, "breath", "0.09*(1+0.12*var)")
C.drive(torso, "scale", 0, root, "breath", "0.125*(1+0.04*var)")
collar = C.prim("torus", "KID_Collar", col, major_radius=0.05, minor_radius=0.014, location=(0, 0, 0.865))
C.assign(collar, PJ2); to_bone(collar, "spine")
for i, z in enumerate((0.8, 0.74, 0.68)):
    b = C.prim("sphere", f"KID_Button{i}", col, segments=12, ring_count=6, radius=0.008, location=(0, -0.088, z))
    b.scale = (1, 0.5, 1); C.assign(b, PJ2); to_bone(b, "spine")

# ---------------- head ----------------
ell("KID_Neck", (0, 0, 0.885), (0.04, 0.04, 0.045), SKIN, "neck")
head = ell("KID_Head", J["head"], (0.122, 0.118, 0.13), FACE, "head", segs=48)
hair = C.prim("sphere", "KID_Hair", col, segments=48, ring_count=24, radius=0.13, location=(0, 0.008, 1.022))
bm = bmesh.new(); bm.from_mesh(hair.data)
kill = [v for v in bm.verts if v.co.z < -0.085 + 0.16 * max(0.0, min(1.0, (-v.co.y + 0.13) / 0.26))]
bmesh.ops.delete(bm, geom=kill, context="VERTS"); bm.to_mesh(hair.data); bm.free()
sol = hair.modifiers.new("Thick", "SOLIDIFY"); sol.thickness = 0.012; sol.offset = 1.0
C.subsurf(hair, 2); C.assign(hair, HAIR); to_bone(hair, "head")
ell("KID_Nose", (0, -0.12, 0.995), (0.014, 0.012, 0.015), SKIN, "head")
for s, side in (("L", 1), ("R", -1)):
    ell(f"KID_Ear.{s}", (0.121 * side, 0.0, 1.0), (0.012, 0.024, 0.03), SKIN, "head")
mouth = ell("KID_Mouth", (0, -0.112, 0.955), (0.022, 0.008, 0.006), LIP, "head")
C.prop(root, "mouth_open", 0.0, "Mouth opening 0=closed 1=wide (silent scream in S04 ~0.5)", 0.0, 1.0)
C.drive(mouth, "scale", 2, root, "mouth_open", "0.006+0.018*var")

C.prop(root, "eyes_open", 1.0, "Upper eyelids 0=closed 1=open", 0.0, 1.0)
C.prop(root, "eye_look_x", 0.0, "Gaze left/right -1..1 (+ = character's left)", -1.0, 1.0)
C.prop(root, "eye_look_y", 0.0, "Gaze down/up -1..1", -1.0, 1.0)
C.prop(root, "brow_worry", 0.0, "Brows inner-raise 0=neutral 1=scared", 0.0, 1.0)
EYE_R, EC_Y, EC_Z = 0.026, -0.094, 1.022
for s, side in (("L", 1), ("R", -1)):
    c = Vector((0.043 * side, EC_Y, EC_Z))
    piv = pivot(f"KID_EyePivot.{s}", c, "head")
    child_of(ell(f"KID_Eye.{s}", c, (EYE_R, EYE_R, EYE_R), EYEW), piv)
    for n, r, mat, off in (("Iris", 0.0135, IRIS, 0.0046), ("Pupil", 0.0068, PUPIL, 0.004)):
        child_of(ell(f"KID_{n}.{s}", c + Vector((0, -EYE_R + off, 0)), (r, 0.006, r), mat), piv)
    C.drive(piv, "rotation_euler", 2, root, "eye_look_x", "var*0.45")
    C.drive(piv, "rotation_euler", 0, root, "eye_look_y", "var*0.3")
    # upper lid: skin dome (upper hemisphere) around the eye; rotate about X to close
    lp = pivot(f"KID_LidPivot.{s}", c, "head")
    lid = C.prim("sphere", f"KID_Lid.{s}", col, segments=32, ring_count=16, radius=EYE_R * 1.15, location=c)
    bm = bmesh.new(); bm.from_mesh(lid.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.002], context="VERTS")
    bm.to_mesh(lid.data); bm.free()
    sl = lid.modifiers.new("Solid", "SOLIDIFY"); sl.thickness = 0.0025
    C.assign(lid, SKIN); child_of(lid, lp)
    lash = C.prim("torus", f"KID_Lash.{s}", col, major_radius=EYE_R * 1.15, minor_radius=0.0026, location=c,
                  major_segments=48, minor_segments=6)
    _bm = bmesh.new(); _bm.from_mesh(lash.data)                       # keep only the front arc (no ring in profile)
    bmesh.ops.delete(_bm, geom=[v for v in _bm.verts if v.co.y > -0.45 * EYE_R], context="VERTS")
    _bm.to_mesh(lash.data); _bm.free()
    C.assign(lash, LASH); child_of(lash, lp)
    cl = ell(f"KID_Catchlight.{s}", c + Vector((-0.008, -EYE_R - 0.001, 0.009)), (0.0035, 0.0012, 0.0035), CATCH, segs=12)
    cl.visible_shadow = False; child_of(cl, piv)
    C.drive(cl, "hide_render", None, root, "eyes_open", "var<0.35")
    C.drive(cl, "hide_viewport", None, root, "eyes_open", "var<0.35")
    C.drive(lp, "rotation_euler", 0, root, "eyes_open", "-0.9+(1-var)*2.5")
    # brow on its own pivot (rotates inner end up when worried)
    bp = pivot(f"KID_BrowPivot.{s}", (0.043 * side, -0.104, 1.062), "head")
    child_of(ell(f"KID_Brow.{s}", (0.043 * side, -0.104, 1.062), (0.02, 0.006, 0.0055), HAIR), bp)
    C.drive(bp, "rotation_euler", 1, root, "brow_worry", f"{side}*var*0.35")
    C.drive(bp, "location", 2, root, "brow_worry", "1.062+0.006*var")   # pivot basis == world at rest

# ---------------- limbs + hands ----------------
for s, side in (("L", 1), ("R", -1)):
    S, E, W, T = (m(J[k], side) for k in ("S", "E", "W", "tip"))
    to_bone(C.ellipsoid_between(f"KID_UpperArm.{s}", col, S, E, 0.047, PJ), f"upperarm.{s}")
    to_bone(C.ellipsoid_between(f"KID_Forearm.{s}", col, E, W, 0.043, PJ), f"forearm.{s}")
    ell(f"KID_Shoulder.{s}", S, (0.052, 0.052, 0.052), PJ, f"upperarm.{s}")
    ell(f"KID_Elbow.{s}", E, (0.045, 0.045, 0.045), PJ, f"forearm.{s}")
    ell(f"KID_Wrist.{s}", (W[0], W[1], W[2] - 0.005), (0.022, 0.018, 0.022), SKIN, f"hand.{s}")
    ell(f"KID_Palm.{s}", (W[0] + 0.006 * side, W[1], W[2] - 0.035), (0.016, 0.03, 0.03), SKIN, f"hand.{s}")
    for i in range(4):
        b, t = FING[f"finger{i + 1}.{s}"]
        f = C.ellipsoid_between(f"KID_Finger{i + 1}.{s}", col, b, t, 0.0062, SKIN, segs=16)
        to_bone(f, f"finger{i + 1}.{s}")
        n = ell(f"KID_Nail{i + 1}.{s}", t + Vector((0.004 * side, 0, 0.006)), (0.0035, 0.0045, 0.006), NAIL, segs=12)
        to_bone(n, f"finger{i + 1}.{s}")
    b, t = FING[f"thumb.{s}"]
    to_bone(C.ellipsoid_between(f"KID_Thumb.{s}", col, b, t, 0.0075, SKIN, segs=16), f"thumb.{s}")
    Hp, K, A = (m(J[k], side) for k in ("Hp", "K", "A"))
    to_bone(C.ellipsoid_between(f"KID_Thigh.{s}", col, Hp, K, 0.062, PJ), f"thigh.{s}")
    to_bone(C.ellipsoid_between(f"KID_Shin.{s}", col, K, (A[0], A[1], A[2] + 0.05), 0.054, PJ), f"shin.{s}")
    ell(f"KID_Knee.{s}", K, (0.058, 0.058, 0.058), PJ, f"shin.{s}")
    ell(f"KID_Ankle.{s}", (A[0], A[1], A[2] + 0.015), (0.03, 0.03, 0.035), SKIN, f"shin.{s}")
    ell(f"KID_Foot.{s}", (A[0], -0.035, 0.03), (0.035, 0.075, 0.03), SKIN, f"foot.{s}")

# ---------------- anchors ----------------
def bone_empty(name, loc, bname):
    e = C.empty(name, col, loc=loc, size=0.04)
    return to_bone(e, bname)
bone_empty("ANCHOR_Forehead", (0, -0.125, 1.07), "head")
bone_empty("ANCHOR_HeadCenter", (0, 0, 1.01), "head")
bone_empty("ANCHOR_Brainstem", (0, 0.015, 0.94), "head")
bone_empty("ANCHOR_EyeL", (0.043, -0.12, 1.022), "head")
bone_empty("ANCHOR_Mouth", (0, -0.12, 0.955), "head")
bone_empty("ANCHOR_Chest", (0, -0.09, 0.76), "spine")
bone_empty("ANCHOR_Diaphragm", (0, 0, 0.68), "spine")
bone_empty("ANCHOR_HandL", (0.2, -0.01, 0.45), "hand.L")
bone_empty("ANCHOR_HandR", (-0.2, -0.01, 0.45), "hand.R")
bone_empty("ANCHOR_ThighL", (0.07, -0.05, 0.45), "thigh.L")
root["lying_howto"] = ("KID_Root.rotation_euler.x = -90deg puts the kid on its back, head toward +Y, face up; "
                       "back surface is ~0.09 m behind the spine. See scripts/kt_pose.py")
C.stats(col)
C.save(C.ASSETS / "CHR_kid.blend")
