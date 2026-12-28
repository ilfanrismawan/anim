"""Helper non-destruktif untuk scene shot bulu-kuduk: append aset (bulu-kuduk/assets lalu ketindihan/assets),
pose anak (salinan pola kt_pose ketindihan), x-ray, otak, tempel tambalan bulu ke kulit lewat raycast.
Aset sumber TIDAK pernah diubah."""
import math
import pathlib

import bpy
from mathutils import Matrix, Vector

PROJECT = pathlib.Path(__file__).resolve().parents[1]
ASSET_DIRS = [PROJECT / "assets", PROJECT.parent / "ketindihan" / "assets"]
deg = math.radians


def _find(blend):
    for d in ASSET_DIRS:
        if (d / blend).exists():
            return d / blend
    raise FileNotFoundError(blend)


def append_collection(blend, coll_name, link_to=None):
    with bpy.data.libraries.load(str(_find(blend)), link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c == coll_name]
    coll = dst.collections[0]
    (link_to or bpy.context.scene.collection).children.link(coll)
    return coll


def append_material(blend, name):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    with bpy.data.libraries.load(str(_find(blend)), link=False) as (src, dst):
        dst.materials = [m for m in src.materials if m == name]
    return dst.materials[0]


def set_world_from(blend, world_name):
    with bpy.data.libraries.load(str(_find(blend)), link=False) as (src, dst):
        dst.worlds = [w for w in src.worlds if w == world_name]
    bpy.context.scene.world = dst.worlds[0]


def W(name):
    bpy.context.view_layer.update()
    return bpy.data.objects[name].matrix_world.translation.copy()


# ------------------------------------------------------------------ pose anak (dari kt_pose)
def reset_pose(rig_name="KID_Rig"):
    rig = bpy.data.objects[rig_name]
    for pb in rig.pose.bones:
        pb.location = (0, 0, 0)
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.rotation_euler = (0, 0, 0)
        pb.scale = (1, 1, 1)
    bpy.context.view_layer.update()


def aim_bone(name, world_dir, rig_name="KID_Rig"):
    rig = bpy.data.objects[rig_name]
    bpy.context.view_layer.update()
    pb = rig.pose.bones[name]
    b = pb.bone
    d = (rig.matrix_world.to_3x3().inverted() @ Vector(world_dir)).normalized()
    rest = (b.tail_local - b.head_local).normalized()
    q = rest.rotation_difference(d)
    m = q.to_matrix().to_4x4() @ b.matrix_local.to_3x3().to_4x4()
    m.translation = pb.head
    pb.matrix = m
    bpy.context.view_layer.update()


def twist_bone(name, angle_deg, rig_name="KID_Rig"):
    rig = bpy.data.objects[rig_name]
    bpy.context.view_layer.update()
    pb = rig.pose.bones[name]
    pb.matrix = pb.matrix @ Matrix.Rotation(deg(angle_deg), 4, "Y")
    bpy.context.view_layer.update()


def place_kid_sitting(hip_y=1.02, mattress_top=0.5):
    """Anak duduk bersandar ke bantal, kaki lurus di bawah selimut, menghadap kaki kasur (-Y)."""
    bpy.context.view_layer.update()
    root = bpy.data.objects["KID_Root"]
    bx = bpy.data.objects["ANCHOR_SleepHead"].matrix_world.translation.x
    reset_pose("KID_Rig")
    root.rotation_euler = (0, 0, 0)
    root.location = (bx, hip_y, mattress_top + 0.06 - 0.58)
    bpy.context.view_layer.update()
    A = aim_bone
    A("spine", (0, 0.18, 1))
    A("neck", (0, 0.05, 1))
    A("head", (0, -0.05, 1))
    for s, sg in (("L", 1), ("R", -1)):
        A(f"thigh.{s}", (0.05 * sg, -1, -0.04))
        A(f"shin.{s}", (0.02 * sg, -1, -0.02))
        A(f"foot.{s}", (0.05 * sg, -0.35, 1))
        A(f"upperarm.{s}", (0.18 * sg, -0.15, -1))
        A(f"forearm.{s}", (-0.15 * sg, -1, -0.15))
        A(f"hand.{s}", (-0.2 * sg, -1, -0.3))
    return root


def pose_scared_hands():
    """S03: kedua tangan naik ke dagu (kaget/takut)."""
    for s, sg in (("L", 1), ("R", -1)):
        aim_bone(f"upperarm.{s}", (0.25 * sg, -0.55, -0.6))
        aim_bone(f"forearm.{s}", (-0.55 * sg, -0.35, 0.75))
        aim_bone(f"hand.{s}", (-0.3 * sg, -0.2, 0.9))


def pose_hug_lap(target):
    """S14/S17: kedua lengan memeluk sesuatu di pangkuan (target = titik dunia)."""
    rig = bpy.data.objects["KID_Rig"]
    t = Vector(target)
    for s, sg in (("L", 1), ("R", -1)):
        bpy.context.view_layer.update()
        sh = rig.matrix_world @ rig.pose.bones[f"upperarm.{s}"].head
        side = t + Vector((0.13 * sg, 0.02, 0.06))
        aim_bone(f"upperarm.{s}", (side - sh) + Vector((0, 0, -0.08)))
        bpy.context.view_layer.update()
        el = rig.matrix_world @ rig.pose.bones[f"forearm.{s}"].head
        aim_bone(f"forearm.{s}", (t + Vector((0, -0.04, 0.08))) - el)
        aim_bone(f"hand.{s}", (-0.6 * sg, -0.3, -0.4))


def bone_parent(obj, bone, rig_name="KID_Rig"):
    bpy.context.view_layer.update()
    mw = obj.matrix_world.copy()
    obj.parent = bpy.data.objects[rig_name]
    obj.parent_type = "BONE"
    obj.parent_bone = bone
    bpy.context.view_layer.update()
    obj.matrix_world = mw


def bone_world(bone, end="head", rig_name="KID_Rig"):
    bpy.context.view_layer.update()
    rig = bpy.data.objects[rig_name]
    pb = rig.pose.bones[bone]
    return rig.matrix_world @ (pb.head if end == "head" else pb.tail)


def surface_hit(origin, direction, exclude_prefix=("HAIR_", "EAR_", "ANC_", "SIG_")):
    """Raycast ke permukaan mesh pertama (lewati FX). -> (titik, normal, objek)."""
    sc = bpy.context.scene
    dg = bpy.context.evaluated_depsgraph_get()
    o = Vector(origin)
    d = Vector(direction).normalized()
    for _ in range(8):
        hit, loc, nrm, _i, obj, _m = sc.ray_cast(dg, o, d)
        if not hit:
            return None
        if not obj.name.startswith(exclude_prefix):
            return loc, nrm.normalized(), obj
        o = loc + d * 0.0005
    return None


def attach_patch(root_name, point, normal, down, bone, scale=1.0, lift=0.0004):
    """Tempel root tambalan bulu: Z = normal kulit, X = arah rebah bulu (ke bawah), lalu bone-parent."""
    z = Vector(normal).normalized()
    x = (Vector(down) - z * Vector(down).dot(z)).normalized()
    y = z.cross(x)
    m = Matrix((x, y, z)).transposed().to_4x4()
    m.translation = Vector(point) + z * lift
    r = bpy.data.objects[root_name]
    r.matrix_world = m @ Matrix.Scale(scale, 4)
    bone_parent(r, bone)
    return r


# ------------------------------------------------------------------ x-ray / otak (pola kt_xray, kt_neuro)
def append_xray_kid():
    """Ganti material semua mesh anak ke MAT_KidXray (salinan mesh per objek, aset sumber utuh) + anatomi napas."""
    append_collection("ASSET_xray.blend", "XRAY_body")
    mat = append_material("ASSET_xray.blend", "MAT_KidXray")
    xr = bpy.data.objects["XRAY_Root"]
    xr.parent = bpy.data.objects["KID_Root"]
    xr.matrix_parent_inverse = Matrix.Identity(4)
    xr.matrix_basis = Matrix.Identity(4)
    for o in list(bpy.data.objects):
        if not (o.name.startswith("KID_") and o.type == "MESH"):
            continue
        if any(k in o.name for k in ("Iris", "Pupil", "Catchlight", "Lash", "Brow", "Mouth", "Button", "Nail")):
            o.hide_render = True
            continue
        o.data = o.data.copy()
        o.data.materials.clear()
        o.data.materials.append(mat)
        o["fx_density"] = 0.4
        o.visible_shadow = False
    for o in bpy.data.objects:  # paru/diafragma/rusuk tidak relevan: hanya tulang belakang sebagai konteks
        if o.name.startswith("XRAY_") and o.type == "MESH" and not o.name.startswith("XRAY_Vert"):
            o.hide_render = True


def append_brain_to_head(cutaway=1.0):
    append_collection("ASSET_neuro.blend", "NEURO_brain")
    br = bpy.data.objects["BRAIN_Root"]
    bpy.context.view_layer.update()
    br.matrix_world = bpy.data.objects["KID_Root"].matrix_world @ Matrix.Translation((0, 0, 1.01))
    bone_parent(br, "head")
    br["cutaway"] = cutaway
    for o in bpy.data.objects:
        if o.name.startswith("BRAIN_Gate"):
            o.hide_render = True  # gerbang 'penahan' ketindihan tidak dipakai di video ini
    return br
