"""
build_shots_S02_S07.py
Batch 1 — Build & QA 5-Frame untuk Shot S02 s/d S07 (Proyek: D:\Anim\video\panggilan-nama)
Setiap shot disimpan ke D:\Anim\video\panggilan-nama\shots\shot_SXX.blend (siap render final 1080x1920 60fps di Vast.ai)
dan menghasilkan 5-frame QA di D:\Anim\video\panggilan-nama\qa\tmp_SXX\.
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
USE_VOLUME_HAZE = False


def f_at(sec: float, max_f: int) -> int:
    return max(1, min(max_f, int(round(sec * FPS)) + 1))


def init_shot_scene(shot_id: str, total_frames: int, world_color=(0.015, 0.022, 0.042, 1.0), world_str=0.38, exposure=0.25):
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
    """Auto-fix prefrontal zone scale & ear canal alignment from Phase 2B QA."""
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

    # Save .blend with FULL 1080x1920 24-sample settings ready for Vast.ai final render
    scene.render.resolution_percentage = 100
    if hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = 24
    scene.render.filepath = os.path.join(PROJECT_DIR, "renders", shot_id, "frame_")
    blend_out = os.path.join(SHOTS_DIR, f"shot_{shot_id}.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_out)
    print(f"[SAVED Vast.ai Ready] {blend_out} ({total_frames} frames @ 60fps)")

    # Switch to fast 40% / 8-sample for 5-frame QA contact sheet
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
# S02: POV Whip-Pan ke Pintu Kamar (171 frames | 2.85s)
# ------------------------------------------------------------------------------
def build_S02():
    tf = 171
    init_shot_scene("S02", tf, exposure=0.20)
    append_collections(ROOM_BLEND, ["Set_Kamar_Arsitektur", "Set_Kamar_Furnitur", "Hero_Kipas_Angin", "Lighting_Setup"])
    setup_fan_spin(tf)

    col = bpy.data.collections.new("Shot_S02_Cam")
    bpy.context.scene.collection.children.link(col)
    cam, tgt = make_tracked_cam("Cam_S02", col, lens=34.0, fstop=4.0)

    # POV from bed looking straight ahead -> whip-pan right toward ajar door
    cam.location = (-0.42, 1.55, 1.08)
    cam.keyframe_insert("location", frame=1)
    cam.location = (0.15, 1.48, 1.12)
    cam.keyframe_insert("location", frame=tf)

    tgt.location = (-0.35, 0.20, 0.95)
    tgt.keyframe_insert("location", frame=1)
    tgt.location = (2.10, 1.25, 1.12)
    tgt.keyframe_insert("location", frame=f_at(0.65, tf))
    tgt.location = (2.25, 1.12, 1.10)
    tgt.keyframe_insert("location", frame=tf)

    save_and_render_qa("S02", tf)


# ------------------------------------------------------------------------------
# S03: Low-Angle Push-In Karakter Duduk di Pinggir Kasur (305 frames | 5.08s)
# ------------------------------------------------------------------------------
def build_S03():
    tf = 305
    init_shot_scene("S03", tf, exposure=0.25)
    append_collections(ROOM_BLEND, ["Set_Kamar_Arsitektur", "Set_Kamar_Furnitur", "Hero_Kipas_Angin", "Lighting_Setup"])
    append_collections(CHAR_BLEND, ["Asset_CharacterBody", "Asset_CharacterHands"])
    setup_fan_spin(tf)

    col = bpy.data.collections.new("Shot_S03_Elements")
    bpy.context.scene.collection.children.link(col)

    # Pose character sitting upright on edge of bed facing doorway (+X / -Y)
    char_root = bpy.data.objects.get("Character_Root")
    hips = bpy.data.objects.get("Char_Hips_Pivot")
    leg_l = bpy.data.objects.get("Char_Leg_Pivot_L")
    leg_r = bpy.data.objects.get("Char_Leg_Pivot_R")
    sh_l = bpy.data.objects.get("Char_Shoulder_L")
    sh_r = bpy.data.objects.get("Char_Shoulder_R")
    head = bpy.data.objects.get("Char_Head_Pivot")
    brow_l = bpy.data.objects.get("Char_Brow_L")
    brow_r = bpy.data.objects.get("Char_Brow_R")

    if char_root:
        char_root.location = (0.28, 1.05, 0.05)
        char_root.rotation_euler = (0.0, 0.0, math.radians(-52.0))
    if hips:
        hips.location.z = 0.56
    if leg_l:
        leg_l.rotation_euler = (math.radians(-78.0), 0.0, 0.0)
    if leg_r:
        leg_r.rotation_euler = (math.radians(-78.0), 0.0, 0.0)
    if sh_l:
        sh_l.rotation_euler = (math.radians(-42.0), math.radians(-18.0), math.radians(24.0))
    if sh_r:
        sh_r.rotation_euler = (math.radians(-42.0), math.radians(18.0), math.radians(-24.0))

    # Nervous head glance left-right
    if head:
        head.rotation_euler = (math.radians(4), 0, math.radians(-12))
        head.keyframe_insert("rotation_euler", frame=1)
        head.rotation_euler = (math.radians(2), 0, math.radians(16))
        head.keyframe_insert("rotation_euler", frame=f_at(2.5, tf))
        head.rotation_euler = (math.radians(5), 0, math.radians(-6))
        head.keyframe_insert("rotation_euler", frame=tf)

    # Worried eyebrows
    for brow, sx in ((brow_l, -1.0), (brow_r, 1.0)):
        if brow:
            brow.rotation_euler.y = math.radians(sx * -14.0)

    # Soft rim/key on sitting character
    f_d = bpy.data.lights.new("Light_S03_Fill", type="AREA")
    f_d.energy = 12.0
    f_d.color = (0.75, 0.85, 1.0)
    f_d.size = 0.8
    f_o = bpy.data.objects.new("Light_S03_Fill", f_d)
    f_o.location = (1.15, 0.15, 1.55)
    f_o.rotation_euler = (Vector((0.28, 1.05, 1.12)) - f_o.location).to_track_quat("-Z", "Y").to_euler()
    col.objects.link(f_o)

    cam, tgt = make_tracked_cam("Cam_S03", col, lens=38.0, fstop=3.2)
    tgt.location = (0.28, 1.05, 1.12)
    cam.location = (1.18, 0.05, 0.72)
    cam.keyframe_insert("location", frame=1)
    cam.location = (0.92, 0.35, 0.92)
    cam.keyframe_insert("location", frame=tf)

    save_and_render_qa("S03", tf)


# ------------------------------------------------------------------------------
# S04: X-Ray Reveal Otak Nge-Bug (286 frames | 4.77s)
# ------------------------------------------------------------------------------
def build_S04():
    tf = 286
    init_shot_scene("S04", tf, world_color=(0.012, 0.018, 0.036, 1.0), world_str=0.45, exposure=0.15)
    append_collections(BRAIN_BLEND, ["Asset_Brain_Anatomy", "Lighting_ScienceStudio"])
    polish_brain_ear_props()

    col = bpy.data.collections.new("Shot_S04_Cam")
    bpy.context.scene.collection.children.link(col)

    # Animate glitch flicker on Auditory Cortex emission
    mat_aud = bpy.data.materials.get("Mat_ZoneAuditory")
    if mat_aud and mat_aud.use_nodes:
        bsdf = mat_aud.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            inp = bsdf.inputs["Emission Strength"]
            for sec, val in ((0.0, 0.5), (0.8, 3.8), (1.0, 0.4), (1.6, 4.2), (1.9, 0.8), (3.0, 3.5), (4.7, 2.2)):
                inp.default_value = val
                inp.keyframe_insert("default_value", frame=f_at(sec, tf))

    brain_root = bpy.data.objects.get("Asset_Brain_Root")
    if brain_root:
        brain_root.rotation_euler = (0, 0, math.radians(-25))
        brain_root.keyframe_insert("rotation_euler", frame=1)
        brain_root.rotation_euler = (0, 0, math.radians(15))
        brain_root.keyframe_insert("rotation_euler", frame=tf)

    cam, tgt = make_tracked_cam("Cam_S04", col, lens=45.0, fstop=3.5)
    tgt.location = (0.0, 0.0, 0.0)
    cam.location = (-0.95, -1.55, 0.35)
    cam.keyframe_insert("location", frame=1)
    cam.location = (-0.42, -0.92, 0.18)
    cam.keyframe_insert("location", frame=tf)

    save_and_render_qa("S04", tf)


# ------------------------------------------------------------------------------
# S05: Orbit Medium Studio Otak (273 frames | 4.55s)
# ------------------------------------------------------------------------------
def build_S05():
    tf = 273
    init_shot_scene("S05", tf, world_color=(0.018, 0.026, 0.048, 1.0), world_str=0.55, exposure=0.15)
    append_collections(BRAIN_BLEND, ["Asset_Brain_Anatomy", "Lighting_ScienceStudio"])
    polish_brain_ear_props()

    col = bpy.data.collections.new("Shot_S05_Cam")
    bpy.context.scene.collection.children.link(col)

    brain_root = bpy.data.objects.get("Asset_Brain_Root")
    if brain_root:
        brain_root.rotation_euler = (0, 0, math.radians(15))
        brain_root.keyframe_insert("rotation_euler", frame=1)
        brain_root.rotation_euler = (0, 0, math.radians(115))
        brain_root.keyframe_insert("rotation_euler", frame=tf)

    cam, tgt = make_tracked_cam("Cam_S05", col, lens=42.0, fstop=4.0)
    tgt.location = (0.0, 0.0, 0.0)
    cam.location = (0.0, -1.25, 0.32)
    cam.keyframe_insert("location", frame=1)
    cam.location = (0.55, -1.15, 0.22)
    cam.keyframe_insert("location", frame=tf)

    save_and_render_qa("S05", tf)


# ------------------------------------------------------------------------------
# S06: Dual-Zone Highlight (Auditory Pareidolia vs Hypnagogik) (286 frames | 4.77s)
# ------------------------------------------------------------------------------
def build_S06():
    tf = 286
    init_shot_scene("S06", tf, world_color=(0.018, 0.026, 0.048, 1.0), world_str=0.55, exposure=0.15)
    append_collections(BRAIN_BLEND, ["Asset_Brain_Anatomy", "Lighting_ScienceStudio"])
    polish_brain_ear_props()

    col = bpy.data.collections.new("Shot_S06_Cam")
    bpy.context.scene.collection.children.link(col)

    # Alternate glow: Auditory (0-2.2s) -> Prefrontal (2.2-4.7s)
    mat_aud = bpy.data.materials.get("Mat_ZoneAuditory")
    mat_pf = bpy.data.materials.get("Mat_ZonePrefrontal")
    if mat_aud and mat_aud.use_nodes:
        inp = mat_aud.node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"]
        for sec, val in ((0.0, 3.2), (2.0, 3.2), (2.5, 0.4), (4.7, 0.4)):
            inp.default_value = val
            inp.keyframe_insert("default_value", frame=f_at(sec, tf))
    if mat_pf and mat_pf.use_nodes:
        inp = mat_pf.node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"]
        for sec, val in ((0.0, 0.3), (2.0, 0.3), (2.5, 3.0), (4.7, 3.0)):
            inp.default_value = val
            inp.keyframe_insert("default_value", frame=f_at(sec, tf))

    cam, tgt = make_tracked_cam("Cam_S06", col, lens=46.0, fstop=3.5)
    tgt.location = (0.18, 0.0, -0.02)
    tgt.keyframe_insert("location", frame=1)
    tgt.location = (0.0, -0.15, 0.02)
    tgt.keyframe_insert("location", frame=tf)

    cam.location = (0.85, -0.82, 0.18)
    cam.keyframe_insert("location", frame=1)
    cam.location = (-0.52, -1.08, 0.25)
    cam.keyframe_insert("location", frame=tf)

    save_and_render_qa("S06", tf)


# ------------------------------------------------------------------------------
# S07: Macro Ear Push-In (288 frames | 4.80s)
# ------------------------------------------------------------------------------
def build_S07():
    tf = 288
    init_shot_scene("S07", tf, world_color=(0.015, 0.022, 0.040, 1.0), world_str=0.45, exposure=0.18)
    append_collections(BRAIN_BLEND, ["Asset_Ear_Anatomy", "Asset_Brain_Anatomy", "Lighting_ScienceStudio"])
    polish_brain_ear_props()

    col = bpy.data.collections.new("Shot_S07_Cam")
    bpy.context.scene.collection.children.link(col)

    cam, tgt = make_tracked_cam("Cam_S07", col, lens=50.0, fstop=3.2)
    tgt.location = (0.68, 0.01, -0.02)
    cam.location = (1.35, -0.95, 0.15)
    cam.keyframe_insert("location", frame=1)
    cam.location = (0.98, -0.52, 0.06)
    cam.keyframe_insert("location", frame=tf)

    save_and_render_qa("S07", tf)


def main():
    build_S02()
    build_S03()
    build_S04()
    build_S05()
    build_S06()
    build_S07()
    print("\n=== BATCH 1 (S02 - S07) SELESAI ===")


if __name__ == "__main__":
    main()
