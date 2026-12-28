import bpy
import math
import os
import sys
import numpy as np
from mathutils import Vector, Euler

# ==============================================================================
# KONFIGURASI PROYEK ENFIELD POLTERGEIST (9:16 TIKTOK)
# ==============================================================================
BASE_DIR = r"D:\Anim\video\enfield-poltergeist"
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
SHOTS_DIR = os.path.join(BASE_DIR, "shots")
PREVIEWS_DIR = os.path.join(BASE_DIR, "previews")
RENDERS_DIR = os.path.join(BASE_DIR, "renders")

for d in (SHOTS_DIR, PREVIEWS_DIR, RENDERS_DIR):
    os.makedirs(d, exist_ok=True)

FPS = 30
RES_X = 1080
RES_Y = 1920

# Durasi per shot (detik) sesuai storyboard v2 (Total = 82 detik)
SHOT_SPECS = [
    ("S01", 3.0),   # 00:00 - 00:03 | Hook: Lemari geser sendiri
    ("S02", 10.0),  # 00:03 - 00:13 | Setup: Kamar tidur 70an, lampu berkedip
    ("S03", 6.0),   # 00:13 - 00:19 | Sisipan Arab + lemari meluncur halangi pintu
    ("S04", 11.0),  # 00:19 - 00:30 | Laporan Polwan: Kursi geser + senter polisi
    ("S05", 13.0),  # 00:30 - 00:43 | Investigasi SPR: Reel-to-reel berputar (Bill Wilkins)
    ("S06", 9.0),   # 00:43 - 00:52 | Foto Daily Mirror: Flash kamera + ranjang + INNAMMAA SYUDUDU
    ("S07", 12.0),  # 00:52 - 01:04 | Skeptis CSICOP: Lighting dingin + sendok bengkok
    ("S08", 11.0),  # 01:04 - 01:15 | Pengakuan 2% vs 98%: Arsip koran & kaset SPR
    ("S09", 7.0),   # 01:15 - 01:22 | Ending loop: Zoom out recorder + lampu REC berkedip
]


# ==============================================================================
# HELPER SCENE, ASSET LOADER, CAMERA & LIGHTING
# ==============================================================================
def reset_scene(total_frames):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    for engine in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            scene.render.engine = engine
            break
        except Exception:
            pass

    scene.render.fps = FPS
    scene.frame_start = 1
    scene.frame_end = total_frames
    scene.render.resolution_x = RES_X
    scene.render.resolution_y = RES_Y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'

    # World gelap atmosferik 70-an (kompatibel Blender 5.x tanpa DeprecationWarning)
    world = bpy.data.worlds.new("World_Enfield")
    scene.world = world
    if world.node_tree is None:
        world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.012, 0.014, 0.018, 1.0)
        bg.inputs["Strength"].default_value = 0.35

    # Color management AgX / Filmic kontras dramatis
    try:
        scene.view_settings.view_transform = 'AgX'
        scene.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        pass

    return scene


def append_asset(asset_filename, instance_tag=""):
    blend_path = os.path.join(ASSETS_DIR, f"{asset_filename}.blend")
    if not os.path.exists(blend_path):
        raise FileNotFoundError(f"Asset tidak ditemukan: {blend_path}")

    with bpy.data.libraries.load(blend_path, link=False) as (data_from, data_to):
        data_to.objects = list(data_from.objects)

    col_name = f"COL_{asset_filename}{instance_tag}"
    col = bpy.data.collections.new(col_name)
    bpy.context.scene.collection.children.link(col)

    root_empty = None
    objs_by_name = {}
    for obj in data_to.objects:
        if obj is not None:
            col.objects.link(obj)
            objs_by_name[obj.name] = obj
            if obj.type == 'EMPTY' and obj.name.startswith("ASSET_"):
                root_empty = obj

    return root_empty, objs_by_name


def create_camera(name="Cam_Main", lens=35.0, loc=(0, -2.0, 1.2), target=(0, 0, 0.8)):
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 2.8

    cam_obj = bpy.data.objects.new(name, cam_data)
    bpy.context.scene.collection.objects.link(cam_obj)
    cam_obj.location = loc

    tgt = bpy.data.objects.new(f"{name}_Target", None)
    tgt.empty_display_size = 0.15
    tgt.location = target
    bpy.context.scene.collection.objects.link(tgt)

    con = cam_obj.constraints.new(type='TRACK_TO')
    con.target = tgt
    con.track_axis = 'TRACK_NEGATIVE_Z'
    con.up_axis = 'UP_Y'

    cam_data.dof.focus_object = tgt
    bpy.context.scene.camera = cam_obj
    return cam_obj, tgt


def add_light(name, light_type, energy, color, loc, rot=(0, 0, 0), size=0.5, spot_deg=45.0):
    ldata = bpy.data.lights.new(name=name, type=light_type)
    ldata.energy = energy
    ldata.color = color
    if light_type == 'AREA':
        ldata.size = size
    elif light_type == 'SPOT':
        ldata.spot_size = math.radians(spot_deg)
        ldata.spot_blend = 0.35
        ldata.shadow_soft_size = 0.08
    elif light_type == 'POINT':
        ldata.shadow_soft_size = size

    lobj = bpy.data.objects.new(name, ldata)
    lobj.location = loc
    lobj.rotation_euler = rot
    bpy.context.scene.collection.objects.link(lobj)
    return lobj


def key_loc(obj, frame, loc):
    obj.location = loc
    obj.keyframe_insert(data_path="location", frame=frame)


def key_rot(obj, frame, rot_deg):
    obj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    obj.keyframe_insert(data_path="rotation_euler", frame=frame)


def iter_action_fcurves(action):
    """Kompatibel Blender 5.x (Slotted Actions / Channelbags) & Blender 4.x."""
    if action is None:
        return
    if hasattr(action, "layers"):
        for layer in action.layers:
            for strip in layer.strips:
                for bag in getattr(strip, "channelbags", []):
                    for fc in bag.fcurves:
                        yield fc
    elif hasattr(action, "fcurves"):
        for fc in action.fcurves:
            yield fc


def set_bezier_interpolation(id_block):
    anim = getattr(id_block, "animation_data", None)
    if anim and anim.action:
        for fc in iter_action_fcurves(anim.action):
            for kp in fc.keyframe_points:
                kp.interpolation = 'BEZIER'


# ==============================================================================
# BUILDER TIAP SHOT (S01 - S09)
# ==============================================================================
def build_S01(end_f):
    append_asset("room_shell_70s")
    dresser, _ = append_asset("chest_of_drawers")

    cam, tgt = create_camera(lens=32.0, loc=(-0.85, -1.25, 0.38), target=(0.15, 1.55, 0.42))
    add_light("Key_HallWarm", 'AREA', 45.0, (1.0, 0.78, 0.48), (-1.4, -0.5, 1.8), (math.radians(55), 0, math.radians(-35)), size=1.2)
    add_light("Rim_MoonCool", 'AREA', 22.0, (0.45, 0.62, 1.0), (1.5, 0.8, 1.6), (math.radians(65), 0, math.radians(130)), size=1.5)

    key_loc(dresser, 1, (-0.25, 1.82, 0.0))
    key_rot(dresser, 1, (0, 0, 0))
    key_loc(dresser, 12, (-0.25, 1.82, 0.0))
    key_loc(dresser, int(end_f * 0.72), (0.32, 1.68, 0.0))
    key_rot(dresser, int(end_f * 0.72), (0, 0, -6.5))
    key_loc(dresser, end_f, (0.38, 1.65, 0.0))
    key_rot(dresser, end_f, (0, 0, -8.0))

    key_loc(cam, 1, (-0.85, -1.25, 0.38))
    key_loc(cam, 15, (-0.83, -1.22, 0.39))
    key_loc(cam, 22, (-0.87, -1.18, 0.36))
    key_loc(cam, end_f, (-0.75, -1.10, 0.40))


def build_S02(end_f):
    append_asset("room_shell_70s")
    bed1, _ = append_asset("vintage_bed", "_L")
    bed2, _ = append_asset("vintage_bed", "_R")
    dresser, _ = append_asset("chest_of_drawers")
    lamp, _ = append_asset("bedside_lamp")

    bed1.location = (-1.15, 0.85, 0.0)
    bed2.location = (1.15, 0.85, 0.0)
    dresser.location = (0.0, 1.88, 0.0)
    lamp.location = (0.0, 1.85, 1.075)

    cam, tgt = create_camera(lens=28.0, loc=(-0.6, -1.85, 1.35), target=(0.0, 1.1, 0.75))
    bulb = add_light("Lamp_Point", 'POINT', 28.0, (1.0, 0.72, 0.35), (0.0, 1.75, 1.42), size=0.15)
    add_light("Window_Moon", 'AREA', 18.0, (0.4, 0.55, 0.9), (-1.8, -0.5, 1.9), (math.radians(60), 0, math.radians(-50)), size=1.4)

    key_loc(cam, 1, (-0.75, -1.85, 1.32))
    key_loc(cam, end_f, (0.65, -1.75, 1.38))
    key_loc(tgt, 1, (-0.35, 1.1, 0.72))
    key_loc(tgt, end_f, (0.25, 1.15, 0.78))

    for f, pwr in [(1, 28.0), (85, 28.0), (92, 4.0), (98, 26.0), (195, 26.0), (202, 2.5), (210, 25.0), (end_f, 24.0)]:
        if f <= end_f:
            bulb.data.energy = pwr
            bulb.data.keyframe_insert(data_path="energy", frame=f)


def build_S03(end_f):
    append_asset("room_shell_70s")
    dresser, _ = append_asset("chest_of_drawers")
    bed, _ = append_asset("vintage_bed")
    bed.location = (-1.25, 0.65, 0.0)

    cam, tgt = create_camera(lens=35.0, loc=(0.85, -1.55, 1.15), target=(0.05, 1.25, 0.65))
    add_light("Door_SlitLight", 'SPOT', 120.0, (1.0, 0.80, 0.52), (1.7, -1.4, 1.7), (math.radians(72), 0, math.radians(32)), spot_deg=42.0)
    add_light("Ambient_Shadow", 'AREA', 10.0, (0.35, 0.45, 0.75), (-1.5, -1.0, 2.0), (math.radians(55), 0, math.radians(-40)), size=1.8)

    key_loc(dresser, 1, (-0.55, 1.78, 0.0))
    key_rot(dresser, 1, (0, 0, 0))
    key_loc(dresser, end_f, (0.48, 1.35, 0.0))
    key_rot(dresser, end_f, (0, 0, -14.0))

    key_loc(cam, 1, (0.75, -1.35, 1.12))
    key_loc(cam, end_f, (0.95, -1.85, 1.22))


def build_S04(end_f):
    append_asset("room_shell_70s")
    chair, _ = append_asset("wooden_chair")
    flashlight, _ = append_asset("police_flashlight")

    flashlight.location = (-0.55, -1.15, 0.92)
    flashlight.rotation_euler = (math.radians(-12), 0, math.radians(-18))

    cam, tgt = create_camera(lens=30.0, loc=(-0.72, -1.35, 0.55), target=(0.15, 0.85, 0.35))
    spot = add_light("Police_Beam", 'SPOT', 380.0, (1.0, 0.96, 0.86), (-0.55, -0.98, 0.90), (math.radians(74), 0, math.radians(-18)), spot_deg=34.0)
    add_light("Room_DimFill", 'AREA', 12.0, (0.35, 0.45, 0.70), (1.4, -1.2, 2.1), (math.radians(50), 0, math.radians(40)), size=2.0)

    key_loc(chair, 1, (-0.45, 1.35, 0.0))
    key_rot(chair, 1, (0, 0, 12.0))
    key_loc(chair, 25, (-0.45, 1.35, 0.0))
    key_loc(chair, end_f - 15, (0.68, 0.75, 0.0))
    key_rot(chair, end_f - 15, (0, 0, -18.0))
    key_loc(chair, end_f, (0.72, 0.72, 0.0))

    key_rot(spot, 1, (74, 0, -12))
    key_rot(spot, int(end_f * 0.5), (78, 0, -28))
    key_rot(spot, end_f, (72, 0, -35))
    key_loc(tgt, 1, (-0.35, 1.25, 0.32))
    key_loc(tgt, end_f, (0.55, 0.75, 0.32))


def build_S05(end_f):
    append_asset("room_shell_70s")
    table, _ = append_asset("chest_of_drawers")
    rec, rec_objs = append_asset("reel_to_reel_recorder")
    arch, _ = append_asset("archive_stack")

    table.location = (0.0, 1.2, 0.0)
    rec.location = (-0.08, 1.15, 1.075)
    rec.rotation_euler = (0, 0, math.radians(8))
    arch.location = (0.32, 1.22, 1.075)

    cam, tgt = create_camera(lens=45.0, loc=(-0.15, 0.35, 1.48), target=(-0.06, 1.15, 1.20))
    add_light("Desk_Practical", 'SPOT', 95.0, (1.0, 0.76, 0.42), (-0.45, 0.65, 1.95), (math.radians(45), 0, math.radians(-22)), spot_deg=48.0)
    add_light("Cool_BackRim", 'AREA', 16.0, (0.4, 0.58, 0.95), (0.8, 1.6, 1.7), (math.radians(65), 0, math.radians(145)), size=1.0)

    reel_parts = [o for name, o in rec_objs.items() if "Recorder_Reel_" in name]
    for rp in reel_parts:
        key_rot(rp, 1, (0, 0, 0))
        key_rot(rp, end_f, (0, 0, -1440.0))

    key_loc(cam, 1, (-0.18, 0.25, 1.52))
    key_loc(cam, end_f, (-0.10, 0.58, 1.38))


def build_S06(end_f):
    append_asset("room_shell_70s")
    bed, _ = append_asset("vintage_bed")
    cam_prop, _ = append_asset("retro_camera")

    bed.location = (0.25, 1.15, 0.0)
    bed.rotation_euler = (0, 0, math.radians(-18))
    cam_prop.location = (-0.42, 0.15, 1.05)
    cam_prop.rotation_euler = (math.radians(8), 0, math.radians(-32))

    cam, tgt = create_camera(lens=32.0, loc=(-0.65, -0.35, 1.18), target=(0.15, 1.05, 0.65))
    add_light("Room_BaseDim", 'AREA', 14.0, (0.45, 0.52, 0.78), (-1.2, -0.8, 2.0), (math.radians(55), 0, math.radians(-35)), size=1.5)
    flash_light = add_light("Camera_FlashBurst", 'SPOT', 0.0, (1.0, 0.98, 0.95), (-0.38, 0.22, 1.18), (math.radians(78), 0, math.radians(-32)), spot_deg=65.0)

    mid = int(end_f * 0.55)
    key_loc(bed, 1, (0.25, 1.15, 0.0))
    key_rot(bed, 1, (0, 0, -18))
    key_loc(bed, mid - 6, (0.25, 1.15, 0.0))
    key_loc(bed, mid, (0.25, 1.15, 0.14))
    key_rot(bed, mid, (-3.5, 2.5, -18))
    key_loc(bed, mid + 14, (0.25, 1.15, 0.0))
    key_rot(bed, mid + 14, (0, 0, -18))

    for f, pwr in [(1, 0.0), (mid - 2, 0.0), (mid, 2400.0), (mid + 4, 80.0), (mid + 10, 0.0), (end_f, 0.0)]:
        flash_light.data.energy = pwr
        flash_light.data.keyframe_insert(data_path="energy", frame=f)


def build_S07(end_f):
    append_asset("room_shell_70s")
    table, _ = append_asset("chest_of_drawers")
    spoon, _ = append_asset("bent_spoon")

    table.location = (0.0, 1.2, 0.0)
    spoon.location = (0.0, 1.05, 1.075)

    cam, tgt = create_camera(lens=55.0, loc=(0.0, 0.52, 1.32), target=(0.0, 1.05, 1.09))
    add_light("CSICOP_ColdKey", 'SPOT', 140.0, (0.72, 0.86, 1.0), (-0.35, 0.65, 1.75), (math.radians(48), 0, math.radians(-28)), spot_deg=35.0)
    add_light("CSICOP_ColdFill", 'AREA', 25.0, (0.58, 0.74, 0.98), (0.65, 0.85, 1.45), (math.radians(65), 0, math.radians(45)), size=0.8)

    key_loc(cam, 1, (-0.22, 0.55, 1.30))
    key_loc(cam, end_f, (0.22, 0.55, 1.26))
    key_rot(spoon, 1, (0, 0, -25))
    key_rot(spoon, end_f, (0, 0, 35))


def build_S08(end_f):
    append_asset("room_shell_70s")
    table, _ = append_asset("chest_of_drawers")
    arch1, _ = append_asset("archive_stack", "_1")
    arch2, _ = append_asset("archive_stack", "_2")
    rec, _ = append_asset("reel_to_reel_recorder")

    table.location = (0.0, 1.25, 0.0)
    arch1.location = (-0.22, 1.15, 1.075)
    arch2.location = (0.06, 1.28, 1.075)
    arch2.rotation_euler = (0, 0, math.radians(28))
    rec.location = (0.28, 1.12, 1.075)
    rec.rotation_euler = (0, 0, math.radians(-20))

    cam, tgt = create_camera(lens=38.0, loc=(-0.35, 0.45, 1.55), target=(0.0, 1.18, 1.12))
    add_light("Archive_WarmTop", 'SPOT', 85.0, (1.0, 0.82, 0.55), (0.0, 0.85, 1.95), (math.radians(38), 0, 0), spot_deg=46.0)
    add_light("Archive_CoolSide", 'AREA', 14.0, (0.45, 0.58, 0.85), (-1.1, 1.1, 1.6), (math.radians(70), 0, math.radians(-70)), size=1.2)

    key_loc(cam, 1, (-0.38, 0.48, 1.52))
    key_loc(cam, end_f, (0.22, 0.42, 1.48))
    key_loc(tgt, 1, (-0.18, 1.15, 1.12))
    key_loc(tgt, end_f, (0.14, 1.18, 1.12))


def build_S09(end_f):
    append_asset("room_shell_70s")
    table, _ = append_asset("chest_of_drawers")
    rec, rec_objs = append_asset("reel_to_reel_recorder")

    table.location = (0.0, 1.35, 0.0)
    rec.location = (0.0, 1.25, 1.075)

    cam, tgt = create_camera(lens=40.0, loc=(0.14, 0.85, 1.30), target=(0.14, 1.14, 1.23))
    key_l = add_light("Ending_FadeLight", 'SPOT', 65.0, (1.0, 0.78, 0.48), (-0.3, 0.7, 1.9), (math.radians(48), 0, math.radians(-20)), spot_deg=45.0)
    rec_pt = add_light("REC_GlowPoint", 'POINT', 1.8, (1.0, 0.04, 0.04), (0.14, 1.13, 1.25), size=0.03)

    stop_f = int(end_f * 0.4)
    reel_parts = [o for name, o in rec_objs.items() if "Recorder_Reel_" in name]
    for rp in reel_parts:
        key_rot(rp, 1, (0, 0, 0))
        key_rot(rp, stop_f, (0, 0, -180.0))
        key_rot(rp, end_f, (0, 0, -180.0))

    key_loc(cam, 1, (0.14, 0.85, 1.30))
    key_loc(cam, end_f, (0.0, 0.15, 1.48))
    key_loc(tgt, 1, (0.14, 1.14, 1.23))
    key_loc(tgt, end_f, (0.0, 1.25, 1.18))

    key_l.data.energy = 65.0
    key_l.data.keyframe_insert(data_path="energy", frame=1)
    key_l.data.energy = 4.0
    key_l.data.keyframe_insert(data_path="energy", frame=end_f)

    for f in range(1, end_f + 1, 15):
        pwr = 2.5 if (f // 15) % 2 == 0 else 0.1
        rec_pt.data.energy = pwr
        rec_pt.data.keyframe_insert(data_path="energy", frame=f)


SHOT_BUILDERS = {
    "S01": build_S01,
    "S02": build_S02,
    "S03": build_S03,
    "S04": build_S04,
    "S05": build_S05,
    "S06": build_S06,
    "S07": build_S07,
    "S08": build_S08,
    "S09": build_S09,
}


# ==============================================================================
# GENERATOR 2x2 CONTACT SHEET PREVIEW (NATIVE NUMPY + BPY, AMAN DI D:\)
# ==============================================================================
def render_contact_sheet(scene, shot_id, out_png_path):
    tile_w, tile_h = 540, 960
    scene.render.resolution_x = tile_w
    scene.render.resolution_y = tile_h
    scene.render.resolution_percentage = 100

    f_start = scene.frame_start
    f_end = scene.frame_end
    sample_frames = [
        f_start,
        max(f_start, int(f_end * 0.33)),
        max(f_start, int(f_end * 0.66)),
        f_end,
    ]

    canvas = np.zeros((tile_h * 2, tile_w * 2, 4), dtype=np.float32)
    positions = [(0, 1), (1, 1), (0, 0), (1, 0)]

    tmp_frame_path = os.path.join(PREVIEWS_DIR, f"_tmp_{shot_id}.png")
    for idx, (frame_num, (gx, gy)) in enumerate(zip(sample_frames, positions)):
        scene.frame_set(frame_num)
        scene.render.filepath = tmp_frame_path
        bpy.ops.render.render(write_still=True)

        img = bpy.data.images.load(tmp_frame_path, check_existing=False)
        px = np.array(img.pixels[:], dtype=np.float32).reshape((tile_h, tile_w, 4))
        canvas[gy * tile_h:(gy + 1) * tile_h, gx * tile_w:(gx + 1) * tile_w, :] = px
        bpy.data.images.remove(img)

    if os.path.exists(tmp_frame_path):
        os.remove(tmp_frame_path)

    canvas[tile_h - 2:tile_h + 2, :, :] = [0.15, 0.15, 0.15, 1.0]
    canvas[:, tile_w - 2:tile_w + 2, :] = [0.15, 0.15, 0.15, 1.0]

    sheet_img = bpy.data.images.new(f"Sheet_{shot_id}", width=tile_w * 2, height=tile_h * 2, alpha=True)
    sheet_img.pixels[:] = canvas.ravel()
    sheet_img.filepath_raw = out_png_path
    sheet_img.file_format = 'PNG'
    sheet_img.save()
    bpy.data.images.remove(sheet_img)

    scene.render.resolution_x = RES_X
    scene.render.resolution_y = RES_Y


# ==============================================================================
# MAIN EXECUTION
# ==============================================================================
def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    do_previews = "--previews" in args

    for shot_id, dur_sec in SHOT_SPECS:
        total_frames = int(round(dur_sec * FPS))
        scene = reset_scene(total_frames)
        SHOT_BUILDERS[shot_id](total_frames)

        for obj in bpy.data.objects:
            set_bezier_interpolation(obj)
            if obj.data:
                set_bezier_interpolation(obj.data)

        shot_path = os.path.join(SHOTS_DIR, f"shot_{shot_id}.blend")
        bpy.ops.wm.save_as_mainfile(filepath=shot_path)
        print(f"[OK] Built {shot_path} ({total_frames} frames @ {FPS}fps)")

        if do_previews:
            preview_path = os.path.join(PREVIEWS_DIR, f"preview_{shot_id}.png")
            render_contact_sheet(scene, shot_id, preview_path)
            print(f"[QA] Saved Contact Sheet: {preview_path}")


if __name__ == "__main__":
    main()
