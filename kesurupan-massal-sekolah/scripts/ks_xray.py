"""Shot helpers: x-ray kepala siswa (S11). Diadaptasi dari ketindihan/scripts/kt_xray.py + kt_neuro.py.
Semua perubahan bersifat shot-scoped (salinan mesh data), aset CHR_students & ASSET_xray_head tidak diubah.
Pemakaian di scene shot (setelah append CHR_STUxx):
    import ks_xray as X
    X.append_brain(); X.attach_brain("STU01"); X.apply_xray_skin("STU01_", density=0.5)
    bpy.data.objects["BRAIN_Root"]["fear_glow"] = ...
"""
import bpy
from mathutils import Matrix, Vector

import ks_common as C

KID_HEAD_REST = Vector((0, 0, 1.01))      # pusat kepala CHR_kid di ruang Root (sebelum skala 1.25 Root)
FACE_DETAIL = ("Iris", "Pupil", "Catchlight", "Lash", "Brow", "Mouth", "Button", "Nail", "HairClip")


def append_brain():
    with bpy.data.libraries.load(str(C.ASSETS / "ASSET_xray_head.blend"), link=False) as (df, dt):
        dt.collections = ["XHEAD_brain"]
        dt.materials = ["MAT_KidXray"]
    c = dt.collections[0]
    bpy.context.scene.collection.children.link(c)
    return c


def attach_brain(pre):
    """BRAIN_Root ke pusat kepala siswa SESUAI POSE (rotasi tulang kepala ikut), lalu diparent ke tulang kepala."""
    bpy.context.view_layer.update()
    kr = bpy.data.objects[f"{pre}_Root"]; br = bpy.data.objects["BRAIN_Root"]; rig = bpy.data.objects[f"{pre}_Rig"]
    pb = rig.pose.bones["head"]
    delta = (rig.matrix_world @ pb.matrix) @ (rig.matrix_world @ pb.bone.matrix_local).inverted()
    br.matrix_world = delta @ kr.matrix_world @ Matrix.Translation(KID_HEAD_REST)
    bpy.context.view_layer.update()
    mw = br.matrix_world.copy()
    br.parent = rig; br.parent_type = "BONE"; br.parent_bone = "head"
    bpy.context.view_layer.update()
    br.matrix_world = mw
    return br


def apply_xray_skin(prefix, density=0.5, hide_face_detail=False, head_only=True):
    """Ganti material kulit/kepala (atau seluruh tubuh) siswa ke MAT_KidXray; fitur wajah tetap terlihat kecuali diminta."""
    mat = bpy.data.materials["MAT_KidXray"]
    head_parts = ("Head", "Hair", "HairLong", "Ear", "Nose", "Neck", "Kerudung", "Lid")
    for o in bpy.data.objects:
        if not (o.name.startswith(prefix) and o.type == "MESH"):
            continue
        n = o.name[len(prefix):]
        if any(k in n for k in FACE_DETAIL):
            if hide_face_detail:
                o.hide_render = True
            continue
        if head_only and not n.startswith(head_parts):
            continue
        o.data = o.data.copy()
        o.data.materials.clear(); o.data.materials.append(mat)
        o["fx_density"] = density
        o.visible_shadow = False
