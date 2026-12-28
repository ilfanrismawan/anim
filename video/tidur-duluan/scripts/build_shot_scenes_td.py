"""Shot scenes for tidur-duluan (Blender 5.2+, Eevee, 1080x1920, 60 fps, Clay/Stylized).

One .blend per shot in scenes/. Frame range = absolute frames from postproduction/shot_timing.json.
While that file says "estimasi": true the timing is the storyboard estimate: rebuild after the VO is recorded
and the Whisper timing is written into shot_timing.json (only the frame numbers change, staging stays).

Every scene starts from assets/SET_tidur.blend (kamar + WC + lorong, light presets) and appends
characters_tidur.blend (CHR_*) and props_tidur.blend (PROP_*). S26C appends the brain from
ngaca-peuting/assets/ASSET_neuro.blend. Subtitles and on-screen text are made in CapCut, not here.
Shots with several cuts (S24, S25, S26, S28) use timeline markers bound to cameras (A/B/C).

Usage: blender -b --factory-startup --python-exit-code 1 -P video/tidur-duluan/scripts/build_shot_scenes_td.py [-- S01 S05 ...]
"""
import json
import math
import random
import sys

import bpy
from mathutils import Euler, Matrix, Vector

sys.path.insert(0, __import__("os").path.dirname(__file__))
import td_common as T  # noqa: E402
import build_characters_td as TD  # noqa: E402  (registers extra poses + doodle helpers)
import build_set_td as ST  # noqa: E402

C, BC = T.C, T.BC
R = math.radians
ROOT = T.ROOT
SCENES = ROOT / "scenes"
SCENES.mkdir(exist_ok=True)
TIMING = json.loads((ROOT / "postproduction" / "shot_timing.json").read_text(encoding="utf-8"))
SHOTS = {s["shot"]: s for s in TIMING["shots"]}
NEURO = r"D:\Anim\video\ngaca-peuting\assets\ASSET_neuro.blend"

KX = dict(ST.KASUR)              # mattress centre x per character
HEAD_Y = 0.70                    # head centre y when lying on the pillow
LIE_Z = 0.31                     # root z when lying (head rests on the pillow, back on the mattress)
SIT_Z = ST.KASUR_TOP             # root z when sitting on a mattress
MIRROR = Vector((8.0, 1.96, 1.48))
CAM_S20 = ((8.40, 0.42, 1.66), (7.88, 1.96, 1.42))   # S20 and S29 share this angle

BC.POSES.update({
    "pede": {"Spine": (R(-4), 0, 0), "Head": (R(-8), 0, 0), "Shoulder_L": (R(8), 0, R(30)), "Elbow_L": (R(-95), 0, R(-70)),
             "Shoulder_R": (R(8), 0, R(-30)), "Elbow_R": (R(-95), 0, R(70))},
    "whisper_r": {"Spine": (R(8), R(-12), 0), "Head": (0, 0, R(-18)), "Shoulder_R": (R(-60), 0, R(-25)), "Elbow_R": (R(-100), 0, R(15))},
    "tepuk_dada": {"Spine": (R(-6), 0, 0), "Head": (R(-10), 0, 0), "Shoulder_R": (R(-55), 0, R(28)), "Elbow_R": (R(-105), 0, R(45)),
                   "Shoulder_L": (R(8), 0, R(30)), "Elbow_L": (R(-95), 0, R(-70))},
    "minum_galon": {"Head": (R(-28), 0, 0), "Spine": (R(-8), 0, 0), "Shoulder_L": (R(-150), 0, R(-12)), "Elbow_L": (R(-35), 0, 0),
                    "Shoulder_R": (R(-150), 0, R(12)), "Elbow_R": (R(-35), 0, 0)},
    "kepit_helm": {"Shoulder_L": (R(-10), 0, R(38)), "Elbow_L": (R(-60), 0, R(-30)), "Shoulder_R": (R(-70), 0, R(-20)),
                   "Elbow_R": (R(-60), 0, 0), "Head": (R(-6), 0, 0)},
    "jalan_A": {"Leg_L": (R(-22), 0, 0), "Knee_L": (R(18), 0, 0), "Leg_R": (R(18), 0, 0), "Knee_R": (R(10), 0, 0),
                "Shoulder_L": (R(14), 0, R(4)), "Shoulder_R": (R(-14), 0, R(-4)), "Head": (R(10), 0, 0)},
    "lambai": {"Shoulder_R": (R(-165), 0, R(-10)), "Elbow_R": (R(-20), 0, R(10)), "Shoulder_L": (R(-40), 0, R(20)),
               "Elbow_L": (R(-80), 0, R(-40)), "Spine": (R(6), 0, 0)},
})


def mix(*names, **over):
    d = {}
    for n in names:
        d.update(BC.POSES[n] if isinstance(n, str) else n)
    d.update(over)
    return d


SIT = mix("sit_floor")
SIT_HUG = mix("sit_floor", "hug_pillow", Leg_L=(R(-88), 0, R(4)))
LIE = {"Head": (R(-12), 0, 0), "Shoulder_L": (0, 0, R(8)), "Shoulder_R": (0, 0, R(-8))}


# ---------------------------------------------------------------- timing
class Shot:
    def __init__(self, sid):
        s = SHOTS[sid]
        self.sid, self.f0, self.f1 = sid, s["start_frame"], s["end_frame"]
        self.dur = self.f1 - self.f0
        self.cuts = list(s.get("cuts", []))      # extra camera changes inside the shot (A|B|C)

    def F(self, p):
        return int(round(self.f0 + p * self.dur))


# ---------------------------------------------------------------- scene basics
def new_scene(sh, preset="malam"):
    bpy.ops.wm.open_mainfile(filepath=str(T.ASSETS_DIR / "SET_tidur.blend"))
    C._MAT_CACHE.clear()
    sc = bpy.context.scene
    sc.name = f"shot_{sh.sid}"
    sc.frame_start, sc.frame_end, sc.frame_current = sh.f0, sh.f1, sh.f0
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
    sc.render.fps, sc.render.fps_base = 60, 1.0
    sc.eevee.taa_render_samples = 32
    sc.eevee.use_raytracing = True
    sc.render.use_motion_blur = True
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Punchy"
    except TypeError:
        pass
    sc["shot"] = sh.sid
    sc["timing_estimasi"] = bool(TIMING.get("estimasi"))
    ST.apply_light_preset(preset)
    return sc


def append_objects(blend, keep_top, colname):
    """Append every object of `blend` whose top parent is in keep_top into a new collection."""
    col = bpy.data.collections.get(colname) or bpy.data.collections.new(colname)
    if colname not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(col)
    with bpy.data.libraries.load(str(blend), link=False) as (src, dst):
        dst.objects = list(src.objects)
    for ob in dst.objects:
        if ob is None:
            continue
        top = ob
        while top.parent is not None:
            top = top.parent
        if top.name.split(".")[0] in keep_top:
            col.objects.link(ob)
        else:
            bpy.data.objects.remove(ob)
    return col


def cast(placement):
    """placement: {P: (x, y, z, rot_z_deg)}; characters face -Y at rot 0."""
    cols = [f"CHR_{P.lower()}" for P in placement]
    with bpy.data.libraries.load(str(T.ASSETS_DIR / "characters_tidur.blend"), link=False) as (src, dst):
        dst.collections = [c for c in cols if c in src.collections]
    for c in dst.collections:
        bpy.context.scene.collection.children.link(c)
    for P, (x, y, z, rz) in placement.items():
        r = bpy.data.objects[f"{P}_Root"]
        r.location, r.rotation_euler = (x, y, z), (0, 0, R(rz))
        expr(P, "neutral")
        if P in TD.DOODLES:
            TD.set_doodles(P, [])
    return {P: bpy.data.objects[f"{P}_Root"] for P in placement}


def props(*names):
    """Existing scene copies of the lamp/snack stay; other props are appended. Returns {name: root}."""
    want = [n for n in names if n not in bpy.data.objects]
    if want:
        append_objects(T.ASSETS_DIR / "props_tidur.blend", set(want), "PROPS_shot")
    out = {}
    for n in names:
        ob = bpy.data.objects[n]
        for ch in ob.children_recursive:
            if ch.get("hide_default"):
                ch.hide_render = ch.hide_viewport = True
        out[n] = ob
    return out


def vis(ob, on):
    for o in [ob, *ob.children_recursive]:
        o.hide_render = o.hide_viewport = not on


# ---------------------------------------------------------------- keys
def key(obj, path, f, value=None, index=-1):
    if value is not None:
        setattr(obj, path, value)
    obj.keyframe_insert(path, frame=f, index=index)


def keyp(obj, prop, f, value):
    obj[prop] = value
    obj.keyframe_insert(f'["{prop}"]', frame=f)


def fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    if hasattr(act, "fcurves") and len(act.fcurves):
        return list(act.fcurves)
    out = []
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for cb in strip.channelbags:
                out.extend(cb.fcurves)
    return out


def interp(idb, mode="CONSTANT", frames=None):
    for fc in fcurves(idb):
        for kp in fc.keyframe_points:
            if frames is None or int(round(kp.co.x)) in frames:
                kp.interpolation = mode


def scale_pop(ob, f_in, f_full, s=1.0):
    ob.scale = (0.0001,) * 3
    ob.keyframe_insert("scale", frame=f_in)
    ob.scale = (s,) * 3
    ob.keyframe_insert("scale", frame=f_full)


# ---------------------------------------------------------------- characters
def pose(P, p, f=None):
    d = BC.POSES[p] if isinstance(p, str) else p
    for pv in BC.PIVOTS:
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


def expr(P, e, f=None):
    if not any(o.get("chr") == P and o.get("expr") == e for o in bpy.data.objects):
        print(f"[warn] {P} has no expression {e}, using neutral", flush=True)
        e = "neutral"
    BC.set_expression(P, e, f)


def doodle(P, names="all", f=None):
    TD.set_doodles(P, TD.DOODLES[P] if names == "all" else names, f)


def scale_of(P):
    return bpy.data.objects[f"{P}_Root"].scale.z


def lie(P, x=None, head_y=HEAD_Y, f=None):
    """Face-up on a mattress, head on the pillow (+Y)."""
    r = bpy.data.objects[f"{P}_Root"]
    s = scale_of(P)
    r.location = (KX[P] if x is None else x, head_y - 1.43 * s, LIE_Z)
    r.rotation_euler = (R(-90), 0, 0)
    pose(P, LIE, f)
    if f is not None:
        key(r, "location", f)
        key(r, "rotation_euler", f)


def sit(P, x=None, y=-0.05, rz=0.0, p=SIT, f=None):
    r = bpy.data.objects[f"{P}_Root"]
    r.location = (KX[P] if x is None else x, y, SIT_Z)
    r.rotation_euler = (0, 0, R(rz))
    pose(P, p, f)
    if f is not None:
        key(r, "location", f)
        key(r, "rotation_euler", f)


def sit_from_lie_y(P, head_y=HEAD_Y):
    """y of the sitting root that keeps the pelvis where it was while lying (smooth sit-up / lie-down)."""
    return head_y - 1.43 * scale_of(P) + 0.72 * scale_of(P)


def breathe(P, f0, f1, amp=0.035, period=110):
    """Chest rises and falls so a sleeper reads as asleep, not dead."""
    t = bpy.data.objects[f"{P}_Torso"]
    base = t.scale.copy()
    k = 0
    for f in range(f0, f1 + period // 2, period // 2):
        t.scale = (base.x, base.y * (1 + amp * (k % 2)), base.z)
        t.keyframe_insert("scale", frame=f)
        k += 1


def head_c(P):
    bpy.context.view_layer.update()
    return bpy.data.objects[f"{P}_Head"].matrix_world @ Vector(BC.HEAD_C)


def head_point(P, local):
    """World point in head space (local offset from the head centre; face = -Y, up = +Z)."""
    bpy.context.view_layer.update()
    return bpy.data.objects[f"{P}_Head"].matrix_world @ (Vector(BC.HEAD_C) + Vector(local))


def helm_on(P, visor=0.0, f=None):
    helm = props("PROP_Helm")["PROP_Helm"]
    helm.parent = bpy.data.objects[f"{P}_Head"]
    helm.matrix_parent_inverse = Matrix.Identity(4)
    helm.location, helm.rotation_euler, helm.scale = (0, 0, 0), (0, 0, 0), (1, 1, 1)
    hp = bpy.data.objects[f"{P}_Head"]
    for o in hp.children_recursive:
        if any(k in o.name for k in ("Hair", "Quiff", "Spike", "Sideburn")) and "expr" not in o and "fx" not in o:
            o.hide_render = o.hide_viewport = True
    helm["visor"] = visor
    if f is not None:
        keyp(helm, "visor", f, visor)
    return helm


def reach(P, sd, target, hint=None):
    """Two-joint IK (shoulder XYZ + elbow X) so Hand_<sd> lands on `target`. Returns pose entries."""
    bpy.context.view_layer.update()
    sp = bpy.data.objects[f"{P}_Spine"].matrix_world.copy()
    so = bpy.data.objects[f"{P}_Shoulder_{sd}"].location.copy()
    eo = bpy.data.objects[f"{P}_Elbow_{sd}"].location.copy()
    ho = bpy.data.objects[f"{P}_Hand_{sd}"].location.copy()
    tgt = Vector(target)
    if hint is None:
        hint = (tuple(bpy.data.objects[f"{P}_Shoulder_{sd}"].rotation_euler), tuple(bpy.data.objects[f"{P}_Elbow_{sd}"].rotation_euler))
    h = [*hint[0], hint[1][0]]

    def dist(v):
        m = (sp @ Matrix.Translation(so) @ Euler(v[:3]).to_matrix().to_4x4() @ Matrix.Translation(eo)
             @ Euler((v[3], 0, 0)).to_matrix().to_4x4())
        return (m @ ho - tgt).length

    def cost(v):
        return dist(v) + 0.004 * sum((a - b) ** 2 for a, b in zip(v, h)) + max(0.0, v[3]) + max(0.0, -2.5 - v[3])
    v, c, step = list(h), cost(h), 0.5
    while step > 0.002:
        better = False
        for i in range(4):
            for d in (step, -step):
                w = list(v)
                w[i] += d
                cw = cost(w)
                if cw < c - 1e-7:
                    v, c, better = w, cw, True
        if not better:
            step *= 0.6
    print(f"[reach] {P} {sd} miss {dist(v) * 100:.1f} cm", flush=True)
    return {f"Shoulder_{sd}": tuple(v[:3]), f"Elbow_{sd}": (v[3], 0, 0)}


def apply_arm(P, d, f=None):
    for k, v in d.items():
        ob = bpy.data.objects[f"{P}_{k}"]
        ob.rotation_euler = v
        if f is not None:
            ob.keyframe_insert("rotation_euler", frame=f)


def point_obj(ob, pos, axis_dir, up=(0, 0, 1)):
    """Place ob so its local +Z points along axis_dir at pos."""
    z = Vector(axis_dir).normalized()
    x = Vector(up).cross(z)
    if x.length < 1e-4:
        x = Vector((1, 0, 0))
    x.normalize()
    y = z.cross(x)
    ob.matrix_world = Matrix.Translation(Vector(pos)) @ Matrix((x, y, z)).transposed().to_4x4()


def parent_keep(ob, parent):
    bpy.context.view_layer.update()
    mw = ob.matrix_world.copy()
    ob.parent = parent
    ob.matrix_world = mw


def marker_to(P, sd, tip, from_dir, f_list=None, tutup=0.0):
    """Spidol in P's hand, tip at `tip`, body along from_dir (unit vector tip -> hand). Hand follows by IK.
    f_list: [(frame, tip)] keys the reach over time (spidol is parented to the hand)."""
    sp = props("PROP_Spidol")["PROP_Spidol"]
    sp["tutup"] = tutup
    d = Vector(from_dir).normalized()
    keys = f_list or [(None, tip)]
    first = None
    for f, tp in keys:
        tp = Vector(tp)
        arm = reach(P, sd, tp + d * 0.115)
        apply_arm(P, arm, f)
        if first is None:
            first = tp
            bpy.context.view_layer.update()
            point_obj(sp, tp + d * 0.155, -d)
            parent_keep(sp, bpy.data.objects[f"{P}_Hand_{sd}"])
    return sp


# ---------------------------------------------------------------- camera
def look_at(obj, target, roll=0.0):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    if roll:
        obj.rotation_euler.rotate_axis("Z", R(roll))


def camera(name="CAM_Shot", lens=35, loc=None, target=None):
    cd = bpy.data.cameras.new(name)
    cd.lens, cd.clip_start = lens, 0.01
    cam = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    if loc is not None:
        cam.location = loc
        look_at(cam, target)
    return cam


def cam_key(cam, f, loc, target, lens=None, roll=0.0):
    prev = cam.rotation_euler.copy() if cam.animation_data else None
    cam.location = loc
    look_at(cam, target, roll)
    if prev is not None:
        e = cam.rotation_euler.copy()
        e.make_compatible(prev)
        cam.rotation_euler = e
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)
    if lens is not None:
        cam.data.lens = lens
        cam.data.keyframe_insert("lens", frame=f)


def cut_cams(cams):
    sc = bpy.context.scene
    for f, cam in cams:
        sc.timeline_markers.new(f"cut_{f}", frame=f).camera = cam
    sc.camera = cams[0][1]


def dof(cam, target=None, dist=None, fstop=2.2):
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = fstop
    if target is not None:
        cam.data.dof.focus_object = target
    if dist is not None:
        cam.data.dof.focus_distance = dist


def focus_empty(name, loc):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    e.location = loc
    return e


def handheld(cam, f0, f1, amp=0.004, rot=0.25, seed=1, step=14):
    rng = random.Random(seed)
    for fc in fcurves(cam):
        if fc.data_path in ("location", "rotation_euler"):
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"
    bpy.context.scene.frame_set(f0)
    for f in range(f0, f1 + 1, step):
        bpy.context.scene.frame_set(f)
        l, r = cam.location.copy(), cam.rotation_euler.copy()
        cam.location = l + Vector([rng.uniform(-amp, amp) for _ in range(3)])
        cam.rotation_euler = (r.x + R(rng.uniform(-rot, rot)), r.y, r.z + R(rng.uniform(-rot, rot)))
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)


def black_card(cam, f_on, f_full=None):
    """Black plane in front of the lens that scales in (no hide_render keys)."""
    m = C.make_clay_mat("TD_Black", (0, 0, 0), 1.0, 0.0, 0.0)
    p = C.plane("CAM_BlackCard", (0, 0, -0.03), (0.2, 0.2), m, bpy.context.scene.collection)
    p.parent = cam
    p.location, p.rotation_euler = (0, 0, -0.03), (0, 0, 0)
    scale_pop(p, f_on, f_full or f_on + 1)
    return p


def overlay_plane(cam, name, color, alpha, dist=0.04, size=0.2):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = 1.0
    b.inputs["Alpha"].default_value = alpha
    m.surface_render_method = "BLENDED"
    p = C.plane(name, (0, 0, -dist), (size, size), m, bpy.context.scene.collection)
    p.parent = cam
    p.location, p.rotation_euler = (0, 0, -dist), (0, 0, 0)
    return p, b.inputs["Alpha"]


def hp_glow(pos, energy=2.5, color=(0.70, 0.80, 1.0)):
    ld = bpy.data.lights.new("LGT_HP_Glow", "POINT")
    ld.energy, ld.color, ld.shadow_soft_size = energy, color, 0.08
    ob = bpy.data.objects.new("LGT_HP_Glow", ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = pos
    return ob


def area(name, loc, target, energy, color=(1, 1, 1), size=1.0):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy, ld.color, ld.size = energy, color, size
    ob = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    look_at(ob, target)
    return ob


def hp_on_mattress(P, side=1):
    """Phone lying screen-up next to the sleeper's head, with its cold glow."""
    hp = props("PROP_HP")["PROP_HP"]
    hc = head_c(P)
    hp.location = (hc.x + 0.24 * side, hc.y - 0.05, ST.KASUR_TOP + 0.01)
    hp.rotation_euler = (R(-90), 0, R(-15 * side))
    hp_glow((hc.x + 0.20 * side, hc.y - 0.20, ST.KASUR_TOP + 0.40), 1.6)
    return hp


def clock_at(hh, mm, f=None):
    for nm, ang in (("Hour", (hh % 12 + mm / 60) * 30), ("Minute", mm * 6), ("Second", 0)):
        pv = bpy.data.objects[f"CLOCK_{nm}_Pivot"]
        pv.rotation_euler = (0, 0, R(-ang))
        if f is not None:
            pv.keyframe_insert("rotation_euler", frame=f)


def light_energy(name, f, value):
    li = bpy.data.objects[name].data
    li.energy = value
    li.keyframe_insert("energy", frame=f)


# ---------------------------------------------------------------- polish (lipsync, life, exposure)
WORDS = json.loads((T.ROOT / "postproduction" / "vo_alignment" / "whisper_words_raw.json").read_text(encoding="utf-8"))
# (character, whisper segment, first word, last word or None): quoted lines spoken on screen
DIALOG = [("JULE", 3, 0, None), ("JULE", 4, 0, 2), ("ABEL", 20, 0, None), ("ABEL", 22, 0, None),
          ("ASEP", 25, 0, None), ("MANEH", 33, 0, None), ("ASEP", 70, 0, None), ("MANEH", 73, 0, None), ("ABEL", 73, 0, None)]
# night shots that read too dark in preview (mean luma < 40); S12 (inside helmet) and S18 ("gelap!") stay dark
EXPOSURE = {"S22B": 1.3, "S16": 0.9, "S17": 0.8, "S24": 0.6, "S31": 0.5, "S02": 0.5, "S07": 0.4, "S27": 0.4,
            "S14": 0.25, "S15": 0.25}


def t2f(t):
    return int(round(t * 60)) + 1


def visible_mouth(P, f):
    bpy.context.scene.frame_set(f)
    for ob in bpy.data.objects:
        if ob.get("chr") == P and "_Mouth" in ob.name and ob.get("expr") is not None and not ob.hide_render \
                and "Line" not in ob.name and "Puff" not in ob.name:
            return ob
    return None


def lipsync(P, seg, w0, w1, sh):
    words = WORDS[seg]["words"][w0:(None if w1 is None else w1 + 1)]
    fa, fb = t2f(words[0]["s"]), t2f(words[-1]["e"])
    if fb < sh.f0 or fa > sh.f1 or f"{P}_Root" not in bpy.data.objects:
        return
    closed = visible_mouth(P, max(fa, sh.f0))
    opened = bpy.data.objects.get(f"{P}_Mouth_Kaget")
    if closed is None or opened is None:
        return
    ce = closed.get("expr") if closed != opened else "neutral"     # shouting in 'kaget': flap open ↔ neutral
    group = [o for o in bpy.data.objects if o.get("chr") == P and "_Mouth" in o.name and o.get("expr") == ce]
    def state(f, is_open):
        for ob, hide in [(opened, not is_open)] + [(c, is_open) for c in group]:
            ob.hide_render = ob.hide_viewport = hide
            ob.keyframe_insert("hide_render", frame=f)
            ob.keyframe_insert("hide_viewport", frame=f)
    for w in words:
        f, e = t2f(w["s"]), t2f(w["e"])
        k = 0
        while f < e:
            state(f, k % 2 == 0)
            f += 6 if k % 2 == 0 else 5
            k += 1
        state(e, False)
    print(f"[lip] {sh.sid} {P} seg{seg} {fa}-{fb}", flush=True)


def alive(sh):
    """Small noise on Head/Spine of every awake character so held poses don't freeze."""
    for i, P in enumerate(("MANEH", "ABEL", "ASEP", "JULE")):
        if f"{P}_Head" not in bpy.data.objects:
            continue
        m = visible_mouth(P, sh.f0)
        if m is not None and m.get("expr") == "tidur":
            continue
        for pv, amp in (("Head", 0.05), ("Spine", 0.025)):
            ob = bpy.data.objects.get(f"{P}_{pv}")
            if ob is None:
                continue
            if not fcurves(ob):
                ob.keyframe_insert("rotation_euler", frame=sh.f0)
            for fc in fcurves(ob):
                if fc.data_path == "rotation_euler" and fc.array_index in (0, 2) and not fc.modifiers:
                    md = fc.modifiers.new("NOISE")
                    md.strength, md.scale, md.phase = amp, 70, 13.0 * i + 5.0 * fc.array_index
            
    
def polish(sh):
    for P, seg, w0, w1 in DIALOG:
        lipsync(P, seg, w0, w1, sh)
    alive(sh)
    bpy.context.scene.view_settings.exposure = EXPOSURE.get(sh.sid, 0.0)


def save(sh):
    p = SCENES / f"shot_{sh.sid}.blend"
    polish(sh)
    bpy.context.scene.frame_set(sh.f0)
    try:
        bpy.ops.file.pack_all()
    except RuntimeError as e:
        print("[pack]", e)
    bpy.ops.wm.save_as_mainfile(filepath=str(p), compress=True)
    b1 = p.with_suffix(".blend1")
    if b1.exists():
        b1.unlink()
    print(f"[shot] saved {p.name} {sh.f0}-{sh.f1}", flush=True)


# ---------------------------------------------------------------- recurring setups
def three_on_mattresses(abel="lie", maneh="sit", asep="sit", sh=None):
    cast({"MANEH": (0, 0, 0, 0), "ABEL": (0, 0, 0, 0), "ASEP": (0, 0, 0, 0)})
    for P, how in (("MANEH", maneh), ("ABEL", abel), ("ASEP", asep)):
        if how == "lie":
            lie(P)
            expr(P, "tidur")
            if sh is not None:
                breathe(P, sh.f0, sh.f1)
        elif how == "sit":
            sit(P)


def sleeper_close(sh, P, doodles=(), lens=(30, 40)):
    """S01/S06/S32: close-up of a sleeper's face lit by the phone, camera from the foot side."""
    hc = head_c(P)
    cam = camera("CAM_Shot", lens[0])
    tgt = hc + Vector((0.0, -0.08, 0.10))
    cam_key(cam, sh.f0, hc + Vector((0.30, -0.70, 1.00)), tgt, lens[0])
    cam_key(cam, sh.f1, hc + Vector((0.26, -0.62, 0.90)), tgt, lens[1])
    dof(cam, dist=1.15, fstop=2.8)
    hp_on_mattress(P, side=1)
    return cam


# ================================================================= shots
def S01(sh):
    new_scene(sh, "malam")
    three_on_mattresses(abel="lie", maneh="sit", asep="sit", sh=sh)
    sit("MANEH", y=0.55, rz=35, p=SIT_HUG)
    expr("MANEH", "kaget")
    bant = props("PROP_Bantal")["PROP_Bantal"]
    bpy.context.view_layer.update()
    bant.parent = bpy.data.objects["MANEH_Spine"]
    bant.matrix_parent_inverse = Matrix.Identity(4)
    bant.location, bant.rotation_euler = (0, -0.20, 0.18), (R(80), 0, 0)
    sit("ASEP", x=0.05, y=1.05, rz=-20, p=mix("sit_floor", "hold_marker"))
    expr("ASEP", "ketawa")
    cheek = head_point("ABEL", (-0.05, -0.17, -0.04))
    d = Vector((0.75, 0.25, 0.62))
    marker_to("ASEP", "R", cheek, d, [(sh.f0, cheek + Vector((0, 0, 0.02)) + d.normalized() * 0.02),
                                       (sh.F(0.7), cheek + Vector((0, 0, 0.012))), (sh.f1, cheek + Vector((0, 0, 0.008)))])
    sleeper_close(sh, "ABEL", lens=(30, 40))
    save(sh)


def S02(sh):
    new_scene(sh, "malam")
    three_on_mattresses(abel="lie", sh=sh)
    sit("MANEH", y=-0.2, p=mix("sit_floor", Shoulder_R=(R(-95), 0, R(-10)), Elbow_R=(R(-115), 0, R(-25))))
    sit("ASEP", y=-0.2, p=mix("sit_floor", Shoulder_L=(R(-95), 0, R(10)), Elbow_L=(R(-115), 0, R(25))))
    expr("MANEH", "ketawa")
    expr("ASEP", "ketawa")
    hp_on_mattress("ABEL", side=-1)
    cam = camera("CAM_Shot", 16)
    cam_key(cam, sh.f0, (-0.5, -0.05, 2.65), (-0.5, -0.04, 0.0), 16)
    cam_key(cam, sh.f1, (-0.5, 0.05, 2.45), (-0.5, 0.06, 0.0), 17)
    save(sh)


def S03(sh):
    new_scene(sh, "malam")
    three_on_mattresses(abel="lie", sh=sh)
    clock_at(21, 0)
    sit("ASEP", y=-0.3, p=mix("sit_floor", "hold_marker", Spine=(R(18), 0, 0), Head=(R(16), 0, 0)))
    expr("ASEP", "ketawa")
    bpy.context.view_layer.update()
    tip = head_c("ASEP") + Vector((-0.10, -0.30, -0.30))
    sp = marker_to("ASEP", "R", tip, (0.2, 0.3, -0.9), tutup=1.0)
    keyp(sp, "tutup", sh.F(0.70), 1.0)
    keyp(sp, "tutup", sh.F(0.85), 0.0)
    cam = camera("CAM_Shot", 40)
    pos = (-0.1, -2.45, 1.30)
    cam_key(cam, sh.f0, pos, bpy.data.objects["ANCHOR_Clock"].location, 46)
    cam_key(cam, sh.F(0.30), pos, bpy.data.objects["ANCHOR_Clock"].location, 46)
    cam_key(cam, sh.F(0.62), pos, tip + Vector((0.05, 0, 0.12)), 38)
    cam_key(cam, sh.f1, (0.05, -2.0, 1.15), tip + Vector((0.05, 0, 0.12)), 42)
    save(sh)


def jule_room(origin=Vector((30.0, 0.0, 0.0))):
    col = bpy.data.collections.new("SET_jule")
    bpy.context.scene.collection.children.link(col)
    wall = C.make_surface_mat("TD_JuleWall", (0.62, 0.52, 0.66), 0.85, "plaster")
    C.box("JULE_Wall", origin + Vector((0, 0.7, 1.4)), (3, 0.1, 2.8), wall, col, None)
    C.box("JULE_Floor", origin + Vector((0, 0, -0.02)), (3, 3, 0.04), C.make_surface_mat("TD_JuleFloor", (0.5, 0.4, 0.3), 0.7, "wood"), col, None)
    C.box("JULE_Poster", origin + Vector((-0.45, 0.64, 1.55)), (0.35, 0.02, 0.48), C.make_clay_mat("TD_JulePoster", (0.95, 0.75, 0.4), 0.7, 0, 0), col, None)
    area("LGT_Jule_Key", origin + Vector((0.6, -1.2, 1.8)), origin + Vector((0, 0, 1.3)), 120, (0.75, 0.82, 1.0), 0.6)
    area("LGT_Jule_Rim", origin + Vector((-0.8, 0.5, 2.0)), origin + Vector((0, 0, 1.3)), 80, (1.0, 0.6, 0.85), 0.8)


def phone_bezel(cam, lens):
    """Black phone frame + end-call button in front of the camera: the shot reads as 'looking at the HP'."""
    d = 0.1
    h = d * 36 / lens
    w = h * 9 / 16
    m = C.make_clay_mat("TD_Bezel", (0.02, 0.02, 0.025), 0.4, 0, 0)
    red = C.make_clay_mat("TD_EndCall", (0.85, 0.12, 0.10), 0.4, 0, 0)
    t = 0.12
    for nm, x, y, sx, sy in (("T", 0, h / 2 * (1 - t / 2), w, h * t / 2), ("B", 0, -h / 2 * (1 - t / 2), w, h * t / 2),
                             ("L", -w / 2 * (1 - t / 2), 0, w * t / 2, h), ("R", w / 2 * (1 - t / 2), 0, w * t / 2, h)):
        p = C.plane(f"CAM_Bezel_{nm}", (0, 0, 0), (sx, sy), m, bpy.context.scene.collection)
        p.parent, p.location, p.rotation_euler = cam, (x, y, -d), (0, 0, 0)
    b = C.cylinder("CAM_EndCall", (0, 0, 0), (R(90), 0, 0), w * 0.09, 0.0005, red, None, bpy.context.scene.collection)
    b.parent, b.location, b.rotation_euler = cam, (0, -h * 0.33, -d + 0.001), (R(90), 0, 0)
    pip = C.plane("CAM_SelfView", (0, 0, 0), (w * 0.24, h * 0.2), C.make_clay_mat("TD_SelfView", (0.08, 0.08, 0.12), 0.8, 0, 0),
                  bpy.context.scene.collection)
    pip.parent, pip.location, pip.rotation_euler = cam, (w * 0.3, h * 0.3, -d + 0.001), (0, 0, 0)


def S04(sh):
    new_scene(sh, "malam")
    o = Vector((30.0, 0.0, 0.0))
    jule_room(o)
    cast({"JULE": (o.x, o.y, 0, 0)})
    expr("JULE", "kaget")
    base = mix("lambai")
    for i, f in enumerate(range(sh.f0, sh.f1 + 1, 14)):
        pose("JULE", mix(base, Elbow_R=(R(-20), 0, R(10 + (35 if i % 2 else -15)))), f)
    hc = head_c("JULE")
    cam = camera("CAM_Shot", 30)
    cam_key(cam, sh.f0, hc + Vector((0.06, -0.95, -0.05)), hc + Vector((0, 0, -0.12)), 30)
    cam_key(cam, sh.f1, hc + Vector((0.03, -0.85, -0.05)), hc + Vector((0, 0, -0.12)), 30)
    handheld(cam, sh.f0, sh.f1, 0.006, 0.6, seed=4, step=10)
    phone_bezel(cam, 30)
    save(sh)


def S05(sh):
    new_scene(sh, "malam")
    three_on_mattresses(abel="lie", sh=sh)
    sit("MANEH", y=-0.4, p=SIT_HUG)
    expr("MANEH", "kaget")
    sit("ASEP", y=-0.4)
    aw = props("PROP_Arwah")["PROP_Arwah"]
    vis(bpy.data.objects["PROP_PetaTerbalik"], False)
    aw["pudar"] = 0.35
    aw.location = (-0.5, 0.35, 0.18)
    for i, f in enumerate(range(sh.f0, sh.f1 + 1, 50)):
        aw.rotation_euler = (0, 0, R([35, -35][i % 2]))
        aw.keyframe_insert("rotation_euler", frame=f)
        aw.location.z = 0.18 + 0.04 * (i % 2)
        aw.keyframe_insert("location", frame=f)
    cam = camera("CAM_Shot", 26)
    cam_key(cam, sh.f0, (0.85, -2.3, 1.35), (-0.5, 0.25, 0.55), 26)
    cam_key(cam, sh.f1, (0.7, -2.0, 1.3), (-0.5, 0.25, 0.55), 28)
    save(sh)


def S06(sh):
    new_scene(sh, "malam")
    three_on_mattresses(abel="lie", sh=sh)
    doodle("ABEL", ["coret_kumis"])
    hc = head_c("ABEL")
    cam = camera("CAM_Shot", 50)
    cam_key(cam, sh.f0, hc + Vector((0.20, -0.45, 0.80)), hc + Vector((0, -0.10, 0.12)), 50)
    cam_key(cam, sh.f1, hc + Vector((0.19, -0.43, 0.77)), hc + Vector((0, -0.10, 0.12)), 54)
    hp_on_mattress("ABEL", side=1)
    save(sh)


def S07(sh):
    new_scene(sh, "malam")
    three_on_mattresses(abel="lie", sh=sh)
    sit("MANEH", y=0.0, p=SIT_HUG)
    expr("MANEH", "kaget")
    bant = props("PROP_Bantal")["PROP_Bantal"]
    bant.parent = bpy.data.objects["MANEH_Spine"]
    bant.matrix_parent_inverse = Matrix.Identity(4)
    bant.location, bant.rotation_euler = (0, -0.20, 0.18), (R(80), 0, 0)
    hc = head_c("MANEH")
    cam = camera("CAM_Shot", 22)
    pos = hc + Vector((0.35, -1.6, 0.05))
    cam_key(cam, sh.f0, pos, hc + Vector((0, 0, -0.25)), 22)
    cam_key(cam, sh.f0 + 9, pos, hc + Vector((0, 0, -0.02)), 62)
    cam_key(cam, sh.f1, pos + Vector((-0.02, 0.06, 0)), hc + Vector((0, 0, -0.02)), 66)
    save(sh)


def S08(sh):
    new_scene(sh, "lampu_kamar")
    cast({"MANEH": (-0.9, -1.55, 0, 0)})
    expr("MANEH", "kaget")
    pose("MANEH", "minum_galon")
    g = props("PROP_Galon_A", "PROP_Galon_B")
    ga, gb = g["PROP_Galon_A"], g["PROP_Galon_B"]
    s = 2.0
    mouth = head_point("MANEH", (0, -0.20, -0.08))
    up = Vector((0, 0.45, 0.89)).normalized()
    point_obj(ga, mouth + up * (0.50 * s + 0.02), -up)
    ga.scale = (s, s, s)
    keyp(ga, "isi", sh.f0, 0.85)
    keyp(ga, "isi", sh.f1, 0.15)
    torso = bpy.data.objects["MANEH_Torso"]
    b0 = torso.scale.copy()
    key(torso, "scale", sh.f0, b0)
    key(torso, "scale", sh.f1, Vector((b0.x * 1.12, b0.y * 1.35, b0.z * 1.03)))
    gb.scale = (s * 0.8,) * 3
    roll = bpy.data.objects.new("GalonB_Roll", None)
    bpy.context.scene.collection.objects.link(roll)
    gb.location = (0, 0, 0.14 * s * 0.8)
    gb.parent = roll
    key(roll, "location", sh.f0, Vector((-0.3, -1.05, 0)))
    key(roll, "location", sh.f1, Vector((0.9, -1.25, 0)))
    key(roll, "rotation_euler", sh.f0, Euler((0, 0, R(90))))
    key(roll, "rotation_euler", sh.f1, Euler((R(330), 0, R(90))))
    cam = camera("CAM_Shot", 26)
    cam_key(cam, sh.f0, (-0.45, -3.25, 0.55), (-0.8, -1.4, 1.25), 24)
    cam_key(cam, sh.f1, (-0.5, -3.0, 0.5), (-0.8, -1.4, 1.25), 27)
    save(sh)


def walk_cycle(P, f0, f1, y0, y1, x, period=18, big=False):
    r = bpy.data.objects[f"{P}_Root"]
    key(r, "location", f0, Vector((x, y0, 0)))
    key(r, "location", f1, Vector((x, y1, 0)))
    interp(r, "LINEAR")
    a = BC.POSES["run" if big else "jalan_A"]
    b = {k: (v if not k.startswith(("Leg", "Knee", "Shoulder")) else v) for k, v in a.items()}
    mirror = dict(b)
    for sd, od in (("L", "R"), ("R", "L")):
        for j in ("Leg", "Knee"):
            if f"{j}_{sd}" in a:
                mirror[f"{j}_{od}"] = a[f"{j}_{sd}"]
    if not big:
        mirror["Shoulder_L"], mirror["Shoulder_R"] = a["Shoulder_R"], a["Shoulder_L"]
    for i, f in enumerate(range(f0, f1 + 1, period // 2)):
        pose(P, a if i % 2 == 0 else mirror, f)


def S09(sh):
    new_scene(sh, "wc_nyala")
    cast({"MANEH": (8.0, -3.4, 0, 180)})
    expr("MANEH", "kaget")
    walk_cycle("MANEH", sh.f0, sh.f1, -3.4, -0.9, 8.0, period=16, big=True)
    cam = camera("CAM_Shot", 26)
    cam_key(cam, sh.f0, (8.15, -1.7, 1.15), (8.0, -3.4, 1.0), 26)
    cam_key(cam, sh.f1, (8.15, 0.6, 1.25), (8.0, -0.9, 1.0), 26)
    interp(cam, "LINEAR")
    handheld(cam, sh.f0, sh.f1, 0.01, 0.8, seed=9, step=8)
    save(sh)


def S10(sh):
    new_scene(sh, "wc_nyala")
    a = bpy.data.objects["ANCHOR_Lorong_Satpam"].location
    cast({"ASEP": (a.x, a.y - 0.1, 0, 0)})
    expr("ASEP", "marah")
    pose("ASEP", "satpam")
    bpy.context.view_layer.update()
    sp = props("PROP_Spidol")["PROP_Spidol"]
    sp["tutup"] = 1.0
    hand = bpy.data.objects["ASEP_Hand_R"]
    piv = bpy.data.objects.new("Spidol_Spin", None)
    bpy.context.scene.collection.objects.link(piv)
    piv.location = hand.matrix_world.translation + Vector((0, -0.03, 0))
    parent_keep(piv, hand)
    sp.parent = piv
    sp.matrix_parent_inverse = Matrix.Identity(4)
    sp.location, sp.rotation_euler = (0, 0, -0.085), (0, 0, 0)
    for i, f in enumerate(range(sh.f0, sh.f1 + 1, 20)):
        piv.rotation_euler = (R(360 * i), 0, 0)
        piv.keyframe_insert("rotation_euler", frame=f)
    interp(piv, "LINEAR")
    cam = camera("CAM_Shot", 20)
    cam_key(cam, sh.f0, (a.x + 0.22, a.y - 2.1, 0.28), (a.x, a.y, 1.15), 20)
    cam_key(cam, sh.f1, (a.x + 0.18, a.y - 1.8, 0.30), (a.x, a.y, 1.15), 21)
    save(sh)


def S11(sh):
    new_scene(sh, "malam")
    three_on_mattresses(abel="lie", sh=sh)
    r = bpy.data.objects["MANEH_Root"]
    r.location, r.rotation_euler = (-0.6, -1.45, 0), (0, 0, R(8))
    pose("MANEH", "pede")
    helm = helm_on("MANEH", 1.0, sh.f0)
    keyp(helm, "visor", sh.F(0.45), 1.0)
    keyp(helm, "visor", sh.F(0.52), 0.0)
    cam = camera("CAM_Shot", 24)
    cam_key(cam, sh.f0, (-0.25, -2.75, 0.40), (-0.6, -1.45, 1.20), 22)
    cam_key(cam, sh.f1, (-0.32, -2.5, 0.42), (-0.6, -1.45, 1.25), 25)
    save(sh)


def helm_on_camera(cam):
    """POV from inside the helmet: helmet shell parented to the camera, visor glass replaced by fog."""
    helm = props("PROP_Helm")["PROP_Helm"]
    for o in [helm, *helm.children_recursive]:
        if "Visor" in o.name and o.type == "MESH":
            o.hide_render = o.hide_viewport = True
    m = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0))).transposed().to_4x4()   # helm -> camera axes
    eye = Vector((0, -0.10, 0.22))
    helm.parent = cam
    helm.matrix_parent_inverse = Matrix.Identity(4)
    helm.matrix_basis = m @ Matrix.Translation(-eye)
    return helm


def S12(sh):
    new_scene(sh, "malam")
    three_on_mattresses(abel="lie", maneh="none", sh=sh)
    vis(bpy.data.objects["MANEH_Root"], False)
    expr("ASEP", "neutral")
    cam = camera("CAM_Shot", 15)
    pos = Vector((-1.45, -0.05, 0.86))
    cam_key(cam, sh.f0, pos, (0.0, 0.35, 0.40), 15)
    cam_key(cam, sh.f1, pos + Vector((0.02, 0, -0.02)), (0.05, 0.40, 0.42), 19)
    helm_on_camera(cam)
    fog, a = overlay_plane(cam, "CAM_Embun", (0.62, 0.68, 0.72), 0.12, dist=0.02)
    a.default_value = 0.12
    a.keyframe_insert("default_value", frame=sh.f0)
    a.default_value = 0.48
    a.keyframe_insert("default_value", frame=sh.f1)
    handheld(cam, sh.f0, sh.f1, 0.003, 0.4, seed=12, step=30)
    save(sh)


def S13(sh):
    new_scene(sh, "malam")
    three_on_mattresses(abel="lie", sh=sh)
    sit("MANEH", y=-0.05)
    helm = helm_on("MANEH", 0.0, sh.f0)
    keyp(helm, "visor", sh.F(0.30), 0.0)
    keyp(helm, "visor", sh.F(0.70), 0.18)
    lip0 = head_point("MANEH", (-0.04, -0.27, -0.10))
    apply_arm("MANEH", reach("MANEH", "R", lip0), sh.F(0.15))
    apply_arm("MANEH", reach("MANEH", "R", lip0), sh.F(0.30))
    apply_arm("MANEH", reach("MANEH", "R", lip0 + Vector((0, -0.02, 0.05))), sh.F(0.70))
    hc = head_c("MANEH")
    cam = camera("CAM_Shot", 58)
    cam_key(cam, sh.f0, hc + Vector((0.55, -0.85, 0.05)), hc + Vector((-0.02, -0.22, -0.05)), 48)
    cam_key(cam, sh.f1, hc + Vector((0.50, -0.78, 0.05)), hc + Vector((-0.02, -0.22, -0.05)), 52)
    dof(cam, dist=0.85, fstop=3.2)
    area("LGT_S13_Key", hc + Vector((0.6, -1.0, 0.6)), hc, 25, (0.75, 0.82, 1.0), 0.5)
    save(sh)


def sit_up(P, f_a, f_b, sit_pose=SIT):
    """Lying (f_a) -> sitting (f_b), pelvis stays put."""
    lie(P, f=f_a)
    sit(P, y=sit_from_lie_y(P), p=sit_pose, f=f_b)


def lie_down(P, f_a, f_b, sit_pose=SIT):
    sit(P, y=sit_from_lie_y(P), p=sit_pose, f=f_a)
    lie(P, f=f_b)


def S14(sh):
    new_scene(sh, "malam")
    three_on_mattresses(abel="lie", sh=sh)
    sit("MANEH", y=-0.15)
    helm_on("MANEH", 0.18)
    sit("ASEP", y=-0.15)
    expr("ABEL", "tidur", sh.f0)
    sit_up("ABEL", sh.F(0.28), sh.F(0.62))
    expr("ABEL", "kosong", sh.F(0.55))
    for P in ("MANEH", "ASEP"):
        pose(P, SIT, sh.F(0.6))
        pose(P, mix("sit_floor", Head=(0, 0, R(-35 if P == "ASEP" else 35))), sh.F(0.75))
    cam = camera("CAM_Shot", 24)
    cam_key(cam, sh.f0, (-0.45, -2.75, 1.05), (-0.5, 0.25, 0.55), 24)
    cam_key(cam, sh.f1, (-0.45, -2.75, 1.05), (-0.5, 0.25, 0.55), 24)
    save(sh)


def S15(sh):
    new_scene(sh, "malam")
    three_on_mattresses(abel="lie", sh=sh)
    sit("MANEH", y=-0.15)
    helm_on("MANEH", 0.18)
    sit("ASEP", y=-0.15)
    y = sit_from_lie_y("ABEL")
    sit("ABEL", y=y, f=sh.f0)
    expr("ABEL", "kosong", sh.f0)
    pose("ABEL", SIT, sh.f0)
    pose("ABEL", mix("sit_floor", Head=(R(-4), 0, R(-48)), Spine=(0, 0, R(-10))), sh.F(0.15))
    pose("ABEL", mix("sit_floor", Head=(R(-4), 0, R(-48)), Spine=(0, 0, R(-10))), sh.F(0.48))
    lie_down("ABEL", sh.F(0.55), sh.F(0.70))
    expr("ABEL", "tidur", sh.F(0.66))
    for P, s_ in (("MANEH", 1), ("ASEP", -1)):
        pose(P, SIT, sh.F(0.72))
        pose(P, mix("sit_floor", Head=(0, 0, R(32 * s_))), sh.F(0.80))
    bub = props("PROP_GelembungMimpi")["PROP_GelembungMimpi"]
    bub.location = Vector((-0.30, 0.85, 0.55))
    scale_pop(bub, sh.F(0.74), sh.F(0.82), 0.9)
    cam = camera("CAM_Shot", 28)
    cam_key(cam, sh.f0, (-0.6, -2.0, 1.05), (-0.75, 0.2, 0.55), 28)
    cam_key(cam, sh.f1, (-0.6, -1.85, 1.05), (-0.75, 0.2, 0.55), 30)
    save(sh)


def pair_seated(visor=0.18):
    cast({"MANEH": (0, 0, 0, 0), "ABEL": (0, 0, 0, 0), "ASEP": (0, 0, 0, 0)})
    lie("ABEL")
    expr("ABEL", "tidur")
    sit("MANEH", x=-1.52, y=-0.40, rz=12)
    sit("ASEP", x=-1.02, y=-0.45, rz=-14)
    helm_on("MANEH", visor)


def S16(sh):
    new_scene(sh, "malam")
    pair_seated()
    breathe("ABEL", sh.f0, sh.f1)
    pose("ASEP", mix("sit_floor", "whisper_r"))
    expr("ASEP", "ketawa")
    cam = camera("CAM_Shot", 34)
    cam_key(cam, sh.f0, (-1.15, -1.75, 0.85), (-1.27, -0.40, 0.78), 34)
    cam_key(cam, sh.f1, (-1.17, -1.6, 0.85), (-1.27, -0.40, 0.80), 37)
    save(sh)


def S17(sh):
    new_scene(sh, "malam")
    pair_seated()
    mid = Vector((-1.27, -0.78, 0.55))
    apply_arm("MANEH", reach("MANEH", "L", mid + Vector((-0.035, 0, 0.0)), ((R(-60), 0, R(-5)), (R(-40), 0, 0))), sh.f0)
    apply_arm("ASEP", reach("ASEP", "R", mid + Vector((0.035, 0, 0.0)), ((R(-60), 0, R(5)), (R(-40), 0, 0))), sh.f0)
    apply_arm("MANEH", reach("MANEH", "L", mid + Vector((-0.03, 0, 0.03)), ((R(-60), 0, R(-5)), (R(-40), 0, 0))), sh.F(0.6))
    apply_arm("ASEP", reach("ASEP", "R", mid + Vector((0.03, 0, 0.03)), ((R(-60), 0, R(5)), (R(-40), 0, 0))), sh.F(0.6))
    expr("ASEP", "ketawa")
    cam = camera("CAM_Shot", 60)
    cam_key(cam, sh.f0, mid + Vector((0.12, -0.62, 0.10)), mid, 58)
    cam_key(cam, sh.f1, mid + Vector((0.10, -0.55, 0.09)), mid, 62)
    dof(cam, dist=0.62, fstop=2.0)
    save(sh)


def S18(sh):
    new_scene(sh, "malam")
    pair_seated()
    breathe("ABEL", sh.f0, sh.f1)
    for P in ("MANEH", "ASEP"):
        pose(P, mix("sit_floor", Spine=(R(-4), 0, 0)), sh.f0)
        pose(P, mix("sit_floor", Spine=(R(-4), 0, 0)), sh.F(0.35))
        pose(P, mix("sit_floor", "slump", Leg_L=(R(-88), 0, R(4)), Leg_R=(R(-88), 0, R(-4))), sh.F(0.70))
    expr("ASEP", "neutral", sh.f0)
    expr("ASEP", "tidur", sh.F(0.55))
    cam = camera("CAM_Shot", 30)
    cam_key(cam, sh.f0, (-1.2, -2.05, 0.95), (-1.27, -0.40, 0.70), 30)
    cam_key(cam, sh.f1, (-1.2, -1.95, 0.95), (-1.27, -0.40, 0.70), 31)
    black_card(cam, sh.F(0.86))
    save(sh)


def mirror_fill(energy=35):
    """Soft bounce from the mirror/sink side so faces turned to the mirror are not black."""
    return area("LGT_WC_MirrorFill", (8.0, 1.85, 1.95), (7.9, 1.2, 1.45), energy, (1.0, 0.96, 0.9), 0.5)


def maneh_wc(y=1.32, doodles="all", e="neutral", x=7.86):
    cast({"MANEH": (x, y, 0, 180)})
    mirror_fill()
    expr("MANEH", e)
    doodle("MANEH", doodles)


def S19(sh):
    new_scene(sh, "wc_gelap")
    cast({"MANEH": (8.0, -3.0, 0, 180)})
    expr("MANEH", "tidur")
    doodle("MANEH", "all")
    walk_cycle("MANEH", sh.f0, sh.f1, -3.0, -0.75, 8.0, period=28)
    sg = props("PROP_SireumGajah")["PROP_SireumGajah"]       # "kepala berat seberat sireum gajah"
    sg.parent = bpy.data.objects["MANEH_Head"]
    sg.matrix_parent_inverse = Matrix.Identity(4)
    sg.location, sg.scale = Vector(BC.HEAD_C) + Vector((0, 0.02, 0.20)), (1.3, 1.3, 1.3)
    sg.rotation_euler = (0, 0, R(180))
    scale_pop(sg, sh.F(0.45), sh.F(0.55), 1.3)
    cam = camera("CAM_Shot", 28)
    cam_key(cam, sh.f0, (8.25, -3.88, 1.55), (8.0, -2.4, 1.15), 26, roll=12)
    cam_key(cam, sh.f1, (8.25, -2.0, 1.55), (8.0, 0.2, 1.15), 28, roll=9)
    handheld(cam, sh.f0, sh.f1, 0.008, 0.5, seed=19, step=16)
    save(sh)


def S20(sh):
    new_scene(sh, "wc_nyala")
    maneh_wc()
    pose("MANEH", mix("idle", Head=(R(6), 0, 0)))
    for nm, e in (("LGT_WC_Bohlam", 90), ("LGT_WC_Fill", 40), ("LGT_WC_MirrorFill", 35)):
        light_energy(nm, sh.f0, 0.0)
        light_energy(nm, sh.F(0.22), 0.0)
        light_energy(nm, sh.F(0.24), e)
        interp(bpy.data.objects[nm].data, "CONSTANT")
    cam = camera("CAM_Shot", 34)
    cam_key(cam, sh.f0, *CAM_S20, 34)
    cam_key(cam, sh.f1, Vector(CAM_S20[0]) + Vector((-0.02, 0.10, 0)), CAM_S20[1], 42)
    save(sh)


def S21(sh):
    new_scene(sh, "wc_nyala")
    maneh_wc(e="marah")
    pose("MANEH", mix("shock"))
    hc = head_c("MANEH")
    cam = camera("CAM_Shot", 32)
    pos = Vector((8.36, 1.86, 1.50))
    cam_key(cam, sh.f0, pos, (8.75, 1.95, 1.45), 32)
    cam_key(cam, sh.f0 + 8, pos, hc + Vector((0, 0, -0.04)), 34)
    cam_key(cam, sh.f1, pos + Vector((-0.03, -0.04, 0)), hc + Vector((0, 0, -0.04)), 38)
    save(sh)


def S22(sh):
    new_scene(sh, "wc_nyala")
    maneh_wc(e="kaget")
    expr("MANEH", "kaget", sh.f0)
    expr("MANEH", "kosong", sh.F(0.73))      # "muka suram, bibir pecah-pecah"
    hc = head_c("MANEH")
    refl = Vector((hc.x, 2 * MIRROR.y - hc.y, hc.z))
    cam = camera("CAM_Shot", 55)
    cam_key(cam, sh.f0, (8.32, 0.80, 1.62), refl, 58)
    cam_key(cam, sh.f1, (8.30, 0.86, 1.60), refl, 66)
    save(sh)


def void_stage(origin, name="VOID", spot_energy=220):
    """Dark empty stage with one cold street-lamp spot (meme cutaways: rumah kardus)."""
    o = Vector(origin)
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    C.box(f"{name}_Floor", o + Vector((0, 0, -0.02)), (8, 8, 0.04), C.make_surface_mat(f"TD_{name}_Aspal", (0.10, 0.10, 0.11), 0.9, "plaster"), col, None)
    C.box(f"{name}_Back", o + Vector((0, 2.5, 2.0)), (8, 0.1, 4), C.make_clay_mat(f"TD_{name}_Back", (0.04, 0.04, 0.07), 0.9, 0, 0), col, None)
    ld = bpy.data.lights.new(f"LGT_{name}_Spot", "SPOT")
    ld.energy, ld.color, ld.spot_size, ld.spot_blend = spot_energy, (0.80, 0.86, 1.0), R(55), 0.6
    sp = bpy.data.objects.new(f"LGT_{name}_Spot", ld)
    bpy.context.scene.collection.objects.link(sp)
    sp.location = o + Vector((0.3, -0.4, 3.0))
    look_at(sp, o + Vector((0, 0.1, 0)))
    area(f"LGT_{name}_Fill", o + Vector((1.5, -2.5, 1.5)), o + Vector((0, 0, 0.5)), 25, (0.6, 0.65, 0.9), 2.0)
    return o


def S22B(sh):
    """'Anjing miskin, sulit, susah… homeless… rumah kardus': Maneh (still doodled) sulking in a cardboard house."""
    new_scene(sh, "malam")
    o = void_stage((24.0, 0.0, 0.0))
    rk = props("PROP_RumahKardus")["PROP_RumahKardus"]
    rk.location, rk.scale = o, (1.4, 1.4, 1.4)
    cast({"MANEH": (o.x + 0.05, o.y + 0.12, 0.02, 0)})
    pose("MANEH", mix("sit_floor", "hug_pillow", Spine=(R(22), 0, 0), Head=(R(18), 0, 0)))
    bpy.data.objects["MANEH_Pelvis"].location.z = 0.16
    expr("MANEH", "kosong")
    doodle("MANEH", "all")
    hc = head_c("MANEH")
    ca = camera("CAM_A", 40)
    cam_key(ca, sh.f0, hc + Vector((0.15, -1.25, 0.05)), hc + Vector((0, 0, -0.12)), 40)
    cam_key(ca, sh.cuts[0] - 1, hc + Vector((0.12, -1.05, 0.04)), hc + Vector((0, 0, -0.12)), 44)
    cb = camera("CAM_B", 24)
    cam_key(cb, sh.cuts[0], o + Vector((0.9, -3.4, 1.1)), o + Vector((0, 0.2, 0.45)), 24)
    cam_key(cb, sh.f1, o + Vector((0.7, -4.0, 1.3)), o + Vector((0, 0.2, 0.45)), 24)
    cut_cams([(sh.f0, ca), (sh.cuts[0], cb)])
    save(sh)


def S23(sh):
    new_scene(sh, "wc_nyala")
    maneh_wc(y=1.50, e="ketawa")
    expr("MANEH", "ketawa", sh.f0)
    expr("MANEH", "neutral", sh.F(0.55))     # "Maneh seuri. Tapi terus sadar…"
    cam = camera("CAM_Shot", 30)
    cam_key(cam, sh.f0, (8.62, 1.80, 1.52), (7.86, 1.45, 1.40), 30)
    cam_key(cam, sh.f1, (8.60, 1.79, 1.51), (7.86, 1.47, 1.40), 32)
    save(sh)


def S23B(sh):
    """'…kalo maneh masih miskin': empty wallet in Maneh's hands, a moth flutters out."""
    new_scene(sh, "wc_nyala")
    maneh_wc(y=1.40, e="kosong")
    hc = head_c("MANEH")
    w = hc + Vector((0, 0.30, -0.52))         # Maneh faces +Y (the mirror): in front of his belly
    pose("MANEH", mix("idle", Head=(R(22), 0, 0)))
    apply_arm("MANEH", reach("MANEH", "L", w + Vector((0.08, 0, -0.01)), ((R(-50), 0, R(10)), (R(-60), 0, 0))))
    apply_arm("MANEH", reach("MANEH", "R", w + Vector((-0.08, 0, -0.01)), ((R(-50), 0, R(-10)), (R(-60), 0, 0))))
    dp = props("PROP_Dompet")["PROP_Dompet"]
    dp.location, dp.rotation_euler, dp.scale = w, (R(10), 0, R(180)), (1.4, 1.4, 1.4)
    moth = bpy.data.objects["PROP_Dompet_Ngengat"]
    for i, f in enumerate(range(sh.f0, sh.f1 + 1, 8)):
        moth.location = (0.03 * math.sin(i * 1.7), 0.02 * math.cos(i * 1.3), 0.02 + 0.30 * (f - sh.f0) / max(1, sh.dur))
        moth.rotation_euler = (0, R(25 if i % 2 else -25), R(20 * i))
        moth.keyframe_insert("location", frame=f)
        moth.keyframe_insert("rotation_euler", frame=f)
    cam = camera("CAM_Shot", 38)
    cam_key(cam, sh.f0, Vector((8.45, 1.90, w.z + 0.45)), w + Vector((0, 0, 0.16)), 34)
    cam_key(cam, sh.f1, Vector((8.42, 1.88, w.z + 0.50)), w + Vector((0, 0, 0.26)), 38)
    save(sh)


def S23C(sh):
    new_scene(sh, "wc_nyala")
    maneh_wc(y=1.50, e="neutral")
    pose("MANEH", "idle", sh.f0)
    pose("MANEH", "lean_mirror", sh.F(0.55))
    cam = camera("CAM_Shot", 30)
    cam_key(cam, sh.f0, (8.62, 1.80, 1.52), (7.86, 1.45, 1.40), 30)
    cam_key(cam, sh.f1, (8.58, 1.78, 1.50), (7.86, 1.50, 1.40), 33)
    save(sh)


def S24(sh):
    """A: 'Di kamar, Abel Gehu masih molor' | B: '…susah ripuh, busung lapar, homeless, miskin struktural' (rumah kardus)."""
    new_scene(sh, "malam")
    three_on_mattresses(abel="lie", sh=sh)
    doodle("ABEL", ["coret_kumis"])
    for P in ("MANEH", "ASEP"):
        sit(P, y=-0.15)
    hc = head_c("ABEL")
    ca = camera("CAM_A", 42, hc + Vector((0.22, -0.50, 0.85)), hc + Vector((0, -0.10, 0.12)))
    o = void_stage((24.0, 0.0, 0.0))
    rk = props("PROP_RumahKardus")["PROP_RumahKardus"]
    rk.location, rk.scale = o, (1.4, 1.4, 1.4)
    # Abel's double sleeping in the box: a second copy of Abel's collection
    with bpy.data.libraries.load(str(T.ASSETS_DIR / "characters_tidur.blend"), link=False) as (src, dst):
        dst.collections = ["CHR_abel"]
    c2 = dst.collections[0]
    bpy.context.scene.collection.children.link(c2)
    r2 = next(o_ for o_ in c2.objects if o_.name.startswith("ABEL_Root."))
    tag = r2.name.split(".")[-1]
    for ob in c2.objects:
        if ob.get("expr") is not None:
            ob.hide_render = ob.hide_viewport = ob["expr"] != "tidur"
        if ob.get("fx") is not None:
            ob.hide_render = ob.hide_viewport = ob["fx"] != "coret_kumis"
    r2.location, r2.rotation_euler = (o.x - 0.78, o.y - 0.30, 0.12), (R(-90), 0, R(-90))   # lies across the box, head on the right
    bpy.data.objects[f"ABEL_Head.{tag}"].rotation_euler = (R(-12), 0, 0)
    cb = camera("CAM_B", 30)
    cam_key(cb, sh.cuts[0], o + Vector((0.25, -2.3, 0.70)), o + Vector((0.05, -0.2, 0.30)), 28)
    cam_key(cb, sh.f1, o + Vector((0.20, -2.0, 0.65)), o + Vector((0.05, -0.2, 0.30)), 30)
    cut_cams([(sh.f0, ca), (sh.cuts[0], cb)])
    save(sh)


def S25(sh):
    new_scene(sh, "malam")
    cast({"MANEH": (7.86, 1.32, 0, 180), "ABEL": (0, 0, 0, 0), "ASEP": (0, 0, 0, 0)})
    mirror_fill()
    sit("ABEL", y=sit_from_lie_y("ABEL"))
    expr("ABEL", "kosong")
    doodle("ABEL", ["coret_kumis"])
    lie("ASEP")
    expr("ASEP", "tidur")
    doodle("MANEH", "all")
    expr("MANEH", "neutral")
    for nm in ("LGT_WC_Bohlam", "LGT_WC_Fill"):
        bpy.data.objects[nm].hide_render = bpy.data.objects[nm].hide_viewport = False
    aw = props("PROP_Arwah")["PROP_Arwah"]
    aw["pudar"] = 0.3
    aw.location = (-1.0, -1.2, 0.15)
    fb, fc = sh.cuts
    for i, f in enumerate(range(fc, sh.f1 + 1, 40)):
        aw.rotation_euler = (0, 0, R([20, -20][i % 2]))
        aw.keyframe_insert("rotation_euler", frame=f)
    hcA = head_c("ABEL")
    ca = camera("CAM_A", 40, hcA + Vector((0.25, -1.1, 0.05)), hcA + Vector((0, 0, -0.08)))
    cb = camera("CAM_B", 40, CAM_S20[0], CAM_S20[1])
    cc = camera("CAM_C", 32, (-0.55, -2.6, 0.95), (-1.0, -1.2, 0.55))
    cut_cams([(sh.f0, ca), (fb, cb), (fc, cc)])
    save(sh)


def S26(sh):
    new_scene(sh, "wc_nyala")
    maneh_wc(e="kosong")
    fb, fc = sh.cuts
    hc = head_c("MANEH")
    ca = camera("CAM_A", 30)
    cam_key(ca, sh.f0, (8.0, 0.25, 1.55), hc, 30)
    cam_key(ca, fb - 1, hc + Vector((0, -0.12, 0.02)), hc + Vector((0, 0.3, 0)), 30)
    # B: eyes open, legs walking (the body is awake) in the corridor; reuse Maneh: move him to the corridor for cut B and C (constant keys)
    r = bpy.data.objects["MANEH_Root"]
    key(r, "location", sh.f0, Vector((7.86, 1.32, 0)))
    key(r, "rotation_euler", sh.f0, Euler((0, 0, R(180))))
    key(r, "rotation_euler", fb, Euler((0, 0, 0)))
    # revisi 20 Des: pas kata "kaki" kakinya copot dan jalan sendiri ke Garut, badan atas tertinggal melayang
    fd = t2f(146.72)                                            # "Kaki"
    walk_cycle("MANEH", fb, fd, -1.0, -1.45, 8.0, period=30)
    walk_cycle("MANEH", fd, fc, -1.45, -3.25, 8.0, period=20)
    pg = props("PROP_PlangGarut")["PROP_PlangGarut"]          # "kaki udah bisa jalan ke Garut"
    pg.location, pg.rotation_euler, pg.scale = (8.38, -3.70, 0), (0, 0, R(180)), (0.9, 0.9, 0.9)
    interp(r, "CONSTANT", {sh.f0})
    for fcv in fcurves(r):
        if fcv.data_path == "rotation_euler":
            for kp in fcv.keyframe_points:
                kp.interpolation = "CONSTANT"
    expr("MANEH", "kosong")
    sp = bpy.data.objects["MANEH_Spine"]
    sc = bpy.context.scene
    sc.frame_set(fd)
    anchor = sp.matrix_world.translation.copy()
    base = sp.location.copy()
    key(sp, "location", fd - 1, base)
    for f in range(fd, fc + 1):
        sc.frame_set(f)
        k = min(1.0, (f - fd) / 18)
        tgt = anchor + Vector((0, 0, 0.12 * k + 0.025 * math.sin((f - fd) / 14) * k))
        sp.location = sp.parent.matrix_world.inverted() @ tgt
        sp.keyframe_insert("location", frame=f)
    cb = camera("CAM_B", 24)
    aim = focus_empty("AIM_B", (8.30, -3.70, 1.55))
    tc = cb.constraints.new("TRACK_TO")
    tc.target, tc.track_axis, tc.up_axis = aim, "TRACK_NEGATIVE_Z", "UP_Y"
    for f, loc, tgt, ln in ((fb, (7.72, -0.25, 1.75), (8.30, -3.70, 1.55), 24), (fd - 4, (7.72, -0.25, 1.75), (8.30, -3.70, 1.55), 24),
                            (fd + 30, (7.62, -0.2, 0.42), (8.12, -3.5, 1.00), 20), (fc, (7.62, -0.32, 0.40), (8.18, -3.6, 0.95), 20)):
        key(cb, "location", f, Vector(loc))
        key(aim, "location", f, Vector(tgt))
        cb.data.lens = ln
        cb.data.keyframe_insert("lens", frame=f)
    # C: the brain pulls a blanket over the thinking part
    append_objects(NEURO, {"BRAIN_Root"}, "NEURO")
    br = bpy.data.objects["BRAIN_Root"]
    br.location, br.scale = (20.0, 0.0, 1.0), (4.0, 4.0, 4.0)
    br.rotation_euler = (0, 0, R(180))
    sel = props("PROP_SelimutOtak")["PROP_SelimutOtak"]
    sel.scale = (1.6, 1.6, 1.6)
    sel.rotation_euler = (R(-20), 0, 0)
    key(sel, "location", fc, Vector((20.0, -0.55, 1.05)))
    key(sel, "location", fc + 50, Vector((20.0, -0.32, 1.30)))
    key(sel, "location", sh.f1, Vector((20.0, -0.30, 1.32)))
    dark = bpy.data.collections.new("VOID")
    bpy.context.scene.collection.children.link(dark)
    C.box("VOID_Back", (20.0, 1.6, 1.0), (6, 0.1, 6), C.make_clay_mat("TD_Void", (0.05, 0.05, 0.09), 0.9, 0, 0), dark, None)
    area("LGT_Brain_Key", (20.9, -1.5, 2.2), (20.0, 0, 1.1), 160, (1.0, 0.9, 0.85), 1.2)
    area("LGT_Brain_Rim", (19.2, 1.0, 2.0), (20.0, 0, 1.1), 120, (0.6, 0.7, 1.0), 1.0)
    cc = camera("CAM_C", 35, (20.55, -2.3, 1.45), (20.0, 0.0, 1.05))
    cut_cams([(sh.f0, ca), (fb, cb), (fc, cc)])
    save(sh)


def S27(sh):
    new_scene(sh, "malam")
    three_on_mattresses(abel="lie", maneh="sit", asep="lie", sh=sh)
    sit("MANEH", y=-0.55)
    doodle("MANEH", "all")
    doodle("ABEL", ["coret_kumis"])
    expr("MANEH", "kosong", sh.f0)
    expr("MANEH", "neutral", sh.F(0.80))
    pz = props("PROP_Puzzle")["PROP_Puzzle"]
    hc = head_c("MANEH")
    pz.location = hc + Vector((0.26, -0.05, 0.12))
    pz.rotation_euler = (R(80), 0, R(-10))
    pz.scale = (0.9, 0.9, 0.9)
    rng = random.Random(27)
    for ch in pz.children:
        rest = ch.location.copy()
        ch.location = rest + Vector((rng.uniform(-0.25, 0.25), rng.uniform(-0.25, 0.25), rng.uniform(0.05, 0.25)))
        ch.keyframe_insert("location", frame=sh.F(0.1))
        ch.location = rest
        ch.keyframe_insert("location", frame=sh.F(0.80))
    cam = camera("CAM_Shot", 34)
    cam_key(cam, sh.f0, (-1.15, -2.25, 0.95), (-1.35, -0.55, 0.75), 34)
    cam_key(cam, sh.f1, (-1.18, -2.0, 0.95), (-1.35, -0.55, 0.78), 38)
    save(sh)


def S28(sh):
    new_scene(sh, "malam")
    three_on_mattresses(abel="lie", maneh="none", asep="lie", sh=sh)
    doodle("ABEL", ["coret_kumis"])
    helm = helm_on("ASEP", 0.18)
    fb, fc = sh.cuts
    r = bpy.data.objects["MANEH_Root"]
    r.location, r.rotation_euler = (1.12, 0.92, SIT_Z - 0.13), (0, 0, R(-35))
    pose("MANEH", mix("sit_floor", Spine=(R(20), 0, 0)))
    doodle("MANEH", "all")
    expr("MANEH", "ketawa")
    gap = head_point("ASEP", (0.0, -0.28, -0.07))
    d = Vector((0.75, 0.15, 0.65)).normalized()
    marker_to("MANEH", "R", gap, d, [(fc, gap + d * 0.12), (fc + 50, gap + d * 0.03), (sh.f1, gap - d * 0.005)])
    hcA = head_c("ASEP")
    ca = camera("CAM_A", 32, hcA + Vector((0.35, -0.95, 1.0)), hcA + Vector((0, -0.15, 0.10)))
    cb = camera("CAM_B", 50, gap + Vector((0.30, -0.42, 0.28)), gap)
    dof(cb, dist=0.58, fstop=3.5)
    cc = camera("CAM_C", 30, gap + Vector((0.75, -1.05, 0.75)), gap + Vector((0.12, 0, 0.06)))
    area("LGT_S28_Key", gap + Vector((0.5, -0.9, 0.9)), gap, 30, (0.75, 0.82, 1.0), 0.6)
    cut_cams([(sh.f0, ca), (fb, cb), (fc, cc)])
    save(sh)


def S29(sh):
    new_scene(sh, "wc_nyala")
    cast({"ASEP": (7.86, 1.30, 0, 180)})
    mirror_fill()
    expr("ASEP", "kaget")
    doodle("ASEP", "all")
    pose("ASEP", "kepit_helm")
    helm = props("PROP_Helm")["PROP_Helm"]
    helm["visor"] = 1.0
    sp = bpy.data.objects["ASEP_Spine"]
    helm.parent = sp
    helm.matrix_parent_inverse = Matrix.Identity(4)
    helm.location, helm.rotation_euler, helm.scale = (0.34, 0.02, 0.02), (0, R(-80), 0), (0.75, 0.75, 0.75)
    cam = camera("CAM_Shot", 36)
    cam_key(cam, sh.f0, *CAM_S20, 36)
    cam_key(cam, sh.f1, Vector(CAM_S20[0]) + Vector((-0.02, 0.08, 0)), CAM_S20[1], 42)
    handheld(cam, sh.F(0.3), sh.f1, 0.006, 0.6, seed=29, step=8)
    save(sh)


def S30(sh):
    new_scene(sh, "wc_nyala")
    cast({"MANEH": (7.80, -0.40, 0, 180), "ABEL": (8.22, -0.42, 0, 180), "ASEP": (8.55, 0.95, 0, -30)})
    for P in ("MANEH", "ABEL", "ASEP"):
        doodle(P, "all" if P != "ABEL" else ["coret_kumis", "coret_alis"])
    for P in ("MANEH", "ABEL"):
        expr(P, "ketawa")
        pose(P, "laugh" if "laugh" in BC.POSES else "idle")
    expr("ASEP", "kaget")
    cam = camera("CAM_Shot", 26)
    cam_key(cam, sh.f0, (7.80, 1.55, 1.45), (8.0, -0.40, 1.15), 26)
    cam_key(cam, sh.f1, (7.82, 1.40, 1.43), (8.0, -0.40, 1.15), 29)
    dof(cam, dist=1.9, fstop=2.8)
    save(sh)


def S30B(sh):
    """A 'si dia pake alamat palsu' (arwah + peta terbalik) | B 'kalo ada makanan di meja, mejanya aku makan'
    (Abel Gehu gigit meja) | C 'teroret, teroret' (Maneh & Abel joget)."""
    new_scene(sh, "lampu_kamar")
    fb, fc = sh.cuts
    cast({"MANEH": (-1.0, -1.45, 0, 0), "ABEL": (-0.5, -1.95, SIT_Z - 0.13, 180)})
    for P in ("MANEH", "ABEL"):
        doodle(P, "all" if P == "MANEH" else ["coret_kumis", "coret_alis"])
    aw = props("PROP_Arwah")["PROP_Arwah"]
    aw["pudar"] = 0.25
    aw.location = (0.9, -1.2, 0.15)
    aw.rotation_euler = (0, 0, R(20))
    for i, f in enumerate(range(sh.f0, fb + 1, 30)):
        aw.rotation_euler.z = R([35, -5][i % 2])
        aw.keyframe_insert("rotation_euler", frame=f)
    ca = camera("CAM_A", 34, (1.25, -2.65, 0.95), (0.9, -1.2, 0.55))
    # B: Abel sits at the low table and bites its edge
    mj = props("PROP_Meja")["PROP_Meja"]
    mj.location, mj.rotation_euler = (-0.5, -1.55, 0), (0, 0, R(180))
    r = bpy.data.objects["ABEL_Root"]
    r.location = (-0.5, -2.02, 0.0)
    expr("ABEL", "ketawa")
    for i, f in enumerate(range(fb, fc + 1, 14)):
        pose("ABEL", mix("sit_floor", Spine=(R(30 + (8 if i % 2 else 0)), 0, 0), Head=(R(12 if i % 2 else -6), 0, 0),
                          Shoulder_L=(R(-70), 0, R(10)), Elbow_L=(R(-30), 0, 0), Shoulder_R=(R(-70), 0, R(-10)), Elbow_R=(R(-30), 0, 0)), f)
    cb = camera("CAM_B", 30, (-0.05, -0.75, 0.80), (-0.5, -1.80, 0.42))
    # C: both dance (Abel stands up for the cut)
    key(r, "location", fb, Vector((-0.5, -2.02, 0.0)))
    key(r, "location", fc, Vector((-0.15, -1.45, 0.0)))
    key(r, "rotation_euler", fb, Euler((0, 0, R(180))))
    key(r, "rotation_euler", fc, Euler((0, 0, 0)))
    interp(r, "CONSTANT")
    up_a = mix("idle", Shoulder_L=(R(-160), 0, R(20)), Elbow_L=(R(-20), 0, 0), Shoulder_R=(R(-20), 0, R(-35)), Spine=(0, R(8), 0))
    up_b = mix("idle", Shoulder_R=(R(-160), 0, R(-20)), Elbow_R=(R(-20), 0, 0), Shoulder_L=(R(-20), 0, R(35)), Spine=(0, R(-8), 0))
    pose("MANEH", "idle", sh.f0)
    expr("MANEH", "ketawa")
    for i, f in enumerate(range(fc, sh.f1 + 1, 15)):
        for P in ("MANEH", "ABEL"):
            pose(P, up_a if i % 2 == 0 else up_b, f)
    cc = camera("CAM_C", 24, (-0.55, -3.75, 1.10), (-0.58, -1.45, 0.80))
    cut_cams([(sh.f0, ca), (fb, cb), (fc, cc)])
    save(sh)


def S31(sh):
    new_scene(sh, "malam")
    three_on_mattresses(abel="lie", maneh="lie", asep="lie", sh=sh)
    for P in ("MANEH", "ABEL", "ASEP"):
        doodle(P, "all")
    expr("MANEH", "ketawa")
    sp = props("PROP_Spidol", "PROP_Helm")
    s = sp["PROP_Spidol"]
    s["tutup"] = 1.0
    s.location, s.rotation_euler = (-0.02, -0.55, 0.0), (R(90), 0, R(70))
    h = sp["PROP_Helm"]
    h.location, h.rotation_euler = (1.05, 0.95, 0.0), (0, 0, R(30))
    cam = camera("CAM_Shot", 16)
    cam_key(cam, sh.f0, (-0.5, 0.05, 2.45), (-0.5, 0.06, 0.0), 17)
    cam_key(cam, sh.f1, (-0.5, -0.05, 2.65), (-0.5, -0.04, 0.0), 16)
    save(sh)


def S32(sh):
    new_scene(sh, "malam")
    three_on_mattresses(abel="lie", maneh="lie", asep="lie", sh=sh)
    for P in ("MANEH", "ABEL", "ASEP"):
        doodle(P, "all")
    expr("MANEH", "neutral", sh.f0)
    expr("MANEH", "tidur", sh.F(0.62))
    sleeper_close(sh, "MANEH", lens=(30, 40))
    save(sh)


ALL = [s["shot"] for s in TIMING["shots"]]

if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ids = argv or ALL
    fails = []
    for sid in ids:
        try:
            globals()[sid](Shot(sid))
        except Exception as e:  # keep building the rest, report at the end
            import traceback
            traceback.print_exc()
            fails.append((sid, repr(e)))
    print("[done]", len(ids) - len(fails), "ok;", "fails:", fails, flush=True)
    if fails:
        sys.exit(1)
