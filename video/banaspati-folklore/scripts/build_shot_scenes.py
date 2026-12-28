"""Phase 8: Build 18 self-contained 60-fps Blender shot scenes -> scenes/shot_SHOT_XX.blend.
Each scene appends ONLY needed assets non-destructively from assets/*.blend (and read-only CHR_kid.blend),
authors keyframes in 30-fps units from shot_plan.json, then scales keyframes x2 to 60 fps per render_config.json.
Zero 2D overlays/text/subtitles are created inside Blender.
Usage: blender -b -P scripts/build_shot_scenes.py -- [SHOT_01 SHOT_02 ...]
"""
import json
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
from mathutils import Euler, Vector

PROJECT = pathlib.Path(__file__).resolve().parents[1]
ASSETS = PROJECT / "assets"
REUSE_KID = pathlib.Path(r"d:\Anim\video\ketindihan\assets\CHR_kid.blend")
CFG = json.loads((PROJECT / "render_config.json").read_text(encoding="utf-8"))
PLAN = json.loads((PROJECT / "shot_plan.json").read_text(encoding="utf-8"))
SHOTS = {s["id"]: s for s in PLAN["shots"]}
FPS = int(CFG["fps"])                  # 60
AUTHOR_FPS = int(CFG["authoring_base_fps"])  # 30
deg = math.radians


def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.unit_settings.system = "METRIC"
    sc.render.resolution_x, sc.render.resolution_y = CFG["resolution"]
    sc.render.resolution_percentage = 100
    sc.eevee.taa_render_samples = CFG["samples_final"]
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Base Contrast"
    sc.render.fps = AUTHOR_FPS
    return sc


def append_coll(blend_path, coll_name):
    with bpy.data.libraries.load(str(blend_path), link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c == coll_name]
    coll = dst.collections[0]
    bpy.context.scene.collection.children.link(coll)
    return coll


def append_world(blend_path, world_name):
    with bpy.data.libraries.load(str(blend_path), link=False) as (src, dst):
        dst.worlds = [w for w in src.worlds if w == world_name]
    bpy.context.scene.world = dst.worlds[0]


def W(name):
    bpy.context.view_layer.update()
    return bpy.data.objects[name].matrix_world.translation.copy()


def _fcurves(obj):
    act = obj.animation_data.action
    try:
        return list(act.fcurves)
    except AttributeError:
        out = []
        for layer in act.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    out += list(bag.fcurves)
        return out


def key(obj, prop, frames_vals, interp="BEZIER"):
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


def camera(sc, sid, n, start, end, tgt_start, tgt_end, lens=(35, 35), clip=0.02):
    cd = bpy.data.cameras.new(f"CAM_{sid}")
    cam = bpy.data.objects.new(f"CAM_{sid}", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    tgt = bpy.data.objects.new(f"CAM_{sid}_Target", None)
    sc.collection.objects.link(tgt)
    tgt.empty_display_size = 0.08
    tr = cam.constraints.new("TRACK_TO")
    tr.target = tgt
    tr.track_axis = "TRACK_NEGATIVE_Z"
    tr.up_axis = "UP_Y"
    cd.clip_start = clip
    cd.clip_end = 300.0
    cd.lens = lens[0]
    cd.keyframe_insert("lens", frame=1)
    if lens[1] != lens[0]:
        cd.lens = lens[1]
        cd.keyframe_insert("lens", frame=n)
    for f, loc, t in ((1, start, tgt_start), (n, end, tgt_end)):
        cam.location = Vector(loc)
        cam.keyframe_insert("location", frame=f)
        tgt.location = Vector(t)
        tgt.keyframe_insert("location", frame=f)
    return cam, tgt


def hide_fx_except(keep_names):
    keep = set(keep_names)
    fx_top = bpy.data.collections.get("FX_banaspati_behavior")
    if not fx_top:
        return
    for ch in fx_top.children:
        hide = ch.name not in keep
        ch.hide_render = hide
        ch.hide_viewport = hide


def load_swamp(kid=False, fx=()):
    append_coll(ASSETS / "SET_village_swamp_graveyard.blend", "SET_village_swamp_graveyard")
    append_world(ASSETS / "SET_village_swamp_graveyard.blend", "WORLD_SwampNight")
    if kid:
        append_coll(REUSE_KID, "CHR_kid")
        kr = bpy.data.objects["KID_Root"]
        kr.location = W("ANCHOR_ObserverStand")
        kr.rotation_euler = (0.0, 0.0, math.pi)   # face +Y toward swamp
        bpy.context.view_layer.update()
    if fx:
        append_coll(ASSETS / "FX_banaspati_behavior.blend", "FX_banaspati_behavior")
        hide_fx_except(fx)


def place_orb_at_spawn():
    orb = bpy.data.objects["ORB_Root"]
    orb.location = W("ANCHOR_OrbSpawn")
    return orb


def _all_anim_ids():
    for coll in (
        bpy.data.objects, bpy.data.cameras, bpy.data.lights, bpy.data.materials,
        bpy.data.node_groups, bpy.data.shape_keys, bpy.data.worlds, bpy.data.meshes, bpy.data.scenes,
    ):
        for idb in coll:
            yield idb
            nt = getattr(idb, "node_tree", None)
            if nt is not None:
                yield nt


def retime_to_60(n_30):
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
                        v = getattr(kp, attr)
                        v.x = 1.0 + (v.x - 1.0) * k
        for d in ad.drivers:
            e = d.driver.expression
            if "frame/30" in e:
                d.driver.expression = e.replace("frame/30", f"frame/{FPS}")
    return int(round(1 + (n_30 - 1) * k))


def finish(sc, sid, n_30):
    n_60 = retime_to_60(n_30)
    sc.frame_start = 1
    sc.frame_end = n_60
    sc.render.fps = FPS
    s = SHOTS[sid]
    sc["shot_id"] = sid
    sc["narration"] = s["narration"]
    sc["fps_note"] = f"authored at {AUTHOR_FPS}fps, scaled x{FPS // AUTHOR_FPS} to {FPS}fps"
    out = PROJECT / "scenes" / f"shot_{sid}.blend"
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
    print(f"SAVED {out.name} frames=1..{n_60} ({n_60 / FPS:.2f}s @ {FPS}fps)")


# ---------------- 18 Shots ----------------
def SHOT_01(sc, sid, n):
    load_swamp()
    sr = bpy.data.objects["SET_Root"]
    key(sr, '["wind_phase"]', [(1, 0.0), (n, 3.2)], "LINEAR")
    key(sr, '["mist_opacity"]', [(1, 0.65), (n, 0.72)])
    camera(sc, sid, n, (-0.4, -6.2, 1.65), (-0.4, -6.2, 1.65), (0.0, 3.8, 1.35), (0.0, 3.8, 1.35), (28, 28))
    finish(sc, sid, n)


def SHOT_02(sc, sid, n):
    load_swamp(fx=("FX_cool_flame_orb",))
    sr = bpy.data.objects["SET_Root"]
    fx = bpy.data.objects["FX_Root"]
    orb = place_orb_at_spawn()
    key(sr, '["wind_phase"]', [(1, 3.2), (n, 6.4)], "LINEAR")
    key(fx, '["orb_intensity"]', [(1, 0.12), (24, 0.75), (n, 1.15)])
    key(fx, '["orb_phase"]', [(1, 0.0), (n, 4.5)], "LINEAR")
    key(orb, "location", [(1, (orb.location.x, orb.location.y, 0.65)), (n, (orb.location.x, orb.location.y, 0.95))])
    camera(sc, sid, n, (-1.05, -3.55, 1.25), (-0.65, -2.35, 1.15), W("ANCHOR_OrbSpawn"), W("ANCHOR_OrbSpawn"), (35, 35))
    finish(sc, sid, n)


def SHOT_03(sc, sid, n):
    load_swamp(kid=True, fx=("FX_cool_flame_orb",))
    fx = bpy.data.objects["FX_Root"]
    place_orb_at_spawn()
    kr = bpy.data.objects["KID_Root"]
    key(fx, '["orb_intensity"]', [(1, 1.2), (n, 1.35)])
    key(fx, '["orb_phase"]', [(1, 4.5), (n, 6.8)], "LINEAR")
    key(kr, '["eyes_open"]', [(1, 0.85), (10, 1.0)])
    key(kr, '["brow_worry"]', [(1, 0.25), (14, 1.0), (n, 1.0)])
    key(kr, '["mouth_open"]', [(1, 0.05), (12, 0.88), (36, 0.75), (n, 0.65)])
    # Cool night blue face bounce light + faint moon rim so reaction reads unmistakably at night
    ld = bpy.data.lights.new("LIGHT_BlueFaceGlow", "AREA")
    ld.energy = 10.0
    ld.size = 0.7
    ld.color = (0.22, 0.58, 1.0)
    lo = bpy.data.objects.new("LIGHT_BlueFaceGlow", ld)
    hd = W("ANCHOR_HeadCenter")
    lo.location = (hd.x + 0.18, hd.y + 0.72, hd.z + 0.05)
    lo.rotation_euler = (hd - lo.location).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(lo)
    ld2 = bpy.data.lights.new("LIGHT_KidRimNight", "AREA")
    ld2.energy = 6.0
    ld2.size = 0.9
    ld2.color = (0.35, 0.52, 0.85)
    lo2 = bpy.data.objects.new("LIGHT_KidRimNight", ld2)
    lo2.location = (hd.x - 0.5, hd.y - 0.8, hd.z + 0.35)
    lo2.rotation_euler = (hd - lo2.location).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(lo2)
    camera(sc, sid, n, (hd.x, hd.y + 0.72, hd.z - 0.26), (hd.x, hd.y + 0.66, hd.z + 0.03),
           hd + Vector((0, 0, -0.14)), hd + Vector((0, 0, 0.02)), (50, 50))
    finish(sc, sid, n)


def SHOT_04(sc, sid, n):
    load_swamp(fx=("FX_cool_flame_orb",))
    fx = bpy.data.objects["FX_Root"]
    orb = place_orb_at_spawn()
    key(fx, '["orb_intensity"]', [(1, 1.15), (n, 1.15)])
    key(fx, '["orb_phase"]', [(1, 6.8), (n, 11.2)], "LINEAR")
    key(orb, "location", [(1, (0.0, 0.8, 0.92)), (n // 2, (0.08, 0.8, 1.02)), (n, (-0.05, 0.8, 0.96))])
    camera(sc, sid, n, (-0.72, -1.20, 0.34), (0.52, -1.32, 0.42), W("ANCHOR_OrbSpawn"), W("ANCHOR_OrbSpawn"), (40, 40))
    finish(sc, sid, n)


def SHOT_05(sc, sid, n):
    load_swamp(fx=("FX_cool_flame_orb",))
    fx = bpy.data.objects["FX_Root"]
    place_orb_at_spawn()
    key(fx, '["orb_intensity"]', [(1, 1.15), (n, 1.15)])
    key(fx, '["orb_phase"]', [(1, 0.0), (n, 4.0)], "LINEAR")
    camera(sc, sid, n, (-3.4, 0.8, 0.35), (-3.4, 0.8, 0.35), (0.0, 0.8, 0.48), (0.0, 0.8, 0.48), (50, 50))
    finish(sc, sid, n)


def SHOT_06(sc, sid, n):
    append_coll(ASSETS / "SET_swamp_cutaway_macro.blend", "SET_swamp_cutaway_macro")
    append_world(ASSETS / "SET_swamp_cutaway_macro.blend", "WORLD_SwampUnder")
    cr = bpy.data.objects["CUTAWAY_Root"]
    # Hide water volume box in SHOT_06 so camera dives cleanly without intersecting transparent faces
    wbox = bpy.data.objects.get("ENV_CutawayWaterVolumeBox")
    if wbox:
        wbox.hide_render = True
    key(cr, '["front_cutaway_open"]', [(1, 0.0), (32, 0.0), (45, 1.0)], "LINEAR")
    # Fade water surface cleanly right as camera crosses Z=0.0 around frame 38
    key(cr, '["water_surface_alpha"]', [(1, 0.55), (28, 0.55), (42, 0.05), (n, 0.15)])
    camera(sc, sid, n, (0.0, -0.35, 0.88), (0.05, -0.48, -0.78), (0.05, 0.05, -0.35), (0.15, 0.10, -1.18), (32, 32))
    finish(sc, sid, n)


def SHOT_07(sc, sid, n):
    append_coll(ASSETS / "SET_swamp_cutaway_macro.blend", "SET_swamp_cutaway_macro")
    append_world(ASSETS / "SET_swamp_cutaway_macro.blend", "WORLD_SwampUnder")
    cr = bpy.data.objects["CUTAWAY_Root"]
    cr["front_cutaway_open"] = 1.0
    cr["water_surface_alpha"] = 0.45
    camera(sc, sid, n, (-0.85, -3.35, -0.92), (0.75, -3.35, -0.92), (-0.35, 0.1, -1.18), (0.45, 0.1, -1.18), (45, 45))
    finish(sc, sid, n)


def SHOT_08(sc, sid, n):
    append_coll(ASSETS / "SET_swamp_cutaway_macro.blend", "SET_swamp_cutaway_macro")
    append_world(ASSETS / "SET_swamp_cutaway_macro.blend", "WORLD_SwampUnder")
    append_coll(ASSETS / "FX_banaspati_behavior.blend", "FX_banaspati_behavior")
    hide_fx_except(("FX_methane_bubbles",))
    cr = bpy.data.objects["CUTAWAY_Root"]
    fx = bpy.data.objects["FX_Root"]
    cr["front_cutaway_open"] = 1.0
    bpy.data.objects["BUB_Rising_Root"].location = W("ANCHOR_MicrobeCluster")
    key(cr, '["microbe_pulse"]', [(1, 0.0), (n, 6.0)], "LINEAR")
    key(fx, '["gas_rise_phase"]', [(1, 0.05), (n, 0.95)], "LINEAR")
    mc = W("ANCHOR_MicrobeCluster")
    camera(sc, sid, n, (mc.x - 0.03, mc.y - 0.68, mc.z + 0.22), (mc.x - 0.02, mc.y - 0.85, mc.z + 0.85),
           mc, mc + Vector((0.0, 0.0, 0.65)), (85, 75))
    finish(sc, sid, n)


def SHOT_09(sc, sid, n):
    append_coll(ASSETS / "SET_swamp_cutaway_macro.blend", "SET_swamp_cutaway_macro")
    append_world(ASSETS / "SET_swamp_cutaway_macro.blend", "WORLD_SwampUnder")
    append_coll(ASSETS / "FX_banaspati_behavior.blend", "FX_banaspati_behavior")
    hide_fx_except(("FX_methane_bubbles", "FX_cold_gas_wisp"))
    cr = bpy.data.objects["CUTAWAY_Root"]
    fx = bpy.data.objects["FX_Root"]
    cr["front_cutaway_open"] = 1.0
    cr["water_surface_alpha"] = 0.55
    bpy.data.objects["BUB_Rising_Root"].location = (0.0, 0.0, -1.10)
    bpy.data.objects["COLDGAS_Root"].location = W("ANCHOR_ColdGasSurface")
    key(fx, '["gas_rise_phase"]', [(1, 0.2), (n, 1.2)], "LINEAR")
    key(fx, '["cold_gas_opacity"]', [(1, 0.25), (30, 0.85), (n, 0.85)])
    key(fx, '["cold_gas_phase"]', [(1, 0.0), (n, 4.5)], "LINEAR")
    camera(sc, sid, n, (0.0, -1.85, 0.18), (0.0, -1.85, 0.18), (0.0, 0.0, 0.12), (0.0, 0.0, 0.12), (50, 50))
    finish(sc, sid, n)


def SHOT_10(sc, sid, n):
    append_coll(ASSETS / "SET_microbubble_lab_set.blend", "SET_microbubble_lab_set")
    append_world(ASSETS / "SET_microbubble_lab_set.blend", "WORLD_MicroWater")
    mr = bpy.data.objects["MICRO_Root"]
    key(mr, '["bubble_approach"]', [(1, 0.08), (n, 0.82)])
    camera(sc, sid, n, (-1.15, -2.55, -0.95), (-0.75, -1.78, -0.68), (-0.05, 0.0, -0.46), (-0.05, 0.0, -0.46), (85, 90))
    finish(sc, sid, n)


def SHOT_11(sc, sid, n):
    append_coll(ASSETS / "SET_microbubble_lab_set.blend", "SET_microbubble_lab_set")
    append_world(ASSETS / "SET_microbubble_lab_set.blend", "WORLD_MicroWater")
    append_coll(ASSETS / "FX_banaspati_behavior.blend", "FX_banaspati_behavior")
    hide_fx_except(("FX_surface_charges",))
    mr = bpy.data.objects["MICRO_Root"]
    fx = bpy.data.objects["FX_Root"]
    mr["bubble_approach"] = 0.90
    fx["charge_approach"] = 0.90
    key(fx, '["charge_intensity"]', [(1, 0.0), (35, 1.0), (n, 1.0)])
    camera(sc, sid, n, (-0.85, -1.75, -0.32), (0.45, -1.85, -0.24), (-0.04, 0.0, -0.48), (-0.04, 0.0, -0.48), (85, 85))
    finish(sc, sid, n)


def SHOT_12(sc, sid, n):
    append_coll(ASSETS / "SET_microbubble_lab_set.blend", "SET_microbubble_lab_set")
    append_world(ASSETS / "SET_microbubble_lab_set.blend", "WORLD_MicroWater")
    append_coll(ASSETS / "FX_banaspati_behavior.blend", "FX_banaspati_behavior")
    hide_fx_except(("FX_surface_charges", "FX_microlightning_arc"))
    mr = bpy.data.objects["MICRO_Root"]
    fx = bpy.data.objects["FX_Root"]
    mr["bubble_approach"] = 0.96
    fx["charge_approach"] = 0.96
    key(fx, '["charge_intensity"]', [(1, 1.0), (50, 1.0), (92, 0.35), (n, 0.20)])
    # Spark peaks cleanly around midpoint (f=42..74 at 30fps) before ignition bloom expands (f=68..n)
    key(fx, '["spark_flash"]', [(1, 0.0), (36, 0.0), (44, 1.0), (72, 1.0), (84, 0.0), (n, 0.0)])
    key(fx, '["ignition_glow"]', [(1, 0.0), (54, 0.0), (76, 0.45), (n, 0.88)])
    camera(sc, sid, n, (0.01, -1.28, -0.46), (0.01, -1.28, -0.46), (0.01, 0.0, -0.46), (0.01, 0.0, -0.46), (100, 100))
    finish(sc, sid, n)


def SHOT_13(sc, sid, n):
    load_swamp(fx=("FX_cool_flame_orb",))
    fx = bpy.data.objects["FX_Root"]
    orb = bpy.data.objects["ORB_Root"]
    key(fx, '["orb_intensity"]', [(1, 0.55), (30, 1.15), (n, 1.15)])
    key(fx, '["orb_phase"]', [(1, 0.0), (n, 4.5)], "LINEAR")
    key(orb, "location", [(1, (0.0, 0.8, 0.14)), (n, (0.0, 0.8, 1.02))])
    camera(sc, sid, n, (-0.55, -0.65, 0.10), (-0.65, -0.95, 0.85), (0.0, 0.8, 0.20), (0.0, 0.8, 1.00), (40, 40))
    finish(sc, sid, n)


def SHOT_14(sc, sid, n):
    load_swamp(fx=("FX_cool_flame_orb",))
    sr = bpy.data.objects["SET_Root"]
    fx = bpy.data.objects["FX_Root"]
    orb = bpy.data.objects["ORB_Root"]
    key(sr, '["wind_phase"]', [(1, 0.0), (n, 5.2)], "LINEAR")
    key(fx, '["orb_intensity"]', [(1, 1.05), (n, 1.05)])
    key(fx, '["orb_phase"]', [(1, 0.0), (n, 5.0)], "LINEAR")
    key(orb, "location", [(1, (-0.55, 0.8, 0.94)), (n // 2, (0.10, 0.8, 1.02)), (n, (0.65, 0.8, 0.96))])
    camera(sc, sid, n, (-1.6, -2.5, 1.05), (-1.6, -2.5, 1.05), (-0.55, 0.8, 0.94), (0.65, 0.8, 0.96), (50, 50))
    finish(sc, sid, n)


def SHOT_15(sc, sid, n):
    load_swamp(fx=("FX_cool_flame_orb",))
    sr = bpy.data.objects["SET_Root"]
    fx = bpy.data.objects["FX_Root"]
    place_orb_at_spawn()
    key(sr, '["darkness_mode"]', [(1, 0.15), (45, 0.82), (n, 0.92)])
    key(fx, '["orb_intensity"]', [(1, 1.0), (n, 0.90)])
    key(fx, '["orb_phase"]', [(1, 0.0), (n, 4.0)], "LINEAR")
    camera(sc, sid, n, (0.0, -1.4, 1.25), (-0.5, -5.2, 1.45), W("ANCHOR_OrbSpawn"), W("ANCHOR_OrbSpawn"), (35, 35))
    finish(sc, sid, n)


def SHOT_16(sc, sid, n):
    load_swamp(kid=True, fx=("FX_cool_flame_orb",))
    sr = bpy.data.objects["SET_Root"]
    fx = bpy.data.objects["FX_Root"]
    orb = place_orb_at_spawn()
    sr["darkness_mode"] = 0.78
    key(fx, '["orb_intensity"]', [(1, 0.95), (n, 1.15)])
    key(fx, '["orb_phase"]', [(1, 0.0), (n, 3.8)], "LINEAR")
    # Subtle apparent drift/approach in darkness (autokinesis perception)
    key(orb, "location", [(1, (0.05, 0.8, 0.95)), (n // 2, (-0.12, 0.65, 1.00)), (n, (0.08, 0.50, 0.97))])
    hd = W("ANCHOR_HeadCenter")
    # Faint rim light on kid's silhouette so shoulder/head frame the shot cleanly
    ld = bpy.data.lights.new("LIGHT_OTSRim", "AREA")
    ld.energy = 8.0
    ld.size = 0.8
    ld.color = (0.35, 0.62, 1.0)
    lo = bpy.data.objects.new("LIGHT_OTSRim", ld)
    lo.location = (hd.x + 0.55, hd.y + 0.65, hd.z + 0.25)
    lo.rotation_euler = (hd - lo.location).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(lo)
    camera(sc, sid, n, (hd.x - 0.44, hd.y - 0.82, hd.z + 0.04), (hd.x - 0.44, hd.y - 0.82, hd.z + 0.04),
           (-0.08, 0.8, 0.96), (-0.08, 0.8, 0.96), (48, 48))
    finish(sc, sid, n)


def SHOT_17(sc, sid, n):
    load_swamp(fx=("FX_cool_flame_orb", "FX_fireflies_ambient"))
    sr = bpy.data.objects["SET_Root"]
    fx = bpy.data.objects["FX_Root"]
    place_orb_at_spawn()
    bpy.data.objects["FIREFLY_Root"].location = W("ANCHOR_FirefliesZone")
    sr["moon_intensity"] = 1.25
    key(fx, '["orb_intensity"]', [(1, 0.85), (n, 0.32)])
    key(fx, '["firefly_intensity"]', [(1, 0.4), (35, 1.0), (n, 1.0)])
    key(fx, '["firefly_phase"]', [(1, 0.0), (n, 5.2)], "LINEAR")
    camera(sc, sid, n, (0.35, -1.65, 0.55), (0.35, -1.65, 0.55), W("ANCHOR_OrbSpawn"), W("ANCHOR_FirefliesZone"), (40, 40))
    finish(sc, sid, n)


def SHOT_18(sc, sid, n):
    load_swamp(fx=("FX_fireflies_ambient",))
    sr = bpy.data.objects["SET_Root"]
    fx = bpy.data.objects["FX_Root"]
    bpy.data.objects["FIREFLY_Root"].location = W("ANCHOR_FirefliesZone")
    sr["moon_intensity"] = 1.85
    sr["mist_opacity"] = 0.40
    key(sr, '["wind_phase"]', [(1, 0.0), (n, 4.0)], "LINEAR")
    key(fx, '["firefly_phase"]', [(1, 2.0), (n, 8.5)], "LINEAR")
    camera(sc, sid, n, (-0.35, -5.5, 1.65), (-0.45, -7.2, 1.95), (0.0, 3.8, 1.45), (0.0, 3.8, 1.45), (28, 28))
    finish(sc, sid, n)


BUILDERS = {
    "SHOT_01": SHOT_01, "SHOT_02": SHOT_02, "SHOT_03": SHOT_03, "SHOT_04": SHOT_04,
    "SHOT_05": SHOT_05, "SHOT_06": SHOT_06, "SHOT_07": SHOT_07, "SHOT_08": SHOT_08,
    "SHOT_09": SHOT_09, "SHOT_10": SHOT_10, "SHOT_11": SHOT_11, "SHOT_12": SHOT_12,
    "SHOT_13": SHOT_13, "SHOT_14": SHOT_14, "SHOT_15": SHOT_15, "SHOT_16": SHOT_16,
    "SHOT_17": SHOT_17, "SHOT_18": SHOT_18,
}


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    targets = argv if argv else list(BUILDERS.keys())
    for sid in targets:
        s = SHOTS[sid]
        n_30 = s["end_frame"] - s["start_frame"] + 1
        sc = fresh()
        BUILDERS[sid](sc, sid, n_30)


if __name__ == "__main__":
    main()
