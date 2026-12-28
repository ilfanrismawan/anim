"""
build_shots_S14_S19.py
Batch 3 — Build & QA 5-Frame untuk Shot S14 s/d S19 (Proyek: D:\Anim\video\panggilan-nama)
Termasuk:
  - S14: Cutaway -> Kasur (Karakter capek & ngantuk berat)
  - S15: Split-State Brain (Prefrontal mati lampu, Auditory menyala terang)
  - S16: Microscopic Fly-Through (Sinyal memori suara bocor keluar)
  - S17: Klimaks Extreme Close-Up -> Snap Zoom-Out ("INNAMAA SYUDUDUU!!" @ local F:171-257)
  - S18: Medium Two-Shot Lega + Menoleh ke Kipas Angin
  - S19: Warm Pullback Ending (Karakter tidur nyenyak, lampu hangat)
"""

import math
import os
import bpy
from mathutils import Vector

PROJECT_DIR = r"D:\Anim\video\panggilan-nama"
ASSETS_DIR = os.path.join(PROJECT_DIR, "assets")
SHOTS_DIR = os.path.join(PROJECT_DIR, "shots")
QA_ROOT = os.path.join(PROJECT_DIR, "qa")

ROOM_BLEND = os.path.join(ASSETS_DIR, "kamar_kipas_set.blend")
CHAR_BLEND = os.path.join(ASSETS_DIR, "characters_library.blend")
BRAIN_BLEND = os.path.join(ASSETS_DIR, "ear_brain_mechanism.blend")

FPS = 60


def f_at(sec: float, max_f: int) -> int:
    return max(1, min(max_f, int(round(sec * FPS)) + 1))


def init_shot_scene(shot_id: str, total_frames: int, world_color=(0.015, 0.022, 0.042, 1.0), world_str=0.40, exposure=0.25):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            scene.render.engine = eng
            break
        except Exception:
            continue

    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.fps = FPS
    scene.render.fps_base = 1.0
    scene.frame_start = 1
    scene.frame_end = total_frames
    scene.render.image_settings.file_format = "PNG"
    if hasattr(scene.eevee, "use_gtao"):
        scene.eevee.use_gtao = True
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = exposure

    world = bpy.data.worlds.new(f"World_{shot_id}")
    scene.world = world
    if world.node_tree is None:
        world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = world_color
    bg.inputs["Strength"].default_value = world_str
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    return scene


def append_collections(blend_path: str, col_names: list):
    with bpy.data.libraries.load(blend_path, link=False) as (data_from, data_to):
        data_to.collections = [c for c in col_names if c in data_from.collections]
    for col in data_to.collections:
        if col and col.name not in bpy.context.scene.collection.children:
            bpy.context.scene.collection.children.link(col)


def setup_fan_spin(total_frames: int):
    fan_root = bpy.data.objects.get("Hero_Kipas_Root")
    if fan_root:
        fan_root.rotation_euler = (0.0, 0.0, math.radians(-121.0))
    blade = bpy.data.objects.get("Fan_Blade_Pivot")
    if blade:
        blade.animation_data_clear()
        blade.rotation_euler = (0.0, 0.0, 0.0)
        blade.keyframe_insert("rotation_euler", frame=1)
        rot_turns = (total_frames / FPS) * 3.0
        blade.rotation_euler = (0.0, math.radians(360.0 * rot_turns), 0.0)
        blade.keyframe_insert("rotation_euler", frame=total_frames)


def polish_brain_ear_props():
    for side in ("L", "R"):
        pf = bpy.data.objects.get(f"Brain_Zone_Prefrontal_{side}")
        if pf:
            pf.scale = (0.68, 0.62, 0.68)
            pf.location.y = -0.155
    canal = bpy.data.objects.get("Ear_Canal")
    if canal:
        canal.location.x = 0.055


def make_tracked_cam(name: str, col, lens=36.0, fstop=3.5):
    cam_d = bpy.data.cameras.new(name)
    cam_d.lens = lens
    cam_d.dof.use_dof = True
    cam_d.dof.aperture_fstop = fstop
    cam_o = bpy.data.objects.new(name, cam_d)
    col.objects.link(cam_o)
    bpy.context.scene.camera = cam_o

    tgt = bpy.data.objects.new(f"{name}_Target", None)
    col.objects.link(tgt)
    cam_d.dof.focus_object = tgt

    tr = cam_o.constraints.new("TRACK_TO")
    tr.target = tgt
    tr.track_axis = "TRACK_NEGATIVE_Z"
    tr.up_axis = "UP_Y"
    return cam_o, tgt


def save_and_render_qa(shot_id: str, total_frames: int):
    scene = bpy.context.scene
    os.makedirs(SHOTS_DIR, exist_ok=True)
    qa_dir = os.path.join(QA_ROOT, f"tmp_{shot_id}")
    os.makedirs(qa_dir, exist_ok=True)
    for fn in os.listdir(qa_dir):
        if fn.lower().endswith(".png"):
            try:
                os.remove(os.path.join(qa_dir, fn))
            except OSError:
                pass

    scene.render.resolution_percentage = 100
    if hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = 24
    scene.render.filepath = os.path.join(PROJECT_DIR, "renders", shot_id, "frame_")
    blend_out = os.path.join(SHOTS_DIR, f"shot_{shot_id}.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_out)
    print(f"[SAVED Vast.ai Ready] {blend_out} ({total_frames} frames @ 60fps)")

    scene.render.resolution_percentage = 40
    if hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = 8

    frames = [
        1,
        max(1, int(round(1 + (total_frames - 1) * 0.25))),
        max(1, int(round(1 + (total_frames - 1) * 0.50))),
        max(1, int(round(1 + (total_frames - 1) * 0.75))),
        total_frames,
    ]
    for i, fr in enumerate(frames, 1):
        scene.frame_set(fr)
        scene.render.filepath = os.path.join(qa_dir, f"{shot_id.lower()}_qa_{i:02d}.png")
        bpy.ops.render.render(write_still=True)
    print(f"[QA OK] {shot_id} -> {qa_dir}")


# ------------------------------------------------------------------------------
# S14: Karakter Ngantuk Berat / Setengah Sadar di Kasur (371 frames | 6.18s)
# ------------------------------------------------------------------------------
def build_S14():
    tf = 371
    init_shot_scene("S14", tf, exposure=0.25)
    append_collections(ROOM_BLEND, ["Set_Kamar_Arsitektur", "Set_Kamar_Furnitur", "Hero_Kipas_Angin", "Lighting_Setup"])
    append_collections(CHAR_BLEND, ["Asset_CharacterBody", "Asset_CharacterHands"])
    setup_fan_spin(tf)

    col = bpy.data.collections.new("Shot_S14_Elements")
    bpy.context.scene.collection.children.link(col)

    char_root = bpy.data.objects.get("Character_Root")
    sh_l = bpy.data.objects.get("Char_Shoulder_L")
    sh_r = bpy.data.objects.get("Char_Shoulder_R")
    eye_l = bpy.data.objects.get("Char_Eye_L")
    eye_r = bpy.data.objects.get("Char_Eye_R")

    if char_root:
        char_root.location = (-0.52, 0.56, 0.56)
        char_root.rotation_euler = (math.radians(-78.0), 0.0, 0.0)
    if sh_l:
        sh_l.rotation_euler = (math.radians(-18.0), math.radians(-12.0), math.radians(8.0))
    if sh_r:
        sh_r.rotation_euler = (math.radians(-18.0), math.radians(12.0), math.radians(-8.0))

    # Eyes slowly squint shut (scale Z -> 0.18) as character falls asleep
    for eye in (eye_l, eye_r):
        if not eye:
            continue
        eye.scale = (1.0, 1.0, 1.0)
        eye.keyframe_insert("scale", frame=1)
        eye.scale = (1.0, 1.0, 0.18)
        eye.keyframe_insert("scale", frame=f_at(4.5, tf))

    cam, tgt = make_tracked_cam("Cam_S14", col, lens=42.0, fstop=3.2)
    tgt.location = (-0.52, 1.86, 0.88)
    cam.location = (-0.12, 1.25, 1.55)
    cam.keyframe_insert("location", frame=1)
    cam.location = (-0.28, 1.48, 1.38)
    cam.keyframe_insert("location", frame=tf)

    save_and_render_qa("S14", tf)


# ------------------------------------------------------------------------------
# S15: Split-State Brain (Prefrontal Mati Lampu, Auditory Terang) (421 frames | 7.02s)
# ------------------------------------------------------------------------------
def build_S15():
    tf = 421
    init_shot_scene("S15", tf, world_color=(0.010, 0.015, 0.028, 1.0), world_str=0.35, exposure=0.15)
    append_collections(BRAIN_BLEND, ["Asset_Brain_Anatomy", "Lighting_ScienceStudio"])
    polish_brain_ear_props()

    col = bpy.data.collections.new("Shot_S15_Cam")
    bpy.context.scene.collection.children.link(col)

    # Prefrontal (Logic) turns OFF (2.2 -> 0.05) at 1.5s-3.0s
    mat_pf = bpy.data.materials.get("Mat_ZonePrefrontal")
    if mat_pf and mat_pf.use_nodes:
        inp = mat_pf.node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"]
        for sec, val in ((0.0, 2.2), (1.4, 2.2), (2.8, 0.05), (7.0, 0.05)):
            inp.default_value = val
            inp.keyframe_insert("default_value", frame=f_at(sec, tf))

    # Auditory Cortex flares UP (1.2 -> 4.2) at 3.5s-6.0s
    mat_aud = bpy.data.materials.get("Mat_ZoneAuditory")
    if mat_aud and mat_aud.use_nodes:
        inp = mat_aud.node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"]
        for sec, val in ((0.0, 1.0), (3.2, 1.2), (4.6, 4.2), (7.0, 3.8)):
            inp.default_value = val
            inp.keyframe_insert("default_value", frame=f_at(sec, tf))

    cam, tgt = make_tracked_cam("Cam_S15", col, lens=44.0, fstop=3.5)
    tgt.location = (0.0, -0.05, 0.0)
    cam.location = (-0.58, -1.08, 0.25)
    cam.keyframe_insert("location", frame=1)
    cam.location = (0.78, -0.88, 0.20)
    cam.keyframe_insert("location", frame=tf)

    save_and_render_qa("S15", tf)


# ------------------------------------------------------------------------------
# S16: Microscopic Fly-Through Memory Leak (359 frames | 5.98s)
# ------------------------------------------------------------------------------
def build_S16():
    tf = 359
    init_shot_scene("S16", tf, world_color=(0.012, 0.018, 0.036, 1.0), world_str=0.42, exposure=0.18)
    append_collections(BRAIN_BLEND, ["Asset_Brain_Anatomy", "Asset_Ear_Anatomy", "Asset_SoundWaves", "Lighting_ScienceStudio"])
    polish_brain_ear_props()

    col = bpy.data.collections.new("Shot_S16_Cam")
    bpy.context.scene.collection.children.link(col)

    # Animate Memory Sparks surging out from Auditory Cortex toward Ear
    for i in range(5):
        sp = bpy.data.objects.get(f"Memory_Spark_{i:02d}")
        if sp:
            orig = sp.location.copy()
            sp.keyframe_insert("location", frame=1)
            sp.location = (orig.x + 0.42, orig.y, orig.z + (i - 2) * 0.02)
            sp.keyframe_insert("location", frame=tf)

    cam, tgt = make_tracked_cam("Cam_S16", col, lens=42.0, fstop=3.0)
    tgt.location = (0.28, 0.0, 0.0)
    tgt.keyframe_insert("location", frame=1)
    tgt.location = (0.68, 0.0, 0.0)
    tgt.keyframe_insert("location", frame=tf)

    cam.location = (0.22, -0.68, 0.14)
    cam.keyframe_insert("location", frame=1)
    cam.location = (0.85, -0.62, 0.10)
    cam.keyframe_insert("location", frame=tf)

    save_and_render_qa("S16", tf)


# ------------------------------------------------------------------------------
# S17: Klimaks Extreme Close-Up -> Snap Zoom-Out ("INNAMAA SYUDUDUU!!") (270 f)
# Local peak beat: F: 171 - 257 (2.85s - 4.28s)
# ------------------------------------------------------------------------------
def build_S17():
    tf = 270
    init_shot_scene("S17", tf, exposure=0.30)
    append_collections(ROOM_BLEND, ["Set_Kamar_Arsitektur", "Set_Kamar_Furnitur", "Hero_Kipas_Angin", "Lighting_Setup"])
    append_collections(CHAR_BLEND, ["Asset_CharacterBody", "Asset_CharacterHands"])
    setup_fan_spin(tf)

    col = bpy.data.collections.new("Shot_S17_Elements")
    bpy.context.scene.collection.children.link(col)

    char_root = bpy.data.objects.get("Character_Root")
    brow_l = bpy.data.objects.get("Char_Brow_L")
    brow_r = bpy.data.objects.get("Char_Brow_R")
    sh_l = bpy.data.objects.get("Char_Shoulder_L")
    sh_r = bpy.data.objects.get("Char_Shoulder_R")

    # Starts lying down -> SNAPS upright startled right at F:171 ("INNAMAA SYUDUDUU!!")
    if char_root:
        char_root.location = (-0.52, 0.56, 0.56)
        char_root.rotation_euler = (math.radians(-78.0), 0.0, 0.0)
        char_root.keyframe_insert("location", frame=1)
        char_root.keyframe_insert("rotation_euler", frame=1)
        char_root.keyframe_insert("location", frame=165)
        char_root.keyframe_insert("rotation_euler", frame=165)

        char_root.location = (-0.42, 0.95, 0.25)
        char_root.rotation_euler = (math.radians(-10.0), 0.0, math.radians(-18.0))
        char_root.keyframe_insert("location", frame=185)
        char_root.keyframe_insert("rotation_euler", frame=185)

    for sh, sx in ((sh_l, -1.0), (sh_r, 1.0)):
        if sh:
            sh.rotation_euler = (math.radians(-20), 0, 0)
            sh.keyframe_insert("rotation_euler", frame=165)
            sh.rotation_euler = (math.radians(-85), math.radians(sx * -25), math.radians(sx * 18))
            sh.keyframe_insert("rotation_euler", frame=185)

    for brow, sx in ((brow_l, -1.0), (brow_r, 1.0)):
        if brow:
            z0 = brow.location.z
            brow.location.z = z0
            brow.keyframe_insert("location", frame=165)
            brow.location.z = z0 + 0.032
            brow.rotation_euler.y = math.radians(sx * 16)
            brow.keyframe_insert("location", frame=182)
            brow.keyframe_insert("rotation_euler", frame=182)

    # Face fill light
    f_d = bpy.data.lights.new("Light_S17_Face", type="AREA")
    f_d.energy = 15.0
    f_d.color = (0.95, 0.90, 0.85)
    f_d.size = 0.8
    f_o = bpy.data.objects.new("Light_S17_Face", f_d)
    f_o.location = (-0.05, -0.25, 1.65)
    f_o.rotation_euler = (Vector((-0.42, 0.95, 1.45)) - f_o.location).to_track_quat("-Z", "Y").to_euler()
    col.objects.link(f_o)

    cam, tgt = make_tracked_cam("Cam_S17", col, lens=44.0, fstop=3.2)
    tgt.location = (-0.52, 1.86, 0.88)
    tgt.keyframe_insert("location", frame=165)
    tgt.location = (-0.42, 0.95, 1.48)
    tgt.keyframe_insert("location", frame=185)

    # Extreme close-up on ear/face -> snap zoom-out on beat!
    cam.location = (-0.15, 1.55, 1.18)
    cam.keyframe_insert("location", frame=1)
    cam.location = (-0.22, 1.62, 1.10)
    cam.keyframe_insert("location", frame=165)
    cam.location = (0.15, -0.25, 1.52)
    cam.keyframe_insert("location", frame=188)
    cam.location = (0.18, -0.35, 1.54)
    cam.keyframe_insert("location", frame=tf)

    save_and_render_qa("S17", tf)


# ------------------------------------------------------------------------------
# S18: Medium Two-Shot Lega + Menoleh ke Kipas Angin (286 frames | 4.77s)
# ------------------------------------------------------------------------------
def build_S18():
    tf = 286
    init_shot_scene("S18", tf, exposure=0.25)
    append_collections(ROOM_BLEND, ["Set_Kamar_Arsitektur", "Set_Kamar_Furnitur", "Hero_Kipas_Angin", "Lighting_Setup"])
    append_collections(CHAR_BLEND, ["Asset_CharacterBody", "Asset_CharacterHands"])
    setup_fan_spin(tf)

    col = bpy.data.collections.new("Shot_S18_Elements")
    bpy.context.scene.collection.children.link(col)

    char_root = bpy.data.objects.get("Character_Root")
    hips = bpy.data.objects.get("Char_Hips_Pivot")
    leg_l = bpy.data.objects.get("Char_Leg_Pivot_L")
    leg_r = bpy.data.objects.get("Char_Leg_Pivot_R")
    head = bpy.data.objects.get("Char_Head_Pivot")

    if char_root:
        char_root.location = (0.20, 0.95, 0.05)
        char_root.rotation_euler = (0, 0, math.radians(-38))
    if hips:
        hips.location.z = 0.56
    if leg_l:
        leg_l.rotation_euler = (math.radians(-78), 0, 0)
    if leg_r:
        leg_r.rotation_euler = (math.radians(-78), 0, 0)

    # Relieved head shake looking at spinning fan
    if head:
        head.rotation_euler = (0, 0, math.radians(22))
        head.keyframe_insert("rotation_euler", frame=1)
        head.rotation_euler = (0, 0, math.radians(10))
        head.keyframe_insert("rotation_euler", frame=f_at(2.0, tf))
        head.rotation_euler = (0, 0, math.radians(24))
        head.keyframe_insert("rotation_euler", frame=f_at(3.5, tf))
        head.rotation_euler = (0, 0, math.radians(14))
        head.keyframe_insert("rotation_euler", frame=tf)

    cam, tgt = make_tracked_cam("Cam_S18", col, lens=34.0, fstop=4.0)
    tgt.location = (0.68, 0.65, 1.05)
    cam.location = (-0.55, -0.85, 1.28)
    cam.keyframe_insert("location", frame=1)
    cam.location = (-0.42, -0.68, 1.24)
    cam.keyframe_insert("location", frame=tf)

    save_and_render_qa("S18", tf)


# ------------------------------------------------------------------------------
# S19: Warm Pullback Ending — Tidur Nyenyak (422 frames | 7.03s)
# ------------------------------------------------------------------------------
def build_S19():
    tf = 422
    init_shot_scene("S19", tf, exposure=0.28)
    append_collections(ROOM_BLEND, ["Set_Kamar_Arsitektur", "Set_Kamar_Furnitur", "Hero_Kipas_Angin", "Lighting_Setup"])
    append_collections(CHAR_BLEND, ["Asset_CharacterBody", "Asset_CharacterHands"])
    setup_fan_spin(tf)

    col = bpy.data.collections.new("Shot_S19_Elements")
    bpy.context.scene.collection.children.link(col)

    # Warm up bedside lamp slightly for cozy resolution
    lamp = bpy.data.lights.get("Light_Bedside_Warm")
    if lamp:
        lamp.energy = 36.0

    char_root = bpy.data.objects.get("Character_Root")
    eye_l = bpy.data.objects.get("Char_Eye_L")
    eye_r = bpy.data.objects.get("Char_Eye_R")
    sh_l = bpy.data.objects.get("Char_Shoulder_L")
    sh_r = bpy.data.objects.get("Char_Shoulder_R")

    if char_root:
        char_root.location = (-0.52, 0.56, 0.56)
        char_root.rotation_euler = (math.radians(-78.0), 0.0, 0.0)
    if sh_l:
        sh_l.rotation_euler = (math.radians(-16), math.radians(-10), math.radians(8))
    if sh_r:
        sh_r.rotation_euler = (math.radians(-16), math.radians(10), math.radians(-8))
    for eye in (eye_l, eye_r):
        if eye:
            eye.scale = (1.0, 1.0, 0.16)

    cam, tgt = make_tracked_cam("Cam_S19", col, lens=32.0, fstop=4.0)
    tgt.location = (-0.42, 1.55, 0.85)
    cam.location = (-0.15, 0.95, 1.48)
    cam.keyframe_insert("location", frame=1)
    cam.location = (0.35, -1.55, 1.62)
    cam.keyframe_insert("location", frame=tf)

    save_and_render_qa("S19", tf)


def main():
    build_S14()
    build_S15()
    build_S16()
    build_S17()
    build_S18()
    build_S19()
    print("\n=== BATCH 3 (S14 - S19) SELESAI ===")


if __name__ == "__main__":
    main()
