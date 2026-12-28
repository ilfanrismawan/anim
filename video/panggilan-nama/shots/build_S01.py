"""
build_S01.py (v3 — Clean framing: arms low on chest, head turns +Z toward door/camera)
Fase 3 — Shot S01: Hook 0-2 Detik (Karakter rebahan main HP, tiba-tiba kaget dengar panggilan nama)
Proyek: D:\Anim\video\panggilan-nama
Frame Range: 0001 - 0349 (0.000s - 5.810s @ 60 FPS)
Standar: Blender 5.2+ Eevee | 1080x1920 (9:16) | 60 FPS | AgX | USE_VOLUME_HAZE = False
"""

import math
import os
import sys
import bpy
from mathutils import Vector

PROJECT_DIR = r"D:\Anim\video\panggilan-nama"
ASSETS_DIR = os.path.join(PROJECT_DIR, "assets")
SHOTS_DIR = os.path.join(PROJECT_DIR, "shots")
QA_DIR = os.path.join(PROJECT_DIR, "qa", "tmp_S01")
RENDER_DIR = os.path.join(PROJECT_DIR, "renders", "S01")

ROOM_BLEND = os.path.join(ASSETS_DIR, "kamar_kipas_set.blend")
CHAR_BLEND = os.path.join(ASSETS_DIR, "characters_library.blend")
SHOT_BLEND_OUT = os.path.join(SHOTS_DIR, "shot_S01.blend")

FPS = 60
START_FRAME = 1
END_FRAME = 349  # 5.810s @ 60fps
USE_VOLUME_HAZE = False


def f_at(sec: float) -> int:
    return max(START_FRAME, min(END_FRAME, int(round(sec * FPS)) + 1))


def ensure_dirs(render_final: bool):
    os.makedirs(SHOTS_DIR, exist_ok=True)
    os.makedirs(QA_DIR, exist_ok=True)
    if render_final:
        os.makedirs(RENDER_DIR, exist_ok=True)
    else:
        for fn in os.listdir(QA_DIR):
            if fn.lower().endswith(".png"):
                try:
                    os.remove(os.path.join(QA_DIR, fn))
                except OSError:
                    pass


def append_collections(blend_path: str, col_names: list):
    if not os.path.exists(blend_path):
        raise FileNotFoundError(f"Asset blend tidak ditemukan: {blend_path}")
    with bpy.data.libraries.load(blend_path, link=False) as (data_from, data_to):
        data_to.collections = [c for c in col_names if c in data_from.collections]
    for col in data_to.collections:
        if col and col.name not in bpy.context.scene.collection.children:
            bpy.context.scene.collection.children.link(col)


def setup_scene(render_final: bool):
    scene = bpy.context.scene
    for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            scene.render.engine = eng
            break
        except Exception:
            continue

    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.resolution_percentage = 100 if render_final else 40
    scene.render.fps = FPS
    scene.render.fps_base = 1.0
    scene.frame_start = START_FRAME
    scene.frame_end = END_FRAME
    scene.render.image_settings.file_format = "PNG"

    if hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = 24 if render_final else 8
    if hasattr(scene.eevee, "use_gtao"):
        scene.eevee.use_gtao = True

    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = 0.30

    world = bpy.data.worlds.new("World_S01")
    scene.world = world
    if world.node_tree is None:
        world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.015, 0.022, 0.042, 1.0)
    bg.inputs["Strength"].default_value = 0.38
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def build_smartphone_prop(col):
    """Stylized smartphone with OLED anti-glare screen (Plane, Emission 1.6, no glare)."""
    root = bpy.data.objects.new("Prop_Smartphone_Root", None)
    col.objects.link(root)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0))
    body = bpy.context.active_object
    body.name = "Phone_Body"
    body.scale = (0.072, 0.008, 0.148)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    mod = body.modifiers.new("Bevel", "BEVEL")
    mod.width = 0.004
    mod.segments = 2

    mat_body = bpy.data.materials.new("Mat_PhoneBody")
    mat_body.use_nodes = True
    bsdf = mat_body.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.08, 0.09, 0.11, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.85
    bsdf.inputs["Roughness"].default_value = 0.30
    body.data.materials.append(mat_body)
    for c in list(body.users_collection):
        c.objects.unlink(body)
    col.objects.link(body)
    body.parent = root

    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.0, -0.0046, 0.0), rotation=(math.radians(90), 0, 0))
    scr = bpy.context.active_object
    scr.name = "Phone_Screen_OLED"
    scr.scale = (0.066, 0.140, 1.0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

    mat_scr = bpy.data.materials.new("Mat_PhoneOLED")
    mat_scr.use_nodes = True
    bsdf_s = mat_scr.node_tree.nodes.get("Principled BSDF")
    bsdf_s.inputs["Base Color"].default_value = (0.0, 0.0, 0.0, 1.0)
    bsdf_s.inputs["Roughness"].default_value = 0.25
    if "Specular IOR Level" in bsdf_s.inputs:
        bsdf_s.inputs["Specular IOR Level"].default_value = 0.02
    if "Coat Weight" in bsdf_s.inputs:
        bsdf_s.inputs["Coat Weight"].default_value = 0.0
    bsdf_s.inputs["Emission Color"].default_value = (0.55, 0.78, 1.0, 1.0)
    bsdf_s.inputs["Emission Strength"].default_value = 1.6
    scr.data.materials.append(mat_scr)
    for c in list(scr.users_collection):
        c.objects.unlink(scr)
    col.objects.link(scr)
    scr.parent = root

    gl_d = bpy.data.lights.new("Light_Phone_Glow", type="AREA")
    gl_d.energy = 3.2
    gl_d.color = (0.62, 0.82, 1.0)
    gl_d.size = 0.14
    gl_o = bpy.data.objects.new("Light_Phone_Glow", gl_d)
    gl_o.location = (0.0, -0.02, 0.0)
    gl_o.rotation_euler = (math.radians(-90), 0, 0)
    gl_o.visible_camera = False
    gl_o.visible_glossy = False
    col.objects.link(gl_o)
    gl_o.parent = root

    return root


def animate_shot_s01():
    # 1. Rotate Hero Fan toward bed (-121 deg) & spin 60 FPS
    fan_root = bpy.data.objects.get("Hero_Kipas_Root")
    if fan_root:
        fan_root.rotation_euler = (0.0, 0.0, math.radians(-121.0))

    blade_piv = bpy.data.objects.get("Fan_Blade_Pivot")
    if blade_piv:
        blade_piv.animation_data_clear()
        blade_piv.rotation_euler = (0.0, 0.0, 0.0)
        blade_piv.keyframe_insert("rotation_euler", frame=START_FRAME)
        blade_piv.rotation_euler = (0.0, math.radians(360.0 * 18.0), 0.0)
        blade_piv.keyframe_insert("rotation_euler", frame=END_FRAME)

    # 2. Pose Character SUPINE (face-up) on pillow
    char_root = bpy.data.objects.get("Character_Root")
    head_piv = bpy.data.objects.get("Char_Head_Pivot")
    brow_l = bpy.data.objects.get("Char_Brow_L")
    brow_r = bpy.data.objects.get("Char_Brow_R")
    sh_l = bpy.data.objects.get("Char_Shoulder_L")
    sh_r = bpy.data.objects.get("Char_Shoulder_R")

    if char_root:
        char_root.location = (-0.52, 0.56, 0.56)
        char_root.rotation_euler = (math.radians(-78.0), 0.0, math.radians(0.0))

    # Keep arms LOW & relaxed near chest/stomach so they NEVER block the face!
    if sh_l:
        sh_l.rotation_euler = (math.radians(-28.0), math.radians(-14.0), math.radians(12.0))
    if sh_r:
        sh_r.rotation_euler = (math.radians(-28.0), math.radians(14.0), math.radians(-12.0))

    # Add Smartphone prop held low near chest so screen glow lights the face cleanly
    col_s01 = bpy.data.collections.new("Shot_S01_Elements")
    bpy.context.scene.collection.children.link(col_s01)
    phone = build_smartphone_prop(col_s01)

    phone.location = (-0.52, 1.38, 0.90)
    phone.rotation_euler = (math.radians(-125.0), 0.0, math.radians(0.0))
    phone.keyframe_insert("location", frame=f_at(0.0))
    phone.keyframe_insert("location", frame=f_at(1.50))

    # Lowers onto chest when startled at 1.6s
    phone.location = (-0.52, 1.34, 0.82)
    phone.keyframe_insert("location", frame=f_at(2.00))
    phone.keyframe_insert("location", frame=f_at(5.80))

    # Head animation: looking at phone -> quick startled turn (+Z local = toward +X door & camera!)
    if head_piv:
        head_piv.rotation_euler = (math.radians(-6.0), 0.0, math.radians(0.0))
        head_piv.keyframe_insert("rotation_euler", frame=f_at(0.0))
        head_piv.keyframe_insert("rotation_euler", frame=f_at(1.48))

        # Snap turn toward door (+X world = +Z local yaw)
        head_piv.rotation_euler = (math.radians(-2.0), 0.0, math.radians(44.0))
        head_piv.keyframe_insert("rotation_euler", frame=f_at(1.88))

        # Tense hold looking toward doorway
        head_piv.rotation_euler = (math.radians(-2.0), 0.0, math.radians(48.0))
        head_piv.keyframe_insert("rotation_euler", frame=f_at(5.80))

    # Eyebrows animation: relaxed -> startled raised high at 1.50s-1.85s
    for brow, sx in ((brow_l, -1.0), (brow_r, 1.0)):
        if not brow:
            continue
        base_z = brow.location.z
        brow.location.z = base_z
        brow.keyframe_insert("location", frame=f_at(0.0))
        brow.keyframe_insert("location", frame=f_at(1.45))

        brow.location.z = base_z + 0.026
        brow.rotation_euler.y = math.radians(sx * 12.0)
        brow.keyframe_insert("location", frame=f_at(1.78))
        brow.keyframe_insert("rotation_euler", frame=f_at(1.78))

        brow.location.z = base_z + 0.022
        brow.keyframe_insert("location", frame=f_at(5.80))

    # Soft Face Key/Rim Fill so clay face & expressions read clearly in dark bedroom
    face_d = bpy.data.lights.new("Light_S01_FaceFill", type="AREA")
    face_d.energy = 12.0
    face_d.color = (0.76, 0.86, 1.0)
    face_d.size = 0.65
    face_o = bpy.data.objects.new("Light_S01_FaceFill", face_d)
    face_o.location = (-0.95, 1.35, 1.55)
    face_o.rotation_euler = (Vector((-0.52, 1.88, 0.88)) - face_o.location).to_track_quat("-Z", "Y").to_euler()
    col_s01.objects.link(face_o)

    # 3. Virtual Camera: Clean 3/4 High Close-Up (above-right) with slow push-in
    cam_d = bpy.data.cameras.new("Cam_S01")
    cam_d.lens = 40.0
    cam_d.dof.use_dof = True
    cam_d.dof.aperture_fstop = 4.0
    cam_o = bpy.data.objects.new("Cam_S01", cam_d)
    col_s01.objects.link(cam_o)
    bpy.context.scene.camera = cam_o

    target = bpy.data.objects.new("Cam_S01_Target", None)
    target.location = (-0.52, 1.86, 0.88)
    col_s01.objects.link(target)
    cam_d.dof.focus_object = target

    tr = cam_o.constraints.new("TRACK_TO")
    tr.target = target
    tr.track_axis = "TRACK_NEGATIVE_Z"
    tr.up_axis = "UP_Y"

    # High-angle clean framing -> zero arm obstruction, clear view when head turns toward +X door
    cam_o.location = (-0.08, 1.32, 1.62)
    cam_o.keyframe_insert("location", frame=f_at(0.0))

    cam_o.location = (-0.14, 1.44, 1.50)
    cam_o.keyframe_insert("location", frame=f_at(1.80))

    cam_o.location = (-0.20, 1.54, 1.40)
    cam_o.keyframe_insert("location", frame=f_at(5.80))


def render_qa_5frames():
    scene = bpy.context.scene
    frames = [
        START_FRAME,
        int(START_FRAME + (END_FRAME - START_FRAME) * 0.25),
        int(START_FRAME + (END_FRAME - START_FRAME) * 0.50),
        int(START_FRAME + (END_FRAME - START_FRAME) * 0.75),
        END_FRAME,
    ]
    for i, fr in enumerate(frames, 1):
        scene.frame_set(fr)
        out_path = os.path.join(QA_DIR, f"s01_qa_{i:02d}_f{fr:04d}.png")
        scene.render.filepath = out_path
        bpy.ops.render.render(write_still=True)
    print(f"[OK] S01 5-frame QA selesai di: {QA_DIR}")


def render_final_sequence():
    scene = bpy.context.scene
    scene.render.filepath = os.path.join(RENDER_DIR, "frame_")
    bpy.ops.render.render(animation=True)
    print(f"[OK] S01 Final PNG sequence selesai di: {RENDER_DIR}")


def main():
    render_final = "--render-final" in sys.argv
    ensure_dirs(render_final)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    setup_scene(render_final)

    append_collections(ROOM_BLEND, ["Set_Kamar_Arsitektur", "Set_Kamar_Furnitur", "Hero_Kipas_Angin", "Lighting_Setup"])
    append_collections(CHAR_BLEND, ["Asset_CharacterBody", "Asset_CharacterHands"])

    animate_shot_s01()

    bpy.ops.wm.save_as_mainfile(filepath=SHOT_BLEND_OUT)
    print(f"[OK] Saved: {SHOT_BLEND_OUT}")

    if render_final:
        render_final_sequence()
    else:
        render_qa_5frames()


if __name__ == "__main__":
    main()
