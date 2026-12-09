"""Phase 7 blocking: build one self-contained Blender scene per shot -> scenes/shot_SXX.blend.
Each scene appends only the assets it needs (sources untouched), applies kt_look, poses characters, keyframes the
key action (provisional timing from shot_plan.json) and animates a camera (CAM_SXX + CAM_SXX_Target, Track-To).
No text/overlays are created. Timing is PROVISIONAL until the real VO is recorded.
Usage: blender -b --python scripts/build_shot_scenes.py -- [S01 S02 ...]   (no ids = all shots)"""
import sys, json, math, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
from mathutils import Vector, Matrix, Euler
import kt_pose as P
import kt_look
import kt_fx as F
import kt_neuro as N
import kt_xray as X

PROJECT = P.PROJECT
FPS = kt_look.FPS                      # 60 (render_config.json)
AUTHOR_FPS = kt_look.CONFIG["authoring_base_fps"]   # 30: frame numbers written in this file
N60, N30 = {}, {}
PLAN = json.loads((PROJECT / "shot_plan.json").read_text(encoding="utf-8"))
SHOTS = {s["id"]: s for s in PLAN["shots"]}
deg = math.radians


# ---------------------------------------------------------------- helpers
def fresh(mood="night"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    kt_look.apply_look(sc, mood)
    return sc


def studio_world(sc):
    w = bpy.data.worlds.new("WORLD_Studio"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.008, 0.01, 0.025, 1)
    for name, loc, e, c in (("Key", (2, -3, 3), 1200, (1, 0.95, 0.9)), ("Rim", (-3, 3, 2), 900, (0.5, 0.6, 1.0))):
        ld = bpy.data.lights.new(name, "AREA"); ld.energy = e; ld.color = c; ld.size = 2
        o = bpy.data.objects.new(f"LIGHT_Studio{name}", ld); sc.collection.objects.link(o); o.location = loc
        o.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def bedroom(kid=True):
    P.append_collection("SET_bedroom.blend", "SET_bedroom"); P.set_world_from("SET_bedroom.blend", "WORLD_Night")
    if kid:
        P.append_collection("CHR_kid.blend", "CHR_kid")


def W(name):
    bpy.context.view_layer.update()
    return bpy.data.objects[name].matrix_world.translation.copy()


def key(obj, prop, frames_vals, interp="BEZIER"):
    """Keyframe a custom prop ('["x"]') or an RNA path on obj at [(frame, value), ...]."""
    for f, v in frames_vals:
        if prop.startswith('["'):
            obj[prop[2:-2]] = v
        else:
            setattr(obj, prop, v)
        obj.keyframe_insert(prop, frame=f)
    if interp != "BEZIER" and obj.animation_data and obj.animation_data.action:
        for fc in _fcurves(obj):
            if fc.data_path == prop:
                for kp in fc.keyframe_points:
                    kp.interpolation = interp


def _fcurves(obj):
    act = obj.animation_data.action
    try:
        return list(act.fcurves)
    except AttributeError:          # layered actions (Blender 4.4+/5.x)
        out = []
        for layer in act.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    out += list(bag.fcurves)
        return out


def key_pose(rig_name, frame, root_name=None):
    rig = bpy.data.objects[rig_name]
    for pb in rig.pose.bones:
        pb.keyframe_insert("rotation_quaternion", frame=frame)
        pb.keyframe_insert("location", frame=frame)
    if root_name:
        r = bpy.data.objects[root_name]
        r.keyframe_insert("location", frame=frame); r.keyframe_insert("rotation_euler", frame=frame)


def camera(sc, sid, n, start, end, tgt_start, tgt_end, lens=(35, 35), ortho=None, clip=0.01):
    cd = bpy.data.cameras.new(f"CAM_{sid}"); cam = bpy.data.objects.new(f"CAM_{sid}", cd)
    sc.collection.objects.link(cam); sc.camera = cam
    tgt = bpy.data.objects.new(f"CAM_{sid}_Target", None); sc.collection.objects.link(tgt); tgt.empty_display_size = 0.05
    tr = cam.constraints.new("TRACK_TO"); tr.target = tgt; tr.track_axis = "TRACK_NEGATIVE_Z"; tr.up_axis = "UP_Y"
    cd.clip_start = clip; cd.clip_end = 300
    if ortho:
        cd.type = "ORTHO"
        cd.ortho_scale = ortho[0]; cd.keyframe_insert("ortho_scale", frame=1)
        cd.ortho_scale = ortho[1]; cd.keyframe_insert("ortho_scale", frame=n)
    else:
        cd.lens = lens[0]; cd.keyframe_insert("lens", frame=1)
        cd.lens = lens[1]; cd.keyframe_insert("lens", frame=n)
    for f, loc, t in ((1, start, tgt_start), (n, end, tgt_end)):
        cam.location = Vector(loc); cam.keyframe_insert("location", frame=f)
        tgt.location = Vector(t); tgt.keyframe_insert("location", frame=f)
    return cam


def _all_anim_ids():
    for coll in (bpy.data.objects, bpy.data.cameras, bpy.data.lights, bpy.data.materials, bpy.data.node_groups,
                 bpy.data.shape_keys, bpy.data.worlds, bpy.data.meshes, bpy.data.scenes):
        for idb in coll:
            yield idb
            nt = getattr(idb, "node_tree", None)
            if nt is not None:
                yield nt


def retime_to_project_fps(sc, n_authored):
    """Scene is authored in 30-fps frame units; scale every keyframe to the project fps (60) and fix
    frame-based driver expressions (frame/30 -> frame/60). Returns the new last frame."""
    k = FPS / AUTHOR_FPS
    seen = set()
    for idb in _all_anim_ids():
        ad = getattr(idb, "animation_data", None)
        if not ad:
            continue
        if ad.action and ad.action.name not in seen:
            seen.add(ad.action.name)
            for fc in _fcurves(idb):
                for kp in fc.keyframe_points:
                    for attr in ("co", "handle_left", "handle_right"):
                        v = getattr(kp, attr); v.x = 1 + (v.x - 1) * k
        for d in ad.drivers:
            e = d.driver.expression
            if "frame/30" in e:
                d.driver.expression = e.replace("frame/30", f"frame/{FPS}")
    return int(round(1 + (n_authored - 1) * k))


def finish(sc, sid, n):
    n = N60[sid]                      # project-fps length (from shot_plan.json, VO-timed)
    retime_to_project_fps(sc, N30[sid])
    sc.frame_start, sc.frame_end = 1, n
    sc.render.fps = FPS
    s = SHOTS[sid]
    sc["shot_id"] = sid; sc["timeline_range"] = f"{s['start_frame']}-{s['end_frame']}"
    sc["timing_status"] = PLAN.get("timing_status", "provisional")
    sc["fps_note"] = f"authored at {AUTHOR_FPS} fps units, keyframes scaled x{FPS // AUTHOR_FPS} to {FPS} fps"
    sc["narration"] = s["narration"]
    out = PROJECT / "scenes" / f"shot_{sid}.blend"
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
    print("SAVED", out)


# ---------------------------------------------------------------- shots
def S01(sid, n):
    sc = fresh("night"); bedroom(); P.place_kid_lying()
    kid = bpy.data.objects["KID_Root"]
    key(kid, '["eyes_open"]', [(1, 0.0), (40, 0.0), (52, 1.0)])
    camera(sc, sid, n, (0.6, 0.62, 2.62), (0.6, 0.62, 2.62), (0.6, 0.63, 0), (0.6, 0.63, 0), (18, 18))
    finish(sc, sid, n)


def S02(sid, n):
    sc = fresh("night"); bedroom(); P.place_kid_lying()
    kid = bpy.data.objects["KID_Root"]
    key(kid, '["eyes_open"]', [(1, 0.6), (10, 1.0)])
    key(kid, '["eye_look_x"]', [(1, 0.0), (22, 0.0), (38, -0.6)])
    key(kid, '["eye_look_y"]', [(1, 0.0), (22, 0.0), (38, -0.6)])
    e = W("ANCHOR_EyeL")
    cam_p = e + Vector((0.12, -0.05, 0.16))          # high 3/4 macro on the eyes (reads the glance)
    camera(sc, sid, n, cam_p, cam_p, e + Vector((-0.03, 0, 0)), e + Vector((-0.03, 0, 0)), (60, 60))
    finish(sc, sid, n)


def S03(sid, n):
    sc = fresh("night"); bedroom(); P.place_kid_lying(); P.pose_hand_on_blanket("L")
    rig = bpy.data.objects["KID_Rig"]
    key_pose("KID_Rig", 1)
    for f, ang in ((30, 0), (40, 7), (48, 0), (62, 9), (70, 0)):      # tiny failed twitch of two fingers
        for b in ("finger1.L", "finger2.L"):
            pb = rig.pose.bones[b]; pb.rotation_mode = "QUATERNION"
            P.reset_pose  # (pose already set) - twitch relative to aimed pose:
            base = pb.rotation_quaternion.copy()
            pb.rotation_quaternion = base @ Euler((deg(ang), 0, 0)).to_quaternion() if ang else base
            pb.keyframe_insert("rotation_quaternion", frame=f)
            pb.rotation_quaternion = base
    h = W("ANCHOR_HandL")
    camera(sc, sid, n, h + Vector((0.12, -0.14, 0.36)), h + Vector((0.07, -0.08, 0.21)), h, h, (50, 50))
    finish(sc, sid, n)


def S04(sid, n):
    sc = fresh("night"); bedroom(); P.place_kid_lying()
    kid = bpy.data.objects["KID_Root"]
    key(kid, '["mouth_open"]', [(1, 0.0), (20, 0.0), (40, 0.5)])
    key(kid, '["brow_worry"]', [(1, 0.2), (35, 1.0)])
    key(kid, '["eye_look_x"]', [(1, -0.5)]); key(kid, '["eye_look_y"]', [(1, -0.5)])
    hd = W("ANCHOR_HeadCenter")
    camera(sc, sid, n, hd + Vector((0, -0.03, 0.52)), hd + Vector((0, -0.03, 0.52)), hd, hd, (50, 50))
    finish(sc, sid, n)


def S05(sid, n):
    sc = fresh("night"); bedroom(); P.place_kid_lying(); F.append_fx()
    fig = F.place_shadow_figure(form=0.0)
    bpy.data.objects["FX_ChestWeight"]["fx_form"] = 0.0; bpy.data.objects["FX_DreamStream"].hide_render = True
    key(fig, '["fx_form"]', [(1, 0.0), (15, 0.15), (80, 1.0)])
    N.hide_head_shell()
    hd = W("ANCHOR_HeadCenter"); fh = W("ANCHOR_FigureHead")
    start = hd + Vector((0, -0.05, 0.16)); d = (fh - start).normalized()
    camera(sc, sid, n, start, start + d * 0.45, fh - Vector((0, 0, 0.35)), fh - Vector((0, 0, 0.25)), (24, 28))
    finish(sc, sid, n)


def S06(sid, n):
    sc = fresh("night"); bedroom(); P.place_kid_lying(); F.append_fx()
    bpy.data.objects["FX_ShadowFigure"]["fx_form"] = 0.0; bpy.data.objects["FX_DreamStream"].hide_render = True
    cw = F.place_chest_weight(form=0.0, density=1.0); cw["fx_rim"] = 0.7
    key(cw, '["fx_form"]', [(1, 0.0), (45, 1.0)])
    kid = bpy.data.objects["KID_Root"]; key(kid, '["brow_worry"]', [(1, 1.0)])
    foot = W("ANCHOR_BedFoot"); ch = W("ANCHOR_Chest")
    camera(sc, sid, n, Vector((1.25, 0.45, 0.74)), Vector((1.25, 0.45, 0.74)), ch + Vector((0, 0, 0.04)), ch + Vector((0, 0, 0.04)), (32, 32))
    finish(sc, sid, n)


def S07(sid, n):
    sc = fresh("night"); bedroom(); P.place_kid_lying(); F.append_fx()
    fig = F.place_shadow_figure(form=1.0); bpy.data.objects["FX_DreamStream"].hide_render = True
    cw = F.place_chest_weight(form=1.0)
    key(fig, '["fx_form"]', [(1, 1.0), (40, 1.0), (n, 0.35)]); key(cw, '["fx_form"]', [(1, 1.0), (n, 0.3)])
    camera(sc, sid, n, (1.45, 1.4, 1.0), (1.55, 1.45, 2.45), (-0.6, -0.9, 0.95), (-0.45, -0.75, 0.75), (16, 16))
    finish(sc, sid, n)


def S08(sid, n):
    sc = fresh("night"); bedroom(); P.place_kid_lying(); N.append_brain(); N.attach_brain_to_kid(); X.append_xray()
    shell = [o for o in N.hide_head_shell() if o.type == "MESH"]
    ghost_mat = bpy.data.materials["MAT_KidXray"]
    for o in shell:                      # cutaway: opaque head until the camera reaches the skin ...
        g = o.copy(); g.data = o.data.copy(); g.name = o.name + "_XrayGhost"
        for c in o.users_collection:
            c.objects.link(g)
        g.data.materials.clear(); g.data.materials.append(ghost_mat); g["fx_density"] = 0.35; g.visible_shadow = False
        for obj, before in ((o, False), (g, True)):   # ... then a translucent x-ray head keeps the context
            obj.hide_render = before; obj.keyframe_insert("hide_render", frame=1); obj.keyframe_insert("hide_render", frame=44)
            obj.hide_render = not before; obj.keyframe_insert("hide_render", frame=45)
        if any(k in o.name for k in ("Iris", "Pupil", "Catchlight", "Lash", "Brow", "Mouth")):
            g.hide_render = True
            for f in (1, 44, 45):
                g.keyframe_insert("hide_render", frame=f)
    fh = W("ANCHOR_Forehead"); bc = W("BRAIN_Root")
    camera(sc, sid, n, fh + Vector((0, -0.12, 0.3)), bc + Vector((0, -0.05, 0.13)), fh, bc, (35, 24))
    finish(sc, sid, n)


def S09(sid, n):
    sc = fresh("studio"); studio_world(sc); N.append_brain()
    br = bpy.data.objects["BRAIN_Root"]; br.scale = (10, 10, 10); br["cutaway"] = 1
    key(br, '["dream_glow"]', [(1, 0.2), (30, 1.0)])
    camera(sc, sid, n, (4.2, 0.1, 0.0), (4.2, 0.1, 0.0), (0, 0.15, -0.3), (0, 0.15, -0.3), (40, 40))
    finish(sc, sid, n)


def S10(sid, n):
    sc = fresh("night"); bedroom(); P.place_kid_lying(); F.append_fx()
    for nm in ("FX_ShadowFigure", "FX_ChestWeight"):
        bpy.data.objects[nm]["fx_form"] = 0.0
    bpy.data.objects["FX_DreamStream"].hide_render = True
    bpy.data.objects["SET_Root"]["front_wall_visible"] = 0
    kid = bpy.data.objects["KID_Root"]; kid["eyes_open"] = 0.0
    groot, grig = F.make_dream_projection(density=0.6)
    groot.location = (0.6, 0.55, 0.62); groot["eyes_open"] = 1.0; groot["mouth_open"] = 0.3
    for i, f in enumerate(range(1, n + 1, 12)):
        F.pose_running(grig.name, facing=(-1, 0, 0), phase=0.5 * (i % 2))
        key_pose(grig.name, f)
    key(groot, "location", [(1, Vector((0.6, 0.55, 0.62))), (n, Vector((0.6, 0.55, 0.68)))])
    camera(sc, sid, n, (-0.9, -1.9, 1.15), (-0.35, -1.9, 1.15), (0.5, 0.6, 0.85), (0.62, 0.6, 0.85), (30, 30))
    finish(sc, sid, n)


def xray_scene(mood="night"):
    sc = fresh(mood); bedroom(); P.place_kid_lying()
    N.append_brain(); N.append_path(); X.append_xray()
    N.attach_brain_to_kid(); N.attach_path_to_kid(); X.attach_xray_to_kid()
    X.apply_xray_skin(density=0.5); X.ghost_set_objects(("BED_Pillow",))
    bpy.data.objects["BED_Blanket"].hide_render = True
    bpy.data.objects["SET_Root"]["front_wall_visible"] = 0; bpy.data.objects["SET_Root"]["moon"] = 0.6
    return sc


def S11(sid, n):
    sc = xray_scene(); br = bpy.data.objects["BRAIN_Root"]; pr = bpy.data.objects["NPATH_Root"]
    br["hold_signal"] = 1.0; pr["gate_closed"] = 1.0
    key(pr, '["signal_pos"]', [(1, 0.0), (n - 15, 1.0)])
    head = W("BRAIN_Root"); lumbar = W("ANCHOR_Lumbar"); off = Vector((0.7, -0.7, 0.7))
    camera(sc, sid, n, head + off, lumbar + off, head, lumbar, (35, 35))
    finish(sc, sid, n)


def S12(sid, n):
    sc = fresh("macro"); studio_world(sc); N.append_synapse()
    sr = bpy.data.objects["SYN_Root"]; sr.location = (0, 0, 0)
    sr["motor_pulse_on"] = 0.0; sr["muscle_relax"] = 1.0
    key(sr, '["hold_release"]', [(1, 0.0), (50, 1.0)])
    key(sr, '["gate_closed"]', [(1, 0.0), (40, 0.0), (70, 1.0)])
    camera(sc, sid, n, (0.6, -4.6, 0.9), (0.6, -4.6, 0.9), (0.1, 0, 0.6), (0.1, 0, 0.6), (30, 30))
    finish(sc, sid, n)


def S13(sid, n):
    sc = xray_scene("morning"); br = bpy.data.objects["BRAIN_Root"]; pr = bpy.data.objects["NPATH_Root"]
    setr = bpy.data.objects["SET_Root"]; setr["morning"] = 1.0; kid = bpy.data.objects["KID_Root"]
    pr["signal_on"] = 0.0
    key(br, '["hold_signal"]', [(1, 1.0), (30, 1.0), (60, 0.0)])
    key(br, '["gate_closed"]', [(1, 1.0), (35, 1.0), (65, 0.0)]); key(pr, '["gate_closed"]', [(1, 1.0), (35, 1.0), (65, 0.0)])
    key(kid, '["eyes_open"]', [(1, 0.0), (40, 0.0), (65, 1.0)])
    hd = W("BRAIN_Root"); lb = W("ANCHOR_Lumbar"); c = Vector((hd.x, (hd.y + lb.y) / 2 - 0.15, 0))
    camera(sc, sid, n, c + Vector((0, 0, 2.6)), c + Vector((0, 0, 2.0)), c, c, ortho=(1.6, 1.2))
    finish(sc, sid, n)


def S14(sid, n):
    sc = xray_scene(); br = bpy.data.objects["BRAIN_Root"]
    br["hold_signal"] = 1.0; br["gate_closed"] = 1.0
    key(br, '["awake_glow"]', [(1, 0.0), (35, 1.0)])
    hd = W("BRAIN_Root"); t = hd + Vector((0, -0.04, -0.04)); r = 0.5
    a0, a1 = deg(-40), deg(10)
    p0 = t + Vector((r * math.cos(a0), r * math.sin(a0), 0.16)); p1 = t + Vector((r * math.cos(a1), r * math.sin(a1), 0.16))
    cam = camera(sc, sid, n, p0, p1, t, t, (40, 40))
    for f in range(1, n + 1, max(1, n // 6)):         # arc (not a straight chord): extra location keys on the circle
        a = a0 + (a1 - a0) * (f - 1) / (n - 1)
        cam.location = t + Vector((r * math.cos(a), r * math.sin(a), 0.16)); cam.keyframe_insert("location", frame=f)
    finish(sc, sid, n)


def S15(sid, n):
    sc = xray_scene(); kid = bpy.data.objects["KID_Root"]
    key(kid, '["breath"]', [(1, 0.0), (n // 2, 1.0), (n, 0.0)])
    kid["eyes_open"] = 1.0
    ch = W("ANCHOR_DiaphragmTop")
    camera(sc, sid, n, ch + Vector((0.55, 0, 0.05)), ch + Vector((0.55, 0, 0.05)), ch + Vector((0, 0, 0.02)), ch + Vector((0, 0, 0.02)), (40, 40))
    finish(sc, sid, n)


def S16(sid, n):
    sc = fresh("night"); bedroom(); P.place_kid_lying(); F.append_fx()
    fig = F.place_shadow_figure(form=0.85); bpy.data.objects["FX_ChestWeight"]["fx_form"] = 0.0
    hd = W("ANCHOR_HeadCenter"); fh = W("ANCHOR_FigureHead")
    so = F.set_stream(hd + Vector((0, -0.05, 0.08)), fh, Count=260, Arc=0.35, Spread=0.07, Size=0.008, Grow=0.0)
    ident = eval(so["gn_inputs"]); inp = getattr(so.modifiers["GN_DreamStream"].properties.inputs, ident["Grow"])
    for f, v in ((1, 0.0), (60, 1.0)):
        inp.value = v; inp.keyframe_insert("value", frame=f)
    kid = bpy.data.objects["KID_Root"]; kid["eye_look_x"] = -0.5; kid["eye_look_y"] = -0.5; kid["brow_worry"] = 0.8
    d = (hd - fh).normalized()
    camera(sc, sid, n, fh + d * 0.7 + Vector((0.15, 0, 0.1)), hd + Vector((0.32, 0.05, 0.42)), fh, (hd + fh) / 2, (28, 22))
    finish(sc, sid, n)


def S17(sid, n):
    sc = fresh("night"); bedroom(); F.append_fx()
    fig = F.place_shadow_figure(form=0.3); bpy.data.objects["FX_ChestWeight"]["fx_form"] = 0.0
    bpy.data.objects["FX_DreamStream"].hide_render = True
    key(fig, '["fx_form"]', [(1, 0.3), (25, 0.0)])
    setr = bpy.data.objects["SET_Root"]; key(setr, '["lamp_on"]', [(1, 0.0), (30, 0.0), (50, 1.0)])
    kid = bpy.data.objects["KID_Root"]
    P.place_kid_lying(); key_pose("KID_Rig", 1, "KID_Root"); key_pose("KID_Rig", 30, "KID_Root")
    P.place_kid_sitting(); key_pose("KID_Rig", 80, "KID_Root")
    key(kid, '["brow_worry"]', [(1, 1.0), (60, 0.3)])
    camera(sc, sid, n, (0.78, -0.25, 0.76), (0.78, -0.25, 0.9), (0.6, 0.95, 0.7), (0.6, 0.98, 1.0), (30, 30))
    finish(sc, sid, n)


def S18(sid, n):
    sc = fresh("night"); bedroom(); P.place_kid_lying()
    setr = bpy.data.objects["SET_Root"]; kid = bpy.data.objects["KID_Root"]; kid["eyes_open"] = 0.0
    # 'kurang tidur' (02:00) -> 'jam berantakan' (hands spin through the night) -> 'telentang' (stays on the back)
    key(setr, '["clock_hours"]', [(1, 2.0), (int(n * 0.3), 2.0), (int(n * 0.65), 14.0)])
    key(setr, '["phone_screen"]', [(1, 1.0), (int(n * 0.65), 1.0), (int(n * 0.7), 0.0)])
    camera(sc, sid, n, (0.4, 0.6, 2.6), (0.4, 0.6, 2.6), (0.4, 0.61, 0), (0.4, 0.61, 0), (20, 20))
    finish(sc, sid, n)


def S19(sid, n):
    sc = fresh("night"); bedroom(); P.append_collection("CHR_parent.blend", "CHR_parent")
    setr = bpy.data.objects["SET_Root"]; setr["lamp_on"] = 1.0
    kid = bpy.data.objects["KID_Root"]; par = bpy.data.objects["PAR_Root"]
    P.place_kid_sitting(); kid["eye_look_x"] = 0.6
    lap = W("KID_Root") + Vector((0, -0.35, 0.7))
    P.place_parent_on_bed_edge(seat=(0.17, 0.62), reach_target=lap)
    par["smile"] = 0.8
    key(kid, '["brow_worry"]', [(1, 0.6), (n, 0.0)])
    camera(sc, sid, n, (0.05, -1.05, 1.12), (0.15, -0.8, 1.08), (0.42, 0.78, 0.85), (0.45, 0.8, 0.85), (26, 28))
    finish(sc, sid, n)


def S20(sid, n):
    sc = fresh("night"); bedroom(); P.append_collection("SET_house_exterior.blend", "SET_house_exterior")
    P.place_kid_lying(); kid = bpy.data.objects["KID_Root"]; kid["eyes_open"] = 0.0
    for nm in ("SET_WindowSky", "SET_WindowFrame_MV", "SET_WindowFrame_MH", "LIGHT_MoonSpot"):
        bpy.data.objects[nm].hide_render = True          # shot-scoped: open window, exterior moon only
    bpy.data.objects["SET_Root"]["lamp_on"] = 1.0
    end = W("ANCHOR_ExtPullbackEnd")
    # straight pull-back through the clear opening (window y 0.15..1.15, z 0.9..2.1)
    p0 = Vector((1.35, 0.55, 1.6)); p_win = Vector((1.9, 0.62, 1.55))
    cam = camera(sc, sid, n, p0, end, (0.6, 1.05, 0.7), (0.0, 0.3, 1.9), (24, 24))
    t = bpy.data.objects[f"CAM_{sid}_Target"]
    cam.location = p_win; cam.keyframe_insert("location", frame=int(n * 0.28))
    t.location = Vector((0.55, 0.9, 0.85)); t.keyframe_insert("location", frame=int(n * 0.28))
    finish(sc, sid, n)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ids = argv or list(SHOTS)
    for sid in ids:
        s = SHOTS[sid]
        N60[sid] = s["end_frame"] - s["start_frame"] + 1
        N30[sid] = max(2, round(1 + (N60[sid] - 1) * AUTHOR_FPS / FPS))
        globals()[sid](sid, N30[sid])     # author in 30-fps units; finish() rescales to 60 fps
