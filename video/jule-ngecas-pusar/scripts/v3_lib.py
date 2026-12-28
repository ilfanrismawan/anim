"""Helper scene naskah v3: kamar 3 kasur lantai (tidur-duluan), cast Abel/Asep/Jule, puser + kabel ber-hook, sein mata."""
import math
import sys

import bpy
from mathutils import Matrix
from mathutils import Vector as V

import scene_lib as SL
from scene_lib import F, R, key

TD_ASSETS = r"D:\Anim\video\tidur-duluan\assets"
MIE = r"D:\Anim\video\ketika-maneh-jadi-mie-ayam\assets"
PROPV3 = SL.A / "props_jule" / "PROP_V3.blend"
KASUR = {"JULE": -1.45, "ABEL": -0.50, "ASEP": 0.45}      # kasur MANEH dipakai Jule
KASUR_TOP, HEAD_Y, LIE_Z = 0.13, 0.70, 0.31


def BC():
    import jule_api as J
    return J._bc()


def mix_pose(**d):
    p = {"Pelvis_z": 0.16, "Leg_L": (R(-88), 0, R(4)), "Leg_R": (R(-88), 0, R(-4))}
    p.update(d)
    return p


POSES = {
    "sit": mix_pose(Shoulder_L=(R(-12), 0, R(10)), Elbow_L=(R(-20), 0, 0), Shoulder_R=(R(-12), 0, R(-10)), Elbow_R=(R(-20), 0, 0)),
    "sit_hp": mix_pose(Spine=(R(10), 0, 0), Head=(R(18), 0, 0), Shoulder_R=(R(-55), 0, R(-12)), Elbow_R=(R(-70), 0, R(35)),
                       Shoulder_L=(R(-50), 0, R(12)), Elbow_L=(R(-70), 0, R(-35))),
    "sit_cool": mix_pose(Spine=(R(-6), 0, 0), Head=(R(-8), 0, R(-10)), Shoulder_L=(R(10), 0, R(25)), Elbow_L=(R(-100), 0, R(-75)),
                         Shoulder_R=(R(10), 0, R(-25)), Elbow_R=(R(-100), 0, R(75))),
    "sit_colok": mix_pose(Spine=(R(30), 0, R(-8)), Head=(R(25), 0, 0), Shoulder_R=(R(-75), 0, R(-30)), Elbow_R=(R(-25), 0, 0),
                          Shoulder_L=(R(-70), 0, R(30)), Elbow_L=(R(-25), 0, 0)),
    "sit_panik": mix_pose(Spine=(R(-8), 0, 0), Head=(R(-10), 0, 0), Shoulder_L=(R(-10), 0, R(70)), Elbow_L=(R(-80), 0, R(30)),
                          Shoulder_R=(R(-10), 0, R(-70)), Elbow_R=(R(-80), 0, R(-30))),
    "lie": {"Head": (R(-12), 0, 0), "Shoulder_L": (0, 0, R(8)), "Shoulder_R": (0, 0, R(-8))},
    "terkapar": {"Shoulder_L": (0, 0, R(75)), "Shoulder_R": (0, 0, R(-75)), "Elbow_L": (R(-20), 0, 0), "Elbow_R": (R(-20), 0, 0),
                 "Leg_L": (0, 0, R(12)), "Leg_R": (0, 0, R(-12)), "Head": (0, 0, R(18))},
    "geleng": {"Head": (0, 0, 0)},
}


def pose(P, p, t=None):
    d = POSES[p] if isinstance(p, str) and p in POSES else (BC().POSES[p] if isinstance(p, str) else p)
    f = F(t) if t is not None else None
    for pv in BC().PIVOTS:
        ob = bpy.data.objects.get(f"{P}_{pv}")
        if ob is None:
            continue
        ob.rotation_euler = d.get(pv, (0, 0, 0))
        if f is not None:
            ob.keyframe_insert("rotation_euler", frame=f)
    pel = bpy.data.objects[f"{P}_Pelvis"]
    pel.location.z = d.get("Pelvis_z", 0.72)
    if f is not None:
        pel.keyframe_insert("location", frame=f)


def expr(P, e, t=None):
    if not any(o.get("chr") == P and o.get("expr") == e for o in bpy.data.objects):
        e = "neutral"
    BC().set_expression(P, e, F(t) if t is not None else None)


def root(P):
    return bpy.data.objects[f"{P}_Root"]


def lie(P, x=None, t=None):
    r = root(P)
    s = r.scale.z
    r.location = (KASUR[P] if x is None else x, HEAD_Y - 1.43 * s, LIE_Z)
    r.rotation_euler = (R(-90), 0, 0)
    pose(P, "lie", t)
    if t is not None:
        key(r, "location", t)
        key(r, "rotation_euler", t)


def sit(P, p="sit", x=None, y=-0.05, rz=0.0, t=None):
    r = root(P)
    r.location = (KASUR[P] if x is None else x, y, KASUR_TOP)
    r.rotation_euler = (0, 0, R(rz))
    pose(P, p, t)
    if t is not None:
        key(r, "location", t)
        key(r, "rotation_euler", t)


# ---------------------------------------------------------------- set & cast
def load_kamar(preset="malam"):
    SL.append(TD_ASSETS + r"\SET_tidur.blend", ["SET_kamar_gamer", "LGT_Kamar"])
    on = {"malam": {"night", "lampu_tidur", "lorong"}, "pagi": {"morning", "lorong"},
          "sore": {"morning", "night", "lorong"}}[preset]
    for o in bpy.data.objects:
        if o.type == "LIGHT" and "preset" in o:
            o.hide_render = o["preset"] not in on
        if o.name.startswith(("CLOCK_", "TD_Kabel")):      # jam analog & kabel charger set (charger "ilang")
            o.hide_render = True
    S = bpy.context.scene
    S.eevee.use_raytracing = True


def cast_boys(names=("ABEL", "ASEP")):
    cols = [f"CHR_{n.lower()}" for n in names]
    with bpy.data.libraries.load(TD_ASSETS + r"\characters_tidur.blend", link=False) as (src, dst):
        dst.collections = cols
    for c in dst.collections:
        bpy.context.scene.collection.children.link(c)
    for n in names:
        for o in bpy.data.objects:      # coretan spidol tidur-duluan disembunyikan
            if o.get("chr") == n and str(o.get("fx", "")).startswith("coret"):
                o.hide_render = o.hide_viewport = True
        expr(n, "neutral")


def load_jule():
    import jule_api as J
    J.load_jule()
    return J


def load_v3(cols, at=None):
    SL.append(PROPV3, list(cols), ["V3_Root"])
    out = {}
    for c in cols:
        ctrl = next((o for o in bpy.data.collections[c].objects if o.name.endswith("_Ctrl")), None)
        out[c] = ctrl
    for o in list(bpy.data.objects):
        if o.name.startswith("V3_Root.") and "V3_Root" in bpy.data.objects:
            o.user_remap(bpy.data.objects["V3_Root"])
            bpy.data.objects.remove(o)
    return out


def ctrl_free(ctrl):
    """Lepas *_Ctrl dari V3_Root (transform tetap) supaya bisa diletakkan bebas di dunia."""
    bpy.context.view_layer.update()
    mw = ctrl.matrix_world.copy()
    ctrl.parent = None
    ctrl.matrix_world = mw
    return ctrl


# ---------------------------------------------------------------- puser
def make_pusar(P):
    """Empty {P}_Pusar di permukaan perut (raycast ke {P}_Torso), anak {P}_Pelvis. Panggil saat pose berdiri/netral."""
    name = f"{P}_Pusar"
    if name in bpy.data.objects:
        return bpy.data.objects[name]
    bpy.context.view_layer.update()
    pel = bpy.data.objects[f"{P}_Pelvis"]
    torso = bpy.data.objects[f"{P}_Torso"]
    jz = 0.86 - 0.72            # tinggi puser Jule relatif pelvis (dari CHR_Jule_Pusar)
    s = root(P).scale.z
    o_w = pel.matrix_world @ V((0, -1.0, jz / max(s, 1e-3) * 1.0))
    d_w = (pel.matrix_world.to_3x3() @ V((0, 1, 0))).normalized()
    deg = bpy.context.evaluated_depsgraph_get()
    te = torso.evaluated_get(deg)
    inv = torso.matrix_world.inverted()
    ok, loc, nrm, _ = te.ray_cast(inv @ o_w, (inv.to_3x3() @ d_w).normalized())
    hit = torso.matrix_world @ loc if ok else pel.matrix_world @ V((0, -.13, jz))
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = .03
    bpy.context.scene.collection.objects.link(e)
    e.matrix_world = Matrix.Translation(hit) @ pel.matrix_world.to_3x3().to_4x4().normalized()
    mw = e.matrix_world.copy()
    e.parent = pel
    e.matrix_world = mw
    return e


def kabel_prop(P):
    """Colokan + cahaya puser (PROP_KabelPusar). Jule memakai aslinya; tokoh lain memakai salinan (driver tetap ke PROPS_Root)."""
    import jule_api as J
    if P == "JULE":
        pv = J.attach_kabel()
        root = bpy.data.objects["PROPS_Root"]
        for o in list(bpy.data.objects):          # salinan PROPS_Root yang terbawa driver -> satukan
            if o.name.startswith("PROPS_Root.") and o is not root:
                o.user_remap(root)
                bpy.data.objects.remove(o)
        objs = list(bpy.data.collections["PROP_KabelPusar"].all_objects)
    else:
        if "PROP_KabelPusar" not in bpy.data.collections:
            SL.load_props(["PROP_KabelPusar"])
        col, mp = SL.dup_collection("PROP_KabelPusar", f"KabelPusar_{P}")
        pv = next(n for o, n in mp.items() if o.name.startswith("KabelPusar_Pivot"))
        pv.parent = make_pusar(P)
        pv.matrix_parent_inverse.identity()
        pv.location, pv.rotation_euler, pv.scale = (0, -0.012, 0), (0, 0, 0), (2.2, 2.2, 2.2)
        objs = list(mp.values())
    plug = None
    for o in objs:
        if o.name.startswith(("KabelPusar_Kurva", "Kabel_UjungHP")):
            o.hide_render = o.hide_viewport = True
        if o.name.split(".")[0] == "Colokan":
            plug = o
    tail = bpy.data.objects.new(f"Ekor_{P}", None)
    bpy.context.scene.collection.objects.link(tail)
    tail.parent = plug
    tail.location = (0, -.05, 0)
    return pv, plug, tail


_MK = None


def hooked_cable(name, a, b, sag=(0, 0, -.25), mid=None, radius=.007):
    """Kabel Bezier 3 titik: ujung a & b ikut objek a/b (modifier HOOK), titik tengah melorot (statis)."""
    global _MK
    try:
        _MK.name                       # material lama terhapus saat scene baru dibangun di proses yang sama
    except (AttributeError, ReferenceError):
        _MK = None
    if _MK is None:
        _MK = bpy.data.materials.new("Kabel3_Plastic")
        _MK.use_nodes = True
        _MK.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.9, .9, .92, 1)
        _MK.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .35
    bpy.context.view_layer.update()
    pa, pb = a.matrix_world.translation.copy(), b.matrix_world.translation.copy()
    pm = mid if mid is not None else (pa + pb) / 2 + V(sag)
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", radius, 3
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(2)
    for bp, p in zip(sp.bezier_points, (pa, pm, pb)):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    cu.materials.append(_MK)
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    for obj, idx in ((a, [0, 1, 2]), (b, [6, 7, 8])):
        m = ob.modifiers.new(f"Hook_{obj.name}", "HOOK")
        m.object = obj
        m.vertex_indices_set(idx)
        m.matrix_inverse = obj.matrix_world.inverted()
        m.center = obj.matrix_world.translation
    return ob


# ---------------------------------------------------------------- sein (mata lampu sein) untuk tokoh selain Jule
_MS = None


def sein_lamps(P):
    global _MS
    if _MS is None:
        _MS = bpy.data.materials.new("Sein_Oranye")
        _MS.use_nodes = True
        b = _MS.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (1, .3, .02, 1)
        b.inputs["Emission Color"].default_value = (1, .3, .02, 1)
        b.inputs["Emission Strength"].default_value = 12
    bpy.context.view_layer.update()
    out = {}
    for side in ("L", "R"):
        eyes = [o for o in (bpy.data.objects.get(f"{P}_Eye_{side}"),) if o]
        if not eyes:
            continue
        hidden = [o for o in eyes if o.hide_viewport]
        for o in hidden:                       # mata tersembunyi tidak dievaluasi -> matrix basi
            o.hide_viewport = False
        bpy.context.view_layer.update()
        pts = []
        for o in eyes:
            pts += [o.matrix_world @ V(v) for v in o.bound_box]
        c = sum(pts, V()) / len(pts)
        r = min(.035, sorted(max(p[i] for p in pts) - min(p[i] for p in pts) for i in range(3))[1] * .6)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=max(r, .015), location=c)
        s = bpy.context.object
        s.name = f"{P}_Sein_{side}"
        s.scale.y = .5
        s.data.materials.append(_MS)
        head = bpy.data.objects[f"{P}_Head"]
        mw = s.matrix_world.copy()
        s.parent = head
        s.matrix_world = mw
        s.hide_render = True
        for o in hidden:
            o.hide_viewport = True
        out[side] = s
    return out


def blink_vis(obj, t0, t1, period=.7):
    key(obj, "hide_render", 0, True, interp="CONSTANT")
    t, on = t0, True
    while t < t1:
        key(obj, "hide_render", t, not on, interp="CONSTANT")
        t += period / 2
        on = not on
    key(obj, "hide_render", t1, True, interp="CONSTANT")


def hide_until(obj_or_col, t_show, t_hide=None):
    objs = obj_or_col.all_objects if isinstance(obj_or_col, bpy.types.Collection) else [obj_or_col, *obj_or_col.children_recursive]
    for o in objs:
        if o.hide_render and t_hide is None and not o.animation_data:
            pass
        key(o, "hide_render", 0, True, interp="CONSTANT")
        key(o, "hide_render", t_show, False, interp="CONSTANT")
        if t_hide is not None:
            key(o, "hide_render", t_hide, True, interp="CONSTANT")


def head(P):
    bpy.context.view_layer.update()
    h = bpy.data.objects[f"{P}_Head"]
    return h.matrix_world @ V(BC().HEAD_C)


def wpos(name):
    bpy.context.view_layer.update()
    return bpy.data.objects[name].matrix_world.translation.copy()


def snap_pusar_down(P):
    """Saat tokoh terlentang: tembak sinar dari atas puser ke bawah, taruh {P}_Pusar tepat di permukaan perut (tetap anak pelvis)."""
    bpy.context.view_layer.update()
    e = bpy.data.objects[f"{P}_Pusar"]
    p = e.matrix_world.translation.copy()
    deg = bpy.context.evaluated_depsgraph_get()
    ok, loc, nrm, idx, ob, mtx = bpy.context.scene.ray_cast(deg, p + V((0, 0, 1.0)), V((0, 0, -1)))
    if ok and ob and ob.get("chr") in (P, None) and loc.z > p.z - .3:
        mw = e.matrix_world.copy()
        mw.translation = loc
        e.matrix_world = mw
        print("PUSAR", P, "snap", round(p.z, 3), "->", round(loc.z, 3), ob.name)
    return e
