"""Shot helpers: turn an appended CHR_kid into CHR_kid_xray (shot-scoped material override, source untouched)
and attach the breathing anatomy from ASSET_xray.blend."""
import bpy
from mathutils import Matrix
import kt_pose as P

FACE_DETAIL = ("Iris", "Pupil", "Catchlight", "Lash", "Brow", "Mouth", "Button", "Nail")


def append_xray():
    coll = P.append_collection("ASSET_xray.blend", "XRAY_body")
    with bpy.data.libraries.load(str(P.ASSETS / "ASSET_xray.blend"), link=False) as (src, dst):
        dst.materials = [m for m in src.materials if m == "MAT_KidXray" and m not in bpy.data.materials]
    return coll


def attach_xray_to_kid(kid_root="KID_Root"):
    """Align XRAY_Root with KID_Root (rest space) and drive its breath from the kid's breath control."""
    bpy.context.view_layer.update()
    kr = bpy.data.objects[kid_root]; xr = bpy.data.objects["XRAY_Root"]
    xr.parent = kr; xr.matrix_parent_inverse = Matrix.Identity(4); xr.matrix_basis = Matrix.Identity(4)
    fc = xr.driver_add('["breath"]'); d = fc.driver; d.type = "AVERAGE"
    v = d.variables.new(); v.name = "b"; v.type = "SINGLE_PROP"; v.targets[0].id = kr; v.targets[0].data_path = '["breath"]'
    bpy.context.view_layer.update()
    return xr


def apply_xray_skin(kid_prefix="KID_", density=0.55, hide_face_detail=True):
    """Swap every visible kid mesh to MAT_KidXray (per-object copy of mesh data so the kid asset stays intact)."""
    mat = bpy.data.materials["MAT_KidXray"]
    for o in bpy.data.objects:
        if not (o.name.startswith(kid_prefix) and o.type == "MESH"):
            continue
        if hide_face_detail and any(k in o.name for k in FACE_DETAIL):
            o.hide_render = True
            continue
        o.data = o.data.copy()
        o.data.materials.clear(); o.data.materials.append(mat)
        o["fx_density"] = density
        o.visible_shadow = False


def ghost_set_objects(names=("BED_Pillow",), density=0.22):
    """Shot-scoped: make set pieces that would hide the x-rayed head/body (e.g. the pillow) translucent."""
    mat = bpy.data.materials["MAT_KidXray"]
    for n in names:
        o = bpy.data.objects.get(n)
        if not o:
            continue
        o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(mat)
        o["fx_density"] = density; o.visible_shadow = False
