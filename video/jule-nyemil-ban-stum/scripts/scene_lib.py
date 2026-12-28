"""Library penyusun scene (jalan di dalam Blender). Semua waktu dalam DETIK GLOBAL video; frame = round(t*60)+1.
Dipakai oleh build_scenes.py."""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector as V

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
A = Path(r"D:\Anim\video\jule-ngecas-pusar\assets")   # aset dipinjam dari jule-ngecas-pusar
TP = ROOT / "assets" / "textures"
sys.path.insert(0, str(HERE))
sys.path.insert(1, r"D:\Anim\video\jule-ngecas-pusar\scripts")
sys.path.insert(2, r"D:\Anim\.agents\skills\educational-3d-director\scripts")
TM = json.loads((HERE / "timing.json").read_text(encoding="utf8"))
FPS = TM["fps"]
R = math.radians


# ---------------------------------------------------------------- waktu
def L(n, k=0):
    """Waktu baris naskah n: k=0 awal, 1 akhir, 0..1 di antaranya."""
    a, b = TM["lines"][str(n)]
    return a + (b - a) * k


def seg_range(seg):
    keys = list(TM["segments"])
    i = keys.index(seg)
    a, b = TM["segments"][seg]
    if i == 0:
        t0 = 0.0
    else:
        pa = TM["segments"][keys[i - 1]][1]
        t0 = (L(pa, 1) + L(a, 0)) / 2
    if i == len(keys) - 1:
        t1 = L(b, 1) + TM["tail_s"]
    else:
        na = TM["segments"][keys[i + 1]][0]
        t1 = (L(b, 1) + L(na, 0)) / 2
    return t0, t1


def F(t):
    return int(round(t * FPS)) + 1


# ---------------------------------------------------------------- scene
def new_scene(seg):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S = bpy.context.scene
    S.name = seg
    t0, t1 = seg_range(seg)
    S.render.fps = FPS
    S.frame_start, S.frame_end = F(t0), F(t1) - 1
    S.render.resolution_x, S.render.resolution_y = 1080, 1920
    S.render.engine = "BLENDER_EEVEE"
    S.eevee.taa_render_samples = 32
    S.eevee.use_shadows = True
    S.view_settings.view_transform = "AgX"
    S.view_settings.look = "AgX - Medium High Contrast"
    S["seg"] = seg
    S["t0"], S["t1"] = t0, t1
    S["timing_source"] = TM["source"]
    S.render.image_settings.file_format = "PNG"
    S.render.filepath = f"//../renders/{seg}/f_"
    return S, t0, t1


def save(seg):
    out = ROOT / "scenes" / f"{seg}.blend"
    out.parent.mkdir(exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
    S = bpy.context.scene
    print("SAVED", seg, S.frame_start, S.frame_end, f"{S['t0']:.2f}-{S['t1']:.2f}s")


def append(file, cols=(), objs=(), link_to=None):
    with bpy.data.libraries.load(str(file), link=False) as (src, dst):
        dst.collections = [c for c in cols if c in src.collections]
        dst.objects = [o for o in objs if o in src.objects]
        dst.worlds = list(src.worlds)
    sc = link_to or bpy.context.scene.collection
    for c in dst.collections:
        if c and c.name not in sc.children:
            sc.children.link(c)
    for o in dst.objects:
        if o and not o.users_collection:
            sc.objects.link(o)
    return dst


def world(kind="malam", name=None):
    S = bpy.context.scene
    if name and name in bpy.data.worlds:
        S.world = bpy.data.worlds[name]
        return S.world
    w = bpy.data.worlds.new("W_" + kind)
    w.use_nodes = True
    c = {"malam": (.012, .016, .035), "void": (.01, .015, .05), "pagi": (.5, .65, .9)}[kind]
    w.node_tree.nodes["Background"].inputs[0].default_value = (*c, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    S.world = w
    return w


def light(n, kind, loc, tgt, e, col=(1, 1, 1), size=1.):
    l = bpy.data.lights.new(n, kind)
    l.energy, l.color = e, col
    if kind == "AREA":
        l.size = size
    elif kind in ("POINT", "SPOT"):
        l.shadow_soft_size = size
    o = bpy.data.objects.new(n, l)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    if tgt is not None:
        o.rotation_euler = (V(tgt) - V(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


# ---------------------------------------------------------------- keyframe
def key(obj, path, t, value=None, index=-1, interp=None):
    """Keyframe di detik global t. path boleh '["prop"]' untuk custom property."""
    f = F(t)
    if value is not None:
        if path.startswith('["'):
            obj[path[2:-2]] = value
        elif index >= 0:
            getattr(obj, path)[index] = value
        else:
            setattr(obj, path, value)
    obj.keyframe_insert(path, index=index, frame=f)
    if interp:
        ad = obj.animation_data if hasattr(obj, "animation_data") else None
        if ad and ad.action:
            for fc in _fcurves(ad.action):
                if fc.data_path == path:
                    for kp in fc.keyframe_points:
                        if int(kp.co.x) == f:
                            kp.interpolation = interp


def _fcurves(action):
    """Blender 5.x: action berlapis (layers/strips/channelbags)."""
    if hasattr(action, "fcurves") and len(getattr(action, "fcurves", [])):
        return list(action.fcurves)
    out = []
    for ly in getattr(action, "layers", []):
        for st in ly.strips:
            for cb in st.channelbags:
                out += list(cb.fcurves)
    return out


def all_interp(obj, interp="BEZIER", path=None):
    ad = obj.animation_data
    if ad and ad.action:
        for fc in _fcurves(ad.action):
            if path is None or fc.data_path == path:
                for kp in fc.keyframe_points:
                    kp.interpolation = interp


def blink(obj, path, t0, t1, period, on, off):
    """Nilai berkedip (CONSTANT) antara t0..t1."""
    t, s = t0, True
    while t < t1:
        key(obj, path, t, on if s else off, interp="CONSTANT")
        t += period / 2
        s = not s
    key(obj, path, t1, off, interp="CONSTANT")


# ---------------------------------------------------------------- kamera
def camera(lens=35):
    S = bpy.context.scene
    cam = bpy.data.cameras.new("CAM")
    cam.lens = lens
    cam.clip_start = .005
    cam.clip_end = 400
    cam.dof.use_dof = False
    co = bpy.data.objects.new("CAM", cam)
    S.collection.objects.link(co)
    tg = bpy.data.objects.new("CAM_Target", None)
    S.collection.objects.link(tg)
    c = co.constraints.new("TRACK_TO")
    c.target = tg
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"
    S.camera = co
    return co, tg


def cam_keys(co, tg, keys, interp="BEZIER"):
    """keys: [(t, loc, target, lens)]"""
    for t, loc, tgt, lens in keys:
        key(co, "location", t, V(loc))
        key(tg, "location", t, V(tgt))
        if lens:
            co.data.lens = lens
            co.data.keyframe_insert("lens", frame=F(t))
    all_interp(co, interp)
    all_interp(tg, interp)


def shake(obj, t0, t1, amp=.004, period=.06, path="location"):
    """Getar kecil (perut bergetar / HP silent)."""
    base = V(getattr(obj, path))
    t, s = t0, 1
    while t < t1:
        key(obj, path, t, base + V((amp * s, 0, amp * .5 * -s)))
        t += period
        s = -s
    key(obj, path, t1, base)


# ---------------------------------------------------------------- layar bertekstur berganti per waktu
def screen_sequence(mat, node_name, seq, emit=1.4):
    """Ganti isi layar: seq = [(t, 'hp_001.png'), ...]. Image node berurutan dipilih oleh Value ber-keyframe (CONSTANT)."""
    nt = mat.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    old = nt.nodes.get(node_name)
    uv = None
    if old is not None:
        for lk in old.inputs[0].links:
            uv = lk.from_socket
        nt.nodes.remove(old)
    val = nt.nodes.new("ShaderNodeValue")
    val.name = val.label = "LayarIdx"
    files = []
    for _, f in seq:
        if f not in files:
            files.append(f)
    col = None
    for i, f in enumerate(files):
        tx = nt.nodes.new("ShaderNodeTexImage")
        img = bpy.data.images.get(f) or bpy.data.images.load(str(TP / f))
        tx.image = img
        tx.extension = "EXTEND"
        if uv is not None:
            nt.links.new(uv, tx.inputs[0])
        if col is None:
            col = tx.outputs[0]
            continue
        cmp = nt.nodes.new("ShaderNodeMath")
        cmp.operation = "GREATER_THAN"
        cmp.inputs[1].default_value = i - .5
        nt.links.new(val.outputs[0], cmp.inputs[0])
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        nt.links.new(cmp.outputs[0], mx.inputs["Factor"])
        nt.links.new(col, mx.inputs[6])
        nt.links.new(tx.outputs[0], mx.inputs[7])
        col = mx.outputs[2]
    nt.links.new(col, b.inputs["Base Color"])
    nt.links.new(col, b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = emit
    for t, f in seq:
        val.outputs[0].default_value = files.index(f)
        val.outputs[0].keyframe_insert("default_value", frame=F(t))
    ad = nt.animation_data
    if ad and ad.action:
        for fc in _fcurves(ad.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"
    return val


# ---------------------------------------------------------------- aset
def load_jule():
    import jule_api as J
    J.load_jule()
    return J


def pusar_world():
    bpy.context.view_layer.update()
    return bpy.data.objects["JULE_Pusar"].matrix_world.translation.copy()


def head_world():
    bpy.context.view_layer.update()
    return bpy.data.objects["JULE_Head"].matrix_world.translation.copy()


def load_kamar(no_clock=True):
    append(r"D:\Anim\video\begadang-subuh\assets\SET_kamar_gamer.blend", ["SET_kamar_gamer", "LGT_Kamar"])
    for o in bpy.data.collections["LGT_Kamar"].objects:
        o.hide_render = o.get("preset") != "night"
    if no_clock:
        for o in bpy.data.objects:
            if o.name.startswith("CLOCK_"):
                o.hide_render = True


def load_props(names):
    """Append prop; salinan PROPS_Root.00x yang ikut terbawa driver disatukan ke PROPS_Root utama."""
    import jule_api as J
    root = J.append_props(names)
    for o in list(bpy.data.objects):
        if o.name.startswith("PROPS_Root.") and o is not root:
            o.user_remap(root)
            bpy.data.objects.remove(o)
    return root


def load_pendukung(cols=("CHR_cat",)):
    append(A / "chr_pendukung" / "CHR_Pendukung.blend", list(cols))


def dup_collection(src_name, new_name, offset=(0, 0, 0)):
    """Salin collection beserta hierarki parent (objek baru, data mesh dibagi)."""
    src = bpy.data.collections[src_name]
    dst = bpy.data.collections.new(new_name)
    bpy.context.scene.collection.children.link(dst)
    mp = {}
    for o in src.all_objects:
        n = o.copy()
        n.animation_data_clear()
        dst.objects.link(n)
        mp[o] = n
    for o, n in mp.items():
        if o.parent in mp:
            n.parent = mp[o.parent]
            n.matrix_parent_inverse = o.matrix_parent_inverse.copy()
        for c in n.constraints:
            if hasattr(c, "target") and c.target in mp:
                c.target = mp[c.target]
        for m in n.modifiers:
            if hasattr(m, "object") and m.object in mp:
                m.object = mp[m.object]
    roots = [n for o, n in mp.items() if o.parent not in mp]
    for r in roots:
        r.location = V(r.location) + V(offset)
    return dst, mp


def portal_plane(co, color=(1, .45, .62), name="Portal"):
    """Bidang emisi di depan kamera untuk sambungan tersembunyi; animasikan alpha lewat key(m_val)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = (*color, 1)
    em.inputs[1].default_value = 6
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    m.surface_render_method = "BLENDED"
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-1, 0, -1), (1, 0, -1), (1, 0, 1), (-1, 0, 1)], [], [(0, 1, 2, 3)])
    me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.parent = co
    o.location = (0, 0, -.02)
    o.rotation_euler = (R(90), 0, 0)
    o.scale = (.05, .05, .05)
    return o, mx.inputs[0]


def fade(sock, t, v):
    sock.default_value = v
    sock.keyframe_insert("default_value", frame=F(t))


def group_root(col_name, name=None):
    """Empty di pusat bbox collection; semua objek akar collection jadi anaknya (transform tetap).
    Dipakai untuk prop yang verteksnya tidak berpusat di origin (HP, jam, nota)."""
    bpy.context.view_layer.update()
    obs = list(bpy.data.collections[col_name].all_objects)
    pts = []
    for o in obs:
        if o.type in ("MESH", "CURVE"):
            pts += [o.matrix_world @ V(v) for v in o.bound_box]
    c = sum(pts, V()) / len(pts)
    e = bpy.data.objects.new(name or col_name + "_Ctrl", None)
    bpy.context.scene.collection.objects.link(e)
    e.location = c
    bpy.context.view_layer.update()
    for o in obs:
        if o.parent is None or o.parent not in obs:
            mw = o.matrix_world.copy()
            o.parent = e
            o.matrix_world = mw
    return e


# ---------------------------------------------------------------- tambahan jule-nyemil-ban-stum
def W(i, k=0):
    """Waktu kata ke-i (indeks di timing.json 'words'): k=0 awal, 1 akhir."""
    w = TM["words"][i]
    return w[1] + (w[2] - w[1]) * k


def ccam(lens=35):
    """Kamera tanpa TRACK_TO; arah dihitung compose_camera (subjek di titik sepertiga)."""
    S = bpy.context.scene
    cam = bpy.data.cameras.new("CAM")
    cam.lens, cam.clip_start, cam.clip_end = lens, .01, 500
    co = bpy.data.objects.new("CAM", cam)
    S.collection.objects.link(co)
    S.camera = co
    import compose_camera as cc
    cc.setup_guides(co)
    return co


def ck(co, t, loc, tgt, u=.5, v=.62, lens=None, roll=0.):
    """Keyframe kamera: titik tgt jatuh di (u, v) layar (v dari bawah)."""
    import compose_camera as cc
    cc.key_composed(co, F(t), V(loc), V(tgt), u, v, lens, roll)


def ck_list(co, keys, interp="BEZIER"):
    for k in keys:
        ck(co, *k)
    all_interp(co, interp)
    if co.data.animation_data:
        for fc in _fcurves(co.data.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = interp


def tex_mat(name, img, emit=0., alpha=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.get(img) or bpy.data.images.load(str(TP / img))
    tx.extension = "CLIP" if alpha else "EXTEND"
    nt.links.new(tx.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = .6
    if emit:
        nt.links.new(tx.outputs[0], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit
    if alpha:
        nt.links.new(tx.outputs[1], b.inputs["Alpha"])
        m.surface_render_method = "BLENDED" if hasattr(m, "surface_render_method") else None
    return m


def tex_plane(name, img, w, h, loc=(0, 0, 0), rot=(R(90), 0, 0), emit=0., alpha=False, col=None, parent=None):
    """Bidang bertekstur (default berdiri menghadap -Y)."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[i].uv = c
    me.materials.append(tex_mat(name + "_M", img, emit, alpha))
    o = bpy.data.objects.new(name, me)
    (col or bpy.context.scene.collection).objects.link(o)
    o.location, o.rotation_euler = loc, rot
    if parent is not None:
        o.parent = parent
    return o


def pop(o, t, s=1., d=.18, over=1.15):
    """Muncul dengan pantulan kecil (skala 0 -> over -> s)."""
    key(o, "scale", t - .01, (0, 0, 0))
    key(o, "scale", t + d, (s * over,) * 3)
    key(o, "scale", t + d * 1.7, (s,) * 3)


def hide_at(o, t_show=None, t_hide=None, rec=True):
    obs = [o, *o.children_recursive] if rec else [o]
    for x in obs:
        if t_show is not None:
            key(x, "hide_render", 0, True, interp="CONSTANT")
            key(x, "hide_viewport", 0, True, interp="CONSTANT")
            key(x, "hide_render", t_show, False, interp="CONSTANT")
            key(x, "hide_viewport", t_show, False, interp="CONSTANT")
        if t_hide is not None:
            if t_show is None:
                key(x, "hide_render", 0, False, interp="CONSTANT")
            key(x, "hide_render", t_hide, True, interp="CONSTANT")
            key(x, "hide_viewport", t_hide, True, interp="CONSTANT")
