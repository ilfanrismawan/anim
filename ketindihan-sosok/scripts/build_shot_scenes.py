"""Phase 7 blocking for ketindihan-sosok: one self-contained Blender scene per shot -> scenes/shot_SXX.blend.

- Native 60 fps authoring: every key is placed with f_at(seconds) relative to the shot start (no retime pass).
- Appends ketindihan assets READ-ONLY (../ketindihan/assets) + new assets (assets/). Source files are never saved.
- Frame-based drivers in appended ketindihan assets (frame/30) are rewritten to frame/60 in the shot scene only.
- No text/overlays/subtitles. Eevee only. Camera = CAM_SXX + CAM_SXX_Target (Track-To).
- Timing comes from shot_plan.json (VO-aligned when timing_status says so).
Usage: blender -b --factory-startup --python scripts/build_shot_scenes.py -- [S01 S02 ...]   (no ids = all)"""
import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
PROJECT = HERE.parent
sys.path.insert(0, str(PROJECT.parent / "ketindihan" / "scripts"))

import bpy  # noqa: E402
from mathutils import Vector, Euler, Matrix  # noqa: E402
import kt_pose as P  # noqa: E402
import kt_look  # noqa: E402
import kt_fx as F  # noqa: E402
import kt_neuro as N  # noqa: E402
import kt_xray as X  # noqa: E402

FPS = 60
PLAN = json.loads((PROJECT / "shot_plan.json").read_text(encoding="utf-8"))
SHOTS = {s["id"]: s for s in PLAN["shots"]}
ASSETS = PROJECT / "assets"
deg = math.radians
DUR = {}          # sid -> seconds


def f_at(sec):
    return max(1, int(round(sec * FPS)) + 1)


# ---------------------------------------------------------------- generic helpers
def fresh(mood="night"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    kt_look.apply_look(sc, mood, "final")      # 32 samples, full shadows: settings travel with the .blend (vast.ai)
    sc.render.resolution_percentage = 100
    sc.render.fps, sc.render.fps_base = FPS, 1.0
    return sc


def studio_world(sc, key=1200, rim=900):
    w = bpy.data.worlds.new("WORLD_Studio")
    sc.world = w
    if w.node_tree is None:
        w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.008, 0.01, 0.025, 1)
    for name, loc, e, c in (("Key", (-2, -3, 3), key, (0.85, 0.88, 1.0)), ("Rim", (3, 3, 2), rim, (0.5, 0.6, 1.0))):
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy, ld.color, ld.size = e, c, 2
        o = bpy.data.objects.new(f"LIGHT_Studio{name}", ld)
        sc.collection.objects.link(o)
        o.location = loc
        o.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def bedroom(kid=True):
    P.append_collection("SET_bedroom.blend", "SET_bedroom")
    P.set_world_from("SET_bedroom.blend", "WORLD_Night")
    if kid:
        P.append_collection("CHR_kid.blend", "CHR_kid")
        P.place_kid_lying()


def append_local(blend, coll):
    with bpy.data.libraries.load(str(ASSETS / blend), link=False) as (src, dst):
        dst.collections = [coll]
    c = bpy.data.collections[coll]
    bpy.context.scene.collection.children.link(c)
    return c


def W(name):
    bpy.context.view_layer.update()
    return bpy.data.objects[name].matrix_world.translation.copy()


def _fcurves(idb):
    act = idb.animation_data.action
    try:
        return list(act.fcurves)
    except AttributeError:
        out = []
        for layer in act.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    out += list(bag.fcurves)
        return out


def key(obj, prop, secs_vals, interp=None):
    """Keyframe a custom prop ('["x"]') or RNA path at [(seconds, value), ...] (seconds from shot start)."""
    for s, v in secs_vals:
        if prop.startswith('["'):
            obj[prop[2:-2]] = v
        else:
            setattr(obj, prop, v)
        obj.keyframe_insert(prop, frame=f_at(s))
    if interp and obj.animation_data and obj.animation_data.action:
        for fc in _fcurves(obj):
            if fc.data_path == prop:
                for kp in fc.keyframe_points:
                    kp.interpolation = interp


def key_pose(rig_name, sec, root_name=None):
    rig = bpy.data.objects[rig_name]
    for pb in rig.pose.bones:
        pb.keyframe_insert("rotation_quaternion", frame=f_at(sec))
        pb.keyframe_insert("location", frame=f_at(sec))
    if root_name:
        r = bpy.data.objects[root_name]
        r.keyframe_insert("location", frame=f_at(sec))
        r.keyframe_insert("rotation_euler", frame=f_at(sec))


def camera(sc, sid, keys, lens=35.0, clip=0.01):
    """keys: [(sec, cam_loc, target_loc, lens_or_None), ...]"""
    cd = bpy.data.cameras.new(f"CAM_{sid}")
    cam = bpy.data.objects.new(f"CAM_{sid}", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    tgt = bpy.data.objects.new(f"CAM_{sid}_Target", None)
    sc.collection.objects.link(tgt)
    tgt.empty_display_size = 0.05
    tr = cam.constraints.new("TRACK_TO")
    tr.target, tr.track_axis, tr.up_axis = tgt, "TRACK_NEGATIVE_Z", "UP_Y"
    cd.clip_start, cd.clip_end = clip, 300
    cd.lens = lens
    for s, loc, t, ln in keys:
        f = f_at(s)
        cam.location = Vector(loc)
        cam.keyframe_insert("location", frame=f)
        tgt.location = Vector(t)
        tgt.keyframe_insert("location", frame=f)
        if ln:
            cd.lens = ln
            cd.keyframe_insert("lens", frame=f)
    return cam


def dof(cam, keys, fstop=2.0):
    """keys: [(sec, focus_distance_m)]"""
    cd = cam.data
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = fstop
    for s, d in keys:
        cd.dof.focus_distance = d
        cd.dof.keyframe_insert("focus_distance", frame=f_at(s))


def fix_frame_drivers():
    """Appended ketindihan assets use frame/30 time drivers; this project is native 60 fps."""
    ids = list(bpy.data.objects) + list(bpy.data.materials) + list(bpy.data.node_groups) + list(bpy.data.lights)
    for idb in ids:
        for holder in (idb, getattr(idb, "node_tree", None)):
            ad = getattr(holder, "animation_data", None) if holder is not None else None
            if not ad:
                continue
            for d in ad.drivers:
                if "frame/30" in d.driver.expression:
                    d.driver.expression = d.driver.expression.replace("frame/30", "frame/60")


def brain_cutaway():
    """BRAIN_Root.cutaway driver is not honoured at render: drop the drivers on the copy and hide explicitly."""
    hr = bpy.data.objects["BRAIN_Hemisphere.R"]
    for path in ("hide_render", "hide_viewport"):
        hr.driver_remove(path)
    hr.hide_render = hr.hide_viewport = True


def fx_quiet(figure=0.0, chest=0.0, stream=False):
    bpy.data.objects["FX_ShadowFigure"]["fx_form"] = figure
    bpy.data.objects["FX_ChestWeight"]["fx_form"] = chest
    bpy.data.objects["FX_DreamStream"].hide_render = not stream


def finish(sc, sid):
    s = SHOTS[sid]
    n = s["end_frame"] - s["start_frame"] + 1
    fix_frame_drivers()
    sc.frame_start, sc.frame_end = 1, n
    sc.render.fps, sc.render.fps_base = FPS, 1.0
    sc["shot_id"] = sid
    sc["timeline_range"] = f"{s['start_frame']}-{s['end_frame']}"
    sc["timing_status"] = PLAN.get("timing_status", "provisional")
    sc["narration"] = s.get("vo_text_spoken_here", s["narration"])
    sc["mood"] = s.get("mood", "night")
    out = PROJECT / "scenes" / f"shot_{sid}.blend"
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
    print("SAVED", out, n, "frames")


def kid():
    return bpy.data.objects["KID_Root"]


# ---------------------------------------------------------------- shots
def S01(sid, d):
    """Hook: ECU eye (profile) with the blurry figure already in the corner; rack focus eye -> corner."""
    sc = fresh("night"); bedroom(); F.append_fx(); fx_quiet()
    fig = F.place_shadow_figure(form=0.3)
    key(fig, '["fx_form"]', [(0, 0.3), (d, 0.9)])
    k = kid(); k["eyes_open"] = 1.0; k["eye_look_x"] = -0.75; k["eye_look_y"] = -0.35; k["brow_worry"] = 0.8
    e = W("ANCHOR_EyeL"); fh = W("ANCHOR_FigureHead")
    away = (e - fh).normalized()
    cam_p = e + away * 0.16 + Vector((0.05, 0, 0.05))
    t = e + (fh - e) * 0.5
    cam = camera(sc, sid, [(0, cam_p, t, 32), (d, cam_p, t, 32)])
    dof(cam, [(0, (e - cam_p).length), (min(0.4, d * 0.2), (e - cam_p).length), (d * 0.85, (fh - cam_p).length)], fstop=1.6)
    finish(sc, sid)


def S02(sid, d):
    """POV from the pillow: the faceless figure stands in the corner; very slow push."""
    sc = fresh("night"); bedroom(); F.append_fx(); fx_quiet()
    fig = F.place_shadow_figure(form=0.9)
    key(fig, '["fx_form"]', [(0, 0.85), (d, 1.0)])
    N.hide_head_shell()
    hd = W("ANCHOR_HeadCenter"); fh = W("ANCHOR_FigureHead")
    start = hd + Vector((0, -0.05, 0.16)); dirv = (fh - start).normalized()
    camera(sc, sid, [(0, start, fh - Vector((0, 0, 0.35)), 24), (d, start + dirv * 0.35, fh - Vector((0, 0, 0.25)), 27)])
    finish(sc, sid)


def S03(sid, d):
    """High angle over the chest: silent scream, then the dark weight presses the chest (tilt mouth -> chest)."""
    sc = fresh("night"); bedroom(); F.append_fx(); fx_quiet()
    cw = F.place_chest_weight(form=0.0, density=1.0); cw["fx_rim"] = 0.7
    k = kid()
    key(k, '["mouth_open"]', [(0, 0.0), (d * 0.12, 0.0), (d * 0.35, 0.55)])
    key(k, '["brow_worry"]', [(0, 0.6), (d * 0.3, 1.0)])
    key(cw, '["fx_form"]', [(0, 0.0), (d * 0.45, 0.0), (d * 0.85, 1.0)])
    m = W("ANCHOR_Mouth"); ch = W("ANCHOR_Chest")
    camera(sc, sid, [(0, m + Vector((0.06, -0.12, 0.48)), m, 40), (d * 0.4, m + Vector((0.06, -0.14, 0.48)), m, None),
                     (d, ch + Vector((0.06, -0.05, 0.62)), ch + Vector((0, 0, 0.04)), 40)])
    finish(sc, sid)


def S04(sid, d):
    """Reverse angle from behind the figure in the corner; crane up while the figure dissolves -> just a kid alone."""
    sc = fresh("night"); bedroom(); F.append_fx(); fx_quiet()
    fig = F.place_shadow_figure(form=1.0)
    key(fig, '["fx_form"]', [(0, 1.0), (d * 0.4, 1.0), (d * 0.9, 0.0)])
    hd = W("ANCHOR_HeadCenter"); c = W("ANCHOR_DarkCorner")
    p0 = Vector((c.x + 0.35, c.y + 0.3, 1.6)); p1 = Vector((c.x + 0.5, c.y + 0.45, 2.45))   # in front of the wardrobe, not inside it
    camera(sc, sid, [(0, p0, hd + Vector((0, -0.25, 0)), 20), (d, p1, hd + Vector((0, -0.45, -0.1)), 18)])
    finish(sc, sid)


def karabasan_in_corner(fig):
    append_local("FX_culture_silhouettes.blend", "FX_culture_silhouettes")
    bpy.data.objects["SIL_Pandafeche"].hide_render = True
    ka = bpy.data.objects["SIL_Karabasan"]; ka.parent = None
    ka.location = fig.location.copy(); ka.rotation_euler = (deg(-14), 0, fig.rotation_euler.z)
    return ka


def S05A(sid, d):
    """Front-on, locked: a NON-human silhouette (Karabasan shape, faceless) slowly condenses in the corner."""
    sc = fresh("night"); bedroom(); F.append_fx(); fx_quiet()
    fig = F.place_shadow_figure(form=0.0)
    ka = karabasan_in_corner(fig)
    key(ka, '["fx_form"]', [(0, 0.0), (d * 0.15, 0.0), (d * 0.6, 1.0)])
    c = W("ANCHOR_DarkCorner")
    toward = (W("ANCHOR_SleepHead") - c); toward.z = 0; toward.normalize()
    cp = Vector((c.x, c.y, 1.0)) + toward * 2.3 + Vector((0, 0, 0.05))
    camera(sc, sid, [(0, cp, Vector((c.x, c.y, 0.95)), 30), (d, cp, Vector((c.x, c.y, 0.95)), 30)])
    finish(sc, sid)


def S05B(sid, d):
    """Low-angle 3/4 push: the non-human shape dissolves and re-forms as a generic faceless stranger."""
    sc = fresh("night"); bedroom(); F.append_fx(); fx_quiet()
    fig = F.place_shadow_figure(form=0.0)
    ka = karabasan_in_corner(fig)
    key(ka, '["fx_form"]', [(0, 1.0), (d * 0.1, 1.0), (d * 0.5, 0.0)])
    key(fig, '["fx_form"]', [(0, 0.0), (d * 0.3, 0.0), (d * 0.85, 1.0)])
    c = W("ANCHOR_DarkCorner")
    camera(sc, sid, [(0, (c.x + 1.4, c.y + 0.6, 0.32), (c.x, c.y, 1.05), 24),
                     (d, (c.x + 1.1, c.y + 0.45, 0.38), (c.x, c.y, 1.1), 24)])
    finish(sc, sid)


def S06A(sid, d):
    """Over the shoulder (behind the head): the corner is EMPTY, the kid already feels watched."""
    sc = fresh("night"); bedroom(); F.append_fx(); fx_quiet()
    F.place_shadow_figure(form=0.0)
    k = kid(); k["eyes_open"] = 1.0; k["brow_worry"] = 0.9
    key(k, '["eye_look_x"]', [(0, 0.0), (d * 0.25, -0.8)])
    key(k, '["eye_look_y"]', [(0, 0.0), (d * 0.25, -0.4)])
    hd = W("ANCHOR_HeadCenter"); c = W("ANCHOR_DarkCorner")
    p0 = hd + Vector((0.25, 0.1, 0.32)); p1 = hd + Vector((0.18, 0.04, 0.28))   # headboard is at y~1.55
    camera(sc, sid, [(0, p0, c + Vector((0, 0, -0.1)), 30), (d, p1, c + Vector((0, 0, -0.1)), 34)])
    finish(sc, sid)


def S06B(sid, d):
    """Feeling first, figure later: side-high close-up on the tense face, then a slow pan to the corner where a faint form condenses."""
    sc = fresh("night"); bedroom(); F.append_fx(); fx_quiet()
    fig = F.place_shadow_figure(form=0.0)
    key(fig, '["fx_form"]', [(0, 0.0), (d * 0.45, 0.0), (d, 0.45)])
    k = kid(); k["eyes_open"] = 1.0; k["eye_look_x"] = -0.75; k["eye_look_y"] = -0.35
    key(k, '["brow_worry"]', [(0, 0.5), (d * 0.4, 1.0)])
    hd = W("ANCHOR_HeadCenter"); fh = W("ANCHOR_FigureHead")
    cp = hd + Vector((-0.5, 0.1, 0.35))          # beside the bed (x~0.1), above the face: side-high three-quarter
    cam = camera(sc, sid, [(0, cp, hd, 40), (d * 0.3, cp, hd, None), (d * 0.85, cp, fh - Vector((0, 0, 0.3)), 30),
                           (d, cp, fh - Vector((0, 0, 0.3)), 30)])
    dof(cam, [(0, (hd - cp).length), (d * 0.3, (hd - cp).length), (d * 0.85, (fh - cp).length)], fstop=2.2)
    finish(sc, sid)


FLOOR_H = 2.9   # stacked dollhouse floors (portrait friendly): ground = our kid, 1st = Pandafeche, 2nd = Karabasan


def stacked_rooms():
    """Our real room at z=0 (FX_ShadowFigure) + 2 collection instances of room+kid above it."""
    bedroom(); F.append_fx(); fx_quiet()
    F.place_shadow_figure(form=1.0)
    bpy.data.objects["SET_Root"]["front_wall_visible"] = 0
    room = bpy.data.collections.new("ROOM_Instance")
    room.children.link(bpy.data.collections["SET_bedroom"])
    room.children.link(bpy.data.collections["CHR_kid"])
    append_local("FX_culture_silhouettes.blend", "FX_culture_silhouettes")
    c = W("ANCHOR_DarkCorner"); head = W("ANCHOR_SleepHead")
    for i, sil in ((1, "SIL_Pandafeche"), (2, "SIL_Karabasan")):
        inst = bpy.data.objects.new(f"ROOM_Floor{i}", None)
        inst.instance_type = "COLLECTION"; inst.instance_collection = room
        inst.location = (0, 0, FLOOR_H * i)
        bpy.context.scene.collection.objects.link(inst)
        o = bpy.data.objects[sil]; o.parent = None
        o.location = (c.x + 0.1, c.y + 0.2, FLOOR_H * i)
        dv = head - Vector((c.x, c.y, head.z))
        o.rotation_euler = (deg(-14) if "Kara" in sil else 0, 0, math.atan2(dv.x, -dv.y))
    # sky planes of the lower window sit inside the floor above? (window is on +X, floors are stacked on Z: OK)
    return c


def S07A(sid, d):
    """Pedestal DOWN through the stacked dollhouse: floor 2 (Karabasan) -> floor 1 (Pandafeche). Same pose, other names."""
    sc = fresh("night"); stacked_rooms()
    y = -1.6 - 3.6; zc2, zc1 = FLOOR_H * 2 + 1.25, FLOOR_H * 1 + 1.25
    camera(sc, sid, [(0, (0.0, y, zc2), (0.0, 0.0, zc2 - 0.1), 28), (d, (0.0, y, zc1), (0.0, 0.0, zc1 - 0.1), 28)])
    finish(sc, sid)


def S07B(sid, d):
    """Down to the ground floor (our room, eureup-eureup), then pull back until all three floors line up."""
    sc = fresh("night"); stacked_rooms()
    y = -1.6 - 3.6; zc1, zc0 = FLOOR_H + 1.25, 1.25
    camera(sc, sid, [(0, (0.0, y, zc1), (0.0, 0.0, zc1 - 0.1), 28), (d * 0.4, (0.0, y, zc0), (0.0, 0.0, zc0 - 0.1), 28),
                     (d, (0.0, -1.6 - 9.5, FLOOR_H * 1.5), (0.0, 0.0, FLOOR_H * 1.45), 28)])
    finish(sc, sid)


def S08(sid, d):
    """Comic pause: floor-level under the bed, a clay kitten sleeps there (no ghost). Locked, nothing sudden."""
    sc = fresh("night"); bedroom()
    append_local("PROP_cat_clay.blend", "PROP_cat_clay")
    cat = bpy.data.objects["CAT_Root"]
    cat.location = (0.32, 0.32, 0.0); cat.rotation_euler = (0, 0, deg(-90)); cat.scale = (0.6, 0.6, 0.6)
    ld = bpy.data.lights.new("LIGHT_UnderBedFill", "AREA"); ld.energy, ld.size, ld.color = 1.2, 0.25, (0.55, 0.65, 1.0)
    lo = bpy.data.objects.new("LIGHT_UnderBedFill", ld); sc.collection.objects.link(lo)
    lo.location = (-0.35, 0.05, 0.08)
    lo.rotation_euler = (Vector((0.3, 0.32, 0.04)) - lo.location).to_track_quat("-Z", "Y").to_euler()
    camera(sc, sid, [(0, (-0.10, 0.27, 0.045), (0.32, 0.32, 0.035), 28), (d, (-0.08, 0.28, 0.045), (0.32, 0.32, 0.035), 29)])
    finish(sc, sid)


def S09(sid, d):
    """Push-through: opaque head until the camera reaches the skin, then an x-ray head reveals the brain."""
    sc = fresh("night"); bedroom(); N.append_brain(); N.attach_brain_to_kid(); X.append_xray()
    shell = [o for o in N.hide_head_shell() if o.type == "MESH"]
    ghost_mat = bpy.data.materials["MAT_KidXray"]
    sw = d * 0.45
    for o in shell:
        g = o.copy(); g.data = o.data.copy(); g.name = o.name + "_XrayGhost"
        for c in o.users_collection:
            c.objects.link(g)
        g.data.materials.clear(); g.data.materials.append(ghost_mat); g["fx_density"] = 0.35; g.visible_shadow = False
        for obj, before in ((o, False), (g, True)):
            obj.hide_render = before; obj.keyframe_insert("hide_render", frame=1)
            obj.keyframe_insert("hide_render", frame=f_at(sw) - 1)
            obj.hide_render = not before; obj.keyframe_insert("hide_render", frame=f_at(sw))
        if any(k in o.name for k in ("Iris", "Pupil", "Catchlight", "Lash", "Brow", "Mouth")):
            g.hide_render = True
            for f in (1, f_at(sw) - 1, f_at(sw)):
                g.keyframe_insert("hide_render", frame=f)
    fh = W("ANCHOR_Forehead"); bc = W("BRAIN_Root")
    camera(sc, sid, [(0, fh + Vector((0, -0.12, 0.3)), fh, 35), (d, bc + Vector((0, -0.05, 0.13)), bc, 24)])
    finish(sc, sid)


def brain_studio(sc):
    studio_world(sc, key=600, rim=700)
    N.append_brain()
    br = bpy.data.objects["BRAIN_Root"]; br.scale = (10, 10, 10); br["cutaway"] = 1
    brain_cutaway()
    return br


def split_brain_glow(edge=0.0, soft=0.012):
    """Shot-only copy of MAT_Brain on both hemispheres: awake glow only on the TOP half, dream glow only on the
    BOTTOM half (object-space Z), so 'setengah hudang, setengah mimpi' reads as two halves. Source asset untouched."""
    src = bpy.data.materials["MAT_Brain"]
    m = src.copy(); m.name = "MAT_Brain_SplitHalves"
    nt = m.node_tree; nd, ln = nt.nodes, nt.links
    sep = nd.new("ShaderNodeSeparateXYZ"); ln.new(nd["Texture Coordinate"].outputs["Object"], sep.inputs[0])
    mr = nd.new("ShaderNodeMapRange"); mr.clamp = True
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = edge - soft, edge + soft
    ln.new(sep.outputs["Z"], mr.inputs["Value"])
    inv = nd.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    ln.new(mr.outputs["Result"], inv.inputs[1])
    for glow, mask, vm in (("AwakeGlow", mr.outputs["Result"], "Vector Math.002"), ("DreamGlow", inv.outputs[0], "Vector Math.001")):
        mul = nd.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
        ln.new(nd[glow].outputs[0], mul.inputs[0]); ln.new(mask, mul.inputs[1])
        ln.new(mul.outputs[0], nd[vm].inputs["Scale"])
    # base colour tint as well: warm top / cool blue bottom (multiplied over the sulci colour)
    tint = nd.new("ShaderNodeMix"); tint.data_type = "RGBA"
    tint.inputs[6].default_value = (0.42, 0.55, 1.0, 1.0)      # A = bottom (dream, blue)
    tint.inputs[7].default_value = (1.0, 0.78, 0.55, 1.0)      # B = top (awake, warm)
    ln.new(mr.outputs["Result"], tint.inputs[0])
    mul = nd.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs[0].default_value = 1.0
    ln.new(nd["Sulci"].outputs["Color"], mul.inputs[6]); ln.new(tint.outputs[2], mul.inputs[7])
    ln.new(mul.outputs[2], nd["Principled BSDF"].inputs["Base Color"])
    for name in ("BRAIN_Hemisphere.L", "BRAIN_Hemisphere.R"):
        ob = bpy.data.objects[name]
        for i, slot in enumerate(ob.material_slots):
            if slot.material == src:
                ob.material_slots[i].link = "OBJECT"; ob.material_slots[i].material = m
    return m


def S10(sid, d):
    """Medial cross-section: half the brain warms up (awake) while the other half stays blue (dreaming); gate stays shut."""
    sc = fresh("studio"); br = brain_studio(sc)
    br["gate_closed"] = 1.0; br["hold_signal"] = 1.0
    key(br, '["dream_glow"]', [(0, 0.3), (d * 0.3, 0.9)])
    key(br, '["awake_glow"]', [(0, 0.0), (d * 0.25, 0.0), (d * 0.7, 1.0)])
    split_brain_glow()
    camera(sc, sid, [(0, (-4.2, 0.1, 0.0), (0, 0.15, -0.3), 40), (d, (-4.2, 0.1, 0.0), (0, 0.15, -0.3), 40)])
    finish(sc, sid)


def S11(sid, d):
    """Small arc orbit: the schematic 'threat alarm' switches on and pulses; the hold signal stays on."""
    sc = fresh("studio"); br = brain_studio(sc)
    br["dream_glow"] = 0.35; br["awake_glow"] = 0.0; br["hold_signal"] = 1.0; br["gate_closed"] = 1.0
    append_local("FX_alarm_glow.blend", "FX_alarm_glow")
    al = bpy.data.objects["ALARM_Root"]; al.location = (-0.3, 0.0, 0.0); al.scale = (10, 10, 10)
    key(al, '["intensity"]', [(0, 0.0), (d * 0.1, 0.0), (d * 0.3, 1.0)])
    t = Vector((-0.3, 0.0, 0.0)); r = 3.0
    a0, a1 = deg(180 + 35), deg(180 - 10)
    keys = []
    for i in range(7):
        a = a0 + (a1 - a0) * i / 6
        keys.append((d * i / 6, t + Vector((r * math.cos(a), r * math.sin(a), 0.5)), t, 45 if i == 0 else None))
    camera(sc, sid, keys)
    finish(sc, sid)


def S12(sid, d):
    """CLIMAX (reverse causality): dream particles leave the head and BUILD the figure in the corner.
    Beat 'INNAMAA SYUDUDUU!!' -> brows jump up (clay surprise) at beat_s from shot_plan."""
    sc = fresh("night"); bedroom(); F.append_fx(); fx_quiet(stream=True)
    fig = F.place_shadow_figure(form=0.0)
    hd = W("ANCHOR_HeadCenter"); fh = W("ANCHOR_FigureHead")
    so = F.set_stream(hd + Vector((0, -0.05, 0.08)), fh, Count=260, Arc=0.35, Spread=0.07, Size=0.008, Grow=0.0)
    ident = eval(so["gn_inputs"]); inp = getattr(so.modifiers["GN_DreamStream"].properties.inputs, ident["Grow"])
    beat = SHOTS[sid].get("beat_s", d * 0.75)
    for s, v in ((0, 0.0), (beat * 0.75, 1.0)):
        inp.value = v; inp.keyframe_insert("value", frame=f_at(s))
    key(fig, '["fx_form"]', [(0, 0.0), (d * 0.2, 0.0), (beat, 1.0)])
    key(fig, '["fx_rim"]', [(0, 0.3), (beat - 0.5, 0.6), (beat, 1.0)])
    k = kid(); k["eye_look_x"] = -0.6; k["eye_look_y"] = -0.5
    key(k, '["brow_worry"]', [(0, 0.6), (beat - 0.15, 0.6), (beat, 1.0)])
    key(k, '["mouth_open"]', [(0, 0.0), (beat - 0.15, 0.0), (beat + 0.1, 0.6), (min(d, beat + 1.2), 0.4)])
    dv = (hd - fh).normalized()
    camera(sc, sid, [(0, hd + Vector((0.2, 0.18, 0.3)), hd + (fh - hd) * 0.25, 30),
                     (d, hd + Vector((0.34, 0.32, 0.5)), (hd + fh) / 2, 22)])
    finish(sc, sid)


def xray_chest(d, weight_keys):
    """X-ray side cross-section with breathing; chest weight animated by weight_keys."""
    sc = fresh("night"); bedroom(); N.append_brain(); N.append_path(); X.append_xray()
    N.attach_brain_to_kid(); N.attach_path_to_kid(); X.attach_xray_to_kid()
    X.apply_xray_skin(density=0.5); X.ghost_set_objects(("BED_Pillow",))
    bpy.data.objects["BED_Blanket"].hide_render = True
    setr = bpy.data.objects["SET_Root"]; setr["front_wall_visible"] = 0; setr["moon"] = 0.6
    F.append_fx(); fx_quiet()
    cw = F.place_chest_weight(form=1.0, density=0.8)
    key(cw, '["fx_form"]', weight_keys)
    k = kid(); k["eyes_open"] = 1.0
    cyc = 3.2
    vals, t = [], 0.0
    while t <= d:
        vals.append((t, 0.0)); vals.append((min(d, t + cyc / 2), 1.0)); t += cyc
    key(k, '["breath"]', vals)
    return sc, W("ANCHOR_DiaphragmTop")


def S13A(sid, d):
    """Side x-ray: the dark weight sits on the chest, body muscles locked; chest still rises gently."""
    sc, ch = xray_chest(d, [(0, 0.6), (d * 0.4, 1.0)])
    camera(sc, sid, [(0, ch + Vector((0.6, 0, 0.06)), ch + Vector((0, 0, 0.03)), 40), (d, ch + Vector((0.6, 0, 0.06)), ch + Vector((0, 0, 0.03)), 40)])
    finish(sc, sid)


def S13B(sid, d):
    """Top-down 3/4 push to the diaphragm: it keeps moving while the weight fades (only a feeling)."""
    sc, ch = xray_chest(d, [(0, 1.0), (d * 0.2, 1.0), (d * 0.75, 0.0)])
    camera(sc, sid, [(0, ch + Vector((0.32, -0.08, 0.38)), ch, 35), (d, ch + Vector((0.2, -0.05, 0.24)), ch, 35)])
    finish(sc, sid)


def S14A(sid, d):
    """Relief: fingers move, figure dissolves, bedside lamp warms the room; low-angle crane from hand to face."""
    sc = fresh("night"); bedroom(); F.append_fx(); fx_quiet()
    fig = F.place_shadow_figure(form=0.7)
    key(fig, '["fx_form"]', [(0, 0.7), (d * 0.6, 0.0)])
    P.pose_hand_on_blanket("L")
    rig = bpy.data.objects["KID_Rig"]
    key_pose("KID_Rig", 0)
    for s, ang in ((d * 0.15, 0), (d * 0.3, 18), (d * 0.45, 0), (d * 0.6, 22)):
        for b in ("finger1.L", "finger2.L", "finger3.L"):
            pb = rig.pose.bones[b]; pb.rotation_mode = "QUATERNION"
            base = pb.rotation_quaternion.copy()
            pb.rotation_quaternion = base @ Euler((deg(ang), 0, 0)).to_quaternion() if ang else base
            pb.keyframe_insert("rotation_quaternion", frame=f_at(s))
            pb.rotation_quaternion = base
    k = kid(); key(k, '["brow_worry"]', [(0, 1.0), (d * 0.8, 0.2)])
    h = W("ANCHOR_HandL"); hd = W("ANCHOR_HeadCenter")
    camera(sc, sid, [(0, h + Vector((-0.45, -0.25, 0.02)), h, 32), (d, hd + Vector((-0.55, -0.45, 0.05)), hd, 32)])
    finish(sc, sid)


def S14B(sid, d):
    """High corner wide, slow crane down: bedside lamp warms the room, the corner is empty (it ends by itself)."""
    sc = fresh("night"); bedroom()
    setr = bpy.data.objects["SET_Root"]; key(setr, '["lamp_on"]', [(0, 0.0), (d * 0.1, 0.0), (d * 0.7, 1.0)])
    k = kid(); k["eyes_open"] = 1.0; k["brow_worry"] = 0.3
    camera(sc, sid, [(0, (1.5, -1.4, 2.4), (-0.2, 0.3, 0.6), 18), (d, (1.45, -1.35, 1.9), (-0.2, 0.3, 0.6), 18)])
    finish(sc, sid)


def S14C(sid, d):
    """Calm: kid sits up, lamp on, no figure. Locked medium-wide, eye level 3/4."""
    sc = fresh("night"); bedroom()
    bpy.data.objects["SET_Root"]["lamp_on"] = 1.0
    P.place_kid_sitting()
    k = kid(); k["brow_worry"] = 0.15; k["eyes_open"] = 1.0
    key(k, '["breath"]', [(0, 0.0), (d * 0.5, 1.0), (d, 0.2)])
    camera(sc, sid, [(0, (-0.55, -0.85, 1.0), (0.6, 0.95, 0.85), 28), (d, (-0.55, -0.85, 1.0), (0.6, 0.95, 0.85), 28)])
    finish(sc, sid)


def S15(sid, d):
    """Twist + loop: particles flow BACK into the head, the corner empties, push-in ends on S01's first frame."""
    sc = fresh("night"); bedroom(); F.append_fx(); fx_quiet(stream=True)
    fig = F.place_shadow_figure(form=0.8)
    hd = W("ANCHOR_HeadCenter"); fh = W("ANCHOR_FigureHead")
    so = F.set_stream(fh, hd + Vector((0, -0.05, 0.08)), Count=220, Arc=0.3, Spread=0.07, Size=0.008, Grow=1.0)
    ident = eval(so["gn_inputs"]); inp = getattr(so.modifiers["GN_DreamStream"].properties.inputs, ident["Grow"])
    for s, v in ((0, 0.0), (d * 0.3, 1.0), (d * 0.75, 1.0)):
        inp.value = v; inp.keyframe_insert("value", frame=f_at(s))
    key(so, "hide_render", [(0, False), (d * 0.8, False), (d * 0.8 + 1 / FPS, True)], interp="CONSTANT")
    key(fig, '["fx_form"]', [(0, 0.8), (d * 0.6, 0.05), (d * 0.85, 0.05), (d, 0.3)])   # ends = S01 frame 1 (loop)
    k = kid(); k["eyes_open"] = 1.0; k["eye_look_x"] = -0.75; k["eye_look_y"] = -0.35; k["brow_worry"] = 0.8
    e = W("ANCHOR_EyeL")
    away = (e - fh).normalized()
    cam_end = e + away * 0.16 + Vector((0.05, 0, 0.05)); t = e + (fh - e) * 0.5
    cam_start = e + away * 0.26 + Vector((0.08, -0.03, 0.14))   # headboard at y~1.55: stay in front of it
    cam = camera(sc, sid, [(0, cam_start, t, 28), (d, cam_end, t, 32)])
    dof(cam, [(0, (e - cam_start).length), (d, (e - cam_end).length)], fstop=1.6)
    finish(sc, sid)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ids = argv or list(SHOTS)
    for sid in ids:
        s = SHOTS[sid]
        DUR[sid] = (s["end_frame"] - s["start_frame"] + 1) / FPS
        globals()[sid](sid, DUR[sid])
