"""Shot helpers for ASSET_neuro.blend (append-only)."""
import bpy
from mathutils import Matrix, Vector
import kt_pose as P

KID_HEAD_REST = Vector((0, 0, 1.01))


def append_brain():
    return P.append_collection("ASSET_neuro.blend", "NEURO_brain")


def append_path():
    return P.append_collection("ASSET_neuro.blend", "NEURO_path")


def append_synapse():
    return P.append_collection("ASSET_neuro.blend", "NEURO_synapse")


def _bone_parent(obj, rig, bone):
    bpy.context.view_layer.update()
    mw = obj.matrix_world.copy()
    obj.parent = rig; obj.parent_type = "BONE"; obj.parent_bone = bone
    bpy.context.view_layer.update()
    obj.matrix_world = mw


def attach_brain_to_kid(kid_root="KID_Root", rig="KID_Rig"):
    """Put BRAIN_Root at the kid's head centre and parent it to the head bone (follows head motion)."""
    bpy.context.view_layer.update()
    kr = bpy.data.objects[kid_root]; br = bpy.data.objects["BRAIN_Root"]
    br.matrix_world = kr.matrix_world @ Matrix.Translation(KID_HEAD_REST)
    _bone_parent(br, bpy.data.objects[rig], "head")
    return br


def attach_path_to_kid(kid_root="KID_Root"):
    """NPATH_Root is authored in kid REST space: align it with KID_Root (valid while spine/legs are unposed)."""
    bpy.context.view_layer.update()
    kr = bpy.data.objects[kid_root]; pr = bpy.data.objects["NPATH_Root"]
    pr.parent = kr; pr.matrix_parent_inverse = Matrix.Identity(4); pr.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    return pr


def hide_head_shell(kid_prefix="KID_"):
    """Shot-scoped: hide the opaque head/hair/face parts so the brain can be seen (until CHR_kid_xray exists)."""
    for o in bpy.data.objects:
        if o.name.startswith(kid_prefix) and any(k in o.name for k in ("Head", "Hair", "Ear", "Nose", "Eye", "Iris", "Pupil", "Lid", "Brow", "Mouth", "Neck", "Catchlight", "Lash", "Collar")):
            o.hide_render = True
    return [o for o in bpy.data.objects if o.name.startswith(kid_prefix) and o.hide_render]
