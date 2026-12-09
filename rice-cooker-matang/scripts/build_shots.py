"""Phase 7: build one Eevee shot file per storyboard shot -> scenes/shots/SHOT_XX.blend
Each file: its own camera (+ target empty, or orbit pivot), lighting rig, set visibility, cook-state keyframes.
Timeline = 30 fps authoring with 6-frame handles (IN = 7, OUT = 6 + N) like the previous project; the final 60 fps
render uses time remapping later (render preset), never here. No text/arrow overlays: only in-scene geometry.
Run: blender -b --python build_shots.py [-- SHOT_05 SHOT_06 ...]   (default: all)"""
import sys, json, math, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
import scene_phase6 as S
import rc_behavior as RB
import rc_response as RR

P = pathlib.Path(__file__).resolve().parents[1]
OUTDIR = P / "scenes" / "shots"; OUTDIR.mkdir(parents=True, exist_ok=True)
PLAN = json.loads((P / "shot_plan.json").read_text(encoding="utf-8"))
NFR = {s["id"]: s["end_frame"] - s["start_frame"] + 1 for s in PLAN["shots"]}
H = 6
CUES = {s["id"]: s.get("cues", {}) for s in PLAN["shots"]}


def cue(sid, name, default):
    """In-shot fraction (0..1) of a spoken cue word from the recorded VO (match_vo.py)."""
    return float(CUES.get(sid, {}).get(name, default))
ROOTS = ("RC_Root", "POT_Root", "HEAT_Root", "SENS_Root", "FOOD_Root", "TRACE_Root")


# ------------------------------------------------------------------ helpers
def key(idb, path, frames_vals, index=None, interp=None):
    for fr, val in frames_vals:
        if index is None:
            if path.startswith('["'):
                idb[path[2:-2]] = val
            else:
                setattr(idb, path, val)
            idb.keyframe_insert(path, frame=fr)
        else:
            getattr(idb, path)[index] = val
            idb.keyframe_insert(path, index=index, frame=fr)
    if interp and idb.animation_data and idb.animation_data.action:
        try:
            fcs = idb.animation_data.action.fcurves
        except AttributeError:   # layered actions (4.4+)
            fcs = [fc for layer in idb.animation_data.action.layers for strip in layer.strips
                   for bag in strip.channelbags for fc in bag.fcurves]
        for fc in fcs:
            if fc.data_path == path:
                for kp in fc.keyframe_points:
                    kp.interpolation = interp


def frames(sid):
    n = NFR[sid]
    IN, OUT = 1 + H, H + n
    return n, IN, OUT, (lambda a: IN + a * (n - 1))


def clear_lights_world():
    for o in list(bpy.data.objects):
        if o.type == "LIGHT" and not o.name.startswith("LGT_lamp"):
            bpy.data.objects.remove(o, do_unlink=True)
    for o in list(bpy.data.objects):
        if o.type == "CAMERA":
            bpy.data.objects.remove(o, do_unlink=True)


def area(name, loc, target, energy, size, color=(1, 1, 1), coll=None):
    d = bpy.data.lights.new(name, "AREA"); d.energy = energy; d.size = size; d.color = color
    o = bpy.data.objects.new(name, d); (coll or bpy.context.scene.collection).objects.link(o)
    o.location = Vector(loc); o.rotation_euler = (Vector(target) - o.location).to_track_quat("-Z", "Y").to_euler()
    return o


def world(color, strength):
    w = bpy.data.worlds.new("WORLD_Shot"); bpy.context.scene.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (*color, 1); bg.inputs["Strength"].default_value = strength


def rig_kitchen(sp):
    # shot-file-only look tweaks (asset files untouched): sage tiles so white steam reads, bigger vent puffs
    m = bpy.data.materials.get("MAT_KIT_WallTile")
    if m:
        br = next(n for n in m.node_tree.nodes if n.type == "TEX_BRICK")
        br.inputs["Color1"].default_value = (0.50, 0.62, 0.58, 1); br.inputs["Color2"].default_value = (0.47, 0.59, 0.55, 1)
        br.inputs["Mortar"].default_value = (0.86, 0.87, 0.84, 1)
    em = bpy.data.objects.get("STEAM_Vent_Emitter")
    if em:
        em.scale = (3.6, 3.6, 3.0)   # readable plume at kitchen distances (~10 cm puffs)
    world((0.70, 0.78, 0.88), 0.45)
    area("L_Window", sp + Vector((-1.3, -0.9, 1.0)), sp + Vector((0, 0, 0.15)), 140, 1.4, (1.0, 0.93, 0.82))
    area("L_Fill", sp + Vector((1.1, -1.3, 0.55)), sp + Vector((0, 0, 0.15)), 30, 1.2, (0.85, 0.9, 1.0))
    area("L_SteamRim", sp + Vector((0.25, 0.35, 0.75)), sp + Vector((0, -0.05, 0.45)), 18, 0.35, (1.0, 0.97, 0.92))


def rig_studio(sp):
    world((0.030, 0.036, 0.048), 1.0)
    area("L_Key", sp + Vector((-0.9, -0.6, 0.6)), sp + Vector((0, 0, 0.08)), 70, 0.8, (1.0, 0.96, 0.9))
    area("L_Fill", sp + Vector((-0.8, 0.7, 0.25)), sp + Vector((0, 0, 0.08)), 18, 0.8, (0.8, 0.88, 1.0))
    area("L_Rim", sp + Vector((0.4, 0.5, 0.7)), sp + Vector((0, 0, 0.15)), 30, 0.5, (0.9, 0.95, 1.0))
    area("L_Under", sp + Vector((-0.5, -0.1, -0.25)), sp + Vector((0, 0, 0.03)), 12, 0.6, (1.0, 0.95, 0.9))


def rig_micro():
    world((0.1, 0.3, 0.5), 0.6)
    area("L_Top", (0.6, -0.8, 2.2), (0, 0, 0.2), 300, 2.0, (0.9, 0.97, 1.0))
    area("L_Back", (0.0, 1.8, 1.0), (0, 0, 0.3), 120, 1.5, (0.8, 0.9, 1.0))


def rig_grain():
    world((0.55, 0.62, 0.7), 0.5)
    area("L_Key", (-0.4, -0.35, 0.45), (0, 0, 0.01), 25, 0.5, (1.0, 0.95, 0.88))
    area("L_Back", (0.25, 0.4, 0.25), (0, 0, 0.015), 15, 0.4, (0.85, 0.92, 1.0))


def camera(sid, lens=None, ortho=None, clip=0.002):
    cd = bpy.data.cameras.new(f"CAM_{sid}"); cd.clip_start = clip; cd.clip_end = 50
    cd.sensor_fit = "HORIZONTAL"; cd.sensor_width = 36
    if ortho:
        cd.type = "ORTHO"; cd.ortho_scale = ortho
    else:
        cd.lens = lens
    cam = bpy.data.objects.new(f"CAM_{sid}", cd); bpy.context.scene.collection.objects.link(cam)
    tgt = bpy.data.objects.new(f"TGT_{sid}", None); bpy.context.scene.collection.objects.link(tgt); tgt.empty_display_size = 0.01
    c = cam.constraints.new("TRACK_TO"); c.target = tgt; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    bpy.context.scene.camera = cam
    return cam, tgt


def move(cam, tgt, F, cam_a, cam_b, tgt_a, tgt_b, a0=0.0, a1=1.0):
    key(cam, "location", [(F(a0), Vector(cam_a)), (F(a1), Vector(cam_b))])
    key(tgt, "location", [(F(a0), Vector(tgt_a)), (F(a1), Vector(tgt_b))])


def scene_common(sc, sid, n, IN, OUT):
    sc.frame_start, sc.frame_end = 1, n + 2 * H
    sc.render.fps = 30
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.render.film_transparent = False
    try:
        sc.view_settings.look = "AgX - Punchy"
    except TypeError:
        pass
    for nm, fr in (("IN", IN), ("OUT", OUT)):
        sc.timeline_markers.new(nm, frame=fr)
    sc["shot_id"] = sid; sc["handles"] = H; sc["authoring_fps"] = 30
    sc["policy"] = "Eevee only; no baked overlays; one shot per file; assembly only in CapCut"


def cutaway(on=1, xray=None):
    O = bpy.data.objects
    for r in ROOTS:
        if r in O:
            O[r]["cutaway"] = on
    if xray is not None:
        O["RC_Root"]["shell_alpha"] = xray


def hide_kitchen(hide=True):
    for o in bpy.data.objects:
        if o.name.startswith("KIT_"):
            o.hide_render = hide; o.hide_viewport = hide


def only(prefixes, keep_extra=()):
    for o in bpy.data.objects:
        if o.type in ("MESH", "CURVE"):
            vis = o.name.startswith(prefixes) or o.name in keep_extra
            if not vis and o.animation_data:          # e.g. FOOD_Water hide_render driver would un-hide it
                try:
                    o.driver_remove("hide_render")
                except TypeError:
                    pass
            o.hide_render = not vis


def base_cooker(sid, studio):
    sc, cam0, ctrl, mount, sp = S.build(preview_res=100, with_hand=True)
    clear_lights_world()
    mount["show"] = 0
    if studio:
        hide_kitchen(True); rig_studio(sp); cutaway(1)
    else:
        rig_kitchen(sp)
    return sc, ctrl, mount, sp


def fresh_set(fname, coll):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE"; sc.view_settings.view_transform = "AgX"
    with bpy.data.libraries.load(str(P / "assets" / f"{fname}.blend"), link=False) as (src, dst):
        dst.collections = [coll]
    sc.collection.children.link(dst.collections[0])
    ctrl = RB.make_controller(sc.collection); RB.wire(ctrl)
    return sc, ctrl


# ------------------------------------------------------------------ shots
def build(sid):
    n, IN, OUT, F = frames(sid)
    V = None
    if sid in ("SHOT_06",):
        sc, ctrl = fresh_set("micro_water_set", "ASSET_MicroWater"); rig_micro()
        key(ctrl, '["cook_t"]', [(F(0), 0.30), (F(1), 0.30)])
        cam, tgt = camera(sid, lens=24, clip=0.01)
        move(cam, tgt, F, (0.0, -1.7, 0.22), (0.05, -0.55, 0.42), (0.0, 0.3, 0.18), (0.05, 0.6, 0.55))
    elif sid in ("SHOT_08",):
        sc, ctrl = fresh_set("rice_grain_macro_set", "ASSET_GrainMacro"); rig_grain()
        key(ctrl, '["cook_t"]', [(F(0), 0.12), (F(1), 0.70)])
        cam, tgt = camera(sid, lens=100, clip=0.005)
        move(cam, tgt, F, (0.16, -0.30, 0.16), (0.12, -0.22, 0.10), (0.0, 0.0, 0.012), (0.0, 0.0, 0.016))
        cam.data.dof.use_dof = True; cam.data.dof.focus_object = tgt; cam.data.dof.aperture_fstop = 11.0
    else:
        studio = sid in ("SHOT_05", "SHOT_07", "SHOT_09", "SHOT_10", "SHOT_11", "SHOT_12", "SHOT_13", "SHOT_14",
                         "SHOT_15", "SHOT_16", "SHOT_20")
        sc, ctrl, mount, sp = base_cooker(sid, studio)
        O = bpy.data.objects   # (re)fetch AFTER read_factory_settings: a stale reference crashes Blender
        V = lambda x, y, z: sp + Vector((x, y, z))
        if sid == "SHOT_01":      # wide establishing, locked; cooking with steam
            key(ctrl, '["cook_t"]', [(F(0), 0.32), (F(1), 0.38)])
            cam, tgt = camera(sid, lens=35); move(cam, tgt, F, V(0.34, -0.98, 0.34), V(0.34, -0.98, 0.34), V(0.02, 0, 0.15), V(0.02, 0, 0.15))
        elif sid == "SHOT_02":    # panel close-up, slow dolly in; cook -> warm at ~60 %
            c = cue(sid, "trip", 0.62)
            key(ctrl, '["cook_t"]', [(F(0), 0.840), (F(c - 0.07), 0.8505), (F(c), 0.8565), (F(1), 0.865)], interp="LINEAR")
            cam, tgt = camera(sid, lens=85)
            move(cam, tgt, F, V(0.15, -0.52, 0.13), V(0.10, -0.38, 0.115), V(0, -0.15, 0.098), V(0, -0.15, 0.102))
        elif sid == "SHOT_03":    # low-angle hero, lateral truck; warm mode
            key(ctrl, '["cook_t"]', [(F(0), 0.92), (F(1), 0.93)])
            cam, tgt = camera(sid, lens=30)
            move(cam, tgt, F, V(-0.20, -0.40, 0.03), V(0.06, -0.42, 0.03), V(-0.01, 0, 0.16), V(0.01, 0, 0.16))
        elif sid == "SHOT_04":    # top-down drop-in, lid opens on cooked rice, steam burst
            key(ctrl, '["cook_t"]', [(F(0), 1.0), (F(1), 1.0)])
            c = cue(sid, "question", 0.55)
            key(O["RC_Root"], '["lid_open"]', [(F(0.05), 0.0), (F(c), 1.0)])
            key(ctrl, '["steam_boost"]', [(F(c * 0.45), 0.0), (F(c), 1.0), (F(1), 0.8)])
            RR.lid_open_steam(True)
            cam, tgt = camera(sid, lens=40)
            move(cam, tgt, F, V(0, -0.10, 0.78), V(0, -0.05, 0.46), V(0, 0.0, 0.10), V(0, 0.0, 0.10))
        elif sid == "SHOT_05":    # side cross-section, push-in, start of boiling
            key(ctrl, '["cook_t"]', [(F(0), 0.02), (F(1), 0.13)])
            O["STEAM_Root"]["inner"] = 1.0
            cam, tgt = camera(sid, lens=50)
            move(cam, tgt, F, V(-0.78, -0.02, 0.15), V(-0.50, -0.02, 0.12), V(0, -0.02, 0.11), V(0, -0.02, 0.095))
        elif sid == "SHOT_07":    # profile macro, locked: heater bright, pot bottom colour holds
            key(ctrl, '["cook_t"]', [(F(0), 0.35), (F(1), 0.45)])
            cam, tgt = camera(sid, lens=60)
            move(cam, tgt, F, V(-0.20, -0.05, 0.075), V(-0.20, -0.05, 0.075), V(0, -0.05, 0.060), V(0, -0.05, 0.060))
        elif sid == "SHOT_09":    # crane up following steam to the vent
            key(ctrl, '["cook_t"]', [(F(0), 0.35), (F(1), 0.70)])
            O["STEAM_Root"]["inner"] = 1.0
            cam, tgt = camera(sid, lens=35)
            move(cam, tgt, F, V(-0.46, -0.06, 0.20), V(-0.46, -0.06, 0.40), V(0, -0.02, 0.13), V(0, -0.04, 0.30))
        elif sid == "SHOT_10":    # same section as 05; tilt down to the pot bottom as it gets hotter
            c = cue(sid, "dry", 0.25)
            key(ctrl, '["cook_t"]', [(F(0), 0.75 - 0.105 * c), (F(c), 0.75), (F(1), 0.84)], interp="LINEAR")
            cam, tgt = camera(sid, lens=50)
            move(cam, tgt, F, V(-0.50, -0.02, 0.12), V(-0.50, -0.02, 0.12), V(0, -0.02, 0.13), V(0, -0.02, 0.065))
        elif sid == "SHOT_11":    # under the pot: plate opens radially around the sensor, camera pushes in
            key(ctrl, '["cook_t"]', [(F(0), 0.80), (F(1), 0.82)])
            key(O["HEAT_Root"], '["hole_cut"]', [(F(0.1), 0.0), (F(0.7), 0.42)])
            cam, tgt = camera(sid, lens=35)
            move(cam, tgt, F, V(-0.26, -0.03, 0.085), V(-0.085, -0.012, 0.050), V(0, 0, 0.055), V(0, 0, 0.050))
        elif sid == "SHOT_12":    # exploded sensor stack, ortho pedestal up; parts close again at the end
            key(ctrl, '["cook_t"]', [(F(0), 0.50), (F(1), 0.50)])
            only(("SENS_Cap", "SENS_SpecialMetal", "SENS_Magnet", "SENS_Rod", "SENS_ReturnSpring", "SENS_CapSpring", "SENS_Housing"))
            cutaway(0)
            key(O["SENS_Root"], '["explode"]', [(F(0.0), 0.0), (F(0.35), 1.0), (F(0.8), 1.0), (F(1.0), 0.0)])
            cam, tgt = camera(sid, ortho=0.15)
            move(cam, tgt, F, V(0.20, -0.20, 0.10), V(0.20, -0.20, 0.17), V(0, 0, 0.03), V(0, 0, 0.10))
        elif sid == "SHOT_13":    # sensor cross-section, ortho, locked: magnet held, spring stretched
            key(ctrl, '["cook_t"]', [(F(0), 0.50), (F(1), 0.55)])
            cam, tgt = camera(sid, ortho=0.055)
            move(cam, tgt, F, V(-0.15, 0, 0.047), V(-0.15, 0, 0.047), V(0, 0, 0.047), V(0, 0, 0.047))
        elif sid == "SHOT_14":    # front-on push-in: heat creeps into the special metal, gap just starts at the end
            c = cue(sid, "trip_start", 0.9)
            key(ctrl, '["cook_t"]', [(F(0), 0.76), (F(c), 0.8500), (F(1), 0.8512)], interp="LINEAR")
            cam, tgt = camera(sid, lens=85)
            move(cam, tgt, F, V(-0.20, 0, 0.055), V(-0.13, 0, 0.055), V(0, 0, 0.052), V(0, 0, 0.055))
        elif sid == "SHOT_15":    # bullet time: frozen thin gap, small orbit, then release
            c = cue(sid, "release", 0.55)
            key(ctrl, '["cook_t"]', [(F(0), 0.8511), (F(c), 0.8511), (F(min(0.95, c + 0.25)), 0.870), (F(1), 0.872)], interp="LINEAR")
            piv = bpy.data.objects.new("PIV_SHOT_15", None); sc.collection.objects.link(piv); piv.location = V(0, 0, 0.050)
            cam, tgt = camera(sid, lens=50)
            cam.parent = piv; cam.location = (-0.15, 0.0, 0.015)
            tgt.location = V(0, 0, 0.052)
            key(piv, "rotation_euler", [(F(0), math.radians(24)), (F(max(0.2, c)), math.radians(-6)), (F(1), math.radians(-18))], index=2)
        elif sid == "SHOT_16":    # current tracer follows to the bridge; flow stops when it opens (~50 %)
            c = cue(sid, "cut", 0.5)
            key(ctrl, '["cook_t"]', [(F(0), 0.840), (F(max(0.05, c - 0.08)), 0.850), (F(c), 0.8565), (F(1), 0.866)], interp="LINEAR")
            for o in O:
                if o.name.startswith("TRACE_"): o.hide_render = False
            O["TRACE_Root"]["speed"] = 0.7
            for nm in ("RC_BodyShell", "RC_FootRing", "RC_AccentBand"):   # x-ray diagram look: hide the outer shell
                if nm in O: O[nm].hide_render = True
            cam, tgt = camera(sid, lens=35)
            move(cam, tgt, F, V(-0.12, -0.155, 0.035), V(-0.065, -0.125, 0.022), V(0, -0.07, 0.022), V(0, -0.095, 0.015))
        elif sid == "SHOT_17":    # callback: identical composition to the END of SHOT_02, warm lamp on
            key(ctrl, '["cook_t"]', [(F(0), 0.90), (F(1), 0.91)])
            cam, tgt = camera(sid, lens=85)
            move(cam, tgt, F, V(0.10, -0.38, 0.115), V(0.10, -0.38, 0.115), V(0, -0.15, 0.102), V(0, -0.15, 0.102))
        elif sid == "SHOT_18":    # multi-scale pull-back from the sensor (x-ray shell) to the kitchen
            key(ctrl, '["cook_t"]', [(F(0), 0.92), (F(1), 0.93)])
            key(O["RC_Root"], '["shell_alpha"]', [(F(0.0), 0.02), (F(0.35), 0.04), (F(0.75), 1.0)])
            m_shell = bpy.data.materials.get("MAT_RC_Shell")
            if m_shell:
                m_shell.surface_render_method = "BLENDED"
            cam, tgt = camera(sid, lens=35)
            # 3-key path: back out on the LEFT side first (never crosses the front panel), then out to the kitchen wide
            key(cam, "location", [(F(0.0), V(-0.20, -0.05, 0.040)), (F(0.40), V(-0.24, -0.50, 0.17)), (F(1.0), V(0.42, -1.25, 0.40))])
            key(tgt, "location", [(F(0.0), V(0, 0, 0.045)), (F(0.40), V(0, 0, 0.10)), (F(1.0), V(0, 0, 0.16))])
        elif sid == "SHOT_19":    # left-front 3/4: right hand comes in from bottom-right and presses; lamps remain visible
            key(ctrl, '["cook_t"]', [(F(0), 1.0), (F(1), 1.0)])
            mount["show"] = 1
            c = cue(sid, "press", 0.6)
            key(mount, '["approach"]', [(F(0.0), 0.35), (F(max(0.2, c - 0.15)), 1.0)])
            key(mount, '["press"]', [(F(max(0.25, c - 0.05)), 0.0), (F(min(1.0, c + 0.15)), 1.0)])
            area("L_HandFill", sp + Vector((0.35, -0.75, 0.35)), sp + Vector((0.02, -0.16, 0.07)), 14, 0.8, (1.0, 0.94, 0.88))
            cam, tgt = camera(sid, lens=52)
            move(cam, tgt, F, V(-0.22, -0.36, 0.125), V(-0.19, -0.33, 0.120), V(0.015, -0.155, 0.082), V(0.015, -0.155, 0.082))
        elif sid == "SHOT_20":    # same section as 13: lever pushes the magnet back up
            key(ctrl, '["cook_t"]', [(F(0), 1.0), (F(1), 1.0)])
            c = cue(sid, "press", 0.3)
            key(mount, '["press"]', [(F(max(0.0, c - 0.1)), 0.0), (F(min(1.0, c + 0.25)), 1.0)])
            cam, tgt = camera(sid, ortho=0.055)
            move(cam, tgt, F, V(-0.15, 0, 0.047), V(-0.15, 0, 0.047), V(0, 0, 0.047), V(0, 0, 0.047))
        elif sid == "SHOT_21":    # outro callback to SHOT_01: cooking again (cook lamp on) for 'KEPROK ATUH!'
            key(ctrl, '["cook_t"]', [(F(0), 1.0), (F(1), 1.0)])
            key(mount, '["press"]', [(F(0), 1.0), (F(1), 1.0)])
            key(ctrl, '["steam_boost"]', [(F(0), 0.35), (F(1), 0.45)])
            cam, tgt = camera(sid, lens=35); move(cam, tgt, F, V(0.34, -0.98, 0.34), V(0.34, -0.98, 0.34), V(0.02, 0, 0.15), V(0.02, 0, 0.15))
        else:
            raise SystemExit(f"unknown {sid}")
    scene_common(bpy.context.scene, sid, n, IN, OUT)
    bpy.context.scene["focal_target"] = next(s["focal_target"] for s in PLAN["shots"] if s["id"] == sid)
    path = OUTDIR / f"{sid}.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True)
    print("SAVED_SHOT", sid, n, "frames", path, flush=True)


ids = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [s["id"] for s in PLAN["shots"]]
for sid in ids:
    build(sid)
print("SHOTS_DONE", len(ids), flush=True)
