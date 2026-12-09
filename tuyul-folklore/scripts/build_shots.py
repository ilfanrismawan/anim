"""Build per-shot Blender 5.2.3 Eevee scenes (scenes/shots/SHOT_01.blend .. SHOT_18.blend).
All shots run at 60 fps, 1080x1920, BLENDER_EEVEE, AgX, NO baked 2D overlays.
Source workspace assets are NEVER modified; collections are appended/linked cleanly.
Usage: blender -b -y --factory-startup --python build_shots.py -- [SHOT_01 ...]
"""
import json
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
import tf_common as C

deg = math.radians
PROJ = C.PROJECT
OUT = PROJ / "scenes" / "shots"
PLAN = json.loads((PROJ / "shot_plan.json").read_text(encoding="utf-8"))
SHOTS = {s["id"]: s for s in PLAN["shots"]}
WORKSPACE = PROJ.parent


def asset_path(rel_from_proj):
    return str((PROJ / rel_from_proj).resolve())


def append_collection(blend_path, coll_name, target_coll):
    with bpy.data.libraries.load(str(blend_path), link=False) as (src, dst):
        assert coll_name in src.collections, f"{blend_path}: missing {coll_name} in {src.collections}"
        dst.collections = [coll_name]
    c = dst.collections[0]
    target_coll.children.link(c)
    return c


def link_collection_instance(blend_path, coll_name, inst_name, target_coll, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    with bpy.data.libraries.load(str(blend_path), link=True, relative=True) as (src, dst):
        assert coll_name in src.collections, f"{blend_path}: missing {coll_name}"
        dst.collections = [coll_name]
    e = bpy.data.objects.new(inst_name, None)
    e.instance_type = "COLLECTION"
    e.instance_collection = dst.collections[0]
    e.location, e.rotation_euler = loc, rot
    e.scale = (scale, scale, scale)
    target_coll.objects.link(e)
    return e


def init_shot(shot_id):
    C.reset(fps=60, width=1080, height=1920)
    sc = bpy.context.scene
    sc.name = shot_id
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{shot_id}.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(path))
    s = SHOTS[shot_id]
    n = s["end_frame"] - s["start_frame"] + 1
    sc.frame_start = 1
    sc.frame_end = n
    sc.render.fps = 60
    sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = 32
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Base Contrast"
    sc.render.film_transparent = False
    sc.render.use_stamp = False
    sc.render.image_settings.file_format = "PNG"
    sc["shot_id"] = shot_id
    sc["narration"] = s["narration"]
    sc["master_frames"] = f'{s["start_frame"]}-{s["end_frame"]}'
    return sc, path, n, C.collection("SHOT_Actors"), C.collection("SHOT_Lights_Cam")


def set_world(sc, color=(0.015, 0.022, 0.042), strength=0.8):
    w = bpy.data.worlds.new(f"W_{sc.name}")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (*color, 1.0)
    bg.inputs["Strength"].default_value = strength
    return w


def add_sun(coll, name, loc, rot_deg, energy=3.0, color=(1.0, 0.96, 0.88)):
    ld = bpy.data.lights.new(name, "SUN")
    ld.energy = energy
    ld.color = color
    ld.angle = deg(1.2)
    o = bpy.data.objects.new(name, ld)
    o.location = loc
    o.rotation_euler = tuple(deg(v) for v in rot_deg)
    coll.objects.link(o)
    return o


def add_area(coll, name, loc, target, energy=35.0, size=1.0, color=(1.0, 0.94, 0.85)):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = energy
    ld.size = size
    ld.color = color
    o = bpy.data.objects.new(name, ld)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    coll.objects.link(o)
    return o


def make_cam(sc, coll, name, lens=35.0, loc=(0, -2, 1), target=(0, 0, 0.5), ortho_scale=None):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_fit = "HORIZONTAL"
    cd.clip_start = 0.01
    cd.clip_end = 150.0
    if ortho_scale is not None:
        cd.type = "ORTHO"
        cd.ortho_scale = ortho_scale
    cam = bpy.data.objects.new(name, cd)
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    coll.objects.link(cam)
    sc.camera = cam
    return cam, cd


def key_cam_track(cam, frames_locs_targets):
    """Keyframe camera location & quaternion orientation to look cleanly at target."""
    cam.rotation_mode = "QUATERNION"
    for f, loc, tgt in frames_locs_targets:
        cam.location = loc
        cam.rotation_quaternion = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y")
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_quaternion", frame=f)


def key_prop(obj, prop_name, pairs):
    for f, val in pairs:
        obj[prop_name] = val
        obj.keyframe_insert(data_path=f'["{prop_name}"]', frame=f)


def isolate_cashbox_collection_object(names_to_hide):
    for n in names_to_hide:
        if n in bpy.data.objects:
            o = bpy.data.objects[n]
            o.hide_render = True
            o.hide_viewport = True


def hide_prop_group(prefixes):
    for o in list(bpy.data.objects):
        if any(o.name.startswith(p) for p in prefixes):
            o.hide_render = True
            o.hide_viewport = True


def finish_shot(sc, path):
    sc.frame_set(1)
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True)
    print(f"BUILT {sc.name} -> {path} ({sc.frame_end} frames @ {sc.render.fps} fps)")


# --------------------------------------------------------------------------- per-shot builders
def build_SHOT_01():
    sc, path, n, act, lc = init_shot("SHOT_01")
    set_world(sc, (0.012, 0.018, 0.036), 0.7)
    append_collection(asset_path("assets/SET_room_and_money_adapter.blend"), "SET_room_and_money_adapter", act)
    append_collection(asset_path("assets/ASSET_coins_and_cashbox.blend"), "PROP_Cashbox_Modern", act)
    rr = bpy.data.objects["ROOM_Root"]
    rr["time_of_day"] = 0.05
    # Warm lamp flickers noticeably across the 4.4s shot
    key_prop(rr, "lamp_warmth", [
        (1, 1.65), (int(n * 0.22), 0.45), (int(n * 0.42), 1.85),
        (int(n * 0.68), 0.50), (n, 1.55),
    ])

    # Cashbox lid creaks smoothly open across the whole shot
    cb = bpy.data.objects["CASHBOX_Root"]
    cb.location = (0.06, -0.02, 0.56)
    key_prop(cb, "lid_open", [
        (1, 0.05), (int(n * 0.25), 0.25), (int(n * 0.65), 0.82), (n, 0.88),
    ])

    # Subtle rustle on the 100k rupiah bill beside the cashbox
    bill = bpy.data.objects["PROP_FloatingBill_100k"]
    for f, loc, rot_z in [
        (1, (-0.08, -0.04, 0.578), deg(8)),
        (int(n * 0.40), (-0.08, -0.04, 0.578), deg(8)),
        (int(n * 0.62), (-0.08, -0.04, 0.608), deg(18)),
        (int(n * 0.85), (-0.08, -0.04, 0.580), deg(10)),
        (n, (-0.08, -0.04, 0.580), deg(10)),
    ]:
        bill.location = loc
        bill.rotation_euler = (0, deg(-4), rot_z)
        bill.keyframe_insert("location", frame=f)
        bill.keyframe_insert("rotation_euler", frame=f)

    # Door leaf & knob visibly rattle/shudder when narration says "padahal kamar sudah dikunci"
    door = bpy.data.objects["ROOM_LockedDoor"]
    knob = bpy.data.objects["ROOM_DoorKnob"]
    lockp = bpy.data.objects["ROOM_DoorLockPlate"]
    knob_base_y = knob.location.y
    knob_base_z = knob.location.z
    for f, rz, dy, dz in [
        (1, deg(90), 0.0, 0.0), (int(n * 0.48), deg(90), 0.0, 0.0),
        (int(n * 0.56), deg(91.6), 0.010, 0.008), (int(n * 0.62), deg(88.6), -0.010, -0.006),
        (int(n * 0.68), deg(91.4), 0.009, 0.007), (int(n * 0.74), deg(88.8), -0.008, -0.005),
        (int(n * 0.82), deg(90), 0.0, 0.0), (n, deg(90), 0.0, 0.0),
    ]:
        door.rotation_euler = (0, 0, rz)
        door.keyframe_insert("rotation_euler", frame=f)
        knob.location = (knob.location.x, knob_base_y + dy, knob_base_z + dz)
        knob.keyframe_insert("location", frame=f)
        lockp.rotation_euler = (dy * 14.0, 0, rz)
        lockp.keyframe_insert("rotation_euler", frame=f)

    # Sweeping moonlight/curtain shadow across back wall & bookshelf
    moon = add_area(lc, "KeyMoon", (-1.1, -1.2, 1.85), (0.3, 0.5, 0.8), energy=26.0, size=0.85, color=(0.55, 0.72, 1.0))
    moon.location = (-1.45, -1.25, 1.88)
    moon.keyframe_insert("location", frame=1)
    moon.location = (-0.45, -1.05, 1.68)
    moon.keyframe_insert("location", frame=n)

    add_area(lc, "DoorAccent", (0.4, -0.6, 1.5), (1.35, -0.25, 1.02), energy=24.0, size=0.9, color=(0.65, 0.78, 1.0))
    # Clear slow push-in keeping chair leg out and doorknob + cashbox cleanly framed
    cam, _ = make_cam(sc, lc, "CAM_01_room_wide", lens=25.0)
    key_cam_track(cam, [
        (1, (-0.20, -1.26, 0.96), (0.48, 0.08, 0.82)),
        (n, (-0.08, -0.96, 0.84), (0.32, 0.06, 0.72)),
    ])
    finish_shot(sc, path)


def build_SHOT_02():
    sc, path, n, act, lc = init_shot("SHOT_02")
    set_world(sc, (0.010, 0.015, 0.032), 0.65)
    append_collection(asset_path("assets/SET_room_and_money_adapter.blend"), "SET_room_and_money_adapter", act)
    append_collection(asset_path("assets/ASSET_coins_and_cashbox.blend"), "PROP_Cashbox_Modern", act)
    rr = bpy.data.objects["ROOM_Root"]
    rr["time_of_day"] = 0.04
    rr["lamp_warmth"] = 1.15
    cb = bpy.data.objects["CASHBOX_Root"]
    cb.location = (0.06, -0.02, 0.56)
    cb["lid_open"] = 0.82

    bill = bpy.data.objects["PROP_FloatingBill_100k"]
    pts = [
        (1, (0.08, -0.02, 0.60), (0, 0, deg(10))),
        (int(n * 0.35), (-0.08, -0.20, 0.72), (deg(18), deg(-15), deg(45))),
        (int(n * 0.72), (-0.30, -0.35, 0.44), (deg(32), deg(-25), deg(95))),
        (n, (-0.42, -0.22, 0.14), (deg(15), deg(-10), deg(130))),
    ]
    for f, loc, rot in pts:
        bill.location = loc
        bill.rotation_euler = rot
        bill.keyframe_insert("location", frame=f)
        bill.keyframe_insert("rotation_euler", frame=f)

    add_area(lc, "CornerBlueRim", (-0.8, -0.8, 1.2), (-0.3, -0.2, 0.3), energy=18.0, size=0.9, color=(0.45, 0.68, 1.0))
    cam, _ = make_cam(sc, lc, "CAM_02_bill_drift", lens=35.0)
    key_cam_track(cam, [
        (1, (0.58, -0.92, 0.88), (0.05, -0.04, 0.62)),
        (n, (0.24, -0.85, 0.64), (-0.32, -0.22, 0.30)),
    ])
    finish_shot(sc, path)


def build_SHOT_03():
    sc, path, n, act, lc = init_shot("SHOT_03")
    set_world(sc, (0.012, 0.018, 0.036), 0.7)
    append_collection(asset_path("assets/SET_room_and_money_adapter.blend"), "SET_room_and_money_adapter", act)
    append_collection(WORKSPACE / "ketindihan" / "assets" / "CHR_kid.blend", "CHR_kid", act)
    rr = bpy.data.objects["ROOM_Root"]
    rr["time_of_day"] = 0.05
    rr["lamp_warmth"] = 1.2

    kid = bpy.data.objects["KID_Root"]
    kid.location = (-0.32, 0.62, 0.0)
    kid.rotation_euler = (0, 0, deg(-12))
    key_prop(kid, "mouth_open", [(1, 0.15), (int(n * 0.25), 1.0), (n, 0.95)])
    key_prop(kid, "eyes_open", [(1, 1.0), (int(n * 0.2), 1.4), (n, 1.4)])
    key_prop(kid, "brow_worry", [(1, 0.2), (int(n * 0.25), 1.0), (n, 1.0)])
    kid["eye_look_x"] = 0.35
    kid["eye_look_y"] = -0.35

    add_area(lc, "FaceKey", (-0.55, -0.35, 1.25), (-0.32, 0.62, 0.98), energy=22.0, size=0.6, color=(1.0, 0.85, 0.68))
    add_area(lc, "FaceRimBlue", (0.35, 0.95, 1.35), (-0.32, 0.62, 1.0), energy=18.0, size=0.8, color=(0.45, 0.72, 1.0))
    cam, _ = make_cam(sc, lc, "CAM_03_reaction_syududu", lens=50.0)
    key_cam_track(cam, [
        (1, (-0.28, -0.18, 0.78), (-0.32, 0.62, 0.82)),
        (int(n * 0.35), (-0.28, -0.14, 0.96), (-0.32, 0.62, 0.98)),
        (n, (-0.28, -0.14, 0.97), (-0.32, 0.62, 0.99)),
    ])
    finish_shot(sc, path)


def build_SHOT_04():
    sc, path, n, act, lc = init_shot("SHOT_04")
    set_world(sc, (0.010, 0.015, 0.030), 0.65)
    append_collection(asset_path("assets/SET_room_and_money_adapter.blend"), "SET_room_and_money_adapter", act)
    append_collection(asset_path("assets/CHR_tuyul_silhouette.blend"), "CHR_tuyul_silhouette", act)
    rr = bpy.data.objects["ROOM_Root"]
    rr["time_of_day"] = 0.03
    rr["lamp_warmth"] = 0.85

    ty = bpy.data.objects["TUYUL_Root"]
    ty["smoke_mode"] = 0.0
    ty["coin_carry"] = 1.0
    ty.location = (-0.05, -0.48, 0.0)
    ty.rotation_euler = (0, 0, deg(25))
    ty.keyframe_insert("location", frame=1)
    ty.location = (0.32, -0.62, 0.0)
    ty.keyframe_insert("location", frame=n)
    key_prop(ty, "walk_phase", [(1, 0.0), (n, 18.0)])
    key_prop(ty, "head_tilt", [(1, -0.18), (int(n * 0.5), 0.22), (n, -0.10)])

    add_area(lc, "TuyulRim", (0.35, -1.2, 0.9), (0.15, -0.55, 0.35), energy=26.0, size=0.8, color=(0.45, 0.78, 1.0))
    add_area(lc, "FloorBounce", (-0.3, -0.2, 0.4), (0.15, -0.55, 0.25), energy=12.0, size=0.6, color=(0.95, 0.80, 0.50))
    cam, _ = make_cam(sc, lc, "CAM_04_tuyul_follow", lens=40.0)
    key_cam_track(cam, [
        (1, (0.25, -1.28, 0.24), (-0.05, -0.48, 0.32)),
        (n, (0.62, -1.38, 0.26), (0.32, -0.62, 0.32)),
    ])
    finish_shot(sc, path)


def build_SHOT_05():
    sc, path, n, act, lc = init_shot("SHOT_05")
    set_world(sc, (0.015, 0.020, 0.035), 0.7)
    append_collection(asset_path("assets/ASSET_coins_and_cashbox.blend"), "PROP_Coin_1929", act)
    append_collection(asset_path("assets/SET_java_1929_diorama.blend"), "SET_java_1929_diorama", act)

    coin = bpy.data.objects["COIN1929_Root"]
    coin.location = (0.0, 0.0, 0.14)
    coin.rotation_euler = (deg(-90), 0, 0)
    coin.keyframe_insert("location", frame=1)
    coin.keyframe_insert("rotation_euler", frame=1)
    coin.location = (0.0, 0.0, 0.10)
    coin.rotation_euler = (deg(-90), 0, deg(360))
    coin.keyframe_insert("location", frame=int(n * 0.55))
    coin.keyframe_insert("rotation_euler", frame=int(n * 0.55))
    coin.location = (0.0, 0.0, 0.082)
    coin.rotation_euler = (deg(-90), 0, deg(360))
    coin.keyframe_insert("location", frame=n)
    coin.keyframe_insert("rotation_euler", frame=n)

    dio = bpy.data.objects["DIORAMA_Root"]
    dio.location = (0.0, 0.0, -0.02)
    # Hide diorama until coin match-cut lands at frame ~0.48*n
    dio.scale = (0.001, 0.001, 0.001)
    dio.keyframe_insert("scale", frame=1)
    dio.scale = (0.001, 0.001, 0.001)
    dio.keyframe_insert("scale", frame=int(n * 0.45))
    dio.scale = (1.0, 1.0, 1.0)
    dio.keyframe_insert("scale", frame=int(n * 0.55))

    add_sun(lc, "Sun1929", (2, -2, 4), (48, 0, -25), energy=3.5, color=(1.0, 0.92, 0.78))
    add_area(lc, "CoinRim", (0.2, -0.3, 0.5), (0, 0, 0.1), energy=8.0, size=0.4, color=(0.8, 0.9, 1.0))
    cam, _ = make_cam(sc, lc, "CAM_05_coin_portal", lens=50.0)
    key_cam_track(cam, [
        (1, (0.0, -0.02, 0.36), (0.0, 0.0, 0.14)),
        (int(n * 0.55), (0.0, -0.05, 0.44), (0.0, 0.0, 0.08)),
        (n, (0.0, -0.15, 0.78), (0.0, 0.0, 0.08)),
    ])
    finish_shot(sc, path)


def build_SHOT_06():
    sc, path, n, act, lc = init_shot("SHOT_06")
    set_world(sc, (0.03, 0.035, 0.055), 0.9)
    append_collection(WORKSPACE / "ketindihan" / "assets" / "CHR_kid.blend", "CHR_kid", act)
    append_collection(asset_path("assets/ASSET_coins_and_cashbox.blend"), "PROP_Coin_1929", act)
    append_collection(asset_path("assets/SET_java_1929_diorama.blend"), "SET_java_1929_diorama", act)

    dio = bpy.data.objects["DIORAMA_Root"]
    dio.location = (0.0, -0.32, 0.54)
    dio.scale = (0.42, 0.42, 0.42)
    coin = bpy.data.objects["COIN1929_Root"]
    coin.location = (0.04, -0.46, 0.61)
    coin.rotation_euler = (deg(-72), 0, deg(15))
    coin.scale = (1.15, 1.15, 1.15)

    kid = bpy.data.objects["KID_Root"]
    kid.location = (0.0, 0.16, 0.0)
    key_prop(kid, "mouth_open", [(1, 0.2), (int(n * 0.2), 0.7), (n, 0.65)])
    key_prop(kid, "eyes_open", [(1, 1.1), (int(n * 0.25), 1.35), (n, 1.35)])
    key_prop(kid, "brow_worry", [(1, 0.4), (int(n * 0.3), 0.9), (n, 0.85)])
    kid["eye_look_y"] = -0.85

    add_area(lc, "CoinBounce", (0.0, -0.45, 0.72), (0.0, 0.16, 0.92), energy=26.0, size=0.7, color=(0.85, 0.92, 1.0))
    add_sun(lc, "SunWarm", (2, -2, 4), (55, 0, -25), energy=2.5, color=(1.0, 0.92, 0.78))
    cam, _ = make_cam(sc, lc, "CAM_06_reaction_maqoli", lens=45.0)
    key_cam_track(cam, [
        (1, (0.34, -0.78, 0.86), (0.0, -0.05, 0.80)),
        (n, (0.48, -1.02, 0.90), (0.0, -0.08, 0.76)),
    ])
    finish_shot(sc, path)


def build_SHOT_07():
    sc, path, n, act, lc = init_shot("SHOT_07")
    set_world(sc, (0.18, 0.28, 0.42), 1.1)
    append_collection(asset_path("assets/SET_java_1929_diorama.blend"), "SET_java_1929_diorama", act)
    dio = bpy.data.objects["DIORAMA_Root"]
    dio["crisis_mood"] = 0.0
    dio["coin_stream"] = 1.0
    key_prop(dio, "gear_spin", [(1, 0.0), (n, 14.0)])

    add_sun(lc, "MorningSun", (2.5, -2.5, 4.0), (48, 0, -35), energy=4.5, color=(1.0, 0.93, 0.76))
    cam, _ = make_cam(sc, lc, "CAM_07_village_crane", lens=32.0)
    key_cam_track(cam, [
        (1, (-0.75, -1.05, 0.55), (-0.25, 0.0, 0.12)),
        (n, (0.25, -1.45, 0.92), (0.08, 0.02, 0.14)),
    ])
    finish_shot(sc, path)


def build_SHOT_08():
    sc, path, n, act, lc = init_shot("SHOT_08")
    set_world(sc, (0.04, 0.06, 0.11), 0.75)
    append_collection(asset_path("assets/SET_java_1929_diorama.blend"), "SET_java_1929_diorama", act)
    dio = bpy.data.objects["DIORAMA_Root"]
    dio["coin_stream"] = 0.7
    # Bullet-time freeze: gears spin then grind to a dead stop at frame 85
    key_prop(dio, "gear_spin", [(1, 0.0), (int(n * 0.33), 5.2), (n, 5.2)])
    key_prop(dio, "crisis_mood", [(1, 0.1), (int(n * 0.4), 1.0), (n, 1.0)])

    sun = add_sun(lc, "CrisisSun", (2, -2, 3), (50, 0, -30), energy=3.8, color=(0.95, 0.90, 0.80))
    sun.data.keyframe_insert("energy", frame=1)
    sun.data.keyframe_insert("color", frame=1)
    sun.data.energy = 1.8
    sun.data.color = (0.48, 0.64, 0.92)
    sun.data.keyframe_insert("energy", frame=int(n * 0.4))
    sun.data.keyframe_insert("color", frame=int(n * 0.4))

    add_area(lc, "GearHighlight", (0.25, -0.35, 0.35), (0.42, 0.04, 0.16), energy=8.0, size=0.35, color=(0.7, 0.85, 1.0))
    cam, _ = make_cam(sc, lc, "CAM_08_mill_freeze", lens=35.0)
    # 25 deg small-orbit around frozen sugar mill gears & sugar sacks
    r = 0.62
    pts = []
    for k, frac in ((1, 0.0), (int(n * 0.5), 0.5), (n, 1.0)):
        ang = deg(-55 + 28 * frac)
        loc = (0.40 + math.sin(ang) * r, 0.04 - math.cos(ang) * r, 0.34)
        pts.append((k, loc, (0.40, 0.04, 0.16)))
    key_cam_track(cam, pts)
    finish_shot(sc, path)


def build_SHOT_09():
    sc, path, n, act, lc = init_shot("SHOT_09")
    set_world(sc, (0.025, 0.035, 0.06), 0.7)
    append_collection(asset_path("assets/SET_java_1929_diorama.blend"), "SET_java_1929_diorama", act)
    dio = bpy.data.objects["DIORAMA_Root"]
    dio["crisis_mood"] = 1.0
    dio["gear_spin"] = 0.0
    key_prop(dio, "coin_stream", [(1, 1.0), (n, 0.35)])

    # Animate stream coins sliding out toward east dock (+X)
    for i in range(14):
        name = f"STREAM_Coin_{i:02d}"
        if name in bpy.data.objects:
            c = bpy.data.objects[name]
            x0 = c.location.x
            c.keyframe_insert("location", frame=1)
            c.location.x = x0 + 0.55
            c.keyframe_insert("location", frame=n)

    add_sun(lc, "DimSun", (1, -2, 3), (60, 0, -20), energy=1.9, color=(0.55, 0.72, 0.96))
    cam, _ = make_cam(sc, lc, "CAM_09_coin_drain", lens=40.0)
    key_cam_track(cam, [
        (1, (-0.05, -0.58, 0.62), (0.02, -0.04, 0.09)),
        (n, (0.68, -0.56, 0.56), (0.62, -0.04, 0.09)),
    ])
    finish_shot(sc, path)


def build_SHOT_10():
    sc, path, n, act, lc = init_shot("SHOT_10")
    set_world(sc, (0.035, 0.045, 0.075), 0.75)
    append_collection(asset_path("assets/ASSET_coins_and_cashbox.blend"), "PROP_VillageScale", act)
    append_collection(asset_path("assets/SET_java_1929_diorama.blend"), "SET_java_1929_diorama", act)

    dio = bpy.data.objects["DIORAMA_Root"]
    dio.location = (0.0, 0.45, -0.06)
    sc_root = bpy.data.objects["SCALE_Root"]
    sc_root.location = (0.0, 0.0, 0.0)
    key_prop(sc_root, "tilt_angle", [
        (1, 0.08), (int(n * 0.35), -0.36), (int(n * 0.58), -0.26),
        (int(n * 0.78), -0.34), (n, -0.31),
    ])

    add_sun(lc, "SideKey", (-1.5, -2.0, 2.5), (52, 0, 25), energy=2.8, color=(0.95, 0.88, 0.74))
    add_area(lc, "CoinRim", (0.5, -0.4, 0.45), (0.2, 0.0, 0.25), energy=8.0, size=0.4, color=(0.6, 0.8, 1.0))
    make_cam(sc, lc, "CAM_10_scale_profile", lens=50.0, loc=(0.0, -1.05, 0.28), target=(0.0, 0.0, 0.23))
    finish_shot(sc, path)


def build_SHOT_11():
    sc, path, n, act, lc = init_shot("SHOT_11")
    set_world(sc, (0.018, 0.022, 0.038), 0.75)
    append_collection(asset_path("assets/ASSET_coins_and_cashbox.blend"), "PROP_MerchantChest_Xray", act)
    ch = bpy.data.objects["CHEST_Root"]
    ch.location = (0.0, 0.0, 0.0)
    key_prop(ch, "xray_alpha", [(1, 1.0), (int(n * 0.30), 0.16), (n, 0.16)])
    key_prop(ch, "coin_fill", [(1, 0.15), (int(n * 0.85), 1.0), (n, 1.0)])

    add_area(lc, "ChestKey", (-0.5, -0.7, 0.7), (0, 0, 0.12), energy=14.0, size=0.5, color=(1.0, 0.90, 0.72))
    add_area(lc, "GoldInner", (0.0, 0.0, 0.35), (0, 0, 0.10), energy=8.0, size=0.2, color=(1.0, 0.82, 0.35))
    cam, _ = make_cam(sc, lc, "CAM_11_cashbox_xray", lens=45.0)
    r = 0.68
    pts = []
    for k, frac in ((1, 0.0), (int(n * 0.5), 0.5), (n, 1.0)):
        ang = deg(-28 + 26 * frac)
        pts.append((k, (math.sin(ang) * r, -math.cos(ang) * r, 0.36), (0.0, 0.0, 0.12)))
    key_cam_track(cam, pts)
    finish_shot(sc, path)


def build_SHOT_12():
    sc, path, n, act, lc = init_shot("SHOT_12")
    set_world(sc, (0.02, 0.028, 0.05), 0.8)
    append_collection(asset_path("assets/ASSET_trade_exploded_set.blend"), "ASSET_trade_exploded_set", act)
    tr = bpy.data.objects["TRADE_Root"]
    key_prop(tr, "explode_factor", [(1, 0.0), (int(n * 0.42), 0.88), (n, 0.90)])

    add_sun(lc, "ExplodeSun", (2, -2, 4), (50, 0, -35), energy=3.2, color=(1.0, 0.92, 0.78))
    add_area(lc, "LedgerLight", (0.0, -0.3, 0.95), (0.0, 0.0, 0.45), energy=18.0, size=0.5, color=(0.75, 0.90, 1.0))
    cam, _ = make_cam(sc, lc, "CAM_12_exploded_trade", lens=35.0)
    key_cam_track(cam, [
        (1, (1.45, -1.85, 1.15), (0.0, 0.0, 0.48)),
        (int(n * 0.45), (1.05, -1.35, 0.95), (0.0, 0.0, 0.48)),
        (n, (0.45, -0.78, 0.78), (0.0, 0.0, 0.45)),
    ])
    finish_shot(sc, path)


def build_SHOT_13():
    sc, path, n, act, lc = init_shot("SHOT_13")
    set_world(sc, (0.015, 0.020, 0.036), 0.7)
    append_collection(asset_path("assets/ASSET_coins_and_cashbox.blend"), "PROP_SchematicBoard", act)
    sch = bpy.data.objects["SCHEMATIC_Root"]
    sch.location = (0.0, 0.0, 0.0)
    # Pulse a traveling coin bead along the schematic flow line so the diagram moves clearly
    bead_mat = C.principled("MAT_FlowBead", (0.4, 0.9, 1.0), rough=0.15, emit=(0.4, 0.9, 1.0), emit_strength=3.0)
    bead = C.prim("sphere", "SCHEMATIC_FlowBead", act, radius=0.028, location=(-0.22, 0.0, 0.06))
    C.assign(bead, bead_mat)
    bead.keyframe_insert("location", frame=1)
    bead.location = (0.22, 0.0, 0.06)
    bead.keyframe_insert("location", frame=n)

    add_sun(lc, "BoardKey", (1, -1, 3), (25, 0, -15), energy=2.6, color=(0.85, 0.92, 1.0))
    cam, cd = make_cam(sc, lc, "CAM_13_ortho_morph", lens=50.0)
    key_cam_track(cam, [
        (1, (0.0, -0.65, 1.35), (0.0, 0.0, 0.05)),
        (int(n * 0.65), (0.0, -0.02, 1.55), (0.0, 0.0, 0.05)),
        (n, (0.0, -0.01, 1.60), (0.0, 0.0, 0.05)),
    ])
    cd.lens = 50.0
    cd.keyframe_insert("lens", frame=1)
    cd.lens = 95.0
    cd.keyframe_insert("lens", frame=n)
    finish_shot(sc, path)


def build_SHOT_14():
    sc, path, n, act, lc = init_shot("SHOT_14")
    set_world(sc, (0.012, 0.016, 0.030), 0.65)
    append_collection(asset_path("assets/ASSET_coins_and_cashbox.blend"), "PROP_SchematicBoard", act)
    append_collection(asset_path("assets/CHR_tuyul_silhouette.blend"), "CHR_tuyul_silhouette", act)
    sch = bpy.data.objects["SCHEMATIC_Root"]
    sch.location = (0.0, 0.0, 0.0)
    # Pulse a traveling coin bead along the schematic flow line so the diagram moves clearly
    bead_mat = C.principled("MAT_FlowBead", (0.4, 0.9, 1.0), rough=0.15, emit=(0.4, 0.9, 1.0), emit_strength=3.0)
    bead = C.prim("sphere", "SCHEMATIC_FlowBead", act, radius=0.028, location=(-0.22, 0.0, 0.06))
    C.assign(bead, bead_mat)
    bead.keyframe_insert("location", frame=1)
    bead.location = (0.22, 0.0, 0.06)
    bead.keyframe_insert("location", frame=n)

    ty = bpy.data.objects["TUYUL_Root"]
    ty.scale = (0.35, 0.35, 0.35)
    ty["smoke_mode"] = 1.0
    ty["coin_carry"] = 1.0
    ty.rotation_euler = (0, 0, deg(-90))
    ty.location = (-0.24, -0.18, 0.02)
    ty.keyframe_insert("location", frame=1)
    ty.location = (0.24, -0.18, 0.02)
    ty.keyframe_insert("location", frame=n)
    key_prop(ty, "walk_phase", [(1, 0.0), (n, 22.0)])

    add_area(lc, "SmokeRim", (0.0, 0.3, 0.5), (0.0, -0.1, 0.12), energy=14.0, size=0.6, color=(0.35, 0.78, 1.0))
    cam, _ = make_cam(sc, lc, "CAM_14_metaphor_truck", lens=45.0)
    key_cam_track(cam, [
        (1, (-0.22, -0.82, 0.24), (-0.20, 0.0, 0.10)),
        (n, (0.22, -0.82, 0.24), (0.20, 0.0, 0.10)),
    ])
    finish_shot(sc, path)


def build_SHOT_15():
    sc, path, n, act, lc = init_shot("SHOT_15")
    set_world(sc, (0.012, 0.018, 0.035), 0.7)
    link_collection_instance(WORKSPACE / "ketindihan" / "assets" / "SET_house_exterior.blend",
                             "SET_house_exterior", "EXT_MerchantHouse", act,
                             loc=(1.5, 4.0, 0.0), rot=(0, 0, deg(-90)))
    # Two villager silhouettes in foreground (reusing CHR_kid.blend safely)
    append_collection(WORKSPACE / "ketindihan" / "assets" / "CHR_kid.blend", "CHR_kid", act)
    k1 = bpy.data.objects["KID_Root"]
    k1.location = (-0.55, -2.2, 0.0)
    k1.rotation_euler = (0, 0, deg(155))
    k1.scale = (1.35, 1.35, 1.35)
    append_collection(asset_path("assets/CHR_tuyul_silhouette.blend"), "CHR_tuyul_silhouette", act)
    ty = bpy.data.objects["TUYUL_Root"]
    ty["smoke_mode"] = 1.0
    ty.location = (-0.6, 1.8, 0.0)
    ty.rotation_euler = (0, 0, deg(-90))
    ty.keyframe_insert("location", frame=1)
    ty.location = (0.8, 1.8, 0.0)
    ty.keyframe_insert("location", frame=n)
    key_prop(ty, "walk_phase", [(1, 0.0), (n, 16.0)])

    add_area(lc, "HouseWarmGlow", (0.5, 2.2, 2.2), (0.5, 3.5, 1.2), energy=90.0, size=1.5, color=(1.0, 0.78, 0.44))
    add_area(lc, "StreetMoon", (-1.5, -3.5, 2.5), (-0.4, -2.0, 1.0), energy=35.0, size=1.5, color=(0.55, 0.75, 1.0))
    cam, _ = make_cam(sc, lc, "CAM_15_village_gossip", lens=35.0)
    key_cam_track(cam, [
        (1, (-1.15, -3.55, 1.48), (-0.35, -1.6, 1.22)),
        (n, (-0.95, -3.45, 1.50), (0.35, 2.2, 1.35)),
    ])
    finish_shot(sc, path)


def build_SHOT_16():
    sc, path, n, act, lc = init_shot("SHOT_16")
    set_world(sc, (0.015, 0.022, 0.042), 0.75)
    # Append SET_house_exterior once for left house (retaining 1 sky+moon), and build matching right house symmetrically
    append_collection(WORKSPACE / "ketindihan" / "assets" / "SET_house_exterior.blend", "SET_house_exterior", act)
    ext_root = bpy.data.objects["EXT_Root"]
    ext_root.location = (-4.8, 4.5, 0.0)
    ext_root.rotation_euler = (0, 0, deg(-90))
    ext_root.scale = (0.85, 0.85, 0.85)
    # Center the moon cleanly above the dividing fence
    if "EXT_Moon" in bpy.data.objects:
        bpy.data.objects["EXT_Moon"].location = (0.0, -5.6, 5.2)

    # Matching right neighbor house (non-destructive procedural facade matching SET_house_exterior proportions)
    mat_wall_r = C.principled("MAT_NeighborWallR", (0.82, 0.80, 0.74), rough=0.80)
    mat_roof_r = C.principled("MAT_NeighborRoofR", (0.48, 0.20, 0.12), rough=0.75)
    mat_win_r = C.principled("MAT_NeighborWinR", (1.0, 0.82, 0.45), rough=0.3,
                             emit=(1.0, 0.78, 0.42), emit_strength=1.5)
    rh = C.prim("cube", "NEIGHBOR_HouseR", act, size=1.0, location=(4.8, 4.5, 1.3))
    rh.scale = (5.6, 4.2, 2.6)
    C.assign(rh, mat_wall_r)
    rr_roof = C.prim("cone", "NEIGHBOR_RoofR", act, vertices=4, radius1=4.4, radius2=0.3, depth=1.6,
                     location=(4.8, 4.5, 3.4), rotation=(0, 0, deg(45)))
    rr_roof.scale = (1.1, 0.85, 1.0)
    C.assign(rr_roof, mat_roof_r)
    for wx in (3.6, 5.6):
        win = C.prim("cube", f"NEIGHBOR_WinR_{wx:.1f}", act, size=1.0, location=(wx, 2.38, 1.45))
        win.scale = (0.85, 0.06, 0.95)
        C.assign(win, mat_win_r)
    door_r = C.prim("cube", "NEIGHBOR_DoorR", act, size=1.0, location=(4.6, 2.38, 1.0))
    door_r.scale = (0.95, 0.06, 2.0)
    C.assign(door_r, C.principled("MAT_NeighborDoorR", (0.24, 0.13, 0.06), rough=0.7))

    # Central dividing wooden fence between the two houses
    mat_fence = C.principled("MAT_CenterFence", (0.28, 0.16, 0.08), rough=0.75)
    for z in (0.35, 0.75):
        rail = C.prim("cube", f"FENCE_Rail_{z:.2f}", act, size=1.0, location=(0, 0.4, z))
        rail.scale = (0.06, 3.2, 0.08)
        C.assign(rail, mat_fence)
    for y in (-0.8, 0.4, 1.6):
        post = C.prim("cube", f"FENCE_Post_{y:.1f}", act, size=1.0, location=(0, y, 0.5))
        post.scale = (0.09, 0.09, 1.0)
        C.assign(post, mat_fence)

    append_collection(asset_path("assets/CHR_tuyul_silhouette.blend"), "CHR_tuyul_silhouette", act)
    ty = bpy.data.objects["TUYUL_Root"]
    ty["smoke_mode"] = 1.0
    ty.location = (-1.6, 0.4, 0.85)
    ty.rotation_euler = (0, 0, deg(-90))
    ty.keyframe_insert("location", frame=1)
    ty.location = (1.6, 0.4, 0.85)
    ty.keyframe_insert("location", frame=n)
    key_prop(ty, "walk_phase", [(1, 0.0), (n, 16.0)])

    add_area(lc, "CenterMoon", (0, -4.0, 4.0), (0, 1.0, 1.0), energy=120.0, size=2.5, color=(0.6, 0.78, 1.0))
    make_cam(sc, lc, "CAM_16_neighbors_front", lens=40.0, loc=(0.0, -7.8, 1.75), target=(0.0, 1.5, 1.45))
    finish_shot(sc, path)


def build_SHOT_17():
    sc, path, n, act, lc = init_shot("SHOT_17")
    set_world(sc, (0.025, 0.022, 0.028), 0.7)
    append_collection(asset_path("assets/SET_room_and_money_adapter.blend"), "SET_room_and_money_adapter", act)
    append_collection(asset_path("assets/ASSET_coins_and_cashbox.blend"), "PROP_MerchantChest_Xray", act)
    append_collection(asset_path("assets/CHR_tuyul_silhouette.blend"), "CHR_tuyul_silhouette", act)

    rr = bpy.data.objects["ROOM_Root"]
    key_prop(rr, "time_of_day", [(1, 0.1), (n, 0.65)])
    key_prop(rr, "lamp_warmth", [(1, 0.7), (n, 1.8)])
    ch = bpy.data.objects["CHEST_Root"]
    ch.location = (-0.12, -0.02, 0.56)
    ch.scale = (0.65, 0.65, 0.65)
    ch["xray_alpha"] = 0.45

    ty = bpy.data.objects["TUYUL_Root"]
    ty["smoke_mode"] = 1.0
    ty.scale = (0.35, 0.35, 0.35)
    ty.location = (-0.12, 0.02, 0.70)
    ty.keyframe_insert("scale", frame=1)
    ty.scale = (0.001, 0.001, 0.001)
    ty.keyframe_insert("scale", frame=int(n * 0.7))

    cam, _ = make_cam(sc, lc, "CAM_17_moral_pull", lens=45.0)
    key_cam_track(cam, [
        (1, (-0.12, -0.68, 0.80), (0.04, 0.02, 0.68)),
        (n, (0.15, -1.05, 0.90), (0.10, 0.05, 0.72)),
    ])
    finish_shot(sc, path)


def build_SHOT_18():
    sc, path, n, act, lc = init_shot("SHOT_18")
    set_world(sc, (0.20, 0.25, 0.34), 1.0)
    append_collection(asset_path("assets/SET_room_and_money_adapter.blend"), "SET_room_and_money_adapter", act)
    append_collection(asset_path("assets/ASSET_coins_and_cashbox.blend"), "PROP_Cashbox_Modern", act)
    append_collection(asset_path("assets/ASSET_coins_and_cashbox.blend"), "PROP_Coin_1929", act)
    rr = bpy.data.objects["ROOM_Root"]
    rr["time_of_day"] = 1.0
    rr["lamp_warmth"] = 1.2
    cb = bpy.data.objects["CASHBOX_Root"]
    cb.location = (0.06, -0.02, 0.56)
    cb["lid_open"] = 0.75
    coin = bpy.data.objects["COIN1929_Root"]
    coin.location = (-0.16, -0.14, 0.57)
    coin.rotation_euler = (deg(-90), 0, 0)
    coin.scale = (0.45, 0.45, 0.45)

    add_sun(lc, "MorningSun", (-2, -2, 4), (48, 0, 30), energy=3.0, color=(1.0, 0.94, 0.82))
    cam, _ = make_cam(sc, lc, "CAM_18_pullback_home", lens=28.0)
    key_cam_track(cam, [
        (1, (-0.16, -0.45, 0.76), (-0.16, -0.14, 0.57)),
        (int(n * 0.45), (-0.20, -0.82, 0.86), (0.04, 0.05, 0.65)),
        (n, (-0.22, -1.18, 0.94), (0.42, 0.45, 0.82)),
    ])
    finish_shot(sc, path)


BUILDERS = {f"SHOT_{i:02d}": globals()[f"build_SHOT_{i:02d}"] for i in range(1, 19)}


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    targets = argv if argv else sorted(BUILDERS)
    for sid in targets:
        BUILDERS[sid]()


if __name__ == "__main__":
    main()
