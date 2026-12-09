"""Assemble 25 independent 60 fps Eevee shot scenes for foto-bertiga (Blender 5.2+).

Adapted from kuping-ngiung/scripts/build_shot_scenes.py: one .blend per shot in scenes/, frame range = absolute VO
frames from postproduction/vo_alignment/shot_timing.json (read only), 1080x1920, camera framing changes every shot.
Assets come from assets/*.blend (appended, not linked) and the pose/expression API in build_characters.py.

Usage: blender -b --python scripts/build_shot_scenes.py [-- S01 S02 ...]   (no list = all shots)
Order matters for S12/S23: S11 renders the phone photos (scenes/tex/photo_S11_A.png / _B.png) they use;
S15 uses scenes/tex/flashback_sepia.png (rendered on demand by prep_flashback()).
"""
import json
import math
import pathlib
import random
import subprocess
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import fb_clay as C  # noqa: E402
import build_characters as BC  # noqa: E402

R = math.radians
ROOT = C.ROOT
ASSETS = C.ASSETS_DIR
SCENES = ROOT / "scenes"
STEX = SCENES / "tex"
SCENES.mkdir(exist_ok=True)
STEX.mkdir(exist_ok=True)
TIMING = json.loads((ROOT / "postproduction" / "vo_alignment" / "shot_timing.json").read_text(encoding="utf-8"))
SHOTS = {s["shot"]: s for s in TIMING["shots"]}
SPOT_Y = 1.25                      # SET_FOTO_PhotoSpot y
PEEK = (0.28, 2.35, 0.0)           # SET_FOTO_WindowPeek
PHOTO_W, PHOTO_H = 908, 1920       # phone screen aspect (0.070 x 0.148)

LIGHTING = '''
def set_lighting(variant="day"):
    import bpy
    day = variant == "day"
    for name, vis in (("LGT_FOTO_Day", day), ("LGT_FOTO_Dim", not day)):
        col = bpy.data.collections.get(name)
        if col:
            col.hide_render = not vis
            col.hide_viewport = not vis
    bg = bpy.context.scene.world.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (1.0, 0.92, 0.80, 1) if day else (0.10, 0.13, 0.22, 1)
    bg.inputs[1].default_value = 0.22 if day else 0.06
    m = bpy.data.materials.get("SET_Yard")
    if m:
        em = m.node_tree.nodes.get("Emission")
        em.inputs["Strength"].default_value = 1.1 if day else 0.12
        em.inputs["Color"].default_value = (0.75, 0.86, 0.62, 1) if day else (0.12, 0.16, 0.26, 1)
'''
_ns = {}
exec(LIGHTING, _ns)
set_lighting = _ns["set_lighting"]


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
    sc.eevee.taa_render_samples = 24
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Punchy"
    except TypeError:
        pass
    w = bpy.data.worlds.new(f"World_{sh.sid}")
    w.use_nodes = True
    sc.world = w
    sc["shot"] = sh.sid
    return sc


def world_color(col, strength):
    bg = bpy.context.scene.world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*col, 1)
    bg.inputs[1].default_value = strength


def append(blend, names):
    with bpy.data.libraries.load(str(blend), link=False) as (src, dst):
        dst.collections = [n for n in names if n in src.collections]
    out = {}
    for c in dst.collections:
        bpy.context.scene.collection.children.link(c)
        out[c.name] = c
    return out


def add_set(variant="day"):
    append(ASSETS / "set_foto.blend", ["SET_FOTO", "LGT_FOTO_Day", "LGT_FOTO_Dim"])
    set_lighting(variant)


CHR_COL = {"MANEH": "CHR_maneh", "JULE": "CHR_jule", "TEMAN": "CHR_teman", "INDUNG": "CHR_indung"}


def add_cast(placement):
    """placement: {P: (x, y, rot_z_deg)} -> roots. Characters face -Y at rot 0."""
    append(ASSETS / "characters_library.blend", [CHR_COL[P] for P in placement])
    roots = {}
    for P, (x, y, rz) in placement.items():
        r = bpy.data.objects[f"{P}_Root"]
        r.location = (x, y, 0)
        r.rotation_euler = (0, 0, R(rz))
        roots[P] = r
        BC.set_expression(P, "neutral")
    return roots


def add_props(names):
    append(ASSETS / "props_foto.blend", names)
    for n in names:
        rn = {"PROP_OldPhotoDiorama": None}.get(n, f"{n}_Root")
        if rn and rn in bpy.data.objects:
            bpy.data.objects[rn].location = (0, 0, 0)
    api = bpy.data.texts.get("props_api.py")
    if api is None:
        txt = (ASSETS.parent / "scripts" / "build_props_foto.py").read_text(encoding="utf-8")
        start = txt.index("PROPS_API = '''") + len("PROPS_API = '''")
        api_src = txt[start:txt.index("'''", start)]
        api = bpy.data.texts.new("props_api.py")
        api.write(api_src)


def props_api():
    ns = {}
    exec(bpy.data.texts["props_api.py"].as_string(), ns)
    return ns


def look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def camera(name="CAM_Shot", lens=35):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_start = 0.02
    cam = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    return cam


def cam_key(cam, f, loc, target, lens=None, roll=0.0):
    cam.location = loc
    look_at(cam, target)
    if roll:
        cam.rotation_euler.rotate_axis("Z", R(roll))
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)
    if lens is not None:
        cam.data.lens = lens
        cam.data.keyframe_insert("lens", frame=f)


def key(obj, path, f, value, index=-1):
    setattr(obj, path, value)
    obj.keyframe_insert(path, frame=f, index=index)


def pose_at(P, pose, f):
    """Key every pivot of P to `pose` (name in BC.POSES or dict) at frame f."""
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


def expr_at(P, expr, f):
    BC.set_expression(P, expr, f)


def fx_at(P, fx, f, on):
    for ob in bpy.data.objects:
        if ob.get("chr") == P and ob.get("fx") == fx:
            ob.hide_render = ob.hide_viewport = not on
            ob.keyframe_insert("hide_render", frame=f)
            ob.keyframe_insert("hide_viewport", frame=f)


def preset_at(P, name, f):
    pose, expr, fxs = BC.PRESETS[name]
    pose_at(P, pose, f)
    expr_at(P, expr, f)
    fx_at(P, "finger_up", f, "finger_up" in fxs)


def move(P, f0, f1, p0, p1, hop=0.0, stride=10):
    """Slide root from p0 to p1 (x, y) with leg swing (and optional hop arc)."""
    r = bpy.data.objects[f"{P}_Root"]
    r.location = (p0[0], p0[1], 0)
    r.keyframe_insert("location", frame=f0)
    if hop:
        m = (f0 + f1) // 2
        r.location = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, hop)
        r.keyframe_insert("location", frame=m)
    r.location = (p1[0], p1[1], 0)
    r.keyframe_insert("location", frame=f1)
    if not hop:
        legs = [bpy.data.objects[f"{P}_Leg_L"], bpy.data.objects[f"{P}_Leg_R"]]
        k = 0
        for f in range(f0, f1 + 1, stride):
            a = R(22) * (1 if k % 2 else -1) if f < f1 - 2 else 0
            legs[0].rotation_euler = (a, 0, 0)
            legs[1].rotation_euler = (-a, 0, 0)
            for lg in legs:
                lg.keyframe_insert("rotation_euler", frame=f)
            k += 1
        for lg in legs:
            lg.rotation_euler = (0, 0, 0)
            lg.keyframe_insert("rotation_euler", frame=f1)


def root_key(P, f, x=None, y=None, z=None, rz=None):
    r = bpy.data.objects[f"{P}_Root"]
    if x is not None:
        r.location.x = x
    if y is not None:
        r.location.y = y
    if z is not None:
        r.location.z = z
    r.keyframe_insert("location", frame=f)
    if rz is not None:
        r.rotation_euler.z = R(rz)
        r.keyframe_insert("rotation_euler", frame=f)


def frame_half_height(cam, d):
    return d * 18.0 / cam.data.lens


def hud(cam, image="ui_camera.png", dist=0.12):
    """Phone-camera UI card glued to the camera (POV shots); fills the 9:16 frame."""
    img = bpy.data.images.load(str(C.TEX_DIR / image), check_existing=True)
    m = bpy.data.materials.new(f"HUD_{image}")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 1.0
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(tex.outputs["Color"], em.inputs["Color"])
    nt.links.new(tex.outputs["Alpha"], mx.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mx.inputs[1])
    nt.links.new(em.outputs["Emission"], mx.inputs[2])
    nt.links.new(mx.outputs["Shader"], out.inputs["Surface"])
    C.set_blended(m)
    hh = frame_half_height(cam, dist)
    col = bpy.context.scene.collection
    bpy.ops.mesh.primitive_plane_add(size=1.0)
    p = bpy.context.active_object
    p.name = "HUD_PhoneUI"
    p.data.materials.append(m)
    p.scale = (2 * hh * 9 / 16, 2 * hh, 1)
    p.parent = cam
    p.location = (0, 0, -dist)
    p.rotation_euler = (0, 0, 0)
    for c in list(p.users_collection):
        c.objects.unlink(p)
    col.objects.link(p)
    return p


def flash(cam, f, frames=4):
    """FX_Flash glued in front of the camera; white for `frames` frames starting at f."""
    add_props(["FX_Flash"])
    root = bpy.data.objects["FX_Flash_Root"]
    root.parent = cam
    root.location = (0, 0, -0.3)
    root.rotation_euler = (R(-90), 0, 0)
    for fr, v in ((f - 1, 0.0), (f, 1.0), (f + frames - 1, 1.0), (f + frames, 0.0)):
        root["flash"] = v
        root.keyframe_insert('["flash"]', frame=fr)
    root["flash"] = 0.0
    root.keyframe_insert('["flash"]', frame=bpy.context.scene.frame_start)
    for fc in _fcurves(root):
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT"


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


def handheld(cam, f0, f1, amp=0.006, step=18, seed=1):
    """Subtle handheld drift: offset the camera's existing location with a noise-like key series."""
    rnd = random.Random(seed)
    base = cam.location.copy()
    rot = cam.rotation_euler.copy()
    for f in range(f0, f1 + 1, step):
        cam.location = base + Vector((rnd.uniform(-amp, amp), rnd.uniform(-amp, amp), rnd.uniform(-amp, amp)))
        cam.rotation_euler = (rot.x + rnd.uniform(-0.004, 0.004), rot.y, rot.z + rnd.uniform(-0.004, 0.004))
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)


def light_scale_key(names, f, factor):
    for n in names:
        lo = bpy.data.objects.get(n)
        if lo is None:
            continue
        if "base_energy" not in lo:
            lo["base_energy"] = lo.data.energy
        lo.data.energy = lo["base_energy"] * factor
        lo.data.keyframe_insert("energy", frame=f)


DAY_LIGHTS = ["LGT_Day_Sun", "LGT_Day_WindowFill", "LGT_Day_Key", "LGT_Day_Fill", "LGT_Day_Ceiling"]


def char_key_light(target, loc=(-0.8, -1.6, 2.0), energy=60, color=(1.0, 0.95, 0.88)):
    ld = bpy.data.lights.new("LGT_CharKey", "AREA")
    ld.energy = energy
    ld.size = 1.0
    ld.color = color
    lo = bpy.data.objects.new("LGT_CharKey", ld)
    bpy.context.scene.collection.objects.link(lo)
    lo.location = loc
    look_at(lo, target)
    return lo


def save(sh):
    p = SCENES / f"shot_{sh.sid}.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(p), compress=True)
    b1 = p.with_suffix(".blend1")
    if b1.exists():
        b1.unlink()
    print(f"[shot] saved {p.name} {sh.f0}-{sh.f1}")


def render_still(path, frame, w, h, samples=16):
    sc = bpy.context.scene
    keep = (sc.render.resolution_x, sc.render.resolution_y, sc.eevee.taa_render_samples, sc.render.filepath)
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.eevee.taa_render_samples = samples
    sc.frame_set(frame)
    sc.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    sc.render.resolution_x, sc.render.resolution_y, sc.eevee.taa_render_samples, sc.render.filepath = keep


def sepiaize():
    """Convert every material colour in the scene to warm sepia (old-photo look without compositor)."""
    def sep(c):
        lum = 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]
        return (min(1, lum * 1.08), min(1, lum * 0.88), min(1, lum * 0.64), c[3] if len(c) > 3 else 1.0)

    for m in bpy.data.materials:
        if not m.use_nodes:
            continue
        for n in m.node_tree.nodes:
            for inp in n.inputs:
                if inp.type == "RGBA" and not inp.is_linked:
                    inp.default_value = sep(tuple(inp.default_value))
    for ld in bpy.data.lights:
        ld.color = (1.0, 0.86, 0.66)


def text3d(name, body, loc, rot, size, color, emit=0.0, extrude=0.02):
    m = C.make_clay_mat(f"TXT_{name}", color, 0.5, 0.0, 0.0, emission=color if emit else None, emission_strength=emit)
    return C.text_obj(name, body, loc, rot, size, m, bpy.context.scene.collection, None, extrude=extrude)


# ---------------------------------------------------------------- shared line-ups
LINE_S01 = {"TEMAN": (-0.62, SPOT_Y, 0), "MANEH": (0.0, SPOT_Y, 0), "JULE": (0.62, SPOT_Y, 0)}
POV_LOC, POV_TGT, POV_LENS = (0.0, -1.55, 1.38), (0.0, SPOT_Y, 1.12), 26


def pov_camera(sh, seed=1, center_x=0.0, lens=POV_LENS):
    cam = camera("CAM_POV", lens)
    cam_key(cam, sh.f0, (center_x, POV_LOC[1], POV_LOC[2]), (center_x, POV_TGT[1], POV_TGT[2]), lens)
    return cam


# ================================================================ shots
def S01(sh):
    new_scene(sh)
    add_set("day")
    add_cast(LINE_S01)
    cam = pov_camera(sh)
    handheld(cam, sh.f0, 266, seed=11)
    hud(cam)
    fl = 270
    for P, ex in (("TEMAN", "ketawa"), ("MANEH", "neutral"), ("JULE", "neutral")):
        expr_at(P, ex, sh.f0)
    pose_at("MANEH", "idle", sh.f0)
    pose_at("TEMAN", "idle", sh.f0)
    pose_at("JULE", "idle", sh.f0)
    # "Maneh teh di tengah weh" -> friends lean in, Maneh peace pose; freeze on the flash
    pose_at("TEMAN", {"Spine": (0, R(-6), 0), "Shoulder_R": (R(-20), R(30), 0), "Elbow_R": (0, R(120), 0)}, 200)
    pose_at("JULE", {"Spine": (0, R(6), 0), "Head": (0, R(8), 0)}, 200)
    pose_at("MANEH", "photo_pose", 200)
    expr_at("MANEH", "ketawa", 205)
    expr_at("JULE", "ketawa", 205)
    for P in ("TEMAN", "JULE", "MANEH"):
        root_key(P, sh.f0)
        root_key(P, fl)
    flash(cam, fl, 4)


def S02(sh):
    new_scene(sh)
    add_set("day")
    add_cast(LINE_S01)
    cam = camera("CAM_S02", 40)
    cam_key(cam, sh.f0, (-0.75, -0.85, 1.5), (0.3, SPOT_Y, 1.25), 35)
    cam_key(cam, sh.f1, (-0.55, -0.45, 1.5), (0.25, SPOT_Y, 1.3), 35)
    char_key_light((0.3, SPOT_Y, 1.4))
    preset_at("JULE", "jule_finger_up", sh.f0)          # "Eh, maneh nyaho teu?"
    expr_at("MANEH", "neutral", sh.f0)
    pose_at("MANEH", "idle", sh.f0)
    root_key("JULE", sh.f0, x=0.62, rz=0)
    preset_at("JULE", "jule_finger_up", 495)
    # leans in and whispers (Katanya...)
    pose_at("JULE", "idle", 515)
    move("JULE", 515, 560, (0.62, SPOT_Y), (0.50, SPOT_Y - 0.24))
    root_key("JULE", 515, rz=0)
    root_key("JULE", 560, rz=-25)
    pose_at("JULE", "whisper", 575)
    expr_at("JULE", "neutral", 515)
    pose_at("MANEH", "idle", 640)
    pose_at("MANEH", {"Head": (0, 0, R(12))}, 670)     # turns toward the whisper
    expr_at("MANEH", "kaget", 720)                       # "...mati duluan"
    fx_at("MANEH", "sweat", 735, True)
    light_scale_key(DAY_LIGHTS, 700, 1.0)
    light_scale_key(DAY_LIGHTS, 730, 0.55)               # mood dip on "mati" (lighting only)


def S03(sh):
    new_scene(sh)
    add_set("day")
    add_cast({"MANEH": (0.0, SPOT_Y, 0), "JULE": (0.50, SPOT_Y - 0.24, -25)})
    light_scale_key(DAY_LIGHTS, sh.f0, 0.55)
    char_key_light((0, SPOT_Y, 1.43), (0.6, -0.8, 1.7), 45, (0.9, 0.92, 1.0))
    pose_at("JULE", "whisper", sh.f0)
    expr_at("MANEH", "kaget", sh.f0)
    fx_at("MANEH", "sweat", sh.f0, True)
    pose_at("MANEH", {"Head": (R(-4), 0, 0)}, sh.f0)
    cam = camera("CAM_S03", 50)
    cam_key(cam, sh.f0, (-0.25, SPOT_Y - 1.75, 1.42), (0.12, SPOT_Y, 1.25), 40)
    cam_key(cam, 874, (-0.24, SPOT_Y - 1.7, 1.42), (0.12, SPOT_Y, 1.26), 40)
    cam_key(cam, 878, (-0.22, SPOT_Y - 1.65, 1.43), (0.02, SPOT_Y, 1.30), 58)   # snap zoom "Pokoknya"
    cam_key(cam, sh.f1, (-0.21, SPOT_Y - 1.62, 1.43), (0.02, SPOT_Y, 1.30), 60)
    for i, f in enumerate(range(880, 960, 8)):                                  # head shake "teu mau"
        pose_at("MANEH", {"Head": (R(-4), 0, R(9 if i % 2 else -9))}, f)
    pose_at("MANEH", {"Head": (R(-4), 0, 0)}, 968)


def S04(sh):
    new_scene(sh)
    add_set("day")
    add_cast(LINE_S01)
    cam = camera("CAM_WideHigh", 26)
    cam_key(cam, sh.f0, (0.25, -2.35, 1.95), (0.3, SPOT_Y, 0.95), 26)
    for P in ("TEMAN", "JULE"):
        pose_at(P, "idle", sh.f0)
    pose_at("MANEH", "idle", sh.f0)
    expr_at("MANEH", "kaget", sh.f0)
    # jump to the right edge
    root_key("MANEH", 1005, x=0.0, y=SPOT_Y, z=0)
    pose_at("MANEH", {"Pelvis_z": 0.66, "Spine": (R(10), 0, 0), "Leg_L": (R(-20), 0, 0), "Leg_R": (R(-20), 0, 0),
                      "Knee_L": (R(30), 0, 0), "Knee_R": (R(30), 0, 0)}, 1005)
    move("MANEH", 1012, 1036, (0.0, SPOT_Y), (0.62, SPOT_Y - 0.55), hop=0.22)
    move("MANEH", 1036, 1060, (0.62, SPOT_Y - 0.55), (1.25, SPOT_Y - 0.05), hop=0.22)
    pose_at("MANEH", {"Shoulder_L": (0, 0, R(40)), "Shoulder_R": (0, 0, R(-40)), "Leg_L": (R(-25), 0, 0), "Leg_R": (R(15), 0, 0)}, 1036)
    pose_at("MANEH", {"Pelvis_z": 0.68, "Knee_L": (R(15), 0, 0), "Knee_R": (R(15), 0, 0), "Leg_L": (R(-12), 0, 0), "Leg_R": (R(-12), 0, 0)}, 1062)
    pose_at("MANEH", "idle", 1080)
    expr_at("MANEH", "ketawa", 1080)
    thumb = {"Shoulder_R": (R(-75), 0, R(-10)), "Elbow_R": (R(-55), 0, 0), "Head": (0, 0, R(-6))}
    pose_at("MANEH", thumb, 1135)                        # "Aman." thumb to camera
    pose_at("MANEH", thumb, sh.f1)
    expr_at("TEMAN", "neutral", sh.f0)
    expr_at("JULE", "neutral", sh.f0)


def S05(sh):
    new_scene(sh)
    add_set("day")
    add_cast({"TEMAN": (-0.62, SPOT_Y, 0), "JULE": (0.62, SPOT_Y, 0), "MANEH": (1.25, SPOT_Y - 0.05, 0)})
    cam = camera("CAM_WideHigh", 26)
    cam_key(cam, sh.f0, (0.25, -2.35, 1.95), (0.3, SPOT_Y, 0.95), 26)
    cam_key(cam, sh.f1, (0.05, -2.35, 1.95), (-0.45, SPOT_Y, 0.95), 26)     # slow pan left
    pose_at("MANEH", BC.POSES["idle"], sh.f0)
    expr_at("MANEH", "ketawa", sh.f0)
    pose_at("JULE", "idle", sh.f0)
    pose_at("JULE", {"Head": (0, 0, R(25))}, 1215)
    pose_at("JULE", {"Head": (0, 0, R(-25))}, 1245)      # looks left/right: "si Jule nu di tengah"
    expr_at("JULE", "kaget", 1250)
    preset_at("JULE", "jule_protest", 1300)
    # runs around the front of Teman to the left edge
    pose_at("JULE", "idle", 1340)
    move("JULE", 1340, 1385, (0.62, SPOT_Y), (-0.1, SPOT_Y - 0.45), stride=8)
    move("JULE", 1385, 1430, (-0.1, SPOT_Y - 0.45), (-1.25, SPOT_Y - 0.05), stride=8)
    root_key("JULE", 1340, rz=0)
    root_key("JULE", 1348, rz=55)
    root_key("JULE", 1422, rz=55)
    root_key("JULE", 1435, rz=0)
    expr_at("JULE", "ketawa", 1440)
    expr_at("TEMAN", "neutral", sh.f0)
    pose_at("TEMAN", "idle", sh.f0)
    pose_at("TEMAN", {"Head": (0, 0, R(-20))}, 1400)


def S06(sh):
    new_scene(sh)
    add_set("day")
    add_cast({"JULE": (-0.7, SPOT_Y, 0), "TEMAN": (0.0, SPOT_Y, 0), "MANEH": (0.7, SPOT_Y, 0)})
    cam = camera("CAM_TopDown", 16)
    cam.location = (0.0, SPOT_Y - 0.05, 2.9)
    cam.rotation_euler = (0, 0, R(90))                   # line-up runs along the 9:16 vertical
    cam.keyframe_insert("location", frame=sh.f0)
    cam.keyframe_insert("rotation_euler", frame=sh.f0)
    handheld(cam, sh.f0, sh.f1, amp=0.03, step=5, seed=6)
    xs = {"JULE": -0.7, "TEMAN": 0.0, "MANEH": 0.7}
    rnd = random.Random(3)
    for P in xs:
        expr_at(P, "marah" if P != "JULE" else "cemberut", sh.f0)
    t = 0
    for f in range(sh.f0, sh.f1 + 1, 30):                # 2 s shove loop: positions swap a little each beat
        phase = t % 4
        shift = (-0.18, 0.12, 0.2, -0.1)[phase]
        for i, P in enumerate(xs):
            sgn = 1 if i % 2 else -1
            x = xs[P] + shift * sgn + rnd.uniform(-0.03, 0.03)
            root_key(P, f, x=x, y=SPOT_Y + rnd.uniform(-0.06, 0.06), rz=rnd.uniform(-12, 12))
            pose_at(P, "push_left" if (phase + i) % 2 else "push_right", f)
        t += 1


def S07(sh):
    new_scene(sh)
    world_color((0.10, 0.09, 0.12), 1.0)
    add_props(["OVL_Diagram3"])
    root = bpy.data.objects["OVL_Diagram3_Root"]
    root.location = (0, 0, 1.05)
    bd = C.make_clay_mat("BG_S07", (0.12, 0.11, 0.15), 0.9)
    C.plane("BG_Card", (0, 0.6, 1.0), (8, 8), bd, bpy.context.scene.collection, rot=(R(90), 0, 0))
    cam = camera("CAM_S07", 30)
    cam_key(cam, sh.f0, (0, -3.0, 1.0), (0, 0, 1.0), 30)
    cam_key(cam, sh.f1, (0, -2.85, 1.0), (0, 0, 1.0), 30)
    for i in range(3):
        b = bpy.data.objects[f"OVL_Box_{i}"]
        f = sh.f0 + 6 + i * 10
        key(b, "scale", sh.f0, (0.001, 0.001, 0.001))
        key(b, "scale", f, (0.001, 0.001, 0.001))
        key(b, "scale", f + 8, (1.12, 1.12, 1.12))
        key(b, "scale", f + 13, (1, 1, 1))
    em = bpy.data.materials["OVL_RedFill"].node_tree.nodes["Emission"]
    for k, f in enumerate(range(1920, sh.f1 + 1, 24)):   # "pasti ada satu nu di tengah" -> red pulse
        em.inputs["Strength"].default_value = 3.5 if k % 2 == 0 else 1.0
        em.inputs["Strength"].keyframe_insert("default_value", frame=f)
    ld = bpy.data.lights.new("LGT_S07", "AREA")
    ld.energy = 120
    ld.size = 3
    lo = bpy.data.objects.new("LGT_S07", ld)
    bpy.context.scene.collection.objects.link(lo)
    lo.location = (0.5, -2.0, 2.5)
    look_at(lo, (0, 0, 1))


def add_stool(x):
    col = bpy.context.scene.collection
    wood = C.make_surface_mat("Stool_Wood", (0.45, 0.28, 0.14), 0.55, "wood")
    C.box("Stool_Top", (x, SPOT_Y, 0.53), (0.34, 0.34, 0.05), wood, col, bevel=0.01)
    for i, (dx, dy) in enumerate(((-0.13, -0.13), (0.13, -0.13), (-0.13, 0.13), (0.13, 0.13))):
        C.box(f"Stool_Leg_{i}", (x + dx, SPOT_Y + dy, 0.26), (0.04, 0.04, 0.52), wood, col, bevel=0.004)


LINE_4 = {"JULE": (-0.92, SPOT_Y, 0), "TEMAN": (-0.31, SPOT_Y, 0), "MANEH": (0.92, SPOT_Y, 0)}
CAT_X = 0.31


def S08(sh):
    new_scene(sh)
    add_set("day")
    add_cast(LINE_4)
    add_props(["PROP_Cat"])
    add_stool(CAT_X)
    cat = bpy.data.objects["PROP_Cat_Root"]
    cam = camera("CAM_S08", 22)
    cam_key(cam, sh.f0, (0.75, -1.55, 1.3), (0.35, SPOT_Y, 0.95), 22)
    cam_key(cam, sh.f1, (0.55, -1.35, 1.3), (0.2, SPOT_Y, 0.95), 22)
    carry = {"Shoulder_L": (R(-55), 0, R(-8)), "Elbow_L": (R(-55), 0, R(-20)),
             "Shoulder_R": (R(-55), 0, R(8)), "Elbow_R": (R(-55), 0, R(20))}
    # Maneh walks in from off-screen right carrying the cat
    pose_at("MANEH", carry, sh.f0)
    move("MANEH", sh.f0, 2190, (1.9, SPOT_Y - 0.2), (0.92, SPOT_Y - 0.05))
    cat_hold = lambda mx, my: (mx, my - 0.33, 0.78)
    key(cat, "location", sh.f0, cat_hold(1.9, SPOT_Y - 0.2))
    key(cat, "location", 2190, cat_hold(0.92, SPOT_Y - 0.05))
    key(cat, "location", 2290, cat_hold(0.92, SPOT_Y - 0.05))
    pose_at("MANEH", carry, 2290)
    root_key("MANEH", 2290, rz=0)
    root_key("MANEH", 2310, rz=35)                       # turns to the stool
    pose_at("MANEH", {"Spine": (R(18), 0, 0), "Shoulder_L": (R(-75), 0, 0), "Elbow_L": (R(-20), 0, 0),
                      "Shoulder_R": (R(-75), 0, 0), "Elbow_R": (R(-20), 0, 0)}, 2345)
    key(cat, "location", 2345, (CAT_X, SPOT_Y - 0.05, 0.62))
    key(cat, "location", 2352, (CAT_X, SPOT_Y, 0.555))
    root_key("MANEH", 2370, rz=35)
    root_key("MANEH", 2392, rz=0)
    pose_at("MANEH", "idle", 2392)
    expr_at("MANEH", "ketawa", 2392)
    cat_head = bpy.data.objects["Cat_Head"]
    key(cat_head, "rotation_euler", 2360, (0, 0, 0))
    key(cat_head, "rotation_euler", 2400, (0, 0, R(25)))
    key(cat_head, "rotation_euler", 2440, (R(-10), 0, R(-15)))
    for P in ("JULE", "TEMAN"):
        expr_at(P, "neutral", sh.f0)
        pose_at(P, "idle", sh.f0)
        pose_at(P, {"Head": (0, 0, R(-25))}, 2150)
    expr_at("JULE", "ketawa", 2400)
    expr_at("TEMAN", "ketawa", 2400)


def S09(sh):
    new_scene(sh)
    add_set("day")
    add_cast(LINE_4)
    add_props(["PROP_Cat"])
    add_stool(CAT_X)
    cat = bpy.data.objects["PROP_Cat_Root"]
    key(cat, "location", sh.f0, (CAT_X, SPOT_Y, 0.555))
    cam = pov_camera(sh, center_x=0.0, lens=22)
    handheld(cam, sh.f0, 2570, seed=9)
    hud(cam)
    for P in ("JULE", "TEMAN", "MANEH"):
        expr_at(P, "ketawa", sh.f0)
        pose_at(P, "photo_pose" if P == "MANEH" else "idle", sh.f0)
    fl = 2575
    flash(cam, fl, 4)
    hold = fl + 4 + 6                                     # 6 frames of stillness, then the cat bolts
    key(cat, "location", hold, (CAT_X, SPOT_Y, 0.555))
    key(cat, "rotation_euler", hold, (0, 0, 0))
    key(cat, "rotation_euler", hold + 3, (0, 0, R(90)))
    key(cat, "location", hold + 8, (CAT_X + 0.45, SPOT_Y - 0.1, 0.75))
    key(cat, "location", hold + 16, (CAT_X + 1.3, SPOT_Y - 0.3, 0.05))
    key(cat, "location", hold + 26, (CAT_X + 3.0, SPOT_Y - 0.4, 0.0))
    for P in ("JULE", "TEMAN", "MANEH"):
        expr_at(P, "kaget", hold + 4)
        pose_at(P, "photo_pose" if P == "MANEH" else "idle", hold + 2)
        pose_at(P, {"Head": (0, 0, R(-35)), "Spine": (0, 0, R(-10))}, hold + 14)
    for P in ("JULE", "TEMAN", "MANEH"):
        pose_at(P, "shock", 2680)
        expr_at(P, "marah" if P != "JULE" else "cemberut", 2690)


LINE_G = {"TEMAN": (-1.12, SPOT_Y, 0), "JULE": (-0.56, SPOT_Y, 0), "MANEH": (0.56, SPOT_Y, 0)}


def guling_glasses_carrier():
    g = bpy.data.objects["PROP_Guling_Root"]
    bpy.context.view_layer.update()
    car = bpy.data.objects.new("Guling_SpecsCarrier", None)
    bpy.context.scene.collection.objects.link(car)
    car.parent = g
    car.location = (0, -0.142, 0.80)
    bpy.context.view_layer.update()
    for ob in list(bpy.data.objects):
        if ob.name.startswith("Guling_Glass") and not (ob.parent and ob.parent.name.startswith("Guling_Glass")):
            mw = ob.matrix_world.copy()
            ob.parent = car
            ob.matrix_parent_inverse = car.matrix_world.inverted()
            ob.matrix_world = mw
    return car


def S10(sh):
    new_scene(sh)
    add_set("day")
    add_cast(LINE_G)
    add_props(["PROP_Guling"])
    g = bpy.data.objects["PROP_Guling_Root"]
    g.location = (0, SPOT_Y, 0)
    car = guling_glasses_carrier()
    # insert hand bringing the glasses (forearm + hand clay pieces glued to the carrier)
    skin = C.make_clay_mat("Insert_Skin", (0.80, 0.56, 0.40), 0.64, 0.14)
    sleeve = C.make_clay_mat("Insert_Sleeve", (0.88, 0.62, 0.14), 0.74)
    col = bpy.context.scene.collection
    hand = C.empty("Insert_Hand", (-0.19, 0.06, 0.0), car, col, 0.05)     # pinches the left temple, beside the rims
    C.sphere("Insert_HandMesh", (0, 0, 0), (0.042, 0.05, 0.04), skin, hand, col)
    C.capsule("Insert_Thumb", (0.03, -0.02, 0.012), (0, R(70), 0), 0.012, 0.04, skin, hand, col)
    C.capsule("Insert_Forearm", (-0.15, 0.05, 0.03), (0, R(80), R(-15)), 0.045, 0.26, sleeve, hand, col)
    key(car, "location", sh.f0, (0.05, -0.55, 1.25))
    key(car, "location", 2950, (0.05, -0.45, 1.05))
    key(car, "location", 3000, (0, -0.142, 0.80))         # "dipakein kacamata"
    key(hand, "location", 3005, (-0.19, 0.06, 0.0))
    key(hand, "location", 3030, (-0.55, -0.1, 0.2))
    key(hand, "scale", 3030, (1, 1, 1))
    key(hand, "scale", 3031, (0, 0, 0))
    camA = camera("CAM_S10_Insert", 38)
    cam_key(camA, sh.f0, (0.3, SPOT_Y - 0.95, 0.98), (-0.05, SPOT_Y, 0.84), 38)
    cam_key(camA, 3040, (0.25, SPOT_Y - 0.8, 0.96), (-0.05, SPOT_Y, 0.82), 38)
    camB = camera("CAM_S10_Hero", 22)
    cam_key(camB, 3041, (0.2, SPOT_Y - 1.05, 0.28), (0, SPOT_Y, 0.82), 22)
    cam_key(camB, sh.f1, (0.12, SPOT_Y - 0.8, 0.32), (0, SPOT_Y, 0.85), 22)
    sc = bpy.context.scene
    sc.camera = camA
    sc.timeline_markers.new("insert", frame=sh.f0).camera = camA
    sc.timeline_markers.new("hero", frame=3041).camera = camB
    for P in LINE_G:
        pose_at(P, "idle", sh.f0)
        expr_at(P, "neutral", sh.f0)
    pose_at("MANEH", {"Shoulder_L": (R(-40), R(-20), 0), "Elbow_L": (R(-60), 0, 0)}, 3120)   # "Kenalin..."
    expr_at("MANEH", "ketawa", 3120)
    expr_at("JULE", "ketawa", 3140)
    expr_at("TEMAN", "ketawa", 3140)


def S11(sh):
    new_scene(sh)
    add_set("day")
    add_cast({**LINE_G, "INDUNG": (PEEK[0], PEEK[1], 0)})
    add_props(["PROP_Guling"])
    bpy.data.objects["PROP_Guling_Root"].location = (0, SPOT_Y, 0)
    ind = [o for o in bpy.data.objects if o.get("chr") == "INDUNG"]
    for o in ind:
        o.hide_render = True
        o.hide_viewport = True
    for P in LINE_G:
        expr_at(P, "ketawa", sh.f0)
    pose_at("MANEH", "photo_pose", sh.f0)
    pose_at("JULE", {"Spine": (0, R(-6), 0)}, sh.f0)
    pose_at("TEMAN", {"Shoulder_L": (R(-20), R(-30), 0), "Elbow_L": (0, R(-120), 0)}, sh.f0)
    cam = pov_camera(sh, center_x=-0.28, lens=22)
    fl = 3242
    # phone photos used later (S12 zoom, S23 print): rendered from the POV without UI/flash, A = clean, B = face at window
    still = 3300
    pa, pb = STEX / "photo_S11_A.png", STEX / "photo_S11_B.png"
    render_still(pa, still, PHOTO_W, PHOTO_H, 16)
    for o in ind:
        if "expr" in o and o["expr"] != "neutral" or "fx" in o:
            continue
        o.hide_render = False
    render_still(pb, still, PHOTO_W, PHOTO_H, 16)
    for o in ind:
        o.hide_render = True
    # where the peeking face lands in the photo (UV), for the S12 zoom
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = PHOTO_W, PHOTO_H
    sc.frame_set(still)
    # hidden objects skip depsgraph matrix updates -> use the rig offsets (pelvis .72 + spine .06 + head .44 + .21) * scale
    sc_ind = BC.SPECS["INDUNG"].get("scale", 1.0)
    head = Vector((PEEK[0], PEEK[1], (0.72 + 0.06 + 0.44 + 0.21) * sc_ind))
    uv = world_to_camera_view(sc, cam, head)
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    (STEX / "photo_S11_peek_uv.json").write_text(json.dumps({"u": uv.x, "v": uv.y}), encoding="utf-8")
    hud(cam)
    flash(cam, fl, 4)
    handheld(cam, sh.f0, fl - 4, seed=21)


PHONE_ARM = {"Shoulder_R": (R(-60), 0, R(12)), "Elbow_R": (R(-75), 0, R(-25))}


def phone_in_hand(f):
    """World position for PROP_Phone_Root resting in MANEH's right hand (posed with PHONE_ARM) at frame f."""
    bpy.context.scene.frame_set(f)
    bpy.context.view_layer.update()
    hand = bpy.data.objects["MANEH_Elbow_R"].matrix_world @ Vector((0, 0, -0.225))
    return tuple(hand + Vector((0.0, 0.05, 0.10)))   # phone on the body side, hand behind its back


def S12(sh):
    new_scene(sh)
    add_set("dim")
    add_cast({"MANEH": (0.0, 0.2, 0)})
    add_props(["PROP_Phone"])
    phone = bpy.data.objects["PROP_Phone_Root"]
    pose_at("MANEH", {**PHONE_ARM, "Head": (R(14), 0, 0)}, sh.f0)
    ph = Vector(phone_in_hand(sh.f0))
    phone.location = ph
    phone.rotation_euler = (R(-12), 0, R(180))           # screen faces Maneh (+Y)
    expr_at("MANEH", "neutral", sh.f0)
    # screen: photo A -> B mix + zoom mapping around the peeking face
    m = bpy.data.materials["PROP_Phone_Screen"]
    nt = m.node_tree
    pa = nt.nodes["PHOTO_IMAGE"]
    pa.image = bpy.data.images.load(str(STEX / "photo_S11_A.png"))
    pa.extension = "EXTEND"
    pb = nt.nodes.new("ShaderNodeTexImage")
    pb.name = pb.label = "PHOTO_IMAGE_B"
    pb.image = bpy.data.images.load(str(STEX / "photo_S11_B.png"))
    pb.extension = "EXTEND"
    mixab = nt.nodes.new("ShaderNodeMix")
    mixab.name = "PHOTO_MIX_AB"
    mixab.data_type = "RGBA"
    ui_mix = [n for n in nt.nodes if n.type == "MIX" and n.name != "PHOTO_MIX_AB"][0]
    nt.links.new(pa.outputs["Color"], mixab.inputs["A"])
    nt.links.new(pb.outputs["Color"], mixab.inputs["B"])
    nt.links.new(mixab.outputs["Result"], ui_mix.inputs["A"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.name = "PHOTO_ZOOM"
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], pa.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], pb.inputs["Vector"])
    nt.nodes["UI_OVERLAY"].image = bpy.data.images.load(str(C.TEX_DIR / "ui_gallery.png"), check_existing=True)
    uv = json.loads((STEX / "photo_S11_peek_uv.json").read_text())
    cu, cv = uv["u"], uv["v"] + 0.03

    def zoom_key(f, z):
        mp.inputs["Scale"].default_value = (1 / z, 1 / z, 1)
        mp.inputs["Location"].default_value = (cu - cu / z, cv - cv / z, 0)
        mp.inputs["Scale"].keyframe_insert("default_value", frame=f)
        mp.inputs["Location"].keyframe_insert("default_value", frame=f)

    zoom_key(sh.f0, 1.0)
    zoom_key(3560, 1.0)
    zoom_key(3700, 3.6)                                  # pinch-zoom into the window behind Kang Guling
    zoom_key(sh.f1, 4.2)
    mixab.inputs["Factor"].default_value = 0.0
    mixab.inputs["Factor"].keyframe_insert("default_value", frame=3640)
    mixab.inputs["Factor"].default_value = 1.0
    mixab.inputs["Factor"].keyframe_insert("default_value", frame=3790)   # face fades in slowly (no jumpscare)
    col = bpy.context.scene.collection
    # camera: over the shoulder, straight push along the line of sight (lens + short dolly, fixed target,
    # never past the head) -> match-cut at CUT_S12 into the screen-filling photo, then the slow push to the face
    cam = camera("CAM_S12", 35)
    o = ph - Vector((0.06, -0.14, 1.27))                 # offsets authored for a phone at (0.06,-0.14,1.27)
    CUT_S12 = 3600
    p0 = Vector((-0.62, 0.62, 1.62))
    d = (Vector((0.06, -0.14, 1.27)) - p0).normalized()
    cam_key(cam, sh.f0, tuple(p0 + o), tuple(ph), 35)
    cam_key(cam, 3500, tuple(p0 + o), tuple(ph), 35)
    cam_key(cam, CUT_S12 - 1, tuple(p0 + d * 0.22 + o), tuple(ph), 70)
    cam_key(cam, CUT_S12, tuple(Vector((0.06, -0.03, 1.29)) + o), tuple(ph), 40)
    cam_key(cam, sh.f1, tuple(Vector((0.06, -0.06, 1.285)) + o), tuple(ph), 42)
    for fc in _fcurves(cam) + _fcurves(cam.data):
        for kp in fc.keyframe_points:
            if abs(kp.co.x - (CUT_S12 - 1)) < 0.5:
                kp.interpolation = "CONSTANT"            # hard cut, no sweep through Maneh / the room
    world_color((0.10, 0.13, 0.22), 0.22)                # dim but readable
    char_key_light((0.0, 0.2, 1.4), (-0.9, 1.4, 2.0), 45, (0.65, 0.72, 1.0))   # cool rim from behind
    fill = char_key_light((0.0, 0.0, 1.0), (1.6, -1.2, 1.6), 25, (0.55, 0.6, 0.85))
    fill.name = "LGT_RoomFill"
    sd = bpy.data.lights.new("LGT_PhoneScreen", "AREA")  # the phone screen is the main light on Maneh's face/hand
    sd.energy = 4.0
    sd.size = 0.08
    sd.color = (0.85, 0.9, 1.0)
    so = bpy.data.objects.new("LGT_PhoneScreen", sd)
    col.objects.link(so)
    so.location = ph + Vector((0, 0.02, 0))
    look_at(so, ph + Vector((0, 1, 0.2)))
    nt.nodes["SCREEN_EMISSION"].inputs["Strength"].default_value = max(1.5, nt.nodes["SCREEN_EMISSION"].inputs["Strength"].default_value)


def S13(sh):
    new_scene(sh)
    add_set("dim")
    add_cast({"MANEH": (0.0, 0.2, 0)})
    add_props(["PROP_Phone"])
    phone = bpy.data.objects["PROP_Phone_Root"]
    char_key_light((0, 0.2, 1.4), (0.8, -1.4, 1.9), 55, (0.85, 0.9, 1.0))
    expr_at("MANEH", "kaget", sh.f0)
    fx_at("MANEH", "sweat", sh.f0, True)
    pose_at("MANEH", PHONE_ARM, sh.f0)
    ph0 = phone_in_hand(sh.f0)
    pose_at("MANEH", "shock", 3832)
    pose_at("MANEH", {**BC.POSES["shock"], "Spine": (R(-10), 0, 0)}, sh.f1)
    key(phone, "location", sh.f0, ph0)
    key(phone, "rotation_euler", sh.f0, (R(-12), 0, R(180)))
    key(phone, "location", 3830, (ph0[0], ph0[1] - 0.02, ph0[2] + 0.05))
    key(phone, "location", 3870, (0.25, 0.2 - 0.5, 2.15))
    key(phone, "rotation_euler", 3870, (R(400), R(200), R(260)))
    key(phone, "location", sh.f1, (0.32, 0.2 - 0.55, 2.45))
    key(phone, "rotation_euler", sh.f1, (R(560), R(260), R(330)))
    cam = camera("CAM_S13", 30)
    tgt = (0.0, 0.2, 1.45)
    cam_key(cam, sh.f0, (0.25, -1.45, 1.1), (1.4, 0.2, 1.3), 30)          # whip-pan in from the right
    cam_key(cam, 3824, (0.22, -1.45, 1.12), (-0.08, 0.2, 1.42), 30)
    cam_key(cam, 3829, (0.2, -1.45, 1.12), tgt, 30)
    cam_key(cam, sh.f1, (0.18, -1.3, 1.15), (0.02, 0.2, 1.5), 28)


def S14(sh):
    new_scene(sh)
    add_set("day")
    add_cast({"MANEH": (-0.62, 0.75, 180), "INDUNG": (PEEK[0], PEEK[1], 0)})
    char_key_light((PEEK[0], PEEK[1], 1.5), (0.3, 1.2, 2.2), 30)
    pose_at("MANEH", {"Head": (R(-4), 0, 0)}, sh.f0)
    expr_at("MANEH", "kaget", sh.f0)
    akimbo = {"Shoulder_L": (0, R(-35), 0), "Elbow_L": (0, R(85), 0), "Shoulder_R": (0, R(35), 0), "Elbow_R": (0, R(-85), 0),
              "Head": (0, 0, R(-6))}
    pose_at("INDUNG", akimbo, sh.f0)
    expr_at("INDUNG", "marah", sh.f0)
    pose_at("INDUNG", akimbo, 4030)
    for i, f in enumerate(range(4060, sh.f1, 22)):       # ngomel: hands stay on the hips behind the wall, head/body wag
        pose_at("INDUNG", {**akimbo, "Head": (R(6), 0, R(-9 if i % 2 else 6)), "Spine": (R(5), 0, R(-4 if i % 2 else 4))}, f)
    cam = camera("CAM_S14", 35)
    cam_key(cam, sh.f0, (0.05, -0.45, 1.62), (0.05, PEEK[1], 1.3), 30)
    cam_key(cam, sh.f1, (0.12, -0.2, 1.6), (0.1, PEEK[1], 1.35), 32)


def prep_flashback():
    """Sepia still of teenage Indung posing in a 3-girl photo (S15 flashback card)."""
    out = STEX / "flashback_sepia.png"
    C.clear_scene()
    sc = bpy.context.scene
    w = bpy.data.worlds.new("FB")
    w.use_nodes = True
    sc.world = w
    col = sc.collection
    bg = C.make_surface_mat("FB_Wall", (0.80, 0.74, 0.62), 0.9)
    C.plane("FB_Back", (0, 1.0, 1.5), (6, 4), bg, col, rot=(R(90), 0, 0))
    C.plane("FB_Floor", (0, 0, 0), (6, 6), bg, col)
    specs = {"MUDA1": dict(BC.SPECS["INDUNG"], col="CHR_muda1", scale=0.97, hijab=(0.30, 0.05, 0.09)),
             "MUDA2": dict(BC.SPECS["JULE"], col="CHR_muda2", hijab=(0.20, 0.30, 0.45), shirt=(0.8, 0.8, 0.75)),
             "MUDA3": dict(BC.SPECS["JULE"], col="CHR_muda3", hijab=(0.35, 0.45, 0.30), pants=(0.4, 0.3, 0.3))}
    for i, (P, sp) in enumerate(specs.items()):
        r = BC.build_character(P, sp)
        r.location = ((-0.62, 0.0, 0.62)[i], 0, 0)
        BC.set_expression(P, "ketawa")
    BC.apply_pose("MUDA1", "photo_pose")
    cd = bpy.data.cameras.new("FB_Cam")
    cd.lens = 32
    cam = bpy.data.objects.new("FB_Cam", cd)
    col.objects.link(cam)
    cam.location = (0, -2.7, 1.35)
    look_at(cam, (0, 0, 1.1))
    sc.camera = cam
    for nm, loc, en in (("k", (-1.5, -2.5, 2.5), 300), ("f", (1.5, -2, 1.5), 120)):
        ld = bpy.data.lights.new(nm, "AREA")
        ld.energy = en
        ld.size = 2
        lo = bpy.data.objects.new(nm, ld)
        col.objects.link(lo)
        lo.location = loc
        look_at(lo, (0, 0, 1))
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.eevee.taa_render_samples = 16
    raw = STEX / "flashback_raw.png"
    sc.render.filepath = str(raw)
    bpy.ops.render.render(write_still=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-vf",
                    "colorchannelmixer=.393:.769:.189:0:.349:.686:.168:0:.272:.534:.131,vignette=PI/4,noise=alls=12:allf=u",
                    str(out)], check=True)
    return out


def S15(sh):
    fb = STEX / "flashback_sepia.png"
    if not fb.exists():
        prep_flashback()
    new_scene(sh)
    add_set("day")
    door = (2.55, 0.6)
    add_cast({"INDUNG": (door[0], door[1], -90), "MANEH": (0.3, 0.45, 90)})   # Indung faces -X, Maneh faces +X
    char_key_light((1.4, 0.5, 1.4), (1.0, -1.0, 2.3), 60)
    expr_at("MANEH", "kaget", sh.f0)
    pose_at("MANEH", "idle", sh.f0)
    expr_at("MANEH", "neutral", 4420)
    pose_at("MANEH", {"Head": (0, 0, R(-6))}, 4420)
    expr_at("INDUNG", "neutral", sh.f0)
    pose_at("INDUNG", "idle", sh.f0)
    move("INDUNG", sh.f0 + 10, 4340, door, (1.45, 0.45))
    expr_at("INDUNG", "ketawa", 4375)                     # "ibumu malah ketawa"
    pose_at("INDUNG", "laugh", 4385)
    for i, f in enumerate(range(4400, sh.f1, 18)):
        pose_at("INDUNG", {**BC.POSES["laugh"], "Spine": (R(-10 if i % 2 else -5), 0, 0)}, f)
    cam = camera("CAM_S15", 28)
    cam_key(cam, sh.f0, (0.15, -1.75, 1.4), (1.9, 0.6, 1.2), 28)       # from the room side: Indung's face 3/4, Maneh foreground
    cam_key(cam, 4340, (0.1, -1.6, 1.4), (1.2, 0.5, 1.2), 28)
    cam_key(cam, sh.f1, (0.2, -1.4, 1.4), (1.15, 0.5, 1.25), 30)
    # 1 s sepia flashback card ("Mamah juga dulu dimarahin")
    m = C.make_image_mat("Flashback_Mat", fb, 1.0, "FLASHBACK")
    hh = frame_half_height(cam, 0.1)
    bpy.ops.mesh.primitive_plane_add(size=1.0)
    card = bpy.context.active_object
    card.name = "FX_FlashbackCard"
    card.data.materials.append(m)
    card.scale = (2 * hh * 9 / 16 * 1.05, 2 * hh * 1.05, 1)
    card.parent = cam
    card.location = (0, 0, -0.1)
    fb0 = 4590                                             # "dulu" (~76.5 s)
    for f, vis in ((sh.f0, False), (fb0, True), (fb0 + 60, False)):
        card.hide_render = card.hide_viewport = not vis
        card.keyframe_insert("hide_render", frame=f)
        card.keyframe_insert("hide_viewport", frame=f)


def S16(sh):
    new_scene(sh)
    add_set("day")
    add_cast({"MANEH": (0.0, SPOT_Y - 0.3, 0)})
    scratch_a = {"Shoulder_R": (R(-20), R(58), 0), "Elbow_R": (0, R(140), 0), "Head": (R(4), 0, R(-10))}
    scratch_b = {"Shoulder_R": (R(-20), R(58), 0), "Elbow_R": (0, R(128), 0), "Head": (R(4), 0, R(-10))}
    pose_at("MANEH", "idle", sh.f0)
    for i, f in enumerate(range(4760, sh.f1, 8)):
        pose_at("MANEH", scratch_a if i % 2 else scratch_b, f)
    expr_at("MANEH", "neutral", sh.f0)
    q = text3d("QMark", "?", (0.0, SPOT_Y - 0.3, 1.95), (R(90), 0, 0), 0.32, (1.0, 0.85, 0.2), emit=1.5, extrude=0.03)
    cam = camera("CAM_S16_Orbit", 38)
    tr = q.constraints.new("TRACK_TO")
    tr.target = cam
    tr.track_axis = "TRACK_Z"
    tr.up_axis = "UP_Y"
    key(q, "scale", sh.f0, (0, 0, 0))
    key(q, "scale", 4918, (0, 0, 0))                       # "asalnya dari mana?"
    key(q, "scale", 4928, (1.3, 1.3, 1.3))
    key(q, "scale", 4936, (1, 1, 1))
    c = Vector((0, SPOT_Y - 0.3, 1.45))
    for f, ang in ((sh.f0, -35), (sh.f1, 25)):
        a = R(ang)
        loc = c + Vector((1.7 * math.sin(a), -1.7 * math.cos(a), 0.15))
        cam_key(cam, f, tuple(loc), (0, SPOT_Y - 0.3, 1.38), 38)


def S17(sh):
    new_scene(sh)
    world_color((0.55, 0.58, 0.62), 0.5)
    add_props(["PROP_MapAsia"])
    col = bpy.context.scene.collection
    C.plane("BG_Table", (0, 0, -0.07), (12, 12), C.make_surface_mat("Map_Table", (0.45, 0.30, 0.18), 0.6, "wood"), col)
    for nm, loc, en in (("LGT_MapKey", (-1.5, -2.5, 4), 500), ("LGT_MapFill", (2.5, -1.5, 3), 200)):
        ld = bpy.data.lights.new(nm, "AREA")
        ld.energy = en
        ld.size = 3
        lo = bpy.data.objects.new(nm, ld)
        col.objects.link(lo)
        lo.location = loc
        look_at(lo, (0, 0, 0))
    vn = bpy.data.materials["MAP_Label_VN"].node_tree.nodes["Emission"].inputs["Strength"]
    jp = bpy.data.materials["MAP_Label_JP"].node_tree.nodes["Emission"].inputs["Strength"]
    lvn = bpy.data.materials["Map_LandVietnam"]
    ljp = bpy.data.materials["Map_LandJepang"]

    def lit(f, v, j):
        vn.default_value = 4.0 if v else 0.25
        jp.default_value = 4.0 if j else 0.25
        vn.keyframe_insert("default_value", frame=f)
        jp.keyframe_insert("default_value", frame=f)

    lit(sh.f0, False, False)
    lit(5015, True, False)                                 # "Vietnam"
    lit(5146, False, True)                                 # "Jepang"
    t = 0
    for f in range(5265, 5352, 14):                        # "nggak ada yang yakin" -> blink alternately
        lit(f, t % 2 == 0, t % 2 == 1)
        t += 1
    lit(5352, False, True)                                 # "paling masuk akal": Japan stays lit
    for fl in lvn.node_tree.nodes, ljp.node_tree.nodes:
        pass
    q = bpy.data.objects["Map_Question"]
    key(q, "scale", sh.f0, (0, 0, 0))
    key(q, "scale", 5265, (0, 0, 0))
    key(q, "scale", 5275, (1.2, 1.2, 1.2))
    key(q, "scale", 5340, (1, 1, 1))
    key(q, "scale", 5352, (0, 0, 0))
    cam = camera("CAM_S17", 40)
    cam_key(cam, sh.f0, (0.15, -2.2, 4.4), (0.15, 0.35, 0.0), 32)
    cam_key(cam, 5352, (0.2, -1.9, 4.0), (0.2, 0.4, 0.0), 32)
    cam_key(cam, 5470, (0.95, -0.5, 1.45), (0.95, 0.8, 0.1), 40)   # dolly to Japan
    cam_key(cam, sh.f1, (0.95, -0.38, 1.35), (0.95, 0.82, 0.1), 40)


def add_tripod_camera(x=-0.95, y=-2.5):
    col = bpy.context.scene.collection
    wood = C.make_surface_mat("Tripod_Wood", (0.35, 0.22, 0.12), 0.6, "wood")
    black = C.make_clay_mat("Tripod_Cloth", (0.03, 0.03, 0.03), 0.9, 0.0, 0.06)
    brass = C.make_clay_mat("Tripod_Brass", (0.75, 0.55, 0.25), 0.35)
    root = C.empty("OldCam_Root", (x, y, 0), None, col, 0.2)
    for i in range(3):
        a = R(90 + i * 120)
        C.cylinder(f"OldCam_Leg_{i}", (0.18 * math.cos(a), 0.18 * math.sin(a), 0.62), (R(-12) * math.sin(a), R(12) * math.cos(a), 0),
                   0.018, 1.3, wood, root, col, bevel=0.0, verts=10)
    C.box("OldCam_Box", (0, 0, 1.33), (0.26, 0.32, 0.24), wood, col, root, bevel=0.01)
    C.cylinder("OldCam_Lens", (0, 0.20, 1.33), (R(90), 0, 0), 0.06, 0.12, brass, root, col, bevel=0.005)
    C.box("OldCam_Cloth", (0, -0.2, 1.30), (0.34, 0.35, 0.36), black, col, root, bevel=0.05)
    C.box("OldCam_ClothDrape", (0, -0.36, 1.05), (0.36, 0.06, 0.45), black, col, root, bevel=0.03)


def old_photo_scene(sh, tripod=True):
    new_scene(sh)
    append(ASSETS / "props_foto.blend", ["PROP_OldPhotoDiorama"])
    for o in bpy.data.objects:
        if o.type == "CAMERA":
            bpy.data.objects.remove(o, do_unlink=True)
    BC.apply_pose("KAKEK", "sit")
    world_color((0.9, 0.8, 0.6), 0.35)
    if tripod:
        add_tripod_camera()
    sepiaize()
    world_color((0.55, 0.45, 0.32), 0.35)


def S18(sh):
    old_photo_scene(sh)
    cam = camera("CAM_S18_Crane", 32)
    cam_key(cam, sh.f0, (0.9, -4.9, 3.1), (-0.2, 0.3, 0.9), 26)
    cam_key(cam, sh.f1, (0.7, -4.4, 1.3), (-0.25, 0.3, 0.95), 26)


def S19(sh):
    old_photo_scene(sh, tripod=False)
    col = bpy.context.scene.collection
    wood = C.make_surface_mat("Cane_Wood", (0.30, 0.18, 0.09), 0.5, "wood")
    C.cylinder("Kakek_Cane", (-0.32, -0.42, 0.47), (R(-6), 0, 0), 0.017, 0.94, wood, None, col, bevel=0.0, verts=12)
    C.torus("Kakek_CaneHook", (-0.32, -0.47, 0.95), (0, R(90), 0), 0.05, 0.017, wood, None, col, 24, 8)
    sepiaize()
    BC.set_expression("KAKEK", "neutral")
    expr_at("KAKEK", "neutral", sh.f0)
    pose_at("KAKEK", "sit", sh.f0)
    cough = {**BC.POSES["sit"], "Head": (R(10), 0, 0), "Spine": (R(6), 0, 0)}
    for f in (5990, 6006):
        pose_at("KAKEK", cough, f)
        expr_at("KAKEK", "ketawa", f)
        pose_at("KAKEK", "sit", f + 8)
        expr_at("KAKEK", "neutral", f + 8)
    cam = camera("CAM_S19_CU", 40)
    cam_key(cam, sh.f0, (0.25, -1.55, 1.3), (0.0, 0.0, 1.05), 40)
    cam_key(cam, sh.f1, (0.15, -1.3, 1.28), (0.0, 0.0, 1.08), 42)
    ld = bpy.data.lights.new("LGT_Warm", "AREA")
    ld.energy = 60
    ld.color = (1.0, 0.8, 0.55)
    lo = bpy.data.objects.new("LGT_Warm", ld)
    col.objects.link(lo)
    lo.location = (0.8, -1.0, 1.8)
    look_at(lo, (0, 0, 1.2))


def head_world(P):
    bpy.context.view_layer.update()
    return bpy.data.objects[f"{P}_HeadMesh"].matrix_world.translation.copy()


def S20(sh):
    old_photo_scene(sh)
    bpy.data.objects["OldCam_Root"].hide_render = True
    for o in bpy.data.objects:
        if o.name.startswith("OldCam_"):
            o.hide_render = True
    expr_at("KAKEK", "neutral", sh.f0)
    cam = camera("CAM_S20", 30)
    cam_key(cam, sh.f0, (0.0, -4.2, 1.2), (0.0, 0.3, 1.0), 30)
    cam_key(cam, 6250, (0.0, -4.0, 1.2), (0.0, 0.3, 1.0), 30)
    order = ["FAM_ANAK1", "FAM_BAPAK", "FAM_IBU", "FAM_ANAK2"]
    f = 6262
    for P in order:                                        # "siapa yang paling mungkin mati duluan?"
        h = head_world(P)
        cam_key(cam, f, (h.x * 0.7, -2.2, h.z + 0.05), tuple(h), 50)
        cam_key(cam, f + 30, (h.x * 0.7, -2.15, h.z + 0.05), tuple(h), 50)
        f += 42
    h = head_world("KAKEK")
    cam_key(cam, 6471, (0.0, -1.9, h.z + 0.05), tuple(h), 55)       # "yang paling tua"
    cam_key(cam, sh.f1, (0.0, -1.6, h.z + 0.04), tuple(h), 58)
    expr_at("KAKEK", "ketawa", 6480)


def S21(sh):
    old_photo_scene(sh)
    for o in bpy.data.objects:
        if o.name.startswith("OldCam_"):
            o.hide_render = True
    cam = camera("CAM_S21", 30)
    cam_key(cam, sh.f0, (0.0, -4.0, 1.25), (0.0, 0.3, 1.05), 30)
    cam_key(cam, sh.f1, (0.0, -3.7, 1.25), (0.0, 0.3, 1.1), 30)
    groups = [["FAM_ANAK2_Root"], ["FAM_ANAK1_Root"], ["FAM_IBU_Root"], ["FAM_BAPAK_Root"],
              [o.name for o in bpy.data.objects if o.name.startswith("Old_Plant")],
              [o.name for o in bpy.data.objects if o.name.startswith("Old_Chair")] + ["KAKEK_Root"]]
    f = 6600
    for grp in groups:                                     # details vanish one by one
        for n in grp:
            ob = bpy.data.objects[n]
            s = ob.scale.copy()
            key(ob, "scale", sh.f0, s)
            key(ob, "scale", f, s)
            key(ob, "scale", f + 6, s * 1.08)
            key(ob, "scale", f + 16, s * 0.001)
        f += 45
    sepiaize()
    txt = text3d("MythText", "YANG DI TENGAH\nMATI DULUAN", (0, -0.4, 1.85), (R(90), 0, 0), 0.26, (0.06, 0.035, 0.02), extrude=0.03)
    key(txt, "scale", sh.f0, (0, 0, 0))
    key(txt, "scale", 6775, (0, 0, 0))                     # '"yang di tengah mati duluan"'
    key(txt, "scale", 6790, (1.1, 1.1, 1.1))
    key(txt, "scale", 6800, (1, 1, 1))


def S22(sh):
    new_scene(sh)
    add_set("day")
    add_props(["PROP_Guling", "PROP_Pisang"])
    g = bpy.data.objects["PROP_Guling_Root"]
    g.location = (0, SPOT_Y, 0)
    col = bpy.context.scene.collection
    cover = bpy.data.materials["Guling_Cover"]
    for sd, sx in (("L", 1), ("R", -1)):                   # stubby clay arms so Kang Guling can hold the banana
        C.capsule(f"Guling_Arm_{sd}", (0.10 * sx, -0.15, 0.36), (R(70), 0, R(-35 * sx)), 0.035, 0.2, cover, g, col)
        C.sphere(f"Guling_Mitten_{sd}", (0.05 * sx, -0.25, 0.33), (0.04, 0.04, 0.04), cover, g, col)
    pis = bpy.data.objects["PROP_Pisang_Root"]
    pis.parent = g
    pis.location = (0, -0.28, 0.31)
    pis.rotation_euler = (R(-15), R(-10), 0)
    cam = camera("CAM_S22", 38)
    cam_key(cam, sh.f0, (0.0, SPOT_Y - 1.25, 0.95), (0, SPOT_Y, 0.72), 38)
    char_key_light((0, SPOT_Y, 0.8), (-0.8, 0.0, 1.8), 40)


def S23(sh):
    new_scene(sh)
    add_set("day")
    add_cast({"MANEH": (0.0, 1.05, 0)})
    col = bpy.context.scene.collection
    wood = C.make_surface_mat("Meja_Wood", (0.42, 0.25, 0.12), 0.5, "wood")
    C.box("Meja_Top", (0, 0.4, 0.45), (0.9, 0.5, 0.04), wood, col, bevel=0.01)
    for i, (dx, dy) in enumerate(((-0.4, -0.2), (0.4, -0.2), (-0.4, 0.2), (0.4, 0.2))):
        C.box(f"Meja_Leg_{i}", (dx, 0.4 + dy, 0.22), (0.04, 0.04, 0.44), wood, col, bevel=0.004)
    paper = C.make_clay_mat("Print_Paper", (0.97, 0.96, 0.93), 0.7)
    C.box("Print_Card", (0.05, 0.38, 0.473), (0.17, 0.32, 0.004), paper, col, bevel=0.001, rot=(0, 0, R(12)))
    pm = C.make_image_mat("Print_Photo", STEX / "photo_S11_A.png", 0.15, "PRINT_IMAGE")
    C.plane("Print_Image", (0.05, 0.38, 0.476), (0.15, 0.30), pm, col, rot=(0, 0, R(12)))
    expr_at("MANEH", "neutral", sh.f0)
    expr_at("MANEH", "ketawa", 7230)
    pose_at("MANEH", "idle", sh.f0)
    pose_at("MANEH", {"Spine": (R(-6), 0, 0), "Head": (R(-8), 0, 0), "Shoulder_L": (R(-20), 0, R(10)), "Elbow_L": (R(-80), 0, R(-30)),
                      "Shoulder_R": (R(-20), 0, R(-10)), "Elbow_R": (R(-80), 0, R(30))}, 7260)   # lega, hand on chest
    cam = camera("CAM_S23_Tilt", 35)
    cam_key(cam, sh.f0, (0.1, -0.45, 1.05), (0.05, 0.38, 0.47), 35)
    cam_key(cam, 7180, (0.1, -0.45, 1.05), (0.05, 0.38, 0.47), 35)
    cam_key(cam, 7290, (0.1, -0.6, 1.25), (0.0, 1.05, 1.36), 35)    # tilt up to relieved Maneh
    cam_key(cam, sh.f1, (0.1, -0.55, 1.27), (0.0, 1.05, 1.38), 36)


def S24(sh):
    new_scene(sh)
    add_set("day")
    add_cast({"MANEH": (-1.3, SPOT_Y, 0), "JULE": (-0.7, SPOT_Y, 0), "TEMAN": (0.62, SPOT_Y, 0)})
    cam = camera("CAM_S24", 25)
    cam_key(cam, sh.f0, (-0.2, -1.75, 1.42), (-0.25, SPOT_Y, 1.12), 25)
    cam_key(cam, sh.f1, (-0.05, -1.55, 1.42), (-0.05, SPOT_Y, 1.14), 25)
    expr_at("MANEH", "ketawa", sh.f0)
    expr_at("TEMAN", "ketawa", sh.f0)
    pose_at("MANEH", "idle", sh.f0)
    pose_at("TEMAN", "idle", sh.f0)
    preset_at("JULE", "jule_pout", sh.f0)
    # "Saha nu pangkolotna? Eta nu kudu di tengah" -> Maneh pushes, Teman pulls Jule into the middle
    pose_at("MANEH", "push_right", 7440)
    pose_at("TEMAN", "push_left", 7440)
    preset_at("JULE", "jule_protest", 7445)
    for P, a, b in (("MANEH", -1.3, -0.62), ("JULE", -0.7, 0.0)):
        root_key(P, 7460, x=a)
        root_key(P, 7560, x=b)
    root_key("TEMAN", 7460, x=0.62)
    root_key("TEMAN", 7560, x=0.62)
    pose_at("MANEH", "push_right", 7560)
    pose_at("TEMAN", "push_left", 7560)
    pose_at("MANEH", "photo_pose", 7600)
    pose_at("TEMAN", "idle", 7600)
    preset_at("JULE", "jule_protest", 7600)
    preset_at("JULE", "jule_finger_up", 7640)              # protests with the raised finger
    preset_at("JULE", "jule_finger_up", 7720)
    preset_at("JULE", "jule_protest", 7735)


def S25(sh):
    new_scene(sh)
    add_set("day")
    add_cast({"MANEH": (-0.62, SPOT_Y, 0), "JULE": (0.0, SPOT_Y, 0), "TEMAN": (0.62, SPOT_Y, 0)})
    cam = pov_camera(sh)
    hud(cam)
    expr_at("MANEH", "ketawa", sh.f0)
    expr_at("TEMAN", "ketawa", sh.f0)
    expr_at("JULE", "cemberut", sh.f0)
    pose_at("MANEH", "photo_pose", sh.f0)
    pose_at("TEMAN", {"Shoulder_L": (R(-20), R(-30), 0), "Elbow_L": (0, R(-120), 0)}, sh.f0)
    pose_at("JULE", {"Shoulder_L": (0, 0, R(8)), "Shoulder_R": (0, 0, R(-8)), "Head": (R(6), 0, R(-6)), "Spine": (R(4), 0, 0)}, sh.f0)
    fl = sh.F(0.22)
    handheld(cam, sh.f0, fl - 4, seed=25)
    flash(cam, fl, 4)


BUILDERS = {k: v for k, v in globals().items() if k[:1] == "S" and k[1:].isdigit()}


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    order = args or sorted(BUILDERS)
    for sid in order:
        sh = Shot(sid)
        BUILDERS[sid](sh)
        bpy.context.scene.frame_set(sh.f0)
        save(sh)


if __name__ == "__main__":
    main()
