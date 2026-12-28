"""
patch_S03_S14_S18.py
Patch Cepat 3 Shot hasil QA (Proyek: D:\Anim\video\panggilan-nama):
  - S03: Putar sudut kamera ke front-3/4 agar wajah & alis cemas karakter terlihat jelas.
  - S14: Tambah soft face fill light agar ekspresi mata merem/ngantuk terbaca jelas (tidak terlalu gelap).
  - S18: Mundurkan kamera & lebarkan lensa (26mm) agar karakter & kipas angin masuk penuh di frame 9:16 tanpa terpotong tepi.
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

FPS = 60


def f_at(sec: float, max_f: int) -> int:
    return max(1, min(max_f, int(round(sec * FPS)) + 1))


def init_shot_scene(shot_id: str, total_frames: int, exposure=0.28):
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
    bg.inputs["Color"].default_value = (0.015, 0.022, 0.042, 1.0)
    bg.inputs["Strength"].default_value = 0.40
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


def make_tracked_cam(name: str, col, lens=34.0, fstop=3.5):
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
    print(f"[PATCHED Vast.ai Ready] {blend_out}")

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
# PATCH S03: Front-3/4 Low-Angle Push-In (wajah & alis cemas terlihat jelas)
# ------------------------------------------------------------------------------
def patch_S03():
    tf = 305
    init_shot_scene("S03", tf, exposure=0.28)
    append_collections(ROOM_BLEND, ["Set_Kamar_Arsitektur", "Set_Kamar_Furnitur", "Hero_Kipas_Angin", "Lighting_Setup"])
    append_collections(CHAR_BLEND, ["Asset_CharacterBody", "Asset_CharacterHands"])
    setup_fan_spin(tf)

    col = bpy.data.collections.new("Shot_S03_Elements")
    bpy.context.scene.collection.children.link(col)

    char_root = bpy.data.objects.get("Character_Root")
    hips = bpy.data.objects.get("Char_Hips_Pivot")
    leg_l = bpy.data.objects.get("Char_Leg_Pivot_L")
    leg_r = bpy.data.objects.get("Char_Leg_Pivot_R")
    sh_l = bpy.data.objects.get("Char_Shoulder_L")
    sh_r = bpy.data.objects.get("Char_Shoulder_R")
    head = bpy.data.objects.get("Char_Head_Pivot")
    brow_l = bpy.data.objects.get("Char_Brow_L")
    brow_r = bpy.data.objects.get("Char_Brow_R")

    # Face slightly toward camera (-Y, +X)
    if char_root:
        char_root.location = (0.12, 1.05, 0.05)
        char_root.rotation_euler = (0.0, 0.0, math.radians(-18.0))
    if hips:
        hips.location.z = 0.56
    if leg_l:
        leg_l.rotation_euler = (math.radians(-78.0), 0.0, 0.0)
    if leg_r:
        leg_r.rotation_euler = (math.radians(-78.0), 0.0, 0.0)
    if sh_l:
        sh_l.rotation_euler = (math.radians(-35.0), math.radians(-16.0), math.radians(18.0))
    if sh_r:
        sh_r.rotation_euler = (math.radians(-35.0), math.radians(16.0), math.radians(-18.0))

    if head:
        head.rotation_euler = (math.radians(3), 0, math.radians(-10))
        head.keyframe_insert("rotation_euler", frame=1)
        head.rotation_euler = (math.radians(2), 0, math.radians(14))
        head.keyframe_insert("rotation_euler", frame=f_at(2.5, tf))
        head.rotation_euler = (math.radians(4), 0, math.radians(-4))
        head.keyframe_insert("rotation_euler", frame=tf)

    for brow, sx in ((brow_l, -1.0), (brow_r, 1.0)):
        if brow:
            brow.rotation_euler.y = math.radians(sx * -14.0)

    f_d = bpy.data.lights.new("Light_S03_FaceKey", type="AREA")
    f_d.energy = 14.0
    f_d.color = (0.80, 0.88, 1.0)
    f_d.size = 0.75
    f_o = bpy.data.objects.new("Light_S03_FaceKey", f_d)
    f_o.location = (0.65, -0.15, 1.55)
    f_o.rotation_euler = (Vector((0.12, 1.05, 1.18)) - f_o.location).to_track_quat("-Z", "Y").to_euler()
    col.objects.link(f_o)

    cam, tgt = make_tracked_cam("Cam_S03", col, lens=38.0, fstop=3.2)
    tgt.location = (0.12, 1.05, 1.16)
    cam.location = (0.58, -0.35, 0.92)
    cam.keyframe_insert("location", frame=1)
    cam.location = (0.42, -0.02, 1.05)
    cam.keyframe_insert("location", frame=tf)

    save_and_render_qa("S03", tf)


# ------------------------------------------------------------------------------
# PATCH S14: Tambah Soft Face Fill agar mata mengantuk terbaca jelas
# ------------------------------------------------------------------------------
def patch_S14():
    tf = 371
    init_shot_scene("S14", tf, exposure=0.35)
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

    for eye in (eye_l, eye_r):
        if not eye:
            continue
        eye.scale = (1.0, 1.0, 1.0)
        eye.keyframe_insert("scale", frame=1)
        eye.scale = (1.0, 1.0, 0.18)
        eye.keyframe_insert("scale", frame=f_at(4.5, tf))

    # Added soft cool-warm moonlight fill on sleepy face
    f_d = bpy.data.lights.new("Light_S14_FaceFill", type="AREA")
    f_d.energy = 11.5
    f_d.color = (0.78, 0.86, 1.0)
    f_d.size = 0.65
    f_o = bpy.data.objects.new("Light_S14_FaceFill", f_d)
    f_o.location = (-0.95, 1.30, 1.55)
    f_o.rotation_euler = (Vector((-0.52, 1.88, 0.88)) - f_o.location).to_track_quat("-Z", "Y").to_euler()
    col.objects.link(f_o)

    cam, tgt = make_tracked_cam("Cam_S14", col, lens=42.0, fstop=3.2)
    tgt.location = (-0.52, 1.86, 0.88)
    cam.location = (-0.12, 1.25, 1.55)
    cam.keyframe_insert("location", frame=1)
    cam.location = (-0.28, 1.48, 1.38)
    cam.keyframe_insert("location", frame=tf)

    save_and_render_qa("S14", tf)


# ------------------------------------------------------------------------------
# PATCH S18: Wider 26mm Framing agar Karakter & Kipas Masuk Penuh di Frame 9:16
# ------------------------------------------------------------------------------
def patch_S18():
    tf = 286
    init_shot_scene("S18", tf, exposure=0.28)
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
        char_root.location = (0.18, 0.98, 0.05)
        char_root.rotation_euler = (0, 0, math.radians(-32))
    if hips:
        hips.location.z = 0.56
    if leg_l:
        leg_l.rotation_euler = (math.radians(-78), 0, 0)
    if leg_r:
        leg_r.rotation_euler = (math.radians(-78), 0, 0)

    if head:
        head.rotation_euler = (0, 0, math.radians(22))
        head.keyframe_insert("rotation_euler", frame=1)
        head.rotation_euler = (0, 0, math.radians(10))
        head.keyframe_insert("rotation_euler", frame=f_at(2.0, tf))
        head.rotation_euler = (0, 0, math.radians(24))
        head.keyframe_insert("rotation_euler", frame=f_at(3.5, tf))
        head.rotation_euler = (0, 0, math.radians(14))
        head.keyframe_insert("rotation_euler", frame=tf)

    # Pull back + 26mm lens so both sitting character and standing fan stay comfortably inside 9:16
    cam, tgt = make_tracked_cam("Cam_S18", col, lens=26.0, fstop=4.0)
    tgt.location = (0.62, 0.65, 1.02)
    cam.location = (-0.85, -1.65, 1.38)
    cam.keyframe_insert("location", frame=1)
    cam.location = (-0.68, -1.38, 1.32)
    cam.keyframe_insert("location", frame=tf)

    save_and_render_qa("S18", tf)


def main():
    patch_S03()
    patch_S14()
    patch_S18()
    print("\n=== PATCH S03, S14, S18 SELESAI ===")


if __name__ == "__main__":
    main()
