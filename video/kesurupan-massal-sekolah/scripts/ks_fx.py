"""Shot helpers untuk FX_fear_threads + FX_sound_ripples (append-only; aset FX tidak diubah).
    import ks_fx as F
    core = F.add_core(anchor_obj, fear_level=0.8)                 # instance FEAR_core, diparent ke anchor (mis. ANCHOR_STU00_Chest)
    thr  = F.add_thread(src_obj, dst_obj, name="THR_00_01")        # benang dari dada/wajah A ke mata B, progress/fear/calm/snap di thr["..."]
    rip  = F.add_ripples(mouth_obj, ear_obj, name="RIP_00_01")     # riak suara; kontrol di rip["ctrl"]["active"/"speed"/"calm"]
Kunci animasi: keyframe custom prop, contoh thr["curve"]["progress"] = 0 -> 1 ( thr["curve"].keyframe_insert('["progress"]') ).
"""
import bpy
from mathutils import Matrix, Vector

import ks_common as C


def _append(blend, coll_name):
    with bpy.data.libraries.load(str(C.ASSETS / blend), link=False) as (df, dt):
        dt.collections = [coll_name]
    return dt.collections[0]


def _parent_keep(o, parent):
    bpy.context.view_layer.update()
    mw = o.matrix_world.copy(); o.parent = parent; o.matrix_world = mw


def core_collection():
    c = bpy.data.collections.get("FEAR_core")
    if c is None:
        c = _append("FX_fear_threads.blend", "FEAR_core")
    return c


def add_core(anchor, fear_level=0.8, calm=0.0, pulse=1.0, scale=1.0, name=None, coll=None):
    e = bpy.data.objects.new(name or f"FEAR_Core_{anchor.name}", None)
    e.instance_type = "COLLECTION"; e.instance_collection = core_collection()
    (coll or bpy.context.scene.collection).objects.link(e)
    e.matrix_world = Matrix.Translation(anchor.matrix_world.translation) @ Matrix.Scale(scale, 4)
    _parent_keep(e, anchor)
    for k, v, d in (("fear_level", fear_level, "Terang cahaya takut"), ("calm", calm, "0 jingga, 1 biru"), ("pulse", pulse, "Denyut")):
        C.prop(e, k, v, d, 0.0, 1.0)
    return e


def add_thread(src, dst, name="THR", sag=0.08, thickness=0.004, coll=None, **props):
    """Salin FEAR_thread_rig; THR_A ikut src, THR_B ikut dst (diparent), kurva ditulis ulang di posisi dunia saat ini."""
    rig = _append("FX_fear_threads.blend", "FEAR_thread_rig")
    rig.name = name
    (coll or bpy.context.scene.collection).children.link(rig)
    objs = {o.name.split(".")[0]: o for o in rig.objects}
    a, b, cu = objs["THR_A"], objs["THR_B"], objs["THR_Curve"]
    for o in (a, b, cu):
        o.name = f"{name}_{o.name.split('.')[0]}"
    bpy.context.view_layer.update()
    pa, pb = src.matrix_world.translation.copy(), dst.matrix_world.translation.copy()
    a.matrix_world = Matrix.Translation(pa); b.matrix_world = Matrix.Translation(pb)
    cu.data = cu.data.copy(); cu.matrix_world = Matrix.Identity(4); cu.data.bevel_depth = thickness
    p0, p1 = cu.data.splines[0].bezier_points
    up = Vector((0, 0, sag))
    p0.co = pa; p0.handle_left = pa - (pb - pa) * 0.1; p0.handle_right = pa + (pb - pa) / 3 + up
    p1.co = pb; p1.handle_right = pb + (pb - pa) * 0.1; p1.handle_left = pa + (pb - pa) * 2 / 3 + up
    bpy.context.view_layer.update()
    for m in cu.modifiers:
        if m.type == "HOOK":
            m.matrix_inverse = m.object.matrix_world.inverted(); m.center = m.object.matrix_world.translation
    _parent_keep(a, src); _parent_keep(b, dst)
    for k, v in props.items():
        cu[k] = v
    return {"rig": rig, "curve": cu, "a": a, "b": b}


def add_ripples(src, dst, name="RIP", coll=None, **ctrl_props):
    rig = _append("FX_sound_ripples.blend", "RIPPLE_rig")
    rig.name = name
    (coll or bpy.context.scene.collection).children.link(rig)
    objs = {o.name.split(".")[0]: o for o in rig.objects}
    s, d, c = objs["RIP_Src"], objs["RIP_Dst"], objs["RIP_Ctrl"]
    bpy.context.view_layer.update()
    s.matrix_world = Matrix.Translation(src.matrix_world.translation); d.matrix_world = Matrix.Translation(dst.matrix_world.translation)
    _parent_keep(s, src); _parent_keep(d, dst)
    for k, v in ctrl_props.items():
        c[k] = v
    return {"rig": rig, "src": s, "dst": d, "ctrl": c}
