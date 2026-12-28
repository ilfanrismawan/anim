"""Assemble 19 independent 60 fps Blender 5.2+ Eevee shot scenes for kuping-ngiung.

Reads D:/Anim/video/kuping-ngiung/postproduction/vo_alignment/shot_timing.json and creates
D:/Anim/video/kuping-ngiung/scenes/shot_S01.blend .. shot_S19.blend.
"""
import json
import math
import pathlib
import bpy

ROOT = pathlib.Path(r"D:\Anim\video\kuping-ngiung")
ASSETS_DIR = ROOT / "assets"
SCENES_DIR = ROOT / "scenes"
SCENES_DIR.mkdir(parents=True, exist_ok=True)
TIMING_PATH = ROOT / "postproduction" / "vo_alignment" / "shot_timing.json"

FPS = 60


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def append_collection(blend_path: pathlib.Path, col_name: str):
    with bpy.data.libraries.load(str(blend_path), link=False) as (data_from, data_to):
        if col_name in data_from.collections:
            data_to.collections = [col_name]
    for col in data_to.collections:
        if col is not None:
            bpy.context.scene.collection.children.link(col)
            return col
    return None


def setup_render(start_f: int, end_f: int):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x = 1080
    sc.render.resolution_y = 1920
    sc.render.resolution_percentage = 100
    sc.render.fps = FPS
    sc.render.fps_base = 1.0
    sc.frame_start = start_f
    sc.frame_end = end_f
    sc.eevee.taa_render_samples = 24
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"

    world = bpy.data.worlds.new("NightWorld")
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (0.025, 0.035, 0.06, 1.0)
    bg.inputs[1].default_value = 0.65


def add_bedroom_lights():
    # Warm bedside lamp point light
    bpy.ops.object.light_add(type="POINT", location=(-0.95, 1.48, 0.88))
    lamp = bpy.context.active_object
    lamp.name = "Light_BedsideLamp"
    lamp.data.energy = 38.0
    lamp.data.color = (1.0, 0.72, 0.38)
    lamp.data.shadow_soft_size = 0.25

    # Cool moonlight rim from right window
    bpy.ops.object.light_add(type="AREA", location=(1.85, 0.2, 1.65), rotation=(0, math.radians(90), 0))
    moon = bpy.context.active_object
    moon.name = "Light_MoonWindow"
    moon.data.energy = 65.0
    moon.data.size = 1.0
    moon.data.color = (0.45, 0.65, 1.0)

    # Soft front fill so Clay character face stays readable
    bpy.ops.object.light_add(type="AREA", location=(-0.3, -0.8, 1.4), rotation=(math.radians(72), 0, math.radians(-15)))
    fill = bpy.context.active_object
    fill.name = "Light_FrontFill"
    fill.data.energy = 22.0
    fill.data.size = 1.4
    fill.data.color = (0.85, 0.90, 1.0)
    return lamp, moon, fill


def add_macro_lights():
    bpy.ops.object.light_add(type="AREA", location=(0.5, -1.8, 1.6), rotation=(math.radians(55), 0, math.radians(18)))
    k = bpy.context.active_object
    k.data.energy = 85.0
    k.data.size = 1.4
    k.data.color = (1.0, 0.92, 0.85)

    bpy.ops.object.light_add(type="AREA", location=(-1.0, 1.2, 1.4), rotation=(math.radians(-65), 0, math.radians(-30)))
    r = bpy.context.active_object
    r.data.energy = 55.0
    r.data.color = (0.45, 0.68, 1.0)


def find_obj(prefix: str):
    for o in bpy.data.objects:
        if o.name.startswith(prefix):
            return o
    return None


def pose_lying_in_bed(root):
    # Lie down on mattress cleanly in front of headboard (y=1.80)
    root.location = (-0.10, 0.05, 0.60)
    root.rotation_euler = (math.radians(-82), 0, 0)


def pose_sitting_on_bed(root):
    root.location = (-0.10, 0.85, 0.15)
    root.rotation_euler = (0, 0, math.radians(15))
    for side in ["L", "R"]:
        leg = find_obj(f"Leg_{side}")
        if leg:
            leg.rotation_euler = (math.radians(-78), 0, 0)


def add_camera(loc, rot_deg, lens=36.0):
    bpy.ops.object.camera_add(
        location=loc,
        rotation=tuple(math.radians(a) for a in rot_deg),
    )
    cam = bpy.context.active_object
    cam.data.lens = lens
    bpy.context.scene.camera = cam
    return cam


def kf_loc(obj, frame, loc):
    obj.location = loc
    obj.keyframe_insert(data_path="location", frame=frame)


def kf_rot(obj, frame, rot_deg):
    obj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    obj.keyframe_insert(data_path="rotation_euler", frame=frame)


def kf_scale(obj, frame, scale):
    obj.scale = scale
    obj.keyframe_insert(data_path="scale", frame=frame)


def build_shot(sh: dict):
    sid = sh["shot"]
    sf = sh["start_frame"]
    ef = sh["end_frame"]
    mid = (sf + ef) // 2

    clear_scene()
    setup_render(sf, ef)

    # Macro / isolated prop shots vs Bedroom shots
    if sid in ("S09", "S10", "S11"):
        append_collection(ASSETS_DIR / "props_and_ear.blend", "SET_EarMacro")
        add_macro_lights()
        ear_root = find_obj("SET_EarMacro_Root")
        spark = find_obj("Ear_NerveSpark")

        # Gentle hair cell sway
        for o in bpy.data.objects:
            if o.name.startswith("HairCell_") or o.name.startswith("GlitchCell_"):
                kf_rot(o, sf, (0, 0, 0))
                kf_rot(o, mid, (6, -4, 0))
                kf_rot(o, ef, (-4, 5, 0))

        if sid == "S09":
            if spark:
                spark.scale = (0.01, 0.01, 0.01)
            cam = add_camera((-0.12, -1.85, 0.68), (68, 0, -6), lens=34)
            kf_loc(cam, sf, (-0.12, -1.85, 0.68))
            kf_loc(cam, ef, (0.08, -1.05, 0.48))
            kf_rot(cam, sf, (68, 0, -6))
            kf_rot(cam, ef, (72, 0, 4))
        elif sid == "S10":
            cam = add_camera((0.35, -1.35, 0.58), (68, 0, 16), lens=40)
            kf_loc(cam, sf, (0.38, -1.42, 0.50))
            kf_loc(cam, ef, (0.18, -1.18, 0.85))
            kf_rot(cam, sf, (68, 0, 16))
            kf_rot(cam, ef, (76, 0, 8))
            if spark:
                kf_loc(spark, sf, (0.0, -0.1, 0.12))
                kf_scale(spark, sf, (0.6, 0.6, 0.6))
                kf_loc(spark, ef, (0.0, -0.1, 0.92))
                kf_scale(spark, ef, (1.8, 1.8, 1.8))
        else:  # S11 fade out
            cam = add_camera((0.25, -1.35, 0.58), (68, 0, 12), lens=38)
            kf_loc(cam, sf, (0.25, -1.35, 0.58))
            kf_loc(cam, ef, (0.20, -1.55, 0.65))
            if spark:
                kf_loc(spark, sf, (0.0, -0.1, 0.35))
                kf_scale(spark, sf, (1.2, 1.2, 1.2))
                kf_scale(spark, ef, (0.01, 0.01, 0.01))

    elif sid in ("S13", "S14"):
        append_collection(ASSETS_DIR / "props_and_ear.blend", "PROP_VolumeKnob")
        append_collection(ASSETS_DIR / "props_and_ear.blend", "PROP_BrainClay")
        append_collection(ASSETS_DIR / "props_and_ear.blend", "FX_SoundRings")
        add_macro_lights()
        dial = find_obj("Knob_DialPivot")
        rings = find_obj("FX_SoundRings_Root")
        brain = find_obj("PROP_BrainClay_Root")
        if brain:
            brain.location = (0, 0.02, 0.56)
            brain.scale = (1.35, 1.35, 1.35)
        if sid == "S13":
            if rings:
                rings.scale = (0.01, 0.01, 0.01)
            # Transition background from bright daytime -> dark quiet night
            bg = bpy.context.scene.world.node_tree.nodes.get("Background")
            if bg:
                bg.inputs[0].default_value = (0.35, 0.52, 0.78, 1.0)
                bg.inputs[0].keyframe_insert(data_path="default_value", frame=sf)
                bg.inputs[1].default_value = 1.4
                bg.inputs[1].keyframe_insert(data_path="default_value", frame=sf)
                bg.inputs[0].default_value = (0.025, 0.035, 0.06, 1.0)
                bg.inputs[0].keyframe_insert(data_path="default_value", frame=mid)
                bg.inputs[1].default_value = 0.65
                bg.inputs[1].keyframe_insert(data_path="default_value", frame=mid)
            cam = add_camera((-0.15, -1.95, 0.24), (88, 0, -4), lens=34)
            kf_loc(cam, sf, (-0.15, -1.95, 0.24))
            kf_loc(cam, ef, (0.0, -1.65, 0.20))
            kf_rot(cam, sf, (88, 0, -4))
            kf_rot(cam, ef, (90, 0, 0))
            if dial:
                kf_rot(dial, sf, (0, -110, 0))
                kf_rot(dial, ef, (0, 115, 0))
        else:  # S14
            cam = add_camera((0.0, -1.75, 0.20), (90, 0, 0), lens=36)
            kf_loc(cam, sf, (0.0, -1.78, 0.20))
            kf_loc(cam, ef, (0.0, -1.56, 0.20))
            if dial:
                dial.rotation_euler = (0, math.radians(115), 0)
            if rings:
                rings.location = (0, -0.18, 0)
                rings.rotation_euler = (math.radians(90), 0, 0)
                kf_scale(rings, sf, (1.1, 1.1, 1.1))
                kf_scale(rings, mid, (2.6, 2.6, 2.6))
                kf_scale(rings, ef, (1.8, 1.8, 1.8))

    else:
        # Bedroom + Clay Character shots
        append_collection(ASSETS_DIR / "bedroom_set.blend", "SET_Bedroom")
        append_collection(ASSETS_DIR / "characters_library.blend", "CHR_Gufron")
        append_collection(ASSETS_DIR / "props_and_ear.blend", "FX_SoundRings")
        lamp, moon, fill = add_bedroom_lights()

        chr_root = find_obj("CHR_Gufron_Root")
        head_piv = find_obj("CHR_Gufron_HeadPivot")
        sh_l = find_obj("CHR_Gufron_Shoulder_L")
        el_l = find_obj("CHR_Gufron_Elbow_L")
        sh_r = find_obj("CHR_Gufron_Shoulder_R")
        el_r = find_obj("CHR_Gufron_Elbow_R")
        brow_l = find_obj("Brow_L")
        brow_r = find_obj("Brow_R")
        mouth = find_obj("Mouth")
        rings = find_obj("FX_SoundRings_Root")

        # Default hide rings unless active
        if rings:
            rings.scale = (0.001, 0.001, 0.001)

        if sid == "S01":
            pose_lying_in_bed(chr_root)
            kf_rot(head_piv, sf, (0, 0, 0))
            kf_rot(head_piv, mid, (3, 0, 4))
            kf_rot(head_piv, ef, (0, 0, -2))
            cam = add_camera((-0.10, 1.15, 1.74), (6, 0, 0), lens=30)
            kf_loc(cam, sf, (-0.10, 1.15, 1.74))
            kf_loc(cam, ef, (-0.10, 1.22, 1.60))

        elif sid == "S02":
            pose_lying_in_bed(chr_root)
            kf_rot(head_piv, sf, (0, 0, 0))
            kf_rot(head_piv, sf + 18, (0, 0, -20))
            kf_rot(sh_l, sf, (0, 0, 0))
            kf_rot(sh_l, sf + 18, (-75, -30, 0))
            kf_rot(el_l, sf + 18, (-105, 0, 0))
            if rings:
                rings.location = (0.16, 1.24, 0.94)
                rings.rotation_euler = (math.radians(32), math.radians(22), 0)
                kf_scale(rings, sf, (0.01, 0.01, 0.01))
                kf_scale(rings, sf + 15, (1.0, 1.0, 1.0))
                kf_scale(rings, ef, (1.3, 1.3, 1.3))
            cam = add_camera((0.18, 1.18, 1.54), (24, 0, 12), lens=30)
            kf_loc(cam, sf, (0.20, 1.16, 1.58))
            kf_loc(cam, ef, (0.14, 1.20, 1.46))

        elif sid == "S03":
            pose_lying_in_bed(chr_root)
            kf_rot(head_piv, sf, (0, 0, 10))
            kf_rot(head_piv, ef, (0, 0, 28))
            # Front-side 3/4 angle with generous headroom
            cam = add_camera((-0.55, 0.85, 1.48), (30, 0, -28), lens=32)
            kf_loc(cam, sf, (-0.55, 0.85, 1.48))
            kf_loc(cam, ef, (-0.42, 0.92, 1.40))

        elif sid == "S04":
            pose_lying_in_bed(chr_root)
            for sh, sgn in [(sh_l, -1), (sh_r, 1)]:
                kf_rot(sh, sf, (-45, 25 * sgn, 0))
                kf_rot(sh, sf + 24, (-68, 25 * sgn, 0))
            for el in [el_l, el_r]:
                kf_rot(el, sf, (-85, 0, 0))
                kf_rot(el, sf + 24, (-115, 0, 0))
            if rings:
                rings.location = (0.17, 1.24, 0.94)
                rings.rotation_euler = (math.radians(18), math.radians(24), 0)
                kf_scale(rings, sf, (0.9, 0.9, 0.9))
                kf_scale(rings, mid, (1.4, 1.4, 1.4))
                kf_scale(rings, ef, (1.7, 1.7, 1.7))
            cam = add_camera((-0.10, 1.22, 1.68), (8, 0, 0), lens=30)
            kf_loc(cam, sf, (-0.10, 1.22, 1.68))
            kf_loc(cam, ef, (-0.10, 1.26, 1.54))

        elif sid == "S05":  # INNAMMAA SYUDUDUU!!
            pose_lying_in_bed(chr_root)
            if brow_l and brow_r:
                brow_l.location.z += 0.025
                brow_r.location.z += 0.025
                brow_l.rotation_euler = (0, math.radians(75), 0)
                brow_r.rotation_euler = (0, math.radians(105), 0)
            if mouth:
                kf_scale(mouth, sf, (0.034, 0.011, 0.014))
                kf_scale(mouth, sf + 12, (0.046, 0.013, 0.042))
            kf_rot(head_piv, sf, (0, 0, 0))
            kf_rot(head_piv, sf + 10, (-6, 0, 0))
            cam = add_camera((-0.10, 1.34, 1.52), (4, 0, 0), lens=32)
            cam.data.keyframe_insert(data_path="lens", frame=sf)
            cam.data.lens = 46.0
            cam.data.keyframe_insert(data_path="lens", frame=ef)

        elif sid == "S06":
            pose_sitting_on_bed(chr_root)
            kf_rot(chr_root, sf, (0, 0, -78))
            kf_rot(chr_root, ef, (0, 0, -90))
            kf_rot(head_piv, sf, (0, 0, 0))
            kf_rot(head_piv, mid, (6, 0, -10))
            kf_rot(head_piv, ef, (4, 0, 8))
            cam = add_camera((-0.75, 0.45, 1.35), (84, 0, -78), lens=28)
            kf_loc(cam, sf, (-0.82, 0.48, 1.35))
            kf_loc(cam, ef, (-0.65, 0.42, 1.38))

        elif sid == "S07":
            append_collection(ASSETS_DIR / "props_and_ear.blend", "PROP_Phone")
            pose_sitting_on_bed(chr_root)
            kf_rot(head_piv, sf, (6, 0, 0))
            kf_rot(head_piv, mid, (10, 0, -5))
            kf_rot(head_piv, ef, (8, 0, 4))
            phone = find_obj("PROP_Phone_Root")
            if phone:
                phone.location = (0.05, 0.42, 1.08)
                phone.rotation_euler = (math.radians(-12), 0, math.radians(10))
                phone.scale = (1.6, 1.6, 1.6)
                kf_loc(phone, sf, (0.05, 0.42, 1.06))
                kf_loc(phone, mid, (0.05, 0.40, 1.09))
                kf_loc(phone, ef, (0.05, 0.42, 1.07))
            cam = add_camera((0.08, -0.05, 1.12), (86, 0, 4), lens=42)
            kf_loc(cam, sf, (0.08, -0.08, 1.12))
            kf_loc(cam, ef, (0.06, 0.04, 1.10))

        elif sid == "S08":
            pose_lying_in_bed(chr_root)
            cam = add_camera((0.55, 1.35, 1.22), (48, 0, 52), lens=34)
            kf_loc(cam, sf, (0.55, 1.35, 1.22))
            kf_loc(cam, ef, (0.28, 1.48, 0.92))

        elif sid == "S12":
            pose_lying_in_bed(chr_root)
            kf_rot(head_piv, sf, (0, 0, -10))
            kf_rot(head_piv, ef, (0, 0, -24))
            if rings:
                rings.location = (0.16, 1.24, 0.94)
                rings.rotation_euler = (math.radians(28), math.radians(22), 0)
                kf_scale(rings, sf, (1.0, 1.0, 1.0))
                kf_scale(rings, ef, (1.8, 1.8, 1.8))
            cam = add_camera((0.28, 1.22, 1.48), (24, 0, 18), lens=34)
            kf_loc(cam, sf, (0.32, 1.20, 1.54))
            kf_loc(cam, ef, (0.22, 1.26, 1.38))

        elif sid == "S15":  # Arabic coffee comedic cut
            append_collection(ASSETS_DIR / "props_and_ear.blend", "PROP_CoffeeCup")
            pose_sitting_on_bed(chr_root)
            cup = find_obj("PROP_CoffeeCup_Root")
            kf_rot(sh_r, sf, (-42, -12, 0))
            kf_rot(sh_r, mid, (-50, -12, 0))
            kf_rot(sh_r, ef, (-44, -12, 0))
            el_r.rotation_euler = (math.radians(-68), 0, 0)
            if cup and el_r:
                cup.parent = el_r
                cup.location = (0.0, -0.06, -0.22)
                cup.rotation_euler = (math.radians(110), 0, math.radians(-10))
                cup.scale = (1.15, 1.15, 1.15)
            cam = add_camera((-0.14, -0.70, 1.26), (86, 0, 0), lens=35)
            kf_loc(cam, sf, (-0.14, -0.74, 1.26))
            kf_loc(cam, ef, (-0.14, -0.60, 1.26))

        elif sid in ("S16", "S17"):
            append_collection(ASSETS_DIR / "props_and_ear.blend", "FX_JawPull")
            if sid == "S16":
                append_collection(ASSETS_DIR / "props_and_ear.blend", "PROP_ShadowJurig")
                jurig = find_obj("PROP_ShadowJurig_Root")
                if jurig:
                    jurig.location = (1.15, 1.35, 0.05)
                    jurig.scale = (0.85, 0.85, 0.85)
            pose_lying_in_bed(chr_root)
            if brow_l and brow_r:
                brow_l.rotation_euler = (0, math.radians(102), 0)
                brow_r.rotation_euler = (0, math.radians(78), 0)
            kf_rot(head_piv, sf, (0, 0, -12))
            kf_rot(head_piv, mid, (-3, 0, -18))
            kf_rot(head_piv, ef, (0, 0, -14))
            pull = find_obj("FX_JawPull_Root")
            if pull:
                pull.location = (0.10, 1.15, 0.90)
                pull.rotation_euler = (math.radians(-68), math.radians(22), 0)
                kf_scale(pull, sf, (0.7, 0.7, 0.7))
                kf_scale(pull, mid, (1.15, 1.15, 1.15))
                kf_scale(pull, ef, (0.9, 0.9, 0.9))
            if rings:
                rings.location = (0.16, 1.24, 0.94)
                rings.rotation_euler = (math.radians(34), math.radians(22), 0)
                kf_scale(rings, sf, (1.0, 1.0, 1.0))
                kf_scale(rings, ef, (1.6, 1.6, 1.6))
            cam = add_camera((0.32, 1.15, 1.48), (34, 0, 22), lens=32 if sid == "S16" else 38)
            kf_loc(cam, sf, (0.34, 1.15, 1.50))
            kf_loc(cam, ef, (0.26, 1.18, 1.38))

        elif sid == "S18":
            append_collection(ASSETS_DIR / "props_and_ear.blend", "PROP_MedBadge")
            pose_lying_in_bed(chr_root)
            kf_rot(head_piv, sf, (-4, 0, -8))
            kf_rot(head_piv, mid, (0, 0, 0))
            kf_rot(head_piv, ef, (2, 0, 0))
            if rings:
                rings.location = (0.12, 1.24, 0.80)
                kf_scale(rings, sf, (1.5, 1.5, 1.5))
                kf_scale(rings, mid, (0.01, 0.01, 0.01))
            med = find_obj("PROP_MedBadge_Root")
            if med:
                med.location = (0.12, 0.88, 1.02)
                med.rotation_euler = (math.radians(-78), 0, math.radians(-8))
                kf_scale(med, sf, (0.001, 0.001, 0.001))
                kf_scale(med, mid + 20, (0.001, 0.001, 0.001))
                kf_scale(med, mid + 45, (0.95, 0.95, 0.95))
                kf_scale(med, ef, (0.95, 0.95, 0.95))
            cam = add_camera((-0.10, 1.22, 1.68), (8, 0, 0), lens=30)
            kf_loc(cam, sf, (-0.10, 1.22, 1.68))
            kf_loc(cam, ef, (-0.04, 1.12, 1.78))

        else:  # S19 wave goodbye + CTA space
            pose_sitting_on_bed(chr_root)
            kf_rot(sh_r, sf, (-10, 125, 0))
            kf_rot(el_r, sf, (0, -22, 0))
            kf_rot(el_r, mid, (0, 22, 0))
            kf_rot(el_r, ef, (0, -22, 0))
            cam = add_camera((-0.12, -0.68, 1.26), (86, 0, 0), lens=34)
            kf_loc(cam, sf, (-0.12, -0.72, 1.26))
            kf_loc(cam, ef, (-0.12, -0.62, 1.28))

    out_blend = SCENES_DIR / f"shot_{sid}.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(out_blend))
    print(f"Saved {out_blend.name} ({sf}–{ef}f @ {FPS}fps)")


def main():
    data = json.loads(TIMING_PATH.read_text(encoding="utf-8"))
    for sh in data["shots"]:
        build_shot(sh)
    print(f"Built all {len(data['shots'])} shot scenes successfully.")


if __name__ == "__main__":
    main()
