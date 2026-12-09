import bpy
import math
import os
import random

# ==========================================
# KONFIGURASI PATH & PARAMETER
# ==========================================
BASE_DIR = os.path.abspath(".")
MASTER_BLEND = os.path.join(BASE_DIR, "assets_chat_arwah", "master_room_scene.blend")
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
    cam.data.dof.aperture_fstop = 3.2
    return cam, target


def set_phone_screen(shot_id, color=(0.30, 0.55, 0.95, 1.0), strength=1.40):
    """OLED TRUE BLACK: Base Color (0,0,0) agar tidak pernah tampak pudar/susu terkena lampu."""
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

    img_path = os.path.join(UI_DIR, f"{shot_id}.png")
    if os.path.exists(img_path):
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(img_path)
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
    else:
        bsdf.inputs["Emission Color"].default_value = color

    bsdf.inputs["Emission Strength"].default_value = strength
    return bsdf


def set_lamp_shade_emission(strength, frame=None):
    mat = bpy.data.materials.get("Lamp_Shade")
    if not mat:
        return
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if not bsdf:
        return
    bsdf.inputs["Emission Strength"].default_value = strength
    if frame is not None:
        bsdf.inputs["Emission Strength"].keyframe_insert("default_value", frame=frame)


def set_col_visible(col_name, visible=True):
    col = bpy.data.collections.get(col_name)
    if col:
        col.hide_render = not visible
        col.hide_viewport = not visible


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


def add_handheld_shake(cam, start_f, end_f, step=5, amp=0.008, seed=42):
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
# DEFINISI 10 SHOT SINEMATIK (V3 - LULUS QC)
# ==========================================
def build_S01():
    """00:00-00:03 (3s): HOOK 0-2 DETIK! Langsung tampil HP AFTERLIFE CHAT + CONNECT, push-in cepat."""
    scene = load_master()
    cam, target = setup_camera_rig(scene)
    phone = bpy.data.objects["Smartphone_Root"]
    glow = bpy.data.objects["Phone_Glow_Light"]
    warm = bpy.data.objects["Bedside_Warm_Light"]
    moon = bpy.data.objects["Moonlight_Spot"]

    # Sembunyikan torso agar kamera bebas di belakang HP; tangan ramping tetap memegang sisi HP
    set_col_visible("Asset_CharacterBody", False)
    set_col_visible("Asset_CharacterHands", True)

    phone.location = (0.55, -0.94, 0.96)
    phone.rotation_euler = (math.radians(66), 0, math.radians(-4))
    glow.location = (0.55, -1.10, 1.00)
    glow.data.energy = 10.0
    warm.data.energy = 14.0
    moon.data.energy = 260.0
    set_lamp_shade_emission(0.5)
    set_phone_screen("S01", strength=1.55)

    cam.data.dof.focus_object = phone
    cam.data.dof.aperture_fstop = 4.0
    # F0001 langsung terlihat jelas aplikasi + kamar gelap, lalu push-in tegang ke layar CONNECT
    kf_lens(cam, 32.0, 1)
    kf_lens(cam, 46.0, 180)
    kf_loc(target, (0.55, -0.94, 0.96), 1)
    kf_loc(target, (0.55, -0.94, 0.95), 180)
    kf_loc(cam, (0.42, -1.28, 1.09), 1)
    kf_loc(cam, (0.54, -1.16, 1.04), 180)
    save_shot(scene, "S01", 3)


def build_S02():
    """00:03-00:11 (8s): Setup - Sudut hangat & akrab, chat terbaca jelas sepanjang drift lembut."""
    scene = load_master()
    cam, target = setup_camera_rig(scene)
    phone = bpy.data.objects["Smartphone_Root"]
    glow = bpy.data.objects["Phone_Glow_Light"]
    warm = bpy.data.objects["Bedside_Warm_Light"]
    moon = bpy.data.objects["Moonlight_Spot"]

    set_col_visible("Asset_CharacterBody", False)
    set_col_visible("Asset_CharacterHands", True)

    phone.location = (0.55, -0.94, 0.96)
    phone.rotation_euler = (math.radians(66), 0, math.radians(-5))
    glow.location = (0.55, -1.10, 1.00)
    glow.data.energy = 8.0
    warm.data.energy = 45.0
    moon.data.energy = 180.0
    set_lamp_shade_emission(1.4)
    set_phone_screen("S02", strength=1.55)

    cam.data.lens = 38.0
    cam.data.dof.focus_object = phone
    cam.data.dof.aperture_fstop = 3.5
    kf_loc(target, (0.55, -0.94, 0.96), 1)
    kf_loc(target, (0.55, -0.94, 0.96), 480)
    # Drift halus kanan -> kiri tetap menghadap layar (tidak pernah miring tipis!)
    kf_loc(cam, (0.72, -1.24, 1.09), 1)
    kf_loc(cam, (0.55, -1.21, 1.06), 240)
    kf_loc(cam, (0.40, -1.24, 1.08), 480)
    save_shot(scene, "S02", 8)


def build_S03():
    """00:11-00:16 (5s): 2-CUT! F1-75 Saklar Lampu (hangat -> klik MATI) -> F76-300 Wide CCTV Kamar Gelap."""
    scene = load_master()
    cam, target = setup_camera_rig(scene)
    phone = bpy.data.objects["Smartphone_Root"]
    glow = bpy.data.objects["Phone_Glow_Light"]
    warm = bpy.data.objects["Bedside_Warm_Light"]
    moon = bpy.data.objects["Moonlight_Spot"]
    rocker = bpy.data.objects["Switch_Rocker"]

    set_col_visible("Asset_CharacterBody", True)
    set_col_visible("Asset_CharacterHands", True)
    phone.location = (0.55, -0.94, 0.96)
    phone.rotation_euler = (math.radians(65), 0, 0)
    set_phone_screen("S03", strength=2.2)

    # Tambahkan lampu plafon hangat sementara agar F1-57 dinding saklar terang hangat lalu padam total di F58
    ceil_data = bpy.data.lights.new("Temp_Ceiling_Warm", type="POINT")
    ceil_data.color = (1.0, 0.80, 0.56)
    ceil_obj = bpy.data.objects.new("Temp_Ceiling_Warm", ceil_data)
    ceil_obj.location = (0.4, 0.2, 2.35)
    scene.collection.objects.link(ceil_obj)

    kf_rot(rocker, (0, -14, 0), 1)
    kf_rot(rocker, (0, -14, 0), 50)
    kf_rot(rocker, (0, 14, 0), 56)

    kf_energy(ceil_obj, 95.0, 1)
    kf_energy(ceil_obj, 95.0, 55)
    kf_energy(ceil_obj, 0.0, 56)
    kf_energy(warm, 50.0, 1)
    kf_energy(warm, 50.0, 55)
    kf_energy(warm, 0.0, 56)
    set_lamp_shade_emission(1.4, frame=1)
    set_lamp_shade_emission(1.4, frame=55)
    set_lamp_shade_emission(0.0, frame=56)

    kf_energy(glow, 8.0, 1)
    kf_energy(glow, 18.0, 56)
    kf_energy(moon, 120.0, 1)
    kf_energy(moon, 320.0, 56)

    # CUT 1 (F1-75): Close-up saklar dinding
    cam.data.dof.focus_object = target
    kf_lens(cam, 52.0, 1)
    kf_lens(cam, 55.0, 75)
    kf_loc(target, (1.94, 0.42, 1.22), 1)
    kf_loc(target, (1.94, 0.42, 1.22), 75)
    kf_loc(cam, (1.56, 0.24, 1.25), 1)
    kf_loc(cam, (1.62, 0.28, 1.24), 75)

    # HARD CUT F76 -> Wide High-Angle Corner (seisi kamar gelap + bayangan jendela)
    kf_lens(cam, 20.0, 76)
    kf_lens(cam, 23.0, 300)
    kf_loc(target, (0.20, -0.55, 0.80), 76)
    kf_loc(target, (0.45, -0.85, 0.90), 300)
    kf_loc(cam, (-1.65, 1.45, 2.45), 76)
    kf_loc(cam, (-1.45, 1.25, 2.30), 300)

    set_keyframe_interp(cam, 75, "CONSTANT")
    set_keyframe_interp(cam.data, 75, "CONSTANT")
    set_keyframe_interp(target, 75, "CONSTANT")
    save_shot(scene, "S03", 5)


def build_S04():
    """00:16-00:20 (4s): Vertigo Dolly-Zoom BEBAS TABRAKAN! Balon chat merah terang di kegelapan."""
    scene = load_master()
    cam, target = setup_camera_rig(scene)
    phone = bpy.data.objects["Smartphone_Root"]
    glow = bpy.data.objects["Phone_Glow_Light"]
    warm = bpy.data.objects["Bedside_Warm_Light"]
    moon = bpy.data.objects["Moonlight_Spot"]

    # Sembunyikan torso agar kamera mundur Dolly-Zoom tidak pernah terhalang badan!
    set_col_visible("Asset_CharacterBody", False)
    set_col_visible("Asset_CharacterHands", True)

    phone.location = (0.55, -0.94, 0.96)
    phone.rotation_euler = (math.radians(66), 0, math.radians(-10))
    glow.location = (0.55, -1.10, 1.00)
    glow.data.energy = 12.0
    warm.data.energy = 0.0
    moon.data.energy = 320.0
    set_lamp_shade_emission(0.0)
    set_phone_screen("S04", strength=1.65)

    cam.data.dof.focus_object = phone
    cam.data.dof.aperture_fstop = 3.2
    kf_loc(target, (0.55, -0.94, 0.96), 1)
    kf_loc(target, (0.55, -0.94, 0.96), 240)
    # Dolly-Zoom murni: kamera mundur 28cm sambil lens naik 30mm -> 56mm (latar kamar serasa menekan maju!)
    kf_loc(cam, (0.58, -1.18, 1.05), 1)
    kf_loc(cam, (0.64, -1.46, 1.16), 240)
    kf_lens(cam, 30.0, 1)
    kf_lens(cam, 56.0, 240)
    save_shot(scene, "S04", 4)


def build_S05():
    """00:20-00:25 (5s): Panic Handheld Control Center - UI Wi-Fi/Data MATI 100% terbaca tajam!"""
    scene = load_master()
    cam, target = setup_camera_rig(scene)
    phone = bpy.data.objects["Smartphone_Root"]
    glow = bpy.data.objects["Phone_Glow_Light"]
    warm = bpy.data.objects["Bedside_Warm_Light"]
    moon = bpy.data.objects["Moonlight_Spot"]

    set_col_visible("Asset_CharacterBody", False)
    set_col_visible("Asset_CharacterHands", True)
    warm.data.energy = 0.0
    set_lamp_shade_emission(0.0)
    set_phone_screen("S05", strength=1.45)  # Tajam & tidak overexposed!
    glow.location = (0.55, -1.10, 1.00)
    glow.data.energy = 10.0

    # Gerakan panik HP ringan
    kf_loc(phone, (0.55, -0.94, 0.96), 1)
    kf_rot(phone, (65, 3, 4), 1)
    kf_rot(phone, (62, -4, 9), 100)
    kf_rot(phone, (67, 4, 1), 200)
    kf_rot(phone, (64, -2, 6), 300)

    for f, e in [(1, 280), (90, 160), (160, 340), (240, 200), (300, 300)]:
        kf_energy(moon, e, f)

    cam.data.lens = 42.0
    cam.data.dof.focus_object = phone
    cam.data.dof.aperture_fstop = 4.0
    kf_loc(target, (0.55, -0.94, 0.96), 1)
    cam.location = (0.52, -1.21, 1.07)
    add_handheld_shake(cam, 1, 300, step=4, amp=0.009, seed=205)
    save_shot(scene, "S05", 5)


def build_S06():
    """00:25-00:29 (4s): Diagonal Macro Rack-Focus - Tajam dari 'No Service' (atas) ke 'typing...' (bawah)."""
    scene = load_master()
    cam, target = setup_camera_rig(scene)
    phone = bpy.data.objects["Smartphone_Root"]
    glow = bpy.data.objects["Phone_Glow_Light"]
    warm = bpy.data.objects["Bedside_Warm_Light"]
    moon = bpy.data.objects["Moonlight_Spot"]

    set_col_visible("Asset_CharacterBody", False)
    set_col_visible("Asset_CharacterHands", False)  # Bersih 100% di macro shot agar fokus pada teks & frame Titanium
    phone.location = (0.55, -0.94, 0.96)
    phone.rotation_euler = (math.radians(66), 0, math.radians(8))
    glow.location = (0.55, -1.12, 1.00)
    warm.data.energy = 0.0
    moon.data.energy = 240.0
    set_lamp_shade_emission(0.0)
    bsdf = set_phone_screen("S06", strength=1.50)

    # Denyut halus 'typing...' pada layar (tetap terkendali 1.25 - 1.85 agar tidak silau)
    for f in range(1, 241, 18):
        pulse = 1.85 if (f // 18) % 2 == 0 else 1.25
        if bsdf:
            bsdf.inputs["Emission Strength"].default_value = pulse
            bsdf.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
        kf_energy(glow, 13.0 if pulse > 1.5 else 7.0, f)

    # Fokus dikunci LANGSUNG ke target (dijamin tajam persis di atas bidang layar!)
    cam.data.lens = 58.0
    cam.data.dof.focus_object = target
    cam.data.dof.aperture_fstop = 2.8

    # Sapuan kamera dari atas-kanan ('No Service') turun ke bawah-kiri ('typing...')
    kf_loc(cam, (0.64, -1.14, 1.07), 1)
    kf_loc(cam, (0.64, -1.14, 1.07), 75)
    kf_loc(cam, (0.58, -1.15, 0.99), 175)
    kf_loc(cam, (0.58, -1.15, 0.99), 240)

    kf_loc(target, (0.568, -0.935, 1.015), 1)
    kf_loc(target, (0.568, -0.935, 1.015), 75)
    kf_loc(target, (0.535, -0.948, 0.915), 175)
    kf_loc(target, (0.535, -0.948, 0.915), 240)
    save_shot(scene, "S06", 4)


def build_S07():
    """00:29-00:34 (5s): 2-CUT! F1-120 Side-Profile Silhouette (rim biru redup) -> F121-300 Layar Klimaks utuh."""
    scene = load_master()
    cam, target = setup_camera_rig(scene)
    phone = bpy.data.objects["Smartphone_Root"]
    glow = bpy.data.objects["Phone_Glow_Light"]
    warm = bpy.data.objects["Bedside_Warm_Light"]
    moon = bpy.data.objects["Moonlight_Spot"]
    char_root = bpy.data.objects["Character_Root"]

    set_col_visible("Asset_CharacterBody", True)
    set_col_visible("Asset_CharacterHands", True)
    phone.location = (0.55, -0.94, 0.96)
    phone.rotation_euler = (math.radians(66), 0, 0)
    warm.data.energy = 0.0
    moon.data.energy = 240.0
    set_lamp_shade_emission(0.0)
    set_phone_screen("S07", strength=1.45)

    # Turunkan drastis dari 32W -> 3.2W agar hanya membentuk rim biru sinematik di profil wajah (tidak silau!)
    glow.location = (0.55, -0.96, 0.99)
    glow.rotation_euler = (math.radians(-125), 0, 0)
    kf_energy(glow, 3.2, 1)
    kf_energy(glow, 3.2, 120)
    kf_energy(glow, 1.5, 121)

    # Singkirkan tubuh karakter tepat di Cut 2 (F121) agar tidak menghalangi kamera!
    kf_loc(char_root, (0.55, -1.28, 0.54), 1)
    kf_loc(char_root, (0.55, -1.28, 0.54), 120)
    kf_loc(char_root, (0.55, -1.28, -5.00), 121)
    set_keyframe_interp(char_root, 120, "CONSTANT")

    # CUT 1 (F1-120): Side-profile 3/4 melihat siluet karakter menatap layar menyala di kamar gelap
    cam.data.dof.focus_object = target
    cam.data.dof.aperture_fstop = 2.8
    kf_lens(cam, 45.0, 1)
    kf_lens(cam, 52.0, 120)
    kf_loc(target, (0.55, -1.16, 1.12), 1)
    kf_loc(target, (0.55, -1.14, 1.14), 120)
    kf_loc(cam, (-0.18, -0.82, 1.10), 1)
    kf_loc(cam, (-0.10, -0.90, 1.12), 120)

    # HARD CUT F121 -> CUT 2 (F121-300): Pesan 'Jangan nengok ke lemari.' utuh 100% + dead stop
    kf_lens(cam, 38.0, 121)
    kf_lens(cam, 46.0, 210)
    kf_lens(cam, 46.0, 300)
    kf_loc(target, (0.55, -0.94, 0.96), 121)
    kf_loc(target, (0.55, -0.94, 0.96), 300)
    kf_loc(cam, (0.55, -1.25, 1.08), 121)
    kf_loc(cam, (0.55, -1.18, 1.05), 210)
    kf_loc(cam, (0.55, -1.18, 1.05), 300)

    set_keyframe_interp(cam, 120, "CONSTANT")
    set_keyframe_interp(cam.data, 120, "CONSTANT")
    set_keyframe_interp(target, 120, "CONSTANT")
    save_shot(scene, "S07", 5)


def build_S08():
    """00:34-00:38 (4s): Beat Reaksi - Bersih dari F0001, whip-pan ke lemari, pintu kebuka 20 deg + gorden goyang."""
    scene = load_master()
    cam, target = setup_camera_rig(scene)
    phone = bpy.data.objects["Smartphone_Root"]
    glow = bpy.data.objects["Phone_Glow_Light"]
    warm = bpy.data.objects["Bedside_Warm_Light"]
    moon = bpy.data.objects["Moonlight_Spot"]
    rim = bpy.data.objects["Wardrobe_Rim_Light"]
    hinge_l = bpy.data.objects["Wardrobe_Hinge_Left"]
    head_pivot = bpy.data.objects["Char_Head_Pivot"]
    curtain_pivot = bpy.data.objects["Curtain_Sway_Pivot"]

    set_col_visible("Asset_CharacterBody", True)
    set_col_visible("Asset_CharacterHands", True)
    phone.location = (0.55, -0.94, 0.96)
    phone.rotation_euler = (math.radians(66), 0, 0)
    warm.data.energy = 0.0
    moon.data.energy = 320.0
    rim.data.energy = 110.0  # Rim light tipis menyapu panel kayu & tepi pintu yang terbuka!
    set_lamp_shade_emission(0.0)
    set_phone_screen("S08", strength=1.55)

    glow.location = (0.55, -1.06, 1.02)
    glow.data.energy = 12.0

    kf_rot(head_pivot, (0, 0, 0), 1)
    kf_rot(head_pivot, (0, 0, 34), 45)

    cam.data.dof.focus_object = target
    cam.data.dof.aperture_fstop = 4.0
    kf_lens(cam, 30.0, 1)
    kf_lens(cam, 42.0, 240)
    # Posisi awal bersih di atas-samping kasur, bebas halangan di F0001
    kf_loc(cam, (0.30, -1.10, 1.18), 1)
    kf_loc(cam, (-0.15, -0.05, 1.12), 240)

    kf_loc(target, (0.55, -0.94, 0.96), 1)
    kf_loc(target, (0.55, -0.94, 0.96), 18)
    kf_loc(target, (-1.22, 1.25, 1.10), 54)
    kf_loc(target, (-1.18, 1.25, 1.08), 240)

    # Pintu kiri terbuka jelas 0 -> -22 derajat ke kegelapan kosong (tanpa jumpscare)
    kf_rot(hinge_l, (0, 0, 0), 1)
    kf_rot(hinge_l, (0, 0, 0), 55)
    kf_rot(hinge_l, (0, 0, -22), 220)

    kf_rot(curtain_pivot, (0, 0, 0), 1)
    kf_rot(curtain_pivot, (0, -8, 2), 140)
    kf_rot(curtain_pivot, (0, 3, -1), 240)
    save_shot(scene, "S08", 4)


def build_S09():
    """00:38-00:44 (6s): Dynamic Throw Tracking -> transisi cahaya matahari pagi (mempertahankan komposisi S09 terbaik)."""
    scene = load_master()
    cam, target = setup_camera_rig(scene)
    phone = bpy.data.objects["Smartphone_Root"]
    glow = bpy.data.objects["Phone_Glow_Light"]
    warm = bpy.data.objects["Bedside_Warm_Light"]
    moon = bpy.data.objects["Moonlight_Spot"]
    sun = bpy.data.objects["Morning_Sun_Spot"]

    set_col_visible("Asset_CharacterBody", False)
    set_col_visible("Asset_CharacterHands", False)
    warm.data.energy = 0.0
    set_lamp_shade_emission(0.0)
    set_phone_screen("S09", strength=1.55)

    kf_loc(phone, (0.50, -0.82, 0.92), 1)
    kf_rot(phone, (55, 22, -15), 1)
    kf_loc(phone, (0.60, -0.40, 0.88), 18)
    kf_rot(phone, (18, 8, -28), 18)
    kf_loc(phone, (0.68, -0.05, 0.562), 36)
    kf_rot(phone, (0, 0, -34), 36)
    kf_loc(phone, (0.71, 0.04, 0.590), 46)
    kf_loc(phone, (0.73, 0.10, 0.560), 58)
    kf_rot(phone, (0, 0, -40), 58)

    kf_energy(moon, 260.0, 1)
    kf_energy(moon, 260.0, 155)
    kf_energy(moon, 0.0, 200)
    kf_energy(glow, 12.0, 1)
    kf_energy(glow, 3.0, 200)
    kf_energy(sun, 0.0, 1)
    kf_energy(sun, 0.0, 155)
    kf_energy(sun, 1450.0, 205)

    cam.data.dof.focus_object = phone
    cam.data.dof.aperture_fstop = 3.5
    kf_lens(cam, 32.0, 1)
    kf_lens(cam, 48.0, 360)
    kf_loc(target, (0.55, -0.60, 0.78), 1)
    kf_loc(target, (0.73, 0.10, 0.56), 60)
    kf_loc(target, (0.73, 0.10, 0.56), 360)
    kf_loc(cam, (0.15, -0.95, 1.55), 1)
    kf_loc(cam, (0.52, -0.22, 1.05), 200)
    kf_loc(cam, (0.64, -0.08, 0.90), 360)
    save_shot(scene, "S09", 6)


def build_S10():
    """00:44-00:50 (6s): Ending - Jam 02:00 & iPhone Titanium utuh, pantulan biru meja halus (tidak silau)."""
    scene = load_master()
    cam, target = setup_camera_rig(scene)
    phone = bpy.data.objects["Smartphone_Root"]
    glow = bpy.data.objects["Phone_Glow_Light"]
    warm = bpy.data.objects["Bedside_Warm_Light"]
    moon = bpy.data.objects["Moonlight_Spot"]
    fill = bpy.data.objects["Night_Fill_Light"]
    hinge_l = bpy.data.objects["Wardrobe_Hinge_Left"]

    set_col_visible("Asset_CharacterBody", False)
    set_col_visible("Asset_CharacterHands", False)
    warm.data.energy = 0.0
    moon.data.energy = 260.0
    fill.data.energy = 14.0
    set_lamp_shade_emission(0.0)
    hinge_l.rotation_euler = (0, 0, math.radians(-16))

    phone.location = (-0.67, -1.34, 0.5375)
    phone.rotation_euler = (0, 0, math.radians(172))
    bsdf = set_phone_screen("S10", strength=0.0)

    glow.location = (-0.66, -1.30, 0.68)
    glow.rotation_euler = (math.radians(12), math.radians(-8), 0)
    glow.data.size = 0.22

    if bsdf:
        bsdf.inputs["Emission Strength"].default_value = 0.0
        bsdf.inputs["Emission Strength"].keyframe_insert("default_value", frame=1)
        bsdf.inputs["Emission Strength"].keyframe_insert("default_value", frame=209)
        bsdf.inputs["Emission Strength"].default_value = 1.65
        bsdf.inputs["Emission Strength"].keyframe_insert("default_value", frame=212)

    kf_energy(glow, 0.0, 1)
    kf_energy(glow, 0.0, 209)
    kf_energy(glow, 1.8, 212)  # Pantulan biru tipis di meja kayu, suasana tetap horor gelap

    cam.data.dof.focus_object = phone
    cam.data.dof.aperture_fstop = 4.5
    kf_lens(cam, 36.0, 1)
    kf_lens(cam, 44.0, 360)
    kf_loc(target, (-0.60, -1.36, 0.55), 1)
    kf_loc(target, (-0.62, -1.35, 0.55), 360)
    kf_loc(cam, (-0.56, -0.60, 0.88), 1)
    kf_loc(cam, (-0.60, -0.80, 0.78), 360)
    save_shot(scene, "S10", 6)


# ==========================================
# EKSEKUSI SEMUA SHOT
# ==========================================
def main():
    builders = [
        build_S01, build_S02, build_S03, build_S04, build_S05,
        build_S06, build_S07, build_S08, build_S09, build_S10,
    ]
    for fn in builders:
        fn()
    print("[DONE] Semua 10 shot v3 bersih berhasil dibuat di:", SHOTS_DIR)


if __name__ == "__main__":
    main()