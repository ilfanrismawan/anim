"""
build_shots_S08_S13.py
Batch 2 — Build & QA 5-Frame untuk Shot S08 s/d S13 (Proyek: D:\Anim\video\panggilan-nama)
Termasuk:
  - S08: Bullet-Time Orbit (Cocktail Party Effect — Karakter di tengah siluet keramaian + gelombang emas)
  - S09: Match-Cut Pullback ke Kamar Sepi
  - S10: Macro Rack-Focus Kipas Angin Berputar + Gelombang White Noise
  - S11: Signal-Follow Camera mengikuti gelombang acak ke telinga
  - S12: Deadpan Cut ("SAYYARATI LAUNUHA AZRAQU!")
  - S13: Inside-Object POV Cochlea -> Otak (gelombang acak jadi pola emas)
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


def make_emissive_ring(name, loc, radius, col, color, strength=2.0, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(
        major_radius=radius, minor_radius=0.008, major_segments=32, minor_segments=10,
        location=loc, rotation=rot
    )
    obj = bpy.context.active_object
    obj.name = name
    mat = bpy.data.materials.new(f"Mat_{name}")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Emission Color"].default_value = color
    bsdf.inputs["Emission Strength"].default_value = strength
    obj.data.materials.append(mat)
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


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
# S08: Bullet-Time Orbit Cocktail Party Effect (404 frames | 6.73s)
# ------------------------------------------------------------------------------
def build_S08():
    tf = 404
    init_shot_scene("S08", tf, world_color=(0.015, 0.020, 0.036, 1.0), world_str=0.45, exposure=0.22)
    append_collections(CHAR_BLEND, ["Asset_CharacterBody", "Asset_CharacterHands", "Asset_CrowdSilhouette", "QA_Studio_Lighting"])

    col = bpy.data.collections.new("Shot_S08_Elements")
    bpy.context.scene.collection.children.link(col)

    # Duplicate crowd silhouettes in a ring around main character
    crowd_base = bpy.data.objects.get("Char_Crowd_Silhouette_Root")
    if crowd_base:
        crowd_base.location = (1.35, 0.85, 0.0)
        crowd_base.rotation_euler = (0, 0, math.radians(-125))
        positions = [
            (-1.35, 0.90, 130),
            (-1.55, -0.35, 75),
            (1.50, -0.40, -70),
            (-0.65, 1.55, 165),
            (0.75, 1.50, -165),
        ]
        for idx, (cx, cy, rot_z) in enumerate(positions):
            new_root = bpy.data.objects.new(f"Crowd_Copy_{idx}", None)
            new_root.location = (cx, cy, 0.0)
            new_root.rotation_euler = (0, 0, math.radians(rot_z))
            col.objects.link(new_root)
            for child in crowd_base.children:
                dup = child.copy()
                dup.parent = new_root
                col.objects.link(dup)

    # Golden signal ring flying from right-back crowd directly to character's ear
    ring = make_emissive_ring("Gold_Name_Pulse", (1.2, 0.6, 1.38), 0.14, col, (1.0, 0.80, 0.22, 1.0), strength=3.0, rot=(0, math.radians(90), 0))
    ring.location = (1.35, 0.65, 1.38)
    ring.scale = (1.0, 1.0, 1.0)
    ring.keyframe_insert("location", frame=f_at(2.5, tf))
    ring.keyframe_insert("scale", frame=f_at(2.5, tf))

    ring.location = (0.18, 0.02, 1.38)
    ring.scale = (0.35, 0.35, 0.35)
    ring.keyframe_insert("location", frame=f_at(5.0, tf))
    ring.keyframe_insert("scale", frame=f_at(5.0, tf))

    # Character turns head alert when golden wave arrives
    head = bpy.data.objects.get("Char_Head_Pivot")
    if head:
        head.rotation_euler = (0, 0, 0)
        head.keyframe_insert("rotation_euler", frame=f_at(4.6, tf))
        head.rotation_euler = (0, 0, math.radians(38))
        head.keyframe_insert("rotation_euler", frame=f_at(5.3, tf))

    cam, tgt = make_tracked_cam("Cam_S08", col, lens=36.0, fstop=3.5)
    tgt.location = (0.0, 0.0, 1.15)
    cam.location = (-1.65, -2.15, 1.45)
    cam.keyframe_insert("location", frame=1)
    cam.location = (0.0, -2.35, 1.38)
    cam.keyframe_insert("location", frame=f_at(3.4, tf))
    cam.location = (1.45, -1.95, 1.42)
    cam.keyframe_insert("location", frame=tf)

    save_and_render_qa("S08", tf)


# ------------------------------------------------------------------------------
# S09: Match-Cut Pullback ke Kamar Tidur Sepi (383 frames | 6.38s)
# ------------------------------------------------------------------------------
def build_S09():
    tf = 383
    init_shot_scene("S09", tf, exposure=0.22)
    append_collections(ROOM_BLEND, ["Set_Kamar_Arsitektur", "Set_Kamar_Furnitur", "Hero_Kipas_Angin", "Lighting_Setup"])
    setup_fan_spin(tf)

    col = bpy.data.collections.new("Shot_S09_Cam")
    bpy.context.scene.collection.children.link(col)
    cam, tgt = make_tracked_cam("Cam_S09", col, lens=30.0, fstop=4.5)

    tgt.location = (-0.20, 1.15, 0.85)
    tgt.keyframe_insert("location", frame=1)
    tgt.location = (0.55, 0.75, 0.92)
    tgt.keyframe_insert("location", frame=tf)

    cam.location = (-0.35, -0.55, 1.18)
    cam.keyframe_insert("location", frame=1)
    cam.location = (-0.85, -1.85, 1.48)
    cam.keyframe_insert("location", frame=tf)

    save_and_render_qa("S09", tf)


# ------------------------------------------------------------------------------
# S10: Macro Rack-Focus Kipas Angin + Cincin White Noise (313 frames | 5.22s)
# ------------------------------------------------------------------------------
def build_S10():
    tf = 313
    init_shot_scene("S10", tf, exposure=0.25)
    append_collections(ROOM_BLEND, ["Set_Kamar_Arsitektur", "Set_Kamar_Furnitur", "Hero_Kipas_Angin", "Lighting_Setup"])
    setup_fan_spin(tf)

    col = bpy.data.collections.new("Shot_S10_Elements")
    bpy.context.scene.collection.children.link(col)

    # Expanding white-noise rings radiating from spinning fan toward bed
    for idx in range(3):
        ring = make_emissive_ring(
            f"Fan_Wave_Ring_{idx}", (1.05, 0.42, 1.08), 0.16, col,
            (0.65, 0.82, 1.0, 1.0), strength=1.8, rot=(math.radians(90), 0, math.radians(-121))
        )
        t0 = idx * 1.4
        ring.location = (1.12, 0.38, 1.08)
        ring.scale = (0.6, 0.6, 0.6)
        ring.keyframe_insert("location", frame=f_at(t0, tf))
        ring.keyframe_insert("scale", frame=f_at(t0, tf))

        ring.location = (0.35, 0.92, 1.08)
        ring.scale = (2.1, 2.1, 2.1)
        ring.keyframe_insert("location", frame=f_at(t0 + 2.2, tf))
        ring.keyframe_insert("scale", frame=f_at(t0 + 2.2, tf))

    cam, tgt = make_tracked_cam("Cam_S10", col, lens=48.0, fstop=2.8)
    tgt.location = (1.18, 0.35, 1.08)
    cam.location = (0.35, 0.95, 1.15)
    cam.keyframe_insert("location", frame=1)
    cam.location = (0.55, 0.82, 1.10)
    cam.keyframe_insert("location", frame=tf)

    save_and_render_qa("S10", tf)


# ------------------------------------------------------------------------------
# S11: Signal-Follow Camera Mengikuti Gelombang Acak ke Telinga (259 frames | 4.32s)
# ------------------------------------------------------------------------------
def build_S11():
    tf = 259
    init_shot_scene("S11", tf, world_color=(0.015, 0.022, 0.042, 1.0), world_str=0.45, exposure=0.18)
    append_collections(BRAIN_BLEND, ["Asset_Ear_Anatomy", "Asset_SoundWaves", "Lighting_ScienceStudio"])
    polish_brain_ear_props()

    col = bpy.data.collections.new("Shot_S11_Cam")
    bpy.context.scene.collection.children.link(col)

    # Animate jagged wave sliding into ear canal
    w_jag = bpy.data.objects.get("Wave_WhiteNoise_Jagged")
    if w_jag:
        w_jag.location.x = 0.35
        w_jag.keyframe_insert("location", frame=1)
        w_jag.location.x = -0.25
        w_jag.keyframe_insert("location", frame=tf)

    cam, tgt = make_tracked_cam("Cam_S11", col, lens=46.0, fstop=3.2)
    tgt.location = (1.15, 0.0, -0.02)
    tgt.keyframe_insert("location", frame=1)
    tgt.location = (0.62, 0.0, -0.02)
    tgt.keyframe_insert("location", frame=tf)

    cam.location = (1.65, -0.85, 0.14)
    cam.keyframe_insert("location", frame=1)
    cam.location = (0.95, -0.55, 0.08)
    cam.keyframe_insert("location", frame=tf)

    save_and_render_qa("S11", tf)


# ------------------------------------------------------------------------------
# S12: Deadpan Cut ("SAYYARATI LAUNUHA AZRAQU!") (198 frames | 3.30s)
# ------------------------------------------------------------------------------
def build_S12():
    tf = 198
    init_shot_scene("S12", tf, exposure=0.28)
    append_collections(ROOM_BLEND, ["Set_Kamar_Arsitektur", "Set_Kamar_Furnitur", "Hero_Kipas_Angin", "Lighting_Setup"])
    append_collections(CHAR_BLEND, ["Asset_CharacterBody", "Asset_CharacterHands"])
    setup_fan_spin(tf)

    col = bpy.data.collections.new("Shot_S12_Elements")
    bpy.context.scene.collection.children.link(col)

    char_root = bpy.data.objects.get("Character_Root")
    brow_l = bpy.data.objects.get("Char_Brow_L")
    brow_r = bpy.data.objects.get("Char_Brow_R")
    head = bpy.data.objects.get("Char_Head_Pivot")

    if char_root:
        char_root.location = (0.0, 0.35, 0.0)
        char_root.rotation_euler = (0, 0, 0)

    # Deadpan comedic one-eyebrow raise ("The Rock" brow raise)
    if brow_r:
        z0 = brow_r.location.z
        brow_r.location.z = z0
        brow_r.keyframe_insert("location", frame=1)
        brow_r.location.z = z0 + 0.028
        brow_r.rotation_euler.y = math.radians(14)
        brow_r.keyframe_insert("location", frame=f_at(0.55, tf))
        brow_r.keyframe_insert("rotation_euler", frame=f_at(0.55, tf))
    if brow_l:
        brow_l.rotation_euler.y = math.radians(-10)

    if head:
        head.rotation_euler = (0, math.radians(-4), 0)
        head.keyframe_insert("rotation_euler", frame=1)
        head.rotation_euler = (0, math.radians(5), 0)
        head.keyframe_insert("rotation_euler", frame=f_at(1.2, tf))

    # Crisp comedic front key light
    k_d = bpy.data.lights.new("Light_S12_Key", type="AREA")
    k_d.energy = 16.0
    k_d.color = (1.0, 0.95, 0.90)
    k_d.size = 0.7
    k_o = bpy.data.objects.new("Light_S12_Key", k_d)
    k_o.location = (-0.45, -0.75, 1.65)
    k_o.rotation_euler = (Vector((0.0, 0.35, 1.38)) - k_o.location).to_track_quat("-Z", "Y").to_euler()
    col.objects.link(k_o)

    cam, tgt = make_tracked_cam("Cam_S12", col, lens=55.0, fstop=2.8)
    tgt.location = (0.0, 0.35, 1.38)
    cam.location = (0.0, -0.58, 1.40)
    cam.keyframe_insert("location", frame=1)
    cam.location = (0.0, -0.46, 1.39)
    cam.keyframe_insert("location", frame=tf)

    save_and_render_qa("S12", tf)


# ------------------------------------------------------------------------------
# S13: Inside-Object POV Cochlea -> Otak (364 frames | 6.07s)
# ------------------------------------------------------------------------------
def build_S13():
    tf = 364
    init_shot_scene("S13", tf, world_color=(0.014, 0.020, 0.040, 1.0), world_str=0.45, exposure=0.16)
    append_collections(BRAIN_BLEND, ["Asset_Brain_Anatomy", "Asset_Ear_Anatomy", "Asset_SoundWaves", "Lighting_ScienceStudio"])
    polish_brain_ear_props()

    col = bpy.data.collections.new("Shot_S13_Cam")
    bpy.context.scene.collection.children.link(col)

    # Golden name wave pulses bright as camera moves from cochlea to auditory cortex
    mat_gold = bpy.data.materials.get("Mat_WaveGold")
    if mat_gold and mat_gold.use_nodes:
        inp = mat_gold.node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"]
        inp.default_value = 0.4
        inp.keyframe_insert("default_value", frame=1)
        inp.default_value = 3.6
        inp.keyframe_insert("default_value", frame=f_at(3.5, tf))

    cam, tgt = make_tracked_cam("Cam_S13", col, lens=44.0, fstop=3.2)
    tgt.location = (0.50, 0.0, -0.02)
    tgt.keyframe_insert("location", frame=1)
    tgt.location = (0.20, 0.0, -0.02)
    tgt.keyframe_insert("location", frame=tf)

    cam.location = (0.88, -0.82, 0.14)
    cam.keyframe_insert("location", frame=1)
    cam.location = (0.22, -0.95, 0.16)
    cam.keyframe_insert("location", frame=tf)

    save_and_render_qa("S13", tf)


def main():
    build_S08()
    build_S09()
    build_S10()
    build_S11()
    build_S12()
    build_S13()
    print("\n=== BATCH 2 (S08 - S13) SELESAI ===")


if __name__ == "__main__":
    main()
