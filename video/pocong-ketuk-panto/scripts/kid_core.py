"""kid_core: CHR_kid v2 clay builder copied from ngaca-peuting/scripts/build_kid_v2.py WITHOUT the save step.
Run via runpy from build_people.py, which derives clay adults (ibu, bapak, petugas) from it.
"""
"""CHR_kid v2 - Clay/Stylized remake (channel default) -> assets/CHR_kid.blend (v1 kept as assets/CHR_kid_v1.blend).

Same rig, bone names, object-name families, anchors and KID_Root controls as v1 (eyes_open, eye_look_x/y, mouth_open,
brow_worry, breath), so every shot script keeps working. What changes:
  * body = ONE fused clay mesh (voxel-remeshed ellipsoids + smoothing) skinned to the rig with smooth distance weights;
    each arm is its own fused mesh (shoulder-elbow-wrist melt together, no separate tubes)
  * chubby proportions, mustard tee + navy pants + sneakers (solid clay colours, no stripe seams)
  * glossy black bead eyes on sliding pivots (gaze reads as the beads move), skin lid domes, small separate brows,
    rounded nose, cheek blush, chunky clay hair clumps
  * matte plasticine shader (roughness 0.6-0.75), light SSS on skin, Noise+Voronoi fingerprint bump
Usage: blender -b --python scripts/build_kid_v2.py"""
import sys, pathlib, math, shutil
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bmesh
import bpy
from mathutils import Vector, Matrix
import pk_build as C

deg = math.radians

C.reset()
col = C.collection("CHR_kid")
root = C.empty("KID_Root", col, kind="CIRCLE", size=0.3)
root["height_m"] = 1.15
root["style"] = "clay/stylized child v2 (fused body, bead eyes), no real-person likeness"
root["version"] = 2


# ---------------------------------------------------------------- clay materials
def clay(name, color, rough=0.68, sss=0.0, bump=0.07, scale=55.0, coat=0.0):
    m = C.principled(name, color, rough=rough, coat=coat)
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (0.9, 0.42, 0.28)
        b.inputs["Subsurface Scale"].default_value = 0.015
    tc = C.node(nt, "ShaderNodeTexCoord", loc=(-900, -300))
    nz = C.node(nt, "ShaderNodeTexNoise", loc=(-700, -250), Scale=scale, Detail=4.0)
    vo = C.node(nt, "ShaderNodeTexVoronoi", loc=(-700, -500), Scale=scale * 2.4)
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"]); nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    mx = C.node(nt, "ShaderNodeMath", loc=(-480, -350)); mx.operation = "MULTIPLY_ADD"
    nt.links.new(vo.outputs["Distance"], mx.inputs[0]); mx.inputs[1].default_value = 0.35; nt.links.new(nz.outputs["Fac"], mx.inputs[2])
    bp = C.node(nt, "ShaderNodeBump", loc=(-260, -350), Strength=bump, Distance=0.015)
    nt.links.new(mx.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


SKIN = clay("MAT_Kid_Skin", (0.70, 0.47, 0.34), rough=0.62, sss=0.12, bump=0.05)
BLUSH = clay("MAT_Kid_Blush", (0.86, 0.42, 0.38), rough=0.65, sss=0.1, bump=0.04)
SHIRT = clay("MAT_Kid_Shirt", (0.93, 0.62, 0.14), rough=0.74, bump=0.09, scale=80)
SHIRT_RIB = clay("MAT_Kid_ShirtRib", (0.82, 0.48, 0.08), rough=0.74, bump=0.06)
PANTS = clay("MAT_Kid_Pants", (0.11, 0.15, 0.32), rough=0.72, bump=0.09, scale=80)
SHOE = clay("MAT_Kid_Shoe", (0.92, 0.91, 0.88), rough=0.6)
SOLE = clay("MAT_Kid_Sole", (0.85, 0.3, 0.25), rough=0.6)
HAIR = clay("MAT_Kid_Hair", (0.045, 0.03, 0.022), rough=0.6, bump=0.12, scale=35)
BEAD = C.principled("MAT_Kid_EyeBead", (0.008, 0.007, 0.007), rough=0.06, coat=1.0)
IRIS = C.principled("MAT_Kid_Iris", (0.025, 0.014, 0.01), rough=0.05, coat=1.0)    # near-black: reads as a glossy bead
LIP = clay("MAT_Kid_Mouth", (0.32, 0.08, 0.08), rough=0.5, bump=0.02)
CATCH = C.principled("MAT_Kid_Catchlight", (1, 1, 1), rough=0.2, emit=(1, 1, 1), emit_strength=2.0)

# ---------------------------------------------------------------- rig (identical to v1)
J = {
    "hips": (0, 0, 0.58), "chest": (0, 0, 0.84), "neck": (0, 0, 0.88), "head": (0, 0, 1.01),
    "S": (0.135, 0, 0.83), "E": (0.17, 0.01, 0.66), "W": (0.19, 0, 0.5), "tip": (0.2, -0.005, 0.44),
    "Hp": (0.068, 0, 0.56), "K": (0.072, -0.01, 0.32), "A": (0.072, 0, 0.07), "T": (0.072, -0.1, 0.025),
}
m = lambda p, side: (p[0] * side, p[1], p[2])
ad = bpy.data.armatures.new("KID_RigData"); ad.display_type = "STICK"
rig = bpy.data.objects.new("KID_Rig", ad); col.objects.link(rig); rig.parent = root
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")


def bone(name, h, t, parent=None):
    b = ad.edit_bones.new(name); b.head, b.tail = Vector(h), Vector(t)
    if parent:
        b.parent = ad.edit_bones[parent]
    return b


bone("pelvis", J["hips"], (0, 0, 0.64)); bone("spine", (0, 0, 0.62), J["chest"], "pelvis")
bone("neck", J["chest"], J["neck"], "spine"); bone("head", J["neck"], (0, 0, 1.15), "neck")
FING = {}
for s, side in (("L", 1), ("R", -1)):
    bone(f"upperarm.{s}", m(J["S"], side), m(J["E"], side), "spine")
    bone(f"forearm.{s}", m(J["E"], side), m(J["W"], side), f"upperarm.{s}")
    bone(f"hand.{s}", m(J["W"], side), m(J["tip"], side), f"forearm.{s}")
    Wv = Vector(m(J["W"], side))
    for i, dy in enumerate((-0.019, -0.006, 0.007, 0.019)):
        base = Wv + Vector((0.009 * side, dy, -0.058))
        tip = base + Vector((0.002 * side, -0.003, -0.036 + 0.005 * abs(i - 1.5)))
        bone(f"finger{i + 1}.{s}", base, tip, f"hand.{s}"); FING[f"finger{i + 1}.{s}"] = (base, tip)
    tb = Wv + Vector((-0.004 * side, -0.024, -0.022)); tt = tb + Vector((-0.004 * side, -0.016, -0.026))
    bone(f"thumb.{s}", tb, tt, f"hand.{s}"); FING[f"thumb.{s}"] = (tb, tt)
    bone(f"thigh.{s}", m(J["Hp"], side), m(J["K"], side), "pelvis")
    bone(f"shin.{s}", m(J["K"], side), m(J["A"], side), f"thigh.{s}")
    bone(f"foot.{s}", m(J["A"], side), m(J["T"], side), f"shin.{s}")
bpy.ops.object.mode_set(mode="OBJECT")
BONES = {b.name: (b.head_local.copy(), b.tail_local.copy()) for b in ad.bones}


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


def ell(name, center, scale, mat, bname=None, segs=36, sub=0):
    o = C.prim("sphere", name, col, segments=segs, ring_count=segs // 2, radius=1.0, location=center)
    o.scale = scale; C.assign(o, mat)
    if sub:
        C.subsurf(o, sub)
    if bname:
        to_bone(o, bname)
    return o


def fit_ring(name, obj, center, axis, minor, mat, bname, pad=0.004, band=0.006, near=None):
    """Rib/cuff whose radii are measured from obj's cross-section at center (so it hugs the surface)."""
    c, ax = Vector(center), Vector(axis).normalized()
    q = ax.to_track_quat("Z", "Y"); u, v = q @ Vector((1, 0, 0)), q @ Vector((0, 1, 0))
    ru = rv = 0.0
    mw = obj.matrix_world
    for vt in obj.data.vertices:
        d = (mw @ vt.co) - c          # world space (fused meshes keep their first part's origin)
        if abs(d.dot(ax)) < band and (near is None or (d - ax * d.dot(ax)).length < near):
            ru, rv = max(ru, abs(d.dot(u))), max(rv, abs(d.dot(v)))
    return ring(name, c, (ru + pad, rv + pad), minor, mat, bname, axis=ax)


def ring(name, center, radii, minor, mat, bname, axis=None):
    """Rib/cuff: torus with real major radii (x, y) and an unsquashed tube."""
    o = C.prim("torus", name, col, major_radius=radii[0], minor_radius=minor, major_segments=48, minor_segments=12, location=center)
    for v in o.data.vertices:
        v.co.y *= radii[1] / radii[0]
    if axis is not None:
        o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector(axis).to_track_quat("Z", "Y")
    C.assign(o, mat); C.subsurf(o, 1)
    return to_bone(o, bname)


# ---------------------------------------------------------------- fused clay meshes
def fuse(name, parts, voxel=0.0048, smooth_iter=14):
    """Join ellipsoid parts, voxel-remesh into one manifold surface, then smooth for clay fillets."""
    objs = []
    for kind, a, b, r in parts:
        if kind == "tube":                      # ("tube", [points], [radii], None): smooth tapered limb, no joint bulges
            pts, rads = [Vector(x) for x in a], b
            for i in range(len(pts) - 1):
                n = max(2, int((pts[i + 1] - pts[i]).length / 0.01))
                for k in range(n + (1 if i == len(pts) - 2 else 0)):
                    t = k / n
                    rr = rads[i] + (rads[i + 1] - rads[i]) * t
                    o = C.prim("sphere", "_tmp", col, segments=20, ring_count=10, radius=rr, location=pts[i].lerp(pts[i + 1], t))
                    objs.append(o)
        elif kind == "cap":
            objs.append(C.ellipsoid_between("_tmp", col, a, b, r, segs=24))
        else:                                   # ("ell", center, scale, None)
            o = C.prim("sphere", "_tmp", col, segments=24, ring_count=12, radius=1.0, location=a); o.scale = b; objs.append(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    bpy.ops.object.join()
    o = bpy.context.active_object; o.name = o.data.name = name
    rm = o.modifiers.new("Remesh", "REMESH"); rm.mode = "VOXEL"; rm.voxel_size = voxel; rm.adaptivity = 0.0
    bpy.ops.object.modifier_apply(modifier=rm.name)
    sm = o.modifiers.new("Smooth", "SMOOTH"); sm.factor = 0.6; sm.iterations = smooth_iter
    bpy.ops.object.modifier_apply(modifier=sm.name)
    C.set_smooth(o)
    return o


def seg_dist(p, a, b):
    ab = b - a; t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-9)))
    return (p - (a + ab * t)).length, t


def skin_to(o, bones, side_filter=None, power=4.0, band=0.04):
    """Smooth distance-based weights (deterministic, no bone-heat). side_filter: {bone: +1/-1} keeps L/R apart."""
    for bn in bones:
        if bn not in o.vertex_groups:
            o.vertex_groups.new(name=bn)
    for v in o.data.vertices:
        p = o.matrix_world @ v.co
        ds = {}
        for bn in bones:
            if side_filter and bn in side_filter and p.x * side_filter[bn] < -0.012:
                continue
            ds[bn] = seg_dist(p, *BONES[bn])[0]
        dmin = min(ds.values())
        ws = {bn: 1.0 / (d + 0.004) ** power for bn, d in ds.items() if d < dmin + band}
        tot = sum(ws.values())
        for bn, w in ws.items():
            o.vertex_groups[bn].add([v.index], w / tot, "REPLACE")
    am = o.modifiers.new("Armature", "ARMATURE"); am.object = rig; am.use_deform_preserve_volume = True
    o.parent = rig
    return o


def zone_materials(o, fn):
    """fn(world_point) -> material; assigns per face."""
    mats = []
    for p in o.data.polygons:
        mt = fn(o.matrix_world @ p.center)
        if mt.name not in [x.name for x in o.data.materials]:
            o.data.materials.append(mt)
        p.material_index = [x.name for x in o.data.materials].index(mt.name)


# body: torso + belly + pelvis + neck + both legs (pants down to the ankles)
body_parts = [("ell", (0, 0, 0.735), (0.132, 0.102, 0.16), None), ("ell", (0, -0.018, 0.655), (0.125, 0.1, 0.105), None),
              ("ell", (0, 0, 0.595), (0.128, 0.098, 0.085), None), ("ell", (0, 0, 0.885), (0.046, 0.044, 0.055), None),
              ("ell", (0, 0, 0.815), (0.105, 0.08, 0.05), None)]
for side in (1, -1):
    Hp, K, A = (Vector(m(J[k], side)) for k in ("Hp", "K", "A"))
    body_parts += [("tube", [Hp + Vector((0, 0, 0.02)), K, A + Vector((0, 0, 0.045))], [0.066, 0.058, 0.053], None)]
body = fuse("KID_Torso", body_parts)
HEM_Z, COLLAR_Z = 0.565, 0.855
zone_materials(body, lambda p: SKIN if p.z > COLLAR_Z else SHIRT if p.z > HEM_Z else PANTS)
skin_to(body, ["pelvis", "spine", "neck", "thigh.L", "thigh.R", "shin.L", "shin.R"],
        side_filter={"thigh.L": 1, "shin.L": 1, "thigh.R": -1, "shin.R": -1})
# breathing: shape key pushes the chest out (driven by KID_Root['breath'])
body.shape_key_add(name="Basis"); sk = body.shape_key_add(name="breath")
for i, v in enumerate(body.data.vertices):
    if 0.64 < v.co.z < 0.84:
        k = math.sin(math.pi * (v.co.z - 0.64) / 0.2)
        sk.data[i].co = v.co + Vector((v.co.x * 0.05 * k, v.co.y * 0.12 * k, 0))
C.prop(root, "breath", 0.0, "Chest breathing 0=exhaled 1=inhaled (shape key on KID_Torso)", 0.0, 1.0)
fc = sk.driver_add("value"); d = fc.driver; d.type = "SCRIPTED"; vv = d.variables.new(); vv.name = "var"
vv.targets[0].id = root; vv.targets[0].data_path = '["breath"]'; d.expression = "var"
fit_ring("KID_Collar", body, (0, 0, COLLAR_Z), (0, 0, 1), 0.015, SHIRT_RIB, "spine", pad=0.007, band=0.004)
fit_ring("KID_Hem", body, (0, -0.004, HEM_Z), (0, 0, 1), 0.016, SHIRT_RIB, "pelvis", pad=0.007, band=0.004)
for i, z in enumerate((0.8, 0.74)):
    b = C.prim("sphere", f"KID_Button{i}", col, segments=12, ring_count=6, radius=0.007, location=(0, -0.103 + (0.8 - z) * 0.02, z))
    b.scale = (1, 0.45, 1); C.assign(b, SHIRT_RIB); to_bone(b, "spine")

# arms: one fused mesh each (sleeve + skin), cuff ring at the sleeve end
for s, side in (("L", 1), ("R", -1)):
    S, E, Wv = (Vector(m(J[k], side)) for k in ("S", "E", "W"))
    arm = fuse(f"KID_UpperArm.{s}", [("ell", S, (0.058, 0.056, 0.058), None),
                                     ("tube", [S, E, Wv + Vector((0, 0, 0.012))], [0.052, 0.046, 0.04], None)], smooth_iter=12)
    SLEEVE_T = 0.55

    def arm_zone(p, S=S, E=E):
        return SHIRT if seg_dist(p, S, E)[1] < SLEEVE_T else SKIN
    zone_materials(arm, arm_zone)
    skin_to(arm, [f"upperarm.{s}", f"forearm.{s}"], power=5.0, band=0.03)
    cuff_c = S + (E - S) * SLEEVE_T
    fit_ring(f"KID_Sleeve.{s}", arm, cuff_c, E - S, 0.013, SHIRT_RIB, f"upperarm.{s}", pad=0.006, band=0.004)
    # hands: chubby clay mitten-hands with separate fingers (finger bones kept for twitches/pointing)
    ell(f"KID_Wrist.{s}", (Wv.x, Wv.y, Wv.z - 0.006), (0.026, 0.022, 0.026), SKIN, f"hand.{s}", segs=24)
    ell(f"KID_Palm.{s}", (Wv.x + 0.007 * side, Wv.y, Wv.z - 0.038), (0.02, 0.034, 0.035), SKIN, f"hand.{s}", segs=32, sub=1)
    for i in range(4):
        b, t = FING[f"finger{i + 1}.{s}"]
        fo = C.ellipsoid_between(f"KID_Finger{i + 1}.{s}", col, b, t, 0.0088, SKIN, segs=16)
        to_bone(fo, f"finger{i + 1}.{s}")
    b, t = FING[f"thumb.{s}"]
    to_bone(C.ellipsoid_between(f"KID_Thumb.{s}", col, b, t, 0.0095, SKIN, segs=16), f"thumb.{s}")
    # pants cuff + sneakers
    A = Vector(m(J["A"], side))
    fit_ring(f"KID_PantsCuff.{s}", body, (A.x, A.y, A.z + 0.05), (0, 0, 1), 0.011, PANTS, f"shin.{s}", pad=0.004, band=0.004, near=0.08)
    ell(f"KID_Ankle.{s}", (A.x, A.y, A.z + 0.02), (0.034, 0.034, 0.03), SKIN, f"shin.{s}", segs=24)
    ell(f"KID_Foot.{s}", (A.x, -0.032, 0.045), (0.047, 0.088, 0.042), SHOE, f"foot.{s}", sub=1)
    ell(f"KID_ShoeSole.{s}", (A.x, -0.03, 0.013), (0.05, 0.092, 0.013), SOLE, f"foot.{s}")
    ell(f"KID_ShoeToe.{s}", (A.x, -0.095, 0.04), (0.036, 0.03, 0.028), SOLE, f"foot.{s}")

# ---------------------------------------------------------------- head (rigid on the head bone)
HC = Vector(J["head"])
# cheek blush is painted in the head shader (object space of the unit head sphere) - no floating geometry
FACE = clay("MAT_Kid_SkinFace", (0.70, 0.47, 0.34), rough=0.62, sss=0.12, bump=0.05)
_nt = FACE.node_tree; _b = _nt.nodes["Principled BSDF"]; _tc = C.node(_nt, "ShaderNodeTexCoord", loc=(-1400, 300))
_acc = None
for _sx in (0.53, -0.53):
    _d = _nt.nodes.new("ShaderNodeVectorMath"); _d.operation = "DISTANCE"; _d.inputs[1].default_value = (_sx, -0.8, -0.26)
    _nt.links.new(_tc.outputs["Object"], _d.inputs[0])
    if _acc is None:
        _acc = _d
    else:
        _mn = _nt.nodes.new("ShaderNodeMath"); _mn.operation = "MINIMUM"
        _nt.links.new(_acc.outputs["Value"], _mn.inputs[0]); _nt.links.new(_d.outputs["Value"], _mn.inputs[1]); _acc = _mn
_mr = _nt.nodes.new("ShaderNodeMapRange")
_mr.inputs["From Min"].default_value, _mr.inputs["From Max"].default_value = 0.1, 0.3
_mr.inputs["To Min"].default_value, _mr.inputs["To Max"].default_value = 0.6, 0.0
_nt.links.new(_acc.outputs["Value"], _mr.inputs["Value"])
_mx = _nt.nodes.new("ShaderNodeMix"); _mx.data_type = "RGBA"
_mx.inputs["A"].default_value = (0.70, 0.47, 0.34, 1); _mx.inputs["B"].default_value = (0.86, 0.40, 0.36, 1)
_nt.links.new(_mr.outputs["Result"], _mx.inputs["Factor"]); _nt.links.new(_mx.outputs["Result"], _b.inputs["Base Color"])
head = ell("KID_Head", HC, (0.136, 0.13, 0.142), FACE, "head", segs=64, sub=1)
ell("KID_Nose", (0, -0.133, 0.997), (0.018, 0.014, 0.016), SKIN, "head", segs=32)
for s, side in (("L", 1), ("R", -1)):
    ell(f"KID_Ear.{s}", (0.136 * side, 0.0, 1.0), (0.017, 0.028, 0.034), SKIN, "head", segs=24)
    ell(f"KID_EarIn.{s}", (0.142 * side, -0.004, 1.0), (0.008, 0.017, 0.022), BLUSH, "head", segs=16)
mouth = ell("KID_Mouth", (0, -0.12, 0.952), (0.021, 0.008, 0.006), LIP, "head", segs=24)
C.prop(root, "mouth_open", 0.0, "Mouth opening 0=closed 1=wide", 0.0, 1.0)
C.drive(mouth, "scale", 2, root, "mouth_open", "0.006+0.019*var")

# hair: cap + chunky clay clumps, joined into one object
hair = C.prim("sphere", "KID_Hair", col, segments=48, ring_count=24, radius=0.146, location=(0, 0.01, 1.03))
bm = bmesh.new(); bm.from_mesh(hair.data)
kill = [v for v in bm.verts if v.co.z < -0.1 + 0.18 * max(0.0, min(1.0, (-v.co.y + 0.14) / 0.28))]
bmesh.ops.delete(bm, geom=kill, context="VERTS"); bm.to_mesh(hair.data); bm.free()
sol = hair.modifiers.new("Thick", "SOLIDIFY"); sol.thickness = 0.014; sol.offset = 1.0
bpy.context.view_layer.objects.active = hair; bpy.ops.object.modifier_apply(modifier=sol.name)
clumps = []
for i, (x, z, rx, rz, tilt) in enumerate(((-0.075, 1.098, 0.04, 0.032, 25), (-0.032, 1.108, 0.042, 0.034, 8), (0.012, 1.11, 0.044, 0.035, -6),
                                          (0.056, 1.102, 0.04, 0.032, -18), (0.094, 1.085, 0.032, 0.03, -32))):
    y = -0.122 + 0.25 * (x ** 2) / 0.1
    c = C.prim("sphere", "_clump", col, segments=24, ring_count=12, radius=1.0, location=(x, y, z))
    c.location.y += 0.012; c.scale = (rx * 0.72, 0.024, rz * 0.62); c.rotation_euler = (deg(-25), deg(tilt), 0); clumps.append(c)
for i, (x, y, z) in enumerate(((-0.05, -0.02, 1.17), (0.03, 0.0, 1.175), (0.0, 0.07, 1.16), (-0.09, 0.05, 1.12), (0.09, 0.05, 1.125))):
    c = C.prim("sphere", "_clump", col, segments=24, ring_count=12, radius=1.0, location=(x, y, z))
    c.location.z -= 0.012; c.scale = (0.036, 0.036, 0.024); c.rotation_euler = (deg(10 * (i - 2)), deg(15 * (i % 3 - 1)), 0); clumps.append(c)
bpy.ops.object.select_all(action="DESELECT")
for o in clumps + [hair]:
    o.select_set(True)
bpy.context.view_layer.objects.active = hair
bpy.ops.object.join()
hair.name = hair.data.name = "KID_Hair"
C.assign(hair, HAIR); C.subsurf(hair, 1); C.set_smooth(hair); to_bone(hair, "head")

# eyes: glossy bead on a pivot behind it (rotation slides the bead across the face = readable gaze)
C.prop(root, "eyes_open", 1.0, "Upper eyelids 0=closed 1=open", 0.0, 1.0)
C.prop(root, "eye_look_x", 0.0, "Gaze left/right -1..1 (+ = character's left)", -1.0, 1.0)
C.prop(root, "eye_look_y", 0.0, "Gaze down/up -1..1", -1.0, 1.0)
C.prop(root, "brow_worry", 0.0, "Brows inner-raise 0=neutral 1=scared (negative = cheeky/angry)", -1.0, 1.0)
EYE_R, EYE_Y, EYE_Z, EYE_X = 0.021, -0.109, 1.018, 0.047
for s, side in (("L", 1), ("R", -1)):
    c = Vector((EYE_X * side, EYE_Y, EYE_Z))
    piv = pivot(f"KID_EyePivot.{s}", c + Vector((0, 0.035, 0)), "head")
    child_of(ell(f"KID_Eye.{s}", c, (EYE_R, EYE_R * 0.82, EYE_R), BEAD, segs=32), piv)
    child_of(ell(f"KID_Iris.{s}", c + Vector((0, -EYE_R * 0.62, 0)), (EYE_R * 0.62, 0.004, EYE_R * 0.62), IRIS, segs=24), piv)
    cl = ell(f"KID_Catchlight.{s}", c + Vector((-0.007 * side, -EYE_R * 0.82 - 0.0008, 0.008)), (0.0048, 0.0012, 0.0048), CATCH, segs=12)
    cl.visible_shadow = False; child_of(cl, piv)
    cl2 = ell(f"KID_Catchlight2.{s}", c + Vector((0.006 * side, -EYE_R * 0.8 - 0.0008, -0.007)), (0.0022, 0.0008, 0.0022), CATCH, segs=8)
    cl2.visible_shadow = False; child_of(cl2, piv)
    C.drive(piv, "rotation_euler", 2, root, "eye_look_x", "var*0.24")
    C.drive(piv, "rotation_euler", 0, root, "eye_look_y", "var*0.22")
    for o in (cl, cl2):
        C.drive(o, "hide_render", None, root, "eyes_open", "var<0.35")
        C.drive(o, "hide_viewport", None, root, "eyes_open", "var<0.35")
    lp = C.empty(f"KID_LidPivot.{s}", col, loc=c, size=0.02); lp.rotation_mode = "XYZ"
    child_of(lp, piv)                    # lid + lash ride with the sliding bead: no lid/bead mismatch when glancing
    lid = C.prim("sphere", f"KID_Lid.{s}", col, segments=32, ring_count=16, radius=EYE_R * 1.1, location=c)
    bm = bmesh.new(); bm.from_mesh(lid.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.002], context="VERTS"); bm.to_mesh(lid.data); bm.free()
    sl = lid.modifiers.new("Solid", "SOLIDIFY"); sl.thickness = 0.003
    C.assign(lid, SKIN); C.set_smooth(lid); child_of(lid, lp)
    lash = C.prim("torus", f"KID_Lash.{s}", col, major_radius=EYE_R * 1.13, minor_radius=0.0022, location=c,
                  major_segments=48, minor_segments=8)
    _bm = bmesh.new(); _bm.from_mesh(lash.data)                     # front arc only = lash line / closed-eye line
    bmesh.ops.delete(_bm, geom=[v for v in _bm.verts if v.co.y > -0.35 * EYE_R], context="VERTS"); _bm.to_mesh(lash.data); _bm.free()
    C.assign(lash, HAIR); C.set_smooth(lash); child_of(lash, lp)
    shut = C.prim("torus", f"KID_LashClosed.{s}", col, major_radius=EYE_R * 0.85, minor_radius=0.0028,
                  location=(EYE_X * side, -0.127, EYE_Z + 0.006), rotation=(deg(90), 0, 0), major_segments=40, minor_segments=8)
    _bm = bmesh.new(); _bm.from_mesh(shut.data)                     # lower half only: a soft closed-eye curve
    bmesh.ops.delete(_bm, geom=[v for v in _bm.verts if v.co.y > -0.25 * EYE_R], context="VERTS"); _bm.to_mesh(shut.data); _bm.free()
    C.assign(shut, HAIR); C.set_smooth(shut); to_bone(shut, "head")
    C.drive(shut, "hide_render", None, root, "eyes_open", "var>=0.2"); C.drive(shut, "hide_viewport", None, root, "eyes_open", "var>=0.2")
    C.drive(lid, "hide_render", None, root, "eyes_open", "var<0.2 or var>0.92")
    C.drive(lid, "hide_viewport", None, root, "eyes_open", "var<0.2 or var>0.92")
    for o in [x for x in piv.children if x.type == "MESH" and x is not lid and x is not lash] + [lash]:
        if not o.name.startswith("KID_Catchlight"):
            C.drive(o, "hide_render", None, root, "eyes_open", "var<0.2"); C.drive(o, "hide_viewport", None, root, "eyes_open", "var<0.2")
    C.drive(lp, "rotation_euler", 0, root, "eyes_open", "-0.95+(1-var)*2.55")
    bp = pivot(f"KID_BrowPivot.{s}", (EYE_X * side, -0.115, 1.062), "head")
    br = C.ellipsoid_between(f"KID_Brow.{s}", col, (EYE_X * side - 0.016 * side, -0.115, 1.061), (EYE_X * side + 0.016 * side, -0.112, 1.064), 0.0058, HAIR, segs=16)
    child_of(br, bp)
    C.drive(bp, "rotation_euler", 1, root, "brow_worry", f"{side}*var*0.38")
    C.drive(bp, "location", 2, root, "brow_worry", "1.062+0.006*var")


# ---------------------------------------------------------------- anchors (same names/places as v1)
def bone_empty(name, loc, bname):
    return to_bone(C.empty(name, col, loc=loc, size=0.04), bname)


bone_empty("ANCHOR_Forehead", (0, -0.13, 1.07), "head")
bone_empty("ANCHOR_HeadCenter", (0, 0, 1.01), "head")
bone_empty("ANCHOR_Brainstem", (0, 0.015, 0.94), "head")
bone_empty("ANCHOR_EyeL", (EYE_X, -0.13, EYE_Z), "head")
bone_empty("ANCHOR_Mouth", (0, -0.127, 0.952), "head")
bone_empty("ANCHOR_Chest", (0, -0.1, 0.76), "spine")
bone_empty("ANCHOR_Diaphragm", (0, 0, 0.68), "spine")
bone_empty("ANCHOR_HandL", (0.2, -0.01, 0.45), "hand.L")
bone_empty("ANCHOR_HandR", (-0.2, -0.01, 0.45), "hand.R")
bone_empty("ANCHOR_ThighL", (0.07, -0.05, 0.45), "thigh.L")
root["lying_howto"] = "KID_Root.rotation_euler.x = -90deg puts the kid on its back, head toward +Y, face up. See scripts/np_pose.py"
C.stats(col)
