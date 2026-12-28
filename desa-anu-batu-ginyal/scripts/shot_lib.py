"""Helper shot: cast, pose rig & clay, kamera komposisi, HP, kabel, kabut. Waktu = detik global; frame = round(t*60)+1."""
import json

from da_lib import *  # noqa: F403
from mathutils import Matrix, Euler, Quaternion
import build_characters as BC
import compose_camera as cc

TM = json.loads((HERE / "timing.json").read_text(encoding="utf8"))
SERI = r"D:\Anim\Assets\characters\CHR_Seri.blend"
CHR = dict(MANEH="CHR_maneh", ASEP="CHR_asep", JULE="CHR_jule", ABEL="CHR_Abel", DEYAN="CHR_Deyan_Bonteng", SUNDEL="CHR_Sundel_Baddie")
RIGGED = ("ABEL", "DEYAN", "SUNDEL")


class _Obj:
    """bpy.data.objects yang selalu segar (referensi lama jadi basi setelah read_factory_settings)."""
    def __getitem__(self, k): return bpy.data.objects[k]
    def __iter__(self): return iter(list(bpy.data.objects))
    def get(self, k): return bpy.data.objects.get(k)
    def new(self, *a): return bpy.data.objects.new(*a)


O = _Obj()


def F(t):
    return int(round(t * 60)) + 1


def L(n, k=0.):
    """Waktu saat pecahan k dari KATA baris n diucapkan (bukan pecahan durasi), supaya aksi jatuh di katanya."""
    l = TM["lines"][n - 1]
    w = l["w"] + [l["b"]]
    x = k * len(l["w"])
    i = min(int(x), len(w) - 2)
    return w[i] + (w[i + 1] - w[i]) * (x - i)


def upd():
    bpy.context.view_layer.update()


def wpos(n):
    upd()
    return O[n].matrix_world.translation.copy()


KUBUR = -1.585     # kedalaman Sundel tertanam: alis & mata tidak boleh terlihat sebelum S24


# ---------------------------------------------------------------- scene
def new_scene(sid, preset="malam", fog=.045, world=None, set_=True):
    C.clear_scene()
    C._MAT_CACHE.clear()
    sc = bpy.context.scene
    t0, t1 = TM["shots"][sid]
    sc.name = f"shot_{sid}"
    sc.frame_start, sc.frame_end = F(t0), F(t1) - 1
    sc.frame_set(sc.frame_start)
    e = sc.eevee
    e.taa_render_samples = 32
    e.volumetric_tile_size = "8"
    e.volumetric_samples = 48
    e.volumetric_end = 40
    e.use_volumetric_shadows = True
    sc.render.use_motion_blur = True
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc["shot"], sc["timing_source"] = sid, TM["source"]
    w = bpy.data.worlds.new("W")
    w.use_nodes = True
    sc.world = w
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*(world or dict(malam=(.012, .020, .045), sore=(.62, .30, .26), siang=(.42, .62, .85), polos=(.03, .03, .04))[preset]), 1)
    bg.inputs[1].default_value = dict(malam=1., sore=.55, siang=.8, polos=1.)[preset]
    if set_:
        append(ASET / "SET_DesaAnu.blend", ["SET_DesaAnu"])
        for o in O:
            if "preset" in o:
                on = o["preset"] == preset or (o["preset"] == "lampu" and preset != "siang")
                o.hide_render = o.hide_viewport = not on
    if fog:
        kabut(fog, dict(malam=(.55, .66, .9), sore=(1, .72, .6), siang=(1, 1, 1), polos=(1, 1, 1))[preset])
    return t0, t1


def append(path, cols):
    with bpy.data.libraries.load(str(path), link=False) as (src, dst):
        dst.collections = [c for c in cols if c in src.collections]
    assert len(dst.collections) == len(cols), (cols, path)
    for c in dst.collections:
        bpy.context.scene.collection.children.link(c)


def kabut(d, colr):
    m = bpy.data.materials.new("Kabut")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out, v = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeVolumePrincipled")
    v.name = "V"
    v.inputs["Color"].default_value, v.inputs["Density"].default_value = (*colr, 1), d
    v.inputs["Anisotropy"].default_value = .35
    nt.links.new(v.outputs[0], out.inputs["Volume"])
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 4))
    o = bpy.context.object
    o.name, o.scale = "KabutBox", (44, 60, 9)
    o.data.materials.append(m)
    return v


def fog_key(t, d):
    s = bpy.data.materials["Kabut"].node_tree.nodes["V"].inputs["Density"]
    s.default_value = d
    s.keyframe_insert("default_value", frame=F(t))


def light(n, kind, loc, tgt, e, colr=(1, 1, 1), size=1., spot=None, parent=None, blend=.4):
    l = bpy.data.lights.new(n, kind)
    l.energy, l.color = e, colr
    if kind == "AREA":
        l.size = size
    elif kind != "SUN":
        l.shadow_soft_size = size
    if spot:
        l.spot_size, l.spot_blend = R(spot), blend
    o = O.new(n, l)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    if tgt is not None:
        o.rotation_euler = (V(tgt) - V(loc)).to_track_quat("-Z", "Y").to_euler()
    if parent:
        upd()
        mw = o.matrix_world.copy()
        o.parent = parent
        o.matrix_world = mw
    return o


def muka(P, e=18, colr=(1, .86, .74), side=.7, front=1.3, up=.35):
    """Lampu kunci wajah: selalu ada supaya subjek menang terhadap latar."""
    h, (f, s) = head(P), axes(P)
    return light(f"Key_{P}", "AREA", h + f * front + s * side + V((0, 0, up)), h, e, colr, .5)


def rim(P, e=30, colr=(.5, .65, 1), side=-.8, back=1.0, up=.6):
    h, (f, s) = head(P), axes(P)
    return light(f"Rim_{P}", "AREA", h - f * back + s * side + V((0, 0, up)), h - V((0, 0, .2)), e, colr, .5)


# ---------------------------------------------------------------- keyframe
def key(o, path, t, v=None, index=-1, interp=None):
    if v is not None:
        if path.startswith('["'):
            o[path[2:-2]] = v
        elif index >= 0:
            getattr(o, path)[index] = v
        else:
            setattr(o, path, v)
    o.keyframe_insert(path, index=index, frame=F(t))
    if interp:
        idb = o if isinstance(o, bpy.types.ID) else o.id_data
        for fc in fcurves(idb):
            if fc.data_path.endswith(path):
                for kp in fc.keyframe_points:
                    if int(round(kp.co.x)) == F(t):
                        kp.interpolation = interp


def fcurves(idb):
    out = []
    ad = idb.animation_data
    if ad and ad.action:
        for ly in ad.action.layers:
            for st in ly.strips:
                for cb in st.channelbags:
                    out += list(cb.fcurves)
    return out


def interp_all(idb, mode):
    for fc in fcurves(idb):
        for kp in fc.keyframe_points:
            kp.interpolation = mode


def prop(P, **kw):
    t = kw.pop("t", None)
    r = O[f"{P}_Root"]
    for k, v in kw.items():
        r[k] = float(v)
        if t is not None:
            r.keyframe_insert(f'["{k}"]', frame=F(t))
    r.update_tag()


def tree(r):
    return [r, *r.children_recursive]


def show(o, t, on):
    for x in tree(o):
        x.hide_render = x.hide_viewport = not on
        if t is not None:
            x.keyframe_insert("hide_render", frame=F(t))
            x.keyframe_insert("hide_viewport", frame=F(t))


def pop(o, t, s=1., dur=.22):
    """Muncul membal (scale 0 -> 1.15 -> 1)."""
    s = V((s, s, s)) if isinstance(s, (int, float)) else V(s)
    for tt, k in ((t - .02, 0.), (t + dur * .6, 1.18), (t + dur, 1.)):
        key(o, "scale", tt, s * max(k, .0001))


# ---------------------------------------------------------------- tokoh
def cast(**pl):
    """cast(ABEL=((x,y,z), rz), ...) ; tokoh menghadap -Y saat rz=0."""
    append(SERI, [CHR[p] for p in pl])
    for P, (loc, rz) in pl.items():
        r = O[f"{P}_Root"]
        r.location, r.rotation_euler = loc, (0, 0, R(rz))
        if P in RIGGED:
            g = O[f"{P}_Rig"]
            act = g.animation_data.action if g.animation_data else None
            if act:
                upd()
                q = {b.name: (b.location.copy(), b.rotation_quaternion.copy()) for b in g.pose.bones}
                g.animation_data.action = None
                for b in g.pose.bones:
                    b.location, b.rotation_quaternion = q[b.name]
        else:
            BC.set_expression(P, "neutral")
            for o in O:
                if o.get("chr") == P and "fx" in o:
                    o.hide_render = o.hide_viewport = True
        if P == "ABEL":
            show(O["GEHU_Root"], None, False)
        if P == "SUNDEL":
            show(O["HELM_Root"], None, False)
            for n in ("SUND_TasStudded", "SUND_Headphone"):
                O[n].hide_render = O[n].hide_viewport = True
            netral("SUNDEL")
            prop(P, blink=0, hair_reveal=.0)
            for m in {m for n in ("SUND_Eye_L", "SUND_Eye_R") for m in O[n].data.materials}:   # ghost_eyes = putih polos (naskah), bukan hitam
                mx = m.node_tree.nodes["Mix"]
                next(i for i in mx.inputs if i.name == "B" and i.type == "RGBA").default_value = (.93, .95, .97, 1)
        if P == "DEYAN":
            prop(P, blink=.05)
    upd()


def head(P):
    upd()
    if P in RIGGED:
        g = O[f"{P}_Rig"]
        return g.matrix_world @ (g.pose.bones["head"].head * .45 + g.pose.bones["head"].tail * .55)
    return O[f"{P}_Head"].matrix_world @ V(BC.HEAD_C)


def axes(P):
    m = O[f"{P}_Root"].matrix_world.to_3x3()
    return (m @ V((0, -1, 0))).normalized(), (m @ V((1, 0, 0))).normalized()


def clay_pose(P, pose, t=None, **over):
    d = dict(BC.POSES[pose] if isinstance(pose, str) else pose)
    d.update(over)
    for pv in BC.PIVOTS:
        o = O.get(f"{P}_{pv}")
        if o:
            o.rotation_euler = d.get(pv, (0, 0, 0))
            if t is not None:
                o.keyframe_insert("rotation_euler", frame=F(t))
    pel = O[f"{P}_Pelvis"]
    pel.location.z = d.get("Pelvis_z", .72)
    if t is not None:
        pel.keyframe_insert("location", frame=F(t))


def expr(P, e, t=None):
    if not any(o.get("chr") == P and o.get("expr") == e for o in O):
        e = "neutral"
    BC.set_expression(P, e, F(t) if t is not None else None)


def netral(P):
    for b in O[f"{P}_Rig"].pose.bones:
        b.rotation_mode = "QUATERNION"
        b.rotation_quaternion, b.location = (1, 0, 0, 0), (0, 0, 0)
    for s in "LR":
        aim(P, f"upperarm.{s}", ((.35 if s == "L" else -.35), .02, -1))
        aim(P, f"forearm.{s}", ((.12 if s == "L" else -.12), -.12, -1))
        aim(P, f"hand.{s}", ((.05 if s == "L" else -.05), -.1, -1))


def aim(P, bone, d, t=None, twist=0.):
    """Arahkan tulang ke arah d (ruang armature: -Y = depan tokoh, +X = kiri tokoh)."""
    g = O[f"{P}_Rig"]
    b = g.pose.bones[bone]
    b.rotation_mode = "QUATERNION"
    upd()
    m = b.matrix.copy()
    q = m.to_3x3().col[1].normalized().rotation_difference(V(d).normalized())
    rot = q.to_matrix() @ m.to_3x3()
    if twist:
        rot = Matrix.Rotation(R(twist), 3, V(d).normalized()) @ rot
    b.matrix = Matrix.Translation(m.translation) @ rot.to_4x4()
    upd()
    if t is not None:
        b.keyframe_insert("rotation_quaternion", frame=F(t))


def turn(P, bone, x=0, y=0, z=0, t=None):
    """Rotasi tambahan (derajat, sumbu armature) dari pose sekarang."""
    g = O[f"{P}_Rig"]
    b = g.pose.bones[bone]
    upd()
    m = b.matrix.copy()
    rot = Euler((R(x), R(y), R(z))).to_matrix() @ m.to_3x3()
    b.matrix = Matrix.Translation(m.translation) @ rot.to_4x4()
    upd()
    if t is not None:
        b.keyframe_insert("rotation_quaternion", frame=F(t))


def keyrig(P, t):
    for b in O[f"{P}_Rig"].pose.bones:
        b.keyframe_insert("rotation_quaternion", frame=F(t))


def ik(P, s, target, pole=(0, 0, -1), hand=None, t=None):
    """IK dua tulang analitik: pergelangan s ke titik dunia target; siku condong ke pole (ruang armature)."""
    g = O[f"{P}_Rig"]
    upd()
    ub, fb = g.pose.bones[f"upperarm.{s}"], g.pose.bones[f"forearm.{s}"]
    a = ub.head.copy()
    tg = g.matrix_world.inverted() @ V(target)
    l1, l2 = ub.length, fb.length
    d = tg - a
    dist = min(d.length, (l1 + l2) * .999)
    d = d.normalized()
    x = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist)
    h = math.sqrt(max(0, l1 * l1 - x * x))
    p = V(pole)
    p = (p - d * p.dot(d)).normalized()
    elbow = a + d * x + p * h
    aim(P, f"upperarm.{s}", elbow - a, t)
    aim(P, f"forearm.{s}", a + d * dist - elbow, t)
    if hand is not None:
        aim(P, f"hand.{s}", hand, t)


def handw(P, s):
    upd()
    if P in RIGGED:
        g = O[f"{P}_Rig"]
        b = g.pose.bones[f"hand.{s}"]
        return g.matrix_world @ ((b.head + b.tail) / 2)
    return wpos(f"{P}_Hand_{s}")


def reach(P, sd, target, hint=((-60, 0, 0), -60), t=None):
    """IK numerik tokoh clay (dari begadang-subuh)."""
    upd()
    sp = O[f"{P}_Spine"].matrix_world.copy()
    so, eo, ho = (O[f"{P}_{n}_{sd}"].location.copy() for n in ("Shoulder", "Elbow", "Hand"))
    tgt, h = V(target), [*(R(a) for a in hint[0]), R(hint[1])]

    def cost(v):
        m = (sp @ Matrix.Translation(so) @ Euler(v[:3]).to_matrix().to_4x4() @ Matrix.Translation(eo) @ Euler((v[3], 0, 0)).to_matrix().to_4x4())
        return (m @ ho - tgt).length + .004 * sum((a - b) ** 2 for a, b in zip(v, h)) + max(0., v[3]) + max(0., -2.5 - v[3])
    v, c, step = list(h), cost(h), .5
    while step > .002:
        better = False
        for i in range(4):
            for d in (step, -step):
                w = list(v)
                w[i] += d
                cw = cost(w)
                if cw < c - 1e-7:
                    v, c, better = w, cw, True
        if not better:
            step *= .6
    for n, val in ((f"{P}_Shoulder_{sd}", tuple(v[:3])), (f"{P}_Elbow_{sd}", (v[3], 0, 0))):
        O[n].rotation_euler = val
        if t is not None:
            O[n].keyframe_insert("rotation_euler", frame=F(t))
    upd()


def jalan(P, t0, t1, p0, p1, cadence=.5, amp=26):
    """Siklus jalan sederhana: akar bergerak p0->p1, kaki & lengan berayun.
    Jule memakai rok kaku: kakinya TIDAK boleh menekuk (tembus rok), jadi langkahnya kecil + badan naik turun."""
    rok = P == "JULE"
    amp = 7 if rok else amp
    r = O[f"{P}_Root"]
    n = max(2, int((t1 - t0) / (cadence / 2)))
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n
        p = V(p0).lerp(V(p1), i / n) + V((0, 0, .022 * (i % 2) * rok))
        key(r, "location", t, p, interp="LINEAR")
        sg = 1 if i % 2 else -1
        if P in RIGGED:
            for s, k in (("L", 1), ("R", -1)):
                a = R(amp * .8) * sg * k
                aim(P, f"thigh.{s}", (0, -math.sin(a), -math.cos(a)), t)
                b = a - R(14) if a < 0 else a
                aim(P, f"shin.{s}", (0, -math.sin(b), -math.cos(b)), t)
        else:
            for s, k in (("L", 1), ("R", -1)):
                o = O[f"{P}_Leg_{s}"]
                o.rotation_euler.x = R(-amp * sg * k)
                o.keyframe_insert("rotation_euler", frame=F(t))
                o = O[f"{P}_Knee_{s}"]
                o.rotation_euler.x = 0 if rok else R(10 if sg * k > 0 else 24)
                o.keyframe_insert("rotation_euler", frame=F(t))


def napas(P, t0, t1, amp=1.6, period=2.6):
    """Gerak halus supaya tokoh diam tidak beku."""
    n = max(2, int((t1 - t0) / (period / 2)) + 1)
    if P in RIGGED:
        g = O[f"{P}_Rig"].pose.bones["head"]
        q0 = g.rotation_quaternion.copy()
        for i in range(n + 1):
            g.rotation_quaternion = q0 @ Quaternion((1, 0, 0), R(amp * (1 if i % 2 else -1)))
            g.keyframe_insert("rotation_quaternion", frame=F(t0 + (t1 - t0) * i / n))
    else:
        o = O[f"{P}_Head"]
        x0 = o.rotation_euler.x
        for i in range(n + 1):
            o.rotation_euler.x = x0 + R(amp * (1 if i % 2 else -1))
            o.keyframe_insert("rotation_euler", frame=F(t0 + (t1 - t0) * i / n))


# ---------------------------------------------------------------- prop
def props(*names):
    append(ASET / "PROP_DesaAnu.blend", names)
    return [O[n] for n in names]


def dup(root, name):
    mp = {}
    for o in tree(root):
        n = o.copy()
        bpy.context.scene.collection.objects.link(n)
        mp[o] = n
    for o, n in mp.items():
        if o.parent in mp:
            n.parent = mp[o.parent]
            n.matrix_parent_inverse = o.matrix_parent_inverse.copy()
    mp[root].name = name
    return mp[root]


def layar(hp, st, t=None):
    """st: None mati | 'Lowbat' | 'Penuh'."""
    for ch in hp.children:
        for nm in ("Lowbat", "Penuh"):
            if ch.name.startswith(f"HP_{nm}"):
                show(ch, t, st == nm)


def face_to(o, target, up=(0, 0, 1)):
    """Putar objek supaya sisi -Y-nya menghadap target."""
    y = -(V(target) - V(o.location)).normalized()
    x = y.cross(V(up)).normalized()
    z = x.cross(y)
    o.rotation_euler = Matrix((x, y, z)).transposed().to_euler()


def kabel(name, pts, rad=.006, colr=(1, .55, .75), glow=0.):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth = "3D", rad
    sp = cu.splines.new("NURBS")
    sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts):
        p.co = (*q, 1)
    sp.use_endpoint_u, sp.order_u, cu.resolution_u = True, 4, 16
    cu.materials.append(clay(name + "_M", colr, .35, 0, .0, colr, glow))
    o = O.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    return o


def spot_hp(name, loc, tgt, e, spot=34, colr=(1, .95, .84)):
    return light(name, "SPOT", loc, tgt, e, colr, .012, spot, blend=.25)


# ---------------------------------------------------------------- kamera
def cam(keys, dof=None, fstop=2.8, interp="BEZIER"):
    """keys: [(t, loc, target, (u, v), lens[, roll])]. Target jatuh di (u, v) layar."""
    sc = bpy.context.scene
    cd = bpy.data.cameras.new("CAM")
    cd.clip_start, cd.clip_end = .02, 300
    co = O.new("CAM", cd)
    sc.collection.objects.link(co)
    sc.camera = co
    for k in keys:
        t, loc, tgt, uv, lens = k[:5]
        cc.key_composed(co, F(t), V(loc), V(tgt), uv[0], uv[1], lens=lens, roll_deg=k[5] if len(k) > 5 else 0)
    if interp != "BEZIER":
        interp_all(co, interp)
    if dof is not None:
        e = O.new("CAM_Fokus", None)
        sc.collection.objects.link(e)
        e.location = dof
        cd.dof.use_dof, cd.dof.focus_object, cd.dof.aperture_fstop = True, e, fstop
    return co


def getar(o, t0, t1, amp=.006, step=.04):
    b, t, i = V(o.location), t0, 0
    while t < t1:
        key(o, "location", t, b + V((amp * (1 if i % 2 else -1), 0, amp * .6 * (1 if i % 3 else -1))))
        t += step
        i += 1
    key(o, "location", t1, b)


def gundukan(xy):
    """Tanah terangkat di sekeliling kepala: cincin bernoise."""
    vs, fs, n, prof = [], [], 64, ((.12, -.02), (.19, .030), (.24, .036), (.31, .016), (.40, -.015))
    for q, (rad, z) in enumerate(prof):
        for k in range(n):
            a = k / n * math.tau
            w = 1 + .16 * noise.noise(V((math.cos(a) * 2.2, math.sin(a) * 2.2, q * .2)))
            vs.append((xy[0] - .03 + rad * w * math.cos(a), xy[1] + rad * w * math.sin(a), z + .02 * noise.noise(V((math.cos(a) * 5, math.sin(a) * 5, q)))))
    for q in range(len(prof) - 1):
        for k in range(n):
            a, b = q * n + k, q * n + (k + 1) % n
            fs.append((a, a + n, b + n, b))
    return mesh("Gundukan", vs, fs, bpy.data.materials["DA_Tanah"], bpy.context.scene.collection, smooth=True)


def hantu_dalam_tanah(xy, rz=180, z=KUBUR):
    """Sundel tertanam: hanya ubun-ubun, topi, dan melati yang keluar dari jalan (dipakai S01, S05, S22, S23, S26)."""
    r = O["SUNDEL_Root"]
    r.location, r.rotation_euler = (xy[0], xy[1], z), (0, 0, R(rz))
    s = r
    gundukan(xy)
    return s


def simpan(sid):
    out = ROOT / "scenes" / f"shot_{sid}.blend"
    bpy.context.scene.frame_set(bpy.context.scene.frame_start)
    save(out)
