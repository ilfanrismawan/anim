"""Build 19 self-contained 60-fps Blender Eevee shot scenes -> scenes/shot_SHOT_XX.blend.
Appends assets non-destructively (source assets untouched), poses characters, keyframes actions
to exact VO-aligned 60-fps durations from shot_plan.json, and sets up tracked 9:16 cameras.
Zero 2D text/labels/subtitles baked in Blender.
Usage: blender -b --python-exit-code 1 -P scripts/build_shot_scenes.py -- [SHOT_01 SHOT_02 ...]
"""
import json
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
from mathutils import Matrix, Vector
import pc_common as C

ROOT = C.PROJECT
ASSETS = C.ASSETS
KID_BLEND = ROOT.parent / "ketindihan" / "assets" / "CHR_kid.blend"
SCENES = ROOT / "scenes"
SCENES.mkdir(parents=True, exist_ok=True)
PLAN = json.loads((ROOT / "shot_plan.json").read_text(encoding="utf-8"))
SHOTS = {s["id"]: s for s in PLAN["shots"]}
FPS = int(PLAN["fps"])
deg = math.radians


def fresh_scene(res=(1080, 1920), samples=32):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.fps = FPS
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.eevee.taa_render_samples = samples
    sc.view_settings.view_transform = "AgX"
    sc.render.image_settings.file_format = "PNG"
    return sc


def append_coll(blend_path, coll_name):
    with bpy.data.libraries.load(str(blend_path), link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c == coll_name]
    assert dst.collections, f"Collection {coll_name} not found in {blend_path}"
    c = dst.collections[0]
    bpy.context.scene.collection.children.link(c)
    return c


def set_world(blend_path, world_name):
    with bpy.data.libraries.load(str(blend_path), link=False) as (src, dst):
        dst.worlds = [w for w in src.worlds if w == world_name]
    if dst.worlds:
        bpy.context.scene.world = dst.worlds[0]


def add_neutral_studio_world(sc, bg_col=(0.14, 0.15, 0.18), key_energy=320.0):
    w = bpy.data.worlds.new("WORLD_Study")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (*bg_col, 1.0)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
    for nm, loc, rot, en, col in (
        ("LIGHT_StudyKey", (2.2, -2.5, 3.0), (deg(52), 0, deg(35)), key_energy, (1.0, 0.96, 0.92)),
        ("LIGHT_StudyFill", (-2.6, -1.8, 2.0), (deg(65), 0, deg(-55)), key_energy * 0.45, (0.78, 0.86, 1.0)),
    ):
        ld = bpy.data.lights.new(nm, type="AREA")
        ld.energy = en
        ld.size = 2.6
        ld.color = col
        lo = bpy.data.objects.new(nm, ld)
        sc.collection.objects.link(lo)
        lo.location = loc
        lo.rotation_euler = rot


def key(obj, prop_path, frames_vals, interp="BEZIER"):
    for f, v in frames_vals:
        if prop_path.startswith('["'):
            obj[prop_path[2:-2]] = v
        else:
            setattr(obj, prop_path, v)
        obj.keyframe_insert(prop_path, frame=f)
    if interp != "BEZIER" and obj.animation_data and obj.animation_data.action:
        act = obj.animation_data.action
        fcurves = []
        try:
            fcurves = list(act.fcurves)
        except AttributeError:
            for layer in act.layers:
                for strip in layer.strips:
                    for bag in strip.channelbags:
                        fcurves += list(bag.fcurves)
        for fc in fcurves:
            if fc.data_path == prop_path:
                for kp in fc.keyframe_points:
                    kp.interpolation = interp


def key_loc(obj, frames_locs):
    for f, loc in frames_locs:
        obj.location = Vector(loc)
        obj.keyframe_insert("location", frame=f)


def key_rot(obj, frames_rots_deg):
    obj.rotation_mode = "XYZ"
    for f, rot_deg in frames_rots_deg:
        obj.rotation_euler = tuple(deg(a) for a in rot_deg)
        obj.keyframe_insert("rotation_euler", frame=f)


def pose_kid_bone(rig, bone_name, rot_xyz_deg, frame=None):
    pb = rig.pose.bones[bone_name]
    pb.rotation_mode = "XYZ"
    pb.rotation_euler = tuple(deg(a) for a in rot_xyz_deg)
    if frame is not None:
        pb.keyframe_insert("rotation_euler", frame=frame)


def make_camera(sc, sid, n, loc_keys, tgt_keys, lens=35.0, clip=0.01):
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
    if isinstance(lens, (tuple, list)):
        cd.lens = lens[0]; cd.keyframe_insert("lens", frame=1)
        cd.lens = lens[1]; cd.keyframe_insert("lens", frame=n)
    else:
        cd.lens = lens
    key_loc(cam, loc_keys)
    key_loc(tgt, tgt_keys)
    return cam, tgt


def animate_hop_path(root_obj, n, points_xy, hop_height=0.38, hops=2, crouch_prop="hop_crouch"):
    """Keyframes clean parabolic hops between XY waypoints."""
    p0 = Vector(points_xy[0])
    p1 = Vector(points_xy[-1])
    total_frames = max(2, n - 1)
    seg = total_frames / hops
    for h in range(hops):
        f0 = 1 + round(h * seg)
        f_takeoff = 1 + round((h + 0.14) * seg)
        f_apex = 1 + round((h + 0.50) * seg)
        f_land = 1 + round((h + 0.86) * seg)
        f_settle = 1 + round((h + 1.0) * seg)
        xy0 = p0.lerp(p1, h / hops)
        xy1 = p0.lerp(p1, (h + 1) / hops)
        xym = xy0.lerp(xy1, 0.5)
        key_loc(root_obj, [
            (f0, (xy0.x, xy0.y, 0.0)),
            (f_takeoff, (xy0.x, xy0.y, 0.0)),
            (f_apex, (xym.x, xym.y, hop_height)),
            (f_land, (xy1.x, xy1.y, 0.0)),
            (f_settle, (xy1.x, xy1.y, 0.0)),
        ])
        if crouch_prop in root_obj.keys():
            key(root_obj, f'["{crouch_prop}"]', [
                (f0, 0.0), (f_takeoff, 0.85), (f_apex, 0.0), (f_land, 0.75), (f_settle, 0.0)
            ])


def build_shot(sid):
    s = SHOTS[sid]
    n = s["end_frame"] - s["start_frame"] + 1
    sc = fresh_scene()
    sc.frame_start = 1
    sc.frame_end = n

    if sid == "SHOT_01":
        append_coll(ASSETS / "SET_indonesia_village_night.blend", "SET_indonesia_village_night")
        set_world(ASSETS / "SET_indonesia_village_night.blend", "WORLD_VillageNight")
        append_coll(ASSETS / "ASSET_pocong_figures.blend", "CHR_pocong_silhouette")
        poc = bpy.data.objects["POC_Root"]
        animate_hop_path(poc, n, [(0.05, 6.2), (-0.05, 3.6)], hop_height=0.34, hops=2)
        make_camera(sc, sid, n, [(1, (-0.25, -2.6, 1.32)), (n, (-0.25, -2.6, 1.32))],
                    [(1, (0.0, 4.9, 0.95)), (n, (0.0, 4.9, 0.95))], lens=28)

    elif sid == "SHOT_02":
        append_coll(ASSETS / "SET_indonesia_village_night.blend", "SET_indonesia_village_night")
        set_world(ASSETS / "SET_indonesia_village_night.blend", "WORLD_VillageNight")
        append_coll(ASSETS / "ASSET_pocong_figures.blend", "CHR_pocong_silhouette")
        append_coll(KID_BLEND, "CHR_kid")
        kid = bpy.data.objects["KID_Root"]
        rig = bpy.data.objects["KID_Rig"]
        kid.location = (-1.05, -1.2, 0.0)
        kid.rotation_euler = (0, 0, deg(-165))  # face +Y toward pocong down the lane
        pose_kid_bone(rig, "head", (4, 0, -10), frame=1)
        kid["brow_worry"] = 0.55; kid["eye_look_x"] = 0.2
        poc = bpy.data.objects["POC_Root"]
        poc.location = (0.0, 3.3, 0.0)
        key(poc, '["sway"]', [(1, -0.3), (n // 2, 0.3), (n, -0.2)])
        make_camera(sc, sid, n, [(1, (-1.52, -2.05, 1.08)), (n, (-0.72, 0.25, 1.05))],
                    [(1, (-0.35, 2.2, 0.96)), (n, (0.0, 3.3, 0.98))], lens=35)

    elif sid == "SHOT_03":
        append_coll(ASSETS / "SET_indonesia_village_night.blend", "SET_indonesia_village_night")
        set_world(ASSETS / "SET_indonesia_village_night.blend", "WORLD_VillageNight")
        append_coll(KID_BLEND, "CHR_kid")
        kid = bpy.data.objects["KID_Root"]
        rig = bpy.data.objects["KID_Rig"]
        kid.location = (-1.05, -1.2, 0.0)
        kid.rotation_euler = (0, 0, deg(-15))  # faces roughly toward -Y/-X camera
        key(kid, '["mouth_open"]', [(1, 0.0), (round(n * 0.25), 0.92), (round(n * 0.65), 0.78), (n, 0.35)])
        key(kid, '["brow_worry"]', [(1, 0.1), (round(n * 0.25), 1.0), (n, 0.9)])
        kid["eyes_open"] = 1.0
        for f, ang in ((1, 5), (round(n * 0.3), -12), (n, -6)):
            pose_kid_bone(rig, "head", (ang, 0, 8), frame=f)
            pose_kid_bone(rig, "upperarm.L", (-45 if f > 1 else 0, 0, -25), frame=f)
            pose_kid_bone(rig, "upperarm.R", (-45 if f > 1 else 0, 0, 25), frame=f)
        # Rim/key boost for crisp comedic shock face at night (balanced night exposure)
        ld = bpy.data.lights.new("LIGHT_ShockKey", type="AREA")
        ld.energy = 16.0; ld.color = (0.65, 0.80, 1.0); ld.size = 0.9
        lo = bpy.data.objects.new("LIGHT_ShockKey", ld); sc.collection.objects.link(lo)
        lo.location = (-1.4, -2.0, 1.25); lo.rotation_euler = (deg(75), 0, deg(-25))
        make_camera(sc, sid, n,
                    [(1, (-1.18, -2.05, 0.74)), (round(n * 0.45), (-1.22, -2.00, 1.03)), (n, (-1.22, -2.00, 1.05))],
                    [(1, (-1.05, -1.2, 0.78)), (round(n * 0.45), (-1.05, -1.2, 1.01)), (n, (-1.05, -1.2, 1.02))],
                    lens=50)

    elif sid == "SHOT_04":
        append_coll(ASSETS / "SET_indonesia_village_night.blend", "SET_indonesia_village_night")
        set_world(ASSETS / "SET_indonesia_village_night.blend", "WORLD_VillageNight")
        append_coll(ASSETS / "ASSET_pocong_figures.blend", "CHR_pocong_silhouette")
        poc = bpy.data.objects["POC_Root"]
        poc.location = (0.0, 4.0, 0.0)
        key(poc, '["sway"]', [(1, -0.25), (n // 2, 0.25), (n, 0.0)])
        make_camera(sc, sid, n, [(1, (-0.78, 2.30, 0.34)), (n, (0.52, 2.32, 0.42))],
                    [(1, (0.0, 4.0, 0.98)), (n, (0.0, 4.0, 1.02))], lens=50)

    elif sid == "SHOT_05":
        append_coll(ASSETS / "SET_indonesia_village_night.blend", "SET_indonesia_village_night")
        set_world(ASSETS / "SET_indonesia_village_night.blend", "WORLD_VillageNight")
        append_coll(KID_BLEND, "CHR_kid")
        kid = bpy.data.objects["KID_Root"]
        rig = bpy.data.objects["KID_Rig"]
        kid.location = (-0.75, -1.2, 0.0)
        kid.rotation_euler = (0, 0, deg(-18))
        key(kid, '["eye_look_x"]', [(1, -0.6), (n // 2, 0.6), (n, 0.0)])
        key(kid, '["mouth_open"]', [(1, 0.15), (n // 2, 0.35), (n, 0.1)])
        kid["brow_worry"] = 0.35
        for f, tilt in ((1, -10), (round(n * 0.45), 14), (n, 6)):
            pose_kid_bone(rig, "head", (4, tilt, 12), frame=f)
            pose_kid_bone(rig, "upperarm.L", (-20, 0, -35), frame=f)
            pose_kid_bone(rig, "forearm.L", (-55, 0, 0), frame=f)
            pose_kid_bone(rig, "upperarm.R", (-20, 0, 35), frame=f)
            pose_kid_bone(rig, "forearm.R", (-55, 0, 0), frame=f)
        ld = bpy.data.lights.new("LIGHT_MaqoliFill", type="AREA")
        ld.energy = 15.0; ld.color = (0.72, 0.84, 1.0); ld.size = 1.0
        lo = bpy.data.objects.new("LIGHT_MaqoliFill", ld); sc.collection.objects.link(lo)
        lo.location = (-1.1, -2.3, 1.3); lo.rotation_euler = (deg(75), 0, deg(-15))
        make_camera(sc, sid, n, [(1, (-0.30, -2.25, 1.02)), (n, (-0.10, -2.65, 1.06))],
                    [(1, (-0.75, -1.2, 0.88)), (n, (-0.75, -1.2, 0.88))], lens=40)

    elif sid == "SHOT_06":
        add_neutral_studio_world(sc, (0.16, 0.17, 0.19), key_energy=340.0)
        append_coll(ASSETS / "ASSET_mannequin_cloth_rig.blend", "SET_clean_study_stage")
        append_coll(ASSETS / "ASSET_mannequin_cloth_rig.blend", "ASSET_mannequin_cloth_rig")
        mr = bpy.data.objects["MAN_Root"]
        key(mr, '["wrap_open"]', [(1, 1.0), (n, 1.0)])
        make_camera(sc, sid, n, [(1, (0.0, -0.35, 2.55)), (n, (0.0, -0.10, 1.85))],
                    [(1, (0.0, 0.05, 0.10)), (n, (0.0, 0.05, 0.10))], lens=35)

    elif sid == "SHOT_07":
        add_neutral_studio_world(sc, (0.15, 0.16, 0.18), key_energy=320.0)
        append_coll(ASSETS / "ASSET_mannequin_cloth_rig.blend", "SET_clean_study_stage")
        append_coll(ASSETS / "ASSET_mannequin_cloth_rig.blend", "ASSET_mannequin_cloth_rig")
        mr = bpy.data.objects["MAN_Root"]
        key(mr, '["wrap_open"]', [(1, 0.0), (n, 0.0)])
        key(mr, '["explode"]', [(1, 0.95), (round(n * 0.22), 0.85), (round(n * 0.80), 0.0), (n, 0.0)])
        make_camera(sc, sid, n, [(1, (1.45, -1.35, 1.15)), (n, (1.15, 0.15, 0.95))],
                    [(1, (0.0, 0.12, 0.25)), (n, (0.0, 0.18, 0.18))], lens=42)

    elif sid == "SHOT_08":
        add_neutral_studio_world(sc, (0.16, 0.17, 0.19), key_energy=320.0)
        append_coll(ASSETS / "ASSET_mannequin_cloth_rig.blend", "SET_clean_study_stage")
        append_coll(ASSETS / "ASSET_mannequin_cloth_rig.blend", "PROP_wooden_stretcher")
        append_coll(ASSETS / "ASSET_mannequin_cloth_rig.blend", "ASSET_mannequin_cloth_rig")
        mr = bpy.data.objects["MAN_Root"]
        sr = bpy.data.objects["STR_Root"]
        mr["wrap_open"] = 0.0; mr["explode"] = 0.0
        for obj, z0 in ((mr, 0.0), (sr, 0.0)):
            key_loc(obj, [(1, (0.0, -0.35, z0)), (round(n * 0.25), (0.0, -0.25, z0 + 0.20)), (n, (0.0, 0.55, z0 + 0.20))])
        make_camera(sc, sid, n, [(1, (2.10, -0.35, 0.52)), (n, (2.10, 0.55, 0.62))],
                    [(1, (0.0, -0.35, 0.22)), (n, (0.0, 0.55, 0.36))], lens=50)

    elif sid == "SHOT_09":
        add_neutral_studio_world(sc, (0.12, 0.11, 0.10), key_energy=280.0)
        append_coll(ASSETS / "ASSET_mannequin_cloth_rig.blend", "STG_EarthBed")
        append_coll(ASSETS / "ASSET_mannequin_cloth_rig.blend", "ASSET_mannequin_cloth_rig")
        mr = bpy.data.objects["MAN_Root"]
        mr["wrap_open"] = 0.0; mr["explode"] = 0.0
        key(mr, '["untie"]', [(1, 0.0), (round(n * 0.25), 0.05), (round(n * 0.85), 1.0), (n, 1.0)])
        make_camera(sc, sid, n, [(1, (0.0, -0.45, 1.12)), (n, (0.0, -0.45, 1.12))],
                    [(1, (0.0, 0.26, 0.16)), (n, (0.0, 0.26, 0.16))], lens=60)

    elif sid == "SHOT_10":
        append_coll(ASSETS / "SET_folklore_wedon_stage.blend", "SET_folklore_wedon_stage")
        set_world(ASSETS / "SET_folklore_wedon_stage.blend", "WORLD_FolkloreWedon")
        append_coll(ASSETS / "ASSET_pocong_figures.blend", "CHR_wedon_folklore")
        wed = bpy.data.objects["WED_Root"]
        wed.location = (0.15, 2.2, 0.0)
        key(wed, '["float_height"]', [(1, 0.22), (n // 2, 0.27), (n, 0.22)])
        make_camera(sc, sid, n, [(1, (2.1, -1.1, 1.35)), (n, (1.35, 0.25, 1.05))],
                    [(1, (0.15, 2.2, 0.95)), (n, (0.15, 2.2, 0.95))], lens=35)

    elif sid == "SHOT_11":
        append_coll(ASSETS / "SET_folklore_wedon_stage.blend", "SET_folklore_wedon_stage")
        set_world(ASSETS / "SET_folklore_wedon_stage.blend", "WORLD_FolkloreWedon")
        append_coll(ASSETS / "ASSET_pocong_figures.blend", "CHR_wedon_folklore")
        wed = bpy.data.objects["WED_Root"]
        wed["float_height"] = 0.24
        key(wed, '["glide_sway"]', [(1, 0.22), (n, 0.22)])
        key_loc(wed, [(1, (-0.55, 2.1, 0.0)), (n, (1.15, 2.35, 0.0))])
        make_camera(sc, sid, n, [(1, (-1.15, 0.35, 0.42)), (n, (0.55, 0.55, 0.42))],
                    [(1, (-0.55, 2.1, 0.36)), (n, (1.15, 2.35, 0.36))], lens=50)

    elif sid == "SHOT_12":
        add_neutral_studio_world(sc, (0.12, 0.13, 0.15), key_energy=300.0)
        append_coll(ASSETS / "ASSET_mannequin_cloth_rig.blend", "SET_clean_study_stage")
        append_coll(ASSETS / "ASSET_pocong_figures.blend", "CHR_wedon_folklore")
        append_coll(ASSETS / "ASSET_pocong_figures.blend", "CHR_actor_pocong")
        wed = bpy.data.objects["WED_Root"]
        act = bpy.data.objects["ACT_Root"]
        wed.location = (0.0, 0.48, 0.0)
        wed.rotation_euler = (0, 0, deg(-90))
        key(wed, '["float_height"]', [(1, 0.26), (n // 2, 0.30), (n, 0.26)])
        act.location = (0.0, -0.48, 0.0)
        act.rotation_euler = (0, 0, deg(-90))
        act["xray_alpha"] = 1.0
        key(act, '["hop_crouch"]', [(1, 0.0), (round(n * 0.45), 0.55), (round(n * 0.75), 0.0), (n, 0.25)])
        make_camera(sc, sid, n, [(1, (3.65, 0.0, 0.92)), (n, (3.65, 0.0, 0.92))],
                    [(1, (0.0, 0.0, 0.90)), (n, (0.0, 0.0, 0.90))], lens=50)

    elif sid == "SHOT_13":
        add_neutral_studio_world(sc, (0.06, 0.07, 0.09), key_energy=60.0)
        append_coll(ASSETS / "SET_film_studio_cinema.blend", "SET_film_studio_cinema")
        append_coll(ASSETS / "ASSET_pocong_figures.blend", "CHR_actor_pocong")
        act = bpy.data.objects["ACT_Root"]
        act.location = (0.0, 0.6, 0.0)
        act["xray_alpha"] = 1.0
        key(act, '["hop_crouch"]', [(1, 0.0), (n // 2, 0.2), (n, 0.0)])
        make_camera(sc, sid, n, [(1, (0.28, -0.95, 1.12)), (n, (2.85, -3.45, 2.30))],
                    [(1, (0.0, 0.6, 1.02)), (n, (0.0, -0.25, 0.88))], lens=28)

    elif sid == "SHOT_14":
        add_neutral_studio_world(sc, (0.08, 0.09, 0.11), key_energy=90.0)
        append_coll(ASSETS / "SET_film_studio_cinema.blend", "SET_film_studio_cinema")
        append_coll(ASSETS / "ASSET_pocong_figures.blend", "CHR_actor_pocong")
        act = bpy.data.objects["ACT_Root"]
        act.location = (0.0, 0.6, 0.0)
        key(act, '["xray_alpha"]', [(1, 1.0), (round(n * 0.25), 0.20), (n, 0.20)])
        key(act, '["step_try"]', [(1, 0.0), (round(n * 0.45), 0.90), (round(n * 0.68), 0.15), (round(n * 0.88), 0.90), (n, 0.3)])
        make_camera(sc, sid, n, [(1, (0.85, -0.25, 0.35)), (n, (0.48, -0.68, 0.28))],
                    [(1, (0.0, 0.6, 0.22)), (n, (0.0, 0.6, 0.20))], lens=65)

    elif sid == "SHOT_15":
        add_neutral_studio_world(sc, (0.07, 0.08, 0.10), key_energy=70.0)
        append_coll(ASSETS / "SET_film_studio_cinema.blend", "SET_film_studio_cinema")
        append_coll(ASSETS / "ASSET_pocong_figures.blend", "CHR_actor_pocong")
        act = bpy.data.objects["ACT_Root"]
        act["xray_alpha"] = 1.0
        # First 30%: tries stepping & fails; remaining 70%: 3 distinct hops across studio floor
        f_step_end = round(n * 0.28)
        key(act, '["step_try"]', [(1, 0.0), (round(n * 0.12), 0.85), (f_step_end, 0.0)])
        key_loc(act, [(1, (-0.35, 0.6, 0.0)), (f_step_end, (-0.35, 0.6, 0.0))])
        hop_f0 = f_step_end
        hop_span = max(3, n - hop_f0) / 3.0
        for h in range(3):
            a = hop_f0 + round(h * hop_span)
            tk = hop_f0 + round((h + 0.14) * hop_span)
            ap = hop_f0 + round((h + 0.50) * hop_span)
            ld = hop_f0 + round((h + 0.86) * hop_span)
            st = hop_f0 + round((h + 1.0) * hop_span)
            x0 = -0.35 + 0.48 * h
            x1 = -0.35 + 0.48 * (h + 1)
            xm = 0.5 * (x0 + x1)
            key_loc(act, [(a, (x0, 0.6, 0)), (tk, (x0, 0.6, 0)), (ap, (xm, 0.6, 0.34)), (ld, (x1, 0.6, 0)), (st, (x1, 0.6, 0))])
            key(act, '["hop_crouch"]', [(a, 0.0), (tk, 0.85), (ap, 0.0), (ld, 0.75), (st, 0.0)])
        make_camera(sc, sid, n, [(1, (-0.35, -1.95, 0.88)), (n, (1.05, -1.95, 0.88))],
                    [(1, (-0.35, 0.6, 0.88)), (n, (1.05, 0.6, 0.88))], lens=40)

    elif sid == "SHOT_16":
        add_neutral_studio_world(sc, (0.04, 0.045, 0.06), key_energy=40.0)
        append_coll(ASSETS / "SET_film_studio_cinema.blend", "SET_film_studio_cinema")
        append_coll(ASSETS / "SET_film_studio_cinema.blend", "SET_cinema_theater")
        append_coll(ASSETS / "ASSET_pocong_figures.blend", "CHR_actor_pocong")
        act = bpy.data.objects["ACT_Root"]
        act.location = (0.0, 0.6, 0.0)
        the = bpy.data.objects["THE_Root"]
        key(the, '["hop_phase"]', [(1, 0.0), (round(n * 0.5), 0.5), (n, 1.0)])
        # Portal push-through: start cleanly above/in front of camera lens barrel (no matte box clipping), push into theater screen
        mid = round(n * 0.52)
        cam, tgt = make_camera(
            sc, sid, n,
            [(1, (0.0, -2.05, 1.56)), (mid, (0.0, -1.45, 1.22)), (mid + 1, (0.0, 23.2, 1.95)), (n, (0.0, 25.6, 2.24))],
            [(1, (0.0, 0.6, 1.05)), (mid, (0.0, 0.6, 1.12)), (mid + 1, (0.0, 28.6, 2.25)), (n, (0.0, 28.6, 2.25))],
            lens=35,
        )
        # Step interpolation at the portal cut frame mid -> mid+1
        for obj in (cam, tgt):
            if obj.animation_data and obj.animation_data.action:
                act_o = obj.animation_data.action
                try:
                    fcurves = list(act_o.fcurves)
                except AttributeError:
                    fcurves = [fc for l in act_o.layers for st in l.strips for b in st.channelbags for fc in b.fcurves]
                for fc in fcurves:
                    for kp in fc.keyframe_points:
                        if round(kp.co.x) == mid:
                            kp.interpolation = "CONSTANT"

    elif sid == "SHOT_17":
        add_neutral_studio_world(sc, (0.03, 0.035, 0.05), key_energy=15.0)
        append_coll(ASSETS / "SET_film_studio_cinema.blend", "SET_cinema_theater")
        append_coll(KID_BLEND, "CHR_kid")
        the = bpy.data.objects["THE_Root"]
        key(the, '["hop_phase"]', [(1, 0.0), (round(n * 0.35), 1.0), (round(n * 0.70), 0.0), (n, 1.0)])
        kid = bpy.data.objects["KID_Root"]
        rig = bpy.data.objects["KID_Rig"]
        # Seat kid in middle theater row at (0, 22.3, 0.14) facing +Y screen
        kid.location = (0.0, 22.32, 0.14)
        kid.rotation_euler = (0, 0, deg(180))
        for s_side in ("L", "R"):
            pose_kid_bone(rig, f"thigh.{s_side}", (-85, 0, 0), frame=1)
            pose_kid_bone(rig, f"shin.{s_side}", (85, 0, 0), frame=1)
        make_camera(sc, sid, n, [(1, (-0.58, 21.35, 1.16)), (n, (0.72, 21.45, 1.20))],
                    [(1, (-0.05, 28.6, 1.95)), (n, (0.15, 28.6, 1.95))], lens=38)

    elif sid == "SHOT_18":
        add_neutral_studio_world(sc, (0.08, 0.08, 0.09), key_energy=35.0)
        append_coll(ASSETS / "SET_film_studio_cinema.blend", "SET_film_studio_cinema")
        append_coll(ASSETS / "ASSET_mannequin_cloth_rig.blend", "PROP_FoldedStool")
        stu = bpy.data.objects["STU_Root"]
        key(stu, '["spot_power"]', [(1, 1.0), (round(n * 0.45), 0.15), (n, 0.0)])
        key(stu, '["room_warm"]', [(1, 0.0), (round(n * 0.55), 0.85), (n, 1.0)])
        make_camera(sc, sid, n, [(1, (0.72, -0.92, 0.80)), (n, (0.72, -0.92, 0.80))],
                    [(1, (0.0, 0.0, 0.50)), (n, (0.0, 0.0, 0.50))], lens=50)

    elif sid == "SHOT_19":
        append_coll(ASSETS / "SET_indonesia_village_night.blend", "SET_indonesia_village_night")
        set_world(ASSETS / "SET_indonesia_village_night.blend", "WORLD_VillageNight")
        append_coll(KID_BLEND, "CHR_kid")
        vil = bpy.data.objects["VIL_Root"]
        vil["peaceful_bright"] = 1.0
        vil["porch_warmth"] = 1.5
        kid = bpy.data.objects["KID_Root"]
        rig = bpy.data.objects["KID_Rig"]
        kid.location = (0.28, 0.90, 0.0)
        kid.rotation_euler = (0, 0, deg(-155))
        pose_kid_bone(rig, "head", (-6, 0, 12), frame=1)
        kid["brow_worry"] = 0.0
        make_camera(sc, sid, n, [(1, (-0.18, -1.85, 1.24)), (n, (-0.38, -3.55, 1.38))],
                    [(1, (0.10, 4.2, 0.96)), (n, (0.10, 4.2, 0.96))], lens=28)

    out_path = SCENES / f"shot_{sid}.blend"
    C.save(out_path)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    targets = argv if argv else [s["id"] for s in PLAN["shots"]]
    for sid in targets:
        build_shot(sid)


if __name__ == "__main__":
    main()
