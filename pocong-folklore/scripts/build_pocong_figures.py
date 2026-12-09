"""Build ASSET_pocong_figures.blend (meters, Z up, front -Y, Eevee Blender 5.2.3).
Collections:
  - CHR_pocong_silhouette : Stylized shrouded pocong silhouette (~1.72 m, zero gore/face) for SHOT_01-04
  - CHR_wedon_folklore    : Looser flowing Javanese 'wedon' folklore silhouette (~1.75 m, hovers) for SHOT_10-12
  - CHR_actor_pocong      : Studio actor with rig, sneakers, tied ankles + X-ray shroud shell for SHOT_12-16
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bmesh
import bpy
from mathutils import Vector
import pc_common as C
import pc_mats as M

deg = math.radians
C.reset()


def make_shroud_mesh(name, coll, height=1.72, top_tuft=True, loose_hem=False, open_face=True,
                     rings=32, segs=28):
    """Create a smooth organic folded shroud mesh centered at XY=(0,0), Z=0..height."""
    bm = bmesh.new()
    # Profile radius along normalized t in [0, 1]
    tie_ts = [0.06, 0.24, 0.56, 0.77, 0.90]
    ring_verts = []
    for ri in range(rings + 1):
        t = ri / rings
        z = t * height
        if loose_hem:
            # Wedon: flares softly at bottom hem, floats cleanly
            base_r = 0.23 - 0.04 * t + 0.06 * math.exp(-((t - 0.65) ** 2) / 0.05)
            if t < 0.10:
                base_r += 0.06 * (1.0 - t / 0.10)
            if t > 0.85:
                base_r *= max(0.25, 1.0 - (t - 0.85) / 0.16)
        else:
            # Modern tied shroud profile: narrow ankles, calves, torso/shoulders, neck pinch, head, top tuft
            if t < 0.04:
                base_r = 0.115 + 0.03 * (t / 0.04)
            elif t < 0.48:
                base_r = 0.145 + 0.055 * ((t - 0.04) / 0.44)
            elif t < 0.74:
                base_r = 0.20 + 0.035 * math.sin((t - 0.48) / 0.26 * math.pi)
            elif t < 0.79:
                base_r = 0.17 - 0.045 * ((t - 0.74) / 0.05)  # neck pinch
            elif t < 0.90:
                u = (t - 0.79) / 0.11
                base_r = 0.125 + 0.035 * math.sin(u * math.pi)  # head
            else:
                u = (t - 0.90) / 0.10
                base_r = 0.06 + 0.045 * (1.0 - u) if top_tuft else 0.12 * (1.0 - u)
            for tt in tie_ts:
                d = abs(t - tt)
                if d < 0.028:
                    base_r *= 1.0 - 0.14 * math.cos(d / 0.028 * math.pi * 0.5)

        row = []
        for si in range(segs):
            ang = 2.0 * math.pi * si / segs
            # Soft cloth fold ripples
            fold = 0.008 * math.sin(5 * ang + t * 8.0) + 0.005 * math.cos(3 * ang - t * 6.0)
            if loose_hem and t < 0.16:
                fold += 0.018 * (1.0 - t / 0.16) * math.sin(6 * ang)
            rx = (base_r + fold) * (1.16 if 0.50 < t < 0.76 else 1.0)
            ry = (base_r + fold) * (0.82 if 0.10 < t < 0.76 else 0.94)
            x = rx * math.cos(ang)
            y = ry * math.sin(ang)
            zz = z
            if loose_hem and ri == 0:
                zz += 0.025 * math.sin(6 * ang)
            # Subtle recessed hood opening on -Y around head height (no face, just soft cloth fold)
            if open_face and 0.80 < t < 0.88 and math.sin(ang) < -0.55:
                y *= 0.86
            v = bm.verts.new((x, y, zz))
            row.append(v)
        ring_verts.append(row)

    for ri in range(rings):
        for si in range(segs):
            sn = (si + 1) % segs
            bm.faces.new((ring_verts[ri][si], ring_verts[ri][sn], ring_verts[ri + 1][sn], ring_verts[ri + 1][si]))
    # Cap bottom & top
    if not loose_hem:
        b_c = bm.verts.new((0, 0, 0.0))
        for si in range(segs):
            bm.faces.new((ring_verts[0][(si + 1) % segs], ring_verts[0][si], b_c))
    t_c = bm.verts.new((0, 0, height + (0.02 if top_tuft else 0.0)))
    for si in range(segs):
        bm.faces.new((ring_verts[-1][si], ring_verts[-1][(si + 1) % segs], t_c))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    o = bpy.data.objects.new(name, mesh)
    coll.objects.link(o)
    C.set_smooth(o, True)
    return o


def add_tie_band(name, coll, z, rx, ry, mat, parent):
    """Add a rounded cord tie ring with a small front knot."""
    t = C.prim("torus", name, coll, major_radius=1.0, minor_radius=0.012, major_segments=32, minor_segments=12,
               location=(0, 0, z))
    t.scale = (rx, ry, 1.0)
    C.apply_scale(t)
    C.assign(t, mat)
    C.keep_parent(t, parent)
    k = C.prim("sphere", f"{name}_Knot", coll, radius=0.019, location=(0, -ry - 0.008, z))
    C.assign(k, mat)
    C.keep_parent(k, t)
    for side in (-1, 1):
        tail = C.cylinder_between(
            f"{name}_Tail_{'L' if side > 0 else 'R'}",
            coll,
            (0, -ry - 0.008, z),
            (side * 0.032, -ry - 0.022, z - 0.055),
            0.007,
            mat=mat,
            parent=t,
        )
    return t


# Shared materials
MAT_SHROUD = M.cloth_cotton("MAT_Pocong_Shroud", (0.91, 0.90, 0.86), rough=0.88)
MAT_HOOD_SHADOW = M.principled("MAT_Pocong_HoodShadow", (0.04, 0.045, 0.06), rough=0.95)
MAT_ROPE = M.rope_cord("MAT_Pocong_Rope", (0.83, 0.78, 0.67))
MAT_WEDON = M.cloth_cotton("MAT_Wedon_Shroud", (0.93, 0.89, 0.80), rough=0.86, alpha=1.0, blended=False)

# =========================================================================
# 1. CHR_pocong_silhouette (SHOT_01 - SHOT_04)
# =========================================================================
col_poc = C.collection("CHR_pocong_silhouette")
poc_root = C.empty("POC_Root", col_poc, kind="CIRCLE", size=0.35)
C.prop(poc_root, "hop_crouch", 0.0, "Jump crouch/squash 0..1", 0.0, 1.0)
C.prop(poc_root, "sway", 0.0, "Side-to-side lean -1..1", -1.0, 1.0)

poc_body = make_shroud_mesh("POC_ShroudBody", col_poc, height=1.72, top_tuft=True, loose_hem=False, open_face=True)
C.assign(poc_body, MAT_SHROUD)
C.keep_parent(poc_body, poc_root)

# Calm dark inner oval inside hood (no scary face, clean silhouette)
poc_hood_in = C.prim("sphere", "POC_HoodInterior", col_poc, radius=0.058, location=(0, -0.078, 1.44))
poc_hood_in.scale = (0.72, 0.35, 1.05)
C.apply_scale(poc_hood_in)
C.assign(poc_hood_in, MAT_HOOD_SHADOW)
C.keep_parent(poc_hood_in, poc_body)

for nm, z, rx, ry in (
    ("POC_Tie_Head", 1.55, 0.095, 0.090),
    ("POC_Tie_Neck", 1.33, 0.125, 0.115),
    ("POC_Tie_Chest", 0.97, 0.242, 0.168),
    ("POC_Tie_Knee", 0.42, 0.155, 0.125),
    ("POC_Tie_Ankle", 0.11, 0.112, 0.098),
):
    add_tie_band(nm, col_poc, z, rx, ry, MAT_ROPE, poc_body)

C.drive(poc_body, "scale", 2, poc_root, "hop_crouch", "1.0 - 0.12*var")
C.drive(poc_body, "scale", 0, poc_root, "hop_crouch", "1.0 + 0.07*var")
C.drive(poc_body, "scale", 1, poc_root, "hop_crouch", "1.0 + 0.07*var")
C.drive(poc_body, "rotation_euler", 1, poc_root, "sway", "var * 0.12")

C.empty("EMPTY_pocong_center", col_poc, loc=(0, 0, 0.92), parent=poc_body, size=0.18)
C.empty("EMPTY_pocong_ties", col_poc, loc=(0, -0.14, 0.97), parent=poc_body, size=0.15)
C.empty("ANCHOR_PocongFeet", col_poc, loc=(0, 0, 0.0), parent=poc_root, size=0.15)
C.stats(col_poc)

# =========================================================================
# 2. CHR_wedon_folklore (SHOT_10 - SHOT_12)
# =========================================================================
col_wed = C.collection("CHR_wedon_folklore")
wed_root = C.empty("WED_Root", col_wed, kind="CIRCLE", size=0.35)
C.prop(wed_root, "float_height", 0.22, "Hover height above ground (meters)", 0.0, 0.5)
C.prop(wed_root, "glide_sway", 0.0, "Smooth forward/back lean -1..1", -1.0, 1.0)

wed_body = make_shroud_mesh("WED_ShroudBody", col_wed, height=1.74, top_tuft=False, loose_hem=True, open_face=True)
C.assign(wed_body, MAT_WEDON)
C.keep_parent(wed_body, wed_root)
wed_hood = C.prim("sphere", "WED_HoodInterior", col_wed, radius=0.07, location=(0, -0.075, 1.44))
wed_hood.scale = (0.72, 0.45, 1.0)
C.apply_scale(wed_hood)
C.assign(wed_hood, MAT_HOOD_SHADOW)
C.keep_parent(wed_hood, wed_body)

C.drive(wed_body, "location", 2, wed_root, "float_height", "var")
C.drive(wed_body, "rotation_euler", 0, wed_root, "glide_sway", "var * 0.08")

C.empty("EMPTY_wedon_body", col_wed, loc=(0, 0, 0.95), parent=wed_body, size=0.18)
C.empty("EMPTY_wedon_hem", col_wed, loc=(0, 0, 0.08), parent=wed_body, size=0.16)
C.stats(col_wed)

# =========================================================================
# 3. CHR_actor_pocong (SHOT_12 - SHOT_16) â€” Rigged Actor + Tied Ankles + X-ray Shroud
# =========================================================================
col_act = C.collection("CHR_actor_pocong")
act_root = C.empty("ACT_Root", col_act, kind="CIRCLE", size=0.35)
C.prop(act_root, "xray_alpha", 1.0, "Outer costume shroud opacity 1=opaque, 0.2=X-ray", 0.05, 1.0)
C.prop(act_root, "step_try", 0.0, "Attempted forward step blocked by ankle rope 0..1", 0.0, 1.0)
C.prop(act_root, "hop_crouch", 0.0, "Knee bend for jumping 0..1", 0.0, 1.0)

# Materials for inner actor & X-ray shroud
MAT_ACT_SKIN = M.principled("MAT_Actor_Skin", (0.68, 0.48, 0.36), rough=0.55)
MAT_ACT_SHIRT = M.principled("MAT_Actor_Shirt", (0.18, 0.24, 0.34), rough=0.8)
MAT_ACT_PANTS = M.principled("MAT_Actor_Pants", (0.12, 0.14, 0.20), rough=0.85)
MAT_ACT_SHOE = M.principled("MAT_Actor_Sneaker", (0.85, 0.26, 0.22), rough=0.55)
MAT_ACT_SOLE = M.principled("MAT_Actor_Sole", (0.94, 0.93, 0.90), rough=0.65)
MAT_ACT_ROPE_XRAY = M.rope_cord("MAT_Actor_AnkleRope", (0.90, 0.62, 0.25))

# X-ray outer shroud material driven by Object attribute "xray_alpha"
MAT_ACT_SHROUD = M.cloth_cotton("MAT_Actor_ShroudXray", (0.92, 0.91, 0.87), rough=0.88, blended=True)
MAT_ACT_SHROUD.use_backface_culling = True
_nt = MAT_ACT_SHROUD.node_tree
_attr = _nt.nodes.new("ShaderNodeAttribute")
_attr.attribute_type = "OBJECT"
_attr.attribute_name = "xray_alpha"
_nt.links.new(_attr.outputs["Fac"], _nt.nodes["Principled BSDF"].inputs["Alpha"])

# Armature for inner actor
ad = bpy.data.armatures.new("ACT_RigData")
ad.display_type = "STICK"
rig = bpy.data.objects.new("ACT_Rig", ad)
col_act.objects.link(rig)
rig.parent = act_root
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")


def add_bone(nm, h, t, parent=None):
    b = ad.edit_bones.new(nm)
    b.head, b.tail = Vector(h), Vector(t)
    if parent:
        b.parent = ad.edit_bones[parent]
    return b


add_bone("pelvis", (0, 0, 0.86), (0, 0, 0.96))
add_bone("spine", (0, 0, 0.96), (0, 0, 1.36), "pelvis")
add_bone("head", (0, 0, 1.38), (0, 0, 1.62), "spine")
for s, sx in (("L", 1), ("R", -1)):
    add_bone(f"thigh.{s}", (0.075 * sx, 0, 0.86), (0.068 * sx, 0, 0.46), "pelvis")
    add_bone(f"shin.{s}", (0.068 * sx, 0, 0.46), (0.062 * sx, 0, 0.08), f"thigh.{s}")
    add_bone(f"foot.{s}", (0.062 * sx, 0, 0.08), (0.062 * sx, -0.15, 0.04), f"shin.{s}")

bpy.ops.object.mode_set(mode="OBJECT")


def bone_parent(obj, bone_name):
    bpy.context.view_layer.update()
    mw = obj.matrix_world.copy()
    obj.parent = rig
    obj.parent_type = "BONE"
    obj.parent_bone = bone_name
    obj.matrix_world = mw


# Inner actor body parts
torso = C.ellipsoid_between("ACT_Torso", col_act, (0, 0, 0.92), (0, 0, 1.34), 0.14, MAT_ACT_SHIRT)
bone_parent(torso, "spine")
head_m = C.prim("sphere", "ACT_Head", col_act, radius=0.105, location=(0, 0, 1.50))
C.assign(head_m, MAT_ACT_SKIN)
bone_parent(head_m, "head")

for s, sx in (("L", 1), ("R", -1)):
    th = C.ellipsoid_between(f"ACT_Thigh.{s}", col_act, (0.075 * sx, 0, 0.84), (0.068 * sx, 0, 0.48), 0.064, MAT_ACT_PANTS)
    bone_parent(th, f"thigh.{s}")
    sh = C.ellipsoid_between(f"ACT_Shin.{s}", col_act, (0.068 * sx, 0, 0.45), (0.062 * sx, 0, 0.10), 0.052, MAT_ACT_PANTS)
    bone_parent(sh, f"shin.{s}")
    shoe = C.box(f"ACT_Shoe.{s}", col_act, (0.062 * sx, -0.055, 0.055), (0.082, 0.21, 0.065), MAT_ACT_SHOE, bev=0.015)
    sole = C.box(f"ACT_ShoeSole.{s}", col_act, (0.062 * sx, -0.055, 0.014), (0.086, 0.215, 0.022), MAT_ACT_SOLE, bev=0.005)
    bone_parent(shoe, f"foot.{s}")
    bone_parent(sole, f"foot.{s}")

# Visible ankle rope wraps binding both ankles together inside the costume
ankle_bind = C.empty("ACT_AnkleBindRoot", col_act, loc=(0, 0, 0.14), parent=rig)
for k, dz in enumerate((-0.028, -0.014, 0.0, 0.014, 0.028)):
    ring = C.prim("torus", f"ACT_AnkleRope_{k}", col_act, major_radius=1.0, minor_radius=0.010,
                  major_segments=28, minor_segments=10, location=(0, 0, 0.14 + dz))
    ring.scale = (0.125, 0.075, 1.0)
    C.apply_scale(ring)
    C.assign(ring, MAT_ACT_ROPE_XRAY)
    C.keep_parent(ring, ankle_bind)

# Drivers on actor bones for step_try (tries stepping L leg forward, blocked) and hop_crouch
pb_thigh_l = rig.pose.bones["thigh.L"]
pb_shin_l = rig.pose.bones["shin.L"]
pb_thigh_r = rig.pose.bones["thigh.R"]
pb_shin_r = rig.pose.bones["shin.R"]
pb_pelvis = rig.pose.bones["pelvis"]
for pb in (pb_thigh_l, pb_shin_l, pb_thigh_r, pb_shin_r, pb_pelvis):
    pb.rotation_mode = "XYZ"

# Combine step_try and hop_crouch cleanly via two-variable drivers
fc = pb_thigh_l.driver_add("rotation_euler", 0)
d = fc.driver; d.type = "SCRIPTED"
v1 = d.variables.new(); v1.name = "st"; v1.type = "SINGLE_PROP"; v1.targets[0].id = act_root; v1.targets[0].data_path = '["step_try"]'
v2 = d.variables.new(); v2.name = "hc"; v2.type = "SINGLE_PROP"; v2.targets[0].id = act_root; v2.targets[0].data_path = '["hop_crouch"]'
d.expression = "st * (-0.22) + hc * (-0.52)"

fc = pb_shin_l.driver_add("rotation_euler", 0)
d = fc.driver; d.type = "SCRIPTED"
v1 = d.variables.new(); v1.name = "st"; v1.type = "SINGLE_PROP"; v1.targets[0].id = act_root; v1.targets[0].data_path = '["step_try"]'
v2 = d.variables.new(); v2.name = "hc"; v2.type = "SINGLE_PROP"; v2.targets[0].id = act_root; v2.targets[0].data_path = '["hop_crouch"]'
d.expression = "st * (0.28) + hc * (0.95)"

C.drive(pb_thigh_r, "rotation_euler", 0, act_root, "hop_crouch", "var * (-0.52)")
C.drive(pb_shin_r, "rotation_euler", 0, act_root, "hop_crouch", "var * (0.95)")
C.drive(pb_pelvis, "location", 2, act_root, "hop_crouch", "var * (-0.12)")

# Outer shroud shell over actor (starts above shoe soles so feet sit neatly on floor)
act_shroud = make_shroud_mesh("ACT_ShroudMesh", col_act, height=1.67, top_tuft=True, loose_hem=False, open_face=True)
act_shroud.location.z = 0.055
C.assign(act_shroud, MAT_ACT_SHROUD)
C.keep_parent(act_shroud, act_root)
C.prop(act_shroud, "xray_alpha", 1.0, "Driven from ACT_Root.xray_alpha", 0.05, 1.0)
C.drive(act_shroud, '["xray_alpha"]', None, act_root, "xray_alpha", "var")
C.drive(act_shroud, "scale", 2, act_root, "hop_crouch", "1.0 - 0.13*var")
C.drive(act_shroud, "scale", 0, act_root, "hop_crouch", "1.0 + 0.08*var")
C.drive(act_shroud, "scale", 1, act_root, "hop_crouch", "1.0 + 0.08*var")

# Outer ties on the actor's costume
for nm, z, rx, ry in (
    ("ACT_Tie_Head", 1.55, 0.095, 0.090),
    ("ACT_Tie_Neck", 1.33, 0.125, 0.115),
    ("ACT_Tie_Chest", 0.97, 0.242, 0.168),
    ("ACT_Tie_Ankle", 0.14, 0.145, 0.120),
):
    add_tie_band(nm, col_act, z, rx, ry, MAT_ROPE, act_shroud)

C.empty("EMPTY_actor_ankles", col_act, loc=(0, 0, 0.14), parent=act_root, size=0.16)
C.empty("EMPTY_actor_hips", col_act, loc=(0, 0, 0.90), parent=act_root, size=0.18)
C.stats(col_act)

C.save(C.ASSETS / "ASSET_pocong_figures.blend")

