"""Clay/Stylized ADULTS derived from the CHR_kid v2 builder -> assets/CHR_<variant>.blend (Blender 5.2, Eevee).

How: kid_core.py (copy of ngaca-peuting build_kid_v2.py without the save step) builds the kid; then a deterministic
'grow' mapping T(p) turns it into an adult (~1.62 m): legs and torso stretched, torso/legs widened, head KEPT the kid's
size (stylized adult, ~5.8 heads tall). Fused skinned meshes get T applied per vertex (incl. shape keys); rigid
bone-parented parts are moved as whole groups (head group, hand group per side, foot group per side), rings/buttons
follow their centre and widen with the body. Bones are re-rested with the same mapping, so every pose helper
(pk_pose.aim_bone with rig_name) keeps working. Then a variant outfit is added.

Variants (no real-person likeness, no uniforms/insignia):
  ibu      mother: maroon clay hijab (dome + shoulder drape, face opening), long-sleeve sage tunic, dark kulot
  bapak    neighbourhood-watch dad: black peci, clay moustache, grey-blue tee, plaid sarung slung across the chest, khaki pants
  petugas  generic desk officer: light grey-blue long-sleeve shirt with collar, navy trousers, black shoes (NO badge/logo)
Names: KID_* -> <P>_*, ANCHOR_* -> <P>ANCHOR_*, collection CHR_<variant>. Controls on <P>_Root are the kid's
(eyes_open, eye_look_x/y, mouth_open, brow_worry, breath).
Usage: blender -b --python scripts/build_people.py -- ibu|bapak|petugas"""
import sys, pathlib, math, runpy
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bmesh
import bpy
from mathutils import Vector, Matrix
import pk_build as C

deg = math.radians
VARIANT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "ibu"
PREFIX = {"ibu": "IBU", "bapak": "BPK", "petugas": "PTG"}[VARIANT]
TORSO_W = {"ibu": 1.28, "bapak": 1.40, "petugas": 1.32}[VARIANT]

G = runpy.run_path(str(HERE / "kid_core.py"))          # builds the kid into the current (fresh) scene
rig, root, col = G["rig"], G["root"], G["col"]
J = G["J"]


# ---------------------------------------------------------------- grow mapping kid -> adult
def _pw(x, xs, ys):
    if x <= xs[0]:
        return ys[0] + (x - xs[0])
    for i in range(len(xs) - 1):
        if x <= xs[i + 1]:
            t = (x - xs[i]) / (xs[i + 1] - xs[i])
            return ys[i] + (ys[i + 1] - ys[i]) * t
    return ys[-1] + (x - xs[-1])


ZK = [0.0, 0.07, 0.32, 0.58, 0.84, 0.88]
ZA = [0.0, 0.08, 0.47, 0.88, 1.30, 1.36]               # above 0.88 the head region is a rigid +0.48 shift
HEAD_DZ = 0.48


def zmap(z):
    return z + HEAD_DZ if z >= 0.88 else _pw(z, ZK, ZA)


def _ss(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def wf(z):
    leg, neck = 1.18, 1.12
    w = 1.15 + (leg - 1.15) * _ss(0.03, 0.09, z)
    w += (TORSO_W - leg) * _ss(0.52, 0.62, z)
    w += (neck - TORSO_W) * _ss(0.80, 0.86, z)
    w += (1.0 - neck) * _ss(0.87, 0.90, z)
    return w


def T(p):
    p = Vector(p)
    k = wf(p.z)
    return Vector((p.x * k, p.y * k, zmap(p.z)))


HC = Vector(J["head"])
W = {s: Vector((J["W"][0] * sg, J["W"][1], J["W"][2])) for s, sg in (("L", 1), ("R", -1))}
A = {s: Vector((J["A"][0] * sg, J["A"][1], J["A"][2])) for s, sg in (("L", 1), ("R", -1))}


def group_delta(o):
    """Rigid groups move as one piece (no gaps between palm/fingers, foot/ankle, head parts)."""
    b = o.parent_bone
    c = o.matrix_world.translation
    side = b.split(".")[-1] if "." in b else ("L" if c.x >= 0 else "R")
    if b in ("head",) or c.z > 0.90:
        return T(HC) - HC, False
    if b.startswith(("hand.", "finger", "thumb")):
        return T(W[side]) - W[side], False
    if b.startswith("foot.") or (b.startswith("shin.") and c.z < 0.105):
        return T(A[side]) - A[side], False
    return T(c) - c, True        # rings/buttons/anchors on the body: follow their centre, widen with the body


bpy.context.view_layer.update()
rigid = []
for o in bpy.data.objects:
    if o.parent is rig and o.parent_type == "BONE":
        d, widen = group_delta(o)
        rigid.append((o, o.matrix_world.copy(), d, widen and o.type == "MESH"))

# re-rest bones
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
for eb in rig.data.edit_bones:
    n = eb.name
    side = n.split(".")[-1] if "." in n else None
    if n.startswith(("hand.", "finger", "thumb")):
        d = T(W[side]) - W[side]; eb.head = eb.head + d; eb.tail = eb.tail + d
    elif n.startswith("foot."):
        d = T(A[side]) - A[side]; eb.head = eb.head + d; eb.tail = eb.tail + d
    else:
        eb.head, eb.tail = T(eb.head), T(eb.tail)
bpy.ops.object.mode_set(mode="OBJECT")

# fused skinned meshes: vertices (and shape keys) through T
for o in bpy.data.objects:
    if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers):
        mw, mwi = o.matrix_world.copy(), o.matrix_world.inverted()
        if o.data.shape_keys:
            for kb in o.data.shape_keys.key_blocks:
                for pt in kb.data:
                    pt.co = mwi @ T(mw @ pt.co)
        for v in o.data.vertices:
            v.co = mwi @ T(mw @ v.co)
        o.data.update()

bpy.context.view_layer.update()
for o, mw, d, widen in rigid:
    c = mw.translation.copy()
    m = Matrix.Translation(d) @ mw
    if widen:
        k = wf(c.z) / 1.0
        m = Matrix.Translation(c + d) @ Matrix.Diagonal((k, k, 1.0, 1.0)) @ Matrix.Translation(-(c + d)) @ m
    o.matrix_world = m
bpy.context.view_layer.update()

# ---------------------------------------------------------------- rename to the variant prefix
for o in list(col.all_objects):
    base = o.name
    if base.startswith("KID_"):
        o.name = PREFIX + "_" + base[4:]
    elif base.startswith("ANCHOR_"):
        o.name = PREFIX + base
    if o.data is not None and hasattr(o.data, "name"):
        o.data.name = o.name
col.name = f"CHR_{VARIANT}"
for mt in bpy.data.materials:
    if mt.name.startswith("MAT_Kid_"):
        mt.name = f"MAT_{PREFIX.title()}_" + mt.name[8:]
root["height_m"] = round(zmap(1.15) + 0.0, 3)
root["style"] = f"clay/stylized adult '{VARIANT}' derived from CHR_kid v2 (kid head size kept), no real-person likeness"
root["version"] = 1
P = lambda n: bpy.data.objects[f"{PREFIX}_{n}"]
MATS = {m.name.split("_", 2)[2]: m for m in bpy.data.materials if m.name.startswith(f"MAT_{PREFIX.title()}_")}
clay = G["clay"]
HCa = T(HC)


def recolor(key, rgb):
    m = MATS[key]
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    m.diffuse_color = (*rgb, 1)


def bone_parent(o, bname):
    bpy.context.view_layer.update()
    mw = o.matrix_world.copy()
    o.parent = rig; o.parent_type = "BONE"; o.parent_bone = bname
    bpy.context.view_layer.update()
    o.matrix_world = mw
    return o


def fit_torus(name, obj, center, axis, minor, mat, bname, pad=0.006, band=0.005):
    c, ax = Vector(center), Vector(axis).normalized()
    q = ax.to_track_quat("Z", "Y"); u, v = q @ Vector((1, 0, 0)), q @ Vector((0, 1, 0))
    ru = rv = 0.0
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg); me = ev.to_mesh(); mw = obj.matrix_world
    for vt in me.vertices:
        d = (mw @ vt.co) - c
        if abs(d.dot(ax)) < band and (d - ax * d.dot(ax)).length < 0.16:
            ru, rv = max(ru, abs(d.dot(u))), max(rv, abs(d.dot(v)))
    ev.to_mesh_clear()
    o = C.prim("torus", name, col, major_radius=ru + pad, minor_radius=minor, major_segments=48, minor_segments=12, location=c)
    for vv in o.data.vertices:
        vv.co.y *= (rv + pad) / (ru + pad)
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = q
    C.assign(o, mat); C.subsurf(o, 1)
    return bone_parent(o, bname)


def joint_wrist_cuffs(mat):
    for s in ("L", "R"):
        wv = T(W[s])
        sv = T(Vector((J["S"][0] * (1 if s == "L" else -1), 0, J["S"][2])))
        fit_torus(f"{PREFIX}_WristCuff.{s}", P(f"UpperArm.{s}"), wv + (sv - wv).normalized() * 0.03, sv - wv, 0.012, mat, f"forearm.{s}")


def long_sleeves(mat):
    for s in ("L", "R"):
        arm = P(f"UpperArm.{s}")
        for p in arm.data.polygons:
            p.material_index = [m.name for m in arm.data.materials].index(mat.name) if mat.name in [m.name for m in arm.data.materials] else p.material_index
        if mat.name not in [m.name for m in arm.data.materials]:
            arm.data.materials.append(mat)
            idx = len(arm.data.materials) - 1
            for p in arm.data.polygons:
                p.material_index = idx
        bpy.data.objects.remove(P(f"Sleeve.{s}"), do_unlink=True)


def rezone_torso(shirt, pants, hem_z):
    body = P("Torso")
    names = [m.name for m in body.data.materials]
    for mt in (shirt, pants):
        if mt.name not in names:
            body.data.materials.append(mt); names.append(mt.name)
    skin_idx = [i for i, n in enumerate(names) if n.endswith("_Skin")]
    mw = body.matrix_world
    collar = zmap(0.855)
    for p in body.data.polygons:
        z = (mw @ p.center).z
        if z > collar:
            continue
        p.material_index = names.index(shirt.name if z > hem_z else pants.name)
    hem = P("Hem")
    hem_c = hem.matrix_world.translation.copy()
    bpy.data.objects.remove(hem, do_unlink=True)
    fit_torus(f"{PREFIX}_Hem", body, (0, hem_c.y, hem_z), (0, 0, 1), 0.017, shirt, "pelvis", pad=0.008, band=0.006)


# ---------------------------------------------------------------- variant outfits
if VARIANT == "ibu":
    recolor("Shirt", (0.36, 0.50, 0.40)); recolor("ShirtRib", (0.27, 0.40, 0.31))
    recolor("Pants", (0.16, 0.10, 0.12)); recolor("Shoe", (0.20, 0.13, 0.10)); recolor("Sole", (0.12, 0.08, 0.06))
    long_sleeves(MATS["Shirt"]); joint_wrist_cuffs(MATS["ShirtRib"])
    rezone_torso(MATS["Shirt"], MATS["Pants"], zmap(0.43))          # tunic down to mid-thigh
    for n in ("Hair", "Ear.L", "Ear.R", "EarIn.L", "EarIn.R"):
        bpy.data.objects.remove(P(n), do_unlink=True)
    HIJ = clay("MAT_Ibu_Hijab", (0.26, 0.045, 0.075), rough=0.74, bump=0.08, scale=70)
    INNER = clay("MAT_Ibu_Ciput", (0.05, 0.03, 0.035), rough=0.8, bump=0.03)
    # one fused clay hood: head dome + under-chin wrap + neck (rigid on the head bone), face opening cut afterwards
    hood = G["fuse"]("IBU_HijabDome", [
        ("ell", tuple(HCa + Vector((0, 0.012, 0.014))), (0.158, 0.156, 0.166), None),
        ("ell", tuple(HCa + Vector((0, -0.02, -0.125))), (0.118, 0.11, 0.07), None),
        ("ell", tuple(HCa + Vector((0, 0.01, -0.17))), (0.1, 0.1, 0.06), None)], voxel=0.0055, smooth_iter=10)
    FC = HCa + Vector((0, 0, -0.006))
    bm = bmesh.new(); bm.from_mesh(hood.data)
    mw = hood.matrix_world
    kill = [v for v in bm.verts
            if (mw @ v.co).y < FC.y - 0.03 and (((mw @ v.co).x - FC.x) / 0.098) ** 2 + (((mw @ v.co).z - FC.z) / 0.112) ** 2 < 1.0]
    bmesh.ops.delete(bm, geom=kill, context="VERTS"); bm.to_mesh(hood.data); bm.free()
    so = hood.modifiers.new("Solid", "SOLIDIFY"); so.thickness = 0.01; so.offset = -1.0
    so.material_offset = 1
    C.assign(hood, HIJ); hood.data.materials.append(INNER); C.set_smooth(hood); bone_parent(hood, "head")
    # face rim: soft roll hugging the face opening, pushed back so it touches the cheeks
    rim = C.prim("torus", "IBU_HijabRim", col, major_radius=0.098, minor_radius=0.012, major_segments=64, minor_segments=12,
                 location=FC + Vector((0, -0.112, 0)), rotation=(deg(90), 0, 0))
    for vv in rim.data.vertices:
        vv.co.y *= 0.112 / 0.098
    C.assign(rim, HIJ); C.subsurf(rim, 1); bone_parent(rim, "head")
    # drape: thin cloth layer over the shoulders with a soft pointed bib (front) and back panel, on the spine bone
    sh = zmap(0.83)
    top_z, bot_z = HCa.z - 0.17, sh - 0.17
    drape = C.prim("cone", "IBU_HijabDrape", col, vertices=64, radius1=0.235, radius2=0.085, depth=top_z - bot_z,
                   location=(0, 0.0, (top_z + bot_z) / 2), end_fill_type="NOTHING")
    for vv in drape.data.vertices:
        vv.co.y *= 0.82
        if vv.co.z < 0 and vv.co.y < 0:                 # front hangs a little lower (soft point over the chest)
            vv.co.z -= 0.05 * max(0.0, -vv.co.y / 0.2) ** 2
    C.subdivide_long_edges(drape, "z", 6)
    sd = drape.modifiers.new("Solid", "SOLIDIFY"); sd.thickness = 0.014; sd.offset = 1.0
    C.subsurf(drape, 2); C.set_smooth(drape)
    C.assign(drape, HIJ); bone_parent(drape, "spine")

elif VARIANT == "bapak":
    recolor("Shirt", (0.20, 0.27, 0.36)); recolor("ShirtRib", (0.14, 0.19, 0.27))
    recolor("Pants", (0.45, 0.38, 0.26)); recolor("Shoe", (0.12, 0.09, 0.07)); recolor("Sole", (0.30, 0.22, 0.15))
    recolor("Hair", (0.06, 0.05, 0.045))
    PECI = clay("MAT_Bpk_Peci", (0.008, 0.007, 0.008), rough=0.85, bump=0.05, scale=120)
    peci = C.prim("cyl", "BPK_Peci", col, vertices=64, radius=1.0, depth=1.0, location=HCa + Vector((0, 0.012, 0.108)))
    for vv in peci.data.vertices:                       # oval, slightly tapered top
        k = 0.93 if vv.co.z > 0 else 1.0
        vv.co.x *= 0.142 * k; vv.co.y *= 0.152 * k; vv.co.z *= 0.085
    peci.rotation_euler = (deg(-6), 0, 0)
    C.bevel(peci, 0.01, 3); C.assign(peci, PECI); C.set_smooth(peci, False); bone_parent(peci, "head")
    for s, sg in (("L", 1), ("R", -1)):
        mu = C.ellipsoid_between(f"BPK_Moustache.{s}", col, HCa + Vector((0.004 * sg, -0.132, -0.032)),
                                 HCa + Vector((0.034 * sg, -0.124, -0.044)), 0.0085, MATS["Hair"], segs=16)
        bone_parent(mu, "head")
    # plaid sarung slung from the left shoulder to the right hip
    SAR = clay("MAT_Bpk_Sarung", (0.4, 0.1, 0.1), rough=0.75, bump=0.06, scale=60)
    nt = SAR.node_tree; b = nt.nodes["Principled BSDF"]
    tc = C.node(nt, "ShaderNodeTexCoord", loc=(-1300, 200))
    chk = C.node(nt, "ShaderNodeTexChecker", loc=(-1050, 300), Scale=8.0)
    chk.inputs["Color1"].default_value = (0.42, 0.08, 0.1, 1); chk.inputs["Color2"].default_value = (0.1, 0.14, 0.32, 1)
    wv = C.node(nt, "ShaderNodeTexWave", loc=(-1050, 50), Scale=7.0); wv.bands_direction = "DIAGONAL"
    nt.links.new(tc.outputs["Object"], chk.inputs["Vector"]); nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.location = (-800, 200)
    mx.inputs["Factor"].default_value = 0.25
    nt.links.new(chk.outputs["Color"], mx.inputs["A"]); nt.links.new(wv.outputs["Color"], mx.inputs["B"])
    nt.links.new(mx.outputs["Result"], b.inputs["Base Color"])
    sh = T(Vector((J["S"][0], 0, J["S"][2])))
    hip = T(Vector((-J["Hp"][0], 0, J["hips"][2])))
    ctr = (sh + hip) / 2
    ax = (sh - hip).normalized()
    sar = C.prim("torus", "BPK_Sarung", col, major_radius=1.0, minor_radius=0.065, major_segments=64, minor_segments=16, location=ctr)
    # loop around the torso: plane of the loop contains the shoulder->hip diagonal and the depth axis
    nrm = ax.cross(Vector((0, 1, 0))).normalized()
    sar.rotation_mode = "QUATERNION"; sar.rotation_quaternion = nrm.to_track_quat("Z", "Y")
    bpy.context.view_layer.update()
    half = (sh - hip).length / 2 + 0.05
    for vv in sar.data.vertices:
        vv.co.x *= half; vv.co.y *= 0.175
    ax_local = sar.rotation_quaternion.inverted() @ ax
    import math as _m
    ang = _m.atan2(ax_local.y, ax_local.x)
    sar.rotation_quaternion = sar.rotation_quaternion @ Matrix.Rotation(ang, 4, "Z").to_quaternion()
    C.assign(sar, SAR); C.subsurf(sar, 1); bone_parent(sar, "spine")

elif VARIANT == "petugas":
    recolor("Shirt", (0.55, 0.64, 0.74)); recolor("ShirtRib", (0.46, 0.55, 0.66))
    recolor("Pants", (0.07, 0.09, 0.17)); recolor("Shoe", (0.03, 0.03, 0.035)); recolor("Sole", (0.02, 0.02, 0.02))
    long_sleeves(MATS["Shirt"]); joint_wrist_cuffs(MATS["ShirtRib"])
    bpy.data.objects.remove(P("Collar"), do_unlink=True)
    cz = zmap(0.855)
    for s, sg in (("L", 1), ("R", -1)):                 # shirt collar wings
        cw = C.prim("cube", f"PTG_CollarWing.{s}", col, size=1.0, location=(0.035 * sg, -0.075, cz - 0.012))
        cw.scale = (0.05, 0.012, 0.035); cw.rotation_euler = (deg(-25), deg(-30 * sg), deg(18 * sg))
        C.bevel(cw, 0.004, 2); C.assign(cw, MATS["ShirtRib"]); bone_parent(cw, "spine")
    band = fit_torus("PTG_CollarBand", P("Torso"), (0, 0, cz + 0.005), (0, 0, 1), 0.013, MATS["ShirtRib"], "spine", pad=0.006, band=0.005)
    for i in range(4):                                   # placket buttons
        z = zmap(0.80) - i * 0.085
        bb = C.prim("sphere", f"PTG_ShirtButton{i}", col, segments=12, ring_count=6, radius=0.008, location=(0, -0.002, z))
        bpy.context.view_layer.update()
        # push onto the torso front
        dg = bpy.context.evaluated_depsgraph_get(); tor = P("Torso")
        ok, loc, nrm, idx = tor.ray_cast(tor.matrix_world.inverted() @ Vector((0, -0.5, z)), Vector((0, 1, 0)), depsgraph=dg)
        if ok:
            bb.location = tor.matrix_world @ loc + Vector((0, -0.003, 0))
        bb.scale = (1, 0.45, 1); C.assign(bb, MATS["ShirtRib"]); bone_parent(bb, "spine")

C.stats(col)
C.save(C.ASSETS / f"CHR_{VARIANT}.blend")
