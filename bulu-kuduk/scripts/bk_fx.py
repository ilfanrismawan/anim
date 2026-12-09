"""Shot helpers untuk FX bulu-kuduk (dipakai saat membangun scene shot; aset sumber tidak diubah)."""
import pathlib

import bpy
from mathutils import Matrix

PROJECT = pathlib.Path(__file__).resolve().parents[1]
ASSETS = PROJECT / "assets"


def append_collection(blend, coll_name, assets_dir=ASSETS):
    with bpy.data.libraries.load(str(pathlib.Path(assets_dir) / blend), link=False) as (src, dst):
        dst.collections = [coll_name]
    c = dst.collections[0]
    bpy.context.scene.collection.children.link(c)
    return c


def _bone_parent(obj, rig, bone):
    bpy.context.view_layer.update()
    mw = obj.matrix_world.copy()
    obj.parent = rig
    obj.parent_type = "BONE"
    obj.parent_bone = bone
    bpy.context.view_layer.update()
    obj.matrix_world = mw


def attach_ancestor_shadow(kid_root="KID_Root", rig="KID_Rig"):
    """Samakan ANC_Root dengan KID_Root (pose rest), lalu bone-parent tiap bagian ke tulangnya.
    Panggil SEBELUM anak dipose, supaya cangkang ikut pose."""
    bpy.context.view_layer.update()
    kr = bpy.data.objects[kid_root]
    ar = bpy.data.objects["ANC_Root"]
    ar.parent = kr
    ar.matrix_parent_inverse = Matrix.Identity(4)
    ar.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    rig_o = bpy.data.objects[rig]
    for o in [o for o in bpy.data.objects if o.name.startswith("ANC_") and "bone" in o.keys()]:
        _bone_parent(o, rig_o, o["bone"])
    return ar


def attach_signal_to_kid(kid_root="KID_Root"):
    """SIG_Root dibuat di ruang rest CHR_kid: samakan dengan KID_Root (valid selama tulang belakang/leher tidak dipose)."""
    bpy.context.view_layer.update()
    kr = bpy.data.objects[kid_root]
    sr = bpy.data.objects["SIG_Root"]
    sr.parent = kr
    sr.matrix_parent_inverse = Matrix.Identity(4)
    sr.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    return sr


def split_light_for_ancestor_shadow(light_name, wall_objects, kid_coll="CHR_kid", extra_kid_receivers=()):
    """WAJIB untuk S15. Cangkang FX_ancestor_shadow ada di sekeliling tubuh anak, jadi tanpa ini anak ikut gelap.
    Lampu asli dipakai untuk dinding saja (semua pemblok, termasuk cangkang -> bayangan berbulu).
    Salinannya menerangi anak + objek lain saja, dengan pemblok = tubuh anak saja (cangkang tidak membayangi anak).
    Teruji di Eevee Blender 5.2 (light + shadow linking)."""
    sc = bpy.context.scene
    L = bpy.data.objects[light_name]
    rc_wall = bpy.data.collections.new(f"RCV_{light_name}_Wall")
    sc.collection.children.link(rc_wall)
    for o in wall_objects:
        rc_wall.objects.link(o)
    rc_wall.hide_render = False
    kid_c = bpy.data.collections[kid_coll]
    blk = bpy.data.collections.new(f"BLK_{light_name}_KidOnly")
    rcv = bpy.data.collections.new(f"RCV_{light_name}_Kid")
    for o in kid_c.all_objects:
        blk.objects.link(o)
        rcv.objects.link(o)
    for o in extra_kid_receivers:
        rcv.objects.link(o)
    LK = L.copy()
    LK.data = L.data.copy()
    LK.name = f"{light_name}_KidOnly"
    for c in L.users_collection:
        c.objects.link(LK)
    L.light_linking.receiver_collection = rc_wall
    LK.light_linking.receiver_collection = rcv
    LK.light_linking.blocker_collection = blk
    return L, LK
