"""Assemble independent 60 fps Eevee shot scenes for begadang-subuh (Blender 5.2+).

One .blend per shot in scenes/, frame range = absolute VO frames from
postproduction/capcut_handoff/shot_timing.json (read only), 1080x1920. Assets are APPENDED from assets/*.blend:
  SET_kamar_gamer.blend (KAMAR + LGT_Kamar presets night / ceiling_on / morning)
  props_begadang.blend  (JAKET_Root, HEADSET_Root, PHONE_Root)
  characters_begadang.blend (CHR_maneh, CHR_jule; pose/expression API = foto-bertiga build_characters)
  kesurupan-massal-sekolah/assets/SET_classroom_smp.blend (S05)
Teks layar & subtitle dibuat di CapCut, bukan di Blender.

Usage: blender -b --python scripts/build_shot_scenes.py [-- S01 S02 ...]   (no list = all built shots)
"""
import json
import math
import pathlib
import random
import sys

import bpy
from mathutils import Matrix, Vector

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(1, r"D:\Anim\video\foto-bertiga\scripts")
import bs_clay as C  # noqa: E402
import build_characters as BC  # noqa: E402

R = math.radians
ROOT = C.ROOT
ASSETS = C.ASSETS_DIR
TEX = C.TEX_DIR
SCENES = ROOT / "scenes"
SCENES.mkdir(exist_ok=True)
CLASSROOM = pathlib.Path(r"D:\Anim\video\kesurupan-massal-sekolah\assets\SET_classroom_smp.blend")
TIMING = json.loads((ROOT / "postproduction" / "capcut_handoff" / "shot_timing.json").read_text(encoding="utf-8"))
SHOTS = {s["shot"]: s for s in TIMING["shots"]}

# Maneh on the bed edge facing the room (+X): window, chair+jacket and desk are in front of him.
BED_SEAT = (-1.02, 1.15, 0.13)
NIGHT_SKY = (0.10, 0.16, 0.34)
DAWN_SKY = (0.52, 0.55, 0.66)


# ---------------------------------------------------------------- scene basics
class Shot:
    def __init__(self, sid):
        self.sid = sid
        s = SHOTS[sid]
        self.f0, self.f1 = s["start_frame"], s["end_frame"]
        self.dur = self.f1 - self.f0

    def F(self, p):
        return int(round(self.f0 + p * self.dur))


def new_scene(sh):
    C.clear_scene()
    C._MAT_CACHE.clear()
    sc = bpy.context.scene
    sc.name = f"shot_{sh.sid}"
    sc.frame_start, sc.frame_end = sh.f0, sh.f1
    sc.frame_current = sh.f0
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.render.resolution_percentage = 100
    sc.render.fps, sc.render.fps_base = 60, 1.0
    sc.eevee.taa_render_samples = 32
    sc.render.use_motion_blur = True
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Punchy"
    except TypeError:
        pass
    sc["shot"] = sh.sid
    return sc


def append(blend, names, worlds=False):
    with bpy.data.libraries.load(str(blend), link=False) as (src, dst):
        dst.collections = [n for n in names if n in src.collections]
        if worlds:
            dst.worlds = list(src.worlds)
    out = {}
    for c in dst.collections:
        if c is None:
            continue
        if not any(c.name in p.children for p in bpy.data.collections if p is not c):
            bpy.context.scene.collection.children.link(c)
        out[c.name] = c
    if worlds and dst.worlds:
        bpy.context.scene.world = dst.worlds[0]
    return out


def vis(ob, on, f=None):
    ob.hide_render = ob.hide_viewport = not on
    if f is not None:
        ob.keyframe_insert("hide_render", frame=f)
        ob.keyframe_insert("hide_viewport", frame=f)


def hide_tree(root, on=False):
    for ob in [root, *root.children_recursive]:
        vis(ob, on)


def key(obj, path, f, value, index=-1):
    setattr(obj, path, value)
    obj.keyframe_insert(path, frame=f, index=index)


def key_input(sock, f, value):
    sock.default_value = value
    sock.keyframe_insert("default_value", frame=f)


def key_energy(name, f, value):
    li = bpy.data.objects[name].data
    li.energy = value
    li.keyframe_insert("energy", frame=f)


def _fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    if hasattr(act, "fcurves"):
        return list(act.fcurves)
    out = []
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for cb in strip.channelbags:
                out.extend(cb.fcurves)
    return out


def constant(idb):
    for fc in _fcurves(idb):
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT"


# ---------------------------------------------------------------- set / lighting
def add_room(preset="night"):
    append(ASSETS / "SET_kamar_gamer.blend", _collections_of(ASSETS / "SET_kamar_gamer.blend"), worlds=True)
    lights(preset)


def _collections_of(blend):
    with bpy.data.libraries.load(str(blend), link=False) as (src, dst):
        return list(src.collections)


def lights(preset, f=None):
    """night: LED + moon + fill. ceiling_on: ceiling + fill. morning: sun + bounce + fill."""
    for ob in bpy.data.objects:
        if ob.type == "LIGHT" and "preset" in ob:
            p = ob["preset"]
            if preset == "night":
                on = p == "night"
            elif preset == "ceiling_on":
                on = p == "ceiling_on" or ob.name == "LGT_NightFill"
            else:
                on = p == "morning" or ob.name == "LGT_NightFill"
            vis(ob, on, f)
    sky(DAWN_SKY if preset == "morning" else NIGHT_SKY, 2.2 if preset == "morning" else 1.2, f)


def sky(color, strength, f=None):
    m = bpy.data.materials.get("KM_NightSky")
    if m is None:
        return
    for n in m.node_tree.nodes:
        if n.type == "EMISSION":
            if f is None:
                n.inputs["Color"].default_value = (*color, 1)
                n.inputs["Strength"].default_value = strength
            else:
                key_input(n.inputs["Color"], f, (*color, 1))
                key_input(n.inputs["Strength"], f, strength)


def clock(hh, mm, ss=0, f0=None, f1=None):
    """Set wall clock; with f0/f1 the second hand ticks (constant steps, 1 s = 60 f)."""
    def put(h, m, s, f=None):
        for nm, ang in (("Hour", (h % 12 + m / 60) * 30), ("Minute", (m + s / 60) * 6), ("Second", s * 6)):
            pv = bpy.data.objects[f"CLOCK_{nm}_Pivot"]
            pv.rotation_euler = (0, 0, R(-ang))
            if f is not None:
                pv.keyframe_insert("rotation_euler", frame=f)
    if f0 is None:
        put(hh, mm, ss)
        return
    for k, f in enumerate(range(f0, f1 + 1, 60)):
        put(hh, mm, ss + k, f)
    for nm in ("Hour", "Minute", "Second"):
        constant(bpy.data.objects[f"CLOCK_{nm}_Pivot"])


# ---------------------------------------------------------------- props
def add_props():
    append(ASSETS / "props_begadang.blend", ["PROPS_begadang"])
    hide_tree(bpy.data.objects["HEADSET_Root"], False)   # characters wear their own headsets
    hide_tree(bpy.data.objects["PHONE_Root"], False)     # shown by place_phone() when a shot uses it


def jacket_on_chair():
    bpy.context.view_layer.update()
    jk = bpy.data.objects["JAKET_Root"]
    jk.location = bpy.data.objects["ANCHOR_ChairBack"].matrix_world.translation
    return jk


def phone_screen(img, f=None, strength=None):
    m = bpy.data.materials["PH_Screen"]
    nt = m.node_tree
    tex = nt.nodes["SCREEN"]
    tex.image = bpy.data.images.load(str(TEX / img), check_existing=True)
    if strength is not None:
        bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        if f is None:
            bsdf.inputs["Emission Strength"].default_value = strength
        else:
            key_input(bsdf.inputs["Emission Strength"], f, strength)


def screen_pulse(f0, f1, lo=1.4, hi=2.4, period=24):
    m = bpy.data.materials["PH_Screen"]
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    k = 0
    for f in range(f0, f1 + 1, period // 2):
        key_input(bsdf.inputs["Emission Strength"], f, hi if k % 2 else lo)
        k += 1


def place_phone(pos, normal, long_axis, glow=4.0):
    """Orient PHONE_Root: screen faces `normal`, long side along `long_axis` (world vectors)."""
    ph = bpy.data.objects["PHONE_Root"]
    hide_tree(ph, True)
    vis(bpy.data.objects["PHONE_Torch"], False)
    n = Vector(normal).normalized()
    z = Vector(long_axis)
    z = (z - n * z.dot(n)).normalized()
    y = -n                       # phone local -Y = screen normal
    x = y.cross(z).normalized()
    ph.matrix_world = Matrix.Translation(Vector(pos)) @ Matrix((x, y, z)).transposed().to_4x4()
    g = bpy.data.objects["PHONE_Glow"]
    g.data.energy = glow
    g.data.color = (0.75, 0.82, 1.0)
    g.data.shadow_soft_size = 0.12
    g.location = (0, -0.28, -0.04)          # further from the face -> soft fill, no hotspot on the nose
    return ph


_set_expression = BC.set_expression


def _checked_expression(P, expr, f=None):
    assert any(o.get("chr") == P and o.get("expr") == expr for o in bpy.data.objects), f"{P} has no expression '{expr}'"
    _set_expression(P, expr, f)


BC.set_expression = _checked_expression


# ---------------------------------------------------------------- characters
def add_cast(placement):
    """placement: {P: (x, y, z, rot_z_deg)}. Characters face -Y at rot 0."""
    cols = {"MANEH": "CHR_maneh", "JULE": "CHR_jule"}
    append(ASSETS / "characters_begadang.blend", [cols[P] for P in placement])
    roots = {}
    for P, (x, y, z, rz) in placement.items():
        r = bpy.data.objects[f"{P}_Root"]
        r.location = (x, y, z)
        r.rotation_euler = (0, 0, R(rz))
        roots[P] = r
        BC.set_expression(P, "neutral")
        for lvl in (1, 2, 3):
            BC.set_fx(P, f"eyebag{lvl}", False)
    return roots


def pose_at(P, pose, f):
    d = BC.POSES[pose] if isinstance(pose, str) else pose
    for pv in BC.PIVOTS:
        ob = bpy.data.objects.get(f"{P}_{pv}")
        if ob is None:
            continue
        ob.rotation_euler = d.get(pv, (0, 0, 0))
        ob.keyframe_insert("rotation_euler", frame=f)
    pel = bpy.data.objects[f"{P}_Pelvis"]
    pel.location.z = d.get("Pelvis_z", 0.72)
    pel.keyframe_insert("location", frame=f)


def eyebag(P, lvl):
    for k in (1, 2, 3):
        BC.set_fx(P, f"eyebag{k}", k == lvl)


SIT_PHONE = dict(BC.POSES["sit"], **{
    "Shoulder_L": (R(-62), 0, R(-8)), "Elbow_L": (R(-58), 0, R(-4)),
    "Shoulder_R": (R(-62), 0, R(8)), "Elbow_R": (R(-58), 0, R(4)),
    "Head": (R(14), 0, 0), "Spine": (R(6), 0, 0)})
# phone in the lap: from behind, the forearm points away from the camera instead of sticking straight up
SIT_PHONE_LOW = dict(SIT_PHONE, **{"Shoulder_L": (R(-14), 0, R(-10)), "Elbow_L": (R(-62), 0, R(-6)),
                                   "Shoulder_R": (R(-14), 0, R(10)), "Elbow_R": (R(-62), 0, R(6)), "Head": (R(18), 0, 0)})
SIT_REST = dict(BC.POSES["sit"], **{"Head": (R(4), 0, 0), "Spine": (R(10), 0, 0),
                                    "Shoulder_L": (R(-28), 0, R(4)), "Elbow_L": (R(-40), 0, 0),
                                    "Shoulder_R": (R(-28), 0, R(-4)), "Elbow_R": (R(-40), 0, 0)})


def hands_mid(P):
    bpy.context.view_layer.update()
    a = bpy.data.objects[f"{P}_Hand_L"].matrix_world.translation
    b = bpy.data.objects[f"{P}_Hand_R"].matrix_world.translation
    return (a + b) / 2


def head_c(P):
    bpy.context.view_layer.update()
    return bpy.data.objects[f"{P}_Head"].matrix_world @ Vector(BC.HEAD_C)


def phone_in_hands(P, f, glow=4.0):
    """Landscape phone between the hands, screen tilted toward the eyes; parented to the root (keeps world xf)."""
    mid = hands_mid(P)
    eye = head_c(P) + Vector((0, 0, 0.02))
    n = (eye - mid).normalized()
    side = bpy.data.objects[f"{P}_Hand_L"].matrix_world.translation - bpy.data.objects[f"{P}_Hand_R"].matrix_world.translation
    ph = place_phone(mid + n * 0.07 + Vector((0, 0, 0.02)), n, side, glow)
    ph.scale = (1.45, 1.45, 1.45)            # chibi hands are big: a real-size phone disappears between them
    mw = ph.matrix_world.copy()
    ph.parent = bpy.data.objects[f"{P}_Root"]
    ph.matrix_world = mw
    return ph


def thumb_taps(P, f0, f1, every=14, amp=4, pose=SIT_PHONE):
    """Tiny alternating forearm bobs = thumbs tapping (phone stays put)."""
    k = 0
    for f in range(f0, f1, every):
        for sd, s in (("L", 1), ("R", -1)):
            ob = bpy.data.objects[f"{P}_Elbow_{sd}"]
            base = pose[f"Elbow_{sd}"]
            d = R(amp) * (1 if (k + (sd == "R")) % 2 else 0)
            ob.rotation_euler = (base[0] - d, base[1], base[2])
            ob.keyframe_insert("rotation_euler", frame=f)
        k += 1


def closed_eyes(P, on, f=None):
    """Sleepy lids: swap the open eyes for the closed arcs, keep the neutral mouth/brows."""
    for sd in "LR":
        vis(bpy.data.objects[f"{P}_Eye_{sd}"], not on, f)
        vis(bpy.data.objects[f"{P}_EyeArc_Ketawa_{sd}"], on, f)


def hide_head(P, f=None):
    """POV shots: the camera sits where the head is."""
    for ob in bpy.data.objects[f"{P}_Head"].children_recursive:
        if ob.type != "EMPTY":
            vis(ob, False, f)


def reach(P, sd, target, hint):
    """Two-joint IK in pure math: shoulder XYZ + elbow X so that Hand_<sd> lands on the world point `target`.
    `hint` = (shoulder euler, elbow euler) to stay close to. Returns {Shoulder_x, Elbow_x} for a pose dict."""
    from mathutils import Euler
    bpy.context.view_layer.update()
    sp = bpy.data.objects[f"{P}_Spine"].matrix_world.copy()
    so = bpy.data.objects[f"{P}_Shoulder_{sd}"].location.copy()
    eo = bpy.data.objects[f"{P}_Elbow_{sd}"].location.copy()
    ho = bpy.data.objects[f"{P}_Hand_{sd}"].location.copy()
    tgt = Vector(target)
    h = [*hint[0], hint[1][0]]

    def dist(v):
        m = (sp @ Matrix.Translation(so) @ Euler(v[:3]).to_matrix().to_4x4() @ Matrix.Translation(eo)
             @ Euler((v[3], 0, 0)).to_matrix().to_4x4())
        return (m @ ho - tgt).length

    def cost(v):
        lim = max(0.0, v[3]) + max(0.0, -2.5 - v[3])
        return dist(v) + 0.004 * sum((a - b) ** 2 for a, b in zip(v, h)) + lim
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


BOARD_LINES = ("FISIKA - BAB 3", "Gaya = m x a", "Usaha = F x s", "Daya = W / t", "PR hal. 47")


def board_text():
    """Replace the anonymous marker strokes with readable handwriting, so 'tulisannya geser' is obvious."""
    bpy.context.view_layer.update()
    strokes = sorted([o for o in bpy.data.objects if o.name.startswith("SET_Board_Stroke")], key=lambda o: o.name)
    top = strokes[0].matrix_world.translation.copy()
    m = C.make_clay_mat("BOARD_Ink", (0.03, 0.05, 0.16), 0.6, 0.0, 0.0)
    out = []
    for i, (o, body) in enumerate(zip(strokes, BOARD_LINES)):
        vis(o, False)
        t = C.text_obj(f"BOARD_Text{i}", body, (top.x - 0.46, top.y - 0.004, top.z + 0.02 - i * 0.175), (R(90), 0, 0),
                       0.17, m, bpy.context.scene.collection, extrude=0.0008, align="LEFT")
        t.data.font = bpy.data.fonts.load(r"C:\Windows\Fonts\segoeprb.ttf", check_existing=True)
        out.append(t)
    return out, Vector((top.x + 0.24, top.y, top.z - 0.33))


# ---------------------------------------------------------------- camera
def look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def camera(name="CAM_Shot", lens=35):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_start = 0.01
    cam = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    return cam


def cam_key(cam, f, loc, target, lens=None, roll=0.0):
    prev = cam.rotation_euler.copy() if cam.animation_data else None
    cam.location = loc
    look_at(cam, target)
    if roll:
        cam.rotation_euler.rotate_axis("Z", R(roll))
    if prev is not None:
        e = cam.rotation_euler.copy()
        e.make_compatible(prev)                 # shortest turn from the previous key (no euler wrap spin)
        cam.rotation_euler = e
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)
    if lens is not None:
        cam.data.lens = lens
        cam.data.keyframe_insert("lens", frame=f)


def cut_cams(cams):
    """cams: [(f_start, cam)]: timeline markers bound to cameras = hard cuts inside one shot file."""
    sc = bpy.context.scene
    for f, cam in cams:
        mk = sc.timeline_markers.new(f"cut_{f}", frame=f)
        mk.camera = cam
    sc.camera = cams[0][1]


def dof(cam, target_obj=None, dist=None, fstop=2.0):
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = fstop
    if target_obj is not None:
        cam.data.dof.focus_object = target_obj
    if dist is not None:
        cam.data.dof.focus_distance = dist


def handheld(cam, f0, f1, amp=0.004, rot=0.25, seed=1, step=12):
    rng = random.Random(seed)
    base_l = cam.location.copy()
    base_r = cam.rotation_euler.copy()
    for f in range(f0, f1 + 1, step):
        cam.location = base_l + Vector((rng.uniform(-amp, amp), rng.uniform(-amp, amp), rng.uniform(-amp, amp)))
        cam.rotation_euler = (base_r.x + R(rng.uniform(-rot, rot)), base_r.y, base_r.z + R(rng.uniform(-rot, rot)))
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)


def save(sh):
    p = SCENES / f"shot_{sh.sid}.blend"
    bpy.ops.file.pack_all()          # textures + Windows fonts travel inside the .blend (Vast.ai = Linux)
    bpy.ops.wm.save_as_mainfile(filepath=str(p), compress=True)
    b1 = p.with_suffix(".blend1")
    if b1.exists():
        b1.unlink()
    print(f"[shot] saved {p.name} {sh.f0}-{sh.f1}", flush=True)


# ---------------------------------------------------------------- common setups
def maneh_bed_gaming(sh, phone_img="ui_game.png", glow=4.0, eyebag_lvl=1, pose=SIT_PHONE):
    add_room("night")
    add_props()
    jacket_on_chair()
    clock(3, 0)
    add_cast({"MANEH": (*BED_SEAT, 90)})
    eyebag("MANEH", eyebag_lvl)
    pose_at("MANEH", pose, sh.f0)
    BC.apply_pose  # noqa: B018 (API kept in sync with foto-bertiga)
    ph = phone_in_hands("MANEH", sh.f0, glow)
    phone_screen(phone_img, strength=1.6)
    return ph


def build_jule_room(origin=(30.0, 0.0, 0.0), chair=True):
    """Small corner of Jule's room (only what a medium close-up sees): pastel wall, pink LED, shelf, plush, poster."""
    col = bpy.data.collections.new("SET_JuleCorner")
    bpy.context.scene.collection.children.link(col)
    ox, oy, oz = origin
    root = C.empty("JULE_Corner_Root", origin, None, col, size=0.3)
    m_wall = C.make_surface_mat("JR_Wall", (0.42, 0.30, 0.48), 0.85, "plaster")
    m_led = C.make_emit_mat("JR_LED_Pink", (1.0, 0.25, 0.65), strength=7.0)
    m_led2 = C.make_emit_mat("JR_LED_Cyan", (0.2, 0.85, 1.0), strength=5.0)
    m_wood = C.make_surface_mat("JR_Wood", (0.75, 0.6, 0.45), 0.6, "wood")
    m_plush = C.make_clay_mat("JR_Plush", (0.95, 0.75, 0.55), 0.9)
    m_plush2 = C.make_clay_mat("JR_Plush2", (0.55, 0.8, 0.95), 0.9)
    m_poster = C.make_clay_mat("JR_Poster", (0.25, 0.2, 0.45), 0.7)
    m_star = C.make_emit_mat("JR_Star", (1.0, 0.85, 0.4), strength=3.0)
    m_chair = C.make_clay_mat("JR_Chair", (0.95, 0.95, 0.97), 0.5)
    C.box("JR_WallBack", (0, 0.9, 1.4), (3.0, 0.1, 2.8), m_wall, col, root, bevel=0)
    C.box("JR_WallSide", (-1.2, 0.0, 1.4), (0.1, 2.0, 2.8), m_wall, col, root, bevel=0)
    C.box("JR_Floor", (0, -0.6, -0.04), (3.4, 3.2, 0.06), C.make_surface_mat("JR_FloorMat", (0.34, 0.24, 0.38), 0.8, "plaster"),
          col, root, bevel=0)
    C.box("JR_LED_Top", (0, 0.84, 2.1), (2.8, 0.02, 0.025), m_led, col, root, bevel=0)
    C.box("JR_LED_Side", (-1.14, 0.0, 2.1), (0.02, 1.8, 0.025), m_led2, col, root, bevel=0)
    C.box("JR_Shelf", (0.45, 0.78, 1.45), (0.8, 0.2, 0.03), m_wood, col, root, bevel=0.004)
    C.sphere("JR_PlushBody", (0.3, 0.78, 1.56), (0.08, 0.07, 0.08), m_plush, root, col, subsurf=1)
    C.sphere("JR_PlushHead", (0.3, 0.76, 1.67), (0.065, 0.06, 0.06), m_plush, root, col, subsurf=1)
    for sx in (-1, 1):
        C.sphere(f"JR_PlushEar{sx}", (0.3 + sx * 0.045, 0.76, 1.73), (0.02, 0.015, 0.025), m_plush, root, col, subsurf=1)
    C.sphere("JR_Plush2", (0.62, 0.78, 1.55), (0.07, 0.06, 0.07), m_plush2, root, col, subsurf=1)
    C.box("JR_Poster", (-0.55, 0.84, 1.55), (0.45, 0.01, 0.62), m_poster, col, root, bevel=0.002)
    for i, (px, pz) in enumerate(((-0.65, 1.7), (-0.45, 1.45), (-0.6, 1.35), (-0.42, 1.72))):
        C.sphere(f"JR_PosterStar{i}", (px, 0.83, pz), (0.025, 0.005, 0.025), m_star, root, col, subsurf=0)
    # pastel gaming chair back behind Jule
    if chair:
        C.box("JR_ChairBack", (0, 0.35, 0.95), (0.5, 0.09, 0.75), m_chair, col, root, bevel=0.05)
        C.box("JR_ChairHead", (0, 0.35, 1.38), (0.34, 0.1, 0.15), m_chair, col, root, bevel=0.05)
        C.box("JR_ChairSeat", (0, 0.05, 0.45), (0.5, 0.5, 0.09), m_chair, col, root, bevel=0.04)
    # lights
    for nm, loc, tgt, e, colr in (("JR_Key", (0.9, -1.4, 1.7), (0, 0.1, 1.1), 60, (1.0, 0.7, 0.85)),
                                  ("JR_Rim", (-1.0, 0.7, 2.0), (0, 0.1, 1.2), 80, (0.3, 0.8, 1.0)),
                                  ("JR_Fill", (-0.3, -2.0, 1.2), (0, 0.3, 1.0), 15, (0.6, 0.5, 0.9))):
        li = bpy.data.lights.new(nm, "AREA")
        li.energy = e
        li.color = colr
        li.size = 1.0
        ob = bpy.data.objects.new(nm, li)
        ob.location = (ox + loc[0], oy + loc[1], oz + loc[2])
        ob.rotation_euler = (Vector((ox + tgt[0], oy + tgt[1], oz + tgt[2])) - ob.location).to_track_quat("-Z", "Y").to_euler()
        col.objects.link(ob)
    return root


# ---------------------------------------------------------------- shots
def S01(sh):
    """Hook: phone-lit close-up of Maneh at 03:00, jacket on the chair = dark out-of-focus shape at frame edge.
    Cut at 196 -> clock ECU 03:00 with ticking second hand."""
    new_scene(sh)
    maneh_bed_gaming(sh, "ui_game.png", glow=14.0)
    bpy.data.objects["LGT_NightFill"].data.energy = 60
    expr_f = sh.f0
    BC.set_expression("MANEH", "neutral", expr_f)
    thumb_taps("MANEH", sh.f0, sh.f1)
    head = head_c("MANEH")
    cut = 196
    camA = camera("CAM_S01_Face", 85)
    cam_key(camA, sh.f0, head + Vector((1.55, -0.45, -0.12)), head + Vector((0, 0, -0.1)), 75)
    cam_key(camA, cut - 1, head + Vector((1.42, -0.41, -0.11)), head + Vector((0, 0, -0.09)), 78)   # slow push-in
    dof(camA, bpy.data.objects["MANEH_Head"], fstop=1.6)
    camB = camera("CAM_S01_Clock", 40)
    clk = bpy.data.objects["CLOCK_Root"].matrix_world.translation
    cam_key(camB, cut, clk + Vector((0.18, -0.75, -0.22)), clk, 40)
    cam_key(camB, sh.f1, clk + Vector((0.14, -0.6, -0.17)), clk, 42)
    clock(3, 0, 12, cut, sh.f1)
    cut_cams([(sh.f0, camA), (cut, camB)])


def S02(sh):
    """Phone insert ui_game_vc (Jule's voice bubble pulsing) -> cut 421 to Jule grinning in her room."""
    new_scene(sh)
    ph = maneh_bed_gaming(sh, "ui_game_vc.png", glow=5.0)
    thumb_taps("MANEH", sh.f0, 420)
    hide_head("MANEH")                       # POV: nose/cheek were covering the screen
    screen_pulse(sh.f0, 420)
    cut = 421
    bpy.context.view_layer.update()
    pc = ph.matrix_world.translation
    n = (ph.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
    camA = camera("CAM_S02_Screen", 18)        # eye-POV onto the screen (camera sits in front of the nose)
    cam_key(camA, sh.f0, pc + n * 0.19 + Vector((0, 0.02, 0)), pc, 18)
    cam_key(camA, cut - 1, pc + n * 0.16 + Vector((0, 0.015, 0)), pc, 18)
    # Jule
    origin = Vector((30.0, 0.0, 0.0))
    build_jule_room(tuple(origin))
    append(ASSETS / "characters_begadang.blend", ["CHR_jule"])
    jr = bpy.data.objects["JULE_Root"]
    jr.location = origin + Vector((0, 0.08, 0.0))
    BC.set_expression("JULE", "neutral")
    eyebag("JULE", 1)
    pose_at("JULE", dict(SIT_PHONE, **{"Head": (R(8), 0, R(-6))}), sh.f0)
    BC.set_expression("JULE", "ketawa", cut)
    jhead = head_c("JULE")
    camB = camera("CAM_S02_Jule", 35)
    cam_key(camB, cut, jhead + Vector((0.25, -1.55, 0.0)), jhead + Vector((0, 0, -0.2)), 35)
    cam_key(camB, sh.f1, jhead + Vector((0.2, -1.35, 0.0)), jhead + Vector((0, 0, -0.18)), 35)
    # Jule's phone: duplicate of Maneh's phone hierarchy is not needed; a simple glowing slab in her hands
    mid = hands_mid("JULE")
    m_ph = C.make_emit_mat("JR_PhoneGlow", (0.7, 0.8, 1.0), strength=2.0)
    jp = C.box("JULE_Phone", tuple(mid + Vector((0, -0.02, 0.03))), (0.15, 0.01, 0.072), m_ph, bpy.context.scene.collection,
               None, bevel=0.004, rot=(R(-35), 0, 0))
    li = bpy.data.lights.new("JULE_PhoneLight", "POINT")
    li.energy = 3.0
    li.color = (0.75, 0.85, 1.0)
    lo = bpy.data.objects.new("JULE_PhoneLight", li)
    lo.location = mid + Vector((0, -0.12, 0.08))
    lo.visible_camera = False
    bpy.context.scene.collection.objects.link(lo)
    cut_cams([(sh.f0, camA), (cut, camB)])
    jp.name = "JULE_Phone"


def S03A(sh):
    """'Gas.' thumb taps GAS -> cut 661: over-the-shoulder time-lapse, window night blue -> grey dawn,
    jacket on the chair as a silhouette against the window."""
    new_scene(sh)
    ph = maneh_bed_gaming(sh, "ui_game_gas.png", glow=5.0)
    cut = 661
    thumb_taps("MANEH", sh.f0, cut - 1, every=10, amp=5)
    pose_at("MANEH", SIT_PHONE, cut - 1)
    hide_head("MANEH", sh.f0)
    for ob in bpy.data.objects["MANEH_Head"].children_recursive:      # back on for the over-the-shoulder cut
        if ob.type != "EMPTY":
            vis(ob, ob.get("expr", "neutral") == "neutral" and ob.get("fx") in (None, "headset", "eyebag1"), cut)
    bpy.context.view_layer.update()
    pc = ph.matrix_world.translation
    n = (ph.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
    camA = camera("CAM_S03A_Gas", 18)
    cam_key(camA, sh.f0, pc + n * 0.17 + Vector((0, 0.0, 0)), pc, 18)
    cam_key(camA, cut - 1, pc + n * 0.13 + Vector((0, -0.005, 0)), pc + Vector((0, -0.01, 0)), 18)   # push toward GAS
    head = head_c("MANEH")
    for ob in ph.children_recursive:              # out of sight behind him in the second cut (its glow light stays)
        if ob.type == "MESH":
            vis(ob, True, sh.f0)
            vis(ob, False, cut)
    pose_at("MANEH", SIT_PHONE_LOW, cut)
    thumb_taps("MANEH", cut, sh.f1, every=10, amp=5, pose=SIT_PHONE_LOW)
    camB = camera("CAM_S03A_Window", 30)
    win = bpy.data.objects["ANCHOR_Window"].matrix_world.translation
    cam_key(camB, cut, head + Vector((-0.75, 0.5, 0.42)), win + Vector((0, 0, -0.45)), 28)
    cam_key(camB, sh.f1, head + Vector((-0.68, 0.46, 0.38)), win + Vector((0, 0, -0.45)), 29)
    # time-lapse: sky + world + fill brighten, moon fades
    sky(NIGHT_SKY, 1.2, cut)
    sky(DAWN_SKY, 3.2, sh.f1 - 20)
    for nm, a, b in (("LGT_NightFill", 25, 140), ("LGT_Moon", 90, 20), ("LGT_MoonRim", 150, 40), ("LGT_LED", 30, 12)):
        key_energy(nm, cut, a)
        key_energy(nm, sh.f1 - 20, b)
    clock(3, 0)
    cut_cams([(sh.f0, camA), (cut, camB)])


def S03B(sh):
    """Alarm phone vibrating on the nightstand (ui_alarm), dawn light. Maneh slowly turns his head: 'Lah... udah isuk?'"""
    new_scene(sh)
    add_room("night")
    add_props()
    jacket_on_chair()
    clock(5, 0)            # same as the alarm on the phone
    sky(DAWN_SKY, 3.2)
    for nm, e in (("LGT_NightFill", 230), ("LGT_Moon", 20), ("LGT_MoonRim", 40), ("LGT_LED", 12)):
        bpy.data.objects[nm].data.energy = e
    add_cast({"MANEH": (*BED_SEAT, 90)})
    eyebag("MANEH", 1)
    pose_at("MANEH", SIT_REST, sh.f0)
    turn = sh.F(0.42)
    pose_at("MANEH", SIT_REST, turn)
    pose_at("MANEH", dict(SIT_REST, **{"Head": (R(10), 0, R(42)), "Spine": (R(8), 0, R(8))}), turn + 70)
    BC.set_expression("MANEH", "neutral", sh.f0)
    # alarm phone lying screen-up on the nightstand
    ns = bpy.data.objects["ANCHOR_Nightstand"].matrix_world.translation
    base = ns + Vector((0.0, -0.05, 0.006))
    ph = place_phone(base, (0, 0, 1), (0.3, 1, 0), glow=2.5)
    phone_screen("ui_alarm.png", strength=1.9)
    rng = random.Random(3)
    base_rot = ph.rotation_euler.copy()
    for f in range(sh.f0, sh.f1 + 1, 3):
        buzz = (f // 45) % 2 == 0           # buzz 0.75 s, pause 0.75 s
        j = 0.003 if buzz else 0.0
        ph.location = base + Vector((rng.uniform(-j, j), rng.uniform(-j, j), 0))
        ph.rotation_euler = (base_rot.x, base_rot.y, base_rot.z + (R(rng.uniform(-1.2, 1.2)) if buzz else 0))
        ph.keyframe_insert("location", frame=f)
        ph.keyframe_insert("rotation_euler", frame=f)
    cam = camera("CAM_S03B", 24)
    head = head_c("MANEH")
    tgt = base.lerp(head, 0.5)
    c0 = Vector((0.45, 1.25, 0.95))
    cam_key(cam, sh.f0, c0, tgt, 24)
    cam_key(cam, sh.f1, c0 + Vector((-0.05, 0.02, 0.01)), tgt + Vector((-0.02, 0, 0.02)), 25)
    dof(cam, dist=(c0 - base).length, fstop=4.0)
    key(cam.data.dof, "focus_distance", turn, (c0 - base).length)
    key(cam.data.dof, "focus_distance", turn + 50, (c0 - head).length)


def towel(col, hp):
    m = C.make_clay_mat("TW_Towel", (0.45, 0.75, 0.85), 0.95, 0.0, 0.2)
    t = C.shell_from_ellipsoid("MANEH_Towel", (0, 0.015, 0.215), (0.232, 0.212, 0.238),
                               lambda x, y, z: z > 0.33 or (y > 0.08 and z > 0.14), 0.028, m, hp, col, subsurf=2)
    C.box("MANEH_TowelTail", (0, 0.205, 0.12), (0.26, 0.035, 0.22), m, col, hp, bevel=0.03)
    return t


def S04(sh):
    """Montage (morning light): towel on head (996) -> grab bag (1101) -> run for the door (1201). Whip-pans at cuts."""
    new_scene(sh)
    add_room("morning")
    add_props()
    jacket_on_chair()
    clock(6, 40)
    add_cast({"MANEH": (-0.6, 0.05, 0.0, 0)})
    eyebag("MANEH", 1)
    BC.set_fx("MANEH", "headset", False)
    hp = bpy.data.objects["MANEH_Head"]
    tw = towel(bpy.context.scene.collection, hp)
    tail = bpy.data.objects["MANEH_TowelTail"]
    hide_tree(bpy.data.objects["PHONE_Root"], False)
    c1, c2, c3 = sh.f0, 1101, 1201
    # --- cut 1: towel rub, droopy
    rub = {"Spine": (R(6), 0, 0), "Head": (R(10), 0, 0),
           "Shoulder_R": (R(-150), 0, R(25)), "Elbow_R": (R(-70), 0, 0),
           "Shoulder_L": (R(-140), 0, R(-25)), "Elbow_L": (R(-70), 0, 0)}
    for k, f in enumerate(range(c1, c2, 10)):
        d = R(10) * (1 if k % 2 else -1)
        pose_at("MANEH", dict(rub, **{"Head": (R(10), 0, d * 0.5), "Shoulder_R": (R(-150) + d, 0, R(25)),
                                      "Shoulder_L": (R(-140) - d, 0, R(-25))}), f)
    camA = camera("CAM_S04_Towel", 40)
    hc = head_c("MANEH")
    cam_key(camA, c1, hc + Vector((0.35, -1.25, -0.05)), hc + Vector((0, 0, -0.1)), 40)
    cam_key(camA, c2 - 8, hc + Vector((0.3, -1.1, -0.05)), hc + Vector((0, 0, -0.1)), 40)
    cam_key(camA, c2 - 1, hc + Vector((0.3, -1.1, -0.05)), hc + Vector((1.2, 0, -0.3)), 40)   # whip out
    for f in (c1, c2 - 1):
        vis(tw, True, f)
        vis(tail, True, f)
    vis(tw, False, c2)
    vis(tail, False, c2)
    # --- cut 2: grab the bag
    bag = bpy.data.objects["BAG_School"]
    bag_loc = bag.location.copy()
    root = bpy.data.objects["MANEH_Root"]
    root_pos2 = Vector((bag_loc.x, bag_loc.y - 0.38, 0))
    # cut 1 holds its own placement until the cut (otherwise cut-2 keys leak back into cut 1)
    for f in (c1, c2 - 1):
        key(root, "location", f, Vector((-0.6, 0.05, 0.0)))
        key(root, "rotation_euler", f, (0, 0, 0))
    key(root, "location", c2, root_pos2)
    key(root, "rotation_euler", c2, (0, 0, R(180)))      # facing +Y, toward the bag
    reach = {"Spine": (R(32), 0, 0), "Head": (R(-10), 0, 0), "Shoulder_R": (R(-45), 0, R(-10)), "Elbow_R": (R(-15), 0, 0),
             "Shoulder_L": (R(10), 0, R(8))}
    pose_at("MANEH", "idle", c2)
    pose_at("MANEH", reach, c2 + 22)
    grab = c2 + 34
    pose_at("MANEH", reach, grab)
    carry = {"Spine": (R(-4), 0, 0), "Shoulder_R": (R(-95), 0, R(-35)), "Elbow_R": (R(-40), 0, 0), "Shoulder_L": (R(20), 0, 0)}
    pose_at("MANEH", carry, grab + 18)
    key(bag, "location", grab, bag_loc)
    key(bag, "rotation_euler", c3 - 1, bag.rotation_euler.copy())
    key(root, "location", grab + 18, root_pos2)
    key(root, "rotation_euler", grab + 18, (0, 0, R(180)))
    key(root, "rotation_euler", c3 - 6, (0, 0, R(318)))
    sc = bpy.context.scene
    for f in range(grab, c3, 3):                 # the bag hangs from the right hand (grab -> swing -> turn)
        sc.frame_set(f)
        h = bpy.data.objects["MANEH_Hand_R"].matrix_world.translation.copy()
        t = min(1.0, (f - grab) / 10)
        key(bag, "location", f, bag_loc.lerp(h + Vector((0, 0, -0.2)), t))
    camB = camera("CAM_S04_Bag", 30)
    cam_key(camB, c2, bag_loc + Vector((1.55, -0.45, 0.95)), bag_loc + Vector((0, -0.2, 0.45)), 28)
    cam_key(camB, grab + 18, bag_loc + Vector((1.5, -0.5, 1.0)), bag_loc + Vector((0, -0.25, 0.6)), 28)
    cam_key(camB, c3 - 8, bag_loc + Vector((1.5, -0.5, 1.0)), bag_loc + Vector((0, -0.25, 0.6)), 28)
    cam_key(camB, c3 - 1, bag_loc + Vector((1.5, -0.5, 1.0)), bag_loc + Vector((-0.8, -1.5, 0.6)), 28)  # whip
    # --- cut 3: run for the door (door swings open, gap light)
    door = bpy.data.objects["SET_Door"]
    hinge = C.empty("SET_DoorHinge", (-1.99, -1.72, 0.0), None, bpy.context.scene.collection)
    bpy.context.view_layer.update()
    mw = door.matrix_world.copy()
    door.parent = hinge
    door.matrix_world = mw
    key(hinge, "rotation_euler", c3, (0, 0, 0))
    key(hinge, "rotation_euler", c3 + 40, (0, 0, R(-80)))
    p0 = Vector((-0.3, 0.2, 0))
    p1 = Vector((-1.55, -1.2, 0))
    key(root, "location", c3, p0)
    key(root, "rotation_euler", c3, (0, 0, R(-42)))
    key(root, "location", sh.f1, p1)
    key(root, "rotation_euler", sh.f1, (0, 0, R(-45)))
    for k, f in enumerate(range(c3, sh.f1 + 1, 8)):
        a = R(35) * (1 if k % 2 else -1)
        pose_at("MANEH", dict(carry, **{"Spine": (R(14), 0, 0), "Leg_L": (a, 0, 0), "Leg_R": (-a, 0, 0),
                                        "Shoulder_L": (-a, 0, 0)}), f)
        key(root, "location", f, p0.lerp(p1, (f - c3) / (sh.f1 - c3)) + Vector((0, 0, 0.03 if k % 2 else 0)))
        key(bag, "location", f, root.location + Vector((0.15, 0.17, 1.02)))     # worn on the back
        key(bag, "rotation_euler", f, (R(6), 0, R(-42)))
    camC = camera("CAM_S04_Door", 24)
    cam_key(camC, c3, (0.9, 0.6, 1.45), (-0.4, -0.2, 0.9), 24)
    cam_key(camC, sh.f1, (0.7, 0.3, 1.4), (-1.7, -1.3, 1.0), 24)
    cut_cams([(c1, camA), (c2, camB), (c3, camC)])


def S05(sh):
    """Classroom POV at the board: chalk strokes drift/wave slowly; heavy-eyed head droop then snap."""
    new_scene(sh)
    append(CLASSROOM, ["SET_classroom_smp"], worlds=True)
    bpy.context.view_layer.update()
    seat = bpy.data.objects.get("SEAT_r3_c2_R")
    eye = (seat.matrix_world.translation if seat else Vector((-0.5, 0.0, 0.445))) + Vector((0, 0.0, 0.72))
    strokes, board = board_text()
    cam = camera("CAM_S05_POV", 40)
    droop = sh.F(0.62)
    snap = sh.F(0.86)
    cam_key(cam, sh.f0, eye, board, 40)
    cam_key(cam, droop, eye + Vector((0, 0.02, -0.03)), board + Vector((0, 0, -0.35)), 41)
    cam_key(cam, snap - 6, eye + Vector((0, 0.04, -0.06)), board + Vector((0, 0, -0.75)), 41)
    cam_key(cam, snap, eye, board + Vector((0, 0, 0.02)), 40)
    cam_key(cam, sh.f1, eye, board, 40)
    handheld(cam, sh.f0, droop - 1, amp=0.002, rot=0.12, seed=5, step=20)
    # chalk lines: slow sideways drift + wave, growing over the shot, settle back after the snap
    for i, o in enumerate(strokes):
        b = o.location.copy()
        for f in range(sh.f0, sh.f1 + 1, 8):
            t = (f - sh.f0) / sh.dur
            grow = min(1.0, t / 0.6) if f < snap else 0.15
            ph = f / 60.0 * 1.4 + i * 0.9
            o.location = b + Vector((math.sin(ph) * 0.09 * grow, 0, math.sin(ph * 1.7 + i) * 0.03 * grow))
            o.rotation_euler = (R(90), R(math.sin(ph * 0.8 + i) * 5.0 * grow), 0)
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)


# ---------------------------------------------------------------- helpers for S06-S10
def T(sec):
    """VO seconds -> absolute frame (60 fps, frame 1 = 0.00 s)."""
    return int(round(sec * 60)) + 1


def fx_key(P, fx, f, on):
    for ob in bpy.data.objects:
        if ob.get("chr") == P and ob.get("fx") == fx:
            vis(ob, on, f)


def eyebag_key(P, lvl, f):
    for k in (1, 2, 3):
        fx_key(P, f"eyebag{k}", f, k == lvl)


def blackout_card(cam, keys, dist=0.05):
    """Black card glued to the camera; keys = [(frame, opacity 0..1)] (eyes closing / opening)."""
    m = C.make_emit_mat("FX_Black", (0, 0, 0), strength=0.0, alpha=0.5)
    mx = next(n for n in m.node_tree.nodes if n.type == "MIX_SHADER")
    bpy.ops.mesh.primitive_plane_add(size=1.0)
    p = bpy.context.active_object
    p.name = "FX_Blackout"
    p.data.materials.append(m)
    p.scale = (0.2, 0.2, 1)
    p.parent = cam
    p.location = (0, 0, -dist)
    for f, a in keys:
        key_input(mx.inputs["Fac"], f, a)
    return p


def spot(name, loc, target, energy, color=(1.0, 0.97, 0.9), size=40, blend=0.5, soft=0.03):
    li = bpy.data.lights.new(name, "SPOT")
    li.energy = energy
    li.color = color
    li.spot_size = R(size)
    li.spot_blend = blend
    li.shadow_soft_size = soft
    ob = bpy.data.objects.new(name, li)
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(ob)
    return ob


def area(name, loc, target, energy, color=(1, 1, 1), size=1.0):
    li = bpy.data.lights.new(name, "AREA")
    li.energy = energy
    li.color = color
    li.size = size
    ob = bpy.data.objects.new(name, li)
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(ob)
    return ob


def jacket_world():
    bpy.context.view_layer.update()
    return bpy.data.objects["JAKET_Hood"].matrix_world.translation.copy()


def maneh_in_class():
    append(CLASSROOM, ["SET_classroom_smp"], worlds=True)
    bpy.context.view_layer.update()
    seat = bpy.data.objects["SEAT_r3_c2_R"].matrix_world.translation
    add_cast({"MANEH": (seat.x, seat.y + 0.02, seat.z - 0.39, 180)})   # faces +Y = the board
    BC.set_fx("MANEH", "headset", False)
    eyebag("MANEH", 1)
    return seat


SIT_DESK = dict(BC.POSES["sit"], **{"Shoulder_L": (R(-40), 0, R(-6)), "Elbow_L": (R(-50), 0, 0),
                                    "Shoulder_R": (R(-40), 0, R(6)), "Elbow_R": (R(-50), 0, 0)})


# ---------------------------------------------------------------- S06-S10
def S06(sh):
    """'Maneh ngucek mata' (lebay rub) -> 'normal lagi' POV board -> 'ah salah liat meureun' shrug."""
    new_scene(sh)
    seat = maneh_in_class()
    c2, c3 = T(29.05), T(29.95)
    rub = dict(SIT_DESK, **{"Head": (R(20), 0, 0), "Spine": (R(4), 0, 0)})
    hint = {"L": ((R(-125), 0, R(-25)), (R(-60), 0, 0)), "R": ((R(-125), 0, R(25)), (R(-60), 0, 0))}
    for k, f in enumerate(range(sh.f0, c2, 6)):              # knuckles circle on the closed eyes
        base = dict(rub, **{"Head": (R(20), 0, R(3) * (1 if k % 2 else -1))})
        pose_at("MANEH", base, f)
        bpy.context.view_layer.update()
        hm = bpy.data.objects["MANEH_Head"].matrix_world
        arms = {}
        for sd, sx in (("L", 1), ("R", -1)):
            a = k * 1.9 + (0 if sx > 0 else 2.2)
            tg = hm @ Vector((sx * 0.085 + 0.014 * math.cos(a), -0.262, 0.225 + 0.018 * math.sin(a)))
            arms.update(reach("MANEH", sd, tg, hint[sd]))
        pose_at("MANEH", dict(base, **arms), f)
    pose_at("MANEH", SIT_DESK, c2)
    pose_at("MANEH", SIT_DESK, c3)
    shrug = dict(SIT_DESK, **{"Head": (R(-4), 0, R(10)), "Spine": (R(-4), 0, 0),
                              "Shoulder_L": (R(-25), 0, R(40)), "Elbow_L": (R(-80), R(30), 0),
                              "Shoulder_R": (R(-25), 0, R(-40)), "Elbow_R": (R(-80), R(-30), 0)})
    pose_at("MANEH", shrug, c3 + 25)
    pose_at("MANEH", shrug, sh.f1 - 20)
    pose_at("MANEH", dict(shrug, **{"Shoulder_L": (R(-25), 0, R(30)), "Shoulder_R": (R(-25), 0, R(-30))}), sh.f1)
    BC.set_expression("MANEH", "neutral", sh.f0)
    closed_eyes("MANEH", True, sh.f0)
    BC.set_expression("MANEH", "neutral", c3)
    closed_eyes("MANEH", False, c3)
    BC.set_expression("MANEH", "ketawa", c3 + 30)
    hc = head_c("MANEH")
    camA = camera("CAM_S06_Rub", 45)
    cam_key(camA, sh.f0, hc + Vector((0.25, 1.35, 0.05)), hc + Vector((0, 0, -0.12)), 45)
    cam_key(camA, c2 - 1, hc + Vector((0.22, 1.2, 0.05)), hc + Vector((0, 0, -0.12)), 45)
    _, board = board_text()
    camB = camera("CAM_S06_Board", 40)
    eye = hc + Vector((0, 0.32, 0.04))           # just in front of the face (he faces +Y)
    cam_key(camB, c2, eye, board, 40)
    cam_key(camB, c3 - 1, eye, board, 40)
    camC = camera("CAM_S06_Shrug", 35)
    cam_key(camC, c3, hc + Vector((-0.3, 1.6, -0.05)), hc + Vector((0, 0, -0.25)), 35)
    cam_key(camC, sh.f1, hc + Vector((-0.27, 1.5, -0.05)), hc + Vector((0, 0, -0.25)), 35)
    cut_cams([(sh.f0, camA), (c2, camB), (c3, camC)])


def S07(sh):
    """Top-down: Maneh lying on the bed after school, phone above his face (ui_chat_mabar).
    Cut 'jadi malem itu...' (35.84 s): same framing, lights snap to night LED, eye bags lv2."""
    new_scene(sh)
    add_room("morning")
    add_props()
    jacket_on_chair()
    lie_root = (-1.38, 0.22, 0.66)
    add_cast({"MANEH": (*lie_root, 0)})
    r = bpy.data.objects["MANEH_Root"]
    r.location = lie_root
    r.rotation_euler = (R(-90), 0, R(0))
    BC.set_fx("MANEH", "headset", False)
    hold = {"Shoulder_L": (R(-75), 0, R(-12)), "Elbow_L": (R(-55), 0, R(-6)),
            "Shoulder_R": (R(-75), 0, R(12)), "Elbow_R": (R(-55), 0, R(6)), "Head": (R(-6), 0, 0),
            "Leg_L": (0, 0, R(4)), "Leg_R": (R(-8), 0, R(-4)), "Knee_R": (R(14), 0, 0)}
    pose_at("MANEH", hold, sh.f0)
    pose_at("MANEH", dict(hold, **{"Head": (R(-6), 0, R(6))}), sh.f1)
    mid = hands_mid("MANEH")
    hc = head_c("MANEH")
    n = (hc - mid).normalized()
    ph = place_phone(mid + n * 0.07, n, Vector((0, 1, 0)), glow=3.0)
    ph.scale = (1.45, 1.45, 1.45)
    phone_screen("ui_chat_mabar.png", strength=1.6)
    night = T(35.84)
    lights("morning", sh.f0)
    lights("morning", night - 1)
    lights("night", night)
    bpy.data.objects["BED_Simut"].location.y -= 0.35            # blanket pushed down to the legs
    ins = T(33.35)                                     # "Jule nge-chat": POV on the chat, then back to the top view
    for ob in bpy.data.objects["MANEH_Head"].children_recursive:
        if ob.type == "EMPTY":
            continue
        a = b = not ob.hide_render
        if ob.get("fx", "").startswith("eyebag"):
            a, b = ob["fx"][-1] == "1", ob["fx"][-1] == "2"          # bags lv1 in the afternoon, lv2 on night two
        for f, v in ((sh.f0, a), (ins - 1, a), (ins, False), (night - 1, False), (night, b)):
            vis(ob, v, f)
    camI = camera("CAM_S07_Chat", 27)
    bpy.context.view_layer.update()
    pc = ph.matrix_world.translation.copy()
    cam_key(camI, ins, pc + n * 0.33, pc, 30)
    cam_key(camI, night - 1, pc + n * 0.27, pc, 30)
    fill = bpy.data.objects["LGT_NightFill"].data
    key_energy("LGT_NightFill", night - 1, fill.energy)
    key_energy("LGT_NightFill", night, 60)
    constant(fill)
    cam = camera("CAM_S07_Top", 30)
    top = hc + Vector((0, -0.45, 0))
    cam_key(cam, sh.f0, top + Vector((0, -0.25, 1.75)), top, 30, roll=0)
    cam_key(cam, sh.f1, top + Vector((0, -0.2, 1.55)), top, 30, roll=0)
    cut_cams([(sh.f0, cam), (ins, camI), (night, cam)])


def S08A(sh):
    """Jam dua: over-the-shoulder gaming, then he glances up at the corner (41.46 s); focus racks to the jacket."""
    new_scene(sh)
    ph = maneh_bed_gaming(sh, "ui_game.png", glow=3.0, eyebag_lvl=2, pose=SIT_PHONE_LOW)
    clock(2, 0)
    glance = T(41.40)
    thumb_taps("MANEH", sh.f0, glance, pose=SIT_PHONE_LOW)
    pose_at("MANEH", SIT_PHONE_LOW, glance)
    pose_at("MANEH", dict(SIT_PHONE_LOW, **{"Head": (R(-4), 0, R(-8))}), glance + 18)
    pose_at("MANEH", dict(SIT_PHONE_LOW, **{"Head": (R(-4), 0, R(-8))}), sh.f1)
    hc = head_c("MANEH")
    jk = jacket_world()
    cam = camera("CAM_S08A_OTS", 35)
    c0 = hc + Vector((-0.75, 0.5, 0.36))
    cam_key(cam, sh.f0, c0, ph.matrix_world.translation.lerp(jk, 0.35), 32)
    cam_key(cam, glance, c0 + Vector((0.03, 0, 0)), ph.matrix_world.translation.lerp(jk, 0.4), 32)
    cam_key(cam, sh.f1, c0 + Vector((0.06, -0.02, 0.02)), ph.matrix_world.translation.lerp(jk, 0.75), 40)
    dof(cam, fstop=2.2)
    key(cam.data.dof, "focus_distance", glance, (c0 - ph.matrix_world.translation).length)
    key(cam.data.dof, "focus_distance", glance + 30, (c0 - jk).length)


def S08B(sh):
    """Slow dolly-in from the bed toward the chair: the hoodie reads as someone sitting with their back to you."""
    new_scene(sh)
    add_room("night")
    add_props()
    jacket_on_chair()
    for nm in ("LGT_NightFill",):
        bpy.data.objects[nm].data.energy = 12
    bpy.data.objects["LGT_MoonRim"].data.energy = 260      # rim on the 'shoulders'
    jk = jacket_world()
    cam = camera("CAM_S08B_Dolly", 35)
    cam_key(cam, sh.f0, (-0.75, 1.15, 1.32), jk + Vector((0, 0, -0.25)), 35)
    cam_key(cam, sh.f1, (-0.3, 1.08, 1.35), jk + Vector((0, 0, -0.22)), 37)
    handheld(cam, sh.f0, sh.f1, amp=0.003, rot=0.15, seed=8, step=18)


def S09(sh):
    """Torch on (46.32 s): POV beam hits the chair -> obviously just a jacket. Cut 'lega' (48.60 s): Maneh exhales."""
    new_scene(sh)
    ph = maneh_bed_gaming(sh, "ui_game.png", glow=2.5, eyebag_lvl=2)
    bpy.data.objects["LGT_NightFill"].data.energy = 12
    on, c2 = T(46.40), T(48.55)
    hc = head_c("MANEH")
    jk = jacket_world()
    src = hc + Vector((0.3, -0.1, -0.15))
    tor = spot("FX_Torch", src, jk + Vector((0, 0, -0.25)), 0.0, size=34, blend=0.35)
    key(tor.data, "energy", on - 1, 0.0)
    key(tor.data, "energy", on, 900.0)
    key(tor.data, "energy", sh.f1, 900.0)
    raise_ = dict(SIT_PHONE, **{"Shoulder_L": (R(-95), 0, R(-8)), "Shoulder_R": (R(-95), 0, R(8)),
                                "Elbow_L": (R(-20), 0, 0), "Elbow_R": (R(-20), 0, 0), "Head": (R(2), 0, 0)})
    pose_at("MANEH", SIT_PHONE, on - 20)
    pose_at("MANEH", raise_, on - 2)
    camA = camera("CAM_S09_POV", 30)
    cam_key(camA, sh.f0, hc + Vector((0.12, 0, 0.02)), jk + Vector((0, 0, -0.2)), 30)
    cam_key(camA, c2 - 1, hc + Vector((0.2, 0, 0.02)), jk + Vector((0, 0, -0.22)), 34)
    handheld(camA, sh.f0, on, amp=0.004, rot=0.3, seed=9, step=10)
    # relief: slump + exhale, lit by the torch spill bouncing off the room
    pose_at("MANEH", raise_, c2)
    slump = dict(SIT_REST, **{"Head": (R(-12), 0, R(4)), "Spine": (R(-8), 0, 0),
                              "Shoulder_L": (R(-70), 0, R(-6)), "Elbow_L": (R(-20), 0, 0),
                              "Shoulder_R": (R(-70), 0, R(6)), "Elbow_R": (R(-20), 0, 0)})
    pose_at("MANEH", slump, c2 + 30)
    BC.set_expression("MANEH", "neutral", sh.f0)
    BC.set_expression("MANEH", "ketawa", c2 + 20)
    bounce = area("FX_TorchBounce", hc + Vector((0.9, -0.2, 0.1)), hc, 0.0, (1.0, 0.95, 0.88), 0.8)
    key(bounce.data, "energy", on - 1, 0.0)
    key(bounce.data, "energy", on, 25.0)
    camB = camera("CAM_S09_Face", 50)
    cam_key(camB, c2, hc + Vector((1.1, -0.35, -0.05)), hc + Vector((0, 0, -0.08)), 50)
    cam_key(camB, sh.f1, hc + Vector((1.0, -0.32, -0.06)), hc + Vector((0, 0, -0.1)), 52)
    cut_cams([(sh.f0, camA), (c2, camB)])


def S10(sh):
    """Drowsy close-up, eyes close (black fade) 'gak karasa' -> eyes open on the jacket: hood tilted, sleeve moved,
    camera rolled 3 deg."""
    new_scene(sh)
    ph = maneh_bed_gaming(sh, "ui_game.png", glow=2.5, eyebag_lvl=2)
    bpy.data.objects["LGT_NightFill"].data.energy = 12
    close0, black, open_ = T(50.70), T(51.30), T(52.72)
    droop = dict(SIT_PHONE, **{"Head": (R(26), 0, R(6)), "Spine": (R(12), 0, 0),
                               "Shoulder_L": (R(-40), 0, R(-6)), "Shoulder_R": (R(-40), 0, R(6))})
    pose_at("MANEH", SIT_PHONE, sh.f0)
    pose_at("MANEH", droop, close0 + 20)
    pose_at("MANEH", droop, open_ - 1)
    pose_at("MANEH", SIT_PHONE, open_)        # eyes open = head back up (keeps the drooped head out of the POV)
    bpy.context.scene.frame_set(sh.f0)
    hc = head_c("MANEH")
    bpy.context.scene.frame_set(close0 + 20)
    hd = head_c("MANEH")                       # drooped head: the camera follows it down
    bpy.context.scene.frame_set(sh.f0)
    camA = camera("CAM_S10_Face", 60)
    cam_key(camA, sh.f0, hc + Vector((1.2, -0.3, -0.02)), hc + Vector((0, 0, -0.03)), 60)
    cam_key(camA, close0 - 25, hc + Vector((1.18, -0.3, -0.02)), hc + Vector((0, 0, -0.03)), 60)
    cam_key(camA, close0 + 20, hd + Vector((1.1, -0.28, -0.1)), hd + Vector((0, 0, -0.03)), 62)
    cam_key(camA, open_ - 1, hd + Vector((1.05, -0.26, -0.1)), hd + Vector((0, 0, -0.03)), 64)
    closed_eyes("MANEH", False, sh.f0)
    closed_eyes("MANEH", True, close0 - 45)      # heavy blink ...
    closed_eyes("MANEH", False, close0 - 37)
    closed_eyes("MANEH", True, close0 - 12)      # ... then shut
    # the jacket moves while the eyes are closed
    hood = bpy.data.objects["JAKET_Hood_Pivot"]
    slv = bpy.data.objects["JAKET_SleeveL_Pivot"]
    key(hood, "rotation_euler", black, (0, 0, 0))
    key(hood, "rotation_euler", black + 1, (R(-10), R(14), R(18)))
    key(slv, "rotation_euler", black, slv.rotation_euler.copy())
    key(slv, "rotation_euler", black + 1, (R(-35), R(-12), R(10)))
    jk = jacket_world()
    camB = camera("CAM_S10_POV", 32)
    eye = Vector((-0.5, BED_SEAT[1], 1.32))          # in front of his face (head centre x ~ -0.97)
    cam_key(camB, open_, eye, jk + Vector((0, 0, -0.22)), 32, roll=3)
    cam_key(camB, sh.f1, eye + Vector((0.08, 0, 0)), jk + Vector((0, 0, -0.2)), 36, roll=3)
    cut_cams([(sh.f0, camA), (open_, camB)])
    for cam, keys, seg in ((camA, [(sh.f0, 0.0), (close0, 0.0), (black, 1.0)], (sh.f0, open_ - 1)),
                           (camB, [(sh.f0, 1.0), (open_, 1.0), (open_ + 4, 0.55), (open_ + 8, 0.9), (open_ + 22, 0.0)],
                            (open_, sh.f1))):
        card = blackout_card(cam, keys)
        # each card only exists during its own camera's segment (the other camera can see it otherwise)
        vis(card, False, sh.f0 - 1 if seg[0] > sh.f0 else sh.f0 - 2)
        vis(card, seg[0] == sh.f0, sh.f0)
        vis(card, True, seg[0])
        vis(card, True, seg[1])
        if seg[1] < sh.f1:
            vis(card, False, seg[1] + 1)


# ---------------------------------------------------------------- helpers for S11-S16
LIE_ROOT = (-1.38, 0.22, 0.66)
LIE = {"Shoulder_L": (R(5), 0, 0), "Shoulder_R": (R(5), 0, 0), "Elbow_L": (R(-2), 0, 0),
       "Elbow_R": (R(-2), 0, 0), "Leg_R": (R(-4), 0, 0)}


def maneh_in_bed(sh, eyebag_lvl=2, cover=0.18, cover_to=None, lump=None):
    """Night room, Maneh on his back under the simut (no headset on: it slipped off under the blanket)."""
    add_room("night")
    add_props()
    jacket_on_chair()
    clock(2, 17)
    add_cast({"MANEH": (*LIE_ROOT, 0)})
    r = bpy.data.objects["MANEH_Root"]
    r.rotation_euler = (R(-90), 0, 0)
    BC.set_fx("MANEH", "headset", False)
    eyebag("MANEH", eyebag_lvl)
    pose_at("MANEH", LIE, sh.f0)
    simut_drape(cover, cover_to, lump)
    hs = bpy.data.objects["HEADSET_Root"]
    hs.scale = (2.4, 2.4, 2.4)                      # character-scale headset (chibi heads are big)
    hs.location = (HS_SPOT[0], HS_SPOT[1], 0.6)          # hidden until the reveal (S13)
    hs.rotation_euler = (R(80), R(10), R(-70))      # lying on its side at the simut edge, half under it
    return r


HS_SPOT = (-1.02, 1.17)          # where the headset lies under the blanket (S12) and is found (S13)


def _drape_z(x, y, lump):
    """Height of the blanket over the lying body (world x, y)."""
    prof = ((0.02, 0.03), (0.16, 0.26), (0.28, 0.31), (0.45, 0.25), (0.85, 0.28), (1.1, 0.33), (1.4, 0.335), (1.55, 0.325),
            (1.8, 0.325))
    top = prof[-1][1]
    for (y0, h0), (y1, h1) in zip(prof, prof[1:]):
        if y <= y1:
            t = max(0.0, (y - y0) / (y1 - y0))
            t = t * t * (3 - 2 * t)
            top = h0 + (h1 - h0) * t
            break
    dx = x + 1.38
    z = 0.545 + top / (1 + (abs(dx) / 0.38) ** 5)
    if lump:
        z += 0.10 * math.exp(-((x - lump[0]) ** 2 + (y - lump[1]) ** 2) / 0.012)
    z += 0.008 * math.sin(9 * y + 14 * dx) + 0.006 * math.sin(23 * dx - 7 * y)          # soft wrinkles
    over = abs(dx) - 0.50
    return z - (over * 2.6 if over > 0 else 0.0)                                       # hangs over the mattress side


def simut_drape(cover, cover_to=None, lump=None):
    """Draped blanket mesh (replaces the stiff BED_Simut slab in every shot where he lies under it).
    cover = extra reach toward the head (0.12 chest .. 0.24 nose). cover_to adds a shape key 'PULL' for the pull-up."""
    slab, sfold = bpy.data.objects["BED_Simut"], bpy.data.objects["BED_SimutFold"]
    hide_tree(slab, False)
    hide_tree(sfold, False)
    org = Vector((-1.38, 0.74, 0.60))
    nx, ny = 70, 90

    def build(name, mat, strip, lift):
        def co(cv):
            y1 = 1.36 + cv
            y0 = 0.04 if strip is None else y1 - strip
            out = []
            for j in range(ny):
                y = y0 + (y1 - y0) * j / (ny - 1)
                for i in range(nx):
                    x = -1.38 - 0.56 + 1.12 * i / (nx - 1)
                    out.append(tuple(Vector((x, y, _drape_z(x, y, lump) + lift)) - org))
            return out
        me = bpy.data.meshes.new(name)
        me.from_pydata(co(cover), [], [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i)
                                       for j in range(ny - 1) for i in range(nx - 1)])
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.materials.append(mat)
        o = bpy.data.objects.new(name, me)
        o.location = org
        bpy.context.scene.collection.objects.link(o)
        if cover_to is not None:
            o.shape_key_add(name="Basis")
            k = o.shape_key_add(name="PULL")
            for d, c in zip(k.data, co(cover_to)):
                d.co = c
        md = o.modifiers.new("Thick", "SOLIDIFY")
        md.thickness = 0.022
        md.offset = 1.0
        return o
    body = build("SIMUT_Drape", slab.data.materials[0], None, 0.0)
    fold = build("SIMUT_DrapeFold", sfold.data.materials[0], 0.10, 0.024)
    fold.parent = body
    fold.matrix_parent_inverse = Matrix.Translation(-org)
    return body, fold


def simut_glow(center, radius=0.17, color=(0.6, 0.25, 1.0)):
    """Light leaking through the cloth from a spot under the blanket. Returns the socket to keyframe."""
    nt = bpy.data.objects["SIMUT_Drape"].data.materials[0].node_tree
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    d = nt.nodes.new("ShaderNodeVectorMath")
    d.operation = "DISTANCE"
    d.inputs[1].default_value = center
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.interpolation_type = "SMOOTHERSTEP"
    for nm, v in (("From Min", 0.0), ("From Max", radius), ("To Min", 1.0), ("To Max", 0.0)):
        mr.inputs[nm].default_value = v
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(geo.outputs["Position"], d.inputs[0])
    nt.links.new(d.outputs["Value"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], mul.inputs[0])
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Emission Color"].default_value = (*color, 1)
    nt.links.new(mul.outputs["Value"], bsdf.inputs["Emission Strength"])
    mul.inputs[1].default_value = 0.0
    return mul.inputs[1]


def simut_cover(shift, f=None):
    """Pull the blanket up over the lying body; shift=extra reach toward the head (0.28 = up to the nose)."""
    s = bpy.data.objects["BED_Simut"]
    fold = bpy.data.objects["BED_SimutFold"]
    if "y0" not in s:
        s["y0"], fold["y0"] = s.location.y, fold.location.y
    s.scale = (1.0, 1.0, 2.2)
    s.location = (s.location.x, s["y0"] + shift, 0.80)
    fold.location = (fold.location.x, fold["y0"] + shift, 0.92)
    if f is not None:
        for o in (s, fold):
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("scale", frame=f)


def headset_glow(f, strength):
    m = bpy.data.materials["HS_Glow"]
    em = next(n for n in m.node_tree.nodes if n.type == "EMISSION")
    key_input(em.inputs["Strength"], f, strength)


def heartbeat_zoom(cam, f0, f1, lens, amp=3.0, period=48):
    """Lens 'thump' twice per beat (lub-dub) so the cut breathes with the CapCut heartbeat SFX."""
    for f in range(f0, f1 + 1, period):
        for df, l in ((0, lens), (5, lens + amp), (11, lens + amp * 0.3), (16, lens + amp * 0.8), (26, lens)):
            if f + df <= f1:
                cam.data.lens = l
                cam.data.keyframe_insert("lens", frame=f + df)


# ---------------------------------------------------------------- S11-S16
def S11(sh):
    """ECU cuts: jacket (blurred) thumping with the heartbeat -> clock second hand -> Maneh pulls the simut to his nose,
    eyes sliding toward the corner -> slow creep on the jacket ('makin dipikirin makin ngasieunin')."""
    new_scene(sh)
    maneh_in_bed(sh, cover=0.02, cover_to=0.17)
    c2, c3, c4 = T(57.0), T(58.06), T(60.36)
    jk = jacket_world()
    hc = head_c("MANEH")
    camA = camera("CAM_S11_Jacket", 45)
    pov = hc + Vector((0.55, -0.22, 0.42))          # past his cheek and the blanket edge
    cam_key(camA, sh.f0, pov, jk + Vector((0, 0, -0.2)), 45)
    cam_key(camA, c2 - 1, pov, jk + Vector((0, 0, -0.2)), 45)
    heartbeat_zoom(camA, sh.f0, c2 - 1, 45)
    dof(camA, dist=1.2, fstop=2.8)                   # focus short of the chair -> the jacket stays a soft shape
    camB = camera("CAM_S11_Clock", 60)
    clk = bpy.data.objects["CLOCK_Root"].matrix_world.translation
    cam_key(camB, c2, clk + Vector((0.1, -0.75, -0.15)), clk, 45)
    cam_key(camB, c3 - 1, clk + Vector((0.09, -0.68, -0.13)), clk, 47)
    clock(2, 17, 40, c2, c3)
    # Maneh pulls the simut up to the nose, then glances (head turn) toward the corner
    for nm in ("SIMUT_Drape", "SIMUT_DrapeFold"):        # up to the nose: eyes stay visible
        kb = bpy.data.objects[nm].data.shape_keys.key_blocks["PULL"]
        key(kb, "value", c3 + 8, 0.0)
        key(kb, "value", c3 + 50, 1.0)
    BC.set_expression("MANEH", "kaget", c3)
    pose_at("MANEH", LIE, c3)
    pose_at("MANEH", dict(LIE, **{"Head": (0, 0, R(-14))}), c3 + 70)
    pose_at("MANEH", dict(LIE, **{"Head": (0, 0, R(-14))}), c4 - 1)
    camC = camera("CAM_S11_Face", 50)
    cam_key(camC, c3, hc + Vector((0.08, -0.4, 0.78)), hc + Vector((0, 0.0, 0.15)), 45)       # from the foot side: head at frame top
    cam_key(camC, c4 - 1, hc + Vector((0.07, -0.36, 0.7)), hc + Vector((0, 0.0, 0.15)), 50)
    camD = camera("CAM_S11_Creep", 40)
    cam_key(camD, c4, pov, jk + Vector((0, 0, -0.22)), 40)
    cam_key(camD, sh.f1, pov + (jk - pov).normalized() * 0.35, jk + Vector((0, 0, -0.2)), 46)
    handheld(camD, c4, sh.f1, amp=0.003, rot=0.2, seed=11, step=14)
    cut_cams([(sh.f0, camA), (c2, camB), (c3, camC), (c4, camD)])


def S12(sh):
    """From the foot side of the bed: he is frozen under the simut up to his nose; when 'someone' calls (65.94 s) a spot
    under the cloth starts to glow and pulse. The headset itself stays hidden so the S14 twist is not given away."""
    new_scene(sh)
    maneh_in_bed(sh, cover=0.17, lump=HS_SPOT)
    bpy.data.objects["LGT_NightFill"].data.energy = 40
    BC.set_expression("MANEH", "kaget", sh.f0)
    call, under = T(65.90), T(67.74)
    pose_at("MANEH", dict(LIE, **{"Head": (0, 0, R(-10))}), call + 12)
    pose_at("MANEH", dict(LIE, **{"Head": (R(14), 0, R(16))}), call + 40)     # eyes turn to the lump
    g = simut_glow((HS_SPOT[0] + 0.03, HS_SPOT[1], 0.74), 0.17)
    spill = bpy.data.lights.new("FX_GlowSpill", "POINT")
    spill.color = (0.6, 0.25, 1.0)
    spill.shadow_soft_size = 0.1
    so = bpy.data.objects.new("FX_GlowSpill", spill)
    so.location = (HS_SPOT[0] + 0.12, HS_SPOT[1] - 0.02, 0.98)
    bpy.context.scene.collection.objects.link(so)
    key_input(g, sh.f0, 0.0)
    key_input(g, call - 1, 0.0)
    key(spill, "energy", call - 1, 0.0)
    for k, f in enumerate(range(call + 4, sh.f1 + 1, 22)):      # pulses with the voice, stronger on 'dari bawah simut'
        lv = (1.0 if k % 2 == 0 else 0.25) * (1.0 if f < under else 1.8)
        key_input(g, f, 0.55 * lv)
        key(spill, "energy", f, 1.5 * lv)
    s = bpy.data.objects["SIMUT_Drape"]
    rng = random.Random(12)
    base = s.location.copy()
    for f in range(sh.f0, sh.f1 + 1, 4):                        # he is shaking under the blanket
        a = 0.0015 if f < call else 0.004
        s.location = base + Vector((rng.uniform(-a, a), 0, rng.uniform(-a, a)))
        s.keyframe_insert("location", frame=f)
    cam = camera("CAM_S12_Low", 34)
    cam_key(cam, sh.f0, Vector((-0.42, 0.45, 1.82)), Vector((-1.27, 1.36, 0.78)), 32)
    cam_key(cam, call, Vector((-0.47, 0.52, 1.76)), Vector((-1.25, 1.36, 0.78)), 33)
    cam_key(cam, sh.f1, Vector((-0.55, 0.64, 1.66)), Vector((-1.20, 1.34, 0.78)), 35)


def S13(sh):
    """INNAMAA SYUDUDUU!! Maneh launches out of bed, simut flies (slow start, then snap), lands standing in shock."""
    new_scene(sh)
    r = maneh_in_bed(sh, cover=0.17, lump=HS_SPOT)
    hs = bpy.data.objects["HEADSET_Root"]
    for ob in [hs, *hs.children_recursive]:                     # uncovered only once the blanket is off
        vis(ob, False, sh.f0)
        vis(ob, True, sh.f0 + 30)
    bpy.data.objects["LGT_NightFill"].data.energy = 75
    slow_end, apex, land = sh.f0 + 20, sh.f0 + 42, sh.f0 + 62
    BC.set_expression("MANEH", "kaget", sh.f0)
    # root: lying -> airborne upright -> standing on the mattress
    key(r, "location", sh.f0, Vector(LIE_ROOT))
    key(r, "rotation_euler", sh.f0, (R(-90), 0, 0))
    key(r, "location", slow_end, Vector(LIE_ROOT) + Vector((0, 0, 0.06)))
    key(r, "rotation_euler", slow_end, (R(-80), 0, 0))
    key(r, "location", apex, Vector((-1.38, 0.95, 0.95)))
    key(r, "rotation_euler", apex, (R(-8), 0, R(25)))
    key(r, "location", land, Vector((-1.38, 0.95, 0.52)))
    key(r, "rotation_euler", land, (0, 0, R(40)))
    key(r, "location", sh.f1, Vector((-1.38, 0.95, 0.52)))
    pose_at("MANEH", LIE, slow_end)
    pose_at("MANEH", "shock", apex)
    pose_at("MANEH", dict(BC.POSES["shock"], **{"Leg_L": (R(-20), 0, 0), "Knee_L": (R(30), 0, 0)}), land)
    pose_at("MANEH", "shock", sh.f1)
    # simut thrown off toward the floor
    o = bpy.data.objects["SIMUT_Drape"]                          # the fold is parented to it
    b = o.location.copy()
    for f, off, rot in ((slow_end, (0, 0, 0.02), (0, 0, 0)), (apex, (0.55, -0.55, 0.62), (R(35), R(50), R(20))),
                        (land + 10, (1.0, -0.75, -0.42), (R(12), R(18), R(48)))):
        key(o, "location", f, b + Vector(off))
        key(o, "rotation_euler", f, rot)
    cam = camera("CAM_S13_Wide", 24)
    c0 = Vector((0.35, -0.6, 1.25))
    tgt = Vector((-1.3, 1.0, 0.95))
    cam_key(cam, sh.f0, c0, tgt, 26)
    cam_key(cam, slow_end, c0 + Vector((-0.05, 0.05, 0)), tgt, 26)
    cam_key(cam, apex, c0 + Vector((0.05, -0.08, 0.05)), tgt + Vector((0, 0, 0.15)), 24)
    bpy.context.scene.frame_set(land)
    hc = head_c("MANEH")
    cam_key(cam, land + 4, c0 + Vector((0.05, -0.08, 0.05)), tgt + Vector((0, 0, 0.12)), 24)
    d = (hc - c0).normalized()
    cam_key(cam, land + 16, hc - d * 1.25, hc + Vector((0, 0, -0.12)), 34)      # crash zoom on the shocked face
    cam_key(cam, sh.f1, hc - d * 1.15, hc + Vector((0, 0, -0.10)), 35)
    bpy.context.scene.frame_set(sh.f0)


def S14(sh):
    """'Ternyata headset nyelip di bawah simut' insert (headset glowing + phone ui_kalah) -> Jule marah in her room
    (WOI! 75.44 s) -> Maneh standing on the bed, flat stare."""
    new_scene(sh)
    add_room("night")
    add_props()
    jacket_on_chair()
    bpy.data.objects["LGT_NightFill"].data.energy = 45
    c2, c3 = T(73.84), T(76.50)
    # insert: blanket gone, headset + phone on the mattress
    for nm in ("BED_Simut", "BED_SimutFold"):
        hide_tree(bpy.data.objects[nm], False)
    hs = bpy.data.objects["HEADSET_Root"]
    hide_tree(hs, True)
    hs.scale = (2.4, 2.4, 2.4)
    hs.location = (-0.98, 1.50, 0.6)
    hs.rotation_euler = (R(80), R(10), R(-70))
    for k, f in enumerate(range(sh.f0, c2, 18)):
        headset_glow(f, 6.0 if k % 2 == 0 else 1.5)
    place_phone((-1.30, 1.04, 0.555), (0.1, -0.08, 1), (-0.59, -0.8, 0), glow=2.0).scale = (2.3, 2.3, 2.3)
    phone_screen("ui_kalah.png", strength=2.6)
    camA = camera("CAM_S14_Insert", 30)
    mid = Vector((-1.17, 1.22, 0.57))
    cam_key(camA, sh.f0, mid + Vector((0.66, -0.49, 0.80)), mid + Vector((0.02, 0.03, 0)), 30)
    cam_key(camA, T(72.9), mid + Vector((0.60, -0.44, 0.72)), mid, 30)
    ph_c = Vector((-1.30, 1.04, 0.555))
    cam_key(camA, c2 - 1, ph_c + Vector((0.27, -0.20, 0.50)), ph_c + Vector((0.01, 0.03, 0)), 30)     # settle on KALAH
    # Maneh standing on the bed (after the jump), flat stare
    add_cast({"MANEH": (-1.38, 0.95, 0.52, 40)})
    mr = bpy.data.objects["MANEH_Root"]
    key(mr, "location", sh.f0, (-1.38, -6.0, 0.52))       # off-set during the insert (his legs were in frame)
    key(mr, "location", c3 - 1, (-1.38, -6.0, 0.52))
    key(mr, "location", c3, (-1.38, 0.95, 0.52))
    constant(mr)
    BC.set_fx("MANEH", "headset", False)
    eyebag("MANEH", 2)
    pose_at("MANEH", "idle", sh.f0)
    pose_at("MANEH", dict(BC.POSES["idle"], **{"Head": (R(6), 0, R(-4)), "Shoulder_L": (0, 0, R(3)),
                                               "Shoulder_R": (0, 0, R(-3))}), c3)
    BC.set_expression("MANEH", "neutral", sh.f0)
    bpy.context.scene.frame_set(c3)           # evaluate him at his own cut (he is parked off-set before it)
    hc = head_c("MANEH")
    camC = camera("CAM_S14_Flat", 55)
    fwd = Vector((math.sin(R(40)), -math.cos(R(40)), 0))
    cam_key(camC, c3, hc + fwd * 1.3 + Vector((0, 0, -0.08)), hc + Vector((0, 0, -0.06)), 55)
    cam_key(camC, sh.f1, hc + fwd * 1.15 + Vector((0, 0, -0.08)), hc + Vector((0, 0, -0.06)), 58)
    # Jule angry in her corner
    origin = Vector((30.0, 0.0, 0.0))
    build_jule_room(tuple(origin))
    append(ASSETS / "characters_begadang.blend", ["CHR_jule"])
    jr = bpy.data.objects["JULE_Root"]
    jr.location = origin + Vector((0, 0.08, 0.0))
    eyebag("JULE", 2)
    BC.set_expression("JULE", "cemberut", c2)
    BC.set_expression("JULE", "marah", T(75.40))
    pose_at("JULE", dict(SIT_PHONE, **{"Head": (R(4), 0, 0)}), c2)
    yell = dict(SIT_PHONE, **{"Spine": (R(14), 0, 0), "Head": (R(-6), 0, 0),
                              "Shoulder_L": (R(-80), 0, R(-25)), "Shoulder_R": (R(-80), 0, R(25))})
    pose_at("JULE", yell, T(75.40))
    pose_at("JULE", dict(yell, **{"Head": (R(-10), 0, R(5))}), T(76.10))
    jhead = head_c("JULE")
    camB = camera("CAM_S14_Jule", 35)
    cam_key(camB, c2, jhead + Vector((0.2, -1.5, 0.0)), jhead + Vector((0, 0, -0.2)), 35)
    cam_key(camB, T(75.40), jhead + Vector((0.18, -1.25, 0.0)), jhead + Vector((0, 0, -0.18)), 35)
    cam_key(camB, T(75.46), jhead + Vector((0.12, -0.95, 0.0)), jhead + Vector((0, 0, -0.12)), 40)   # snap-in on WOI
    cam_key(camB, c3 - 1, jhead + Vector((0.12, -0.92, 0.0)), jhead + Vector((0, 0, -0.12)), 40)
    cut_cams([(sh.f0, camA), (c2, camB), (c3, camC)])


def S15(sh):
    """Split diorama: Jule (left, pink corner) | Maneh (right, purple room), both eye bags lv3, phones up.
    'Bilangnya sekali lagi' (81.98 s) Jule lifts one finger; 'nepi ka subuh' (83.64 s) both sides go dawn-grey."""
    new_scene(sh)
    col = bpy.context.scene.collection
    build_jule_room((0.0, 0.0, 0.0), chair=False)
    for o in list(bpy.data.objects):
        if o.name.startswith(("JR_Shelf", "JR_Plush")):
            vis(o, False)
    m_mwall = C.make_surface_mat("MR_Wall", (0.16, 0.16, 0.28), 0.86, "plaster")
    m_led = C.make_emit_mat("MR_LED", (0.55, 0.15, 1.0), strength=6.0)
    m_sky = C.make_emit_mat("MR_Sky", NIGHT_SKY, strength=1.2)
    m_frame = C.make_clay_mat("MR_Frame", (0.85, 0.85, 0.88), 0.6)
    C.box("MR_Wall", (0.75, 0.82, 1.4), (1.5, 0.06, 2.8), m_mwall, col, None, bevel=0)
    C.box("MR_LED", (0.75, 0.78, 2.1), (1.5, 0.02, 0.025), m_led, col, None, bevel=0)
    C.plane("MR_Sky", (0.95, 0.785, 1.45), (0.55, 0.5), m_sky, col, None, rot=(R(90), 0, 0))
    for nm, loc, sc in (("MR_WinT", (0.95, 0.775, 1.71), (0.6, 0.03, 0.03)), ("MR_WinB", (0.95, 0.775, 1.19), (0.6, 0.03, 0.03)),
                        ("MR_WinL", (0.665, 0.775, 1.45), (0.03, 0.03, 0.55)), ("MR_WinR", (1.235, 0.775, 1.45), (0.03, 0.03, 0.55)),
                        ("MR_WinM", (0.95, 0.775, 1.45), (0.02, 0.02, 0.5))):
        C.box(nm, loc, sc, m_frame, col, None, bevel=0.004)
    C.box("SPLIT_Line", (0.0, -1.2, 1.2), (0.008, 0.004, 3.0), C.make_emit_mat("SPLIT_White", (1, 1, 1), 2.0), col, None, bevel=0)
    m_pc = C.make_clay_mat("SPLIT_ChairPink", (0.95, 0.85, 0.92), 0.5)
    m_bc = C.make_clay_mat("SPLIT_ChairBlack", (0.06, 0.06, 0.07), 0.5)
    for x, m in ((-0.35, m_pc), (0.35, m_bc)):
        C.box(f"SPLIT_ChairBack{x}", (x, 0.35, 0.95), (0.5, 0.09, 0.75), m, col, None, bevel=0.05)
        C.box(f"SPLIT_ChairSeat{x}", (x, 0.05, 0.45), (0.5, 0.5, 0.09), m, col, None, bevel=0.04)
    for nm in ("JR_WallBack", "JR_WallSide", "MR_Wall"):        # taller walls: no black strip at the top of 9:16
        bpy.data.objects[nm].scale.z *= 1.5
    append(ASSETS / "characters_begadang.blend", ["CHR_maneh", "CHR_jule"])
    for P, x in (("JULE", -0.35), ("MANEH", 0.35)):
        r = bpy.data.objects[f"{P}_Root"]
        r.location = (x, 0.08, 0.0)
        r.rotation_euler = (0, 0, 0)
        eyebag(P, 3)
        BC.set_expression(P, "neutral")
        pose_at(P, SIT_PHONE, sh.f0)
    li = area("MR_Key", (1.4, -1.2, 1.6), (0.45, 0.1, 1.1), 35, (0.6, 0.35, 1.0), 1.0)
    area("SPLIT_Fill", (-0.2, -2.8, 1.5), (0.0, 0.0, 1.1), 30, (1.0, 0.9, 0.95), 1.5)
    phones = {}
    for P in ("JULE", "MANEH"):
        mid = hands_mid(P)
        m_ph = C.make_emit_mat(f"SPLIT_Phone_{P}", (0.7, 0.8, 1.0), strength=2.0)
        phones[P] = C.box(f"SPLIT_Phone_{P}", tuple(mid + Vector((0, -0.04, 0.03))), (0.2, 0.012, 0.095), m_ph, col, None,
                          bevel=0.004, rot=(R(-35), 0, 0))
    once, subuh = T(81.90), T(83.64)
    finger = dict(BC.POSES["jule_finger_up"], **{k: v for k, v in SIT_PHONE.items()
                                                  if k.startswith(("Leg", "Knee", "Pelvis", "Shoulder_L", "Elbow_L"))})
    pose_at("JULE", SIT_PHONE, once - 12)
    pose_at("JULE", finger, once)
    pose_at("JULE", finger, subuh)
    fx_key("JULE", "finger_up", sh.f0, False)
    fx_key("JULE", "finger_up", once, True)
    BC.set_expression("JULE", "neutral", sh.f0)
    BC.set_expression("JULE", "jule_pout", once)
    BC.set_expression("JULE", "ketawa", subuh)
    BC.set_expression("MANEH", "neutral", sh.f0)
    closed_eyes("MANEH", False, sh.f0)
    closed_eyes("MANEH", True, subuh)           # MANEH has no "cemberut" face set (it rendered without eyes)
    # dawn creeps in on both sides
    dawn = area("SPLIT_Dawn", (0.0, -2.2, 2.4), (0.0, 0.3, 1.0), 0.0, (0.85, 0.88, 1.0), 3.0)
    key(dawn.data, "energy", subuh - 1, 0.0)
    key(dawn.data, "energy", sh.f1, 140.0)
    em = next(n for n in m_sky.node_tree.nodes if n.type == "EMISSION")
    key_input(em.inputs["Color"], subuh - 1, (*NIGHT_SKY, 1))
    key_input(em.inputs["Color"], sh.f1, (*DAWN_SKY, 1))
    key_input(em.inputs["Strength"], sh.f1, 2.6)
    cam = camera("CAM_S15_Split", 35)
    cam_key(cam, sh.f0, (0.0, -3.05, 1.05), (0.0, 0.3, 0.98), 35)
    cam_key(cam, sh.f1, (0.0, -2.9, 1.05), (0.0, 0.3, 0.98), 35)


def S16(sh):
    """Flashback: board wobbling (classroom, far away) -> jacket silhouette in the dark -> ceiling light ON, half orbit
    around the chair: it's just a hoodie. Hold ~1 s silence at the end ('BUKAN HANTU' text in CapCut)."""
    new_scene(sh)
    add_room("night")
    add_props()
    jacket_on_chair()
    c2, c3 = T(86.90), T(88.20)
    # classroom far away (+60 X) for the board flashback
    append(CLASSROOM, ["SET_classroom_smp"])
    off = Vector((60.0, 0.0, 0.0))
    cls_objs = [o for o in bpy.data.objects if o.parent is None and any(
        c.name.startswith(("SET_", "PROP_")) and c.name not in ("SET_kamar",) for c in o.users_collection)
        and not o.name.startswith(("KAMAR", "SET_Wall", "SET_Door", "SET_Window"))]
    kam = bpy.data.objects.get("KAMAR_Root")
    for o in cls_objs:
        if o is kam or (kam and o in kam.children_recursive):
            continue
        o.location += off
    bpy.context.view_layer.update()
    strokes, board = board_text()
    for i, o in enumerate(strokes):
        b = o.location.copy()
        for f in range(sh.f0, c2 + 1, 6):
            ph = f / 60.0 * 2.2 + i
            o.location = b + Vector((math.sin(ph) * 0.1, 0, math.sin(ph * 1.6) * 0.035))
            o.keyframe_insert("location", frame=f)
    seat = bpy.data.objects.get("SEAT_r3_c2_R")
    eye = (seat.matrix_world.translation if seat else board + Vector((0, -5.0, -1.0))) + Vector((0, 0, 0.72))
    camA = camera("CAM_S16_Board", 40)
    cam_key(camA, sh.f0, eye, board, 40)
    cam_key(camA, c2 - 1, eye + (board - eye).normalized() * 0.4, board, 42, roll=-3)
    jk = jacket_world()
    camB = camera("CAM_S16_Silhouette", 35)
    cam_key(camB, c2, Vector((-0.75, 1.15, 1.32)), jk + Vector((0, 0, -0.25)), 35)
    cam_key(camB, c3 - 1, Vector((-0.55, 1.12, 1.33)), jk + Vector((0, 0, -0.25)), 36)
    # lights on: ceiling preset from c3, half orbit around the chair
    lights("night", sh.f0)
    lights("night", c3 - 1)
    lights("ceiling_on", c3)
    camC = camera("CAM_S16_Orbit", 30)
    ctr = jk + Vector((0, 0, -0.3))
    rad = 1.1
    for k in range(7):
        t = k / 6
        f = int(c3 + t * (sh.f1 - 60 - c3))
        a = R(-170 + 105 * (t * t * (3 - 2 * t)))           # bed side -> window side, stays inside the room (x < 2)
        cam_key(camC, f, ctr + Vector((math.cos(a) * rad, math.sin(a) * rad, 0.35)), ctr, 30)
    cam_key(camC, sh.f1, camC.location.copy(), ctr, 30)  # hold ~1 s
    cut_cams([(sh.f0, camA), (c2, camB), (c3, camC)])


# ---------------------------------------------------------------- inside the head (S17-S19)
STEX = SCENES / "tex"


def eye_mat(name, img_a, img_b=None):
    """Emissive screen: image A (optionally cross-faded to B via node 'MIX'), zoomable via node 'MAP'."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 1.3
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.name = "MAP"
    mp.inputs["Location"].default_value = (0, 0, 0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    ta = nt.nodes.new("ShaderNodeTexImage")
    ta.image = bpy.data.images.load(str(STEX / img_a), check_existing=True)
    ta.extension = "EXTEND"
    nt.links.new(mp.outputs["Vector"], ta.inputs["Vector"])
    col = ta.outputs["Color"]
    if img_b:
        tb = nt.nodes.new("ShaderNodeTexImage")
        tb.image = bpy.data.images.load(str(STEX / img_b), check_existing=True)
        tb.extension = "EXTEND"
        nt.links.new(mp.outputs["Vector"], tb.inputs["Vector"])
        mx = nt.nodes.new("ShaderNodeMix")
        mx.name = "MIX"
        mx.data_type = "RGBA"
        mx.inputs["Factor"].default_value = 0.0
        nt.links.new(ta.outputs["Color"], mx.inputs["A"])
        nt.links.new(tb.outputs["Color"], mx.inputs["B"])
        col = mx.outputs["Result"]
    nt.links.new(col, em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def disc(name, loc, radius, mat, col, rot=(R(90), 0, 0)):
    bpy.ops.mesh.primitive_circle_add(vertices=64, radius=radius, fill_type="NGON", calc_uvs=True, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(mat)
    for c in list(o.users_collection):
        c.objects.unlink(o)
    col.objects.link(o)
    return o


def zoom_screen(mat, f, scale):
    """Zoom the eye-screen image around its centre (scale < 1 = bigger image)."""
    mp = mat.node_tree.nodes["MAP"]
    s = scale
    key_input(mp.inputs["Scale"], f, (s, s, 1))
    key_input(mp.inputs["Location"], f, ((1 - s) / 2, (1 - s) / 2, 0))


def build_head_room(eye_img="eye_jacket_dark.png", eye_img_b=None):
    """Cartoon 'inside Maneh's head': skull-dome room, two round eye-windows (screens) facing the brain, the brain
    (pink clay, nightcap, droopy eyelids) on a little pedestal, plus the fear console (alarm button, brake lever).
    Brain faces -Y (toward the camera side); the eye-windows are on the -Y wall behind the camera's shoulder."""
    col = bpy.data.collections.new("HEAD_Room")
    bpy.context.scene.collection.children.link(col)
    w = bpy.context.scene.world or bpy.data.worlds.new("World_head")
    bpy.context.scene.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.03, 0.01, 0.03, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    m_skull = C.make_clay_mat("HD_Skull", (0.32, 0.13, 0.2), 0.8, 0.05, 0.08)
    m_brain = C.make_clay_mat("HD_Brain", (0.95, 0.52, 0.62), 0.55, 0.12, 0.06)
    m_fold = C.make_clay_mat("HD_Fold", (0.85, 0.42, 0.53), 0.55, 0.12, 0.06)
    m_white = C.make_clay_mat("HD_White", (0.96, 0.95, 0.93), 0.4)
    m_pupil = C.make_clay_mat("HD_Pupil", (0.03, 0.03, 0.04), 0.3)
    m_cap = C.make_clay_mat("HD_Cap", (0.22, 0.32, 0.75), 0.8)
    m_pom = C.make_clay_mat("HD_Pom", (0.97, 0.96, 0.92), 0.95, 0.0, 0.2)
    m_star = C.make_emit_mat("HD_Star", (1.0, 0.85, 0.35), 2.0)
    m_frame = C.make_clay_mat("HD_EyeFrame", (0.9, 0.62, 0.68), 0.6)
    m_ped = C.make_clay_mat("HD_Pedestal", (0.45, 0.2, 0.3), 0.7)
    m_metal = C.make_clay_mat("HD_Console", (0.75, 0.75, 0.8), 0.35)
    m_red = C.make_clay_mat("HD_AlarmRed", (0.85, 0.06, 0.06), 0.3, 0.0, 0.0, emission=(1.0, 0.05, 0.02), emission_strength=0.0)
    m_knob = C.make_clay_mat("HD_Knob", (0.95, 0.75, 0.15), 0.4)
    # skull dome
    dome = C.shell_from_ellipsoid("HD_Dome", (0, 0.4, 1.2), (3.2, 3.2, 2.4), lambda x, y, z: True, 0.05, m_skull,
                                  None, col, subsurf=1)
    C.box("HD_Floor", (0, 0.4, 0.0), (6.0, 6.0, 0.05), m_skull, col, None, bevel=0)
    # eye windows on the -Y wall, the brain looks at them; screens show what the eyes see
    eyem = eye_mat("HD_EyeScreen", eye_img, eye_img_b)
    for sd, x in (("L", -0.75), ("R", 0.75)):
        disc(f"HD_EyeScreen_{sd}", (x, -1.9, 1.55), 0.62, eyem, col, rot=(R(90), 0, R(180)))     # faces the brain, not mirrored
        C.torus(f"HD_EyeFrame_{sd}", (x, -1.88, 1.55), (R(90), 0, 0), 0.64, 0.06, m_frame, None, col)
    li = area("HD_EyeLight", (0, -1.7, 1.55), (0, 0.4, 1.1), 60, (0.7, 0.8, 1.0), 2.0)
    area("HD_Key", (1.8, 1.4, 2.6), (0, 0.4, 1.1), 120, (1.0, 0.82, 0.75), 1.5)
    area("HD_Rim", (-1.8, 1.8, 1.8), (0, 0.4, 1.1), 90, (0.9, 0.4, 0.8), 1.2)
    # pedestal + brain
    C.cylinder("HD_Pedestal", (0, 0.4, 0.3), (0, 0, 0), 0.35, 0.6, m_ped, None, col, bevel=0.03)
    br = C.empty("BRAIN2_Root", (0, 0.4, 1.05), None, col, size=0.3)
    C.sphere("BRAIN2_Body", (0, 0, 0), (0.5, 0.56, 0.38), m_brain, br, col, subsurf=2)
    C.capsule("BRAIN2_Groove", (0, 0.02, 0.345), (R(90), 0, 0), 0.026, 0.5, m_fold, br, col, subsurf=1)
    rng_b = random.Random(4)
    for sd, sx in (("L", -1), ("R", 1)):
        for k, (x, y, ang) in enumerate(((0.18, -0.3, 30), (0.3, -0.05, -25), (0.17, 0.2, 40), (0.33, 0.33, -35),
                                         (0.42, -0.25, 70))):
            zz = 0.38 * math.sqrt(max(0.05, 1 - (x / 0.5) ** 2 - (y / 0.56) ** 2))
            fo = C.capsule(f"BRAIN2_Fold_{sd}{k}", (sx * x, y, zz - 0.035), (R(90), 0, R(sx * ang + rng_b.uniform(-8, 8))),
                           0.03, 0.17, m_fold, br, col, subsurf=1)
            fo.scale = (1.0, 1.0, 0.55)     # flattened ridge, sits in the surface
    C.capsule("BRAIN2_Stem", (0, 0.15, -0.36), (R(15), 0, 0), 0.09, 0.25, m_fold, br, col, subsurf=1)
    # face on the front (-Y): eyes with droopy lids, small mouth
    lids = []
    for sd, x in (("L", -0.16), ("R", 0.16)):
        C.sphere(f"BRAIN2_Eye_{sd}", (x, -0.5, 0.04), (0.095, 0.06, 0.095), m_white, br, col, subsurf=1)
        C.sphere(f"BRAIN2_Pupil_{sd}", (x, -0.555, 0.03), (0.04, 0.02, 0.045), m_pupil, br, col, subsurf=1)
        pv = C.empty(f"BRAIN2_LidPivot_{sd}", (x, -0.5, 0.04), br, col, size=0.05)
        C.shell_from_ellipsoid(f"BRAIN2_Lid_{sd}", (0, 0, 0), (0.105, 0.072, 0.105), lambda vx, vy, vz: vz > -0.005,
                               0.01, m_brain, pv, col, subsurf=1)
        lids.append(pv)
    mouth = C.torus("BRAIN2_Mouth", (0, -0.535, -0.13), (R(90), 0, 0), 0.045, 0.012, m_fold, br, col, maj_seg=24, min_seg=8)
    mouth.scale = (1.0, 0.5, 1.0)
    # nightcap, small and slouched on top
    cap = C.empty("BRAIN2_CapPivot", (0.12, 0.05, 0.3), br, col, size=0.05)
    cap.rotation_euler = (R(-8), R(28), 0)
    C.cone("BRAIN2_Cap", (0, 0, 0.17), (0, 0, 0), 0.2, 0.02, 0.36, m_cap, cap, col, subsurf=1)
    C.torus("BRAIN2_CapRim", (0, 0, 0.01), (0, 0, 0), 0.19, 0.035, m_pom, cap, col)
    C.sphere("BRAIN2_Pom", (0, 0, 0.36), (0.055, 0.055, 0.055), m_pom, cap, col, subsurf=1)
    for k, (a_, z) in enumerate(((20, 0.08), (140, 0.15), (260, 0.07), (300, 0.22))):
        C.sphere(f"BRAIN2_CapStar{k}", (math.cos(R(a_)) * 0.16 * (1 - z * 2.2), math.sin(R(a_)) * 0.16 * (1 - z * 2.2), z),
                 (0.02, 0.02, 0.02), m_star, cap, col, subsurf=0)
    # fear console: alarm button (left of the brain) + brake lever (right)
    C.box("CONS_AlarmBase", (-1.05, 0.2, 0.35), (0.4, 0.4, 0.7), m_metal, col, None, bevel=0.03)
    alarm = C.empty("CONS_Alarm", (-1.05, 0.2, 0.72), None, col, size=0.1)
    C.sphere("CONS_AlarmDome", (0, 0, 0.0), (0.16, 0.16, 0.11), m_red, alarm, col, subsurf=1)
    C.box("CONS_BrakeBase", (1.05, 0.2, 0.25), (0.45, 0.35, 0.5), m_metal, col, None, bevel=0.03)
    lever = C.empty("CONS_Lever", (1.05, 0.2, 0.5), None, col, size=0.1)
    C.capsule("CONS_LeverArm", (0, 0, 0.25), (0, 0, 0), 0.03, 0.5, m_metal, lever, col, subsurf=0)
    C.sphere("CONS_LeverKnob", (0, 0, 0.52), (0.07, 0.07, 0.07), m_knob, lever, col, subsurf=1)
    lever.rotation_euler = (R(-35), 0, 0)
    alarm_light = bpy.data.lights.new("CONS_AlarmLight", "POINT")
    alarm_light.energy = 0.0
    alarm_light.color = (1.0, 0.1, 0.05)
    al = bpy.data.objects.new("CONS_AlarmLight", alarm_light)
    al.location = (-1.05, 0.0, 1.0)
    bpy.context.scene.collection.objects.link(al)
    return {"brain": br, "lids": lids, "eye_mat": eyem, "alarm": alarm, "alarm_mat": m_red, "alarm_light": alarm_light,
            "lever": lever, "cap": cap}


def lids_at(H, f, angle):
    """0 = half-closed (sleepy), -70 = wide open, +75 = shut."""
    for pv in H["lids"]:
        key(pv, "rotation_euler", f, (R(angle), 0, 0))


def alarm_at(H, f, level):
    bsdf = next(n for n in H["alarm_mat"].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    key_input(bsdf.inputs["Emission Strength"], f, 6.0 * level)
    key(H["alarm_light"], "energy", f, 60.0 * level)


def head_cam(name, f, loc, tgt, lens=30):
    cam = bpy.data.objects.get(name) or camera(name, lens)
    cam_key(cam, f, loc, tgt, lens)
    return cam


# ---------------------------------------------------------------- S17-S22
def S17(sh):
    """Push into Maneh's head (forehead) -> cut inside: sleepy brain in a nightcap squints at blurry eye-screens and
    turns puzzle pieces that do not fit ('salah nebak apa yang diliat panon')."""
    new_scene(sh)
    cut = T(92.90)
    # A: push into his forehead in the dark room
    add_room("night")
    add_props()
    jacket_on_chair()
    add_cast({"MANEH": (*BED_SEAT, 90)})
    eyebag("MANEH", 3)
    pose_at("MANEH", SIT_REST, sh.f0)
    hc = head_c("MANEH")
    camA = camera("CAM_S17_Push", 40)
    cam_key(camA, sh.f0, hc + Vector((1.1, -0.25, 0.05)), hc + Vector((0, 0, 0.05)), 40)
    cam_key(camA, cut - 1, hc + Vector((0.55, -0.1, 0.1)), hc + Vector((0, 0, 0.1)), 85)   # push via lens, stay outside the head
    # B: inside the head, far away from the room
    off = Vector((0, 0, -40))
    H = build_head_room("eye_jacket_dark.png")
    for o in bpy.data.collections["HEAD_Room"].objects:
        if o.parent is None:
            o.location += off
    for nm in ("HD_EyeLight", "HD_Key", "HD_Rim", "CONS_AlarmLight"):
        bpy.data.objects[nm].location += off
    blur = H["eye_mat"].node_tree.nodes
    lids_at(H, sh.f0, 0)
    lids_at(H, cut + 60, 15)
    lids_at(H, cut + 120, 0)
    lids_at(H, sh.f1, 12)
    br = H["brain"]
    b0 = br.location.copy()
    for k, f in enumerate(range(cut, sh.f1 + 1, 30)):           # slow sleepy sway
        key(br, "rotation_euler", f, (0, R(4) * (1 if k % 2 else -1), R(3) * (1 if k % 2 else -1)))
    # puzzle pieces floating in front of the brain, rotating, never fitting
    m_p = [C.make_clay_mat(f"HD_Puzzle{i}", c, 0.6) for i, c in enumerate(((0.35, 0.05, 0.07), (0.1, 0.12, 0.3),
                                                                             (0.2, 0.2, 0.28), (0.45, 0.1, 0.12)))]
    rng = random.Random(17)
    for i in range(4):
        p = C.box(f"HD_PuzzlePiece{i}", tuple(b0 + Vector(((-0.62, -0.5, 0.12), (-0.40, -0.5, 0.52), (0.14, -0.5, 0.62), (0.60, -0.5, 0.42))[i])),
                  (0.18, 0.03, 0.18), m_p[i], bpy.data.collections["HEAD_Room"], None, bevel=0.02)
        C.sphere(f"HD_PuzzleKnob{i}", (0.09, 0, 0), (0.04, 0.02, 0.04), m_p[i], p, bpy.data.collections["HEAD_Room"], 1)
        for f in range(cut, sh.f1 + 1, 24):
            p.rotation_euler = (R(rng.uniform(-15, 15)), R(rng.uniform(-40, 40)), R(rng.uniform(-20, 20)))
            p.keyframe_insert("rotation_euler", frame=f)
    zoom_screen(H["eye_mat"], cut, 1.0)
    zoom_screen(H["eye_mat"], sh.f1, 0.9)
    camB = camera("CAM_S17_Brain", 30)
    cam_key(camB, cut, b0 + Vector((0.9, -2.0, 0.35)), b0 + Vector((0, 0, 0.1)), 30)
    cam_key(camB, sh.f1, b0 + Vector((0.7, -1.7, 0.3)), b0 + Vector((0, 0, 0.1)), 32)
    cut_cams([(sh.f0, camA), (cut, camB)])


def _head_shot(sh, img_a, img_b=None):
    new_scene(sh)
    H = build_head_room(img_a, img_b)
    return H, H["brain"].location.copy()


def S18A(sh):
    """Panel 1 '1 MALAM' (text in CapCut): the eye-screens show the classroom board, wobbling; the brain yawns."""
    H, b0 = _head_shot(sh, "eye_board.png")
    for k, f in enumerate(range(sh.f0, sh.f1 + 1, 10)):
        s = 1.0 - 0.04 * (k % 2)
        mp = H["eye_mat"].node_tree.nodes["MAP"]
        key_input(mp.inputs["Rotation"], f, (0, 0, R(3.5) * math.sin(k * 0.9)))
        key_input(mp.inputs["Location"], f, (0.03 * math.sin(k * 1.3), 0.015 * math.sin(k * 0.7), 0))
    lids_at(H, sh.f0, 10)
    lids_at(H, sh.F(0.5), 45)
    lids_at(H, sh.F(0.6), 5)
    cam = camera("CAM_S18A", 26)
    cam_key(cam, sh.f0, b0 + Vector((-0.35, 1.55, 1.05)), Vector((0, -1.9, 1.35)), 26)   # high over the brain
    cam_key(cam, sh.f1, b0 + Vector((-0.3, 1.3, 0.95)), Vector((0, -1.9, 1.35)), 27)


def S18B(sh):
    """Panel 2 '2 MALAM': the eye-screens cross-fade from the lit hoodie to the dark 'someone sitting' silhouette."""
    H, b0 = _head_shot(sh, "eye_jacket_lit.png", "eye_jacket_dark.png")
    mx = H["eye_mat"].node_tree.nodes["MIX"]
    key_input(mx.inputs["Factor"], sh.f0, 0.0)
    key_input(mx.inputs["Factor"], T(103.6), 0.0)
    key_input(mx.inputs["Factor"], T(104.4), 1.0)
    lids_at(H, sh.f0, 5)
    lids_at(H, T(104.3), -40)
    cam = camera("CAM_S18B", 26)
    cam_key(cam, sh.f0, b0 + Vector((0.35, 1.4, 1.0)), Vector((0, -1.9, 1.35)), 27)
    cam_key(cam, sh.f1, b0 + Vector((0.3, 1.2, 0.92)), Vector((0, -1.9, 1.35)), 29)


def S19A(sh):
    """Fear alarm: a pillow floats in through the eye -> alarm stays quiet; the jacket silhouette floats in -> the red
    alarm button wails (glow + shake). 'Lebih sensitif'."""
    H, b0 = _head_shot(sh, "eye_jacket_dark.png")
    col = bpy.data.collections["HEAD_Room"]
    m_pil = C.make_clay_mat("HD_Pillow", (0.95, 0.95, 0.98), 0.9, 0.0, 0.1)
    pillow = C.box("HD_PillowIn", (-0.75, -1.85, 1.55), (0.4, 0.25, 0.14), m_pil, col, None, bevel=0.07)
    p_in, p_land = T(105.5), T(106.9)
    key(pillow, "location", p_in, (-0.75, -1.85, 1.55))
    key(pillow, "location", p_land, (-1.05, 0.2, 0.86))
    key(pillow, "rotation_euler", p_in, (0, 0, 0))
    key(pillow, "rotation_euler", p_land, (R(10), 0, R(25)))
    key(pillow, "location", T(107.6), (-1.6, 0.6, 0.15))
    # silhouette: a dark stylised 'person' made of the hoodie shape (no face)
    m_sil = C.make_clay_mat("HD_Silhouette", (0.06, 0.03, 0.06), 0.8)
    sil = C.empty("HD_SilRoot", (0.75, -1.85, 1.4), None, col, size=0.1)
    C.sphere("HD_SilHead", (0, 0, 0.32), (0.16, 0.15, 0.18), m_sil, sil, col, subsurf=2)
    C.capsule("HD_SilBody", (0, 0, 0.0), (0, 0, 0), 0.2, 0.45, m_sil, sil, col, subsurf=2)
    s_in, s_hit = T(107.7), T(108.3)
    for f, v in ((sh.f0, False), (s_in - 1, False), (s_in, True)):
        for o in [sil, *sil.children]:
            vis(o, v, f)
    key(sil, "location", s_in, (0.75, -1.85, 1.4))
    key(sil, "location", s_hit, (-0.85, -0.05, 1.05))
    key(sil, "scale", s_in, (0.6, 0.6, 0.6))
    key(sil, "scale", s_hit, (1.0, 1.0, 1.0))
    alarm_at(H, sh.f0, 0.0)
    alarm_at(H, p_land, 0.0)
    alarm_at(H, p_land + 8, 0.08)        # a lazy blip for the pillow
    alarm_at(H, p_land + 20, 0.0)
    alarm_at(H, s_hit - 1, 0.0)
    al = H["alarm"]
    for k, f in enumerate(range(s_hit, sh.f1 + 1, 6)):
        alarm_at(H, f, 1.0 if k % 2 == 0 else 0.35)
        key(al, "location", f, (-1.05 + (0.012 if k % 2 else -0.012), 0.2, 0.72 + (0.01 if k % 2 else 0)))
    lids_at(H, sh.f0, 0)
    lids_at(H, s_hit, 0)
    lids_at(H, s_hit + 5, -75)                # eyes snap wide
    cam = camera("CAM_S19A", 24)
    cam_key(cam, sh.f0, b0 + Vector((0.2, 1.5, 0.75)), b0 + Vector((-0.9, -0.9, -0.15)), 24)
    cam_key(cam, sh.f1, b0 + Vector((0.15, 1.3, 0.7)), b0 + Vector((-0.95, -0.8, -0.2)), 24)


def S19B(sh):
    """'Tapi remnya kendor': the brake lever flops loosely (boing), while the silhouette on the eye-screens grows."""
    H, b0 = _head_shot(sh, "eye_jacket_dark.png")
    lv = H["lever"]
    flop = [(0, -35), (14, 25), (24, -20), (32, 12), (40, -8), (48, 4), (56, 0)]
    for base in (sh.f0 + 20, sh.F(0.55)):
        for df, a in flop:
            key(lv, "rotation_euler", base + df, (R(a), R(a * 0.3), 0))
    zoom_screen(H["eye_mat"], sh.f0, 1.0)
    zoom_screen(H["eye_mat"], sh.f1, 0.72)        # silhouette slowly fills the screen
    for k, f in enumerate(range(sh.f0, sh.f1 + 1, 6)):
        alarm_at(H, f, 1.0 if k % 2 == 0 else 0.4)
    lids_at(H, sh.f0, -75)
    cam = camera("CAM_S19B", 30)
    cam_key(cam, sh.f0, b0 + Vector((1.9, -0.6, 0.45)), b0 + Vector((0.95, -0.25, -0.22)), 30)
    cam_key(cam, sh.F(0.5), b0 + Vector((1.75, -0.7, 0.45)), b0 + Vector((0.95, -0.25, -0.22)), 32)
    cam_key(cam, sh.F(0.62), b0 + Vector((0.35, 1.4, 1.0)), Vector((0, -1.9, 1.35)), 24)   # whip to the screens
    cam_key(cam, sh.f1, b0 + Vector((0.3, 1.2, 0.92)), Vector((0, -1.9, 1.35)), 26)


def build_cat(col, loc, rz=0.0):
    """Orange clay cat loafing, asleep. Local -Y = toward its face."""
    m_f = C.make_clay_mat("CAT_Fur", (0.92, 0.52, 0.18), 0.85, 0.05, 0.06)
    m_s = C.make_clay_mat("CAT_Stripe", (0.62, 0.27, 0.07), 0.85, 0.0, 0.06)
    m_w = C.make_clay_mat("CAT_White", (0.97, 0.95, 0.9), 0.85)
    m_k = C.make_clay_mat("CAT_Dark", (0.05, 0.03, 0.03), 0.5)
    m_p = C.make_clay_mat("CAT_Pink", (0.9, 0.45, 0.45), 0.6)
    root = C.empty("CAT_Root", loc, None, col, size=0.1)
    root.rotation_euler = (0, 0, rz)
    C.sphere("CAT_Body", (0, 0.07, 0.095), (0.125, 0.17, 0.095), m_f, root, col, subsurf=2)
    C.sphere("CAT_Head", (0, -0.105, 0.135), (0.095, 0.08, 0.08), m_f, root, col, subsurf=2)
    for k, y in enumerate((0.02, 0.09, 0.16)):
        C.torus(f"CAT_Stripe{k}", (0, y, 0.095), (R(90), 0, 0), 0.118 - 0.012 * k, 0.008, m_s, root, col).scale = (1.0, 0.78, 1.0)
    for sd, sx in (("L", 1), ("R", -1)):
        C.cone(f"CAT_Ear{sd}", (sx * 0.055, -0.095, 0.222), (0, R(sx * 14), 0), 0.034, 0.004, 0.065, m_f, root, col)
        C.cone(f"CAT_EarIn{sd}", (sx * 0.055, -0.108, 0.218), (0, R(sx * 14), 0), 0.022, 0.003, 0.045, m_p, root, col)
        C.sphere(f"CAT_Muzzle{sd}", (sx * 0.02, -0.178, 0.112), (0.027, 0.02, 0.02), m_w, root, col, subsurf=1)
        C.capsule(f"CAT_Eye{sd}", (sx * 0.045, -0.172, 0.148), (0, R(90 + sx * 12), 0), 0.0045, 0.03, m_k, root, col, subsurf=0)
        C.sphere(f"CAT_Paw{sd}", (sx * 0.05, -0.155, 0.022), (0.032, 0.045, 0.022), m_w, root, col, subsurf=1)
    C.sphere("CAT_Nose", (0, -0.195, 0.128), (0.01, 0.007, 0.007), m_p, root, col, subsurf=1)
    for k in range(7):                                   # tail wrapped along the side
        a = R(80 - k * 22)
        C.sphere(f"CAT_Tail{k}", (0.15 * math.cos(a), 0.07 + 0.19 * math.sin(a), 0.03), (0.032, 0.032, 0.026),
                 m_s if k == 6 else m_f, root, col, subsurf=1)
    return root


def S20(sh):
    """Absurd break: chair + jacket, static camera; a clay cat appears curled on the seat for 0.5 s, then is gone.
    Arabic line + reading on screen in CapCut."""
    new_scene(sh)
    add_room("night")
    add_props()
    jacket_on_chair()
    bpy.data.objects["LGT_NightFill"].data.energy = 60
    seat = bpy.data.objects["CHAIR_Seat"].matrix_world.translation
    cat = build_cat(bpy.context.scene.collection, seat + Vector((-0.03, 0.02, 0.055)), R(-112))
    cat.scale = (1.3, 1.3, 1.3)
    area("FX_CatKey", (0.35, 1.7, 1.5), seat, 14, (1.0, 0.85, 0.75), 0.6)
    vis(bpy.data.objects["CHAIR_Arm-1"], False)          # the near armrest crossed the cat
    on, off = T(115.40), T(115.40) + 30
    for o in [cat, *cat.children_recursive]:
        vis(o, False, sh.f0)
        vis(o, True, on)
        vis(o, False, off)
    jk = jacket_world()
    cam = camera("CAM_S20", 24)
    cam_key(cam, sh.f0, Vector((0.2, 1.4, 1.15)), seat + Vector((0, 0.0, 0.45)), 24)   # side-on: seat + draped hoodie


def S21A(sh):
    """Molor: Maneh asleep in warm morning light, the jacket on the chair plainly a jacket."""
    new_scene(sh)
    add_room("morning")
    add_props()
    jacket_on_chair()
    clock(6, 10)
    add_cast({"MANEH": (*LIE_ROOT, 0)})
    r = bpy.data.objects["MANEH_Root"]
    r.rotation_euler = (R(-90), 0, 0)
    BC.set_fx("MANEH", "headset", False)
    eyebag("MANEH", 1)
    sleep = dict(LIE, **{"Head": (0, 0, R(18)), "Shoulder_R": (R(-150), 0, R(-20)), "Elbow_R": (R(-60), 0, 0)})
    pose_at("MANEH", sleep, sh.f0)
    BC.set_expression("MANEH", "neutral")
    closed_eyes("MANEH", True)
    vis(bpy.data.objects["MANEH_Mouth"], False)
    vis(bpy.data.objects["MANEH_Mouth_Kaget"], True)        # mouth hanging open = molor
    simut_drape(0.08)
    for k, f in enumerate(range(sh.f0, sh.f1 + 1, 50)):   # slow breathing
        key(r, "location", f, Vector(LIE_ROOT) + Vector((0, 0, 0.012 if k % 2 else 0)))
    hc = head_c("MANEH")
    camA = camera("CAM_S21A_Face", 35)                                 # top-down on the blissful sleeping face
    cam_key(camA, sh.f0, hc + Vector((0.35, -0.6, 0.95)), hc, 35)
    cam_key(camA, T(120.70) - 1, hc + Vector((0.3, -0.5, 0.85)), hc, 38)
    camB = camera("CAM_S21A_Chair", 30)                                # ...and the 'someone' is just a hoodie
    cam_key(camB, T(120.70), (-0.3, -0.7, 1.45), (1.25, 0.85, 1.0), 30)
    cam_key(camB, sh.f1, (-0.15, -0.55, 1.42), (1.25, 0.85, 1.0), 32)
    cut_cams([(sh.f0, camA), (T(120.70), camB)])


def S21B(sh):
    """Phone lights up 'Jule: sekali lagi?' (ui_notif_pagi) -> thumb presses power ('matiin HP-nya'): screen off."""
    new_scene(sh)
    add_room("morning")
    add_props()
    jacket_on_chair()
    clock(6, 10)
    add_cast({"MANEH": (*LIE_ROOT, 0)})
    r = bpy.data.objects["MANEH_Root"]
    r.rotation_euler = (R(-90), 0, 0)
    BC.set_fx("MANEH", "headset", False)
    eyebag("MANEH", 1)
    hold = {"Shoulder_L": (R(-75), 0, R(-12)), "Elbow_L": (R(-55), 0, R(-6)),
            "Shoulder_R": (R(-75), 0, R(12)), "Elbow_R": (R(-55), 0, R(6))}
    pose_at("MANEH", hold, sh.f0)
    simut_drape(0.08)
    bpy.context.scene.frame_set(sh.f0)
    hc = head_c("MANEH")
    pp = hc + Vector((0, -0.16, 0.42))                # held up above the face, hands on both edges
    eye = hc + Vector((0, -0.06, 0.08))
    n = (eye - pp).normalized()
    hide_head("MANEH")                                # POV
    grip = {}
    for sd, sx in (("L", 1), ("R", -1)):
        grip.update(reach("MANEH", sd, pp + Vector((sx * 0.098, -0.07, 0.035)), (hold[f"Shoulder_{sd}"], hold[f"Elbow_{sd}"])))
    hold = dict(hold, **grip)
    for ob in [bpy.data.objects["MANEH_Thumb_L"], bpy.data.objects["MANEH_Thumb_R"], bpy.data.objects["CLOCK_Root"],
               *bpy.data.objects["CLOCK_Root"].children_recursive]:
        vis(ob, False)                                # upside-down clock in his POV read as the wrong time
    pose_at("MANEH", hold, sh.f0)
    ph = place_phone(pp, n, Vector((0, 1, 0.3)), glow=2.0)
    ph.scale = (1.45, 1.45, 1.45)
    skin = bpy.data.objects["MANEH_HeadMesh"].data.materials[0]
    zax = ph.matrix_world.to_3x3().col[2].normalized()
    for sd, sx in (("L", 1), ("R", -1)):                  # thumbs over the front edge = a readable grip
        th = C.sphere(f"FX_Thumb_{sd}", (0, 0, 0), (0.017, 0.013, 0.034), skin, None, bpy.context.scene.collection, subsurf=2)
        th.location = pp + Vector((sx * 0.066, 0, 0)) + n * 0.016 - zax * 0.075
        th.rotation_euler = (ph.matrix_world.to_3x3().normalized() @ Matrix.Rotation(R(-sx * 28), 3, "Y")).to_euler()
    mid = pp
    phone_screen("ui_notif_pagi.png", strength=0.0)
    lit, off = T(122.64), T(125.20)
    phone_screen("ui_notif_pagi.png", sh.f0, 0.0)
    phone_screen("ui_notif_pagi.png", lit - 1, 0.0)
    phone_screen("ui_notif_pagi.png", lit + 4, 1.8)
    phone_screen("ui_notif_pagi.png", off - 1, 1.8)
    phone_screen("ui_notif_pagi.png", off, 0.0)
    el = bpy.data.objects["MANEH_Elbow_R"]
    key(el, "rotation_euler", off - 10, hold["Elbow_R"])
    key(el, "rotation_euler", off - 3, (hold["Elbow_R"][0] - R(9), 0, 0))
    key(el, "rotation_euler", off + 6, hold["Elbow_R"])
    cam = camera("CAM_S21B", 24)                                          # his eye-POV up at the phone
    cam_key(cam, sh.f0, eye, pp, 24)
    cam_key(cam, sh.f1, eye + Vector((0, 0, 0.03)), pp, 25)


def S21C(sh):
    """Cartoon gag, split diorama: Maneh's clay fist gently bonks Jule's chest -> generic boom + red flash."""
    new_scene(sh)
    col = bpy.context.scene.collection
    build_jule_room((0.0, 0.0, 0.0), chair=False)
    for o in list(bpy.data.objects):
        if o.name.startswith(("JR_Shelf", "JR_Plush")):
            vis(o, False)
    m_mwall = C.make_surface_mat("MR_Wall", (0.16, 0.16, 0.28), 0.86, "plaster")
    C.box("MR_Wall", (0.75, 0.82, 1.4), (1.5, 0.06, 2.8), m_mwall, col, None, bevel=0)
    C.box("MR_LED", (0.75, 0.78, 2.1), (1.5, 0.02, 0.025), C.make_emit_mat("MR_LED", (0.55, 0.15, 1.0), 6.0), col, None, bevel=0)
    C.box("SPLIT_Line", (0.0, -1.2, 1.2), (0.008, 0.004, 3.0), C.make_emit_mat("SPLIT_White", (1, 1, 1), 2.0), col, None, bevel=0)
    for nm in ("JR_WallBack", "JR_WallSide", "MR_Wall"):        # taller walls: no black strip at the top of 9:16
        bpy.data.objects[nm].scale.z *= 1.5
    append(ASSETS / "characters_begadang.blend", ["CHR_maneh", "CHR_jule"])
    for P, x, rz in (("JULE", -0.33, 38), ("MANEH", 0.36, -52)):
        r = bpy.data.objects[f"{P}_Root"]
        r.location = (x, 0.0, 0.0)
        r.rotation_euler = (0, 0, R(rz))
        eyebag(P, 1 if P == "MANEH" else 3)
        BC.set_expression(P, "neutral")
        pose_at(P, "idle", sh.f0)
    area("MR_Key", (1.4, -1.2, 1.6), (0.45, 0.1, 1.1), 35, (0.6, 0.35, 1.0), 1.0)
    area("SPLIT_Fill", (-0.2, -2.6, 1.5), (0.0, 0.0, 1.1), 30, (1.0, 0.9, 0.95), 1.5)
    wind, hit, boom = T(126.76), T(127.40), T(128.15)
    punch_wind = {"Spine": (0, 0, R(-12)), "Shoulder_R": (R(-60), 0, R(-30)), "Elbow_R": (R(-110), 0, 0)}
    punch = {"Spine": (R(6), 0, R(18)), "Shoulder_R": (R(-82), 0, R(-6)), "Elbow_R": (R(-4), 0, 0)}
    pose_at("MANEH", "idle", wind - 10)
    pose_at("MANEH", punch_wind, wind + 8)
    pose_at("MANEH", punch, hit)
    pose_at("MANEH", punch, boom + 20)
    BC.set_expression("MANEH", "marah", wind)
    BC.set_expression("MANEH", "ketawa", boom + 10)
    mr = bpy.data.objects["MANEH_Root"]                      # he leans across the split line (cartoon rule-break)
    key(mr, "location", wind + 8, (0.36, 0.0, 0.0))
    key(mr, "location", hit, (0.17, -0.10, 0.0))
    key(mr, "location", boom + 20, (0.17, -0.10, 0.0))
    pose_at("JULE", "idle", hit)
    pose_at("JULE", dict(BC.POSES["shock"], **{"Spine": (R(-14), 0, 0)}), hit + 6)
    pose_at("JULE", dict(BC.POSES["shock"], **{"Spine": (R(-10), 0, 0)}), sh.f1)
    BC.set_expression("JULE", "neutral", sh.f0)
    BC.set_expression("JULE", "kaget", hit)
    jr = bpy.data.objects["JULE_Root"]
    key(jr, "location", hit, (-0.33, 0.0, 0.0))
    key(jr, "location", hit + 6, (-0.40, 0.06, 0.0))
    # red flash (generic boom, NOT any brand sound): red light + red card behind both
    flash = area("FX_RedFlash", (0.0, -1.6, 1.4), (0.0, 0.5, 1.0), 0.0, (1.0, 0.05, 0.03), 3.0)
    for f, e in ((boom - 1, 0.0), (boom, 900.0), (boom + 4, 200.0), (boom + 8, 700.0), (boom + 22, 0.0)):
        key(flash.data, "energy", f, e)
    cam = camera("CAM_S21C", 35)
    cam_key(cam, sh.f0, (0.0, -2.75, 1.05), (0.0, 0.3, 0.98), 35)
    cam_key(cam, boom, (0.0, -2.55, 1.05), (0.0, 0.3, 1.0), 35)
    handheld(cam, boom, boom + 24, amp=0.02, rot=0.8, seed=21, step=3)


def S22(sh):
    """Loop: dark room again; the phone on the desk lights up by itself (ui_notif_satu_lagi) -> cut back to S01."""
    new_scene(sh)
    add_room("night")
    add_props()
    jacket_on_chair()
    desk = Vector((0.9, 1.5, 0.762))      # desk top left of the keyboard
    place_phone(desk + Vector((0, 0, 0.006)), (0, 0, 1), (0.42, 1, 0), glow=0.0).scale = (1.45, 1.45, 1.45)
    phone_screen("ui_notif_satu_lagi.png", strength=0.0)
    on = sh.f0 + 25
    phone_screen("ui_notif_satu_lagi.png", sh.f0, 0.0)
    phone_screen("ui_notif_satu_lagi.png", on - 1, 0.0)
    phone_screen("ui_notif_satu_lagi.png", on + 3, 1.9)
    g = bpy.data.objects["PHONE_Glow"].data
    key(g, "energy", on - 1, 0.0)
    key(g, "energy", on + 3, 4.0)
    cam = camera("CAM_S22", 35)
    cam_key(cam, sh.f0, desk + Vector((-0.55, -0.75, 0.55)), desk, 35)
    cam_key(cam, sh.f1, desk + Vector((-0.24, -0.40, 0.42)), desk, 44)


BUILDERS = {"S01": S01, "S02": S02, "S03A": S03A, "S03B": S03B, "S04": S04, "S05": S05,
            "S06": S06, "S07": S07, "S08A": S08A, "S08B": S08B, "S09": S09, "S10": S10,
            "S11": S11, "S12": S12, "S13": S13, "S14": S14, "S15": S15, "S16": S16,
            "S17": S17, "S18A": S18A, "S18B": S18B, "S19A": S19A, "S19B": S19B, "S20": S20,
            "S21A": S21A, "S21B": S21B, "S21C": S21C, "S22": S22}


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for sid in args or list(BUILDERS):
        sh = Shot(sid)
        BUILDERS[sid](sh)
        bpy.context.scene.frame_set(sh.f0)
        save(sh)


if __name__ == "__main__":
    main()
