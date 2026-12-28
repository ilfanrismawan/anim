import bpy
import math
import os
import random

# ==========================================
# KONFIGURASI PATH & PARAMETER
# ==========================================
BASE_DIR = os.path.abspath(".")
LOCAL_MASTER = os.path.join(BASE_DIR, "assets_chat_arwah", "master_room_scene.blend")
PART1_MASTER = r"D:\Anim\video\chat-arwah\assets_chat_arwah\master_room_scene.blend"
MASTER_BLEND = LOCAL_MASTER if os.path.exists(LOCAL_MASTER) else PART1_MASTER

UI_DIR = os.path.join(BASE_DIR, "ui_screens")
SHOTS_DIR = os.path.join(BASE_DIR, "shots")
os.makedirs(SHOTS_DIR, exist_ok=True)

FPS = 60


# ==========================================
# HELPER BLENDER 4.x / 5.x SAFE
# ==========================================
def get_fcurves_safe(action):
    if action is None:
        return []
    if hasattr(action, "fcurves"):
        return list(action.fcurves)
    fcurves = []
    if hasattr(action, "layers"):
        for layer in action.layers:
            for strip in getattr(layer, "strips", []):
                for bag in getattr(strip, "channelbags", []):
                    fcurves.extend(bag.fcurves)
    return fcurves


def set_keyframe_interp(obj_or_data, frame_num, interp="CONSTANT"):
    ad = getattr(obj_or_data, "animation_data", None)
    if not ad or not ad.action:
        return
    for fc in get_fcurves_safe(ad.action):
        for kp in fc.keyframe_points:
            if abs(kp.co.x - frame_num) < 0.5:
                kp.interpolation = interp


def load_master():
    if not os.path.exists(MASTER_BLEND):
        raise FileNotFoundError(f"Master scene tidak ditemukan: {MASTER_BLEND}")
    bpy.ops.wm.open_mainfile(filepath=MASTER_BLEND)
    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.image_settings.file_format = "PNG"
    return scene


def setup_camera_rig(scene):
    cam = bpy.data.objects["Main_Camera"]
    target = bpy.data.objects.new("Cam_Target", None)
    scene.collection.objects.link(target)

    for c in list(cam.constraints):
        cam.constraints.remove(c)

    track = cam.constraints.new(type="TRACK_TO")
    track.target = target
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = 3.5
    return cam, target


def set_phone_screen(image_name, strength=1.40):
    """OLED TRUE BLACK: Anti-glare & kontras pekat."""
    mat = bpy.data.materials.get("Phone_Screen_UI")
    if not mat:
        return None
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    if not bsdf:
        return None

    bsdf.inputs["Base Color"].default_value = (0.0, 0.0, 0.0, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.25
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.02
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.0

    img_path = os.path.join(UI_DIR, f"{image_name}.png")
    if os.path.exists(img_path):
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(img_path)
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])

    bsdf.inputs["Emission Strength"].default_value = strength
    return bsdf


def set_col_visible(col_name, visible=True):
    col = bpy.data.collections.get(col_name)
    if col:
        col.hide_render = not visible
        col.hide_viewport = not visible


def set_morning_lighting(scene, sun_energy=1350.0):
    """Pencahayaan pagi cerah menembus palang jendela."""
    bpy.data.objects["Moonlight_Spot"].data.energy = 0.0
    bpy.data.objects["Bedside_Warm_Light"].data.energy = 0.0
    bpy.data.objects["Night_Fill_Light"].data.energy = 45.0
    bpy.data.objects["Night_Fill_Light"].data.color = (0.85, 0.90, 1.0)
    bpy.data.objects["Morning_Sun_Spot"].data.energy = sun_energy
    bg = scene.world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.06, 0.08, 0.11, 1.0)
        bg.inputs["Strength"].default_value = 0.45


def set_night_lighting(scene, moon_energy=260.0):
    """Pencahayaan malam mencekam."""
    bpy.data.objects["Morning_Sun_Spot"].data.energy = 0.0
    bpy.data.objects["Bedside_Warm_Light"].data.energy = 0.0
    bpy.data.objects["Night_Fill_Light"].data.energy = 14.0
    bpy.data.objects["Night_Fill_Light"].data.color = (0.36, 0.52, 0.85)
    bpy.data.objects["Moonlight_Spot"].data.energy = moon_energy
    bg = scene.world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.008, 0.013, 0.024, 1.0)
        bg.inputs["Strength"].default_value = 0.22


def pose_character_sleeping():
    """Baringkan karakter dengan kepala tepat di atas bantal (-Y) dan rim cahaya bulan."""
    char_root = bpy.data.objects["Character_Root"]
    head_pivot = bpy.data.objects["Char_Head_Pivot"]
    char_root.location = (0.48, -0.72, 0.62)
    char_root.rotation_euler = (math.radians(86), math.radians(-18), 0)
    head_pivot.rotation_euler = (0, math.radians(16), math.radians(-12))
    

def kf_loc(obj, loc, frame):
    obj.location = loc
    obj.keyframe_insert("location", frame=frame)


def kf_rot(obj, rot_deg, frame):
    obj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    obj.keyframe_insert("rotation_euler", frame=frame)


def kf_energy(light_obj, energy, frame):
    light_obj.data.energy = energy
    light_obj.data.keyframe_insert("energy", frame=frame)


def kf_lens(cam, lens, frame):
    cam.data.lens = lens
    cam.data.keyframe_insert("lens", frame=frame)


def add_handheld_shake(cam, start_f, end_f, step=4, amp=0.008, seed=77):
    rng = random.Random(seed)
    base_loc = cam.location.copy()
    for f in range(start_f, end_f + 1, step):
        cam.location = (
            base_loc.x + rng.uniform(-amp, amp),
            base_loc.y + rng.uniform(-amp * 0.5, amp * 0.5),
            base_loc.z + rng.uniform(-amp, amp),
        )
        cam.keyframe_insert("location", frame=f)


def save_shot(scene, shot_name, duration_s):
    scene.frame_start = 1
    scene.frame_end = int(duration_s * FPS)
    out_path = os.path.join(SHOTS_DIR, f"shot_{shot_name}.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out_path)
    print(f"[OK] Generated {out_path} ({scene.frame_end} frames / {duration_s}s)")


# ==========================================
# DEFINISI 10 SHOT PART 2 (TOTAL 49 DETIK)
# ==========================================
def build_S01():
    """00:00-00:03 (3s): HOOK - Pagi hari di kasur, push-in cepat ke Grid Galeri 'Recents (27 Baru)'."""
    scene = load_master()
    cam, target = setup_camera_rig(scene)
    phone = bpy.data.objects["Smartphone_Root"]
    glow = bpy.data.objects["Phone_Glow_Light"]

    set_morning_lighting(scene, sun_energy=1350.0)
    set_col_visible("Asset_CharacterBody", False)
    set_col_visible("Asset_CharacterHands", True)
    set_phone_screen("S01", strength=1.40)

    phone.location = (0.55, -0.94, 0.96)
    phone.rotation_euler = (math.radians(66), 0, math.radians(-4))
    glow.data.energy = 1.8

    cam.data.dof.focus_object = phone
    cam.data.dof.aperture_fstop = 4.0
    kf_lens(cam, 32.0, 1)
    kf_lens(cam, 46.0, 180)
    kf_loc(target, (0.55, -0.94, 0.96), 1)
    kf_loc(target, (0.55, -0.94, 0.96), 180)
    kf_loc(cam, (0.42, -1.28, 1.09), 1)
    kf_loc(cam, (0.54, -1.16, 1.04), 180)
    save_shot(scene, "S01", 3)


def build_S02():
    """00:03-00:11 (8s): 2-CUT! F1-180 Flashback nakas malam 02:00 -> F181-480 Pagi hari tap foto #1."""
    scene = load_master()
    cam, target = setup_camera_rig(scene)
    phone = bpy.data.objects["Smartphone_Root"]
    screen_day = bpy.data.objects["Phone_Screen"]
    glow = bpy.data.objects["Phone_Glow_Light"]
    moon = bpy.data.objects["Moonlight_Spot"]
    sun = bpy.data.objects["Morning_Sun_Spot"]
    fill = bpy.data.objects["Night_Fill_Light"]

    # Cut 1 (F1-180): Flashback meja nakas jam 02:00
    set_night_lighting(scene, moon_energy=240.0)
    set_col_visible("Asset_CharacterBody", False)
    set_col_visible("Asset_CharacterHands", True)

    # Pasang tekstur pagi (S02.png) pada layar utama, dan duplikat layar khusus Cut 1 (S02_night.png)
    set_phone_screen("S02", strength=1.40)

    screen_night = screen_day.copy()
    screen_night.data = screen_day.data.copy()
    screen_night.name = "Phone_Screen_Night"
    screen_night.parent = screen_day.parent
    screen_night.matrix_parent_inverse = screen_day.matrix_parent_inverse.copy()
    screen_night.location.z += 0.0001
    for col in screen_day.users_collection:
        col.objects.link(screen_night)

    mat_night = screen_day.active_material.copy()
    mat_night.name = "Phone_Screen_Night_Mat"
    nt = mat_night.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    night_img = os.path.join(UI_DIR, "S02_night.png")
    if bsdf and os.path.exists(night_img):
        for link in list(bsdf.inputs["Emission Color"].links):
            nt.links.remove(link)
        tex_n = nt.nodes.new("ShaderNodeTexImage")
        tex_n.image = bpy.data.images.load(night_img)
        nt.links.new(tex_n.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 1.55
    screen_night.data.materials.clear()
    screen_night.data.materials.append(mat_night)

    # Tukar visibilitas layar malam -> layar pagi di frame 181
    for obj, show_in_cut1 in [(screen_night, True), (screen_day, False)]:
        obj.hide_render = not show_in_cut1
        obj.hide_viewport = not show_in_cut1
        obj.keyframe_insert("hide_render", frame=1)
        obj.keyframe_insert("hide_viewport", frame=1)
        obj.keyframe_insert("hide_render", frame=180)
        obj.keyframe_insert("hide_viewport", frame=180)
        obj.hide_render = show_in_cut1
        obj.hide_viewport = show_in_cut1
        obj.keyframe_insert("hide_render", frame=181)
        obj.keyframe_insert("hide_viewport", frame=181)
        set_keyframe_interp(obj, 180, "CONSTANT")

    # Keyframe visibilitas pada setiap OBJEK tangan (bukan pada Collection)
    hands_col = bpy.data.collections.get("Asset_CharacterHands")
    if hands_col:
        for obj in hands_col.objects:
            obj.hide_render = True
            obj.hide_viewport = True
            obj.keyframe_insert("hide_render", frame=1)
            obj.keyframe_insert("hide_viewport", frame=1)
            obj.keyframe_insert("hide_render", frame=180)
            obj.keyframe_insert("hide_viewport", frame=180)
            obj.hide_render = False
            obj.hide_viewport = False
            obj.keyframe_insert("hide_render", frame=181)
            obj.keyframe_insert("hide_viewport", frame=181)
            set_keyframe_interp(obj, 180, "CONSTANT")

    kf_loc(phone, (-0.67, -1.34, 0.5375), 1)
    kf_rot(phone, (0, 0, 172), 1)
    kf_loc(phone, (-0.67, -1.34, 0.5375), 180)
    kf_rot(phone, (0, 0, 172), 180)

    # Cut 2 (F181-480): Pagi hari di tangan, siap membuka foto #1
    kf_loc(phone, (0.55, -0.94, 0.96), 181)
    kf_rot(phone, (66, 0, -5), 181)

    kf_energy(moon, 240.0, 1)
    kf_energy(moon, 240.0, 180)
    kf_energy(moon, 0.0, 181)
    kf_energy(sun, 0.0, 1)
    kf_energy(sun, 0.0, 180)
    kf_energy(sun, 1350.0, 181)
    kf_energy(fill, 14.0, 180)
    kf_energy(fill, 45.0, 181)
    glow.data.energy = 1.8

    # Kamera Cut 1: Nakas & jam 02:00
    cam.data.dof.focus_object = phone
    kf_lens(cam, 36.0, 1)
    kf_lens(cam, 42.0, 180)
    kf_loc(target, (-0.60, -1.36, 0.55), 1)
    kf_loc(target, (-0.62, -1.35, 0.55), 180)
    kf_loc(cam, (-0.54, -0.66, 0.86), 1)
    kf_loc(cam, (-0.58, -0.78, 0.80), 180)

    # Kamera Cut 2: Pagi hari drift lembut ke layar galeri
    kf_lens(cam, 38.0, 181)
    kf_lens(cam, 44.0, 480)
    kf_loc(target, (0.55, -0.94, 0.96), 181)
    kf_loc(target, (0.55, -0.94, 0.96), 480)
    kf_loc(cam, (0.68, -1.24, 1.09), 181)
    kf_loc(cam, (0.44, -1.20, 1.06), 480)

    for item in (phone, cam, cam.data, target):
        set_keyframe_interp(item, 180, "CONSTANT")
    save_shot(scene, "S02", 8)
    

def build_S03():
    """00:11-00:16 (5s): Foto #1 (02:05 AM) - Zoom-in tegang ke layar HP yang menampilkan foto diri lagi tidur."""
    scene = load_master()
    cam, target = setup_camera_rig(scene)
    phone = bpy.data.objects["Smartphone_Root"]
    glow = bpy.data.objects["Phone_Glow_Light"]

    set_morning_lighting(scene, sun_energy=1250.0)
    set_col_visible("Asset_CharacterBody", False)
    set_col_visible("Asset_CharacterHands", True)
    set_phone_screen("S03", strength=1.40)

    phone.location = (0.55, -0.94, 0.96)
    phone.rotation_euler = (math.radians(66), 0, math.radians(-3))
    glow.data.energy = 1.8

    cam.data.dof.focus_object = phone
    cam.data.dof.aperture_fstop = 3.5
    kf_lens(cam, 38.0, 1)
    kf_lens(cam, 52.0, 300)
    kf_loc(target, (0.55, -0.94, 0.96), 1)
    kf_loc(target, (0.55, -0.94, 0.96), 300)
    kf_loc(cam, (0.55, -1.25, 1.08), 1)
    kf_loc(cam, (0.55, -1.16, 1.04), 300)
    save_shot(scene, "S03", 5)


def build_S04():
    """00:16-00:20 (4s): POV NYATA DARI ATAS LEMARI! Terlihat jelas karakter tidur di kasur jam 02:05."""
    scene = load_master()
    cam, target = setup_camera_rig(scene)
    phone = bpy.data.objects["Smartphone_Root"]
    glow = bpy.data.objects["Phone_Glow_Light"]

    set_night_lighting(scene, moon_energy=360.0)
    set_col_visible("Asset_CharacterBody", True)
    set_col_visible("Asset_CharacterHands", False)
    pose_character_sleeping()

    phone.location = (-0.67, -1.34, 0.5375)
    phone.rotation_euler = (0, 0, math.radians(172))
    set_phone_screen("S09", strength=0.0)
    glow.data.energy = 0.0

    # Rim light biru tipis dari arah jendela agar siluet karakter tidur terbaca jelas dari atas lemari
    rim_data = bpy.data.lights.new("Sleep_Rim_Light", type="AREA")
    rim_data.color = (0.45, 0.68, 1.0)
    rim_data.energy = 38.0
    rim_data.size = 1.2
    rim_obj = bpy.data.objects.new("Sleep_Rim_Light", rim_data)
    rim_obj.location = (-1.15, -1.10, 1.55)
    rim_obj.rotation_euler = (math.radians(52), 0, math.radians(-78))
    scene.collection.objects.link(rim_obj)

    cam.data.dof.focus_object = target
    cam.data.dof.aperture_fstop = 4.0
    kf_lens(cam, 26.0, 1)
    kf_lens(cam, 32.0, 240)
    kf_loc(target, (0.50, -1.15, 0.62), 1)
    kf_loc(target, (0.52, -1.18, 0.64), 240)
    kf_loc(cam, (-1.05, 1.24, 2.04), 1)
    kf_loc(cam, (-0.98, 1.16, 1.98), 240)
    save_shot(scene, "S04", 4)


def build_S05():
    """00:20-00:25 (5s): Pagi hari - Tangan gemetar menggeser ke foto paling terakhir."""
    scene = load_master()
    cam, target = setup_camera_rig(scene)
    phone = bpy.data.objects["Smartphone_Root"]
    glow = bpy.data.objects["Phone_Glow_Light"]

    set_morning_lighting(scene, sun_energy=1300.0)
    set_col_visible("Asset_CharacterBody", False)
    set_col_visible("Asset_CharacterHands", True)
    set_phone_screen("S05", strength=1.40)

    kf_loc(phone, (0.55, -0.94, 0.96), 1)
    kf_rot(phone, (65, 2, -4), 1)
    kf_rot(phone, (63, -3, 3), 150)
    kf_rot(phone, (66, 2, -2), 300)
    glow.data.energy = 1.8

    cam.data.lens = 42.0
    cam.data.dof.focus_object = phone
    cam.data.dof.aperture_fstop = 4.0
    kf_loc(target, (0.55, -0.94, 0.96), 1)
    cam.location = (0.53, -1.21, 1.07)
    add_handheld_shake(cam, 1, 300, step=4, amp=0.008, seed=505)
    save_shot(scene, "S05", 5)


def build_S06():
    """00:25-00:30 (5s): BEAT REAKSI (INNAMMAA SYUDUDU) - Push-in cepat & dead stop ke foto celah pintu kamar."""
    scene = load_master()
    cam, target = setup_camera_rig(scene)
    phone = bpy.data.objects["Smartphone_Root"]
    glow = bpy.data.objects["Phone_Glow_Light"]

    set_morning_lighting(scene, sun_energy=1150.0)
    set_col_visible("Asset_CharacterBody", False)
    set_col_visible("Asset_CharacterHands", True)
    set_phone_screen("S06", strength=1.45)

    phone.location = (0.55, -0.94, 0.96)
    phone.rotation_euler = (math.radians(66), 0, 0)
    glow.data.energy = 1.8

    cam.data.dof.focus_object = phone
    cam.data.dof.aperture_fstop = 3.5
    kf_lens(cam, 38.0, 1)
    kf_lens(cam, 50.0, 165)
    kf_lens(cam, 50.0, 300)  # Dead stop pada momen INNAMMAA SYUDUDU
    kf_loc(target, (0.55, -0.94, 0.96), 1)
    kf_loc(target, (0.55, -0.94, 0.96), 300)
    kf_loc(cam, (0.55, -1.26, 1.08), 1)
    kf_loc(cam, (0.55, -1.16, 1.04), 165)
    kf_loc(cam, (0.55, -1.16, 1.04), 300)
    save_shot(scene, "S06", 5)


def build_S07():
    """00:30-00:35 (5s): CUTAWAY ATMOSFER - Mengintip lewat celah pintu terbuka (bebas halangan daun pintu)."""
    scene = load_master()
    cam, target = setup_camera_rig(scene)
    phone = bpy.data.objects["Smartphone_Root"]
    glow = bpy.data.objects["Phone_Glow_Light"]
    door = bpy.data.objects["Room_Door_Leaf"]
    handle = bpy.data.objects["Room_Door_Handle"]

    set_night_lighting(scene, moon_energy=340.0)
    set_col_visible("Asset_CharacterBody", True)
    set_col_visible("Asset_CharacterHands", False)
    pose_character_sleeping()

    phone.location = (-0.67, -1.34, 0.5375)
    phone.rotation_euler = (0, 0, math.radians(172))
    set_phone_screen("S09", strength=0.0)
    glow.data.energy = 0.0

    # Engsel pintu di jamb depan (1.95, +0.27) berayun -34 deg ke dalam (-X),
    # membuka celah mengintip yang jelas di sisi -Y menuju kasur & karakter tidur!
    angle = math.radians(-34)
    hinge_x, hinge_y = 1.95, 0.27
    dy = 0.42
    door.location = (hinge_x - dy * math.sin(-angle), hinge_y - dy * math.cos(-angle), 1.03)
    door.rotation_euler = (0, 0, angle)
    handle.location = (hinge_x - 0.75 * math.sin(-angle) - 0.03, hinge_y - 0.75 * math.cos(-angle), 1.02)
    handle.rotation_euler = (math.radians(90), 0, angle)

    # Cahaya lorong hangat redup masuk lewat celah pintu
    hall_data = bpy.data.lights.new("Hallway_Peek_Light", type="POINT")
    hall_data.color = (1.0, 0.80, 0.54)
    hall_data.energy = 32.0
    hall_obj = bpy.data.objects.new("Hallway_Peek_Light", hall_data)
    hall_obj.location = (1.92, -0.52, 1.45)
    scene.collection.objects.link(hall_obj)

    # Kamera mengintip tepat di celah terbuka antara daun pintu & kusen belakang
    cam.data.dof.focus_object = target
    cam.data.dof.aperture_fstop = 3.5
    kf_lens(cam, 30.0, 1)
    kf_lens(cam, 36.0, 300)
    kf_loc(target, (0.48, -1.15, 0.65), 1)
    kf_loc(target, (0.48, -1.15, 0.65), 300)
    kf_loc(cam, (1.88, -0.45, 1.32), 1)
    kf_loc(cam, (1.84, -0.48, 1.30), 300)
    save_shot(scene, "S07", 5)


def build_S08():
    """00:35-00:40 (5s): Macro Zoom ke panel Info EXIF -> Pin Lokasi GPS di Area Pemakaman."""
    scene = load_master()
    cam, target = setup_camera_rig(scene)
    phone = bpy.data.objects["Smartphone_Root"]
    glow = bpy.data.objects["Phone_Glow_Light"]

    set_morning_lighting(scene, sun_energy=1350.0)
    set_col_visible("Asset_CharacterBody", False)
    set_col_visible("Asset_CharacterHands", True)
    set_phone_screen("S08", strength=1.40)

    phone.location = (0.55, -0.94, 0.96)
    phone.rotation_euler = (math.radians(66), 0, math.radians(-2))
    glow.data.energy = 1.8

    # Sapu dari bagian atas Info Foto turun ke kartu merah 'LOKASI GPS: TPU Blok Selatan'
    cam.data.dof.focus_object = target
    cam.data.dof.aperture_fstop = 3.5
    kf_lens(cam, 42.0, 1)
    kf_lens(cam, 58.0, 300)
    kf_loc(target, (0.55, -0.94, 0.97), 1)
    kf_loc(target, (0.55, -0.94, 0.92), 300)
    kf_loc(cam, (0.55, -1.22, 1.07), 1)
    kf_loc(cam, (0.55, -1.14, 1.00), 300)
    save_shot(scene, "S08", 5)


def build_S09():
    """00:40-00:45 (5s): Siang hari kamar kosan kosong rapi, HP hilang dari meja nakas (hanya kabel charger)."""
    scene = load_master()
    cam, target = setup_camera_rig(scene)
    phone = bpy.data.objects["Smartphone_Root"]
    glow = bpy.data.objects["Phone_Glow_Light"]

    set_morning_lighting(scene, sun_energy=1650.0)
    set_col_visible("Asset_CharacterBody", False)
    set_col_visible("Asset_CharacterHands", False)
    set_col_visible("Asset_Smartphone", False)  # HP lama sudah ditinggal/ganti
    glow.data.energy = 0.0
    phone.location = (0, 0, -5)

    # Pan lambat dari kasur kosong rapi menuju meja nakas kosong (tersisa kabel charger & jam)
    cam.data.dof.focus_object = target
    cam.data.dof.aperture_fstop = 4.5
    kf_lens(cam, 28.0, 1)
    kf_lens(cam, 34.0, 300)
    kf_loc(target, (0.45, -0.75, 0.65), 1)
    kf_loc(target, (-0.58, -1.38, 0.56), 300)
    kf_loc(cam, (0.20, 0.15, 1.35), 1)
    kf_loc(cam, (-0.35, -0.55, 1.02), 300)
    save_shot(scene, "S09", 5)


def build_S10():
    """00:45-00:49 (4s): ENDING - Menu Settings Privacy -> Camera & Photos Access (izin dimatikan)."""
    scene = load_master()
    cam, target = setup_camera_rig(scene)
    phone = bpy.data.objects["Smartphone_Root"]
    glow = bpy.data.objects["Phone_Glow_Light"]

    set_morning_lighting(scene, sun_energy=1450.0)
    set_col_visible("Asset_CharacterBody", False)
    set_col_visible("Asset_CharacterHands", True)
    set_col_visible("Asset_Smartphone", True)
    set_phone_screen("S10", strength=1.40)

    phone.location = (0.55, -0.94, 0.96)
    phone.rotation_euler = (math.radians(66), 0, 0)
    glow.data.energy = 1.8

    cam.data.dof.focus_object = phone
    cam.data.dof.aperture_fstop = 4.0
    kf_lens(cam, 38.0, 1)
    kf_lens(cam, 48.0, 240)
    kf_loc(target, (0.55, -0.94, 0.96), 1)
    kf_loc(target, (0.55, -0.94, 0.96), 240)
    kf_loc(cam, (0.55, -1.24, 1.08), 1)
    kf_loc(cam, (0.55, -1.15, 1.04), 240)
    save_shot(scene, "S10", 4)


# ==========================================
# EKSEKUSI SEMUA SHOT PART 2
# ==========================================
def main():
    builders = [
        build_S01, build_S02, build_S03, build_S04, build_S05,
        build_S06, build_S07, build_S08, build_S09, build_S10,
    ]
    for fn in builders:
        fn()
    print("[DONE] Semua 10 shot Part 2 berhasil dibuat di:", SHOTS_DIR)


if __name__ == "__main__":
    main()